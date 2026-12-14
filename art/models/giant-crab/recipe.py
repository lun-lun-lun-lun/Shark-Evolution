"""Giant crab: a seabed hazard that pinches smaller sharks; L sharks eat it.

A stud-style giant king crab, built from what these crabs look like rather than
a photo: a wide, spiky carapace, eight long jointed legs, two heavy claws and
small dark eyes on stalks. It's an NPC (wiki/systems/food-chain.md). Its eyes
are dark with no whites, since it's a danger to the smaller sharks.

Rig (creatures.md, "Crabs"): legs L1, R2, L3 and R4 on LegsA, the other four on
LegsB, so rocking the two bones reads as scuttling; each claw's moving finger
has its own bone for a pinch.

Size (proposed, 2026-10-31): a carapace 4.2 studs wide and legs spanning about
9 studs. The carapace and claws use shared stud tiles; the legs and spines are
flat colour, since they're too thin to carry studs.

Axes: the crab faces -Y, +Z is up, and its left side is +X. 1 unit = 1 stud.
"""
from studkit import body, geo

NAME = "giant-crab"
OBJECT_NAME = "GiantCrab"
CLASS = "npc"
TEXTURE_SIZE = 256
TRI_BUDGET = 1000  # a rare giant on the seabed, with eight jointed legs
SEED = 29
EXPORTS = [dict(suffix="_rigid")]

TILE = 1.0
STUD_TILES = dict(size=TILE, parts=["shell", "under", "claw"], variants=3, seed=29, ngons=True)

PALETTE = {
    "shell": (204, 72, 52),       # deep red-orange
    "under": (240, 214, 182),
    "claw": (214, 82, 58),
    "claw_tip": (52, 34, 34),
    "leg": (222, 96, 66),
    "spine": (150, 44, 36),
    "eye_pupil": (16, 14, 18),
    "eye_hi": (220, 220, 214),
}
PALETTE_PARTS = ["claw_tip", "leg", "spine", "eye_pupil", "eye_hi"]

TINT_PARTS = ["shell", "claw", "leg"]
TINTS = [
    ("BLUE", (110, 160, 255)),
    ("PURPLE", (176, 138, 255)),
    ("GREEN", (120, 210, 140)),
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = {
    "shell": dict(field=dict(_FIELD, chance=1.0), alpha=(0.55, 0.85)),
    "under": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=1.0), alpha=(0.30, 0.55)),
    "claw": dict(field=dict(_FIELD, chance=1.0), alpha=(0.55, 0.85)),
}

BODY_W = {"Body": 1.0}

# ---------------------------------------------------------------- carapace

KEY_STATIONS = [  # front to back: a wide, low, rounded shell
    dict(y=-1.80, w=1.20, h=0.36, zc=0.20),
    dict(y=-1.20, w=1.90, h=0.60, zc=0.22),
    dict(y=0.00, w=2.10, h=0.70, zc=0.22),
    dict(y=1.20, w=1.80, h=0.60, zc=0.22),
    dict(y=1.80, w=1.10, h=0.36, zc=0.20),
]
HALF = lambda st: body.round_profile(st["w"], st["h"], st["zc"])  # noqa: E731
STATIONS, COUNTS, SEG_MAP = body.refine(KEY_STATIONS, HALF, TILE)
BODY = body.Body(KEY_STATIONS, HALF)


def _carapace(mb):
    rings = [body.ring_from_half(body.refine_half(HALF(s), COUNTS), s["y"]) for s in STATIONS]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return "shell"
        kind, k = body.ring_edge(j, n_half)
        if kind == "bottom":
            return "under"
        if kind == "top":
            return "shell"
        return "under" if body.ROUND_SEGMENT_PARTS[SEG_MAP[k]] == "belly" else "shell"

    geo.loft(mb, rings, lambda p, i: BODY_W, part, name="carapace")


def _spines(mb):
    """Short square spikes over the top of the shell: a warning to small sharks."""
    for y, z_off, x in ((-0.9, 0.0, 0.0), (0.2, 0.0, 0.0), (1.1, 0.0, 0.0),
                        (-0.5, -0.1, 0.9), (0.6, -0.1, 0.9), (-0.5, -0.1, -0.9), (0.6, -0.1, -0.9),
                        (0.0, -0.35, 1.8), (0.0, -0.35, -1.8)):
        base = (x, y, BODY.top_z(y) + z_off - 0.06) if abs(x) < 1.5 else (x, y, 0.40)
        out = geo.norm((x * 0.6, 0.0, 1.0)) if abs(x) < 1.5 else geo.norm((x, 0.0, 0.3))
        geo.limb(mb, [base, geo.add(base, geo.mul(out, 0.42))], (0.11, 0.015), BODY_W, "spine", name="spine")


