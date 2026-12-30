"""Generate actual assembled and sectioned cutter meshes for Blender."""

from pull_cut import *

work = Path(__file__).resolve().parents[1] / ".venv/figures"


def web(mode, start=14, width=19):
    # The long strip is taut. The blade edge is slightly lower at the front.
    def path(z):
        edge = -0.70 - (z - 9.55) * SA / CA
        if mode == "flat":
            return [(-137.6, 0.65), (66, 0.65)]
        points = [(-137.6, 0), (PAD_EDGE, 0), (-0.45, edge)]
        if mode == "tail":
            return points
        return points + [(70, edge - 0.82 * 70.45)]

    xz = path(start)
    a = (
        contour(xz + [(x, y + 0.24) for x, y in reversed(xz)])
        .extrude(width)
        .translate((0, 0, start))
    )

    def rake(p):
        x, y, z = p
        if mode != "flat" and x > -1:
            y -= (z - start) * SA / CA
        return x, y, z

    return a.warp(rake)


def parked():
    # A severed strip. The adhesive follows the angled rest, then the
    # free end curves down. The highest point is clear of the blade.
    angle = np.arctan(SLOPE)
    x = REST_RIGHT
    y = rest_y(x)
    r = 12
    center = (x - r * np.sin(angle), y - r * np.cos(angle))

    def path(t):
        curve = [
            (center[0] + (r + t) * np.sin(a), center[1] + (r + t) * np.cos(a))
            for a in np.linspace(angle, np.pi / 2, 24)
        ]
        return (
            [(29 + t * np.sin(angle), rest_y(29) + t * np.cos(angle))]
            + curve
            + [(curve[-1][0], -100)]
        )

    path2d = path(0) + path(0.25)[::-1]
    return contour(path2d).extrude(19).translate((0, 0, 14))


def ready(width, x, length):
    # A strip on the flat 10 mm high front face. Let the bottom curl away.
    section = [
        (0, 32),
        (-11, 32),
        (-length * 0.6, 33),
        (-length * 0.85, 34.4),
        (-length, 37),
    ]
    points = [(z, y) for y, z in section]
    return solid(
        contour(points + [(z + 0.27, y) for z, y in reversed(points)]),
        x - width / 2,
        x + width / 2,
    )


def sources():
    for k, (x, y, dx, dy) in enumerate(MOUNTS):
        yield "plug" + str(k), wall.plug.rotate((180, 0, 0)).translate((x, y, 13))
    yield "holder", wall.tape(19).translate(press.HOLDER)
    for k, (x, dx) in enumerate(wall.MOUNTS):
        yield "post" + str(k), wall.plug.rotate((180, 0, 0)).translate(
            (x, 24, 13)
        ).translate(press.HOLDER)
    for name, outer, inner in [("paper", 30, 28), ("roll", 44.2, 30)]:
        yield name, (cyl(outer, 19) - cyl(inner, 21, z=-1)).translate(
            (press.HOLDER[0], -44.2, 14)
        )
    yield "parked", parked()
    yield "rack", rack()
    for i, (x, dx) in enumerate(wall.MOUNTS):
        yield "rackpin" + str(i), wall.plug.rotate((180, 0, 0)).translate((x, 11, 13))
    for i, (x, width, length) in enumerate(zip(RACK_PADS, (19, 10, 5), (75, 56, 66))):
        yield "ready" + str(i), ready(width, x, length)
    # Clip only the illustration. The two sides of the comparison have
    # identical scale and show a small bevel on the reference steel blade.
    clip = box(-23, -61, 20, 46, 85, 4)
    for name, m in [
        ("case", guard()),
        ("tray", cheek(True)),
        ("cover", cheek(False)),
        ("key", key()),
        ("blank", blade()),
        ("steel", blade(0.65, holes=False)),
        ("flat", web("flat")),
        ("cut", web("cut")),
        ("tail", web("tail")),
    ]:
        yield name, m
        if name in ("steel", "cut", "flat", "case", "tray", "cover"):
            section = m ^ clip
            if name == "steel":
                cut = contour(
                    [
                        (-0.45, 0),
                        (-0.775, -1.7),
                        (-0.775, -28),
                        (-0.125, -28),
                        (-0.125, -1.7),
                    ]
                ).extrude(80)
                section ^= cut.rotate((1.6, 0, 0)).translate((0, -0.7, 9.55))
            yield name + "_slice", section


if __name__ == "__main__":
    work.mkdir(parents=True, exist_ok=True)
    for name, m in sources():
        a = m.rotate((90, 0, 0)).to_mesh()
        mesh = t.Trimesh(a.vert_properties[:, :3], a.tri_verts)
        assert mesh.is_volume, name
        mesh.export(work / ("pull_" + name + ".stl"))
