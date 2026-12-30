"""Fit checks for the passive cutter. These cannot establish physical safety."""

from pull_cut import *
from test_tape import clear, stop


def install(f, a, b, k):
    g = blade(0.65, holes=False)
    for x in np.linspace(5, 0, 9):
        clear(b.translate((x, 0, LOCK)), a + g, "place cover")
    for d in np.linspace(LOCK, 0, 12):
        clear(b.translate((0, 0, d)), a + g, "close cover")
    stop(a, b.translate((1.1, 0, 0)), "stud heads")
    stop(f, b.translate((0, 0, 1.5)), "capture")
    ab = a + b + g
    for rise in np.linspace(-45, 0.32, 17):
        clear(f, ab.translate((0, rise, 0)), "insert")
    for x in (-0.37, 0.37):
        clear(f, ab.translate((x, 0, 0)), "side float")
    stop(f, ab.translate((0, 0.45, 0)), "shoulders")
    stop(k, ab.translate((0, -0.1, 0)), "downward load")
    clear(k, f + ab, "key seat")
    for x in (-1, 1):
        stop(f, k.translate((x, 0, 0)), "key retention")

    def flex(p):
        x, y, z = p
        if z > 34 and x > 0:
            z -= 1.4 * min(1, x / 13.35)
        return x, y, z

    squeezed = k.warp(flex)
    for dx in np.linspace(-35, 0, 15):
        clear(
            f + ab.translate((0, 0.32, 0)), squeezed.translate((dx, 0, 0)), "pass key"
        )
    for x, y, dx, dy in MOUNTS:
        pin = wall.plug.rotate((180, 0, 0)).translate((x, y, 13))
        clear(f + k + ab, pin, "front plug")
        if y < -40:
            stop(ab.translate((0, -18, 0)), pin, "plug must block cartridge removal")
        clear(f + k + ab, cyl(6, 84, x, y, 10.05), "plug access")
    clear(f, cyl(81, 22, *press.HOLDER[:2], 14), "roll swing")
    print("Cover, blade, cartridge, stops, key, four plugs and roll swing passed")


def draw(f, a, b, k):
    fixed = f + k + a + b
    for width in (5, 10, 19):
        for start in (SEAT, 15, 36 - width):
            # Sweep a taut strip from in front of the cutter to the rear stop.
            web = box(-55, 0.62, start, 115, 0.45, 90 - start)
            clear(fixed, web, "level entry")
            clear(blade(holes=False), web, "draw above the edge")
            # A strip turning down around the edge. Check the lowest and
            # highest permitted blade positions over the width of the roll.
            for z in [start, start + width]:
                for q, x in [(-0.16, -0.325), (0.28, -0.575)]:
                    edge = -0.70 - (z - 9.55) * SA / CA - q / CA
                    assert edge + 0.32 < 0, "edge above inlet land"
                    path = contour(
                        [
                            (PAD_EDGE, 0),
                            (x, edge),
                            (62, edge - 0.82 * (62 - x)),
                            (62, edge - 0.82 * (62 - x) + 0.45),
                            (x, edge + 0.45),
                            (PAD_EDGE, 0.45),
                        ]
                    )
                    clear(fixed, path.extrude(0.1).translate((0, 0, z)), "downward cut")
    # The pickup space must remain clear up to the open front face.
    clear(fixed, box(-38.8, -16.7, 13.7, 25.5, 16.6, 84), "tail pickup")
    # Check that a downward pull can bring the tape onto the blade.
    stop(blade(holes=False), box(-1, -2.5, 14, 2, 2.5, 22), "working edge")
    for drop in (-0.16, 0.28):
        for z in (-0.38, 0.38):
            clear(a + b, blade(0.65, z, drop, holes=False), "blade fit")
    print("5 / 10 / 19 mm, level entry, downward path and pickup space passed")


