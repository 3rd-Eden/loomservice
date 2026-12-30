"""Scenes for the five studies and the two new bench tools. See README.md."""

from draw import *

S.render.threads_mode = "FIXED"
S.render.threads = 6


def shot(name, pos, aim, lens, wide=False):
    width, height = (1900, 980) if wide else (1560, 1040)
    view(name, pos, aim, lens, width, height, 12)
    clean()


def pair_stand(x):
    mount(x)
    cad("study_jaw", orange, x)


def splice():
    panel(-21, 22, -18, 19)
    copper = mat("strands", (0.94, 0.36, 0.12), 0.22, 0.76)
    for s, jacket in [(-1, colors[0]), (1, colors[1])]:
        pair_stand(s * 51.6)
        x = s * np.linspace(10.5, 170, 160)
        z = -0.04 - 19 * r.smooth(abs(x), 62, 162)
        tube(np.stack((x, x * 0 - 62, z), axis=1), 1.41, jacket)
        for k in range(7):
            x = s * np.linspace(2.4, 11.0, 50)
            a = k * m.pi / 3 + x * 0.26
            rad = 0.48 if k < 6 else 0
            tube(
                np.stack((x, -62 + rad * np.cos(a), -0.04 + rad * np.sin(a)), axis=1),
                0.226,
                copper,
            )
    cyl((-31, -62, -0.04), 2.72, 22, graph)
    cyl((-39, -62, -0.04), 2.79, 1.65, tape)
    shot("Splice", (66, -329, 82), (0, -51, 0), 58)


def twist():
    panel(-25, 30, -28, 22)
    pair_stand(-60.2)
    cad("study_paddle", teal, 73, 0, 62)
    for s, col in [(-1, colors[1]), (1, colors[2])]:
        x = np.linspace(-168, 142, 1001)
        u = np.clip((x + 44) / 99, 0, 1)
        a = (3.25 * 2 * m.pi) * u
        dist = 1.27 + 0.34 * (1 - r.smooth(x, -47, -26)) + 1.43 * r.smooth(x, 51, 67)
        z = (
            s * np.sin(a) * dist
            + 4 * s * r.smooth(x, 81, 114)
            - 0.16 * (1 - r.smooth(x, -47, -26))
        )
        z -= 13 * r.smooth(x, -78, -155) + 27 * r.smooth(x, 83, 145)
        tube(np.stack((x, -62 + s * dist * np.cos(a), z), axis=1), 1.235, col)
    shot("Twist", (-101, -339, 99), (5, -54, -2), 54)


def portal():
    panel(-38, 41, -29, 21)
    mount()
    cad("study_gate", orange)
    cad("study_lip", graph)
    x = np.linspace(-185, 190, 420)
    z = -7.6 + 29 * r.smooth(x, -37, -139) - 26 * r.smooth(x, 33, 133)
    braid_cover(r.path(x, z, 62), 7.15, [(-33, 11), (22, 9)])
    shot("Portal", (-200, -225, 69), (5, -47, -3), 72)


def parking():
    panel(-36, 38, -27, 24)
    reach = 77.4
    for side in (-1, 1):
        mount(side * reach)
        cad("study_horn", orange, side * reach)
    for d, dh, col in [
        (1.26, 0, colors[3]),
        (-0.64, 1.08, colors[4]),
        (-0.64, -1.08, colors[0]),
    ]:
        rad = 33.5 + d
        pieces = []

        def arc(sign, t0, t1):
            t = np.linspace(t0, t1, 95)
            pieces.append(
                np.stack((sign * reach + rad * np.cos(t), rad * np.sin(t)), axis=1)
            )

        def straight(sign):
            x = np.linspace(-sign * reach, sign * reach, 84)
            pieces.append(np.stack((x, x * 0 + sign * rad), axis=1))

        arc(-1, m.pi, m.pi / 2)
        for i in range(5):
            straight(1)
            if i < 4:
                arc(1, m.pi / 2, -m.pi / 2)
                straight(-1)
                arc(-1, -m.pi / 2, -3 * m.pi / 2)
            else:
                arc(1, m.pi / 2, 0)
        x, z = np.vstack([q[:-1] for q in pieces] + [pieces[-1][-1:]]).T
        y = -56 - dh - np.linspace(0, 39, len(x))
        h = np.linspace(0, 1, 80)[1:]
        a = r.path(x[0] + 12 * h**2, y[0] - 12 * h**2, -150 * h)
        e = r.path(x[-1] - 24 * h**2, y[-1] - 15 * h**2, -150 * h)
        tube(np.vstack((a[::-1], r.path(x, y, z), e)), 1.02, col)
    shot("Parking", (188, -585, 178), (0, -58, -13), 64)


