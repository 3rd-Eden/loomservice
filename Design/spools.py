from geometry import *
from wall import MOUNTS


def arm():
    # x outward from panel, y up, z across arm
    m = read(Path(__file__).with_name("Arm_blank.stl"))
    q = C([[(3.2, -13.6), (10.1, -7), (12, -7), (12, 7), (10.1, 7), (3.2, 13.6)]])
    return (m + q.extrude(10)) - box(4.65, -20, 2.85, 3.5, 40, 4.3)


def pin():
    return C(
        [
            [
                (-1.35, -18),
                (1.35, -18),
                (1.85, -17.5),
                (1.85, 19),
                (4.5, 19),
                (4.5, 23),
                (-4.5, 23),
                (-4.5, 19),
                (-1.85, 19),
                (-1.85, -17.5),
            ]
        ]
    ).extrude(2.9)


def plate(w, test=False):
    X = w / 2 + 14
    m = soft([(-X, -19), (X, -19), (X, 19), (-X, 19)], 2).extrude(10)
    m += soft([(-X + 10, -44), (X - 10, -44), (X - 10, 44), (-X + 10, 44)], 3).extrude(
        10
    )
    # printable dovetail, flanks under 45 degrees from vertical
    q = (
        C([[(2.8, -14.53), (11, -6.69), (11, 6.69), (2.8, 14.53)]])
        .extrude(11.45)
        .rotate((0, -90, 0))
    )
    for s in [-1, 1]:
        m -= q.translate(((X + 1 if s == 1 else -X + 10.45), 0, 0))
        m -= box(s * (X - 5) - 2.15, -22, 4.65, 4.3, 44, 3.5)
    if test:
        return m ^ box(X - 11, -19, 0, 12, 38, 12)
    for x, _ in MOUNTS:
        for y in [31, -31]:
            dx = 0.65 if x > 0 or y < 0 else 0
            dy = 4.7 if y < 0 else 0
            cc = [
                cyl(2.7, 12, x + i * dx, y + j * dy, -1)
                for i in [-1, 1]
                for j in [-1, 1]
            ]
            m -= sum(cc, M()).hull()
    return m


def sector(profile, start, end):
    return M.revolve(C([profile]), 240, end - start).rotate((0, 0, start))


def ring(a, b, l, h):
    return [(a, l), (b, l), (b, h), (a, h)]


def disc(r, h):
    m = lathe(
        [
            (5.8, 0),
            (r - 0.6, 0),
            (r, 0.6),
            (r, 1.55),
            (r - 0.45, 2),
            (5.4, 2),
            (5.4, 0.4),
        ]
    )
    if r >= 30:
        for i in range(6):
            m -= cyl((r - h) * 0.26, 4, (h + r) * 0.5, 0, -1).rotate((0, 0, i * 60))
            m -= cyl(2.1, 4, r - 5, 0, -1).rotate((0, 0, i * 60 + 30))
    return m


def barrel(r, h, w):
    # pocket profile measured from open end
    H = w + 2
    m = disc(r, h) + lathe(
        [
            (5.4, 1),
            (h, 1),
            (h, H),
            (10.05, H),
            (9.45, H - 0.45),
            (9.45, H - 13.1),
            (5.4, H - 13.1),
        ]
    )
    for i in [0, 120, 240]:
        entry = sector(ring(9, 11.98, H - 12.1, H + 1), i - 13, i + 13)
        track = sector(
            [
                (9, H - 12.1),
                (11.5, H - 12.1),
                (11.5, H - 9.32),
                (9.42, H - 7.11),
                (9, H - 7.11),
            ],
            i - 51,
            i + 13,
        )
        bump = cyl(1.36, 3.57, 10.55, 0, H - 12.05).rotate((0, 0, i - 40))
        m -= entry + track + bump
    return m


# replacement cap, flange leaf aligned to slot on standard drum
def bearing():
    a = lathe(
        [(5.8, 0), (49.4, 0), (50, 0.6), (50, 1.55), (49.55, 2), (5.4, 2), (5.4, 0.4)]
    )
    for i in range(6):
        if i != 5:
            a -= cyl(7.28, 4, 36, 0, -1).rotate((0, 0, i * 60))
        a -= cyl(2.1, 4, 45, 0, -1).rotate((0, 0, i * 60 + 30))
    a += lathe(
        [
            (5.4, 1),
            (9.25, 1),
            (9.25, 14.25),
            (9, 14.5),
            (7.45, 14.5),
            (7.45, 3.6),
            (5.4, 3.6),
        ]
    )
    for i in range(0, 360, 120):
        a += sector(
            [(8.6, 9.1), (9.22, 9.1), (11.1, 11.1), (11.1, 13.5), (8.6, 13.5)],
            i - 10,
            i + 10,
        )
    return a


