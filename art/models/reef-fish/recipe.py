"""Reef fish: the small, common prey that Small sharks eat first.

A stud-style damselfish, built from what the family looks like rather than a
photo: a deep, flattened oval body, a long dorsal fin, a deeply forked tail and
big eyes. It's an NPC (wiki/systems/food-chain.md): one mesh, one 256² map, a
bone-free copy for the anchored pool, and colour variants as tints of one map.

Size (proposed, 2026-10-31): 1.45 studs from snout to tail tips, about a fifth
of the 7.9-stud lemon shark, so the smallest S shark takes it in one bite. Studs keep
one size on every model (user, 2026-10-30), so a fish this small carries only
a few, on its flat flanks.

Axes: the fish faces -Y, +Z is up, and its left side is +X. 1 unit = 1 stud.
"""
from studkit import body, geo
from studkit import weights as W

NAME = "reef-fish"
OBJECT_NAME = "ReefFish"
CLASS = "npc"
TEXTURE_SIZE = 256
SEED = 5
EXPORTS = [dict(suffix="_rigid")]

PALETTE = {
    # The default colourway: a warm coral-orange, which survives the blue
    # underwater grade. Variants come from tints, not from extra maps.
    "back": (255, 40, 0),
    "body": (255, 120, 0),
    "head": (255, 120, 0),
    "belly": (255, 215, 0),
    "fin": (255, 215, 0),
    "fin_tip": (255, 215, 0),
    "eye_white": (250, 248, 240),
    "eye_iris": (66, 120, 168),   # a cool iris, so the eye stays the strongest spot on a warm fish
    "eye_pupil": (20, 18, 26),
    "eye_hi": (246, 244, 236),
    "mouth": (112, 46, 58),
}
# Smooth, flat-colour parts: no stamps, no bevel.
PALETTE_PARTS = ["eye_white", "eye_iris", "eye_pupil", "eye_hi", "mouth"]

# Colour variants (D9): these parts are tinted by SurfaceAppearance.Color. The
# cream belly, eyes and mouth keep their colours, so every variant keeps a
# light underside: a tinted belly went the same colour as the flank.
TINT_PARTS = ["back", "body", "head", "fin", "fin_tip"]
TINTS = [
    ("BLUE", (96, 170, 255)),
    ("GREEN", (126, 224, 126)),
    ("PINK", (255, 142, 200)),
    ("PURPLE", (176, 136, 255)),
    # Golden prey is metal, not just yellow (user, 2026-10-31: "shiny and reflective like gold").
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "head": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.35), alpha=_FAINT),
    "belly": dict(field=dict(_FIELD, fill=(0.2, 0.6), chance=0.4), alpha=_FAINT),
    "fin": dict(field=dict(_FIELD, size=0.11, chance=0.7), alpha=_SOLID),
}

# ---------------------------------------------------------------- body

# y, half width, half height, centre z. A blunt rounded face, the deepest point
# just behind the eye, then a quick taper to a slim tail that runs on between
# the lobes of the fork (no flat end cap).
STATIONS = [  # chunkier than a real damselfish, which reads as a sliver from above
    dict(y=-0.60, w=0.06, h=0.08, zc=-0.01),
    dict(y=-0.44, w=0.15, h=0.22, zc=0.01),
    dict(y=-0.20, w=0.20, h=0.34, zc=0.03),
    dict(y=0.06, w=0.19, h=0.31, zc=0.03),
    dict(y=0.30, w=0.10, h=0.13, zc=0.02),
    dict(y=0.46, w=0.05, h=0.06, zc=0.02),
]
BODY = body.Body(STATIONS, lambda st: body.fish_profile(st["w"], st["h"], st["zc"]))
HEAD_END = -0.30  # flank faces in front of this are "head": fewer, fainter studs

SPINE = ["Body", "Tail", "Caudal"]
JOINTS = [0.10, 0.40]

