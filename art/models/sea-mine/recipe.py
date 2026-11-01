"""Sea mine, "The Grump": a moored contact mine that explodes on S to XL sharks; it can't be eaten.

PERSONALITY = "The Grump: a crabby, crusty old mine that hates being bumped"

Built overnight (2026-10-31) from the user's list, as an original design of the generic horned contact
mine: no real model, no markings, no lettering. Its face is made of its real parts:

- **Signature:** one big red warning lamp on its front, glowing like an angry eye under a heavy iron
  visor tipped down into a scowl (the visor rides its own Brow bone, so it can glare harder as a shark
  gets close; the game blinks the lamp's glow).
- **Spikes:** eight stubby brass horn detonators, four of them in a ring above the eye like a crown
  of devil horns, one on top and three below the waist: a spiky ball at a glance.
- **Old and crusty:** rusty iron in patches, studded plates, a bolted flange round its waist, and a
  crust of pale barnacles on its underside.
- **Mooring:** a heavy chain of square-bar links swings 10 studs down from a boss under the ball to a
  rusty sinker block. Three chain bones (Chain1-3) sway it and Anchor rides the end; the Root is the
  ball's centre, so the game moves the mine by its ball.

Surfaces (MATERIALS): iron and rust on the ball, flange and sinker (shared stud tiles: at 6 studs the
ball's plates don't fit a 256 map with fixed-size studs), brass horns, stone barnacles, a glass lamp,
iron chain. Glow: the lamp.

Size: a 6-stud ball (8.3 across the horns), the chain 10 studs, 18.8 studs from the top horn to the
sinker's base. Prop class. Axes: the lamp faces -Y, +Z is up, its left side is +X, 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import c_subs as kit  # noqa: E402
from studkit import geo  # noqa: E402

NAME = "sea-mine"
OBJECT_NAME = "SeaMine"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 73
EXPORTS = [dict(suffix="_rigid")]

TILE = 1.2
STUD_TILES = dict(size=TILE, parts=["iron", "rust"], variants=3, seed=73, ngons=True)

PALETTE = {
    "iron": (84, 76, 72),          # dark weathered iron
    "rust": (142, 82, 50),         # rust patches
    "brow": (40, 36, 38),          # a heavy dark iron brow over the eye
    "bulb": (255, 178, 150),
    "horn": (206, 158, 66),        # brass horn detonators
    "barnacle": (222, 214, 194),
    "barnacle_hole": (66, 58, 54),
    "lens": (255, 54, 40),         # the angry red lamp
    "chain": (62, 60, 62),
}
PALETTE_PARTS = ["horn", "barnacle", "barnacle_hole", "lens", "chain", "brow", "bulb"]
GLOW_PARTS = ["lens", "bulb"]
GLOW_STRENGTH = 0.8

MATERIALS = {"iron": "iron", "rust": "rust", "horn": "brass", "barnacle": "stone", "barnacle_hole": "stone",
             "lens": "glass", "chain": "iron", "brow": "iron", "bulb": "glass"}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = {
    "iron": dict(field=dict(_FIELD, chance=1.0), alpha=(0.7, 0.95)),
    "rust": dict(field=dict(_FIELD, fill=(0.3, 0.9), chance=0.8), alpha=(0.55, 0.85)),
}

BALL = {"Ball": 1.0}
R = 3.0
SIDES = 16
LATS = [72, 54, 36, 18, 0, -18, -36, -54, -72]


def _dir(lat, az):
    la, a = math.radians(lat), math.radians(az)
    return (math.cos(la) * math.cos(a), math.cos(la) * math.sin(a), math.sin(la))


# Azimuths from +X towards +Y, so the front (-Y) is 270.
LAMP = (16.0, 270.0)
LAMP_R = 0.84
HORNS = [(90.0, 0.0), (40.0, 45.0), (40.0, 135.0), (40.0, 225.0), (40.0, 315.0), (-28.0, 0.0), (-28.0, 120.0),
         (-28.0, 200.0)]
BARNACLES = [(-40.0, 20.0), (-49.0, 34.0), (-36.0, 42.0), (-60.0, 150.0), (-52.0, 166.0), (-31.0, 250.0),
             (-45.0, 232.0), (-66.0, 300.0), (-18.0, 108.0), (-72.0, 62.0)]

CHAIN_TOP, CHAIN_BOTTOM, LINKS = -2.85, -13.0, 12
SINKER = (0.0, 0.0, -13.9)


# Rust in a few ragged patches, bigger low down where it ran from the waist: (lat, az, radius in degrees)
RUST = [(-38.0, 60.0, 34.0), (-58.0, 205.0, 30.0), (24.0, 150.0, 20.0), (52.0, 330.0, 17.0), (-12.0, 300.0, 13.0),
        (-80.0, 0.0, 22.0)]


def _rusty(p):
    d = geo.norm(p)
    for k, (lat, az, rad) in enumerate(RUST):
        jitter = ((int(abs(d[0]) * 97 + abs(d[1]) * 61 + abs(d[2]) * 37) + k) % 5 - 2) * 4.0  # ragged edges
        if geo.dot(d, _dir(lat, az)) > math.cos(math.radians(rad + jitter)):
            return True
    return False


def _ball(mb):
    rings = kit.sphere((0.0, 0.0, 0.0), R, LATS, SIDES)
    geo.loft(mb, rings, lambda p, i: BALL, lambda i, j, pts: "rust" if _rusty(geo.centroid(pts)) else "iron",
             caps=(False, False), name="ball")
    kit.cone_tip(mb, rings[0], (0.0, 0.0, R), BALL, "iron", name="pole")
    kit.cone_tip(mb, rings[-1], (0.0, 0.0, -R), BALL, lambda k: "rust" if k % 3 == 0 else "iron", name="pole")
    # the bolted flange round its waist
    kit.duct(mb, (0.0, 0.0, 0.0), R - 0.12, R + 0.20, 0.44, SIDES, BALL, "iron", axis=(0.0, 0.0, 1.0),
             phase=0.0, name="flange")
    # a boss underneath for the chain
    kit.spike(mb, (0.0, 0.0, -R + 0.25), (0.0, 0.0, -1.0), 0.45, (0.62, 0.55), 8, BALL, "iron", flat=True,
              name="boss")


def _horns(mb):
    for lat, az in HORNS:
        d = _dir(lat, az)
        kit.spike(mb, geo.mul(d, R - 0.2), d, 1.75, (0.50, 0.40, 0.27), 6, BALL, "horn", name="horn")


def _barnacles(mb):
    for k, (lat, az) in enumerate(BARNACLES):
        d = _dir(lat, az)
        size = 0.85 + 0.3 * ((k * 5) % 3) / 2.0
        kit.spike(mb, geo.mul(d, R - 0.1), d, 0.34 * size, (0.26 * size, 0.14 * size), 5, BALL, "barnacle",
                  tip_part="barnacle_hole", flat=True, name="barnacle")


def _lamp(mb):
    d = _dir(*LAMP)
    c = geo.mul(d, R + 0.30)
    lens = kit.lamp(mb, c, d, (0.0, 0.0, 1.0), LAMP_R, 0.62, BALL, "iron", "lens", sides=8, lens_scale=0.8,
                    proud=0.05, name="lamp")
    v = geo.norm(geo.sub((0.0, 0.0, 1.0), geo.mul(d, d[2])))
    u = geo.cross(v, d)
    geo.box(mb, geo.add(lens, geo.mul(d, 0.004)), (u, v, d), (0.17, 0.17, 0.02), BALL, "bulb", name="bulb")
    # a heavy V of a brow, its middle dropped over the top of the lens: an angry squint
    ends = [geo.mul(geo.norm(geo.add(c, geo.add(geo.mul(u, k * 1.30), geo.mul(v, 1.32)))), R + 0.16) for k in (-1, 1)]
    mid = geo.add(c, geo.add(geo.mul(v, LAMP_R * 0.62), geo.mul(d, 0.12)))
    geo.limb(mb, [ends[0], mid, ends[1]], (0.24, 0.27, 0.24), {"Brow": 1.0}, "brow", overlap=0.12, name="brow")


def _mooring(mb):
    seg = (CHAIN_TOP - CHAIN_BOTTOM) / 3.0

    def link_bone(p, k):
        return {"Chain%d" % (1 + min(2, int(k * 3 / LINKS))): 1.0}

    kit.chain(mb, (0.0, 0.0, CHAIN_TOP), (0.0, 0.0, CHAIN_BOTTOM), LINKS, 0.22, 0.80, link_bone, "chain")
    kit.frame_box(mb, SINKER, (1.35, 1.35, 0.78), {"Anchor": 1.0},
                  lambda n: "rust" if n[2] > 0.5 else "iron", TILE, name="sinker")
    del seg


def build(mb):
    _ball(mb)
    _horns(mb)
    _barnacles(mb)
    _lamp(mb)
    _mooring(mb)


# ---------------------------------------------------------------- rig

_LAMP_TOP = geo.add(geo.mul(_dir(*LAMP), R + 0.30), (0.0, 0.0, LAMP_R))
_CH = [CHAIN_TOP + (CHAIN_BOTTOM - CHAIN_TOP) * k / 3.0 for k in range(4)]
BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -1.0, 0)),
    dict(name="Ball", head=(0, 0, 0), tail=(0, 0, 1.5), parent="Root"),
    dict(name="Brow", head=geo.sub(_LAMP_TOP, (0.0, -0.3, 0.0)), tail=geo.add(_LAMP_TOP, (0.0, -0.6, 0.0)),
         parent="Ball"),
    dict(name="Chain1", head=(0, 0, _CH[0]), tail=(0, 0, _CH[1]), parent="Ball"),
    dict(name="Chain2", head=(0, 0, _CH[1]), tail=(0, 0, _CH[2]), parent="Chain1"),
    dict(name="Chain3", head=(0, 0, _CH[2]), tail=(0, 0, _CH[3]), parent="Chain2"),
    dict(name="Anchor", head=(0, 0, _CH[3]), tail=(0, 0, SINKER[2] - 0.78), parent="Chain3"),
]


def sway(k):
    """The chain swings in an S under the ball."""
    return {"Chain1": (7 * k, 0, 3 * k), "Chain2": (-5 * k, 0, -2 * k), "Chain3": (-4 * k, 0, 0)}


def glare(k=1.0):
    """The brow drops harder over the lamp: a shark is too close."""
    d = _dir(*LAMP)
    v = geo.norm(geo.sub((0.0, 0.0, 1.0), geo.mul(d, d[2])))
    return {"Brow": {"loc": geo.mul(v, -0.24 * k)}}


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=44.0, height=2.0, target=(0, 0, -5.4), lens=50, size=(800, 560), sun=3.4, ambient=0.9)
POSE_CAMERA = dict(distance=42.0, height=3.0, target=(0, 0, -5.4))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 30)}),
    ("SWAY A", pose({"Root": (0, 0, 30)}, sway(1.0))),
    ("SWAY B", pose({"Root": (0, 0, 30)}, sway(-1.0))),
    ("BOB AND TILT", pose({"Root": (0, 8, 30)}, sway(0.5))),
]
DETAILS = [
    dict(label="GRUMPY EYE", pose={}, focus=(0, -2.6, 0.6), camera=dict(distance=9.0, height=1.0)),
    dict(label="GLARE", pose=glare(), focus=(0, -2.6, 0.6), camera=dict(distance=9.0, height=1.0)),
    dict(label="HORNS AND BARNACLES", pose={"Root": (0, 0, 140)}, focus=(0, 0, -0.6), camera=dict(distance=13.0, height=-3.0)),
    dict(label="CHAIN AND SINKER", pose={"Root": (0, 0, 30)}, focus=(0, 0, -11.0), camera=dict(distance=12.0, height=1.0)),
    dict(label="TOP", pose={}, focus=(0, 0, 0), camera=dict(distance=0.5, height=16.0)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0, -5.4), camera=dict(distance=44.0, height=0.3)),
]
HERO = dict(pose=pose({"Root": (0, 0, 22)}, sway(0.4)), focus=(0, 0, -1.4), camera=dict(distance=24.0, height=2.5),
            phone_px=(96, 48))
