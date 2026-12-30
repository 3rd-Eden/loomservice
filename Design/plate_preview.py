"""Small orthographic previews of the actual plate meshes, in the two filaments."""

import struct
import zlib
import numpy as np
from ams import PALETTE, slot


def png(rgba):
    """Write a standard RGBA thumbnail without a desktop renderer."""

    def chunk(tag, data):
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data))
        )

    h, w, _ = rgba.shape
    rows = b"".join(b"\0" + row.tobytes() for row in rgba)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(rows, 6))
        + chunk(b"IEND", b"")
    )


def spans(start, stop):
    """Expand integer scan intervals. Exclude the upper endpoint on shared edges."""
    first = np.ceil(start).astype(int)
    length = np.maximum(0, np.ceil(stop).astype(int) - first)
    row = np.repeat(np.arange(len(length)), length)
    return row, np.arange(len(row)) + (first + length - np.cumsum(length))[row]


def draw(surface, vertices, faces, material):
    # Cull back faces, then split each projected triangle at its middle vertex.
    tri = vertices[faces]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    front = n[:, 2] > 1e-8
    n = n[front]
    tri = tri[front]
    intensity = (n @ [-0.38, 0.64, 0.66]) / np.linalg.norm(n, axis=1)
    shade = np.clip(np.rint(132 + 120 * intensity), 43, 255).astype(int)
    tri = np.take_along_axis(tri, tri[:, :, 1].argsort(axis=1)[:, :, None], axis=1)
    a, b, c = tri.transpose(1, 0, 2)
    i, y = spans(a[:, 1], c[:, 1])
    split = y < b[i, 1]
    left = np.where(split[:, None], a[i], b[i])
    right = np.where(split[:, None], b[i], c[i])

    def interpolate(p, q):
        return p + (q - p) * ((y - p[:, 1]) / (q[:, 1] - p[:, 1]))[:, None]

    p, q = interpolate(a[i], c[i]), interpolate(left, right)
    j, x = spans(np.minimum(p[:, 0], q[:, 0]), np.maximum(p[:, 0], q[:, 0]))
    depth = p[j, 2] + (x - p[j, 0]) * (q[j, 2] - p[j, 2]) / (q[j, 0] - p[j, 0])
    # Store quantized depth above the material index and brightness.
    key = np.rint(depth * 8192).astype(np.int64) * 512 + 256 * material + shade[i[j]]
    np.maximum.at(surface, (y[j], x), key)


def render(items, size=384, *, eye=(0.24, -0.43, 0.87), up=(0, 0, 1), frame=None):
    side = size * 2
    eye = np.array(eye, dtype=float)
    eye /= np.linalg.norm(eye)
    right = np.cross(up, eye)
    right /= np.linalg.norm(right)
    matrix = np.array([right, np.cross(eye, right), eye]).T
    meshes = [(np.asarray(m.vertices) @ matrix, m) for _, m in items]
    lo = np.min([v.min(0) for v, _ in meshes], 0)
    hi = np.max([v.max(0) for v, _ in meshes], 0)
    scale = side * 0.94 / max((hi - lo)[:2])
    center = (lo + hi) / 2
    if frame is not None:
        # Keep the camera still while the parts move.
        target, width = frame
        center = np.asarray(target) @ matrix
        scale = side / width
    surface = np.zeros((side, side), dtype=np.int64)
    for v, m in meshes:
        faces = np.asarray(m.faces)
        material = slot(m.metadata["part"]) - 1
        mask = m.face_attributes.get("recess")
        projected = (v - center) * scale + [side / 2, side / 2, side * 2]
        if mask is not None:
            draw(surface, projected, faces[mask], 1 - material)
            faces = faces[~mask]
        draw(surface, projected, faces, material)
    base = np.array([list(bytes.fromhex(c[1:])) for _, c in PALETTE])
    light = np.arange(256)[:, None]
    lookup = np.clip(
        base[:, None, :] * (light + 8) // 235 + (light * light) // 2800, 0, 255
    )
    lookup[:, 0] = 0
    rgb = (
        lookup.reshape(-1, 3)[surface[::-1] % 512]
        .reshape(size, 2, size, 2, 3)
        .sum((1, 3))
    )
    count = (surface[::-1] > 0).reshape(size, 2, size, 2).sum((1, 3))[:, :, None]
    return png(
        np.concatenate(
            [rgb // np.maximum(count, 1), (255 * count + 2) // 4], axis=2
        ).astype("uint8")
    )
