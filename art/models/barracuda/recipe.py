"""Barracuda: the AI hunter that chases Small and Medium sharks.

A stud-style great barracuda, built from what the fish looks like rather than a
photo: a long, slim torpedo with a pointed head, a jutting lower jaw full of
fangs, two dorsal fins set far apart, dark bars along a silver flank and a
forked tail. It's an NPC hunter (wiki/systems/food-chain.md).

A hunter, not a player: style.md keeps all-dark "doll's eyes" for AI hunters,
so players learn that dead eyes mean danger and bright eyes mean another
player. Its fangs show at rest, since menace is its whole job.

Size (proposed, 2026-10-31): 10 studs long, a little longer than the 7.9-stud
lemon shark, so it can threaten S and M sharks. It's on shared stud tiles, and
its dark bars are thin flat plates on the flank: as painted stamps they needed
the flank's own plates in the map, which pushed the studs under 4.5 px.

Axes: the fish faces -Y, +Z is up, and its left side is +X. 1 unit = 1 stud.
"""
from studkit import body, geo
from studkit import weights as W

NAME = "barracuda"
OBJECT_NAME = "Barracuda"
CLASS = "npc"
TEXTURE_SIZE = 256
TRI_BUDGET = 800  # a hunter: only a handful in a server, with fangs and a jaw bone
SEED = 19
EXPORTS = [dict(suffix="_rigid")]

TILE = 1.0
STUD_TILES = dict(size=TILE, parts=["back", "body", "belly", "fin"], variants=3, seed=19)

PALETTE = {
    "back": (58, 76, 82),         # dark steel
    "body": (190, 200, 206),      # silver flank, carrying the dark bars
    "belly": (236, 240, 242),
    "jaw": (214, 220, 224),
    "fin": (96, 112, 120),
    "fin_tip": (40, 46, 54),      # dark-edged tail lobes
    "eye_iris": (44, 48, 56),     # all dark: a hunter's eye
    "eye_pupil": (12, 12, 16),
    "tooth": (246, 244, 236),
    "tooth_side": (200, 204, 210),
    "bar": (50, 58, 66),          # the dark bars across the flank
    # The ends of the body, the jaw and the tail fin's roots, as flat swatches. As islands of their own they were rounded
    # pieces in the colour map with a stud in the middle (style.md, "What looks wrong"; the user, 2026-11-06).
    "body_cap": (190, 200, 206),
    "jaw_cap": (214, 220, 224),
    "fin_cap": (96, 112, 120),
}
PALETTE_PARTS = ["eye_iris", "eye_pupil", "tooth", "tooth_side", "bar", "body_cap", "jaw_cap", "fin_cap"]

TINT_PARTS = ["back", "body", "fin", "body_cap", "fin_cap"]
TINTS = [
    ("BLUE", (100, 160, 255)),
    ("GREEN", (120, 214, 140)),
    ("PURPLE", (176, 138, 255)),
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, fill=(0.4, 0.8), chance=0.8), alpha=_SOLID),
    "belly": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIELD, size=0.11, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- body

KEY_STATIONS = [  # long and slim, with a pointed head
    dict(y=-4.60, w=0.10, h=0.12, zc=0.06),
    dict(y=-3.90, w=0.30, h=0.36, zc=0.05),
    dict(y=-2.80, w=0.48, h=0.58, zc=0.05),
    dict(y=-1.00, w=0.55, h=0.66, zc=0.05),
    dict(y=1.20, w=0.50, h=0.60, zc=0.05),
    dict(y=3.00, w=0.28, h=0.32, zc=0.05),
    dict(y=3.90, w=0.14, h=0.16, zc=0.05),
]
HALF = lambda st: body.fish_profile(st["w"], st["h"], st["zc"])  # noqa: E731
STATIONS, COUNTS, SEG_MAP = body.refine(KEY_STATIONS, HALF, TILE)
BODY = body.Body(KEY_STATIONS, HALF)

SPINE = ["Body", "Tail", "Caudal"]
JOINTS = [-0.20, 3.40]

EYE_Y, EYE_Z, EYE_SIZE = -3.45, 0.22, 0.14
UP = (0.0, 0.0, 1.0)


def weights(p, *_):
    return W.chain(p[1], SPINE, JOINTS, blend=0.5)


