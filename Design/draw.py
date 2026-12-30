import bpy as b, sys, math as m, os, numpy as np
from mathutils import Vector, Matrix
from pathlib import Path

b.ops.wm.read_factory_settings(use_empty=True)
S = b.context.scene
S.render.engine = "CYCLES"
S.cycles.samples = 6
S.cycles.use_denoising = True
S.cycles.max_bounces = 4
S.render.resolution_percentage = 100
S.view_settings.look = "AgX - Medium High Contrast"
S.world = b.data.worlds.new("studio")
S.world.use_nodes = True
S.world.node_tree.nodes.get("Background").inputs[0].default_value = (
    0.48,
    0.53,
    0.62,
    1,
)
S.world.node_tree.nodes.get("Background").inputs[1].default_value = 0.38


def mat(name, c, r=0.38, metal=0, grain=0):
    a = b.data.materials.new(name)
    a.use_nodes = True
    nodes = a.node_tree.nodes
    link = a.node_tree.links.new
    p = nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*c, 1)
    p.inputs["Roughness"].default_value = r
    p.inputs["Metallic"].default_value = metal
    if grain:
        tex = nodes.new("ShaderNodeTexCoord")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = grain
        link(tex.outputs["Object"], noise.inputs[0])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.2
        bump.inputs["Distance"].default_value = 0.045
        link(noise.outputs[0], bump.inputs["Height"])
        link(bump.outputs[0], p.inputs["Normal"])
    return a


wall = mat("powder coat", (0.089, 0.102, 0.117), 0.44, 0.38, 4)
cab = mat("cabinet", (0.042, 0.049, 0.061), 0.34, 0.42)
black = mat("rubber", (0.007, 0.009, 0.012), 0.54)
graph = mat("graphite", (0.034, 0.042, 0.053), 0.37, 0, 6)
clip = mat("clips", (0.022, 0.027, 0.035), 0.33, 0, 6)
orange = mat("orange", (0.96, 0.155, 0.009), 0.32, 0, 5)
steel = mat("steel", (0.55, 0.59, 0.63), 0.25, 0.9)
paper = mat("labels", (0.84, 0.83, 0.76))
wood = mat("oak", (0.43, 0.218, 0.088), 0.42)
n = wood.node_tree.nodes
link = wood.node_tree.links.new
t = n.new("ShaderNodeTexCoord")
v = n.new("ShaderNodeVectorMath")
v.operation = "MULTIPLY"
v.inputs[1].default_value = (0.009, 0.35, 0.08)
link(t.outputs["Object"], v.inputs[0])
f = n.new("ShaderNodeTexNoise")
link(v.outputs[0], f.inputs[0])
f.inputs["Scale"].default_value = 1
r = n.new("ShaderNodeValToRGB")
r.color_ramp.elements[0].color = (0.19, 0.075, 0.022, 1)
r.color_ramp.elements[1].color = (0.76, 0.45, 0.18, 1)
link(f.outputs[0], r.inputs[0])
link(r.outputs[0], n.get("Principled BSDF").inputs["Base Color"])


def put(o, ma, bev=0):
    o.data.materials.append(ma)
    if bev:
        mod = o.modifiers.new("edge", "BEVEL")
        mod.width = bev
        mod.segments = 3
        mod.limit_method = "ANGLE"
        mod.harden_normals = True
    return o


def cube(pos, dim, ma, be=0):
    b.ops.mesh.primitive_cube_add(size=1, location=pos)
    o = b.context.object
    o.dimensions = dim
    b.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return put(o, ma, be)


def cyl(pos, rad, l, ma):
    b.ops.mesh.primitive_cylinder_add(
        vertices=80, radius=rad, depth=l, location=pos, rotation=(0, m.pi / 2, 0)
    )
    o = b.context.object
    for p in o.data.polygons:
        p.use_smooth = len(p.vertices) == 4
    return put(o, ma, 0.22)


def tube(coords, rad, ma):
    cu = b.data.curves.new("line", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = rad
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(coords) - 1)
    sp.points.foreach_set("co", np.c_[coords, np.ones(len(coords))].astype("f").ravel())
    o = b.data.objects.new("line", cu)
    S.collection.objects.link(o)
    return put(o, ma)


