"""Cthulhu: "The Dreamer Awakening", the boss of the Colossal tier, in the advanced stud style.

Designed from the words of H. P. Lovecraft's "The Call of Cthulhu" (1928, public domain in the US), not
from any artist's picture: "a monster of vaguely anthropoid outline, but with an octopus-like head whose
face was a mass of feelers, a scaly, rubbery-looking body, prodigious claws on hind and fore feet, and long,
narrow wings behind"; "a pulpy, tentacled head surmounted a grotesque and scaly body with rudimentary
wings"; "the green, sticky spawn of the stars"; "a mountain walked or stumbled". No references downloaded.

- Archetype: The Dreamer Awakening (ancient dread). It isn't angry; it's waking. Heavy lids hang half over
  eyes that glow a sickly yellow-green round an octopus's bar of a pupil, under a heavy, level brow ridge:
  indifferent, unhurried, unstoppable. The beard of feelers stirs; the claws open.
- Signature: the head. A great octopus mantle swept back over hunched shoulders, two glowing eyes in a
  face that's a mass of feelers hanging over its chest.
- Silhouette (pushed): a hunched giant, the head thrust forward and low between massive shoulders, arms
  long enough to drag, huge clawed hands, thick bent legs on clawed feet, and long, narrow bat's wings
  raised behind like a torn cloak, their tips above its head. Toned down: no tail, no horns, no mouth.
- Colours: dark green-grey, darker on the back and mantle, paler and scalier on the chest; pale suckers
  under the feelers; black claws; leathery green-black wings; cream barnacles and olive and brown weed
  from the deep.
- Surfaces (MATERIALS): rubbery, wet hide; slimy feelers; shell claws; leathery membranes; stony
  barnacles; slick weed; the eyes glow (GLOW_PARTS).

Size (proposed): about 680 studs tall from its feet to its wingtips, its head's crown at 670 (drawn at a
hundredth and scaled up); boss class, macro studs K = 6 (brief). It wades waist-deep in the game.
Axes: it faces -Y, +Z is up, its left side is +X; the origin is at its hips.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

from studkit import geo, paint  # noqa: E402
from studkit import weights as W  # noqa: E402
from studkit.shark import pose  # noqa: E402

import f_mythic as F  # noqa: E402

F.far_camera()  # the review camera must see past 1,000 studs

NAME = "cthulhu"
OBJECT_NAME = "Cthulhu"
CLASS = "boss"
TEXTURE_SIZE = 1024
SEED = 1928
PERSONALITY = ("The Dreamer Awakening (ancient dread): heavy half-open lids over glowing sickly eyes with an "
               "octopus's bar pupils, a level brow ridge, a stirring beard of feelers; indifferent, unhurried, "
               "unstoppable")
SCALE = 95.0  # drawn at a hundredth, built 95 times
K = 6.0  # macro studs: the brief's length / 110; with every plate cut to the tile, 6 is what fits 10,000
TILE = (3.4 * K / 1.4) * 3  # retopo (2026-10-31): one shared tile 3 times as wide, not 2 variants, so plates are cut 3 times less often; studs keep their size
CUT = TILE * 1.25
T = CUT / SCALE  # the tile at the drawn size, for cutting plates
T_HEAD = TILE / SCALE  # the mantle's plates shear as it bulges and sweeps back, so they're cut at one tile

PALETTE = {
    "skin": (64, 86, 74),           # dark green-grey, rubbery
    "skin2": (56, 78, 66),
    "back": (48, 66, 58),
    "chest": (96, 114, 94),         # paler and scalier
    "chest2": (84, 102, 84),
    "head": (62, 86, 74),
    "mantle": (42, 62, 54),         # darker, mottled
    "mantle2": (60, 86, 72),
    "hide": (50, 68, 60),           # flat: caps hidden under the head and between the legs
    "paw": (60, 82, 70),            # flat: hands and feet, too blocky for the stud tiles
    "tentacle": (72, 98, 82),
    "sucker": (150, 160, 126),
    "claw": (30, 34, 30),
    "membrane": (40, 58, 52),
    "wingbone": (74, 90, 80),
    "barnacle": (206, 200, 178),
    "barnacle_hole": (40, 42, 38),
    "weed": (94, 118, 44),
    "kelp": (116, 94, 46),
    "brow": (88, 108, 92),          # a ridge lighter than the hide, or it vanishes
    "eye_white": (210, 255, 118),   # no whites: eyes that glow a sickly yellow-green
    "eye_rim": (20, 28, 24),
    "eye_iris": (150, 232, 64),
    "eye_ring": (238, 255, 160),
    "eye_pupil": (12, 16, 12),      # an octopus's bar
    "eye_hi": (240, 255, 220),
    "lid": (56, 78, 68),
    "lash": (24, 30, 26),
}
PALETTE_PARTS = ["hide", "paw", "tentacle", "sucker", "claw", "membrane", "wingbone", "barnacle", "barnacle_hole", "weed", "kelp",
                 "brow", "eye_white", "eye_rim", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "lid", "lash"]
TILED = ["skin", "skin2", "back", "chest", "chest2", "head", "mantle", "mantle2"]
STUD_TILES = dict(size=TILE, parts=TILED, variants=1, seed=SEED, ngons=True)
GLOW_PARTS = ["eye_white", "eye_iris", "eye_ring"]
GLOW_STRENGTH = 0.55
MATERIALS = {
    "skin": (0.0, 0.45), "skin2": (0.0, 0.45), "back": (0.0, 0.45), "chest": (0.0, 0.5), "chest2": (0.0, 0.5),
    "head": (0.0, 0.45), "hide": (0.0, 0.45), "paw": (0.0, 0.5), "mantle": (0.0, 0.40), "mantle2": (0.0, 0.40), "tentacle": "slime", "sucker": "slime",
    "claw": "shell", "membrane": (0.0, 0.6), "wingbone": "shell", "barnacle": "stone", "barnacle_hole": "stone",
    "weed": "slime", "kelp": "slime", "brow": (0.0, 0.5), "lid": (0.0, 0.45),
    "eye_white": "gloss", "eye_iris": "gloss", "eye_ring": "gloss", "eye_pupil": "gloss", "eye_hi": "gloss",
}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.14)
_SMALL = dict(_FIELD, fill=(0.25, 0.6))
_DARK = (0.75, 0.95)
STAMPS = paint.scale_stamps({
    "skin": dict(field=dict(_FIELD, chance=0.95), alpha=_DARK),
    "skin2": dict(field=dict(_FIELD, chance=0.95), alpha=_DARK),
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_DARK),
    "chest": dict(field=dict(_SMALL, chance=0.9), alpha=(0.5, 0.75)),
    "chest2": dict(field=dict(_SMALL, chance=0.9), alpha=(0.5, 0.75)),
    "head": dict(field=dict(_SMALL, chance=0.9), alpha=_DARK),
    "mantle": dict(field=dict(_FIELD, chance=1.0), alpha=_DARK),
    "mantle2": dict(field=dict(_FIELD, chance=1.0), alpha=_DARK),
}, K)
SHADE = paint.scale_shade(K)


def scatter(i, j, salt=0):
    import random
    return random.Random(i * 7919 + j * 104729 + salt * 1299709).random()


# ---------------------------------------------------------------- torso


def hunch12(w, h):
    """A section with a hunched back: the front (top of the half, toward the frame's up) flatter, the back
    rounder and deeper."""
    return [(0.30 * w, 0.92 * h), (0.74 * w, 0.80 * h), (w, 0.30 * h), (w, -0.45 * h), (0.74 * w, -1.08 * h),
            (0.30 * w, -1.30 * h)]


TORSO = [  # (point on the spine, half width, half depth): hips to neck, leaning forward into a hunch
    ((0.0, 0.30, -0.30), 0.70, 0.50), ((0.0, 0.22, 0.40), 0.84, 0.62), ((0.0, 0.0, 1.15), 0.98, 0.70),
    ((0.0, -0.30, 1.80), 1.06, 0.66), ((0.0, -0.60, 2.20), 0.80, 0.52), ((0.0, -0.86, 2.42), 0.50, 0.38)]
SPINE = ["Hips", "Spine", "Chest", "Neck"]
SPINE_Z = [0.42, 1.18, 2.22]


def spine_w(p, *_):
    return W.chain(p[2], SPINE, SPINE_Z, blend=0.14)


def _torso(mb):
    path, sizes, _ss = F.resample([p for p, _w, _d in TORSO], [(w, d) for _p, w, d in TORSO], 0.62 * T)

    def part(kind, k, s, i, j):
        if kind == "cap":
            return "hide"
        front = kind == "top" or k == 0
        if front and s < 0.86:
            return "chest" if (i + j) % 2 else "chest2"  # paler, scalier
        if kind == "bottom" or k >= 4:
            return "back"
        return "skin" if scatter(i, j) > 0.3 else "skin2"

    F.tube(mb, path, sizes, spine_w, part, half_fn=hunch12, up=F.FWD, name="torso", tile=T)


# ---------------------------------------------------------------- head

HEAD = F.HeadLoft([(2.28, 0.32, 0.30, -1.20), (2.42, 0.54, 0.46, -1.22), (2.66, 0.64, 0.56, -1.18),
                   (2.95, 0.70, 0.66, -1.06), (3.30, 0.75, 0.77, -0.88), (3.65, 0.71, 0.78, -0.66),
                   (3.95, 0.58, 0.66, -0.46), (4.20, 0.38, 0.46, -0.30), (4.36, 0.15, 0.20, -0.24)])
HEAD_W = {"Head": 1.0}


def _head(mb):
    zs = [z for z, *_ in HEAD.st]
    # rings, refined so plates come out about tile-sized along the skin (the mantle slopes, so its plates run
    # longer than the rings' spacing in height)
    rz = [zs[0]]
    for a, b in zip(zs, zs[1:]):
        ra, rb = HEAD.ring(a), HEAD.ring(b)
        gap = max(math.dist(p, q) for p, q in zip(ra, rb))
        n = max(1, math.ceil(gap / T_HEAD - 1e-6))
        rz += [a + (b - a) * k / n for k in range(1, n + 1)]
    path = [(0.0, HEAD.at(z)[2], z) for z in rz]
    sizes = [(HEAD.at(z)[0], HEAD.at(z)[1]) for z in rz]
    frames = [((0.0, 0.0, 1.0), (1.0, 0.0, 0.0), (0.0, -1.0, 0.0)) for _ in rz]  # level rings, front at -Y

    def part(kind, k, s, i, j):
        z = rz[min(i, len(rz) - 1)]
        if kind == "cap":
            return "hide"
        if z > 3.0 or ((kind == "bottom" or k >= 3) and z > 2.7):
            return "mantle" if scatter(i, j, 3) > 0.35 else "mantle2"  # the mottled mantle
        return "head"

    F.tube(mb, path, sizes, lambda p, s: HEAD_W, part, half_fn=F.round12, up=F.FWD, name="head", tile=T_HEAD,
           frames_override=frames)


# The beard: a mass of feelers hanging from the face over the chest, curling at their ends.
BEARD = [  # (angle round the face from the front, length, curl side)
    (-62.0, 1.30, -1), (-38.0, 1.62, 1), (-14.0, 1.86, -1), (10.0, 1.90, 1), (34.0, 1.66, -1), (58.0, 1.34, 1),
    (-24.0, 1.10, 1), (24.0, 1.12, -1)]


def _beard_bone(angle):
    return "BeardM" if abs(angle) < 20 else ("BeardL" if angle > 0 else "BeardR")


def hex6(w, h):
    return [(0.5 * w, h), (w, 0.0), (0.5 * w, -h)]


def _beard(mb):
    for k, (ang, length, curl) in enumerate(BEARD):
        a = math.radians(ang)
        z0 = 2.40 if k < 6 else 2.30
        w, d, yc = HEAD.at(z0)
        root = (0.80 * w * math.sin(a), yc - 0.80 * d * math.cos(a), z0)
        fwd = 0.16 if k < 6 else 0.06
        pts = [root]
        n = 6
        for i in range(1, n + 1):
            t = i / n
            sway = 0.16 * curl * math.sin(t * math.pi * 1.6 + 0.4 * k)
            x = root[0] * (1.0 + 0.55 * t) + sway
            y = root[1] - fwd * math.sin(t * math.pi * 0.8) + 0.30 * t * t
            z = root[2] - length * t
            pts.append((x, y, z))
        # the end curls round, up and out, showing its suckers
        end = pts[-1]
        pts += [(end[0] + 0.10 * curl, end[1] - 0.12, end[2] - 0.04), (end[0] + 0.20 * curl, end[1] - 0.14, end[2] + 0.10),
                (end[0] + 0.20 * curl, end[1] - 0.06, end[2] + 0.20)]
        m = len(pts)
        sizes = [(0.15 * (1.0 - 0.85 * i / (m - 1)) + 0.010, 0.13 * (1.0 - 0.85 * i / (m - 1)) + 0.010) for i in range(m)]
        bone = _beard_bone(ang)

        def w(p, s, bone=bone):
            if s < 0.12:
                return HEAD_W
            return W.chain(s, [bone, bone + "2"], [0.55], blend=0.08)

        def part(kind, kk, s, i, j):
            return "sucker" if (kind == "bottom" or kk == 2) else "tentacle"

        F.tube(mb, pts, sizes, w, part, half_fn=hex6, up=F.FWD, name="beard", caps=(False, True))


# ---------------------------------------------------------------- face

EYE_Z = 2.74
_eye_c, _eye_n = HEAD.point(0.38, EYE_Z, -0.02)
FACE = F.FaceRig(_eye_c, geo.norm(geo.add(_eye_n, (0.05, -0.10, 0.04))), 0.155, lambda p: HEAD_W, parent="Head",
                 iris=0.72, pupil=0.16, pupil_aspect=3.2, look=(0.0, -0.15), sparkle=0, aspect=1.30, round_=0.36,
                 slant=-8.0, ring=(0.55, "eye_ring"), rim=(0.07, "eye_rim"), lid_park=0.30, depth=0.05,
                 layer=0.008, lid_rest=(0.40, 0.10), lid_tilt=(10.0, 0.0), lid_back=0.06,
                 brow=dict(c=HEAD.point(0.40, 2.95, 0.03)[0], n=HEAD.point(0.40, 2.95)[1], d=(-1.0, -0.15, -0.12),
                           half=(0.26, 0.07, 0.08), curve=0.04, taper=0.75))


# ---------------------------------------------------------------- arms and claws

SHOULDER, ELBOW, WRIST = (1.00, -0.28, 1.84), (1.44, -0.70, 0.78), (1.34, -1.30, 0.06)


def _arm(mb, s):
    L = "L" if s > 0 else "R"
    pts = [(p[0] * s, p[1], p[2]) for p in (SHOULDER, ELBOW, WRIST)]

    def w(p, sp):
        if sp < 0.10:
            return W.mix(({"Chest": 1.0}, 1.0 - sp / 0.10), ({"UpperArm" + L: 1.0}, sp / 0.10))
        return W.chain(sp, ["UpperArm" + L, "Forearm" + L], [0.5], blend=0.06)

    def part(kind, k, sp, i, j):
        if kind == "bottom" or k == 2:
            return "back"
        return "skin" if scatter(i, j, 7) > 0.35 else "skin2"

    fine, sizes, _ss = F.resample(pts, [(0.34, 0.32), (0.27, 0.26), (0.22, 0.20)], 0.6 * T)  # the bend's outside runs long
    F.tube(mb, fine, sizes, w, part, half_fn=F.octa, up=(0, -1, 0.3), name="arm", tile=T, caps=(False, False))
    _hand(mb, s, pts[2], geo.norm(geo.sub(pts[2], pts[1])))


def _hand(mb, s, wrist, d):
    """A huge clawed hand, fingers splayed forward and down, each ending in a long hooked black claw."""
    L = "L" if s > 0 else "R"
    side = geo.norm(geo.cross(d, (0, -1, 0)))
    if side[0] * s < 0:
        side = geo.mul(side, -1.0)
    fwd = geo.norm(geo.cross(side, d))
    if fwd[1] > 0:
        fwd = geo.mul(fwd, -1.0)
    hw = {"Hand" + L: 1.0}
    palm = geo.add(wrist, geo.mul(d, 0.14))
    geo.box(mb, palm, (side, fwd, d), (0.10, 0.20, 0.15), hw, "paw", name="palm")
    for k, spread in enumerate((-0.6, -0.2, 0.2, 0.6)):
        base = geo.add(palm, geo.add(geo.mul(d, 0.12), geo.mul(fwd, 0.15 * spread / 0.6)))
        dirn = geo.norm(geo.add(geo.add(d, geo.mul(fwd, 0.45 + 0.35 * spread)), geo.mul(side, 0.12 * spread * s)))
        knuckle = geo.add(base, geo.mul(dirn, 0.32))
        dir2 = geo.norm(geo.sub(dirn, geo.mul(side, 0.25 * s)))  # curling in toward the palm
        tip = geo.add(knuckle, geo.mul(dir2, 0.26))
        fw = {"Fingers" + L: 1.0}
        F.tube(mb, [base, knuckle, tip], [(0.085, 0.08), (0.07, 0.066), (0.06, 0.056)],
               lambda p, sp, hw=hw, fw=fw: hw if sp < 0.3 else fw, lambda *a: "paw", half_fn=F.octa, up=fwd,
               name="finger", caps=(False, False))
        dir3 = geo.norm(geo.sub(dir2, geo.mul(side, 0.6 * s)))  # the claw hooks in further
        hook = geo.add(tip, geo.mul(geo.norm(geo.add(dir2, dir3)), 0.20))
        claw_tip = geo.add(hook, geo.mul(dir3, 0.18))
        F.tube(mb, [geo.sub(tip, geo.mul(dir2, 0.03)), hook, claw_tip], [(0.07, 0.065), (0.04, 0.036), (0.004, 0.004)],
               lambda p, sp, fw=fw: fw, lambda *a: "claw", half_fn=F.square, up=fwd, name="claw", caps=(False, False))
    # the thumb, on the inside
    tb = geo.add(palm, geo.mul(side, -0.14))
    tdir = geo.norm(geo.add(geo.add(d, geo.mul(side, -0.6)), geo.mul(fwd, 0.6)))
    tt = geo.add(tb, geo.mul(tdir, 0.24))
    F.tube(mb, [tb, tt], [(0.07, 0.07), (0.055, 0.055)], lambda p, sp: hw, lambda *a: "paw", half_fn=F.octa, up=fwd,
           name="finger", caps=(False, False))
    F.tube(mb, [tt, geo.add(tt, geo.mul(tdir, 0.18))], [(0.05, 0.05), (0.004, 0.004)], lambda p, sp: hw,
           lambda *a: "claw", half_fn=F.square, up=fwd, name="claw", caps=(False, False))


# ---------------------------------------------------------------- legs and clawed feet

HIP, KNEE, ANKLE = (0.50, 0.42, -0.20), (0.66, -0.22, -1.22), (0.70, 0.34, -2.20)


def _leg(mb, s):
    L = "L" if s > 0 else "R"
    pts = [(p[0] * s, p[1], p[2]) for p in (HIP, KNEE, ANKLE)]

    def w(p, sp):
        if sp < 0.08:
            return W.mix(({"Hips": 1.0}, 1.0 - sp / 0.08), ({"Thigh" + L: 1.0}, sp / 0.08))
        return W.chain(sp, ["Thigh" + L, "Shin" + L], [0.5], blend=0.06)

    def part(kind, k, sp, i, j):
        if kind == "bottom" or k == 2:
            return "back"
        return "skin" if scatter(i, j, 11) > 0.35 else "skin2"

    fine, sizes, _ss = F.resample(pts, [(0.42, 0.42), (0.30, 0.30), (0.22, 0.22)], 0.75 * T)
    F.tube(mb, fine, sizes, w, part, half_fn=F.octa, up=(0, -1, 0), name="leg", tile=T, caps=(False, False))
    # the foot: a heel and three clawed toes splayed forward
    fw = {"Foot" + L: 1.0}
    heel = (pts[2][0], pts[2][1] + 0.05, -2.48)
    geo.box(mb, (pts[2][0], pts[2][1] - 0.12, -2.42), ((1, 0, 0), (0, -1, 0), (0, 0, 1)), (0.24, 0.30, 0.14), fw, "paw",
            name="foot")
    for k, spread in enumerate((-0.45, 0.0, 0.45)):
        base = (pts[2][0] + 0.15 * spread * s, pts[2][1] - 0.36, -2.45)
        dirn = geo.norm((0.6 * spread * s, -1.0, -0.20))
        tip = geo.add(base, geo.mul(dirn, 0.30))
        F.tube(mb, [base, tip], [(0.09, 0.08), (0.07, 0.06)], lambda p, sp: fw, lambda *a: "paw", half_fn=F.octa,
               up=(0, 0, 1), name="toe", caps=(False, False))
        claw = geo.add(tip, geo.mul(geo.norm(geo.add(dirn, (0, 0, -0.5))), 0.20))
        F.tube(mb, [tip, claw], [(0.06, 0.05), (0.004, 0.004)], lambda p, sp: fw, lambda *a: "claw", half_fn=F.square,
               up=(0, 0, 1), name="claw", caps=(False, False))
    _ = heel


# ---------------------------------------------------------------- wings

WING_ROOT, WING_WRIST = (0.42, 0.52, 1.78), (1.30, 1.00, 3.25)
WING_TIPS = [(2.20, 1.30, 4.30), (2.62, 1.44, 3.30), (2.30, 1.36, 2.10)]
WING_BACK = (0.55, 0.62, 0.70)


def _wing(mb, s):
    L = "L" if s > 0 else "R"
    m = lambda p: (p[0] * s, p[1], p[2])  # noqa: E731
    root, wrist, back = m(WING_ROOT), m(WING_WRIST), m(WING_BACK)
    tips = [m(t) for t in WING_TIPS]
    w1, w2 = {"Wing" + L: 1.0}, {"Wing" + L + "2": 1.0}
    F.tube(mb, [root, wrist], [(0.11, 0.11), (0.08, 0.08)], lambda p, sp: w1 if sp > 0.15 else {"Chest": 1.0},
           lambda *a: "wingbone", half_fn=F.octa, up=(0, -1, 0), name="wingbone", caps=(False, True))
    for t in tips:
        F.tube(mb, [wrist, t], [(0.06, 0.06), (0.012, 0.012)], lambda p, sp: w2, lambda *a: "wingbone",
               half_fn=F.square, up=(0, -1, 0), name="wingbone", caps=(False, False))
    # the membrane, scalloped between the fingers, back to the body
    n = geo.norm(geo.cross(geo.sub(tips[0], wrist), geo.sub(tips[2], wrist)))
    if n[1] > 0:
        n = geo.mul(n, -1.0)

    def dip(a, b, k=0.32):
        return geo.lerp(geo.lerp(a, b, 0.5), wrist, k)

    def wts(p):
        return w2 if math.dist(p, wrist) > 0.2 else w1

    F.sheet(mb, [wrist, tips[0], dip(tips[0], tips[1]), tips[1]], n, wts, "membrane")
    F.sheet(mb, [wrist, tips[1], dip(tips[1], tips[2]), tips[2]], n, wts, "membrane")
    F.sheet(mb, [wrist, tips[2], dip(tips[2], back, 0.25), back, root], n,
            lambda p: w1 if math.dist(p, back) > 0.3 and math.dist(p, root) > 0.3 else {"Chest": 1.0}, "membrane")


# ---------------------------------------------------------------- barnacles and weed

def _torso_point(f, theta, side=1):
    return F.tube_point([p for p, _w, _d in TORSO], [(w, d) for _p, w, d in TORSO], hunch12, f, theta, side, F.FWD)


def _arm_point(f, theta, side=1):
    pts = [(p[0] * side, p[1], p[2]) for p in (SHOULDER, ELBOW, WRIST)]
    return F.tube_point(pts, [(0.34, 0.32), (0.27, 0.26), (0.22, 0.20)], F.octa, f, theta, 1, (0, -1, 0.3))


def _head_point(z, ang, side=1):
    """A point on the head's skin at height z, ang degrees round from the front toward the given side."""
    w, d, yc = HEAD.at(z)
    half = F.round12(w, d)
    a = math.radians(ang)
    hit = F._ray_hit([(x, -f) for x, f in half], 0.0, math.sin(a), -math.cos(a))  # (x, -forward)
    x, nf, (x1, z1, x2, z2) = hit
    nx, nz = (z2 - z1), -(x2 - x1)
    if nx * x + nz * nf < 0:
        nx, nz = -nx, -nz
    return (x * side, yc + nf, z), geo.norm((nx * side, nz, 0.25))


def _clusters():
    """Barnacles in clusters on the shoulders, the hunch, the mantle and the forearms: (point, normal,
    size, bone)."""
    out = []
    for side in (1, -1):
        for f, th, r in ((0.84, 120, 0.11), (0.80, 135, 0.08), (0.88, 128, 0.07), (0.62, 160, 0.09),
                         (0.66, 150, 0.06), (0.45, 170, 0.07)):
            p, nn = _torso_point(f, th, side)
            out.append((p, nn, r, spine_w(p)))
        for f, th, r in ((0.55, 100, 0.07), (0.62, 110, 0.05), (0.80, 95, 0.06)):
            p, nn = _arm_point(f, th, side)
            out.append((p, nn, r, {"Forearm" + ("L" if side > 0 else "R"): 1.0}))
    for z, ang, side, r in ((3.80, 150, 1, 0.10), (3.92, 165, 1, 0.07), (3.70, 130, -1, 0.09), (3.55, 160, -1, 0.06),
                            (3.25, 120, 1, 0.07), (4.10, 175, 1, 0.06)):
        p, nn = _head_point(z, ang, side)
        out.append((p, nn, r, HEAD_W))
    return out


WEED = [  # (start, direction it hangs, length, bone, part)
    ((0.92, -0.20, 2.02), (0.2, -0.1, -1.0), 0.95, "Chest", "weed"), ((-0.88, -0.10, 2.02), (-0.2, 0.0, -1.0), 0.80, "Chest", "kelp"),
    ((0.70, 0.05, 2.15), (0.3, -0.4, -1.0), 0.70, "Chest", "kelp"), ((-0.65, 0.05, 2.18), (-0.3, -0.4, -1.0), 0.85, "Chest", "weed"),
    ((1.40, -0.80, 0.60), (0.1, 0.0, -1.0), 0.65, "ForearmL", "weed"), ((-1.38, -0.82, 0.62), (-0.1, 0.0, -1.0), 0.60, "ForearmR", "kelp"),
    ((1.30, 1.02, 3.20), (0.0, 0.1, -1.0), 0.95, "WingL2", "kelp"), ((-1.30, 1.02, 3.20), (0.0, 0.1, -1.0), 0.85, "WingR2", "weed"),
    ((0.42, -0.62, 3.80), (0.3, -0.4, -1.0), 0.75, "Head", "weed"), ((-0.50, -0.58, 3.70), (-0.4, -0.3, -1.0), 0.60, "Head", "kelp"),
    ((0.15, -0.30, 4.15), (0.2, 0.6, -1.0), 0.70, "Head", "weed"),
    ((0.0, 0.50, -0.20), (0.0, 0.3, -1.0), 0.60, "Hips", "kelp"),
]


def _barnacle(mb, c, n, r, weights):
    """A barnacle: a four-sided cone with its top cut off into a dark hole."""
    n = geo.norm(n)
    u = geo.norm(geo.cross(n, (0.3, 0.2, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0)))
    v = geo.cross(n, u)
    base = [geo.add(c, geo.add(geo.mul(u, r * x), geo.mul(v, r * y))) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))]
    top = [geo.add(geo.add(c, geo.mul(n, r * 1.1)), geo.add(geo.mul(u, r * 0.45 * x), geo.mul(v, r * 0.45 * y)))
           for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))]
    mid = geo.add(c, geo.mul(n, r * 0.4))
    for i in range(4):
        j = (i + 1) % 4
        mb.face([mb.vert(p, weights) for p in (base[i], base[j], top[j], top[i])], "barnacle", inside=mid)
    mb.face([mb.vert(p, weights) for p in top], "barnacle_hole", outward=n)


