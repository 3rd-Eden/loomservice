"""Portable, offline WebGL inspection view, built from the CAD solids."""

from pathlib import Path
import base64, json, zlib
import numpy as np
from geometry import box, soft
import fit
import clamp as c


def encode(m):
    mesh = m.to_mesh()
    pts = mesh.vert_properties[:, :3].astype("<f4")
    faces = mesh.tri_verts.astype("<u4")
    data = pts.tobytes() + faces.tobytes()
    return [len(pts), base64.b64encode(zlib.compress(data, 3)).decode()]


def page():
    models = {
        "base": fit.base,
        "key": fit.key,
        "plugL": fit.plugs[0],
        "plugR": fit.plugs[1],
        "hub": c.hub,
        "washer": c.w,
        "keeper": c.k,
        "rigid": c.rigid,
        "leaf": c.leaf(1.3),
        "loaded": c.leaf(4.3),
        "wheel": c.bolt,
        "shoe": c.click_pad(),
        "cut": c.rigid ^ box(0, 20, 0, 20, 50, 80),
        "unstressed": c.leaf(0),
        "pressed": c.leaf(1.6),
        "spread": c.clip2(0.62).translate((0, 0, 41.4)),
        "box": soft([(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)], 0.07)
        .extrude(1)
        .translate((0, 0, -0.5)),
    }
    for i in sorted(set(flex for _, flex in fit.pad_motion())):
        mesh = c.click_pad(i / 10)
        if i:
            models[f"shoe{i}"] = mesh
        models[f"half{i}"] = mesh ^ box(0, -16, 0, 18, 32, 12)
    template = Path(__file__).with_name("viewer.html").read_text()
    template = template.replace("__SLIDE__", json.dumps(fit.pad_motion()))
    template = template.replace("__PIVOT__", json.dumps(fit.pivot_steps))
    return template.replace("__REFS__", json.dumps(fit.housings)).replace(
        "__DATA__",
        json.dumps({k: encode(v) for k, v in models.items()}, separators=(",", ":")),
    )