def light(pos, aim, w, h, pow, col):
    d = b.data.lights.new("soft", "AREA")
    d.shape = "RECTANGLE"
    d.size = w
    d.size_y = h
    d.energy = pow * 1e6
    d.color = col
    o = b.data.objects.new("soft", d)
    S.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(aim) - o.location).to_track_quat("-Z", "Y").to_euler()


# Blender world axes are right, into the wall, up.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import routes as r

root = Path(__file__).resolve().parents[1]
work = root / ".venv/figures"
preview = "--preview" in sys.argv
wanted = set(x for x in sys.argv[1:] if not x.startswith("--"))
teal = mat("pad", (0.012, 0.45, 0.36), 0.37, 0, 6)
blue = mat("retainer", (0.04, 0.31, 0.78), 0.34, 0, 6)
leaf = mat("spring", (0.27, 0.57, 0.23), 0.35, 0, 5)
silver = mat("washer", (0.65, 0.69, 0.74))
plastic = mat("connector", (0.31, 0.345, 0.36), 0.37, 0, 3)
gasket = mat("silicone", (0.64, 0.27, 0.11), 0.41)
brass = mat("contacts", (0.64, 0.53, 0.26), 0.26, 0.74)
braid = mat("braid", (0.019, 0.024, 0.030), 0.51, 0.06, 5)
grey = mat("back", (0.165, 0.195, 0.235))
tape = mat("tape", (0.08, 0.31, 0.8), 0.54)
colors = [
    mat("wire" + str(i), c, 0.38)
    for i, c in enumerate(
        [
            (0.94, 0.16, 0.03),
            (0.13, 0.5, 0.77),
            (0.91, 0.67, 0.029),
            (0.037, 0.53, 0.235),
            (0.82, 0.83, 0.76),
            (0.48, 0.07, 0.29),
        ]
    )
]
cam = b.data.cameras.new("cam")
ob = b.data.objects.new("cam", cam)
S.collection.objects.link(ob)
S.camera = ob
cam.clip_end = 5000


def clean():
    for o in list(S.objects):
        if o.type not in ("CAMERA", "LIGHT"):
            b.data.objects.remove(o, do_unlink=True)


def setup():
    light((-310, -350, 425), (120, -40, 0), 520, 260, 4.4, (1, 0.91, 0.8))
    light((630, -290, 145), (180, -70, 0), 300, 400, 3.8, (0.78, 0.9, 1))
    light((0, -244, 160), (0, -50, -65), 850, 36, 1.3, (1, 0.97, 0.94))
    light((-370, -127, -133), (80, 0, 0), 300, 350, 1.25, (0.78, 0.85, 1))


def view(name, pos, aim, lens, width=1560, height=1000, samples=10):
    ob.location = pos
    ob.rotation_euler = (Vector(aim) - ob.location).to_track_quat("-Z", "Y").to_euler()
    cam.lens = lens
    S.render.resolution_x = width
    S.render.resolution_y = height
    S.cycles.samples = 3 if preview else samples
    S.render.resolution_percentage = 42 if preview else 100
    S.render.filepath = str(work / (name + ("_preview" if preview else "") + ".png"))
    b.ops.render.render(write_still=True)


def cad(n, ma, dx=0, dz=0, dist=0, angle=0):
    b.ops.wm.stl_import(filepath=str(work / (n + ".stl")))
    o = b.context.object
    put(
        o,
        ma,
        (
            0
            if n.startswith("wheel")
            or n in ("frame", "rigid", "jaw_top", "cut_top", "button", "comb", "branch")
            else 0.035
        ),
    )
    o.location = (dx, -dist, dz)
    o.rotation_euler.y = -m.radians(angle)
    return o


