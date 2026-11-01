"""Mermaid: "The Playful Explorer", prey from the L tier, in the advanced stud style.

Mermaids are folklore and public domain; this design is ours, with no references downloaded and no film
or game character copied. She's a character for ages 8-15, not a pin-up: a fitted top of scales from her
shoulders to her waist, where her tail begins.

- Archetype: The Playful Explorer (sunny trickster). Curious and mischievous: big round eyes with three
  catchlights glancing sideways, one brow cocked, a lopsided grin; quick to wave, quicker to flip away.
  As prey she's fast and evasive, so the read is "catch me if you can", never scared.
- Signature: her tail. A flowing tail of iridescent scales, teal and aqua checkered like a fish's, going
  lilac toward a big fan fluke with scalloped edges; and her hair, long chunky strands of coral-pink
  bricks floating behind her, held by a starfish clip. She carries a pearl she found.
- Silhouette (pushed): a big chibi head (about a fifth of her length) on a slim torso, the tail long and
  curving, the fluke as wide as her shoulders are twice over; the hair streams back in thick brick
  strands, so from any side she reads as a mermaid at 48 px.
- Colours: coral-pink hair; teal, aqua and lilac scales; an aqua top with a pearl-white trim; warm skin;
  a teal iris round a big pupil; a gold starfish.
- Surfaces (MATERIALS): the tail and top are fish scales (part metal, so they flash as she turns); the
  hair is glossy, with cartoon glints; skin is soft skin; the fluke and fins are wet membrane; the pearl
  is lustrous; the starfish is shell.
- Colour variants are tints of the tail, fins and top (TINTS), plus golden prey.

Size (proposed): 6 studs from the crown to the fluke's tip. Prop class (1,500 triangles, 256 map).
Axes: she faces -Y, +Z is up (upright in the bind pose; SWIM lays her flat), her left side is +X.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

from studkit import geo  # noqa: E402
from studkit import weights as W  # noqa: E402
from studkit.shark import curved_fin, pose  # noqa: E402

import f_mythic as F  # noqa: E402

NAME = "mermaid"
OBJECT_NAME = "Mermaid"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 61
PERSONALITY = ("The Playful Explorer (sunny trickster): curious and mischievous, big round sparkly eyes glancing "
               "sideways, one brow cocked, a lopsided grin; catch me if you can")

PALETTE = {
    "skin": (236, 184, 148),
    "skin_shade": (222, 166, 130),
    "hair": (246, 112, 124),        # coral-pink bricks
    "hair2": (232, 92, 108),
    "hair_hi": (255, 172, 180),     # glossy hair: a cartoon highlight on each strand
    "brow": (190, 70, 84),
    "top": (104, 206, 196),         # a fitted top of aqua scales
    "trim": (255, 206, 96),         # a thin gold hem
    "tail": (36, 160, 152),         # iridescent scales: teal and aqua, going lilac
    "tail2": (88, 206, 188),
    "tail3": (150, 132, 222),
    "fin": (110, 214, 204),
    "fin_tip": (168, 150, 232),
    "star": (255, 190, 64),         # the starfish clip
    "star_side": (232, 150, 48),
    "pearl": (246, 242, 236),
    "blush": (248, 150, 150),
    "mouth": (150, 44, 62),
    "tongue": (236, 110, 128),
    "lip": (178, 70, 84),
    "tooth": (252, 250, 244),
    "eye_white": (252, 252, 248),
    "eye_iris": (28, 150, 168),     # teal, round a big pupil
    "eye_ring": (120, 222, 220),
    "eye_pupil": (20, 22, 36),
    "eye_hi": (255, 255, 255),
    "lid": (228, 174, 140),
    "lash": (90, 40, 50),
}
PALETTE_PARTS = ["hair_hi", "brow", "star", "star_side", "pearl", "blush", "mouth", "tongue", "lip", "tooth", "eye_white",
                 "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "lid", "lash", "skin_shade"]
MATERIALS = {
    "skin": "skin", "skin_shade": "skin", "lid": "skin", "hair": "gloss", "hair2": "gloss", "hair_hi": "gloss",
    "brow": "gloss",
    "top": "scales", "trim": "gold", "tail": "scales", "tail2": "scales", "tail3": "scales",
    "fin": "wet", "fin_tip": "wet", "star": "shell", "star_side": "shell", "pearl": (0.15, 0.18),
    "eye_white": "gloss", "eye_iris": "gloss", "eye_ring": "gloss", "eye_pupil": "gloss", "eye_hi": "gloss",
}
TINT_PARTS = ["tail", "tail2", "tail3", "fin", "fin_tip", "top"]
TINTS = [
    ("SUNSET", (255, 150, 110)),
    ("VIOLET", (176, 140, 255)),
    ("LAGOON", (120, 230, 150)),
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.4, 0.9), drop=0.15)
STAMPS = {
    "tail": dict(field=dict(_FIELD, chance=0.9), alpha=(0.45, 0.75)),
    "tail2": dict(field=dict(_FIELD, chance=0.9), alpha=(0.45, 0.75)),
    "tail3": dict(field=dict(_FIELD, chance=0.9), alpha=(0.45, 0.75)),
    "top": dict(field=dict(_FIELD, chance=0.8), alpha=(0.40, 0.70)),
    "fin": dict(field=dict(_FIELD, size=0.11, chance=0.7), alpha=(0.40, 0.70)),
    "fin_tip": dict(field=dict(_FIELD, size=0.11, chance=0.7), alpha=(0.40, 0.70)),
}
SHADE = dict(variation=0.04)
# Everything textured shares stud tiles: at 6 studs and 1,500 triangles her faces are small, and their own
# islands' padding filled the 256 map (studs came out 2 px wide).
TILE = 0.9
STUD_TILES = dict(size=TILE, parts=["tail", "tail2", "tail3", "top", "trim", "fin", "fin_tip", "hair", "hair2", "skin"],
                  variants=2, seed=SEED, ngons=True)

# ---------------------------------------------------------------- head

# (z, half width, half depth, centre y): a big, round chibi head with full cheeks.
HEAD = [(1.37, 0.17, 0.15, -0.01), (1.45, 0.30, 0.27, 0.00), (1.60, 0.41, 0.37, 0.02), (1.80, 0.46, 0.42, 0.03),
        (2.04, 0.47, 0.43, 0.04), (2.27, 0.43, 0.40, 0.05), (2.43, 0.33, 0.30, 0.05), (2.53, 0.16, 0.15, 0.05)]
HAIRLINE = 2.17  # the hair cap starts here on the face


def _head_at(z):
    for a, b in zip(HEAD, HEAD[1:]):
        if a[0] <= z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            return tuple(a[k] + (b[k] - a[k]) * t for k in range(1, 4))
    return HEAD[0][1:] if z < HEAD[0][0] else HEAD[-1][1:]


def head_front(x, z):
    """y of the head's front surface at (x, z): the round12 section's front edge."""
    w, d, yc = _head_at(z)
    pts = [(0.0, d), (0.26 * w, d), (0.72 * w, 0.86 * d), (w, 0.40 * d)]
    ax = min(abs(x), w)
    for (x1, f1), (x2, f2) in zip(pts, pts[1:]):
        if ax <= x2 + 1e-9:
            t = (ax - x1) / max(1e-9, x2 - x1)
            return yc - (f1 + (f2 - f1) * t)
    return yc - 0.40 * d


def head_point(x, z, out=0.0):
    """The point on the face at (x, z), `out` off it, and the face's outward normal there."""
    e = 0.01
    p = (x, head_front(x, z), z)
    dx = geo.sub((x + e, head_front(x + e, z), z), (x - e, head_front(x - e, z), z))
    dz = geo.sub((x, head_front(x, z + e), z + e), (x, head_front(x, z - e), z - e))
    n = geo.norm(geo.cross(dx, dz))
    if n[1] > 0:
        n = geo.mul(n, -1.0)
    return geo.add(p, geo.mul(n, out)), n