def clocking():
    panel(-35, 58, -37, 24)
    mount()
    cad("study_dial", orange)
    cad("study_inner", graph)

    def mark(a, wr, h, radius, ma, x=-7.15):
        ang = m.radians(a)
        o = cube(
            (x, -62 - radius * m.cos(ang), radius * m.sin(ang)), (0.38, h, wr), ma, 0.14
        )
        o.rotation_euler.x = -ang

    for a in range(30, 331, 10):
        mark(
            a,
            1.05 if a % 30 == 0 else 0.58,
            7.3 if a % 30 == 0 else 3.8,
            24.5 if a % 30 == 0 else 26.4,
            graph,
        )
    mark(60, 3.55, 11.2, 22.3, teal, -7.47)
    mark(60, 0.7, 10.5, 22.1, paper, -7.69)
    before = set(S.objects)
    connector(18.19, 30.94, 22.63, x=-24, z=6.905)
    for a in range(2):
        for j in range(3):
            xx = np.linspace(-7.6, 130, 180)
            t = r.smooth(xx, 2, 38)
            tube(
                r.path(
                    xx,
                    -62 - (1 - t) * ((j - 1) * 5.25 - 1.6) - t * (j - 1) * 2.65,
                    (a - 0.5) * (5.7 - 3 * t),
                ),
                1.24,
                colors[3 * a + j],
            )
    turn = (
        Matrix.Translation((0, -62, 0))
        @ Matrix.Rotation(m.radians(-60), 4, "X")
        @ Matrix.Translation((0, 62, 0))
    )
    b.context.view_layer.update()
    for o in set(S.objects) - before:
        o.matrix_world = turn @ o.matrix_world
    xx = np.linspace(31, 350, 240)
    braid_cover(r.path(xx, 0, 62), 5.2, [(31, 7)])
    shot("Clock", (-232, -164, 69), (-4, -55, 1.3), 80)


scenes = {
    "Splice": splice,
    "Twist": twist,
    "Portal": portal,
    "Parking": parking,
    "Clock": clocking,
}

import hold_path as paths


def branch_scene():
    panel(-38, 53, -38, 30)
    for n, (x, z, d) in zip("abc", paths.stations):
        mount(x, z)
        cad("hold_" + n, orange, x, z)
    for line, c in paths.jackets():
        tube(
            np.stack((line[:, 0], -line[:, 2], line[:, 1]), axis=1),
            paths.rad,
            colors[c],
        )
    for line, rad, t in paths.runs():
        braid_cover(line, rad, [])
        for off, wide, extra, ma in [(0, 9, 0.17, black), (5.5, 1.9, 0.26, tape)]:
            selected = line[(line[:, 0] >= t + off) & (line[:, 0] <= t + off + wide)]
            tube(
                np.stack((selected[:, 0], -selected[:, 2], selected[:, 1]), axis=1),
                rad + extra,
                ma,
            )
    shot("Junction", (239, -573, 232), (16, -58, 23), 72, True)


def hold_scene(opened):
    panel(-37, 73, -41, 25)
    mount()
    cad("lifted" if opened else "hold_a", orange)
    u = paths.wire_z + (22 if opened else 0)
    x = np.linspace(-150, 270, 360)
    y = paths.release(10.0, u)
    braid_cover(r.path(x, y, u), 5, [(-27, 8)])
    shot("Lift" if opened else "Seat", (-197, -154, 64), (0, -51, 6), 67)


def braid_scene(fed=False, free=False):
    ground = mat("slate", (0.042, 0.065, 0.078), 0.6, 0.02, 3)
    cube((0, 0, -14.75), (630, 680, 12), ground, 1)
    for k in range(7):
        a = k * m.pi / 3
        y, z = (2.87 * m.cos(a), 2.87 * m.sin(a)) if k < 6 else (0, 0)
        x = np.linspace(-115, -4.5 if free else -1.72, 175)
        t = 0 if free else r.smooth(x, -25, -76)
        tube(
            r.path(x, y + (k - 3.1) * 1.8 * t, z + (1.15 * m.sin(a * 2.7) - 0.9) * t),
            1.265,
            colors[[0, 1, 3, 2, 4, 0, 1][k]],
        )
    tool = cad("braid_Large", orange, 4 if free else -22, 0, 0)
    tool.rotation_euler.x = 0.68
    if not fed and not free:
        small = cad("braid_Small", orange, -27, -5.15, 21)
        small.rotation_euler.x = 0.58
        small.rotation_euler.z = -0.12
    nylon = mat("steel blue", (0.065, 0.086, 0.102), 0.4, 0.08, 4)
    for s in (-1, 1):
        for j in range(20):
            x = (
                np.linspace(-106, -24, 460)
                if free
                else np.linspace(-13 if fed else 18, 100, 460)
            )
            d = 5.0 if free else 7.98 - 2.95 * r.smooth(x, 20, 65)
            if fed:
                d = 7.98 - 2.85 * r.smooth(x, 2, 20)
                nose = 7.2 * np.sqrt(1 - np.clip((x + 0.5) / 14.5, 0, 1) ** 2)
                d = np.maximum(d, nose + 0.74)
            t = s * (x - 13) * 0.162 + 2 * m.pi * j / 20
            d = d + s * 0.14 * np.sin(20 * (x - 13) * 0.162)
            tube(
                r.path(x, np.sin(t) * d, np.cos(t) * d), 0.54, nylon if j % 3 else graph
            )
    shot(
        "Free" if free else ("Sleeve" if fed else "Noses"),
        (-49, -143, 101) if free else (52, -143, 101),
        (3, -2, -1) if free else (-4, -3, -1),
        64,
        True,
    )


scenes.update(
    {
        "Junction": branch_scene,
        "Lift": lambda: hold_scene(True),
        "Seat": lambda: hold_scene(False),
        "Noses": braid_scene,
        "Free": lambda: braid_scene(free=True),
        "Sleeve": lambda: braid_scene(True),
    }
)

if __name__ == "__main__":
    for n, fn in scenes.items():
        if not wanted or n in wanted:
            fn()
