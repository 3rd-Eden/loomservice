"""Check the legacy friction clip on smooth drums."""

import numpy as np
from spools import barrel, clip44, mounted, box, sector, ring, CLIP_TIP


def feed(angle):
    # Approximate the installed ring as in mounted(). A 2 mm strip approaches
    # tangent to the lip for 55 mm. Its 28 mm width starts at the fixed flange.
    a = -angle * 22.575 / 23.275
    tangent = box(24.85, -55, 2.01, 2, 55, 28).rotate((0, 0, a))
    # Thin leader to the pinch point without deforming the spring tongue.
    leader = sector(ring(24.64, 25, 2.01, 30.01), a, a + 22)
    return tangent, leader


def run():
    clip = mounted(clip44())
    path = feed(CLIP_TIP)
    for strip in path:
        assert abs((strip ^ clip).volume()) < 1e-5, "Channel entrance blocked"
    for width in (32, 64):
        drum = barrel(50, 22, width)
        assert abs((clip ^ drum).volume()) < 1e-5
        for direction in [-2, 2]:
            assert (clip.rotate((0, 0, direction)) ^ drum).volume() < 1e-5
        print(width, "mm drum: no flange key or ramp")
    print("Feed path clear")


if __name__ == "__main__":
    run()
