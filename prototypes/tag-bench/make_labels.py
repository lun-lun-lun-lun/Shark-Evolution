"""Draws the benchmark's tag images: the odds over the name, white with a dark outline on a
transparent background. Wide (512 x 160) for image labels and quads, square (256 x 256) for
particles, whose quads are square.

    python make_labels.py          write them into the newest Studio's content/textures/tagbench/
    python make_labels.py clean    delete them again

Studio loads files in its content folder as rbxasset:// paths, so the test place can use them
without uploading anything. They exist only on this PC."""

import glob
import json
import os
import shutil
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SPECIES = json.load(open(os.path.join(HERE, "species.json"), encoding="utf-8"))
BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
SEMI = r"C:\Windows\Fonts\seguisb.ttf"


def content_folder() -> str:
    versions = glob.glob(os.path.join(os.environ["LOCALAPPDATA"], "Roblox", "Versions", "*", "RobloxStudioBeta.exe"))
    if not versions:
        raise SystemExit("Roblox Studio not found")
    newest = os.path.dirname(max(versions, key=os.path.getmtime))
    return os.path.join(newest, "content", "textures", "tagbench")


def wide(odds: str, name: str, colour) -> Image.Image:
    image = Image.new("RGBA", (512, 160), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    small = ImageFont.truetype(SEMI, 44)
    big = ImageFont.truetype(BOLD, 64)
    outline = (8, 14, 22, 255)
    draw.text((256, 46), odds, font=small, fill=tuple(colour) + (255,), anchor="mm", stroke_width=5, stroke_fill=outline)
    draw.text((256, 112), name, font=big, fill=(255, 255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=outline)
    return image


def main() -> None:
    out = content_folder()
    if len(sys.argv) > 1 and sys.argv[1] == "clean":
        shutil.rmtree(out, ignore_errors=True)
        print("removed", out)
        return
    os.makedirs(out, exist_ok=True)
    for s in SPECIES:
        image = wide(s["odds"], s["name"], s["rgb"])
        image.save(os.path.join(out, s["key"] + "_wide.png"))
        square = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        square.paste(image.resize((256, 80), Image.LANCZOS), (0, 88))
        square.save(os.path.join(out, s["key"] + "_square.png"))
    print("wrote", len(SPECIES) * 2, "images to", out)


if __name__ == "__main__":
    main()
