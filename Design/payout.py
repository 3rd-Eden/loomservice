"""Drum with a tangential starter, toothed rim and a pawl on the left arm.
Coordinates use the build orientation of each part. Positive X on the drum
points towards the wall. The material pays out in the negative angular direction.
"""

from geometry import *
import spools as sp

N = 36
PITCH = 360 / N
TIP = 134


def polar(a, r):
    return sp.point(a, r)


def perimeter():
    # A shallow payout ramp and a nearly radial stop face.
    p = []
    for i in range(N):
        a = i * PITCH
        p.extend(
            polar(a + x, r) for x, r in [(0, 47.8), (1.2, 47.8), (9.05, 50), (9.86, 50)]
        )
    return contour(p).offset(-0.12, quality=48).offset(0.12, quality=48)


def starter():
    # This cut runs through the fixed flange. The free leaf prints on the bed
    # and follows the original 22 mm radius around its entire outside face.
    a = np.linspace(62, 183, 243)

    def inner(t):
        if t <= 94:
            u = (t - 62) / 32
            return 15.6 + 7.5 * (1 - u) ** 1.55
        if t < 125:
            return 15.6 + 3.98 * (1 - np.cos(np.pi * (t - 94) / 31)) / 2
        return 19.58 - 1.05 * (1 - np.cos(np.pi * (t - 125) / 58)) / 2

    pts = [polar(t, inner(t)) for t in a]
    pts.extend(polar(t, 20.23) for t in np.linspace(183, 94, 180))
    pts += [polar(94, 24), polar(62, 24)]
    cut = contour(pts[::-1]) + bead(*polar(183, (20.23 + inner(183)) / 2), 0.86)
    cut = roundin(cut, 0.66)
    return cut


def drum(w):
    # Intersect the original flange with the ratchet profile. Keep the cap socket.
    m = sp.barrel(50, 22, w) ^ perimeter().extrude(w + 3)
    m -= starter().extrude(w + 4).translate((0, 0, -1))
    return m


def pawl_xy(a, r):
    x, y = polar(a, r)
    return (65 + x, y)


def blade():
    path = [pawl_xy(a, 52.4) for a in np.linspace(177, TIP + 1, 60)]
    beam = line(path, 1.28)
    base = soft([(11.08, 0), (16.4, 0), (16.4, 9), (11.08, 9)], 1)
    tooth = contour(
        [
            pawl_xy(TIP + a, r)
            for a, r in [(0, 47.08), (3.8, 50.7), (4.5, 53.35), (1, 54.2), (0, 53.9)]
        ][::-1]
    )
    tooth = tooth.offset(-0.3, quality=64).offset(0.3, quality=64)
    lift = line([pawl_xy(TIP + 2, 53), pawl_xy(TIP + 2, 58.4)], 1.8)
    pad = tooth + lift
    beam = roundin(beam + base + pad, 1.45).simplify(0.01)
    return beam.extrude(8) + pad.extrude(13.95)


def brake_arm():
    return sp.arm() + blade()


def park(w):
    # Removable tapered plug. Wide face bears on the flat tail in the guide.
    thickness, width = (6.3, 3.8) if w == 32 else (8.5, 25)
    top = thickness / 2
    pts = [
        (-0.65, 0),
        (0.65, 0),
        (top, 27),
        (top + 3, 27),
        (top + 3, 32),
        (-top - 3, 32),
        (-top - 3, 27),
        (-top, 27),
    ]
    p = soft(pts, 0.54)
    return p.extrude(width)
