"""Attack sub, "The Hunter-Killer": a two-seat combat sub that hunts XL and XXL sharks with torpedoes;
prey from SP.

PERSONALITY = "The Hunter-Killer: cold, patient and predatory, a shark built by people"

Built overnight (2026-10-31) from the user's list, as an original design of a generic combat mini-sub:
no real sub or film sub, no navy markings, no lettering. Its face is made of its real parts:

- **Eyes:** two slit lights glowing red low on the nose's flanks, slanted down to the front in dark
  sockets: narrowed, unblinking eyes. They're the only warm colour on it.
- **Signature:** the outline of a hunter: a long, low, flat hull with sharp chines down its sides, a
  blade of a nose, a swept dorsal fin like a shark's and swept manta wings, so from above and from the
  side it reads as a predator, not a tube.
- **Crew:** a narrow, dark-tinted canopy (GLASS_PARTS) over two seats in tandem; the pilot and the
  gunner (stand-ins in the pilot pose) sit low, heads showing.
- **Weapons:** two torpedo tubes along its lower flanks like blisters, their dark mouths ringed in
  steel.
- **Tail:** four swept fins in an X carry a pump-jet shroud, and a nine-blade steel rotor spins inside
  it (Prop bone). Small swept bow planes pitch on BowPlanes.

Surfaces (MATERIALS): dark graphite rubber anechoic tiles over the hull and fins, with a lighter belly
(the tiles are shared stud tiles: plates cut to tile size, each tile a shade of its own, so the hull
reads as tiled), smoked glass, steel tube rims and rotor, rubber shroud, glass slit lights. Glow: the
eyes.

Size: 41 studs long, 13 across the wings, 7 tall to the dorsal's tip. Vehicle class. Axes: it faces
-Y, +Z is up, its left side is +X, 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import c_subs as kit  # noqa: E402
from studkit import geo, standin  # noqa: E402

NAME = "attack-sub"
OBJECT_NAME = "AttackSub"
CLASS = "vehicle"
TEXTURE_SIZE = 512
SEED = 79

TILE = 2.2
FIN_CUT = TILE * 0.72  # swept fins make skewed plates: cut them finer than a tile so none outgrows one
STUD_TILES = dict(size=TILE, parts=["hull", "belly", "tube"], variants=3, seed=79, ngons=True)

PALETTE = {
    "hull": (58, 62, 72),          # graphite anechoic tiles
    "fin_edge": (52, 56, 66),      # the fins' thin tip caps: flat, so they stretch no tile
    "belly": (86, 90, 102),
    "tube": (70, 74, 84),
    "canopy": (70, 80, 94),
    "slit": (255, 44, 36),         # narrowed red eyes
    "socket": (16, 16, 22),
    "tube_mouth": (14, 14, 18),
    "rim": (128, 134, 146),
    "shroud": (48, 52, 60),
    "prop": (120, 126, 138),
    "hub": (66, 70, 80),
}
PALETTE_PARTS = ["fin_edge", "canopy", "slit", "socket", "tube_mouth", "rim", "shroud", "prop", "hub"]
GLASS_PARTS = {"canopy": dict(rgb=(64, 74, 90), opacity=0.42)}
GLOW_PARTS = ["slit"]
GLOW_STRENGTH = 0.8

MATERIALS = {"hull": "rubber", "fin_edge": "rubber", "belly": "rubber", "tube": "paint", "canopy": "glass", "slit": "glass",
             "socket": "rubber", "tube_mouth": "matte", "rim": "steel", "shroud": "rubber", "prop": "steel",
             "hub": "steel"}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = {
    "hull": dict(field=dict(_FIELD, chance=1.0), alpha=(0.75, 1.0), variation=0.10),
    "belly": dict(field=dict(_FIELD, fill=(0.3, 0.8), chance=1.0), alpha=(0.6, 0.9), variation=0.08),
    "tube": dict(field=dict(_FIELD, chance=1.0), alpha=(0.7, 0.95)),
}

HULL = {"Hull": 1.0}
PHASE, POWER = 0.0, 1.7  # ridges on the spine, keel and chines; a lens-shaped section

KEY = [
    dict(y=-19.6, w=0.90, h=0.42, zc=-0.15),
    dict(y=-17.0, w=2.05, h=0.98, zc=-0.05),
    dict(y=-13.0, w=3.10, h=1.55, zc=0.04),
    dict(y=-8.0, w=3.70, h=1.95, zc=0.08),
    dict(y=-2.0, w=3.80, h=2.05, zc=0.10),
    dict(y=5.0, w=3.40, h=1.90, zc=0.12),
    dict(y=10.0, w=2.50, h=1.50, zc=0.15),
    dict(y=14.0, w=1.55, h=1.05, zc=0.18),
    dict(y=16.4, w=1.05, h=0.80, zc=0.20),
]
NOSE = (0.0, -21.3, -0.12)
SEATS = [(0.0, -9.2, -1.14), (0.0, -5.4, -1.14)]  # pilot, gunner: seat tops under the hips, sunk low
PROP_Y = 17.6


def _hull(mb):
    sides = kit.sides_for(KEY, TILE, phase=PHASE, power=POWER, minimum=16)
    st = kit.refine(KEY, sides, TILE, phase=PHASE, power=POWER)

    def part(i, j, pts):
        if j == -1:
            return "hub"
        a = kit.facet_angle(j, sides, PHASE)
        return "belly" if 215.0 < a < 325.0 else "hull"

    rings, _ = kit.revolve(mb, st, sides, HULL, part, phase=PHASE, power=POWER, caps=(False, True), name="hull")
    kit.cone_tip(mb, rings[0], NOSE, HULL, "hull", name="nose")
    return rings, [s["y"] for s in st], sides


def _eyes(mb, rings, ys):
    """Slanted slit lights in dark sockets, low on the nose: narrowed, unblinking eyes."""
    socket = [(-17.60, 4.0), (-14.70, 13.0), (-14.40, 33.0), (-17.40, 19.0)]
    slit = [(-17.25, 8.0), (-15.00, 17.0), (-14.85, 27.0), (-17.10, 15.0)]
    for side in (1, -1):
        def m(poly):
            return [(y, a if side > 0 else 180.0 - a) for y, a in poly]
        kit.decal(mb, rings, ys, m(socket), "socket", HULL, lift=0.03, phase=PHASE)
        kit.decal(mb, rings, ys, m(slit), "slit", HULL, lift=0.05, phase=PHASE)


def _canopy(mb):
    st = [dict(y=y, w=w, h=h, zc=1.74) for y, w, h in (
        (-12.3, 0.30, 0.22), (-11.3, 1.00, 0.84), (-9.4, 1.50, 1.42), (-7.0, 1.64, 1.52), (-4.6, 1.54, 1.42),
        (-2.9, 1.06, 0.90), (-2.0, 0.34, 0.26))]
    rings, _ = kit.revolve(mb, st, 12, HULL, lambda i, j, pts: "canopy", caps=(False, False), name="canopy")
    kit.cone_tip(mb, rings[0], (0.0, -12.75, 1.74), HULL, "canopy", name="canopy")
    kit.cone_tip(mb, rings[-1], (0.0, -1.6, 1.74), HULL, "canopy", name="canopy")


def _tubes(mb):
    for s in (1, -1):
        st = [dict(y=y, w=r, h=r, zc=-1.0, x0=3.0 * s) for y, r in ((-12.2, 0.74), (-0.8, 0.74), (0.6, 0.40))]
        st = kit.refine(st, 10, TILE)
        kit.revolve(mb, st, 10, HULL, lambda i, j, pts: "tube_mouth" if j == -1 and i == 0 else "tube",
                    caps=(True, False), name="tube")
        kit.duct(mb, (3.0 * s, -12.1, -1.0), 0.58, 0.86, 0.34, 10, HULL, "rim", name="rim")


def _fins(mb):
    dorsal = [dict(s=0.0, le=(0.0, -1.0, 1.70), te=(0.0, 6.2, 1.55), t=0.42),
              dict(s=0.55, le=(0.0, 3.4, 3.70), te=(0.0, 7.4, 3.45), t=0.32),
              dict(s=1.0, le=(0.0, 6.6, 5.00), te=(0.0, 8.2, 4.92), t=0.22)]
    geo.fin(mb, dorsal, lambda p, sp: HULL, parts=("hull", "fin_edge"), hint=(1, 0, 0), tip_s=0.999, name="dorsal",
            tile=FIN_CUT, cut_edges=True)
    for s in (1, -1):
        wing = [dict(s=0.0, le=(3.30 * s, -4.2, 0.05), te=(2.90 * s, 6.2, 0.12), t=0.40),
                dict(s=0.6, le=(5.20 * s, 1.6, -0.30), te=(5.00 * s, 7.0, -0.22), t=0.28),
                dict(s=1.0, le=(6.50 * s, 5.0, -0.55), te=(6.50 * s, 7.4, -0.50), t=0.18)]
        geo.fin(mb, kit.mirror_x(wing, 1), lambda p, sp: HULL, parts=("hull", "fin_edge"), hint=(0, 0, 1), tip_s=0.999,
                name="wing", tile=FIN_CUT, cut_edges=True)
        bow = [dict(s=0.0, le=(2.10 * s, -12.4, 0.10), te=(2.35 * s, -9.6, 0.12), t=0.26),
               dict(s=1.0, le=(4.10 * s, -10.4, 0.00), te=(4.10 * s, -9.2, 0.02), t=0.14)]
        geo.fin(mb, bow, lambda p, sp: {"BowPlanes": 1.0}, parts=("hull", "fin_edge"), hint=(0, 0, 1), tip_s=0.999,
                name="bow", tile=FIN_CUT, cut_edges=True)
    for k in range(4):  # an X of swept stern fins, carrying the shroud
        phi = math.radians(45.0 + 90.0 * k)
        c, s_ = math.cos(phi), math.sin(phi)
        fin = [dict(s=0.0, le=(1.0 * c, 10.4, 0.15 + 1.0 * s_), te=(0.75 * c, 15.9, 0.18 + 0.75 * s_), t=0.30),
               dict(s=1.0, le=(3.0 * c, 13.8, 0.15 + 3.0 * s_), te=(3.0 * c, 16.6, 0.18 + 3.0 * s_), t=0.18)]
        geo.fin(mb, fin, lambda p, sp: HULL, parts=("hull", "fin_edge"), hint=(-s_, 0.0, c), tip_s=0.999, name="stern",
                tile=FIN_CUT, cut_edges=True)


def _tail(mb):
    kit.duct(mb, (0.0, 17.3, 0.18), 1.68, 2.08, 3.4, 16, HULL, "shroud", flare=0.12, name="shroud")
    hub = [dict(y=16.0, w=1.0, h=0.78, zc=0.18), dict(y=18.5, w=0.55, h=0.50, zc=0.18)]
    rings, _ = kit.revolve(mb, hub, 10, HULL, lambda i, j, pts: "hub", caps=(False, False), name="hub")
    kit.cone_tip(mb, rings[-1], (0.0, 19.6, 0.18), HULL, "hub", name="hub")
    kit.propeller(mb, (0.0, PROP_Y, 0.18), 9, 1.62, {"Prop": 1.0}, "prop", hub=0.82, root_chord=0.62,
                  mid_chord=0.66, tip_chord=0.5, pitch=42.0, skew=0.30, thick=0.10, section="diamond", name="blade")


def build(mb):
    rings, ys, _ = _hull(mb)
    _eyes(mb, rings, ys)
    _canopy(mb)
    _tubes(mb)
    _fins(mb)
    _tail(mb)


def preview(mb):
    arms = dict(right_arm=(4, -4), left_arm=(4, -4))  # hands down on the side sticks, inside the hull
    standin.figure(mb, SEATS[0], pose="pilot", bone="Hull", limbs=dict(arms, head=(0, 6)))
    standin.figure(mb, SEATS[1], pose="pilot", bone="Hull", limbs=dict(arms, head=(-12, 0)))


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -2.0, 0)),
    dict(name="Hull", head=(0, 4.0, 0.1), tail=(0, -6.0, 0.1), parent="Root"),
    dict(name="BowPlanes", head=(0, -10.6, 0.1), tail=(0, -12.0, 0.1), parent="Hull"),
    dict(name="Prop", head=(0, PROP_Y, 0.18), tail=(0, PROP_Y + 1.5, 0.18), parent="Hull"),
]


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


def dive(deg):
    return {"BowPlanes": (deg, 0, 0)}


def spin(deg):
    return {"Prop": (0, deg, 0)}


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=80.0, height=8.0, target=(0, 0, 0.5), lens=50, size=(800, 560), sun=3.4, ambient=0.9)
POSE_CAMERA = dict(distance=70.0, height=14.0, target=(0, -1.0, 0.5))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 35)}),
    ("STALKING", pose({"Root": (8, 0, 25)}, dive(14))),
    ("BANKING TURN", pose({"Root": (0, -24, 50)}, spin(30))),
    ("FROM BELOW", {"Root": (-40, 0, 30)}),
]
DETAILS = [
    dict(label="SLIT EYES", pose={"Root": (0, 0, 26)}, focus=(0, -15.0, 0.4), camera=dict(distance=13.0, height=1.5)),
    dict(label="HEAD ON", pose={}, focus=(0, -12.0, 0.5), camera=dict(distance=26.0, height=2.0)),
    dict(label="CANOPY AND CREW", pose={"Root": (0, 0, 60)}, focus=(0, -7.0, 2.0), camera=dict(distance=14.0, height=5.0)),
    dict(label="TORPEDO TUBES", pose={}, focus=(3.0, -12.2, -1.0), camera=dict(distance=9.0, height=0.4)),
    dict(label="SHROUD AND ROTOR", pose={"Root": (0, 0, 150)}, focus=(0, 17.5, 0.2), camera=dict(distance=12.0, height=2.0)),
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, -0.5, 1.0), camera=dict(distance=62.0, height=1.0)),
    dict(label="TOP", pose={}, focus=(0, -0.5, 0), camera=dict(distance=1.0, height=62.0)),
    dict(label="TILES", pose={"Root": (0, 0, -60)}, focus=(2.0, 0.0, 1.5), camera=dict(distance=9.0, height=3.0)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, -0.5, 1.0), camera=dict(distance=62.0, height=0.3)),
]
HERO = dict(pose=pose({"Root": (-4, 0, 34)}, dive(-6), spin(15)), focus=(0, -5.5, 0.8),
            camera=dict(distance=42.0, height=9.0), phone_px=(96, 48))
FOLLOW = dict(pose={"Root": (0, 0, 180)}, focus=(0, 0, 1.0), camera=dict(distance=55.0, height=18.0))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'sub', 'frames': 12}
