"""Seagull: "The Chip Thief", prey from S that floats on the swell and steals from everyone.

Built overnight from the user's list (2026-10-31), from what a herring gull looks like rather than a photo.
A cocky, greedy scavenger: it floats on the surface with its chest puffed out and its big head held high,
squints at you sideways with one brow cocked, and squawks with its chunky bill wide open.

- Signature: the chunky yellow bill with the red spot on the lower bill (a real herring gull's gonys spot,
  which its chicks peck to beg), on a big white head: the head, bill and chest are all pushed past the
  real bird (style.md, "Silhouettes").
- Face: a beady pale-yellow eye ringed in orange-red (a real gull's orbital ring), narrowed in a sly squint
  by orange-red lids, the near (right) brow cocked high, the far one low and sly; one glint.
- Wings: long and narrow, pale grey with black tips and a white "mirror" spot near each tip. At rest they're
  folded, the way a gull floats, so the bone-free copy for the anchored pool is the floating gull; the
  FLYING poses open them on two bones a side (WingL/WingL2), worked out from the folded rest by rotations
  (sea_life kit), so the open wing comes out flat, swept and level.
- Colours from the real bird: white head and underparts, pale silver-grey back and wings, black tips with
  white mirrors, a yellow bill with a red spot, pink legs and webbed feet.
- Surfaces (MATERIALS): matte feather on the plumage, shell on the bill, skin on the legs and feet, gloss on
  the eyes.

Rig: Root, Body, Head, Bill (the lower bill, for the squawk), WingL/WingL2, WingR/WingR2, Tail, LegL, LegR.
Poses: floating (rest), flying (flap up, flap down, glide) and squawking.

Size (brief, 2026-10-31): 2.4 studs from bill tip to tail tip, 5.3 across the open wings. An NPC: one mesh,
a 256 map, a bone-free copy for the anchored pool, and colour variants as tints of one map (a brown
juvenile, a storm-grey, and the metal golden prey). Axes: it faces -Y, +Z is up, its left side is +X.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

from studkit import body, geo  # noqa: E402
from studkit.shark import brow as shaped_brow  # noqa: E402
import sea_life as SL  # noqa: E402

NAME = "seagull"
OBJECT_NAME = "Seagull"
PERSONALITY = ("The Chip Thief (trickster): cocky and greedy, chest puffed and head high, a beady pale eye in a sly "
               "squint under one cocked brow, a chunky bill that squawks wide open")
CLASS = "npc"
TEXTURE_SIZE = 256
TRI_BUDGET = 800  # the brief allows a gull up to 800: two-bone wings, a bill that opens and a squinting face
SEED = 211
EXPORTS = [dict(suffix="_rigid")]

PALETTE = {
    "head": (246, 246, 242),      # white
    "body": (242, 243, 240),      # white underparts
    "mantle": (170, 180, 194),    # pale silver-grey back
    "wing": (176, 186, 200),
    "wing_under": (226, 230, 236),  # the underwing is near white
    "wing_tip": (38, 40, 46),     # black wingtips
    "mirror": (244, 245, 246),    # the white spot near each tip
    "tail": (240, 241, 240),
    "bill": (246, 194, 50),       # chunky yellow bill
    "bill_red": (218, 50, 40),    # the red spot on the lower bill
    "mouth": (200, 82, 78),       # inside the bill
    "eye_ring": (226, 90, 46),    # the orange-red ring round the eye
    "lid": (214, 84, 44),         # the lids are the ring's skin
    "eye_white": (248, 236, 150), # the beady pale-yellow eye
    "eye_pupil": (18, 16, 20),
    "eye_hi": (255, 255, 255),
    "brow": (112, 120, 134),      # grey brows, so they read on the white head
    "foot": (232, 152, 136),      # pink legs and webbed feet
}
PALETTE_PARTS = ["bill", "mirror", "bill_red", "mouth", "eye_ring", "lid", "eye_white", "eye_pupil", "eye_hi", "brow", "foot"]

MATERIALS = {
    "head": "feather", "body": "feather", "mantle": "feather", "wing": "feather", "wing_under": "feather",
    "wing_tip": "feather",
    "mirror": "feather", "tail": "feather", "brow": "feather",
    "bill": "shell", "bill_red": "shell", "mouth": "skin", "foot": "skin", "lid": "skin", "eye_ring": "skin",
    "eye_white": "gloss", "eye_pupil": "gloss", "eye_hi": "gloss",
}

# Variants are tints of the plumage: real juvenile gulls are mottled brown, so a brown tint reads as one.
TINT_PARTS = ["head", "body", "mantle", "wing", "wing_under", "wing_tip", "tail"]
TINTS = [
    ("JUVENILE", (196, 164, 126)),
    ("STORM", (150, 170, 205)),
    ("SUNSET", (255, 196, 160)),
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
STAMPS = {
    "mantle": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "wing": dict(field=dict(_FIELD, chance=0.9), alpha=_SOLID),
    "wing_under": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.6), alpha=_FAINT),
    "wing_tip": dict(field=dict(_FIELD, chance=0.9), alpha=(0.7, 0.95)),  # dark: stronger studs
    "body": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.6), alpha=_FAINT),
    "head": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.45), alpha=_FAINT),
    "tail": dict(field=dict(_FIELD, fill=(0.3, 0.8), chance=0.7), alpha=_FAINT),
}

UP = (0.0, 0.0, 1.0)
BODY_W, HEAD_W = {"Body": 1.0}, {"Head": 1.0}

# ---------------------------------------------------------------- body and head

# (y, half width, half height, centre z): a puffed chest pushed forward and down, slimming fast behind the
# shoulders so the folded wings lie on it.
BODY_ST = [
    dict(y=-0.82, w=0.05, h=0.05, zc=0.20),   # a point under the chin: no cap needed
    dict(y=-0.66, w=0.32, h=0.38, zc=0.06),   # the puffed chest, pushed out under the chin
    dict(y=-0.34, w=0.40, h=0.47, zc=0.00),   # deepest
    dict(y=0.08, w=0.29, h=0.35, zc=0.06),
    dict(y=0.76, w=0.09, h=0.10, zc=0.20),    # the rump, under the folded wings
]
BODY = body.Body(BODY_ST, lambda st: SL.bird_profile(st["w"], st["h"], st["zc"]))

HEAD_ST = [  # a big round head held high on a short neck
    dict(y=-0.36, w=0.16, h=0.16, zc=0.40),   # the neck, inside the body
    dict(y=-0.48, w=0.30, h=0.30, zc=0.49),
    dict(y=-0.70, w=0.35, h=0.34, zc=0.54),   # widest
    dict(y=-0.90, w=0.28, h=0.28, zc=0.54),
    dict(y=-1.02, w=0.15, h=0.16, zc=0.52),   # the face's front, where the bill starts
]
HEAD = body.Body(HEAD_ST, lambda st: SL.bird_profile(st["w"], st["h"], st["zc"]))


def _loft(mb, stations, weights, part_of, caps=(True, True), name="body"):
    rings = [body.ring_from_half(SL.bird_profile(s["w"], s["h"], s["zc"]), s["y"]) for s in stations]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return part_of("cap", -1)
        kind, k = body.ring_edge(j, n_half)
        return part_of(kind, k)

    geo.loft(mb, rings, lambda p, i: weights, part, caps=caps, name=name)


def _body(mb):
    _loft(mb, BODY_ST, BODY_W, lambda kind, k: "mantle" if kind == "top" or k == 0 else "body", caps=(False, True))
    _loft(mb, HEAD_ST, HEAD_W, lambda kind, k: "head", caps=(False, True), name="head")


# ---------------------------------------------------------------- bill

# (y, half width, top z, bottom z): chunky, with a hooked tip that hangs over the lower bill.
BILL_UP = [(-0.96, 0.115, 0.645, 0.445), (-1.24, 0.078, 0.585, 0.452), (-1.40, 0.034, 0.485, 0.385)]
BILL_LO = [(-0.94, 0.105, 0.445, 0.335), (-1.18, 0.080, 0.448, 0.300), (-1.33, 0.044, 0.444, 0.400)]
HINGE = (0.0, -0.95, 0.445)  # the lower bill's hinge, at the corner of the mouth


def _beak(mb, stations, weights, part_of, name):
    rings = [body.ring_from_half(SL.beak_profile(w, top, bottom), y) for y, w, top, bottom in stations]

    def part(i, j, pts):
        if j == -1:
            return "bill"
        kind, k = body.ring_edge(j, 4)
        return part_of(i, kind, k)

    geo.loft(mb, rings, lambda p, i: weights, part, caps=(False, True), name=name)


def _bill(mb):
    # The upper bill's underside is the inside of the mouth.
    _beak(mb, BILL_UP, HEAD_W, lambda i, kind, k: "mouth" if kind == "bottom" else "bill", "bill")
    # The lower bill: its top is the mouth, and its last stretch carries the red spot low on its sides.
    _beak(mb, BILL_LO, {"Bill": 1.0},
          lambda i, kind, k: "mouth" if kind == "top" else ("bill_red" if i == 1 and (kind == "bottom" or k >= 1)
                                                            else "bill"), "bill")


# ---------------------------------------------------------------- face

EYE_Y, EYE_Z, EYE_SIZE = -0.80, 0.645, 0.074
EYE_TURN = (-0.30, 0.04)
LIDS = (0.38, 16.0), (0.0, 0.0)  # (cover, tilt): a sly squint, the upper lid sloping down toward the bill
LOOK = 0.08                       # the pupil glances forward: eyeing your chips
SPOTS = ((0.22, 0.24, 0.15),)     # one glint: a trickster, not a sweetie


def eye_frame(side):
    p, n = HEAD.surface_frame(EYE_Y, EYE_Z, side=side)
    out = geo.norm(geo.add(n, (0.0, EYE_TURN[0], EYE_TURN[1])))
    return geo.sub(p, geo.mul(out, 0.03)), out


def _face(mb):
    for s in (1, -1):
        base, out = eye_frame(s)
        v = geo.norm(geo.sub(UP, geo.mul(out, geo.dot(UP, out))))
        u = geo.cross(v, out)
        fsign = 1.0 if u[1] < 0 else -1.0  # +1 where the eye's u axis points forward
        look = (LOOK * fsign, 0.0)
        lids = [(LIDS[0][0], LIDS[0][1], True), (LIDS[1][0], LIDS[1][1], False)]
        fr = geo.eye(mb, base, out, UP, EYE_SIZE, HEAD_W, parts=("eye_ring", "eye_white", "eye_pupil", "eye_hi"),
                     iris=0.76, pupil=0.27, look=look, highlights=SL.glints(SPOTS, look, lids, 0.76, fsign),
                     base_depth=0.035, layer=0.006, chamfer=0.5)
        for cover, tilt, upper in lids:
            SL.resting_lid(mb, base, fr, EYE_SIZE, cover, tilt, upper, fsign, HEAD_W, chamfer=0.5, depth=0.04)
        _brow(mb, s)


def _brow(mb, side):
    """Grey brows on the white head. The near (right, -X) one is cocked: high and arched, its front end
    lower; the far one sits low and slopes down toward the bill, sly."""
    cocked = side < 0
    lift = 0.075 if cocked else 0.030
    tilt = -14.0 if cocked else -24.0  # degrees: the front end lower on both, more on the sly one
    p, n = HEAD.surface_frame(EYE_Y + 0.01, EYE_Z + EYE_SIZE + lift, side=side)
    d = (0.0, -math.cos(math.radians(tilt)), math.sin(math.radians(tilt)))
    d = geo.norm(geo.sub(d, geo.mul(n, geo.dot(d, n))))
    half = (0.105, 0.026, 0.022)
    c = geo.add(p, geo.mul(n, half[2] - 0.012))
    if cocked:
        shaped_brow(mb, c, n, d, half, HEAD_W, curve=0.30, taper=0.8, sink=0.012, segments=2,
                    surface=lambda q: HEAD.surface_frame(q[1], q[2], side=side))
    else:
        geo.box(mb, c, (d, geo.cross(n, d), n), half, HEAD_W, "brow", name="brow")


# ---------------------------------------------------------------- wings

# Designed open, as in flight (left wing, +X), then folded for the rest pose by turning the arm about the
# shoulder and the hand about the wrist (sea_life.turn); the FLYING poses turn them back.
SHOULDER = (0.36, 0.04, 0.31)
WRIST = (0.98, -0.02, 0.37)
TIP = (2.62, 0.38, 0.30)
ARM = [  # the inner wing: its root runs into the body
    dict(s=0.0, le=(0.26, -0.24, 0.32), te=(0.26, 0.33, 0.30), t=0.08),
    dict(s=1.0, le=(1.00, -0.27, 0.38), te=(1.00, 0.22, 0.36), t=0.07),
]
HAND = [  # the outer wing, long and narrow, black from the middle out
    dict(s=0.00, le=(0.95, -0.27, 0.38), te=(0.95, 0.22, 0.36), t=0.07),
    dict(s=0.48, le=(1.76, -0.16, 0.35), te=(1.76, 0.22, 0.34), t=0.056),
    dict(s=1.00, le=(2.62, 0.32, 0.30), te=(2.59, 0.44, 0.30), t=0.04),
]
MIRROR = ((2.22, 0.20, 0.33), (0.13, 0.08, 0.030))  # the white spot near the tip: centre, half sizes

# How the wings lie folded (left side): the arm reaches forward along the chest, the hand lies back over
# the flank and back like a roof, its tip crossing over the tail.
ARM_FOLD = ((-0.05, -0.95, -0.30), (1.0, 0.0, 0.25))     # (span direction, which way its face looks)
HAND_FOLD = ((-0.215, 0.965, 0.16), (0.85, 0.0, 0.53))


def _m(v, side):
    return (v[0] * side, v[1], v[2])


def wing_frames(side):
    """(shoulder, folded wrist, arm turn, hand turn) for side +1 (left) or -1: the turns take the open
    wing's parts to their folded rest."""
    sh, wr, tip = _m(SHOULDER, side), _m(WRIST, side), _m(TIP, side)
    arm = SL.turn(geo.sub(wr, sh), UP, _m(ARM_FOLD[0], side), _m(ARM_FOLD[1], side))
    hand = SL.turn(geo.sub(tip, wr), UP, _m(HAND_FOLD[0], side), _m(HAND_FOLD[1], side))
    return sh, SL.about(wr, sh, arm), arm, hand


