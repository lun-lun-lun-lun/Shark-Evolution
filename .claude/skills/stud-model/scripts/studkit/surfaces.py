"""Roblox's own surface textures: the cells every stud and inlet is stamped from.

Roblox draws a Part's Studs, Weld, Inlet and Universal surfaces from one texture in its client
(PlatformContent/pc/textures/studs.dds), copied unchanged into art/roblox/surfaces.png by
scripts/roblox_surfaces.py. It's a 128 x 2048 atlas of sixteen tiles, four of each kind, each tile 2 x 2
studs at 64 px a stud, on a neutral grey of 128. The user asked that every model with studs use one of Roblox's
official stud textures (2026-11-01), so paint.py stamps its studs and inlets from these cells instead of drawing
its own: a stud is the Studs tile's top-left cell, an inlet the Inlet tile's.

A cell multiplies the plate it lands on: texel / 128, so its flat margin leaves the plate alone and its stud
or recess shades it, as the engine shades a Part. The stud (or the inlet's recess) spans STUD_SHARE of the cell
and is lit from the cell's top right, so a stamp turns its cell in quarter turns to face the model's key light,
and scales it so the stud is the stamp's size in studs. Mips filter it down to the colour map's few pixels.
"""
import math
import os

import numpy as np

ATLAS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..",
                                     "art", "roblox", "surfaces.png"))
NEUTRAL = 128.0
CELL_PX = 64           # pixels a stud in the atlas
TILE_PX = 128          # one tile: 2 x 2 studs
TILES = {"studs": 0, "weld": 4, "inlet": 8, "universal": 12}   # first tile of each kind, top down
STUD_SHARE = 40 / 64   # the stud (and the inlet's recess) spans pixels 12-51 of its 64 px cell
# Where the cells are lit from, in the cell's own frame with v up: right and up (measured, 2026-11-01).
LIGHT = (0.684, 0.730)

_cache = {}


def _load():
    """The atlas as grey levels 0-255, rows top down: through Pillow where there is one, and through Blender's
    own image loader inside a build (Blender's Python has no Pillow)."""
    if "atlas" not in _cache:
        try:
            from PIL import Image
            _cache["atlas"] = np.asarray(Image.open(ATLAS).convert("L"), np.float32)
        except ImportError:
            import bpy
            img = bpy.data.images.load(ATLAS, check_existing=False)
            img.colorspace_settings.name = "Non-Color"  # the stored values, not linearised
            w, h = img.size
            px = np.empty(w * h * 4, np.float32)
            img.pixels.foreach_get(px)
            bpy.data.images.remove(img)
            _cache["atlas"] = np.flipud(px.reshape(h, w, 4)[..., 0] * 255.0)  # Blender's rows run bottom up
    return _cache["atlas"]


def _mips(img):
    """img and its box-filtered halves down to 2 px, finest first."""
    levels = [img]
    while levels[-1].shape[0] > 2:
        a = levels[-1]
        levels.append(0.25 * (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]))
    return levels


def _cell(kind):
    """The kind's cell as factors (texel / 128), rows top down, with its footprint (0..1) beside it: both as
    mip pyramids."""
    key = ("cell", kind)
    if key not in _cache:
        atlas = _load()
        t = TILES[kind] * TILE_PX
        raw = atlas[t:t + CELL_PX, 0:CELL_PX]
        factor = raw / NEUTRAL
        foot = (np.abs(raw - NEUTRAL) > 3.0).astype(np.float32)
        # The footprint is the stud's square: fill it between its outermost marked rows and columns.
        ys, xs = np.nonzero(foot)
        foot[ys.min():ys.max() + 1, xs.min():xs.max() + 1] = 1.0
        _cache[key] = (_mips(factor), _mips(foot))
    return _cache[key]


def turn_for(light):
    """The quarter turn (0-3, counterclockwise) that best points a cell's lit side at `light`, a 2D direction in
    the stamp's frame (u right, v up)."""
    best, best_k = -2.0, 0
    for k in range(4):
        a = k * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        lx, ly = LIGHT[0] * c - LIGHT[1] * s, LIGHT[0] * s + LIGHT[1] * c
        d = lx * light[0] + ly * light[1]
        if d > best:
            best, best_k = d, k
    return best_k


def _bilinear(img, x, y):
    """img sampled at continuous pixel coordinates (x right, y down), clamped to its edge."""
    h, w = img.shape
    x = np.clip(x, 0.0, w - 1.0)
    y = np.clip(y, 0.0, h - 1.0)
    x0 = np.floor(x).astype(np.int32)
    y0 = np.floor(y).astype(np.int32)
    x1 = np.minimum(x0 + 1, w - 1)
    y1 = np.minimum(y0 + 1, h - 1)
    fx, fy = x - x0, y - y0
    top = img[y0, x0] * (1 - fx) + img[y0, x1] * fx
    bot = img[y1, x0] * (1 - fx) + img[y1, x1] * fx
    return top * (1 - fy) + bot * fy


def sample(kind, du, dv, size, px, turn=0, footprint=False):
    """One cell of `kind` stamped with its centre at du = dv = 0 (studs, in the stamp's frame, v up), scaled so
    its stud is `size` studs across and turned `turn` quarter turns. px: studs a pixel of the colour map, which
    picks the mip. Returns the factor (1 outside the cell), or with footprint=True the stud's cover (0 outside),
    shaped like du."""
    cell = size / STUD_SHARE
    k = turn % 4
    # Sample the unturned cell: turn the offset back by k quarter turns.
    if k == 0:
        u, v = du, dv
    elif k == 1:
        u, v = dv, -du
    elif k == 2:
        u, v = -du, -dv
    else:
        u, v = -dv, du
    cu = u / cell + 0.5
    cv = v / cell + 0.5
    inside = (cu > 0.0) & (cu < 1.0) & (cv > 0.0) & (cv < 1.0)
    out = np.zeros(du.shape, np.float32) if footprint else np.ones(du.shape, np.float32)
    if not inside.any():
        return out
    factors, feet = _cell(kind)
    levels = feet if footprint else factors
    want = cell / px  # pixels the cell covers in the colour map
    level = 0
    while level + 1 < len(levels) and levels[level + 1].shape[0] >= want:
        level += 1
    img = levels[level]
    n = img.shape[0]
    xs = cu[inside] * n - 0.5
    ys = (1.0 - cv[inside]) * n - 0.5  # rows run top down; v runs up
    out[inside] = _bilinear(img, xs, ys)
    return out
