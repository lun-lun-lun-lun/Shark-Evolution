"""Giant squid: XL and XXL prey that fights back.

A stud-style giant squid, the squid's design grown to a giant: a deep red
mantle with fins near the tip, thick arms that curl and two long tentacles with
heavy clubs. Its signature is a pair of huge golden eyes; real giant squid have
the biggest eyes of any animal. It's an NPC (wiki/systems/food-chain.md) on
shared stud tiles; the arms and tentacles are flat colour.

Size (proposed, 2026-10-31): about 14 studs from tentacle clubs to mantle tip.
Axes: the arms point to -Y, the mantle tip to +Y, +Z is up. 1 unit = 1 stud.
"""
import math

from studkit import body, geo

NAME = "giant-squid"
OBJECT_NAME = "GiantSquid"
CLASS = "npc"
TEXTURE_SIZE = 256
TRI_BUDGET = 1000  # a rare giant that fights back
SEED = 43
EXPORTS = [dict(suffix="_rigid")]

TILE = 1.2
STUD_TILES = dict(size=TILE, parts=["mantle", "under", "fin"], variants=3, seed=43)

PALETTE = {
    "mantle": (178, 52, 48),      # deep red
    "mantle_cap": (178, 52, 48),  # the mantle's two round ends, as flat swatches (see _mantle)
    "under": (232, 160, 150),
    "fin": (190, 64, 56),
    "fin_tip": (190, 64, 56),
    "arm": (196, 74, 64),
    "club": (150, 40, 40),
    "eye_white": (250, 248, 240),
    "eye_iris": (232, 182, 64),   # huge golden eyes: the signature
    "eye_pupil": (16, 14, 20),
    "eye_hi": (246, 244, 236),
}
PALETTE_PARTS = ["arm", "club", "mantle_cap", "eye_white", "eye_iris", "eye_pupil", "eye_hi"]

TINT_PARTS = ["mantle", "mantle_cap", "fin", "fin_tip", "arm", "club"]
TINTS = [
    ("PURPLE", (176, 120, 255)),
    ("BLUE", (110, 150, 255)),
    ("GREEN", (120, 210, 140)),
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = {
    "mantle": dict(field=dict(_FIELD, chance=1.0), alpha=(0.55, 0.85)),
    "under": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=1.0), alpha=(0.30, 0.55)),
    "fin": dict(field=dict(_FIELD, size=0.11, chance=1.0), alpha=(0.55, 0.85)),
}

BODY_W = {"Body": 1.0}

# ---------------------------------------------------------------- body

KEY_STATIONS = [
    dict(y=-2.50, w=0.80, h=0.72, zc=0.00),
    dict(y=-1.60, w=1.08, h=0.96, zc=0.00),
    dict(y=-0.60, w=0.96, h=0.88, zc=0.04),
    dict(y=2.20, w=1.04, h=1.04, zc=0.08),
    dict(y=5.00, w=0.64, h=0.64, zc=0.08),
    dict(y=6.80, w=0.16, h=0.16, zc=0.08),
]
HALF = lambda st: body.round_profile(st["w"], st["h"], st["zc"])  # noqa: E731
STATIONS, COUNTS, SEG_MAP = body.refine(KEY_STATIONS, HALF, TILE)
BODY = body.Body(KEY_STATIONS, HALF)

EYE_Y, EYE_Z, EYE_SIZE = -1.60, 0.18, 0.52
UP = (0.0, 0.0, 1.0)


def _mantle(mb):
    rings = [body.ring_from_half(body.refine_half(HALF(s), COUNTS), s["y"]) for s in STATIONS]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            # As "mantle" each end was a round island in the colour map, with a darker rim and a stud in
            # its middle: flat, that could be misread, as the round flesh disc was (AGENTS.md, "Uploading to
            # Roblox"). The user, 2026-11-06, "Yes, redraw them".
            return "mantle_cap"
        kind, k = body.ring_edge(j, n_half)
        if kind == "bottom" or (kind == "side" and body.ROUND_SEGMENT_PARTS[SEG_MAP[k]] == "belly"):
            return "under"
        return "mantle"

    geo.loft(mb, rings, lambda p, i: BODY_W, part, name="mantle")


def _eyes(mb):
    for s in (1, -1):
        p, n = BODY.surface_frame(EYE_Y, EYE_Z, side=s)
        out = geo.norm(geo.add(n, (0.0, -0.10, 0.04)))
        geo.eye(mb, geo.sub(p, geo.mul(out, 0.10)), out, UP, EYE_SIZE, BODY_W, iris=0.72, pupil=0.44,
                base_depth=0.14, layer=0.02)


