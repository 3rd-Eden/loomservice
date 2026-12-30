"""Generate the desktop and phone guide from the actual twister solids."""

from pathlib import Path
import json
import fit
import pair
import pair_path
from geometry import cyl
from viewer import encode
from hold_view import outline
from guide import groups

plates = groups["turn"]


def assets():
    data = pair_path.settings()
    angle = pair.loaded(data["jacket"])
    data.update(
        x0=pair.shaft_at(),
        end=pair.end,
        neck=pair.neck,
        body=pair.bearing_length,
        foot=pair.wall_width,
        run=pair_path.dimensions(data, 0)[2],
        initial=angle,
        section=outline(pair.bearing().slice(7)),
        journal=outline(pair.stem().slice(42)),
        latch=[outline(pair.park_profile(f)) for f in (0, 0.35, 0.65)],
    )
    parts = dict(zip(("base", "key", "plug1", "plug2"), fit.wall_parts))
    parts.update(
        bearing=pair.as_wall(pair.bearing(), -7),
        wheel=pair.as_wall(pair.wheel()),
        pin=pair.as_wall(pair.key_pose()),
        tape=pair.as_wall(cyl(2.56, 10, z=-5)),
    )
    for i, flex in enumerate((0, 0.35, 0.65)):
        parts[f"button{i}"] = pair.as_wall(pair.place_button(0, flex), -7)
    for i, a in enumerate(
        (
            0,
            angle / 2,
            angle,
            (2 * angle + pair.pad_open) / 3,
            (angle + 2 * pair.pad_open) / 3,
            pair.pad_open,
        )
    ):
        parts[f"fixed{i}"] = pair.as_wall(pair.holder(a, a), -7)
        parts[f"grip{i}"] = pair.as_wall(pair.spindle(a, a))
    return data, {name: encode(m) for name, m in parts.items()}


def page(views):
    data, parts = assets()
    template = Path(__file__).with_suffix(".html").read_text()
    script = Path(__file__).with_suffix(".js").read_text()

    def pack(x):
        return json.dumps(x, separators=(",", ":"))

    return (
        template.replace("{{plates}}", "".join(views[name] for name in plates))
        .replace("{{script}}", script)
        .replace("{{data}}", pack(data))
        .replace("{{parts}}", pack(parts))
    )
