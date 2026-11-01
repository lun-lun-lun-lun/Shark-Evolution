"""Torpedo, "The Grinning Fish": the attack sub's torpedo, fired at XL to SP sharks.

PERSONALITY = "The Grinning Fish: a cocky, gleeful little hunter that can't wait to be fired"

Built overnight (2026-10-31) from the user's list, as an original design of a generic heavy torpedo: no
real model, no markings, no lettering. It's a projectile: dozens can be in flight, so it's cheap
(projectile class, 400 triangles) and ships a bone-free copy too.

- **Signature:** nose art, the one place a painted face belongs: a wide upturned grin that wraps under
  the nose from flank to flank, a zipper of white teeth on both lips, and on each side a round eye with
  its top cut flat by a lazy lid, its pupil glancing forward and down at the target. Cocky, not evil.
  The paint is flat decals laid on the nose's facets (kit.decal), so it costs no map space.
- **Body:** stubby and chunky (6 times as long as it's wide, where a real one is 13), dark grey with a
  sunny yellow warhead band behind the face, a rounded blunt nose and a short tapered tail.
- **Tail:** four small swept fins in an X hold a dark steel shroud, and inside it two brass propellers
  turn opposite ways (PropFront, PropBack); the hub's cone glows orange: the exhaust.

Surfaces (MATERIALS): painted steel body, fins and band, steel shroud and hub, brass propellers, flat
paint for the nose art. Glow: the exhaust cone.

Size: 7 studs long, 1.24 wide (1.9 across the fins). Axes: it faces -Y, +Z is up, its left side is +X,
1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import c_subs as kit  # noqa: E402
from studkit import geo  # noqa: E402

NAME = "torpedo"
OBJECT_NAME = "Torpedo"
CLASS = "projectile"
TEXTURE_SIZE = 256
SEED = 67
EXPORTS = [dict(suffix="_rigid")]

PALETTE = {
    "body": (74, 80, 92),          # dark gunmetal grey
    "nose": (78, 84, 96),          # the face's skin under the nose art: flat, no studs
    "band": (246, 194, 40),        # warhead yellow
    "fin": (88, 94, 106),
    "shroud": (52, 56, 64),
    "hub": (60, 64, 72),
    "exhaust": (255, 150, 56),
    "prop": (214, 164, 72),        # brass
    "mouth": (150, 30, 44),        # nose art: a dark red mouth
    "teeth": (246, 244, 236),
    "eye": (250, 248, 240),
    "pupil": (20, 18, 24),
    "eye_hi": (255, 255, 255),
}
PALETTE_PARTS = ["shroud", "hub", "exhaust", "prop", "mouth", "teeth", "eye", "pupil", "eye_hi", "fin", "nose"]
GLOW_PARTS = ["exhaust"]
GLOW_STRENGTH = 0.6

MATERIALS = {"body": "paint", "nose": "paint", "band": "paint", "fin": "paint", "shroud": "steel", "hub": "steel",
             "exhaust": "plastic", "prop": "brass", "mouth": "paint", "teeth": "paint", "eye": "paint",
             "pupil": "paint", "eye_hi": "paint"}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = {
    "body": dict(field=dict(_FIELD, chance=0.85), alpha=(0.7, 0.95), chance=0.4, max=1,
                 kinds={"x": 2, "slash": 1}),
    "band": dict(field=dict(_FIELD, fill=(0.3, 0.8), chance=0.8), alpha=(0.4, 0.7)),
}

BODY = {"Body": 1.0}
SIDES = 8

# ---------------------------------------------------------------- shape

STATIONS = [dict(y=y, w=r, h=r, zc=0.0) for y, r in (
    (-3.40, 0.26), (-3.12, 0.46), (-2.70, 0.58), (-2.15, 0.62), (-1.65, 0.62), (1.85, 0.62), (2.55, 0.44))]
YS = [st["y"] for st in STATIONS]
NOSE = (0.0, -3.52, 0.0)
PROP_Y = (2.92, 3.20)


def _body(mb):
    def part(i, j, pts):
        if j == -1:
            return "hub"
        return "nose" if i < 3 else ("band" if i == 3 else "body")

    rings, _ = kit.revolve(mb, STATIONS, SIDES, BODY, part, caps=(False, True), name="body")
    kit.cone_tip(mb, rings[0], NOSE, BODY, "nose", name="nose")
    return rings


# The grin on the left flank, in (y, angle) with the angle from +X up towards +Z; the right flank mirrors
# it (180 - angle). Convex, so decal can clip it: corner, upper lip, front, under the chin, lower lip.
MOUTH = [(-2.20, 10.0), (-3.30, -4.0), (-3.37, -40.0), (-3.37, -90.0), (-2.88, -90.0), (-2.45, -48.0)]
ARC = math.radians(1.0) * 0.56  # studs per degree round the nose, roughly


def _tooth(a, b, t0, t1, toward, depth):
    """A triangle on the lip from a to b (fractions t0..t1), its tip `depth` studs toward `toward`."""
    p0 = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
    p1 = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
    mid = ((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5)
    dy, da = toward[0] - mid[0], (toward[1] - mid[1]) * ARC
    n = math.hypot(dy, da) or 1.0
    tip = (mid[0] + dy / n * depth, mid[1] + da / n * depth / ARC)
    return [p0, p1, tip]


def _face(mb, rings):
    cy = sum(p[0] for p in MOUTH) / len(MOUTH)
    ca = sum(p[1] for p in MOUTH) / len(MOUTH)
    inner = (cy, ca)
    upper = [_tooth(MOUTH[0], MOUTH[1], t0, t0 + 0.17, (cy, -60.0), 0.20) for t0 in (0.10, 0.31, 0.52, 0.73)]
    lower = [_tooth(MOUTH[5], MOUTH[4], 0.08, 0.40, inner, 0.17), _tooth(MOUTH[5], MOUTH[4], 0.52, 0.86, inner, 0.17),
             _tooth(MOUTH[4], MOUTH[3], 0.20, 0.62, (-3.0, -55.0), 0.15)]
    eye = [(y, min(a, 53.0)) for y, a in kit.disc((-2.43, 43.0), 0.20, 18.5, n=8)]  # a lazy lid cuts its top
    pupil = [(y, min(a, 53.0)) for y, a in kit.disc((-2.51, 38.5), 0.10, 9.5, n=6)]
    shine = kit.disc((-2.56, 44.5), 0.035, 3.5, n=4, turn=45.0)
    for side in (1, -1):
        def m(poly):
            return [(y, a if side > 0 else 180.0 - a) for y, a in poly]
        kit.decal(mb, rings, YS, m(MOUTH), "mouth", BODY, lift=0.010)
        for t in upper + lower:
            kit.decal(mb, rings, YS, m(t), "teeth", BODY, lift=0.018)
        kit.decal(mb, rings, YS, m(eye), "eye", BODY, lift=0.010)
        kit.decal(mb, rings, YS, m(pupil), "pupil", BODY, lift=0.018)
        kit.decal(mb, rings, YS, m(shine), "eye_hi", BODY, lift=0.026)


def _tail(mb):
    for k in range(4):  # an X of small swept fins, holding the shroud
        phi = math.radians(45.0 + 90.0 * k)
        c, s = math.cos(phi), math.sin(phi)
        fin = [dict(s=0.0, le=(0.40 * c, 1.50, 0.40 * s), te=(0.36 * c, 2.60, 0.36 * s), t=0.10),
               dict(s=1.0, le=(0.98 * c, 2.18, 0.98 * s), te=(0.98 * c, 2.80, 0.98 * s), t=0.07)]
        geo.fin(mb, fin, lambda p, sp: BODY, parts=("fin", "fin"), tip_s=2.0, hint=(-s, 0.0, c),
                section="diamond", name="fin")
    kit.duct(mb, (0.0, 3.0, 0.0), 0.57, 0.71, 0.90, SIDES, BODY, "shroud", name="shroud")
    hub = [dict(y=2.50, w=0.30, h=0.30, zc=0.0), dict(y=3.38, w=0.24, h=0.24, zc=0.0)]
    rings, _ = kit.revolve(mb, hub, 6, BODY, lambda i, j, pts: "hub", caps=(False, False), name="hub")
    kit.cone_tip(mb, rings[-1], (0.0, 3.62, 0.0), BODY, "exhaust", name="exhaust")
    for y, bone, turn, ph in ((PROP_Y[0], "PropFront", 1.0, 0.0), (PROP_Y[1], "PropBack", -1.0, 60.0)):
        kit.propeller(mb, (0.0, y, 0.0), 3, 0.53, {bone: 1.0}, "prop", hub=0.26, root_chord=0.20,
                      mid_chord=0.24, tip_chord=0.20, pitch=34.0, thick=0.07, stations=2, section="diamond",
                      phase=ph, turn=turn, name="blade")


def build(mb):
    rings = _body(mb)
    _face(mb, rings)
    _tail(mb)


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -1.0, 0)),
    dict(name="Body", head=(0, 2.0, 0), tail=(0, -3.0, 0), parent="Root"),
    dict(name="PropFront", head=(0, PROP_Y[0], 0), tail=(0, PROP_Y[0] + 0.4, 0), parent="Body"),
    dict(name="PropBack", head=(0, PROP_Y[1], 0), tail=(0, PROP_Y[1] + 0.4, 0), parent="Body"),
]


def spin(deg):
    """Contra-rotating: the two props turn opposite ways."""
    return {"PropFront": (0, deg, 0), "PropBack": (0, -deg, 0)}


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=12.0, height=1.0, target=(0, 0, 0), lens=50, size=(800, 560), sun=3.4, ambient=0.9)
POSE_CAMERA = dict(distance=11.0, height=2.0, target=(0, 0, 0))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 40)}),
    ("PROPS SPIN", pose({"Root": (0, 0, 140)}, spin(40))),
    ("DIVE", {"Root": (25, 0, 50)}),
    ("FROM BELOW", {"Root": (-50, 0, 30)}),
]
DETAILS = [
    dict(label="NOSE ART", pose={"Root": (0, 0, 38)}, focus=(0, -2.8, 0), camera=dict(distance=4.2, height=0.6)),
    dict(label="GRIN FROM THE FRONT", pose={}, focus=(0, -3.0, -0.1), camera=dict(distance=4.0, height=0.3)),
    dict(label="UNDER THE CHIN", pose={"Root": (-35, 0, 30)}, focus=(0, -2.8, 0), camera=dict(distance=4.2, height=-0.8)),
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 0, 0), camera=dict(distance=10.0, height=0.3)),
    dict(label="SHROUD AND PROPS", pose={"Root": (0, 0, 150)}, focus=(0, 3.0, 0), camera=dict(distance=4.0, height=0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0, 0), camera=dict(distance=13.5, height=0.3)),
]
HERO = dict(pose=pose({"Root": (-6, 0, 36)}, spin(15)), focus=(0, -0.8, 0), camera=dict(distance=7.6, height=1.2),
            phone_px=(96, 48))
