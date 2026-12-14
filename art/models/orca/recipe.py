"""Orca: the AI hunter that chases L and XL sharks in pods.

A stud-style orca, built from what orcas look like rather than a photo: a big
rounded black body with a white throat and belly, a white patch behind the eye,
a white flank patch, a grey saddle behind a tall dorsal fin, paddle flippers
and horizontal tail flukes. The patches are whole plates, so they come out
blocky, which suits the stud style. Real orcas hunt great whites, so it's the
hunter for the L tier. It has the style guide's dark hunter eyes (style.md:
dead eyes mean danger). The head is cut at the mouth line like the lemon
shark's: the lower jaw is its own piece on the Jaw bone, and opening it shows
a dark rose mouth with rows of conical teeth.

Unlike a fish, it swims by sweeping its tail and flukes up and down, so the
Tail and Flukes bones bend about X. It's an NPC on shared stud tiles, with no
colour variants: it's a hunter, not prey, so it has no golden version.

Size (proposed, 2026-10-31): 16 studs from snout to fluke tips, about twice the
lemon shark. Axes: it faces -Y, +Z is up, and its left side is +X.
"""
from studkit import body, geo
from studkit import weights as W

NAME = "orca"
OBJECT_NAME = "Orca"
CLASS = "npc"
TEXTURE_SIZE = 256
TRI_BUDGET = 1200  # an AI hunter: a few pods in a server, with teeth and a jaw bone
SEED = 53
EXPORTS = [dict(suffix="_rigid")]

TILE = 1.4
STUD_TILES = dict(size=TILE, parts=["black", "white", "saddle"], variants=3, seed=53, ngons=True)

PALETTE = {
    "black": (40, 44, 54),        # charcoal, so the studs and facets still show
    "white": (238, 240, 242),
    "saddle": (118, 124, 138),    # a grey saddle, darker than the white patches
    "eye_iris": (26, 28, 34),     # dark: a hunter's eye
    "eye_pupil": (8, 8, 12),
    "tooth": (246, 244, 236),
    "tooth_side": (200, 204, 210),
    "mouth": (112, 46, 62),       # dark rose inside, so the white teeth stand out
}
PALETTE_PARTS = ["eye_iris", "eye_pupil", "tooth", "tooth_side", "mouth"]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = {
    "black": dict(field=dict(_FIELD, chance=1.0), alpha=(0.7, 1.0)),  # studs show less on black
    "white": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=1.0), alpha=(0.35, 0.6)),
    "saddle": dict(field=dict(_FIELD, chance=1.0), alpha=(0.55, 0.85)),
}

# ---------------------------------------------------------------- body

KEY_STATIONS = [
    dict(y=-8.00, w=0.70, h=0.75, zc=-0.15),
    dict(y=-7.00, w=1.55, h=1.45, zc=0.00),
    dict(y=-5.20, w=2.05, h=1.95, zc=0.05),
    dict(y=-2.00, w=2.30, h=2.20, zc=0.05),
    dict(y=1.50, w=2.00, h=1.95, zc=0.10),
    dict(y=4.20, w=0.95, h=1.15, zc=0.15),
    dict(y=5.70, w=0.42, h=0.68, zc=0.15),   # the tail stock: deep and narrow, like a keel
    dict(y=6.90, w=0.20, h=0.26, zc=0.15),
]
HALF = lambda st: body.round_profile(st["w"], st["h"], st["zc"])  # noqa: E731
STATIONS, COUNTS, SEG_MAP = body.refine(KEY_STATIONS, HALF, TILE)
BODY = body.Body(KEY_STATIONS, HALF)

SPINE = ["Body", "Tail", "Flukes"]
JOINTS = [-0.50, 4.50]

EYE_Y, EYE_Z, EYE_SIZE = -6.00, 0.30, 0.20
MOUTH_Y = -5.20  # the mouth corner, a station: the head in front of it is cut at the mouth line
UP = (0.0, 0.0, 1.0)


def weights(p, *_):
    return W.chain(p[1], SPINE, JOINTS, blend=0.8)


def _region(kind, k, y):
    """Which colour a plate is: the orca's patches, as whole plates."""
    if kind == "top" or k == 0:
        return "saddle" if 0.2 < y < 2.2 else "black"
    if kind == "bottom" or k >= 5:
        return "white" if y < 2.6 else "black"   # throat and belly, chin to vent
    if k in (3, 4) and 0.8 < y < 3.6:
        return "white"                           # the flank patch rising behind
    if k == 2 and -5.3 < y < -3.0:
        return "white"                           # the long patch above and behind the eye
    return "black"


