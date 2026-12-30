"""Use the Blender environment after running draw_tape_parts.py."""

from draw import *

for lamp in list(S.objects):
    if lamp.type == "LIGHT":
        b.data.objects.remove(lamp, do_unlink=True)
light((-265, -290, 390), (-50, -45, 10), 325, 275, 2.4, (1, 0.91, 0.83))
light((240, -260, 160), (-54, -44, 0), 270, 295, 2.1, (0.78, 0.9, 1))
light((105, -79, -190), (-30, -25, 0), 260, 65, 0.82, (1, 0.9, 0.7))
light((156, 140, 115), (-35, -60, 15), 215, 88, 1.3, (0.73, 0.9, 1))
S.render.threads_mode = "FIXED"
S.render.threads = 6
case = mat("housing", (0.105, 0.145, 0.186), 0.36, 0, 5)
pad = mat("cap", (1, 0.227, 0.006), 0.4, 0, 5)
key = mat("key", (0.013, 0.68, 0.48), 0.4, 0, 6)
core = mat("core", (0.48, 0.31, 0.16), 0.52, 0, 6)
strip = mat("roll", (0.035, 0.31, 0.95), 0.54, 0, 9)
proof = mat("gauge", (0.86, 0.95, 0.18), 0.38)
blade = mat("blade", (0.80, 0.87, 0.94), 0.29, 0.55)
stage = mat("backdrop", (0.038, 0.055, 0.076), 0.75)


def part(n, ma, x=0, z=0, d=0):
    return cad("press_" + n, ma, x, z, d)


def save(name, pos, aim, lens, w=1700, h=1020):
    view(name, pos, aim, lens, w, h, 18)
    clean()


if not wanted or "Feed" in wanted:
    panel(-44, 28, -19, 24)
    S.objects["panel"].location.z = -45
    for n, ma in [
        ("case", case),
        ("holder", case),
        ("roll", strip),
        ("paper", core),
        ("tray", orange),
        ("cover", pad),
        ("tab", key),
    ]:
        part(n, ma)
    for i in range(4):
        part("plug" + str(i), clip)
    for i in range(2):
        part("post" + str(i), clip)
    for i in range(13):
        b.ops.mesh.primitive_torus_add(
            major_radius=30.6 + i * 1.04,
            minor_radius=0.047,
            major_segments=168,
            minor_segments=6,
            location=(-137.6, -34, -44.2),
            rotation=(m.pi / 2, 0, 0),
        )
        put(b.context.object, strip)
    cube((-27.6, -24.5, 0.1), (220, 19, 0.2), strip, 0.05)
    save("PressFeed", (61, -490, 119), (-50, -36, -5), 55, 1800, 1090)

if not wanted or "Load" in wanted:
    cube((0, 60, 0), (1800, 5, 900), stage)
    part("open_tray", orange, -72, 0, -12)
    part("blank", proof, -72, 0, -12)
    part("open_cover", pad, 17, 0, -5.7)

    save("PressLoad", (288, -285, 125), (-29, -35, 37), 76, 1830, 925)

if not wanted or "Stroke" in wanted:
    cube((-80, 0, 0), (3, 640, 520), stage)
    for k, pose in enumerate(["ready", "down"]):
        d = (0.5 - k) * 99
        for n, ma in [
            ("section", case),
            ("pin", key),
            (pose, pad),
            ("edge" + pose, blade),
        ]:
            part(n, ma, d=d)
        cube((1, -24.5 - d, 0.12), (6, 19, 0.24), strip)
    save("PressStroke", (357, -38, 37), (0, -40, 19), 57, 1840, 1000)

if not wanted or "Key" in wanted:
    cube((0, 48, 0), (1800, 5, 900), stage)
    part("case", case)
    part("tray", orange)
    part("cover", pad)
    part("tab", key, -42)
    save("PressKey", (-172, -236, 118), (-11, -43, 21), 55, 1650, 1190)

if not wanted or "Tail" in wanted:
    panel(-21, 17, -14, 19)
    S.objects["panel"].location.z = -45
    part("case", case)
    part("tray", orange)
    part("cover", pad)
    part("tab", key)
    for i in range(4):
        part("plug" + str(i), clip)
    cube((-70.45, -24.5, 0.1), (140, 19, 0.2), strip, 0.05)
    save("PressTail", (-163, -192, 57), (-20, -40, 12), 69, 1650, 1070)
