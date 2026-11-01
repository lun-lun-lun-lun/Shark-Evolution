"""Siren: "The Lure", the mermaid's dangerous cousin, a hazard for the M to XL tiers, in the advanced stud style.

Sirens are folklore and public domain; this design is ours, with no references downloaded. Spooky, never
gory and never a pin-up: she wears a dark scale bodice from her neck to her waist, and her menace is in
her shape, her glow and her teeth.

- Archetype: The Lure (eerie trickster). At rest she's calm and lovely in an unsettling way: a long,
  closed smile that runs too far round her face, glowing ringed eyes that never blink, a sideways tilt
  of the head as she sings. Then the jaw drops open, much too wide, onto rows of needle teeth.
- Signature: the song. Glowing chevrons of light on her throat and hypnotic glowing eyes (a cyan iris
  round a violet ring and a pinpoint slit), and the too-wide jaw that opens under them.
- Silhouette (pushed): spikier and darker than the mermaid. Fin ears sweep back from her head in spines,
  spined fins rise from her shoulders and run down her tail like a lionfish's, her fluke is two hooked,
  barbed blades, her hands are webbed claws, and her long wet hair hangs straight down in heavy clumps.
- Colours: a teal-black tail and bodice of dark scales going violet-black at the fluke; pale sea-grey
  skin; near-black wet hair with a cyan sheen; dusky violet fin membranes on pale bone spines; glowing
  cyan and violet in the eyes and the song marks.
- Surfaces (MATERIALS): wet skin and hair, scales on the tail and bodice (part metal), wet membranes,
  shell claws and spines; the eyes and song marks glow (GLOW_PARTS).
- Colour variants are tints of the tail, bodice and fins (TINTS), plus golden prey.

Size (proposed): 7 studs from the crown to the fluke's barbs. Prop class (1,500 triangles, 256 map).
Role: lures and stuns M to XL sharks; prey from XL. Axes: she faces -Y, +Z is up (upright in the bind
pose), her left side is +X.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

from studkit import geo  # noqa: E402
from studkit import weights as W  # noqa: E402
from studkit.shark import curved_fin, pose  # noqa: E402

import f_mythic as F  # noqa: E402

NAME = "siren"
OBJECT_NAME = "Siren"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 77
PERSONALITY = ("The Lure (eerie trickster): calm and unsettling, a closed smile running too far round her face, "
               "unblinking glowing ringed eyes, a singer's tilt of the head; then a jaw that opens far too wide on "
               "needle teeth")

PALETTE = {
    "skin": (150, 182, 178),        # pale sea-grey
    "hair": (28, 36, 54),           # wet near-black
    "hair2": (38, 48, 70),
    "hair_hi": (120, 206, 214),     # a cold wet sheen
    "brow": (30, 34, 50),
    "top": (26, 66, 72),            # a dark bodice of scales
    "top2": (20, 50, 58),
    "trim": (58, 46, 92),
    "tail": (22, 54, 60),           # teal-black scales going violet-black at the fluke
    "tail2": (38, 80, 86),
    "tail3": (60, 44, 98),
    "fin": (74, 70, 128),           # dusky violet membranes
    "fin_tip": (170, 160, 206),     # pale bone-violet spines and barbs
    "spine": (214, 222, 210),       # pale bone spines
    "claw": (30, 30, 44),
    "web": (84, 120, 136),
    "song": (90, 255, 226),         # the glowing song marks
    "lip": (44, 34, 58),
    "mouth": (52, 18, 40),
    "throat": (36, 12, 30),
    "tooth": (238, 242, 236),
    "eye_white": (38, 60, 74),      # no whites: she's a hunter; dusky, not black, or they read as goggles
    "eye_rim": (10, 12, 22),
    "eye_iris": (96, 255, 232),
    "eye_ring": (190, 120, 255),
    "eye_pupil": (6, 6, 12),
    "eye_hi": (236, 255, 255),
    "lid": (138, 170, 166),
    "lash": (24, 26, 40),
}
PALETTE_PARTS = ["hair_hi", "brow", "spine", "claw", "web", "song", "lip", "mouth", "throat", "tooth", "eye_white",
                 "eye_rim", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "lid", "lash"]
GLOW_PARTS = ["song", "eye_iris", "eye_ring"]
GLOW_STRENGTH = 0.6
MATERIALS = {
    "skin": "wet", "lid": "wet", "hair": "wet", "hair2": "wet", "hair_hi": "wet", "brow": "wet",
    "top": "scales", "top2": "scales", "trim": "scales", "tail": "scales", "tail2": "scales", "tail3": "scales",
    "fin": "wet", "fin_tip": "wet", "web": "wet", "spine": "shell", "claw": "shell", "tooth": "shell",
    "eye_white": "gloss", "eye_iris": "gloss", "eye_ring": "gloss", "eye_pupil": "gloss", "eye_hi": "gloss",
}
TINT_PARTS = ["tail", "tail2", "tail3", "top", "top2", "fin", "fin_tip"]
TINTS = [
    ("ABYSS", (150, 120, 255)),
    ("CORAL", (255, 120, 110)),
    ("GHOST", (220, 240, 255)),
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.4, 0.9), drop=0.15)
_DARK = (0.75, 0.95)  # a dark tail needs strong studs
STAMPS = {
    "tail": dict(field=dict(_FIELD, chance=0.9), alpha=_DARK),
    "tail2": dict(field=dict(_FIELD, chance=0.9), alpha=_DARK),
    "tail3": dict(field=dict(_FIELD, chance=0.9), alpha=_DARK),
    "top": dict(field=dict(_FIELD, chance=0.8), alpha=_DARK),
    "top2": dict(field=dict(_FIELD, chance=0.8), alpha=_DARK),
    "fin": dict(field=dict(_FIELD, size=0.11, chance=0.6), alpha=_DARK),
    "fin_tip": dict(field=dict(_FIELD, size=0.11, chance=0.6), alpha=_DARK),
}
SHADE = dict(variation=0.05)
TILE = 0.9
STUD_TILES = dict(size=TILE, parts=["tail", "tail2", "tail3", "top", "top2", "trim", "fin", "fin_tip", "hair", "hair2",
                                    "skin"], variants=2, seed=SEED, ngons=True)

# ---------------------------------------------------------------- head and jaw

HEAD = F.HeadLoft([(1.60, 0.09, 0.09, -0.07), (1.68, 0.22, 0.22, -0.03), (1.76, 0.30, 0.29, -0.01),
                   (1.96, 0.37, 0.36, 0.02), (2.16, 0.39, 0.39, 0.03), (2.40, 0.38, 0.38, 0.05),
                   (2.60, 0.30, 0.30, 0.06), (2.74, 0.14, 0.15, 0.06)])
MOUTH_Z = 1.82
HINGE = (0.0, 0.12, 1.88)


def mouth_lift(angle):
    """The mouth line rises from the front round toward the ears: a closed smile that runs too far."""
    return 0.075 * min(angle, 115.0) ** 2 / 115.0 ** 2


HEAD_W = {"Head": 1.0}
JAW_W = {"Jaw": 1.0}


def _head(mb):
    cut = HEAD.ring(MOUTH_Z, mouth_lift)
    cranium = [cut] + [HEAD.ring(z) for z in (1.96, 2.16, 2.40, 2.70)]
    zs = [MOUTH_Z, 1.96, 2.16, 2.40, 2.70]

    def cpart(i, j):
        back = 3 <= j <= 8  # the back half of the ring (round12 order: front corner, +X side, back, -X side)
        if zs[i] >= 2.30 or (back and zs[i] >= 1.90):
            return "hair" if (i + j) % 3 else "hair2"
        return "skin"

    F.ring_loft(mb, cranium, lambda p, i: HEAD_W, cpart, name="head", cap_parts=("mouth", "hair"))
    jaw = [HEAD.ring(1.60), HEAD.ring(1.72), cut]
    F.ring_loft(mb, jaw, lambda p, i: JAW_W, lambda i, j: "skin", name="jaw", cap_parts=("skin", "mouth"))
    return cut


def _rim_point(ang):
    """The point on the faceted cut ring at `ang` degrees round from the front (+ toward +X), raised by
    mouth_lift, and its level outward normal."""
    w, d, yc = HEAD.at(MOUTH_Z)
    half = F.round12(w, d)
    poly = [(x, yc - f) for x, f in half] + [(-x, yc - f) for x, f in reversed(half)]
    a = math.radians(ang)
    dx, dy = math.sin(a), -math.cos(a)
    best = None
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        ex, ey = x2 - x1, y2 - y1
        det = -ex * dy + dx * ey
        if abs(det) < 1e-12:
            continue
        qx, qy = -x1, yc - y1
        t = (-qx * dy + dx * qy) / det
        r = (ex * qy - ey * qx) / det
        if -1e-9 <= t <= 1 + 1e-9 and r > 0:
            best = (x1 + t * ex, y1 + t * ey, geo.norm((ey, -ex, 0.0)))
            break
    x, y, n = best
    if geo.dot(n, (x, y - yc, 0.0)) < 0:
        n = geo.mul(n, -1.0)
    return (x, y, MOUTH_Z + mouth_lift(abs(ang))), n


def _teeth(mb, cut):
    """Needle teeth along the front and sides, hidden inside the shut head: the upper row hangs from the
    cranium's rim, the lower stands on the jaw's, between them. Then the closed lips: a dark line along
    the cut, round the front and the sides toward the ears: a smile that runs too far."""
    n_up = 10
    for k in range(2 * n_up - 1):
        ang = -100.0 + 200.0 * (k + 0.5) / (2 * n_up - 1)
        p, n = _rim_point(ang)
        inward = geo.mul(n, -1.0)
        u = abs(ang) / 100.0
        size = 1.0 - 0.45 * u
        root = geo.add(p, geo.mul(inward, 0.05))
        if k % 2 == 0:
            F.flat_tooth(mb, root, geo.norm(geo.add((0, 0, -1), geo.mul(inward, 0.45))), n, 0.036 * size + 0.012,
                         0.10 * size, HEAD_W)
        else:
            F.flat_tooth(mb, root, geo.norm(geo.add((0, 0, 1), geo.mul(inward, 0.45))), n, 0.032 * size + 0.010,
                         0.085 * size, JAW_W)
    pts = [_rim_point(-108.0 + 216.0 * k / 14) for k in range(15)]
    for (a, na), (b, nb) in zip(pts, pts[1:]):
        a2, b2 = geo.add(a, geo.mul(na, 0.003)), geo.add(b, geo.mul(nb, 0.003))
        quad = [geo.add(a2, (0, 0, -0.009)), geo.add(b2, (0, 0, -0.009)), geo.add(b2, (0, 0, 0.011)),
                geo.add(a2, (0, 0, 0.011))]
        mb.face([mb.vert(q, HEAD_W) for q in quad], "lip", outward=geo.norm(geo.add(na, nb)))


# ---------------------------------------------------------------- body and tail

BODY = [(1.36, 0.04, 0.22, 0.12), (1.26, 0.03, 0.33, 0.16), (1.08, 0.02, 0.30, 0.17), (0.60, 0.03, 0.21, 0.14),
        (0.52, 0.035, 0.22, 0.145), (0.44, 0.04, 0.24, 0.15), (0.26, 0.05, 0.29, 0.18), (-0.10, 0.07, 0.30, 0.19),
        (-1.20, 0.13, 0.245, 0.165), (-1.80, 0.13, 0.18, 0.13), (-2.35, 0.10, 0.12, 0.095),
        (-2.80, 0.06, 0.07, 0.06), (-3.10, 0.03, 0.045, 0.04)]
TOP_HEM = 0.52
TRIM = 0.44
SPINE = ["Head", "Neck", "Chest", "Spine", "Hips", "Tail1", "Tail2", "Tail3", "Tail4", "Fluke"]
SPINE_J = [-1.62, -1.36, -0.92, -0.48, 0.15, 1.00, 1.80, 2.45, 3.05]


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
        if z > TOP_HEM:
            return "top2" if (i + j) % 2 else "top"
        if z > TRIM:
            return "trim"
        if z < -1.9:
            return "tail3" if (i + j) % 2 else "tail2"
        return "tail2" if (i + j) % 2 else "tail"

    F.tube(mb, path, sizes, body_w, part, half_fn=F.round12, up=F.FWD, name="body")


def _neck(mb):
    """A long neck, its front marked with the glowing chevrons of her song; its top, inside the jaw when
    it's shut, is the back of the throat when it opens."""
    def part(kind, k, s, i, j):
        return "throat" if s > 0.55 else "skin"

    F.tube(mb, [(0.0, 0.04, 1.28), (0.0, 0.03, 1.62), (0.0, 0.05, 1.90)], [(0.09, 0.085), (0.095, 0.09), (0.10, 0.10)],
           lambda p, s: {"Neck": 1.0} if p[2] < 1.55 else {"Head": 1.0}, part, up=F.FWD, name="neck",
           caps=(False, False))
    # three chevrons, laid along the neck's facets so they sit on the skin all the way across
    w, h, yc = 0.092, 0.088, 0.036
    def at(x, z):
        ax = abs(x)
        f = h if ax <= 0.42 * w else h - (ax - 0.42 * w) * h / w
        nrm = (0.0, -1.0, 0.0) if ax <= 0.42 * w else geo.norm((h * (1 if x > 0 else -1), -w, 0.0))
        return geo.add((x, yc - f, z), geo.mul(nrm, 0.004)), nrm
    for k, z in enumerate((1.36, 1.45, 1.54)):
        for s in (1, -1):
            xs = [0.0, 0.42 * w * s, 0.86 * w * s]
            for x0, x1 in zip(xs, xs[1:]):
                (p0, n0), (p1, n1) = at(x0, z + 0.45 * abs(x0)), at(x1, z + 0.45 * abs(x1))
                nn = geo.norm(geo.add(n0, n1))
                quad = [geo.add(p0, (0, 0, -0.013)), geo.add(p1, (0, 0, -0.013)), geo.add(p1, (0, 0, 0.013)),
                        geo.add(p0, (0, 0, 0.013))]
                mb.face([mb.vert(q, {"Neck": 1.0}) for q in quad], "song", outward=nn)


