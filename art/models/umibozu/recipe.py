"""Umibozu ("sea monk"): a mythic boss, fought at the Giga (G) tier, in the advanced stud style.

A yokai of Japanese folklore (Edo-period tales and prints): a huge black figure with a smooth, shaven head
like a Buddhist monk's that rises out of a calm sea at night beside a boat. In one telling it asks the crew
for a hishaku, a wooden ladle, and fills their boat with water until it sinks, so sailors carried a ladle
with its bottom knocked out. This design is ours (D14), with no references downloaded or copied.

- Archetype: The Silent Monk. Eerie, silent and patient: it never shouts or bares teeth, it just looms and
  waits, and asks.
- Signature: the giant wooden ladle (hishaku) held out over the sea, its cup brimming with water; and two
  huge, round, pale eyes that glow with no pupils in a smooth, bald, black dome of a head.
- Shape (v2, after the coordinator's review: "reads as a black robot in a helmet"): a looming hill with arms,
  not a torso. A smooth bald dome bowed forward flows into rounded, sloping shoulders with barely a neck and
  no seam, and the soft, round body widens down to the water and melts into it. Long, heavy arms: one holds
  the ladle out, the other trails its spread hand on the water. Toned down: no legs, no clothes, no brows.
- Face: two big round glowing discs (16-sided, built here, rounder than geo.eye's octagon) with no pupils
  and no resting lids, a dark crescent of a mouth in a faint, eerie smile, and glossy ink running down from
  the crown and from under the eyes in long streams. Its lovable flaw: it only wants a ladle.
- Colour: blue-black skin with glossy indigo ink streams (each with a pale highlight strip), pale blue-white
  glowing eyes; the ladle's warm wood is the one warm accent.
- Surfaces (MATERIALS): glossy black skin, glossier ink, a matte black mouth, a wooden cup with darker hoops,
  a bamboo handle with nodes, water in its cup; the eyes glow (GLOW_PARTS).

Size: about 430 studs tall from below the waterline to the top of its head (boss class), drawn at 1/54 and
built at 54 times it, on macro studs K = 5 (brief: 3.8). The waterline is z = 0. Axes: it faces -Y, +Z is
up, its left is +X. 1 unit = 1 stud. A rowboat with two stand-in sailors (preview only, never exported)
shows the scale.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

from studkit import geo, paint, standin  # noqa: E402
from studkit import weights as W  # noqa: E402
from studkit.shark import pose, scatter  # noqa: E402

import e_mythic as E  # noqa: E402

NAME = "umibozu"
OBJECT_NAME = "Umibozu"
PERSONALITY = ("The Silent Monk: eerie, silent and patient, a looming bald hill of a figure with huge round pale "
               "eyes that glow with no pupils, a dark crescent smile, ink running from its eyes, a ladle held out "
               "over the sea")
CLASS = "boss"
TEXTURE_SIZE = 512
SEED = 420
S = 54.0  # drawn at 1/54: built 54 times bigger
K = 5.0  # macro studs: see brief (3.8 there; its huge round body needs 5 to sit well inside 10,000)
TILE = (3.4 * K / 1.4) * 2  # retopo (2026-10-31): one shared tile 2 times as wide, not 2 variants, so plates are cut 2 times less often; studs keep their size
CUT = 1.2 * TILE  # plates cut up to this: studs stretch at most 1.2 times
T = CUT / S

PALETTE = {
    "skin": (26, 28, 40),         # glossy blue-black
    "skin2": (34, 36, 50),
    "ink": (52, 62, 112),         # glossy indigo ink, so the streams read on the black
    "ink_hi": (136, 156, 222),    # a highlight strip down each stream: wet, glossy ink
    "eye_white": (206, 226, 255), # pale glowing eyes with no pupils
    "eye_iris": (244, 249, 255),  # a brighter core
    "lid": (26, 28, 40),
    "mouth": (4, 3, 8),
    "wood": (156, 108, 62),       # the ladle's cup
    "hoop": (92, 62, 36),
    "bamboo": (184, 148, 84),     # its handle
    "node": (128, 92, 52),
    "water": (90, 150, 180),
    "nail": (40, 44, 60),
    "hand": (30, 32, 46),         # the hands, flat: their plates are smaller than a stud tile
}
PALETTE_PARTS = ["ink", "ink_hi", "eye_white", "eye_iris", "lid", "mouth", "hoop", "node", "water", "nail", "hand"]
STUD_TILES = dict(size=TILE, parts=["skin", "skin2", "wood", "bamboo"], variants=1, seed=SEED, ngons=True)
GLOW_PARTS = ["eye_white", "eye_iris"]
GLOW_STRENGTH = 0.7
_GLOSS = (0.0, 0.32)  # glossy black, but slime (0.18) mirrored the horizon in a band that read as a belt
MATERIALS = {"skin": _GLOSS, "skin2": _GLOSS, "lid": _GLOSS, "ink": (0.0, 0.08), "ink_hi": (0.0, 0.08),
             "wood": "wood", "hoop": "wood", "bamboo": "wood", "node": "wood", "water": (0.0, 0.05),
             "mouth": "matte", "nail": _GLOSS, "hand": (0.0, 0.4)}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
STAMPS = paint.scale_stamps({
    "skin": dict(field=dict(_FIELD, chance=1.0), alpha=(0.75, 1.0)),   # a dark skin needs strong studs
    "skin2": dict(field=dict(_FIELD, chance=1.0), alpha=(0.75, 1.0)),
    "wood": dict(field=dict(_SMALL, chance=1.0), alpha=(0.35, 0.6)),
    "bamboo": dict(field=dict(_SMALL, chance=0.7), alpha=(0.35, 0.6)),
}, K)
SHADE = paint.scale_shade(K)

# ---------------------------------------------------------------- the hill: body and head in one

# Round sections throughout (sq 2), every station a little narrower than the one below it from the belly up,
# so the bald dome flows into the shoulders with no neck and no seam. The head leans forward over the body,
# a monk's bow.


def _st(z, w, d, yc):
    return dict(z=z, w=w, df=d, db=d * 1.04, yc=yc, sq=2.0)


COL = E.Column([
    _st(-0.46, 0.06, 0.05, 0.00),   # the underside closes, under the water
    _st(-0.45, 1.40, 0.95, 0.00),
    _st(-0.40, 2.46, 1.64, 0.00),
    _st(0.00, 2.62, 1.74, 0.00),    # it melts into the water: widest here
    _st(0.80, 2.64, 1.78, -0.02),   # a soft, round belly
    _st(1.70, 2.54, 1.72, -0.06),
    _st(2.60, 2.34, 1.60, -0.12),   # the chest rounds in
    _st(3.40, 2.06, 1.46, -0.20),   # sloping shoulders
    _st(4.05, 1.78, 1.36, -0.30),
    _st(4.55, 1.62, 1.33, -0.40),   # barely a neck: the dome flows on
    _st(5.05, 1.56, 1.36, -0.50),   # the head's widest, the face here
    _st(5.60, 1.46, 1.32, -0.56),
    _st(6.15, 1.24, 1.14, -0.60),
    _st(6.60, 0.92, 0.86, -0.61),
    _st(6.95, 0.52, 0.48, -0.61),   # a smooth, bald dome
    _st(7.12, 0.18, 0.17, -0.61),
    _st(7.16, 0.04, 0.04, -0.61),
], tilt=lambda z: 0.7)  # rings lean with the forward bow, so plates don't shear
LEVELS = COL.levels(T)
SIDES = COL.sides(T, LEVELS)
WAIST_CHEST, CHEST_HEAD = 2.2, 4.3


def body_weights(p, *_):
    return W.chain(p[2], ["Waist", "Chest", "Head"], [WAIST_CHEST, CHEST_HEAD], blend=0.5)


def _skin_part(i, j, pts, z, t):
    if j == -1:
        return "skin"
    return "skin2" if scatter(i, j, 2) < 0.3 else "skin"


def _body(mb):
    COL.loft(mb, LEVELS, SIDES, body_weights, _skin_part, even=True)


# ---------------------------------------------------------------- the face

EYE_Z, EYE_T, EYE_R = 5.30, 0.42, 0.50   # two big round eyes on the front of the dome
LID_PARK = 0.42
MOUTH_Z = 4.48


def eye_frame(side):
    """Where each eye sits and faces: the skin's normal turned a little to the front."""
    p, n = COL.frame(EYE_Z, side * EYE_T)
    out = geo.norm(geo.add(n, (-0.12 * side, -0.10, 0.02)))
    v = geo.norm(geo.sub((0.0, 0.0, 1.0), geo.mul(out, out[2])))
    u = geo.cross(v, out)
    return geo.sub(p, geo.mul(out, 0.10)), u, v, out


