"""Hermit crab: small seabed prey for Small sharks.

A stud-style hermit crab, built from what the animal looks like rather than a
photo: a red crab poking out of a chunky spiral shell, one big claw and one
small, eyes on stalks and two walking legs a side. It's an NPC
(wiki/systems/food-chain.md). Colour variants tint the shell, so the golden
prey carries a gold shell.

Rig (creatures.md, "Crabs"): legs L1 and R2 on LegsA, R1 and L2 on LegsB, so
rocking the two bones against each other reads as scuttling for 2 bone moves a
frame. Each claw's moving finger has its own bone for a snap.

Size (proposed, 2026-10-31): 1.3 studs long. Axes: the crab faces -Y, +Z is
up, and its left side is +X. 1 unit = 1 stud.
"""
import math

from studkit import geo

NAME = "hermit-crab"
OBJECT_NAME = "HermitCrab"
CLASS = "npc"
TEXTURE_SIZE = 256
SEED = 23
EXPORTS = [dict(suffix="_rigid")]

PALETTE = {
    "shell": (190, 0, 255),  # violet, which holds on pale sand and in the water
    "shell_band": (255, 215, 0),
    "shell_lip": (70, 0, 130),  # the dark inside of the opening, so it reads as a hole
    "crab": (255, 40, 0),
    "claw": (255, 40, 0),
    "claw_tip": (12, 12, 16),
    "leg": (255, 70, 0),
    "eye_white": (250, 248, 240),
    "eye_pupil": (20, 18, 26),
    "eye_hi": (246, 244, 236),
}
# Small, thin parts are flat colour: legs, claws, eyes and the crab's own body.
PALETTE_PARTS = ["crab", "claw", "claw_tip", "leg", "eye_white", "eye_pupil", "eye_hi"]

# Variants change the shell; the crab inside stays red.
TINT_PARTS = ["shell", "shell_band"]
TINTS = [
    ("BLUE SHELL", (110, 170, 255)),
    ("GREEN SHELL", (130, 220, 140)),
    ("PINK SHELL", (255, 150, 200)),
    ("PURPLE SHELL", (180, 140, 255)),
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = {
    "shell": dict(field=dict(_FIELD, chance=1.0), alpha=(0.55, 0.85)),
    "shell_band": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.6), alpha=(0.45, 0.75)),
}

BODY_W = {"Body": 1.0}

# ---------------------------------------------------------------- shell

# The spiral shell: hexagon rings along a path that climbs up and back from the
# opening, shrinking and twisting a little each ring so it reads as a coil.
SHELL_RINGS = 6


def _shell_path(t):
    """Centre, radius and twist of the shell at t (0 = opening, 1 = tip)."""
    c = (0.07 * math.sin(math.pi * t), 0.10 + 0.70 * t, 0.20 + 0.42 * t - 0.10 * t * t)
    return c, 0.34 * (1.0 - 0.82 * t), 32.0 * t


def _shell(mb):
    rings = []
    for i in range(SHELL_RINGS):
        t = i / (SHELL_RINGS - 1)
        c, r, twist = _shell_path(t)
        c2, _r2, _ = _shell_path(min(1.0, t + 0.05))
        d = geo.norm(geo.sub(c2, c)) if t < 1.0 else geo.norm(geo.sub(c, _shell_path(t - 0.05)[0]))
        u = geo.norm(geo.sub((1.0, 0.0, 0.0), geo.mul(d, d[0])))
        v = geo.cross(d, u)
        rings.append([geo.add(c, geo.add(geo.mul(u, r * math.cos(math.radians(60 * k + twist))),
                                         geo.mul(v, r * math.sin(math.radians(60 * k + twist)))))
                      for k in range(6)])

    def part(i, j, pts):
        if j == -1:
            return "shell_lip" if i == 0 else "shell"
        return "shell_band" if i % 2 else "shell"

    geo.loft(mb, rings, lambda p, i: BODY_W, part, name="shell")


# ---------------------------------------------------------------- crab

def _crab(mb):
    # The front of the crab, poking out of the shell's opening.
    geo.box(mb, (0.0, -0.04, 0.13), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.19, 0.12, 0.10), BODY_W, "crab",
            name="crab")
    for s in (1, -1):
        # Eyes on stalks.
        top = (0.09 * s, -0.20, 0.40)
        geo.limb(mb, [(0.06 * s, -0.12, 0.18), top], (0.022, 0.018), BODY_W, "leg", name="stalk")
        geo.box(mb, geo.add(top, (0, -0.01, 0.03)), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.05, 0.05, 0.04),
                BODY_W, "eye_white", name="eye")
        geo.box(mb, geo.add(top, (0, -0.052, 0.035)), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.026, 0.03, 0.006),
                BODY_W, "eye_pupil", name="eye")
        geo.box(mb, geo.add(top, (0.012 * s, -0.06, 0.05)), ((1, 0, 0), (0, 0, 1), (0, -1, 0)),
                (0.008, 0.008, 0.004), BODY_W, "eye_hi", name="eye")
        # Two walking legs a side: L1 and R2 on LegsA, R1 and L2 on LegsB.
        for k, y in enumerate((-0.10, 0.02)):
            bone = "LegsA" if (s > 0) == (k == 0) else "LegsB"
            geo.limb(mb, [(0.14 * s, y, 0.06), (0.32 * s, y - 0.04, 0.12), (0.42 * s, y - 0.08, -0.10)],
                     (0.036, 0.03, 0.018), {bone: 1.0}, "leg", overlap=0.02, name="leg")
    _claw(mb, -1, 1.0)  # the big claw on the crab's right
    _claw(mb, 1, 0.62)


