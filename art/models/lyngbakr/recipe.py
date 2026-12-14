"""Lyngbakr ("heather-back"): a mythic gentle giant at the Colossal (C) tier, in the advanced stud style.

In the Old Norse Orvar-Odds saga (13th century) the lyngbakr is the biggest whale in the sea, a whale so
old that heather grows on its back: sailors take it for an island, land, light a fire, and it sinks under
them. This design is ours (D14), with no references downloaded: a right whale's build, which suits a
sleeper (no dorsal fin, so the back is flat enough for an island), pushed into a character.

- Archetype: The Sleeping Island (chill). Oblivious and content, it dozes at the surface while a whole
  island grows on its back. Its lovable flaw: it never notices the sailors, or the campfire, until too late.
- Signature: the island on its back. Grass and purple heather (the heather's flowers are purple stud
  fields), mossy rocks, a few small pines, a sailors' turf-roofed hut and a glowing campfire, with stand-in
  sailors round the fire for scale (never exported).
- Face: huge, half-closed eyes under heavy, drooping lids, big soft pupils looking down, a slow smile (the
  mouth line sags, then rises to corners turned up), bushy brows grown over with heather, a white chin
  crusted with barnacles. No teeth: baleen hangs inside the upper jaw, seen when it yawns.
- Outline, pushed: a huge, round head a third of its length, a broad, flat back, a deep belly that sags as
  a napper's does, a slim tail stock and broad flukes; big paddle flippers. Toned down: no dorsal fin.
- Colour: dark slate skin, a pale grey belly, a white chin; the island green, heather purple, grey stone,
  brown wood. The fire's glow is the accent.
- Surfaces (MATERIALS): wet skin, matte grass and heather, stone rocks and barnacles, wood, glowing fire.

Size: 650 studs long (boss class), drawn on the template's scale and built at S times it, on macro studs
K = 6.5 (brief: 6). Axes: it faces -Y, +Z is up, its left is +X. 1 unit = 1 stud.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

from studkit import geo, paint, standin  # noqa: E402
from studkit import weights as W  # noqa: E402
from studkit.shark import Shark, curve, curved_fin, fin_bone, mirror, pose, scatter, sculpt, station  # noqa: E402

import e_mythic as E  # noqa: E402

NAME = "lyngbakr"
OBJECT_NAME = "Lyngbakr"
PERSONALITY = ("The Sleeping Island (chill): oblivious and content, huge half-closed eyes under heather brows, "
               "a slow smile, a whole island on its back")
CLASS = "boss"
TEXTURE_SIZE = 512
SEED = 650
S = 75.0  # drawn on the template's scale, built 75 times bigger
K = 6.5  # macro studs: see brief (6 there; 6.5 keeps the round body well inside 10,000 triangles)
# Retopo (2026-10-31): the island's small props (rocks, moss, hut, logs) are flat palette colours, so only nine
# parts share stud tiles: three tiles to a row of the 512 map instead of four, each 1.4 times as wide in studs
# (studs keep their size, 5.2 px), and the plates cut that much less often.
TILE = 3.4 * K / 1.4 * 1.4  # shared stud tile, in built studs
CUT = 1.2 * TILE  # plates are cut up to this: studs stretch at most 1.2 times
T = CUT / S

PALETTE = {
    "back": (60, 68, 84),         # dark slate
    "body": (68, 76, 92),
    "head": (68, 76, 92),
    "ledge": (54, 60, 74),
    "belly": (176, 182, 190),
    "jaw": (226, 228, 232),       # a white chin
    "fin": (62, 70, 86),
    "fin_tip": (62, 70, 86),
    "grass": (110, 146, 62),      # the island
    "heather": (92, 104, 58),     # heather's dark green, its flowers purple studs
    "rock": (128, 124, 112),
    "moss": (98, 128, 64),
    "wood": (124, 86, 52),
    "plank": (150, 108, 66),
    "turf": (96, 126, 58),
    "door": (52, 36, 26),
    "window": (255, 196, 96),
    "fire": (255, 150, 40),
    "flame": (255, 226, 120),
    "ember": (60, 44, 36),
    "barnacle": (214, 208, 190),
    "barnacle_hole": (46, 40, 38),
    "pine": (46, 92, 58),
    "bark": (92, 64, 44),
    "blowhole": (24, 26, 34),
    "mouth": (128, 36, 52),
    "tongue": (196, 98, 110),
    "bag": (64, 16, 28),
    "gum": (92, 26, 40),
    "tooth": (70, 66, 60),        # no teeth: these are its baleen plates, hidden in the upper jaw
    "tooth_side": (52, 48, 44),
    "eye_white": (250, 248, 240),
    "eye_iris": (150, 98, 52),    # a warm brown
    "eye_ring": (226, 172, 96),
    "eye_pupil": (20, 16, 14),
    "eye_hi": (250, 248, 240),
    "brow": (150, 88, 170),       # heather grown over its brows
    "lid": (68, 76, 92),
    "lash": (32, 36, 46),
}
PALETTE_PARTS = ["window", "fire", "flame", "ember", "barnacle", "barnacle_hole", "blowhole", "door", "mouth",
                 "tongue", "bag", "gum", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil",
                 "eye_hi", "brow", "lid", "lash", "pine", "bark", "rock", "moss", "wood", "plank", "turf"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "ledge", "belly", "jaw", "fin", "grass", "heather"],
                  variants=1, seed=SEED, ngons=True)  # nine tiles fill the map three by three
GLOW_PARTS = ["fire", "flame", "window"]
GLOW_STRENGTH = 0.9
_DAMP = (0.0, 0.5)  # an old whale's skin, damp rather than glistening: wet (0.35) threw a white sheen across its head
MATERIALS = {"back": _DAMP, "body": _DAMP, "head": _DAMP, "ledge": _DAMP, "belly": _DAMP, "jaw": _DAMP,
             "fin": _DAMP, "fin_tip": _DAMP, "lid": _DAMP, "grass": "matte", "heather": "matte", "moss": "matte",
             "turf": "matte", "brow": "matte", "pine": "matte", "rock": "stone", "barnacle": "stone",
             "barnacle_hole": "stone", "wood": "wood", "plank": "wood", "bark": "wood", "door": "wood",
             "ember": "stone", "mouth": "wet", "tongue": "wet"}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID, _FAINT = (0.6, 0.9), (0.30, 0.55)
HEATHER = dict(_FIELD, fill=(0.6, 1.0), drop=0.35, chance=1.0, color=(176, 100, 186))  # the heather's flowers
STAMPS = paint.scale_stamps({
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "head": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "ledge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN, chance=1.0), alpha=_SOLID),
    # (retopo: the grass's one tile now draws other random numbers, and this fill gives it the studs it had, 0.46 a
    # square stud; (0.4, 0.9) drew a patch a quarter that size)
    "grass": dict(field=dict(_FIELD, fill=(0.85, 0.95), chance=1.0), alpha=(0.4, 0.7)),
    "heather": dict(field=HEATHER, alpha=(0.75, 0.95)),
}, K)
SHADE = paint.scale_shade(K)

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom) on the template's scale: a huge round head, a broad flat back for the island,
# a deep belly, a slim tail stock.
_REAL = [
    station(-4.30, 0.26, 0.10, -0.36),   # the rounded tip of the arched upper jaw
    station(-4.15, 0.52, 0.38, -0.66),   # front of the mouth
    station(-3.90, 0.74, 0.62, -0.90),
    station(-3.55, 0.92, 0.82, -1.06),
    station(-3.10, 1.06, 0.96, -1.16),
    station(-2.75, 1.14, 1.04, -1.20),
    station(-2.45, 1.18, 1.08, -1.20),   # mouth corner; the eye just behind and above it
    station(-2.10, 1.24, 1.10, -1.16),
    station(-1.60, 1.30, 1.12, -1.12),   # the island begins: a broad, flat back
    station(-0.80, 1.32, 1.12, -1.06),
    station(0.00, 1.26, 1.08, -0.98),
    station(0.80, 1.10, 0.98, -0.84),
    station(1.50, 0.86, 0.84, -0.64),
    station(2.10, 0.60, 0.66, -0.44),
    station(2.60, 0.40, 0.50, -0.28),
    station(3.05, 0.26, 0.38, -0.16),
    station(3.45, 0.17, 0.29, -0.07),    # a long, slim tail stock
    station(3.80, 0.11, 0.23, -0.02),
    station(4.05, 0.07, 0.19, 0.01),
    station(4.18, 0.04, 0.17, 0.02),
]
# The napper's sagging belly, and a back flattened for the island. Behind the head the stations are resampled
# by the surface (retopo): one ring per tile where the back runs flat, more where the tail stock tapers.
STATIONS = sculpt(_REAL, [("bottom", -0.6, 1.8, 0.16), ("top", -0.3, 1.6, -0.04)])
STATIONS = E.respace(STATIONS, -2.15, 4.18, T / 1.05)  # the body: about a tile apart (1.14 tiles)
STATIONS = E.respace(STATIONS, -2.45, -2.15, T / 1.1)  # the jaw's last ring, close behind the mouth's corner
STATIONS = E.respace(STATIONS, -4.15, -2.85, T / 1.2)  # the head, by its slope
STATIONS = E.respace(STATIONS, -2.85, -2.45, 0.14)     # closer where the smile turns up to the corner
# A slow smile: the mouth sags in the middle and rises to its corners.
MOUTH = [(-4.18, -0.30), (-3.95, -0.36), (-3.60, -0.40), (-3.15, -0.38), (-2.75, -0.28), (-2.45, -0.14),
         (-2.30, -0.10)]
# The colour line's wave as it was drawn (retopo): Shark draws it from a seed made of the stations' sizes, which the
# resampled stations changed, moving the line and the mouth's corners; these are the points it drew then.
BELLY = [(-4.3, -0.099595), (-2.55, -0.067913), (-1.5625, -0.367689), (-0.9425, -0.085429), (0.44, -0.306537), (1.7, -0.183245), (4.05, -0.2507)]
SHARK = Shark(STATIONS, MOUTH, corner=-2.45, eye=(-2.28, -0.02, 0.29), joints=[-1.95, -0.40, 0.70, 1.70, 2.60, 3.40],
              belly=BELLY,
              tail_end=4.05, scale=S, tile=CUT, arch=0.12, chin=0.92, nose=0.55, snout_lift=0.3, front_round=0.40,
              eye_turn=(-0.30, 0.12), iris=0.64, pupil=0.44, gaze=(0.0, -0.3), lid_rest=(0.48, 0.12),
              lid_tilt=(-10.0, 0.0), eye_aspect=1.15, eye_round=0.55, eye_slant=-6.0, sparkle=1, iris_ring=0.70,
              brow_half=(0.30, 0.07, 0.07), brow_lift=0.07, brow_tilt=6.0, brow_curve=0.06, brow_taper=0.85,
              brow_tufts=4, rest_smile=(0.5, 0.5), gape=40, palate_lip="jaw")
GAPE = SHARK.gape
BODY = SHARK.body
HEAD_END = -2.0
ISLAND = (-1.95, 1.75)  # where the island grows along the back


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if kind == "bottom" or k >= 5:
        return "belly"
    if k == 4:
        return "ledge"
    on_island = ISLAND[0] < y < ISLAND[1]
    edge = 0.25 * (1.0 - min(1.0, (y - ISLAND[0]) / 0.4, (ISLAND[1] - y) / 0.4))  # a ragged shore at its ends
    if on_island and (kind == "top" or k == 0 or (k == 1 and scatter(i, j, 3) < 0.55 - edge)):
        if scatter(i, j, 9) < edge:
            return "back"
        ci, cj = 1.2 * i, 1.22 * j  # (retopo: rings 1.2 times as far apart, 36 points round not 44: same clump size)
        clump = (math.sin(0.55 * ci + 0.35 * cj) + math.sin(0.31 * ci - 0.52 * cj + 1.7)
                 + math.sin(0.77 * ci + 0.12 * cj + 4.1))
        return "heather" if clump > 0.8 else "grass"  # the heather grows in clumps
    if kind == "top" or k <= 1:
        return "head" if y < HEAD_END else "back"
    return "head" if y < HEAD_END else "body"


def _top(x, y):
    """A point on the back and its normal."""
    return E.body_top(BODY, x, y)


def _side(y, f, inset=0.04):
    p = BODY.params_at(y)
    z = p["zc"] + f * p["h"]
    return (BODY.surface_x(y, z) - inset, y, z)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


# ---------------------------------------------------------------- fins

# Big paddle flippers, and broad flukes with a notch, lying flat.
PECTORAL = curved_fin(_side(-1.95, -0.50), _side(-1.10, -0.60), (2.30, -1.25, -1.30), n=5, bow=0.10, hollow=-0.30,
                      tip_chord=0.40, thick=(0.20, 0.07), arc=(0.0, 0.0, -0.08))  # left (+X): a broad paddle
FLUKE = curved_fin((0.05, 3.72, 0.13), (0.05, 4.36, 0.13), (1.85, 4.30, 0.19), n=5, bow=0.12, hollow=0.14,
                   tip_chord=0.14, thick=(0.13, 0.04), arc=(0.0, 0.0, 0.06))  # left lobe (+X): broad, a crescent


def _fins(mb):
    t = SHARK.fin_tile
    for s in (1, -1):
        a, b = ("PectoralL", "PectoralL2") if s > 0 else ("PectoralR", "PectoralR2")

        def pec(p, sp, a=a, b=b):
            if sp < 0.15:
                return {"Chest": 1.0}
            r = W.ramp(sp, 0.5, 0.85)
            return W.mix(({a: 1.0}, 1.0 - r), ({b: 1.0}, r))

        geo.fin(mb, mirror(PECTORAL, s), pec, hint=(0.25 * s, 0, 1), tip_s=2.0, name="pectoral", tile=t,
                cut_edges=True)
        fl = "FlukeL" if s > 0 else "FlukeR"

        def fluke(p, sp, fl=fl):
            if sp < 0.12:
                return {"Tail": 1.0}
            r = W.ramp(sp, 0.12, 0.45)
            return W.mix(({"Tail": 1.0}, 1.0 - r), ({fl: 1.0}, r))

        geo.fin(mb, mirror(FLUKE, s), fluke, hint=(0, 0, 1), tip_s=2.0, root_cap=True, name="fluke", tile=t,
                cut_edges=True)


# ---------------------------------------------------------------- the island

HUT = (-0.42, -0.95)   # the hut's middle on the back (x, y), drawn
FIRE = (0.05, -1.32)   # the campfire, in front of the hut's door
U = 1.0 / S            # one stud, drawn: the hut and fire are sized for avatars


def _hut(mb):
    """A sailors' hut sized for avatars: plank walls 10 studs by 8 and 6 tall, a turf roof, a door to the fire
    and a warm, glowing window."""
    p, n = _top(*HUT)
    w = SHARK.weights(p)
    base = geo.sub(p, geo.mul(n, 1.5 * U))  # sunk into the turf
    hw, hd, h = 5.0 * U, 4.0 * U, 6.5 * U
    ax = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    # (retopo: open_box leaves out the faces sunk in the turf or set into the walls)
    E.open_box(mb, geo.add(base, (0, 0, h / 2)), ax, (hw, hd, h / 2), w, "plank", skip=("-w",), name="hut")
    ridge = 10.5 * U
    # the roof: a turf prism over the walls, eaves overhanging
    tri = [(-hw - 0.8 * U, -hd - 0.8 * U, h), (hw + 0.8 * U, -hd - 0.8 * U, h), (0.0, -hd - 0.8 * U, ridge)]
    geo.prism(mb, [geo.add(base, q) for q in tri], (0, 2 * hd + 1.6 * U, 0), w, "turf", name="hut")
    # door (toward the fire, -Y) and a glowing window on the side
    E.open_box(mb, geo.add(base, (1.2 * U, -hd - 0.05 * U, 2.6 * U)), ax, (1.4 * U, 0.12 * U, 2.6 * U), w, "door",
               skip=("+v", "-w"), name="hut")
    E.open_box(mb, geo.add(base, (hw + 0.05 * U, 0.5 * U, 3.6 * U)), ax, (0.12 * U, 1.1 * U, 0.9 * U), w, "window",
               skip=("-u",), name="hut")


def _campfire(mb):
    """A ring of stones round crossed logs and flames that glow (the moment before the whale dives)."""
    p, n = _top(*FIRE)
    w = SHARK.weights(p)
    rng = random.Random(SEED + 3)
    for k in range(7):
        a = 2.0 * math.pi * k / 7
        q = geo.add(p, (3.4 * U * math.cos(a), 3.4 * U * math.sin(a), 0))
        E.rock(mb, q, n, 0.9 * U, w, part="rock", rng=rng, sides=4)  # (retopo: 2-stud stones, 4 sides not 5)
    for a in (0.3, 1.9):
        d = (math.cos(a), math.sin(a), 0.0)
        geo.box(mb, geo.add(p, (0, 0, 0.6 * U)), (d, geo.cross(n, d), n), (2.6 * U, 0.45 * U, 0.45 * U), w, "wood",
                name="fire")
    E.open_box(mb, geo.add(p, (0, 0, 0.25 * U)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (2.2 * U, 2.2 * U, 0.3 * U), w,
               "ember", skip=("-w",), name="fire")
    for h, r, part in ((7.0, 1.7, "fire"), (5.0, 1.0, "flame")):  # flames: a tall diamond and a bright core
        E.drop(mb, geo.add(p, (0, 0, (h + 0.4) * U)), h * U, r * U, w, part, up=(0, 0, -1))
    # two log benches for the sailors
    for x, y in ((-5.5, -1.0), (4.5, 2.5)):
        q = geo.add(p, (x * U, y * U, 0.6 * U))
        E.open_box(mb, q, ((0.3, 1, 0), (-1, 0.3, 0), (0, 0, 1)), (2.6 * U, 0.6 * U, 0.6 * U), w, "wood",
                   skip=("-w",), name="fire")


def _island(mb):
    rng = random.Random(SEED)
    # Mossy rocks, a few big outcrops and smaller stones, round the island's edges.
    for x, y, size in ((0.62, -1.55, 0.13), (-0.75, 0.25, 0.17), (0.40, 0.95, 0.12), (0.85, 0.10, 0.10),
                       (-0.30, 1.35, 0.11), (-0.95, -1.30, 0.09), (0.15, 0.40, 0.07)):
        p, n = _top(x, y)
        E.rock(mb, p, n, size, SHARK.weights(p), part="rock", top_part="moss", rng=rng, sides=5)  # (retopo: 5 not 6)
    # A few small pines toward the back, a little group and two strays (lean_pine: pointed tiers, retopo).
    for x, y, h in ((0.30, 0.45, 0.62), (0.55, 0.62, 0.50), (0.12, 0.75, 0.44), (-0.45, 0.80, 0.54),
                    (0.70, 1.20, 0.42), (-0.62, 0.30, 0.40)):
        p, n = _top(x, y)
        E.lean_pine(mb, p, (0.0, 0.0, 1.0), h, SHARK.weights(p), rng=rng)
    _hut(mb)
    _campfire(mb)


def _barnacles(mb):
    """Barnacles crusting its white chin and lower jaw, and a patch on the top of its head, as on a right
    whale's callosities."""
    rng = random.Random(SEED + 11)
    # (retopo: 28 five-sided barnacles, 13 triangles each, where there were 40 six-sided ones of 16)
    for y, f, cnt in ((-3.95, -0.70, 3), (-3.55, -0.80, 3), (-3.15, -0.62, 3), (-2.85, -0.85, 2)):
        for s in (1, -1):
            def at(du, dv, y=y, f=f, s=s):
                yy = y + du
                p = BODY.params_at(yy)
                z = p["zc"] + (f * p["h"]) + dv
                pt, n = BODY.surface_frame(yy, z, side=s)
                return pt, n
            E.barnacle_cluster(mb, at, cnt, rng.uniform(0.035, 0.05), lambda q: SHARK.mouth_mix({"Jaw": 1.0}, q), rng,
                               sides=5)
    for x, y in ((0.0, -3.85), (0.25, -3.55)):
        p, n = _top(x, y)

        def at(du, dv, x=x, y=y):
            return _top(x + du, y + dv)
        E.barnacle_cluster(mb, at, 3, 0.045, lambda q: SHARK.jaw_mix({"Head": 1.0}, q), rng, sides=5)


