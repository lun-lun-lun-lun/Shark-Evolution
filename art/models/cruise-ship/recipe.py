"""Cruise ship, "The Party Boat": a fat, cheerful floating wedding cake, and a feast for the Mega sharks.

PERSONALITY = "The Party Host (sunny)": jolly and completely over the top. It grins from its bridge with two big
round windows above a curved band of bridge windows, wears bunting and coloured party lights, and has a giant
rainbow waterslide corkscrewing off its top deck. Everyone on board is waving, cheering or sunbathing.

Design (original, 2026-10-31; no real ship, cruise line, funnel livery, flag or lettering):
- **Signature:** a giant twisting rainbow waterslide: a tube in six bands of colour corkscrewing two and a
  quarter times round a tower at the back of the top deck, then running out over the stern terraces into a
  splash pool two decks down.
- **Shape:** a wedding cake of five white tiers on a fat blue hull, each tier narrower and set further back
  than the one below, rounded at both ends, so the ship steps up like a cake from the bow and down again in
  terraces at the stern. Toy-fat: about a fifth as wide as it's long, near twice a real cruise ship's beam.
- **Face:** the bridge on the top tier's rounded front: two big round windows for eyes over a band of
  windows curving up at both ends in a grin, with bridge wings out to the sides like ears.
- **Decks:** rows of blue-glass balconies down every tier with cabin windows above (decals, no map space),
  teak deck rims, a glossy cyan pool with a white rim and sun loungers on the top deck, coloured party lights
  round the top tiers, bunting from the radar mast to the bow.
- **Funnel:** a big raked blue funnel with a sooty top and an original logo on both sides: a smiling sun.
- **Hull:** blue, a white waterline band, a navy bottom, a row of portholes; orange lifeboats along both sides.
- **Tourists:** stand-ins lying on the loungers, waving at the rails, cheering by the slide, one going down it,
  one in the splash pool, in holiday colours.
- **Surfaces:** gloss paint on the hull and tiers, teak decks, glass balconies, glossy slide plastic and pool
  water, fibreglass lifeboats, glowing party lights.

Role (brief, 2026-10-31): prey from MG (passengers fall off when it's hit). Class `boss` (10,000 triangles,
1,024² map) with macro studs, K = 3.1, on shared stud tiles 7.5 studs across.

Size: 340 studs long, 72 across the lifeboats, 127 from the keel to the slide tower's roof (116 above the
waterline). Each tier is 8 studs tall (the bridge 10), so a 5.2-stud R6 avatar stands on every deck with room
to spare: that sets the scale.

Rig: Root (origin at the waterline amidships, no weights), Hull, Radar (spins about Z).

Axes: the bow faces -Y, +Z is up, port (the left) is +X. 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import d_air_ships as kit  # noqa: E402

from studkit import geo, paint, standin  # noqa: E402

NAME = "cruise-ship"
OBJECT_NAME = "CruiseShip"
CLASS = "boss"
TEXTURE_SIZE = 1024
SEED = 109
PERSONALITY = "The Party Host (sunny)"

K = 3.1                   # macro studs (brief)
TILE = (3.4 * K / 1.4) * 3  # retopo (2026-10-31): one shared tile 3 times as wide, not 3 variants, so plates are cut 3 times less often; studs keep their size
STUD_TILES = dict(size=TILE, parts=["blue", "white", "navy", "wood"], variants=1, seed=SEED, ngons=True)

SLIDE = ["slide_red", "slide_orange", "slide_yellow", "slide_green", "slide_blue", "slide_purple"]
PALETTE = {
    "blue": (40, 108, 196),       # the hull and funnel
    "white": (246, 246, 242),
    "navy": (30, 46, 84),         # below the waterline
    "wood": (216, 176, 122),      # pale teak: the sun deck and the foredeck
    "flat": (236, 236, 232),
    "balcony": (90, 170, 222),    # blue balcony glass
    "cabin": (34, 56, 92),        # cabin windows and doors
    "bridge_glass": (40, 72, 112),
    "porthole": (24, 34, 58),
    "pool": (70, 214, 236),
    "pool_rim": (250, 250, 250),
    "lounger": (255, 136, 72),
    "lounger_frame": (240, 240, 236),
    "lifeboat": (255, 120, 30),
    "lifeboat_top": (244, 244, 240),
    "soot": (36, 36, 40),
    "sun": (255, 204, 48),
    "sun_face": (120, 60, 20),
    "mast": (220, 224, 228),
    "radar": (70, 76, 86),
    "rope": (240, 240, 236),
    "slide_red": (236, 58, 58),
    "slide_orange": (255, 146, 40),
    "slide_yellow": (255, 220, 60),
    "slide_green": (80, 200, 90),
    "slide_blue": (60, 140, 236),
    "slide_purple": (160, 90, 220),
    "light_yellow": (255, 230, 120),
    "light_pink": (255, 120, 190),
    "light_cyan": (110, 240, 255),
}
PALETTE_PARTS = [p for p in PALETTE if p not in ("blue", "white", "navy", "wood")]
GLOW_PARTS = ["light_yellow", "light_pink", "light_cyan"]
GLOW_STRENGTH = 1.3

MATERIALS = {
    "blue": "gloss", "white": "paint", "navy": (0.0, 0.6), "wood": "wood", "flat": "paint", "balcony": "glass",
    "cabin": "glass", "bridge_glass": "glass", "porthole": "glass", "pool": (0.0, 0.04), "pool_rim": "gloss",
    "lounger": "fabric", "lounger_frame": "plastic", "lifeboat": "gloss", "lifeboat_top": "gloss", "soot": "matte",
    "sun": "gloss", "sun_face": "gloss", "mast": "paint", "radar": "steel", "rope": "fabric",
    "light_yellow": "glass", "light_pink": "glass", "light_cyan": "glass",
}
MATERIALS.update({p: "gloss" for p in SLIDE})

_FIELD = dict(size=0.12, gap=0.05, fill=(0.4, 1.0), drop=0.15)
_SINGLES = dict(chance=1.0, max=2, kinds={"x": 2, "studs": 3, "inlet": 2})
STAMPS = paint.scale_stamps({
    "blue": dict(field=dict(_FIELD, chance=0.8), alpha=(0.5, 0.8), **_SINGLES),
    "white": dict(field=dict(_FIELD, chance=0.8), alpha=(0.3, 0.55), **_SINGLES),
    "navy": dict(field=dict(_FIELD, chance=0.8), alpha=(0.7, 0.95), **_SINGLES),
    "wood": dict(field=dict(_FIELD, chance=0.8), alpha=(0.45, 0.75), **_SINGLES),
}, K)
STAMPS["bridge_glass"] = dict(glint=dict(angle=60, width=0.16, alpha=0.6))
SHADE = paint.scale_shade(K)

HULL = {"Hull": 1.0}
DECK = 26.0            # the hull's top (the main deck)
LIFT = 0.3

# ---------------------------------------------------------------- hull

HULL_ST = [
    dict(y=-170.0, wt=4.0, ww=0.8, zb=-2.0),
    dict(y=-162.0, wt=15.0, ww=6.0, zb=-8.0),
    dict(y=-148.0, wt=25.0, ww=15.0, zb=-10.5),
    dict(y=-120.0, wt=32.0, ww=26.0, zb=-11.0),
    dict(y=-80.0, wt=34.0, ww=32.0, zb=-11.0),
    dict(y=120.0, wt=34.0, ww=32.0, zb=-11.0),
    dict(y=150.0, wt=33.0, ww=29.0, zb=-10.0),
    dict(y=164.0, wt=30.0, ww=23.0, zb=-7.0),
    dict(y=170.0, wt=26.0, ww=17.0, zb=-4.0),
]


def _hull_half(st):
    wt, ww, zb = st["wt"], st["ww"], st["zb"]

    def low(z):
        return -1.5 + (z + 1.5) * (-1.5 - zb) / 9.5

    return [(0.5 * wt, DECK), (wt, DECK), (ww + 0.5 * (wt - ww), 13.0), (ww, 2.5), (ww, -1.5), (0.82 * ww, low(-8.0)),
            (0.3 * ww, zb)]


def _rake(p, st):
    k = min(1.0, max(0.0, (-140.0 - st["y"]) / 30.0))
    return (p[0], p[1] + (DECK - p[2]) * 0.34 * k, p[2])


def _hull_part(z):
    return "blue" if z > 2.4 else "white" if z > -1.6 else "navy"


def _hull(mb):
    def part(kind, seg, st, pts):
        c = geo.centroid(pts)
        if c[2] > DECK - 0.1:
            if all(_hw(TIERS[0], p[1]) > abs(p[0]) + 0.3 for p in pts):
                return None  # under the first tier: never seen
            return "wood"
        return _hull_part(c[2])

    start = len(mb.faces)
    _, rings = kit.tiled_loft(mb, HULL_ST, _hull_half, TILE, HULL, part, caps=(True, False), name="hull", warp=_rake)
    hull = list(range(start, len(mb.faces)))
    n = len(rings[-1]) // 2
    right = rings[-1][:n]
    for j in range(n - 1):  # the stern, cut to tile-sized plates, painted by height
        a, b = right[j], right[j + 1]
        if abs(a[2] - b[2]) < 1e-6:
            continue
        m = kit.pieces(2.0 * max(abs(a[0]), abs(b[0])), TILE)
        for i in range(m):
            t0, t1 = -1.0 + 2.0 * i / m, -1.0 + 2.0 * (i + 1) / m
            q = [(a[0] * t0, a[1], a[2]), (a[0] * t1, a[1], a[2]), (b[0] * t1, b[1], b[2]), (b[0] * t0, b[1], b[2])]
            kit.face(mb, q, HULL, _hull_part(0.5 * (a[2] + b[2])), (0, 1, 0), name="stern")
    ports = [("porthole", kit.rounded((y, 16.5), 1.5, 1.5, cut=0.45)) for y in range(-124, 146, 18)]
    kit.decal(mb, hull, ports, LIFT, HULL, axis=0, facing=0.8)
    return hull


# ---------------------------------------------------------------- the cake: five white tiers

TIERS = [  # z of the bottom, height, front y, back y, half-width, front and back rounding
    dict(z=26.0, h=7.2, y0=-128.0, y1=150.0, hw=31.5, rf=16.0, rb=12.0),
    dict(z=33.2, h=7.2, y0=-118.0, y1=143.0, hw=30.5, rf=16.0, rb=12.0),
    dict(z=40.4, h=7.2, y0=-106.0, y1=134.0, hw=29.5, rf=16.0, rb=12.0),
    dict(z=47.6, h=7.2, y0=-92.0, y1=124.0, hw=27.5, rf=16.0, rb=12.0),
    dict(z=54.8, h=9.6, y0=-76.0, y1=110.0, hw=24.5, rf=15.0, rb=11.0),
]
TOP = TIERS[-1]["z"] + TIERS[-1]["h"]   # the top (sun) deck


def _plan(t):
    """The tier's outline from above: (y, half-width) stations, rounded at both ends."""
    out = []
    for phi in (12.0, 34.0, 56.0, 76.0, 90.0):
        a = math.radians(phi)
        out.append((t["y0"] + t["rf"] * (1.0 - math.cos(a)), t["hw"] * math.sin(a)))
    for phi in (90.0, 76.0, 56.0, 34.0, 12.0):
        a = math.radians(phi)
        out.append((t["y1"] - t["rb"] * (1.0 - math.cos(a)), t["hw"] * math.sin(a)))
    return out


