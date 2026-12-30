"""Positions for the clearance tests and the assembly drawings.

X is right, Y is up, Z points out from the panel. The origin is at the
universal key axis, on the panel, in line with the spindle centre.
"""

from geometry import box, orient
import clamp as c
import wall

base = wall.plate
key = wall.key.translate((0, 0, 4.95))
plugs = [wall.plug.rotate((180, 0, 0)).translate((x, 20, 13)) for x, _ in wall.MOUNTS]
wall_parts = [base, key, *plugs]
fixed = [c.hub, c.w, c.k]


def screw(gap):
    # Right hand pitch 3 mm. At zero gap the pad face would be at -16.
    # Female start y=60.5. Male start y=gap+53.4. Relative phase
    # (gap-7.1) mm is equivalent to (gap+1.9) at the same pitch.
    return (
        c.bolt.rotate((0, 0, -120 * (gap - 7.1)))
        .rotate((90, 0, 0))
        .translate((0, gap + 60.9, 62))
    )


def pad(gap, slide=0, spread=0, angle=0):
    return (
        c.click_pad(spread)
        .rotate((0, 0, angle))
        .rotate((-90, 0, 0))
        .translate((0, gap - 16, 62 + slide))
    )


def pose(m, a=0, pull=0):
    return m.rotate((0, 0, a)).translate((0, 0, pull))


# TE catalogue envelopes in mm. Each tuple gives length along the wires,
# width across the jaws, depth including latch. See Guides/Clamp/START.md.
housings = {
    "DT 2": ((28.4, 15.01, 15.95), (43.38, 17.15, 17.02)),
    "DT 3": ((28.4, 18.23, 23.72), (43.13, 21.13, 24.71)),
    "DT 4": ((30.94, 18.19, 18.39), (45.92, 20.83, 19.71)),
    "DT 6": ((30.94, 18.19, 22.63), (45.92, 20.83, 24.16)),
    "DT 8": ((30.91, 37.21, 19.71), (45.67, 36.45, 25.4)),
    "DT 12": ((30.94, 40.56, 18.19), (45.92, 40.56, 22.25)),
    "DTP 2": ((34.65, 18.59, 18.06), (47.27, 18.59, 22.07)),
    "DTP 4": ((34.65, 22.05, 24.38), (47.27, 22.05, 27.15)),
}


def envelope(length, width, depth):
    return box(-length / 2, -16, 62 - depth / 2, length, width, depth)


# TE's earlier catalogue shows two different receptacle widths. Include
# those larger widths in the test as well, without inferring the kit model.
other_receptacles = ((47.27, 22.15, 22.07), (47.27, 26.92, 26.62))


def pad_motion():
    """Quarter-mm steps from the front. Each integer selects a tenth of a
    millimetre of finger displacement at the throat. Sampled and checked
    against the actual button in test_clamp.py. No force model is implied.
    """
    opening = [
        0, 0, 0, 1, 2, 3, 3, 4, 5, 5, 6, 6, 7, 7, 8,
        8, 8, 8, 8, 7, 7, 6, 5, 5, 3, 2, 1, 0,
    ]
    return [(i / 4, opening[i] if i < len(opening) else 0) for i in range(60, -1, -1)]


# [carrier travel, leaf bend, washer travel, keeper height, keeper travel,
# keeper spread]. All offsets are from the fully seated assembly in mm.
pivot_steps = [
    (40, 0, 72, 20, 100, 0),
    (0, 0, 34, 20, 55, 0),
    (0, 0, 1.3, 20, 18, 0),
    (0, 1.6, -0.3, 17, -0.15, 0),
    (0, 1.6, -0.3, 3, -0.15, 0.62),
    (0, 1.3, 0, 0, 0, 0),
]
