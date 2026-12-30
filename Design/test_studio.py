"""Check Studio imports and optionally slice each plate in temporary storage."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import numpy as np
import ams

ROOT = Path(__file__).resolve().parents[1]
APP = "/Applications/BambuStudio.app/Contents/MacOS/BambuStudio"


def read_assembly(path, studio):
    with ZipFile(path) as archive:
        model = ET.fromstring(archive.read("3D/3dmodel.model"))
        config = ET.fromstring(archive.read(ams.MODEL_SETTINGS))
        settings = json.loads(archive.read(ams.PROJECT_SETTINGS))
        names = {
            o.get("id"): o.find('metadata[@key="name"]').get("value")
            for o in config.findall("object")
        }
        slots = {
            names[o.get("id")]: o.find('metadata[@key="extruder"]').get("value")
            for o in config.findall("object")
        }
        triangles = {
            names[o.get("id")]: int(o.find("metadata[@face_count]").get("face_count"))
            for o in config.findall("object")
        }
        if not studio:
            objects = model.find("{*}resources")
            assert names == {o.get("id"): o.get("name") for o in objects}
            assert triangles == {o.get("name"): len(o[0][1]) for o in objects}
        # Studio saves the meshes in component files. Compare the exact
        # triangle indices and paint codes on both sides of the round trip.
        paint = {}
        for obj in model.find("{*}resources"):
            name = names[obj.get("id")]
            if studio:
                ref = obj.find("{*}components/{*}component")
                src = next(v for k, v in ref.attrib.items() if k.endswith("}path"))
                mesh = ET.fromstring(archive.read(src.lstrip("/"))).find(".//{*}mesh")
            else:
                mesh = obj.find("{*}mesh")
            marks = {
                i: f.get("paint_color")
                for i, f in enumerate(mesh[1])
                if "paint_color" in f.attrib
            }
            if marks:
                paint[name] = marks
        placement = {
            names[o.get("objectid")]: np.fromstring(o.get("transform"), sep=" ")
            for o in model.find("{*}build")
        }
        assert len(placement) == len(names) == len(triangles)
        keys = (
            "filament_colour",
            "filament_type",
            "printer_model",
            "nozzle_diameter",
            "wipe_tower_x",
            "wipe_tower_y",
            "layer_height",
            "wall_loops",
            "sparse_infill_density",
        )
        return (triangles, slots, {k: settings[k] for k in keys}, paint), placement


def check_slice(folder, spec):
    triangles, slots, profile, paint = spec
    result = json.loads((folder / "result.json").read_text())
    assert result["return_code"] == 0 and len(result["sliced_plates"]) == 1
    plate = result["sliced_plates"][0]
    assert not plate["warning_message"], plate["warning_message"]
    assert {obj["name"] for obj in plate["objects"]} == set(triangles)
    used = {str(f["id"]): f["main_used_g"] for f in plate["filaments"]}
    assert used.keys() == set(slots.values()) and min(used.values()) > 0
    assert ("Support" in plate["feature_type_times"]) == ("Pad" in triangles)
    data = (folder / "plate_1.gcode").read_bytes()
    assert (
        b"; filament_colour = " + ";".join(profile["filament_colour"]).encode() in data
    )
    if paint:
        # The writer assigns label 101 to the first build item. Ignore
        # extrusion for the tower and for other objects on the same layer.
        targets = {i + 101: name for i, name in enumerate(triangles) if name in paint}
        used_by_part = {name: set() for name in paint}
        tool = current = None
        tokens = rb"(?m)^(?:T([01]) H-1|; start printing object, unique label id: (\d+)|; (?:stop printing object|FEATURE: Prime tower)|G[123] X[-\d.]+ Y[-\d.]+ [^\n]*?E[0-9.]+)"
        for token in re.finditer(tokens, data):
            if token[1]:
                tool = int(token[1]) + 1
            elif token[2]:
                current = targets.get(int(token[2]))
            elif data[token.start()] == ord(";"):
                current = None
            elif current and tool:
                used_by_part[current].add(tool)
        for name, assigned in used_by_part.items():
            assert assigned == {1, 2}, (name, assigned)
    # Studio includes non-extruding tool moves in these blocks. Measure deposits.
    regions = re.findall(b"; WIPE_TOWER_START(.*?); WIPE_TOWER_END", data, re.S)
    moves = re.findall(rb"G1 +X([-\d.]+) Y([-\d.]+) +E[\d.]+", b"\n".join(regions))
    tower = np.array(moves, float)
    assert tower.size, "No prime tower tool path"
    lo, hi = tower.min(0), tower.max(0)
    assert (lo > (20.5, 0)).all() and (hi < 256).all(), (lo, hi)
    gaps = []
    for o in plate["objects"]:
        b = o["bbox"]
        lower = np.array([b["x"], b["y"]])
        upper = lower + [b["width"], b["depth"]]
        gaps.append(max(max(lower - hi), max(lo - upper)))
    assert min(gaps) > 2, min(gaps)
    return f" · {sum(used.values()):.1f} g in parts · tower gap {min(gaps):.1f} mm"


def check(executable, path, slice_plates=False):
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        settings = folder / "data"
        settings.mkdir()

        def execute(*action):
            result = subprocess.run(
                [
                    str(executable),
                    "--datadir",
                    str(settings),
                    "--debug",
                    "2",
                    "--orient",
                    "0",
                    "--arrange",
                    "0",
                    *action,
                    "--outputdir",
                    str(folder),
                    str(path),
                ],
                cwd=folder,
                capture_output=True,
                text=True,
                timeout=240,
            )
            if result.returncode:
                raise RuntimeError(
                    f"{path.name} {(result.stderr+result.stdout)[-1200:]}"
                )

        execute("--export-3mf", "check.3mf")
        original, expected = read_assembly(path, False)
        copy, actual = read_assembly(folder / "check.3mf", True)
        assert original == copy and expected.keys() == actual.keys(), (
            path,
            original[2],
            copy[2],
        )
        for key in expected:
            assert np.allclose(actual[key], expected[key], rtol=0, atol=1e-4), key
        note = ""
        if slice_plates:
            execute("--slice", "0")
            note = check_slice(folder, original)
        print(
            path.name,
            len(actual),
            "parts, colors and placements passed" + note,
            flush=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--studio", type=Path, default=Path(APP))
    parser.add_argument(
        "--slice",
        action="store_true",
        help="Slice locally and discard the printer output.",
    )
    args = parser.parse_args()
    for part in sorted((ROOT / "docs/Print").glob("*.3mf")):
        check(args.studio.resolve(), part, args.slice)
