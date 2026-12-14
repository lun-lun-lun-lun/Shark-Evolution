"""Aircraft carrier, "The Fortress": a stern, imposing floating airfield, the boss the Mega sharks fight.

PERSONALITY = "The Iron Warden (tough)": a grim, unshakable fortress that glares down from its island. Its
bridge windows are slanted down to the middle under a heavy steel visor, a scowl that reads from across the
water, and its bulbous bow juts below the waterline like a set jaw. It never smiles.

Design (original, 2026-10-31; no real ship, class, navy, flag, hull number or lettering):
- **Signature:** the island to starboard, towering over the deck: a steel block whose bridge windows scowl
  under a V-shaped visor (glass with painted glints), topped by a mast with a spinning radar and a radome.
- **Deck:** a long flight deck of dark non-skid with an angled landing strip to port, its edge lines and a
  dashed centre line in white, glowing centre and edge lights, four arresting wires across it, two catapult
  tracks at the bow and two in the waist, each with a jet blast deflector that rises to launch (bones), and
  four deck-edge elevators with yellow hazard frames that lower to the hangar (bones). No numbers: deck
  markings are lines and shapes only (decals laid on the deck's plates, no map space).
- **Hull:** haze grey with a flared, raked bow over a bulbous forefoot, a black boot-top band at the waterline
  and a red belly below it, small defence domes on sponsons at the corners.
- **Crew:** nine deck-crew stand-ins in coloured jerseys by job (green at the catapults, yellow directors,
  blue handlers, red ordnance, purple fuel, brown plane captain, white safety): torso colours only.
- **Surfaces:** painted steel (haze grey), rough dark non-skid on the deck, glass on the bridge, white
  fibreglass radome, black boot top, red antifouling paint, glowing deck lights.

Role (brief, 2026-10-31): boss at MG (it launches jets: the separate `fighter-jet` model), prey from G.
Class `boss` (10,000 triangles, 1,024² map), macro studs K = 3.8 on shared stud tiles 9.2 studs across.

Size: 420 studs long (the flight deck), 133 across the elevators and the angled deck, the radar's top 131 above
the waterline, the keel 15 below it. The deck crew are R6 avatars at full size (5.2 studs): toy-scaled, the ship is
about half a real carrier's size next to them.

Rig: Root (origin at the waterline amidships, no weights), Hull, Radar (spins about Z), Elev1-4 (each
elevator lowers), JBDBow and JBDWaist (the blast deflectors rise about X).

Axes: the bow faces -Y, +Z is up, port (the left) is +X, starboard -X. 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import d_air_ships as kit  # noqa: E402

from studkit import geo, paint, standin  # noqa: E402

NAME = "aircraft-carrier"
OBJECT_NAME = "AircraftCarrier"
CLASS = "boss"
TEXTURE_SIZE = 1024
SEED = 97
PERSONALITY = "The Iron Warden (tough)"

K = 3.8                   # macro studs (brief)
TILE = (3.4 * K / 1.4) * 3  # retopo (2026-10-31): one shared tile 3 times as wide, not 4 variants, so plates are cut 3 times less often; studs keep their size
STUD_TILES = dict(size=TILE, parts=["hull", "deck", "red", "island"], variants=1, seed=SEED, ngons=True)

PALETTE = {
    "hull": (150, 158, 166),      # haze grey
    "island": (160, 168, 176),
    "deck": (70, 74, 80),         # dark non-skid
    "red": (170, 54, 48),         # antifouling red
    "boot": (36, 36, 40),
    "flat": (138, 146, 154),      # end strips too thin for studs
    "line_white": (236, 238, 236),
    "line_yellow": (240, 196, 40),
    "track": (34, 34, 38),
    "wire": (28, 28, 30),
    "window": (40, 70, 104),
    "visor": (52, 56, 62),
    "radome": (232, 234, 232),
    "mast": (120, 126, 134),
    "radar": (64, 70, 78),
    "dome": (236, 236, 232),
    "hawse": (30, 30, 34),
    "jbd": (96, 102, 110),
    "light_white": (255, 248, 224),
    "light_amber": (255, 176, 60),
    "light_green": (90, 240, 120),
    "light_red": (240, 60, 50),
}
PALETTE_PARTS = ["boot", "flat", "line_white", "line_yellow", "track", "wire", "visor", "radome", "mast", "radar",
                 "dome", "hawse", "jbd", "light_white", "light_amber", "light_green", "light_red"]
GLOW_PARTS = ["light_white", "light_amber", "light_green", "light_red"]
GLOW_STRENGTH = 1.3

MATERIALS = {
    "hull": "paint", "island": "paint", "deck": (0.0, 0.92), "red": (0.0, 0.6), "boot": (0.0, 0.5),
    "flat": "paint", "line_white": (0.0, 0.8), "line_yellow": (0.0, 0.8), "track": "steel", "wire": "steel",
    "window": "glass", "visor": "paint", "radome": "gloss", "mast": "steel", "radar": "steel", "dome": "gloss",
    "hawse": "iron", "jbd": "steel", "light_white": "glass", "light_amber": "glass", "light_green": "glass",
    "light_red": "glass",
}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.4, 1.0), drop=0.15)
_SINGLES = dict(chance=1.0, max=2, kinds={"x": 3, "studs": 2, "inlet": 2, "slash": 1})
STAMPS = paint.scale_stamps({
    "hull": dict(field=dict(_FIELD, chance=0.8), alpha=(0.55, 0.85), **_SINGLES),
    "island": dict(field=dict(_FIELD, chance=0.8), alpha=(0.55, 0.85), **_SINGLES),
    "deck": dict(field=dict(_FIELD, chance=0.85), alpha=(0.7, 0.95), **_SINGLES),
    "red": dict(field=dict(_FIELD, chance=0.8), alpha=(0.55, 0.85), **_SINGLES),
}, K)
STAMPS["window"] = dict(glint=dict(angle=58, width=0.2, thin=0.07, alpha=0.6))
SHADE = paint.scale_shade(K)

HULL = {"Hull": 1.0}
DECK_Z = 28.5       # the flight deck's top
HULL_TOP = 24.0     # the hull's top, under the deck slab
LIFT = 0.35         # decals sit this far off the deck (big ship: depth precision at a distance)

# ---------------------------------------------------------------- hull

HULL_ST = [  # y, top half-width, waterline half-width, bottom z
    dict(y=-200.0, wt=6.0, ww=0.9, zb=-4.0),
    dict(y=-191.0, wt=17.0, ww=7.0, zb=-11.0),
    dict(y=-176.0, wt=25.5, ww=14.0, zb=-14.5),
    dict(y=-150.0, wt=31.0, ww=22.0, zb=-15.0),
    dict(y=-110.0, wt=33.6, ww=27.0, zb=-15.0),
    dict(y=-60.0, wt=34.0, ww=28.0, zb=-15.0),
    dict(y=150.0, wt=34.0, ww=28.0, zb=-15.0),
    dict(y=182.0, wt=34.0, ww=26.5, zb=-14.0),
    dict(y=204.0, wt=33.0, ww=22.5, zb=-11.0),
]


def _hull_half(st):
    wt, ww, zb = st["wt"], st["ww"], st["zb"]

    def low(z):  # the part below the boot top's top squeezes to fit a shallower forefoot
        return 1.5 + (z - 1.5) * (1.5 - zb) / 16.5

    return [(0.45 * wt, HULL_TOP), (wt, HULL_TOP), (ww + 0.55 * (wt - ww), 12.0), (ww, 1.5), (ww, low(-2.0)),
            (0.93 * ww, low(-9.0)), (0.72 * ww, low(-13.5)), (0.3 * ww, zb)]


def _rake(p, st):
    """The bow rakes forward: the lower a point, the further back it's pulled, near the stem."""
    k = min(1.0, max(0.0, (-170.0 - st["y"]) / 30.0))
    return (p[0], p[1] + (HULL_TOP - p[2]) * 0.3 * k, p[2])


