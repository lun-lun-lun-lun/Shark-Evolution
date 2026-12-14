"""Sardine: the silver schooling prey that S and M sharks plough through.

A stud-style sardine, built from what the fish looks like rather than a photo:
a slim torpedo with a blue-green back over silver flanks, one small dorsal fin
mid-back, a forked tail and a big eye. It's an NPC (wiki/systems/food-chain.md):
one mesh, one 256² map, a bone-free copy for the anchored pool, and colour
variants as tints of one map, including the metal golden prey.

Size (proposed, 2026-10-31): 2.1 studs long, a little over a quarter of the
lemon shark: a mouthful for an S shark. Most sardines in a server are calm
schools, drawn from the rigid copy.

Axes: the fish faces -Y, +Z is up, and its left side is +X. 1 unit = 1 stud.
"""
from studkit import body, geo
from studkit import weights as W

NAME = "sardine"
OBJECT_NAME = "Sardine"
CLASS = "npc"
TEXTURE_SIZE = 256
SEED = 7
EXPORTS = [dict(suffix="_rigid")]

PALETTE = {
    "back": (0, 0, 120),  # deep navy: darker than the water
    "body": (170, 255, 0),  # lime flank (user, 2026-11-06: vibrant, easy to see; silver vanished in the water)
    "head": (170, 255, 0),
    "belly": (255, 240, 0),
    "fin": (255, 60, 0),
    "fin_tip": (255, 60, 0),
    "eye_white": (250, 248, 240),
    "eye_iris": (40, 110, 210),  # a cool iris on a warm fish, so the eye stays the strongest spot
    "eye_pupil": (20, 18, 26),
    "eye_hi": (246, 244, 236),
    "mouth": (96, 64, 74),
}
PALETTE_PARTS = ["eye_white", "eye_iris", "eye_pupil", "eye_hi", "mouth"]

# The white belly, eyes and mouth keep their colours in every variant.
TINT_PARTS = ["back", "body", "head", "fin", "fin_tip"]
TINTS = [
    ("BLUE", (110, 170, 255)),
    ("TEAL", (92, 220, 210)),
    ("PINK", (255, 150, 200)),
    ("PURPLE", (180, 140, 255)),
    # Golden prey is metal (user, 2026-10-31: "shiny and reflective like gold").
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "head": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.35), alpha=_FAINT),
    "belly": dict(field=dict(_FIELD, fill=(0.2, 0.6), chance=0.4), alpha=_FAINT),
    "fin": dict(field=dict(_FIELD, size=0.11, chance=0.7), alpha=_SOLID),
}

# ---------------------------------------------------------------- body

# y, half width, half height, centre z: a slim torpedo, rounder in section than
# the reef fish, tapering into the tail fork.
STATIONS = [
    dict(y=-1.00, w=0.05, h=0.06, zc=0.00),
    dict(y=-0.80, w=0.12, h=0.15, zc=0.01),
    dict(y=-0.50, w=0.15, h=0.19, zc=0.02),
    dict(y=-0.10, w=0.15, h=0.19, zc=0.02),
    dict(y=0.30, w=0.11, h=0.14, zc=0.02),
    dict(y=0.58, w=0.06, h=0.07, zc=0.02),
    dict(y=0.72, w=0.035, h=0.045, zc=0.02),
]
BODY = body.Body(STATIONS, lambda st: body.fish_profile(st["w"], st["h"], st["zc"]))
HEAD_END = -0.62

SPINE = ["Body", "Tail", "Caudal"]
JOINTS = [-0.05, 0.62]

EYE_Y, EYE_Z, EYE_SIZE = -0.80, 0.04, 0.065
UP = (0.0, 0.0, 1.0)


def weights(p, *_):
    return W.chain(p[1], SPINE, JOINTS, blend=0.10)


def _body(mb):
    rings = [body.ring_from_half(body.fish_profile(s["w"], s["h"], s["zc"]), s["y"]) for s in STATIONS]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return "head" if i == 0 else "body"
        kind, k = body.ring_edge(j, n_half)
        if kind == "bottom":
            return "belly"
        if kind == "top":
            return "back"
        p = body.FISH_SEGMENT_PARTS[k]
        if p == "body" and geo.centroid(pts)[1] < HEAD_END:
            p = "head"
        return p

    geo.loft(mb, rings, weights, part, name="body")


def eye_frame(side):
    p, n = BODY.surface_frame(EYE_Y, EYE_Z, side=side)
    out = geo.norm(geo.add(n, (0.0, -0.18, 0.05)))
    return geo.sub(p, geo.mul(out, 0.03)), out


def _face(mb):
    for s in (1, -1):
        base, out = eye_frame(s)
        geo.eye(mb, base, out, UP, EYE_SIZE, {"Body": 1.0}, iris=0.70, pupil=0.44,
                base_depth=0.04, layer=0.006)
        p, n = BODY.surface_frame(-0.66, -0.01, side=s)
        mb.stamp("gill", p, n, length=0.22, width=0.026, depth=0.30, align="up", angle=-6 * s)
    # The lower jaw juts a touch past the snout, as a sardine's does.
    geo.box(mb, (0.0, -0.995, -0.03), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.034, 0.012, 0.024),
            {"Body": 1.0}, "mouth", name="mouth")