def _claw(mb, s, k):
    """An arm, a palm and two fingers; the moving finger rides the claw's bone."""
    root, elbow = (0.12 * s, -0.12, 0.08), (0.22 * s, -0.26, 0.05)
    palm = (0.25 * s, -0.24 - 0.17 * k, 0.04)
    geo.limb(mb, [root, elbow, palm], (0.04 * k, 0.045 * k, 0.05 * k), BODY_W, "claw", overlap=0.02, name="arm")
    geo.box(mb, palm, ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.075 * k, 0.065 * k, 0.07 * k), BODY_W, "claw",
            name="palm")
    tip_y = palm[1] - 0.14 * k
    geo.limb(mb, [geo.add(palm, (0, -0.04 * k, -0.03 * k)), (palm[0], tip_y, -0.02 * k)], (0.03 * k, 0.018 * k),
             BODY_W, "claw_tip", name="finger")
    bone = "ClawR" if s < 0 else "ClawL"
    geo.limb(mb, [geo.add(palm, (0, -0.04 * k, 0.04 * k)), (palm[0], tip_y + 0.01 * k, 0.07 * k)],
             (0.028 * k, 0.016 * k), {bone: 1.0}, "claw_tip", name="finger")


def build(mb):
    _shell(mb)
    _crab(mb)


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -0.3, 0)),
    dict(name="Body", head=(0, 0.05, 0.10), tail=(0, -0.25, 0.10), parent="Root"),
    dict(name="LegsA", head=(0, -0.04, 0.08), tail=(0, -0.04, 0.30), parent="Body"),
    dict(name="LegsB", head=(0, -0.04, 0.08), tail=(0, -0.04, 0.30), parent="Body"),
    dict(name="ClawR", head=(-0.25, -0.30, 0.08), tail=(-0.25, -0.55, 0.08), parent="Body"),
    dict(name="ClawL", head=(0.25, -0.30, 0.07), tail=(0.25, -0.45, 0.07), parent="Body"),
]


def scuttle(deg):
    """The two leg sets swing against each other."""
    return {"LegsA": (0, 0, deg), "LegsB": (0, 0, -deg)}


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=3.6, height=1.2, target=(0, 0.1, 0.15), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=3.2, height=1.6, target=(0, 0.0, 0.1))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 30)}),
    ("SCUTTLE A", pose({"Root": (0, 0, 30)}, scuttle(26))),
    ("SCUTTLE B", pose({"Root": (0, 0, 30)}, scuttle(-26))),
    ("CLAWS SNAP", pose({"Root": (0, 0, 30)}, {"ClawR": (-30, 0, 0), "ClawL": (-30, 0, 0)})),
]
DETAILS = [
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 0.15, 0.2), camera=dict(distance=3.2, height=0.4)),
    dict(label="FRONT 3/4", pose={"Root": (0, 0, 35)}, focus=(0, -0.1, 0.15), camera=dict(distance=2.6, height=0.8)),
    dict(label="FRONT", pose={}, focus=(0, -0.2, 0.15), camera=dict(distance=2.2, height=0.5)),
    dict(label="BACK 3/4", pose={"Root": (0, 0, 150)}, focus=(0, 0.3, 0.3), camera=dict(distance=2.8, height=1.0)),
    dict(label="FACE AND CLAWS", pose={"Root": (0, 0, 20)}, focus=(0, -0.3, 0.2), camera=dict(distance=1.4, height=0.4)),
    dict(label="TOP", pose={}, focus=(0, 0.1, 0.1), camera=dict(distance=0.3, height=3.2)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0.15, 0.2),
         camera=dict(distance=13.5, height=0.3)),
]
HERO = dict(pose=pose({"Root": (-4, 0, 32)}, scuttle(8)), focus=(0, 0.0, 0.18),
            camera=dict(distance=2.8, height=0.9), phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'crab',
 'no_head': True,
 'sections': 3,
 'flesh': 'crab',
 'view': {'turn': (26, 0, 30), 'back': (26, 0, -60), 'height': 0.2}}