def _by_height(z):
    return "hull" if z > 1.4 else "boot" if z > -2.6 else "red"


def _hull(mb):
    def part(kind, seg, st, pts):
        c = geo.centroid(pts)
        if c[2] > HULL_TOP - 0.1:
            return None  # the hull's top, hidden under the flight deck: no faces
        return _by_height(c[2])

    start = len(mb.faces)
    _, rings = kit.tiled_loft(mb, HULL_ST, _hull_half, TILE, HULL, part, caps=(True, False), name="hull", warp=_rake)
    hull = list(range(start, len(mb.faces)))
    # The transom, cut to tile-sized plates and painted by height like the sides.
    n = len(rings[-1]) // 2
    right = rings[-1][:n]
    for j in range(n - 1):
        a, b = right[j], right[j + 1]
        if abs(a[2] - b[2]) < 1e-6:
            continue
        m = kit.pieces(2.0 * max(abs(a[0]), abs(b[0])), TILE)
        for i in range(m):
            t0, t1 = -1.0 + 2.0 * i / m, -1.0 + 2.0 * (i + 1) / m
            q = [(a[0] * t0, a[1], a[2]), (a[0] * t1, a[1], a[2]), (b[0] * t1, b[1], b[2]), (b[0] * t0, b[1], b[2])]
            kit.face(mb, q, HULL, _by_height(0.5 * (a[2] + b[2])), (0, 1, 0), name="transom")
    # The bulbous forefoot, a set jaw under the bow.
    kit.ellipsoid(mb, (0.0, -190.0, -7.5), (5.6, 15.0, 5.2), HULL, "red", sides=8, rings=5,
                  axes=((1, 0, 0), (0, 1, 0), (0, 0, 1)), name="bulb")
    # Hawse pipes either side of the bow, dark and round.
    kit.decal(mb, hull, [("hawse", kit.rounded((-182.0, 16.0), 2.0, 1.7, cut=0.5)),
                         ("hawse", kit.rounded((-172.0, 17.0), 2.0, 1.7, cut=0.5))], LIFT, HULL, axis=0, facing=0.3)
    return hull