HEAD_W = {"Head": 1.0}


def _head(mb):
    path = [(0.0, yc, z) for z, _w, _d, yc in HEAD]
    sizes = [(w, d) for _z, w, d, _yc in HEAD]
    zs = [z for z, *_ in HEAD]

    def part(kind, k, s, i, j):
        z = zs[min(i, len(zs) - 1)]
        if kind == "cap":
            return "hair" if i > 0 else "skin"
        if z >= HAIRLINE - 0.02:
            return "hair" if (i + j) % 3 else "hair2"
        if (kind == "bottom" or k >= 3) and z >= 1.52:  # the back of the head under the hair
            return "hair" if (i + j) % 3 else "hair2"
        return "skin"

    F.tube(mb, path, sizes, lambda p, s: HEAD_W, part, half_fn=F.round12, up=F.FWD, name="head")


# ---------------------------------------------------------------- body and tail

# (z, y, half width, half depth) from the shoulders down the tail: a slim torso, a waist, then a tail
# that swells at the hips and tapers into the fluke, curving back a little.
BODY = [(1.29, 0.03, 0.24, 0.13), (1.18, 0.02, 0.34, 0.17), (1.00, 0.01, 0.33, 0.18), (0.50, 0.02, 0.23, 0.15),
        (0.45, 0.022, 0.24, 0.155), (0.40, 0.024, 0.25, 0.162), (0.24, 0.03, 0.28, 0.18), (-0.10, 0.05, 0.29, 0.19),
        (-0.55, 0.08, 0.27, 0.185), (-1.05, 0.11, 0.235, 0.165), (-1.55, 0.12, 0.185, 0.135),
        (-2.00, 0.10, 0.13, 0.10), (-2.35, 0.07, 0.085, 0.072), (-2.62, 0.04, 0.05, 0.045)]