WEED = [  # (start, direction it hangs, length, bone, part)
    ((0.92, -0.20, 2.02), (0.2, -0.1, -1.0), 0.75, "Chest", "weed"), ((-0.88, -0.10, 2.02), (-0.2, 0.0, -1.0), 0.62, "Chest", "kelp"),
    ((1.40, -0.80, 0.60), (0.1, 0.0, -1.0), 0.55, "ForearmL", "weed"), ((-1.38, -0.82, 0.62), (-0.1, 0.0, -1.0), 0.50, "ForearmR", "kelp"),
    ((1.30, 1.02, 3.20), (0.0, 0.1, -1.0), 0.80, "WingL2", "kelp"), ((-1.30, 1.02, 3.20), (0.0, 0.1, -1.0), 0.70, "WingR2", "weed"),
    ((0.30, -0.55, 3.90), (0.3, -0.3, -1.0), 0.55, "Head", "weed"), ((-0.45, -0.60, 3.70), (-0.4, -0.3, -1.0), 0.45, "Head", "weed"),
    ((0.0, 0.50, -0.20), (0.0, 0.3, -1.0), 0.60, "Hips", "kelp"),
]


def _weed(mb, start, d, length, bone, part):
    """A ribbon of weed hanging and waving: two-sided, wider in the middle."""
    d = geo.norm(d)
    across = geo.norm(geo.cross(d, (0.0, -1.0, 0.0))) if abs(d[1]) < 0.9 else (1.0, 0.0, 0.0)
    n = geo.norm(geo.cross(across, d))
    pts = []
    for i in range(5):
        t = i / 4
        wave = 0.06 * math.sin(t * math.pi * 2.0)
        c = geo.add(geo.add(start, geo.mul(d, length * t)), geo.mul(n, wave))
        half = 0.05 * (0.6 + math.sin(t * math.pi) * 0.8) * (1.0 - 0.6 * t)
        pts.append((geo.add(c, geo.mul(across, half)), geo.sub(c, geo.mul(across, half))))
    wgt = {bone: 1.0}
    for (a1, b1), (a2, b2) in zip(pts, pts[1:]):
        F.sheet(mb, [a1, a2, b2, b1], n, wgt, part)


