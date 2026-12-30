"""Fit checks for the pair twister. All lengths are in millimetres.

The deflected parts approximate the motion. These checks do not determine
friction, tension, print accuracy, strain life or spring-back.
"""

import math
import numpy as np
from scipy.spatial import cKDTree
import fit
import pair as p
import pair_path as path
from geometry import bead, cyl, rect, M
from test_clamp import test_install, clear, blocked


def mount():
    for part in (p.holder(), p.bearing()):
        test_install(p.as_wall(part, -7))
    for feed in [0, 5, 50, p.travel]:
        for angle in [0, 45, 87, 180, 270]:
            parts = p.fitted(feed, angle, p.button_stroke if angle else 0, 2.2)
            for i, (name, model) in enumerate(parts.items()):
                clear(model, *list(parts.values())[:i])
                if name != "Turn_anchor":
                    clear(model, *fit.wall_parts)
                assert model.bounding_box()[2] > 3
    print("Both wall paths, both keys and assembly clearances passed")


def spin():
    seat = p.bearing()
    up = p.place_button(p.button_stroke)
    down = p.place_button()
    # A cylinder bounds every angle and every shift of the journal.
    envelope = cyl(p.radius + 0.01, p.bearing_length)
    clear(envelope, seat, up)
    assert p.stem().slice(42).bounds()[2] < p.radius
    for z in range(int(p.front), int(p.end) + 2, 2):
        rod = p.spindle().translate((0, 0, -z))
        clear(rod, seat, up)
    for d in np.arange(0, 34, 0.5):
        clear(p.wheel().translate((0, 0, d)), p.spindle())
    # Without its pin the wheel still has its own drive faces.
    for sign in (-1, 1):
        blocked(p.wheel().rotate((0, 0, sign * 6)), p.spindle())
    journal = p.stem().slice(p.front + 6)
    held = p.park_profile()
    crushed = p.park_profile(1.35)
    ring = p.bearing().slice(2)
    for theta in range(360):
        shaft = journal.rotate(theta)
        # A direct pull towards the operator cannot take the shaft out.
        assert (shaft.translate((3, 0)) ^ ring).area() > 0.02, theta
        if 4 <= theta <= 356:
            # Even the wire slot cannot take the park button.
            assert (shaft ^ held).area() > 0.1, theta
            assert (shaft ^ crushed).area() > 0.1, theta
    for deg in range(0, 360, 15):
        rot = p.spindle().rotate((0, 0, deg))
        rim = p.wheel().rotate((0, 0, deg))
        # Shoulder and wheel boss keep the shaft captive at both ends.
        blocked(rot.translate((0, 0, 1 - p.front)), seat)
        blocked(rim.translate((0, 0, p.bearing_length - p.neck - 1)), seat)
    # The stop locks only rotation. The entire linear stroke remains free.
    for feed in range(int(p.travel) + 1):
        clear(p.spindle().translate((0, 0, -p.front - feed)), down)
    print("360 shaft positions, end stops, positive park and 55 mm travel passed")


def retention():
    seat = p.bearing()
    # Intentional detent deflection and positive stops at both ends.
    for lift in [0, p.button_stroke]:
        clear(p.place_button(lift), seat)
    for lift in [-0.45, 3.8, 8.35]:
        blocked(p.place_button(lift), seat)
    for flex, top in [(0.65, p.button_stroke), (1.35, 31)]:
        shape = p.place_button(0, flex)
        assert len(shape.decompose()) == 1
        for y in np.linspace(0, top, 121):
            clear(shape.translate((0, y, 0)), seat)
    parts = (p.wheel(), p.spindle())
    pin = p.key_pose()
    clear(pin, *parts)
    # Verify the head and the hooks. The prongs stay apart in the bore.
    for delta in [-0.7, 1.3]:
        blocked(pin.translate((0, delta, 0)), parts[0])
    compressed = p.key_pose(0.80)
    assert len(compressed.decompose()) == 1
    for y in np.linspace(0, 42, 121):
        clear(compressed.translate((0, y, 0)), *parts)
    for x in [-1, 1]:
        blocked(pin, parts[0].translate((0, 0, x)))
        blocked(pin, parts[1].translate((0, 0, x)))
    print("Pin insertion, both catches and the two button positions passed")