def _underwing(mb, f0):
    """Faces built since f0 that face down in flight are the underwing: near white, as a gull's is."""
    for fi in range(f0, len(mb.faces)):
        if mb.parts[fi] == "wing" and geo.newell([mb.verts[i] for i in mb.faces[fi]])[2] < -0.5:
            mb.parts[fi] = "wing_under"


def _wings(mb):
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        sh, wrist_f, arm, hand = wing_frames(s)
        k, f0 = SL.mark(mb), len(mb.faces)
        geo.fin(mb, [dict(st, le=_m(st["le"], s), te=_m(st["te"], s)) for st in ARM], lambda p, sp: {"Wing" + L: 1.0},
                parts=("wing", "wing"), hint=UP, root_cap=True, name="wing")
        _underwing(mb, f0)
        SL.moved(mb, k, sh, arm)
        k, f0 = SL.mark(mb), len(mb.faces)
        geo.fin(mb, [dict(st, le=_m(st["le"], s), te=_m(st["te"], s)) for st in HAND],
                lambda p, sp: {"Wing" + L + "2": 1.0}, parts=("wing", "wing_tip"), tip_s=0.48, hint=UP,
                root_cap=True, name="wing")
        _underwing(mb, f0)
        (cx, cy, cz), half = MIRROR
        geo.box(mb, (cx * s, cy, cz), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), half, {"Wing" + L + "2": 1.0}, "mirror",
                name="wing")
        SL.moved(mb, k, _m(WRIST, s), hand, to=wrist_f)