TOP = (1.31, 0.45)    # a fitted, sleeveless top of scales from the neck to the waist: sporty, not a pin-up
TRIM = 0.40           # a thin gold hem, then scales from here down
SPINE = ["Head", "Neck", "Chest", "Spine", "Hips", "Tail1", "Tail2", "Tail3", "Tail4", "Fluke"]
SPINE_J = [-1.40, -1.28, -0.85, -0.45, 0.15, 0.90, 1.60, 2.20, 2.60]  # in -z, top to bottom


def body_w(p, *_):
    return W.chain(-p[2], SPINE, SPINE_J, blend=0.09)


def _body(mb):
    path = [(0.0, y, z) for z, y, _w, _d in BODY]
    sizes = [(w, d) for _z, _y, w, d in BODY]
    zs = [z for z, *_ in BODY]

    def part(kind, k, s, i, j):
        z = 0.5 * (zs[i] + zs[min(i + 1, len(zs) - 1)])
        if kind == "cap":
            return "top" if i == 0 else "tail"
        if z > TOP[1]:
            return "top"
        if z > TRIM:
            return "trim"
        # scales, checkered round the tail, going lilac toward the fluke
        if z < -1.6:
            return "tail3" if (i + j) % 2 else "tail2"
        return "tail2" if (i + j) % 2 else "tail"

    # finer rings round the hem lines so the trims are thin bands
    F.tube(mb, path, sizes, body_w, part, half_fn=F.round12, up=F.FWD, name="body")


def _neck(mb):
    F.tube(mb, [(0.0, 0.03, 1.20), (0.0, 0.02, 1.47)], [(0.10, 0.09), (0.11, 0.10)],
           lambda p, s: {"Neck": 1.0} if p[2] < 1.36 else {"Head": 1.0}, lambda *a: "skin", up=F.FWD, name="neck",
           caps=(False, False))


# ---------------------------------------------------------------- arms and hands

SHOULDER, ELBOW, WRIST = (0.31, 0.02, 1.13), (0.48, 0.04, 0.78), (0.54, -0.03, 0.46)