def _body(mb):
    rings = [body.ring_from_half(body.refine_half(HALF(s), COUNTS), s["y"]) for s in STATIONS]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return "body_cap"
        kind, k = body.ring_edge(j, n_half)
        if kind == "bottom":
            return "belly"
        if kind == "top":
            return "back"
        return body.FISH_SEGMENT_PARTS[SEG_MAP[k]]

    geo.loft(mb, rings, weights, part, name="body")


# The jutting lower jaw: (y, half width, top z, bottom z), tip first.
JAW = [(-5.00, 0.06, -0.06, -0.16), (-4.20, 0.18, -0.09, -0.30), (-3.20, 0.28, -0.11, -0.42)]


def _jaw(mb):
    rings = [[(w, y, zt), (w, y, zb), (-w, y, zb), (-w, y, zt)] for y, w, zt, zb in JAW]
    geo.loft(mb, rings, lambda p, i: {"Jaw": 1.0}, lambda i, j, pts: "jaw_cap" if j == -1 else "jaw", name="jaw")
    for s in (1, -1):
        for y in (-4.35, -3.85):
            # Upper fangs hang from the snout over the jaw's sides; lower fangs stand up from it.
            geo.tooth(mb, (0.17 * s, y, -0.06), (0, 1, 0), (0, 0, -1), (s, 0, 0), 0.07, 0.16, 0.05,
                      {"Body": 1.0})
            geo.tooth(mb, (0.15 * s, y + 0.22, -0.13), (0, 1, 0), (0, 0, 1), (s, 0, 0), 0.06, 0.12, 0.05,
                      {"Jaw": 1.0})


def eye_frame(side):
    p, n = BODY.surface_frame(EYE_Y, EYE_Z, side=side)
    out = geo.norm(geo.add(n, (0.0, -0.10, 0.08)))
    return geo.sub(p, geo.mul(out, 0.04)), out


def _face(mb):
    for s in (1, -1):
        base, out = eye_frame(s)
        # No white and no catchlight: the cold eye of an AI hunter.
        geo.eye(mb, base, out, UP, EYE_SIZE, {"Body": 1.0}, parts=(None, "eye_iris", "eye_pupil", None),
                iris=1.0, pupil=0.62, base_depth=0.05, layer=0.008)
        # The dark bars that cross its silver flank: thin plates lying on it,
        # leaning back a little.
        for k, y in enumerate((-1.90, -1.10, -0.30, 0.50, 1.30, 2.10)):
            p, n = BODY.surface_frame(y, 0.20 - 0.02 * k, side=s)
            up = geo.norm(geo.sub((0.0, 0.32, 1.0), geo.mul(n, geo.dot((0.0, 0.32, 1.0), n))))
            along = geo.cross(n, up)
            geo.box(mb, geo.add(p, geo.mul(n, 0.004)), (along, up, n), (0.06, 0.30, 0.008),
                    weights(p), "bar", name="bar")


def _mirror(stations, side):
    return [dict(st, le=(st["le"][0] * side, st["le"][1], st["le"][2]),
                 te=(st["te"][0] * side, st["te"][1], st["te"][2])) for st in stations]


DORSAL1 = [  # spiny first dorsal, mid-back
    dict(s=0.00, le=(0, -1.30, 0.60), te=(0, -0.45, 0.62), t=0.08),
    dict(s=1.00, le=(0, -1.00, 1.05), te=(0, -0.55, 0.90), t=0.06),
]
DORSAL2 = [  # small second dorsal, far back
    dict(s=0.00, le=(0, 1.70, 0.48), te=(0, 2.30, 0.38), t=0.07),
    dict(s=1.00, le=(0, 1.95, 0.85), te=(0, 2.40, 0.72), t=0.05),
]
ANAL = [
    dict(s=0.00, le=(0, 1.75, -0.40), te=(0, 2.35, -0.28), t=0.07),
    dict(s=1.00, le=(0, 2.00, -0.75), te=(0, 2.45, -0.62), t=0.05),
]
CAUDAL_UPPER = [  # forked, both lobes rooted inside the tail's taper
    dict(s=0.00, le=(0, 3.30, 0.20), te=(0, 3.95, 0.10), t=0.09),
    dict(s=0.60, le=(0, 4.20, 0.75), te=(0, 4.70, 0.42), t=0.07),
    dict(s=1.00, le=(0, 4.70, 1.15), te=(0, 5.10, 0.95), t=0.05),
]
CAUDAL_LOWER = [
    dict(s=0.00, le=(0, 3.30, -0.10), te=(0, 3.95, 0.00), t=0.09),
    dict(s=0.60, le=(0, 4.20, -0.65), te=(0, 4.70, -0.32), t=0.07),
    dict(s=1.00, le=(0, 4.70, -1.05), te=(0, 5.10, -0.85), t=0.05),
]
PECTORAL = [  # left side; mirrored for the right
    dict(s=0.00, le=(0.42, -2.40, -0.20), te=(0.42, -1.95, -0.30), t=0.06),
    dict(s=1.00, le=(0.85, -1.70, -0.32), te=(0.80, -1.30, -0.42), t=0.05),
]


