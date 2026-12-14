"""Leedsichthys: the giant prehistoric filter-feeder that XXL sharks hunt.

A stud-style Leedsichthys, built from what reconstructions of this Jurassic fish
show rather than a photo: a long, heavy body with a big head and a wide, gentle
mouth, long sickle pectoral fins, a small dorsal fin set far back and a tall
crescent tail. It's an NPC (wiki/systems/food-chain.md) on shared stud tiles,
like the ocean sunfish.

Size (proposed, 2026-10-31): 13 studs long, a slow giant for the prehistoric
XXL sharks. Studs stay the lemon shark's size (user, 2026-10-30).

Axes: the fish faces -Y, +Z is up, and its left side is +X. 1 unit = 1 stud.
"""
from studkit import body, geo
from studkit import weights as W

NAME = "leedsichthys"
OBJECT_NAME = "Leedsichthys"
CLASS = "npc"
TEXTURE_SIZE = 256
# A rare giant, at most a few in a server, so it gets more than the 600 a fish
# gets: its tile-sized plates cover a lot of surface.
TRI_BUDGET = 1000
SEED = 17
EXPORTS = [dict(suffix="_rigid")]

TILE = 1.2
STUD_TILES = dict(size=TILE, parts=["back", "body", "belly", "fin"], variants=3, seed=17, ngons=True)

PALETTE = {
    "back": (54, 80, 94),         # dark slate-teal: an old, deep-water fish
    "body": (112, 138, 152),
    "head": (112, 138, 152),
    "belly": (214, 220, 212),
    "fin": (82, 106, 120),
    "fin_tip": (82, 106, 120),
    "eye_white": (250, 248, 240),
    "eye_iris": (214, 170, 84),
    "eye_pupil": (20, 18, 26),
    "eye_hi": (246, 244, 236),
    "mouth": (62, 40, 52),
    "lip": (190, 196, 186),
}
PALETTE_PARTS = ["eye_white", "eye_iris", "eye_pupil", "eye_hi", "mouth", "lip"]

TINT_PARTS = ["back", "body", "head", "fin", "fin_tip"]
TINTS = [
    ("BLUE", (100, 160, 255)),
    ("GREEN", (120, 214, 140)),
    ("RUST", (255, 150, 110)),
    ("PURPLE", (176, 138, 255)),
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIELD, size=0.11, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- body

KEY_STATIONS = [  # a big blunt head, a heavy body and a slim tail stock
    dict(y=-6.00, w=0.55, h=0.60, zc=0.00),
    dict(y=-5.20, w=1.30, h=1.45, zc=0.05),
    dict(y=-3.80, w=1.70, h=1.90, zc=0.10),
    dict(y=-1.50, w=1.80, h=2.00, zc=0.10),
    dict(y=1.50, w=1.40, h=1.60, zc=0.10),
    dict(y=3.80, w=0.70, h=0.80, zc=0.10),
    dict(y=5.00, w=0.36, h=0.40, zc=0.10),
]
HALF = lambda st: body.fish_profile(st["w"], st["h"], st["zc"])  # noqa: E731
STATIONS, COUNTS, SEG_MAP = body.refine(KEY_STATIONS, HALF, TILE)
BODY = body.Body(KEY_STATIONS, HALF)

SPINE = ["Body", "Tail", "Caudal"]
JOINTS = [0.0, 4.40]

EYE_Y, EYE_Z, EYE_SIZE = -4.85, 0.60, 0.34
UP = (0.0, 0.0, 1.0)


def weights(p, *_):
    return W.chain(p[1], SPINE, JOINTS, blend=0.6)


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
        return body.FISH_SEGMENT_PARTS[SEG_MAP[k]]

    geo.loft(mb, rings, weights, part, name="body")


def eye_frame(side):
    p, n = BODY.surface_frame(EYE_Y, EYE_Z, side=side)
    out = geo.norm(geo.add(n, (0.0, -0.20, 0.06)))
    return geo.sub(p, geo.mul(out, 0.06)), out


def _face(mb):
    for s in (1, -1):
        base, out = eye_frame(s)
        geo.eye(mb, base, out, UP, EYE_SIZE, {"Body": 1.0}, iris=0.66, pupil=0.42,
                base_depth=0.08, layer=0.01)
    # A wide, gentle filter-feeder's mouth across the front of the snout.
    geo.box(mb, (0.0, -5.98, -0.22), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.62, 0.20, 0.10),
            {"Body": 1.0}, "lip", name="lip")
    geo.box(mb, (0.0, -6.06, -0.22), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.50, 0.09, 0.05),
            {"Body": 1.0}, "mouth", name="mouth")


def _mirror(stations, side):
    return [dict(st, le=(st["le"][0] * side, st["le"][1], st["le"][2]),
                 te=(st["te"][0] * side, st["te"][1], st["te"][2])) for st in stations]