def _mirror(stations, side):
    return [dict(st, le=(st["le"][0] * side, st["le"][1], st["le"][2]),
                 te=(st["te"][0] * side, st["te"][1], st["te"][2])) for st in stations]


DORSAL = [  # one small fin mid-back
    dict(s=0.00, le=(0, -0.24, 0.17), te=(0, 0.08, 0.17), t=0.05),
    dict(s=0.55, le=(0, -0.12, 0.30), te=(0, 0.12, 0.27), t=0.04),
    dict(s=1.00, le=(0, -0.02, 0.38), te=(0, 0.14, 0.32), t=0.03),
]
ANAL = [
    dict(s=0.00, le=(0, 0.30, -0.10), te=(0, 0.52, -0.04), t=0.045),
    dict(s=1.00, le=(0, 0.40, -0.22), te=(0, 0.58, -0.14), t=0.03),
]
CAUDAL_UPPER = [  # broad paddle lobes rooted inside the tail's taper
    dict(s=0.00, le=(0, 0.60, 0.07), te=(0, 0.72, 0.03), t=0.05),
    dict(s=0.50, le=(0, 0.80, 0.18), te=(0, 0.94, 0.06), t=0.045),
    dict(s=1.00, le=(0, 0.94, 0.31), te=(0, 1.12, 0.15), t=0.035),
]
CAUDAL_LOWER = [
    dict(s=0.00, le=(0, 0.60, -0.03), te=(0, 0.72, 0.01), t=0.05),
    dict(s=0.50, le=(0, 0.80, -0.14), te=(0, 0.94, -0.02), t=0.045),
    dict(s=1.00, le=(0, 0.94, -0.27), te=(0, 1.12, -0.11), t=0.035),
]
PECTORAL = [  # left side; mirrored for the right
    dict(s=0.00, le=(0.11, -0.60, -0.04), te=(0.11, -0.48, -0.09), t=0.04),
    dict(s=1.00, le=(0.25, -0.44, -0.08), te=(0.23, -0.32, -0.15), t=0.03),
]


def _fins(mb):
    fin_w = lambda p, s: weights(p)  # noqa: E731
    geo.fin(mb, DORSAL, fin_w, hint=(1, 0, 0), tip_s=0.55, name="dorsal")
    geo.fin(mb, ANAL, fin_w, hint=(1, 0, 0), tip_s=1.0, name="anal")
    geo.fin(mb, CAUDAL_UPPER, fin_w, hint=(1, 0, 0), tip_s=0.5, root_cap=True, name="caudal")
    geo.fin(mb, CAUDAL_LOWER, fin_w, hint=(1, 0, 0), tip_s=0.5, root_cap=True, name="caudal")
    for s in (1, -1):
        geo.fin(mb, _mirror(PECTORAL, s), fin_w, hint=(0.3 * s, 0, 1), tip_s=1.0, name="pectoral")


def build(mb):
    _body(mb)
    _face(mb)
    _fins(mb)


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -0.3, 0)),
    dict(name="Body", head=(0, -0.05, 0.02), tail=(0, -1.0, 0.0), parent="Root"),
    dict(name="Tail", head=(0, -0.05, 0.02), tail=(0, 0.62, 0.02), parent="Root"),
    dict(name="Caudal", head=(0, 0.62, 0.02), tail=(0, 1.12, 0.02), parent="Tail"),
]


def sway(deg):
    return {"Body": (0, 0, -0.25 * deg), "Tail": (0, 0, 0.6 * deg), "Caudal": (0, 0, deg)}


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=5.6, height=0.4, target=(0, 0, 0.02), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=0.5, height=5.8, target=(0, 0.05, 0))
POSE_TESTS = [
    ("STRAIGHT", {}),
    ("SWAY LEFT", sway(24)),
    ("SWAY RIGHT", sway(-24)),
    ("HARD TURN", pose(sway(32), {"Body": (0, 0, -12)})),
]
DETAILS = [
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 0.05, 0.02), camera=dict(distance=5.2, height=0.2)),
    dict(label="3/4 FRONT", pose={"Root": (-4, 0, 38)}, focus=(0, -0.3, 0.03), camera=dict(distance=4.0, height=0.3)),
    dict(label="FRONT", pose={}, focus=(0, -0.7, 0.03), camera=dict(distance=3.0, height=0.2)),
    dict(label="TOP", pose={}, focus=(0, 0.05, 0.0), camera=dict(distance=0.4, height=5.2)),
    dict(label="TAIL FORK", pose={"Root": (0, 0, -64)}, focus=(0, 0.74, 0.02), camera=dict(distance=2.0, height=0.2)),
    dict(label="EYE", pose={"Root": (0, 0, -70)}, focus=(0, -0.80, 0.05), camera=dict(distance=1.5, height=0.1)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0.05, 0.02),
         camera=dict(distance=13.5, height=0.3)),
]
HERO = dict(pose=pose({"Root": (-6, 0, 36)}, sway(12)), focus=(0, -0.1, 0.03),
            camera=dict(distance=4.4, height=0.35), phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'fish', 'vertebrae': 12, 'ribs': 8, 'sections': 3}
