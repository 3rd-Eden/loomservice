from manifold3d import Manifold as M, CrossSection as C, Mesh
import numpy as np, trimesh as t
from pathlib import Path


def cyl(r, h, x=0, y=0, z=0):
    return M.cylinder(h, r, r, 96).translate((x, y, z))


def box(x, y, z, a, b, c):
    return M.cube((a, b, c)).translate((x, y, z))


def soft(pts, r):
    return C([pts]).offset(-r).offset(r, quality=64)


def lathe(p):
    return M.revolve(C([p]), 128)


def contour(p):
    return C([p])


def rect(a, b, c, d):
    return contour([(a, b), (c, b), (c, d), (a, d)])


def bead(x, y, r):
    return C.circle(r, 48).translate((x, y))


def line(points, rad):
    m = C()
    for p, q in zip(points, points[1:]):
        m += (bead(*p, rad) + bead(*q, rad)).hull()
    return m


def roundin(s, r):
    return s.offset(r, quality=64).offset(-r, quality=64)


def orient(obj, x=7):
    return obj.rotate((0, -90, 0)).translate((x, 0, 0))


def read(p):
    m = t.load(p)
    return M(Mesh(m.vertices.astype("f"), m.faces.astype("uint32")))