def _arm(mb, s):
    L = "L" if s > 0 else "R"
    pts = [(SHOULDER[0] * s, SHOULDER[1], SHOULDER[2]), (ELBOW[0] * s, ELBOW[1], ELBOW[2]),
           (WRIST[0] * s, WRIST[1], WRIST[2])]

    def w(p, sp):
        if sp < 0.12:
            return W.mix(({"Chest": 1.0}, 1.0 - sp / 0.12), ({"UpperArm" + L: 1.0}, sp / 0.12))
        return W.chain(sp, ["UpperArm" + L, "Forearm" + L], [0.5], blend=0.08)

    F.tube(mb, pts, [(0.080, 0.075), (0.062, 0.060), (0.052, 0.048)], w, lambda *a: "skin", half_fn=F.octa,
           up=F.FWD, name="arm", caps=(False, False))
    # a mitten hand: palm and thumb
    d = geo.norm(geo.sub(pts[2], pts[1]))
    side = geo.norm(geo.cross(d, (0, -1, 0)))
    fwd = geo.cross(side, d)
    palm = geo.add(pts[2], geo.mul(d, 0.10))
    hw = {"Hand" + L: 1.0}
    geo.box(mb, palm, (side, fwd, d), (0.035, 0.065, 0.085), hw, "skin", name="hand")
    thumb = geo.add(geo.add(palm, geo.mul(fwd, 0.07)), geo.mul(d, -0.02))
    geo.box(mb, thumb, (side, fwd, d), (0.025, 0.025, 0.045), hw, "skin", name="hand")
    return palm, fwd


# ---------------------------------------------------------------- fins

# The big fan fluke: two broad lobes from the tail stock, out to the sides and down, scalloped.
FLUKE = F.ribs(curved_fin((0.0, 0.04, -2.44), (0.0, 0.06, -2.74), (0.86, 0.16, -3.00), n=6, bow=0.30,
                          hollow=-0.38, tip_chord=0.36, thick=(0.06, 0.03)), 3, depth=0.22)
# Little fins at the hips, where the tail begins.
HIP_FIN = curved_fin((0.26, 0.05, 0.10), (0.27, 0.08, -0.22), (0.50, 0.20, -0.30), n=3, bow=0.15, hollow=-0.20,
                     tip_chord=0.12, thick=(0.04, 0.02))


def _mirror(fin, s):
    return [dict(st, le=(st["le"][0] * s, st["le"][1], st["le"][2]), te=(st["te"][0] * s, st["te"][1], st["te"][2]))
            for st in fin]


def _fins(mb):
    for s in (1, -1):
        geo.fin(mb, _mirror(FLUKE, s), lambda p, sp: {"Fluke": 1.0} if sp > 0.1 else body_w(p), hint=(0, -1, 0),
                tip_s=0.6, parts=("fin", "fin_tip"), name="fluke", root_cap=False)
        geo.fin(mb, _mirror(HIP_FIN, s), lambda p, sp: body_w(p), hint=(0.3 * s, -1, 0), tip_s=0.6,
                parts=("fin", "fin_tip"), name="hipfin", root_cap=False)


# ---------------------------------------------------------------- hair

def _strand(mb, pts, sizes, bone, part_a="hair", part_b="hair2"):
    def w(p, sp):
        return W.mix(({"Head": 1.0}, max(0.0, 1.0 - sp * 3.0)), ({bone: 1.0}, min(1.0, sp * 3.0)))

    rings = F.tube(mb, pts, sizes, w, lambda kind, k, s, i, j: part_a if i % 2 == 0 else part_b, half_fn=F.square,
                   up=(0, 0, 1), name="hair", caps=(False, True))
    # the gloss: a highlight strip across the strand's outer face, near its root (square() rings run
    # +side top, +side bottom, -side bottom, -side top; the face between the top points faces up)
    a, b = rings[1], rings[2]
    pts4 = [geo.lerp(a[3], b[3], 0.30), geo.lerp(a[0], b[0], 0.30), geo.lerp(a[0], b[0], 0.46), geo.lerp(a[3], b[3], 0.46)]
    c = geo.centroid(pts4)
    n = geo.norm(geo.sub(c, geo.centroid(a + b)))
    pts4 = [geo.add(geo.lerp(q, c, 0.22), geo.mul(n, 0.004)) for q in pts4]
    mb.face([mb.vert(q, w(q, 0.3)) for q in pts4], "hair_hi", outward=n)


