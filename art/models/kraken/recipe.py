"""Kraken: a mythic boss, fought at the Giga (G) tier, in the advanced stud style.

The kraken of Norse sea lore (first written down by Erik Pontoppidan in 1752) was a beast so big that
sailors took its back for an island and rowed ashore. This one is our own design (D14), built from octopus
anatomy, with no references downloaded: no film's, game's or artist's kraken.

- Archetype: The Ancient Schemer. A sly old monster that waits like an island and lets prey come to it.
- Signature: the island on its back. A bulbous, craggy mantle tilted back like a sea stack, crusted with
  barnacles and a small reef (rocks, coral, sea grass); and two long hunting tentacles raised over the
  arms like hooks, their clubs poised.
- Face: huge golden eyes on turrets, the whole eye gold with an amber iris round a horizontal bar pupil,
  as a real octopus's; heavy, craggy rock brows in a V with one cocked high; heavy resting lids narrow it to
  a sly squint, the lower lids raised in a smug half-smile. No mouth on the face: its parrot beak hides
  under the arms, in the middle of the crown.
- Outline, pushed: eight thick arms spread flat in a star 500 studs across, each tapering to a tip that
  curls up and back to show its rows of pale, stud-like suckers; the tall mantle a mound in the middle.
  Toned down: the arms' webbing (none) and the siphon (left out).
- Colour: deep crimson with darker mottled plates, a pale pink underside on the arms, pale suckers; the
  island crust olive stone, cream barnacles, dusty coral. The golden eyes are the accent.
- Surfaces (MATERIALS): wet skin, stone barnacles, crust and brows, matte coral, a shell beak.

Size: 500 studs across the arms (boss class), on macro studs K = 5.5 (brief, "Macro studs for giants past
XXL"). Drawn at 1/56 scale and built at 56 times it. Axes: the face looks along -Y, +Z is up, the kraken's
left is +X. 1 unit = 1 stud.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

from studkit import geo, paint  # noqa: E402
from studkit import weights as W  # noqa: E402
from studkit.shark import pose, scatter  # noqa: E402

import e_mythic as E  # noqa: E402

NAME = "kraken"
OBJECT_NAME = "Kraken"
PERSONALITY = ("The Ancient Schemer: a sly old monster that waits like an island, golden bar-pupilled eyes "
               "narrowed under heavy craggy brows, one cocked, a smug squint, its beak hidden")
CLASS = "boss"
TEXTURE_SIZE = 512  # the boss class allows 1,024, but 512 keeps the studs over 8 px: a quarter of the memory
SEED = 501
S = 56.0  # drawn at 1/56: built 56 times bigger
K = 5.5  # macro studs: see brief (4.5 there; 5.5 fits the eight long arms, the suckers and the reef in 10,000 triangles)
TILE = (3.4 * K / 1.4) * 2  # retopo (2026-10-31): one shared tile 2 times as wide, not 2 variants, so plates are cut 2 times less often; studs keep their size
T = TILE / S  # the tile at the drawn size
CUT = 1.2 * T  # plates are cut up to this: studs stretch at most 1.2 times (as the megalodon's), for the budget

PALETTE = {
    "skin": (150, 30, 42),        # deep crimson
    "mottle": (106, 20, 32),      # darker mottling
    "under": (214, 134, 126),     # the arms' pale underside
    "crust": (104, 96, 76),       # the island's olive stone
    "sucker": (240, 214, 198),
    "sucker_top": (250, 232, 220),
    "barnacle": (214, 206, 186),
    "barnacle_hole": (44, 36, 34),
    "coral": (222, 128, 90),      # dusty coral
    "weed": (104, 128, 62),       # sea grass
    "beak": (48, 34, 30),
    "lip": (186, 96, 100),
    "brow": (112, 100, 84),       # craggy rock brows, lighter than the head so they read
    "eye_white": (240, 186, 52),  # the whole eye golden, as a real octopus's
    "eye_iris": (196, 112, 22),   # amber
    "eye_ring": (255, 228, 130),  # pale gold round the bar
    "eye_pupil": (14, 10, 12),
    "eye_hi": (255, 250, 232),
    "eye_rim": (52, 8, 14),       # a dark socket
    "lid": (128, 24, 36),
    "lash": (40, 8, 12),
}
PALETTE_PARTS = ["sucker", "sucker_top", "barnacle", "barnacle_hole", "coral", "weed", "beak", "lip", "brow",
                 "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "eye_rim", "lid", "lash"]
STUD_TILES = dict(size=TILE, parts=["skin", "mottle", "under", "crust"], variants=1, seed=SEED, ngons=True)
MATERIALS = {"skin": "wet", "mottle": "wet", "under": "wet", "sucker": "wet", "sucker_top": "wet",
             "lid": "wet", "crust": "stone", "brow": "stone", "barnacle": "stone", "barnacle_hole": "stone",
             "coral": "matte", "weed": "wet", "beak": "shell", "lip": "wet"}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = paint.scale_stamps({
    "skin": dict(field=dict(_FIELD, chance=1.0), alpha=(0.6, 0.9)),
    "mottle": dict(field=dict(_FIELD, chance=1.0), alpha=(0.6, 0.9)),
    "under": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=1.0), alpha=(0.30, 0.55)),
    "crust": dict(field=dict(_FIELD, fill=(0.4, 0.9), chance=1.0), alpha=(0.45, 0.75)),
}, K)
SHADE = paint.scale_shade(K)

# ---------------------------------------------------------------- the head and mantle

EYE_Z, EYE_T, EYE_SIZE = 0.10, 0.62, 0.40

_rng = random.Random(SEED)
_LUMPS = [(_rng.uniform(0.75, 2.7), _rng.uniform(0.0, 2.0 * math.pi), _rng.uniform(-0.05, 0.08)) for _ in range(26)]
_WAVES = [(_rng.uniform(2.0, 4.0), _rng.uniform(1.0, 3.0), _rng.uniform(0, 6.3)) for _ in range(3)]


def _wrap(a):
    return (a + math.pi) % (2.0 * math.pi) - math.pi


def _bump(z, t):
    """Eye turrets, a brow ridge over each, and craggy lumps over the mantle."""
    b = 0.0
    for s in (1, -1):
        dt = _wrap(t - s * EYE_T)
        b += 0.12 * math.exp(-((z - EYE_Z) / 0.36) ** 2 - (dt / 0.44) ** 2)
        b += 0.06 * math.exp(-((z - EYE_Z - 0.46) / 0.13) ** 2 - (dt / 0.55) ** 2)
    for zl, tl, a in _LUMPS:
        b += a * math.exp(-((z - zl) / 0.22) ** 2 - (_wrap(t - tl) / 0.32) ** 2)
    return b


COL = E.Column([
    dict(z=-0.965, w=0.06, df=0.06, db=0.06, yc=-0.20, sq=2.0),  # the crown's underside closes round the beak
    dict(z=-0.95, w=0.30, df=0.30, db=0.32, yc=-0.20, sq=2.0),
    dict(z=-0.92, w=0.50, df=0.50, db=0.55, yc=-0.20, sq=2.0),
    dict(z=-0.80, w=0.80, df=0.78, db=0.84, yc=-0.22, sq=2.1),
    dict(z=-0.55, w=0.98, df=0.92, db=0.98, yc=-0.22, sq=2.2),
    dict(z=-0.20, w=1.04, df=0.92, db=1.02, yc=-0.20, sq=2.2),  # the head, the eyes round z = 0.06
    dict(z=0.15, w=1.02, df=0.86, db=1.04, yc=-0.20, sq=2.2),
    dict(z=0.48, w=0.98, df=0.80, db=1.08, yc=-0.18, sq=2.2),   # the brow line, then a neck under the mantle
    dict(z=0.80, w=1.10, df=0.86, db=1.30, yc=0.16, sq=2.1),
    dict(z=1.15, w=1.30, df=1.00, db=1.42, yc=0.48, sq=2.1),    # a bulbous mantle, leaning back like a sack
    dict(z=1.55, w=1.38, df=1.06, db=1.36, yc=0.84, sq=2.1),
    dict(z=1.95, w=1.26, df=0.98, db=1.16, yc=1.10, sq=2.0),
    dict(z=2.28, w=0.98, df=0.80, db=0.88, yc=1.26, sq=2.0),
    dict(z=2.52, w=0.62, df=0.54, db=0.56, yc=1.34, sq=2.0),
    dict(z=2.66, w=0.30, df=0.28, db=0.28, yc=1.36, sq=2.0),
    dict(z=2.72, w=0.08, df=0.08, db=0.08, yc=1.36, sq=2.0),
], bump=_bump, tilt=lambda z: W.smoothstep((z - 0.55) / 0.45))  # the mantle's rings stand square to its lean
LEVELS = COL.levels(CUT)
SIDES = COL.sides(CUT, LEVELS)


def body_weights(p, *_):
    """The head rides Body; the mantle above it rides Mantle."""
    t = W.smoothstep((p[2] - 0.55) / 0.5)
    return W.normalize({"Body": 1.0 - t, "Mantle": t}) if t > 0 else {"Body": 1.0}


def _column_part(i, j, pts, z, t):
    if j == -1:
        return "under" if i == 0 else "crust"
    n = COL.normal(z, t)
    wave = sum(math.sin(a * t + b * z + c) for a, b, c in _WAVES) / 3.0  # a ragged shore
    if z > 1.2 and n[2] + 0.35 * wave > 0.55 and scatter(i, j, 7) < 0.9:
        return "crust"  # the island on its back
    if z < -0.75:
        return "under"
    return "mottle" if scatter(i, j, 3) < 0.32 else "skin"


def _crown(mb):
    COL.loft(mb, LEVELS, SIDES, body_weights, _column_part)


# ---------------------------------------------------------------- arms and tentacles

ARM_NAMES = ["L1", "L2", "L3", "L4", "R1", "R2", "R3", "R4"]  # front to back on each side
ARM_ANGLE = {"L1": 22.5, "L2": 67.5, "L3": 112.5, "L4": 157.5, "R1": -22.5, "R2": -67.5, "R3": -112.5, "R4": -157.5}
ARM_LEN = {"L1": 5.0, "L2": 5.2, "L3": 4.95, "L4": 4.6, "R1": 5.05, "R2": 5.15, "R3": 4.9, "R4": 4.65}
ARM_CURL = {"L1": 3.5, "L2": 3.1, "L3": 3.3, "L4": 2.8, "R1": 3.3, "R2": 3.4, "R3": 2.9, "R4": 3.1}
ARM_MARKS = [0.0, 0.2, 0.44, 0.68, 1.0]
CROWN = (0.0, -0.20, -0.72)
ARM_SIDES = 8


def _dir(theta):
    a = math.radians(theta)
    return (math.sin(a), -math.cos(a), 0.0)


def arm_radius(f):
    return 0.29 * (1.0 - 0.88 * f ** 0.85)


def arm_path(name):
    """An arm's rings: it leaves the crown down and out, runs along the water with a gentle S, and its last
    stretch curls up and back over itself, showing its suckers."""
    L = ARM_LEN[name]
    d = _dir(ARM_ANGLE[name])
    start = geo.add(CROWN, geo.mul(d, 0.5))
    c0 = L - 1.45
    phase = ARM_NAMES.index(name) * 2.3

    def pitch(s):
        if s < 0.9:
            return -0.62 * (1.0 - s / 0.9) ** 1.4 - 0.04
        if s < c0:
            return -0.04 + 0.05 * math.sin(2.0 * math.pi * s / 2.2 + phase)
        return -0.04 + ARM_CURL[name] * ((s - c0) / (L - c0)) ** 1.6

    def yaw(s):
        return 0.16 * math.sin(2.0 * math.pi * s / 2.7 + phase)

    return E.fit_rings(E.heading_path(start, d, L, CUT / 5.0, pitch, yaw), arm_radius, CUT)


ARMS = {n: arm_path(n) for n in ARM_NAMES}


def arm_bones(name):
    return ["Arm%s_%d" % (name, k) for k in range(1, 5)]


def _limb(mb, name, rings, radius_f, bones, marks, sides, sucker_from, spacing, sucker_r=0.40, sucker_side=math.pi):
    """An arm or tentacle: a tube on a bone chain, its underside paler and set with two alternating rows of
    stud-like suckers, smaller toward the tip. rings is fit_rings' (points, shares of the length)."""
    path, fracs = rings
    total = E.arc_lengths(path)[-1]

    def wfn(p, i):
        return E.chain_weights(fracs[i], bones, marks, blend=0.05, root="Body", root_blend=0.08)

    def radius(i):
        return radius_f(fracs[i])

    def part(i, j, pts, angle):
        if j == -1:
            return "skin"
        if abs(_wrap(angle - sucker_side)) < 1.15:
            return "under"
        return "mottle" if scatter(i, j, 11 + len(name)) < 0.28 else "skin"

    fr = E.tube(mb, path, radius, sides, wfn, part, caps=(False, True), name="arm")
    s, k = sucker_from, 0
    while s < 0.97:
        i = max(0, min(len(fracs) - 2, next((q for q in range(len(fracs)) if fracs[q] > s), len(fracs) - 1) - 1))
        t = (s - fracs[i]) / max(1e-9, fracs[i + 1] - fracs[i])
        c = geo.lerp(path[i], path[i + 1], t)
        u = geo.norm(geo.lerp(fr[i][1], fr[i + 1][1], t))
        v = geo.norm(geo.lerp(fr[i][2], fr[i + 1][2], t))
        r = radius_f(s)
        rr = r if isinstance(r, (int, float)) else min(r)
        ru, rv = (r, r) if isinstance(r, (int, float)) else r
        a = sucker_side + (0.46 if k % 2 else -0.46)
        p = geo.add(c, geo.add(geo.mul(u, ru * math.cos(a)), geo.mul(v, rv * math.sin(a))))
        n = geo.norm(geo.add(geo.mul(u, math.cos(a) / ru), geo.mul(v, math.sin(a) / rv)))
        E.sucker(mb, p, n, sucker_r * rr, wfn(p, i), spin=0.3 * k)
        s += spacing(s, rr) / total
        k += 1


