"""Surfer: "The Beach Bum's Board", the longboard a surfer rides. L sharks eat the surfer.

People are Roblox avatars (wiki/systems/people.md), so this is the board and the leash; the avatar standing on
it is a stand-in (preview), never exported. Built from what a retro single-fin longboard is, not from any photo
or brand:

- **One idea:** a sun-bleached old longboard that's already been bitten once and is still out there.
- **Signature:** a bite-shaped chunk out of the left rail, a crescent of five tooth scallops, showing the white
  foam core between the deck's and the bottom's fibreglass skins. It sits between the rider's feet, so the
  legs frame it from above and the notch shows in the board's outline from below.
- **The read** (v2, 2026-10-31): a surfer standing up and riding, seen at three-quarters from above: side-on
  to the board in a wide crouch, leaning into it, arms out for balance, head turned to look down the line
  past the nose. v1 had the avatar lying on the board in the paddle pose, seen from steeply below, so its
  blocks read as boxes stacked on a board.
- **Shape:** a 7.7-stud longboard, exaggerated like a toy: wider (2.2 studs) and thicker (0.33) than a real
  one, a big round nose that kicks up (nose rocker), a squash tail, soft 50/50 rails, a domed deck and a
  wooden stringer down the middle, deck and bottom. 7.7 (not v1's 7) so a rider standing in a wide stance
  has board ahead of and behind the feet, and it reads as a longboard rather than a short board.
- **Colours:** a sun-faded sea-glass aqua deck over a vintage cream bottom, with a band of four sunset
  stripes (gold, tangerine, coral, berry), an original 70s-style motif, wrapping round the board in its
  front half, so it shows on the deck and from below. One clean pad of white wax where the feet stand (v1's
  scattered patches read as camouflage from above), and the white foam of the bite, stand out on the aqua
  deck. A berry-tinted single fin, a dark teal coiled leash.
- **Surfaces** (MATERIALS): the deck, rails, bottom and stripes are resin with a sheen (RESIN, roughness
  0.36, with cartoon glint strips across the nose, deck and bottom), the fin glossy resin; the wax pad is
  matte, and carries the board's stud fields as the wax's bumps; the bite's foam is matte and pitted with inlets; the stringer is wood, the leash
  rubber and the cuff fabric (neoprene). Classic Roblox bricks had studs on top and inlets underneath, so the
  deck's wax gets studs and the bottom inlets.
- **Personality** (PERSONALITY): a laid-back beach bum, all round, soft, sun-faded shapes, with one battle
  scar it wears like a story.

Rig: Root (no weights), Board (everything but the cuff), Cuff (the ankle cuff on the back foot, with the coil
blending onto it from the board), so the game can keep the cuff on the avatar's ankle while the coil
stretches. Rider is an unweighted bone at the standing avatar's torso: the stand-in rides it, and it's the
attachment point for the avatar in the game.

Size: the board is 7.7 studs long (the brief's 7, +10%: see feedback.md), beside a 5.2-stud stand-in avatar.
CLASS prop: 1,500 triangles and a 256² map. Axes: the board's nose faces -Y, +Z is up, its left is +X. 1 unit
= 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import b_surface as kit  # noqa: E402

from studkit import geo  # noqa: E402

NAME = "surfer"
OBJECT_NAME = "SurferBoard"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 31
EXPORTS = [dict(suffix="_rigid")]  # a bone-free copy for boards drifting without a rider

# A 7-stud board can't hold fixed-size studs in a 256² map (one runs out at about 3.5 studs of fish), so the
# big deck, wax and bottom plates share stud tiles, like the big sharks; every plate is under a tile's size.
TILE = 0.8
STUD_TILES = dict(size=TILE, parts=["deck", "wax", "bottom"], variants=3, seed=31)

PERSONALITY = ("The Beach Bum: a sun-faded retro longboard, all round soft shapes and sunset stripes, laid back "
               "and still riding with a big bite out of its rail, its one battle scar")

PALETTE = {
    "deck": (96, 190, 184),         # sea-glass aqua resin, sun-faded (deeper than v1's, which washed out)
    "wax": (246, 246, 234),         # white, matte
    "rail": (90, 182, 176),
    "rail_bottom": (230, 218, 190),
    "bottom": (236, 224, 196),      # vintage cream underneath
    "stripe1": (250, 194, 64),      # gold
    "stripe2": (246, 138, 54),      # tangerine
    "stripe3": (230, 82, 72),       # coral
    "stripe4": (170, 50, 92),       # berry
    "stripe1_rail": (244, 188, 60),
    "stripe2_rail": (240, 132, 52),
    "stripe3_rail": (224, 78, 70),
    "stripe4_rail": (164, 48, 88),
    "foam": (252, 252, 246),        # the bitten-open core
    "stringer": (150, 96, 54),
    "fin": (178, 54, 96),           # berry resin tint
    "fin_edge": (150, 42, 80),
    "glint": (250, 252, 255),       # cartoon highlight streaks laid on the gloss
    "plug": (40, 44, 50),
    "leash": (30, 120, 132),        # dark teal coil
    "cuff": (34, 38, 46),
    "cuff_strap": (30, 120, 132),
}
PALETTE_PARTS = ["glint", "rail", "rail_bottom", "stripe1_rail", "stripe2_rail", "stripe3_rail", "stripe4_rail", "stringer", "fin_edge",
                 "plug", "leash", "cuff", "cuff_strap"]

# Resin over the big flat deck and bottom: a sheen, not a mirror. At "gloss" (0.22) the studio world's bright
# horizon glared off the deck and washed the aqua out to near-white, so the white wax pad vanished on it
# (toolkit.md, Known gaps: about 0.4 keeps a sheen on big flat facets). The cartoon glint strips carry the gloss.
RESIN = (0.0, 0.36)
MATERIALS = {
    "deck": RESIN, "rail": RESIN, "rail_bottom": RESIN, "bottom": RESIN, "glint": "gloss",
    "stripe1": RESIN, "stripe2": RESIN, "stripe3": RESIN, "stripe4": RESIN,
    "stripe1_rail": RESIN, "stripe2_rail": RESIN, "stripe3_rail": RESIN, "stripe4_rail": RESIN,
    "fin": "gloss", "fin_edge": "gloss",
    "wax": "matte", "foam": (0.0, 0.92), "stringer": "wood",
    "plug": "plastic", "leash": "rubber", "cuff": "fabric", "cuff_strap": "fabric",
}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_GLINT = dict(angle=50, width=0.2, thin=0.07, gap=0.08, at=0.3, alpha=0.6)
STAMPS = {
    # The wax's bumps are the studs: dense patches, the odd one rubbed off.
    "wax": dict(field=dict(_FIELD, fill=(0.6, 1.0), drop=0.2, chance=1.0), alpha=(0.6, 0.9)),
    # Glossy resin: fainter, sparser studs and the odd Weld X.
    "deck": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.55), alpha=(0.35, 0.6),
                 chance=0.5, max=1, kinds=dict(x=1, studs=2), params=dict(x=dict(depth=0.25))),
    "stripe1": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.6), alpha=(0.4, 0.65)),
    "stripe2": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.6), alpha=(0.4, 0.65)),
    "stripe3": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.6), alpha=(0.4, 0.65)),
    "stripe4": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.6), alpha=(0.45, 0.7)),
    # Underneath, classic inlets (Roblox bricks had studs on top and inlets below).
    "bottom": dict(chance=0.8, max=2, kinds=dict(inlet=1), alpha=(0.5, 0.8)),
    "foam": dict(chance=0.9, max=2, kinds=dict(inlet=1), alpha=(0.5, 0.8), params=dict(inlet=dict(size=0.12))),
    "fin": dict(glint=dict(_GLINT, angle=60, at=0.25)),
}

BOARD_W = {"Board": 1.0}

# ---------------------------------------------------------------- the board's shape

# Key stations, nose to tail, drawn for a 7-stud board and stretched to BOARD_LEN: (y, half width, rocker:
# the centre's height, thickness). Every gap stays under the 0.8-stud tile.
BOARD_LEN = 7.7
_KEY7 = [
    (-3.50, 0.08, 0.40, 0.10),
    (-3.44, 0.40, 0.35, 0.13),
    (-3.30, 0.62, 0.28, 0.17),
    (-3.05, 0.80, 0.20, 0.21),
    (-2.70, 0.94, 0.12, 0.25),
    (-2.20, 1.03, 0.06, 0.29),
    (-1.90, 1.07, 0.04, 0.31),
    (-1.60, 1.09, 0.025, 0.32),
    (-1.30, 1.10, 0.015, 0.33),
    (-1.00, 1.11, 0.01, 0.33),
    (-0.40, 1.11, 0.0, 0.33),
    (0.20, 1.10, 0.0, 0.33),
    (0.90, 1.07, 0.0, 0.33),
    (1.60, 1.01, 0.005, 0.32),
    (2.20, 0.93, 0.015, 0.31),
    (2.70, 0.83, 0.03, 0.29),
    (3.10, 0.72, 0.05, 0.27),
    (3.38, 0.62, 0.075, 0.25),
    (3.50, 0.56, 0.09, 0.23),
]
_S = BOARD_LEN / 7.0
KEY = [(y * _S, w, zc * _S, t) for y, w, zc, t in _KEY7]
DOME = 0.035
STRIPES = [(a * _S, b * _S) for a, b in ((-2.20, -1.90), (-1.90, -1.60), (-1.60, -1.30), (-1.30, -1.00))]

# Where the rider stands: the middle of the stance, a little back of centre, as a longboarder trims.
STANCE_Y = 0.55

# The bite: a crescent out of the left (+X) rail between the rider's feet, of five tooth scallops.
BITE_Y, BITE_R, BITE_DEPTH, TEETH, SCALLOP = STANCE_Y, 0.86, 0.6, 5, 0.12


def shape(y):
    """(half width, centre height, thickness) at y, piecewise linear between the key stations."""
    for a, b in zip(KEY, KEY[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return tuple(a[k] + (b[k] - a[k]) * t for k in (1, 2, 3))
    k = KEY[0] if y < KEY[0][0] else KEY[-1]
    return k[1], k[2], k[3]


def _bite_span():
    w, _, _ = shape(BITE_Y)
    cx = w + BITE_R - BITE_DEPTH
    # where the crescent meets the rail: half its chord along y
    half = math.sqrt(max(0.0, BITE_R ** 2 - (cx - w) ** 2))
    return cx, BITE_Y - half, BITE_Y + half


BITE_CX, BITE_Y0, BITE_Y1 = _bite_span()


def bite_edge(y):
    """x of the bitten edge at y (None outside the bite): the crescent, scalloped by the teeth."""
    if not BITE_Y0 < y < BITE_Y1:
        return None
    x = BITE_CX - math.sqrt(max(0.0, BITE_R ** 2 - (y - BITE_Y) ** 2))
    f = (y - BITE_Y0) / (BITE_Y1 - BITE_Y0) * TEETH
    x -= SCALLOP * math.sin(math.pi * (f - math.floor(f)))  # each tooth bites a scallop in
    return min(x, shape(y)[0])


def _bite_stations():
    """Stations through the bite: each scallop's two cusps, its deepest point and the quarters between."""
    out = []
    n = TEETH * 4
    for k in range(n + 1):
        out.append(BITE_Y0 + (BITE_Y1 - BITE_Y0) * k / n)
    return out