def _blowholes(mb):
    for s in (1, -1):
        p, n = _top(s * 0.10, -2.70)
        E.open_box(mb, geo.sub(p, geo.mul(n, 0.004)), ((math.cos(0.4 * s), math.sin(0.4 * s), 0), (-math.sin(0.4 * s), math.cos(0.4 * s), 0), n),
                   (0.05, 0.13, 0.012), SHARK.jaw_mix({"Head": 1.0}, p), "blowhole", skip=("-w",), name="blowhole")


MOUTH_STYLE = dict(upper=(0.07, 0.34), lower=(0.05, 0.01), bite="closed", count=34,
                   upper_style=dict(tip=0.5, depth=0.03), shrink=0.25)


def build(mb):
    # No teeth: its baleen hangs inside the upper jaw as a row of long, dark plates, hidden while it sleeps
    # with its mouth shut and seen when it yawns. Retopo (2026-10-31): SHARK.build_head's steps, with the body's
    # rings cut by their own girth behind the jaw (lean_body), the baleen's roots (set in the gum) left out, and
    # the eyes, lids and brows without their hidden faces (lean_eyes).
    SHARK.plan_mouth(**MOUTH_STYLE)
    E.lean_body(SHARK, mb, part)
    SHARK.build_jaw(mb)
    first = E.lean_mouth(SHARK, mb, **MOUTH_STYLE)  # the throat on 8 sides, not 12
    E.drop_tooth_roots(mb, first)
    E.lean_eyes(SHARK, mb)
    _fins(mb)
    _island(mb)
    _barnacles(mb)
    _blowholes(mb)
    SHARK.finish(mb)


