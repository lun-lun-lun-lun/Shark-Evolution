"""How far a tiled model's plates stretch their stud tiles, without Blender.

    python .claude/skills/stud-model/scripts/stretch.py megalodon whale-shark

Studs keep one size on every model (style.md, "Scale"), but a tiled face bigger than its tile gets the whole
tile shrunk onto it (uvpack), so its studs come out bigger than everywhere else. On the spread-out tiers
(2026-10-31) the strips along the spine and belly, the jaw and the fins' edges stretched them up to 2.8
times until studkit cut them to tile size. Per model and per group (the body, the strips across its centre
line, the jaw, the fins and the rest) this prints the worst stretch and the share of the group's tiled
area stretched more than 1.25 times. A model without STUD_TILES has nothing to stretch.
"""
import argparse
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from estimate import load  # noqa: E402
from studkit import geo, uvpack  # noqa: E402

FINS = ("pectoral", "pelvic", "dorsal", "dorsal2", "anal", "caudal", "keel")


def survey(name):
    mod = load(name)
    tiles = getattr(mod, "STUD_TILES", None)
    if not tiles:
        return None
    mb = geo.MeshBuilder()
    mod.build(mb)
    infos = uvpack._islands(mb, set(mod.PALETTE_PARTS))
    parts, ngons, size = set(tiles["parts"]), tiles.get("ngons", False), tiles["size"]
    area, over, worst = defaultdict(float), defaultdict(float), defaultdict(float)
    for f in infos:
        if f["palette"] or f["part"] not in parts or not (ngons or len(mb.faces[f["fi"]]) == 4):
            continue
        meta = mb.meta[f["fi"]]
        group = meta.get("loft") or meta.get("prism") or "other"
        if group == "body":
            xs = [mb.verts[v][0] for v in mb.faces[f["fi"]]]
            if min(xs) < -1e-6 and max(xs) > 1e-6:  # a face across the centre line
                group = "body-centre"
        elif group in FINS:
            group = "fins"
        stretch = max(1.0, max(f["w"], f["h"]) / size)
        a = f["w"] * f["h"]
        area[group] += a
        worst[group] = max(worst[group], stretch)
        if stretch > 1.25:
            over[group] += a
    return {g: (round(worst[g], 2), round(100.0 * over[g] / area[g])) for g in sorted(area)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("names", nargs="+", help="model names or recipe paths")
    for name in ap.parse_args().names:
        r = survey(name)
        if r is None:
            print("%-22s no stud tiles" % name)
            continue
        print("%-22s %s" % (name, "  ".join("%s %.2fx (%d%% over 1.25x)" % (g, w, p) for g, (w, p) in r.items())))


if __name__ == "__main__":
    main()
