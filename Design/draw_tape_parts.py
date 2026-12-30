"""Export the fitted tape cutter, the service view and a cut section."""

from tape_press import *

work = Path(__file__).resolve().parents[1] / ".venv/figures"


def installed():
    for k, (x, y, dx, dy) in enumerate(MOUNTS):
        yield "plug" + str(k), wall.plug.rotate((180, 0, 0)).translate((x, y, 13))
    yield "holder", wall.tape(19).translate(HOLDER)
    for k, (x, dx) in enumerate(wall.MOUNTS):
        yield "post" + str(k), wall.plug.rotate((180, 0, 0)).translate(
            (x, 24, 13)
        ).translate(HOLDER)
    yield "case", body()
    yield "tab", latch()
    yield "tray", half(True, 0)
    yield "cover", half(False, 0)
    yield "blank", gauge()
    yield "open_tray", half(True)
    yield "open_cover", half(False)
    # Remove the right side, looking along the tape from the outlet.
    trim = box(-0.02, -40, -1, 50, 140, 100)
    yield "section", body() - trim
    yield "pin", latch() - trim
    for name, p in (("ready", 0), ("down", STROKE)):
        yield name, half(True, p)
        yield "edge" + name, gauge(0.65, 0.35 if p else -0.17, holes=False).translate(
            (0, -p, 0)
        )
    # Width 19, radius 44.2 over a 56 mm clear core on a 14 mm post.
    for name, outer, inner in [("paper", 30, 28), ("roll", 44.2, 30)]:
        yield name, (cyl(outer, 19) - cyl(inner, 21, z=-1)).translate(
            (HOLDER[0], -44.2, 15)
        )


if __name__ == "__main__":
    work.mkdir(parents=True, exist_ok=True)
    for name, m in installed():
        a = m.rotate((90, 0, 0)).to_mesh()
        mesh = t.Trimesh(a.vert_properties[:, :3], a.tri_verts)
        assert mesh.is_volume, name
        mesh.export(work / ("press_" + name + ".stl"))