EYE_FRONT = 0.146  # round_eye's front: depth 0.14 plus a layer


def _eyes(mb):
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        base, u, v, o = eye_frame(s)
        E.round_eye(mb, base, u, v, o, EYE_R, {"Head": 1.0})
        for upper in (True, False):
            E.round_lid(mb, base, u, v, o, EYE_R, EYE_FRONT, {("LidUpper" if upper else "LidLower") + L: 1.0},
                        upper=upper, park=LID_PARK)


def _mouth(mb):
    """A dark crescent of a mouth in a faint, eerie smile: a band along a curve that dips in the middle,
    thickest there and closing to points at its corners, laid on the face."""
    p0, n0 = COL.frame(MOUTH_Z, 0.0)
    u = geo.norm(geo.cross((0.0, 0.0, 1.0), n0))
    v = geo.cross(n0, u)
    half, dip, n = 0.46, 0.12, 12
    pts, nrm, widths = [], [], []
    for k in range(n + 1):
        x = -half + 2.0 * half * k / n
        f = 1.0 - (x / half) ** 2
        q = geo.add(p0, geo.add(geo.mul(u, x), geo.mul(v, -dip * f)))
        sp, sn = COL.project(geo.add(q, geo.mul(n0, -0.2)))
        pts.append(geo.add(sp, geo.mul(sn, 0.006)))
        nrm.append(sn)
        widths.append(max(0.08, f ** 0.8))
    E.ribbon(mb, pts, nrm, 0.13, {"Head": 1.0}, "mouth", thick=0.01, taper=lambda k: widths[k], depth=0.03)


