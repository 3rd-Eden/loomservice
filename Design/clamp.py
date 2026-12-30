from geometry import *

stem = contour(
    [
        (3.2, -13.6),
        (10.1, -7),
        (12, -7),
        (20, -11),
        (22, -11),
        (22, 11),
        (20, 11),
        (12, 7),
        (10.1, 7),
        (3.2, 13.6),
    ]
)


# RH screw pitch 3 mm, 1 mm radial teeth
def thread(L, clear=0):
    pts = []
    for i in range(96):
        u = i * 3 / 96
        a = u * 2 * np.pi / 3
        r = 5.2 + min(1, max(0, 1.25 - abs(u - 1.5))) + clear
        pts.append((r * np.cos(a), r * np.sin(a)))
    return contour(pts).extrude(L, round(L * 16) - 1, 120 * L)


# Keep the separate square nut and sleeve solely for the legacy repair.
# The screw axis is horizontal on the bed. The bore roof faces -X in
# assembly coordinates. A short bridge joins the two 45 degree flanks.
def female_bore():
    helix = thread(15, 0.34).translate((0, 0, -1.5))
    entry = lathe(
        [(0, -1), (7.94, -1), (5.45, 1.49), (5.45, 10.51), (7.94, 13), (0, 13)]
    )
    vault = (
        contour([(-7.8, -1.64), (-3.15, -6.29), (0, 0), (-3.15, 6.29), (-7.8, 1.64)])
        .extrude(14)
        .translate((0, 0, -1))
    )
    return (helix + entry + vault).rotate((90, 0, 0)).translate((0, 59, 62))


nut = soft([(-9.8, -10), (9.8, -10), (9.8, 10), (-9.8, 10)], 1.8).extrude(12)
nut -= thread(15, 0.36).translate((0, 0, -1.5))
nut -= lathe([(0, -1), (7.7, -1), (5.4, 1.3), (5.4, 10.7), (7.7, 13), (0, 13)])
knob = bead(0, 0, 13.4)
for a in np.arange(16) * np.pi / 8:
    knob -= bead(14.4 * np.cos(a), 14.4 * np.sin(a), 1.85)
bolt = knob.extrude(8) + thread(60).translate((0, 0, 7.5))
bolt += lathe(
    [
        (0, 52),
        (5.15, 52),
        (5.15, 52.5),
        (4, 53.65),
        (4, 56.6),
        (5, 57.6),
        (5, 59),
        (4.5, 59.5),
        (0, 59.5),
    ]
).translate((0, 0, 15))
# The sleeve slides over the front of the upper arm with the nut seated.
# Its two bores line up with the screw. The screw pins the sleeve in place.
sleeve = soft([(-13, 35.25), (13, 35.25), (13, 62), (-13, 62)], 1.8)
sleeve -= rect(-10.36, 37.68, 10.36, 59.32)
sleeve = sleeve.extrude(19).translate((0, 0, 52.5))
sleeve -= cyl(7.05, 32).rotate((-90, 0, 0)).translate((0, 33, 62))

# Pad coordinates use the flat contact face as Z=0. The button end bears
# on the pocket floor. The clip under the upper rails only carries return load.
shoe = soft([(-10.8, -9), (10.8, -9), (10.8, 9), (-10.8, 9)], 1.6).extrude(10.5)
shoe -= cyl(5.36, 10, z=2.4)
shoe -= box(-8.1, -10, 5.86, 16.2, 20, 2.52)
shoe -= cyl(6.95, 4, z=8.35)


def pad_clip(spread=0):
    # Thin arms flex in the layer plane. The cross bar stops at the front face.
    p = soft([(-9.5, 9.12), (9.5, 9.12), (9.5, 11.8), (-9.5, 11.8)], 0.8)
    for s in (-1, 1):
        p += line(
            [
                (s * x, y)
                for x, y in [
                    (5.55, 9.7),
                    (5.4 + spread * 0.47, 1.3),
                    (5.04 + spread * 0.68, -1.7),
                    (4.38 + spread, -3.3),
                    (5.68 + spread, -6.2),
                ]
            ],
            0.87,
        )
    return roundin(p, 1.1).simplify(0.006).extrude(2.04)


latch = pad_clip()


# Flat underside on the bed. Slide the button sideways through two spring
# jaws. A fixed circular backstop and undercut carry the return load.
def toe_fingers(spread=0):
    # A cantilever on each side. The two vertical roots clear the fixed
    # heel. Only the ends acquire a lip, 1.08 mm over 1.09 mm of rise.
    arms = []
    for s in (-1, 1):
        path = [
            (6.7, -10.7, 0),
            (6.7, -6.8, 0),
            (6.34, -3.85, 0.45),
            (6.14, -1.7, 1.08),
            (6.14, 0.42, 1.08),
            (5.19, 3.98, 1.08),
            (6.45, 7.15, 1.08),
        ]
        low = []
        top = []
        for x, y, shift in path:
            f = max(0, (y + 9.5) / 13.48)
            d = spread * (f * f * (3 - f) / 2 if f < 1 else 1 + 1.5 * (f - 1))
            low.append((s * (x + d), y))
            top.append((s * (x + d - shift), y))
        arm = line(low, 0.8).extrude(4.91) + line(top, 0.8).extrude(2.24).translate(
            (0, 0, 5.98)
        )
        for i in range(len(path) - 1):
            a = line(low[i : i + 2], 0.8).extrude(0.012).translate((0, 0, 4.90))
            b = line(top[i : i + 2], 0.8).extrude(0.012).translate((0, 0, 5.978))
            arm += M.batch_hull([a, b])
        arms.append(arm)
    return arms[0] + arms[1]