def panel(x0, x1, z0, z1):
    # Build one thin sheet with rolled hole edges, open to the dark space behind it.
    pitch = r.P
    h = pitch / 2
    facets = 24

    def grid(t):
        return t / max(abs(t[0]), abs(t[1])) * h

    vertices = []
    faces = []
    outer = []
    inner = []
    for a in np.linspace(0, 2 * m.pi, facets, endpoint=False):
        v = np.array([m.cos(a), m.sin(a)])
        outer.append(grid(v))
        inner.append(v)
    unit = []
    for ring, dist, rad in [
        (outer, 0, 1),
        (inner, 0, 2.77),
        (inner, 0.19, 2.6),
        (inner, 1.2, 2.6),
    ]:
        unit.extend([(x * rad, dist, z * rad) for x, z in ring])
    tilefaces = [
        (
            i + j * facets,
            (i + 1) % facets + j * facets,
            (i + 1) % facets + (j + 1) * facets,
            i + (j + 1) * facets,
        )
        for j in range(3)
        for i in range(facets)
    ]
    for x in np.arange(x0, x1 + 1) * pitch - 8.35:
        for z in np.arange(z0, z1 + 1) * pitch + 20:
            base = len(vertices)
            vertices.extend((u + x, d, v + z) for u, d, v in unit)
            faces.extend(tuple(idx + base for idx in face) for face in tilefaces)
    data = b.data.meshes.new("perforated panel")
    data.from_pydata(vertices, [], faces)
    o = b.data.objects.new("panel", data)
    S.collection.objects.link(o)
    put(o, wall)
    cube((150, 11, 0), (2100, 10, 1100), black)


def mount(x=0, z=0):
    for n, ma in [("base", graph), ("key", orange), ("left", clip), ("right", clip)]:
        cad(n, ma, x, z)


def clamp(name="example", angle=0, pull=0, x=0, z=0):
    mount(x, z)
    for n, ma in [("hub", graph), ("washer", silver), ("keeper", blue)]:
        cad(n, ma, x, z)
    for n, ma in [
        ("rigid", orange),
        ("retracted" if pull else "leaf", orange),
        ("wheel_" + name, graph),
        ("pad_" + name, teal),
    ]:
        cad(n, ma, x, z, pull, angle)


def connector(width, length, depth, x=0, z=0, angle=0, ways=6):
    # Simplified shell. The latch faces out, mating end left and seal end right.
    g = width / 2 - 16
    L = length / 2
    M = Matrix.Translation((x, 0, z)) @ Matrix.Rotation(-m.radians(angle), 4, "Y")

    def block(u, v, w, a, h, d, ma, bev=0.5):
        o = cube((u, -62 - w, g + v), (a, d, h), ma, bev)
        o.matrix_world = M @ o.matrix_world

    def bush(u, v, w, rad, l, ma):
        o = cyl((u, -62 - w, g + v), rad, l, ma)
        o.matrix_world = M @ o.matrix_world

    block(0, 0, -1.7, length - 3, width, depth - 3.4, plastic, 1.15)
    block(-L + 1.6, 0, -1.7, 3.2, width - 0.15, depth - 3.6, plastic, 0.56)
    block(-L - 0.02, 0, -1.7, 0.58, width - 2, depth - 5.3, graph, 0.36)
    block(-L - 0.35, 0, -1.7, 0.4, width - 4, depth - 6.7, orange, 0.15)
    block(L - 1.6, 0, -1.7, 3.2, width - 0.1, depth - 3.6, plastic, 0.6)
    block(L - 0.15, 0, -1.7, 0.75, width - 2, depth - 5.45, graph, 0.34)
    # latch and side ribs
    w = depth / 2 - 3.4
    block(-5.4, 0, w + 0.57, 3.2, 6, 2.13, plastic)
    block(0.6, 0, w + 1.74, 16.3, 6.1, 1.38, plastic)
    for i in [3.2, 5.2, 7.2]:
        block(i, 0, w + 2.72, 0.87, 6.1, 0.7, plastic, 0.18)
    for i in [-1, 1]:
        block(0.1, i * 4.68, w + 0.52, 17, 1.3, 1.18, plastic, 0.3)
        block(-11.4, i * 4, w + 0.28, 2.4, 1.5, 0.65, graph, 0.22)
    rows = 2 if ways > 2 else 1
    cols = ways // rows
    if ways == 12:
        rows, cols = 6, 2
    for a in range(rows):
        for j in range(cols):
            v = (a - (rows - 1) / 2) * (5.7 if ways != 12 else 6)
            u = (j - (cols - 1) / 2) * (5.25 if ways == 6 else 5.65) - 1.6
            bush(L + 0.4, v, u, 2.27, 1.55, black)
            bush(L + 1.32, v, u, 1.6, 0.68, grey)
            bush(-L - 0.63, v, u, 1.72, 0.65, black)
            bush(-L - 0.98, v, u, 0.98, 0.14, brass)
    return M


