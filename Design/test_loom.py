"""Exercise the same heads and routing used by the assembly illustrations."""

import numpy as np
from geometry import orient, bead, rect, cyl, lathe
from scipy.spatial import cKDTree
from test_clamp import clear, test_install, blocked
import fit as f
import loom as l
import routes as r


def check_shelves(m):
    p = m.slice(7)
    for h in [-10, 24]:
        for diam in [2, 6, 12, 16, 18]:
            cable = bead(0, 0, diam / 2)
            y = h + diam / 2 + 0.1
            for d in np.arange(0, 8.51, 0.25):
                assert (cable.translate((62, y + d)) ^ p).area() < 1e-6
            for z in np.arange(62, 92, 0.25):
                assert (cable.translate((z, y + 8.5)) ^ p).area() < 1e-6
            assert (cable.translate((77, y)) ^ p).area() > 0.05
    print("Both shelves clear a lift and forward exit for 2–18 mm reference bundles")


def check_comb(m):
    # The outer pad is fixed. Each lead is swept sideways through the
    # entrance while its own spring deflects. Do not thread the terminals.
    p = m.slice(7)
    assert p.num_contour() == 2, p.num_contour()  # foot split by the through keyway
    for level in l.SLOTS:
        throat = rect(69.8, level - 4.60, 70.2, level - 3.86)
        assert (p ^ throat).area() < 1e-6
        assert (p ^ bead(70, level - 3.85, 0.75)).area() > 0.08
        assert (p ^ bead(45, level - 2.45, 2.1)).area() < 1e-6
    for diam in [1.5, 2, 2.5, 3, 3.5, 4, 4.2, 4.5]:
        rise = diam - 0.75
        assert not (
            l.tongue(rise).translate((0, 6)) ^ l.rack() ^ rect(35, 0, 86, 12)
        ).area()
        lifted = l.comb_side(rise)
        assert lifted.num_contour() == 1
        finger = lifted ^ rect(36, 0, 85, 12)
        for z in np.arange(43, 85, 0.25):
            assert (finger ^ bead(z, 1.35 + diam / 2, diam / 2)).area() < 1e-6, (
                diam,
                z,
            )
    print("Six open throats. Modelled spring clearance for 1.5–4.5 mm jacket diameters")


def check_former(m):
    # A full wrap with slack has to clear the front lip during removal.
    winding = lathe([(25.04, 54), (37, 54), (37, 70), (25.04, 70)])
    clear(winding, m)
    blocked(winding.translate((0, 0, 12)), m)
    clear(lathe([(26.5, 54), (39, 54), (39, 92), (26.5, 92)]), m)
    print("Former clears the winding band and releases after adding slack")


def layout():
    b = l.branch()
    c = l.comb()
    post = l.former()
    heads = [orient(b), orient(c), post]
    for obj in heads:
        test_install(obj)
    check_shelves(b)
    check_comb(c)
    check_former(post)
    # Check that the six paths remain separate, including the junction.
    paths = list(r.leads())
    for i, wire in enumerate(paths):
        for other in paths[:i]:
            assert cKDTree(wire).query(other)[0].min() > 2 * r.lead_r
    # Verify an approach from the right and unimpeded key removal from above.
    fixtures = [
        [
            f.base,
            f.key,
            *f.plugs,
            f.c.hub,
            f.c.frame,
            f.c.k,
            f.c.w,
            f.screw(r.gap),
            f.pad(r.gap),
        ]
    ]
    fixtures.extend([[*f.wall_parts, h] for h in heads])
    modules = []
    for group, (x, y) in zip(fixtures, r.stations.values()):
        q = [obj.translate((x, y, 0)) for obj in group]
        for other in modules:
            for a in q:
                clear(a, *other)
        modules.append(q)
    # A head needs 26 mm of side travel and a key needs 51 mm upward.
    for i, g in enumerate(modules):
        others = [m for j, h in enumerate(modules) if i != j for m in h]
        for dx in [0, 14, 27]:
            for head in g[4:]:
                clear(head.translate((dx, 0, 0)), *others)
        for dy in [0, 26, 52]:
            clear(g[1].translate((0, dy, 0)), *others)
    # The fully opened knob sweeps <118 mm. Check a 130 mm keep-out disc.
    for parts in modules[1:]:
        clear(cyl(130, 100), *parts)
    # Check the swept bundle centre lines against the head profiles in
    # their path. The example dimensions are independent of electrical use.
    for head, name in zip([b, c], ["Branch", "Comb"]):
        x, y = r.stations[name]
        profile = head.slice(7)
        for line, rad, _ in [*r.jackets(), *((q, r.lead_r, []) for q in r.leads())]:
            for u, v, w in line[np.abs(line[:, 0] - x) < 7 + rad]:
                assert (bead(w, v - y, rad) ^ profile).area() < 0.0001, (
                    name,
                    u,
                    v,
                    w,
                    rad,
                )
    ox, oy = r.stations["Former"]
    for path, rad, _ in [*r.jackets(), *((q, r.lead_r, []) for q in r.leads())]:
        assert np.min(np.linalg.norm(path[:, :2] - [ox, oy], axis=1)) >= 25 + rad
    print("Working layout and clamp sweep checked")


if __name__ == "__main__":
    layout()
