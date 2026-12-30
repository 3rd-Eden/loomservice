from geometry import *

MOUNTS = ((-8.35, 0), (8.85, 0.65))
g = 1.2
j = 13 + g - 0.04
r = 2.55
m = lathe(
    [
        (0, 0),
        (5, 0),
        (5.7, 0.7),
        (5.7, 3),
        (r, 3),
        (r, j),
        (2.98, j + 0.35),
        (2.98, j + 0.85),
        (1.72, j + 2.35),
        (0, j + 2.35),
    ]
)
base = 5.85
prof = [
    (0.30, base),
    (0.30, 11.5),
    (0.47, j + 0.35),
    (0.47, j + 0.85),
    (0.54, j + 2.35),
    (0.54, 19),
]
slit = C([prof + [(-x, y) for x, y in reversed(prof)]]).extrude(8).rotate(
    (90, 0, 0)
).translate((0, 4, 0)) + cyl(0.30, 8).rotate((90, 0, 0)).translate((0, 4, base))
plug = m - slit - slit.rotate((0, 0, 90))
plate = soft([(-18, -20), (18, -20), (18, 29), (-18, 29)], 3).extrude(10)
for x, dx in MOUNTS:
    plate -= (cyl(2.7, 12, x - dx, 20, -1) + cyl(2.7, 12, x + dx, 20, -1)).hull()
groove = contour([(2.8, -14.53), (11, -6.69), (11, 6.69), (2.8, 14.53)])
plate -= orient(groove.extrude(26.25), 19)
plate -= box(-2.15, -22, 4.65, 4.3, 55, 3.5)
key = contour(
    [
        (-1.25, -21.5),
        (1.25, -21.5),
        (1.85, -20.9),
        (1.85, 29),
        (6, 29),
        (6, 35),
        (5, 36),
        (-5, 36),
        (-6, 35),
        (-6, 29),
        (-1.85, 29),
        (-1.85, -20.9),
    ]
).extrude(2.9)


def guide(sw, sh):
    W = max(44, sw + 16)
    m = soft([(0, 0), (W, 0), (W, 48), (0, 48)], 2).extrude(12) + box(
        0, 0, 0, W, 10, 32
    )
    for local, dx in MOUNTS:
        x = W / 2 - local
        a = cyl(2.7, 12, x - dx, 0, 0)
        m -= (
            (a if dx == 0 else (a + a.translate((2 * dx, 0, 0))).hull())
            .rotate((-90, 0, 0))
            .translate((0, -1, 23))
        )
    hole = lathe(
        [
            (0, -1),
            (sh / 2 + 2, -1),
            (sh / 2, 1),
            (sh / 2, 11),
            (sh / 2 + 2, 13),
            (0, 13),
        ]
    )
    u = (sw - sh) / 2
    m -= (
        (hole.translate((u, 0, 0)) + hole.translate((-u, 0, 0)))
        .hull()
        .translate((W / 2, 26, 0))
    )
    # diagonal side entry
    a = W / 2 - u
    m -= (
        C([[(-2, 32), (a, 23.15), (a, 28.85), (-2, 38)]])
        .extrude(14)
        .translate((0, 0, -1))
    )
    return m


def tape(w):
    # vertical print axis points away from panel. Two accessible holes above shaft.
    m = soft([(-21, -16), (21, -16), (21, 36), (-21, 36)], 3).extrude(10)
    for x, dx in MOUNTS:
        m -= (cyl(2.7, 12, x - dx, 24, -1) + cyl(2.7, 12, x + dx, 24, -1)).hull()
    e = 17 + w
    m += lathe(
        [
            (0, 9),
            (14, 9),
            (14, 14),
            (7, 14),
            (7, e),
            (10, e + 3),
            (10, e + 6),
            (0, e + 6),
        ]
    )
    return m