# ---------------------------------------------------------------- flight deck

DECK_ST = [  # y, starboard edge, port edge (the angled deck's sponson swells to port)
    (-210.0, -9.0, 9.0), (-200.0, -22.0, 22.0), (-185.0, -31.0, 31.0), (-160.0, -37.0, 37.0),
    (-110.0, -40.0, 40.0), (-62.0, -40.0, 48.0), (-30.0, -40.0, 62.0), (60.0, -40.0, 64.0),
    (130.0, -40.0, 58.0), (180.0, -40.0, 52.0), (210.0, -38.0, 44.0),
]
LAND0 = (10.0, 205.0)                 # the landing strip's axis, from the stern
LAND_D = geo.norm((28.0, -245.0, 0.0))
LAND_N = (-LAND_D[1], LAND_D[0])      # square to it, to port
LAND_LEN = 238.0
LAND_HALF = 20.0


def _deck(mb):
    sts = [dict(y=y, x0=x0, x1=x1, z=DECK_Z, t=DECK_Z - HULL_TOP + 0.5) for y, x0, x1 in DECK_ST]

    def part(kind, i, j, pts):
        if kind == "top":
            return "deck"
        if kind == "end":
            return "flat"
        if kind == "bottom":
            y = geo.centroid(pts)[1]
            if max(abs(p[0]) for p in pts) < _hull_top_half(y) - 0.3:
                return None  # over the hull: never seen, so no faces
        return "hull"

    start = len(mb.faces)
    kit.slab_loft(mb, sts, TILE, HULL, part, name="deck")
    return [fi for fi in range(start, len(mb.faces)) if mb.parts[fi] == "deck"]


def _hull_top_half(y):
    st = HULL_ST
    if y <= st[0]["y"] or y >= st[-1]["y"]:
        return 0.0
    for a, b in zip(st, st[1:]):
        if a["y"] <= y <= b["y"]:
            return a["wt"] + (b["wt"] - a["wt"]) * (y - a["y"]) / (b["y"] - a["y"])
    return 0.0


def _strip(a, b, width):
    """A straight line on the deck from a to b (x, y), `width` wide: a convex quad."""
    d = geo.norm((b[0] - a[0], b[1] - a[1], 0.0))
    n = (-d[1] * width * 0.5, d[0] * width * 0.5)
    return [(a[0] - n[0], a[1] - n[1]), (b[0] - n[0], b[1] - n[1]), (b[0] + n[0], b[1] + n[1]), (a[0] + n[0], a[1] + n[1])]