def slot(f, a, b):
    # Look into the mouth at three heights. Inspect the active zone and the
    # whole entry ramp. Test the lowest part of the mouth across its width.
    clear(f, box(-12.9, -2.14, 82.6, 25.8, 7.36, 1), "flared entry")
    clear(f, box(-12.9, 0.01, SEAT, 25.8, 2.33, 46), "inlet")
    stop(f, box(-12, 2.36, 15, 24, 0.1, 27), "roof stays low over blade")
    stop(f, box(-7, 7.45, 44, 14, 0.18, 12), "guard skin")
    clear(f, box(-12, 7.67, 42, 24, 3.8, 26), "slim roof")
    # Tape enters vertically offset and is guided to a level position at
    # the throat, with the working span clear of the blade and both lips.
    fixed = f + a + b + blade(holes=False)
    for approach in (
        [(60, 0.68), (75, 0.68), (83, -1.7), (87, -1.7)],
        [(60, 1.10), (76, 3.25), (83, 4.52), (87, 4.52)],
    ):
        web = contour(approach + [(z, y + 0.45) for z, y in reversed(approach)])
        clear(fixed, solid(web, -17, 17), "approach through mouth")
    print("Both entry angles, hood section and 2.35 mm throat passed")


def keep(f, a, b, k):
    for w in (5, 10, 19):
        for z in (SEAT, 36 - w):
            # Two inlet lands support the roll end on either side of the recess.
            for x in (-45, -12.9):
                stop(f, box(x, -0.1, z, 5.25, 0.1, w), "roll parking land")
                clear(f, box(x, 0, z, 5.25, 0.5, w), "roll end")
            # Move the severed strip clear before lowering it to the rest.
            # Allow for an 8 mm free tab above an 8 mm contact patch.
            for shift in (0, 1.5, 3):
                y = rest_y(30) + shift
                parked = contour(
                    [
                        (30, y),
                        (53, y - 0.82 * 23),
                        (53, y - 0.82 * 23 + 0.45),
                        (30, y + 0.45),
                    ]
                )
                tape = parked.extrude(w).translate((0, 0, z))
                clear(f + a + b + k, tape, "set strip down")
                if shift == 0:
                    stop(f, tape.translate((0, -0.08, 0)), "catch strip")
    # Test the press area, access to the latch and pickup below the pad.
    clear(f, cyl(7, 28, 21, -34, 16), "latch access")
    clear(f, cyl(9, 40, 52, -57, 12), "free end")
    m = rack()
    for x, dx in wall.MOUNTS:
        clear(m, cyl(6, 35, x, 11, 10.05), "rack plug access")
        clear(m, wall.plug.rotate((180, 0, 0)).translate((x, 11, 13)), "rack plug fit")
    for x in RACK_PADS:
        tab = box(x - 9.5, -68, 32, 19, 68, 0.22)
        clear(m, tab, "room for a hanging strip")
        stop(m, tab.translate((0, 0, -0.15)), "rack contact")
        clear(m, box(x - 10, -50, 13, 20, 36, 19), "behind hanging strip")
    print("Roll lands, key access, rest and three strip positions passed")


def guards(f, a, b):
    # A rigid sphere touching the edge has its largest possible separation
    # in the XY plane. Expand the solid sections by its radius. If no point
    # in a disk of possible centres survives, the sphere cannot touch the
    # edge at this station. This is a geometric screen, not a safety rating.
    for z in (14, 16, 24, 34, 36, 41):
        y = -0.70 - (z - 9.55) * SA / CA
        for rise in (0, 0.32):
            for shift in (-0.37, 0.37):
                material = f.slice(z) + (a + b).slice(z).translate((shift, rise))
                blocked = material.offset(4.99, quality=128)
                for side in (-0.9, 0):
                    for dy in (-0.29, 0.17):
                        possible = bead(shift + side, y + rise + dy, 5.02)
                        assert (possible - blocked).area() < 0.001, (
                            z,
                            shift,
                            rise,
                            side,
                            dy,
                        )
    print("10 mm rigid sphere blocked at sampled sections")


if __name__ == "__main__":
    f, a, b, k = guard(), cheek(True), cheek(False), key()
    install(f, a, b, k)
    draw(f, a, b, k)
    slot(f, a, b)
    keep(f, a, b, k)
    guards(f, a, b)
