"""Exercise the actual publisher and rollback with temporary libraries."""

import json
import io
from contextlib import redirect_stdout
import os
import shutil
import tempfile
from pathlib import Path
from unittest.mock import patch

import build
import wall, clamp, hold, braid, pair, tape_press, pull_cut
from catalog import plates


def transaction():
    """Check nested replacements, rollback and protection for a manual change."""
    names = ("Guides/Clamp/View.html", "Guides/Loom/Use.svg", "Parts/Test.stl")
    revision = "original"

    def miniature(folder):
        table = {}
        for name in names:
            p = folder / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(revision)
            table[name] = build.digest(p)
        (folder / "manifest.json").write_text(json.dumps({"sha256": table}))

    with tempfile.TemporaryDirectory() as work, patch.object(
        build, "generate", miniature
    ):
        root = Path(work)
        build.build(root)
        revision = "changed"
        real_replace = os.replace

        def fail_on_manifest(src, dst):
            if dst == root / "manifest.json" and "backup" not in src.parts:
                raise OSError("test interruption")
            real_replace(src, dst)

        with patch.object(build.os, "replace", fail_on_manifest):
            try:
                build.build(root)
            except OSError as exc:
                assert str(exc) == "test interruption"
            else:
                raise AssertionError("The test did not interrupt publication")
        assert all((root / n).read_text() == "original" for n in names)
        assert not list(root.glob(".build-*"))
        build.build(root)
        build.build(root, check_only=True)
        assert all((root / n).read_text() == "changed" for n in names)
        protected = root / names[0]
        protected.write_text("manual edit")
        try:
            build.build(root)
        except RuntimeError as exc:
            assert "Manual edit" in str(exc)
        else:
            raise AssertionError("Overwrote a manual change")
        assert protected.read_text() == "manual edit"
        print("Nested guide publication, rollback and manual edit checks passed")


def propagation():
    # Change one input at a time. Combined changes can hide stale plate members.
    data = json.loads((build.ROOT / "manifest.json").read_text())
    baseline = data["sha256"]
    original_head, original_guide = hold.head, braid.guide

    original_guard = pull_cut.guard

    def wider_guard():
        return original_guard().scale((1.01, 1, 1))

    original_latch = tape_press.latch

    def wider_latch():
        return original_latch().scale((1.01, 1, 1))

    original_wheel = pair.wheel

    def larger_wheel():
        return original_wheel().scale((1.01, 1, 1))

    def taller_head(*args, **kwargs):
        return original_head(*args, **kwargs).scale((1, 1, 1.01))

    def longer_guide(size):
        part = original_guide(size)
        return part.scale((1, 1, 1.01)) if size == "Small" else part

    for part, source, field, altered in (
        ("Pull_guard", pull_cut, "guard", wider_guard),
        ("Press_key", tape_press, "latch", wider_latch),
        ("Turn_wheel", pair, "wheel", larger_wheel),
        ("Hold_down", hold, "head", taller_head),
        ("Braid_small", braid, "guide", longer_guide),
        ("Plug", wall, "plug", wall.plug.scale((1, 1, 1.01))),
        ("Carrier", clamp, "frame", clamp.frame.scale((1.01, 1, 1))),
    ):
        with tempfile.TemporaryDirectory() as work, patch.object(
            source, field, altered
        ):
            folder = Path(work)
            for k in [*baseline, "manifest.json"]:
                (folder / k).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(build.ROOT / k, folder / k)
            with redirect_stdout(io.StringIO()):
                build.build(folder)
            modified = json.loads((folder / "manifest.json").read_text())["sha256"]
            assert modified.keys() == baseline.keys()
            changed = {
                k
                for k in baseline
                if k.endswith((".stl", ".3mf")) and baseline[k] != modified[k]
            }
            expected = {f"docs/Parts/{part}.stl"}
            for name, ids in plates.items():
                if part in ids:
                    expected.add(f"docs/Print/{name}.stl")
                    expected.add(f"docs/Print/{name}.3mf")
            if changed != expected:
                raise AssertionError(changed ^ expected)
            assert all(build.digest(folder / n) == h for n, h in modified.items())
            print(f"{part} change reached all {len(changed)-1} relevant plate files")


if __name__ == "__main__":
    transaction()
    propagation()
