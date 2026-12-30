"""Example wall layout and training loom, mm. No circuit or cut schedule."""

import numpy as np
from math import pi

# The photograph and mounting slots are not a metrology reference. These
# coordinates keep the pictures on a regular grid, not a drilling template.
P = 8.6
stations = {
    "Clamp": (0, 0),
    "Branch": (22 * P, 0),
    "Comb": (37 * P, -3 * P),
    "Former": (50 * P, 0),
}
gap = 18.19
width = 30.94
center = gap / 2 - 16
low = -6.66
high = 26.76
slots = (30, 18, 6, -6)
lead_r = 0.95
body_depth = 62
radius = 27.8


def smooth(x, l, r):
    a = np.clip((x - l) / (r - l), 0, 1)
    return a * a * (3 - 2 * a)


def path(x, y, z):
    return np.array(np.broadcast_arrays(x, y, z)).T


def elbow(r, z, end=-70):
    angle = np.linspace(pi / 2, 0, 49)
    ox = stations["Former"][0]
    return np.concatenate(
        [
            path(ox + r * np.cos(angle), r * np.sin(angle), z),
            path(ox + r, np.linspace(-2, end, 25), z),
        ]
    )


def leads():
    X, Y = stations["Comb"]
    for i, (sy, sz) in enumerate([(1, -1), (1, 0), (1, 1), (-1, 1), (-1, 0), (-1, -1)]):
        x = np.linspace(16.5, 228, 180)
        a = smooth(x, 20, 58)
        b = smooth(x, 105, 182)
        y = center + sy * (2.85 * (1 - a) + 1.16 * a)
        z = 60.4 + sz * 5.25 + (1.6 - sz * 2.88) * a
        if i < 2:
            z2 = 62 + (i - 0.5) * 2.34
            y = y * (1 - b) + high * b
            z = z * (1 - b) + z2 * b
            xx = np.linspace(230, stations["Former"][0] - 1, 125)
            line = np.concatenate(
                [
                    path(x, y, z),
                    path(
                        xx,
                        high
                        + (radius - high) * smooth(xx, 235, 414)
                        - 2 * np.sin(np.pi * (xx - 230) / 200) ** 2,
                        z2,
                    ),
                    elbow(radius, z2, -84 + 5 * i),
                ]
            )
        else:
            y2 = low + (1.18 if i in (2, 4) else -1.18)
            z2 = 62 + (1.18 if i in (2, 3) else -1.18)
            y = y * (1 - b) + y2 * b
            z = z * (1 - b) + z2 * b
            # Turn the inside pair around one another before gathering.
            if i == 4:
                y += 0.70 * np.sin(np.pi * b)
                z += 0.20 * np.sin(np.pi * b)
            k = (2, 4, 3, 5).index(i)
            xx = np.linspace(229, X + 64 - 3 * k, 128)
            c = smooth(xx, 232, X - 14)
            yy = y2 + (Y + slots[k] - 3.60 - y2) * c - 2 * smooth(xx, X + 9, X + 62)
            zz = z2 + (54 - z2) * c + 2.6 * smooth(xx, X + 9, X + 55)
            line = np.concatenate([path(x, y, z), path(xx, yy, zz)])
        yield line


def jackets():
    # Path, outside radius, and positions of temporary tape wraps.
    yield path(np.arange(56, 104), center, 62), 4.48, [(60, 8), (92, 9)]
    yield path(np.arange(143, 229), low, 62), 3.29, [(145, 8), (216, 9)]
    # Sleeve around the upper pair continues over the post.
    x = np.arange(172, 430)
    y = (
        high
        + (radius - high) * smooth(x, 235, 414)
        - 2 * np.sin(np.pi * np.clip((x - 230) / 200, 0, 1)) ** 2
    )
    yield np.concatenate([path(x, y, 62), elbow(radius, 62, -55)]), 2.71, [
        (207, 8),
        (360, 9),
    ]

# Upper row. A guide sits 12 illustrated hole intervals below the upper
# reel plugs. Leave room under each guide to hold the parked material.
rack_height = 20 + 32 * P - 31
guide_drop = 31 - 12 * P - 23
supplies = [
    # X, drum width, jacket or flattened strip thickness, illustrated color
    (0, 32, 1.9, 0),
    (12 * P, 32, 1.9, 2),
    (24 * P, 32, 1.9, 1),
    (38 * P, 64, 1.2, 6),
    (54 * P, 64, 1.2, 7),
]
tail = 28


def feed_depth(width, thickness):
    # The outer edge of the tail rests against the wall side of the slot.
    return 26 - (3 if width == 32 else 4) + thickness / 2


def winding(width, thickness):
    # Three rows inside 32 mm give about 7 m for a 1.9 mm jacket.
    if width == 32:
        return 22.05 + thickness / 2 + 2 * 1.96
    return 22.05 + thickness / 2 + 10 * 1.22


def feed(width, thickness):
    # Side view of the last turn. Approach the wall side of the guide
    # vertically. A smooth bend prevents a kink at the slot.
    radius = winding(width, thickness)
    y = np.linspace(0, guide_drop + 12, 100)
    z = 65 - radius + (feed_depth(width, thickness) - 65 + radius) * smooth(
        y, 0, guide_drop + 12
    )
    top = path(0, y, z)
    return np.vstack([top, [0, guide_drop - tail, z[-1]]])
