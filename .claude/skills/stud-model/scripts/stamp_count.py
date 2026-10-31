"""Count the stamps a recipe's STAMPS rules give each part, without Blender.

    python .claude/skills/stud-model/scripts/stamp_count.py art/models/<name>/recipe.py

Prints, per part: plates (faces), plates with studs, studs, other stamps and the
mean stud alpha. Use it to tune stud density before a build: the numbers are the
same ones the build paints, because it runs the same placement code.
"""
import collections
import importlib.util
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from studkit import geo, paint, uvpack  # noqa: E402


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    path = os.path.abspath(sys.argv[1])
    sys.path.insert(0, os.path.dirname(path))
    spec = importlib.util.spec_from_file_location("recipe", path)
    recipe = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(recipe)

    mb = geo.MeshBuilder()
    recipe.build(mb)
    lay = uvpack.layout(mb, recipe.TEXTURE_SIZE, recipe.PALETTE_PARTS, tiles=getattr(recipe, "STUD_TILES", None))
    rules = getattr(recipe, "STAMPS", {})
    shade = dict(paint.SHADE_DEFAULTS, **(getattr(recipe, "SHADE", None) or {}))
    seed = getattr(recipe, "SEED", 1)

    plates, studded, studs, other = (collections.Counter() for _ in range(4))
    alpha = collections.defaultdict(list)
    for f in lay["faces"]:
        if f["palette"] or f.get("tile"):
            continue  # a tiled face shows a shared tile, counted once as its slot
        part = f["part"]
        plates[part] += 1
        # Same seeding as paint.paint, so the counts match the painted map.
        rng = random.Random(seed * 1000003 + f["fi"] * 7919)
        has_studs = False
        for st in paint.place_random(f, rules.get(part, {}), rng, shade["margin"]):
            if st["kind"] == "studs":
                n = len(st["centers"]) if st.get("centers") else st["grid"][0] * st["grid"][1]
                studs[part] += n
                alpha[part].append(st.get("alpha", 1.0))
                has_studs = True
            else:
                other[part] += 1
        studded[part] += has_studs

    print("%-12s %6s %8s %6s %6s %6s" % ("part", "plates", "studded", "studs", "other", "alpha"))
    for part in sorted(plates):
        a = alpha[part]
        print("%-12s %6d %8d %6d %6d %6s" % (part, plates[part], studded[part], studs[part], other[part],
                                             "%.2f" % (sum(a) / len(a)) if a else "-"))
    print("%-12s %6d %8d %6d %6d" % ("total", sum(plates.values()), sum(studded.values()),
                                     sum(studs.values()), sum(other.values())))


main()
