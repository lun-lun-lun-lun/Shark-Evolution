"""Draws the map's stud-style overlay textures and uploads them through Studio.

    python tools/textures.py          draw only (assets/textures/*.png)
    python tools/textures.py upload   draw, upload, and write src/shared/Map/MapTextures.luau

Every overlay is black and white ink on transparency, so one texture shades any part colour:
black ink darkens (seams, shadows, stamp recesses), white ink lightens (bevel highlights, stud
tops). That follows the stud-model style guide: flat part colours, slightly different shades per
plate, sparse classic stamps (studs, inlets, Weld X marks, slashes), studs drawn partly see-through.
Textures are drawn 4x larger and shrunk, which anti-aliases every edge.

Studs and inlets are Roblox's own: each is a cell of the engine's Studs or Inlet surface texture
(art/roblox/surfaces.png, copied from the Roblox client by the stud-model skill's roblox_surfaces.py),
turned into ink (user, 2026-11-01: "for any models or builds that use studs, make sure it uses one of
the roblox official stud textures").

Scale: 32 px per stud. A texture's tile size in studs is in its name (bricks_16 tiles every 16).
"""
from __future__ import annotations

import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "assets", "textures")
LUAU = os.path.join(ROOT, "src", "shared", "Map", "MapTextures.luau")

PX = 32  # pixels per stud in the final image
SS = 4  # supersampling factor
ROBLOX = os.path.join(ROOT, "..", "..", "art", "roblox", "surfaces.png")
ROBLOX_TILES = {"studs": 0, "inlet": 8}  # each kind's first 128 px tile in the atlas; its top-left cell is one stud
ROBLOX_SHARE = 40 / 64  # a cell's stud (or inlet) spans this share of it


class Canvas:
    """A supersampled RGBA canvas measured in studs."""

    def __init__(self, studs_w: float, studs_h: float):
        self.w = int(studs_w * PX)
        self.h = int(studs_h * PX)
        self.img = Image.new("RGBA", (self.w * SS, self.h * SS), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img, "RGBA")

    def s(self, v: float) -> float:
        return v * PX * SS

    def ink(self, light: bool, alpha: float):
        a = max(0, min(255, int(alpha * 255)))
        return (255, 255, 255, a) if light else (0, 0, 0, a)

    def rect(self, x0, y0, x1, y1, light, alpha):
        self.draw.rectangle([self.s(x0), self.s(y0), self.s(x1), self.s(y1)], fill=self.ink(light, alpha))

    def line(self, pts, light, alpha, width):
        self.draw.line([(self.s(x), self.s(y)) for x, y in pts], fill=self.ink(light, alpha), width=max(1, int(self.s(width))))

    def ellipse(self, cx, cy, rx, ry, light, alpha):
        self.draw.ellipse([self.s(cx - rx), self.s(cy - ry), self.s(cx + rx), self.s(cy + ry)], fill=self.ink(light, alpha))

    def polygon(self, pts, light, alpha):
        self.draw.polygon([(self.s(x), self.s(y)) for x, y in pts], fill=self.ink(light, alpha))

    def wrap(self, fn, x, y, w, h):
        """Calls fn(dx, dy) for every copy of a w x h box at x, y that shows in the tile, so
        stamps near an edge continue on the opposite edge and the texture tiles seamlessly."""
        tw, th = self.w / PX, self.h / PX
        for dx in (-tw, 0, tw):
            for dy in (-th, 0, th):
                if x + dx + w >= 0 and x + dx <= tw and y + dy + h >= 0 and y + dy <= th:
                    fn(dx, dy)

    def save(self, name: str):
        out = self.img.resize((self.w, self.h), Image.LANCZOS)
        os.makedirs(OUT, exist_ok=True)
        out.save(os.path.join(OUT, name + ".png"))
        return name + ".png"


# Classic stamps ---------------------------------------------------------------------------------

_cells: dict[str, Image.Image] = {}


def roblox_cell(kind: str) -> Image.Image:
    """One stud's cell of Roblox's own Studs or Inlet surface texture, as 64 x 64 grey levels (128 = flat)."""
    if kind not in _cells:
        atlas = Image.open(ROBLOX).convert("L")
        t = ROBLOX_TILES[kind] * 128
        _cells[kind] = atlas.crop((0, t, 64, t + 64))
    return _cells[kind]


