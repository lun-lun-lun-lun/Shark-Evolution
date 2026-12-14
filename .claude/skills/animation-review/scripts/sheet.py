"""Contact sheets and filmstrips for reviewing animation: stitches screenshots into one labelled image, so a moment can be
judged from every angle at once and a move frame by frame.

    python sheet.py out.png "Title" a.png:left b.png:right c.png:front ...      a grid, 4 across
    python sheet.py out.png "Title" --strip f1.png f2.png f3.png ...            one row, numbered

Also imported by capture.py. Needs Pillow.
"""
from __future__ import annotations

import sys

from PIL import Image, ImageDraw, ImageFont

TILE_W = 560
PAD = 8
TITLE_H = 34
LABEL_H = 22
BG = (24, 26, 32)
FG = (236, 238, 244)
DIM = (150, 156, 170)


def _font(size: int):
    for name in ("arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _tile(path: str, width: int) -> Image.Image:
    im = Image.open(path).convert("RGB")
    h = round(im.height * width / im.width)
    return im.resize((width, h), Image.LANCZOS)


def grid(out: str, title: str, items: list[tuple[str, str]], columns: int = 4, width: int = TILE_W,
         note: str = "") -> str:
    """items: (image path, label). Writes the sheet to `out` and returns it."""
    tiles = [(_tile(p, width), label) for p, label in items]
    if not tiles:
        raise SystemExit("no images for " + out)
    columns = min(columns, len(tiles))
    rows = (len(tiles) + columns - 1) // columns
    th = max(t.height for t, _ in tiles)
    W = PAD + columns * (width + PAD)
    H = TITLE_H + (LABEL_H if note else 0) + PAD + rows * (th + LABEL_H + PAD)
    sheet = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((PAD, 6), title, fill=FG, font=_font(20))
    top = TITLE_H
    if note:
        d.text((PAD, top), note, fill=DIM, font=_font(14))
        top += LABEL_H
    for i, (im, label) in enumerate(tiles):
        r, c = divmod(i, columns)
        x = PAD + c * (width + PAD)
        y = top + PAD + r * (th + LABEL_H + PAD)
        d.text((x + 2, y), label, fill=FG, font=_font(15))
        sheet.paste(im, (x, y + LABEL_H))
    sheet.save(out)
    return out


def strip(out: str, title: str, paths: list[str], width: int = 360, note: str = "") -> str:
    """A filmstrip: frames in one row (wrapping every 6), numbered in order."""
    return grid(out, title, [(p, "%d" % (i + 1)) for i, p in enumerate(paths)], columns=6, width=width, note=note)


def phone(src: str, out: str, height: int = 390) -> str:
    """The shot as a phone shows it: scaled to a phone's landscape height in points (390 on an iPhone 13-15), so what
    reads there reads in the game."""
    im = Image.open(src).convert("RGB")
    w = round(im.width * height / im.height)
    im.resize((w, height), Image.LANCZOS).save(out)
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) < 3:
        raise SystemExit(__doc__)
    target, heading, rest = args[0], args[1], args[2:]
    if rest[0] == "--strip":
        print(strip(target, heading, rest[1:]))
    else:
        pairs = []
        for item in rest:
            path, _, label = item.partition(":")
            pairs.append((path, label or path))
        print(grid(target, heading, pairs))
