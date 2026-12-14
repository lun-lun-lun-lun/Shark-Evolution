"""Shark-brute "Gnasher", "The Bully": a mini-boss for S to L sharks; prey from XL.

Asked for as Deepwoken's bipedal shark monster; this is our own design for that role (a hulking shark-man
who stomps the seabed and bullies smaller sharks), with a name of our own, Gnasher, and nothing taken from
Deepwoken's creature (D14): not pale-skinned, no coral spikes.

PERSONALITY = "The Bully": dim, brutish and swaggering. Small mean eyes set high under a heavy, low V of a
brow, a huge shark head thrust forward off hunched shoulders, a cocky grin of two rows of teeth with the
upper row hanging over the lower (the brute's overbite), barrel chest out, gorilla arms hanging to the
ground on their knuckles.

- One idea: a shark built like a gorilla. Signature: the head, a massive shark head on a man's hunched
  body, and its big torn dorsal fin standing off the hump like a battle flag.
- Silhouette, pushed: shoulders and hump twice as broad as the hips, arms far longer than the stubby legs,
  the head lower than the hump, a thick tail dragging behind to a heterocercal fin.
- Colour (shark, not pale): dark slate-blue back fading through a mid slate to a pale belly and jaw;
  barnacle crusts and kelp draped on the shoulders (it lives on the seabed and never cleans up); the dull
  yellow eyes are the one warm accent besides the kelp's olive.
- Surfaces (MATERIALS): shark skin (skin), teeth and claws (gloss and shell), barnacles (stone), kelp (wet),
  the mouth wet, the eyes gloss.

Size (brief, 2026-10-31): 13 studs tall from the ground to the dorsal fin's tip, the head's top at about
10. A default avatar (5.2 studs) comes up to its chest; the preview stands one beside it. Vehicle class
(5,000 triangles, 512 map) for a mini-boss, a few per server; aimed under 3,000. Shared stud tiles.

Rig (humanoid, R15 names, so Roblox's tools and animations understand it): LowerTorso, UpperTorso, Head
with Jaw and BrowL/BrowR, Left/Right UpperArm, LowerArm, Hand, UpperLeg, LowerLeg, Foot, and Tail1 to
Tail3. Root sits at the hips, the origin; the ground is at z = -3.75.

Axes: it faces -Y, +Z is up, and its left side is +X. 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import i_creatures as K  # noqa: E402

from studkit import body, geo, standin  # noqa: E402
from studkit import weights as W  # noqa: E402

NAME = "shark-brute"
OBJECT_NAME = "Gnasher"
CLASS = "vehicle"
TEXTURE_SIZE = 512
SEED = 113
PERSONALITY = ("The Bully: dim, brutish and swaggering, small mean eyes under a heavy low V of a brow, a cocky grin "
               "of two rows of teeth with the upper row hanging over the lower, chest out, knuckles on the ground")

GROUND = -3.75
TILE = 1.4
STUD_TILES = dict(size=TILE, parts=["back", "flank", "belly"], variants=3, seed=SEED, ngons=True)

PALETTE = {
    "back": (58, 76, 106),        # dark slate-blue
    "fin": (58, 76, 106),         # the fins: the back's colour on plates of their own (too big for a stud tile)
    "under": (100, 120, 148),     # under the hips, between the legs: flat
    "flank": (100, 120, 148),     # mid slate: the fade
    "belly": (216, 222, 218),     # pale belly and jaw
    "mouth": (104, 30, 44),
    "gum": (150, 50, 66),
    "tooth": (250, 248, 238),
    "tooth_side": (208, 206, 196),
    "eye_white": (250, 246, 230),
    "eye_iris": (214, 192, 58),   # a dull yellow
    "eye_pupil": (20, 18, 24),
    "eye_hi": (255, 255, 250),
    "lid": (92, 112, 140),
    "lash": (30, 34, 44),
    "brow": (40, 48, 66),
    "gill": (34, 40, 54),
    "nostril": (30, 34, 44),
    "claw": (228, 218, 190),
    "web": (84, 102, 128),
    "barnacle": (206, 202, 186),
    "barnacle_hole": (58, 54, 52),
    "kelp": (98, 124, 44),
    "kelp2": (132, 152, 62),
}
PALETTE_PARTS = ["under", "mouth", "gum", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_pupil", "eye_hi", "lid",
                 "lash", "brow", "gill", "nostril", "claw", "web", "barnacle", "barnacle_hole", "kelp", "kelp2"]

MATERIALS = {"back": "skin", "flank": "skin", "belly": "skin", "fin": "skin", "under": "skin", "lid": "skin", "brow": "skin", "web": "wet",
             "mouth": "wet", "gum": "wet", "tooth": "gloss", "tooth_side": "gloss", "claw": "shell",
             "barnacle": "stone", "barnacle_hole": "stone", "kelp": "wet", "kelp2": "wet", "gill": "matte",
             "nostril": "matte", "eye_white": "gloss", "eye_iris": "gloss", "eye_pupil": "gloss",
             "eye_hi": "gloss"}

TINT_PARTS = ["back", "flank", "fin"]
TINTS = [
    ("RUST", (214, 120, 80)),
    ("MOSS", (130, 190, 110)),
    ("GOLDEN", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=(0.65, 0.95)),  # a dark back needs stronger studs
    "flank": dict(field=dict(_FIELD, fill=(0.4, 0.9), chance=0.95), alpha=(0.60, 0.90)),
    "fin": dict(field=dict(_FIELD, size=0.11, fill=(0.4, 0.9), chance=0.9), alpha=(0.65, 0.95),
                kinds={"x": 1, "slash": 2}, chance=0.5, max=1),
    "belly": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.8), alpha=(0.30, 0.55)),
}

UT = {"UpperTorso": 1.0}
LT = {"LowerTorso": 1.0}
HEAD_W = {"Head": 1.0}
JAW_W = {"Jaw": 1.0}

# ---------------------------------------------------------------- torso

# Rings up the body: (z, centre y, half width, half depth). Hips, a pot belly, a barrel chest, broad
# shoulders, then the hump the dorsal fin stands on. The chest leans forward over the hips: a hunch.
TORSO = [(-0.45, 0.30, 1.50, 1.10), (0.55, 0.15, 1.62, 1.22), (1.75, -0.18, 1.98, 1.52),
         (2.95, -0.45, 2.28, 1.66), (4.05, -0.55, 2.48, 1.58), (4.90, -0.22, 1.98, 1.34),
         (5.50, 0.10, 1.22, 0.92), (5.82, 0.22, 0.52, 0.46)]
SIDES = 12


def torso_ring(z, yc, a, b):
    return [(a * math.cos(math.radians(15 + 30 * k)), yc + b * math.sin(math.radians(15 + 30 * k)), z)
            for k in range(SIDES)]


def torso_w(p, *_):
    return W.chain(p[2], ["LowerTorso", "UpperTorso"], [1.55], blend=0.6)


def _torso(mb):
    rings = [torso_ring(*t) for t in TORSO]

    def part(i, j, pts):
        if j == -1:
            return "back" if i > 0 else "under"
        mid = math.radians(30 + 30 * j)
        s = math.sin(mid)
        # the colour line waves a little: the belly rises up the chest, the back comes down the hump
        if s < -0.55 or (s < -0.2 and 1 <= i <= 3):
            return "belly"
        if s > 0.55 or (s > 0.2 and i >= 5):
            return "back"
        return "flank"

    geo.loft(mb, rings, torso_w, part, name="torso")


def torso_surface(z, angle_deg):
    """A point on the torso's surface at height z, at an angle round it (270 is straight ahead)."""
    for lo, hi in zip(TORSO, TORSO[1:]):
        if lo[0] <= z <= hi[0]:
            t = (z - lo[0]) / (hi[0] - lo[0])
            yc, a, b = (lo[k] + (hi[k] - lo[k]) * t for k in (1, 2, 3))
            r = math.radians(angle_deg)
            p = (a * math.cos(r), yc + b * math.sin(r), z)
            n = geo.norm((math.cos(r) / a, math.sin(r) / b, 0.25))
            return p, n
    raise ValueError(z)