EYE_Y, EYE_Z, EYE_SIZE = -0.34, 0.10, 0.075
UP = (0.0, 0.0, 1.0)


def weights(p, *_):
    return W.chain(p[1], SPINE, JOINTS, blend=0.08)


def _body(mb):
    rings = [body.ring_from_half(body.fish_profile(s["w"], s["h"], s["zc"]), s["y"]) for s in STATIONS]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return "head" if i == 0 else "body"
        kind, k = body.ring_edge(j, n_half)
        if kind == "bottom":
            return "belly"
        if kind == "top":
            return "back"
        p = body.FISH_SEGMENT_PARTS[k]
        if p == "body" and geo.centroid(pts)[1] < HEAD_END:
            p = "head"
        return p

    geo.loft(mb, rings, weights, part, name="body")


def eye_frame(side):
    """The eye sits flat on the flank, turned a little forward and up."""
    p, n = BODY.surface_frame(EYE_Y, EYE_Z, side=side)
    out = geo.norm(geo.add(n, (0.0, -0.16, 0.06)))
    return geo.sub(p, geo.mul(out, 0.03)), out


def _face(mb):
    for s in (1, -1):
        base, out = eye_frame(s)
        geo.eye(mb, base, out, UP, EYE_SIZE, {"Body": 1.0}, iris=0.70, pupil=0.44,
                look=(0.0, 0.0), base_depth=0.04, layer=0.006)
        # A short gill slit behind the eye.
        p, n = BODY.surface_frame(-0.26, 0.0, side=s)
        mb.stamp("gill", p, n, length=0.20, width=0.026, depth=0.30, align="up", angle=-6 * s)
    # A small mouth at the tip of the snout, a touch below the middle.
    geo.box(mb, (0.0, -0.598, -0.028), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.032, 0.012, 0.02),
            {"Body": 1.0}, "mouth", name="mouth")


def _mirror(stations, side):
    return [dict(st, le=(st["le"][0] * side, st["le"][1], st["le"][2]),
                 te=(st["te"][0] * side, st["te"][1], st["te"][2])) for st in stations]


# Fin chord stations, root (s = 0) to tip (s = 1). Roots sit inside the body.
DORSAL = [
    dict(s=0.00, le=(0, -0.22, 0.33), te=(0, 0.30, 0.12), t=0.05),
    dict(s=0.60, le=(0, -0.12, 0.47), te=(0, 0.38, 0.24), t=0.04),
    dict(s=1.00, le=(0, 0.06, 0.52), te=(0, 0.42, 0.33), t=0.03),
]
ANAL = [
    dict(s=0.00, le=(0, 0.00, -0.25), te=(0, 0.30, -0.08), t=0.05),
    dict(s=0.60, le=(0, 0.10, -0.36), te=(0, 0.38, -0.18), t=0.04),
    dict(s=1.00, le=(0, 0.18, -0.42), te=(0, 0.42, -0.26), t=0.03),
]
# The deeply forked tail: both lobes root inside the tail's taper and meet
# there. Broad paddle lobes: narrow ones read as two sticks.
CAUDAL_UPPER = [
    dict(s=0.00, le=(0, 0.36, 0.09), te=(0, 0.47, 0.03), t=0.05),
    dict(s=0.50, le=(0, 0.52, 0.22), te=(0, 0.68, 0.08), t=0.045),
    dict(s=1.00, le=(0, 0.66, 0.36), te=(0, 0.86, 0.20), t=0.035),
]
CAUDAL_LOWER = [
    dict(s=0.00, le=(0, 0.36, -0.05), te=(0, 0.47, 0.01), t=0.05),
    dict(s=0.50, le=(0, 0.52, -0.18), te=(0, 0.68, -0.04), t=0.045),
    dict(s=1.00, le=(0, 0.66, -0.32), te=(0, 0.86, -0.16), t=0.035),
]
# A broad paddle on each side; no pelvic fins, which read as legs under the belly.
PECTORAL = [  # left side; mirrored for the right
    dict(s=0.00, le=(0.15, -0.22, 0.02), te=(0.15, -0.10, -0.06), t=0.04),
    dict(s=1.00, le=(0.30, -0.06, 0.02), te=(0.28, 0.06, -0.10), t=0.03),
]