def _land(t, side=0.0):
    return (LAND0[0] + LAND_D[0] * t + LAND_N[0] * side, LAND0[1] + LAND_D[1] * t + LAND_N[1] * side)


def _markings(mb, deck):
    lines, lights = [], []
    # The angled landing strip: solid edges, a dashed centre line, glowing centre lights between the dashes.
    for side in (-LAND_HALF, LAND_HALF):
        lines.append(("line_white", _strip(_land(0.0, side), _land(LAND_LEN, side), 1.5)))
    t = 6.0
    while t < LAND_LEN - 8.0:
        lines.append(("line_white", _strip(_land(t), _land(t + 8.0), 1.3)))
        lights.append(("light_white", _strip(_land(t + 10.4, -0.5), _land(t + 11.8, -0.5), 1.4)))
        t += 15.0
    # Four arresting wires across the strip near the stern.
    for t in (26.0, 36.0, 46.0, 56.0):
        lines.append(("wire", _strip(_land(t, -LAND_HALF - 2.0), _land(t, LAND_HALF + 2.0), 0.7)))
    # Catapult tracks: two at the bow, two in the waist, a yellow line beside each.
    for x, y0, y1 in ((-12.0, -206.0, -112.0), (12.0, -206.0, -112.0), (28.0, -132.0, -42.0), (42.0, -132.0, -42.0)):
        lines.append(("track", _strip((x, y0), (x, y1), 1.1)))
        lines.append(("line_yellow", _strip((x + 2.4, y0 + 4.0), (x + 2.4, y1), 0.6)))
    # A yellow line round the island's foot, where the deck crew may walk.
    for a, b in (((-19.5, 25.0), (-19.5, 90.0)), ((-19.5, 25.0), (-39.0, 25.0)), ((-19.5, 90.0), (-39.0, 90.0))):
        lines.append(("line_yellow", _strip(a, b, 0.8)))
    # Deck-edge lights down both sides.
    for k in range(13):
        y = -170.0 + 28.0 * k
        x0, x1 = _edges(y)
        lights.append(("light_amber" if k % 3 else "light_green", kit.rounded((x0 + 2.2, y), 0.9, 0.9, cut=0.3)))
        lights.append(("light_amber" if k % 3 else "light_red", kit.rounded((x1 - 2.2, y), 0.9, 0.9, cut=0.3)))
    kit.decal(mb, deck, lines, LIFT, HULL, axis=2, facing=0.5)
    kit.decal(mb, deck, lights, LIFT * 2.0, HULL, axis=2, facing=0.5)


def _edges(y):
    for (ya, a0, a1), (yb, b0, b1) in zip(DECK_ST, DECK_ST[1:]):
        if ya <= y <= yb:
            t = (y - ya) / (yb - ya)
            return a0 + (b0 - a0) * t, a1 + (b1 - a1) * t
    return DECK_ST[-1][1], DECK_ST[-1][2]


# ---------------------------------------------------------------- elevators, blast deflectors, domes

ELEVATORS = [("Elev1", (-50.5, -73.0)), ("Elev2", (-50.5, -35.0)), ("Elev3", (-50.5, 123.0)),
             ("Elev4", (61.0, 179.0))]
ELEV_HALF = (10.5, 11.0)


def _elevators(mb):
    for bone, (x, y) in ELEVATORS:
        w = {bone: 1.0}
        c = (x, y, DECK_Z - 2.4)  # its top a hair under the deck's, so the two never fight where they meet
        start = len(mb.faces)
        kit.tbox(mb, c, (ELEV_HALF[0], ELEV_HALF[1], 2.25), w, lambda f, i, j: "deck" if f == "+z" else "hull",
                 tile=TILE, name="elevator")
        top = [fi for fi in range(start, len(mb.faces)) if mb.parts[fi] == "deck"]
        hx, hy = ELEV_HALF[0] - 1.0, ELEV_HALF[1] - 1.0
        frame = [_strip((x - hx, y - hy), (x + hx, y - hy), 1.1), _strip((x + hx, y - hy), (x + hx, y + hy), 1.1),
                 _strip((x + hx, y + hy), (x - hx, y + hy), 1.1), _strip((x - hx, y + hy), (x - hx, y - hy), 1.1)]
        kit.decal(mb, top, [("line_yellow", p) for p in frame], LIFT, w, axis=2, facing=0.5)