# ---------------------------------------------------------------- stand-ins: the sailors round the fire

def preview(mb):
    p, _n = _top(*FIRE)
    c = geo.mul(p, S)
    for dx, dy, pose_name, yaw in ((-5.5, -1.0, "sit", -75), (4.5, 2.5, "sit", 150)):
        b = (c[0] + dx, c[1] + dy, c[2] + 1.2)
        standin.figure(mb, b, pose=pose_name, yaw=yaw, bone="Chest")
    standin.figure(mb, (c[0] - 1.0, c[1] - 5.5, c[2]), pose="point", yaw=200, bone="Chest",
                   limbs=dict(right_arm=(70, 30)))  # warming its hands at the fire
    h, _n = _top(*HUT)
    standin.figure(mb, (h[0] * S + 4.0, h[1] * S - 6.0, h[2] * S), pose="wave", yaw=20, bone="Chest")


# ---------------------------------------------------------------- rig

BONES = SHARK.bones([
    fin_bone("PectoralL", PECTORAL, "Chest", (0.0, 0.5)),
    fin_bone("PectoralL2", PECTORAL, "PectoralL", (0.5, 1.0)),
    fin_bone("PectoralR", mirror(PECTORAL, -1), "Chest", (0.0, 0.5)),
    fin_bone("PectoralR2", mirror(PECTORAL, -1), "PectoralR", (0.5, 1.0)),
    fin_bone("FlukeL", FLUKE, "Tail", (0.1, 1.0)),
    fin_bone("FlukeR", mirror(FLUKE, -1), "Tail", (0.1, 1.0)),
])