def _hw(t, y):
    pl = _plan(t)
    if y < pl[0][0] or y > pl[-1][0]:
        return 0.0
    for (ya, wa), (yb, wb) in zip(pl, pl[1:]):
        if ya <= y <= yb:
            return wa + (wb - wa) * (y - ya) / max(yb - ya, 1e-9)
    return 0.0


def _tiers(mb):
    walls = []
    for k, t in enumerate(TIERS):
        above = TIERS[k + 1] if k + 1 < len(TIERS) else None
        sts = [dict(y=y, x0=-w, x1=w, z=t["z"] + t["h"], t=t["h"] + 0.3) for y, w in _plan(t)]

        def part(kind, a, i, pts, above=above):
            if kind == "bottom":
                return None
            if kind == "end":
                return "flat"
            if kind == "top":
                if above and all(_hw(above, p[1]) > abs(p[0]) + 0.3 for p in pts):
                    return None  # under the next tier
                return "white" if above else "wood"  # white icing on every step, teak on the sun deck
            return "white"

        start = len(mb.faces)
        refined = kit.slab_loft(mb, sts, TILE, HULL, part, name="tier%d" % k)
        faces = list(range(start, len(mb.faces)))
        walls.append((t, refined, faces))
    return walls


def _balconies(mb, walls):
    """A row of blue-glass balconies down each tier's straight sides (not the first: the lifeboats hang there)."""
    for k, (t, sts, faces) in enumerate(walls):
        if k == 0 or k == len(TIERS) - 1:
            continue  # the lifeboat deck, and the bridge tier with its own windows
        ys = [s["y"] for s in sts if t["y0"] + t["rf"] - 0.5 <= s["y"] <= t["y1"] - t["rb"] + 0.5]
        shapes = []
        for y0, y1 in zip(ys, ys[1:]):
            zb = t["z"]
            shapes.append(("balcony", [(y0 + 0.45, zb + 0.5), (y1 - 0.45, zb + 0.5), (y1 - 0.45, zb + 3.4),
                                       (y0 + 0.45, zb + 3.4)]))
        kit.decal(mb, faces, shapes, LIFT, HULL, axis=0, facing=0.85)