def roblox(c: Canvas, cx: float, cy: float, cell: float, kind: str, strength: float = 1.0):
    """Roblox's own stud or inlet, its cell `cell` studs across and centred at cx, cy, as ink: where the engine's
    texture is darker than its flat grey it's black ink, where lighter, white ink, so it shades any part colour
    as the engine shades a Part. strength scales the ink, so studs can show partly see-through."""
    n = max(4, int(round(c.s(cell))))
    f = np.asarray(roblox_cell(kind).resize((n, n), Image.LANCZOS), np.float32) / 128.0
    lighter = f > 1.0
    ink = np.zeros((n, n, 4), np.uint8)
    ink[..., :3] = np.where(lighter, 255, 0)[..., None]
    ink[..., 3] = np.clip(np.abs(f - 1.0) * strength * 255, 0, 255).astype(np.uint8)
    ink = Image.fromarray(ink, "RGBA")

    def put(dx, dy):
        x0, y0 = int(round(c.s(cx + dx - cell / 2))), int(round(c.s(cy + dy - cell / 2)))
        # Clip to the canvas: alpha_composite won't take a box hanging off its edge.
        sx0, sy0 = max(0, -x0), max(0, -y0)
        sx1, sy1 = min(n, c.img.width - x0), min(n, c.img.height - y0)
        if sx1 > sx0 and sy1 > sy0:
            c.img.alpha_composite(ink.crop((sx0, sy0, sx1, sy1)), dest=(x0 + sx0, y0 + sy0))

    c.wrap(put, cx - cell / 2, cy - cell / 2, cell, cell)


def stud(c: Canvas, cx: float, cy: float, r: float, strength: float = 1.0):
    """Roblox's own stud, r studs from its centre to its side."""
    roblox(c, cx, cy, 2 * r / ROBLOX_SHARE, "studs", strength)


def inlet(c: Canvas, cx: float, cy: float, half: float, strength: float = 1.0):
    """Roblox's own inlet, half studs from its centre to its side."""
    roblox(c, cx, cy, 2 * half / ROBLOX_SHARE, "inlet", strength)


def weld_x(c: Canvas, cx: float, cy: float, arm: float, width: float, strength: float = 1.0):
    """The Weld surface's X mark: two crossed strokes with a lit edge below each."""
    for sx in (-1, 1):
        a = (cx - arm, cy - sx * arm)
        b = (cx + arm, cy + sx * arm)
        c.line([(a[0], a[1] + width * 0.6), (b[0], b[1] + width * 0.6)], True, 0.14 * strength, width)
        c.line([a, b], False, 0.32 * strength, width)


def slash(c: Canvas, cx: float, cy: float, length: float, width: float, strength: float = 1.0, angle=0.8):
    dx, dy = math.cos(angle) * length / 2, math.sin(angle) * length / 2
    c.line([(cx - dx, cy - dy + width * 0.6), (cx + dx, cy + dy + width * 0.6)], True, 0.12 * strength, width)
    c.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], False, 0.28 * strength, width)


def nails(c: Canvas, cx: float, cy: float, rows: int, pitch: float, r: float, strength=1.0):
    """A column of nail heads: round dots with a shadow, not studs."""
    for j in range(rows):
        y = cy + (j - (rows - 1) / 2) * pitch
        c.ellipse(cx + r * 0.25, y + r * 0.25, r, r, False, 0.28 * strength)
        c.ellipse(cx, y, r * 0.85, r * 0.85, True, 0.16 * strength)


def dot_cluster(c: Canvas, cx: float, cy: float, cols: int, rows: int, pitch: float, r: float, strength=1.0):
    """A small cluster of Roblox's own studs."""
    for i in range(cols):
        for j in range(rows):
            x = cx + (i - (cols - 1) / 2) * pitch
            y = cy + (j - (rows - 1) / 2) * pitch
            stud(c, x, y, r, strength)