def _arms(mb):
    for name in ARM_NAMES:
        curl_from = 1.0 - 1.6 / ARM_LEN[name]

        def spacing(s, r, curl_from=curl_from):
            return (2.6 if s > curl_from else 9.0) * 0.40 * r * 2.0

        _limb(mb, name, ARMS[name], arm_radius, arm_bones(name), ARM_MARKS, ARM_SIDES, 0.14, spacing)


# The two hunting tentacles: longer and thinner than the arms, rising high on either side of the head and
# arching forward over the front arms, their clubs poised to strike.
TENT_MARKS = [0.0, 0.18, 0.36, 0.55, 0.76, 1.0]
TENT_LEN = 5.0


def tent_radius(f):
    stalk = 0.15 * (1.0 - 0.45 * f)
    club = 0.12 * math.exp(-((f - 0.86) / 0.07) ** 2)  # the club swells near the end
    tip = 1.0 if f < 0.93 else max(0.15, 1.0 - (f - 0.93) / 0.07)
    ru = (stalk + club) * tip
    return (ru, ru * (1.0 + 0.3 * club / 0.12))  # flattened across the club


def tentacle_path(side):
    d = _dir(side * 100.0)  # rooted beside the head, rising past the mantle, clear of the face
    start = geo.add(geo.add(CROWN, (0.0, 0.0, 0.25)), geo.mul(d, 0.7))

    def pitch(s):
        if s < 1.5:
            return 1.30
        return 1.30 - 2.5 * W.smoothstep((s - 1.5) / 3.3)

    def yaw(s):
        return -side * 1.55 * W.smoothstep((s - 0.9) / 3.4)

    return E.fit_rings(E.heading_path(start, d, TENT_LEN, CUT / 5.0, pitch, yaw), lambda f: max(tent_radius(f)),
                       CUT)


