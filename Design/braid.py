"""Smooth push-on caps for threading loose, unterminated wires into braid.

Model in the print position, tail on bed. A short open window lets the
user see the jacket. The leading part of the socket is a complete ring.
"""

from geometry import M, C, np

# Outer radius, straight bore radius, end of straight bore, start of nose,
# total length, half-width of window, height of top of window. All in mm.
sizes = {
    "Small": (3.60, 2.40, 12.6, 13.8, 22.6, 0.96, 8.6),
    "Large": (7.20, 5.60, 20.0, 21.5, 36.0, 1.80, 14.0),
}


def meridian(size):
    R, bore, depth, shoulder, length, _, _ = sizes[size]
    # The end of the bore closes on a conical roof, with a 0.60 mm bridge.
    # An ellipsoidal exterior leaves a smooth tangent at the shoulder.
    arc = np.linspace(0, np.pi / 2, 33)[1:-1]
    return [
        (bore + 0.25, 0),
        (R - 0.22, 0),
        (R, 0.32),
        (R, shoulder),
        *((R * np.cos(a), shoulder + (length - shoulder) * np.sin(a)) for a in arc),
        (0, length),
        (0, depth + bore),
        (0.30, depth + bore),
        (bore, depth),
        (bore, 0.8),
    ]


def window(size):
    _, _, _, _, _, w, h = sizes[size]
    # Receding edges, short closing bridge. The slot does not reach the tip.
    edge = [
        (0.20, h),
        (w, h - w),
        (w, 0.95),
        (w + 0.16, 0.36),
        (w + 0.46, 0),
        (w + 0.60, -1),
    ]
    return edge[::-1] + [(-x, z) for x, z in edge]


def guide(size):
    blank = M.revolve(C([meridian(size)]), 144)
    # Rotate (x, height, thickness) into the front half of the part.
    cut = C([window(size)]).extrude(sizes[size][0] + 1).rotate((90, 0, 0))
    return blank - cut
