"""Render the published example in two optional filament colors with Blender."""

from pathlib import Path
import sys

import draw as d

preview = "--preview" in sys.argv
requested = {arg for arg in sys.argv[1:] if not arg.startswith("--")}
out = d.work / "site" if preview else Path(__file__).resolve().parents[1] / "docs/studio"
out.mkdir(parents=True, exist_ok=True)
scene = d.S
for obj in list(scene.objects):
    if obj.type == "LIGHT":
        d.b.data.objects.remove(obj, do_unlink=True)

def paint(material, rgb):
    material.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*rgb, 1)


paint(d.wall, (0.005, 0.006, 0.013))
paint(d.graph, (0.022, 0.028, 0.054))
paint(d.orange, (0.003, 0.038, 0.69))
paint(d.teal, (0.98, 0.002, 0.23))
paint(d.blue, (0.97, 0.015, 0.23))
paint(d.tape, (1.0, 0.015, 0.32))
paint(d.plastic, (0.37, 0.425, 0.49))
paint(d.gasket, (1.0, 0.025, 0.32))
for material, shade in zip(d.colors, [(1,.004,.205), (1,.062,.61), (.009,.24,1), (.02,.61,1), (.042,.16,1), (.10,.47,1)]):
    paint(material, shade)
scene.world.node_tree.nodes.get("Background").inputs[1].default_value = 0.16
scene.view_settings.look = "AgX - High Contrast"
scene.render.image_settings.file_format = "WEBP"
scene.render.image_settings.quality = 91
scene.cycles.max_bounces = 3
scene.view_settings.exposure = -1.20
d.wall.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.66

def studio():
    d.light((-35,-290,270),(100,-40,15),285,125,2.4,(.81,.87,1))
    d.light((-100,-74,15),(35,-60,0),40,150,1.35,(1,.002,.22))
    d.light((255,-93,112),(95,-44,0),205,24,0.68,(.04,.21,1))
    d.light((375,-270,42),(230,-74,8),260,175,2.4,(.68,.75,1))
    d.light((550,-57,35),(320,-30,10),60,200,.55,(.14,.25,1))
    d.light((45,-170,-133),(109,-61,30),230,47,.70,(.05,.17,1))

def render(name, eye, target, lens, w=1640, h=1200):
    if requested and name not in requested:
        return
    d.ob.location = eye
    d.ob.rotation_euler = (d.Vector(target)-d.ob.location).to_track_quat("-Z","Y").to_euler()
    d.cam.lens = lens
    d.cam.dof.use_dof = name == "Lead"
    d.cam.dof.focus_distance = (d.Vector((8,-62,0))-d.ob.location).length
    d.cam.dof.aperture_fstop = 0.017
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.cycles.samples = 4 if preview else 11
    scene.render.resolution_percentage = 42 if preview else 100
    scene.render.filepath = str(out / (name + ".webp"))
    d.b.ops.render.render(write_still=True)

studio()
d.board()
render("Lead",(-238,-279,110),(75,-60,10),51,1820,1340)
render("Split",(114,-235,54),(198,-61,5),47)
render("Comb",(387,-218,48),(324,-60,-14),50)
render("Turn",(512,-222,55),(425,-59,-6),49)
render("Path",(220,-766,133),(213,-53,-6),43,1890,770)
d.clean()

if not requested or "Mount" in requested:
    # The plugs have the same pitch as the holes. Pull all parts out on their insertion axes.
    d.cad("base",d.orange)
    d.cad("key",d.teal,dz=25)
    for name in ("left","right"):
        d.cad(name,d.teal,dist=30)
    d.light((48,-43,84),(0,0,9),65,72,0.12,(.63,.8,1))
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    render("Mount",(77,-125,66),(0,-9,16),46,940,920)
