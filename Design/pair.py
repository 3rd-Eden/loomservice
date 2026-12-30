"""Pair twister, mm. Cut wire only. The spring motion is an estimate.

Local U points out of the wall, V up, P along the wires towards the wheel.
P=0 is the rear face of the moving grip. The spindle prints in +P and
the wheel in -P. as_wall maps these coordinates to the other fixtures.
"""

from functools import lru_cache

from geometry import M, C, box, bead, contour, rect, cyl, roundin, soft, np
import loom

axis = 84.0
travel = 55.0
front = 25.0
wall_width = 14.0
bearing_length = 26.0
neck = front + bearing_length + travel  # 106
end = neck + 31
outer = 44.4
stop_radius = 16.7
radius = 14.0
flat = 11.4
fit = 0.38
cap_fit = 0.32
channel = 5.30
wire_floor = 1.15
key_y = 17.5
key_u = -9.2
key_p = neck + 12.0
button_stroke = 7.6
button_t = 7.6
pad_open = 0.179
midpoint = -19.0
hinge_y = 10.6
hinge_t = 1.72


def as_wall(obj, x=0, angle=0, height=0):
    return (
        obj.mirror((0, 0, 1))
        .rotate((0, -90, 0))
        .rotate((angle, 0, 0))
        .translate((x, height, axis))
    )


def rimmed(p, h, w=0.35):
    """Short chamfers on both axial faces. Outline is otherwise constant."""
    a = w + 0.05
    core = p.simplify(0.009).offset(-w, quality=30).simplify(0.009).extrude(h - 2 * a)
    bevel = M.cylinder(a, 0, w, 18).translate((0, 0, -a)) + M.cylinder(a, w, 0, 18)
    return core.translate((0, 0, a)).minkowski_sum(bevel)


def disk(r):
    return C.circle(r, 160)


def mirror_y(part):
    return part.mirror((0, 1))


def mount():
    return loom.heel().translate((-axis, 0))


def foot(profile):
    return loom.keyed(profile.translate((axis, 0))).translate((-axis, 0, 0))


@lru_cache
def beam(anchor=False):
    # A thin web separates the two jackets. The rear heel ties the two
    # vertical springs to the central post. The levers can move separately.
    p = soft(
        [
            (-44.5, -5.15),
            (-44.5, 5.15),
            (-7.3, 5.15),
            (-4.3, 1.15),
            (8.5, 1.15),
            (8.5, -1.15),
            (-4.3, -1.15),
            (-7.3, -5.15),
        ][::-1],
        0.83,
    )
    for s in (-1, 1):
        p += bead(6.6, 0.47 * s, 1.055)
    # Stops limit the squeeze. They are part of the central web.
    p += soft(
        [
            (-44.1, -6.18),
            (-39.5, -6.18),
            (-38, -5),
            (-38, 5),
            (-39.5, 6.18),
            (-44.1, 6.18),
        ],
        0.72,
    )
    if anchor:
        p += mount() + soft(
            [
                (-62, -10),
                (-46, -5.15),
                (-31, -5.15),
                (-31, 5.15),
                (-46, 5.15),
                (-62, 10),
            ],
            1.8,
        )
    return roundin(p, 1.3).simplify(0.004)


@lru_cache
def lever():
    # A wide round contact and straight thumb surface. Never grip a contact.
    p = soft(
        [
            (-44, 10.6),
            (-39, 10.6),
            (-32, 14.4),
            (-13.8, 14.4),
            (-6.2, 6.1),
            (-1.1, 4.0),
            (7.5, 7.25),
            (7.5, 11.1),
            (-4, 13.8),
            (-12.4, 19.5),
            (-34, 19.5),
            (-41.5, 17.4),
        ],
        1.4,
    )
    p += bead(-0.35, 8.0, 6.0)
    for u in (-40, -37.4, -34.8):
        p += bead(u, 17.8 + (u + 40) * 0.28, 0.88)
    return roundin(p, 0.65).simplify(0.004)


def rotate2(a):
    s, c = np.sin(a), np.cos(a)
    return np.array([[c, -s], [s, c]])


def at(point, a):
    center = np.array([midpoint, hinge_y])
    return center + rotate2(a) @ (np.asarray(point) - center)


@lru_cache(maxsize=256)
def arm(a=0):
    # Circular bend between the flat parts of the lever. Keep the two
    # ends tangent. Deflected positions are for the guide and checks only.
    v0, v1 = 4.25, 16.95
    f = np.linspace(0, 1, 25)
    ang = a * f
    if a:
        r = (v1 - v0) / a
        x = midpoint - r * (1 - np.cos(ang))
        y = v0 + r * np.sin(ang)
    else:
        x = midpoint + 0 * f
        y = v0 + (v1 - v0) * f
    web = np.column_stack((x, y))
    t = hinge_t / 2 * np.column_stack((np.cos(ang), np.sin(ang)))
    p = contour([*(web + t), *(web - t)[::-1]])
    grip = (
        lever()
        .translate((-midpoint, -v1))
        .rotate(float(np.degrees(a)))
        .translate(web[-1])
    )
    return (p + grip).simplify(0.002)


