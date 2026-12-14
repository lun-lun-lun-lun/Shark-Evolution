"""Paint the colour map: base colour, plate variation, baked bevel, stamps.

Everything is multiplicative on the base colour, so one stamp kit works on any
palette. Coordinates inside a face are its own 2D frame in studs (from
uvpack), so stamp sizes are real sizes on the model.

Stamp kinds and their parameters (studs):
    x       arm, width, depth, count (1 or 2 side by side)  Weld-style X mark
    slash   length, width, depth                            scratch or crack
    zigzag  length, width, depth, teeth                     zigzag scratch
    studs   size, gap, grid=(nx, ny), lift, alpha           Roblox's own studs
    inlet   size, gap, grid=(nx, ny), lift, alpha           Roblox's own inlets
    gill    length, width, depth                            long inset slit

Studs and inlets are Roblox's official Studs and Inlet surface textures (studkit.surfaces; user, 2026-11-01:
"for any models or builds that use studs, make sure it uses one of the roblox official stud textures"): each
is the engine's own cell, scaled so its stud is `size` across and turned to face the key light. alpha and lift
only set how strongly it shows over the plate (alpha 1 and the default lift 0.28 = Roblox's full contrast), so
studs can read as a faint texture rather than solid bumps.
"""
import math
import random

import numpy as np

from . import geo, surfaces

KEY_LIGHT = geo.norm((0.0, -0.45, 1.0))

SHADE_DEFAULTS = dict(
    variation=0.05,    # +-fraction of value per plate (face or brick)
    bevel=0.045,       # bevel band width, studs
    bevel_light=0.16,  # brightening on edges facing the key light
    bevel_dark=0.18,   # darkening on edges facing away
    contact=0.05,      # flat darkening along every edge
    margin=0.05,       # stamps keep this far from face edges, studs
)

STAMP_DEFAULTS = {
    "x": dict(arm=0.085, width=0.026, depth=0.42, count=1),
    "slash": dict(length=0.24, width=0.026, depth=0.40),
    "zigzag": dict(length=0.26, width=0.024, depth=0.38, teeth=3),
    "studs": dict(size=0.13, gap=0.045, grid=None, lift=0.28),
    "inlet": dict(size=0.11, gap=0.045, grid=None, lift=0.28),
    "gill": dict(length=0.34, width=0.045, depth=0.45),
}
STUD_GRIDS = ((2, 2), (2, 1), (1, 2), (3, 1), (1, 1))


# ---------------------------------------------------------------- 2D fields

def _inside(X, Y, poly):
    inside = np.zeros(X.shape, bool)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if abs(y2 - y1) < 1e-12:
            continue
        crosses = (y1 > Y) != (y2 > Y)
        xint = (x2 - x1) * (Y - y1) / (y2 - y1) + x1
        inside ^= crosses & (X < xint)
    return inside


def _seg_dist(X, Y, a, b):
    ax, ay = a
    dx, dy = b[0] - ax, b[1] - ay
    l2 = dx * dx + dy * dy + 1e-18
    t = np.clip(((X - ax) * dx + (Y - ay) * dy) / l2, 0.0, 1.0)
    return np.hypot(X - (ax + t * dx), Y - (ay + t * dy))


def _edge_field(X, Y, poly):
    dist = which = None
    for i in range(len(poly)):
        d = _seg_dist(X, Y, poly[i], poly[(i + 1) % len(poly)])
        if dist is None:
            dist, which = d, np.zeros(X.shape, np.int32)
        else:
            closer = d < dist
            dist = np.where(closer, d, dist)
            which = np.where(closer, i, which)
    return dist, which