def random_stamp(c: Canvas, rng: random.Random, x: float, y: float, scale: float = 1.0, strength: float = 1.0):
    kind = rng.choice(["x", "x", "dots", "dots", "inlet", "slash", "studs"])
    if kind == "x":
        weld_x(c, x, y, 0.32 * scale, 0.07 * scale, strength)
    elif kind == "dots":
        dot_cluster(c, x, y, rng.choice([2, 2, 3]), rng.choice([1, 2, 2]), 0.32 * scale, 0.1 * scale, strength)
    elif kind == "inlet":
        inlet(c, x, y, 0.22 * scale, strength)
    elif kind == "slash":
        slash(c, x, y, 0.8 * scale, 0.07 * scale, strength, angle=rng.choice([0.7, 0.9, -0.8]))
    else:
        for i in range(rng.choice([1, 2])):
            for j in range(rng.choice([1, 2])):
                stud(c, x + i * 0.5 * scale, y + j * 0.5 * scale, 0.19 * scale, strength * 0.9)


# The textures ------------------------------------------------------------------------------------

def tex_studs(seed=1, size=16, drop=0.06, strength=0.75):
    """A field of classic studs at one per stud, the odd stud missing, partly see-through."""
    rng = random.Random(seed)
    c = Canvas(size, size)
    for i in range(size):
        for j in range(size):
            if rng.random() < drop:
                continue
            stud(c, i + 0.5, j + 0.5, 0.29, strength * rng.uniform(0.85, 1.0))
    return c.save("studs_%d" % size)


def tex_inlets(seed=2, size=8):
    rng = random.Random(seed)
    c = Canvas(size, size)
    for i in range(size):
        for j in range(size):
            if rng.random() < 0.04:
                continue
            inlet(c, i + 0.5, j + 0.5, 0.27, 0.9)
    return c.save("inlets_%d" % size)


def tex_bricks(seed=3, size=16, bw=4.0, bh=2.0):
    """mint's brick walls: running-bond bricks a slightly different shade each, soft seams with a
    lit top edge, and sparse stamps near brick edges."""
    rng = random.Random(seed)
    c = Canvas(size, size)
    rows = int(size / bh)
    for r in range(rows):
        y0 = r * bh
        offset = (bw / 2) * (r % 2)
        n = int(size / bw) + 1
        for k in range(-1, n):
            x0 = k * bw + offset
            shade = rng.uniform(-1, 1)

            def brick(dx, dy, x0=x0, y0=y0, shade=shade):
                X0, Y0 = x0 + dx, y0 + dy
                c.rect(X0, Y0, X0 + bw, Y0 + bh, shade > 0, abs(shade) * 0.06)
                # seams: a dark line along the bottom and right, a lit line along the top and left
                c.rect(X0, Y0 + bh - 0.07, X0 + bw, Y0 + bh, False, 0.22)
                c.rect(X0 + bw - 0.07, Y0, X0 + bw, Y0 + bh, False, 0.18)
                c.rect(X0, Y0, X0 + bw, Y0 + 0.06, True, 0.16)
                c.rect(X0, Y0, X0 + 0.05, Y0 + bh, True, 0.10)

            c.wrap(brick, x0, y0, bw, bh)
    for _ in range(int(size * size / 22)):
        r = rng.randrange(rows)
        x = rng.uniform(0.6, size - 0.6)
        y = r * bh + rng.choice([0.55, bh - 0.55])
        c.wrap(lambda dx, dy, x=x, y=y: random_stamp(c, rng, x + dx, y + dy, 1.0, 0.9), x - 1, y - 1, 2, 2)
    return c.save("bricks_%d" % size)


