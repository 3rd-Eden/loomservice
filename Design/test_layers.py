"""Look for disconnected sections that start in midair in print orientation.

This is a check on the STL, before slicer settings, infill and bridging.
Only the mid-plane of each nominal layer is sampled. This check cannot
predict how much the roof of a hole will sag, or measure layer adhesion.
"""

from pathlib import Path
import json
import numpy as np
from geometry import read

ROOT = Path(__file__).resolve().parents[1]


def sections(name, part, height):
    first = 0.20
    lower = part.slice(first / 2)
    assert lower.area() > 0, (name, "no footprint")
    minimum = 1
    for z in np.arange(first + height / 2, part.bounding_box()[5], height):
        current = part.slice(z)
        for island in current.decompose():
            area = island.area()
            if area < 1e-5:
                continue
            overlap = (island ^ lower).area() / area
            assert overlap > 0.001, (name, height, z, island.bounds())
            minimum = min(minimum, overlap)
        lower = current
    return minimum


def run():
    manifest = json.loads((ROOT / "manifest.json").read_text())
    plates = manifest["plates"]
    for name in dict.fromkeys(
        [
            *plates["Harness"]["parts"],
            *plates["Branch_set"]["parts"],
            *plates["Turn_set"]["parts"],
            *plates["Tape_set"]["parts"],
            *plates["Pull_set"]["parts"],
            *plates["Tape_park"]["parts"],
        ]
    ):
        item = read(ROOT / "docs/Parts" / (name + ".stl"))
        assert not item.is_empty()
        ratios = [sections(name, item, h) for h in (0.16, 0.20)]
        print(name, "minimum section overlap", *(round(x, 3) for x in ratios))


if __name__ == "__main__":
    run()