# ---------------------------------------------------------------- ink streams

def _stream(mb, z0, t0, z1, width, rng, drop=True):
    """A glossy stream of ink running down the skin from (z0, t0) to z1: a raised band that starts thin,
    meanders a little, and ends in a hanging drop above the water, with a pale highlight strip down one side,
    the way wet ink catches the light."""
    n_seg = max(3, int(round((z0 - z1) / 0.34)))
    wob, phase = rng.uniform(0.04, 0.08), rng.uniform(0.0, 6.0)
    pts, nrm, widths = [], [], []
    for k in range(n_seg + 1):
        f = k / n_seg
        z = z0 - (z0 - z1) * f
        t = t0 + wob * math.sin(5.0 * f + phase)
        p, n = COL.frame(z, t)
        pts.append(geo.add(p, geo.mul(n, 0.008)))
        nrm.append(n)
        widths.append(0.35 + 0.65 * min(1.0, f / 0.3) - 0.15 * f)
    E.ribbon(mb, pts, nrm, width, body_weights, "ink", thick=0.012, taper=lambda k: widths[k], depth=0.025)
    hi = []
    for k, (p, n) in enumerate(zip(pts, nrm)):
        a, b = pts[max(0, k - 1)], pts[min(len(pts) - 1, k + 1)]
        across = geo.norm(geo.cross(n, geo.norm(geo.sub(b, a))))
        hi.append(geo.add(geo.add(p, geo.mul(across, -0.22 * width * widths[k])), geo.mul(n, 0.016)))
    E.ribbon(mb, hi, nrm, width * 0.22, body_weights, "ink_hi", taper=lambda k: widths[k])
    if drop:
        end, n = pts[-1], nrm[-1]
        E.drop(mb, geo.add(end, geo.mul(n, 0.03)), width * 1.5, width * 0.7, body_weights(end), "ink")