def _fins(mb):
    fin_w = lambda p, s: weights(p)  # noqa: E731
    geo.fin(mb, DORSAL, fin_w, hint=(1, 0, 0), tip_s=0.6, name="dorsal")
    geo.fin(mb, ANAL, fin_w, hint=(1, 0, 0), tip_s=0.6, name="anal")
    geo.fin(mb, CAUDAL_UPPER, fin_w, hint=(1, 0, 0), tip_s=0.5, root_cap=True, name="caudal")
    geo.fin(mb, CAUDAL_LOWER, fin_w, hint=(1, 0, 0), tip_s=0.5, root_cap=True, name="caudal")
    for s in (1, -1):
        geo.fin(mb, _mirror(PECTORAL, s), fin_w, hint=(0.3 * s, 0, 1), tip_s=1.0, name="pectoral")


def build(mb):
    _body(mb)
    _face(mb)
    _fins(mb)


# ---------------------------------------------------------------- rig

# Root plus three bones. The game sways Tail and Caudal on the nearest fish
# (wiki/systems/animation.md: 1–3 bone moves per frame) and sways rigid copies
# by CFrame.
BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -0.3, 0)),
    dict(name="Body", head=(0, 0.10, 0.02), tail=(0, -0.60, 0.0), parent="Root"),
    dict(name="Tail", head=(0, 0.10, 0.02), tail=(0, 0.40, 0.02), parent="Root"),
    dict(name="Caudal", head=(0, 0.40, 0.02), tail=(0, 0.84, 0.02), parent="Tail"),
]


def sway(deg):
    """A swimming S-curve: the head counters a little, the tail sweeps."""
    return {"Body": (0, 0, -0.25 * deg), "Tail": (0, 0, 0.6 * deg), "Caudal": (0, 0, deg)}


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=4.2, height=0.4, target=(0, 0, 0.02), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
# Straight down, to see the swimming curve.
POSE_CAMERA = dict(distance=0.4, height=4.2, target=(0, 0.1, 0))
POSE_TESTS = [
    ("STRAIGHT", {}),
    ("SWAY LEFT", sway(26)),
    ("SWAY RIGHT", sway(-26)),
    ("HARD TURN", pose(sway(34), {"Body": (0, 0, -14)})),
]
DETAILS = [
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 0.1, 0.02), camera=dict(distance=4.0, height=0.2)),
    dict(label="3/4 FRONT", pose={"Root": (-4, 0, 38)}, focus=(0, -0.15, 0.04), camera=dict(distance=3.0, height=0.3)),
    dict(label="FRONT", pose={}, focus=(0, -0.35, 0.04), camera=dict(distance=2.6, height=0.2)),
    dict(label="TOP", pose={}, focus=(0, 0.1, 0.0), camera=dict(distance=0.3, height=3.6)),
    dict(label="TAIL FORK", pose={"Root": (0, 0, -64)}, focus=(0, 0.46, 0.02), camera=dict(distance=1.6, height=0.2)),
    dict(label="EYE", pose={"Root": (0, 0, -70)}, focus=(0, -0.34, 0.10), camera=dict(distance=1.3, height=0.1)),
    # Same camera as the lemon shark's side view (VIEWS[0]): same pixels per stud.
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0.1, 0.02),
         camera=dict(distance=13.5, height=0.3)),
]
HERO = dict(pose=pose({"Root": (-6, 0, 36)}, sway(12)), focus=(0, 0.0, 0.04),
            camera=dict(distance=3.3, height=0.35), phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'fish', 'vertebrae': 8, 'ribs': 4, 'sections': 3}
