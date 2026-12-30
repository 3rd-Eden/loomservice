"""Export the grips at rest, open and with a sample pair in the jaws."""

from pathlib import Path
import json
import fit
import pair
import pair_path
from geometry import t, box
import supply
import routes

work = Path(__file__).resolve().parents[1] / ".venv/figures"


def sources(data):
    for name, obj in zip(("base", "key", "left", "right"), fit.wall_parts):
        yield name, obj
    for tag, a in [
        ("free", 0),
        ("roll", pair.loaded(data["jacket"])),
        ("out", pair.pad_open),
    ]:
        yield "pair_anchor_" + tag, pair.as_wall(pair.holder(a, a), -7)
        yield "pair_spindle_" + tag, pair.as_wall(pair.spindle(a, a))
    yield "pair_seat", pair.as_wall(pair.bearing(), -7)
    yield "pair_cap", pair.as_wall(pair.place_button(), -7)
    yield "pair_rim", pair.as_wall(pair.wheel())
    yield "pair_bar", pair.as_wall(pair.key_pose())
    # Remove the near half of the hub and spindle to expose both barbs.
    clip = box(-55, -60, pair.key_p, 110, 120, 110)
    for name, obj in [
        ("rim", pair.wheel() - clip),
        (
            "shaft",
            (pair.spindle() - clip) ^ box(-55, -60, pair.key_p - 11, 110, 120, 18),
        ),
        ("pin", pair.key_pose()),
    ]:
        yield "pin_" + name, pair.as_wall(obj, -pair.key_p)
    for width, t in sorted({(w, t) for _, w, t, _ in routes.supplies}):
        for part, obj in supply.unit(width, t):
            yield f"reel{width}_{part}", obj


def run():
    data = pair_path.settings()
    data.update(x0=pair.shaft_at(), end=pair.end)
    work.mkdir(parents=True, exist_ok=True)
    (work / "pair.json").write_text(json.dumps(data))
    for name, obj in sources(data):
        a = obj.rotate((90, 0, 0)).to_mesh()
        mesh = t.Trimesh(a.vert_properties[:, :3], a.tri_verts)
        assert mesh.is_volume, name
        mesh.export(work / (name + ".stl"))


if __name__ == "__main__":
    run()
