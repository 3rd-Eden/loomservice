"""Positions of the existing reel hardware in the full bench illustration.

Use assembly coordinates from fit.py. Nothing here changes the printable parts.
"""

import numpy as np
import spools as sp
import payout
import routes
import wall


def wedge_pose(width, thickness):
    # Seat the taper where it fills the remaining slot at the top face.
    slot, big = (6, 6.3) if width == 32 else (8, 8.5)
    z = 12 - (slot - thickness - 1.3) * 27 / (big - 1.3)
    return z, 26 + thickness / 2


def unit(width, thickness):
    """All parts relative to the projected spindle centre on the panel."""
    over = width / 2 + 14

    def left(m):
        return m.rotate((0, -90, 0)).rotate((0, 0, 180)).translate((-over, 0, 0))

    # Show the running clearance used by test_payout. Model only the
    # deflected pawl, with a fixed root at the rear of the printed arm.
    lift = np.array([*payout.polar(payout.TIP, 0.6), 0])

    def flex(point):
        f = np.clip((point[1] - 8) / 25, 0, 1)
        return point + f * f * (3 - f) * 0.5 * lift

    pawl = payout.blade().refine_to_length(2).warp(flex)
    yield "brake", left(sp.arm() + pawl)
    yield "arm", sp.arm().rotate((0, -90, 0)).translate((over, 0, 0))
    yield "plate", sp.plate(width)
    for i, side in enumerate((-1, 1)):
        yield f"key{i}", sp.pin().translate((side * (over - 5), 0, 4.95))
    yield "drum", spin(payout.drum(width), width)
    cap = sp.springcap().rotate((180, 0, -40)).translate((0, 0, width + 4))
    yield "cap", spin(cap, width)
    sw, sh = (8, 6) if width == 32 else (46, 8)
    center = max(44, sw + 16) / 2
    drop = routes.guide_drop
    guide = wall.guide(sw, sh)
    wedge = payout.park(width)
    height, depth = wedge_pose(width, thickness)
    wedge = wedge.rotate((90, 0, 90)).translate(
        (center - wedge.bounding_box()[5] / 2, depth, height)
    )
    for k, item in (("guide", guide), ("park", wedge)):
        yield k, item.rotate((90, 0, 180)).translate((center, drop, 0))
    plug = wall.plug.rotate((180, 0, 0))
    for j, y in enumerate((31, 31 - 7 * routes.P, drop + 23)):
        for i, (x, _) in enumerate(wall.MOUNTS):
            yield f"plug{2*j+i}", plug.translate((x, y, 13))


def spin(m, width):
    return (
        m.rotate((0, 0, payout.TIP))
        .rotate((0, 90, 0))
        .translate((-width / 2 - 2, 0, 65))
    )