# ---------------------------------------------------------------- head

# The upper head: (y, half width, top, lip, lip's half width). The snout overhangs the mouth; the mouth's
# front is narrow and round, its corners turn up (the bully's grin). Rows from the nose back into the
# shoulders.
HEAD = [(-5.35, 0.50, 5.28, 4.98, 0.18), (-5.05, 1.05, 5.82, 4.62, 0.34), (-4.55, 1.42, 6.20, 4.38, 0.86),
        (-3.85, 1.62, 6.42, 4.22, 1.26), (-3.10, 1.70, 6.45, 4.20, 1.46), (-2.55, 1.66, 6.36, 4.32, 1.52),
        (-1.75, 1.55, 6.10, 4.25, 1.45)]
MOUTH_Y = (-5.06, -2.55)  # the mouth's front and its corners
# The lower jaw: (y, half width, lip, bottom, lip's half width). Pale, heavy, a little behind the snout.
JAW = [(-4.85, 0.42, 4.40, 3.78, 0.30), (-4.45, 0.96, 4.21, 3.42, 0.80), (-3.80, 1.36, 4.05, 3.14, 1.20),
       (-3.10, 1.56, 4.01, 3.07, 1.42), (-2.55, 1.58, 4.12, 3.18, 1.50), (-1.80, 1.45, 4.10, 3.45, 1.40)]


