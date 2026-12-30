"""Formboard heads. All share the 14 mm foot and through key.

The comb and saddle print with a side on the plate. The former stands
on its foot so the forming face is circular in every layer.
"""

from geometry import *
import clamp


def heel():
    return contour(
        [
            (3.2, -13.6),
            (10.1, -7),
            (12, -7),
            (24, -11),
            (29, -11),
            (29, 11),
            (24, 11),
            (12, 7),
            (10.1, 7),
            (3.2, 13.6),
        ]
    )


def keyed(p):
    # Form a 0.38 mm bevel as a genuine solid. This eases both contact
    # edges and keeps first-layer flare away from the jacket.
    w = 0.38
    h = w + 0.04
    core = (
        p.simplify(0.016)
        .offset(-w, quality=20)
        .simplify(0.015)
        .extrude(14 - 2 * h)
        .translate((0, 0, h))
    )
    edge = M.cylinder(h, 0, w, 16).translate((0, 0, -h)) + M.cylinder(h, w, 0, 16)
    return core.minkowski_sum(edge) - box(4.65, -20, 4.85, 3.5, 40, 4.3)


# Two shelves with 34 mm between resting surfaces. The lower shelf is in
# line with the old open fork. Leave access for wrapping on either side.
def branch_side():
    p = heel() + soft([(23, -15.8), (46, -15.8), (46, 24), (36, 24), (23, 11)], 2.4)
    for h in [-10, 24]:
        p += soft(
            [
                (37, h - 5.8),
                (80, h - 5.8),
                (80, h + 7.5),
                (75, h + 7.5),
                (73.5, h),
                (37, h),
            ],
            2.3,
        )
    p += contour([(41, 6), (41, 21), (62, 21), (50, 17)])
    return roundin(p, 3.2)


def branch():
    return keyed(branch_side())


SLOTS = (-30, -18, -6, 6, 18, 30)


def tongue(lift=0):
    # The long arm and rounded ski share the layer plane. Lift is for
    # clearance analysis only. The production geometry is unstressed.
    def point(z, y):
        f = np.clip((z - 32) / 38, 0, 1)
        return (z, y + lift * (f * f * (3 - f) / 2 + max(0, z - 70) * 1.5 / 38))

    path = [
        point(z, 1.96 - 4.72 * ((z - 32) / 38) ** 2) for z in np.linspace(32, 70, 23)
    ]
    end = point(75.4, -1.12)
    path += [end]
    return line(path, 0.76) + bead(*point(70, -2.76), 0.96) + bead(*end, 0.92)


def rack():
    p = heel() + soft([(23, -37.3), (32.5, -37.3), (32.5, 37.3), (23, 37.3)], 2.5)
    for y in range(-36, 37, 12):
        p += soft(
            [
                (29, y - 1.3),
                (80, y - 1.3),
                (80, y + 0.24),
                (74, y + 1.3),
                (29, y + 1.3),
            ],
            0.74,
        )
    return roundin(p, 1.9)


def comb_side(lift=0):
    p = rack()
    arm = tongue(lift)
    for y in SLOTS:
        p += arm.translate((0, y))
    # Restrict the root fillet to the spine. Offsetting the entire part
    # would close the 0.98 mm throat of every spring.
    return p + roundin(p ^ rect(26, -38, 37, 38), 0.80)


def comb():
    return keyed(comb_side())


def former():
    stem = orient(clamp.stem.extrude(14) - box(4.65, -20, 4.85, 3.5, 40, 4.3))
    # Hollow, open to the front. Wind on the cylindrical land, never on
    # the tapered neck. A 1 mm lip can be cleared with slack in the run.
    profile = [
        (0, 18),
        (6.6, 18),
        (6.6, 21.5),
        (27.5, 43),
        (27.5, 45.5),
        (27.2, 46.2),
        (25.5, 47.9),
        (25, 49),
        (25, 75),
        (25.18, 75.6),
        (26, 76.55),
        (26, 77.4),
        (25.65, 78.1),
        (24.7, 78.75),
        (22.65, 78.75),
        (21.8, 77.9),
        (21.8, 45.4),
        (5, 28),
        (0, 28),
    ]
    return stem + lathe(profile)