def tex_planks(seed=4, size=16, pw=1.5):
    """Deck and hull planks along the texture's width: seams, staggered butt joints with nail
    pairs, faint grain, and the pirate ship's dash and X marks."""
    rng = random.Random(seed)
    c = Canvas(size, size)
    rows = int(size / pw)
    for r in range(rows):
        y0 = r * pw
        c.rect(0, y0 + pw - 0.07, size, y0 + pw, False, 0.26)
        c.rect(0, y0, size, y0 + 0.05, True, 0.14)
        shade = rng.uniform(-1, 1)
        c.rect(0, y0, size, y0 + pw, shade > 0, abs(shade) * 0.05)
        for _ in range(3):
            gy = y0 + rng.uniform(0.25, pw - 0.25)
            gx = rng.uniform(0, size)
            c.wrap(lambda dx, dy, gx=gx, gy=gy: c.line([(gx + dx, gy + dy), (gx + dx + rng.uniform(2, 5), gy + dy)], False, 0.06, 0.05), gx, gy, 5, 0.1)
        joint = rng.uniform(1, size - 1)
        for jx in (joint, (joint + size / 2) % size):
            c.wrap(lambda dx, dy, jx=jx, y0=y0: (
                c.rect(jx + dx - 0.04, y0 + dy, jx + dx + 0.04, y0 + dy + pw, False, 0.24),
                nails(c, jx + dx - 0.3, y0 + dy + pw / 2, 2, 0.6, 0.07, 0.9),
                nails(c, jx + dx + 0.3, y0 + dy + pw / 2, 2, 0.6, 0.07, 0.9),
            ), jx - 1, y0, 2, pw)
    for _ in range(int(size * size / 18)):
        x = rng.uniform(0.5, size - 0.5)
        y = rng.randrange(rows) * pw + pw / 2
        if rng.random() < 0.6:
            c.wrap(lambda dx, dy, x=x, y=y: slash(c, x + dx, y + dy, 0.7, 0.07, 0.9, angle=rng.choice([0.9, 1.1])), x - 1, y - 1, 2, 2)
        else:
            c.wrap(lambda dx, dy, x=x, y=y: weld_x(c, x + dx, y + dy, 0.28, 0.07, 0.9), x - 1, y - 1, 2, 2)
    return c.save("planks_%d" % size)


def tex_shingles(seed=5, size=16, tw=2.5, th=1.6):
    """Roof tiles: staggered rows with a shadow under each row's edge and a diagonal stroke."""
    rng = random.Random(seed)
    c = Canvas(size, size)
    rows = int(size / th)
    for r in range(rows):
        y0 = r * th
        off = (tw / 2) * (r % 2)
        for k in range(-1, int(size / tw) + 1):
            x0 = k * tw + off
            shade = rng.uniform(-1, 1)

            def tile(dx, dy, x0=x0, y0=y0, shade=shade):
                X0, Y0 = x0 + dx, y0 + dy
                c.rect(X0, Y0, X0 + tw, Y0 + th, shade > 0, abs(shade) * 0.07)
                c.rect(X0, Y0 + th - 0.12, X0 + tw, Y0 + th, False, 0.30)
                c.rect(X0, Y0 + th - 0.18, X0 + tw, Y0 + th - 0.12, False, 0.12)
                c.rect(X0 + tw - 0.06, Y0, X0 + tw, Y0 + th, False, 0.20)
                c.rect(X0, Y0, X0 + tw, Y0 + 0.05, True, 0.12)
                if rng.random() < 0.45:
                    slash(c, X0 + tw * 0.5, Y0 + th * 0.45, 0.8, 0.06, 0.8, angle=-0.9)

            c.wrap(tile, x0, y0, tw, th)
    return c.save("shingles_%d" % size)


def tex_stone(seed=6, size=16):
    """Large dressed stones for quays, the lighthouse base and drowned walls."""
    rng = random.Random(seed)
    c = Canvas(size, size)
    y = 0.0
    while y < size - 0.01:
        h = rng.choice([2.0, 2.5, 3.0])
        h = min(h, size - y)
        x = rng.uniform(0, 1.5)
        while x < size + 3:
            w = rng.choice([3.0, 4.0, 5.0, 6.0])
            shade = rng.uniform(-1, 1)

            def block(dx, dy, x=x, y=y, w=w, h=h, shade=shade):
                X0, Y0 = x + dx, y + dy
                c.rect(X0, Y0, X0 + w, Y0 + h, shade > 0, abs(shade) * 0.07)
                c.rect(X0, Y0 + h - 0.1, X0 + w, Y0 + h, False, 0.28)
                c.rect(X0 + w - 0.1, Y0, X0 + w, Y0 + h, False, 0.24)
                c.rect(X0, Y0, X0 + w, Y0 + 0.08, True, 0.18)
                c.rect(X0, Y0, X0 + 0.07, Y0 + h, True, 0.12)
                if rng.random() < 0.35:
                    cx, cy = X0 + rng.uniform(0.4, w - 0.4), Y0 + rng.uniform(0.4, h - 0.4)
                    c.polygon([(cx, cy), (cx + 0.35, cy + 0.1), (cx + 0.15, cy + 0.32)], False, 0.18)

            c.wrap(block, x, y, w, h)
            x += w
        y += h
    for _ in range(int(size * size / 30)):
        x, yy = rng.uniform(0.5, size - 0.5), rng.uniform(0.5, size - 0.5)
        c.wrap(lambda dx, dy, x=x, yy=yy: random_stamp(c, rng, x + dx, yy + dy, 1.0, 0.8), x - 1, yy - 1, 2, 2)
    return c.save("stone_%d" % size)