def grip():
    for anchor in (False, True):
        neutral = p.beam(anchor)
        stop = neutral ^ rect(-47, 0, -28, 20)
        assert (stop ^ p.arm(0.205)).area() > 0.01
        for a in np.linspace(0, p.pad_open, 10):
            assert (p.arm(a) ^ stop).area() < 1e-6
            assert len(p.grip_profile(anchor, a, 0).decompose()) == 1
    for d in (1.5, 1.7, 2.0, 2.2, 2.5, 2.8, 3.0):
        a = p.loaded(d)
        assert 0 < a < p.pad_open
        assert (p.arm(a - 0.005) ^ p.wire(d)).area() > 0.001
        for anchor in (True, False):
            closed = p.grip_profile(anchor, a, a)
            opened = p.grip_profile(anchor, p.pad_open, p.pad_open)
            for sign in (-1, 1):
                assert (closed ^ p.wire(d, sign)).area() < 1.1e-6
                for u in np.linspace(0, 14, 113):
                    lift = 0.61 * min(1, u / 4)
                    assert (opened ^ p.wire(d, sign, u, lift)).area() < 1e-6
    # Draw two longer tails out through every stationary and moving slot.
    spindle = p.spindle(p.pad_open, p.pad_open)
    for feed in (0, p.travel):
        x = p.front + feed
        fixture = [
            spindle,
            p.wheel(),
            p.key_pose(),
            p.bearing().translate((0, 0, x)),
            p.place_button().translate((0, 0, x)),
        ]
        for u in [0, 1, 2, 3, 4, 5, 6.5, 7, 9, 12, 16, 24, 34, 45, 56]:
            for s in (-1, 1):
                y = s * (p.wire_floor + 1.515 + 0.61 * min(1, u / 4))
                clear(cyl(1.5, p.end + 30, u, y, -20), *fixture)
    print("Seven jacket diameters from 1.5 to 3 mm and removal from the front passed")


def hands():
    # Finger clearance models are geometric gauges, not a population fit.
    for a in [0, p.loaded(2.2), p.pad_open]:
        center = p.at((-37, 20.05 + 10.5), a)
        for side in (-1, 1):
            u, v = center
            touch = bead(u, side * v, 10.5)
            assert (p.grip_profile(True, a, a) ^ touch).area() < 1e-5
            assert (p.grip_profile(True, a, a) ^ bead(u, side * v, 11.1)).area() > 0.02
            # At the head nearest the bearing the fingers can reach
            # the moving tabs without touching the button or the base.
            finger = M.sphere(10.5, 32).translate((u, side * v, -7))
            clear(finger, p.spindle(a, a))
            for feed in [0, p.travel]:
                probe = p.as_wall(finger, p.shaft_at(feed))
                clear(
                    probe,
                    *fit.wall_parts,
                    p.as_wall(p.bearing(), -7),
                    p.as_wall(p.place_button(), -7)
                )
    for v in [-31.6, 31.6]:
        gauge = cyl(9.5, 35, 0, v, p.end - 21)
        clear(gauge, p.wheel(), p.spindle(), p.key_pose())
        assert gauge.bounding_box()[2] > p.neck
    print("21 mm squeeze gauges and 19 mm handwheel gauges passed")


def demo():
    data = path.settings()
    last = 0
    base = None
    for turns in np.arange(0, 12.01, 0.125):
        _, _, _, loss = path.dimensions(data, turns)
        assert last <= loss < data["limit"] - 10
        last = loss
        a, b = path.paths(data, turns)
        length = np.linalg.norm(np.diff(a, axis=0), axis=1).sum()
        if base is None:
            base = length
        assert abs(length - base) < 0.025
        assert np.min(cKDTree(a).query(b)[0]) >= data["jacket"] - 1e-8
        assert np.isclose(a[-1, 0], p.shaft_at(data["start"] + loss) + data["tail"])
        assert np.isclose(
            a[-1, 1],
            (data["floor"] + data["jacket"] / 2) * math.cos(turns * 2 * math.pi),
        )
    print("97 motion samples preserve example wire length and separate the jackets")


if __name__ == "__main__":
    for check in [mount, spin, retention, grip, hands, demo]:
        check()