def _bridge(mb, walls):
    """The face: two round windows for eyes over a grin of bridge windows, and bridge wings like ears."""
    t, sts, faces = walls[-1]
    zb = t["z"]
    eyes = [("bridge_glass", kit.rounded((s * 8.5, zb + 6.6), 3.6, 2.6, cut=0.5)) for s in (1, -1)]
    xs = [-17.0, -12.0, -6.0, 0.0, 6.0, 12.0, 17.0]

    def mid(x):
        return zb + 2.5 + 1.9 * (x / 17.0) ** 2

    grin = [("bridge_glass", [(x0, mid(x0) - 1.1), (x1, mid(x1) - 1.1), (x1, mid(x1) + 1.1), (x0, mid(x0) + 1.1)])
            for x0, x1 in zip(xs, xs[1:])]
    kit.decal(mb, faces, eyes + grin, LIFT, HULL, axis=1, facing=0.35)
    for s in (1, -1):
        kit.tbox(mb, (s * 28.0, t["y0"] + 17.0, zb + 6.0), (4.2, 3.6, 3.0), HULL, "white", tile=TILE, name="wing")
        geo.box(mb, (s * 32.3, t["y0"] + 17.0, zb + 6.8), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.2, 2.6, 1.2), HULL,
                "bridge_glass", name="wing_glass")
    # Cabin windows down the bridge tier's sides.
    ys = [s["y"] for s in sts if t["y0"] + t["rf"] + 6.0 <= s["y"] <= t["y1"] - t["rb"]]
    shapes = [("cabin", [(y0 + 1.0, zb + 3.0), (y1 - 1.0, zb + 3.0), (y1 - 1.0, zb + 7.0), (y0 + 1.0, zb + 7.0)])
              for y0, y1 in zip(ys, ys[1:])]
    kit.decal(mb, faces, shapes, LIFT, HULL, axis=0, facing=0.85)