def _streams(mb):
    rng = random.Random(SEED + 5)
    # Tears of ink from under each eye, down the face.
    for s in (1, -1):
        _stream(mb, EYE_Z - EYE_R * 0.95, s * (EYE_T + 0.03), 3.55, 0.13, rng)
    # Long streams from the crown down the dome, over the shoulders and down the body toward the water.
    for z0, t0, z1, width in ((7.00, 0.95, 2.6, 0.18), (6.95, -1.25, 1.9, 0.20), (6.85, 2.35, 1.2, 0.20),
                              (6.90, -2.55, 0.9, 0.19), (6.60, 3.05, 1.6, 0.17), (7.05, -0.35, 5.95, 0.14),
                              (4.20, 1.40, 0.6, 0.20), (4.10, -1.55, 0.4, 0.21), (3.30, 0.30, 0.9, 0.17),
                              (3.70, -0.55, 1.4, 0.17)):
        _stream(mb, z0, t0, z1, width, rng)
    # The body runs into ink at the waterline: streams hang below it, seen from under the water.
    for k in range(6):
        t = 2.0 * math.pi * (k + 0.3 * rng.random()) / 6
        _stream(mb, 0.35, t, -0.45, rng.uniform(0.18, 0.24), rng)


# ---------------------------------------------------------------- arms and hands

ARM_R = (0.62, 0.52, 0.42, 0.36)  # shoulder, elbow, wrist radii: long, heavy arms
# Joints (shoulder, elbow, wrist, hand) per arm: the left holds out the ladle, the right trails on the water.
ARM_L = [(1.45, -0.15, 3.45), (2.95, -0.95, 2.00), (2.60, -2.70, 2.35), (2.40, -3.25, 2.40)]  # rooted inside
ARM_RJ = [(-1.45, -0.10, 3.45), (-2.95, -0.70, 1.85), (-3.00, -1.35, 0.50), (-2.90, -1.70, 0.08)]  # the hill


def _arm(mb, joints, names, side):
    """An arm as a tube through shoulder, elbow and wrist, each stretch on its own bone, bending at the
    joints over a short blend; its rings are spaced so the outside of the elbow's bend stays tile-sized."""
    fine = []
    for a, b in zip(joints[:2], joints[1:3]):
        n = max(2, math.ceil(math.dist(a, b) / (T / 5.0)))
        fine += [geo.lerp(a, b, k / n) for k in range(0 if not fine else 1, n + 1)]
    total = E.arc_lengths(fine)[-1]
    elbow = math.dist(joints[0], joints[1]) / total

    def r_f(f):
        return ARM_R[0] + (ARM_R[2] - ARM_R[0]) * f

    path, fracs = E.fit_rings(fine, r_f, T)

    def wfn(p, i):
        f = fracs[i]
        w = W.chain(f, [names[0], names[1]], [elbow], blend=0.06)
        if f < 0.12:
            return W.mix((w, W.smoothstep(f / 0.12)), ({"Chest": 1.0}, 1.0 - W.smoothstep(f / 0.12)))
        return w

    E.tube(mb, path, lambda i: r_f(fracs[i]), 14, wfn,
           lambda i, j, pts, a: "skin2" if scatter(i, j, 7 + side) < 0.25 else "skin", caps=(True, True), name="arm")


def _hand(mb, wrist, centre, fwd, up, bone, fist):
    """A big blocky hand: a palm and four fingers and a thumb, curled into a fist round the ladle's handle
    (fist=True) or spread flat on the water."""
    w = {bone: 1.0}
    f = geo.norm(fwd)
    u = geo.norm(geo.sub(up, geo.mul(f, geo.dot(up, f))))
    s = geo.cross(f, u)
    geo.limb(mb, [wrist, centre], (0.30, 0.30), w, "hand", twist=u, overlap=0.05, name="hand")
    geo.box(mb, centre, (s, f, u), (0.34, 0.28, 0.16), w, "hand", name="hand")
    for k in range(4):
        x = -0.24 + 0.16 * k
        base = geo.add(centre, geo.add(geo.mul(s, x), geo.mul(f, 0.26)))
        if fist:  # curled down and back round the handle
            tip = geo.add(base, geo.add(geo.mul(u, -0.30), geo.mul(f, -0.06)))
            geo.limb(mb, [geo.add(base, geo.mul(u, 0.05)), geo.add(base, geo.mul(f, 0.16)), tip], (0.075, 0.07, 0.06),
                     w, "hand", twist=s, overlap=0.03, name="hand")
        else:     # spread on the water
            tip = geo.add(base, geo.add(geo.mul(f, 0.42 + 0.04 * (1.5 - abs(k - 1.5))), geo.mul(s, 0.08 * (k - 1.5))))
            geo.limb(mb, [base, tip], (0.075, 0.06), w, "hand", twist=u, overlap=0.03, name="hand")
            geo.box(mb, geo.add(tip, geo.mul(u, 0.03)), (s, f, u), (0.05, 0.05, 0.03), w, "nail", name="hand")
    thumb = geo.add(centre, geo.add(geo.mul(s, 0.36), geo.mul(f, 0.02)))
    geo.limb(mb, [thumb, geo.add(thumb, geo.add(geo.mul(f, 0.26), geo.mul(s, 0.10)))], (0.085, 0.07), w, "hand",
             twist=u, overlap=0.03, name="hand")


