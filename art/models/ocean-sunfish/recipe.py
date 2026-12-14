"""Ocean sunfish: the huge, slow, silly prey that XL sharks find in open water.

A stud-style ocean sunfish (Mola), built from what the fish looks like rather
than a photo: a tall flattened disc with no real tail, very tall dorsal and anal
fins set far back, a frilly rudder (the clavus) along its back edge, a small
beak mouth and a round eye. It's an NPC (wiki/systems/food-chain.md).

Size (proposed, 2026-10-31): 5.4 studs long and about 7 studs tall from fin tip
to fin tip. Studs keep one size on every model (user, 2026-10-30), and a fish
this big can't hold them in a 256² map, so its plates use shared stud tiles:
every plate shows one of a few studded tiles (toolkit.md, `STUD_TILES`).

Axes: the fish faces -Y, +Z is up, and its left side is +X. 1 unit = 1 stud.
"""
from studkit import body, geo
from studkit import weights as W

NAME = "ocean-sunfish"
OBJECT_NAME = "OceanSunfish"
CLASS = "npc"
TEXTURE_SIZE = 256
SEED = 13
EXPORTS = [dict(suffix="_rigid")]

TILE = 1.0  # studs: each plate shows one whole shared tile
# Every tiled part needs its own tile set in the map, so keep the list short:
# 4 parts x 3 variants keeps the studs above the 4.5 px floor at 256².
STUD_TILES = dict(size=TILE, parts=["back", "body", "belly", "fin"], variants=3, seed=13, ngons=True)

PALETTE = {
    "back": (118, 132, 150),
    "body": (164, 176, 190),      # silvery grey
    "head": (164, 176, 190),
    "belly": (218, 224, 230),
    "fin": (128, 140, 156),
    "fin_tip": (128, 140, 156),
    "eye_white": (250, 248, 240),
    "eye_iris": (96, 140, 186),
    "eye_pupil": (20, 18, 26),
    "eye_hi": (246, 244, 236),
    "mouth": (70, 58, 66),
    "beak": (236, 230, 214),
}
PALETTE_PARTS = ["eye_white", "eye_iris", "eye_pupil", "eye_hi", "mouth", "beak"]

TINT_PARTS = ["back", "body", "head", "fin", "fin_tip"]
TINTS = [
    ("BLUE", (100, 160, 255)),
    ("GREEN", (120, 214, 140)),
    ("PINK", (255, 150, 196)),
    ("PURPLE", (176, 138, 255)),
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "head": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=1.0), alpha=_FAINT),
    "belly": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIELD, size=0.11, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIELD, size=0.11, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- body

# A tall, flattened disc in side view: a short beak, then deep at once, and cut
# off square at the back, where the clavus takes over from a tail.
KEY_STATIONS = [
    dict(y=-2.55, w=0.18, h=0.36, zc=-0.05),
    dict(y=-2.15, w=0.42, h=1.05, zc=0.00),
    dict(y=-1.40, w=0.58, h=1.48, zc=0.02),
    dict(y=-0.40, w=0.64, h=1.62, zc=0.02),
    dict(y=0.70, w=0.58, h=1.55, zc=0.02),
    dict(y=1.70, w=0.46, h=1.30, zc=0.02),
    dict(y=2.40, w=0.34, h=1.02, zc=0.02),
]
HALF = lambda st: body.fish_profile(st["w"], st["h"], st["zc"])  # noqa: E731
STATIONS, COUNTS, SEG_MAP = body.refine(KEY_STATIONS, HALF, TILE)
BODY = body.Body(KEY_STATIONS, HALF)
HEAD_END = -99.0  # no separate head part: the face is part of the disc, and each part costs a tile set

EYE_Y, EYE_Z, EYE_SIZE = -1.72, 0.40, 0.22
UP = (0.0, 0.0, 1.0)


def weights(p, *_):
    return {"Body": 1.0}


def _body(mb):
    rings = [body.ring_from_half(body.refine_half(HALF(s), COUNTS), s["y"]) for s in STATIONS]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return "head" if i == 0 else "body"
        kind, k = body.ring_edge(j, n_half)
        if kind == "bottom":
            return "belly"
        if kind == "top":
            return "back"
        p = body.FISH_SEGMENT_PARTS[SEG_MAP[k]]
        if p == "body" and geo.centroid(pts)[1] < HEAD_END:
            p = "head"
        return p

    geo.loft(mb, rings, weights, part, name="body")


def eye_frame(side):
    p, n = BODY.surface_frame(EYE_Y, EYE_Z, side=side)
    out = geo.norm(geo.add(n, (0.0, -0.18, 0.04)))
    return geo.sub(p, geo.mul(out, 0.05)), out


def _face(mb):
    for s in (1, -1):
        base, out = eye_frame(s)
        geo.eye(mb, base, out, UP, EYE_SIZE, {"Body": 1.0}, iris=0.66, pupil=0.42,
                base_depth=0.06, layer=0.008)
    # A small, round beak of a mouth, always a little open.
    geo.box(mb, (0.0, -2.56, -0.08), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.14, 0.12, 0.05),
            {"Body": 1.0}, "beak", name="beak")
    geo.box(mb, (0.0, -2.60, -0.08), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.08, 0.06, 0.03),
            {"Body": 1.0}, "mouth", name="mouth")


