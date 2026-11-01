"""Missile, "The Screamer": fired at SP to H sharks from ships, jets and the big sub.

PERSONALITY = "The Screamer: a furious, single-minded rocket that yells all the way to its target"

Built overnight (2026-10-31) from the user's list, as an original design of a generic rocket-powered
missile: no real model, no markings, no lettering. It's a projectile: dozens can be in flight, so it's
cheap (projectile class, 400 triangles) and ships a bone-free copy too.

- **Signature:** an angry face on a black nose cone, made of paint and real parts: two thick yellow
  chevron brows (painted, kit.decal) slanting down to the tip, so they meet in a V seen from the front
  and scowl in profile; under them two seeker windows glowing red like glaring eyes; and under the chin
  an air scoop gaping like a screaming mouth.
- **Body:** a long white tube with two red bands, mid-body canards and four big swept tail fins, all
  in an X so they read from the side and from above.
- **Tail:** a dark steel nozzle glowing orange inside, and a short flame (Flame bone, for a flicker).

Surfaces (MATERIALS): gloss white body and fins, painted red bands, gloss black nose, glass seekers,
steel nozzle, flat paint brows. Glow: the seekers, the nozzle's throat and the flame. The white body
and red bands carry shared stud tiles (STUD_TILES): at 12 studs, fixed-size studs don't fit a 256 map.

Size: 12 studs from the nose to the flame's tip (11 without the flame), 1.3 wide, 3.4 across the tail
fins. Axes: it faces -Y, +Z is up, its left side is +X, 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import c_subs as kit  # noqa: E402
from studkit import geo  # noqa: E402

NAME = "missile"
OBJECT_NAME = "Missile"
CLASS = "projectile"
TEXTURE_SIZE = 256
SEED = 71
EXPORTS = [dict(suffix="_rigid")]

TILE = 2.6
STUD_TILES = dict(size=TILE, parts=["body", "band"], variants=2, seed=71)

PALETTE = {
    "body": (240, 242, 244),       # white
    "band": (214, 44, 44),         # red bands
    "fin": (226, 230, 236),
    "nose": (28, 30, 36),          # black nose cone
    "brow": (255, 204, 46),        # painted angry brows
    "seeker": (255, 64, 48),       # glaring seeker eyes
    "intake": (122, 26, 36),       # the scoop's red throat: a screaming mouth
    "nozzle": (66, 70, 80),
    "throat": (255, 136, 44),
    "flame": (255, 196, 72),
}
PALETTE_PARTS = ["fin", "nose", "brow", "seeker", "intake", "nozzle", "throat", "flame"]
GLOW_PARTS = ["seeker", "throat", "flame"]
GLOW_STRENGTH = 0.7

MATERIALS = {"body": "gloss", "band": "paint", "fin": "gloss", "nose": "gloss", "brow": "paint",
             "seeker": "glass", "intake": "matte", "nozzle": "steel", "throat": "plastic", "flame": "plastic"}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = {
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=(0.40, 0.70)),
    "band": dict(field=dict(_FIELD, chance=1.0), alpha=(0.55, 0.85)),
}

BODY = {"Body": 1.0}
SIDES = 8

# ---------------------------------------------------------------- shape

NOSE_TIP = (0.0, -5.92, 0.0)  # a blunt bullet nose, so the face looks forward
NOSE_ST = [(-5.72, 0.30), (-5.50, 0.46), (-5.20, 0.57), (-4.80, 0.63), (-3.50, 0.65)]
BODY_ST = [(-3.50, 0.65), (-2.80, 0.65), (-0.40, 0.65), (2.00, 0.65), (2.70, 0.65), (4.30, 0.65), (4.88, 0.50)]
BANDS = {0: "band", 3: "band"}  # gaps -3.5..-2.8 and 2.0..2.7 are red


def _st(pairs):
    return [dict(y=y, w=r, h=r, zc=0.0) for y, r in pairs]


def _body(mb):
    nose = _st(NOSE_ST)
    rings, _ = kit.revolve(mb, nose, SIDES, BODY, lambda i, j, pts: "nose", caps=(False, False), name="nose")
    kit.cone_tip(mb, rings[0], NOSE_TIP, BODY, "nose", name="nose")
    kit.revolve(mb, _st(BODY_ST), SIDES, BODY,
                lambda i, j, pts: "throat" if j == -1 else BANDS.get(i, "body"), caps=(False, True), name="body")
    return rings, [y for y, _ in NOSE_ST]


def _face(mb, rings, ys):
    """Angry chevron brows painted on the black nose, seeker eyes under them, a gaping scoop below."""
    # inner ends low and near the tip, outer ends high and back: a V head-on, a scowl in profile
    brow = [(-5.69, 55.0), (-5.24, 41.0), (-5.24, 57.0), (-5.69, 73.0)]
    for side in (1, -1):
        def m(poly):
            return [(y, a if side > 0 else 180.0 - a) for y, a in poly]
        kit.decal(mb, rings, ys, m(brow), "brow", BODY, lift=0.012)
        # a seeker window under each brow, glowing red: glaring eyes
        kit.decal(mb, rings, ys, m(kit.disc((-5.53, 24.0), 0.13, 19.0, n=8)), "seeker", BODY, lift=0.012)
    # the scoop under the chin: white sides, a dark open throat facing forward
    mouth = [(x, -3.45, z) for x, z in ((0.44, -0.66), (0.48, -0.86), (0.30, -1.08), (-0.30, -1.08), (-0.48, -0.86),
                                         (-0.44, -0.66))]
    geo.prism(mb, mouth, (0.0, -1.10, 0.0), BODY, "nose", part_top="intake", part_bottom="nose", name="scoop")


def _fins(mb):
    for k in range(4):
        phi = math.radians(45.0 + 90.0 * k)
        c, s = math.cos(phi), math.sin(phi)
        canard = [dict(s=0.0, le=(0.50 * c, -1.25, 0.50 * s), te=(0.50 * c, -0.20, 0.50 * s), t=0.09),
                  dict(s=1.0, le=(1.12 * c, -0.55, 1.12 * s), te=(1.12 * c, -0.25, 1.12 * s), t=0.05)]
        geo.fin(mb, canard, lambda p, sp: BODY, parts=("fin", "fin"), tip_s=2.0, hint=(-s, 0.0, c),
                section="diamond", name="canard")
        tail = [dict(s=0.0, le=(0.50 * c, 2.85, 0.50 * s), te=(0.48 * c, 4.70, 0.48 * s), t=0.12),
                dict(s=1.0, le=(1.70 * c, 4.05, 1.70 * s), te=(1.70 * c, 4.80, 1.70 * s), t=0.07)]
        geo.fin(mb, tail, lambda p, sp: BODY, parts=("fin", "fin"), tip_s=2.0, hint=(-s, 0.0, c),
                section="diamond", name="tailfin")


def _tail(mb):
    kit.duct(mb, (0.0, 5.06, 0.0), 0.40, 0.53, 0.46, SIDES, BODY, "nozzle", inner_part="throat", flare=-0.12,
             name="nozzle")
    ring = kit.section(dict(y=5.12, w=0.34, h=0.34, zc=0.0), 6)
    kit.cone_tip(mb, ring, (0.0, 6.30, 0.0), {"Flame": 1.0}, "flame", name="flame")


def build(mb):
    rings, ys = _body(mb)
    _face(mb, rings, ys)
    _fins(mb)
    _tail(mb)


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -1.0, 0)),
    dict(name="Body", head=(0, 3.0, 0), tail=(0, -4.0, 0), parent="Root"),
    dict(name="Flame", head=(0, 5.12, 0), tail=(0, 6.3, 0), parent="Body"),
]


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=18.0, height=1.5, target=(0, 0, 0), lens=50, size=(800, 560), sun=3.4, ambient=0.9)
POSE_CAMERA = dict(distance=17.0, height=3.0, target=(0, 0, 0))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 40)}),
    ("INCOMING", {"Root": (-10, 0, 18)}),
    ("FLAME FLICKER", pose({"Root": (0, 0, 130)}, {"Flame": (6, 0, 4)})),
    ("FROM BELOW", {"Root": (-50, 0, 30)}),
]
DETAILS = [
    dict(label="SCREAMING FACE", pose={"Root": (0, 0, 28)}, focus=(0, -4.4, -0.1), camera=dict(distance=5.0, height=0.6)),
    dict(label="HEAD ON", pose={}, focus=(0, -5.0, -0.1), camera=dict(distance=5.0, height=0.4)),
    dict(label="PROFILE", pose={"Root": (0, 0, -90)}, focus=(0, -4.0, 0), camera=dict(distance=6.0, height=0.3)),
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 0.2, 0), camera=dict(distance=15.0, height=0.3)),
    dict(label="NOZZLE AND FLAME", pose={"Root": (0, 0, 150)}, focus=(0, 5.2, 0), camera=dict(distance=5.0, height=1.0)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0.2, 0), camera=dict(distance=17.0, height=0.3)),
]
HERO = dict(pose={"Root": (-6, 0, 52)}, focus=(0, -0.4, 0), camera=dict(distance=13.0, height=1.8), phone_px=(96, 48))