# ---------------------------------------------------------------- tail and legs

TAIL = [  # a square white fan, rooted inside the rump
    dict(s=0.0, le=(-0.10, 0.60, 0.21), te=(0.10, 0.60, 0.21), t=0.07),
    dict(s=1.0, le=(-0.21, 1.08, 0.25), te=(0.21, 1.08, 0.25), t=0.04),
]
HIP, ANKLE = (0.13, 0.04, -0.28), (0.15, 0.08, -0.54)


def _tail_legs(mb):
    geo.fin(mb, TAIL, lambda p, s: {"Tail": 1.0}, parts=("tail", "tail"), hint=UP, root_cap=False, name="tail")
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        w = {"Leg" + L: 1.0}
        geo.limb(mb, [_m(HIP, s), _m(ANKLE, s)], (0.045, 0.032), w, "foot", overlap=0.02, name="leg")
        ax, ay, az = _m(ANKLE, s)
        web = [dict(s=0.0, le=(ax - 0.04, ay + 0.02, az - 0.02), te=(ax + 0.04, ay + 0.02, az - 0.02), t=0.03),
               dict(s=1.0, le=(ax - 0.13, ay - 0.24, az - 0.05), te=(ax + 0.13, ay - 0.24, az - 0.05), t=0.02)]
        geo.fin(mb, web, lambda p, sp: w, parts=("foot", "foot"), hint=UP, section="diamond", root_cap=True,
                name="foot")


