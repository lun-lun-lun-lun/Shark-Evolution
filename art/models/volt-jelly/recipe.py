"""Volt-jelly, "The Live Wire": a hazard that shocks M to XL sharks; XXL sharks eat it.

Asked for as Deepwoken's electric jellyfish; this is our own design for that role (an electric jelly that
zaps whatever brushes it), built from what jellyfish look like and the idea of a live wire, with nothing
taken from Deepwoken's creature (D14). Its name is ours.

PERSONALITY = "The Live Wire": hyperactive and crackling. Cute but jittery: big round eyes wide open with
small electric-yellow irises darting about (two eye bones), brows hiked up with their inner ends raised, a
zig-zag grin like a spark, and little lightning bolts for blush.

- One idea: a jellyfish that is a live wire. Signature: lightning everywhere it can be. Glowing zig-zag
  veins crack down the bell from the crown to a rim of charged beads, its long tentacles are lightning
  bolts (long strokes and short jogs, not waves) and its four oral arms are coiled like phone wires.
- Silhouette, pushed: a tall light-bulb bell (the existing jellyfish's is a low pastel dome, 1.5 studs),
  bolts hanging straight down from a ring of sparks, curly wires in the middle.
- Colour: an electric blue-violet bell over a darker underside; the lightning in cyan-white and the
  tentacles in electric blue, all glowing (GLOW_PARTS); the one warm accent is the yellow of the irises and
  the cheek bolts.
- Surfaces (MATERIALS): the bell and arms are jelly (slime); the veins gloss; the beads glass; the eyes gloss.

Size (brief, 2026-10-31): the bell 5 studs across, 16 studs from its crown to the tentacles' tips. It's a
prop (1,500 triangles, 256 map) and ships a rigid copy too, since a swarm can be in view. The bell's
plates share stud tiles: a 5-stud bell is too big for fixed-size studs in a 256 map.

Rig: the game bobs the bell by CFrame. Oral bounces the coiled arms, TentaclesA and TentaclesB (every other
bolt) crackle against each other, and EyeL and EyeR dart the irises across the whites.

Axes: the face looks to -Y, +Z is up, the model's left is +X. 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import i_creatures as K  # noqa: E402

from studkit import geo  # noqa: E402
from studkit import weights as W  # noqa: E402

NAME = "volt-jelly"
OBJECT_NAME = "VoltJelly"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 61
EXPORTS = [dict(suffix="_rigid")]
PERSONALITY = ("The Live Wire: hyperactive and crackling, cute but jittery: big eyes wide open with small darting "
               "yellow irises, brows hiked up, a zig-zag spark of a grin and lightning-bolt blush")

TILE = 1.4
STUD_TILES = dict(size=TILE, parts=["bell", "under"], variants=3, seed=SEED)

PALETTE = {
    "bell": (118, 96, 232),       # electric blue-violet
    "under": (84, 66, 190),
    "vein": (156, 246, 255),      # the lightning: cyan-white
    "bead": (230, 252, 255),
    "tentacle": (104, 190, 255),  # electric blue bolts
    "coil": (196, 150, 255),      # violet wires
    "eye_white": (250, 248, 240),
    "eye_iris": (255, 208, 56),   # electric yellow: the one warm accent
    "eye_ring": (255, 244, 186),
    "eye_pupil": (26, 18, 46),
    "eye_hi": (255, 255, 255),
    "brow": (40, 28, 104),
    "mouth": (34, 18, 62),
    "cheek": (255, 220, 84),
}
PALETTE_PARTS = ["vein", "bead", "tentacle", "coil", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi",
                 "brow", "mouth", "cheek"]

GLOW_PARTS = ["vein", "bead", "tentacle", "coil", "cheek"]
GLOW_STRENGTH = 0.5  # the jellyfish's 0.45 kept the colours; 1.6 blew them out to white

# Jelly, but not slime's 0.18: on the bell's big flat plates that mirrored the sky as white patches.
MATERIALS = {"bell": (0.0, 0.42), "under": (0.0, 0.42), "tentacle": "slime", "coil": "gloss", "vein": "gloss",
             "bead": "glass", "cheek": "gloss", "eye_white": "gloss", "eye_iris": "gloss", "eye_ring": "gloss",
             "eye_pupil": "gloss", "eye_hi": "gloss", "brow": "slime", "mouth": "wet"}

TINT_PARTS = ["bell", "under"]  # the lightning stays the same in every variant: it's the signature
TINTS = [
    ("PINK", (255, 150, 220)),
    ("TEAL", (110, 236, 214)),
    ("RED", (255, 120, 110)),
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = {
    "bell": dict(field=dict(_FIELD, chance=1.0), alpha=(0.50, 0.80)),
    "under": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.8), alpha=(0.30, 0.55)),
}

BELL_W = {"Bell": 1.0}

# ---------------------------------------------------------------- bell

# (z, radius) from the crown down to the lip, then back up under the bell: a tall light bulb, one
# closed piece. 12 sides, with a corner at the front (-Y), so the face sits on the two plates either
# side of it and the zig-zag grin folds over the corner.
RINGS = [(2.80, 0.62), (2.58, 1.40), (2.10, 2.08), (1.10, 2.52), (0.30, 2.58), (0.00, 2.44),
         (0.14, 1.96), (0.40, 1.20), (0.52, 0.48)]
LIP = 5  # the lip ring; rings past it run back under the bell
SIDES = 12
HALF = math.radians(180.0 / SIDES)


def ang(k):
    return math.radians(360.0 * k / SIDES)


def vertex(i, k):
    z, r = RINGS[i]
    a = ang(k)
    return (r * math.cos(a), r * math.sin(a), z)


def facet_normal(i, a_mid):
    """Outward normal of the plates between rings i and i + 1 whose middle is at angle a_mid."""
    (z0, r0), (z1, r1) = RINGS[i], RINGS[i + 1]
    dr, dz = (r1 - r0) * math.cos(HALF), z1 - z0
    radial = (math.cos(a_mid), math.sin(a_mid), 0.0)
    return geo.norm(geo.add(geo.mul(radial, -dz), (0.0, 0.0, dr)))


def on_bell(i, t, a):
    """A point on the plate between rings i and i + 1, a share t of the way down, at angle a (radians):
    on the flat plate itself, not the round surface it's cut from, so things laid there sit flush."""
    (z0, r0), (z1, r1) = RINGS[i], RINGS[i + 1]
    k = math.floor(a / (2 * math.pi / SIDES))
    a_mid = (k + 0.5) * 2 * math.pi / SIDES
    r = (r0 + (r1 - r0) * t) * math.cos(HALF) / math.cos(a - a_mid)
    return (r * math.cos(a), r * math.sin(a), z0 + (z1 - z0) * t), facet_normal(i, a_mid)