# ---------------------------------------------------------------- arms and webbed claws

SHOULDER, ELBOW, WRIST = (0.29, 0.03, 1.22), (0.47, 0.07, 0.82), (0.53, 0.0, 0.47)


def _arm(mb, s):
    L = "L" if s > 0 else "R"
    pts = [(SHOULDER[0] * s, SHOULDER[1], SHOULDER[2]), (ELBOW[0] * s, ELBOW[1], ELBOW[2]),
           (WRIST[0] * s, WRIST[1], WRIST[2])]

    def w(p, sp):
        if sp < 0.12:
            return W.mix(({"Chest": 1.0}, 1.0 - sp / 0.12), ({"UpperArm" + L: 1.0}, sp / 0.12))
        return W.chain(sp, ["UpperArm" + L, "Forearm" + L], [0.5], blend=0.08)

    F.tube(mb, pts, [(0.070, 0.066), (0.052, 0.050), (0.044, 0.040)], w, lambda *a: "skin", half_fn=F.octa,
           up=F.FWD, name="arm", caps=(False, False))
    d = geo.norm(geo.sub(pts[2], pts[1]))
    side = geo.norm(geo.cross(d, (0, -1, 0)))
    fwd = geo.cross(side, d)
    hw = {"Hand" + L: 1.0}
    palm = geo.add(pts[2], geo.mul(d, 0.07))
    geo.box(mb, palm, (side, fwd, d), (0.028, 0.055, 0.06), hw, "skin", name="hand")
    # three long clawed fingers, splayed, webbed between
    tips = []
    for k, spread in enumerate((-0.55, 0.0, 0.55)):
        base = geo.add(palm, geo.add(geo.mul(d, 0.05), geo.mul(fwd, 0.035 * (k - 1))))
        dirn = geo.norm(geo.add(d, geo.mul(fwd, spread)))
        knuckle = geo.add(base, geo.mul(dirn, 0.11))
        tip = geo.add(knuckle, geo.mul(geo.norm(geo.add(dirn, geo.mul(side, -0.25 * s))), 0.10))
        F.tube(mb, [base, knuckle], [(0.016, 0.016), (0.014, 0.014)], lambda p, sp: hw, lambda *a: "skin",
               half_fn=F.square, up=side, name="finger", caps=(False, False))
        F.tube(mb, [knuckle, tip], [(0.016, 0.016), (0.002, 0.002)], lambda p, sp: hw, lambda *a: "claw",
               half_fn=F.square, up=side, name="claw", caps=(False, False))
        tips.append((base, knuckle))
    for (b1, k1), (b2, k2) in zip(tips, tips[1:]):
        F.sheet(mb, [b1, k1, geo.lerp(k1, k2, 0.5), k2, b2], side, hw, "web")


