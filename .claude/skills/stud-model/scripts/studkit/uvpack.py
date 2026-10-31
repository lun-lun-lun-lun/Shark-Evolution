"""UV layout: every textured face is its own island at one texel density.

Faceted models are flat per face, so projecting each face onto its own plane
has no distortion, and each face becomes one "plate" the painter can shade
on its own. Islands are shelf-packed; the texel density is the largest that
fits. Palette parts (teeth, eyes, mouth bag) map into small flat swatches.
On a big model, shared stud tiles replace the islands of its tiled parts.
"""
import math
import random

from . import geo


def _islands(mb, palette_parts):
    infos = []
    for fi, idx in enumerate(mb.faces):
        part = mb.parts[fi]
        pts = [mb.verts[i] for i in idx]
        n = geo.newell(pts)
        info = dict(fi=fi, part=part, n=n, palette=part in palette_parts, pts=pts)
        if not info["palette"]:
            best_l, best_e = -1.0, None
            for k in range(len(pts)):
                e = geo.sub(pts[(k + 1) % len(pts)], pts[k])
                l = geo.length(e)
                if l > best_l:
                    best_l, best_e = l, e
            u = geo.norm(geo.sub(best_e, geo.mul(n, geo.dot(best_e, n))))
            v = geo.cross(n, u)
            o = geo.centroid(pts)
            poly = [(geo.dot(geo.sub(p, o), u), geo.dot(geo.sub(p, o), v)) for p in pts]
            xs = [p[0] for p in poly]
            ys = [p[1] for p in poly]
            info.update(u=u, v=v, o=o, poly=poly, minx=min(xs), miny=min(ys),
                        w=max(xs) - min(xs), h=max(ys) - min(ys), area=geo.polygon_area(pts))
        infos.append(info)
    return infos


def _shelf(islands, density, width, height, pad):
    order = sorted(islands, key=lambda f: (-f["h"], -f["w"]))
    x = y = shelf_h = 0
    place = {}
    for f in order:
        wpx = int(math.ceil(f["w"] * density)) + 2 * pad
        hpx = int(math.ceil(f["h"] * density)) + 2 * pad
        if wpx > width:
            return None
        if x + wpx > width:
            x, y, shelf_h = 0, y + shelf_h, 0
        if y + hpx > height:
            return None
        place[f["fi"]] = (x, y, wpx, hpx)
        x += wpx
        shelf_h = max(shelf_h, hpx)
    return place


def _tile_slots(tiles):
    """One square island per tile variant of each tiled part: the shared stud
    tiles (toolkit.md, `STUD_TILES`). Painted like a plate seen square-on."""
    s = tiles["size"]
    h = s * 0.5
    poly = [(-h, -h), (h, -h), (h, h), (-h, h)]
    slots = []
    for part in tiles["parts"]:
        for v in range(tiles.get("variants", 4)):
            slots.append(dict(fi=-1 - len(slots), part=part, n=(0.0, 0.0, 1.0), palette=False,
                              pts=[(x, y, 0.0) for x, y in poly], u=(1.0, 0.0, 0.0), v=(0.0, 1.0, 0.0),
                              o=(0.0, 0.0, 0.0), poly=poly, minx=-h, miny=-h, w=s, h=s, area=s * s,
                              tile_slot=(part, v)))
    return slots


def layout(mb, size, palette_parts, pad=3, swatch=8, tiles=None):
    """tiles: None, or dict(size, parts, variants=4, seed=1, ngons=False) for
    shared stud tiles. Then every quad of those parts maps onto one whole tile
    (corner to corner, a random variant at a random quarter turn) instead of
    getting its own island, so a big model's plates all reuse a few tiles at
    full density. ngons=True maps their triangles and other faces onto the
    tiles too: on a very big model their own islands (nose domes, fin tips,
    caps) outgrew the map."""
    infos = _islands(mb, set(palette_parts))
    slots = []
    if tiles:
        tparts = set(tiles["parts"])
        ngons = tiles.get("ngons", False)
        for f in infos:
            if not f["palette"] and f["part"] in tparts and (ngons or len(mb.faces[f["fi"]]) == 4):
                f["tile"] = True
        slots = _tile_slots(tiles)
    islands = [f for f in infos if not f["palette"] and not f.get("tile")] + slots
    pal = sorted({f["part"] for f in infos if f["palette"]})
    cols = size // swatch
    rows = (len(pal) + cols - 1) // cols if pal else 0
    strip = rows * swatch
    lo, hi, best = 1.0, 2000.0, None
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        place = _shelf(islands, mid, size, size - strip, pad)
        if place is None:
            hi = mid
        else:
            lo, best = mid, (mid, place)
    if best is None:
        raise RuntimeError("faces don't fit the texture even at 1 px per stud")
    density, place = best
    swatches = {}
    for i, part in enumerate(pal):
        swatches[part] = ((i % cols) * swatch, size - strip + (i // cols) * swatch, swatch, swatch)
    for f in slots:
        x0, y0, w, h = place[f["fi"]]
        f["ox"], f["oy"] = x0 + pad, y0 + pad
        f["box"] = (x0, y0, x0 + w, y0 + h)
    by_part = {}
    for f in slots:
        by_part.setdefault(f["part"], []).append(f)
    rng = random.Random(tiles.get("seed", 1)) if tiles else None

    uvs = []
    for f in infos:
        corners = len(mb.faces[f["fi"]])
        if f.get("tile"):
            # The plate shows a patch of a shared tile at true scale, so its studs
            # keep their size and shape: stretching a whole tile onto a narrow
            # plate squashed them into bars. A random variant, quarter turn and
            # spot in the tile hide the repeats.
            slot = rng.choice(by_part[f["part"]])
            turn = rng.randrange(4)
            s = slot["w"]
            w, h = f["w"], f["h"]
            pts = [(px - f["minx"], py - f["miny"]) for px, py in f["poly"]]
            if turn == 1:
                pts, w, h = [(y, w - x) for x, y in pts], h, w
            elif turn == 2:
                pts = [(w - x, h - y) for x, y in pts]
            elif turn == 3:
                pts, w, h = [(h - y, x) for x, y in pts], h, w
            k = min(1.0, s / max(w, h, 1e-9))  # a plate bigger than the tile shrinks to fit
            ox = slot["ox"] + rng.uniform(0.0, s - w * k) * density
            oy = slot["oy"] + rng.uniform(0.0, s - h * k) * density
            uvs.append([((ox + x * k * density) / size, (oy + y * k * density) / size) for x, y in pts])
            continue
        if f["palette"]:
            x0, y0, w, h = swatches[f["part"]]
            cx, cy, r = x0 + w * 0.5, y0 + h * 0.5, w * 0.5 - 2.0
            uvs.append([((cx + r * math.cos(2 * math.pi * k / corners)) / size,
                         (cy + r * math.sin(2 * math.pi * k / corners)) / size) for k in range(corners)])
        else:
            x0, y0, w, h = place[f["fi"]]
            f["ox"], f["oy"] = x0 + pad, y0 + pad
            f["box"] = (x0, y0, x0 + w, y0 + h)
            uvs.append([((f["ox"] + (px - f["minx"]) * density) / size,
                         (f["oy"] + (py - f["miny"]) * density) / size) for px, py in f["poly"]])
    return dict(size=size, density=density, faces=infos + slots, uvs=uvs, swatches=swatches, pad=pad)