def build(mb):
    _body(mb)
    _bill(mb)
    _face(mb)
    _wings(mb)
    _tail_legs(mb)


# ---------------------------------------------------------------- rig

def _bones():
    out = [
        dict(name="Root", head=(0, 0, 0), tail=(0, -0.4, 0)),
        dict(name="Body", head=(0, 0.10, 0.10), tail=(0, -0.60, 0.10), parent="Root"),
        dict(name="Head", head=(0, -0.42, 0.40), tail=(0, -0.96, 0.56), parent="Body"),
        dict(name="Bill", head=HINGE, tail=(0, -1.33, 0.40), parent="Head"),
        dict(name="Tail", head=(0, 0.62, 0.21), tail=(0, 1.08, 0.25), parent="Body"),
    ]
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        sh, wrist_f, arm, hand = wing_frames(s)
        tip_f = SL.about(_m(TIP, s), _m(WRIST, s), hand, to=wrist_f)
        out += [dict(name="Wing" + L, head=sh, tail=wrist_f, parent="Body"),
                dict(name="Wing" + L + "2", head=wrist_f, tail=tip_f, parent="Wing" + L),
                dict(name="Leg" + L, head=_m(HIP, s), tail=_m(ANKLE, s), parent="Body")]
    return out


BONES = _bones()