# ---------------------------------------------------------------- fins: spines everywhere

def _mirror(fin, s):
    return [dict(st, le=(st["le"][0] * s, st["le"][1], st["le"][2]), te=(st["te"][0] * s, st["te"][1], st["te"][2]))
            for st in fin]


def _spined(stations_along, heights, base_t=0.03):
    """A fin built along the body (each station a chord from the root outward), alternating tall spines
    and deep dips between them: a lionfish's spiked crest."""
    out = []
    n = len(stations_along)
    for k, ((root, outward), h) in enumerate(zip(stations_along, heights)):
        out.append(dict(s=k / (n - 1), le=root, te=geo.add(root, geo.mul(outward, h)), t=base_t))
    return out


def _tail_back(z):
    for a, b in zip(BODY, BODY[1:]):
        if b[0] <= z <= a[0]:
            t = (z - a[0]) / (b[0] - a[0])
            y = a[1] + (b[1] - a[1]) * t
            d = a[3] + (b[3] - a[3]) * t
            return (0.0, y + d - 0.02, z)
    return (0.0, BODY[-1][1], z)


DORSAL = _spined([(_tail_back(0.20 - 2.4 * k / 8), (0.0, 0.94, -0.34)) for k in range(9)],
                 [0.32 if k % 2 == 0 else 0.07 for k in range(9)])