def _hair(mb):
    # long strands floating back from the back of the head, waving, curling at their ends
    for k, phi in enumerate((-50.0, -22.0, 6.0, 32.0, 58.0)):
        a = math.radians(phi)
        sx, cy = math.sin(a), math.cos(a)
        start = (0.36 * sx, 0.06 + 0.33 * cy, 2.12 - 0.04 * (k % 2))
        wave = 0.05 if k % 2 else -0.05
        pts = [start,
               (0.47 * sx + wave, 0.06 + 0.55 * cy, 1.62),
               (0.50 * sx - wave, 0.12 + 0.64 * cy, 1.08),
               (0.44 * sx, 0.04 + 0.58 * cy, 0.66 - 0.08 * (k % 2))]
        bone = "HairBack" if abs(phi) < 30 else ("HairL" if phi > 0 else "HairR")
        _strand(mb, pts, [(0.11, 0.07), (0.12, 0.075), (0.10, 0.065), (0.06, 0.045)], bone)
    # side strands behind the shoulders
    for s in (1, -1):
        pts = [(0.42 * s, 0.14, 2.06), (0.56 * s, 0.24, 1.66), (0.60 * s, 0.32, 1.24), (0.54 * s, 0.30, 0.92),
               (0.47 * s, 0.20, 0.82)]
        _strand(mb, pts, [(0.10, 0.065), (0.11, 0.07), (0.10, 0.065), (0.08, 0.055), (0.05, 0.04)],
                "HairL" if s > 0 else "HairR")
        # a short lock framing the face, in front of the ear
        pts = [(0.43 * s, -0.12, 2.10), (0.50 * s, -0.16, 1.80), (0.48 * s, -0.17, 1.52), (0.42 * s, -0.22, 1.42)]
        _strand(mb, pts, [(0.075, 0.05), (0.08, 0.055), (0.07, 0.05), (0.045, 0.035)], "Head")
    # the fringe: three chunky bricks swept to one side across the forehead
    for x, z, tilt in ((-0.24, 2.21, 12.0), (0.0, 2.25, 18.0), (0.23, 2.22, 24.0)):
        p, n = head_point(x, z, 0.02)
        a = math.radians(tilt)
        along = geo.norm(geo.sub((math.cos(a), 0.0, -math.sin(a)), geo.mul(n, geo.dot((math.cos(a), 0.0, -math.sin(a)), n))))
        up = geo.cross(n, along)
        geo.box(mb, p, (along, up, n), (0.15, 0.08, 0.05), HEAD_W, "hair" if x else "hair2", name="fringe")
    # the starfish clip, over the left ear
    sp, sn = head_point(0.27, 2.37, 0.0)
    F.star(mb, sp, geo.norm(geo.add(sn, (0.25, 0.0, 0.45))), (0.3, 0, 1), 0.15, 0.065, 0.035, HEAD_W, "star",
           part_side="star_side")


# ---------------------------------------------------------------- face

EYE_Z = 1.80
_eye_c, _eye_n = head_point(0.20, EYE_Z, -0.012)
FACE = F.FaceRig(_eye_c, geo.norm(geo.add(_eye_n, (0.06, 0.0, 0.0))), 0.135, lambda p: HEAD_W, parent="Head",
                 iris=0.70, pupil=0.46, look=(-0.10, 0.04), sparkle=3, aspect=0.92, round_=0.55, ring=(0.66, "eye_ring"),
                 lid_park=0.22, depth=0.035, layer=0.006, cheap=True, brow_segments=2, lid_back=0.03,
                 brow=dict(c=head_point(0.21, 2.03, 0.008)[0], n=head_point(0.21, 2.03)[1], d=(-1.0, 0.0, 0.10),
                           half=(0.105, 0.022, 0.018), curve=0.10, taper=0.7),
                 brow_cock=(1, -10.0, 0.035))
