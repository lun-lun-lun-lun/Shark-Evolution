"""Ancient turtle: "The Elder", a gentle giant with a reef on its back, prey only from H.

Built overnight from the user's list (2026-10-31), from what Archelon, the giant sea turtle of the late
Cretaceous, is thought to have looked like (a leathery, ridged carapace like a leatherback's, a strongly
hooked beak, huge front flippers), not from any picture. A gentle old elder that has drifted so long a reef
has grown on it: wise, half-closed eyes with a twinkle under long drooping mossy brows, a hooked beak like
an old parrot's, deep wrinkles, and flippers scarred by centuries.

- Signature: the reef on its back, crowned by a crumbling stone shrine (an ancient, generic temple: a
  stepped plinth, four columns, one snapped and fallen, under a cracked pitched roof), sized for avatars
  to stand in; round it coral heads, branching coral, tube sponges, kelp that sways on its own bone,
  barnacle clusters and moss. At 48 px it reads as an island that swims.
- Outline, pushed: a long, low, ridged carapace (five ridges, as on Archelon and the leatherback), huge
  front flippers longer than the shell is wide, a big old head on a wrinkled neck.
- Face: wise, half-closed eyes, warm gold with a lighter ring and two glints (the twinkle), heavy upper lids
  drooping a little at the back, long drooping brows of moss with tufts; a parrot's hooked beak; wrinkle
  rings round the neck and crow's feet at the eyes.
- Colours: a dark grey-green leathery shell with paler ridges and moss, grey-green wrinkled skin, a dark
  horn beak; the reef in coral pink, orange and purple, sponge yellow, kelp olive; grey stone.
- Surfaces (MATERIALS): shell on the carapace and beak, wet skin, matte moss and plastron, stone on the
  shrine and barnacles, slime on the kelp, gloss eyes.

Rig: Root, Body, Head, Jaw, FlipperL/L2, FlipperR/R2, RearL, RearR, Kelp, LidUpperL/R, LidLowerL/R, BrowL/R.

Size (brief, 2026-10-31): 150 studs from beak to tail, and about as wide across the front flippers. Boss
class (10,000 triangles, a 1024 map) on macro studs (K 1.4, as the brief proposes) with shared stud tiles.
Axes: it faces -Y, +Z is up, its left side is +X.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

from studkit import body, geo, paint  # noqa: E402
from studkit import weights as W  # noqa: E402
from studkit.shark import brow as shaped_brow, curve, station  # noqa: E402
import sea_life as SL  # noqa: E402

NAME = "ancient-turtle"
OBJECT_NAME = "AncientTurtle"
PERSONALITY = ("The Elder (sage): a gentle giant, wise half-closed eyes with a twinkle under long drooping mossy "
               "brows, a hooked beak like an old parrot's, a reef and a ruined shrine on its back")
CLASS = "boss"
TEXTURE_SIZE = 1024
SEED = 617
K = 1.4  # macro studs (brief)
TILE = (3.4 * K / 1.4) * 3  # retopo (2026-10-31): one shared tile 3 times as wide, not 3 variants, so plates are cut 3 times less often; studs keep their size
STUD_TILES = dict(size=TILE, parts=["leather", "ridge", "skin", "stone"], variants=1, seed=SEED, ngons=True)

PALETTE = {
    "leather": (78, 86, 76),      # dark grey-green leathery shell
    "ridge": (116, 120, 100),     # its paler ridges
    "moss": (98, 132, 58),
    "plastron": (192, 182, 146),
    "skin": (124, 130, 110),      # grey-green, wrinkled
    "skin_dark": (96, 102, 86),
    "beak": (66, 62, 56),         # dark horn
    "beak_edge": (150, 140, 118),
    "mouth": (120, 62, 62),
    "wrinkle": (98, 104, 88),
    "scar": (182, 184, 164),
    "eye_white": (250, 248, 238),
    "eye_iris": (196, 142, 52),   # warm gold
    "eye_ring": (240, 202, 118),
    "eye_pupil": (24, 18, 12),
    "eye_hi": (255, 252, 236),
    "lid": (124, 130, 110),
    "lash": (60, 62, 52),
    "brow": (112, 146, 70),       # mossy brows
    "stone": (150, 146, 134),
    "stone_dark": (112, 108, 98),
    "coral_pink": (232, 118, 140),
    "coral_orange": (242, 150, 72),
    "coral_purple": (154, 104, 196),
    "sponge": (232, 196, 70),
    "sponge_hole": (70, 46, 30),
    "kelp": (118, 138, 52),
    "barnacle": (196, 192, 178),
    "barnacle_hole": (62, 58, 52),
}
PALETTE_PARTS = ["plastron", "moss", "skin_dark", "beak", "beak_edge", "mouth", "wrinkle", "scar", "eye_white", "eye_iris",
                 "eye_ring", "eye_pupil", "eye_hi", "lid", "lash", "brow", "stone_dark", "coral_pink", "coral_orange",
                 "coral_purple", "sponge", "sponge_hole", "kelp", "barnacle", "barnacle_hole"]

MATERIALS = {
    "leather": "shell", "ridge": "shell", "beak": "shell", "beak_edge": "shell",
    "moss": "matte", "plastron": "matte", "brow": "matte",
    "skin": "wet", "skin_dark": "wet", "wrinkle": "wet", "lid": "wet", "mouth": "wet", "scar": "matte",
    "stone": "stone", "stone_dark": "stone", "barnacle": "stone", "barnacle_hole": "stone",
    "coral_pink": "stone", "coral_orange": "stone", "coral_purple": "stone",
    "sponge": "matte", "sponge_hole": "matte", "kelp": "slime",
    "eye_white": "gloss", "eye_iris": "gloss", "eye_ring": "gloss", "eye_pupil": "gloss", "eye_hi": "gloss",
}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = paint.scale_stamps({
    "leather": dict(field=dict(_FIELD, chance=1.0), alpha=(0.7, 1.0)),
    "ridge": dict(field=dict(_FIELD, chance=1.0), alpha=(0.55, 0.85)),
    "skin": dict(field=dict(_FIELD, fill=(0.3, 0.8), chance=1.0), alpha=(0.5, 0.8)),
    "stone": dict(field=dict(_FIELD, chance=1.0), alpha=(0.6, 0.9)),
}, K)
SHADE = paint.scale_shade(K)

UP = (0.0, 0.0, 1.0)
BODY_W = {"Body": 1.0}

# ---------------------------------------------------------------- the carapace

# A long, low, leathery carapace with five ridges running nose to tail (Archelon's, like a leatherback's).
SHELL_W = curve([(-46.0, 16.0), (-40.0, 30.0), (-28.0, 38.0), (-8.0, 41.0), (14.0, 39.0), (32.0, 32.0),
                 (46.0, 20.0), (54.0, 6.0)])
SHELL_TOP = curve([(-46.0, 8.0), (-38.0, 17.0), (-20.0, 24.0), (0.0, 26.0), (22.0, 23.0), (40.0, 15.0),
                   (54.0, 5.0)])
RIM_Z, LOW_Z, PLASTRON_Z = 1.0, -2.6, -11.0
RIDGE_H = 2.2
# (u, ridge?): where the profile samples the carapace, as shares of its half width; ridges stand up
DOME_U = [(0.03, True), (0.17, False), (0.33, True), (0.50, False), (0.66, True), (0.83, False), (0.96, False)]
# Close together where the outline turns fast at the ends, so no plate there outgrows its stud tile.
KEY_YS = [-46.0, -44.6, -43.0, -41.2, -39.0, -36.4, -33.2, -29.0, -18.0, -6.0, 6.0, 18.0, 30.0, 36.0, 40.0, 43.4,
          46.2, 48.4, 50.4, 52.2, 54.0]


def dome(u):
    u = min(1.0, abs(u))
    return (1.0 - u ** 2.2) ** 0.6


def carapace_z(x, y):
    """The carapace's height at (x, y), ridges and all, as the loft draws it (piecewise between samples)."""
    w = max(1e-6, SHELL_W(y))
    u = min(1.0, abs(x) / w)
    pts = [(0.0, _sample_z(0.03, y, True))] + [(uu, _sample_z(uu, y, r)) for uu, r in DOME_U] + [(1.0, RIM_Z)]
    for (u1, z1), (u2, z2) in zip(pts, pts[1:]):
        if u1 <= u <= u2:
            return z1 + (z2 - z1) * (u - u1) / max(1e-9, u2 - u1)
    return RIM_Z