BASE_YS = [k[0] for k in KEY]
BITE_YS = sorted(set(BASE_YS + [y for y in _bite_stations()]))


def half_profile(y, side):
    """The board's half section at y on one side (+1 = left, +X; -1 = right), top centre to bottom centre,
    as (x, z) with x >= 0. On the bitten side the rail is replaced by the foam wall."""
    w, zc, t = shape(y)
    top, bot = zc + 0.5 * t, zc - 0.5 * t
    pts = [(0.0, top + DOME), (0.55 * w, top + 0.7 * DOME), (0.90 * w, zc + 0.30 * t), (w, zc + 0.02 * t),
           (0.92 * w, zc - 0.36 * t), (0.55 * w, bot), (0.0, bot)]
    e = bite_edge(y) if side > 0 else None
    if e is not None and e < w - 1e-6:
        inner = min(0.55 * w, e - 0.16)
        pts = [(0.0, top + DOME), (inner, top + 0.7 * DOME), (e, zc + 0.40 * t), (e - 0.035, zc),
               (e, zc - 0.40 * t), (inner, bot), (0.0, bot)]
    return pts


def _stripe(y0, y1):
    for k, (a, b) in enumerate(STRIPES):
        if a - 1e-6 <= y0 and y1 <= b + 1e-6:
            return k + 1
    return 0


