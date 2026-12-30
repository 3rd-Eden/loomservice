from geometry import *

root = contour(
    [
        (3.2, -13.6),
        (10.1, -7),
        (12, -7),
        (24, -11),
        (43, -14.8),
        (49, -14.8),
        (49, -9),
        (44, -2),
        (18, 6),
        (12, 7),
        (10.1, 7),
        (3.2, 13.6),
    ]
)
seat = soft([(44, -16), (80, -16), (80, -10), (44, -10)], 2)


def fork(kind):
    p = root + seat
    if kind == "Retaining":
        # curved, integral fingers in the bed plane
        for s in (-1, 1):
            x = 62 + s * 17
            p += soft(
                [(x - 2.6, -15), (x + 2.6, -15), (x + 2.6, -7.5), (x - 2.6, -7.5)], 1.9
            )
            path = [(x, -10), (x, 7)]
            for a in np.linspace(0, np.pi / 2, 24)[1:]:
                path.append((62 + s * (7 + 10 * np.cos(a)), 7 + 10 * np.sin(a)))
            path += [(62 + s * 5.2, 17), (62 + s * 3.05, 17.8)]
            p += line(path, 0.64) + bead(*path[-1], 1.45)
        p = roundin(p, 1.3)
    else:
        for x in [47, 77]:
            if kind == "Open":
                p += soft([(x - 3, -14), (x + 3, -14), (x + 3, 17), (x - 3, 17)], 2.8)
            else:
                p += contour(
                    [
                        (x - 3, -14),
                        (x + 3, -14),
                        (x + 3, 11),
                        (x + 2, 12),
                        (x + 2, 14),
                        (x + 3.45, 15.45),
                        (x + 3.45, 17.6),
                        (x + 3, 18.05),
                        (x - 3, 18.05),
                        (x - 3.45, 17.6),
                        (x - 3.45, 15.45),
                        (x - 2, 14),
                        (x - 2, 12),
                        (x - 3, 11),
                    ]
                )
        p = roundin(p, 1.8 if kind == "Open" else 0.28)
        p += roundin(p ^ rect(40, -17, 84, 5), 4)
    p = p.simplify(0.012)
    return p.extrude(14) - box(4.65, -20, 4.85, 3.5, 40, 4.3)


bridge = soft([(41, 12.5), (83, 12.5), (83, 21.8), (41, 21.8)], 1.5)
for x in [54, 59, 64, 69]:
    bridge += bead(x, 21.6, 1)
slots = C()
for x in (47, 77):
    slots += contour(
        [
            (x - 2.25, 11),
            (x + 2.25, 11),
            (x + 2.25, 13.89),
            (x + 3.7, 15.34),
            (x + 3.7, 18.31),
            (x - 3.7, 18.31),
            (x - 3.7, 15.34),
            (x - 2.25, 13.89),
        ]
    )
cap = bridge.extrude(15.85) - slots.extrude(16).translate((0, 0, 1.6))