def braid_cover(line, rad, bands):
    coords = np.stack((line[:, 0], -line[:, 2], line[:, 1]), axis=1)
    tube(coords, rad * 0.96, braid)
    lengths = np.r_[0, np.cumsum(np.linalg.norm(np.diff(coords, axis=0), axis=1))]
    # Crossed PET braid. The illustrated wraps keep the loose ends together.
    L = np.linspace(0, lengths[-1], int(lengths[-1] * 3.6))
    loc = np.stack([np.interp(L, lengths, c) for c in coords.T], axis=1)
    delta = np.gradient(loc, axis=0)
    delta /= np.linalg.norm(delta, axis=1)[:, None]
    norm = np.stack((-delta[:, 2], np.zeros(len(L)), delta[:, 0]), axis=1)
    count = 9 if rad > 3 else 7
    for s in (-1, 1):
        for j in range(count):
            a = s * L / rad + 2 * m.pi * j / count
            ring = np.cos(a)[:, None] * norm
            ring[:, 1] = np.sin(a)
            pts = (
                loc
                + ring
                * (rad * 0.966 + s * 0.022 * np.sin(2 * L / rad * count))[:, None]
            )
            o = tube(pts, 0.115, graph)
            o.data.bevel_resolution = 1
    for x, w in bands:
        i = np.argmin(abs(line[:, 0] - x))
        cyl((x + w / 2, -line[i, 2], line[i, 1]), rad + 0.14, w, black)
        cyl((x + w * 0.64, -line[i, 2], line[i, 1]), rad + 0.18, 1.6, tape)


def harness():
    for i, line in enumerate(r.leads()):
        coords = np.stack((line[:, 0], -line[:, 2], line[:, 1]), axis=1)
        tube(coords, r.lead_r, colors[i])
        x, y, z = coords[-1]
        if i >= 2:
            cyl((x - 0.3, y, z), 1.85, 4.8, gasket)
            for k in [-2, 0, 2]:
                cyl((x + k - 0.3, y, z), 2.02, 0.52, gasket)
            cyl((x + 3, y, z), 1.28, 3.4, steel)
            cyl((x + 8.8, y, z), 0.86, 8.5, steel)
            for k in [3.45, 4.7]:
                cyl((x + k, y, z), 1.43, 0.6, steel)
            cube((x + 6.6, y - 0.9, z), (2.7, 0.4, 0.7), steel, 0.1)
    for line, rad, bands in r.jackets():
        braid_cover(line, rad, bands)


def board(large=False):
    if large:
        panel(-39, 93, -20, 59)
    else:
        panel(-23, 77, -30, 27)
    clamp()
    connector(r.gap, r.width, 22.63)
    for n, (x, z) in list(r.stations.items())[1:]:
        mount(x, z)
        cad(n.lower(), orange, x, z)
    harness()




def strip(coords, width, thickness, material):
    tangent = np.gradient(coords, axis=0)
    normal = np.cross(tangent, [1, 0, 0])
    normal /= np.linalg.norm(normal, axis=1)[:, None]
    verts = []
    quads = []
    for i, (point, n) in enumerate(zip(coords, normal)):
        for s, t in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
            verts.append(point + (s * width / 2, 0, 0) + t * thickness * n / 2)
        if i:
            k = i * 4
            for j in range(4):
                a, b1 = k + j, k + (j + 1) % 4
                quads.append((a-4, a, b1, b1-4))
    quads.extend([(0, 1, 2, 3), tuple(range(len(verts)-1, len(verts)-5, -1))])
    data = b.data.meshes.new("shrink tubing")
    data.from_pydata(verts, [], quads)
    o = b.data.objects.new("flattened tube", data)
    S.collection.objects.link(o)
    put(o, material, 0.13)