def _bell(mb):
    rows = [[mb.vert(vertex(i, k), BELL_W) for k in range(SIDES)] for i in range(len(RINGS))]
    for i in range(len(RINGS) - 1):
        part = "bell" if i < LIP else "under"
        for k in range(SIDES):
            j = (k + 1) % SIDES
            n = facet_normal(i, ang(k) + HALF)
            mb.face([rows[i][k], rows[i][j], rows[i + 1][j], rows[i + 1][k]], part, outward=n)
    mb.face(rows[0], "bell", outward=(0, 0, 1))
    mb.face(rows[-1], "under", outward=(0, 0, -1))


# ---------------------------------------------------------------- face

EYE_SIZE = 0.42
EYE_T = 0.48     # down the face band (rings 2 to 3)
EYE_A = {1: math.radians(285.0), -1: math.radians(255.0)}  # left (+X) and right eyes: the plates by the front corner
GAZE = (0.10, 0.06)  # a resting glance off to the side and up: jittery
EYE_DEPTH = 0.11
EYE_SINK = 0.06


def eye_spot(side):
    p, n = on_bell(2, EYE_T, EYE_A[side])
    out = geo.norm((n[0] * 0.5, n[1], n[2] * 0.7))  # turned toward the front, and a little more level
    return geo.sub(p, geo.mul(out, EYE_SINK)), out


