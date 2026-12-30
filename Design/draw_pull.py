"""Use the Blender environment after running draw_pull_parts.py."""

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
    return cad("pull_" + n, ma, x, z, d)


def save(name, pos, aim, lens, w=1700, h=1020):
    view(name, pos, aim, lens, w, h, 9)
    clean()


def installed(mode):
    panel(-44, 28, -19, 24)
    S.objects["panel"].location.z = -45
    for n, ma in [
        ("case", case),
        ("holder", case),
        ("roll", strip),
        ("paper", core),
        ("tray", orange),
        ("cover", pad),
        ("key", key),
        ("steel", blade),
        (mode, strip),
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
            location=(-137.6, -33, -44.2),
            rotation=(m.pi / 2, 0, 0),
        )
        put(b.context.object, strip)


if not wanted or "Feed" in wanted:
    installed("cut")
    save("PullFeed", (122, -435, 61), (-50, -36, -30), 56, 1830, 990)

if not wanted or "Tail" in wanted:
    installed("tail")
    save("PullTail", (-146, -197, 60), (-32, -37, -16), 59, 1660, 1050)

if not wanted or "Entry" in wanted:
    installed("flat")
    save("PullEntry", (36, -197, 7), (-2, -59, -6), 66, 1710, 990)

if not wanted or "Park" in wanted:
    installed("tail")
    part("parked", strip)
    save("PullPark", (162, -318, 44), (8, -40, -44), 56, 1790, 1150)

if not wanted or "Rack" in wanted:
    panel(-21, 25, -20, 16)
    S.objects["panel"].location.z = -9
    for name, ma in [
        ("rack", case),
        ("rackpin0", clip),
        ("rackpin1", clip),
        ("ready0", strip),
        ("ready1", paper),
        ("ready2", orange),
    ]:
        part(name, ma)
    save("PullRack", (89, -212, 35), (0, -23, -25), 48, 1580, 1120)

if not wanted or "Load" in wanted:
    cube((0, 80, 0), (1800, 5, 900), stage)
    part("tray", orange, -64, 0, -12)
    part("blank", proof, -64, 0, -12)
    part("cover", pad, 35, 0, -5.7)
    save("PullLoad", (300, -285, 125), (-14, -32, -15), 68, 1790, 805)

if not wanted or "Key" in wanted:
    cube((0, 80, 0), (1800, 5, 900), stage)
    part("case", case)
    part("tray", orange)
    part("cover", pad)
    part("key", key, -55)
    save("PullKey", (-172, -205, -111), (-19, -38, -25), 56, 1680, 1100)

if not wanted or "Path" in wanted:
    cube((0, 60, 0), (950, 3, 600), stage)
    for i, pose in enumerate(["flat", "cut"]):
        delta = (i - 0.5) * 53
        for n, ma in [
            ("case", case),
            ("tray", orange),
            ("cover", pad),
            ("steel", blade),
            (pose, strip),
        ]:
            part(n + "_slice", ma, delta)
    cam.type = "ORTHO"
    cam.ortho_scale = 105
    save("PullPath", (0, -266, -5.3), (0, -24, -5.3), 73, 1920, 708)
