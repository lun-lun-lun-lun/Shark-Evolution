"""Line models up at one scale, to judge whether their shapes differ.

    python .claude/skills/stud-model/scripts/lineup.py lemon-shark dwarf-lanternshark cookiecutter-shark
    python .claude/skills/stud-model/scripts/lineup.py --out art/lineup-t.png lemon-shark ...

Plain Python with Pillow; no Blender and no build needed. It runs each
recipe's build() and draws the rest-pose mesh from the side, from above and
head-on: flat-shaded in palette colours, and as black silhouettes. Every model
is drawn at the same pixels per stud, so sizes compare too. Sharks that share a
tier must differ by outline first (creatures.md, "Player sharks"); the
silhouettes show that at a glance. Writes the sheet and prints its path.
"""
import argparse
import importlib.util
import math
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, HERE)

from studkit import geo  # noqa: E402

BG, INK, TEXT = (232, 236, 240), (20, 22, 28), (40, 44, 52)
# view name: (image x from a point, image y from a point, direction toward the camera)
VIEWS = {
    "SIDE": (lambda p: p[1], lambda p: -p[2], (1.0, 0.0, 0.0)),
    "TOP": (lambda p: p[1], lambda p: p[0], (0.0, 0.0, 1.0)),
    "FRONT": (lambda p: p[0], lambda p: -p[2], (0.0, -1.0, 0.0)),
}
LIGHT = geo.norm((0.5, -0.4, 0.8))


def load(name):
    path = os.path.join(ROOT, "art", "models", name, "recipe.py")
    sys.path.insert(0, os.path.dirname(path))
    spec = importlib.util.spec_from_file_location("recipe_" + name.replace("-", "_"), path)
    recipe = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(recipe)
    mb = geo.MeshBuilder()
    recipe.build(mb)
    return recipe, mb


def draw(recipe, mb, view, k, colour):
    fx, fy, toward = VIEWS[view]
    pts = mb.verts
    xs = [fx(p) for p in pts]
    ys = [fy(p) for p in pts]
    x0, y0 = min(xs), min(ys)
    w = int(math.ceil((max(xs) - x0) * k)) + 4
    h = int(math.ceil((max(ys) - y0) * k)) + 4
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    faces = []
    for idx, part in zip(mb.faces, mb.parts):
        poly = [pts[i] for i in idx]
        n = geo.newell(poly)
        if geo.length(n) < 1e-12:
            continue
        n = geo.norm(n)
        facing = geo.dot(n, toward)
        if colour and facing <= 0:
            continue
        depth = geo.dot(geo.centroid(poly), toward)
        faces.append((depth, poly, n, part))
    faces.sort(key=lambda f: f[0])
    palette = getattr(recipe, "PALETTE", {})
    for _depth, poly, n, part in faces:
        xy = [((fx(p) - x0) * k + 2, (fy(p) - y0) * k + 2) for p in poly]
        if colour:
            c = palette.get(part, (200, 0, 200))
            s = 0.62 + 0.38 * max(0.0, geo.dot(n, LIGHT))
            fill = tuple(min(255, int(v * s)) for v in c) + (255,)
        else:
            fill = INK + (255,)
        d.polygon(xy, fill=fill)
    return img


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("names", nargs="+", help="model folder names under art/models/")
    ap.add_argument("--px", type=float, default=36.0, help="pixels per stud (default 36)")
    ap.add_argument("--out", default=None, help="output PNG (default art/lineup.png)")
    args = ap.parse_args()
    rows = []
    for name in args.names:
        recipe, mb = load(name)
        cells = [draw(recipe, mb, "SIDE", args.px, True), draw(recipe, mb, "SIDE", args.px, False),
                 draw(recipe, mb, "TOP", args.px, False), draw(recipe, mb, "FRONT", args.px, False)]
        ys = [p[1] for p in mb.verts]
        rows.append((name, max(ys) - min(ys), cells))
    heads = ["SIDE", "SIDE SILHOUETTE", "TOP SILHOUETTE", "FRONT SILHOUETTE"]
    widths = [max(r[2][c].width for r in rows) for c in range(4)]
    label_w, gap, margin, head_h = 230, 30, 24, 34
    row_h = [max(c.height for c in r[2]) for r in rows]
    W = margin * 2 + label_w + sum(widths) + gap * 3
    H = margin * 2 + head_h + sum(row_h) + gap * (len(rows) - 1)
    sheet = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(sheet)
    x = margin + label_w
    for c, title in enumerate(heads):
        d.text((x, margin), title, fill=TEXT)
        x += widths[c] + gap
    y = margin + head_h
    for (name, length, cells), rh in zip(rows, row_h):
        d.text((margin, y + rh // 2 - 12), name, fill=TEXT)
        d.text((margin, y + rh // 2 + 4), "%.1f studs long" % length, fill=TEXT)
        x = margin + label_w
        for c, cell in enumerate(cells):
            sheet.alpha_composite(cell, (x, y + (rh - cell.height) // 2))
            x += widths[c] + gap
        y += rh + gap
    out = args.out or os.path.join(ROOT, "art", "lineup.png")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    sheet.convert("RGB").save(out)
    print(out)


main()