# ---------------------------------------------------------------- top deck

POOL = (0.0, -18.0, 9.0, 17.0)     # x, y centre, half width, half length
TOWER = (0.0, 94.0)
FUNNEL = (0.0, 40.0)


def _top_faces(mb, walls):
    return [fi for fi in walls[-1][2] if mb.parts[fi] == "wood"]


def _pool(mb, top):
    x, y, hx, hy = POOL
    rim = [(x - hx - 1.6, y - hy - 1.6), (x + hx + 1.6, y - hy - 1.6), (x + hx + 1.6, y + hy + 1.6),
           (x - hx - 1.6, y + hy + 1.6)]
    water = kit.rounded((x, y), hx, hy, cut=0.3)
    kit.decal(mb, top, [("pool_rim", rim)], LIFT, HULL, axis=2, facing=0.5)
    kit.decal(mb, top, [("pool", water)], LIFT * 2.0, HULL, axis=2, facing=0.5)
    # Sun loungers either side, backs up.
    for s in (1, -1):
        for k in range(4):
            ly = y - 13.0 + 8.6 * k
            c = (s * (hx + 6.5), ly, TOP + 0.9)
            geo.box(mb, c, ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (1.5, 2.6, 0.45), HULL, "lounger", name="lounger")
            back = (s * (hx + 6.5), ly - 3.2, TOP + 1.9)
            geo.box(mb, back, ((1, 0, 0), (0, 0.6, 0.8), (0, -0.8, 0.6)), (1.5, 1.3, 0.3), HULL, "lounger",
                    name="lounger")