WAX = (STANCE_Y - 1.9, STANCE_Y + 2.1)   # one clean pad where the feet stand


def _wax(y0, y1, side, j):
    """Wax where the feet go: the deck's middle plates over the stance, one clean pad."""
    mid = 0.5 * (y0 + y1)
    return j == 0 and WAX[0] <= mid <= WAX[1]


def _board(mb):
    for side in (1, -1):
        ys = BITE_YS if side > 0 else BASE_YS
        rings = [[(side * x, y, z) for x, z in half_profile(y, side)] for y in ys]

        def part(i, j, pts, ys=ys, side=side):
            if j == -1:
                return "rail"  # the nose's and the squash tail's end caps
            jj = j  # the edge counted from the top centre (loft sets each face's winding)
            if jj >= 6:
                return None  # the centre plane, inside the board
            y0, y1 = ys[i], ys[i + 1]
            stripe = _stripe(y0, y1)
            bitten = side > 0 and bite_edge(0.5 * (y0 + y1)) is not None
            if jj in (2, 3):
                if bitten:
                    return "foam"
                if stripe:
                    return "stripe%d_rail" % stripe
                return "rail" if jj == 2 else "rail_bottom"
            if stripe:
                return "stripe%d" % stripe
            if jj in (0, 1):
                return "wax" if _wax(y0, y1, side, jj) else "deck"
            return "bottom"

        geo.loft(mb, rings, lambda p, i: BOARD_W, part, caps=(True, True), name="board")