# The barbed fluke: two hooked blades, sickle-curved, with barbs along their back edges.
FLUKE = F.serrate(curved_fin((0.0, 0.03, -2.92), (0.0, 0.05, -3.22), (0.78, 0.18, -3.90), n=7, bow=0.22, hollow=0.12,
                             tip_chord=0.16, thick=(0.07, 0.03), arc=(0.0, -0.08, 0.0)),
                  notches=((0.30, 0.44), (0.56, 0.70), (0.82, None)), depth=0.45)
HIP_FIN = F.serrate(curved_fin((0.26, 0.07, 0.10), (0.27, 0.10, -0.30), (0.56, 0.28, -0.40), n=5, bow=0.10, hollow=0.25,
                               tip_chord=0.03, thick=(0.035, 0.015)), notches=((0.50, None),), depth=0.50)
EAR = F.serrate(curved_fin((0.36, -0.04, 2.32), (0.37, 0.16, 2.00), (0.80, 0.40, 2.56), n=6, bow=0.10, hollow=0.22,
                           tip_chord=0.03, thick=(0.03, 0.012)), notches=((0.30, 0.45), (0.62, 0.76), (0.88, None)), depth=0.5)
SHOULDER_FIN = F.serrate(curved_fin((0.16, 0.11, 1.34), (0.30, 0.13, 1.28), (0.40, 0.32, 1.66), n=5, bow=0.10,
                                    hollow=0.22, tip_chord=0.02, thick=(0.03, 0.012)),
                         notches=((0.35, 0.55), (0.72, None)), depth=0.45)