MOUTH_Z = 1.53


def _mouth(mb):
    """A lopsided grin (its left corner, the model's +X, higher) and an open mouth parked behind the face
    on Jaw, which slides it out for a laugh or a gasp."""
    pts = []
    for k in range(5):
        x = -0.12 + 0.24 * k / 4
        z = MOUTH_Z + 0.030 * (x / 0.12) ** 2 + 0.012 * (x / 0.12)
        pts.append(head_point(x, z, 0.004))
    top = [geo.add(p, (0.0, 0.0, 0.011)) for p, _n in pts]
    bottom = [geo.add(p, (0.0, 0.0, -0.011)) for p, _n in pts]
    for k in range(len(pts) - 1):  # a flat strip on the skin
        n = geo.norm(geo.add(pts[k][1], pts[k + 1][1]))
        mb.face([mb.vert(q, HEAD_W) for q in (bottom[k], bottom[k + 1], top[k + 1], top[k])], "lip", outward=n)
    # the open mouth: a "D" under the grin, a tongue, a strip of teeth, parked 0.05 inside the face
    c, n = head_point(0.0, MOUTH_Z - 0.035, -0.05)
    u = (1.0, 0.0, 0.0)
    v = geo.norm(geo.cross(n, u))
    if v[2] < 0:
        v = geo.mul(v, -1.0)
    jw = {"Jaw": 1.0}
    outline = [(-0.10, 0.04), (0.10, 0.045), (0.085, -0.01), (0.05, -0.045), (0.0, -0.058), (-0.05, -0.045),
               (-0.085, -0.01)]
    pt = lambda q, o=0.0: geo.add(c, geo.add(geo.add(geo.mul(u, q[0]), geo.mul(v, q[1])), geo.mul(n, o)))  # noqa: E731
    mb.face([mb.vert(pt(q), jw) for q in outline], "mouth", outward=n)
    tongue = [(-0.05, -0.02), (0.05, -0.02), (0.035, -0.045), (0.0, -0.052), (-0.035, -0.045)]
    mb.face([mb.vert(pt(q, 0.002), jw) for q in tongue], "tongue", outward=n)
    teeth = [(-0.07, 0.04), (0.07, 0.042), (0.065, 0.022), (-0.065, 0.02)]
    mb.face([mb.vert(pt(q, 0.002), jw) for q in teeth], "tooth", outward=n)
    # rosy cheeks
    for s in (1, -1):
        bc, bn = head_point(0.30 * s, 1.63, 0.004)
        bu = geo.norm(geo.cross((0, 0, 1), bn))
        bv = geo.cross(bn, bu)
        quad = [geo.add(bc, geo.add(geo.mul(bu, x), geo.mul(bv, y))) for x, y in
                ((-0.06, -0.025), (0.06, -0.025), (0.06, 0.025), (-0.06, 0.025))]
        mb.face([mb.vert(q, HEAD_W) for q in quad], "blush", outward=bn)


def build(mb):
    _head(mb)
    _neck(mb)
    _body(mb)
    palm_r = None
    for s in (1, -1):
        palm, fwd = _arm(mb, s)
        if s < 0:
            palm_r = (palm, fwd)
    _fins(mb)
    _hair(mb)
    FACE.build(mb)
    _mouth(mb)
    # the pearl she found, held in her right hand
    palm, fwd = palm_r
    F.ico(mb, geo.add(palm, geo.mul(fwd, 0.12)), 0.075, {"HandR": 1.0}, "pearl")


# ---------------------------------------------------------------- rig

