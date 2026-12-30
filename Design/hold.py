"""One-piece spring hold-down. The side profile lies on the print bed.

Local X points out from the panel, Y up. Use geometry.orient on the
completed 14 mm part for the mounted pose. The dimensions below also
define the unloaded state in the motion checks and illustrations.
"""

from functools import lru_cache

from geometry import *
import loom
from hold_path import stations, wire_z, floor_y

# Effective flexible interval between the two root blends. The distal pad
# and tab move as a unit for the clearance model.
start = np.array([20.0, 5.3])
end = np.array([54.2, -3.1])
pivot = np.array([60.85, -3.15])
tab = np.array([86.0, 5.0])
thick = (2.12, 1.36)
length = np.linalg.norm(end - start)
alpha = np.arctan2(*(end - start)[::-1])


def turn(a):
    s, c = np.sin(a), np.cos(a)
    return np.array([[c, -s], [s, c]])


@lru_cache(maxsize=256)
def bend(angle=0, lift=False):
    """Approximate large bends of the tapered leaf for interference checks.

    Use a vertical load on the contact pad or on the finger tab. Normalize
    the integrated curvature to the specified tip angle. The flexing length
    is constant. This does not predict printed force or fatigue life.
    """
    u = np.linspace(0, 1, 41)
    ds = length / (len(u) - 1)
    t = thick[0] + (thick[1] - thick[0]) * u
    phi = angle * u
    target = pivot + float(lift) * (tab - pivot)
    for _ in range(6):
        a = alpha + (phi[1:] + phi[:-1]) / 2
        steps = ds * np.column_stack((np.cos(a), np.sin(a)))
        points = start + np.vstack(([0, 0], np.cumsum(steps, axis=0)))
        load = points[-1] + turn(angle) @ (target - end)
        k = (load[0] - points[:, 0]) / (t**3)
        acc = np.r_[0.0, np.cumsum((k[1:] + k[:-1]) / 2) * ds]
        phi = angle * acc / acc[-1]
    normal = np.column_stack((-np.sin(alpha + phi), np.cos(alpha + phi)))
    strain = np.max(t * k * angle / (2 * acc[-1]))
    return points, normal * t[:, None] / 2, strain


def moved(point, angle=0, lift=False):
    points, _, _ = bend(angle, lift)
    return points[-1] + turn(angle) @ (np.array(point) - end)


def contact(angle=0, lift=False):
    return moved(pivot, angle, lift)


@lru_cache
def body():
    p = contour(
        [
            (3.2, -13.6),
            (10.1, -7),
            (12, -7),
            (15.5, -9.6),
            (17.6, -9.6),
            (17.6, 10.6),
            (15, 10.6),
            (12, 7),
            (10.1, 7),
            (3.2, 13.6),
        ]
    )
    heel = soft(
        [
            (13, -7.2),
            (14.6, -12.5),
            (24, -17.4),
            (42, -17.4),
            (49, -14.5),
            (49, -10.0),
            (24, -9.0),
            (17.6, -6.4),
            (17.6, 9.0),
            (27, 15),
            (44, 17.1),
            (44, 22.7),
            (27, 22.7),
            (14.3, 15),
            (13.7, 9),
        ],
        1.6,
    )
    # A shallow, radiused seat. The raised front edge is the last thing
    # to clear on removal. Do not feed a terminal under the spring.
    tray = soft(
        [
            (32, -17.4),
            (72, -17.4),
            (77, -14.8),
            (77, -6.7),
            (73, -6.7),
            (70, -8.8),
            (64, -10.1),
            (60, -10.1),
            (51, -8.65),
            (33, -9.4),
        ],
        1.65,
    )
    thumb = soft(
        [
            (26, 17.8),
            (39, 16.75),
            (60.5, 16.75),
            (60.5, 23.5),
            (58, 24.5),
            (44, 23.6),
            (26, 22.7),
        ],
        1.45,
    )
    for x in (45, 48.5, 52, 55.5):
        thumb += bead(x, 23.4 + (x - 44) * 0.064, 0.93)
    return roundin(p + heel + tray + thumb, 2.1).simplify(0.004)


@lru_cache
def tip():
    # The upper flat bears on the fixed thumb rest at full opening.
    p = bead(*pivot, 4.85)
    p += soft(
        [
            (55.2, -5.7),
            (59.7, -6.1),
            (65.2, -4.5),
            (79.5, 3.8),
            (90.4, 3.8),
            (91.6, 7.9),
            (78, 8.35),
            (67, 1.3),
            (62.2, 4.4),
            (57.4, 1.45),
            (55.2, -1),
        ],
        1.15,
    )
    p += line([(79, 6.1), (90, 6.1)], 2.38)
    for x in (79.8, 83.5, 87.2, 90.4):
        p += bead(x, 3.95, 0.96)
    return roundin(p, 0.65).simplify(0.004)


def moving(angle=0, lift=False):
    points, d, _ = bend(angle, lift)
    # The overlap at each end is confined to the rigid webs.
    root = turn(alpha) @ np.array([-3.6, 0])
    extension = turn(alpha + angle) @ np.array([3.2, 0])
    p = [
        points[0] + root - d[0],
        *(points - d),
        points[-1] + extension - d[-1],
        points[-1] + extension + d[-1],
        *(points + d)[::-1],
        points[0] + root + d[0],
    ]
    lever = tip().translate(-end).rotate(np.degrees(angle)).translate(points[-1])
    return roundin(contour(p) + lever, 1.0).simplify(0.002)


def profile(angle=0, lift=False):
    # Limit the large fillet to the root to keep both ends of the jaw open.
    p = body() + moving(angle, lift)
    root = p ^ rect(12.8, -7, 26, 14.3)
    return (p + roundin(root, 2.3)).simplify(0.004)


def head(angle=0, lift=False):
    return loom.keyed(profile(angle, lift))


open_angle = 0.54


@lru_cache(maxsize=64)
def fitted(diameter, lift=False):
    """First angle where the approximate moving pad clears a round bundle."""
    r = diameter / 2
    circle = bead(wire_z, floor_y + r + 0.015, r)
    low, high = 0, 0.51
    for _ in range(19):
        middle = (low + high) / 2
        if (moving(middle, lift) ^ circle).area() > 1e-6:
            low = middle
        else:
            high = middle
    return high
