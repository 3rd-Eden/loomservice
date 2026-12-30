"""Tape press. X runs to the right, Y is up, Z points out of the panel.

The underside of the tape is at Y = 0. Only the cartridge moves. Both
springs print flat, as part of the cartridge. Use models() for print poses.
"""

from math import sin, cos, radians
from geometry import *
import wall

STROKE = 10.65
SLOT = 3.2
SEAT = 13.7
HOLDER = (-137.6, -23.2, 0)
MOUNTS = [(-25.8, 18, 1.15, 0.55), (25.8, 18, 1.15, 0.55)] + [
    (x, -25, d, 0) for x, d in wall.MOUNTS
]
A = radians(3)
C0, S0 = cos(A), sin(A)
LOCK = 6.3
parts = ["Press_body", "Press_tray", "Press_lid", "Press_key", "Press_blank"]


def plate(a, b, c, d, r, h):
    return soft([(a, b), (c, b), (c, d), (a, d)], r).extrude(h)


def body():
    frame = plate(-13, -11, 13, 57, 2, 83)
    frame += plate(-35, 7, 35, 29, 4, 10) + plate(-21, -34, 21, -4, 4, 10)
    # A low bridge leaves a finger space under the leading end of the tape.
    frame += plate(-40, -17, -8, -7, 3, 44) + plate(-40, -16, -33, 0, 1.2, 44)
    frame -= box(-33, -9, -1, 20, 10, 46)
    # Increase the contact area at the ledge. Round the edge at the entrance.
    frame += box(-39, -2, 0, 5, 2, 44)
    for x, y, dx, dy in MOUNTS:
        frame -= (
            (cyl(2.7, 12, x - dx, y, -1) + cyl(2.7, 12, x + dx, y, -1)).hull()
            if not dy
            else (
                cyl(2.7, 12, x - dx, y - dy, -1)
                + cyl(2.7, 12, x + dx, y - dy, -1)
                + cyl(2.7, 12, x + dx, y + dy, -1)
                + cyl(2.7, 12, x - dx, y + dy, -1)
            ).hull()
        )
    frame -= box(-14, 0, SEAT, 28, SLOT, 70)
    frame -= box(-5.22, SLOT, 6.9, 10.44, 55, 68.2)
    frame -= box(-14, 31.9, 53, 28, 7.15, 17)
    # Both feet bottom out before the sharp corners reach the lower guard.
    frame -= box(-5.22, 6.05 - STROKE, 6.9, 10.44, STROKE - 6.05 + SLOT + 0.1, 6.8)
    frame -= box(-5.22, 8.4 - STROKE, 49, 10.44, STROKE - 8.4 + SLOT + 0.1, 26.1)
    frame -= box(-1.85, -4.6, 13.65, 2.8, 4.7, 35.45)
    # Two narrow bearing lands beside the cutting line limit adhesive contact.
    frame -= box(-14, -0.65, SEAT, 10.3, 1, 70)
    frame -= box(2.8, -0.65, SEAT, 11.2, 1, 70)
    # Two shallow marks on the face indicate the stroke and feed directions.
    def mark(points):
        return line(points, 1.05).extrude(1.05).translate((0, 0, 82.25))

    frame -= mark([(-6, 30), (0, 24), (6, 30)]) + mark([(0, 24), (0, 40)])
    frame -= mark([(-7, -5.75), (7, -5.75)]) + mark([(4.8, -8), (7, -5.75), (4.8, -3.5)])
    return frame


def solid(zy, lo, hi):
    return orient(zy.extrude(hi - lo), hi)


def blade_point(p, q):
    return (9.55 + p * C0 - q * S0, 7.6 + p * S0 + q * C0)


def gauge(thickness=0.64, lift=0, shift=0, side=-0.45, holes=True):
    # The gauge represents the outside size. The V notches on the back of
    # a real blade do not locate the blade and do not have to match.
    outline = contour(
        [
            blade_point(p + shift, q + lift)
            for p, q in [(0, 0), (62, 0), (49, 19), (13, 19)]
        ]
    )
    if holes:
        for p in (25, 31, 37):
            outline -= bead(*blade_point(p + shift, 10 + lift), 1.85)
    return solid(outline, side - thickness / 2, side + thickness / 2)


def spring(travel):
    # travel=None gives the free shape for printing. The deflection curve is
    # a clearance estimate for the guide. It does not predict the reset force.
    bend = 0 if travel is None else 1.45 + travel
    pts = [
        (18 + 42 * t, 53.35 - 14.40 * t + bend * t * t * (3 - t) / 2)
        for t in np.linspace(0, 1, 32)
    ]
    return line(pts, 0.88) + bead(*pts[-1], 1.65)