def _arm_bones(s):
    L = "L" if s > 0 else "R"
    sh, el, wr = [(p[0] * s, p[1], p[2]) for p in (SHOULDER, ELBOW, WRIST)]
    hand_tip = geo.add(wr, geo.mul(geo.norm(geo.sub(wr, el)), 0.18))
    return [dict(name="UpperArm" + L, head=sh, tail=el, parent="Chest"),
            dict(name="Forearm" + L, head=el, tail=wr, parent="UpperArm" + L),
            dict(name="Hand" + L, head=wr, tail=hand_tip, parent="Forearm" + L)]


BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -0.5, 0)),
    dict(name="Hips", head=(0, 0.03, -0.15), tail=(0, 0.02, 0.45), parent="Root"),
    dict(name="Spine", head=(0, 0.02, 0.45), tail=(0, 0.01, 0.85), parent="Hips"),
    dict(name="Chest", head=(0, 0.01, 0.85), tail=(0, 0.02, 1.28), parent="Spine"),
    dict(name="Neck", head=(0, 0.02, 1.28), tail=(0, 0.02, 1.40), parent="Chest"),
    dict(name="Head", head=(0, 0.02, 1.40), tail=(0, 0.04, 2.40), parent="Neck"),
    dict(name="Jaw", head=(0, 0.0, MOUTH_Z), tail=(0, -0.3, MOUTH_Z), parent="Head"),
    dict(name="Tail1", head=(0, 0.04, -0.15), tail=(0, 0.09, -0.90), parent="Hips"),
    dict(name="Tail2", head=(0, 0.09, -0.90), tail=(0, 0.12, -1.60), parent="Tail1"),
    dict(name="Tail3", head=(0, 0.12, -1.60), tail=(0, 0.09, -2.20), parent="Tail2"),
    dict(name="Tail4", head=(0, 0.09, -2.20), tail=(0, 0.05, -2.60), parent="Tail3"),
    dict(name="Fluke", head=(0, 0.05, -2.60), tail=(0, 0.10, -3.20), parent="Tail4"),
    dict(name="HairBack", head=(0, 0.35, 2.05), tail=(0, 0.55, 1.20), parent="Head"),
    dict(name="HairL", head=(0.35, 0.25, 2.05), tail=(0.52, 0.45, 1.10), parent="Head"),
    dict(name="HairR", head=(-0.35, 0.25, 2.05), tail=(-0.52, 0.45, 1.10), parent="Head"),
] + _arm_bones(1) + _arm_bones(-1) + FACE.bones()

# ---------------------------------------------------------------- poses


def kick(a, phase=0.0):
    """A dolphin kick down the tail: each tail bone pitches front and back, a beat behind the last."""
    out = {}
    for i, n in enumerate(("Tail1", "Tail2", "Tail3", "Tail4", "Fluke")):
        out[n] = (a * (0.5 + 0.25 * i) * math.sin(math.radians(phase) + i * 1.1), 0.0, 0.0)
    return out


SMILE_OPEN = {"Jaw": {"loc": (0.0, -0.052, 0.0)}}
SWIM = pose({"Root": (84, 0, 0), "Chest": (-22, 0, 0), "Neck": (-26, 0, 0), "Head": (-30, 0, 0),
             "UpperArmL": (8, -18, 0), "UpperArmR": (8, 18, 0),
             "HairBack": (-55, 0, 0), "HairL": (-50, 0, -10), "HairR": (-50, 0, 10)}, kick(14, 40))
WAVE = pose({"UpperArmL": (-12, -72, 0), "ForearmL": (0, -78, 0), "HandL": (0, -12, 16), "Head": (0, 0, 8),
             "HairBack": (-8, 0, 0)}, kick(6, 0), FACE.brows(-10), SMILE_OPEN, FACE.lids(lower=True))
FLIP = pose({"Root": (-70, 0, 20), "Chest": (-18, 0, 0), "Neck": (-15, 0, 0), "Head": (-18, 0, 0),
             "Tail1": (32, 0, 0), "Tail2": (34, 0, 0), "Tail3": (36, 0, 0), "Tail4": (30, 0, 0), "Fluke": (24, 0, 0),
             "UpperArmL": (-40, -60, 0), "UpperArmR": (-40, 60, 0), "HairBack": (40, 0, 0), "HairL": (35, 0, 0),
             "HairR": (35, 0, 0)}, SMILE_OPEN)

