"""Portable side view. Generate each position from the fitted CAD profile."""

from pathlib import Path
import json
from functools import lru_cache

import ams, hold, braid
from hold_path import release, wire_z
from geometry import np, M, Mesh
from guide import groups, descriptions, label
import fit

plates = groups["wrapping"]
examples = (4, 7, 10)
lifted = 22
removed = 40
done = 58

# Two 22 mm clearance circles in the side view. Place the thumb on
# the first pair of ribs so that the takeoff can pass behind the tab.
finger_r = 11.0
thumb_xy = (47.0, 24.9 + finger_r)
finger_xy = (88.5, 2.8 - finger_r)


def pose(d, i):
    """Transfer the load to the tab, lift, take out the wire and let go."""
    # The sample poses illustrate the motion. There is no force law.
    # Include space under the operator's fingertip as the bundle passes.
    opening = min(hold.open_angle, 0.26 + 0.025 * d)
    if i <= 4:
        lever = i / 4
        a = hold.fitted(d, lever)
    else:
        lever = 1.0
        t = np.clip((i - 4) / (lifted - 4), 0, 1)
        a = hold.fitted(d, 1.0) * (1 - t) + opening * t
        if i > removed:
            a = opening * (done - i) / (done - removed)
    outward = np.clip((i - lifted) / (removed - lifted), 0, 1)
    z = wire_z + 49 * outward
    return float(a), lever, float(z), float(release(d, z))


def outline(shape):
    return "".join(
        "M" + " ".join(f"{x:.2f},{y:.2f}" for x, y in loop) + "Z"
        for loop in shape.simplify(0.035).to_polygons()
    )


@lru_cache(maxsize=256)
def frame(a, lever):
    return outline(hold.profile(a, lever)), [
        round(float(v), 3) for v in hold.moved(finger_xy, a, lever)
    ]


def plate(name, items, dimensions):
    """Make a top view of the same meshes that went to the STL and 3MF."""
    title, text = descriptions[name]
    parts = []
    x0, y0, _ = np.min([m.bounds[0] for m in items], axis=0)
    x1, y1, _ = np.max([m.bounds[1] for m in items], axis=0)
    pad = max(x1 - x0, y1 - y0) * 0.06
    bounds = f"{x0-pad:.2f} {-y1-pad:.2f} {x1-x0+2*pad:.2f} {y1-y0+2*pad:.2f}"
    for part in items:
        ident = part.metadata["part"]
        shape = M(Mesh(part.vertices.astype("f"), part.faces.astype("uint32")))
        top = shape.project()
        assert top.area() > 0 and np.allclose(
            top.bounds(), part.bounds[:, :2].ravel(), atol=0.03
        )
        color = ams.color(ident)
        parts.append(
            f'<path data-part="{ident}" d="{outline(top)}" fill="{color}"><title>{label(ident)}</title></path>'
        )
    size = " × ".join(map(str, dimensions))
    return f"""<article class="kit">
<svg data-plate="{name}" role="img" aria-label="{title}, {len(items)} parts, top view" viewBox="{bounds}">
<g transform="scale(1,-1)" fill-rule="evenodd">{"".join(parts)}</g></svg>
<div><span class="label">{len(items)} parts · {size} mm</span><h3>{title}</h3>
<p>{text}</p><div class="downloads"><a download href="../../Print/{name}.3mf">3MF ↓</a><a download href="../../Print/{name}.stl">STL ↓</a></div></div></article>"""


def page(views):
    data = {}
    for d in examples:
        poses = []
        for i in range(done + 1):
            a, lever, z, y = pose(d, i)
            shape, point = frame(a, lever)
            poses.append(
                [
                    shape if i <= lifted or i > removed else "",
                    point,
                    round(z, 3),
                    round(y, 3),
                    round(float(np.degrees(a)), 3),
                ]
            )
        data[str(d)] = poses
    sizes = ""
    for name, trial in (("Small", "3–9"), ("Large", "7–19")):
        R, r, *_ = braid.sizes[name]
        sizes += (
            f'<tr><td><a href="../../Parts/Braid_{name.lower()}.stl">{name}</a></td>'
            f"<td>{2*r:.1f} mm</td><td>{2*R:.1f} mm</td><td>{trial} mm</td></tr>"
        )
    template = Path(__file__).with_name("hold_view.html").read_text()

    def side(m):
        return outline(m.rotate((0, 90, 0)).slice(0))

    return (
        template.replace("{{base}}", side(fit.base))
        .replace("{{key}}", side(fit.key))
        .replace("{{sizes}}", sizes)
        .replace("{{radius}}", str(finger_r * 6.5))
        .replace("{{thumb}}", f"{61+thumb_xy[0]*6.5} {314-thumb_xy[1]*6.5}")
        .replace("{{plates}}", "".join(views[name] for name in plates))
        .replace("{{initial}}", data["7"][0][0])
        .replace("{{poses}}", json.dumps(data, separators=(",", ":")))
        .replace("{{lifted}}", str(lifted))
        .replace("{{removed}}", str(removed))
        .replace("{{done}}", str(done))
    )