# ---------------------------------------------------------------- poses

swing, at, cam = SHARK.swing, SHARK.at, SHARK.cam
SLEEPY = SHARK.lids(upper=True)


def kick(deg):
    """The flukes beat up (deg > 0) or down: a whale swims by bending its tail up and down."""
    out = {b: (-deg * f, 0, 0) for b, f in zip(("Spine2", "Spine3", "Spine4", "Tail"), (0.15, 0.25, 0.3, 0.3))}
    out.update({"FlukeL": (-deg * 0.3, 0, 0), "FlukeR": (-deg * 0.3, 0, 0)})
    return out


CAMERA = dict(distance=14.0 * S, height=3.0 * S, target=at(0, 0, 0.0), lens=35, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=12.5 * S, height=4.0 * S, target=at(0, 0.0, 0.0))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 90)}),
    ("ASLEEP AT THE SURFACE", pose({"Root": (0, 0, 35)}, SLEEPY)),
    ("FLUKES UP", pose({"Root": (0, 0, 90)}, kick(30))),
    ("FLUKES DOWN", pose({"Root": (0, 0, 90)}, kick(-30))),
    ("THE FIRE WAKES IT: DIVE", pose({"Root": (24, 0, 70)}, kick(-18), SHARK.wide(), SHARK.brows(-18))),
    ("YAWN", pose({"Root": (-6, 0, 30)}, SHARK.chomp(60, 0.3), SLEEPY)),
    ("FLIPPERS", pose({"Root": (-8, 0, 0)}, SHARK.fins_down(-24), {"PectoralL2": (0, -18, 0), "PectoralR2": (0, 18, 0)})),
    ("TURN", pose({"Root": (70, 0, 0)}, swing(36, True))),
]
HERO = dict(pose=pose({"Root": (-4, -2, 62)}, {"Jaw": (4, 0, 0)}), focus=at(0, -0.3, 0.3), camera=cam(10.5, 3.8),
            phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, kick(6)), focus=at(0, -0.6, 0.6), camera=cam(9.0, 4.5))
