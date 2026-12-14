"""Build only a model's sections and skeleton (studkit.parts), in headless Blender: quicker than a full build, and it
leaves the model's own exports and approved fingerprints alone.

    blender -b --factory-startup --python .claude/skills/stud-model/scripts/build_parts.py -- <recipe.py> [options]

Options:
    --no-render     skip the sheet
    --out DIR       output folder (default: <recipe folder>/build)
    --kind KIND     try a kind of insides on a recipe that has no INSIDES yet

Writes <name>_parts.fbx, <name>_parts_color.png, <name>_parts.json and parts.png, then prints a one-line report.
"""
import importlib.util
import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from studkit import geo, paint, parts, uvpack  # noqa: E402


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    recipe_path, out, render, kind = None, None, True, None
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--no-render":
            render = False
        elif a == "--out":
            i += 1
            out = args[i]
        elif a == "--kind":
            i += 1
            kind = args[i]
        else:
            recipe_path = a
        i += 1
    recipe_path = os.path.abspath(recipe_path)
    spec = importlib.util.spec_from_file_location("recipe", recipe_path)
    recipe = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(recipe_path))
    spec.loader.exec_module(recipe)
    if kind and not getattr(recipe, "INSIDES", None):
        recipe.INSIDES = dict(kind=kind)
    out = os.path.abspath(out or os.path.join(os.path.dirname(recipe_path), "build"))
    os.makedirs(out, exist_ok=True)
    try:
        mb = geo.MeshBuilder()
        recipe.build(mb)
        lay = uvpack.layout(mb, recipe.TEXTURE_SIZE, recipe.PALETTE_PARTS, tiles=getattr(recipe, "STUD_TILES", None))
        img, _ = paint.paint(mb, lay, recipe.PALETTE, getattr(recipe, "STAMPS", {}), getattr(recipe, "SHADE", None),
                             getattr(recipe, "SEED", 1))
        info = parts.run(recipe, mb, lay, img, out, do_render=render)
    except Exception:
        traceback.print_exc()
        sys.exit(2)
    if info:
        keep = {k: info.get(k) for k in ("model", "kind", "triangles", "skeleton_triangles", "bones", "open_edges",
                                         "flipped_edges", "source_triangles")}
        keep["sections"] = len(info["sections"])
        print("STUDKIT_PARTS " + json.dumps(keep))
    else:
        print("STUDKIT_PARTS no INSIDES in this recipe")
    sys.exit(0)


main()