def build(mb):
    _torso(mb)
    _head(mb)
    _beard(mb)
    FACE.build(mb)
    for s in (1, -1):
        _arm(mb, s)
        _leg(mb, s)
        _wing(mb, s)
    for c, nn, r, w in _clusters():
        _barnacle(mb, geo.sub(c, geo.mul(nn, 0.25 * r)), nn, r, w)
    for start, d, length, bone, part in WEED:
        _weed(mb, start, d, length, bone, part)
    geo.scale_mesh(mb, SCALE)


# ---------------------------------------------------------------- rig


def _limb_bones(s):
    L = "L" if s > 0 else "R"
    m = lambda p: (p[0] * s, p[1], p[2])  # noqa: E731
    sh, el, wr = m(SHOULDER), m(ELBOW), m(WRIST)
    hip, kn, an = m(HIP), m(KNEE), m(ANKLE)
    d = geo.norm(geo.sub(wr, el))
    hand = geo.add(wr, geo.mul(d, 0.35))
    out = [dict(name="UpperArm" + L, head=sh, tail=el, parent="Chest"),
           dict(name="Forearm" + L, head=el, tail=wr, parent="UpperArm" + L),
           dict(name="Hand" + L, head=wr, tail=hand, parent="Forearm" + L),
           dict(name="Fingers" + L, head=hand, tail=geo.add(hand, geo.mul(geo.norm(geo.add(d, (0, -0.8, 0))), 0.4)),
                parent="Hand" + L),
           dict(name="Thigh" + L, head=hip, tail=kn, parent="Hips"),
           dict(name="Shin" + L, head=kn, tail=an, parent="Thigh" + L),
           dict(name="Foot" + L, head=an, tail=(an[0], an[1] - 0.6, -2.5), parent="Shin" + L),
           dict(name="Wing" + L, head=m(WING_ROOT), tail=m(WING_WRIST), parent="Chest"),
           dict(name="Wing" + L + "2", head=m(WING_WRIST), tail=m(WING_TIPS[1]), parent="Wing" + L)]
    return out


_BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -0.5, 0)),
    dict(name="Hips", head=(0, 0.30, -0.30), tail=(0, 0.22, 0.42), parent="Root"),
    dict(name="Spine", head=(0, 0.22, 0.42), tail=(0, 0.0, 1.18), parent="Hips"),
    dict(name="Chest", head=(0, 0.0, 1.18), tail=(0, -0.60, 2.22), parent="Spine"),
    dict(name="Neck", head=(0, -0.60, 2.22), tail=(0, -0.90, 2.45), parent="Chest"),
    dict(name="Head", head=(0, -0.90, 2.45), tail=(0, -0.80, 3.70), parent="Neck"),
    dict(name="BeardL", head=(0.30, -1.55, 2.40), tail=(0.38, -1.62, 1.55), parent="Head"),
    dict(name="BeardL2", head=(0.38, -1.62, 1.55), tail=(0.45, -1.55, 0.70), parent="BeardL"),
    dict(name="BeardM", head=(0.0, -1.62, 2.40), tail=(0.0, -1.66, 1.45), parent="Head"),
    dict(name="BeardM2", head=(0.0, -1.66, 1.45), tail=(0.0, -1.55, 0.50), parent="BeardM"),
    dict(name="BeardR", head=(-0.30, -1.55, 2.40), tail=(-0.38, -1.62, 1.55), parent="Head"),
    dict(name="BeardR2", head=(-0.38, -1.62, 1.55), tail=(-0.45, -1.55, 0.70), parent="BeardR"),
] + _limb_bones(1) + _limb_bones(-1) + FACE.bones()
BONES = [dict(b, head=geo.mul(b["head"], SCALE), tail=geo.mul(b["tail"], SCALE)) for b in _BONES]

