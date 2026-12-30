"""Interference and stroke checks in the installed coordinates.

The spring and hook curves approximate the shape during motion. These
checks do not measure drag, cutting performance, spring life or safety.
"""

from tape_press import *


def clear(a, b, step):
    v = abs((a ^ b).volume())
    assert v < 0.0001, (step, v)


def stop(a, b, step):
    assert (a ^ b).volume() > 0.05, step


def assemble(frame, key):
    a = half(True)
    b = half(False)
    # A fillet must never fuse a leaf to a stud tower.
    assert a.genus() == 0 and b.genus() == 2, "spring or cover blocked"
    g = gauge(0.65, holes=False)
    for dx in np.linspace(5, 0, 9):
        clear(a + g, b.translate((dx, 0, LOCK)), ("lid on", dx))
    for z in np.linspace(LOCK, 0, 13):
        clear(a + g, b.translate((0, 0, z)), ("slide", z))
    stop(a, b.translate((1.1, 0, 0)), "stud heads must catch")
    stop(frame, b.translate((0, 0, 1.5)), "guide must block the unlock motion")
    for dy in (50, 34, 21, 10, 3, 0):
        clear(frame, (a + b + g).translate((0, dy, 0)), ("insert", dy))
    clear(frame, key, "key seat")
    for dx in (-1, 1):
        stop(frame, key.translate((dx, 0, 0)), "head or catch")

    # Approximate the squeeze along the hook. Check passage from the left.
    def flex(x, y, z):
        if z > 66 and x > 0:
            z -= 1.4 * min(1, x / 13.35)
        return x, y, z

    flexed = key.warp(lambda p: flex(*p))
    for dx in np.linspace(-33, 0, 18):
        clear(frame, flexed.translate((dx, 0, 0)), ("latch pass", dx))
    print("Cover path, studs, guard, key path and capture passed")


def mount(frame):
    holder = wall.tape(19).translate(HOLDER)
    for x, y, dx, dy in MOUNTS:
        pin = wall.plug.rotate((180, 0, 0)).translate((x, y, 13))
        clear(frame, pin, "plug")
        clear(frame, cyl(6, 84, x, y, 10.05), "access")
    # In the illustration the core radius is 28 mm. At any shaft contact,
    # even with a 76 mm clear core and a 100 mm outside diameter, the roll
    # cannot touch the body or obstruct the pickup gap.
    clear(cyl(81, 22, *HOLDER[:2], 14), frame, "swing")
    clear(
        holder,
        cyl(44.2, 19, HOLDER[0], -44.2, 15) - cyl(28.02, 21, HOLDER[0], -44.2, 14),
        "roll",
    )
    # Probe the open side of the finger recess. An adhesive strip bridges it.
    clear(frame, box(-32.8, -8.7, 14, 19.5, 8.5, 75), "under the tail")
    print("Plug access, roll clearance and pickup gap passed")


def travel(frame, key):
    ram = half(True, 0) + half(False, 0)
    stop(key, ram.translate((0, 0.6, 0)), "top limit")
    for width in (5, 10, 19):
        # Include lateral roll movement and side loading from the front.
        for start in (SEAT, 15, 36 - width):
            path = box(-54, 0.01, start, 104, 0.45, 85)
            clear(frame, path, "throat")
            clear(ram + gauge(), path, "rest")
            # Highest edge with the spine pushed up to the pocket ceiling.
            high = 7.6 + ((start + width) - 9.55) * S0 / C0 + 0.35 / C0
            assert high - STROKE < -0.9, (width, high - STROKE)
    for down in np.linspace(0, STROKE, 13):
        tray = half(True, down)
        cover = half(False, down)
        assert tray.genus() == 0 and cover.genus() == 2, down
        moving = tray + cover
        clear(moving, frame, ("slide", down))
        clear(moving, key, ("spring", down))
        clear(tray, cover, ("joint", down))
        for lift, shift, side in ((-0.17, -0.4, -0.575), (0.35, 0.4, -0.325)):
            g = gauge(0.65, lift, shift, side, False).translate((0, -down, 0))
            clear(moving, g, ("pocket", down))
            for x in (-0.37, 0.37):
                clear(frame, g.translate((x, 0, 0)), ("edge", down, x))
        if down == STROKE:
            stop(frame, moving.translate((0, -0.1, 0)), "feet")
            g = gauge(0.65, 0, 0, -0.45, False).translate((0, -down, 0))
            stop(g, box(-3, 0, 14, 6, 0.25, 22), "working zone")
    print("5 / 10 / 19 mm, 13 stroke samples, blade limits and both stops passed")


if __name__ == "__main__":
    f, k = body(), latch()
    assemble(f, k)
    mount(f)
    travel(f, k)