def _fins(mb):
    fin_w = lambda p, s: weights(p)  # noqa: E731
    geo.fin(mb, DORSAL1, fin_w, hint=(1, 0, 0), tip_s=2.0, name="dorsal", tile=TILE)
    geo.fin(mb, DORSAL2, fin_w, hint=(1, 0, 0), tip_s=2.0, name="dorsal", tile=TILE)
    geo.fin(mb, ANAL, fin_w, hint=(1, 0, 0), tip_s=2.0, name="anal", tile=TILE)
    geo.fin(mb, CAUDAL_UPPER, fin_w, hint=(1, 0, 0), tip_s=0.6, root_cap=True, root_part="fin_cap", name="caudal", tile=TILE)
    geo.fin(mb, CAUDAL_LOWER, fin_w, hint=(1, 0, 0), tip_s=0.6, root_cap=True, root_part="fin_cap", name="caudal", tile=TILE)
    for s in (1, -1):
        geo.fin(mb, _mirror(PECTORAL, s), fin_w, hint=(0.3 * s, 0, 1), tip_s=2.0, name="pectoral", tile=TILE)


def build(mb):
    _body(mb)
    _jaw(mb)
    _face(mb)
    _fins(mb)


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -1.0, 0)),
    dict(name="Body", head=(0, -0.20, 0.05), tail=(0, -4.6, 0.05), parent="Root"),
    dict(name="Jaw", head=(0, -3.20, -0.20), tail=(0, -5.0, -0.12), parent="Body"),
    dict(name="Tail", head=(0, -0.20, 0.05), tail=(0, 3.40, 0.05), parent="Root"),
    dict(name="Caudal", head=(0, 3.40, 0.05), tail=(0, 5.10, 0.05), parent="Tail"),
]


def sway(deg):
    return {"Body": (0, 0, -0.15 * deg), "Tail": (0, 0, 0.5 * deg), "Caudal": (0, 0, deg)}


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=24.0, height=1.2, target=(0, 0, 0.05), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=1.5, height=24.0, target=(0, 0.2, 0))
POSE_TESTS = [
    ("STRAIGHT", {}),
    ("SWAY LEFT", sway(20)),
    ("SWAY RIGHT", sway(-20)),
    ("LUNGE, JAW OPEN", pose({"Root": (0, 0, -90)}, {"Jaw": (24, 0, 0)}, sway(8))),
]
DETAILS = [
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 0.2, 0.05), camera=dict(distance=21.0, height=0.6)),
    dict(label="3/4 FRONT", pose={"Root": (-4, 0, 38)}, focus=(0, -1.0, 0.1), camera=dict(distance=16.0, height=0.8)),
    dict(label="FRONT", pose={}, focus=(0, -3.8, 0.0), camera=dict(distance=9.0, height=0.6)),
    dict(label="HEAD", pose={"Root": (0, 0, -70)}, focus=(0, -3.9, 0.0), camera=dict(distance=5.0, height=0.4)),
    dict(label="BITE", pose={"Root": (0, 0, -70), "Jaw": (26, 0, 0)}, focus=(0, -3.9, -0.1),
         camera=dict(distance=5.0, height=0.4)),
    dict(label="FLANK BARS", pose={"Root": (0, 0, -88)}, focus=(0, 0.0, 0.2), camera=dict(distance=7.0, height=0.3)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0.2, 0.05),
         camera=dict(distance=18.0, height=0.3)),
]
HERO = dict(pose=pose({"Root": (-6, 0, 36)}, sway(10), {"Jaw": (8, 0, 0)}), focus=(0, -0.8, 0.1),
            camera=dict(distance=17.0, height=1.0), phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'fish', 'vertebrae': 14, 'ribs': 7, 'neural': 0.5, 'haemal': 0.5, 'skull_end': 0.2}