# ---------------------------------------------------------------- poses


def S(p):
    """A pose drawn at the drawn size: scale its moves ("loc") to the built size."""
    out = {}
    for k, v in p.items():
        if isinstance(v, dict) and "loc" in v:
            v = dict(v, loc=geo.mul(v["loc"], SCALE))
        out[k] = v
    return out


def at(x, y, z):
    return (x * SCALE, y * SCALE, z * SCALE)


def cam(distance, height):
    return dict(distance=distance * SCALE, height=height * SCALE)


def writhe(a, phase=0.0):
    out = {}
    for k, n in enumerate(("BeardL", "BeardM", "BeardR")):
        ph = math.radians(phase) + k * 1.3
        out[n] = (a * math.sin(ph), 0.0, 0.6 * a * math.cos(ph))
        out[n + "2"] = (1.4 * a * math.sin(ph + 1.0), 0.0, a * math.cos(ph + 1.0))
    return out


AWAKE = S(pose(FACE.wide(), FACE.brows(-4)))
WADE = pose({"ThighL": (-30, 0, 0), "ShinL": (28, 0, 0), "ThighR": (22, 0, 0), "ShinR": (14, 0, 0),
             "FootR": (-20, 0, 0), "UpperArmL": (24, 0, -6), "UpperArmR": (-30, 0, 8), "ForearmR": (-26, 0, 0),
             "Neck": (6, 0, 0), "WingL": (0, -8, 0), "WingR": (0, 8, 0)}, writhe(10, 30))