def _sample_z(u, y, ridge):
    top = SHELL_TOP(y)
    return RIM_Z + (top - RIM_Z) * dome(u) + (RIDGE_H * min(1.0, top / 12.0) if ridge else 0.0)


def shell_half(st_):
    y, w = st_["y"], st_["w"]
    pts = [(u * w, _sample_z(u, y, r)) for u, r in DOME_U]
    pts += [(w, RIM_Z), (0.98 * w, LOW_Z), (0.72 * w, 0.6 * PLASTRON_Z + 0.4 * LOW_Z), (0.30 * w, PLASTRON_Z)]
    return pts


SHELL_PARTS = ("ridge", "leather", "leather", "ridge", "leather", "leather", "leather", "leather", "plastron",
               "plastron", "plastron")
KEY_STATIONS = [dict(y=y, w=SHELL_W(y)) for y in KEY_YS]
STATIONS, COUNTS, SEG_MAP = body.refine(KEY_STATIONS, shell_half, TILE)
# The plastron is a flat palette part (no studs, nothing to stretch), so its segments aren't cut.
COUNTS = COUNTS[:8] + [1] * (len(COUNTS) - 8)
SEG_MAP = [k for k in range(len(COUNTS)) for _ in range(COUNTS[k])]
CAPS = (body.refine_caps(STATIONS, shell_half, TILE)[0], 0)


def _moss(i, j):
    """Patches of moss over the carapace: whole plates, a fixed scatter."""
    return ((i * 7 + j * 13) % 11) in (0, 4) and (i + j) % 3 != 1


