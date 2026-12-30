"""Assembly tests, including the angles between index positions.

The spring and pad deflections are kinematic approximations. This test
does not measure force, material life or grip on an actual housing.
"""

import numpy as np
from geometry import box, cyl, orient
import fit as f
import clamp as c


def clear(a, *others):
    for b in others:
        common = a ^ b
        assert abs(common.volume()) < 1.0e-5, (common.volume(), common.bounding_box())


def blocked(a, b):
    assert (a ^ b).volume() > 0.001


def test_install(head):
    for dx in np.arange(0, 27, 0.5):
        clear(head.translate((dx, 0, 0)), f.base, *f.plugs)
    for dy in range(0, 52):
        clear(f.key.translate((0, dy, 0)), head)
    blocked(head.translate((4, 0, 0)), f.key)
    blocked(head.translate((0, 0, 2)), f.base)


def test_rotation():
    test_install(c.hub)
    clear(c.k, c.w, c.hub)
    clear(c.w, c.hub)
    for d in np.arange(0, 3.32, 0.1):
        block = f.pose(c.rigid, 0, d)
        moving = f.pose(c.leaf(1.3 + d), 0, d)
        clear(block, *f.fixed)
        clear(moving, *f.fixed)
        clear(moving, block ^ box(-15, -12, 20, 30, 49, 28))
    # Overtravel should bring the tail against the stop.
    blocked(c.leaf(4.8), c.rigid ^ box(-15, -12, 20, 30, 49, 28))
    for angle in range(0, 360, 30):
        clear(f.pose(c.rigid, angle), *f.fixed)
        blocked(f.pose(c.rigid, angle + 5), c.hub)
    # The envelope of the keeper tests even the angles between samples.
    r = max(np.linalg.norm(c.k.to_mesh().vert_properties[:, :2], axis=1))
    wheel = cyl(float(r) + 0.15, 2.7, z=41.4)
    for pull in [0, 2.6, 3, 3.3]:
        clear(wheel, f.pose(c.rigid, 0, pull), f.pose(c.leaf(1.3 + pull), 0, pull))
    near = c.rigid ^ box(-14, -16, 20, 28, 33, 26)
    for a in range(360):
        clear(f.pose(near, a, 3), *f.fixed)
    # Test the keeper as it passes over the spindle under finger pressure.
    clear(c.w, c.leaf(1.6))
    for y in np.arange(0, 16, 0.25):
        clear(c.clip2(0.62).translate((0, y, 41.25)), c.hub, c.rigid, c.leaf(1.6))
    blocked(c.k.translate((0, 3, 0)), c.hub)
    print("Wall insertion, keeper, stop, 12 index positions and full rotation passed")


def test_shoe():
    tip = c.bolt.rotate((180, 0, 0)).translate((0, 0, 76.9))
    relaxed = c.click_pad()
    # Do not let a fillet fuse the spring fingers to the fixed saddle.
    assert (c.toe_back() ^ c.toe_fingers()).bounding_box()[4] < -9.4
    clear(relaxed, tip)
    blocked(relaxed, tip.translate((0, 4, 0)))
    blocked(relaxed, tip.translate((0, 0, 1.3)))
    blocked(c.toe_back(), tip.translate((0, 0, 2)))
    spread = c.click_pad(0.78)
    for d in np.arange(0, 15, 0.2):
        clear(spread, tip.translate((0, d, 0)))
    for d in range(0, 18):
        clear(f.pad(27, d, 0.78), c.frame, *f.fixed)
    for a in range(0, 360, 10):
        clear(f.pad(18, angle=a), c.frame, *f.fixed)
    # Vary just the button and neck in the radial plane. This is a
    # clearance sensitivity check, not a printer tolerance guarantee.
    button = tip ^ box(-6, -6, -2, 12, 12, 13)
    heel = c.toe_back()
    wide = c.click_pad(0.95)
    for radius in (4.8, 5.2):
        probe = button.scale((radius / 5, radius / 5, 1))
        clear(relaxed, probe)
        blocked(relaxed, probe.translate((0, 4, 0)))
        blocked(heel, probe.translate((0, 0, 1.7)))
        for d in np.arange(0, 14.01, 0.25):
            clear(wide, probe.translate((0, d, 0)))
    print("Button insertion, capture, return shoulder and swivel passed")