def head_half(w, top, lip, lx):
    d = top - lip
    return [(0.36 * w, top), (0.80 * w, top - 0.20 * d), (w, top - 0.62 * d), (0.97 * w, lip + 0.10 * d),
            (lx, lip), (0.40 * lx, lip + 0.05)]


def jaw_half(w, lip, bot, lx):
    d = lip - bot
    return [(0.40 * lx, lip - 0.05), (lx, lip), (w, lip - 0.30 * d), (0.88 * w, bot + 0.22 * d), (0.42 * w, bot)]


def _interp(rows, y, cols):
    for a, b in zip(rows, rows[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return [a[c] + (b[c] - a[c]) * t for c in cols]
    r = rows[0] if y < rows[0][0] else rows[-1]
    return [r[c] for c in cols]


def _head(mb):
    rings = [body.ring_from_half(head_half(w, top, lip, lx), y) for y, w, top, lip, lx in HEAD]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        y = geo.centroid(pts)[1]
        in_mouth = MOUTH_Y[0] < y < MOUTH_Y[1]
        if j == -1:
            return "flank"
        kind, k = body.ring_edge(j, n_half)
        if kind == "top" or k == 0:
            return "back"
        if kind == "bottom" or k == 4:
            return "mouth" if in_mouth else "belly"  # the palate
        if k == 3:
            return "flank" if in_mouth else "belly"
        return "flank"

    geo.loft(mb, rings, lambda p, i: HEAD_W, part, caps=(True, False), name="head")

    rings = [body.ring_from_half(jaw_half(w, lip, bot, lx), y) for y, w, lip, bot, lx in JAW]

    j_half = len(rings[0]) // 2

    def jpart(i, j, pts):
        if j == -1:
            return "belly"
        kind, k = body.ring_edge(j, j_half)
        if kind == "top" or k == 0:
            return "mouth"  # the mouth's floor
        return "belly"

    geo.loft(mb, rings, lambda p, i: JAW_W, jpart, caps=(True, False), name="jaw")


def lip_path(rows, side, front_y):
    """The lip line on one side, from the middle of the mouth's front round to its corner."""
    pts = [(0.0, front_y, rows[0][3] if rows is HEAD else rows[0][2])]
    for r in rows:
        y = r[0]
        if y < front_y - 1e-6 or y > MOUTH_Y[1] + 1e-6:
            continue
        lx = r[4]
        z = r[3] if rows is HEAD else r[2]
        pts.append((lx * side, y, z))
    return pts


def _along(path, t):
    """The point a share t of the way along a polyline, and the direction there."""
    lens = [geo.length(geo.sub(b, a)) for a, b in zip(path, path[1:])]
    total = sum(lens)
    d = t * total
    for (a, b), ln in zip(zip(path, path[1:]), lens):
        if d <= ln or ln == lens[-1]:
            f = min(1.0, d / ln) if ln > 0 else 0.0
            return geo.lerp(a, b, f), geo.norm(geo.sub(b, a))
        d -= ln
    return path[-1], geo.norm(geo.sub(path[-1], path[-2]))


def _teeth(mb):
    """Two rows that interlock, the upper hanging low over the lower (the brute's overbite), and a second
    row of smaller teeth inside the lower jaw: a shark's spare row."""
    for s in (1, -1):
        up = lip_path(HEAD, s, -5.06)
        lo = lip_path(JAW, s, -4.86)
        n = 9
        for k in range(n):
            t = (k + 0.5) / n
            p, d = _along(up, t)
            out = geo.norm(geo.cross(d, (0, 0, 1)))
            if geo.dot(out, (s, -0.3, 0)) < 0:
                out = geo.mul(out, -1.0)
            size = 1.0 - 0.45 * t
            root = geo.add(p, geo.add(geo.mul(out, 0.03), (0, 0, 0.06)))
            geo.tooth(mb, root, d, (0, 0, -1), out, 0.24 * size, 0.40 * size, 0.09, HEAD_W)
        for k in range(n - 1):
            t = (k + 1.0) / n
            p, d = _along(lo, t)
            out = geo.norm(geo.cross(d, (0, 0, 1)))
            if geo.dot(out, (s, -0.3, 0)) < 0:
                out = geo.mul(out, -1.0)
            size = 1.0 - 0.45 * t
            root = geo.add(p, geo.add(geo.mul(out, -0.05), (0, 0, -0.05)))
            geo.tooth(mb, root, d, (0, 0, 1), out, 0.20 * size, 0.30 * size, 0.08, JAW_W)
        # the spare row, inside the lower jaw
        for k in range(5):
            t = (k + 0.6) / 8.0
            p, d = _along(lo, t)
            out = geo.norm(geo.cross(d, (0, 0, 1)))
            if geo.dot(out, (s, -0.3, 0)) < 0:
                out = geo.mul(out, -1.0)
            root = geo.add(p, geo.add(geo.mul(out, -0.24), (0, 0, -0.06)))
            geo.tooth(mb, root, d, (0, 0, 1), out, 0.15, 0.22, 0.07, JAW_W)


EYE_Y, EYE_Z, EYE_SIZE = -3.80, 5.78, 0.25


def head_side(y, z, side):
    """A point on the upper head's upper side (between its chamfer and its widest line) and its normal."""
    w, top, lip, lx = _interp(HEAD, y, (1, 2, 3, 4))
    h = head_half(w, top, lip, lx)
    for (x0, z0), (x1, z1) in ((h[0], h[1]), (h[1], h[2])):
        if min(z0, z1) <= z <= max(z0, z1):
            f = (z - z0) / (z1 - z0)
            x = x0 + (x1 - x0) * f
            n = geo.norm(((z0 - z1) * side, 0.0, x1 - x0))
            return (x * side, y, z), n
    raise ValueError((y, z))


def _face(mb):
    for s in (1, -1):
        p, n = head_side(EYE_Y, EYE_Z, s)
        out = geo.norm(geo.add(n, (0.0, -0.55, 0.05)))
        base = geo.sub(p, geo.mul(out, 0.06))
        fr = K.plate_eye(mb, base, out, (0, 0, 1), EYE_SIZE, HEAD_W, iris=0.62, pupil=0.26, look=(0.10 * s, -0.02),
                         highlights=((0.18, 0.20, 0.12),), depth=0.11, layer=0.007)
        # mean: a lid dropped toward the snout
        K.rest_lid(mb, fr, HEAD_W, cover=0.36, tilt=-22.0 * s, part="lid", lash="lash", lash_w=0.10)
        # a heavy, low brow on the head's chamfer, its front end down: the V
        _brow(mb, s)
        # three gill slits on the side of the head behind the grin
        for k, y in enumerate((-2.42, -2.24, -2.06)):
            gp, gn = head_side(y, 5.20, s)
            up = geo.norm(geo.sub((0, 0.25, 1.0), geo.mul(gn, geo.dot((0, 0.25, 1.0), gn))))
            across = geo.cross(gn, up)
            K.plate(mb, K.polygon(geo.sub(gp, geo.mul(gn, 0.03)), across, up,
                                  [(0.05, 0.42), (-0.05, 0.42), (-0.05, -0.42), (0.05, -0.42)]), gn, 0.05, HEAD_W,
                    "gill", name="gill")
        # a nostril on the snout's underside
        K.plate(mb, K.polygon((0.36 * s, -5.12, 4.80), (1, 0, 0), (0, 1, 0), [(0.12, 0.05), (-0.12, 0.05),
                                                                             (-0.12, -0.05), (0.12, -0.05)]),
                (0, 0, -1), 0.04, HEAD_W, "nostril", name="nostril")


def brow_frame(s):
    w, top, lip, lx = _interp(HEAD, EYE_Y, (1, 2, 3, 4))
    h = head_half(w, top, lip, lx)
    (x0, z0), (x1, z1) = h[0], h[1]
    p0, p1 = (x0 * s, EYE_Y, z0), (x1 * s, EYE_Y, z1)
    n = geo.norm(((z0 - z1) * s, 0.0, x1 - x0))
    return p0, p1, n


def _brow(mb, s):
    p0, p1, n = brow_frame(s)
    down = geo.norm(geo.sub(p1, p0))
    c = geo.add(geo.lerp(p0, p1, 0.97), (0.0, -0.06, 0.0))
    ang = math.radians(34.0)
    along = geo.norm(geo.add(geo.mul((0, -1, 0), math.cos(ang)), geo.mul(down, math.sin(ang))))
    across = geo.norm(geo.cross(n, along))
    if geo.dot(across, down) > 0:
        across = geo.mul(across, -1.0)
    # thick at the back, its front end jutting low over the eye: a heavy, mean V
    outline = [(0.50, 0.02), (0.36, -0.13), (-0.40, -0.12), (-0.46, 0.12), (-0.20, 0.19), (0.30, 0.12)]
    K.plate(mb, K.polygon(geo.sub(c, geo.mul(n, 0.03)), along, across, outline), n, 0.15,
            {"BrowL" if s > 0 else "BrowR": 1.0}, "brow", name="brow")


# ---------------------------------------------------------------- limbs

ARM = [(2.15, -0.70, 4.15), (2.70, -0.92, 3.20), (3.10, -1.12, 2.20), (3.36, -1.34, 1.20), (3.46, -1.56, 0.20),
       (3.44, -1.74, -0.80), (3.30, -1.92, -1.80)]  # shoulder to wrist, left (+X)
ARM_R = [1.02, 0.92, 0.82, 0.66, 0.78, 0.80, 0.58]  # a big shoulder, a bigger forearm: a gorilla's
LEG = [(1.05, 0.30, -0.20), (1.20, 0.02, -1.00), (1.34, -0.22, -1.85), (1.40, -0.08, -2.60), (1.44, 0.06, -3.32)]
LEG_R = [0.98, 0.92, 0.72, 0.70, 0.54]


def _mx(p, s):
    return (p[0] * s, p[1], p[2])


def _arm_w(s):
    up, low, hand = ("LeftUpperArm", "LeftLowerArm", "LeftHand") if s > 0 else \
        ("RightUpperArm", "RightLowerArm", "RightHand")
    table = [W.mix((UT, 0.45), ({up: 1.0}, 0.55)), {up: 1.0}, {up: 1.0}, W.mix(({up: 1.0}, 0.5), ({low: 1.0}, 0.5)),
             {low: 1.0}, {low: 1.0}, W.mix(({low: 1.0}, 0.6), ({hand: 1.0}, 0.4))]
    return lambda p, i: table[i]


def _leg_w(s):
    up, low, foot = ("LeftUpperLeg", "LeftLowerLeg", "LeftFoot") if s > 0 else \
        ("RightUpperLeg", "RightLowerLeg", "RightFoot")
    table = [W.mix((LT, 0.45), ({up: 1.0}, 0.55)), {up: 1.0}, W.mix(({up: 1.0}, 0.5), ({low: 1.0}, 0.5)),
             {low: 1.0}, W.mix(({low: 1.0}, 0.6), ({foot: 1.0}, 0.4))]
    return lambda p, i: table[i]


def _arms(mb):
    for s in (1, -1):
        pts = [_mx(p, s) for p in ARM]
        # back of the arm dark, the inside paler: two tubes' worth of parts by facing isn't worth it, so
        # the arm is the flank's mid slate with the back's dark on its top segment
        K.tube(mb, pts, ARM_R, _arm_w(s), "flank", sides=8, ref=(0, 1, 0), phase=22.5, caps=(False, False),
               part_fn=lambda i: "back" if i == 0 else "flank", name="arm")
        hand = "LeftHand" if s > 0 else "RightHand"
        hw = {hand: 1.0}
        wrist = pts[-1]
        knuckle = _mx((3.24, -2.30, -3.10), s)
        K.tube(mb, [geo.add(wrist, (0, 0, 0.25)), knuckle], [0.60, 0.66], hw, "flank", sides=6, ref=(0, -1, 0),
               phase=0.0, caps=(False, True), name="palm")
        # three curled fingers and a thumb, each ending in a claw, webbed between
        tips = []
        for k, dx in enumerate((-0.42, 0.0, 0.42)):
            base = geo.add(knuckle, (dx * s, -0.30, 0.05))
            mid = geo.add(base, (dx * 0.25 * s, -0.42, -0.22))
            tip = geo.add(mid, (dx * 0.15 * s, -0.20, -0.30))
            K.tube(mb, [base, mid], [0.17, 0.14], hw, "flank", sides=4, ref=(0, 0, 1), phase=45.0, caps=(True, False),
                   name="finger")
            K.cone(mb, mid, tip, 0.15, hw, "claw", sides=4, name="claw")
            tips.append(mid)
        thumb_base = geo.add(knuckle, (-0.55 * s, 0.05, 0.25))
        thumb_mid = geo.add(thumb_base, (-0.20 * s, -0.40, -0.25))
        K.tube(mb, [thumb_base, thumb_mid], [0.16, 0.13], hw, "flank", sides=4, ref=(0, 0, 1), phase=45.0,
               caps=(True, False), name="finger")
        K.cone(mb, thumb_mid, geo.add(thumb_mid, (-0.05 * s, -0.25, -0.20)), 0.14, hw, "claw", sides=4, name="claw")
        roots = [geo.add(knuckle, (dx * s, -0.30, 0.05)) for dx in (-0.42, 0.0, 0.42)]
        for a, b, ra, rb in ((tips[0], tips[1], roots[0], roots[1]), (tips[1], tips[2], roots[1], roots[2])):
            K.sheet(mb, [ra, rb], [geo.lerp(ra, a, 0.8), geo.lerp(rb, b, 0.8)], hw, "web", name="web")
        # a fin blade on the back of the forearm
        e0, e1 = pts[3], pts[5]
        back = geo.norm((0.35 * s, 1.0, 0.1))
        blade = [geo.add(e0, geo.mul(back, 0.55)), geo.add(e1, geo.mul(back, 0.62)),
                 geo.add(geo.lerp(e0, e1, 0.25), geo.mul(back, 1.45))]
        K.plate(mb, blade, geo.norm(geo.cross(geo.sub(e1, e0), back)), 0.12, {
            "LeftLowerArm" if s > 0 else "RightLowerArm": 1.0}, "fin", back=True, name="arm_fin")


def _legs(mb):
    for s in (1, -1):
        pts = [_mx(p, s) for p in LEG]
        K.tube(mb, pts, LEG_R, _leg_w(s), "flank", sides=8, ref=(0, -1, 0), phase=22.5, caps=(False, False),
               name="leg")
        foot = "LeftFoot" if s > 0 else "RightFoot"
        fw = {foot: 1.0}
        x0 = 1.46 * s
        outline = [(x0 + 0.48, 0.55), (x0 + 0.70, -0.25), (x0 + 0.62, -0.80), (x0 - 0.62, -0.80), (x0 - 0.70, -0.25),
                   (x0 - 0.48, 0.55)]
        K.plate(mb, [(x, y, GROUND) for x, y in outline], (0, 0, 1), 0.46, fw, "flank", back=True, name="foot")
        bases, mids = [], []
        for k, dx in enumerate((-0.42, 0.0, 0.42)):
            base = (x0 + dx, -0.70, GROUND + 0.20)
            mid = (x0 + dx * 1.35, -1.32, GROUND + 0.16)
            tip = (x0 + dx * 1.5, -1.70, GROUND + 0.05)
            K.tube(mb, [base, mid], [0.19, 0.16], fw, "flank", sides=4, ref=(0, 0, 1), phase=45.0, caps=(False, False),
                   name="toe")
            K.cone(mb, mid, tip, 0.16, fw, "claw", sides=4, name="claw")
            bases.append(base)
            mids.append(mid)
        for a in range(2):
            K.sheet(mb, [bases[a], bases[a + 1]], [geo.lerp(bases[a], mids[a], 0.85),
                                                   geo.lerp(bases[a + 1], mids[a + 1], 0.85)], fw, "web", name="web")


# ---------------------------------------------------------------- dorsal, tail, crusts and kelp

def _dorsal(mb):
    """The big dorsal fin on the hump, torn: a bite out of its trailing edge and a ragged tip."""
    yz = [(-0.40, 5.50), (0.05, 6.90), (0.45, 8.10), (0.92, 9.25), (1.10, 8.95), (0.98, 8.62), (1.18, 8.40),
          (1.06, 7.92), (1.32, 7.62), (1.28, 7.30), (1.52, 6.80), (1.62, 6.10), (1.40, 5.40)]
    th = 0.16
    pts = [(-th, y, z) for y, z in yz]
    K.plate(mb, pts, (1, 0, 0), 2 * th, UT, "fin", back=True, name="dorsal")


TAIL = [(0.0, 0.95, 0.30), (0.0, 2.10, -0.45), (0.0, 3.25, -1.55), (0.0, 4.25, -2.55), (0.0, 5.05, -3.12)]
TAIL_R = [0.80, 0.66, 0.52, 0.38, 0.26]


def tail_w(p, i):
    table = [LT, W.mix((LT, 0.4), ({"Tail1": 1.0}, 0.6)), {"Tail2": 1.0}, {"Tail3": 1.0}, {"Tail3": 1.0}]
    return table[i]


def _tail(mb):
    K.tube(mb, TAIL, TAIL_R, tail_w, "flank", sides=6, ref=(0, 0, 1), phase=0.0, caps=(False, False),
           part_fn=lambda i: "back", name="tail")
    # a heterocercal fin: the upper lobe long, the lower short
    yz = [(4.70, -2.70), (5.40, -2.35), (6.55, -1.20), (6.20, -2.30), (6.05, -2.95), (6.45, -3.55), (5.55, -3.52),
          (4.90, -3.40)]
    th = 0.10
    K.plate(mb, [(-th, y, z) for y, z in yz], (1, 0, 0), 2 * th, {"Tail3": 1.0}, "fin", back=True, name="caudal")


BARNACLES = [(4.55, 40, 0.22), (4.75, 52, 0.17), (4.35, 30, 0.15), (4.80, 64, 0.20), (4.20, 48, 0.13),
             (4.55, 140, 0.21), (4.30, 128, 0.16), (4.78, 118, 0.14), (3.40, 100, 0.18), (3.10, 84, 0.13)]


def _crusts(mb):
    """Barnacle crusts on the shoulders and the upper back."""
    for z, a, r in BARNACLES:
        p, n = torso_surface(z, a)
        base = geo.sub(p, geo.mul(n, 0.05))
        tip = geo.add(p, geo.mul(n, r * 1.3))
        K.cone(mb, base, tip, r, UT, "barnacle", sides=5, tip_r=r * 0.55, tip_part="barnacle_hole", name="barnacle")
    # and a few on the left forearm
    for t, r in ((0.35, 0.17), (0.55, 0.14), (0.75, 0.15)):
        c = geo.lerp(ARM[4], ARM[5], t)
        n = geo.norm((0.7, -0.4, 0.3))
        p = geo.add(c, geo.mul(n, ARM_R[4] * 0.92))
        K.cone(mb, geo.sub(p, geo.mul(n, 0.05)), geo.add(p, geo.mul(n, r * 1.2)), r, {"LeftLowerArm": 1.0},
               "barnacle", sides=5, tip_r=r * 0.55, tip_part="barnacle_hole", name="barnacle")


KELP = [(20.0, -40.0, 2.4, "kelp"), (40.0, 72.0, 1.9, "kelp2"), (160.0, 214.0, 2.7, "kelp2"),
        (140.0, 106.0, 1.7, "kelp")]  # (angle at the shoulder, angle at the end, length, part)


def _kelp(mb):
    """Strands of kelp draped over the shoulders, lying on the skin down the chest and the back."""
    for a0, a1, length, part in KELP:
        inner, outer = [], []
        for k in range(5):
            t = k / 4.0
            z = 5.05 - length * t
            ang = a0 + (a1 - a0) * t + 6.0 * math.sin(k * 2.3)
            p, n = torso_surface(z, ang)
            p = geo.add(p, geo.mul(n, 0.07 + 0.03 * t))
            r = math.radians(ang)
            tangent = geo.norm((-math.sin(r), math.cos(r), 0.0))
            wv = 0.26 - 0.10 * t
            inner.append(geo.sub(p, geo.mul(tangent, wv)))
            outer.append(geo.add(p, geo.mul(tangent, wv)))
        K.sheet(mb, inner, outer, UT, part, name="kelp")


def build(mb):
    _torso(mb)
    _head(mb)
    _teeth(mb)
    _face(mb)
    _arms(mb)
    _legs(mb)
    _dorsal(mb)
    _tail(mb)
    _crusts(mb)
    _kelp(mb)


# ---------------------------------------------------------------- rig


def _limb_bones(s):
    L = "Left" if s > 0 else "Right"
    a = [_mx(p, s) for p in ARM]
    g = [_mx(p, s) for p in LEG]
    knuckle = _mx((3.24, -2.30, -3.10), s)
    toe = (1.46 * s, -1.30, GROUND + 0.2)
    return [
        dict(name=L + "UpperArm", head=a[0], tail=a[3], parent="UpperTorso"),
        dict(name=L + "LowerArm", head=a[3], tail=a[6], parent=L + "UpperArm"),
        dict(name=L + "Hand", head=a[6], tail=knuckle, parent=L + "LowerArm"),
        dict(name=L + "UpperLeg", head=g[0], tail=g[2], parent="LowerTorso"),
        dict(name=L + "LowerLeg", head=g[2], tail=g[4], parent=L + "UpperLeg"),
        dict(name=L + "Foot", head=g[4], tail=toe, parent=L + "LowerLeg"),
    ]


def _brow_bone(s):
    p0, p1, n = brow_frame(s)
    c = geo.add(geo.lerp(p0, p1, 0.97), (0.0, -0.06, 0.0))
    return dict(name="BrowL" if s > 0 else "BrowR", head=c, tail=geo.add(c, geo.mul(n, 0.5)), parent="Head")


BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, 0, 1.0)),
    dict(name="LowerTorso", head=(0, 0.20, -0.30), tail=(0, -0.10, 1.55), parent="Root"),
    dict(name="UpperTorso", head=(0, -0.10, 1.55), tail=(0, -0.50, 4.60), parent="LowerTorso"),
    dict(name="Head", head=(0, -1.60, 4.70), tail=(0, -5.30, 5.20), parent="UpperTorso"),
    dict(name="Jaw", head=(0, -2.30, 4.30), tail=(0, -4.80, 3.70), parent="Head"),
    _brow_bone(1),
    _brow_bone(-1),
    dict(name="Tail1", head=TAIL[1], tail=TAIL[2], parent="LowerTorso"),
    dict(name="Tail2", head=TAIL[2], tail=TAIL[3], parent="Tail1"),
    dict(name="Tail3", head=TAIL[3], tail=(0.0, 6.2, -2.6), parent="Tail2"),
] + _limb_bones(1) + _limb_bones(-1)


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


