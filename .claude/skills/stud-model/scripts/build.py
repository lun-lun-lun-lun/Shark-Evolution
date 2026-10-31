"""Build a stud-style model from a recipe in headless Blender.

    blender -b --factory-startup --python .claude/skills/stud-model/scripts/build.py -- <recipe.py> [options]

Options:
    --no-render     skip renders and sheets (geometry, texture, checks and FBX only)
    --views 2,5     re-render only these views (others reuse earlier renders)
    --out DIR       output folder (default: <recipe folder>/build)

Writes <name>.fbx, <name>.blend, <name>_color.png, compare-*.png, poses.png and
report.json, then prints the report. Exits with status 1 if a check fails.
"""
import importlib.util
import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from studkit import pipeline  # noqa: E402


def parse(argv):
    args = argv[argv.index("--") + 1:] if "--" in argv else []
    opts = dict(recipe=None, render=True, views=None, out=None)
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--no-render":
            opts["render"] = False
        elif a == "--views":
            i += 1
            opts["views"] = {int(v) for v in args[i].split(",") if v.strip()}
        elif a == "--out":
            i += 1
            opts["out"] = args[i]
        else:
            opts["recipe"] = a
        i += 1
    if not opts["recipe"]:
        raise SystemExit("usage: blender -b --python build.py -- <recipe.py> [--no-render] [--views 1,2] [--out DIR]")
    return opts


def load_recipe(path):
    spec = importlib.util.spec_from_file_location("recipe", path)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(os.path.abspath(path)))
    spec.loader.exec_module(module)
    return module


def main():
    opts = parse(sys.argv)
    recipe_path = os.path.abspath(opts["recipe"])
    out_dir = os.path.abspath(opts["out"] or os.path.join(os.path.dirname(recipe_path), "build"))
    try:
        report = pipeline.run(load_recipe(recipe_path), recipe_path, out_dir,
                              do_render=opts["render"], only_views=opts["views"])
    except Exception:
        traceback.print_exc()
        sys.exit(2)
    print("STUDKIT_REPORT " + json.dumps(report, default=str))
    sys.exit(1 if report["failed"] else 0)


main()