def test_assembly():
    button = c.bolt.rotate((180, 0, 0)).translate((0, 0, 76.9))
    button ^= box(-6, -6, -2, 12, 12, 13)
    pads = {}
    for y, i in f.pad_motion():
        if i not in pads:
            pads[i] = c.click_pad(i / 10)
        clear(pads[i], button.translate((0, y, 0)))
        assembled = pads[i].rotate((-90, 0, 0)).translate((0, 11, 62 + y))
        clear(assembled, c.frame, *f.fixed)
    for t, q, w, y, z, s in f.pivot_steps:
        bearing = c.rigid.translate((0, 0, t))
        spring = c.leaf(q).translate((0, 0, t))
        washer = c.w.translate((0, 0, w))
        keeper = c.clip2(s).translate((0, y, 41.4 + z))
        clear(c.hub, bearing, spring, washer, keeper)
        clear(washer, bearing, spring, keeper)
        clear(keeper, bearing, spring)
    print("All 61 pad positions and six spindle assembly steps passed")


def test_threads():
    # Keep one full screw turn, both travel limits and initial engagement.
    arm = c.frame ^ box(-11, 46, 48, 22, 14, 30)
    for gap in [
        6.1,
        8,
        12,
        44,
        48,
        52,
        54.7,
        56,
        60,
        65,
        68,
        72,
        *np.arange(19, 22, 0.125),
    ]:
        clear(arm, f.screw(gap))
    blocked(arm, f.screw(19).translate((0, 1.5, 0)))
    blocked(arm, f.screw(5.5))
    blocked(arm, f.pad(55))
    for pair in (*f.housings.values(), f.other_receptacles):
        for shape in pair:
            length, gap, depth = shape
            b = f.screw(gap)
            pad = f.pad(gap)
            clear(f.envelope(*shape), c.frame, b, pad, *f.fixed)
            clear(b, c.frame, pad, *f.fixed)
            clear(pad, c.frame, *f.fixed)
    print("Thread entry, travel, phase, end stops and 18 housing envelopes passed")


def test_access():
    # Keep both ends of a centred reference housing open to a straight
    # approach. Use the complete end face, not just a single pin axis.
    solids = [c.frame, *f.fixed, *f.wall_parts]
    max_motion = 0
    count = 0
    for pair in (*f.housings.values(), f.other_receptacles):
        for length, width, depth in pair:
            fixtures = [*solids, f.screw(width), f.pad(width)]
            for start in [-length / 2 - 60, length / 2]:
                path = box(start, -16, 62 - depth / 2, 60, width, depth)
                clear(path, *fixtures)
            # A central 12 mm contact from the front. Real latch locations
            # depend on the housing. The test only checks the free approach.
            touch = cyl(6, 55, 0, width / 2 - 16, 62 + depth / 2)
            clear(touch, *fixtures)
            # The far corner on the wire end travels a chord of the
            # circle around the spindle in one thirty-degree step.
            far = np.hypot(length / 2, max(16, width - 16))
            motion = far * 2 * np.sin(np.pi / 12)
            max_motion = max(max_motion, motion)
            count += 1
    assert 17.3 < max_motion < 17.5, max_motion
    print(count, "housings clear both end paths and the central contact probe")
    print(f"Largest wire-face corner motion at one index step {max_motion:.1f} mm")


def test_grip():
    # Conservative access volumes. These are geometric probes only.
    for sign in (-1, 1):
        # Approach the grooved grip patches from each side.
        finger = cyl(7, 24).rotate((0, 90 * sign, 0)).translate((sign * 10, 21, 26))
        for d in [0, 3]:
            for a in range(0, 360, 15):
                probe = f.pose(finger, a, d)
                clear(probe, *f.fixed, *f.wall_parts)
            clear(finger, c.frame)
    for gap in (8, 15.01, 27, 40.56, 50):
        # 9 mm clear beyond the rim and 10 mm above the knob.
        outer = cyl(22.4, 18)
        annulus = outer - cyl(13.45, 20, z=-1)
        ring = annulus.rotate((90, 0, 0)).translate((0, gap + 70.9, 62))
        clear(ring, c.frame, f.pad(gap), f.screw(gap), *f.fixed, *f.wall_parts)
        assert np.hypot(22.4, gap + 70.9) < 130
    print("Both grip patches and the thumbwheel handling space passed")


def test_legacy():
    seat = c.nut.rotate((90, 0, 0)).translate((0, 50, 62))
    clear(seat, c.sleeve)
    blocked(seat.translate((0, -1, 0)), c.sleeve)
    for gap in [10, 23, 40]:
        clear(f.screw(gap), seat, c.sleeve)
    tip = c.bolt.rotate((180, 0, 0)).translate((0, 0, 76.9))
    fork = c.latch.translate((0, 0, 6.1))
    clear(fork, c.shoe, tip)
    blocked(fork, tip.translate((0, 0, 2)))
    blocked(fork.translate((0, 3, 0)), tip)
    print("Legacy clip and nut spares passed")


if __name__ == "__main__":
    test_rotation()
    test_shoe()
    test_assembly()
    test_threads()
    test_access()
    test_grip()
    test_legacy()
