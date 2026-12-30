"""Check the illustrated upper row against the clamp, head keys and reels."""

import numpy as np
from geometry import box, cyl
from test_clamp import clear, blocked
import fit
import routes
import supply
import wall


def service(width, thickness):
    parts = dict(supply.unit(width, thickness))
    assert len(parts) == 15
    for i, body in enumerate(parts.values()):
        clear(body, *list(parts.values())[:i])

    def others(*exclude):
        return [v for k, v in parts.items() if k not in exclude]

    # The guide and parked material must clear one another at the upper face.
    drop = routes.guide_drop
    mid = routes.feed_depth(width, thickness)
    strip = box(-15.5, drop-routes.tail, mid-thickness/2, 31, routes.tail+12, thickness)
    if width == 32:
        strip = cyl(thickness/2, routes.tail + 12).rotate((-90,0,0)).translate(
            (0, drop-routes.tail, mid)
        )
    clear(strip, *parts.values())
    blocked(parts["park"].translate((0, -0.5, 0)), strip)

    for y in range(0, 43, 2):
        for k in ("key0", "key1"):
            clear(parts[k].translate((0, y, 0)), *others(k))
    # A parked tail can be freed before taking a roll down.
    for y in range(25):
        clear(parts["park"].translate((0, y, 0)), strip, *others("park"))
    # Remove the right-hand key and support the wheel. The arm slides
    # right far enough to clear both the axle and the dovetail.
    blocked(parts["arm"].translate((3, 0, 0)), parts["key1"])
    for x in np.arange(0, 20.25, 0.5):
        clear(parts["arm"].translate((x, 0, 0)), *others("arm", "key1"))
    for d in range(0, 116, 5):
        clear(parts["arm"].translate((20, 0, d)), *others("arm", "key1"))
    for wheel in ("drum", "cap"):
        still = others("arm","key1","cap","drum")
        for x in np.arange(0, 10.1, 0.5):
            clear(parts[wheel].translate((x, 0, 0)), *still)
        for z in range(0, 121, 5):
            clear(parts[wheel].translate((10, 0, z)), *still)
    print(width, "mm reel, wedge, keys, right arm and spool removal passed")
    return parts


def run():
    units = {w: service(w,t) for w,t in sorted({(w,t) for _,w,t,_ in routes.supplies})}
    previous = None
    h = routes.rack_height
    # Use conservative rectangular limits for the whole reel, tail and
    # raised keys, plus the 20 mm right arm travel near the next station.
    for x, w, t, _ in routes.supplies:
        half = w/2 + 14
        envelope = box(
            x-half, h+routes.guide_drop-routes.tail, -4,
            half*2 + 20, 65-routes.guide_drop+routes.tail, 245
        )
        for part in units[w].values():
            assert part.bounding_box()[0] >= -half - 1e-5
            assert part.bounding_box()[3] <= half + 1e-5
        if previous is not None:
            clear(envelope, previous)
        previous = envelope
        clear(cyl(130, 130, z=-5), envelope)
        for a,b in routes.stations.values():
            for dy in [0,26,52]:
                clear(envelope, fit.key.translate((a, b+dy, 0)))
    print("Reel service space, tail clearance, clamp swing and long keys passed")


if __name__ == "__main__":
    run()