def tex_rock(seed=7, size=16):
    """Rough rock for reefs, cliffs and the volcano: faceted crack lines, chips and speckles."""
    rng = random.Random(seed)
    c = Canvas(size, size)
    for _ in range(int(size * size / 5)):
        x, y = rng.uniform(0, size), rng.uniform(0, size)
        r = rng.uniform(0.6, 1.8)
        light = rng.random() < 0.45
        c.wrap(lambda dx, dy, x=x, y=y, r=r, light=light: c.polygon(
            [(x + dx + r * math.cos(a), y + dy + r * 0.8 * math.sin(a)) for a in [rng.uniform(0, 6.28) for _ in range(5)]],
            light, 0.05), x - r, y - r, 2 * r, 2 * r)
    for _ in range(int(size * size / 9)):
        x, y = rng.uniform(0, size), rng.uniform(0, size)
        pts = [(x, y)]
        for _k in range(rng.randint(2, 4)):
            px, py = pts[-1]
            pts.append((px + rng.uniform(-1.4, 1.4), py + rng.uniform(-1.0, 1.0)))
        c.wrap(lambda dx, dy, pts=pts: (
            c.line([(px + dx, py + dy + 0.06) for px, py in pts], True, 0.12, 0.06),
            c.line([(px + dx, py + dy) for px, py in pts], False, 0.26, 0.07),
        ), x - 4, y - 4, 8, 8)
    for _ in range(int(size * size * 1.5)):
        x, y = rng.uniform(0, size), rng.uniform(0, size)
        c.ellipse(x, y, 0.05, 0.05, rng.random() < 0.5, 0.18)
    for _ in range(int(size * size / 40)):
        x, y = rng.uniform(0.5, size - 0.5), rng.uniform(0.5, size - 0.5)
        c.wrap(lambda dx, dy, x=x, y=y: random_stamp(c, rng, x + dx, y + dy, 1.0, 0.7), x - 1, y - 1, 2, 2)
    return c.save("rock_%d" % size)


def tex_sand(seed=8, size=16):
    """Sand: soft ripple arcs, grains and the odd shell or starfish stamp, all faint."""
    rng = random.Random(seed)
    c = Canvas(size, size)
    for _ in range(int(size * size / 3)):
        x, y = rng.uniform(0, size), rng.uniform(0, size)
        w = rng.uniform(1.5, 3.5)
        c.wrap(lambda dx, dy, x=x, y=y, w=w: (
            c.draw.arc([c.s(x + dx), c.s(y + dy), c.s(x + dx + w), c.s(y + dy + w * 0.35)], 200, 340, fill=c.ink(False, 0.10), width=int(c.s(0.06))),
            c.draw.arc([c.s(x + dx), c.s(y + dy + 0.07), c.s(x + dx + w), c.s(y + dy + w * 0.35 + 0.07)], 200, 340, fill=c.ink(True, 0.08), width=int(c.s(0.05))),
        ), x, y, w, w)
    for _ in range(int(size * size * 2.5)):
        x, y = rng.uniform(0, size), rng.uniform(0, size)
        c.ellipse(x, y, 0.045, 0.045, rng.random() < 0.4, 0.16)
    for _ in range(int(size * size / 60)):
        x, y = rng.uniform(1, size - 1), rng.uniform(1, size - 1)
        if rng.random() < 0.5:
            pts = []
            for k in range(10):
                a = k * math.pi / 5 - math.pi / 2
                r = 0.32 if k % 2 == 0 else 0.13
                pts.append((x + r * math.cos(a), y + r * math.sin(a)))
            c.polygon(pts, False, 0.16)
        else:
            dot_cluster(c, x, y, 2, 2, 0.3, 0.09, 0.7)
    return c.save("sand_%d" % size)