# Below the mouth line (the bottom of the widest side, round_profile point 4)
# the head folds into a flat palate that sags a little in the middle, so the
# front cap stays convex. (fraction of the half width, drop below the line)
PALATE = [(0.78, 0.02), (0.56, 0.035), (0.34, 0.045), (0.12, 0.05)]


def _half(st):
    """The body's half profile, cut at the mouth line in front of the corner."""
    half = HALF(st)
    if st["y"] >= MOUTH_Y - 1e-6:
        return half
    xw, zm = half[4]
    return half[:5] + [(xw * f, zm - d) for f, d in PALATE]


def mouth_line(y):
    """(half width, z) of the mouth line at y: where the jaw meets the head."""
    return BODY.half(y)[4]


def _corner(p, rest):
    """At the mouth corner the skin below the mouth line follows the jaw
    halfway, in the body and the jaw alike, so no crack opens behind the jaw
    when it bites (v1 showed a dark line on the belly there)."""
    if abs(p[1] - MOUTH_Y) < 1e-6 and p[2] < mouth_line(MOUTH_Y)[1] - 1e-6:
        return {"Body": 0.5, "Jaw": 0.5}
    return rest


def _body(mb):
    rings = [body.ring_from_half(body.refine_half(_half(s), COUNTS), s["y"]) for s in STATIONS]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return "black"
        kind, k = body.ring_edge(j, n_half)
        k = SEG_MAP[k] if kind == "side" else k
        y = geo.centroid(pts)[1]
        if y < MOUTH_Y and (kind == "bottom" or k >= 4):
            return "mouth"  # the palate, hidden by the jaw until it opens
        return _region(kind, k, y)

    geo.loft(mb, rings, lambda p, i: _corner(p, weights(p)), part, name="body")


def _jaw(mb):
    """The lower jaw: the part of the head below the mouth line, from the snout
    to the corner, so it closes flush. Its top is the dark mouth."""
    rings = []
    for st in STATIONS:
        if st["y"] > MOUTH_Y + 1e-6:
            break
        low = HALF(st)[4:]
        rings.append([(x, st["y"], z) for x, z in low] + [(-x, st["y"], z) for x, z in reversed(low)])
    n = len(rings[0]) // 2  # points per side: edges 0..n-2 right, n-1 bottom, n..2n-2 left, 2n-1 top

    def part(i, j, pts):
        if j == -1:
            return "white"
        if j == 2 * n - 1:
            return "mouth"
        if j == n - 1:
            return _region("bottom", -1, geo.centroid(pts)[1])
        k = 4 + (j if j < n - 1 else 2 * n - 2 - j)
        return _region("side", k, geo.centroid(pts)[1])

    geo.loft(mb, rings, lambda p, i: _corner(p, {"Jaw": 1.0}), part, name="jaw")
    for s in (1, -1):
        for y in (-7.60, -7.15, -6.70, -6.25):  # upper teeth hang from the palate's edge
            xw, zm = mouth_line(y)
            geo.tooth(mb, (0.80 * xw * s, y, zm + 0.02), (0, 1, 0), (0, 0, -1), (s, 0, 0), 0.16, 0.26, 0.12,
                      {"Body": 1.0})
        for y in (-7.40, -6.95, -6.50):  # lower teeth stand on the jaw, between them
            xw, zm = mouth_line(y)
            geo.tooth(mb, (0.70 * xw * s, y, zm - 0.02), (0, 1, 0), (0, 0, 1), (s, 0, 0), 0.15, 0.24, 0.12,
                      {"Jaw": 1.0})


def _eyes(mb):
    for s in (1, -1):
        p, n = BODY.surface_frame(EYE_Y, EYE_Z, side=s)
        out = geo.norm(geo.add(n, (0.0, -0.10, 0.06)))
        geo.eye(mb, geo.sub(p, geo.mul(out, 0.05)), out, UP, EYE_SIZE, {"Body": 1.0},
                parts=(None, "eye_iris", "eye_pupil", None), iris=1.0, pupil=0.6, base_depth=0.07, layer=0.01)


def _mirror(stations, side):
    return [dict(st, le=(st["le"][0] * side, st["le"][1], st["le"][2]),
                 te=(st["te"][0] * side, st["te"][1], st["te"][2])) for st in stations]