def brows(deg):
    """Brows swing on the head's surface: negative is the angry V, positive the dumb raised look."""
    out = {}
    for s, bone in ((1, "BrowL"), (-1, "BrowR")):
        _, _, n = brow_frame(s)
        out[bone] = {"axes": [(n, deg * s)], "loc": (0.0, 0.0, 0.004 * deg)}
    return out


def roar(deg=34):
    return {"Jaw": (deg, 0, 0), "Head": (-12, 0, 0)}


def walk(deg):
    return {"LeftUpperLeg": (deg, 0, 0), "LeftLowerLeg": (-max(0, deg) * 0.8, 0, 0), "RightUpperLeg": (-deg, 0, 0),
            "RightLowerLeg": (-max(0, -deg) * 0.8, 0, 0), "LeftUpperArm": (-deg * 0.6, 0, 0),
            "RightUpperArm": (deg * 0.6, 0, 0), "UpperTorso": (0, 0, deg * 0.25), "Tail1": (0, 0, -deg * 0.4)}


def flex():
    """The swagger: both arms up in a double-biceps flex, chest out, chin up."""
    return {"LeftUpperArm": (0, -95, 0), "LeftLowerArm": {"axes": [((1, 0, 0), -110)]},
            "RightUpperArm": (0, 95, 0), "RightLowerArm": {"axes": [((1, 0, 0), -110)]},
            "UpperTorso": (-8, 0, 0), "Head": (-10, 0, 0)}


