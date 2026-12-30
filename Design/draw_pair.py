"""Wire twister. Run draw_pair_parts with the CAD environment first."""

from draw import *
import json
import pair_path

# Keep the fill away from the work surface. Let the jacket colours stand out.
for lamp in list(S.objects):
    if lamp.type == "LIGHT":
        b.data.objects.remove(lamp, do_unlink=True)
light((-440, -380, 460), (-110, -65, 0), 460, 240, 3.8, (1, 0.91, 0.80))
light((413, -315, 160), (-80, -75, 0), 300, 350, 2.7, (0.75, 0.9, 1))
light((0, -305, 135), (-50, -45, -52), 670, 38, 1.05, (1, 0.97, 0.94))
light((-280, -310, -160), (-90, -30, 20), 365, 280, 1.15, (0.78, 0.85, 1))
wall.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.56
data = json.loads((work / "pair.json").read_text())
S.render.threads_mode = "FIXED"
S.render.threads = 6
slate = mat("bearing", (0.233, 0.304, 0.389), 0.36, 0, 5)
citron = mat("cross pin", (0.67, 0.87, 0.146), 0.39, 0, 5)
aqua = mat("hand wheel", (0.016, 0.365, 0.327), 0.345, 0, 5)
keycap = mat("park", (0.013, 0.275, 0.826), 0.38, 0, 5)
jacket = mat("yellow", (0.975, 0.659, 0.014), 0.31)
azure = mat("blue", (0.025, 0.411, 0.98), 0.32)


def rotating(n, ma, x, turns, dz=0):
    o = cad("pair_" + n, ma)
    tr = Matrix.Translation
    o.matrix_world = (
        tr((x, -data["axis"], dz))
        @ Matrix.Rotation(2 * m.pi * turns, 4, "X")
        @ tr((0, data["axis"], 0))
    )
    return o


def attach(
    turns=0, mode="roll", fixed=True, driven=True, locked=False, lift=0, labels=False
):
    if fixed:
        mount(data["anchor"])
        cad("pair_anchor_" + mode, orange, data["anchor"])
    if driven:
        delta = pair_path.dimensions(data, turns)[3]
        x = data["x0"] - data["start"] - delta
        mount()
        cad("pair_seat", slate)
        cad("pair_cap", keycap, dz=0 if locked else data["stroke"])
        rotating("spindle_" + mode, orange, x, turns)
        rotating("rim", aqua, x, turns)
        rotating("bar", citron, x, turns)
    if mode != "free":
        for points, ma in zip(pair_path.paths(data, turns, lift), (jacket, azure)):
            tube(points[:, [0, 2, 1]] * [1, -1, 1], data["jacket"] / 2, ma)
        if labels:
            for x in [data["left"] + 21, data["right"] - delta - 21]:
                cyl((x, -data["axis"], 0), 2.52, 10, tape)


def request(n):
    return not wanted or n in wanted


if request("Winding"):
    panel(-95, 45, -34, 32)
    attach(10.125)
    view("Winding", (528, -815, 240), (-118, -74, 0), 73, 2070, 886, 12)
    clean()
if request("Crank"):
    panel(-91, 38, -78, 33)
    attach(10.125, fixed=False)
    view("Crank", (261, -311, 137), (24, -78, 2), 50, 1530, 1080, 12)
    clean()
if request("Feed"):
    panel(-115, -14, -46, 24)
    attach(0, "out", driven=False, locked=True, lift=12)
    view("Feed", (-176, -180, 44), (-344, -57, 0), 62, 1560, 1090, 12)
    clean()
if request("Lock"):
    panel(-35, 52, -32, 23)
    attach(10, fixed=False, locked=True, labels=True)
    view("Lock", (-154, -335, 90), (-2, -85, 8), 50, 1570, 1060, 12)
    clean()
if request("Fit"):
    panel(-57, 42, -30, 29)
    x = -164
    rotating("spindle_free", orange, x, 0)
    cad("pair_seat", slate)
    cad("pair_cap", keycap, dz=45)
    mount()
    rotating("rim", aqua, -55, 0)
    rotating("bar", citron, -55, 0, dz=50)
    view("Fit", (117, -485, 178), (-31, -73, 18), 48, 1810, 1000, 12)
    clean()

if request("Pin"):
    # Look into the pin hole along the shaft. Keep the cross-pin whole.
    cad("pin_rim", aqua)
    cad("pin_shaft", orange)
    cad("pin_pin", citron)
    cube((-188, -20, 0), (5, 850, 560), cab)
    view("Pin", (145, -118, 23), (-3, -81, 1), 66, 1560, 1090, 16)
    clean()
if request("Pairbench"):
    panel(-119, 76, -26, 62)
    nxt = set(S.objects)
    stores()
    for part in set(S.objects) - nxt:
        part.location.x -= 42 * r.P
    cube((100, -357, -163), (2200, 726, 42), wood, 3)
    cube((100, -4.5, -133), (2200, 15, 20), cab, 2)
    cube((100, -6.5, -123.3), (2200, 10, 1.9), steel, 0.4)
    attach(10, locked=True)
    view("Pairbench", (125, -1100, 348), (-121, -65, 106), 53, 2100, 1430, 14)
    clean()