def wound(x, z, width, t, index):
    radius = r.winding(width, t)
    lead = r.feed(width, t)
    end = np.column_stack((x + lead[:, 0], -lead[:, 2], z + lead[:, 1]))
    if width == 32:
        # Wind back and forth. Stop the outer layer at the centre.
        turns = np.linspace(37.5, 0, 37 * 100 + 51)
        across = (0.25 - np.abs(((turns + 7.5) % 30) / 30 - 0.5)) * 30 * 1.94
        d = radius - 1.96 * (
            r.smooth(turns, 7.25, 7.75) + r.smooth(turns, 22.25, 22.75)
        )
        ang = turns * 2 * m.pi
        coil = np.column_stack((x + across, -65 + d * np.cos(ang), z + d * np.sin(ang)))
        tube(np.vstack([coil, end[1:]]), t / 2, colors[index])
    else:
        turns = np.linspace(10, 0, 1650)
        d = radius - turns * 1.22
        ang = turns * 2 * m.pi
        coil = np.column_stack(
            (np.full_like(ang, x), -65 + d * np.cos(ang), z + d * np.sin(ang))
        )
        strip(np.vstack([coil, end[1:]]), 31 if index == 6 else 27, t,
              black if index == 6 else colors[4])


def stores():
    for x, w, t, color in r.supplies:
        z = r.rack_height
        for n, ma in [
            ("plate", graph), ("arm", orange), ("brake", orange),
            ("key0", graph), ("key1", graph), ("drum", graph), ("cap", graph),
            ("guide", graph), ("park", teal),
            *((f"plug{i}", clip) for i in range(6))
        ]:
            cad(f"reel{w}_{n}", ma, x, z)
        wound(x, z, w, t, color)


def bench():
    board(large=True)
    stores()
    # Bench top and lower trim. The fixture positions are independent
    # of the specific worktop finish or the width of the cabinet.
    cube((170, -357, -163), (2200, 726, 42), wood, 3)
    cube((170, -4.5, -133), (2200, 15, 20), cab, 2)
    cube((170, -6.5, -123.3), (2200, 10, 1.9), steel, 0.4)


def reel_change(step):
    panel(-21, 33, -24, 21)
    # Right and left are as viewed from the bench. Unload the guide first.
    for name, material in [
        ("plate", graph), ("arm", orange), ("brake", orange),
        ("key0", graph), ("key1", teal), ("drum", graph), ("cap", graph),
        ("guide", graph), *((f"plug{i}", clip) for i in range(6))
    ]:
        if (step >= 2 and name == "key1") or (step == 3 and name == "arm"):
            continue
        sx = sy = outward = 0
        if name == "key1":
            sy = 43
        if step == 2 and name == "arm":
            sx = 20
        if step == 3 and name in ("drum", "cap"):
            sx = 10
            outward = 48
        sy += r.rack_height - round(r.rack_height / r.P) * r.P
        cad("reel32_" + name, material, sx, sy, outward)


def execute(name):
    return __name__ == "__main__" and (not wanted or name in wanted)


setup()
if execute("Bench"):
    bench()
    view("Bench", (508, -1080, 348), (231, -45, 99), 52, 2320, 1710, 12)
    clean()
for index in (1, 2, 3):
    key = f"Change{index}"
    if execute(key):
        reel_change(index)
        view(key, (165, -336, 128), (0, -69, -1), 54, 1280, 1110, 10)
        clean()
if any(execute(i) for i in ("Board", "Saddle", "Comb", "Former", "Working")):
    board()
    for name, pos, aim, lens, w, h in [
        ("Board", (252, -810, 127), (215, -53, 7), 45, 2250, 980),
        ("Saddle", (293, -255, 99), (184, -54, 8), 60, 1440, 1020),
        ("Comb", (448, -265, 5), (331, -57, -22), 57, 1440, 1020),
        ("Former", (358, -297, 94), (425, -59, -14), 49, 1440, 1020),
        ("Working", (-126, -301, 74), (7, -51, 23), 53, 1440, 1120),
    ]:
        if execute(name):
            view(name, pos, aim, lens, w, h)
    clean()


