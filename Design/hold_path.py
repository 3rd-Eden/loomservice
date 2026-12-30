"""One loose Y with three supports. Axes match the fitted parts in fit.py.

Measurements in mm. The three bundle diameters are examples. The panel
pitch in the scene is a layout aid, not a drilling template.
"""

import numpy as np
from routes import smooth, path

stations = [(-77.4, 0, 10.0), (51.6, 0, 7.3), (103.2, 51.6, 6.3)]
wire_z = 61.5
floor_y = -10.1
start = -28
finish = 53
rad = 0.95


def axis(x, n):
    _, y, width = stations[n]
    y += floor_y + width / 2 + 0.015
    if n == 2:
        t = smooth(x, start, finish)
        return -3.20 + (y + 3.20) * t
    return np.zeros_like(x) + y


def runs():
    for k, (a, b, band) in enumerate([(-271, -32, -44), (11, 280, 13), (27, 280, 28)]):
        x = np.linspace(a, b, 360)
        yield path(x, axis(x, k), wire_z), stations[k][2] / 2, band


def jackets():
    x = np.linspace(-255, 265, 685)
    for i, c in enumerate([0, 2, 3, 4, 0, 1, 2]):
        h0 = axis(x, 0) + [-3.14, -3.14, -1.03, -1.03, 1.08, 1.08, 3.01][i]
        h1 = (
            axis(x, 1 if i < 4 else 2)
            + [-1.10, -1.10, 1.10, 1.10, -0.72, -0.72, 1.12][i]
        )
        t = smooth(x, -30, 10) if i < 4 else smooth(x, -30, -7)
        z = wire_z + [-1.08, 1.08, -1.08, 1.08, -1.08, 1.08, 0][i]
        yield path(x, (1 - t) * h0 + t * h1, z), c


def release(diameter, z):
    """Raise the round example over the lip and bring it towards the user."""
    return floor_y + diameter / 2 + 0.015 + np.clip((z - wire_z) / 10.8, 0, 1) * 3.75
