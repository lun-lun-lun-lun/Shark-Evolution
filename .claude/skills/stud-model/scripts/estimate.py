"""Triangles and the smallest stud (px) for a recipe, without Blender: what the build's checks will report.

    python .claude/skills/stud-model/scripts/estimate.py megalodon
    python .claude/skills/stud-model/scripts/estimate.py megalodon --scale 9.555149 --tile 3.6 --variants 1

Plain Python, a few seconds a model. It builds the mesh as build.py does and lays out its colour map
(uvpack), so the numbers match the build's report.json exactly. --scale, --tile, --variants and --texture
swap the recipe's SCALE, TILE, STUD_TILES variants and TEXTURE_SIZE before it runs, to try settings without
editing it: the quick way to fit a big tiled shark into its budgets (creatures.md, "Stud tiles from 10 studs up").
Give a model's name (art/models/<name>/recipe.py) or a recipe's path.
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, HERE)

from studkit import geo, paint, uvpack  # noqa: E402


def recipe_path(name):
    return name if name.endswith(".py") else os.path.join(ROOT, "art", "models", name, "recipe.py")


def load(name, scale=None, tile=None, variants=None, texture=None):
    """The recipe as a module, with SCALE, TILE, STUD_TILES variants and TEXTURE_SIZE swapped when given."""
    path = recipe_path(name)
    src = open(path, encoding="utf-8").read()
    if scale is not None:
        src = re.sub(r"^SCALE = [0-9.]+", "SCALE = %r" % scale, src, count=1, flags=re.M)
    if tile is not None:
        # The whole line, so a tile worked out from K (TILE = 3.4 * K / 1.4) can be swapped too.
        src = re.sub(r"^TILE = .*$", "TILE = %r" % tile, src, count=1, flags=re.M)
    if variants is not None:
        src = re.sub(r"variants=\d+", "variants=%d" % variants, src, count=1)
    if texture is not None:
        src = re.sub(r"^TEXTURE_SIZE = \d+", "TEXTURE_SIZE = %d" % texture, src, count=1, flags=re.M)
    mod = type(sys)("estimate_" + re.sub(r"\W", "_", os.path.basename(os.path.dirname(path))))
    mod.__file__ = path
    exec(compile(src, path, "exec"), mod.__dict__)
    return mod


def estimate(name, **swaps):
    mod = load(name, **swaps)
    mb = geo.MeshBuilder()
    mod.build(mb)
    tiles = getattr(mod, "STUD_TILES", None)
    lay = uvpack.layout(mb, mod.TEXTURE_SIZE, mod.PALETTE_PARTS, tiles=tiles)
    stud = paint.smallest_studs(getattr(mod, "STAMPS", {}))
    ys = [v[1] for v in mb.verts]
    return dict(triangles=sum(len(f) - 2 for f in mb.faces),
                smallest_stud_px=round(stud * lay["density"], 2) if stud else None,
                length=round(max(ys) - min(ys), 1), tile=tiles["size"] if tiles else None,
                variants=tiles.get("variants") if tiles else None, texture=mod.TEXTURE_SIZE)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("names", nargs="+", help="model names or recipe paths")
    ap.add_argument("--scale", type=float)
    ap.add_argument("--tile", type=float)
    ap.add_argument("--variants", type=int)
    ap.add_argument("--texture", type=int)
    a = ap.parse_args()
    for name in a.names:
        r = estimate(name, scale=a.scale, tile=a.tile, variants=a.variants, texture=a.texture)
        print("%-22s %5d triangles, smallest stud %s px, %s studs long, tile %s x %s variants, %s map"
              % (name, r["triangles"], r["smallest_stud_px"], r["length"], r["tile"], r["variants"], r["texture"]))


if __name__ == "__main__":
    main()