def half(tray, travel=None):
    s = rect(7.35, 11.85, 74.65, 32.1)
    s += rect(7.35, 6.05, 13.15, 15) + rect(49.65, 8.4, 74.65, 15)
    s += rect(10, 30, 19.5, 62)
    s += rect(7.35, 30, 22.3, 40.5) + rect(31.2, 30, 45.95, 40.45)
    s += soft([(9, 59), (72, 59), (72, 72), (9, 72)], 2.2)
    for i in range(7):
        s += bead(31 + 4 * i, 71.85, 0.78)
    s = roundin(s + spring(travel), 1.1)
    m = solid(s, -4.85, 0) if tray else solid(s, 0, 4.85)
    # Interlocking ledges continue past the joint under both corners.
    # This leaves a positive lip even at the full lateral guide clearance.
    for z, high, d in [(7.6, 7.32, 5.25), (50, 9.43, 24.3)]:
        low = 6.05 if z < 10 else 8.4
        if tray:
            m += box(-0.3, low, z, 1.6, high - low, d)
        else:
            m -= box(
                -0.3, low - 1, z - LOCK - 0.32, 2, high - low + 1.32, d + LOCK + 0.64
            )
    if tray:
        pocket = contour(
            [
                blade_point(p, q)
                for p, q in [(-0.4, -0.17), (62.4, -0.17), (62.4, 19.35), (-0.4, 19.35)]
            ]
        )
        m -= solid(pocket, -0.90, 2)
    # Cover the back edge even when lateral load opens the seam.
    if tray:
        top = [
            blade_point(p, q)
            for p, q in ((5, 19.35), (55, 19.35), (55, 20.7), (5, 20.7))
        ]
        m += solid(contour(top), -0.2, 1.15)
    else:
        groove = [
            blade_point(p, q)
            for p, q in ((-2, 19.0), (55.5, 19.0), (55.5, 21.43), (-2, 21.43))
        ]
        m -= solid(contour(groove), -0.1, 1.55)
    # Lower the lid over the two heads. Slide it towards the panel.
    # The frame limits axial movement to less than the unlock distance.
    for z in (18, 42):
        if tray:
            stud = lathe(
                [(0, 0), (1.60, 0), (1.60, 3.2), (2.80, 4.4), (2.80, 4.7), (0, 4.7)]
            )
            m += stud.rotate((0, 90, 0)).translate((-0.2, 36.25, z))
        else:
            # Hull each section separately to retain the narrow neck.
            for tool, x in (
                (cyl(1.92, 3.0), -0.2),
                (M.cylinder(2.4, 1.92, 4.32, 96), 2.7),
            ):
                hole = tool.rotate((0, 90, 0)).translate((x, 36.25, z))
                m -= (hole + hole.translate((0, 0, -LOCK))).hull()
            m -= orient(cyl(3.12, 6), 5.2).translate((0, 36.25, z - LOCK))
    return m.translate((0, -(travel or 0), 0))


def latch():
    # The solid side takes the spring load. The thin front arm bends only
    # during installation. A square shoulder catches the outer wall.
    shape = contour(
        [
            (-16, 51),
            (-13.35, 51),
            (-13.35, 53.35),
            (17.9, 53.35),
            (18.6, 54.05),
            (18.6, 63),
            (17.9, 63.7),
            (-8, 63.7),
            (-8, 67.1),
            (17.85, 67.1),
            (18.6, 67.85),
            (18.6, 68.55),
            (15.3, 70.95),
            (13.35, 70.95),
            (13.35, 69.65),
            (-13.35, 69.65),
            (-13.35, 72),
            (-16, 72),
        ]
    )
    slot = rect(-8, 63.7, 0, 67.1)
    shape += (slot - slot.offset(-1).offset(1, quality=48)) ^ rect(-10, 63, -5, 68)
    m = shape.extrude(6.65).rotate((90, 0, 0)).translate((0, 38.75, 0))
    # Lead-in for the preloaded springs.
    m -= (
        contour([(13.5, 38.75), (20, 35.5), (20, 41), (13.5, 41)])
        .extrude(30)
        .translate((0, 0, 47))
    )
    return m


def models():
    return dict(
        zip(
            parts,
            [
                body(),
                half(True).rotate((0, -90, 0)),
                half(False).rotate((0, 90, 0)),
                latch().rotate((90, 0, 0)),
                gauge().rotate((0, 90, 0)).rotate((0, 0, -3)),
            ],
        )
    )
