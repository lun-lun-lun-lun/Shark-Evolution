"""Squid: quick S to M prey that escapes in an ink cloud.

A stud-style squid, built from what the animal looks like rather than a photo:
a long tapering mantle with arrow fins at the tip, a head with big eyes, eight
arms and two long tentacles with clubs. It's an NPC (wiki/systems/food-chain.md);
the ink cloud is a game effect, not part of the model.

Rig (creatures.md, "Other release creatures"): each arm is one segment whose
base rides Arms1 and whose tip rides Arms2, so two bone moves curl all eight;
the fins and tentacles have a bone each.

Size (proposed, 2026-10-31): 3.5 studs from tentacle clubs to mantle tip.
Axes: the arms point to -Y, the mantle tip to +Y, +Z is up. 1 unit = 1 stud.
"""
import math

from studkit import body, geo

NAME = "squid"
OBJECT_NAME = "Squid"
CLASS = "npc"
TEXTURE_SIZE = 256
SEED = 41
EXPORTS = [dict(suffix="_rigid")]

PALETTE = {
    "mantle": (255, 0, 0),  # pure red, well off skin tones
    "head": (255, 0, 0),
    "under": (255, 215, 0),
    "fin": (255, 120, 0),
    "fin_tip": (255, 120, 0),
    "arm": (255, 70, 0),
    "club": (215, 0, 50),
    "eye_white": (250, 248, 240),
    "eye_pupil": (20, 18, 30),
    "eye_hi": (246, 244, 236),
}
PALETTE_PARTS = ["arm", "club", "eye_white", "eye_pupil", "eye_hi"]

TINT_PARTS = ["mantle", "head", "fin", "fin_tip", "arm", "club"]
TINTS = [
    ("BLUE", (110, 170, 255)),
    ("GREEN", (130, 220, 140)),
    ("PURPLE", (180, 140, 255)),
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = {
    "mantle": dict(field=dict(_FIELD, chance=1.0), alpha=(0.55, 0.85)),
    "under": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.6), alpha=(0.30, 0.55)),
    "fin": dict(field=dict(_FIELD, size=0.11, chance=0.8), alpha=(0.55, 0.85)),
}

BODY_W = {"Body": 1.0}

# ---------------------------------------------------------------- body

STATIONS = [  # head at the front, then the long mantle tapering to a point
    dict(y=-0.62, w=0.20, h=0.18, zc=0.00),
    dict(y=-0.40, w=0.27, h=0.24, zc=0.00),
    dict(y=-0.15, w=0.24, h=0.22, zc=0.01),
    dict(y=0.55, w=0.26, h=0.26, zc=0.02),
    dict(y=1.25, w=0.16, h=0.16, zc=0.02),
    dict(y=1.70, w=0.04, h=0.04, zc=0.02),
]
BODY = body.Body(STATIONS, lambda st: body.round_profile(st["w"], st["h"], st["zc"]))
HEAD_END = -0.20

EYE_Y, EYE_Z, EYE_SIZE = -0.40, 0.05, 0.12
UP = (0.0, 0.0, 1.0)


def _mantle(mb):
    rings = [body.ring_from_half(body.round_profile(s["w"], s["h"], s["zc"]), s["y"]) for s in STATIONS]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return "head"
        kind, k = body.ring_edge(j, n_half)
        if kind == "bottom" or (kind == "side" and body.ROUND_SEGMENT_PARTS[k] == "belly"):
            return "under"
        return "head" if geo.centroid(pts)[1] < HEAD_END else "mantle"

    geo.loft(mb, rings, lambda p, i: BODY_W, part, name="mantle")


def _eyes(mb):
    for s in (1, -1):
        p, n = BODY.surface_frame(EYE_Y, EYE_Z, side=s)
        out = geo.norm(geo.add(n, (0.0, -0.12, 0.05)))
        geo.eye(mb, geo.sub(p, geo.mul(out, 0.03)), out, UP, EYE_SIZE, BODY_W,
                parts=("eye_white", None, "eye_pupil", "eye_hi"), pupil=0.50, base_depth=0.04, layer=0.006)


def _mirror(stations, side):
    return [dict(st, le=(st["le"][0] * side, st["le"][1], st["le"][2]),
                 te=(st["te"][0] * side, st["te"][1], st["te"][2])) for st in stations]