def _mirror(stations, side):
    return [dict(st, le=(st["le"][0] * side, st["le"][1], st["le"][2]),
                 te=(st["te"][0] * side, st["te"][1], st["te"][2])) for st in stations]


DORSAL = [  # very tall, set far back, rooted inside the back
    dict(s=0.00, le=(0, 1.15, 1.30), te=(0, 2.05, 1.05), t=0.16),
    dict(s=0.55, le=(0, 1.45, 2.45), te=(0, 2.20, 2.20), t=0.13),
    dict(s=1.00, le=(0, 1.75, 3.35), te=(0, 2.30, 3.15), t=0.10),
]
ANAL = [
    dict(s=0.00, le=(0, 1.15, -1.26), te=(0, 2.05, -1.01), t=0.16),
    dict(s=0.55, le=(0, 1.45, -2.41), te=(0, 2.20, -2.16), t=0.13),
    dict(s=1.00, le=(0, 1.75, -3.31), te=(0, 2.30, -3.11), t=0.10),
]
CLAVUS = [  # the frilly rudder along the back edge, bottom (s = 0) to top (s = 1)
    dict(s=0.00, le=(0, 2.25, -1.05), te=(0, 2.95, -0.85), t=0.14),
    dict(s=0.50, le=(0, 2.25, 0.02), te=(0, 3.10, 0.02), t=0.14),
    dict(s=1.00, le=(0, 2.25, 1.09), te=(0, 2.95, 0.89), t=0.14),
]
PECTORAL = [  # small rounded paddles; left side, mirrored for the right
    dict(s=0.00, le=(0.48, -1.05, 0.05), te=(0.48, -0.70, -0.10), t=0.10),
    dict(s=1.00, le=(0.85, -0.80, 0.02), te=(0.80, -0.48, -0.16), t=0.07),
]


def _fins(mb):
    geo.fin(mb, DORSAL, lambda p, s: {"Dorsal": 1.0} if s > 0.05 else {"Body": 1.0},
            hint=(1, 0, 0), tip_s=2.0, name="dorsal", tile=TILE)
    geo.fin(mb, ANAL, lambda p, s: {"Anal": 1.0} if s > 0.05 else {"Body": 1.0},
            hint=(1, 0, 0), tip_s=2.0, name="anal", tile=TILE)
    geo.fin(mb, CLAVUS, lambda p, s: {"Body": 1.0}, hint=(1, 0, 0), tip_s=2.0,
            root_cap=True, name="clavus", tile=TILE)
    for s in (1, -1):
        geo.fin(mb, _mirror(PECTORAL, s), lambda p, sp: {"Body": 1.0}, hint=(0.3 * s, 0, 1),
                tip_s=2.0, name="pectoral")


def build(mb):
    _body(mb)
    _face(mb)
    _fins(mb)


# ---------------------------------------------------------------- rig

# A sunfish swims by sculling its dorsal and anal fins side to side, so those
# are the two bones the game moves per frame.
BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -0.6, 0)),
    dict(name="Body", head=(0, 0, 0.02), tail=(0, -2.5, 0.0), parent="Root"),
    dict(name="Dorsal", head=(0, 1.60, 1.15), tail=(0, 2.00, 3.30), parent="Body"),
    dict(name="Anal", head=(0, 1.60, -1.11), tail=(0, 2.00, -3.26), parent="Body"),
]


def scull(deg):
    """Dorsal and anal fins sweep to opposite sides, as a sunfish swims."""
    return {"Dorsal": (0, deg, 0), "Anal": (0, deg, 0)}


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=17.0, height=1.0, target=(0, 0, 0.0), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=15.0, height=1.5, target=(0, 0.6, 0))
POSE_TESTS = [
    ("REST, FRONT 3/4", {"Root": (0, 0, 30)}),
    ("SCULL LEFT", pose({"Root": (0, 0, 30)}, scull(28))),
    ("SCULL RIGHT", pose({"Root": (0, 0, 30)}, scull(-28))),
    ("FROM BEHIND", pose({"Root": (0, 0, 160)}, scull(20))),
]
DETAILS = [
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 0.3, 0.0), camera=dict(distance=16.0, height=0.5)),
    dict(label="3/4 FRONT", pose={"Root": (-4, 0, 38)}, focus=(0, -0.3, 0.1), camera=dict(distance=13.0, height=0.8)),
    dict(label="FRONT", pose={}, focus=(0, -1.8, 0.1), camera=dict(distance=11.0, height=0.5)),
    dict(label="FACE", pose={"Root": (0, 0, -60)}, focus=(0, -2.0, 0.2), camera=dict(distance=5.0, height=0.3)),
    dict(label="CLAVUS", pose={"Root": (0, 0, -130)}, focus=(0, 2.5, 0.0), camera=dict(distance=6.0, height=0.3)),
    dict(label="STUD TILES", pose={"Root": (0, 0, -80)}, focus=(0, 0.0, 0.4), camera=dict(distance=4.5, height=0.3)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0.3, 0.0),
         camera=dict(distance=19.0, height=0.3)),
]
HERO = dict(pose=pose({"Root": (-6, 0, 36)}, scull(14)), focus=(0, 0.0, 0.1),
            camera=dict(distance=14.0, height=0.8), phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'fish',
 'vertebrae': 7,
 'ribs': 0,
 'column_end': 0.85,
 'neural': 0.95,
 'haemal': 0.95,
 'skull_end': 0.34,
 'tail_from': 0.3,
 'flesh': 'sunfish'}