# ---------------------------------------------------------------- the ladle (hishaku)

GRIP = (2.44, -3.25, 2.37)                     # where the left fist holds the handle
HANDLE_DIR = geo.norm((-0.30, -0.70, -0.45))   # down and out toward the boat
HANDLE_BACK, HANDLE_FRONT = 0.6, 3.4           # handle length behind and in front of the fist
CUP_R, CUP_H = 0.46, 0.62


def _ladle(mb):
    """A giant wooden hishaku: a bamboo handle with darker nodes, and a round wooden cup bound with hoops,
    brimming with water, its mouth up."""
    w = {"Ladle": 1.0}
    a = geo.sub(GRIP, geo.mul(HANDLE_DIR, HANDLE_BACK))
    b = geo.add(GRIP, geo.mul(HANDLE_DIR, HANDLE_FRONT))
    n = max(2, math.ceil((HANDLE_BACK + HANDLE_FRONT) / T))
    path = [geo.lerp(a, b, k / n) for k in range(n + 1)]
    E.tube(mb, path, lambda i: 0.11, 8, lambda p, i: w, lambda i, j, pts, ang: "bamboo", caps=(True, True),
           name="ladle")
    for f in (0.15, 0.42, 0.70):  # bamboo nodes
        c = geo.lerp(a, b, f)
        E.frustum(mb, geo.sub(c, geo.mul(HANDLE_DIR, 0.03)), HANDLE_DIR, 0.13, 0.13, 0.06, w, "node", sides=8,
                  name="ladle")
    # the cup hangs off the handle's end, its mouth up
    cup = geo.add(b, (0.0, -CUP_R * 0.85, -CUP_H * 0.35))
    bottom = geo.sub(cup, (0.0, 0.0, CUP_H * 0.5))
    ring = 16
    levels = [geo.add(bottom, (0.0, 0.0, CUP_H * k / 3.0)) for k in range(4)]  # cut to stud-tile height

    def circle(c, r):
        return [geo.add(c, (r * math.cos(2 * math.pi * (k + 0.5) / ring), r * math.sin(2 * math.pi * (k + 0.5) / ring),
                            0.0)) for k in range(ring)]

    rings = [circle(c, CUP_R) for c in levels]
    geo.loft(mb, [circle(bottom, 0.5 * CUP_R)] + rings, lambda p, i: w, lambda i, j, pts: "wood", caps=(True, False),
             name="ladle")  # its bottom closes in two rings, not one big plate
    inner = [geo.add(p, geo.mul(geo.norm((p[0] - levels[-1][0], p[1] - levels[-1][1], 0.0)), -0.05)) for p in rings[-1]]
    geo.loft(mb, [rings[-1], inner], lambda p, i: w, lambda i, j, pts: "hoop", caps=(False, False), name="ladle")
    for zf in (0.18, 0.80):  # two hoops round the cup
        c = geo.add(bottom, (0.0, 0.0, CUP_H * zf))
        E.frustum(mb, c, (0.0, 0.0, 1.0), CUP_R + 0.025, CUP_R + 0.025, 0.07, w, "hoop", sides=ring, top=False,
                  name="ladle")
    water = [geo.add(geo.add(p, (0.0, 0.0, -0.08)), geo.mul(geo.norm((p[0] - levels[-1][0], p[1] - levels[-1][1], 0.0)), -0.02))
             for p in rings[-1]]
    mb.face([mb.vert(p, w) for p in water], "water", outward=(0.0, 0.0, 1.0))