EXPRESSIONS = SHARK.expressions(focus=at(-1.0, -2.45, 0.05), camera=cam(2.8, 0.25), base_pose={"Root": (0, 0, 62)})
DETAILS = [
    dict(label="SLEEPY FACE", pose={"Root": (-2, 0, 50)}, focus=at(-0.7, -2.8, 0.1), camera=cam(4.4, 0.6)),
    dict(label="CAMPFIRE AND HUT", pose={"Root": (0, 0, 20)}, focus=at(-0.15, -1.15, 1.20), camera=cam(0.55, 0.30)),
    dict(label="ISLAND FROM ABOVE", pose={"Root": (0, 0, 160)}, focus=at(0, -0.2, 1.0), camera=cam(4.6, 3.6)),
    dict(label="BARNACLED CHIN", pose={"Root": (6, 0, 30)}, focus=at(0, -3.6, -0.6), camera=cam(3.0, -0.4)),
    dict(label="YAWN: BALEEN", pose=pose({"Root": (-8, 0, 20)}, SHARK.chomp(60, 0.3)), focus=at(0, -3.4, -0.2),
         camera=cam(4.4, 0.5)),
    dict(label="FLUKES FROM ABOVE", pose={"Root": (60, 0, 160)}, focus=at(0, 4.0, 0.15), camera=cam(3.8, 1.0)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'whale', 'skull_end': 0.26, 'jaw_width': 0.5, 'skull_top': 0.08, 'vertebrae': 18, 'ribs': 10}