def _plate_on(mb, i, t, a, pts2, depth, part, sink=0.012, up_turn=0.0):
    """A plate drawn in 2D (along the plate's level line, and up its slope) at a spot on the bell."""
    p, n = on_bell(i, t, a)
    u = geo.norm((-math.sin(a), math.cos(a), 0.0))  # level, round the bell (toward +angle)
    v = geo.cross(n, u)
    if v[2] < 0:
        v = geo.mul(v, -1.0)
    if up_turn:
        c, s = math.cos(math.radians(up_turn)), math.sin(math.radians(up_turn))
        u, v = geo.add(geo.mul(u, c), geo.mul(v, s)), geo.sub(geo.mul(v, c), geo.mul(u, s))
    base = geo.sub(p, geo.mul(n, sink))
    K.plate(mb, K.polygon(base, u, v, pts2), n, depth + sink, BELL_W, part, name=part)


def _face(mb):
    for s in (1, -1):
        base, out = eye_spot(s)
        bone = "EyeL" if s > 0 else "EyeR"
        K.plate_eye(mb, base, out, (0, 0, 1), EYE_SIZE, BELL_W, iris=0.60, pupil=0.24, ring=(0.62, "eye_ring"),
                    look=(GAZE[0] * s, GAZE[1]), highlights=((0.22, 0.24, 0.13), (-0.16, -0.18, 0.07)),
                    depth=EYE_DEPTH, layer=0.008, moving_weights={bone: 1.0})
        # Brows hiked up on the plate above, their inner ends raised: excited and a bit worried.
        a = EYE_A[s]
        _plate_on(mb, 1, 0.74, a + math.radians(1.5) * s, [(0.31, 0.075), (-0.31, 0.075), (-0.31, -0.075),
                                                           (0.31, -0.075)], 0.055, "brow",
                  up_turn=-27.0 * s)  # +u runs outward on the left eye, inward on the right
        # Lightning-bolt blush on the cheeks, out past the grin.
        bolt = [(0.06, 0.20), (-0.08, -0.01), (0.00, -0.01), (-0.06, -0.20), (0.09, 0.03), (0.01, 0.03)]
        _plate_on(mb, 3, 0.24, a + math.radians(8.0) * s, [(x * s, y) for x, y in bolt], 0.03, "cheek")
    _grin(mb)


GRIN_T = 0.24  # down the band under the eyes (rings 3 to 4)


def _grin(mb):
    """A zig-zag grin, a spark folded over the bell's front corner: a W with its ends turned up."""
    zig = [(0.00, -0.10), (0.15, 0.03), (0.29, -0.09), (0.46, 0.10)]  # (along, up) from the middle, one side
    th = 0.045
    for s in (1, -1):
        # the plate either side of the corner: level direction away from the middle
        a_mid = math.radians(270.0 + 15.0 * s)
        n = facet_normal(3, a_mid)
        u = geo.norm((-math.sin(a_mid), math.cos(a_mid), 0.0))
        u = geo.mul(u, s)  # away from the middle on this side
        v = geo.cross(n, u)
        if v[2] < 0:
            v = geo.mul(v, -1.0)
        mid, _ = on_bell(3, GRIN_T, math.radians(270.0) + 1e-6 * s)
        base = geo.sub(mid, geo.mul(n, 0.012))
        upper = [(x, y + th) for x, y in zig]
        lower = [(x, y - th) for x, y in reversed(zig)]
        K.plate(mb, K.polygon(base, u, v, upper + lower), n, 0.05, BELL_W, "mouth", name="mouth")


# ---------------------------------------------------------------- veins and beads

# Each vein runs down from ring `top` at corner k, zig-zagging half a plate sideways each ring
# (corner, chord middle, corner, ...), so every stroke lies flat on one plate.
VEINS = [(0, 0, 1), (0, 2, -1), (0, 4, 1), (0, 6, -1), (1, 7, 1), (1, 11, -1)]  # (top ring, corner, zig side)


def _vein_point(i, k, half_steps):
    a = ang(k) + HALF * half_steps
    z, r = RINGS[i]
    rr = r * (math.cos(HALF) if half_steps % 2 else 1.0)
    return (rr * math.cos(a), rr * math.sin(a), z)


def _stroke(mb, p, q, n, width, depth, part, ends=(False, False)):
    d = geo.norm(geo.sub(q, p))
    side = geo.norm(geo.cross(n, d))
    ext = geo.mul(d, width * 0.5)
    a, b = geo.sub(p, ext), geo.add(q, ext)
    hw = geo.mul(side, width * 0.5)
    sink = geo.mul(n, -0.01)
    outline = [geo.add(geo.add(a, hw), sink), geo.add(geo.sub(a, hw), sink), geo.add(geo.sub(b, hw), sink),
               geo.add(geo.add(b, hw), sink)]
    # Strokes overlap at their joints, so the walls across their ends hide: only a vein's own ends get them.
    skip = tuple(e for e, keep in ((0, ends[0]), (2, ends[1])) if not keep)
    K.plate(mb, outline, n, depth + 0.01, BELL_W, part, skip=skip, name=part)