def radial(m):
    return m.rotate((0, 0, -40))


def springcap(lift=0):
    # root near 38, release via bevel at leaf side
    a = bearing()
    slot = box(9.54, -4.75, -1, 28.46, 9.5, 4)
    for y in [-4.25, 4.25]:
        slot += cyl(1.37, 4, 38, y, -1)
    slot += (
        soft([(12.4, 3), (20.3, 3), (20.3, 8.6), (12.4, 8.6)], 1.7)
        .extrude(4)
        .translate((0, 0, -1))
    )
    a -= radial(slot)
    leaf = soft([(10.19, -3.3), (39, -3.3), (39, 3.3), (10.19, 3.3)], 0.6).extrude(2)
    # undercut on bed side of the tongue to admit the release tool
    ramp = C([[(1.64, 2.1), (3.8, 0.22), (3.8, 2.1)]]).extrude(7)
    # angled cut on inner face z=2, prints as a narrowing edge
    leaf -= ramp.rotate((90, 0, 90)).translate((12.9, 0, 0))
    tooth = box(10.31, -2.08, 1.88, 1.24, 4.0, 1.64)
    # approx. lifted cantilever for sweep checks; print always at rest
    if lift:

        def flex(v):
            u = np.clip((38 - v[0]) / 27, 0, 1.1)
            return (v[0], v[1], v[2] - lift * u * u * (3 - u) / 2)

        test = (leaf + tooth).refine_to_length(0.8).warp(flex)
        return a + radial(test)
    return a + radial(leaf + tooth)


# Friction-only clip for previously printed smooth drums.
def point(a, d):
    return (np.cos(np.radians(a)) * d, np.sin(np.radians(a)) * d)


# Angles in the print plane. Feed from the open tip toward the fixed end.
CLIP_TIP = 116.0


def clip44():
    ri = 21.3
    b = 23.85
    # Preserve 244 degrees of wrap.
    band = sector(ring(ri, b, 0, 14), -74, 170)
    for a in [-74, 170]:
        band += cyl(1.275, 14, *point(a, (ri + b) / 2))

    def gap(t):
        if t < 24:
            return 0.52 + (3.65 - 0.52) * (1 + np.cos(np.pi * t / 24)) / 2
        return 0.52 + (1.6 - 0.52) * (1 - np.cos(np.pi * (t - 24) / 50)) / 2

    aa = np.linspace(0, 74, 150)
    th = 2.0
    leaf = C(
        [
            [point(-34 - t, b + gap(t)) for t in aa]
            + [point(-34 - t, b + gap(t) + th) for t in aa[::-1]]
        ]
    )
    leaf += C.circle(th / 2, 64).translate(point(-34, b + gap(0) + th / 2))
    leaf += C(
        [
            [
                point(-a, d)
                for a, d in [
                    (103, 23.2),
                    (104, b + gap(84) + th),
                    (108, b + gap(84) + th),
                    (116, 24.3),
                    (116, 23.2),
                ]
            ][::-1]
        ]
    )
    leaf = leaf.rotate(CLIP_TIP + 34)
    q = (
        (band.slice(6) + leaf)
        .offset(0.24, quality=64)
        .offset(-0.24, quality=64)
        .offset(-0.35, quality=64)
        .offset(0.35, quality=64)
        .simplify(0.009)
    )
    band = q.extrude(14)
    return band


def mounted(cl):
    def bend(v):
        x, y, z = v
        r = np.hypot(x, y)
        a = np.arctan2(y, x) * 22.575 / 23.275
        return ((r + 0.72) * np.cos(a), (r + 0.72) * np.sin(a), z)

    return cl.refine_to_length(1).warp(bend).rotate((180, 0, 0)).translate((0, 0, 16))


p = C(
    [
        [
            (1.97, 1.98),
            (1.97, 1.87),
            (3.52, 0.62),
            (3.52, -21),
            (1, -24),
            (1, -31),
            (9, -31),
            (9, -24),
            (6.1, -21),
            (6.1, 1.98),
        ]
    ]
)
tool = p.extrude(4.5)