REACH = pose({"UpperArmR": (-62, 0, 14), "ForearmR": (-20, 0, 0), "FingersR": (-30, 0, 0), "Chest": (8, 0, -8),
              "Neck": (4, 0, -8)}, writhe(12, 100))
RISE = pose({"Chest": (-14, 0, 0), "Neck": (-16, 0, 0), "Head": (-10, 0, 0), "UpperArmL": (-30, -55, 0),
             "UpperArmR": (-30, 55, 0), "ForearmL": (-40, 0, 0), "ForearmR": (-40, 0, 0), "FingersL": (20, 0, 0),
             "FingersR": (20, 0, 0), "WingL": (0, 34, 0), "WingR": (0, -34, 0), "WingL2": (0, 18, 0),
             "WingR2": (0, -18, 0)}, writhe(18, 200), AWAKE)

CAMERA = dict(distance=19.0 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.8), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=17.0 * SCALE, height=1.4 * SCALE, target=at(0, 0, 0.8))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 24)}),
    ("SIDE", {"Root": (0, 0, -90)}),
    ("BACK", {"Root": (0, 0, 160)}),
    ("WADE", pose(WADE, {"Root": (8, 0, 30)})),
    ("REACH", pose({"Root": (0, 0, 20)}, REACH)),
    ("AWAKENING", pose({"Root": (0, 0, 10)}, RISE)),
    ("WRITHE", pose({"Root": (0, 0, 30)}, writhe(26, 0))),
    ("WINGS SPREAD", pose({"Root": (0, 0, 160)}, {"WingL": (0, 42, 0), "WingR": (0, -42, 0), "WingL2": (0, 24, 0),
                                                   "WingR2": (0, -24, 0)})),
]
HERO = dict(pose=pose(WADE, REACH, AWAKE, {"Root": (10, 0, 22), "WingL": (0, 16, 0), "WingR": (0, -16, 0)}),
            focus=at(0, -0.4, 1.1), camera=cam(13.5, -1.2), phone_px=(96, 48))  # low: a mountain walking
