"""Electric eel v2, "The Short Fuse": prey from M; it shocks S sharks.

Remade in the coordinator's review (2026-10-31): v1 read as a stiff, straight khaki log with stickers on it,
and its long flat head, jutting jaw and two fangs read as a crocodile's. v2 is drawn from what Wikipedia
says of Electrophorus electricus and general knowledge of the fish (no pictures): a long, stout body,
round in front and flattened side to side toward the tail; a flattened, U-shaped head with small eyes and a
mouth at the front that opens upward; no dorsal fin; one long anal fin under the body, with no clear end
before the tail (it swims by rippling it); smooth, scaleless skin, brown to black, with a yellow-orange to
red underside.

PERSONALITY = "The Short Fuse" (tough): grumpy and sparky, it zaps first. A true fact a child could say out
loud: "it can shock you with electricity". Tiny eyes glare from under heavy lids and a low, thick brow;
a big, wide frown with a pouting lower lip; the head is a blunt shovel carried low, like a bulldog's.

- One idea: a living battery. Signature: one glowing lightning bolt down each flank, from behind the head
  to near the tail, in long leaning strokes and short jogs back (lightning, not a wave), so the charge reads
  as running through the whole fish (the real electric organs fill most of its length). The bolt is body
  plates (GLOW_PARTS), so it costs no triangles. Real eels have no such marks: it's the electricity made
  visible. In the SHOCK pose the body snaps into a zig-zag like a bolt, the mouth gapes and sparks pop out
  of the head and back.
- Silhouette, pushed: a short, wide, blunt head (a bulldog's, not a crocodile's: no long snout, no jutting
  jaw, no teeth showing); a round body that rests in an S (no straight tubes) and tapers to a thin tail;
  no dorsal fin; a deep anal-fin ribbon rippling from the throat to the tail's tip, its edge orange.
- Colour (real): charcoal brown-black above and on the flanks, an orange throat, chin and belly, a dark
  fin with an orange edge. The bolt is the one accent, glowing pale yellow; the irises are hot red-orange.
- Surfaces (MATERIALS): wet, smooth, scaleless skin at roughness 0.42 (slime's 0.18, and wet's 0.35,
  mirrored the studio sky off the flat head as white patches); the bolt and the sparks glow.

Size (brief, 2026-10-31): 8 studs long. Prey from M; its shock hurts T to S. An NPC: 600 triangles, a 256
map on shared stud tiles, a rigid copy for the pool (without the parked sparks), colour variants as tints,
and a metal golden version. It rests in its commonest state, swimming in an S, since the rigid copy is its
rest pose.

Rig: Head and Jaw (a snap); a chain of six spine bones for the S-wave: Spine1 runs forward from the middle
to the neck, Spine2 to Spine6 back to the tip; SparkHead and SparkBody pop the sparks out for a shock.

Axes: the eel faces -Y, +Z is up, and its left side is +X. 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import i_creatures as K  # noqa: E402

from studkit import body, geo  # noqa: E402
from studkit import weights as W  # noqa: E402

NAME = "electric-eel"
OBJECT_NAME = "ElectricEel"
CLASS = "npc"
TEXTURE_SIZE = 256
SEED = 23
EXPORTS = [dict(suffix="_rigid", drop_parts=["spark"])]
PERSONALITY = ("The Short Fuse: grumpy and sparky, tiny eyes glaring from under heavy lids and a low thick brow, "
               "a big wide frown with a pouting lower lip, a blunt bulldog head carried low; a living battery "
               "with a lightning bolt down each flank")

# Shared stud tiles: 8 studs of eel is too much skin for fixed-size studs in a 256 map. Every tiled part
# costs a set of tiles, so the head and jaw reuse the body's parts.
TILE = 1.0
STUD_TILES = dict(size=TILE, parts=["back", "body", "belly", "fin"], variants=3, seed=SEED)

PALETTE = {
    "back": (54, 45, 35),         # charcoal brown-black
    "body": (74, 61, 44),         # the flanks, a shade lighter and browner
    "belly": (240, 134, 42),      # orange throat, chin and belly (real)
    "bolt": (255, 240, 128),      # the charge: pale electric yellow, glowing
    "spark": (255, 250, 190),
    "fin": (92, 80, 62),          # a dusky membrane, lighter than the body
    "fin_edge": (236, 140, 54),
    "mouth": (64, 22, 30),
    "lip": (250, 170, 82),        # the pouting lower lip, paler than the chin
    "eye_white": (250, 246, 230),
    "eye_iris": (236, 76, 36),    # a hot red-orange iris: a short fuse
    "eye_pupil": (20, 16, 18),
    "eye_hi": (255, 255, 250),
    "lid": (62, 52, 40),
    "lash": (22, 18, 14),
    "brow": (30, 27, 22),
}
PALETTE_PARTS = ["bolt", "spark", "fin_edge", "mouth", "lip", "eye_white", "eye_iris", "eye_pupil", "eye_hi",
                 "lid", "lash", "brow"]

GLOW_PARTS = ["bolt", "spark"]
GLOW_STRENGTH = 0.55

SKIN = (0.0, 0.42)  # wet, a touch rougher than "wet" (0.35), which mirrored white off the flat head
EYE = (0.0, 0.38)   # glossy but not "gloss" (0.22), which mirrored the studio sky and turned dark irises white
MATERIALS = {"back": SKIN, "body": SKIN, "belly": SKIN, "fin": SKIN, "fin_edge": SKIN, "lid": SKIN, "brow": SKIN,
             "lash": SKIN, "lip": SKIN, "bolt": (0.0, 0.30), "spark": (0.0, 0.30), "mouth": "matte",
             "eye_white": EYE, "eye_iris": EYE, "eye_pupil": EYE, "eye_hi": EYE}

# The dark skin takes a variant's tint; the orange belly and fin edge, the bolt and the face keep theirs.
# The tints are deep, so every variant stays a dark eel with a glowing bolt.
TINT_PARTS = ["back", "body", "fin", "lid"]
TINTS = [
    ("DEEP BLUE", (70, 104, 176)),
    ("WINE", (150, 62, 76)),
    ("MOSS", (88, 122, 70)),
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_SOLID = (0.60, 0.92)  # a dark eel: studs need more contrast to show
_FAINT = (0.35, 0.60)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, fill=(0.4, 0.9), chance=0.9), alpha=_SOLID),
    "belly": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.8), alpha=_FAINT),
    "fin": dict(field=dict(_FIELD, size=0.11, fill=(0.4, 0.9), chance=0.8), alpha=_SOLID),
}

# ---------------------------------------------------------------- the body and its bolt

SPINE = ["Head", "Spine1", "Spine2", "Spine3", "Spine4", "Spine5", "Spine6"]
JOINTS = [-2.60, -0.90, 0.30, 1.40, 2.40, 3.20]


def weights(p, *_):
    return W.chain(p[1], SPINE, JOINTS, blend=0.32)


def wave(y):
    """The rest pose's S, sideways: none over the head, growing toward the tail."""
    k = min(1.0, max(0.0, (y + 2.6) / 2.4))
    amp = 0.14 + 0.26 * min(1.0, max(0.0, (y + 0.4) / 4.0))
    return amp * k * k * (3 - 2 * k) * math.sin(2 * math.pi * (y + 1.0) / 5.2)


