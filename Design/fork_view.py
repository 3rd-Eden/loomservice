"""Show the installed heads from one angle. The print previews show loose parts."""

import subprocess
from pathlib import Path

import fit
import forks
import plate_preview
from geometry import orient, t


def assembly(kind, slide=0, lift=0, bridge=0):
    yield "Base", fit.base
    for plug in fit.plugs:
        yield "Plug", plug
    yield kind, orient(forks.fork(kind)).translate((slide, 0, 0))
    if lift is not None:
        yield "Key", fit.key.translate((0, lift, 0))
    if kind == "Closed" and bridge is not None:
        # The 1.6 mm end stop rests just outside the right face at x = 7.
        yield "Bridge", orient(forks.cap, 8.73 + bridge)


def view(parts, frame):
    items = []
    for name, solid in parts:
        data = solid.to_mesh()
        mesh = t.Trimesh(data.vert_properties[:, :3], data.tri_verts, process=False)
        mesh.metadata["part"] = name
        items.append((name, mesh))
    return plate_preview.render(items, eye=(-0.84, 0.49, 0.50), up=(0, 1, 0), frame=frame)


def publish(folder):
    folder.mkdir(exist_ok=True, parents=True)
    for name in ("Open", "Retaining", "Closed"):
        (folder / (name + ".png")).write_bytes(view(assembly(name), ((0, 7, 36), 95)))


def demonstration():
    """Export the optional README demonstration with FFmpeg."""
    target = Path(__file__).resolve().parents[1] / "docs/Guides/Forks/Fit.gif"
    frames = []
    for step in range(3):
        for i in range(13):
            remaining = 1 - (i/12)**2 * (3 - 2*i/12)
            slide = 36 * remaining if step == 0 else 0
            lift = [None, 48 * remaining, 0][step]
            bridge = 26 * remaining if step == 2 else None
            setup = list(assembly("Closed", slide, lift, bridge))
            for j, (name, a) in enumerate(setup):
                for other, b in setup[:j]:
                    if (a ^ b).volume() > 0.001:
                        raise ValueError(f"{name} intersects {other} at {step}/{i}")
            frame = view(setup, ((7, 25, 33), 132))
            frames.extend([frame] * (4 if i == 0 else 6 if i == 12 else 1))
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", "14",
        "-c:v", "png", "-i", "-", "-filter_complex",
        "split[fg][bg];[bg]drawbox=color=0xeff3ff:t=fill:replace=1[paper];"
        "[paper][fg]overlay=format=rgb,split[a][b];[a]palettegen[p];"
        "[b][p]paletteuse=dither=none", "-loop", "-1", str(target)
    ], input=b"".join(frames), check=True)


if __name__ == "__main__":
    demonstration()