def _shell(mb):
    rings = [body.ring_from_half(body.refine_half(shell_half(s), COUNTS, CAPS), s["y"]) for s in STATIONS]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return "skin_dark"  # the ends: the dark opening round the neck, and the tail's
        kind, k = body.ring_edge(j, n_half, CAPS)
        if kind == "top":
            return "ridge"
        if kind == "bottom":
            return "plastron"
        p = SHELL_PARTS[SEG_MAP[k]]
        if p == "leather" and _moss(i, j):
            return "moss"
        return p

    geo.loft(mb, rings, lambda p, i: BODY_W, part, name="body")


def on_shell(x, y, sink=0.6):
    return (x, y, carapace_z(x, y) - sink)


# ---------------------------------------------------------------- the reef


def _dome(mb, c, r, h, part, w=BODY_W):
    """A low, faceted coral head: two hexagonal rings and a top."""
    rings = []
    for f, z in ((1.0, 0.0), (0.82, 0.55 * h), (0.42, 0.95 * h)):
        rings.append([(c[0] + f * r * math.cos(2 * math.pi * (k + 0.5 * f) / 6), c[1] + f * r * math.sin(
            2 * math.pi * (k + 0.5 * f) / 6), c[2] + z) for k in range(6)])
    geo.loft(mb, rings, lambda p, i: w, lambda i, j, pts: part, caps=(False, True), name="coral")


def _branch_coral(mb, c, size, part, seed):
    """Staghorn coral: a few branches forking up and out."""
    for k in range(5):
        a = 2 * math.pi * (k / 5.0 + 0.11 * seed)
        lean = 0.45 + 0.1 * ((k + seed) % 3)
        mid = geo.add(c, (math.cos(a) * size * 0.35 * lean, math.sin(a) * size * 0.35 * lean, size * 0.55))
        tip = geo.add(mid, (math.cos(a + 0.6) * size * 0.3, math.sin(a + 0.6) * size * 0.3, size * 0.4))
        geo.limb(mb, [geo.sub(c, (0, 0, 0.5)), mid, tip], (0.9 * size / 8, 0.7 * size / 8, 0.35 * size / 8), BODY_W,
                 part, overlap=0.3, name="coral")


