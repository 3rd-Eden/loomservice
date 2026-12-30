"""Deterministic Bambu projects with separate, named 3MF core meshes."""

import ams
import plate_preview
import recesses
from collections import Counter
import zipfile
import numpy as np
import xml.etree.ElementTree as ET
from xml.sax.saxutils import quoteattr

XML = '<?xml version="1.0" encoding="UTF-8"?>\n'
CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"


def label(items):
    counts = Counter(item.metadata["part"] for item in items)
    copies = Counter()
    for model in items:
        name = model.metadata["part"]
        copies[name] += 1
        yield name + (f"_{copies[name]}" if counts[name] > 1 else ""), model


def write(file, items):
    """Write standards-based meshes. Nine significant digits recover float32."""
    items = list(items)
    shift, tower = ams.layout(items)
    start = (
        XML + f'<model unit="millimeter" xml:lang="en-US" xmlns="{CORE}" '
        'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">'
        f'<metadata name="Application">BambuStudio-{ams.PROFILE["version"]}</metadata>'
        '<metadata name="BambuStudio:3mfVersion">1</metadata><resources>\n'
    )
    model = [start]
    build = ["</resources><build>"]
    for i, (name, modelpart) in enumerate(items, 1):
        ofs = modelpart.bounds.mean(axis=0)
        model.append(
            f'<object id="{i}" type="model" name={quoteattr(name)}><mesh><vertices>'
        )
        model.extend(
            '<vertex x="%.9g" y="%.9g" z="%.9g"/>' % tuple(v)
            for v in (np.asarray(modelpart.vertices) - ofs)
        )
        model.append("</vertices><triangles>")
        mask = modelpart.face_attributes.get("recess")
        code = recesses.code(modelpart)
        if code and mask is None:
            raise ValueError(f"{name} lost its paint during packing")
        for j, v in enumerate(np.asarray(modelpart.faces)):
            paint = f' paint_color="{code}"' if code and mask[j] else ""
            model.append('<triangle v1="%d" v2="%d" v3="%d"%s/>' % (*v, paint))
        model.append("</triangles></mesh></object>")
        trans = " ".join("%.9f" % v for v in ofs + shift)
        build.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 {trans}"/>')
    model += build + ["</build></model>"]
    files = {
        "[Content_Types].xml": XML
        + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="config" ContentType="application/octet-stream"/><Default Extension="png" ContentType="image/png"/></Types>',
        "_rels/.rels": XML
        + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/><Relationship Target="/Metadata/plate_1.png" Id="rel-2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail"/></Relationships>',
        "Metadata/plate_1.png": plate_preview.render(items),
        "3D/3dmodel.model": "\n".join(model),
    }
    files.update(ams.settings(file.stem, items, tower))
    with zipfile.ZipFile(file, "w") as package:
        for key, data in files.items():
            package.writestr(
                zipfile.ZipInfo(key),
                data,
                compress_type=zipfile.ZIP_DEFLATED,
                compresslevel=2,
            )
    verify(file, items, shift)
    return files["Metadata/plate_1.png"]


def verify(file, items, shift):
    with zipfile.ZipFile(file) as package:
        model = ET.fromstring(package.read("3D/3dmodel.model"))
        settings = ET.fromstring(package.read(ams.MODEL_SETTINGS))
    slots = [
        int(o.find('metadata[@key="extruder"]').get("value"))
        for o in settings.findall("object")
    ]
    assert slots == [ams.slot(m.metadata["part"]) for _, m in items]
    res, build = model.find("{*}resources"), model.find("{*}build")
    assert len(items) == len(build) == len(res)
    for (name, original), obj, placement in zip(items, res, build):
        assert obj.get("name") == name and obj.get("id") == placement.get("objectid")
        trans = np.fromstring(placement.get("transform"), sep=" ")
        assert np.array_equal(trans[:9], np.eye(3).ravel())
        verts, tris = obj[0]
        xyz = np.array([[v.get(a) for a in ("x", "y", "z")] for v in verts], float)
        faces = np.array([[v.get(a) for a in ("v1", "v2", "v3")] for v in tris], int)
        assert np.array_equal(faces, original.faces)
        code = recesses.code(original)
        if code:
            expected = original.face_attributes["recess"]
            assert all(
                t.get("paint_color") == (code if mark else None)
                for t, mark in zip(tris, expected)
            )
        else:
            assert not any("paint_color" in t.attrib for t in tris)
        assert np.allclose(
            xyz + trans[9:], original.vertices + shift, atol=2e-6, rtol=0
        )
