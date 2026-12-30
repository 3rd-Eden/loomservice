"""One-hand tape cutter. X points right, Y up, Z away from the wall.

Use the same roll holder, test insert, latch and four split plugs as the
press. The fixed cartridge seats on the key. Shoulders limit upward travel.
"""

from math import sin, cos, radians
from geometry import *
import wall, tape_press as press

parts = ["Pull_guard", "Pull_tray", "Pull_cover", "Press_key", "Press_blank"]
PITCH = 8.6
MOUNTS = [(x, y - 3 * PITCH, dx, dy) for x, y, dx, dy in press.MOUNTS]
A = radians(1.6)
CA, SA = cos(A), sin(A)
SEAT = 13.7
LOCK = 6.3
solid = press.solid
plate = press.plate


# Y is measured from the upper face of the inlet pad. The flare starts
# beyond the exposed part of the blade.
THROAT = 2.35
MOUTH_TOP = 5.35
MOUTH_FLOOR = -2.35
PAD_EDGE = -7.5
SLOPE = 0.82
REST_GAP = 5.50
REST_LEFT = 36
REST_RIGHT = 44
REST_DEPTH = 43
RACK_PADS = (-32, 0, 32)


def rest_y(x):
    return -REST_GAP - SLOPE * x


def landing():
    # The upper contact is parallel to the nominal cut, displaced down.
    # A short web at the wall keeps the catch clear of the latch and fingers.
    x0, x1 = REST_LEFT, REST_RIGHT
    head = soft(
        [
            (x0 - 4.1, rest_y(x0) - 5),
            (x1 - 4.1, rest_y(x1) - 5),
            (x1, rest_y(x1)),
            (x0, rest_y(x0)),
        ],
        1.05,
    ).extrude(REST_DEPTH)
    web = soft(
        [(9, -40), (38, -47.6), (42, -43.5), (35, -35.8), (9, -19.5)], 2
    ).extrude(9.6)
    window = (
        soft([(17, -37), (31, -41), (17, -29)], 1.8).extrude(12).translate((0, 0, -1))
    )
    return head + (web - window)


def rack():
    # A separate three-place strip rack. Each face has free space underneath
    # so a strip peels from the free end. The plugs are accessible from the front.
    m = plate(-46, -11, 46, 19, 4, 10)
    for x, dx in wall.MOUNTS:
        m -= (cyl(2.7, 12, x - dx, 11, -1) + cyl(2.7, 12, x + dx, 11, -1)).hull()
    for x in RACK_PADS:
        m += plate(x - 11, -9, x + 11, 1, 2.4, 32)
    return m


def guard():
    f = plate(-13, -41, 13, 11, 1.8, 83)
    f += plate(-35, -17, 35, 1.2, 3.8, 10) + plate(-21, -59.8, 21, -36, 3.6, 10)
    f += landing()
    # The pickup span is open to the front. Keep the top plugs clear.
    f += plate(-47, -26, -10, -17, 2, 43) + plate(-47, -25, -39, 0, 1.6, 43)
    for x, y, dx, dy in MOUNTS:
        holes = cyl(2.7, 12, x - dx, y - dy, -1) + cyl(2.7, 12, x + dx, y + dy, -1)
        if dy:
            holes += cyl(2.7, 12, x + dx, y - dy, -1) + cyl(2.7, 12, x - dx, y + dy, -1)
        f -= holes.hull()
    # A wider lower socket provides positive stops at both ends.
    f -= box(-5.22, -61, 4.7, 10.44, 47.82, 74.6)
    f -= box(-5.22, -13.18, 6.9, 10.44, 13.95, 68.2)
    # Keep a thick root and the original gap over the cutting zone. Taper
    # the outer face, then open both lips at the front for one-handed entry.
    f -= solid(
        contour(
            [
                (18, 11),
                (41, 7.65),
                (70, 7.65),
                (83, 8.15),
                (84, 8.15),
                (84, 13),
                (18, 13),
            ]
        ),
        -14,
        14,
    )
    f -= solid(
        contour(
            [
                (SEAT, 0),
                (75.4, 0),
                (83, MOUTH_FLOOR),
                (84, MOUTH_FLOOR),
                (84, MOUTH_TOP),
                (83, MOUTH_TOP),
                (61, THROAT),
                (SEAT, THROAT),
            ]
        ),
        -14,
        14,
    )
    # Bevel the two top corners as the roof approaches the mouth.
    for sign in (-1, 1):
        trim = (
            contour([(10.95, 8.4), (14, 5.35), (14, 14), (10.95, 14)])
            .extrude(44)
            .translate((0, 0, 40))
        )
        f -= trim if sign > 0 else trim.mirror((1, 0, 0))
    f -= box(-14, -37.15, 21, 28, 7.15, 17)
    # A wider flat catches the roll end. Relieve the approach so the sticky
    # side need only touch the two pads once the strip is at the back stop.
    f -= box(PAD_EDGE, -1.35, SEAT, 5 - PAD_EDGE, 2, 70)
    f -= solid(
        contour(
            [
                (36.5, 0),
                (43, -0.65),
                (74, -0.65),
                (83, -2.35),
                (84, -2.35),
                (84, 1),
                (36.5, 1),
            ]
        ),
        -14,
        -7.35,
    )
    f -= solid(
        contour([(36.5, 0), (43, -1.7), (44, -1.7), (44, 1), (36.5, 1)]), -48, -38
    )
    # The angled outlet reaches the original throat before the flare.
    out = (
        contour([(0, -2.95), (14, -18.35), (14, 0.5), (0, 0.5)])
        .extrude(53)
        .translate((0, 0, SEAT))
    )
    relief = solid(contour([(13.7, -20), (42, -20), (61, 0), (13.7, 0)]), 0, 14)
    f -= out ^ relief

    # Keep the direction mark below the flare.
    def mark(path):
        return line(path, 0.85).extrude(1.3).translate((0, 0, 82.28))

    f -= mark([(-7, -12), (-2, -12), (2, -14), (6, -21)]) + mark(
        [(1, -19.8), (6, -21), (7, -16)]
    )
    return f