def _fins(mb):
    geo.fin(mb, DORSAL, lambda p, sp: body_w(p), hint=(1, 0, 0), tip_s=-1.0, parts=("fin", "fin_tip"), name="dorsal",
            root_cap=False, tip_cap=True, section="diamond")
    for s in (1, -1):
        # sharp "diamond" sections: spines want hard edges, and they cost a third less than slabs
        geo.fin(mb, _mirror(FLUKE, s), lambda p, sp: {"Fluke": 1.0} if sp > 0.08 else body_w(p), hint=(0, -1, 0),
                tip_s=0.55, parts=("fin", "fin_tip"), name="fluke", section="diamond")
        geo.fin(mb, _mirror(HIP_FIN, s), lambda p, sp: body_w(p), hint=(0.3 * s, -1, 0), tip_s=0.6,
                parts=("fin", "fin_tip"), name="hipfin", section="diamond")
        geo.fin(mb, _mirror(EAR, s), lambda p, sp: HEAD_W, hint=(s, 0, 0.3), tip_s=0.55, parts=("fin", "fin_tip"),
                name="ear", section="diamond")


# ---------------------------------------------------------------- hair: long, wet, hanging

def _strand(mb, pts, sizes, bone):
    def w(p, sp):
        return W.mix(({"Head": 1.0}, max(0.0, 1.0 - sp * 3.0)), ({bone: 1.0}, min(1.0, sp * 3.0)))

    rings = F.tube(mb, pts, sizes, w, lambda kind, k, s, i, j: "hair" if i % 2 == 0 else "hair2", half_fn=F.square,
                   up=(0, 0, 1), name="hair", caps=(False, True))
    a, b = rings[1], rings[2]
    quad = [geo.lerp(a[3], b[3], 0.20), geo.lerp(a[0], b[0], 0.20), geo.lerp(a[0], b[0], 0.70),
            geo.lerp(a[3], b[3], 0.70)]
    c = geo.centroid(quad)
    n = geo.norm(geo.sub(c, geo.centroid(a + b)))
    quad = [geo.add(geo.lerp(q, c, 0.55), geo.mul(n, 0.004)) for q in quad]  # a thin wet streak
    mb.face([mb.vert(q, w(q, 0.3)) for q in quad], "hair_hi", outward=n)