def swipe():
    return {"RightUpperArm": {"axes": [((1, 0, 0), -70), ((0, 0, 1), -25)]},
            "RightLowerArm": {"axes": [((1, 0, 0), -30)]}, "UpperTorso": (0, 0, -18), "Jaw": (16, 0, 0)}


def preview(mb):
    # A default avatar beside it, for scale: it comes up to the brute's chest.
    # On its right (-X): clear of it in the front, hero and back views.
    standin.figure(mb, (-8.6, 1.2, GROUND), pose="stand", yaw=20, bone="Root")


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=36.0, height=3.0, target=(0, 0, 2.6), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=34.0, height=4.0, target=(0, -0.5, 2.6))
POSE_TESTS = [
    ("STAND (SWAGGER)", {"Root": (0, 0, 28)}),
    ("ROAR", pose({"Root": (0, 0, 28)}, roar(), brows(-14), {"LeftUpperArm": (0, -30, 0), "RightUpperArm": (0, 30, 0)})),
    ("WALK A", pose({"Root": (0, 0, -60)}, walk(22))),
    ("WALK B", pose({"Root": (0, 0, -60)}, walk(-22))),
    ("SWIPE", pose({"Root": (0, 0, 28)}, swipe(), brows(-12))),
    ("FLEX (SHOWING OFF)", pose({"Root": (0, 0, 20)}, flex(), brows(10), {"Jaw": (6, 0, 0)})),
    ("TAIL SWISH", pose({"Root": (0, 0, 150)}, {"Tail1": (0, 0, 25), "Tail2": (0, 0, 25), "Tail3": (0, 0, 20)})),
]
DETAILS = [
    dict(label="FRONT", pose={}, focus=(0, -1.0, 2.6), camera=dict(distance=30.0, height=2.0)),
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 0.5, 2.6), camera=dict(distance=32.0, height=1.5)),
    dict(label="BACK 3/4", pose={"Root": (0, 0, 150)}, focus=(0, 0.3, 3.0), camera=dict(distance=30.0, height=5.0)),
    dict(label="FACE", pose={"Root": (0, 0, 32)}, focus=(0, -3.9, 5.0), camera=dict(distance=10.0, height=1.0)),
    dict(label="GRIN, FRONT", pose={}, focus=(0, -4.6, 4.6), camera=dict(distance=8.0, height=0.6)),
    dict(label="ROAR", pose=pose({"Root": (0, 0, 30)}, roar(36), brows(-14)), focus=(0, -3.8, 4.6),
         camera=dict(distance=11.0, height=1.2)),
    dict(label="HAND AND FOOT", pose={"Root": (0, 0, 30)}, focus=(2.6, -1.6, -2.6), camera=dict(distance=8.0,
                                                                                               height=1.0)),
    dict(label="SHOULDERS: BARNACLES AND KELP", pose={"Root": (0, 0, 140)}, focus=(0.0, 0.0, 4.6),
         camera=dict(distance=11.0, height=4.0)),
    dict(label="BESIDE AN AVATAR", pose={"Root": (0, 0, 50)}, focus=(-3.0, 0, 2.6), camera=dict(distance=34.0,
                                                                                               height=1.0)),
]
EXPRESSIONS = dict(base_pose={"Root": (0, 0, 30)}, focus=(0, -3.9, 5.2), camera=dict(distance=8.5, height=1.2),
                   items=[("REST (MEAN GRIN)", {}), ("ANGRY", brows(-16)), ("DUMB", pose(brows(18), {"Jaw": (9, 0, 0)})),
                          ("ROAR", pose(roar(34), brows(-16))), ("SNARL", pose({"Jaw": (14, 0, 0)}, brows(-10)))])
HERO = dict(pose=pose({"Root": (0, 0, 32)}, {"UpperTorso": (-6, 0, 4), "Head": (-6, 0, -6), "Jaw": (6, 0, 0)},
                      brows(-6)),
            focus=(0, -0.8, 2.6), camera=dict(distance=30.0, height=4.0), phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'brute',
 'limbs': True,
 'axis': 2,
 'no_head': True,
 'material': 'cartilage',
 'flesh': 'shark',
 'view': {'turn': (0, 0, 32), 'back': (0, 0, -58), 'height': 0.05, 'distance': 1.3}}