# (y, half width, top, bottom, the bolt's middle in degrees down from the top). Round in front, taller than
# wide toward the tail. Rings alternate long and short gaps: the bolt runs down the flank across each long
# gap (a stroke) and jogs back up across each short one, so it zig-zags like lightning, not like a wave.
BODY_STATIONS = [
    (-2.70, 0.40, 0.38, -0.36, 70), (-2.20, 0.41, 0.40, -0.38, 58), (-1.22, 0.41, 0.40, -0.38, 104),
    (-0.94, 0.40, 0.40, -0.38, 57), (0.10, 0.37, 0.38, -0.36, 104), (0.38, 0.36, 0.38, -0.35, 60),
    (1.36, 0.31, 0.35, -0.32, 102), (1.62, 0.29, 0.34, -0.31, 62), (2.52, 0.22, 0.29, -0.26, 100),
    (2.76, 0.20, 0.27, -0.24, 68), (3.48, 0.11, 0.18, -0.15, 90), (4.05, 0.025, 0.04, -0.03, 90)]
BOLT_HALF = 9.0     # degrees: the bolt's half width
BOLT_RINGS = (1, 9)  # the bolt runs from ring 1 (behind the head) to ring 9; none on the neck or the tip
BELLY_END = 2.2     # the orange underside stops here; behind it the underside is dark


