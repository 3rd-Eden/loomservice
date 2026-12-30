"""Drawing geometry only. None of these five studies is in the print catalog."""

from geometry import *
import loom, clamp


def fork_pair():
    p = loom.heel() + soft([(23, -11), (32, -11), (32, 13), (23, 11)], 1.9)
    p += soft(
        [(29, -11), (77, -11), (77, 1.4), (73, 1.4), (70, -1.45), (36, -1.45)], 1.6
    )
    p += line([(30, 9), (48, 7.8), (60, 3.55), (65, 3.35), (74, 7.7)], 1.38)
    p += bead(62, 3.52, 2.06) + line([(71, 6.8), (77, 8.35)], 1.98)
    p += contour([(27, -6), (42, -7), (29, 5)])
    return orient(loom.keyed(roundin(p, 2.35)))


def paddle():
    p = soft([(-10, -19), (7, -23), (11, -21), (11, 21), (7, 23), (-10, 19)], 3)
    for h in [-2.7, 2.7]:
        p -= bead(0, h, 1.32) + rect(-0.5, h - 0.68, 13, h + 0.68)
    for h in (-14, 14):
        p -= bead(0, h, 4.4)
    return orient(p.extrude(9), 4.5)


def portal(radius=20.5, width=9):
    # The open side faces the operator. Local X points toward the operator.
    def circle(r):
        return C.circle(r, 192).translate((62, 0))

    ring = circle(30) - circle(radius) - rect(63, -11.5, 99, 11.5)
    border = loom.heel() + soft([(22, -10), (37, -13), (41, 13), (22, 10)], 2)
    disk = orient(loom.keyed(roundin(ring + border, 2.3)))
    lip = circle(radius + 0.65) - circle(radius - 3) - rect(62, -11.65, 98, 11.65)
    return disk, orient(roundin(lip, 1).extrude(width), width / 2)


def long_post():
    neck = orient(clamp.stem.extrude(14) - box(4.65, -20, 4.85, 3.5, 40, 4.3))
    return neck + lathe(
        [
            (0, 19),
            (7, 19),
            (34.5, 46.5),
            (34.5, 49),
            (31, 52.5),
            (31, 104),
            (36, 109),
            (36, 111),
            (35, 112),
            (28, 112),
            (26, 110),
            (26, 51),
            (0, 25),
        ]
    )


def mockups():
    yield "study_jaw", fork_pair()
    yield "study_paddle", paddle()
    portal_s, lip = portal()
    yield "study_gate", portal_s
    yield "study_lip", lip
    yield "study_horn", long_post()
    # The back of the gauge has an open path for the wires. A housing
    # sits forward of the gauge with its mating face visible.
    ring, lining = portal(16, 11)
    yield "study_dial", ring
    yield "study_inner", lining