FIN = [  # an arrow fin near the mantle tip, lying flat; left side, mirrored for the right
    dict(s=0.00, le=(0.10, 0.90, 0.02), te=(0.06, 1.62, 0.02), t=0.04),
    dict(s=1.00, le=(0.50, 1.22, 0.02), te=(0.42, 1.50, 0.02), t=0.03),
]


def _fins(mb):
    for s in (1, -1):
        geo.fin(mb, _mirror(FIN, s), lambda p, sp: BODY_W if sp < 0.2 else {"Fins": 1.0}, hint=(0, 0, 1),
                tip_s=2.0, name="fin")


def _arms(mb):
    """Eight arms round the mouth, each one segment: base on Arms1, tip on Arms2."""
    for k in range(8):
        a = math.radians(22.5 + 45.0 * k)
        bx, bz = 0.13 * math.cos(a), 0.11 * math.sin(a)
        base, tip = (bx, -0.60, bz), (bx * 2.4, -1.40, bz * 2.4)
        geo.limb(mb, [base, tip], (0.055, 0.016), lambda p, i, b=base: {"Arms1": 1.0}
                 if geo.length(geo.sub(p, b)) < 0.2 else {"Arms2": 1.0}, "arm", overlap=0.04, name="arm")
    for s in (1, -1):
        joints = [(0.06 * s, -0.60, -0.04), (0.10 * s, -1.30, -0.10), (0.08 * s, -1.84, -0.06)]
        geo.limb(mb, joints, (0.036, 0.03, 0.02), lambda p, i: BODY_W if i == 0 and p[1] > -0.7
                 else {"Tentacles": 1.0}, "arm", overlap=0.03, name="tentacle")
        geo.box(mb, (0.08 * s, -1.86, -0.06), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.05, 0.04, 0.09),
                {"Tentacles": 1.0}, "club", name="club")


def build(mb):
    _mantle(mb)
    _eyes(mb)
    _fins(mb)
    _arms(mb)


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -0.3, 0)),
    dict(name="Body", head=(0, 0.2, 0.0), tail=(0, -0.6, 0.0), parent="Root"),
    dict(name="Fins", head=(0, 1.2, 0.02), tail=(0, 1.6, 0.02), parent="Body"),
    dict(name="Arms1", head=(0, -0.60, 0.0), tail=(0, -1.0, 0.0), parent="Body"),
    dict(name="Arms2", head=(0, -1.00, 0.0), tail=(0, -1.4, 0.0), parent="Arms1"),
    dict(name="Tentacles", head=(0, -0.60, -0.05), tail=(0, -1.85, -0.06), parent="Body"),
]


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=7.0, height=1.2, target=(0, 0, 0.0), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=6.2, height=1.6, target=(0, 0, 0.0))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, -60)}),
    ("ARMS CURL", pose({"Root": (0, 0, -60)}, {"Arms2": (40, 0, 0)})),
    ("FINS FLAP", pose({"Root": (0, 0, -60)}, {"Fins": (0, 24, 0)})),
    ("TENTACLES STRIKE", pose({"Root": (0, 0, -60)}, {"Tentacles": (-20, 0, 0), "Arms2": (-15, 0, 0)})),
]
DETAILS = [
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 0.0, 0.0), camera=dict(distance=6.4, height=0.3)),
    dict(label="3/4 FRONT", pose={"Root": (-6, 0, 40)}, focus=(0, -0.4, 0.0), camera=dict(distance=5.0, height=0.6)),
    dict(label="FRONT", pose={}, focus=(0, -0.8, 0.0), camera=dict(distance=3.2, height=0.4)),
    dict(label="TOP", pose={}, focus=(0, 0.0, 0.0), camera=dict(distance=0.4, height=6.4)),
    dict(label="HEAD AND ARMS", pose={"Root": (0, 0, -55)}, focus=(0, -0.8, 0.0), camera=dict(distance=2.6, height=0.4)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0.0, 0.0), camera=dict(distance=13.5, height=0.3)),
]
HERO = dict(pose=pose({"Root": (-6, 0, 40)}, {"Arms2": (12, 0, 0)}), focus=(0, -0.3, 0.0),
            camera=dict(distance=5.4, height=0.7), phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'squid', 'sections': 6}