def _mirror(stations, side):
    return [dict(st, le=(st["le"][0] * side, st["le"][1], st["le"][2]),
                 te=(st["te"][0] * side, st["te"][1], st["te"][2])) for st in stations]


FIN = [  # left side, lying flat near the tip; mirrored for the right
    dict(s=0.00, le=(0.42, 3.80, 0.08), te=(0.24, 6.60, 0.08), t=0.16),
    dict(s=1.00, le=(2.00, 5.00, 0.08), te=(1.70, 6.10, 0.08), t=0.12),
]


def _fins(mb):
    for s in (1, -1):
        geo.fin(mb, _mirror(FIN, s), lambda p, sp: BODY_W if sp < 0.2 else {"Fins": 1.0}, hint=(0, 0, 1),
                tip_s=2.0, name="fin", tile=TILE)


def _arms(mb):
    """Eight thick arms, two segments each: the base rides Arms1, the tip Arms2."""
    for k in range(8):
        a = math.radians(22.5 + 45.0 * k)
        bx, bz = 0.52 * math.cos(a), 0.44 * math.sin(a)
        joints = [(bx, -2.40, bz), (bx * 1.8, -4.00, bz * 1.8), (bx * 2.6, -5.60, bz * 2.6)]
        geo.limb(mb, joints, (0.24, 0.16, 0.05), lambda p, i: {"Arms1": 1.0} if i == 0 else {"Arms2": 1.0},
                 "arm", overlap=0.12, name="arm")
    for s in (1, -1):
        joints = [(0.24 * s, -2.40, -0.16), (0.40 * s, -4.60, -0.40), (0.36 * s, -6.60, -0.30)]
        geo.limb(mb, joints, (0.15, 0.12, 0.08), lambda p, i: {"Tentacles": 1.0}, "arm", overlap=0.1,
                 name="tentacle")
        geo.box(mb, (0.36 * s, -6.90, -0.30), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.22, 0.16, 0.45),
                {"Tentacles": 1.0}, "club", name="club")


def build(mb):
    _mantle(mb)
    _eyes(mb)
    _fins(mb)
    _arms(mb)


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -1.0, 0)),
    dict(name="Body", head=(0, 1.0, 0.0), tail=(0, -2.4, 0.0), parent="Root"),
    dict(name="Fins", head=(0, 5.0, 0.08), tail=(0, 6.4, 0.08), parent="Body"),
    dict(name="Arms1", head=(0, -2.40, 0.0), tail=(0, -4.0, 0.0), parent="Body"),
    dict(name="Arms2", head=(0, -4.00, 0.0), tail=(0, -5.6, 0.0), parent="Arms1"),
    dict(name="Tentacles", head=(0, -2.40, -0.16), tail=(0, -6.9, -0.3), parent="Body"),
]


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=26.0, height=4.0, target=(0, -0.5, 0.0), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=24.0, height=5.0, target=(0, -0.5, 0.0))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, -60)}),
    ("ARMS CURL", pose({"Root": (0, 0, -60)}, {"Arms2": (40, 0, 0)})),
    ("ARMS SPREAD", pose({"Root": (0, 0, -60)}, {"Arms1": (-12, 0, 0), "Arms2": (-25, 0, 0)})),
    ("TENTACLES STRIKE", pose({"Root": (0, 0, -60)}, {"Tentacles": (-22, 0, 0)})),
]
DETAILS = [
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, -0.3, 0.0), camera=dict(distance=24.0, height=1.0)),
    dict(label="3/4 FRONT", pose={"Root": (-6, 0, 40)}, focus=(0, -1.5, 0.0), camera=dict(distance=19.0, height=2.5)),
    dict(label="FRONT", pose={}, focus=(0, -3.0, 0.0), camera=dict(distance=14.0, height=1.5)),
    dict(label="HUGE EYE", pose={"Root": (0, 0, -70)}, focus=(0, -1.6, 0.2), camera=dict(distance=6.0, height=0.5)),
    dict(label="MANTLE TILES", pose={"Root": (0, 0, -85)}, focus=(0, 1.5, 0.5), camera=dict(distance=6.0, height=0.6)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, -0.3, 0.0),
         camera=dict(distance=27.0, height=0.3)),
]
HERO = dict(pose=pose({"Root": (-6, 0, 40)}, {"Arms2": (14, 0, 0)}), focus=(0, -1.2, 0.0),
            camera=dict(distance=19.0, height=2.5), phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'squid'}