def backdrop():
    cube((0, 42, 0), (2600, 6, 1300), grey)


if execute("Thread"):
    backdrop()
    cad("cut_top", orange)
    cad("wheel_load", graph)
    view("Thread", (-124, -108, 75), (0, -62, 53), 110, 1440, 940)
    clean()
if execute("Bore"):
    backdrop()
    cad("jaw_top", orange)
    view("Bore", (-58, -126, 171), (0, -62, 57), 106, 1440, 940)
    clean()
if execute("Load"):
    backdrop()
    cad("wheel_load", graph)
    cad("pad_load", teal, dist=13.7)
    view("Load", (101, -111, 71), (0, -69, 15), 89, 1440, 940)
    clean()
if execute("Catch"):
    backdrop()
    cad("wheel_load", graph)
    cad("pad_cut", teal)
    view("Catch", (-97, -83, 51), (0, -62, 16), 126, 1440, 940)
    clean()
if execute("Pad"):
    backdrop()
    cad("wheel_load", graph)
    cad("pad_load", teal)
    view("Pad", (90, -31, 47), (0, -62, 16), 106, 1440, 940)
    clean()
if execute("Snap"):
    backdrop()
    cad("pad_load", teal)
    view("Snap", (29, -92, 109), (0, -61, 15), 91, 1440, 940)
    clean()
if execute("Stack"):
    backdrop()
    for n, ma, d, h in [
        ("hub", graph, 0, 0),
        ("frame", orange, 43, 0),
        ("washer", silver, 74, 0),
        ("keeper", blue, 102, 0),
    ]:
        cad(n, ma, 0, h, d)
    view("Stack", (283, -224, 114), (0, -75, 16), 54, 1780, 960)
    clean()
if execute("Foot"):
    panel(-16, 21, -14, 14)
    for n, ma in [("base", graph), ("left", clip), ("right", clip)]:
        cad(n, ma)
    cad("hub", orange, 36)
    view("Foot", (114, -182, 92), (18, -15, 3), 78, 1340, 1020)
    clean()
if execute("Key"):
    panel(-16, 21, -14, 14)
    for n, ma in [("base", graph), ("left", clip), ("right", clip)]:
        cad(n, ma)
    cad("key", teal, 0, 39)
    cad("hub", orange)
    view("Key", (87, -172, 67), (0, -15, 27), 43, 1340, 1020)
    clean()
if execute("Keeper"):
    panel(-16, 15, -14, 14)
    mount()
    cad("hub", graph)
    cad("rigid", orange)
    cad("leaf", leaf)
    cad("washer", silver)
    cad("keeper", blue, dz=18)
    view("Keeper", (102, -188, 38), (0, -42, 7), 86, 1440, 1020)
    clean()
for name, dist in [("Seated", 0), ("Pulled", 3)]:
    if execute(name):
        panel(-14, 14, -13, 14)
        mount()
        for n, ma in [("hub", graph), ("washer", silver), ("keeper", blue)]:
            cad(n, ma)
        cad("rigid", orange, dist=dist)
        cad("leaf" if not dist else "retracted", leaf, dist=dist)
        view(name, (154, -59, 18), (0, -31, 5), 92, 1310, 960)
        clean()
if execute("Angles"):
    panel(-39, 40, -23, 18)
    for n, x, angle, g, length, depth, pins in [
        ("dt2", -154.8, 0, 15.01, 28.4, 15.95, 2),
        ("dtp4", 0, 30, 22.05, 34.65, 24.38, 4),
        ("dt12", 154.8, 90, 40.56, 30.94, 18.19, 12),
    ]:
        clamp(n, angle, x=x)
        connector(g, length, depth, x, 0, angle, pins)
    view("Angles", (47, -483, 91), (5, -48, 24), 34, 1990, 755)
    clean()
