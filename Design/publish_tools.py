"""Publish the inspected renders. Do not copy previews or change old views."""

from pathlib import Path
import shutil
import sys

root = Path(__file__).resolve().parents[1]
src = root / ".venv/figures"
sets = {
    "Concept": "Splice Twist Portal Parking Clock",
    "Loom": "Junction Seat Lift Noses Sleeve Free",
    "Pull": "PullFeed PullLoad PullPath PullKey PullTail PullPark PullRack PullEntry",
    "Tape": "PressFeed PressLoad PressKey PressStroke PressTail",
    "Pair": "Winding Crank Feed Lock Fit Pin Pairbench",
}


def publish(folder):
    target_folder = "Loom" if folder == "Pair" else folder
    pairs = []
    for stem in sets[folder].split():
        name = stem + ".png"
        picture = src / name
        info = picture.read_bytes()[:24]
        if (
            info[:8] != b"\x89PNG\r\n\x1a\n"
            or int.from_bytes(info[16:20], "big") < 1500
        ):
            raise ValueError(f"Check full size view {name}")
        pairs.append((picture, root / "docs/Guides" / target_folder / name))
    for image, target in pairs:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(image, target)


if __name__ == "__main__":
    for group in sys.argv[1:] or ("Concept", "Loom"):
        publish(group)