def tex_coral(seed=9, size=8):
    """Coral polyps: rings packed in loose rows, like a brain or star coral's surface."""
    rng = random.Random(seed)
    c = Canvas(size, size)
    pitch = 0.62
    rows = int(size / (pitch * 0.87))
    for r in range(rows):
        y = r * pitch * 0.87 + 0.3
        off = pitch / 2 * (r % 2)
        for k in range(int(size / pitch) + 1):
            x = k * pitch + off
            rr = pitch * rng.uniform(0.3, 0.42)
            c.wrap(lambda dx, dy, x=x, y=y, rr=rr: (
                c.ellipse(x + dx + 0.04, y + dy + 0.05, rr, rr, False, 0.26),
                c.ellipse(x + dx, y + dy, rr * 0.82, rr * 0.82, True, 0.20),
                c.ellipse(x + dx, y + dy, rr * 0.38, rr * 0.38, False, 0.30),
            ), x - 1, y - 1, 2, 2)
    return c.save("coral_%d" % size)


def tex_asphalt(seed=10, size=16):
    rng = random.Random(seed)
    c = Canvas(size, size)
    for _ in range(int(size * size * 4)):
        x, y = rng.uniform(0, size), rng.uniform(0, size)
        c.ellipse(x, y, 0.04, 0.04, rng.random() < 0.5, 0.14)
    for _ in range(int(size * size / 25)):
        x, y = rng.uniform(0, size), rng.uniform(0, size)
        pts = [(x, y)]
        for _k in range(3):
            px, py = pts[-1]
            pts.append((px + rng.uniform(-1.2, 1.2), py + rng.uniform(-1.2, 1.2)))
        c.wrap(lambda dx, dy, pts=pts: c.line([(px + dx, py + dy) for px, py in pts], False, 0.2, 0.05), x - 4, y - 4, 8, 8)
    for _ in range(int(size * size / 50)):
        x, y = rng.uniform(1, size - 1), rng.uniform(1, size - 1)
        c.wrap(lambda dx, dy, x=x, y=y: random_stamp(c, rng, x + dx, y + dy, 1.0, 0.6), x - 1, y - 1, 2, 2)
    return c.save("asphalt_%d" % size)


def tex_metal(seed=11, size=8):
    """Painted metal panels: seams every few studs, rivet rows along them."""
    rng = random.Random(seed)
    c = Canvas(size, size)
    for x in (0, 4):
        c.rect(x, 0, x + 0.06, size, False, 0.26)
        c.rect(x + 0.06, 0, x + 0.11, size, True, 0.12)
        for k in range(16):
            c.ellipse(x + 0.35, k * 0.5 + 0.25, 0.07, 0.07, False, 0.3)
            c.ellipse(x + 0.33, k * 0.5 + 0.23, 0.05, 0.05, True, 0.2)
    for y in (0, 4):
        c.rect(0, y, size, y + 0.06, False, 0.26)
        c.rect(0, y + 0.06, size, y + 0.11, True, 0.12)
    for _ in range(6):
        x, y = rng.uniform(0.8, size - 0.8), rng.uniform(0.8, size - 0.8)
        random_stamp(c, rng, x, y, 1.0, 0.7)
    return c.save("metal_%d" % size)


def tex_glass():
    """A window pane's two cartoon glints, drawn over a deep blue-grey part (style guide)."""
    c = Canvas(8, 8)
    c.rect(0, 0, 8, 8, True, 0.0)
    c.polygon([(1.2, 7.6), (2.4, 7.6), (6.6, 0.4), (5.4, 0.4)], True, 0.30)
    c.polygon([(3.0, 7.6), (3.5, 7.6), (7.6, 0.6), (7.1, 0.6)], True, 0.22)
    for k in range(4):
        slash(c, 1.2 + k * 1.6, 1.4 + (k % 2) * 4.0, 0.9, 0.08, 0.5, angle=-0.9)
    return c.save("glass")


def tex_bevel(name: str, aspect_w: float, aspect_h: float):
    """A face's baked bevel, stretched over the whole face: lit along the top and left edges,
    shaded along the bottom and right, with a faint dark contact line round the border."""
    unit = 4.0
    w, h = aspect_w * unit, aspect_h * unit
    c = Canvas(w, h)
    band = 0.16
    c.rect(0, 0, w, band, True, 0.30)
    c.rect(0, 0, band, h, True, 0.18)
    c.rect(0, h - band, w, h, False, 0.24)
    c.rect(w - band, 0, w, h, False, 0.20)
    c.rect(0, 0, w, 0.03, False, 0.25)
    c.rect(0, h - 0.03, w, h, False, 0.30)
    c.rect(0, 0, 0.03, h, False, 0.25)
    c.rect(w - 0.03, 0, w, h, False, 0.30)
    return c.save(name)


