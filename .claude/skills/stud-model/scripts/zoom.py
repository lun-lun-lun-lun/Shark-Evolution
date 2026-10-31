"""Crop a region of a sheet and enlarge it, to judge small details.

    python .claude/skills/stud-model/scripts/zoom.py <sheet.png> <x0> <y0> <x1> <y1> [--scale 3] [--out file.png]

Coordinates are pixels from the sheet's top-left. Enlarges with hard pixels so
facets and stamps stay crisp. Writes <sheet>_zoom.png next to the sheet unless
--out is given, and prints the path, so you can open it with the Read tool.
"""
import argparse
import os

from PIL import Image


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("sheet")
    ap.add_argument("box", nargs=4, type=int, metavar=("X0", "Y0", "X1", "Y1"))
    ap.add_argument("--scale", type=float, default=3.0)
    ap.add_argument("--out")
    args = ap.parse_args()
    img = Image.open(args.sheet).convert("RGB")
    x0, y0, x1, y1 = args.box
    crop = img.crop((max(0, x0), max(0, y0), min(img.width, x1), min(img.height, y1)))
    big = crop.resize((round(crop.width * args.scale), round(crop.height * args.scale)), Image.NEAREST)
    out = args.out or os.path.splitext(args.sheet)[0] + "_zoom.png"
    big.save(out)
    print(out)


main()
