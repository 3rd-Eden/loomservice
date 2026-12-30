"""Paint existing surface triangles. The CAD and the STL stay unchanged."""

import numpy as np
import ams

# The number of disconnected surfaces guards against missing marks or a mask
# spilling into another feature. The second entry is the text in the library.
DETAILS = {
    "Press_body": (2, "Feed and stroke arrows"),
    "Pull_guard": (1, "Pull direction arrow"),
    "Carrier": (4, "Two pinch grooves on each side"),
    "Turn_wheel": (2, "Rims of the two large finger openings"),
}
# Bambu Studio's unsplit triangle codes for the first two project filaments.
CODES = {1: "4", 2: "8"}


def contrast(name):
    return 3 - ams.slot(name)


def select(mesh):
    """Select features before the plate packer moves or rotates the mesh."""
    name = mesh.metadata["part"]
    if name not in DETAILS:
        return
    x, y, z = (np.asarray(mesh.triangles) - mesh.bounds[0]).transpose(2, 0, 1)
    _, h, height = mesh.extents
    if name in ("Press_body", "Pull_guard"):
        # The arrow floor and the walls that lead from it to the front face.
        depth = 0.75 if name == "Press_body" else 0.72
        mask = np.abs(z.min(axis=1) - (height - depth)) < 0.0001
    elif name == "Carrier":
        # In the print pose the cylinder axes run parallel to Y, just outside
        # the two broad faces. Include the curved walls and their recessed end caps.
        dx = np.minimum(abs(x - 2.5), abs(x - 6.0))
        dz = np.minimum(z, height - z) * 20 / height
        radius = np.hypot(dx, dz + 0.62)
        mask = (np.abs(radius - 1.35) < 0.002).all(axis=1) & (
            np.ptp(z, axis=1) > 0.00001
        )
    elif name == "Turn_wheel":
        # The slot shortens the +X side of the wheel. Reference the uncut
        # crown for the centre. Include the 0.5 mm chamfers on both faces.
        crown = x[y < 0.002]
        centre = (crown.max() + crown.min()) / 2
        radius = np.hypot((x / centre - 1) * 44.4, np.abs(y - h / 2) - 31.6)
        mask = (np.abs(radius - 10.25) < 0.58).all(axis=1) & (np.ptp(z, axis=1) > 0.001)
    count, _ = DETAILS[name]
    if not mask.any():
        raise ValueError(f"{name} has no painted recesses")
    surfaces = mesh.submesh([mask], append=True).split(
        only_watertight=False, repair=False
    )
    if len(surfaces) != count or any(m.area < 12 for m in surfaces):
        raise ValueError(f"Check the {count} recessed areas on {name}")
    mesh.face_attributes["recess"] = mask


def code(mesh):
    name = mesh.metadata["part"]
    if name in DETAILS:
        return CODES[contrast(name)]
    return None