DORSAL = [  # tall, rooted inside the back
    dict(s=0.00, le=(0, -0.80, 2.00), te=(0, 1.60, 1.85), t=0.30),
    dict(s=0.50, le=(0, 0.30, 3.50), te=(0, 1.50, 3.20), t=0.24),
    dict(s=1.00, le=(0, 1.00, 4.90), te=(0, 1.40, 4.80), t=0.16),
]
PECTORAL = [  # big rounded paddles; left side, mirrored for the right
    dict(s=0.00, le=(1.60, -4.20, -1.05), te=(1.60, -2.80, -1.35), t=0.30),
    dict(s=0.55, le=(3.20, -3.40, -1.90), te=(3.00, -1.90, -2.20), t=0.24),
    dict(s=1.00, le=(4.10, -2.60, -2.45), te=(3.85, -1.95, -2.60), t=0.16),
]
FLUKE = [  # one broad horizontal lobe swept back to a point; left side, mirrored for the right
    dict(s=0.00, le=(0.02, 5.40, 0.15), te=(0.02, 7.05, 0.15), t=0.40),
    dict(s=0.50, le=(1.30, 6.30, 0.15), te=(1.25, 7.35, 0.15), t=0.28),
    dict(s=1.00, le=(2.50, 7.25, 0.15), te=(2.45, 7.65, 0.15), t=0.16),
]


def _fins(mb):
    geo.fin(mb, DORSAL, lambda p, s: weights(p), parts=("black", "black"), hint=(1, 0, 0), name="dorsal",
            tile=TILE)
    for s in (1, -1):
        bone = "PectoralL" if s > 0 else "PectoralR"
        geo.fin(mb, _mirror(PECTORAL, s), lambda p, sp, b=bone: {"Body": 1.0} if sp < 0.15 else {b: 1.0},
                parts=("black", "black"), hint=(0.3 * s, 0, 1), name="pectoral", tile=TILE)
        geo.fin(mb, _mirror(FLUKE, s), lambda p, sp: {"Flukes": 1.0}, parts=("black", "black"), hint=(0, 0, 1),
                root_cap=True, name="fluke", tile=TILE)


def build(mb):
    _body(mb)
    _jaw(mb)
    _eyes(mb)
    _fins(mb)


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -1.5, 0)),
    dict(name="Body", head=(0, -0.5, 0.05), tail=(0, -8.0, 0.0), parent="Root"),
    dict(name="Jaw", head=(0, -5.20, -0.34), tail=(0, -8.0, -0.55), parent="Body"),  # hinged at the corner
    dict(name="PectoralL", head=(1.75, -3.50, -1.20), tail=(3.95, -2.30, -2.50), parent="Body"),
    dict(name="PectoralR", head=(-1.75, -3.50, -1.20), tail=(-3.95, -2.30, -2.50), parent="Body"),
    dict(name="Tail", head=(0, -0.5, 0.05), tail=(0, 4.5, 0.12), parent="Root"),
    dict(name="Flukes", head=(0, 4.5, 0.12), tail=(0, 7.6, 0.15), parent="Tail"),
]


def stroke(deg):
    """A swimming stroke: tail and flukes sweep up or down, the head counters."""
    return {"Body": (-0.15 * deg, 0, 0), "Tail": (0.5 * deg, 0, 0), "Flukes": (deg, 0, 0)}


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=40.0, height=4.0, target=(0, 0, 0.5), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=34.0, height=2.0, target=(0, 0, 0.5))
POSE_TESTS = [
    ("STRAIGHT", {"Root": (0, 0, -90)}),
    ("STROKE UP", pose({"Root": (0, 0, -90)}, stroke(18))),
    ("STROKE DOWN", pose({"Root": (0, 0, -90)}, stroke(-18))),
    ("BITE", pose({"Root": (0, 0, -60)}, {"Jaw": (24, 0, 0)})),
]
DETAILS = [
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 0.0, 0.8), camera=dict(distance=34.0, height=1.5)),
    dict(label="3/4 FRONT", pose={"Root": (-6, 0, 40)}, focus=(0, -1.5, 0.8), camera=dict(distance=28.0, height=3.0)),
    dict(label="FRONT", pose={}, focus=(0, -5.0, 0.5), camera=dict(distance=18.0, height=2.0)),
    dict(label="HEAD", pose={"Root": (0, 0, -65)}, focus=(0, -5.8, 0.0), camera=dict(distance=11.0, height=1.0)),
    dict(label="BITE", pose={"Root": (0, 0, -65), "Jaw": (26, 0, 0)}, focus=(0, -6.0, -0.4),
         camera=dict(distance=11.0, height=1.0)),
    dict(label="TOP", pose={}, focus=(0, 0.0, 0.0), camera=dict(distance=1.0, height=34.0)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0.0, 0.8),
         camera=dict(distance=32.0, height=0.3)),
]
HERO = dict(pose=pose({"Root": (-6, 0, 40)}, stroke(8), {"Jaw": (6, 0, 0)}), focus=(0, -1.0, 0.8),
            camera=dict(distance=28.0, height=7.0), phone_px=(96, 48))  # from a little above, so the flukes show

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'whale', 'skull_end': 0.22, 'jaw_width': 0.6, 'skull_top': 0.1, 'skull_scale': 0.72}