def eel_half(st):
    y, w, top, bot, tc = st
    zc, h = 0.5 * (top + bot), 0.5 * (top - bot)
    angles = [24.0, tc - BOLT_HALF, tc + BOLT_HALF, 118.0, 154.0]
    return [(w * math.sin(math.radians(a)), zc + h * math.cos(math.radians(a))) for a in angles]


EEL_PARTS = ("back", "bolt", "body", "belly")  # segments of eel_half, top to bottom


def body_ring(st):
    ring = body.ring_from_half(eel_half(st), st[0])
    dx = wave(st[0])
    return [(x + dx, yy, z) for x, yy, z in ring]


def _body(mb):
    rings = [body_ring(st) for st in BODY_STATIONS]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return "body"
        y = BODY_STATIONS[i][0]
        kind, k = body.ring_edge(j, n_half)
        if kind == "top":
            return "back"
        if kind == "bottom":
            return "belly" if y < BELLY_END else "body"
        p = EEL_PARTS[k]
        if p == "bolt" and not (BOLT_RINGS[0] <= i < BOLT_RINGS[1]):
            p = "body"
        if p == "belly" and y >= BELLY_END:
            p = "body"
        return p

    geo.loft(mb, rings, weights, part, caps=(False, True), name="body")


def body_bottom(y):
    """The belly's centre line at y (with the S): where the ribbon fin roots."""
    st = BODY_STATIONS
    for a, b in zip(st, st[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return (wave(y), y, a[3] + (b[3] - a[3]) * t)
    return (wave(st[-1][0]), st[-1][0], st[-1][3])


# ---------------------------------------------------------------- head and jaw

# The head is split at the mouth line into a flat, broad upper head and the lower jaw. A short, blunt,
# U-shaped head, widest at the cheeks behind the mouth's corners: a bulldog's, not a crocodile's. Its
# back runs into the neck. Stations: (y, half width, top, lip); the lip line drops toward the corners,
# a frown.
HEAD = [(-4.00, 0.34, 0.19, -0.02), (-3.82, 0.50, 0.29, -0.04), (-3.50, 0.57, 0.36, -0.10),
        (-3.14, 0.58, 0.40, -0.18), (-2.62, 0.45, 0.40, -0.15)]
# How far the mouth line drops at the outer edge of each station, below its middle: the frown, which shows
# head-on as well as from the side (a level lip line read as a straight slot across the face).
FROWN = [0.06, 0.10, 0.13, 0.08, 0.0]
# (y, half width, lip, bottom): the lower jaw, its front a touch ahead of the upper lip and turned up
# (the mouth opens upward), a pout; the chin and throat orange.
JAW = [(-4.07, 0.32, 0.01, -0.16), (-3.80, 0.48, -0.05, -0.27), (-3.32, 0.56, -0.15, -0.36),
       (-2.62, 0.45, -0.15, -0.37)]
JAW_FROWN = [0.06, 0.10, 0.11, 0.0]
CORNER_Y = -3.24  # the mouth's corner: the dark lip runs from the front to here


def head_half(w, top, lip, frown=0.0):
    """The upper head: a flat, broad dome over a palate at the lip line, the lip dropping by `frown` at
    its outer edge."""
    d = top - lip
    return [(0.42 * w, top), (0.86 * w, top - 0.30 * d), (w, lip - frown + 0.24 * d), (0.92 * w, lip - frown),
            (0.40 * w, lip)]


def jaw_half(w, lip, bot, frown=0.0):
    """The lower jaw: its floor at the lip line, a pale pouting lip along its top edge (dropping by `frown`
    at its outer edge, under the upper lip's), the chin's side and underside."""
    d = lip - bot
    return [(0.40 * w, lip), (0.92 * w, lip - frown), (w, lip - frown - 0.42 * d), (0.62 * w, bot)]


HEAD_W = {"Head": 1.0}
JAW_W = {"Jaw": 1.0}


def _in_mouth(y0, y1):
    return max(y0, y1) <= CORNER_Y + 1e-6


def _head(mb):
    rings = [body.ring_from_half(head_half(w, top, lip, f), y) for (y, w, top, lip), f in zip(HEAD, FROWN)]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return "back"
        kind, k = body.ring_edge(j, n_half)
        if kind == "bottom" or k == 3:
            return "mouth"  # the palate
        if kind == "top" or k == 0:
            return "back"
        if k == 2 and _in_mouth(HEAD[i][0], HEAD[i + 1][0]):
            return "mouth"  # the upper lip's edge: with the jaw's lip, the mouth line from the side
        return "body"

    geo.loft(mb, rings, lambda p, i: HEAD_W, part, caps=(True, False), name="head")

    rings = [body.ring_from_half(jaw_half(w, lip, bot, f), y) for (y, w, lip, bot), f in zip(JAW, JAW_FROWN)]
    n_half = len(rings[0]) // 2

    def jpart(i, j, pts):
        if j == -1:
            return "belly"
        kind, k = body.ring_edge(j, n_half)
        if kind == "top":
            return "mouth"  # the mouth's floor
        if k == 0:
            return "lip" if _in_mouth(JAW[i][0], JAW[i + 1][0]) else "belly"
        return "belly"  # the orange chin and throat

    geo.loft(mb, rings, lambda p, i: JAW_W, jpart, caps=(True, False), name="jaw")


# ---------------------------------------------------------------- face

EYE_Y, EYE_SIZE = -3.62, 0.085
EYE_ALONG = 0.66  # how far out along the top chamfer, from its inner edge


def head_at(y):
    for a, b in zip(HEAD, HEAD[1:]):
        if a[0] <= y <= b[0]:
            f = (y - a[0]) / (b[0] - a[0])
            return [a[k] + (b[k] - a[k]) * f for k in range(4)]
    return list(HEAD[-1])


def chamfer_facet(y, side):
    """The upper head's top chamfer (the facet between the crown and the cheek) round y on one side, as
    the loft builds it: its four corners from the two rings either side of y, and its outward normal."""
    for k, (a, b) in enumerate(zip(HEAD, HEAD[1:])):
        if a[0] <= y <= b[0]:
            break
    corners = []
    for (yy, w, top, lip), f in ((a, FROWN[k]), (b, FROWN[k + 1])):
        h = head_half(w, top, lip, f)
        corners.append(((h[0][0] * side, yy, h[0][1]), (h[1][0] * side, yy, h[1][1])))
    quad = [corners[0][0], corners[0][1], corners[1][1], corners[1][0]]
    n = geo.newell(quad)
    if n[2] < 0:
        n = geo.mul(n, -1.0)
    return corners, n


def chamfer_point(y, side, t):
    """A point on the chamfer at y, a share t of the way out from its inner edge, and the facet's normal."""
    corners, n = chamfer_facet(y, side)
    (i0, o0), (i1, o1) = corners
    f = (y - i0[1]) / (i1[1] - i0[1])
    inner, outer = geo.lerp(i0, i1, f), geo.lerp(o0, o1, f)
    return geo.lerp(inner, outer, t), n


def decal(mb, center, u, v, n, pts2, part, weights, lift=0.006):
    c = geo.add(center, geo.mul(n, lift))
    vs = [mb.vert(p, weights) for p in K.polygon(c, u, v, pts2)]
    mb.face(vs, part, outward=n, prism="decal")


def _eye(mb, s):
    """A tiny eye lying flush on the chamfer: white, iris, pupil and a glint as flat layers, under a heavy
    lid. Flush, so head-on it doesn't stand off the head like a goggle (it did when it was a raised plate
    at the head's corner)."""
    p, n = chamfer_point(EYE_Y, s, EYE_ALONG)
    up = geo.norm(geo.sub((0.0, 0.6, 1.0), geo.mul(n, geo.dot((0.0, 0.6, 1.0), n))))  # the eye's top: back, up
    u, v, o = K.eye_frame(n, up)
    decal(mb, p, u, v, o, K.rounded(EYE_SIZE * 1.12, EYE_SIZE, EYE_SIZE * 0.42, sides=6), "eye_white", HEAD_W,
          lift=0.008)
    lx, ly = -0.10 * s, -0.10        # the glare: forward along the head, a touch down
    ic = geo.add(p, geo.add(geo.mul(u, lx * EYE_SIZE), geo.mul(v, ly * EYE_SIZE)))
    decal(mb, ic, u, v, o, K.rounded(EYE_SIZE * 0.68, EYE_SIZE * 0.68, EYE_SIZE * 0.28, sides=6), "eye_iris", HEAD_W,
          lift=0.012)
    pp = EYE_SIZE * 0.30
    decal(mb, ic, u, v, o, [(pp, pp), (-pp, pp), (-pp, -pp), (pp, -pp)], "eye_pupil", HEAD_W, lift=0.016)
    hc = geo.add(ic, geo.add(geo.mul(u, 0.22 * EYE_SIZE * s), geo.mul(v, 0.18 * EYE_SIZE)))
    hh = 0.13 * EYE_SIZE
    decal(mb, hc, u, v, o, [(hh, hh), (-hh, hh), (-hh, -hh), (hh, -hh)], "eye_hi", HEAD_W, lift=0.020)
    # A heavy lid, its edge dropping toward the snout: the glare.
    fr = dict(u=u, v=v, o=o, center=p, front=0.0, size=EYE_SIZE, aspect=1.12)
    _lid(mb, fr, cover=0.44, tilt=LID_TILT * s)
    return p, o


LID_TILT = 24.0


def _lid(mb, fr, cover, tilt):
    u, v, o = fr["u"], fr["v"], fr["o"]
    size, asp = fr["size"] * 1.06, fr["aspect"]
    outline = K.rounded(size * asp, size, size * 0.42, sides=6)
    t = math.tan(math.radians(tilt))
    edge = (1.0 - 2.0 * cover) * size
    pts2 = K._clip(outline, t, 1.0, edge)
    c = geo.add(fr["center"], geo.mul(o, fr["front"]))
    decal(mb, c, u, v, o, pts2, "lid", HEAD_W, lift=0.024)
    ends = [q for q in pts2 if abs(t * q[0] + q[1] - edge) < 1e-6]
    if len(ends) >= 2:
        (x0, y0), (x1, y1) = ends[0], ends[-1]
        ang = math.atan2(y1 - y0, x1 - x0)
        hl = 0.09 * size
        half_len = 0.5 * math.hypot(x1 - x0, y1 - y0)
        xc, yc = 0.5 * (x0 + x1) - math.sin(ang) * hl, 0.5 * (y0 + y1) + math.cos(ang) * hl
        lu = geo.add(geo.mul(u, math.cos(ang)), geo.mul(v, math.sin(ang)))
        lv = geo.cross(o, lu)
        lc = geo.add(c, geo.add(geo.mul(u, xc), geo.mul(v, yc)))
        decal(mb, lc, lu, lv, o, [(half_len, hl), (-half_len, hl), (-half_len, -hl), (half_len, -hl)], "lash",
              HEAD_W, lift=0.028)


def _brow(mb, s):
    """A low, thick brow lying on the chamfer over the eye's inner side, its front end dropped toward the
    snout and the middle: the scowl, a V seen head-on."""
    p, n = chamfer_point(EYE_Y + 0.03, s, 0.30)
    along = geo.norm((0.38 * s, -1.0, 0.0))            # forward and inward
    along = geo.norm(geo.sub(along, geo.mul(n, geo.dot(along, n))))
    across = geo.cross(n, along)
    outline = K.polygon(geo.sub(p, geo.mul(n, 0.01)), along, across,
                        [(0.15, 0.028), (0.15, -0.036), (-0.13, -0.048), (-0.13, 0.042)])
    K.plate(mb, outline, n, 0.04, HEAD_W, "brow", name="brow")


def _face(mb):
    for s in (1, -1):
        _eye(mb, s)
        _brow(mb, s)


# ---------------------------------------------------------------- fins

FIN_START, FIN_END = -2.34, 4.02
FIN_N = 12


def _fins(mb):
    # The anal fin: one ribbon under the body from the throat to the tail's tip, deepest behind the middle,
    # rippling side to side (an eel swims by rippling it); the outer strip is orange.
    ys = [FIN_START + (FIN_END - FIN_START) * k / FIN_N for k in range(FIN_N + 1)]
    root, mid, edge = [], [], []
    for k, y in enumerate(ys):
        x, _, z = body_bottom(y)
        t = (y - FIN_START) / (FIN_END - FIN_START)
        depth = 0.12 + 0.36 * math.sin(math.pi * min(1.0, t * 1.10) ** 0.80)
        depth *= 1.0 + 0.16 * (1 if k % 2 else -1) * min(1.0, t * 4.0)   # a scalloped edge
        if k == FIN_N:
            depth = 0.10
        ripple = 0.10 * math.sin(2 * math.pi * k / 4.0) * min(1.0, t * 3.0)
        root.append((x, y, z + 0.04))
        mid.append((x + ripple * 0.55, y + 0.04, z - depth * 0.62))
        edge.append((x + ripple, y + 0.08, z - depth))
    K.sheet(mb, root, mid, weights, "fin", name="ribbon")
    K.sheet(mb, mid, edge, weights, "fin_edge", name="ribbon")
    # Small paddle pectorals just behind the head.
    for s in (1, -1):
        a = [(0.36 * s, -2.62, -0.08), (0.36 * s, -2.38, -0.14)]
        b = [(0.66 * s, -2.46, -0.16), (0.60 * s, -2.22, -0.24)]
        K.sheet(mb, a, b, weights, "fin", name="pectoral")


# ---------------------------------------------------------------- sparks

# Sparks parked inside the head and the back, popped out by SparkHead and SparkBody in the SHOCK pose.
SPARK_HEAD_AT = (0.0, -3.10, 0.04)
SPARK_BODY_AT = (0.0, 0.84, 0.0)
BOLT2D = [(-0.03, 0.17), (0.07, 0.17), (0.015, 0.03), (0.07, 0.03), (-0.05, -0.17), (-0.005, -0.03),
          (-0.055, -0.03)]


def _spark(mb, at, facing, scale, bone):
    n = geo.norm(facing)
    u, v = K.axes(n, (0.0, 0.0, 1.0))
    u, v = v, u  # v runs up the bolt
    v = geo.norm(geo.sub((0.0, 0.0, 1.0), geo.mul(n, geo.dot((0.0, 0.0, 1.0), n))))
    u = geo.cross(v, n)
    pts = [geo.add(at, geo.add(geo.mul(u, x * scale), geo.mul(v, y * scale))) for x, y in BOLT2D]
    K.plate(mb, pts, n, 0.01, {bone: 1.0}, "spark", back=True, skip=range(len(pts)), name="spark")


def _sparks(mb):
    hx, hy, hz = SPARK_HEAD_AT
    _spark(mb, (hx + 0.17, hy - 0.02, hz), (0.6, -0.8, 0.2), 1.6, "SparkHead")
    _spark(mb, (hx - 0.17, hy + 0.04, hz), (-0.6, -0.8, 0.2), 1.6, "SparkHead")
    bx, by, bz = SPARK_BODY_AT
    _spark(mb, (bx + wave(by) + 0.10, by - 0.12, bz), (0.85, -0.3, 0.3), 1.5, "SparkBody")
    _spark(mb, (bx + wave(by) - 0.10, by + 0.14, bz), (-0.85, -0.3, 0.3), 1.5, "SparkBody")


def build(mb):
    _body(mb)
    _head(mb)
    _face(mb)
    _fins(mb)
    _sparks(mb)


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -0.6, 0)),
    dict(name="Spine1", head=(0, -0.90, 0.02), tail=(0, -2.60, 0.02), parent="Root"),
    dict(name="Head", head=(0, -2.60, 0.02), tail=(0, -4.00, 0.02), parent="Spine1"),
    dict(name="Jaw", head=(0, -3.00, -0.20), tail=(0, -4.05, -0.12), parent="Head"),
    dict(name="SparkHead", head=SPARK_HEAD_AT, tail=(0, -3.10, 0.40), parent="Head"),
    dict(name="Spine2", head=(0, -0.90, 0.02), tail=(0, 0.30, 0.02), parent="Root"),
    dict(name="Spine3", head=(0, 0.30, 0.02), tail=(0, 1.40, 0.02), parent="Spine2"),
    dict(name="SparkBody", head=SPARK_BODY_AT, tail=(0, 0.84, 0.40), parent="Spine3"),
    dict(name="Spine4", head=(0, 1.40, 0.02), tail=(0, 2.40, 0.02), parent="Spine3"),
    dict(name="Spine5", head=(0, 2.40, 0.0), tail=(0, 3.20, 0.0), parent="Spine4"),
    dict(name="Spine6", head=(0, 3.20, 0.0), tail=(0, 4.05, 0.0), parent="Spine5"),
]


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