DORSAL = [  # small and set far back
    dict(s=0.00, le=(0, 1.40, 1.45), te=(0, 2.90, 1.05), t=0.20),
    dict(s=1.00, le=(0, 2.10, 2.60), te=(0, 3.10, 2.30), t=0.14),
]
ANAL = [
    dict(s=0.00, le=(0, 2.20, -1.10), te=(0, 3.40, -0.62), t=0.20),
    dict(s=1.00, le=(0, 2.70, -1.95), te=(0, 3.60, -1.60), t=0.14),
]
CAUDAL_UPPER = [  # a tall crescent, both lobes rooted inside the tail stock
    dict(s=0.00, le=(0, 4.40, 0.55), te=(0, 5.05, 0.20), t=0.22),
    dict(s=0.50, le=(0, 5.50, 1.75), te=(0, 6.20, 1.15), t=0.18),
    dict(s=1.00, le=(0, 6.70, 3.00), te=(0, 7.20, 2.65), t=0.14),
]
CAUDAL_LOWER = [
    dict(s=0.00, le=(0, 4.40, -0.35), te=(0, 5.05, 0.00), t=0.22),
    dict(s=0.50, le=(0, 5.50, -1.55), te=(0, 6.20, -0.95), t=0.18),
    dict(s=1.00, le=(0, 6.70, -2.80), te=(0, 7.20, -2.45), t=0.14),
]
PECTORAL = [  # long sickles, swept back; left side, mirrored for the right
    dict(s=0.00, le=(1.35, -3.70, -0.70), te=(1.35, -2.70, -1.00), t=0.18),
    dict(s=0.50, le=(2.30, -2.20, -1.10), te=(2.15, -1.40, -1.35), t=0.14),
    dict(s=1.00, le=(3.10, -0.40, -1.50), te=(2.90, 0.20, -1.65), t=0.10),
]


def _fins(mb):
    fin_w = lambda p, s: weights(p)  # noqa: E731
    geo.fin(mb, DORSAL, fin_w, hint=(1, 0, 0), tip_s=2.0, name="dorsal", tile=TILE)
    geo.fin(mb, ANAL, fin_w, hint=(1, 0, 0), tip_s=2.0, name="anal", tile=TILE)
    geo.fin(mb, CAUDAL_UPPER, fin_w, hint=(1, 0, 0), tip_s=2.0, root_cap=True, name="caudal", tile=TILE)
    geo.fin(mb, CAUDAL_LOWER, fin_w, hint=(1, 0, 0), tip_s=2.0, root_cap=True, name="caudal", tile=TILE)
    for s in (1, -1):
        geo.fin(mb, _mirror(PECTORAL, s), lambda p, sp: {"Body": 1.0}, hint=(0.3 * s, 0, 1),
                tip_s=2.0, name="pectoral", tile=TILE)


def build(mb):
    _body(mb)
    _face(mb)
    _fins(mb)


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -1.5, 0)),
    dict(name="Body", head=(0, 0.0, 0.1), tail=(0, -6.0, 0.0), parent="Root"),
    dict(name="Tail", head=(0, 0.0, 0.1), tail=(0, 4.40, 0.1), parent="Root"),
    dict(name="Caudal", head=(0, 4.40, 0.1), tail=(0, 7.20, 0.1), parent="Tail"),
]


def sway(deg):
    return {"Body": (0, 0, -0.15 * deg), "Tail": (0, 0, 0.5 * deg), "Caudal": (0, 0, deg)}


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=34.0, height=2.0, target=(0, 0.5, 0.1), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=2.0, height=36.0, target=(0, 0.5, 0))
POSE_TESTS = [
    ("STRAIGHT", {}),
    ("SWAY LEFT", sway(20)),
    ("SWAY RIGHT", sway(-20)),
    ("TURN", pose(sway(26), {"Body": (0, 0, -10)})),
]
DETAILS = [
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 0.6, 0.1), camera=dict(distance=30.0, height=1.0)),
    dict(label="3/4 FRONT", pose={"Root": (-4, 0, 38)}, focus=(0, -1.0, 0.2), camera=dict(distance=24.0, height=1.5)),
    dict(label="FRONT", pose={}, focus=(0, -5.0, 0.2), camera=dict(distance=16.0, height=1.0)),
    dict(label="FACE", pose={"Root": (0, 0, -60)}, focus=(0, -5.0, 0.2), camera=dict(distance=8.0, height=0.6)),
    dict(label="TAIL", pose={"Root": (0, 0, -120)}, focus=(0, 5.5, 0.1), camera=dict(distance=12.0, height=0.6)),
    dict(label="STUD TILES", pose={"Root": (0, 0, -80)}, focus=(0, -1.5, 0.8), camera=dict(distance=6.0, height=0.3)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0.6, 0.1),
         camera=dict(distance=27.0, height=0.3)),
]
HERO = dict(pose=pose({"Root": (-6, 0, 36)}, sway(10)), focus=(0, -0.5, 0.2),
            camera=dict(distance=26.0, height=1.5), phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'fish',
 'vertebrae': 14,
 'ribs': 8,
 'rays': 6,
 'skull_end': 0.26,
 'flesh': 'fish',
 'material': 'cartilage'}
