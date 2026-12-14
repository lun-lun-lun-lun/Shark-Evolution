"""Tuna: the fast schooling prey that M and L sharks chase.

A stud-style yellowfin, built from what the fish looks like rather than a
photo: a deep torpedo with a pointed snout, a navy back over silver, tall
yellow sickle fins, a row of yellow finlets along the tail and a crescent tail.
The yellow fins and finlets are its signature, so they stay yellow in every
colour variant. It's an NPC (wiki/systems/food-chain.md).

Size (proposed, 2026-10-31): 3.1 studs long. Studs keep one size on every model
(user, 2026-10-30), and a 256² map can draw them at a readable size on a fish
up to about 3.5 studs long; bigger prey need shared stud tiles.

Axes: the fish faces -Y, +Z is up, and its left side is +X. 1 unit = 1 stud.
"""
from studkit import body, geo
from studkit import weights as W

NAME = "tuna"
OBJECT_NAME = "Tuna"
CLASS = "npc"
TEXTURE_SIZE = 256
SEED = 9
EXPORTS = [dict(suffix="_rigid")]

PALETTE = {
    "back": (0, 0, 120),  # deep navy, darker than the water
    "body": (255, 0, 180),  # magenta flank: silver vanished in the water
    "head": (255, 0, 180),
    "belly": (255, 215, 0),
    "fin": (255, 215, 0),  # yellow sickle fins and finlets: the signature
    "fin_tip": (255, 215, 0),
    "eye_white": (250, 248, 240),
    "eye_iris": (206, 156, 66),
    "eye_pupil": (20, 18, 26),
    "eye_hi": (246, 244, 236),
    "mouth": (72, 62, 74),
}
PALETTE_PARTS = ["eye_white", "eye_iris", "eye_pupil", "eye_hi", "mouth"]

# Only the back and flanks take a variant's tint: the yellow fins and white
# belly are what make it a tuna.
TINT_PARTS = ["back", "body", "head"]
TINTS = [
    ("BLUE", (92, 150, 255)),
    ("GREEN", (110, 210, 130)),
    ("PURPLE", (172, 132, 255)),
    ("PINK", (255, 142, 192)),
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

STATIONS = [  # a deep, round torpedo with a slim tail stock
    dict(y=-1.55, w=0.06, h=0.07, zc=0.00),
    dict(y=-1.30, w=0.18, h=0.22, zc=0.01),
    dict(y=-0.95, w=0.28, h=0.34, zc=0.02),
    dict(y=-0.40, w=0.32, h=0.40, zc=0.02),
    dict(y=0.25, w=0.26, h=0.31, zc=0.02),
    dict(y=0.80, w=0.11, h=0.12, zc=0.02),
    dict(y=1.05, w=0.06, h=0.07, zc=0.02),
]
BODY = body.Body(STATIONS, lambda st: body.fish_profile(st["w"], st["h"], st["zc"]))
HEAD_END = -1.0

SPINE = ["Body", "Tail", "Caudal"]
JOINTS = [-0.20, 0.92]

EYE_Y, EYE_Z, EYE_SIZE = -1.18, 0.07, 0.085
UP = (0.0, 0.0, 1.0)


def weights(p, *_):
    return W.chain(p[1], SPINE, JOINTS, blend=0.12)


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
    out = geo.norm(geo.add(n, (0.0, -0.14, 0.05)))
    return geo.sub(p, geo.mul(out, 0.03)), out


def _face(mb):
    for s in (1, -1):
        base, out = eye_frame(s)
        geo.eye(mb, base, out, UP, EYE_SIZE, {"Body": 1.0}, iris=0.70, pupil=0.44,
                base_depth=0.04, layer=0.006)
        p, n = BODY.surface_frame(-0.98, 0.0, side=s)
        mb.stamp("gill", p, n, length=0.36, width=0.03, depth=0.30, align="up", angle=-8 * s)
    geo.box(mb, (0.0, -1.545, -0.02), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.04, 0.012, 0.03),
            {"Body": 1.0}, "mouth", name="mouth")


def _mirror(stations, side):
    return [dict(st, le=(st["le"][0] * side, st["le"][1], st["le"][2]),
                 te=(st["te"][0] * side, st["te"][1], st["te"][2])) for st in stations]