FOLLOW = dict(pose=pose(WADE, {"Root": (6, 0, 180)}), focus=at(0, 0.0, 1.4), camera=cam(13.0, 4.0))
EXPRESSIONS = dict(
    base_pose={"Root": (0, 0, 18)}, focus=at(0, -1.2, 2.75), camera=cam(3.4, 0.25),
    items=[
        ("DREAMING", {}),
        ("STIRRING", S(writhe(14, 60))),
        ("LOOK DOWN", S(FACE.look(up=-1.0))),
        ("LOOK AROUND", S(FACE.side_look(1.0))),
        ("BLINK", S(FACE.lids(upper=True, lower=True))),
        ("AWAKE", S(pose(FACE.wide(), FACE.brows(-6), writhe(10, 120)))),
        ("WRATH", S(pose(FACE.wide(), FACE.brows(18), writhe(24, 200)))),
        ("SLEEP", S(FACE.lids(upper=True))),
        ("NOTICED YOU", S(pose(FACE.wide(), FACE.side_look(-1.0), FACE.brows(8)))),
    ])
DETAILS = [
    dict(label="FACE", pose={"Root": (0, 0, 0)}, focus=at(0, -1.3, 2.7), camera=cam(3.6, 0.3)),
    dict(label="FACE 3/4", pose={"Root": (0, 0, 40)}, focus=at(0, -1.2, 2.7), camera=cam(3.8, 0.4)),
    dict(label="CLAWED HAND", pose={"Root": (0, 0, 30)}, focus=at(-1.3, -1.7, -0.2), camera=cam(2.8, 0.6)),
    dict(label="WINGS FROM BEHIND", pose={"Root": (0, 0, 170)}, focus=at(0, 0.8, 2.6), camera=cam(7.0, 1.0)),
    dict(label="BARNACLES AND WEED", pose={"Root": (0, 0, 120)}, focus=at(0.6, 0.2, 2.0), camera=cam(3.4, 0.8)),
    dict(label="CLAWED FEET", pose={"Root": (0, 0, 30)}, focus=at(0, -0.3, -2.3), camera=cam(3.6, 0.6)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'brute',
 'limbs': True,
 'axis': 2,
 'no_head': True,
 'flesh': 'cthulhu',
 'view': {'turn': (0, 0, 32), 'back': (0, 0, -58), 'height': 0.05, 'distance': 1.3},
 'palette': {'bone': (42, 38, 34), 'bone_dark': (30, 42, 34)}}