def _veins(mb):
    for top, k, zig in VEINS:
        steps = 0
        prev = _vein_point(top, k, 0)
        for i in range(top + 1, LIP + 1):
            steps = (steps + 1) % 2
            cur = _vein_point(i, k, zig * steps)
            a_mid = ang(k) + (HALF if zig > 0 else -HALF)
            n = facet_normal(i - 1, a_mid)
            width = 0.15 if i < 3 else 0.12
            _stroke(mb, prev, cur, n, width, 0.04, "vein", ends=(i == top + 1, i == LIP))
            prev = cur
    for k in range(SIDES):
        p = vertex(LIP, k)
        out = geo.norm((p[0], p[1], 0.0))
        K.octa(mb, geo.add(geo.add(p, geo.mul(out, 0.06)), (0, 0, -0.06)), 0.17, BELL_W, "bead", stretch=1.35)


# ---------------------------------------------------------------- tentacles and wires

TENTACLES = 8


def _tentacle_w(bone):
    def w(p, i):
        r = W.ramp(-p[2], 0.1, 1.2)
        return W.normalize(W.mix((BELL_W, 1.0 - r), ({bone: 1.0}, r))) if r < 1.0 else {bone: 1.0}
    return w


def _tentacles(mb):
    for k in range(TENTACLES):
        a = math.radians(22.5 + 45.0 * k)
        radial = (math.cos(a), math.sin(a), 0.0)
        tangent = (-math.sin(a), math.cos(a), 0.0)
        long = k % 2 == 0
        top = (2.02 * radial[0], 2.02 * radial[1], 0.18)
        drop = 13.2 if long else 10.6
        bottom = (2.45 * radial[0], 2.45 * radial[1], 0.18 - drop)
        lean = 1.0 if k % 4 < 2 else -1.0
        pts = K.zigzag(top, bottom, 4 if long else 3, 0.62, geo.mul(tangent, lean), jog=0.30,
                       wobble=(1.0, 0.8, 1.15, 0.9) if k % 3 else (0.85, 1.1, 0.9, 1.05))
        n = len(pts)
        radii = [0.17 - 0.13 * (j / (n - 1)) ** 0.8 for j in range(n)]
        K.tube(mb, pts, radii, _tentacle_w("TentaclesA" if k % 2 == 0 else "TentaclesB"), "tentacle", sides=4,
               ref=radial, phase=45.0, caps=(False, True), name="tentacle")  # the top is inside the bell


ARMS = 4


def _wires(mb):
    """Four oral arms coiled like phone wires: square helices of a thin square cord."""
    for k in range(ARMS):
        a0 = math.radians(45.0 + 90.0 * k)
        cx, cy = 0.55 * math.cos(a0), 0.55 * math.sin(a0)
        turns, per = 2.5, 4
        n = int(turns * per)
        z0, z1 = 0.46, -4.4
        pts = [(cx * 0.6, cy * 0.6, 0.70)]  # rooted inside the bell
        for j in range(n + 1):
            t = j / n
            a = a0 + 2 * math.pi * j / per + math.radians(45.0)
            rad = 0.26 - 0.05 * t
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a), z0 + (z1 - z0) * t))

        def w(p, i):
            r = W.ramp(-p[2], -0.3, 0.6)
            return W.normalize(W.mix((BELL_W, 1.0 - r), ({"Oral": 1.0}, r))) if r < 1.0 else {"Oral": 1.0}

        K.tube(mb, pts, [0.075] * len(pts), w, "coil", sides=3, ref=(0, 0, 1), phase=90.0, caps=(False, True),
               name="coil")


def build(mb):
    _bell(mb)
    _face(mb)
    _veins(mb)
    _tentacles(mb)
    _wires(mb)


# ---------------------------------------------------------------- rig