JBDS = [("JBDBow", (-12.0, -104.0)), ("JBDBow", (12.0, -104.0)), ("JBDWaist", (28.0, -34.0)),
        ("JBDWaist", (42.0, -34.0))]


def _deflectors(mb):
    """Jet blast deflectors: steel panels lying flush behind each catapult's start, raised to launch."""
    for bone, (x, y) in JBDS:
        geo.box(mb, (x, y + 3.6, DECK_Z + 0.3), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (6.5, 3.6, 0.3), {bone: 1.0},
                "jbd", name="jbd")


def _defences(mb):
    """Small white defence domes on sponsons at the deck's corners."""
    for x, y in ((-36.0, -150.0), (34.0, -140.0), (-36.0, 196.0), (40.0, 200.0)):
        s = 1.0 if x > 0 else -1.0
        kit.tbox(mb, (x + s * 4.0, y, DECK_Z - 6.0), (4.0, 4.0, 1.2), HULL, "hull", tile=TILE, name="sponson")
        geo.box(mb, (x + s * 4.0, y, DECK_Z - 3.6), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (1.6, 1.6, 1.2), HULL, "dome",
                name="dome")
        kit.ellipsoid(mb, (x + s * 4.0, y, DECK_Z - 1.6), (1.7, 1.7, 2.1), HULL, "dome", sides=6, rings=3,
                      top=0.0, bottom=95.0, caps=(True, False), name="dome")


# ---------------------------------------------------------------- the island (the face)

ISLAND_X = -31.0
BASE_TOP = DECK_Z + 30.0     # the island's tall base
BRIDGE = (43.0, 15.0, 7.5)   # the bridge block's centre y, half length, half height
BRIDGE_Z = BASE_TOP + BRIDGE[2]
TOP_Z = BASE_TOP + 2 * BRIDGE[2]
MAST_BASE = TOP_Z + 11.0
MAST_TOP = MAST_BASE + 40.0