def _hair(mb):
    for k, phi in enumerate((-40.0, 0.0, 40.0)):
        a = math.radians(phi)
        sx, cy = math.sin(a), math.cos(a)
        start = (0.33 * sx, 0.06 + 0.31 * cy, 2.30)
        drop = 0.10 * (k % 2)
        pts = [start, (0.40 * sx, 0.12 + 0.40 * cy, 1.80), (0.40 * sx, 0.14 + 0.36 * cy, 1.20 - drop),
               (0.36 * sx, 0.12 + 0.30 * cy, 0.70 - drop)]
        bone = "HairBack" if abs(phi) < 30 else ("HairL" if phi > 0 else "HairR")
        _strand(mb, pts, [(0.11, 0.07), (0.12, 0.07), (0.10, 0.06), (0.02, 0.02)], bone)
    for s in (1, -1):
        # long wet locks hanging in front of the shoulders, clinging
        pts = [(0.30 * s, -0.12, 2.38), (0.40 * s, -0.16, 1.95), (0.36 * s, -0.16, 1.40), (0.30 * s, -0.20, 0.98)]
        _strand(mb, pts, [(0.075, 0.05), (0.085, 0.055), (0.07, 0.05), (0.015, 0.015)], "HairL" if s > 0 else "HairR")
    # a heavy parted fringe, wet and clinging to the forehead
    for x, z, tilt in ((-0.17, 2.42, -28.0), (0.17, 2.42, 28.0)):
        p, n = HEAD.point(x, z, 0.02)
        a = math.radians(tilt)
        v = (math.cos(a), 0.0, -math.sin(a))
        along = geo.norm(geo.sub(v, geo.mul(n, geo.dot(v, n))))
        up = geo.cross(n, along)
        geo.box(mb, p, (along, up, n), (0.16, 0.07, 0.045), HEAD_W, "hair", name="fringe")


# ---------------------------------------------------------------- face

EYE_Z = 2.14
_eye_c, _eye_n = HEAD.point(0.165, EYE_Z, -0.012)
FACE = F.FaceRig(_eye_c, geo.norm(geo.add(_eye_n, (0.08, 0.0, 0.0))), 0.082, lambda p: HEAD_W, parent="Head",
                 iris=0.92, pupil=0.22, pupil_aspect=0.40, look=(0.0, 0.0), sparkle=1, aspect=1.70, round_=0.22,
                 slant=16.0, ring=(0.60, "eye_ring"), lid_park=0.20, depth=0.03,
                 layer=0.006, cheap=True, brow_segments=2, lid_back=0.03,
                 brow=dict(c=HEAD.point(0.17, 2.28, 0.006)[0], n=HEAD.point(0.17, 2.28)[1], d=(-1.0, 0.0, 0.16),
                           half=(0.10, 0.016, 0.014), curve=0.18, end=-0.10, taper=0.6))  # serene: inner ends up, outer down


def build(mb):
    cut = _head(mb)
    _teeth(mb, cut)
    _neck(mb)
    _body(mb)
    for s in (1, -1):
        _arm(mb, s)
    _fins(mb)
    _hair(mb)
    FACE.build(mb)


# ---------------------------------------------------------------- rig