TENTS = {s: tentacle_path(s) for s in (1, -1)}


def tent_bones(side):
    return ["Tentacle%s_%d" % ("L" if side > 0 else "R", k) for k in range(1, 6)]


def _tentacles(mb):
    for side in (1, -1):
        def spacing(s, r):
            return 0.62 * r * 2.0 if s > 0.78 else 9.0

        _limb(mb, "T%d" % side, TENTS[side], tent_radius, tent_bones(side), TENT_MARKS, 6, 0.79, spacing,
              sucker_r=0.36)


# ---------------------------------------------------------------- the beak, hidden under the crown

BEAK = (0.0, -0.22, -0.88)


def _beak(mb):
    """A parrot's beak at the middle of the crown, pointing down: the hooked upper mandible rides Body, the
    lower one Beak, inside a pale lip. Hidden under the arms; seen from below or with the arms raised."""
    E.frustum(mb, BEAK, (0.0, 0.0, -1.0), 0.30, 0.20, 0.06, {"Body": 1.0}, "lip", sides=8, sink=0.04)
    up = [geo.add(BEAK, p) for p in ((0.0, -0.06, 0.04), (0.0, -0.12, -0.10), (0.0, -0.08, -0.24),
                                     (0.0, 0.04, -0.31))]
    E.tube(mb, up, lambda i: (0.15, 0.11, 0.07, 0.015)[i], 5, lambda p, i: {"Body": 1.0},
           lambda i, j, pts, a: "beak", caps=(True, True), name="beak")
    low = [geo.add(BEAK, p) for p in ((0.0, 0.06, 0.04), (0.0, 0.10, -0.08), (0.0, 0.05, -0.18))]
    E.tube(mb, low, lambda i: (0.12, 0.08, 0.015)[i], 5, lambda p, i: {"Beak": 1.0},
           lambda i, j, pts, a: "beak", caps=(True, True), name="beak")


