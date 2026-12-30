"""Publish original CAD renders and compose the two-page shop reference."""

from pathlib import Path
import shutil
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
src = root / ".venv/figures"
dest = root / "docs/Guides"


def copy(folder, views):
    for name in views.split():
        shutil.copyfile(src / (name + ".png"), dest / folder / (name + ".png"))


copy(
    "Clamp",
    "Working Thread Bore Load Catch Stack Seated Pulled Angles Foot Key Keeper Snap Pad",
)
copy("Loom", "Board Saddle Former Comb Bench")
copy("Spools", "Change1 Change2 Change3")


def font(height, bold=False):
    try:
        return ImageFont.truetype(
            "/System/Library/Fonts/Helvetica.ttc", height, index=int(bold)
        )
    except OSError:
        return ImageFont.truetype(
            "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", height
        )


def compose(name, panels):
    width = 922
    height = 598
    block = height + 162
    image = Image.new("RGB", (width * 2 + 48, block * 2 + 16), "#132026")
    pen = ImageDraw.Draw(image)
    for index, (file, title, desc) in enumerate(panels):
        x = 16 + (index % 2) * (width + 16)
        y = 8 + (index // 2) * block
        display = Image.open(src / (file + ".png")).convert("RGB")
        display.thumbnail((width, height), Image.Resampling.LANCZOS)
        image.paste(display, (x + (width - display.width) // 2, y + 78))
        pen.text(
            (x + 5, y + 13),
            str(index + 1).zfill(2),
            font=font(43, True),
            fill="#ff883a",
        )
        pen.text((x + 84, y + 13), title, font=font(42, True), fill="white")
        assert pen.textlength(desc, font=font(32)) < width - 10, desc
        pen.text((x + 6, y + height + 95), desc, font=font(32), fill="#eef2f4")
    image.save(dest / "Clamp" / (name + ".png"))


compose(
    "Update",
    [
        (
            "Thread",
            "Threaded upper arm",
            "Turn the screw in by hand. No nut is needed.",
        ),
        (
            "Load",
            "Push the pad toward the wall",
            "Point both fingers at the wall. Keep the flat face down.",
        ),
        ("Catch", "Check the lip", "The lip sits above the wide end of the screw."),
        ("Working", "Hold the body", "Keep pressure off the latch, wires and seals."),
    ],
)