def _rbox(X, Y, cx, cy, hw, hh, r, ang):
    c, s = math.cos(ang), math.sin(ang)
    lx = (X - cx) * c + (Y - cy) * s
    ly = -(X - cx) * s + (Y - cy) * c
    qx = np.abs(lx) - (hw - r)
    qy = np.abs(ly) - (hh - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def _grad(d):
    gy, gx = np.gradient(d)
    n = np.hypot(gx, gy) + 1e-9
    return gx / n, gy / n


def _cover(d, px):
    return np.clip(0.5 - d / px, 0.0, 1.0)


def _rim(d, px, width):
    return np.clip(1.0 - np.abs(d) / max(width, 1.2 * px), 0.0, 1.0)


# ---------------------------------------------------------------- stamps

def _to_frame(st, x, y):
    c, s = math.cos(st["ang"]), math.sin(st["ang"])
    return st["cx"] + x * c - y * s, st["cy"] + x * s + y * c


def _line_sdf(X, Y, st, segs, width):
    d = None
    for (x1, y1), (x2, y2) in segs:
        a = _to_frame(st, x1, y1)
        b = _to_frame(st, x2, y2)
        di = _seg_dist(X, Y, a, b) - width * 0.5
        d = di if d is None else np.minimum(d, di)
    return d


def _centers(st):
    """Where a stud or inlet stamp's studs sit, in face coordinates."""
    if st.get("centers"):
        return st["centers"]  # a stud field: centres already in face coordinates
    pitch = st["size"] + st["gap"]
    nx, ny = st["grid"]
    return [_to_frame(st, (i - (nx - 1) * 0.5) * pitch, (j - (ny - 1) * 0.5) * pitch)
            for i in range(nx) for j in range(ny)]


def _roblox(X, Y, st, light, px, footprint=False):
    """A stud or inlet stamp drawn from Roblox's own cells (studkit.surfaces): the product of every stud's
    cell, each turned so its lit side faces `light`; or, with footprint=True, how much each pixel the studs
    cover."""
    c, s = math.cos(st["ang"]), math.sin(st["ang"])
    turn = surfaces.turn_for((light[0] * c + light[1] * s, -light[0] * s + light[1] * c))
    out = np.zeros(X.shape, np.float32) if footprint else np.ones(X.shape, np.float32)
    for cx, cy in _centers(st):
        dx, dy = X - cx, Y - cy
        cell = surfaces.sample(st["kind"], dx * c + dy * s, -dx * s + dy * c, st["size"], px, turn, footprint)
        out = np.maximum(out, cell) if footprint else out * cell
    return out


def stud_field(f, size, gap, margin, rng=None, fill=None, drop=0.0):
    """Classic studs on a grid lined up with a face's long edge, keeping only
    studs that fit inside with `margin` to spare. The grid is sized to the
    room left inside that clearance, so a narrow plate still gets a row of
    studs instead of none.

    fill=None covers the whole face (at least 2 studs, or nothing). With
    fill=(lo, hi), only a patch spanning that fraction of the grid's columns
    and rows is kept, at a random spot, and `drop` is the chance that each
    stud in it is left out. Studs then look scattered across the model
    instead of tiled plate by plate (user, 2026-10-30)."""
    poly = f["poly"]
    pitch = size + gap
    clear = size * 0.5 * 1.42 * 0.75 + margin * 0.5  # a stud centre stays this far from every edge
    nx = int(max(0.0, f["w"] - 2 * clear) // pitch) + 1
    ny = int(max(0.0, f["h"] - 2 * clear) // pitch) + 1
    x0 = f["minx"] + (f["w"] - (nx - 1) * pitch) * 0.5
    y0 = f["miny"] + (f["h"] - (ny - 1) * pitch) * 0.5
    cells = []
    for i in range(nx):
        for j in range(ny):
            c = (x0 + i * pitch, y0 + j * pitch)
            if _poly_point_inside(c, poly) and _dist_to_edges(c, poly) >= clear:
                cells.append((i, j, c))
    if fill and cells:
        rng = rng or random.Random(0)
        i_lo, i_hi = min(c[0] for c in cells), max(c[0] for c in cells)
        j_lo, j_hi = min(c[1] for c in cells), max(c[1] for c in cells)
        pw = max(1, round(rng.uniform(*fill) * (i_hi - i_lo + 1)))
        ph = max(1, round(rng.uniform(*fill) * (j_hi - j_lo + 1)))
        pi = rng.randint(i_lo, i_hi - pw + 1)
        pj = rng.randint(j_lo, j_hi - ph + 1)
        patch = [c for c in cells if pi <= c[0] < pi + pw and pj <= c[1] < pj + ph]
        kept = [c for c in patch if rng.random() >= drop]
        cells = kept or patch[:1]
    centers = [c for _i, _j, c in cells]
    if len(centers) < (1 if fill else 2):
        return None
    return dict(kind="studs", size=size, gap=gap, lift=STAMP_DEFAULTS["studs"]["lift"], ang=0.0,
                centers=centers, cx=x0, cy=y0, radius=0.0, grid=(1, 1))


def stamp_factor(X, Y, st, light, px):
    """Multiplicative factor for one stamp over the grid X, Y (studs)."""
    kind = st["kind"]
    if kind in ("x", "slash", "zigzag"):
        if kind == "x":
            a = st["arm"]
            segs = []
            offsets = (0.0,) if st.get("count", 1) == 1 else (-a * 1.15, a * 1.15)
            for ox in offsets:
                segs += [((ox - a, -a), (ox + a, a)), ((ox - a, a), (ox + a, -a))]
        elif kind == "slash":
            h = st["length"] * 0.5
            segs = [((-h, 0.0), (h, 0.0))]
        else:
            h = st["length"] * 0.5
            n = st["teeth"]
            xs = [-h + 2 * h * k / n for k in range(n + 1)]
            amp = st["length"] / n * 0.45
            segs = [((xs[k], amp * (1 if k % 2 else -1)), (xs[k + 1], amp * (1 if (k + 1) % 2 else -1)))
                    for k in range(n)]
        d = _line_sdf(X, Y, st, segs, st["width"])
        gx, gy = _grad(d)
        shade = gx * light[0] + gy * light[1]
        rim = _rim(d, px, st["width"] * 0.9)
        return 1.0 - _cover(d, px) * st["depth"] - rim * 0.14 * shade * (d > 0)
    if kind in ("studs", "inlet"):
        strength = st.get("alpha", 1.0) * st["lift"] / STAMP_DEFAULTS[kind]["lift"]
        return 1.0 + strength * (_roblox(X, Y, st, light, px) - 1.0)
    if kind == "gill":
        d = _rbox(X, Y, st["cx"], st["cy"], st["width"] * 0.5, st["length"] * 0.5,
                  st["width"] * 0.45, st["ang"])
        gx, gy = _grad(d)
        shade = gx * light[0] + gy * light[1]
        rim = _rim(d, px, st["width"] * 0.5)
        return 1.0 - _cover(d, px) * st["depth"] - rim * 0.22 * shade
    raise ValueError("unknown stamp kind %r" % kind)


def stamp_cover(X, Y, st, px):
    """How much of each pixel a stud field covers, 0..1: where a field with a
    "color" paints its studs in that colour instead of the part's."""
    return _roblox(X, Y, st, (1.0, 1.0), px, footprint=True)


def stamp_radius(st):
    k = st["kind"]
    if k == "x":
        r = st["arm"] * 1.42 + st["width"]
        return r * (2.2 if st.get("count", 1) == 2 else 1.0)
    if k in ("slash", "zigzag"):
        return st["length"] * 0.5 + st["width"]
    if k in ("studs", "inlet"):
        nx, ny = st["grid"]
        w = nx * st["size"] + (nx - 1) * st["gap"]
        h = ny * st["size"] + (ny - 1) * st["gap"]
        return 0.5 * math.hypot(w, h)
    if k == "gill":
        return st["length"] * 0.5
    return 0.1


def smallest_studs(rules):
    """The smallest stud or inlet (studs across) that a set of STAMPS rules can
    paint, or None if they paint none. Studs keep one size on every model (user,
    2026-10-30), so the build checks this against the texel density."""
    sizes = []
    for rule in rules.values():
        field = rule.get("field")
        if field and field.get("chance", 0.0) > 0:
            sizes.append(field.get("size", 0.14))
        if rule.get("chance", 0.0) > 0:
            for kind in ("studs", "inlet"):
                if rule.get("kinds", {}).get(kind):
                    sizes.append(rule.get("params", {}).get(kind, {}).get("size", STAMP_DEFAULTS[kind]["size"]))
    return min(sizes) if sizes else None


def make_stamp(kind, rng, **params):
    st = dict(STAMP_DEFAULTS[kind])
    st.update(params)
    st["kind"] = kind
    if kind in ("studs", "inlet") and not st.get("grid"):
        st["grid"] = rng.choice(STUD_GRIDS if kind == "studs" else ((1, 1), (2, 1), (1, 1)))
    if kind == "x" and "count" not in params:
        st["count"] = 2 if rng.random() < 0.25 else 1
    return st


# ---------------------------------------------------------------- placement

def _poly_point_inside(p, poly):
    return bool(_inside(np.array([[p[0]]]), np.array([[p[1]]]), poly)[0, 0])


def _dist_to_edges(p, poly):
    d, _ = _edge_field(np.array([[p[0]]]), np.array([[p[1]]]), poly)
    return float(d[0, 0])


def _fits(c, r, poly, placed, margin):
    if not _poly_point_inside(c, poly) or _dist_to_edges(c, poly) < r + margin:
        return False
    return all(math.hypot(c[0] - q["cx"], c[1] - q["cy"]) > r + q["radius"] + 0.02 for q in placed)


def place_random(f, rule, rng, margin):
    """Stamps near corners and edges, never centred, 0..max per face. With a
    "field" rule, some faces instead get a grid or a random patch of classic
    studs. A rule's "alpha" range sets how faint its studs and inlets are."""
    alpha = rule.get("alpha")
    field = rule.get("field")
    if field and rng.random() < field.get("chance", 0.0):
        params = rule.get("params", {}).get("studs", {})
        st = stud_field(f, field.get("size", 0.14), field.get("gap", 0.06), margin, rng=rng,
                        fill=field.get("fill"), drop=field.get("drop", 0.0))
        if st:
            st["lift"] = params.get("lift", st["lift"])
            if alpha:
                st["alpha"] = rng.uniform(*alpha)
            if field.get("color"):
                st["color"] = field["color"]  # studs in their own colour, such as a whale shark's white spots
                if field.get("untinted"):
                    st["untinted"] = True  # and that colour in every tinted variant too
            return [st]
    if rng.random() > rule.get("chance", 0.0):
        return []
    kinds = list(rule.get("kinds", {}).items())
    if not kinds:
        return []
    total = float(sum(w for _, w in kinds))
    poly = f["poly"]
    cx = sum(p[0] for p in poly) / len(poly)
    cy = sum(p[1] for p in poly) / len(poly)
    placed = []
    for _ in range(rng.randint(1, rule.get("max", 1))):
        pick = rng.random() * total
        kind = kinds[-1][0]
        for k, w in kinds:
            pick -= w
            if pick <= 0:
                kind = k
                break
        st = make_stamp(kind, rng, **rule.get("params", {}).get(kind, {}))
        if alpha and kind in ("studs", "inlet"):
            st["alpha"] = rng.uniform(*alpha)
        if kind == "slash":
            st["ang"] = math.radians(rng.choice((1, -1)) * rng.uniform(20, 70))
        elif kind == "x":
            st["ang"] = math.radians(rng.uniform(-8, 8))
        else:
            st["ang"] = rng.choice((0.0, math.pi * 0.5)) if kind == "zigzag" else 0.0
        r = stamp_radius(st)
        for _attempt in range(8):
            k = rng.randrange(len(poly))
            p0 = poly[k]
            pa = poly[k - 1]
            pb = poly[(k + 1) % len(poly)]
            e1 = (pa[0] - p0[0], pa[1] - p0[1])
            e2 = (pb[0] - p0[0], pb[1] - p0[1])
            l1 = math.hypot(*e1) + 1e-9
            l2 = math.hypot(*e2) + 1e-9
            bis = (e1[0] / l1 + e2[0] / l2, e1[1] / l1 + e2[1] / l2)
            lb = math.hypot(*bis)
            if lb < 1e-6:
                bis = (cx - p0[0], cy - p0[1])
                lb = math.hypot(*bis) + 1e-9
            bis = (bis[0] / lb, bis[1] / lb)
            dist = (r + margin) * rng.uniform(1.5, 2.4)
            c = (p0[0] + bis[0] * dist, p0[1] + bis[1] * dist)
            if _fits(c, r, poly, placed, margin):
                st.update(cx=c[0], cy=c[1], radius=r)
                placed.append(st)
                break
    return placed


def _glint_cover(LX, LY, f, g, px):
    """A rule's "glint": the light streaks a cartoon draws across glass, chrome and gloss, a wide one and a
    thin one beside it, slanted `angle` degrees to the face's long edge. They're painted in, so a window
    reads as glass on any phone, whatever its surroundings reflect (toolkit.md, "MATERIALS"). Widths and
    the spot (`at`) are shares of the face's span across the streaks; `alpha` is how white they get."""
    a = math.radians(g.get("angle", 55.0))
    ca, sa = math.cos(a), math.sin(a)
    ds = [x * ca + y * sa for x, y in f["poly"]]
    lo, span = min(ds), max(ds) - min(ds)
    d = LX * ca + LY * sa
    wide, thin, gap = (g.get(k, v) * span for k, v in (("width", 0.17), ("thin", 0.06), ("gap", 0.07)))
    c1 = lo + span * g.get("at", 0.32)
    c2 = c1 + 0.5 * wide + gap + 0.5 * thin
    cover = np.maximum(np.clip((0.5 * wide - np.abs(d - c1)) / px + 0.5, 0.0, 1.0),
                       np.clip((0.5 * thin - np.abs(d - c2)) / px + 0.5, 0.0, 1.0))
    return cover * g.get("alpha", 0.55)


def _seams(f, rule, rng):
    """Extra brick seams across a long face, so plates don't sit in a perfect
    grid (mint's walls use bricks of mixed lengths). Seams run across the
    face's long axis; rule["seams"] = (chance, max_count, min_brick_studs)."""
    spec = rule.get("seams")
    if not spec or rng.random() > spec[0]:
        return []
    chance, max_count, min_len = spec
    lo, hi = f["minx"] + min_len, f["minx"] + f["w"] - min_len
    if hi <= lo:
        return []
    out = []
    for _ in range(rng.randint(1, max_count)):
        s = rng.uniform(lo, hi)
        if all(abs(s - o) >= min_len for o in out):
            out.append(s)
    return sorted(out)


def _face_light(f):
    n = f["n"]
    lp = geo.sub(KEY_LIGHT, geo.mul(n, geo.dot(KEY_LIGHT, n)))
    if geo.length(lp) < 0.2:
        up = (0.0, -1.0, 0.0) if abs(n[2]) > 0.9 else (0.0, 0.0, 1.0)
        lp = geo.sub(up, geo.mul(n, geo.dot(up, n)))
    l2 = (geo.dot(lp, f["u"]), geo.dot(lp, f["v"]))
    ln = math.hypot(*l2) + 1e-9
    return (l2[0] / ln, l2[1] / ln)


def _edge_light(f):
    pts, n = f["pts"], f["n"]
    out = []
    for i in range(len(pts)):
        e = geo.norm(geo.sub(pts[(i + 1) % len(pts)], pts[i]))
        out.append(geo.dot(geo.norm(geo.cross(e, n)), KEY_LIGHT))
    return np.array(out, np.float32)


def assign_explicit(mb, lay):
    """Attach each mb.stamps entry to the face it lands on. Tiled faces show a
    shared tile, so explicit stamps (gills) must land on untiled parts."""
    textured = [f for f in lay["faces"] if not f["palette"] and not f.get("tile") and not f.get("tile_slot")]
    misses = []
    for spec in mb.stamps:
        at, nh = spec["at"], spec["normal"]
        best = None
        for f in textured:
            if geo.dot(f["n"], nh) < 0.3:
                continue
            rel = geo.sub(at, f["o"])
            plane = abs(geo.dot(rel, f["n"]))
            if plane > 0.15:
                continue
            p2 = (geo.dot(rel, f["u"]), geo.dot(rel, f["v"]))
            if not _poly_point_inside(p2, f["poly"]):
                continue
            if best is None or plane < best[0]:
                best = (plane, f, p2)
        if best is None:
            misses.append(spec)
            continue
        _, f, p2 = best
        params = {k: v for k, v in spec.items() if k not in ("kind", "at", "normal", "align", "angle")}
        st = make_stamp(spec["kind"], random.Random(0), **params)
        ang = math.radians(spec.get("angle", 0.0))
        if spec.get("align", "edge") == "up":
            up = (0.0, 0.0, 1.0)
            upl = (geo.dot(up, f["u"]), geo.dot(up, f["v"]))
            ang += math.atan2(upl[1], upl[0]) - math.pi * 0.5
        st.update(cx=p2[0], cy=p2[1], ang=ang, radius=stamp_radius(st))
        f.setdefault("explicit", []).append(st)
    return misses


# ---------------------------------------------------------------- painting

def _rgb(c):
    return np.array([c[0] / 255.0, c[1] / 255.0, c[2] / 255.0], np.float32)


# The lightest tinted part's grey in a tint map: a shade under white, so the
# baked bevel and studs still have headroom to lighten it.
TINT_WHITE = 0.96


def _tint_greys(palette, tint_parts, white):
    """Each tinted part as a neutral grey that keeps its lightness relative to
    the other tinted parts, with the lightest at `white`. A tint multiplies these,
    so a belly lighter than the back stays lighter in every variant."""
    lum = {p: 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
           for p, c in ((p, _rgb(palette[p])) for p in tint_parts if p in palette)}
    top = max(lum.values())
    return {p: np.full(3, white * v / top, np.float32) for p, v in lum.items()}


def metal_maps(tint, metal, rough, base_rough=0.7):
    """Metalness and roughness maps for a metallic variant such as golden prey
    (user, 2026-10-31: "shiny and reflective like gold"), from a tint map's mask:
    the tinted parts are metal with `rough` roughness, everything else stays
    plastic. Returns two RGBA arrays with the value in RGB, for Roblox's
    SurfaceAppearance MetalnessMap and RoughnessMap."""
    mask = tint[..., 3:4]
    maps = []
    for value in (mask * metal, mask * rough + (1.0 - mask) * base_rough):
        out = np.ones(tint.shape, np.float32)
        out[..., :3] = value
        maps.append(out)
    return maps


def glow_mask(lay, parts):
    """An emissive mask for glowing parts, such as a jellyfish's bioluminescence:
    white over every face, tile and swatch of those parts, black elsewhere, as an
    RGBA array (rows bottom-up). It's for a SurfaceAppearance's emissive mask; the
    rendering page allows emissive masks for glow in the deep."""
    parts = set(parts)
    size, density = lay["size"], lay["density"]
    mask = np.zeros((size, size), np.float32)
    cov = np.zeros((size, size), bool)
    for f in lay["faces"]:
        if f["palette"] or f.get("tile") or "box" not in f:
            continue
        x0, y0, x1, y1 = f["box"]
        X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        inside = _inside((X - f["ox"]) / density + f["minx"], (Y - f["oy"]) / density + f["miny"], f["poly"])
        mask[y0:y1, x0:x1][inside] = 1.0 if f["part"] in parts else 0.0
        cov[y0:y1, x0:x1] |= inside
    rgb, _ = _dilate(np.repeat(mask[..., None], 3, axis=-1), cov, lay["pad"] + 3)
    for part, (sx, sy, sw, shh) in lay["swatches"].items():
        rgb[sy:sy + shh, sx:sx + sw] = 1.0 if part in parts else 0.0
    out = np.ones((size, size, 4), np.float32)
    out[..., :3] = rgb
    return out


# Surfaces for a recipe's MATERIALS, as (metalness, roughness) (toolkit.md, "MATERIALS"; user, 2026-10-31:
# "think about materials and surfaces too"). Every part a recipe doesn't list stays "plastic", the studs'
# matte plastic that every model had before. Paint and enamel are no metal: a painted hull is a dielectric.
SURFACES = {
    "plastic": (0.0, 0.7),
    "matte": (0.0, 0.85),     # chalky skin, dry shell, felt
    "feather": (0.0, 0.9),
    "fabric": (0.0, 0.95),    # rope, nets, canvas, wetsuit
    "rubber": (0.0, 0.85),    # tyres, fenders, fins, a sub's anechoic tiles
    "wood": (0.0, 0.75),
    "stone": (0.0, 0.95),     # rock, coral, barnacles
    "skin": (0.0, 0.6),
    "shell": (0.0, 0.5),      # keratin, horn, beak, claws, carapace
    "wet": (0.0, 0.35),       # wet skin: whales, rays, eels, tentacles
    "slime": (0.0, 0.18),     # jelly, mucus, ink-black yokai skin
    "paint": (0.0, 0.45),     # painted steel, enamel
    "gloss": (0.0, 0.22),     # lacquer, fibreglass, a waxed board
    "glass": (0.0, 0.05),     # windows, domes, visors, eyes behind glass
    "scales": (0.45, 0.3),    # a fish's mirror-bright scales: part metal, so they flash
    "steel": (0.9, 0.42),
    "iron": (0.75, 0.62),     # old cast iron, chain
    "rust": (0.35, 0.88),
    "aluminium": (1.0, 0.3),
    "chrome": (1.0, 0.12),
    "brass": (1.0, 0.32),
    "gold": (1.0, 0.2),
}


def surface(spec):
    """(metalness, roughness) from a SURFACES name or a (metalness, roughness) pair."""
    if isinstance(spec, str):
        if spec not in SURFACES:
            raise KeyError("unknown surface %r: use one of %s, or (metalness, roughness)" % (spec, sorted(SURFACES)))
        return SURFACES[spec]
    metal, rough = spec
    return float(metal), float(rough)


def part_mask(lay, values, default=0.0):
    """A map of one value per part (values: part -> 0..1) over its faces, shared tiles and swatch, and
    `default` everywhere else, as an RGBA array (rows bottom-up) with the value in RGB. Like glow_mask,
    which is the same thing with 1 for glowing parts and 0 for the rest."""
    size, density = lay["size"], lay["density"]
    mask = np.full((size, size), default, np.float32)
    cov = np.zeros((size, size), bool)
    for f in lay["faces"]:
        if f["palette"] or f.get("tile") or "box" not in f:
            continue
        x0, y0, x1, y1 = f["box"]
        X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        inside = _inside((X - f["ox"]) / density + f["minx"], (Y - f["oy"]) / density + f["miny"], f["poly"])
        mask[y0:y1, x0:x1][inside] = values.get(f["part"], default)
        cov[y0:y1, x0:x1] |= inside
    rgb, _ = _dilate(np.repeat(mask[..., None], 3, axis=-1), cov, lay["pad"] + 3)
    for part, (sx, sy, sw, shh) in lay["swatches"].items():
        rgb[sy:sy + shh, sx:sx + sw] = values.get(part, default)
    out = np.ones((size, size, 4), np.float32)
    out[..., :3] = rgb
    return out


def material_maps(lay, materials):
    """Metalness and roughness maps from a recipe's MATERIALS (part -> SURFACES name or (metalness,
    roughness)), for Roblox's SurfaceAppearance MetalnessMap and RoughnessMap. Unlisted parts are plastic.
    Shared stud tiles belong to one part each (uvpack), so a tiled part keeps its own surface."""
    pairs = {part: surface(spec) for part, spec in materials.items()}
    base_metal, base_rough = SURFACES["plastic"]
    metal = part_mask(lay, {p: m for p, (m, _) in pairs.items()}, base_metal)
    rough = part_mask(lay, {p: r for p, (_, r) in pairs.items()}, base_rough)
    return metal, rough


# Stamp sizes that scale with macro studs: everything measured in studs, not shares or chances.
_STAMP_LENGTHS = ("size", "gap", "arm", "width", "length")


def scale_stamps(rules, k):
    """STAMPS with every stud, inlet, mark and gap k times bigger: macro studs for a giant past XXL, too big
    to carry studs of the usual size inside its budgets (style.md, "Giants"). Shares, chances and alphas
    stay as they are."""
    out = {}
    for part, rule in rules.items():
        r = dict(rule)
        if "field" in r:
            r["field"] = {key: (v * k if key in _STAMP_LENGTHS else v) for key, v in r["field"].items()}
        if "params" in r:
            r["params"] = {kind: {key: (v * k if key in _STAMP_LENGTHS else v) for key, v in p.items()}
                           for kind, p in r["params"].items()}
            for kind in r.get("kinds", {}):
                p = r["params"].setdefault(kind, {})
                for key in _STAMP_LENGTHS:
                    if key in STAMP_DEFAULTS.get(kind, {}) and key not in rule.get("params", {}).get(kind, {}):
                        p[key] = STAMP_DEFAULTS[kind][key] * k
        elif r.get("kinds"):
            r["params"] = {kind: {key: v * k for key, v in STAMP_DEFAULTS[kind].items() if key in _STAMP_LENGTHS}
                           for kind in r["kinds"]}
        if r.get("seams"):
            chance, count, min_len = r["seams"]
            r["seams"] = (chance, count, min_len * k)
        out[part] = r
    return out


def scale_shade(k, shade=None):
    """SHADE for macro studs: the bevel band and the stamps' margin k times wider, so plates k times bigger
    keep the same look."""
    sh = dict(shade or {})
    for key in ("bevel", "margin"):
        sh[key] = sh.get(key, SHADE_DEFAULTS[key]) * k
    return sh


def paint(mb, lay, palette, rules, shade=None, seed=1):
    """Return an RGBA float array (rows bottom-up, like Blender images)."""
    out, misses, _tint = _paint(mb, lay, palette, rules, shade, seed, None)
    return out, misses


def paint_tinted(mb, lay, palette, rules, tint_parts, shade=None, seed=1, white=TINT_WHITE):
    """paint() plus a tint-ready map for colour variants (creatures.md, "Colour
    variants are tints"). In the tint map, the parts in `tint_parts` are neutral
    greys with alpha 1, so Roblox's SurfaceAppearance.Color tints them in
    AlphaMode TintMask; every other part keeps its colour with alpha 0. Returns
    (colour map, misses, tint map). The colour map is the same one paint() gives."""
    return _paint(mb, lay, palette, rules, shade, seed, (set(tint_parts), white))


def _paint(mb, lay, palette, rules, shade, seed, tint):
    sh = dict(SHADE_DEFAULTS)
    sh.update(shade or {})
    size, density = lay["size"], lay["density"]
    px = 1.0 / density
    rgb = np.zeros((size, size, 3), np.float32)
    cov = np.zeros((size, size), bool)
    misses = assign_explicit(mb, lay)
    if tint:
        tint_parts, white = tint
        grey = _tint_greys(palette, tint_parts, white)
        trgb = np.zeros((size, size, 3), np.float32)
        tmask = np.zeros((size, size), bool)

    for f in lay["faces"]:
        if f["palette"] or f.get("tile"):
            continue  # a tiled face shows a shared tile, painted as its own slot
        part = f["part"]
        if part not in palette:
            raise KeyError("part %r has no palette colour" % part)
        rng = random.Random(seed * 1000003 + f["fi"] * 7919)
        rule = rules.get(part, {})
        x0, y0, x1, y1 = f["box"]
        X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        LX = (X - f["ox"]) / density + f["minx"]
        LY = (Y - f["oy"]) / density + f["miny"]
        inside = _inside(LX, LY, f["poly"])
        if not inside.any():
            continue
        var = rule.get("variation", sh["variation"])
        bevel = max(sh["bevel"], 1.5 * px)
        stamps = place_random(f, rule, rng, sh["margin"])
        # A studded plate is one brick: seams would cut through its studs. A
        # shared tile is one brick too.
        seams = [] if f.get("tile_slot") or any(st.get("centers") for st in stamps) else _seams(f, rule, rng)
        brick = np.zeros(LX.shape, np.int32)
        for s in seams:
            brick += (LX > s).astype(np.int32)
        shades = np.array([1.0 + rng.uniform(-var, var) for _ in range(len(seams) + 1)], np.float32)
        M = shades[brick]
        dist, which = _edge_field(LX, LY, f["poly"])
        band = np.clip(1.0 - dist / bevel, 0.0, 1.0) ** 1.5
        if f.get("tile_slot"):
            # A plate shows any patch of a shared tile, so the tile's own edges
            # aren't plate edges: no bevel. The facets still read by lighting.
            band = np.zeros_like(band)
        e = _edge_light(f)[which]
        M *= 1.0 + band * np.where(e > 0, sh["bevel_light"] * e, sh["bevel_dark"] * e)
        M *= 1.0 - band * sh["contact"]
        if seams:
            # A seam is two brick edges meeting: lit on one side, shaded on the other.
            u_light = geo.dot(f["u"], KEY_LIGHT)
            for s in seams:
                d = np.abs(LX - s)
                sb = np.clip(1.0 - d / bevel, 0.0, 1.0) ** 1.5 * inside
                side = np.where(LX < s, 1.0, -1.0) * u_light
                M *= 1.0 + sb * np.where(side > 0, sh["bevel_light"] * side, sh["bevel_dark"] * side)
                M *= 1.0 - sb * sh["contact"]
        checker = rule.get("checker", 0.0)
        if checker:
            cell = rule.get("checker_cell", 0.3)
            parity = (np.floor(LX / cell) + np.floor(LY / cell)) % 2
            M *= 1.0 + checker * (parity * 2.0 - 1.0)
        light = _face_light(f)
        for st in stamps + f.get("explicit", []):
            M *= stamp_factor(LX, LY, st, light, px)
        base = _rgb(palette[part])[None, None, :]
        coloured = [st for st in stamps if st.get("color")]
        if coloured:
            mix = np.zeros(LX.shape, np.float32)
            for st in coloured:
                mix = np.maximum(mix, stamp_cover(LX, LY, st, px))
            base = base * (1.0 - mix[..., None]) + _rgb(coloured[0]["color"])[None, None, :] * mix[..., None]
        col = base * M[..., None]
        if rule.get("glint") is not None and geo.dot(f["n"], KEY_LIGHT) > rule["glint"].get("facing", -0.2):
            g = _glint_cover(LX, LY, f, rule["glint"], px)[..., None]
            col = col * (1.0 - g) + _rgb(rule["glint"].get("color", (255, 255, 255)))[None, None, :] * g
        region = rgb[y0:y1, x0:x1]
        region[inside] = np.clip(col[inside], 0.0, 1.0)
        cov[y0:y1, x0:x1] |= inside
        if tint and part in tint_parts:
            # The same shading over the part's grey, so studs and bevels survive the tint.
            tcol = grey[part][None, None, :] * M[..., None]
            tinted = inside
            kept = [st for st in coloured if st.get("untinted")]
            if kept:
                # A coloured field marked "untinted" (the sea turtle's mottling) keeps its
                # colour in every variant: its studs leave the tint mask.
                kmix = np.zeros(LX.shape, np.float32)
                for st in kept:
                    kmix = np.maximum(kmix, stamp_cover(LX, LY, st, px))
                tinted = inside & (kmix <= 0.5)
            tregion = trgb[y0:y1, x0:x1]
            tregion[tinted] = np.clip(tcol[tinted], 0.0, 1.0)
            tmask[y0:y1, x0:x1] |= tinted

    if tint:
        tmap = np.concatenate([np.where(tmask[..., None], trgb, rgb), tmask[..., None].astype(np.float32)], -1)
        tcov = cov.copy()
    rgb, cov = _dilate(rgb, cov, lay["pad"] + 3)
    if not cov.all():
        filler = _rgb(palette.get("body", (128, 128, 128)))
        rgb[~cov] = filler
    for part, (sx, sy, sw, shh) in lay["swatches"].items():
        rgb[sy:sy + shh, sx:sx + sw] = _rgb(palette[part])
    out = np.ones((size, size, 4), np.float32)
    out[..., :3] = rgb
    if not tint:
        return out, misses, None

    tmap, tcov = _dilate(tmap, tcov, lay["pad"] + 3)
    tmap[..., 3] = np.round(tmap[..., 3])  # a pixel is tinted or not; no half-tinted padding
    tmap[~tcov] = np.append(_rgb(palette.get("body", (128, 128, 128))), 0.0)
    for part, (sx, sy, sw, shh) in lay["swatches"].items():
        tinted = part in tint_parts
        colour = grey[part] if tinted else _rgb(palette[part])
        tmap[sy:sy + shh, sx:sx + sw] = np.append(colour, 1.0 if tinted else 0.0)
    return out, misses, tmap


def _dilate(rgb, cov, iterations):
    for _ in range(iterations):
        acc = np.zeros_like(rgb)
        cnt = np.zeros(cov.shape, np.float32)
        c = cov.astype(np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            cs = np.roll(np.roll(c, dy, 0), dx, 1)
            acc += np.roll(np.roll(rgb, dy, 0), dx, 1) * cs[..., None]
            cnt += cs
        grow = (~cov) & (cnt > 0)
        rgb[grow] = acc[grow] / cnt[grow][:, None]
        cov = cov | grow
    return rgb, cov