def _stringer(mb):
    """The wooden stringer: a thin flat strip down the centre of the deck and of the bottom."""
    for top in (True, False):
        ys = BASE_YS
        for y0, y1 in zip(ys, ys[1:]):
            pts = []
            for y in (y0, y1):
                w, zc, t = shape(y)
                z = zc + 0.5 * t + DOME + 0.006 if top else zc - 0.5 * t - 0.006
                pts.append(((-0.035, y, z), (0.035, y, z)))
            quad = [pts[0][0], pts[0][1], pts[1][1], pts[1][0]]
            mb.face([mb.vert(p, BOARD_W) for p in quad], "stringer", outward=(0, 0, 1 if top else -1),
                    prism="stringer")


def deck_z(x, y, top=True):
    """Height of the deck (or the bottom) at (x, y), along the section's facets."""
    w, zc, t = shape(y)
    if not top:
        return zc - 0.5 * t
    ax = abs(x)
    if ax <= 0.55 * w:
        return zc + 0.5 * t + DOME - 0.3 * DOME * ax / (0.55 * w)
    f = min(1.0, (ax - 0.55 * w) / (0.35 * w))
    return zc + 0.5 * t + 0.7 * DOME + f * (0.30 * t - 0.5 * t - 0.7 * DOME)


def _glints(mb):
    """Two cartoon highlight streaks across the glossy nose, on the deck and underneath: a wide one and a thin
    one beside it, slanted across the board."""
    for top in (True, False):
        for dy, width in ((0.0, 0.13), (0.2, 0.05)):
            a, b = (-0.62, (-2.42 + dy) * _S), (0.62, (-2.98 + dy) * _S)
            pts = []
            for k in range(6):
                x, y = a[0] + (b[0] - a[0]) * k / 5, a[1] + (b[1] - a[1]) * k / 5
                pts.append((x, y, deck_z(x, y, top) + (0.007 if top else -0.007)))
            kit.streak(mb, pts, width, BOARD_W, "glint", (0.0, 0.0, 1.0 if top else -1.0))


def _fin(mb):
    """A big swept retro single fin under the tail, its root sunk in the board."""
    _, zc, t = shape(2.8 * _S)
    root_z = zc - 0.5 * t + 0.05
    y0 = (_S - 1.0) * 3.3   # the fin keeps its size, set back with the tail
    stations = [
        dict(le=(0.0, y0 + 2.42, root_z), te=(0.0, y0 + 3.30, root_z), t=0.07, s=0.0),
        dict(le=(0.0, y0 + 2.62, root_z - 0.38), te=(0.0, y0 + 3.30, root_z - 0.36), t=0.06, s=0.45),
        dict(le=(0.0, y0 + 2.92, root_z - 0.72), te=(0.0, y0 + 3.34, root_z - 0.66), t=0.05, s=0.8),
        dict(le=(0.0, y0 + 3.14, root_z - 0.88), te=(0.0, y0 + 3.40, root_z - 0.84), t=0.04, s=1.0),
    ]
    geo.fin(mb, stations, lambda p, s: BOARD_W, parts=("fin", "fin_edge"), tip_s=0.95, hint=(1.0, 0.0, 0.0),
            root_cap=False, tip_cap=True, name="fin")