def build(mb):
    _body(mb)
    _eyes(mb)
    _mouth(mb)
    _arm(mb, ARM_L, ("ArmL1", "ArmL2"), 1)
    _arm(mb, ARM_RJ, ("ArmR1", "ArmR2"), -1)
    _hand(mb, ARM_L[2], ARM_L[3], fwd=(-0.15, -1.0, 0.1), up=(0.0, 0.2, 1.0), bone="HandL", fist=True)
    _hand(mb, ARM_RJ[2], ARM_RJ[3], fwd=(0.05, -1.0, -0.25), up=(0.0, 0.2, 1.0), bone="HandR", fist=False)
    _ladle(mb)
    _streams(mb)
    geo.scale_mesh(mb, S)


# ---------------------------------------------------------------- stand-ins: a rowboat and its crew

BOAT = (0.75, -6.9)  # drawn (x, y) on the water, just in front of the ladle's cup, so the cup doesn't hide it


def preview(mb):
    """Two stand-in sailors in a small rowboat (preview only, never exported), for scale: the umibozu
    looms over them, ladle out."""
    bx, by = BOAT[0] * S, BOAT[1] * S
    w = {"Root": 1.0}
    ax = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    geo.box(mb, (bx, by, 0.6), ax, (2.6, 7.0, 0.6), w, "boat")                 # hull
    for x in (-2.4, 2.4):
        geo.box(mb, (bx + x, by, 1.5), ax, (0.25, 7.0, 0.9), w, "boat_rail")  # sides
    for y in (-2.5, 2.5):
        geo.box(mb, (bx, by + y, 1.9), ax, (2.4, 0.5, 0.15), w, "boat_rail")  # thwarts
    standin.figure(mb, (bx, by - 2.5, 2.05), pose="sit", yaw=180, bone="Root")
    standin.figure(mb, (bx, by + 3.6, 1.2), pose="point", yaw=200, bone="Root", limbs=dict(right_arm=(150, 10)))


PREVIEW_PALETTE = {"boat": (120, 84, 52), "boat_rail": (150, 108, 66)}

# ---------------------------------------------------------------- rig


def _bones():
    out = [
        dict(name="Root", head=(0, 0, 0), tail=(0, -0.6, 0)),
        dict(name="Waist", head=(0, 0, 0.0), tail=(0, -0.05, WAIST_CHEST), parent="Root"),
        dict(name="Chest", head=(0, -0.05, WAIST_CHEST), tail=(0, -0.3, CHEST_HEAD), parent="Waist"),
        dict(name="Head", head=(0, -0.3, CHEST_HEAD), tail=(0, -0.61, 7.1), parent="Chest"),
    ]
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        base, _u, v, o = eye_frame(s)
        for upper in (True, False):  # each lid waits behind its eye and slides out along o to close
            c = geo.add(base, geo.mul(o, EYE_FRONT - LID_PARK))
            out.append(dict(name=("LidUpper" if upper else "LidLower") + L, head=c,
                            tail=geo.add(c, geo.mul(v, 0.15 if upper else -0.15)), parent="Head"))
    for (j, names, hand) in ((ARM_L, ("ArmL1", "ArmL2"), "HandL"), (ARM_RJ, ("ArmR1", "ArmR2"), "HandR")):
        out.append(dict(name=names[0], head=j[0], tail=j[1], parent="Chest"))
        out.append(dict(name=names[1], head=j[1], tail=j[2], parent=names[0]))
        out.append(dict(name=hand, head=j[2], tail=j[3], parent=names[1]))
    out.append(dict(name="Ladle", head=GRIP, tail=geo.add(GRIP, geo.mul(HANDLE_DIR, 1.0)), parent="HandL"))
    return out


BONES = E.scale_bones(_bones(), S)

# ---------------------------------------------------------------- poses