def _sponges(mb, c, size, seed):
    """A cluster of tube sponges, open at the top."""
    for k, (dx, dy, hf) in enumerate(((0.0, 0.0, 1.0), (1.3, 0.6, 0.7), (-0.9, 1.1, 0.8))):
        base = geo.add(c, (dx * size * 0.4, dy * size * 0.4, -0.5))
        top = geo.add(base, (0.0, 0.0, size * hf))
        r = size * 0.22
        geo.limb(mb, [base, top], (r, r * 1.1), BODY_W, "sponge", name="sponge")
        hole = [geo.add(top, (r * 0.75 * x, r * 0.75 * y, 0.03)) for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        mb.face([mb.vert(p, BODY_W) for p in hole], "sponge_hole", outward=UP, prism="sponge")


def _kelp(mb, c, height, lean, seed):
    """A strand of kelp: a ribbon of three blades, two-sided, its upper part swaying on the Kelp bone."""
    d = geo.norm((math.cos(lean), math.sin(lean), 0.0))
    side = geo.cross(d, UP)
    pts = [c]
    for k in range(1, 4):
        t = k / 3.0
        wob = (1 if (k + seed) % 2 else -1) * 1.4
        pts.append(geo.add(c, geo.add(geo.mul(d, height * 0.25 * t + wob), (0.0, 0.0, height * t))))
    width = 1.6
    for a, b in zip(pts, pts[1:]):
        wa = {"Body": 1.0} if a[2] - c[2] < 0.1 else {"Kelp": 1.0}
        quad = [geo.add(a, geo.mul(side, -width)), geo.add(a, geo.mul(side, width)),
                geo.add(b, geo.mul(side, width * 0.8)), geo.add(b, geo.mul(side, -width * 0.8))]
        idx = [mb.vert(p, wa if k < 2 else {"Kelp": 1.0}) for k, p in enumerate(quad)]
        n = geo.newell(quad)
        mb.face(idx, "kelp", outward=n, prism="kelp")
        mb.face(list(reversed(idx)), "kelp", outward=geo.mul(n, -1.0), prism="kelp")


def _barnacles(mb, pts, w=BODY_W):
    for x, y, r in pts:
        z = carapace_z(x, y)
        n = UP
        ring = [(x + r * math.cos(2 * math.pi * k / 6), y + r * math.sin(2 * math.pi * k / 6), z - 0.3) for k in range(6)]
        top, nn = SL.raised_plate(mb, ring, n, 1.1 * r, 0.6, w, "barnacle", name="barnacle")
        hole = [geo.add(top, (0.42 * r * math.cos(2 * math.pi * k / 6), 0.42 * r * math.sin(2 * math.pi * k / 6), 0.03))
                for k in range(6)]
        mb.face([mb.vert(p, w) for p in hole], "barnacle_hole", outward=UP, prism="barnacle")


CORALS = [  # (x, y, radius, height, part): brain-coral heads
    (14.0, -22.0, 4.2, 3.6, "coral_pink"), (-16.0, -14.0, 3.6, 3.0, "coral_purple"), (20.0, 14.0, 4.6, 3.8, "coral_orange"),
    (-22.0, 18.0, 3.8, 3.2, "coral_pink"), (8.0, 30.0, 3.2, 2.6, "coral_purple"), (-6.0, -30.0, 3.0, 2.4, "coral_orange"),
    (28.0, -4.0, 3.0, 2.4, "coral_purple"),
]
BRANCHES = [(-12.0, 6.0, 9.0, "coral_orange", 0), (10.0, -10.0, 8.0, "coral_pink", 1), (-26.0, -2.0, 7.0, "coral_purple", 2),
            (16.0, 26.0, 7.0, "coral_pink", 3)]
SPONGES = [(-20.0, -24.0, 7.0, 0), (24.0, 4.0, 6.0, 1), (-8.0, 24.0, 6.5, 2)]
KELP = [(-28.0, 8.0, 24.0, 0.4, 0), (-24.0, 12.0, 20.0, 1.0, 1), (26.0, 20.0, 22.0, 2.2, 0), (30.0, 16.0, 18.0, 2.6, 1),
        (-4.0, 36.0, 20.0, 1.6, 1), (4.0, 38.0, 16.0, 1.2, 0), (-30.0, -16.0, 18.0, 3.6, 0)]
BARNACLES = [(30.0, -18.0, 1.6), (32.0, -14.0, 1.2), (28.0, -12.0, 1.0), (-32.0, 4.0, 1.5), (-34.0, 8.0, 1.1),
             (-30.0, 30.0, 1.4), (-26.0, 32.0, 1.0), (22.0, 34.0, 1.3), (12.0, -32.0, 1.2), (-14.0, 34.0, 1.2),
             (34.0, 6.0, 1.3), (36.0, 10.0, 1.0)]


def _reef(mb):
    for x, y, r, h, part in CORALS:
        _dome(mb, on_shell(x, y, 0.8), r, h, part)
    for x, y, size, part, seed in BRANCHES:
        _branch_coral(mb, on_shell(x, y, 0.4), size, part, seed)
    for x, y, size, seed in SPONGES:
        _sponges(mb, on_shell(x, y, 0.2), size, seed)
    for x, y, h, lean, seed in KELP:
        _kelp(mb, on_shell(x, y, 0.4), h, lean, seed)
    _barnacles(mb, BARNACLES)


# ---------------------------------------------------------------- the shrine

SHRINE_Y = -4.0


def _shrine(mb):
    """A crumbling stone shrine on the crown of the shell: a stepped plinth, four columns (one snapped, its top
    fallen beside it), a cracked pitched roof with a corner missing, moss on the stones. Sized so avatars
    (5 studs tall) fit under its roof. Its stone shares the stud tiles, so every block is cut to tile size
    (sea_life.tiled_box)."""
    base_z = carapace_z(0.0, SHRINE_Y) - 1.2
    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)

    def block(c, axes, half, part="stone", skip=("-w",)):
        if part == "stone":
            SL.tiled_box(mb, c, axes, half, BODY_W, part, TILE, skip=skip, name="shrine")
        else:
            geo.box(mb, c, axes, half, BODY_W, part, name="shrine")

    block((0.0, SHRINE_Y, base_z + 1.2), (X, Y, Z), (11.0, 10.0, 1.6))
    block((0.0, SHRINE_Y, base_z + 3.4), (X, Y, Z), (9.0, 8.0, 0.8))
    floor = base_z + 4.2
    col_h = 8.5
    for k, (cx, cy) in enumerate(((-6.5, -5.5), (6.5, -5.5), (-6.5, 5.5), (6.5, 5.5))):
        h = col_h if k != 1 else col_h * 0.45  # the front-left column snapped
        block((cx, SHRINE_Y + cy, floor + 0.5 * h), (X, Y, Z), (1.1, 1.1, 0.5 * h))
        block((cx, SHRINE_Y + cy, floor + 0.4), (X, Y, Z), (1.5, 1.5, 0.4), part="stone_dark")
    # the fallen piece of the snapped column, lying on the plinth's step
    a = math.radians(24)
    block((9.4, SHRINE_Y - 9.0, base_z + 3.1), ((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), Z),
          (2.4, 1.1, 1.1))
    # the roof: a lintel slab and two pitched halves, the front-left corner broken away, tilted where the column fell
    top = floor + col_h
    tilt = math.radians(5)
    lx = (math.cos(tilt), 0.0, -math.sin(tilt))
    lz = (math.sin(tilt), 0.0, math.cos(tilt))
    block((0.4, SHRINE_Y + 1.0, top + 0.7), (lx, Y, lz), (7.8, 7.0, 0.7), skip=())
    for s in (1, -1):
        a = -math.radians(26) * s  # each half slopes down and out from the ridge
        ax = (math.cos(a), 0.0, math.sin(a))
        az = (-math.sin(a), 0.0, math.cos(a))
        cy = SHRINE_Y + (1.6 if s > 0 else 0.6)
        length = 6.0 if s > 0 else 7.2  # the near half's front corner broke away
        block((s * 3.6, cy, top + 3.4), (ax, Y, az), (4.6, length, 0.6), part="stone" if s < 0 else "stone_dark",
              skip=())
    # moss on the roof and a few rubble blocks
    geo.box(mb, (-3.6, SHRINE_Y + 2.0, top + 4.05), ((math.cos(0.45), 0, math.sin(0.45)), Y, (-math.sin(0.45), 0,
            math.cos(0.45))), (2.4, 3.0, 0.2), BODY_W, "moss", name="shrine")
    for x, y, s_ in ((-12.5, SHRINE_Y + 9.0, 1.4), (12.0, SHRINE_Y + 6.0, 1.0), (-9.0, SHRINE_Y - 11.5, 1.2)):
        geo.box(mb, (x, y, carapace_z(x, y) + 0.4), (X, Y, Z), (s_, s_ * 0.8, s_ * 0.7), BODY_W, "stone_dark",
                name="shrine")