def _island(mb):
    x = ISLAND_X
    kit.tbox(mb, (x, 60.0, DECK_Z + 15.0), (8.6, 27.0, 15.0), HULL, "island", tile=TILE, skip=("-z",), name="island")
    bridge_start = len(mb.faces)
    by, bl, bh = BRIDGE
    kit.tbox(mb, (x, by, BRIDGE_Z), (10.4, bl, bh), HULL, "island", tile=TILE, name="bridge")
    bridge = list(range(bridge_start, len(mb.faces)))
    kit.tbox(mb, (x, 54.0, TOP_Z + 5.5), (7.4, 17.0, 5.5), HULL, "island", tile=TILE, skip=("-z",), name="island_top")
    front_y = by - bl
    zc = BRIDGE_Z
    # The scowl: two window bands slanting down to the middle, under a heavy steel visor that follows them.
    left = [(x - 9.4, zc - 1.6), (x - 0.9, zc - 4.0), (x - 0.9, zc + 0.2), (x - 9.4, zc + 2.6)]
    right = [(x + 0.9, zc - 4.0), (x + 9.4, zc - 1.6), (x + 9.4, zc + 2.6), (x + 0.9, zc + 0.2)]
    kit.decal(mb, bridge, [("window", left), ("window", right)], LIFT * 0.5, HULL, axis=1, facing=0.7)
    for s in (-1, 1):
        a = math.radians(s * 15.8)
        u = (math.cos(a), 0.0, math.sin(a))
        c = (x + s * 5.0, front_y - 2.3, zc + 3.7)
        n = geo.norm(geo.cross(u, (0, 1, 0)))
        kit.tbox(mb, c, (5.6, 2.6, 0.9), HULL, "visor", axes=(u, (0, 1, 0), n), name="visor")
    # Side windows round the bridge, level.
    kit.decal(mb, bridge, [("window", [(by - bl + 4.0, zc - 1.4), (by + bl - 3.0, zc - 1.4), (by + bl - 3.0, zc + 2.0),
                                       (by - bl + 4.0, zc + 2.0)])], LIFT * 0.5, HULL, axis=0, facing=0.7)
    # Floodlights under the bridge.
    for k in range(3):
        geo.box(mb, (x - 6.0 + 6.0 * k, front_y - 0.4, zc - bh - 2.0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
                (1.1, 0.6, 0.8), HULL, "light_amber", name="flood")


def _mast(mb):
    x, y = ISLAND_X, 54.0
    kit.lathe(mb, (x, y, MAST_BASE - 0.5), (0, 0, 1), [(0.0, 2.8), (22.0, 1.7), (40.5, 1.0)], 4, HULL, "mast",
              name="mast")
    for z, half in ((MAST_BASE + 17.0, 11.0), (MAST_BASE + 29.0, 7.5)):
        geo.box(mb, (x, y, z), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (half, 0.7, 0.7), HULL, "mast", name="yard")
        for s in (-1, 1):
            geo.box(mb, (x + s * half, y, z + 1.1), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.75, 0.75, 0.75), HULL,
                    "light_red", name="mast_light")
    w = {"Radar": 1.0}
    top = (x, y, MAST_TOP + 0.5)
    geo.box(mb, top, ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (1.2, 1.2, 1.6), w, "radar", name="radar")
    geo.box(mb, geo.add(top, (0, 0, 3.2)), ((1, 0, 0), (0, 0.97, 0.26), (0, -0.26, 0.97)), (9.5, 0.7, 3.2), w,
            "radar", name="radar")
    # The radome on its stalk on the island's back.
    kit.lathe(mb, (x, 76.0, BASE_TOP - 0.5), (0, 0, 1), [(0.0, 1.5), (16.0, 1.2)], 4, HULL, "mast", name="stalk")
    kit.ellipsoid(mb, (x, 76.0, BASE_TOP + 19.5), (5.2, 5.2, 5.2), HULL, "radome", sides=8, rings=4, name="radome")


def build(mb):
    _hull(mb)
    deck = _deck(mb)
    _markings(mb, deck)
    _elevators(mb)
    _deflectors(mb)
    _defences(mb)
    _island(mb)
    _mast(mb)


# ---------------------------------------------------------------- stand-ins (never exported)

CREW = [  # (x, y, pose, yaw, jersey)
    (14.5, -118.0, "point", 200.0, "crew_green"),
    (-9.0, -121.0, "stand", 160.0, "crew_green"),
    (34.0, -48.0, "point", 140.0, "crew_yellow"),
    (-16.0, 24.0, "wave", 120.0, "crew_blue"),
    (-20.0, 96.0, "stand", 90.0, "crew_red"),
    (-18.0, 104.0, "stand", 70.0, "crew_purple"),
    (44.0, 150.0, "cheer", 200.0, "crew_white"),
    (6.0, 12.0, "wave", 180.0, "crew_brown"),
    (-50.0, -36.0, "point", 210.0, "crew_yellow"),
]
PREVIEW_PALETTE = {"crew_green": (60, 170, 80), "crew_yellow": (240, 200, 40), "crew_blue": (50, 100, 210),
                   "crew_red": (210, 50, 44), "crew_purple": (140, 70, 190), "crew_white": (240, 240, 240),
                   "crew_brown": (130, 84, 50)}


def preview(mb):
    for x, y, p, yaw, jersey in CREW:
        bone = "Elev2" if (x, y) == (-50.0, -36.0) else "Hull"
        standin.figure(mb, (x, y, DECK_Z + LIFT), pose=p, yaw=yaw, bone=bone, torso_part=jersey)


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -20.0, 0)),
    dict(name="Hull", head=(0, 0, 0.0), tail=(0, -60.0, 0.0), parent="Root"),
    dict(name="Radar", head=(ISLAND_X, 54.0, MAST_TOP), tail=(ISLAND_X, 54.0, MAST_TOP + 5.0), parent="Hull"),
]
BONES += [dict(name=b, head=(x, y, DECK_Z), tail=(x, y, DECK_Z + 6.0), parent="Hull") for b, (x, y) in ELEVATORS]
BONES += [dict(name="JBDBow", head=(0.0, -104.0, DECK_Z + 0.3), tail=(0.0, -104.0, DECK_Z + 6.0), parent="Hull"),
          dict(name="JBDWaist", head=(35.0, -34.0, DECK_Z + 0.3), tail=(35.0, -34.0, DECK_Z + 6.0), parent="Hull")]


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