def grip_profile(anchor=False, top=0, bottom=0):
    p = beam(anchor) + arm(top) + mirror_y(arm(bottom))
    # Blend the four hinge roots. Keep fillets out of the jacket clearances.
    roots = rect(-25, -18, -13, 18)
    return (p + roundin(p ^ roots, 1.55)).simplify(0.004)


def wire(d, side=1, u=0, lift=0):
    return bead(u, side * (wire_floor + d / 2 + 0.015 + lift), d / 2)


@lru_cache
def loaded(d):
    lo, hi = 0, pad_open
    for _ in range(18):
        mid = (lo + hi) / 2
        if (arm(mid) ^ wire(d)).area() > 1e-6:
            lo = mid
        else:
            hi = mid
    return hi


@lru_cache(maxsize=10)
def holder(top=0, bottom=0):
    return foot(grip_profile(True, top, bottom))


def throat(w=channel, back=-4.5):
    return soft([(back, -w), (58, -w), (58, w), (back, w)], 1.6)


def drive_profile(c=0):
    return disk(radius + c) ^ rect(-18, -18, 18, flat + c)


def pin_window():
    return box(key_u - 2.7, -32, key_p - 3.1, 5.4, 64, 6.2)


@lru_cache
def stem():
    # A tapered shoulder grows from the fixed web of the jaw. It never
    # bridges over or touches the two spring levers in their flexing area.
    root = box(-16.5, -4.32, -0.6, 10.0, 8.64, 0.63)
    band = cyl(stop_radius, 1.0, z=front - 1)
    shoulder = (root + band).hull()
    # Two walls of the notch take the torque when parked. Keep both
    # shoulders vertical so torque cannot simply cam the catch up.
    body = (
        (drive_profile() - rect(-3.42, 8.95, 3.42, 18))
        .extrude(end - front + 0.2)
        .translate((0, 0, front - 0.2))
    )
    slot = throat().extrude(end + 1)
    return (shoulder + body) - slot - pin_window()


@lru_cache(maxsize=10)
def spindle(top=0, bottom=0):
    return (
        rimmed(grip_profile(False, top, bottom), 14, 0.32).translate((0, 0, -14))
        + stem()
    )


def bush_profile():
    root = mount() + soft(
        [(-63, -10), (-35, -12.5), (-12, -16.2), (-9, 22), (-39, 13), (-63, 10)], 2.3
    )
    lock = soft([(-13.2, 8), (-12.0, 38), (12.0, 38), (13.2, 8)][::-1], 2.4)
    p = roundin(root + disk(20.6) + lock, 3.8)
    private = p - disk(radius + fit) - rect(0, -6.4, 35, 6.4)
    return private.offset(-0.8, quality=64).offset(0.8, quality=64).simplify(0.004)


def latch_passage():
    side = [
        (8.42, 9),
        (8.42, 18),
        (7.61, 19.1),
        (7.61, 22.45),
        (8.42, 23.75),
        (8.42, 25.78),
        (6.93, 25.78),
        (6.93, 43),
    ]
    opening = contour(side + [(-x, y) for x, y in reversed(side)])

    # Close the roof from both sides in the print direction. The small
    # flat at the crown is 1.8 mm. Both sets of rails guide the button.
    def roof(r, v0, v1):
        peak = 11.18 + (r - 0.9) * 1.12
        q = contour(
            [(-r, 2.82), (r, 2.82), (r, 11.18), (0.9, peak), (-0.9, peak), (-r, 11.18)]
        )
        return q.extrude(v1 - v0).rotate((90, 0, 0)).translate((0, v1, 0))

    return opening.extrude(21) ^ (roof(8.42, 9, 25.78) + roof(6.93, 25.78, 43))


@lru_cache
def bearing():
    # Use the same keyed 14 mm heel. Extend the bearing toward the wheel
    # to reduce the angle through which the spindle can rock. A shallow
    # relief separates two 6 mm lands. The slot stays open along its length.
    collar = bush_profile() ^ disk(20.35)
    extra = collar.extrude(bearing_length - wall_width + 0.55).translate(
        (0, 0, wall_width - 0.55)
    )
    arch = (
        (bush_profile() ^ rect(-13.5, 6, 13.5, 40))
        .extrude(8.75)
        .translate((0, 0, wall_width - 0.55))
    )
    body = foot(bush_profile()) + extra + arch
    land = bearing_length - 6
    mid = cyl(radius + fit + 0.55, land - 0.85 - 6, z=6)
    mid += M.cylinder(0.85, radius + fit + 0.55, radius + fit, 128).translate(
        (0, 0, land - 0.85)
    )
    return body - latch_passage() - mid