# ---------------------------------------------------------------- the island crust and reef

def _on(z, t):
    return COL.frame(z, t)


def _reef(mb):
    rng = random.Random(SEED + 7)
    # Barnacle clusters over the mantle, thicker toward the top, and some on the brows' ridge.
    spots = [(rng.uniform(0.9, 2.6), rng.uniform(-math.pi, math.pi)) for _ in range(11)]
    spots += [(EYE_Z + 0.42, s * (EYE_T + 0.18)) for s in (1, -1)]
    for z, t in spots:
        if abs(z - EYE_Z) < 0.4 and min(abs(_wrap(t - EYE_T)), abs(_wrap(t + EYE_T))) < 0.35:
            continue
        r = COL.params_at(z)["w"]

        def at(du, dv, z=z, t=t, r=r):
            return COL.frame(z + dv, t + du / max(0.3, r))

        E.barnacle_cluster(mb, at, rng.randint(2, 4), rng.uniform(0.05, 0.085), body_weights, rng)
    # The reef on top: rocks, branching coral and sea grass.
    for k in range(8):
        z, t = rng.uniform(1.95, 2.66), rng.uniform(-math.pi, math.pi)
        p, n = COL.frame(z, t)
        n = geo.norm(geo.add(n, (0.0, 0.0, 0.6)))
        E.rock(mb, p, n, rng.uniform(0.10, 0.18), body_weights(p), part="crust", rng=rng)
    for k in range(4):
        z, t = rng.uniform(2.1, 2.62), k * 1.6 + rng.uniform(-0.4, 0.4)
        p, n = COL.frame(z, t)
        E.coral(mb, p, geo.norm(geo.add(n, (0.0, 0.0, 0.8))), rng.uniform(0.26, 0.36), body_weights(p), rng=rng)
    for k in range(10):
        z, t = rng.uniform(1.9, 2.62), rng.uniform(-math.pi, math.pi)
        p, n = COL.frame(z, t)
        E.blade(mb, p, geo.norm(geo.add(n, (0.0, 0.0, 0.5))), rng.uniform(0.22, 0.34), 0.07, body_weights(p),
                "weed", lean=(rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4)), spin=rng.uniform(0, 3))


