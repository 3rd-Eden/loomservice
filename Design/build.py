"""Generate and validate the print library in a staging directory before publishing."""

import argparse, json, os, shutil, tempfile, hashlib, subprocess, sys
from pathlib import Path
from collections import Counter
import numpy as np
import trimesh as tm
import rectpack as rp
import fork_view, named_plate, viewer, sections, hold_view, pair_view, recesses
from catalog import components, plates
from guide import page
from guide_pages import publish_guides

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
GAP = 3.4
LIMIT = 245


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def validate(m, label):
    if not (m.is_volume and m.is_watertight and abs(m.bounds[0, 2]) < 0.0001):
        raise ValueError(f"{label} is open, inverted or off the bed")


def export(m, f):
    # Sort triangles so two builds of the same mesh give the same STL bytes.
    v = m.triangles.astype("f")
    v[v == 0] = 0
    v = v[np.lexsort(v.reshape(-1, 9).T[::-1])]
    t = tm.Trimesh(
        v.reshape(-1, 3), np.arange(v.size // 3).reshape(-1, 3), process=False
    )
    t.export(f)


def location(m, x, y, turn):
    n = m.copy()
    if turn:
        r = tm.transformations.rotation_matrix(np.pi / 2 * turn, [0, 0, 1])
        n.apply_transform(np.round(r))
    n.apply_translation([x, y, 0] - n.bounds[0])
    return n


def valid_layout(items):
    for i, m in enumerate(items):
        if (m.bounds[0, :2] < -0.0001).any() or (m.bounds[1, :2] > LIMIT).any():
            return False
        for n in items[:i]:
            if not (
                np.any(m.bounds[0, :2] >= n.bounds[1, :2] + GAP)
                or np.any(n.bounds[0, :2] >= m.bounds[1, :2] + GAP)
            ):
                return False
    return True


def pack(ids, models, hints):
    if [r[0] for r in hints] == ids:
        result = [location(models[id], x, y, t) for id, x, y, t in hints]
        if valid_layout(result):
            return result
    for side in range(600, LIMIT * 10 + 1, 50):
        p = rp.newPacker()
        p.add_bin(side + 36, side + 36)
        dims = []
        for i, k in enumerate(ids):
            w, h = np.ceil(models[k].extents[:2] * 10).astype(int) + 36
            dims.append(w)
            p.add_rect(int(w), int(h), i)
        p.pack()
        if len(p.rect_list()) == len(ids):
            items = [
                location(models[ids[i]], x / 10, y / 10, int(w != dims[i]))
                for _, x, y, w, h, i in p.rect_list()
            ]
            if valid_layout(items):
                return items
    raise ValueError("No layout fits the bed with the required spacing.")


def generate(stage):
    dest = stage / "docs"
    single = dest / "Parts"
    kits = dest / "Print"
    previews = dest / "Guides/AMS"
    previews.mkdir(parents=True)
    single.mkdir()
    kits.mkdir()
    models = {}
    for id, shape in components().items():
        m = shape.to_mesh()
        original = tm.Trimesh(m.vert_properties[:, :3], m.tri_verts)
        f = single / (id + ".stl")
        export(location(original, 0, 0, 0), f)
        obj = tm.load(f)
        validate(obj, id)
        if obj.body_count != 1:
            raise ValueError(f"{id} has more than one body")
        obj.metadata["part"] = id
        recesses.select(obj)
        models[id] = obj
    hints = json.loads((HERE / "positions.json").read_text())
    details = {}
    plate_views = {}
    for name, ids in plates.items():
        items = pack(ids, models, hints.get(name, []))
        file = kits / (name + ".stl")
        export(tm.util.concatenate(items), file)
        loaded = tm.load(file)
        bodies = list(loaded.split(only_watertight=False))
        if len(bodies) != len(items):
            raise ValueError(f"Incorrect part count for {name}")
        for obj in items:
            i = min(
                range(len(bodies)),
                key=lambda i: np.linalg.norm(bodies[i].bounds - obj.bounds),
            )
            other = bodies.pop(i)
            validate(other, name)
            if (
                not np.allclose(other.bounds, obj.bounds, atol=0.00005, rtol=0)
                or len(other.faces) != len(obj.faces)
                or not np.isclose(obj.volume, other.volume, rtol=0.00002)
            ):
                raise ValueError(f"Geometry mismatch in {name}")
        assert Counter(obj.metadata["part"] for obj in items) == Counter(ids)
        preview = named_plate.write(kits / (name + ".3mf"), named_plate.label(items))
        (previews / (name + ".png")).write_bytes(preview)
        dims = [int(np.ceil(v - 0.0001)) for v in loaded.extents]
        details[name] = {"parts": dict(Counter(ids)), "mm": dims}
        if name in hold_view.plates or name in pair_view.plates:
            plate_views[name] = hold_view.plate(name, items, dims)
        print(name, len(items), dims, flush=True)
    (dest / "index.html").write_text(page(details, models))
    view = dest / "Guides/Clamp/View.html"
    view.parent.mkdir(parents=True, exist_ok=True)
    view.write_text(viewer.page())
    diagram = dest / "Guides/Loom/Use.svg"
    diagram.parent.mkdir(parents=True, exist_ok=True)
    diagram.write_text(sections.svg())
    (diagram.parent / "Hold.html").write_text(hold_view.page(plate_views))
    (diagram.parent / "Twist.html").write_text(pair_view.page(plate_views))
    fork_view.publish(dest / "Guides/Forks")
    publish_guides(ROOT / "docs" / "Guides", dest / "Guides")
    files = {
        str(f.relative_to(stage)): digest(f)
        for f in sorted(stage.rglob("*"))
        if f.is_file()
    }
    (stage / "manifest.json").write_text(
        json.dumps({"plates": details, "sha256": files}, indent=2) + "\n"
    )


def build(root, check_only=False):
    # Keep temporary meshes out of synced project folders when the local
    # temporary volume permits atomic renames into the project.
    scratch = Path(tempfile.gettempdir())
    if not check_only and scratch.stat().st_dev != root.stat().st_dev:
        scratch = root
    with tempfile.TemporaryDirectory(dir=scratch, prefix=".build-") as d:
        stage = Path(d)
        generate(stage)
        targets = [p.relative_to(stage) for p in stage.rglob("*") if p.is_file()]
        changed = [
            p
            for p in targets
            if not (root / p).exists() or digest(root / p) != digest(stage / p)
        ]
        previous = root / "manifest.json"
        old = json.loads(previous.read_text())["sha256"] if previous.exists() else {}
        retired = [
            Path(f)
            for f in old
            if Path(f) not in targets
            and (Path(f).parent in (Path("docs/Parts"), Path("docs/Print"), Path("docs/Guides/AMS"))
                 and Path(f).suffix in {".stl", ".3mf", ".png"}
                 or Path(f).is_relative_to("docs/Guides") and f.endswith("-guide.html"))
            and (root / f).is_file()
        ]
        if check_only and (changed or retired):
            raise SystemExit(f"Out of date: {changed+retired}")
        if not changed and not retired:
            print("All files are current.")
            return
        for p in changed + retired:
            if (
                (root / p).is_file()
                and str(p) in old
                and digest(root / p) != old[str(p)]
            ):
                raise RuntimeError(
                    f"Manual edit detected in {p}. Preserve it before rebuilding."
                )
        backup = stage / "backup"
        touched = []
        try:
            for p in sorted(changed + retired, key=lambda p: p.name == "manifest.json"):
                dst = root / p
                dst.parent.mkdir(parents=True, exist_ok=True)
                if dst.exists():
                    (backup / p).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(dst, backup / p)
                touched.append(p)
                if p in retired:
                    dst.unlink()
                else:
                    os.replace(stage / p, dst)
        except BaseException:
            for p in reversed(touched):
                if (backup / p).exists():
                    os.replace(backup / p, root / p)
                else:
                    (root / p).unlink(missing_ok=True)
            raise
        print("Updated", len(changed), "files. Open docs/index.html.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Rebuild in temporary storage and detect changes.",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Check all outputs and run the offline fit and update tests.",
    )
    args = parser.parse_args()
    build(ROOT, args.check or args.verify)
    if args.verify:
        for unit in (
            "library",
            "layers",
            "pair",
            "tape",
            "pull",
            "clamp",
            "loom",
            "hands",
            "supply",
            "clip",
            "payout",
            "update",
        ):
            print(f"Checking {unit}", flush=True)
            subprocess.run(
                [sys.executable, "-B", str(HERE / f"test_{unit}.py")],
                cwd=ROOT,
                check=True,
            )
        print("All offline checks passed.")
