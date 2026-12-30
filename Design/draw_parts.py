"""Export the actual assembly, not bed-oriented STL bounding boxes."""

from pathlib import Path
import fit as f
import routes
from geometry import box, orient, t
import loom
import clamp as c
import supply
import hold, braid, study

work = Path(__file__).resolve().parents[1] / ".venv/figures"


def new_tools():
    yield "hold", orient(hold.head())
    yield "lifted", orient(hold.head(hold.open_angle, True))
    for label, (_, _, diameter) in zip("abc", hold.stations):
        yield "hold_" + label, orient(hold.head(hold.fitted(diameter)))
    for size in braid.sizes:
        yield "braid_" + size, braid.guide(size).rotate((0, 90, 0)).rotate((180, 0, 0))
    yield from study.mockups()


def models():
    yield from zip(("base", "key", "left", "right"), f.wall_parts)
    yield from zip(("hub", "washer", "keeper"), f.fixed)
    yield from new_tools()
    yield "frame", c.frame
    yield "rigid", c.rigid
    yield "leaf", c.leaf(1.3)
    yield "retracted", c.leaf(4.3)
    yield "cut_top", c.rigid ^ box(0, 20, 0, 20, 50, 80)
    yield "jaw_top", c.rigid ^ box(-18, 20, 0, 36, 50, 80)
    for name, g in [
        ("example", routes.gap),
        ("load", 27),
        ("open", 40),
        ("dt2", 15.01),
        ("dt12", 40.56),
        ("dtp4", 22.05),
    ]:
        yield "wheel_" + name, f.screw(g)
        yield "pad_" + name, f.pad(g)
    yield "pad_cut", f.pad(27) ^ box(0, -5, 0, 15, 50, 88)
    yield "foot", f.pad(27, 0, 0, 180)
    yield "comb", orient(loom.comb())
    yield "branch", orient(loom.branch())
    yield "former", loom.former()
    for w, t in sorted({(w, t) for _, w, t, _ in routes.supplies}):
        for part, solid in supply.unit(w, t):
            yield f"reel{w}_{part}", solid
    yield "button", f.screw(27) ^ box(-10, 10, 50, 20, 18, 24)


def run():
    work.mkdir(parents=True, exist_ok=True)
    for n, m in models():
        a = m.rotate((90, 0, 0)).to_mesh()
        mesh = t.Trimesh(a.vert_properties[:, :3], a.tri_verts)
        assert mesh.is_volume, n
        mesh.export(work / (n + ".stl"))


if __name__ == "__main__":
    run()