# ---------------------------------------------------------------- the face

def _eye_at(side):
    return COL.frame(EYE_Z, side * EYE_T)


def _inner(side):
    return geo.norm((-side * 0.55, -1.0, 0.0))


FACE = E.Face(_eye_at, lambda q, side: COL.project(q), _inner, EYE_SIZE, lambda p: {"Body": 1.0}, scale=S,
              eye_turn=(0.22, 0.04), parent="Body", iris=0.62, pupil=0.17, pupil_aspect=2.8, gaze=(0.05, -0.25),
              lid_rest=(0.30, 0.16), lid_tilt=(14.0, 4.0), eye_aspect=1.08, eye_round=0.55, eye_slant=4.0,
              sparkle=1, eye_rim=0.07, iris_ring=0.78, brow_half=(0.46, 0.10, 0.09), brow_lift=-0.02,
              brow_tilt=4.0, brow_sink=0.06, brow_curve=0.0, brow_end=0.10, brow_taper=0.75, brow_tufts=0,
              brow_cock=(10.0, 0.03), brow_cock_side="R")


def build(mb):
    _crown(mb)
    _arms(mb)
    _tentacles(mb)
    _beak(mb)
    _reef(mb)
    FACE.build(mb)
    geo.scale_mesh(mb, S)


# ---------------------------------------------------------------- rig