def swim(deg, phase=0.0):
    """An eel's S-wave: the headings along the body follow a sine, and each bone turns by the change in
    heading from its parent's (turning each bone by a sine of its own cancelled the bends out)."""
    ys = [-1.75, -0.30, 0.85, 1.90, 2.80, 3.62]   # Spine1 (the neck, pointing forward) to Spine6
    head = [deg * math.sin(2 * math.pi * (y + 1.2) / 5.0 + math.radians(phase)) for y in ys]
    out = {"Spine1": (0, 0, -head[0])}
    prev = 0.0
    for k, name in enumerate(["Spine2", "Spine3", "Spine4", "Spine5", "Spine6"]):
        out[name] = (0, 0, head[k + 1] - prev)
        prev = head[k + 1]
    return out


def snap(deg):
    return {"Jaw": (deg, 0, 0)}


def shock():
    """Zap: the body snaps into a zig-zag like a bolt, the jaw drops, sparks pop out of the head and back."""
    return {"Spine1": (0, 0, 14), "Spine2": (0, 0, -32), "Spine3": (0, 0, 64), "Spine4": (0, 0, -66),
            "Spine5": (0, 0, 64), "Spine6": (0, 0, -50), "Jaw": (26, 0, 0), "Head": (-10, 0, 0),
            "SparkHead": {"loc": (0.0, 0.0, 0.56)}, "SparkBody": {"loc": (0.0, 0.0, 0.62)}}


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=20.0, height=1.0, target=(0, 0, 0), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=4.0, height=17.0, target=(0, 0.0, 0))
POSE_TESTS = [
    ("REST", {}),
    ("SWIM A", swim(24, 270)),
    ("SWIM B", swim(24, 90)),
    ("COIL", {"Spine2": (0, 0, 25), "Spine3": (0, 0, 40), "Spine4": (0, 0, 45), "Spine5": (0, 0, 40),
              "Spine6": (0, 0, 30)}),
    ("SNAP, SIDE", pose({"Root": (0, 0, -90)}, snap(30), swim(6)),
     {"camera": dict(distance=13.0, height=1.5), "focus": (0, -0.5, 0.0)}),
    ("SHOCK", pose({"Root": (-8, 0, 62)}, shock()),
     {"camera": dict(distance=10.0, height=7.0), "focus": (0, -0.6, 0.1)}),
]
DETAILS = [
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 0.0, 0.0), camera=dict(distance=15.0, height=0.6)),
    dict(label="3/4 FRONT", pose={"Root": (-4, 0, 36)}, focus=(0, -0.6, 0.0), camera=dict(distance=11.0, height=2.6)),
    dict(label="FACE", pose={"Root": (0, 0, 24)}, focus=(0, -3.4, 0.05), camera=dict(distance=3.6, height=0.9)),
    dict(label="HEAD-ON", pose={}, focus=(0, -3.4, 0.05), camera=dict(distance=3.4, height=0.5)),
    dict(label="GRUMP, SIDE", pose={"Root": (0, 0, -78)}, focus=(0, -3.3, 0.0), camera=dict(distance=3.6,
                                                                                           height=0.3)),
    dict(label="SNAP", pose=pose({"Root": (0, 0, 30)}, snap(32)), focus=(0, -3.4, -0.1),
         camera=dict(distance=4.2, height=0.9)),
    dict(label="TOP", pose={}, focus=(0, 0.0, 0.0), camera=dict(distance=0.5, height=15.0)),
    dict(label="RIBBON FIN, BELOW", pose={"Root": (0, 0, -90)}, focus=(0, 0.8, -0.3),
         camera=dict(distance=9.0, height=-4.5)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0.0, 0.0),
         camera=dict(distance=15.0, height=0.3)),
]
# The hero: from above and ahead, three-quarters, swimming in a deep S.
HERO = dict(pose=pose({"Root": (-6, 0, 40)}, swim(30, 270), snap(5)), focus=(0, -0.95, 0.0),
            camera=dict(distance=8.8, height=6.8), phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'serpent', 'vertebrae': 26, 'rib_end': 0.26, 'rib_pairs': 5, 'skull_end': 0.09, 'fins': 1}