def tex_sail(seed=12):
    """Canvas with a stitched zigzag hem and two seams, like mint's pirate sails."""
    rng = random.Random(seed)
    c = Canvas(16, 16)
    for y in (5.3, 10.6):
        c.rect(0, y, 16, y + 0.06, False, 0.18)
    edge = 0.6
    for side in (0, 1):
        y = 15.4 if side == 0 else 0.6
        pts = []
        for k in range(33):
            pts.append((k * 0.5, y + (0.25 if k % 2 else -0.25)))
        c.line(pts, False, 0.32, 0.07)
    for k in range(40):
        x, y = rng.uniform(1, 15), rng.uniform(1, 15)
        c.ellipse(x, y, 0.06, 0.06, False, 0.12)
    return c.save("sail")


def tex_studs_patchy(seed=13, size=32):
    """Random patches of studs with the odd stud missing and plain plate between them, so a
    tiled material never shows studs in full rows plate after plate (style guide)."""
    rng = random.Random(seed)
    c = Canvas(size, size)
    occupied = [[False] * size for _ in range(size)]
    for _ in range(26):
        w, h = rng.randint(2, 7), rng.randint(2, 6)
        x0, y0 = rng.randrange(size), rng.randrange(size)
        for i in range(w):
            for j in range(h):
                occupied[(x0 + i) % size][(y0 + j) % size] = True
    for i in range(size):
        for j in range(size):
            if occupied[i][j] and rng.random() > 0.07:
                stud(c, i + 0.5, j + 0.5, 0.29, 0.75 * rng.uniform(0.8, 1.0))
    for _ in range(10):
        x, y = rng.uniform(1, size - 1), rng.uniform(1, size - 1)
        if not occupied[int(x)][int(y)]:
            random_stamp(c, rng, x, y, 1.0, 0.7)
    return c.save("studs_patchy_%d" % size)


def tex_plain(seed=14, size=16):
    """A large plain plate: a very faint checker (about 1.5%) and a few sparse stamps near edges."""
    rng = random.Random(seed)
    c = Canvas(size, size)
    for i in range(0, size, 4):
        for j in range(0, size, 4):
            if (i // 4 + j // 4) % 2 == 0:
                c.rect(i, j, i + 4, j + 4, rng.random() < 0.5, 0.025)
    for _ in range(3):
        x, y = rng.uniform(1, size - 1), rng.uniform(1, size - 1)
        random_stamp(c, rng, x, y, 1.0, 0.6)
    return c.save("plain_%d" % size)


# Opaque versions for MaterialVariants: the ink is baked over light grey, and the part's colour
# multiplies it, so one material serves every colour. Parts using them are drawn about 1/MV_BASE
# brighter to make up for the grey.
MV_BASE = 219
MATERIALS = {
    # material variant name: (overlay file, studs per tile)
    "SE_Sand": ("sand_16", 16),
    "SE_Rock": ("rock_16", 16),
    "SE_Stone": ("stone_16", 16),
    "SE_Bricks": ("bricks_16", 16),
    "SE_Planks": ("planks_16", 16),
    "SE_Shingles": ("shingles_16", 16),
    "SE_Coral": ("coral_8", 8),
    "SE_Studs": ("studs_patchy_32", 32),
    "SE_StudsFull": ("studs_16", 16),
    "SE_Inlets": ("inlets_8", 8),
    "SE_Asphalt": ("asphalt_16", 16),
    "SE_Metal": ("metal_8", 8),
    "SE_Plain": ("plain_16", 16),
}


def bake_mv(name: str) -> str:
    src = Image.open(os.path.join(OUT, name + ".png")).convert("RGBA")
    base = Image.new("RGBA", src.size, (MV_BASE, MV_BASE, MV_BASE, 255))
    base.alpha_composite(src)
    out = name + "_mv.png"
    base.convert("RGB").save(os.path.join(OUT, out))
    return out


def draw_all() -> list[str]:
    names = [
        tex_studs(), tex_inlets(), tex_bricks(), tex_planks(), tex_shingles(), tex_stone(), tex_rock(),
        tex_sand(), tex_coral(), tex_asphalt(), tex_metal(), tex_glass(), tex_sail(), tex_studs_patchy(),
        tex_plain(),
    ]
    for aw, ah in [(1, 1), (2, 1), (4, 1), (8, 1), (1, 2), (1, 4), (1, 8)]:
        names.append(tex_bevel("bevel_%dx%d" % (aw, ah), aw, ah))
    for overlay, _tile in MATERIALS.values():
        names.append(bake_mv(overlay))
    return names


def write_luau(ids: dict[str, str]):
    lines = [
        "--!strict",
        "-- Generated by prototypes/map/tools/textures.py. Do not edit by hand.",
        "-- Stud-style textures uploaded through Studio. Overlays are black and white ink on",
        "-- transparency; names ending _mv are the same ink baked over light grey for MaterialVariants.",
        "-- The number in a name is its tile size in studs.",
        "",
        "local MapTextures = {}",
        "",
        "MapTextures.ids = {",
    ]
    for key in sorted(ids):
        lines.append('\t["%s"] = "%s",' % (key[:-4] if key.endswith(".png") else key, ids[key]))
    lines += [
        "} :: { [string]: string }",
        "",
        "-- MaterialVariant name -> its colour map and studs per tile. Parts using one are drawn",
        "-- 1 / MV_BRIGHTNESS brighter, since the map multiplies the part colour by light grey.",
        "MapTextures.MV_BRIGHTNESS = %s" % repr(round(MV_BASE / 255, 4)),
        "MapTextures.materials = {",
    ]
    for mv, (overlay, tile) in sorted(MATERIALS.items()):
        lines.append('\t%s = { colorMap = "%s", studsPerTile = %d },' % (mv, ids[overlay + "_mv.png"], tile))
    lines += [
        "} :: { [string]: { colorMap: string, studsPerTile: number } }",
        "",
        "return MapTextures",
        "",
    ]
    with open(LUAU, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))


