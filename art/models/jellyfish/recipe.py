"""Jellyfish: a hazard that stings smaller sharks and glows in the deep.

A stud-style moon-jelly, built from what jellyfish look like rather than a
photo: a domed bell with a cute dot face, four frilly oral arms under it and
eight long tentacles from the rim. The rim, arms and tentacles glow
(`GLOW_PARTS`): an emissive mask on the one mesh, which the rendering page
allows for bioluminescence. It's an NPC (wiki/systems/food-chain.md); sharks
from L up can eat it.

Rig: the game bobs the bell by CFrame. Two bones sway the oral arms and the
tentacles, the two moves a near jellyfish makes each frame.

Size (proposed, 2026-10-31): a bell 1.5 studs wide, about 3 studs from the top
of the bell to the tentacle tips. Axes: the face looks to -Y, +Z is up.
"""
import math

from studkit import geo

NAME = "jellyfish"
OBJECT_NAME = "Jellyfish"
CLASS = "npc"
TEXTURE_SIZE = 256
SEED = 47
EXPORTS = [dict(suffix="_rigid")]

PALETTE = {
    "bell": (190, 0, 255),  # electric violet
    "rim": (255, 0, 180),
    "under": (120, 0, 210),
    "oral": (190, 0, 255),  # the bell's own violet: from below, any contrast here makes a mark in the middle of a round shape
    "tentacle": (255, 0, 180),
    "eye_pupil": (40, 26, 56),
    "blush": (255, 0, 180),
}
PALETTE_PARTS = ["oral", "tentacle", "eye_pupil", "blush"]

# Bioluminescence: the rim, the oral arms and the tentacles glow.
GLOW_PARTS = ["rim", "oral", "tentacle"]
GLOW_STRENGTH = 0.45  # 1.6 blew the glowing parts out to white; this keeps their colour

TINT_PARTS = ["bell", "rim", "under", "oral", "tentacle"]
TINTS = [
    ("BLUE", (140, 190, 255)),
    ("TEAL", (120, 236, 220)),
    ("PINK", (255, 160, 210)),
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = {
    "bell": dict(field=dict(_FIELD, chance=1.0), alpha=(0.45, 0.75)),
    "under": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.5), alpha=(0.30, 0.55)),
}

BELL_W = {"Bell": 1.0}

# ---------------------------------------------------------------- bell

# (z, radius) top to rim, then back up under the bell: one closed, mushroom-like
# piece. Octagon rings keep it chunky.
BELL = [(0.62, 0.14), (0.52, 0.44), (0.32, 0.66), (0.06, 0.76), (-0.04, 0.70), (0.06, 0.46), (0.20, 0.26)]
SIDES = 8


def _bell(mb):
    rings = []
    for z, r in BELL:
        rings.append([(r * math.cos(math.radians(22.5 + 45 * k)), r * math.sin(math.radians(22.5 + 45 * k)), z)
                      for k in range(SIDES)])

    def part(i, j, pts):
        if j == -1:
            return "bell" if i == 0 else "under"
        if i == 3:
            return "rim"  # the band from the widest ring to the lip
        return "bell" if i < 3 else "under"

    geo.loft(mb, rings, lambda p, i: BELL_W, part, name="bell")


def _face(mb):
    """Two dark dot eyes and a little blush on the front of the bell."""
    for s in (1, -1):
        p = (0.17 * s, -0.60, 0.30)
        geo.box(mb, p, ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.05, 0.06, 0.03), BELL_W, "eye_pupil", name="eye")
        geo.box(mb, (0.30 * s, -0.66, 0.16), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.06, 0.025, 0.02), BELL_W,
                "blush", name="blush")


def _arms(mb):
    for k in range(4):
        a = math.radians(45 + 90 * k)
        cx, cy = 0.14 * math.cos(a), 0.14 * math.sin(a)
        joints = [(cx, cy, 0.12), (cx * 1.6, cy * 1.6 - 0.04, -0.40), (cx * 1.2, cy * 1.2 + 0.05, -0.85),
                  (cx * 1.7, cy * 1.7, -1.25)]
        geo.limb(mb, joints, (0.08, 0.075, 0.06, 0.03), lambda p, i: BELL_W if i == 0 else {"Oral": 1.0},
                 "oral", overlap=0.04, name="oral")
    for k in range(SIDES):
        a = math.radians(22.5 + 45 * k)
        rx, ry = 0.70 * math.cos(a), 0.70 * math.sin(a)
        joints = [(rx, ry, 0.0), (rx * 1.05, ry * 1.05, -1.00), (rx * 0.95, ry * 0.95, -2.20)]
        geo.limb(mb, joints, (0.03, 0.022, 0.012), lambda p, i: BELL_W if i == 0 and p[2] > -0.1
                 else {"Tentacles": 1.0}, "tentacle", overlap=0.03, name="tentacle")


def build(mb):
    _bell(mb)
    _face(mb)
    _arms(mb)


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, 0, 0.3)),
    dict(name="Bell", head=(0, 0, 0.0), tail=(0, 0, 0.62), parent="Root"),
    dict(name="Oral", head=(0, 0, 0.1), tail=(0, 0, -1.25), parent="Bell"),
    dict(name="Tentacles", head=(0, 0, 0.0), tail=(0, 0, -2.2), parent="Bell"),
]


def drift(deg):
    """The arms and tentacles trail, swinging gently."""
    return {"Oral": (deg * 0.6, 0, 0), "Tentacles": (deg, 0, 0)}


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=6.0, height=0.5, target=(0, 0, -0.7), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=5.6, height=0.6, target=(0, 0, -0.7))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 20)}),
    ("DRIFT A", {"Root": (0, 0, 20), **drift(14)}),
    ("DRIFT B", {"Root": (0, 0, 20), **drift(-14)}),
    ("FROM BELOW", {"Root": (60, 0, 20)}),
]
DETAILS = [
    dict(label="FRONT", pose={}, focus=(0, 0, -0.7), camera=dict(distance=5.4, height=0.4)),
    dict(label="3/4", pose={"Root": (0, 0, 35)}, focus=(0, 0, -0.5), camera=dict(distance=5.0, height=1.2)),
    dict(label="FACE", pose={}, focus=(0, -0.4, 0.25), camera=dict(distance=2.2, height=0.3)),
    dict(label="TOP", pose={}, focus=(0, 0, 0.3), camera=dict(distance=0.3, height=4.0)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0, -0.6),
         camera=dict(distance=13.5, height=0.3)),
]
HERO = dict(pose={"Root": (-8, 0, 30), **drift(8)}, focus=(0, 0, -0.5), camera=dict(distance=5.2, height=0.9),
            phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'jelly',
 'axis': 2,
 'no_head': True,
 'sections': 4,
 'view': {'turn': (0, 0, 32), 'back': (0, 0, -58), 'height': 0.05, 'distance': 1.3}}