def fly(flap=0.0, bend=0.0, sweep=0.0, legs=70.0):
    """The wings open into flight: flap tips them up (+) or down (-) at the shoulder, bend droops the hand
    at the wrist (+, a gull's M), sweep swings the hand back (+). Legs tuck back under the tail."""
    out = {}
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        _sh, _wf, arm, hand = wing_frames(s)
        lift = SL.rot((0, 1, 0), -flap * s)
        droop = SL.mmul(SL.rot((0, 1, 0), bend * s), SL.rot((0, 0, 1), sweep * s))
        out["Wing" + L] = SL.axes(SL.mmul(lift, SL.mT(arm)))
        out["Wing" + L + "2"] = SL.axes(SL.mmul(arm, SL.mmul(droop, SL.mT(hand))))
        out["Leg" + L] = (legs, 0, 0)
    return out


def hunch(deg=10.0):
    """Folded wings held a little off the back, as a gull does when it calls."""
    return {"WingL": SL.axes(SL.rot((0, 1, 0), -deg)), "WingR": SL.axes(SL.rot((0, 1, 0), deg))}


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


SQUAWK = pose({"Head": (-24, 0, 0), "Bill": (38, 0, 0), "Tail": (8, 0, 0)}, hunch(12))

# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=8.0, height=1.0, target=(0, -0.1, 0.25), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=8.6, height=2.4, target=(0, 0.0, 0.25))
POSE_TESTS = [
    ("FLOATING", {"Root": (0, 0, 32)}),
    ("FLYING, FLAP UP", pose({"Root": (-4, 0, 28)}, fly(flap=28, bend=-8))),
    ("FLYING, FLAP DOWN", pose({"Root": (-4, 0, 28)}, fly(flap=-26, bend=14))),
    ("GLIDE, GULL M", pose({"Root": (-4, 0, 28)}, fly(flap=10, bend=16, sweep=8))),
    ("SQUAWK", pose({"Root": (0, 0, 32)}, SQUAWK)),
    ("LOOKING ROUND", pose({"Root": (0, 0, 32)}, {"Head": (0, 0, -40)})),
]
DETAILS = [
    dict(label="SIDE, FLOATING", pose={"Root": (0, 0, -90)}, focus=(0, -0.1, 0.25), camera=dict(distance=6.6, height=0.4)),
    dict(label="FACE", pose={"Root": (0, 0, 58)}, focus=(0, -0.95, 0.56), camera=dict(distance=2.6, height=0.25)),
    dict(label="SQUAWK", pose=pose({"Root": (0, 0, 60)}, SQUAWK), focus=(0, -0.95, 0.66),
         camera=dict(distance=3.0, height=0.3)),
    dict(label="FRONT", pose={}, focus=(0, -0.6, 0.30), camera=dict(distance=5.2, height=0.6)),
    dict(label="FOLDED WINGS, ABOVE", pose={"Root": (0, 0, 180)}, focus=(0, 0.2, 0.2),
         camera=dict(distance=2.8, height=5.0)),
    dict(label="FLYING, BELOW", pose=pose({"Root": (0, 0, 20)}, fly(flap=6)), focus=(0, 0.0, 0.2),
         camera=dict(distance=5.0, height=-5.4)),
    dict(label="FLYING, TOP", pose=fly(flap=0), focus=(0, 0.0, 0.2), camera=dict(distance=0.6, height=8.4)),
    dict(label="TAIL AND FEET", pose={"Root": (0, 0, 150)}, focus=(0, 0.6, 0.0), camera=dict(distance=3.2, height=0.6)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0.0, 0.2), camera=dict(distance=13.5, height=0.3)),
]
HERO = dict(pose=pose({"Root": (-10, 0, 30)}, fly(flap=16, bend=12, sweep=4), {"Head": (-6, 0, -10)}),
            focus=(0, -0.1, 0.3), camera=dict(distance=8.6, height=5.4), phone_px=(96, 48))
# The follow camera: a shark looking up at a gull from behind and below it.
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, fly(flap=10, bend=10)), focus=(0, 0.0, 0.2),
              camera=dict(distance=7.0, height=-3.0))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'bird', 'sections': 4}
