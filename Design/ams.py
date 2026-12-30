"""Base filament assignments and Bambu Studio project metadata."""

from pathlib import Path
import json
from xml.etree import ElementTree as ET

# Project filament numbers start at one. Studio maps them to the spools at send.
# Names describe the role. The RGB values are examples for the previews.
PALETTE = (("Main", "#25282A"), ("Accent", "#FF6900"))
ACCENTS = frozenset(
    {
        "Plug",
        "Key",
        "Bridge",
        "Keeper",
        "Click_pad",
        "Thumbwheel",
        "Pad",
        "Pad_clip",
        "Turn_wheel",
        "Turn_park",
        "Turn_pin",
        "Braid_small",
        "Drop_key",
        "Brake_arm",
        "Park_8",
        "Park_46",
        "Release",
        "Plain_clip",
        "Press_lid",
        "Press_key",
        "Press_blank",
        "Pull_cover",
    }
)
PROFILE = json.loads(Path(__file__).with_name("ams_x2d.json").read_text())
MODEL_SETTINGS = "Metadata/model_settings.config"
PROJECT_SETTINGS = "Metadata/project_settings.config"
# Reserve the 35 mm tower plus room for its edge and tool path.
TOWER = int(PROFILE["prime_tower_width"])


def slot(part):
    return 2 if part in ACCENTS else 1


def color(part):
    return PALETTE[slot(part) - 1][1]


def layout(items):
    """Keep the original arrangement inside the common X2D print area."""
    import numpy as np

    rect = np.array([m.bounds[:, :2] for _, m in items])
    lo, hi = rect.min((0, 1)), rect.max((0, 1))
    area = np.array([[20.5, 0.0], [256.0, 256.0]])
    center = (area.sum(0) - lo - hi) / 2
    if np.any(hi - lo > area[1] - area[0] - 6):
        raise ValueError("This plate exceeds the shared print area of both nozzles.")
    # Put the tower just behind a small kit to keep travel moves short.
    if hi[1] + center[1] + 10 + TOWER <= area[1, 1] - 10:
        return np.append(center, 0.0), (
            int(area[:, 0].mean() - TOWER / 2),
            int(np.ceil(hi[1] + center[1] + 10)),
        )
    # On a crowded plate, try each clear rectangle next to an object edge.
    # Keep the original part spacing if a common shift frees more space.
    for margin in (9, 7, 5):
        edge = area[1] - margin - TOWER
        for frac in (0, 0.5, 1):
            delta = center + frac * (area[0] + 4 - lo - center)
            lower, upper = (rect + delta).transpose(1, 0, 2)
            if np.any(lower < area[0] + 3) or np.any(upper > area[1] - 3):
                continue
            candidates = np.floor(np.vstack((edge, lower - TOWER - margin)))
            xs, ys = (
                np.unique(col[col >= bound + margin])[::-1]
                for col, bound in zip(candidates.T, area[0])
            )
            for y in ys:
                for x in xs:
                    xy = np.array([x, y])
                    clear = (lower >= xy + TOWER + margin) | (upper <= xy - margin)
                    if clear.any(axis=1).all():
                        return np.append(delta, 0.0), (int(x), int(y))
    raise ValueError("No space for the prime tower. Revise this plate layout.")


def metadata(node, **keys):
    for k, v in keys.items():
        ET.SubElement(node, "metadata", key=k, value=str(v))


def settings(title, items, tower):
    """Use one named Studio object per physical part. Keep AMS bays unassigned."""
    config = ET.Element("config")
    plate = ET.Element("plate")
    metadata(
        plate,
        plater_id=1,
        plater_name=title,
        locked="false",
        filament_map_mode=PROFILE["filament_map_mode"],
        filament_maps=" ".join(PROFILE["filament_map"]),
        filament_volume_maps="0 0",
    )
    for i, (name, mesh) in enumerate(items, 1):
        obj = ET.SubElement(config, "object", id=str(i))
        metadata(obj, name=name, extruder=slot(mesh.metadata["part"]))
        # Only the obsolete slotted pad has a floating roof.
        if mesh.metadata["part"] == "Pad":
            metadata(obj, enable_support=1, support_type="normal(auto)")
        faces = str(len(mesh.faces))
        ET.SubElement(obj, "metadata", face_count=faces)
        part = ET.SubElement(obj, "part", id=str(i), subtype="normal_part")
        metadata(part, name=name)
        ET.SubElement(
            part,
            "mesh_stat",
            face_count=faces,
            edges_fixed="0",
            degenerate_facets="0",
            facets_removed="0",
            facets_reversed="0",
            backwards_edges="0",
        )
        metadata(
            ET.SubElement(plate, "model_instance"),
            object_id=i,
            instance_id=0,
            identify_id=100 + i,
        )
    config.append(plate)
    colors = [rgb for _, rgb in PALETTE]
    profile = dict(
        PROFILE,
        filament_colour=colors,
        default_filament_colour=colors,
        wipe_tower_x=[str(tower[0])],
        wipe_tower_y=[str(tower[1])],
    )
    if any(m.metadata["part"] == "Pad" for _, m in items):
        # Keep the support footprint clear of the separate retaining clip.
        profile["raft_first_layer_expansion"] = "0.5"
        diffs = list(profile["different_settings_to_system"])
        diffs[0] += ";raft_first_layer_expansion"
        profile["different_settings_to_system"] = diffs
    return {
        MODEL_SETTINGS: ET.tostring(config, encoding="utf-8", xml_declaration=True),
        PROJECT_SETTINGS: json.dumps(profile, sort_keys=True, indent=2),
    }
