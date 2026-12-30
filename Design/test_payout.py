"""Clearance checks in millimetres. These do not predict spring force."""

import numpy as np
from geometry import box, cyl
import spools as sp
from payout import drum, blade, brake_arm, perimeter, polar, TIP, PITCH, park
from wall import guide


def clear(a, b):
    v = abs((a ^ b).volume())
    assert v < 1e-5, v


def run():
    pad = blade().slice(13)
    rim = perimeter().rotate(TIP - 180).translate((65, 0))

    def overlap(i, lift):
        wheel = rim.translate((-65, 0)).rotate(i).translate((65, 0))
        return (pad.translate(polar(TIP, lift)) ^ wheel).area()

    assert overlap(0, 0.6) < 1e-6 and overlap(1, 0.6) > 1
    assert overlap(-1, 0.6) < 1e-6 and overlap(-5, 0.6) > 0.3
    for i in np.linspace(0, PITCH, 101):
        assert overlap(i, 3) < 1e-6
    for w, sw, sh in [(32, 8, 6), (64, 46, 8)]:
        d = drum(w)
        cap = sp.springcap().rotate((180, 0, -40)).translate((0, 0, w + 4))
        clear(d, cap)
        annulus = cyl(24, w - 0.2, z=2.1) - cyl(22.04, w, z=2)
        clear(d + cap, annulus)
        clear(d, box(19.7, -50, 2.1, 0.35, 50, w - 0.2).rotate((0, 0, 94)))
        clear(d, sp.sector(sp.ring(19.68, 20.07, 2.1, w + 1.9), 94, 133))
        arm = (
            brake_arm()
            .rotate((0, -90, 0))
            .rotate((0, 0, 180))
            .translate((-(w / 2 + 14), 0, 0))
        )
        clear(arm, sp.plate(w))
        clear(arm, sp.pin().translate((-(w / 2 + 9), 0, 4.95)))
        width = park(w).bounding_box()[5]
        wedge = (
            park(w)
            .rotate((90, 0, 90))
            .translate((max(44, sw + 16) / 2 - width / 2, 26, -4))
        )
        clear(wedge, guide(sw, sh))
        print(w, "mm passed")


if __name__ == "__main__":
    run()