def _arm_bones(s):
    L = "L" if s > 0 else "R"
    sh, el, wr = [(p[0] * s, p[1], p[2]) for p in (SHOULDER, ELBOW, WRIST)]
    hand_tip = geo.add(wr, geo.mul(geo.norm(geo.sub(wr, el)), 0.25))
    return [dict(name="UpperArm" + L, head=sh, tail=el, parent="Chest"),
            dict(name="Forearm" + L, head=el, tail=wr, parent="UpperArm" + L),
            dict(name="Hand" + L, head=wr, tail=hand_tip, parent="Forearm" + L)]


BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -0.5, 0)),
    dict(name="Hips", head=(0, 0.05, -0.15), tail=(0, 0.04, 0.48), parent="Root"),
    dict(name="Spine", head=(0, 0.04, 0.48), tail=(0, 0.03, 0.92), parent="Hips"),
    dict(name="Chest", head=(0, 0.03, 0.92), tail=(0, 0.04, 1.36), parent="Spine"),
    dict(name="Neck", head=(0, 0.04, 1.36), tail=(0, 0.04, 1.62), parent="Chest"),
    dict(name="Head", head=(0, 0.04, 1.62), tail=(0, 0.05, 2.60), parent="Neck"),
    dict(name="Jaw", head=HINGE, tail=(0, -0.30, 1.76), parent="Head"),
    dict(name="Tail1", head=(0, 0.06, -0.15), tail=(0, 0.11, -1.00), parent="Hips"),
    dict(name="Tail2", head=(0, 0.11, -1.00), tail=(0, 0.13, -1.80), parent="Tail1"),
    dict(name="Tail3", head=(0, 0.13, -1.80), tail=(0, 0.10, -2.45), parent="Tail2"),
    dict(name="Tail4", head=(0, 0.10, -2.45), tail=(0, 0.04, -3.05), parent="Tail3"),
    dict(name="Fluke", head=(0, 0.04, -3.05), tail=(0, 0.10, -3.80), parent="Tail4"),
    dict(name="HairBack", head=(0, 0.33, 2.20), tail=(0, 0.42, 1.10), parent="Head"),
    dict(name="HairL", head=(0.30, 0.20, 2.20), tail=(0.40, 0.30, 1.10), parent="Head"),
    dict(name="HairR", head=(-0.30, 0.20, 2.20), tail=(-0.40, 0.30, 1.10), parent="Head"),
] + _arm_bones(1) + _arm_bones(-1) + FACE.bones()

# ---------------------------------------------------------------- poses


def kick(a, phase=0.0):
    out = {}
    for i, n in enumerate(("Tail1", "Tail2", "Tail3", "Tail4", "Fluke")):
        out[n] = (a * (0.5 + 0.25 * i) * math.sin(math.radians(phase) + i * 1.1), 0.0, 0.0)
    return out


def jaw(deg):
    return {"Jaw": (deg, 0, 0)}


ANGRY = FACE.brows(18)
LURE = pose({"Head": (0, -14, 6), "Neck": (0, -6, 0), "UpperArmL": (-30, -40, 0), "ForearmL": (-35, 0, 0),
             "UpperArmR": (-20, 30, 0), "ForearmR": (-50, 0, 0)}, kick(8, 30))
SING = pose({"Head": (-14, -8, 0), "Neck": (-6, 0, 0), "UpperArmL": (-10, -70, 0), "UpperArmR": (-10, 70, 0)}, jaw(12),
            FACE.brows(-10))
ATTACK = pose({"Root": (35, 0, 0), "Chest": (-10, 0, 0), "Neck": (-14, 0, 0), "Head": (-22, 0, 0),
               "UpperArmL": (-80, -20, 0), "ForearmL": (-20, 0, 0), "UpperArmR": (-80, 20, 0), "ForearmR": (-20, 0, 0),
               "HairBack": (-30, 0, 0), "HairL": (-30, 0, 0), "HairR": (-30, 0, 0)}, jaw(62), ANGRY, kick(16, 70))
SWIM = pose({"Root": (84, 0, 0), "Chest": (-22, 0, 0), "Neck": (-26, 0, 0), "Head": (-30, 0, 0),
             "HairBack": (-60, 0, 0), "HairL": (-55, 0, -10), "HairR": (-55, 0, 10)}, kick(14, 40))