def _funnel(mb):
    x, y = FUNNEL
    lean = math.radians(14.0)
    axis = (0.0, math.sin(lean), math.cos(lean))
    prof = [(0.0, 9.5), (8.0, 9.8), (16.0, 9.6), (22.0, 9.0), (25.0, 8.6)]
    start = len(mb.faces)

    def part(i, j, pts):
        if j == -1:
            return "soot"
        return "soot" if i >= len(prof) - 2 else "white" if i == len(prof) - 3 else "blue"

    kit.lathe(mb, (x, y, TOP - 1.0), axis, prof, 10, HULL, part, squash=0.62, up=(1, 0, 0), caps=(False, True),
              name="funnel")
    funnel = list(range(start, len(mb.faces)))
    # The smiling sun, on both sides.
    sc = (y + 3.2, TOP + 11.5)
    sun = [("sun", kit.rounded(sc, 4.6, 4.6, cut=0.42))]
    rays = []
    for k in range(10):
        a = math.radians(36.0 * k + 18.0)
        d = (math.cos(a), math.sin(a))
        p = (-d[1], d[0])
        rays.append(("sun", [(sc[0] + d[0] * 5.0 + p[0] * 1.3, sc[1] + d[1] * 5.0 + p[1] * 1.3),
                             (sc[0] + d[0] * 8.0, sc[1] + d[1] * 8.0),
                             (sc[0] + d[0] * 5.0 - p[0] * 1.3, sc[1] + d[1] * 5.0 - p[1] * 1.3)]))
    face = [("sun_face", kit.rounded((sc[0] - 1.7, sc[1] + 1.3), 0.6, 0.75, cut=0.4)),
            ("sun_face", kit.rounded((sc[0] + 1.7, sc[1] + 1.3), 0.6, 0.75, cut=0.4))]
    for (u0, u1) in ((-2.6, -1.3), (-1.3, 0.0), (0.0, 1.3), (1.3, 2.6)):
        def zz(u):
            return sc[1] - 1.0 - 1.4 * (1.0 - (u / 2.6) ** 2)
        face.append(("sun_face", [(sc[0] + u0, zz(u0) + 0.35), (sc[0] + u1, zz(u1) + 0.35), (sc[0] + u1, zz(u1) - 0.35),
                                  (sc[0] + u0, zz(u0) - 0.35)]))
    kit.decal(mb, funnel, rays, LIFT, HULL, axis=0, facing=0.5)
    kit.decal(mb, funnel, sun, LIFT * 2.0, HULL, axis=0, facing=0.5)
    kit.decal(mb, funnel, face, LIFT * 3.0, HULL, axis=0, facing=0.5)