def _bones():
    out = [
        dict(name="Root", head=(0, 0, 0), tail=(0, -0.6, 0)),
        dict(name="Body", head=(0, -0.2, -0.9), tail=(0, -0.2, 0.6), parent="Root"),
        dict(name="Mantle", head=(0, 0.05, 0.6), tail=(0, 1.18, 3.0), parent="Body"),
        dict(name="Beak", head=(0, -0.16, -0.84), tail=(0, -0.16, -1.1), parent="Body"),
    ]
    out += FACE.bones()
    for name in ARM_NAMES:
        out += E.chain_bones(arm_bones(name), ARMS[name][0], ARM_MARKS, "Body")
    for side in (1, -1):
        out += E.chain_bones(tent_bones(side), TENTS[side][0], TENT_MARKS, "Body")
    return out


BONES = E.scale_bones(_bones(), S)

# ---------------------------------------------------------------- poses


def arm_lift(name, degs):
    """Raise an arm (negative lowers it): degs per bone, root first, about the horizontal square to it."""
    axis = geo.cross(_dir(ARM_ANGLE[name]), (0.0, 0.0, 1.0))
    return {b: {"axes": [(axis, d)]} for b, d in zip(arm_bones(name), degs)}


def arm_sweep(name, degs):
    """Swing an arm round the vertical: degs per bone, positive anticlockwise seen from above."""
    return {b: {"axes": [((0.0, 0.0, 1.0), d)]} for b, d in zip(arm_bones(name), degs)}


def tent_pose(side, degs):
    """Swing a tentacle forward (positive) or back about the axis across its rise."""
    axis = (1.0, 0.0, 0.0)
    return {b: {"axes": [(axis, -d)]} for b, d in zip(tent_bones(side), degs)}