def _legs(mb):
    """Four long legs a side, three segments each, alternating between gait bones."""
    for s in (1, -1):
        for k, y in enumerate((-0.90, -0.15, 0.60, 1.25)):
            bone = "LegsA" if (s > 0) == (k % 2 == 0) else "LegsB"
            spread = 0.35 * (k - 1.5)
            joints = [(1.70 * s, y, 0.05), (3.10 * s, y + spread, 0.75), (4.30 * s, y + 1.6 * spread, -1.30)]
            geo.limb(mb, joints, (0.16, 0.13, 0.05), {bone: 1.0}, "leg", overlap=0.08, name="leg")


def _claws(mb):
    for s in (1, -1):
        root, elbow, palm = (1.05 * s, -1.55, 0.00), (1.75 * s, -2.35, 0.20), (1.35 * s, -3.05, 0.05)
        geo.limb(mb, [root, elbow, palm], (0.20, 0.22, 0.26), BODY_W, "claw", overlap=0.1, name="arm")
        geo.box(mb, palm, ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.36, 0.30, 0.42), BODY_W, "claw", name="palm")
        bone = "ClawL" if s > 0 else "ClawR"
        tip_y = palm[1] - 0.95
        geo.limb(mb, [geo.add(palm, (0, -0.30, -0.16)), (palm[0], tip_y, -0.12)], (0.16, 0.04), BODY_W,
                 "claw_tip", name="finger")
        geo.limb(mb, [geo.add(palm, (0, -0.30, 0.18)), (palm[0], tip_y + 0.05, 0.24)], (0.15, 0.04),
                 {bone: 1.0}, "claw_tip", name="finger")


def _eyes(mb):
    for s in (1, -1):
        top = (0.42 * s, -2.02, 0.78)
        geo.limb(mb, [(0.32 * s, -1.70, 0.30), top], (0.07, 0.05), BODY_W, "leg", name="stalk")
        geo.box(mb, top, ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.10, 0.10, 0.10), BODY_W, "eye_pupil", name="eye")
        geo.box(mb, geo.add(top, (0.03 * s, -0.10, 0.04)), ((1, 0, 0), (0, 0, 1), (0, -1, 0)),
                (0.022, 0.022, 0.006), BODY_W, "eye_hi", name="eye")


def build(mb):
    _carapace(mb)
    _spines(mb)
    _legs(mb)
    _claws(mb)
    _eyes(mb)


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -1.0, 0)),
    dict(name="Body", head=(0, 0.0, 0.2), tail=(0, -1.8, 0.2), parent="Root"),
    dict(name="LegsA", head=(0, 0.0, 0.1), tail=(0, 0.0, 1.0), parent="Body"),
    dict(name="LegsB", head=(0, 0.0, 0.1), tail=(0, 0.0, 1.0), parent="Body"),
    dict(name="ClawL", head=(1.35, -3.30, 0.20), tail=(1.35, -4.0, 0.24), parent="Body"),
    dict(name="ClawR", head=(-1.35, -3.30, 0.20), tail=(-1.35, -4.0, 0.24), parent="Body"),
]


def scuttle(deg):
    return {"LegsA": (0, 0, deg), "LegsB": (0, 0, -deg)}


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=20.0, height=6.0, target=(0, -0.5, 0.0), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=17.0, height=8.0, target=(0, -0.5, 0.0))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 30)}),
    ("SCUTTLE A", pose({"Root": (0, 0, 30)}, scuttle(18))),
    ("SCUTTLE B", pose({"Root": (0, 0, 30)}, scuttle(-18))),
    ("PINCH", pose({"Root": (0, 0, 30)}, {"ClawL": (-28, 0, 0), "ClawR": (-28, 0, 0)})),
]
DETAILS = [
    dict(label="FRONT 3/4", pose={"Root": (0, 0, 32)}, focus=(0, -0.8, 0.2), camera=dict(distance=15.0, height=5.0)),
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, -0.6, 0.2), camera=dict(distance=16.0, height=1.5)),
    dict(label="FRONT", pose={}, focus=(0, -1.5, 0.2), camera=dict(distance=13.0, height=2.5)),
    dict(label="TOP", pose={}, focus=(0, -0.6, 0.0), camera=dict(distance=0.6, height=17.0)),
    dict(label="FACE AND CLAWS", pose={"Root": (0, 0, 20)}, focus=(0, -2.4, 0.3), camera=dict(distance=7.0, height=2.0)),
    dict(label="SHELL STUDS", pose={"Root": (0, 0, 15)}, focus=(0, -0.2, 0.8), camera=dict(distance=4.0, height=2.5)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, -0.6, 0.2),
         camera=dict(distance=19.0, height=0.3)),
]
HERO = dict(pose=pose({"Root": (-4, 0, 30)}, scuttle(8)), focus=(0, -0.8, 0.2),
            camera=dict(distance=15.0, height=5.0), phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'crab', 'no_head': True, 'view': {'turn': (26, 0, 30), 'back': (26, 0, -60), 'height': 0.2}}