# ---------------------------------------------------------------- head, jaw and face

HEAD_ST = [station(*v) for v in (  # (y, half width, top, bottom), front to back: a hooked beak, a big old head
    (-79.2, 1.6, 3.2, -6.0),     # the hook's point
    (-77.6, 4.0, 6.6, -4.4),     # the hook bends down over the lower beak
    (-74.0, 7.0, 10.0, -2.4),    # the upper beak
    (-69.0, 9.8, 12.8, -3.2),
    (-63.0, 11.6, 13.6, -4.6),   # widest, at the eyes
    (-57.0, 11.0, 12.0, -6.0),
    (-50.0, 9.4, 8.8, -7.4),     # the wrinkled neck
    (-42.0, 9.0, 8.0, -7.0),     # inside the shell
)]
HEAD = body.Body(HEAD_ST, lambda st_: SL.bird_profile(st_["w"], st_["h"], st_["zc"]))
CORNER_Y = -60.0
JAW_ST = [(-75.6, 4.6, -3.0, -5.6), (-71.0, 7.6, -3.2, -7.2), (-65.0, 9.6, -4.4, -8.6), (-59.0, 10.0, -5.8, -9.4),
          (-54.0, 9.2, -6.4, -8.8)]
JAW_HINGE = (0.0, -56.0, -5.0)


def head_w(p, *_):
    t = W.ramp(-p[1], 44.0, 52.0)
    return W.normalize({"Body": 1.0 - t, "Head": t}) if t < 1.0 else {"Head": 1.0}


HEAD_HALF = lambda st_: SL.bird_profile(st_["w"], st_["h"], st_["zc"])  # noqa: E731
HEAD_FINE, HEAD_COUNTS, HEAD_SEG = body.refine(HEAD_ST, HEAD_HALF, TILE)
HEAD_CAPS = body.refine_caps(HEAD_FINE, HEAD_HALF, TILE)