def preview(names: list[str]):
    """A contact sheet of every overlay over a few part colours, for checking by eye."""
    colours = [(226, 196, 120), (196, 92, 70), (88, 140, 190), (120, 170, 90)]
    tile = 160
    sheet = Image.new("RGB", (tile * len(colours), tile * len(names)), (40, 40, 40))
    for r, n in enumerate(names):
        img = Image.open(os.path.join(OUT, n)).convert("RGBA")
        img = img.resize((tile, int(tile * img.height / img.width)), Image.LANCZOS).crop((0, 0, tile, tile))
        for k, col in enumerate(colours):
            base = Image.new("RGBA", (tile, tile), col + (255,))
            base.alpha_composite(img)
            sheet.paste(base.convert("RGB"), (k * tile, r * tile))
    sheet.save(os.path.join(ROOT, "shots", "textures_sheet.png"))


def main():
    names = draw_all()
    preview(names)
    print("drew", len(names), "textures")
    if len(sys.argv) > 1 and sys.argv[1] == "upload":
        # Upload only images that are new or changed since the last upload (ids.json keeps each
        # file's hash), so reruns don't fill the account with copies.
        import hashlib

        sys.path.insert(0, HERE)
        from studio import Studio

        cache_path = os.path.join(OUT, "ids.json")
        cache = {}
        if os.path.exists(cache_path):
            with open(cache_path, encoding="utf-8") as f:
                cache = json.load(f)

        def digest(name):
            with open(os.path.join(OUT, name), "rb") as f:
                return hashlib.sha1(f.read()).hexdigest()

        todo = []
        for n in names:
            entry = cache.get(n)
            if isinstance(entry, str):  # first upload, before hashes were kept
                cache[n] = {"id": entry, "sha1": digest(n)}
            elif not entry or entry.get("sha1") != digest(n):
                todo.append(n)
        if todo:
            with Studio() as studio:
                uploaded = studio.upload_images(OUT, todo)
            missing = [n for n in todo if n not in uploaded]
            if missing:
                raise SystemExit("not uploaded: %r" % missing)
            for n in todo:
                cache[n] = {"id": uploaded[n], "sha1": digest(n)}
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(cache, f, indent=1, sort_keys=True)
        write_luau({n: cache[n]["id"] for n in names})
        print("uploaded", len(todo), "of", len(names))


if __name__ == "__main__":
    main()
