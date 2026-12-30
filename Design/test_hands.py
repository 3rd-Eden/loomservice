"""Check the head, seat, release sweep, illustrated Y and braid guides.

These checks have no material model. Contact force, local strain in the
root blend and the user's reach have to be checked with a real print.
"""

from geometry import bead, box, cyl, rect, np, orient
from test_clamp import clear, blocked, test_install
import fit, hold, braid, hold_view, hold_path as scene


def separate(a, b):
    area = (a ^ b).area()
    assert area < 1e-5, (area, (a ^ b).bounds())


def sample(diameter, z):
    return bead(z, scene.release(diameter, z), diameter / 2)


def fingers(a, lever=True):
    tip = hold.moved(hold_view.finger_xy, a, lever)
    return bead(*hold_view.thumb_xy, hold_view.finger_r), bead(*tip, hold_view.finger_r)


def jaw():
    test_install(orient(hold.head()))
    route = rect(22, -18, 102, 40)
    for a in np.linspace(0, 0.56, 29):
        fixed = hold.body()
        jaw = hold.moving(a, True)
        separate(fixed ^ route, jaw)
        thumb, finger = fingers(a)
        separate(thumb, finger)
        for part in (fixed, jaw):
            separate(thumb, part)
            separate(finger, part)
    # The upper stop must engage before this overtravel position.
    stop = hold.moving(0.58, True) ^ hold.body() ^ route
    assert stop.area() > 0.05 and stop.bounds()[1] > 16, stop.bounds()
    release = hold.profile(hold.open_angle, True)
    thumb, finger = fingers(hold.open_angle)
    open_space = release + finger + thumb
    # Sample the path with some margin above the target range.
    for d in [4, 6, 6.3, 7, 7.3, 8, 10, 12]:
        a = hold.fitted(d)
        seated = sample(d, scene.wire_z)
        closed = hold.profile(a)
        separate(closed, seated)
        assert (seated ^ hold.moving(a - 0.02)).area() > 0.05
        assert (sample(d, scene.wire_z + 1.5) ^ closed).area() > 0.05
        a_open = hold_view.pose(d, hold_view.lifted)[0]
        top, bottom = fingers(a_open)
        working_space = hold.profile(a_open, True) + top + bottom
        for z in np.arange(scene.wire_z, 111, 0.25):
            separate(sample(d, z), open_space)
            separate(sample(d, z), working_space)
            # At the tab, leave an extra millimetre below the fingertip.
            separate(sample(d, z), bottom.offset(1.0))
        # Check each complete cycle shown in the side view.
        for i in range(hold_view.done + 1):
            a, u, z, h = hold_view.pose(d, i)
            cable = bead(z, h, d / 2)
            separate(hold.moving(a, u), cable)
            separate(hold.body(), cable)
            top, bottom = fingers(a, u)
            separate(bottom, cable)
            separate(top, bottom)
            separate(bottom, hold.body())
            separate(bottom, hold.moving(a, u))
    print("Head, long key, stop, 22 mm finger circles and 4–12 mm release paths passed")


def layout():
    # Mount and remove the three heads in any order on the empty wall.
    data = scene.stations
    parts = []
    head = orient(hold.head())
    for x, y, d in data:
        parts.append([s.translate((x, y, 0)) for s in [*fit.wall_parts, head]])
    for i, (x, y, d) in enumerate(data):
        others = [p for j, station in enumerate(parts) if i != j for p in station]
        for p in parts[i]:
            clear(p, *others)
        for j in range(28):
            clear(parts[i][-1].translate((j, 0, 0)), *others)
        for j in range(53):
            clear(parts[i][1].translate((0, j, 0)), *others)
    # In each 14 mm head, check the full sleeve and any passing branch.
    # Scan over the actual location of the sloped takeoff, including the
    # finger envelopes at full lift. The tape bands stay outside the head.
    for i, (x, y, d) in enumerate(data):
        seated = hold.profile(hold.fitted(d))
        raised = hold.profile(hold.open_angle, True)
        thumb, finger = fingers(hold.open_angle)
        for n, (line, radius, t) in enumerate(scene.runs()):
            # Also check the sleeve beyond the 14 mm width of the jaw.
            reach = hold_view.finger_r
            assert t + 9 < x - reach or t > x + reach
            a, b = line[0, 0], line[-1, 0]
            lo, hi = max(a, x - reach), min(b, x + reach)
            if hi < lo:
                continue
            for u in np.linspace(lo, hi, 29):
                cable = bead(scene.wire_z, float(scene.axis(u, n)) - y, radius)
                separate(cable, thumb + finger)
                if i != n:
                    separate(cable, thumb.offset(1.0))
                if abs(u - x) <= 7.001:
                    separate(cable, seated)
                    separate(cable, raised)
            if i == n:
                assert a <= x - 7 and x + 7 <= b and radius * 2 == d
    # Check that the exposed jackets have their own lane at the split.
    lines = [p for p, c in scene.jackets()]
    for i, lead in enumerate(lines):
        for other in lines[:i]:
            assert np.min(np.linalg.norm(lead - other, axis=1)) > scene.rad * 2
    print("Three heads, neighboring leads and independent removal passed")


def sleeves():
    for name, (R, r, h, shoulder, length, w, slot) in braid.sizes.items():
        tool = braid.guide(name)
        assert len(tool.decompose()) == 1 and tool.genus() == 0
        assert np.allclose(tool.bounding_box(), (-R, -R, 0, R, R, length))
        # A round probe can reach the end of the straight socket.
        clear(tool, cyl(r - 0.1, h))
        blocked(tool, cyl(r + 0.1, h))
        blocked(tool, cyl(r - 0.1, h + 1.5))
        # Open at the tail. A full ring retains the wires near the nose.
        clear(tool, box(-w + 0.06, -R - 0.1, 0, 2 * w - 0.12, R + 0.1, slot - w - 0.2))
        blocked(tool, box(-0.3, -R - 0.1, slot + 0.1, 0.6, R + 0.1, h - slot - 0.2))
        assert len(tool.slice(h - 0.5).to_polygons()) == 2
        # Passage through a smooth test ring. Real sleeve openings vary.
        outside = cyl(R + 2, length)
        clear(tool, outside - cyl(R + 0.25, length))
        blocked(tool, outside - cyl(R - 0.15, length))
        print(name, "socket probe, window, nose, test ring and closed wall passed")


if __name__ == "__main__":
    jaw()
    layout()
    sleeves()