def at(x, y, z):
    return (x * S, y * S, z * S)


def cam(distance, height):
    return dict(distance=distance * S, height=height * S)


def lids(upper=False, lower=False, sides="LR"):
    """Close round lids over their half of each eye: upper alone a sleepy or narrowed stare, lower alone a
    happy squint, both a blink."""
    out = {}
    for L in sides:
        _b, _u, _v, o = eye_frame(1 if L == "L" else -1)
        for closed, name in ((upper, "LidUpper"), (lower, "LidLower")):
            if closed:
                out[name + L] = {"loc": geo.mul(o, LID_PARK * S)}
    return out


OFFER = {"ArmL1": (-22, 0, 4), "ArmL2": (-14, 0, 0), "HandL": (-8, 0, 0)}         # holds the ladle out and up
POUR = {"ArmL1": (-10, 0, 0), "HandL": (0, 32, 0), "Ladle": (0, 26, 0)}           # tips the cup over the boat
LOOM = {"Chest": (12, 0, 0), "Head": (10, 0, 0)}                                   # bows over the boat
REACH = {"ArmR1": (-60, 0, -8), "ArmR2": (-30, 0, 0), "HandR": (-10, 0, 0)}         # the other hand rises

CAMERA = dict(distance=12.5 * S, height=1.0 * S, target=at(0, -0.8, 3.4), lens=35, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=13.5 * S, height=1.0 * S, target=at(0, -1.0, 3.3))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 0)}),
    ("REST 3/4", {"Root": (0, 0, 35)}),
    ("SIDE", {"Root": (0, 0, 90)}),
    ("OFFERS THE LADLE", pose({"Root": (0, 0, 30)}, OFFER)),
    ("POURS", pose({"Root": (0, 0, 40)}, POUR)),
    ("LOOMS", pose({"Root": (0, 0, 30)}, LOOM)),
    ("REACHES", pose({"Root": (0, 0, 20)}, REACH, LOOM)),
    ("FROM BEHIND", {"Root": (0, 0, 180)}),
]
HERO = dict(pose=pose({"Root": (0, 0, 24)}, LOOM), focus=at(0.6, -2.4, 3.0), camera=cam(15.0, -1.2), phone_px=(96, 48))
FOLLOW = dict(pose={"Root": (0, 0, 180)}, focus=at(0, 0.0, 3.4), camera=cam(11.5, 3.0))
EXPRESSIONS = dict(base_pose={"Root": (0, 0, 10)}, focus=at(0, -1.9, 4.9), camera=cam(5.0, 0.3), items=[
    ("NEUTRAL", {}),
    ("BLINK", lids(upper=True, lower=True)),
    ("SLEEPY, PATIENT", lids(upper=True)),
    ("HAPPY SQUINT", lids(lower=True)),
    ("WINK", lids(upper=True, lower=True, sides="R")),
    ("LOOMS", pose(LOOM, lids(upper=True))),
])
DETAILS = [
    dict(label="FACE", pose={}, focus=at(0, -1.9, 4.9), camera=cam(4.6, 0.2)),
    dict(label="INK STREAMS", pose={"Root": (0, 0, 35)}, focus=at(0.6, -1.5, 4.0), camera=cam(4.6, 0.6)),
    dict(label="THE LADLE", pose={"Root": (0, 0, 40)}, focus=at(1.6, -4.6, 1.7), camera=cam(4.6, 1.4)),
    dict(label="HANDS", pose={"Root": (0, 0, -20)}, focus=at(-1.2, -1.8, 1.2), camera=cam(4.6, 0.6)),
    dict(label="THE BOAT UNDER THE LADLE", pose={"Root": (0, 0, 15)}, focus=at(1.2, -6.1, 0.3),
         camera=cam(3.0, 0.8)),
    dict(label="AT THE WATERLINE, FROM BELOW", pose={"Root": (0, 0, 30)}, focus=at(0, -0.6, -0.2),
         camera=cam(6.5, -2.5)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'void',
 'axis': 2,
 'no_head': True,
 'flesh': 'ink',
 'view': {'turn': (0, 0, 32), 'back': (0, 0, -58), 'height': 0.05, 'distance': 1.3}}