def toe_back():
    heel = soft([(-7.5, -12.2), (7.5, -12.2), (7.5, -9.6), (-7.5, -9.6)], 1.2)
    rear = soft([(-4.42, -11), (4.42, -11), (4.42, -3.5), (-4.42, -3.5)], 0.8)
    foot = soft(
        [
            (-4.37, -9.5),
            (4.37, -9.5),
            (4.37, -0.3),
            (3.36, 3.92),
            (4.34, 7.95),
            (-4.34, 7.95),
            (-3.36, 3.92),
            (-4.37, -0.3),
        ],
        1,
    )
    shoulder = roundin(heel + rear, 0.7)
    a = roundin(shoulder + foot, 0.7).extrude(2.4) + shoulder.extrude(8.22)
    a -= lathe([(0, 2.4), (5.34, 2.4), (5.34, 4.89), (4.26, 5.97), (4.26, 10), (0, 10)])
    return a


def click_pad(spread=0):
    m = toe_back() + toe_fingers(spread)
    # Round off the root of each relief slot. The vertical section is
    # identical through the full height at the two cantilever roots.
    root = m.slice(3.2) ^ rect(-10, -13, 10, -8.6)
    # Limit the union to the inside corners. A second outline over the
    # whole heel would leave coincident edges after STL rounding.
    patches = roundin(root, 0.64).simplify(0.004) ^ (
        rect(4.1, -10, 6.16, -8.61) + rect(-6.16, -10, -4.1, -8.61)
    )
    return m + patches.extrude(8.22)


hub = orient(stem.extrude(14) - box(4.65, -20, 4.85, 3.5, 40, 4.3))
hub += lathe([(0, 17), (5.4, 17), (9.9, 21.5), (9.9, 22), (0, 22)])
for i in range(4):
    a = np.radians(90 * i)
    hub += lathe(
        [(0, 21.6), (1.32, 21.6), (1.32, 23.55), (0.5, 24.4), (0, 24.4)]
    ).translate((7.95 * np.cos(a), 7.95 * np.sin(a), 0))
hub += lathe(
    [
        (0, 21.7),
        (5.55, 21.7),
        (5.55, 40.5),
        (4.4, 41.05),
        (4.4, 44.1),
        (5.14, 44.1),
        (5.55, 44.55),
        (5.55, 46),
        (5.2, 46.35),
        (0, 46.35),
    ]
)
shell = soft(
    [
        (22, -25),
        (76, -25),
        (76, -16),
        (39.1, -16),
        (39.1, 47),
        (76, 47),
        (76, 59),
        (22, 59),
    ],
    2.3,
)
shell = roundin(shell, 3.4)
# The keeper sweeps a radius of 12.59 mm relative to the pulled frame.
shell -= soft([(30.5, -13.65), (42, -13.65), (42, 41), (30.5, 41)], 1.9)
# Broad spring stop. Match the bent tail at about 3.4 mm of pull.
shell += contour([(29, -10.4), (30.89, -9), (31.45, -6), (30.4, -4.7), (29, -4.7)])
# build rear bearing and frame separate from flexible portion
rigid = orient(shell.extrude(20), 10) - cyl(5.82, 19, z=20)
rigid -= female_bore()
# Recessed ribbing indicates the solid pinch area. Do not squeeze the leaf.
for side in [-1, 1]:
    for depth in [24.5, 28]:
        grip = cyl(1.35, 22).rotate((-90, 0, 0)).translate((10.62 * side, 10.8, depth))
        rigid -= grip
for i in range(12):
    a = np.radians(i * 30)
    rigid -= lathe(
        [(0, 21), (1.84, 21), (1.84, 22), (1.55, 22.37), (1.55, 25.15), (0, 25.15)]
    ).translate((7.95 * np.cos(a), 7.95 * np.sin(a), 0))
# spring runs down from the fixed web, flexure and load path parallel to bed
spring = rect(37.25, -9, 39.1, 42) + bead(39, 0, 2.1)
spring += roundin(rect(33, 41, 39.1, 43) + rect(37.25, 36, 39.1, 42), 2.6)


# Slope and displacement of a cantilever loaded at 0
def bend(q, y):
    u = np.clip((38 - y) / 38, 0, 1)
    return q * (u * u * (3 - u) / 2 + max(0, -y) * 1.5 / 38)


def leaf(q):
    if q:
        seg = []
        for y in np.arange(-9, 42, 0.35):
            seg.append([(37.25 - bend(q, y), y), (39.1 - bend(q, y), y)])
        p = contour([b for a, b in seg] + [a for a, b in reversed(seg)])
        p += bead(39 - q, 0, 2.1)
    else:
        p = spring
    return orient(p.extrude(20), 10) - cyl(6.65, 22, z=24)


frame = rigid + leaf(0)
washer = lathe([(5.9, 0), (9.25, 0), (9.55, 0.3), (9.55, 1.3), (9.25, 1.6), (5.9, 1.6)])


# retainer snaps on last. scallop ends, push down with open side to bottom
def clip2(spread=0):
    p = soft([(-8.5, 6.6), (8.5, 6.6), (8.5, 10), (-8.5, 10)], 1.3)
    for s in (-1, 1):
        p += line(
            [
                (s * 7, 7.6),
                (s * (5.98 + spread * 0.55), 0.2),
                (s * (4.83 + spread), -3.1),
                (s * (6.3 + spread), -6.5),
            ],
            0.89,
        )
        p += bead(s * (5.64 + spread * 0.55), 0, 1.08)
    return roundin(p, 0.98).simplify(0.01).extrude(2.7)


catch = clip2()
w = washer.translate((0, 0, 39.8))
k = catch.translate((0, 0, 41.4))