def radar(deg):
    return {"Radar": (0, 0, deg)}


def elevators_down(depth=20.0):
    return {b: {"loc": (0, 0, -depth)} for b, _ in ELEVATORS}


def launch(deg=58.0):
    return {"JBDBow": (deg, 0, 0), "JBDWaist": (deg, 0, 0)}


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=560.0, height=200.0, target=(0, 0.0, 20.0), lens=35, size=(800, 560), sun=3.4, ambient=0.95)
POSE_CAMERA = dict(distance=450.0, height=170.0, target=(0, 0.0, 26.0))
POSE_TESTS = [
    ("PATROL", pose({"Root": (0, 0, 32)}, radar(30))),
    ("LAUNCHING JETS", pose({"Root": (0, 0, -30)}, launch(), radar(60))),
    ("ELEVATORS DOWN", pose({"Root": (0, 0, 40)}, elevators_down(), radar(90))),
    ("BOW ON", pose({"Root": (0, 0, 0)}, radar(0))),
    ("SIDE (STARBOARD)", pose({"Root": (0, 0, 90)}, radar(0))),
    ("STERN", pose({"Root": (0, 0, 155)}, radar(0))),
    ("FROM BELOW", pose({"Root": (-55, 0, 25)}, radar(0))),
    ("TURNING HARD", pose({"Root": (0, -7, 55)}, radar(120))),
]
DETAILS = [
    dict(label="THE SCOWL", pose={"Root": (0, 0, 18)}, focus=(ISLAND_X, 28.0, BRIDGE_Z - 4.0),
         camera=dict(distance=70.0, height=6.0)),
    dict(label="ISLAND AND MAST", pose=pose({"Root": (0, 0, 42)}, radar(40)), focus=(ISLAND_X, 50.0, DECK_Z + 46.0),
         camera=dict(distance=190.0, height=20.0)),
    dict(label="DECK CREW AT THE BOW CATAPULTS", pose={"Root": (0, 0, 20)}, focus=(0.0, -118.0, DECK_Z + 2.0),
         camera=dict(distance=50.0, height=18.0)),
    dict(label="LANDING STRIP AND WIRES", pose={"Root": (0, 0, 150)}, focus=(20.0, 170.0, DECK_Z),
         camera=dict(distance=120.0, height=80.0)),
    dict(label="BOW, BULB AND HAWSE", pose={"Root": (0, 0, 35)}, focus=(0.0, -185.0, 6.0),
         camera=dict(distance=110.0, height=8.0)),
    dict(label="ELEVATOR DOWN, CREW", pose=pose({"Root": (0, 0, 60)}, elevators_down()), focus=(-50.0, -36.0, 12.0),
         camera=dict(distance=70.0, height=20.0)),
    dict(label="BLAST DEFLECTORS UP", pose=pose({"Root": (0, 0, -25)}, launch()), focus=(0.0, -104.0, DECK_Z + 3.0),
         camera=dict(distance=60.0, height=16.0)),
    dict(label="MACRO STUDS: DECK AND HULL", pose={"Root": (0, 0, 70)}, focus=(-36.0, -100.0, 22.0),
         camera=dict(distance=40.0, height=14.0)),
    dict(label="DECK PLAN FROM ABOVE", pose=radar(0), focus=(5.0, 0.0, DECK_Z), camera=dict(distance=1.0, height=700.0)),
    dict(label="WATERLINE AND STERN", pose={"Root": (0, 0, 140)}, focus=(0.0, 200.0, 2.0),
         camera=dict(distance=120.0, height=10.0)),
]
HERO = dict(pose=pose({"Root": (0, 0, 34)}, radar(35)), focus=(0.0, -45.0, 28.0), camera=dict(distance=430.0, height=150.0),
            phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'ship', 'frames': 20, 'decks': (-0.3, 0.2, 0.7)}