# ---------------------------------------------------------------- the rider and the leash

# Standing up and riding: side-on to the board facing its left rail (+X), right foot forward (goofy, so the
# rider faces the bitten rail and the hero camera), a wide crouch leaning into it (R6 legs don't bend, so the
# stance and the lean say "knees bent"), the front arm reaching ahead and up, the back arm low behind, the head
# turned to look past the nose. The feet stand on their inner edges, sunk a little into the deck.
RIDER_AT = (0.42, STANCE_Y, shape(STANCE_Y)[1] + 0.5 * shape(STANCE_Y)[2] + DOME - 0.1)
RIDER = dict(pose="surf", yaw=90.0, limbs=dict(body=(16, 0), right_arm=(28, 78), left_arm=(-12, 62),
                                               head=(-50, 6)))
FRAMES = kit.figure_frames(RIDER_AT, **RIDER)
LEG = FRAMES["left_leg"]           # the leash goes on the back (left) ankle
CUFF_C = kit.limb_point(LEG, (0.0, 0.0, -1.68))
PLUG = (0.0, 3.22 * _S, shape(3.22 * _S)[1] + 0.5 * shape(3.22 * _S)[2] + DOME * 0.6)
LEASH_END = kit.limb_point(LEG, (0.0, 0.66, -1.68))   # the cord leaves the cuff's swivel, behind the ankle


def _leash(mb):
    # The leash cup: a little dark plug in the deck by the tail.
    kit.lathe(mb, geo.add(PLUG, (0, 0, -0.03)), geo.add(PLUG, (0, 0, 0.03)), [(0.0, 0.075), (1.0, 0.075)],
              BOARD_W, lambda i, j: "plug", n=6, name="plug")
    # The cuff: an open band round the ankle, on its own bone, with a teal strap across it.
    u, v, w = LEG["u"], LEG["v"], LEG["w"]
    cuff_w = {"Cuff": 1.0}
    for k, (a, b, r) in enumerate(((-0.09, 0.09, 0.56), (-0.035, 0.035, 0.578))):
        rings = []
        for dz in (a, b):
            c = geo.add(CUFF_C, geo.mul(w, dz))
            rings.append([geo.add(c, geo.add(geo.mul(u, x * r), geo.mul(v, y * r)))
                          for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))])
        geo.loft(mb, rings, lambda p, i: cuff_w, lambda i, j, q, k=k: "cuff_strap" if k else "cuff",
                 caps=(False, False), name="cuff")
    # The swivel on the cuff, behind the ankle, where the cord clips on.
    kit.cut_box(mb, kit.limb_point(LEG, (0.0, 0.6, -1.68)), (u, v, w), (0.12, 0.06, 0.1), cuff_w, "plug")
    # The coil: a teal cord from the plug to the heel, coiled in the middle, blending from Board to Cuff.
    pts = kit.helix(geo.add(PLUG, (0, 0, 0.1)), LEASH_END, 0.075, turns=5.5, per_turn=7, lead=0.12, tail=0.1)
    n = len(pts)

    def wf(p, i):
        f = min(1.0, max(0.0, (i / (n - 1) - 0.25) / 0.6))
        return {"Board": 1.0 - f, "Cuff": f} if 0.0 < f < 1.0 else ({"Board": 1.0} if f <= 0.0 else cuff_w)

    kit.tube(mb, pts, 0.03, wf, "leash", m=3, name="leash")


def build(mb):
    _board(mb)
    _stringer(mb)
    _glints(mb)
    _fin(mb)
    _leash(mb)


def preview(mb):
    from studkit import standin
    standin.figure(mb, RIDER_AT, bone="Rider", **RIDER)


# Every sheet shows the stand-in rider (the read is a surfer, not a board); the board-alone panels send it away
# with AWAY, panel by panel, so the gear that ships shows on its own.
PREVIEW_VIEWS = ["poses", "details", "hero", "readability"]

# ---------------------------------------------------------------- rig