DORSAL1 = [  # the small spiny first dorsal
    dict(s=0.00, le=(0, -0.55, 0.38), te=(0, -0.20, 0.38), t=0.05),
    dict(s=1.00, le=(0, -0.42, 0.56), te=(0, -0.20, 0.47), t=0.035),
]
DORSAL2 = [  # tall yellow sickle, swept back
    dict(s=0.00, le=(0, 0.00, 0.33), te=(0, 0.30, 0.28), t=0.05),
    dict(s=0.50, le=(0, 0.14, 0.62), te=(0, 0.34, 0.50), t=0.04),
    dict(s=1.00, le=(0, 0.34, 0.86), te=(0, 0.44, 0.80), t=0.03),
]
ANAL = [
    dict(s=0.00, le=(0, 0.05, -0.27), te=(0, 0.32, -0.22), t=0.05),
    dict(s=0.50, le=(0, 0.18, -0.55), te=(0, 0.36, -0.44), t=0.04),
    dict(s=1.00, le=(0, 0.36, -0.78), te=(0, 0.46, -0.72), t=0.03),
]
CAUDAL_UPPER = [  # a crescent: both lobes root inside the slim tail stock
    dict(s=0.00, le=(0, 0.92, 0.07), te=(0, 1.06, 0.04), t=0.055),
    dict(s=0.50, le=(0, 1.16, 0.32), te=(0, 1.32, 0.20), t=0.045),
    dict(s=1.00, le=(0, 1.40, 0.58), te=(0, 1.50, 0.50), t=0.035),
]
CAUDAL_LOWER = [
    dict(s=0.00, le=(0, 0.92, -0.03), te=(0, 1.06, 0.00), t=0.055),
    dict(s=0.50, le=(0, 1.16, -0.28), te=(0, 1.32, -0.16), t=0.045),
    dict(s=1.00, le=(0, 1.40, -0.54), te=(0, 1.50, -0.46), t=0.035),
]
PECTORAL = [  # long, swept-back sickles; left side, mirrored for the right
    dict(s=0.00, le=(0.22, -0.70, 0.00), te=(0.22, -0.52, -0.08), t=0.045),
    dict(s=1.00, le=(0.44, 0.02, -0.10), te=(0.40, 0.12, -0.16), t=0.03),
]
# The row of small yellow finlets between the sickle fins and the tail: (y, z
# at the body's edge, +1 above or -1 below).
FINLETS = [(0.50, 0.24, 1), (0.63, 0.19, 1), (0.75, 0.155, 1),
           (0.50, -0.20, -1), (0.63, -0.155, -1), (0.75, -0.115, -1)]


def _finlet(mb, y, z, up):
    """A small triangular wedge standing on the body's edge."""
    t = 0.02
    base = [(-t, y, z - 0.03 * up), (-t, y + 0.10, z - 0.03 * up), (-t, y + 0.08, z + 0.08 * up)]
    geo.prism(mb, base, (2 * t, 0, 0), weights, "fin", name="finlet")


def _fins(mb):
    fin_w = lambda p, s: weights(p)  # noqa: E731
    geo.fin(mb, DORSAL1, fin_w, hint=(1, 0, 0), tip_s=1.0, name="dorsal")
    geo.fin(mb, DORSAL2, fin_w, hint=(1, 0, 0), tip_s=0.5, name="dorsal")
    geo.fin(mb, ANAL, fin_w, hint=(1, 0, 0), tip_s=0.5, name="anal")
    geo.fin(mb, CAUDAL_UPPER, fin_w, hint=(1, 0, 0), tip_s=0.5, root_cap=True, name="caudal")
    geo.fin(mb, CAUDAL_LOWER, fin_w, hint=(1, 0, 0), tip_s=0.5, root_cap=True, name="caudal")
    for s in (1, -1):
        geo.fin(mb, _mirror(PECTORAL, s), fin_w, hint=(0.3 * s, 0, 1), tip_s=1.0, name="pectoral")
    for y, z, up in FINLETS:
        _finlet(mb, y, z, up)


def build(mb):
    _body(mb)
    _face(mb)
    _fins(mb)


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -0.4, 0)),
    dict(name="Body", head=(0, -0.20, 0.02), tail=(0, -1.55, 0.0), parent="Root"),
    dict(name="Tail", head=(0, -0.20, 0.02), tail=(0, 0.92, 0.02), parent="Root"),
    dict(name="Caudal", head=(0, 0.92, 0.02), tail=(0, 1.50, 0.02), parent="Tail"),
]


def sway(deg):
    # Tuna swim stiff-bodied: most of the motion is in the tail.
    return {"Body": (0, 0, -0.15 * deg), "Tail": (0, 0, 0.45 * deg), "Caudal": (0, 0, deg)}


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=8.0, height=0.6, target=(0, 0, 0.03), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=0.6, height=8.4, target=(0, 0.0, 0))
POSE_TESTS = [
    ("STRAIGHT", {}),
    ("SWAY LEFT", sway(24)),
    ("SWAY RIGHT", sway(-24)),
    ("HARD TURN", pose(sway(32), {"Body": (0, 0, -12)})),
]
DETAILS = [
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, -0.05, 0.03), camera=dict(distance=7.6, height=0.3)),
    dict(label="3/4 FRONT", pose={"Root": (-4, 0, 38)}, focus=(0, -0.4, 0.05), camera=dict(distance=5.8, height=0.4)),
    dict(label="FRONT", pose={}, focus=(0, -1.0, 0.05), camera=dict(distance=4.2, height=0.3)),
    dict(label="TOP", pose={}, focus=(0, 0.0, 0.0), camera=dict(distance=0.5, height=7.6)),
    dict(label="TAIL AND FINLETS", pose={"Root": (0, 0, -64)}, focus=(0, 0.85, 0.03),
         camera=dict(distance=3.0, height=0.3)),
    dict(label="EYE", pose={"Root": (0, 0, -70)}, focus=(0, -1.18, 0.07), camera=dict(distance=2.0, height=0.1)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, -0.05, 0.03),
         camera=dict(distance=13.5, height=0.3)),
]
HERO = dict(pose=pose({"Root": (-6, 0, 36)}, sway(10)), focus=(0, -0.2, 0.05),
            camera=dict(distance=6.4, height=0.5), phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'fish', 'flesh': 'tuna', 'vertebrae': 10, 'ribs': 4}