def many(*poses):
    return pose(*poses)


RAISE_FRONT = many(arm_lift("L2", (12, 16, 18, 10)), arm_lift("R2", (14, 14, 20, 12)),
                   arm_sweep("L1", (6, 6, 4, 0)), arm_sweep("R1", (-6, -6, -4, 0)))
WAVE = many(*[arm_sweep(n, (6, 8, 10, 12) if k % 2 else (-6, -8, -10, -12)) for k, n in enumerate(ARM_NAMES)])
GRAB = many(*[arm_lift(n, (10, 22, 30, 34)) for n in ARM_NAMES])
STRIKE = many(tent_pose(1, (24, 18, -14, -20, -10)), tent_pose(-1, (24, 18, -14, -20, -10)))


def at(x, y, z):
    return (x * S, y * S, z * S)


def cam(distance, height):
    return dict(distance=distance * S, height=height * S)


CAMERA = dict(distance=15.0 * S, height=4.0 * S, target=at(0, 0, 0.2), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=15.5 * S, height=6.5 * S, target=at(0, 0.3, 0.0))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 0)}),
    ("REST 3/4", {"Root": (0, 0, 35)}),
    ("FROM ABOVE", {"Root": (70, 0, 0)}),
    ("FRONT ARMS RAISED", pose({"Root": (0, 0, 25)}, RAISE_FRONT)),
    ("ARMS WAVE", pose({"Root": (0, 0, 25)}, WAVE)),
    ("ARMS GRAB", pose({"Root": (0, 0, 25)}, GRAB)),
    ("TENTACLES STRIKE", pose({"Root": (0, 0, 60)}, STRIKE)),
    ("MANTLE SWAY", pose({"Root": (0, 0, 70)}, {"Mantle": (-12, 0, 8)})),
    ("BEAK OPEN, FROM BELOW", pose({"Root": (-80, 0, 0)}, {"Beak": (30, 0, 0)}, GRAB)),
]
HERO = dict(pose=pose({"Root": (0, 0, 24)}, RAISE_FRONT), focus=at(0, -0.3, 0.3), camera=cam(14.5, 5.0),
            phone_px=(96, 48))
FOLLOW = dict(pose={"Root": (0, 0, 180)}, focus=at(0, 0.0, 0.0), camera=cam(13.0, 7.0))
EXPRESSIONS = FACE.expressions(focus=at(0, -0.95, 0.16), camera=cam(4.4, 0.6), base_pose={"Root": (0, 0, 12)})
DETAILS = [
    dict(label="FACE", pose={"Root": (0, 0, 10)}, focus=at(0, -0.9, 0.3), camera=cam(5.0, 1.4)),
    dict(label="EYE", pose={"Root": (0, 0, 40)}, focus=at(0.6, -0.85, 0.1), camera=cam(1.9, 0.2)),
    dict(label="ISLAND ON ITS BACK", pose={"Root": (0, 0, 160)}, focus=at(0, 1.0, 2.0), camera=cam(4.6, 2.8)),
    dict(label="ARM TIP SUCKERS", pose={"Root": (0, 0, 22)}, focus=at(1.9, -3.4, -0.5), camera=cam(2.6, 0.6)),
    dict(label="TENTACLE CLUB", pose={"Root": (0, 0, 40)}, focus=at(-1.0, -1.9, 1.3), camera=cam(3.2, 0.7)),
    dict(label="BEAK FROM BELOW", pose=pose({"Root": (-80, 0, 0)}, {"Beak": (24, 0, 0)}, GRAB),
         focus=at(0, -0.2, -0.95), camera=cam(2.6, 0.0)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'squid',
 'palette': {'bone': (201, 163, 91), 'bone_dark': (169, 121, 63)},
 'view': {'turn': (22, 0, 30), 'back': (22, 0, -60), 'height': 0.2}}