def _eye_bone(side):
    base, out = eye_spot(side)
    head = geo.sub(base, geo.mul(out, 0.3))
    return dict(name="EyeL" if side > 0 else "EyeR", head=head, tail=geo.add(base, geo.mul(out, 0.2)), parent="Bell")


BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, 0, 0.5)),
    dict(name="Bell", head=(0, 0, 0.0), tail=(0, 0, 2.8), parent="Root"),
    dict(name="Oral", head=(0, 0, 0.4), tail=(0, 0, -4.4), parent="Bell"),
    dict(name="TentaclesA", head=(0, 0, 0.0), tail=(0, 0, -13.0), parent="Bell"),
    dict(name="TentaclesB", head=(0, 0, 0.0), tail=(0, 0, -13.0), parent="Bell"),
    _eye_bone(1),
    _eye_bone(-1),
]


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


def crackle(deg):
    """Every other bolt kicks one way and the rest the other: the jitter of a live wire."""
    return {"TentaclesA": (deg, 0, deg * 0.4), "TentaclesB": (-deg * 0.8, 0, -deg * 0.5)}


def drift(deg):
    return {"Oral": (deg * 0.5, 0, 0), "TentaclesA": (deg, 0, 0), "TentaclesB": (deg, 0, 0)}


def look(x, y):
    """Dart both irises across the whites: a move in each eye's plane, a share of the eye's size."""
    out = {}
    for s, bone in ((1, "EyeL"), (-1, "EyeR")):
        _, o = eye_spot(s)
        u, v, _ = K.eye_frame(o, (0, 0, 1))
        out[bone] = {"loc": geo.add(geo.mul(u, x * EYE_SIZE), geo.mul(v, y * EYE_SIZE))}
    return out


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=38.0, height=2.0, target=(0, 0, -5.0), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=38.0, height=3.0, target=(0, 0, -5.4))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 20)}),
    ("CRACKLE A", pose({"Root": (0, 0, 20)}, crackle(9))),
    ("CRACKLE B", pose({"Root": (0, 0, 20)}, crackle(-9))),
    ("DRIFT", pose({"Root": (0, 0, 20)}, drift(16))),
    ("FROM BELOW", {"Root": (-70, 0, 20)}),
    ("SWIM, TILTED", pose({"Root": (-24, 0, 30)}, drift(-12), crackle(4))),
]
DETAILS = [
    dict(label="FRONT", pose={}, focus=(0, 0, -5.2), camera=dict(distance=36.0, height=1.0)),
    dict(label="FACE", pose={}, focus=(0, -2.2, 1.5), camera=dict(distance=6.5, height=0.8)),
    dict(label="BELL 3/4", pose={"Root": (0, 0, 40)}, focus=(0, 0, 1.2), camera=dict(distance=11.0, height=3.0)),
    dict(label="TOP", pose={}, focus=(0, 0, 1.0), camera=dict(distance=0.4, height=13.0)),
    dict(label="UNDER THE BELL", pose={"Root": (0, 0, 20)}, focus=(0, 0, -1.5), camera=dict(distance=8.0,
                                                                                            height=-4.0)),
    dict(label="BOLTS AND WIRES", pose={"Root": (0, 0, 20)}, focus=(0, 0, -3.5), camera=dict(distance=12.0,
                                                                                             height=0.5)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0, -5.4), camera=dict(distance=38.0,
                                                                                             height=0.3)),
]
EXPRESSIONS = dict(base_pose={"Root": (0, 0, 0)}, focus=(0, -2.2, 1.55), camera=dict(distance=6.0, height=0.6),
                   items=[("REST", {}), ("DART LEFT", look(0.30, 0.0)), ("DART RIGHT", look(-0.30, 0.0)),
                          ("DART UP", look(0.0, 0.22)), ("DART DOWN", look(0.05, -0.24)),
                          ("ZAP", pose(look(0.0, 0.0), crackle(10)))])
HERO = dict(pose=pose({"Root": (-12, 0, 28)}, drift(8), crackle(3)), focus=(0, 0, -5.2),
            camera=dict(distance=37.0, height=2.6), phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'jelly',
 'axis': 2,
 'no_head': True,
 'sections': 6,
 'view': {'turn': (0, 0, 32), 'back': (0, 0, -58), 'height': 0.05, 'distance': 1.3},
 'flesh': 'volt',
 'palette': {'organ': (120, 220, 255)}}