def _head(mb):
    fine = [body.ring_from_half(body.refine_half(HEAD_HALF(s), HEAD_COUNTS, HEAD_CAPS), s["y"]) for s in HEAD_FINE]
    n_half = len(fine[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return "beak"
        kind, k = body.ring_edge(j, n_half, HEAD_CAPS)
        k = HEAD_SEG[k] if kind == "side" else k
        c = geo.centroid(pts)
        if c[1] < -72.5:
            return "beak_edge" if c[2] < -1.0 else "beak"
        if c[1] < -71.0 and (kind == "top" or k <= 1):
            return "beak"   # the horn sheath runs a little way back over the snout
        if kind == "bottom" and c[1] < CORNER_Y:
            return "mouth"  # the palate, seen when the jaw drops
        if (kind == "top" or k == 0) and c[1] < -52.0:
            return "skin_dark"
        return "skin"

    geo.loft(mb, fine, head_w, part, caps=(True, False), name="head")


JAW_HALF = lambda st_: SL.beak_profile(st_["w"], st_["top"], st_["bottom"])  # noqa: E731
JAW_FINE, JAW_COUNTS, _JAW_SEG = body.refine([dict(y=y, w=w, top=t, bottom=b) for y, w, t, b in JAW_ST], JAW_HALF,
                                             TILE)
JAW_CAPS = body.refine_caps(JAW_FINE, JAW_HALF, TILE)


def _jaw(mb):
    jw = {"Jaw": 1.0}
    rings = [body.ring_from_half(body.refine_half(JAW_HALF(s), JAW_COUNTS, JAW_CAPS), s["y"]) for s in JAW_FINE]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return "beak"
        kind, k = body.ring_edge(j, n_half, JAW_CAPS)
        if kind == "top":
            return "mouth"
        return "beak" if geo.centroid(pts)[1] < -68.0 else ("skin" if kind != "bottom" else "skin_dark")

    geo.loft(mb, rings, lambda p, i: jw, part, caps=(True, False), name="jaw")


EYE_Y, EYE_Z, EYE_SIZE = -63.5, 5.2, 2.3
EYE_TURN = (-0.30, 0.08)
LIDS = [(0.44, -6.0, True), (0.14, -4.0, False)]  # heavy, a little droopy at the back: wise and half closed
SPOTS = ((0.18, 0.27, 0.18), (-0.22, -0.18, 0.09))  # two glints: the twinkle
LID_PARK = 2.6
BROW_HALF = (4.8, 0.9, 0.8)


def eye_frames(side):
    p, n = HEAD.surface_frame(EYE_Y, EYE_Z, side=side)
    out = geo.norm(geo.add(n, (0.0, EYE_TURN[0], EYE_TURN[1])))
    base = geo.sub(p, geo.mul(out, 0.45))
    v = geo.norm(geo.sub(UP, geo.mul(out, geo.dot(UP, out))))
    u = geo.cross(v, out)
    return base, out, (1.0 if u[1] < 0 else -1.0)


def brow_frame(side):
    p, n = HEAD.surface_frame(EYE_Y + 0.3, EYE_Z + EYE_SIZE + 1.3, side=side)
    d = (0.0, -math.cos(math.radians(10)), math.sin(math.radians(10)))
    d = geo.norm(geo.sub(d, geo.mul(n, geo.dot(d, n))))
    return geo.add(p, geo.mul(n, BROW_HALF[2] - 0.35)), n, d


def _face(mb):
    hw = {"Head": 1.0}
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        base, out, fsign = eye_frames(s)
        look = (0.06 * fsign, -0.06)
        fr = geo.eye(mb, base, out, UP, EYE_SIZE, hw, iris=0.64, pupil=0.36, look=look,
                     highlights=SL.glints(SPOTS, look, LIDS, 0.64, fsign), base_depth=0.55, layer=0.08, chamfer=0.5,
                     ring=(0.78, "eye_ring"))
        for cover, tilt, upper in LIDS:
            SL.resting_lid(mb, base, fr, EYE_SIZE, cover, tilt, upper, fsign, hw, chamfer=0.5, depth=0.7, plate=0.08,
                           lash="lash" if upper else None)
        for upper in (True, False):
            geo.eyelid(mb, base, fr, EYE_SIZE, {("LidUpper" if upper else "LidLower") + L: 1.0}, upper=upper,
                       park=LID_PARK, back=0.8, plate=0.1, chamfer=0.5, lift_extra=0.14)
        c, n, d = brow_frame(s)
        shaped_brow(mb, c, n, d, BROW_HALF, {"Brow" + L: 1.0}, curve=0.12, end=-0.38, taper=0.55, tufts=3, sink=0.35,
                    segments=3, surface=lambda q, s=s: HEAD.surface_frame(q[1], q[2], side=s))
        # crow's feet at the back corner of each eye
        for k, dz in enumerate((1.4, 0.0, -1.4)):
            a = HEAD.surface_frame(EYE_Y + 3.0, EYE_Z + dz * 0.6, side=s)
            b = HEAD.surface_frame(EYE_Y + 6.2, EYE_Z + dz * 1.6, side=s)
            SL.ridge(mb, [a, b], 0.5, 0.25, hw, "wrinkle", sink=0.3)
    # forehead wrinkles over the crown
    for y in (-58.5, -61.0):
        st_ = HEAD.params_at(y)
        path = [HEAD.surface_frame(y, st_["zc"] + 0.55 * st_["h"], side=1),
                ((0.0, y, st_["zc"] + st_["h"] + 0.05), UP),
                HEAD.surface_frame(y, st_["zc"] + 0.55 * st_["h"], side=-1)]
        SL.ridge(mb, path, 0.7, 0.35, hw, "wrinkle", sink=0.3)


def _neck_wrinkles(mb):
    """Deep rings of wrinkles round the old neck."""
    for y in (-46.0, -49.5, -53.0):
        st_ = HEAD.params_at(y)
        path = []
        for a in (-150, -90, -30, 30, 90, 150):
            t = math.radians(a)
            side = 1 if math.cos(t) >= 0 else -1
            z = st_["zc"] + st_["h"] * 0.92 * math.sin(t)
            path.append(HEAD.surface_frame(y, z, side=side))
        SL.ridge(mb, path, 0.9, 0.5, head_w, "wrinkle", sink=0.4)


# ---------------------------------------------------------------- flippers

FRONT = [  # left front flipper: huge, longer than the shell is wide, swept back (pushed)
    dict(s=0.00, le=(30.0, -34.0, -2.0), te=(30.0, -10.0, -2.6), t=4.0),
    dict(s=0.35, le=(48.0, -32.0, -5.0), te=(46.0, -12.0, -5.6), t=3.2),
    dict(s=0.70, le=(64.0, -24.0, -8.0), te=(61.0, -10.0, -8.4), t=2.4),
    dict(s=1.00, le=(76.0, -10.0, -10.0), te=(72.0, -4.0, -10.2), t=1.4),
]
REAR = [
    dict(s=0.00, le=(22.0, 38.0, -4.0), te=(16.0, 50.0, -4.4), t=2.8),
    dict(s=1.00, le=(41.0, 54.0, -6.0), te=(37.0, 60.0, -6.4), t=1.6),
]
SCARS = [  # (s along the flipper, chord share from, to): pale old scars across the front flippers
    (0.45, 0.15, 0.75), (0.62, 0.40, 0.95), (0.80, 0.10, 0.55)]


def _m(stations, side):
    return [dict(d, le=(d["le"][0] * side, d["le"][1], d["le"][2]), te=(d["te"][0] * side, d["te"][1], d["te"][2]))
            for d in stations]


def _at(stations, s, c):
    for a, b in zip(stations, stations[1:]):
        if s <= b["s"] + 1e-9:
            t = (s - a["s"]) / max(1e-9, b["s"] - a["s"])
            le, te = geo.lerp(a["le"], b["le"], t), geo.lerp(a["te"], b["te"], t)
            th = a["t"] + (b["t"] - a["t"]) * t
            return geo.lerp(le, te, c), th
    return stations[-1]["te"], stations[-1]["t"]


def _flippers(mb):
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        a, b = "Flipper" + L, "Flipper" + L + "2"

        def front_w(p, sp, a=a, b=b):
            if sp < 0.1:
                return BODY_W
            r = W.ramp(sp, 0.45, 0.62)
            return {a: 1.0} if r <= 0 else ({b: 1.0} if r >= 1 else W.normalize({a: 1.0 - r, b: r}))

        st_ = _m(FRONT, s)
        geo.fin(mb, st_, front_w, parts=("skin", "skin"), hint=UP, tip_s=2.0, name="flipper", tile=TILE, cut_edges=True)
        for sp, c0, c1 in SCARS:
            p0, th = _at(st_, sp, c0)
            p1, _ = _at(st_, sp + 0.06, c1)
            lift = (0.0, 0.0, 0.5 * th * 0.9)
            SL.ridge(mb, [(geo.add(p0, lift), UP), (geo.add(p1, lift), UP)], 0.9, 0.3, {b if sp > 0.55 else a: 1.0},
                     "scar", sink=0.3)
        geo.fin(mb, _m(REAR, s), lambda p, sp, L=L: {"Rear" + L: 1.0} if sp > 0.1 else BODY_W, parts=("skin", "skin"),
                hint=UP, tip_s=2.0, name="flipper", tile=TILE, cut_edges=True)
    # a short tail
    geo.limb(mb, [(0.0, 50.0, -3.0), (0.0, 62.0, -4.4)], (4.0, 1.0), BODY_W, "skin_dark", name="tail")


def build(mb):
    _shell(mb)
    _reef(mb)
    _shrine(mb)
    _head(mb)
    _jaw(mb)
    _face(mb)
    _neck_wrinkles(mb)
    _flippers(mb)


# ---------------------------------------------------------------- rig


def _fin_bone(name, st_, parent, span):
    def mid(t):
        for a, b in zip(st_, st_[1:]):
            if t <= b["s"] + 1e-9:
                k = (t - a["s"]) / max(1e-9, b["s"] - a["s"])
                return geo.lerp(geo.lerp(a["le"], a["te"], 0.5), geo.lerp(b["le"], b["te"], 0.5), k)
        return geo.lerp(st_[-1]["le"], st_[-1]["te"], 0.5)
    return dict(name=name, head=mid(span[0]), tail=mid(span[1]), parent=parent)


def _bones():
    out = [
        dict(name="Root", head=(0, 0, 0), tail=(0, -10, 0)),
        dict(name="Body", head=(0, 4.0, 4.0), tail=(0, -30.0, 4.0), parent="Root"),
        dict(name="Head", head=(0, -44.0, 0.5), tail=(0, -78.0, 2.0), parent="Body"),
        dict(name="Jaw", head=JAW_HINGE, tail=(0, -75.0, -4.6), parent="Head"),
        dict(name="Kelp", head=(0, 10.0, 30.0), tail=(0, 10.0, 46.0), parent="Body"),
    ]
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        out += [_fin_bone("Flipper" + L, _m(FRONT, s), "Body", (0.0, 0.55)),
                _fin_bone("Flipper" + L + "2", _m(FRONT, s), "Flipper" + L, (0.55, 1.0)),
                _fin_bone("Rear" + L, _m(REAR, s), "Body", (0.0, 1.0))]
        base, out_dir, _ = eye_frames(s)
        front = geo.eye_front(0.55, 0.08, ("eye_white", "eye_iris", "eye_pupil", "eye_hi"))
        for upper in (True, False):
            h = geo.add(base, geo.mul(out_dir, front - LID_PARK))
            out.append(dict(name=("LidUpper" if upper else "LidLower") + L, head=h,
                            tail=geo.add(h, geo.mul(out_dir, -1.5)), parent="Head"))
        c, n, d = brow_frame(s)
        out.append(dict(name="Brow" + L, head=c, tail=geo.add(c, geo.mul(d, 3.0)), parent="Head"))
    return out


BONES = _bones()


def lids(upper=False, lower=False, sides="LR"):
    out = {}
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        if L not in sides:
            continue
        _b, out_dir, _f = eye_frames(s)
        mv = geo.mul(out_dir, LID_PARK)
        if upper:
            out["LidUpper" + L] = {"loc": mv}
        if lower:
            out["LidLower" + L] = {"loc": mv}
    return out


def brows(deg):
    out = {}
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        _c, n, _d = brow_frame(s)
        out["Brow" + L] = {"axes": [(n, deg * s)]}
    return out


def stroke(deg, curl=0.0):
    out = {}
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        out["Flipper" + L] = (0, -deg * s, 0)
        out["Flipper" + L + "2"] = (0, curl * s, 0)
        out["Rear" + L] = (0.3 * deg, 0, 0)
    return out


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=320.0, height=60.0, target=(0, -8.0, 6.0), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=300.0, height=110.0, target=(0, -8.0, 6.0))
POSE_TESTS = [
    ("GLIDE", {"Root": (0, 0, 30)}),
    ("STROKE UP", pose({"Root": (0, 0, 30)}, stroke(26, curl=-12), {"Kelp": (-14, 0, 0)})),
    ("STROKE DOWN", pose({"Root": (0, 0, 30)}, stroke(-26, curl=14), {"Kelp": (14, 0, 0)})),
    ("HEAD UP, MOUTH OPEN", pose({"Root": (0, 0, 30)}, {"Head": (-16, 0, -8), "Jaw": (26, 0, 0)}, brows(-10))),
    ("LOOKING ROUND", pose({"Root": (0, 0, 30)}, {"Head": (0, 0, 30)})),
    ("FROM BEHIND", pose({"Root": (0, 0, 160)}, stroke(10))),
]
DETAILS = [
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, -8.0, 8.0), camera=dict(distance=260.0, height=10.0)),
    dict(label="FACE", pose={"Root": (0, 0, 42)}, focus=(0, -68.0, 4.0), camera=dict(distance=64.0, height=10.0)),
    dict(label="FACE, SIDE", pose={"Root": (0, 0, -78)}, focus=(0, -66.0, 3.0), camera=dict(distance=60.0, height=4.0)),
    dict(label="THE SHRINE", pose={"Root": (0, 0, 35)}, focus=(0, -4.0, 36.0), camera=dict(distance=70.0, height=30.0)),
    dict(label="REEF FROM ABOVE", pose={}, focus=(0, 0.0, 10.0), camera=dict(distance=10.0, height=230.0)),
    dict(label="THE REEF", pose={"Root": (0, 0, -130)}, focus=(0, 14.0, 26.0), camera=dict(distance=90.0, height=40.0)),
    dict(label="SCARRED FLIPPER", pose={}, focus=(52.0, -20.0, -4.0), camera=dict(distance=60.0, height=60.0)),
    dict(label="BEAK OPEN", pose=pose({"Root": (0, 0, -60)}, {"Jaw": (28, 0, 0)}), focus=(0, -70.0, -2.0),
         camera=dict(distance=55.0, height=4.0)),
    dict(label="AN AVATAR IN THE SHRINE", pose={"Root": (0, 0, 20)}, focus=(0, -4.0, 34.0),
         camera=dict(distance=40.0, height=12.0)),
]
EXPRESSIONS = dict(
    base_pose={"Root": (0, 0, 40)}, focus=(-9.0, -64.0, 5.0), camera=dict(distance=34.0, height=4.0),
    items=[
        ("NEUTRAL (WISE)", {}),
        ("BLINK", lids(upper=True, lower=True)),
        ("SLEEPY", pose(lids(upper=True), brows(4))),
        ("SURPRISED", brows(-20)),
        ("HAPPY", pose(lids(lower=True), brows(-10), {"Jaw": (6, 0, 0)})),
        ("STERN", pose(brows(14), {"Jaw": (0, 0, 0)})),
    ],
)
HERO = dict(pose=pose({"Root": (-6, 0, 34)}, stroke(10, curl=-6), {"Head": (-8, 0, -8)}), focus=(0, -10.0, 8.0),
            camera=dict(distance=270.0, height=120.0), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, stroke(8)), focus=(0, -8.0, 14.0), camera=dict(distance=250.0, height=120.0))

PREVIEW_PALETTE = {}


def preview(mb):
    """An avatar stand-in under the shrine's roof, to show its scale (never exported)."""
    from studkit import standin
    z = carapace_z(0.0, SHRINE_Y) - 1.2 + 4.2
    standin.figure(mb, (0.0, SHRINE_Y, z), pose="wave", yaw=-30, bone="Body")

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'turtle', 'ribs': 9, 'flesh': 'turtle_old', 'view': {'turn': (26, 0, 30), 'back': (26, 0, -60), 'height': 0.2}}