def key():
    # Key top bears directly under the working width. Hook faces the user.
    return press.latch().translate((0, -69.25, -32))


def point(p, q):
    # Long edge uppermost. The slight rake starts the cut at the back.
    return 9.55 + p * CA - q * SA, -0.70 - p * SA - q * CA


def blade(thickness=0.64, shift=0, drop=0, side=-0.45, holes=True):
    # Rotate the actual press gauge rather than creating a second fit gauge.
    m = press.gauge(thickness, drop, shift, side, holes)
    return (
        m.translate((0, -7.6, -9.55))
        .mirror((0, 1, 0))
        .rotate((1.6 - 3, 0, 0))
        .translate((0, -0.70, 9.55))
    )


def band(p1, p2, q1, q2):
    return contour([point(p, q) for p, q in ((p1, q2), (p2, q2), (p2, q1), (p1, q1))])


def cheek(tray):
    face = rect(7.35, -30.50, 74.65, -2.85) + rect(5.1, -30.50, 78.9, -13.50)
    # Tips are buried under solid lips. The blade slides in neither direction.
    if tray:
        face += rect(7.35, -8, 13.2, 0.43) + rect(42, -8, 74.65, -0.42)
        m = solid(face, -4.85, 0)
        m += box(-0.2, -1.20, 7.6, 1.45, 1.63, 5.4)
        m += box(-0.2, -1.74, 42.2, 1.45, 1.32, 32)
        m -= solid(band(-0.38, 62.38, -0.16, 19.28), -0.90, 2)
        m += solid(band(4, 56, 19.28, 20.54), -0.2, 1.2)
    else:
        m = solid(face, 0, 4.85)
        # 43 degree printable exit face. The adhesive clears it on a level draw.
        m -= contour([(0, -2.85), (6, -8.43), (6, 2), (0, 2)]).extrude(84)
        m -= solid(band(-3, 56.5, 18.78, 20.92), -0.15, 1.55)
    for z in (17, 59):
        if tray:
            stud = lathe(
                [(0, 0), (1.60, 0), (1.60, 3.2), (2.80, 4.40), (2.80, 4.70), (0, 4.70)]
            )
            m += stud.rotate((0, 90, 0)).translate((-0.2, -26, z))
        else:
            for tool, x in (
                (cyl(1.92, 3), -0.2),
                (M.cylinder(2.4, 1.92, 4.32, 96), 2.7),
            ):
                hole = tool.rotate((0, 90, 0)).translate((x, -26, z))
                m -= (hole + hole.translate((0, 0, -LOCK))).hull()
            m -= orient(cyl(3.12, 6), 5.2).translate((0, -26, z - LOCK))
    return m


def models():
    return {
        "Pull_guard": guard(),
        "Tape_rack": rack(),
        "Pull_tray": cheek(True).rotate((0, -90, 0)),
        "Pull_cover": cheek(False).rotate((0, 90, 0)),
    }