CAMERA = dict(distance=16.0, height=1.0, target=(0, 0, -0.3), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=13.0, height=1.5, target=(0, 0, -0.3))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 20)}),
    ("SIDE", {"Root": (0, 0, -90)}),
    ("SWIM", pose(SWIM, {"Root": (84, 0, -60)})),
    ("SWIM, NEXT BEAT", pose(SWIM, {"Root": (84, 0, -60)}, kick(14, 130))),
    ("WAVE", pose(WAVE, {"Root": (0, 0, -15)})),
    ("FLIP", FLIP),
    ("BACK", {"Root": (0, 0, 180)}),
    ("TURN AWAY", pose({"Root": (10, 0, 140), "Head": (0, 0, 40)}, kick(10, 90), FACE.look(ahead=-1.0))),
]
HERO = dict(pose=pose(WAVE, kick(10, 60), {"Root": (0, 0, -24), "Head": (6, 0, 12)}),
            focus=(0, 0, -0.35), camera=dict(distance=15.2, height=1.4), phone_px=(96, 48))
FOLLOW = dict(pose=pose(SWIM, {"Root": (84, 0, 180)}), focus=(0, 0.5, 0.0), camera=dict(distance=10.0, height=3.4))
_MISCHIEF = pose(FACE.side_look(-0.9), FACE.brows(6, sides="R"), FACE.brows(-14, sides="L"))
EXPRESSIONS = dict(
    base_pose={"Root": (0, 0, 16)}, focus=(0, 0, 1.85), camera=dict(distance=3.6, height=0.2),
    items=[
        ("NEUTRAL", {}),
        ("LOOK AROUND", FACE.side_look(1.0)),
        ("LOOK UP", FACE.look(up=1.0)),
        ("BLINK", FACE.lids(upper=True, lower=True)),
        ("HAPPY", pose(FACE.lids(lower=True), FACE.brows(-14), SMILE_OPEN)),
        ("GIGGLE", pose(FACE.lids(upper=True, lower=True), FACE.brows(-18), SMILE_OPEN)),
        ("SURPRISED", pose(FACE.brows(-24), FACE.brow_raise(0.04), {"Jaw": {"loc": (0.0, -0.052, -0.01)}},
                           FACE.look(up=0.3))),
        ("WINK", pose(FACE.lids(upper=True, lower=True, sides="R"), FACE.brows(-10), SMILE_OPEN)),
        ("MISCHIEF", _MISCHIEF),
        ("SCARED", pose(FACE.brows(-30), FACE.look(up=-0.4), {"Jaw": {"loc": (0.0, -0.052, 0.0)}})),
        ("SULK", pose(FACE.brows(14), FACE.lids(upper=True), FACE.look(up=-0.8))),
        ("CHEEKY", pose(FACE.lids(lower=True, sides="L"), _MISCHIEF)),
    ])
DETAILS = [
    dict(label="FACE", pose={"Root": (0, 0, 0)}, focus=(0, 0, 1.9), camera=dict(distance=3.4, height=0.2)),
    dict(label="FACE 3/4", pose={"Root": (0, 0, 35)}, focus=(0, 0, 1.9), camera=dict(distance=3.6, height=0.3)),
    dict(label="HAIR AND CLIP", pose={"Root": (0, 0, 120)}, focus=(0, 0.2, 1.6), camera=dict(distance=4.6, height=0.8)),
    dict(label="TOP AND PEARL", pose={"Root": (0, 0, -20)}, focus=(0, 0, 0.9), camera=dict(distance=4.0, height=0.4)),
    dict(label="FLUKE", pose={"Root": (0, 0, 150)}, focus=(0, 0.1, -2.7), camera=dict(distance=4.4, height=0.6)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0, -0.4), camera=dict(distance=19.0, height=0.3)),
]