CAMERA = dict(distance=17.0, height=1.0, target=(0, 0, -0.6), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=14.0, height=1.5, target=(0, 0, -0.6))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 20)}),
    ("SIDE", {"Root": (0, 0, -90)}),
    ("THE LURE", pose({"Root": (0, 0, 20)}, LURE)),
    ("SING", pose({"Root": (0, 0, 10)}, SING)),
    ("ATTACK", pose(ATTACK, {"Root": (35, 0, 30)})),
    ("SWIM", pose(SWIM, {"Root": (84, 0, -60)})),
    ("BACK", {"Root": (0, 0, 180)}),
    ("COIL", pose({"Root": (0, 0, 40), "Tail1": (40, 0, 0), "Tail2": (50, 0, 0), "Tail3": (55, 0, 0),
                   "Tail4": (50, 0, 0), "Fluke": (30, 0, 0)}, LURE)),
]
# The hero says "lure" at phone size: she leans in with one clawed hand reaching toward the viewer, her body
# and tail drawn through an S (the curve sideways, in the plane the camera sees), the barbed fluke flicked
# out, her head tilted as she sings.
HERO_POSE = pose({"Spine": (6, -14, 0), "Chest": (8, -16, 0), "Neck": (4, -6, 0), "Head": (8, -12, -14),
                  "Tail1": (8, 34, 0), "Tail2": (-6, -46, 0), "Tail3": (-6, -42, 0), "Tail4": (6, 36, 0),
                  "Fluke": (12, 40, 0),
                  "UpperArmL": (-145, 30, 0), "ForearmL": (-16, 0, 0), "HandL": (-12, 0, 0),
                  "UpperArmR": (22, 30, 0), "ForearmR": (-34, 0, 0),
                  "HairBack": (-14, 12, 0), "HairL": (-10, 10, 0), "HairR": (-10, 10, 0)},
                 jaw(10), FACE.brows(-6), {"Root": (0, 40, 22)})
HERO = dict(pose=HERO_POSE, focus=(0, 0, -0.5), camera=dict(distance=14.6, height=1.2), phone_px=(96, 48))
FOLLOW = dict(pose=pose(SWIM, {"Root": (84, 0, 180)}), focus=(0, 0.5, 0.0), camera=dict(distance=11.0, height=3.6))
EXPRESSIONS = dict(
    base_pose={"Root": (0, 0, 16)}, focus=(0, 0, 2.05), camera=dict(distance=3.8, height=0.2),
    items=[
        ("THE LURE", {}),
        ("LOOK AROUND", FACE.side_look(1.0)),
        ("BLINK", FACE.lids(upper=True, lower=True)),
        ("SING", pose(FACE.brows(-12), jaw(14), FACE.look(up=0.5))),
        ("SLY", pose(FACE.lids(lower=True), FACE.side_look(-0.8), FACE.brows(8))),
        ("HUNGRY", pose(FACE.brows(-6), jaw(6), FACE.look(up=-0.5))),
        ("HISS", pose(ANGRY, jaw(30))),
        ("ATTACK", pose(ANGRY, jaw(62))),
        ("SURPRISED", pose(FACE.brows(-26), FACE.brow_raise(0.03), jaw(20))),
    ])
DETAILS = [
    dict(label="FACE", pose={"Root": (0, 0, 0)}, focus=(0, 0, 2.1), camera=dict(distance=3.6, height=0.2)),
    dict(label="TOO-WIDE JAW", pose=pose({"Root": (0, 0, 30)}, jaw(62), ANGRY), focus=(0, -0.1, 1.95),
         camera=dict(distance=3.6, height=0.3)),
    dict(label="SONG MARKS", pose=pose({"Root": (0, 0, 0), "Head": (-20, 0, 0)}), focus=(0, 0, 1.55),
         camera=dict(distance=2.6, height=0.0)),
    dict(label="WEBBED CLAW", pose=pose({"Root": (0, 0, 40)}, {"UpperArmL": (-70, -30, 0), "ForearmL": (-30, 0, 0)}),
         focus=(0.55, -0.3, 1.0), camera=dict(distance=2.6, height=0.4)),
    dict(label="BARBED FLUKE", pose={"Root": (0, 0, 150)}, focus=(0, 0.1, -3.3), camera=dict(distance=4.6, height=0.6)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0, -0.7), camera=dict(distance=19.0, height=0.3)),
]