def park_side(flex=0):
    # Two opposed teeth pass a shallow waist between the two seats. The
    # upper stop is square so an ordinary lift does not remove the key.
    def limb(u, v):
        t = np.clip((35 - v) / 18.1, 0, 1)
        return (u - flex * t * t * (1.5 - 0.5 * t), v)

    outline = [
        (4.78, 13.93),
        (6.37, 13.93),
        (6.6, 14.18),
        (6.6, 14.8),
        (8.08, 16.65),
        (8.08, 17.05),
        (7.48, 17.9),
        (6.6, 17.9),
    ]
    pts = [limb(x, y) for x, y in outline]
    pts += [limb(6.6, y) for y in [19, 22, 25, 28, 31, 34, 36, 39]]
    pts += [limb(4.78, y) for y in [39, 35, 32, 29, 26, 23, 20, 17, 14]]
    return contour(pts)


def park_profile(flex=0):
    arm = park_side(flex)
    p = arm + arm.mirror((1, 0)) + rect(-3.03, 9.35, 3.03, 39)
    # The shoulders clear the D flat. Even if both spring tips move in,
    # these shoulders cannot enter the wire channel a quarter turn away.
    p += rect(-6.40, 11.83, 6.40, 13.08)
    head = soft([(-19.5, 38.10), (19.5, 38.10), (20.5, 44), (-20.5, 44)], 1.6)
    for n in range(-2, 3):
        head += bead(4 * n, 43.72, 0.87)
    head += rect(-6.60, 35, 6.60, 40)
    return (p + head + roundin((p + head) ^ rect(-11, 27, 11, 45), 0.56)).simplify(
        0.002
    )


@lru_cache
def button():
    return park_profile().extrude(button_t)


def cross_profile(flex=0):
    # Keep both flexible prongs in the plane of the bed.
    def point(u, v):
        t = np.clip((5 - v) / 22.0, 0, 1)
        return (u - flex * t * t * (1.5 - 0.5 * t), v)

    side = [
        (1.0, -21.95),
        (2.0, -21.95),
        (3.36, -18.95),
        (3.36, -17.90),
        (2.35, -17.90),
    ]
    pts = [point(x, y) for x, y in side]
    pts += [point(2.35, y) for y in [-16, -12, -8, -4, 0, 5, 18.1]]
    pts += [point(0.92, y) for y in [18.1, 5, 0, -4, -8, -12, -16, -20]]
    finger = contour(pts)
    p = finger + finger.mirror((1, 0)) + rect(-2.35, 5, 2.35, 18.1)
    p += soft([(-4.55, 17.7), (4.55, 17.7), (4.55, 20.9), (-4.55, 20.9)], 0.65)
    return (p + roundin(p ^ rect(-5, 1, 5, 24), 0.83)).simplify(0.002)


@lru_cache
def cross_pin():
    return cross_profile().extrude(5.5)


def wheel_profile():
    p = disk(outer)
    for i in range(20):
        if i % 5:
            a = np.pi * i / 10
            p -= C.circle(10, 72).translate((52.45 * np.cos(a), 52.45 * np.sin(a)))
    p -= rect(0, -5.72, 55, 5.72)
    for v in [-31.6, 31.6]:
        p -= C.circle(10.25, 96).translate((0, v))
    for u in [-31, 31]:
        for v in [14.5, -14.5]:
            p -= C.circle(6.25, 72).translate((u, v))
    return roundin(p, 1.4).offset(-1, quality=48).offset(1, quality=48).simplify(0.012)


@lru_cache
def wheel():
    # Face on bed. The boss leaves 22 mm between the wheel and bearing
    # at the short end of the travel. The pin sits behind the wire path.
    rim = rimmed(wheel_profile(), 9, 0.5).translate((0, 0, end - 9))
    hub = (disk(22.7) ^ rect(-24, -key_y, 24, key_y)) - rect(0, -5.72, 28, 5.72)
    boss = hub.extrude(22.2).translate((0, 0, neck))
    bore = drive_profile(cap_fit).extrude(34).translate((0, 0, neck - 1))
    return (rim + boss) - bore - pin_window()


def models():
    return {
        "Turn_anchor": holder(),
        "Turn_spindle": spindle().translate((0, 0, 14)),
        "Turn_bearing": bearing(),
        "Turn_wheel": wheel().rotate((180, 0, 0)).translate((0, 0, end)),
        "Turn_park": button(),
        "Turn_pin": cross_pin(),
    }


def key_pose(flex=0):
    return cross_profile(flex).extrude(5.5).translate((key_u, 0, key_p - 2.75))


def place_button(stroke=0, flex=0):
    return (
        park_profile(flex)
        .extrude(button_t)
        .translate((0, stroke, (wall_width - button_t) / 2))
    )


def shaft_at(feed=0):
    return -wall_width / 2 - front - feed


def fitted(feed=0, angle=0, stroke=0, gap=0, anchor_x=-344.0):
    a = loaded(gap) if gap else 0
    return {
        "Turn_anchor": as_wall(holder(a, a), anchor_x - 7),
        "Turn_bearing": as_wall(bearing(), -7),
        "Turn_park": as_wall(place_button(stroke), -7),
        "Turn_spindle": as_wall(spindle(a, a), shaft_at(feed), angle),
        "Turn_wheel": as_wall(wheel(), shaft_at(feed), angle),
        "Turn_pin": as_wall(key_pose(), shaft_at(feed), angle),
    }