def _slide(mb):
    """The rainbow waterslide: a tower, a tube corkscrewing round it, a run-out over the stern terraces."""
    tx, ty = TOWER
    kit.tbox(mb, (tx, ty, TOP + 22.0), (5.0, 5.0, 22.0), HULL, "white", tile=TILE, skip=("-z",), name="tower")
    geo.box(mb, (tx, ty, TOP + 45.0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (7.2, 7.2, 0.9), HULL, "slide_yellow",
            name="tower_top")
    geo.box(mb, (tx, ty, TOP + 51.0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (6.6, 6.6, 0.7), HULL, "slide_red",
            name="tower_roof")
    for sx in (-1, 1):
        for sy in (-1, 1):
            geo.box(mb, (tx + sx * 6.0, ty + sy * 6.0, TOP + 48.2), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.4, 0.4, 2.6),
                    HULL, "mast", name="tower_post")
    path = []
    turns, r, z0, z1 = 2.25, 14.0, TOP + 43.5, TOP + 7.0
    n = 44
    for k in range(n + 1):
        t = k / n
        a = math.radians(-90.0) + 2.0 * math.pi * turns * t
        path.append((tx + r * math.cos(a), ty + r * math.sin(a), z0 + (z1 - z0) * t))
    end = path[-1]
    low = TIERS[1]["z"] + TIERS[1]["h"]  # the splash pool's deck, two terraces down
    run = [end, (end[0] - 3.0, end[1] + 10.0, end[2] - 4.0), (0.0, 126.0, 57.0), (0.0, 134.5, 51.0),
           (0.0, 141.0, low + 3.1)]
    for a, b in zip(run, run[1:]):  # the run-out in short lengths, so its colour bands keep coming
        k = max(1, int(geo.length(geo.sub(b, a)) / 3.2))
        path += [geo.lerp(a, b, s / k) for s in range(1, k + 1)]
    kit.sweep(mb, path, 2.8, 6, HULL, lambda i, j, pts: SLIDE[(i // 3) % 6], caps=(True, True), name="slide")
    # Struts down to the deck from the helix's outer side.
    for k in (6, 17, 28, 39):
        p = path[k]
        geo.limb(mb, [(p[0], p[1], p[2] - 2.0), (p[0], p[1], TOP)], (0.5, 0.5), HULL, "mast", name="strut")
    return path


def _splash(mb, walls):
    t, sts, faces = walls[1]
    top = [fi for fi in faces if mb.parts[fi] == "white" and geo.newell([mb.verts[i] for i in mb.faces[fi]])[2] > 0.9]
    kit.decal(mb, top, [("pool_rim", kit.rounded((0.0, 137.0), 9.0, 4.4, cut=0.4))], LIFT, HULL, axis=2, facing=0.5)
    kit.decal(mb, top, [("pool", kit.rounded((0.0, 137.0), 7.4, 3.2, cut=0.4))], LIFT * 2.0, HULL, axis=2, facing=0.5)


def _mast(mb):
    x, y = 0.0, -60.0
    kit.lathe(mb, (x, y, TOP - 0.5), (0, 0, 1), [(0.0, 1.4), (16.0, 0.8)], 4, HULL, "mast", name="mast")
    geo.box(mb, (x, y, TOP + 10.0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (6.0, 0.5, 0.5), HULL, "mast", name="yard")
    w = {"Radar": 1.0}
    geo.box(mb, (x, y, TOP + 16.5), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (5.0, 0.6, 0.8), w, "radar", name="radar")
    geo.box(mb, (x, y, TOP + 18.0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.7, 0.7, 0.7), HULL, "light_yellow",
            name="masthead")


def _bunting(mb):
    """Party bunting: two strings from the bridge wings' tips down to the bow, a V that frames the grin, with
    a pennant in every slide colour."""
    t = TIERS[-1]
    bow = (0.0, -166.0, DECK + 6.0)
    for s in (1, -1):
        a = (s * 32.0, t["y0"] + 17.0, t["z"] + 8.8)
        sag = 5.0
        pts = []
        for k in range(7):
            f = k / 6.0
            p = geo.lerp(a, bow, f)
            pts.append((p[0], p[1], p[2] - sag * 4.0 * f * (1.0 - f)))
        kit.sweep(mb, pts, 0.22, 3, HULL, "rope", caps=(False, False), name="rope")
        for k in range(1, 11):
            f = k / 11.0
            seg = min(int(f * 6), 5)
            g = f * 6 - seg
            p = geo.lerp(pts[seg], pts[seg + 1], g)
            d = geo.norm(geo.sub(pts[seg + 1], pts[seg]))
            d = geo.norm((d[0], d[1], 0.0))
            tri = [geo.add(p, geo.mul(d, -1.3)), geo.add(p, geo.mul(d, 1.3)), geo.add(p, (0.0, 0.0, -3.0))]
            n = geo.norm(geo.cross(d, (0.0, 0.0, 1.0)))
            part = SLIDE[(k + (0 if s > 0 else 3)) % 6]
            kit.face(mb, tri, HULL, part, n, name="pennant")
            kit.face(mb, tri, HULL, part, geo.mul(n, -1.0), name="pennant")


def _lights(mb, walls):
    """Coloured party lights round the rims of the top two tiers."""
    cols = ["light_yellow", "light_pink", "light_cyan"]
    for k in (3, 4):
        t, sts, faces = walls[k]
        top = [fi for fi in faces if mb.parts[fi] in ("wood", "white") and geo.newell(
            [mb.verts[i] for i in mb.faces[fi]])[2] > 0.9]
        dots = []
        n = 0
        rim = _plan(t)[1:4] + [(float(y), t["hw"]) for y in range(int(t["y0"] + t["rf"] + 6), int(t["y1"] - t["rb"]), 14)]
        for (y, w) in rim + _plan(t)[6:9]:
            for s in (1, -1):
                x = s * (w - 1.6)
                dots.append((cols[n % 3], [(x - 0.75, y - 0.75), (x + 0.75, y - 0.75), (x + 0.75, y + 0.75),
                                           (x - 0.75, y + 0.75)]))
                n += 1
        kit.decal(mb, top, dots, LIFT * 2.0, HULL, axis=2, facing=0.5)


def _lifeboats(mb):
    for s in (1, -1):
        for y in range(-100, 120, 40):
            c = (s * (TIERS[0]["hw"] + 2.4), float(y), TIERS[0]["z"] + 3.6)

            def part(i, j, pts, c=c):
                return "lifeboat_top" if geo.centroid(pts)[2] > c[2] + 0.4 else "lifeboat"

            kit.lathe(mb, (c[0], c[1] - 6.5, c[2]), (0, 1, 0), [(0.0, 0.6), (2.6, 2.1), (10.4, 2.1), (13.0, 0.6)], 5,
                      HULL, part, squash=1.0, name="lifeboat")


def build(mb):
    _hull(mb)
    walls = _tiers(mb)
    _balconies(mb, walls)
    _bridge(mb, walls)
    top = _top_faces(mb, walls)
    _pool(mb, top)
    _funnel(mb)
    _slide(mb)
    _splash(mb, walls)
    _mast(mb)
    _bunting(mb)
    _lights(mb, walls)
    _lifeboats(mb)


# ---------------------------------------------------------------- stand-ins (never exported)

PREVIEW_PALETTE = {"shirt_pink": (255, 120, 170), "shirt_yellow": (255, 214, 70), "shirt_teal": (60, 210, 200),
                   "shirt_orange": (255, 150, 60), "shirt_lime": (150, 220, 70), "shorts": (50, 70, 130),
                   "shorts_white": (236, 236, 236)}


def preview(mb):
    x, y, hx, hy = POOL
    shirts = ["shirt_pink", "shirt_yellow", "shirt_teal", "shirt_orange", "shirt_lime"]
    k = 0
    for s in (1, -1):  # sunbathers on four of the loungers
        for j in (0, 2):
            ly = y - 13.0 + 8.6 * j
            standin.figure(mb, (s * (hx + 6.5), ly - 0.6, TOP + 1.4), pose="lie", yaw=180.0, bone="Hull",
                           torso_part=shirts[k % 5], legs_part="shorts")
            k += 1
    for xx in (-12.0, -4.0, 6.0):  # waving at the front rail of the top deck
        standin.figure(mb, (xx, -66.0, TOP + LIFT), pose="wave", yaw=0.0, bone="Hull", torso_part=shirts[k % 5],
                       legs_part="shorts_white")
        k += 1
    for xx, yy in ((-14.0, 80.0), (14.0, 84.0)):  # cheering by the slide
        standin.figure(mb, (xx, yy, TOP + LIFT), pose="cheer", yaw=180.0 if xx < 0 else 200.0, bone="Hull",
                       torso_part=shirts[k % 5], legs_part="shorts")
        k += 1
    for s, yy in ((1, -20.0), (-1, 40.0)):  # waving from the rims of lower tiers
        t = TIERS[2]
        standin.figure(mb, (s * (t["hw"] - 2.0), yy, t["z"] + t["h"] + LIFT), pose="wave", yaw=s * 90.0, bone="Hull",
                       torso_part=shirts[k % 5], legs_part="shorts")
        k += 1
    low = TIERS[1]["z"] + TIERS[1]["h"]
    standin.figure(mb, (0.0, 137.5, low + 1.0), pose="tread", bone="Hull", torso_part="shirt_pink", legs_part="shorts")


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -20.0, 0)),
    dict(name="Hull", head=(0, 0, 0.0), tail=(0, -60.0, 0.0), parent="Root"),
    dict(name="Radar", head=(0.0, -60.0, TOP + 16.5), tail=(0.0, -60.0, TOP + 20.0), parent="Hull"),
]


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


def radar(deg):
    return {"Radar": (0, 0, deg)}


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=480.0, height=170.0, target=(0, 0.0, 40.0), lens=35, size=(800, 560), sun=3.4, ambient=0.95)
POSE_CAMERA = dict(distance=420.0, height=150.0, target=(0, 0.0, 40.0))
POSE_TESTS = [
    ("CRUISING", pose({"Root": (0, 0, -34)}, radar(30))),
    ("BOW ON", pose({"Root": (0, 0, 0)}, radar(0))),
    ("SIDE (PORT)", pose({"Root": (0, 0, -90)}, radar(0))),
    ("STERN TERRACES", pose({"Root": (0, 0, 150)}, radar(0))),
    ("LISTING: HIT!", pose({"Root": (0, 14, -30)}, radar(0))),
    ("FROM BELOW", pose({"Root": (-55, 0, -25)}, radar(0))),
    ("TOP", pose({"Root": (90, 0, 0)}, radar(0))),
    ("STARBOARD", pose({"Root": (0, 0, 60)}, radar(45))),
]
DETAILS = [
    dict(label="THE FACE", pose={"Root": (0, 0, -12)}, focus=(0.0, -70.0, 63.0), camera=dict(distance=95.0, height=8.0)),
    dict(label="RAINBOW WATERSLIDE", pose={"Root": (0, 0, -125)}, focus=(0.0, 100.0, 85.0),
         camera=dict(distance=150.0, height=30.0)),
    dict(label="POOL, LOUNGERS, SUNBATHERS", pose={"Root": (0, 0, -30)}, focus=(0.0, -18.0, TOP),
         camera=dict(distance=70.0, height=40.0)),
    dict(label="FUNNEL AND SMILING SUN", pose={"Root": (0, 0, -90)}, focus=(0.0, 44.0, 80.0),
         camera=dict(distance=70.0, height=6.0)),
    dict(label="BALCONIES AND LIFEBOATS", pose={"Root": (0, 0, -70)}, focus=(30.0, -40.0, 36.0),
         camera=dict(distance=80.0, height=8.0)),
    dict(label="WAVING FROM THE RAIL", pose={"Root": (0, 0, -20)}, focus=(0.0, -66.0, TOP + 3.0),
         camera=dict(distance=40.0, height=10.0)),
    dict(label="BUNTING AND BOW", pose={"Root": (0, 0, -40)}, focus=(0.0, -130.0, 40.0),
         camera=dict(distance=120.0, height=20.0)),
    dict(label="MACRO STUDS: HULL AND TIERS", pose={"Root": (0, 0, -60)}, focus=(33.0, 20.0, 22.0),
         camera=dict(distance=34.0, height=8.0)),
    dict(label="SPLASH POOL OVER THE STERN", pose={"Root": (0, 0, 160)}, focus=(0.0, 136.0, 48.0),
         camera=dict(distance=70.0, height=24.0)),
]
HERO = dict(pose=pose({"Root": (0, 0, -40)}, radar(25)), focus=(0.0, -22.0, 44.0), camera=dict(distance=360.0, height=150.0),
            phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'ship', 'frames': 18, 'decks': (-0.4, -0.1, 0.2, 0.5, 0.75)}