TORSO_C = kit.limb_point(FRAMES["torso"], (0.0, 0.0, 1.0))   # the standing avatar's torso: its root part
BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -1.0, 0)),
    dict(name="Board", head=(0, 0.0, 0.0), tail=(0, -2.0, 0.0), parent="Root"),
    dict(name="Rider", head=TORSO_C, tail=geo.add(TORSO_C, (1.0, 0.0, 0.0)), parent="Board"),
    dict(name="Cuff", head=CUFF_C, tail=geo.add(CUFF_C, geo.mul(LEG["w"], -0.6)), parent="Board"),
]


def _upright(w):
    """The rotation (axis, degrees) that stands the direction w straight up: the cuff lying flat."""
    axis = geo.cross(w, (0.0, 0.0, 1.0))
    return [(geo.norm(axis), math.degrees(math.acos(max(-1.0, min(1.0, geo.norm(w)[2])))))]


CUFF_REST = (-0.5, 2.6, shape(2.6)[1] + 0.5 * shape(2.6)[2] + DOME * 0.6 + 0.09)
# Moves the stand-in out of shot to see the board alone, and lays the cuff flat on the deck by the tail.
AWAY = {"Rider": {"loc": (0.0, 0.0, -60.0)},
        "Cuff": {"axes": _upright(LEG["w"]), "loc": geo.sub(CUFF_REST, CUFF_C)}}


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


SIDE = {"Root": (0, 0, -90)}      # side-on, nose to the left, the rider facing the camera
HERO_TURN = {"Root": (0, 0, -70)}  # three-quarters: the nose coming toward the camera on the left

# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=15.0, height=6.0, target=(0, 0, 0.3), lens=50, size=(800, 560), sun=3.4, ambient=0.95)
POSE_CAMERA = dict(distance=15.5, height=6.2, target=(0.0, 0.0, 2.5))
POSE_TESTS = [
    ("RIDING", SIDE),
    ("CARVING A TURN", pose(SIDE, {"Board": (0, -16, 0)})),
    ("NOSE UP ON A SWELL", pose(SIDE, {"Board": (-12, 0, 0)})),
    ("BOARD ALONE", pose(SIDE, AWAY), {"camera": dict(distance=11.0, height=4.4), "focus": (0.0, 0.0, 0.2)}),
]
DETAILS = [
    dict(label="FROM BELOW (THE SHARK'S VIEW)", pose={"Root": (0, 0, 90)}, focus=(0, 0.0, 1.0),
         camera=dict(distance=0.4, height=-15.0)),
    dict(label="BOARD ALONE FROM ABOVE", pose=pose({"Root": (0, 0, 90)}, AWAY), focus=(0, 0.0, 0.0),
         camera=dict(distance=0.4, height=12.5)),
    dict(label="THE BITE", pose=pose({"Root": (0, 0, -62)}, AWAY), focus=(0.7, BITE_Y, 0.0),
         camera=dict(distance=4.4, height=3.0)),
    dict(label="SIDE: ROCKER AND FIN", pose=pose({"Root": (0, 0, -90)}, AWAY), focus=(0, 0.0, -0.2),
         camera=dict(distance=11.5, height=0.4)),
    dict(label="LEASH AND CUFF", pose={"Root": (0, 0, -150)}, focus=geo.lerp(PLUG, CUFF_C, 0.45),
         camera=dict(distance=5.6, height=2.4)),
    dict(label="BOARD ALONE FROM BELOW", pose=pose({"Root": (0, 0, 90)}, AWAY), focus=(0, 0.0, 0.0),
         camera=dict(distance=0.4, height=-12.5)),
    dict(label="FROM ABOVE", pose={"Root": (0, 0, 90)}, focus=(0, 0.0, 1.0),
         camera=dict(distance=0.4, height=15.0)),
    dict(label="FROM BEHIND THE RIDER", pose={"Root": (0, 0, 120)}, focus=(0.0, 0.3, 2.4),
         camera=dict(distance=15.0, height=6.0)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0.0, 2.5),
         camera=dict(distance=13.5, height=0.3)),
]
# The hero: the surfer standing up and riding, at three-quarters from above, the nose coming toward the camera.
HERO = dict(pose=HERO_TURN, focus=(0.0, 0.2, 2.3), camera=dict(distance=15.0, height=7.4), phone_px=(96, 48))
