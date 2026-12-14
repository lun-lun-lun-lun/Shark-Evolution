"""Big sub, "The Iron Leviathan": the boss sub fought at SPL and H; prey from MG.

PERSONALITY = "The Iron Leviathan: looming, brutish and unstoppable, a black wall with one burning eye"

Built overnight (2026-10-31) from the user's list, as an original design of a generic nuclear-style
missile sub: no real class or boat, no navy markings, no hull numbers, no lettering. Its face is made of
its real parts:

- **Eye:** a big sonar lens on the blunt bow, glowing amber round a hot core, under a heavy V of a steel
  brow: one burning, glaring eye.
- **Teeth:** a row of steel torpedo doors round the lower bow on each side, under the eye like a clenched
  grille of teeth.
- **Bulk:** a long, thick black hull (8 times as long as it's wide, where a real one is 13), its
  back raised in a hump over the missile deck, and a towering sail (22 studs above the deck) with swept
  diving planes. Square, heavy and looming from every side.
- **Missiles:** a row of seven hatch lids down the hump, each on its own bone (Hatch1-7). Two are built
  open, swung up on their hinges, with white missiles and black noses rising out of the dark tubes.
- **Tail:** cruciform stern planes (Rudder, SternPlanes) and a huge seven-blade brass propeller with
  scimitar blades, almost as wide as the hull (Prop).
- **Crew:** three stand-ins on the bridge atop the sail behind a rail (one pointing ahead, one with
  binoculars, one waving), 5.2 studs tall beside 230 studs of sub. Masts behind them.
- **Paint:** black rubber anechoic tiles with a red waterline band along both sides, and rows of dark
  flood holes along the casing fore and aft like gill slits.

Surfaces (MATERIALS): rubber tiles on the hull, sail and fins, a painted red band, steel brow, rails
and masts, brass propeller, glass eye. Glow: the eye.

Macro studs (brief, "Macro studs for giants past XXL"): K below, tuned with estimate.py so studs stay
as small as the 10,000-triangle boss budget allows. Size: 230 studs long, 28 wide (40 across the stern
planes), 52 tall from the keel to the masts. Boss class. Axes: it faces -Y, +Z is up, its left side is
+X, 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import c_subs as kit  # noqa: E402
from studkit import geo, paint, standin  # noqa: E402

NAME = "big-sub"
OBJECT_NAME = "BigSub"
CLASS = "boss"
TEXTURE_SIZE = 1024
SEED = 83

K = 1.5                                   # macro studs: see the brief
TILE = (3.4 * K / 1.4) * 3  # retopo (2026-10-31): one shared tile 3 times as wide, not 3 variants, so plates are cut 3 times less often; studs keep their size
STUD_TILES = dict(size=TILE, parts=["hull", "band"], variants=1, seed=83, ngons=True)

PALETTE = {
    "hull": (34, 36, 42),          # black rubber anechoic tiles
    "band": (178, 38, 34),         # the red waterline band
    "fin_edge": (30, 32, 38),
    "deck": (46, 48, 56),          # the bridge deck atop the sail
    "brow": (66, 70, 80),          # the steel brow over the eye
    "rim": (92, 96, 108),
    "eye": (255, 146, 36),         # the burning amber sonar eye
    "pupil": (255, 232, 150),
    "door": (88, 92, 104),         # torpedo doors: a grille of teeth
    "hole": (8, 8, 10),            # flood holes
    "hatch": (52, 54, 62),
    "tube_dark": (12, 12, 14),
    "missile_white": (236, 238, 240),
    "missile_nose": (28, 30, 36),
    "prop": (200, 150, 64),        # bronze-brass
    "hub": (62, 64, 72),
    "rail": (118, 122, 132),
}
PALETTE_PARTS = [p for p in PALETTE if p not in ("hull", "band")]
GLOW_PARTS = ["eye", "pupil"]
GLOW_STRENGTH = 0.7

MATERIALS = {"hull": "rubber", "band": "paint", "fin_edge": "rubber", "deck": "rubber", "brow": "steel",
             "rim": "steel", "eye": "glass", "pupil": "glass", "door": "paint", "hole": "matte", "hatch": "rubber",
             "tube_dark": "matte", "missile_white": "paint", "missile_nose": "gloss", "prop": "brass",
             "hub": "steel", "rail": "steel"}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = paint.scale_stamps({
    "hull": dict(field=dict(_FIELD, chance=1.0), alpha=(0.8, 1.0), variation=0.09),
    "band": dict(field=dict(_FIELD, chance=1.0), alpha=(0.6, 0.9)),
}, K)
SHADE = paint.scale_shade(K)

HULL = {"Hull": 1.0}
PHASE, POWER = 0.5, 2.2

KEY = [  # a blunt, domed bow, a long midbody with a raised missile hump, a long conical stern
    dict(y=-114.2, w=7.0, h=6.8, zc=-0.4),
    dict(y=-112.4, w=9.9, h=9.7, zc=-0.3),
    dict(y=-109.0, w=12.3, h=12.1, zc=-0.15),
    dict(y=-103.5, w=13.6, h=13.5, zc=-0.05),
    dict(y=-96.0, w=14.0, h=14.0, zc=0.0),
    dict(y=-28.0, w=14.0, h=14.0, zc=0.0),
    dict(y=-20.0, w=14.0, h=16.5, zc=2.5),
    dict(y=-15.0, w=14.0, h=17.6, zc=3.6),
    dict(y=41.0, w=14.0, h=17.6, zc=3.6),
    dict(y=48.0, w=14.0, h=15.2, zc=1.2),
    dict(y=55.0, w=13.8, h=13.8, zc=0.0),
    dict(y=75.0, w=12.4, h=12.4, zc=0.0),
    dict(y=90.0, w=9.0, h=9.0, zc=0.0),
    dict(y=100.0, w=5.8, h=5.8, zc=0.0),
    dict(y=106.0, w=3.4, h=3.4, zc=0.0),
]
HUMP_TOP = 21.1
SAIL_Y, SAIL_FRONT, SAIL_BACK, SAIL_W = -44.0, 14.5, 16.5, 3.9
SAIL_BASE, SAIL_TOP = 11.0, 44.0  # 30 studs above the deck: towering
HATCH_YS = [-12.0, -4.0, 4.0, 12.0, 20.0, 28.0, 36.0]
HATCH_R = 2.8
OPEN = {2: 1, 5: -1}  # hatch number: which way it swung open (+X or -X)
PROP_Y = 109.0


def _hull(mb):
    sides = kit.sides_for(KEY, TILE, phase=PHASE, power=POWER, minimum=24)
    st = kit.refine(KEY, sides, TILE, phase=PHASE, power=POWER)

    def part(i, j, pts):
        if j == -1:
            return "rim" if i == 0 else "hub"  # the flat bow face carries the eye
        a = kit.facet_angle(j, sides, PHASE)
        return "band" if (17.0 < a < 31.0 or 149.0 < a < 163.0) else "hull"

    rings, _ = kit.revolve(mb, st, sides, HULL, part, phase=PHASE, power=POWER, caps=(True, True), name="hull")
    return rings, [s["y"] for s in st], sides


def _oval(z, hl_front, hl_back, hw, n, y0):
    """A streamlined ring in the XY plane at height z: round at the front, longer at the back."""
    pts = []
    for k in range(n):
        t = 2.0 * math.pi * (k + 0.5) / n
        c, s = math.cos(t), math.sin(t)
        e = 2.0 / 2.6
        x = hw * math.copysign(abs(c) ** e, c)
        y = y0 + (hl_back if s > 0 else hl_front) * math.copysign(abs(s) ** e, s)
        pts.append((x, y, z))
    return pts


def _sail(mb):
    n = 8
    while True:
        r = _oval(SAIL_BASE, SAIL_FRONT, SAIL_BACK, SAIL_W, n, SAIL_Y)
        if max(geo.length(geo.sub(r[k], r[(k + 1) % n])) for k in range(n)) <= TILE or n > 80:
            break
        n += 2
    levels = max(1, math.ceil((SAIL_TOP - SAIL_BASE) / TILE - 1e-6))
    rings = []
    for k in range(levels + 1):
        t = k / levels
        shrink = 1.0 - 0.10 * t
        rings.append(_oval(SAIL_BASE + (SAIL_TOP - SAIL_BASE) * t, SAIL_FRONT * shrink, SAIL_BACK * (1.0 - 0.16 * t),
                           SAIL_W * (1.0 - 0.12 * t), n, SAIL_Y - 1.5 * t))
    geo.loft(mb, rings, lambda p, i: HULL, lambda i, j, pts: "deck" if j == -1 else "hull", caps=(False, True),
             name="sail")
    return rings[-1]


def _bridge(mb, top):
    """A rail round the front of the bridge deck, and masts behind it."""
    z = SAIL_TOP
    front = [p for p in top if p[1] < SAIL_Y - 4.0]
    front.sort(key=lambda p: math.atan2(p[0], -(p[1] - (SAIL_Y - 4.0))))
    # Every other point, and the last once: with an odd count [::2] already ends on it, and a second copy made a
    # zero-length rail segment (retopo, 2026-10-31).
    every = front[::2] + (front[-1:] if (len(front) - 1) % 2 else [])
    rail = [geo.add(geo.lerp(p, (0.0, p[1], z), 0.12), (0.0, 0.0, 1.7)) for p in every]
    geo.limb(mb, rail, [0.16] * len(rail), HULL, "rail", overlap=0.1, name="rail")
    for p in rail[::2]:
        geo.limb(mb, [(p[0], p[1], z - 0.2), p], (0.14, 0.14), HULL, "rail", name="post")
    for x, y, h, r in ((0.0, -40.5, 8.0, 0.55), (0.9, -38.0, 10.5, 0.32), (-0.9, -36.0, 6.5, 0.45)):
        geo.limb(mb, [(x, y, z - 0.5), (x, y, z + h)], (r, r * 0.8), HULL, "rail", name="mast")
    geo.box(mb, (-0.9, -36.0, z + 6.8), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (1.6, 0.35, 0.5), HULL, "rail", name="radar")


def _sail_planes(mb):
    for s in (1, -1):
        plane = [dict(s=0.0, le=(2.8 * s, -55.0, 31.0), te=(2.6 * s, -46.0, 31.2), t=1.10),
                 dict(s=1.0, le=(15.5 * s, -51.0, 30.6), te=(15.5 * s, -46.0, 30.8), t=0.70)]
        geo.fin(mb, plane, lambda p, sp: {"SailPlanes": 1.0}, parts=("hull", "fin_edge"), hint=(0, 0, 1),
                tip_s=0.999, name="sailplane", tile=TILE * 0.75, cut_edges=True)


def _stern(mb):
    for k, bone in ((0, "SternPlanes"), (1, "Rudder"), (2, "SternPlanes"), (3, "Rudder")):
        phi = math.radians(90.0 * k)
        c, s = math.cos(phi), math.sin(phi)
        fin = [dict(s=0.0, le=(7.6 * c, 86.0, 7.6 * s), te=(4.8 * c, 101.0, 4.8 * s), t=1.6),
               dict(s=1.0, le=(19.0 * c, 95.0, 19.0 * s), te=(19.0 * c, 102.5, 19.0 * s), t=0.9)]
        geo.fin(mb, fin, lambda p, sp, b=bone: {b: 1.0}, parts=("hull", "fin_edge"), hint=(-s, 0.0, c),
                tip_s=0.999, name="stern", tile=TILE * 0.75, cut_edges=True)


def _prop(mb):
    hub = [dict(y=104.5, w=3.2, h=3.2, zc=0.0), dict(y=112.0, w=2.3, h=2.3, zc=0.0)]
    rings, _ = kit.revolve(mb, hub, 12, {"Prop": 1.0}, lambda i, j, pts: "hub", caps=(False, False), name="hub")
    kit.cone_tip(mb, rings[-1], (0.0, 115.2, 0.0), {"Prop": 1.0}, "hub", name="hub")
    kit.propeller(mb, (0.0, PROP_Y, 0.0), 7, 13.5, {"Prop": 1.0}, "prop", hub=2.9, root_chord=4.4, mid_chord=6.8,
                  tip_chord=3.6, pitch=32.0, skew=5.0, rake=1.5, thick=1.0, stations=4, name="blade")


def _face(mb, rings, ys):
    """The burning eye under a heavy brow, and the torpedo doors round the lower bow like teeth."""
    kit.lamp(mb, (0.0, -114.6, 0.3), geo.norm((0.0, -1.0, 0.06)), (0.0, 0.0, 1.0), 5.4, 3.0, HULL, "rim", "eye",
             sides=12, lens_scale=0.84, proud=0.25, name="eye")
    c = (0.0, -114.6 - 0.32, 0.3)
    geo.prism(mb, [geo.add(c, (1.8 * math.cos(2 * math.pi * (k + 0.5) / 8), 0.0,
                               1.8 * math.sin(2 * math.pi * (k + 0.5) / 8))) for k in range(8)],
              (0.0, -0.08, 0.0), HULL, "pupil", name="pupil")
    brow = [(-9.6, -108.6, 9.9), (-4.6, -112.3, 8.0), (0.0, -114.6, 6.2), (4.6, -112.3, 8.0), (9.6, -108.6, 9.9)]
    geo.limb(mb, brow, (1.7, 1.85, 2.0, 1.85, 1.7), HULL, "brow", overlap=0.7, name="brow")
    for side in (1, -1):
        def m(poly):
            return [(y, a if side > 0 else 180.0 - a) for y, a in poly]
        for k in range(4):  # four doors a side, round the lower bow, under the eye
            a0 = -6.0 - 15.0 * k
            door = [(-108.4, a0), (-101.8, a0), (-101.8, a0 - 11.0), (-108.4, a0 - 11.0)]
            kit.decal(mb, rings, ys, m(door), "door", HULL, lift=0.12, phase=PHASE)
        for y0 in [-92.0 + 4.2 * k for k in range(7)] + [56.0 + 4.2 * k for k in range(7)]:  # flood holes
            kit.decal(mb, rings, ys, m([(y0, 41.0), (y0 + 2.6, 41.0), (y0 + 2.6, 45.5), (y0, 45.5)]), "hole", HULL,
                      lift=0.12, phase=PHASE)


def _hatch_ring(y, x0=0.0, z=HUMP_TOP + 0.55, r=HATCH_R):
    return [(x0 + r * math.cos(2 * math.pi * (k + 0.5) / 8), y + r * math.sin(2 * math.pi * (k + 0.5) / 8), z)
            for k in range(8)]


def _rotate_y(p, pivot, deg):
    a = math.radians(deg)
    x, z = p[0] - pivot[0], p[2] - pivot[2]
    return (pivot[0] + x * math.cos(a) + z * math.sin(a), p[1], pivot[2] - x * math.sin(a) + z * math.cos(a))


def hinge(n):
    """The hinge point of hatch n (1-7): odd ones hinge on the +X edge, even ones on the -X edge."""
    side = 1.0 if n % 2 else -1.0
    return (side * HATCH_R * 0.96, HATCH_YS[n - 1], HUMP_TOP + 0.3), side


def _hatches(mb, rings, ys):
    for n, y in enumerate(HATCH_YS, start=1):
        bone = {"Hatch%d" % n: 1.0}
        # the tube's dark mouth under the lid
        kit.decal(mb, rings, ys, [(y + HATCH_R * 0.92 * math.sin(t), 90.0 + 7.4 * math.cos(t))
                                  for t in [2 * math.pi * (k + 0.5) / 8 for k in range(8)]], "tube_dark", HULL,
                  lift=0.10, phase=PHASE)
        base = _hatch_ring(y, z=HUMP_TOP - 0.45)
        piv, side = hinge(n)
        angle = 0.0
        if n in OPEN:
            angle = side * 112.0  # swung up and over on its hinge
            kit.spike(mb, (0.0, y, HUMP_TOP - 1.0), (0.0, 0.0, 1.0), 6.4, (2.05, 2.05, 2.05, 1.95), 10, HULL,
                      "missile_white", tip_part="missile_nose", name="missile")
        lid = [_rotate_y(p, piv, angle) for p in base]
        up = _rotate_y(geo.add(piv, (0.0, 0.0, 1.0)), piv, angle)
        geo.prism(mb, lid, geo.sub(up, piv), bone, "hatch", name="hatch")


def build(mb):
    rings, ys, _ = _hull(mb)
    top = _sail(mb)
    _bridge(mb, top)
    _sail_planes(mb)
    _stern(mb)
    _prop(mb)
    _face(mb, rings, ys)
    _hatches(mb, rings, ys)


def preview(mb):
    z = SAIL_TOP
    standin.figure(mb, (0.0, -55.5, z), pose="point", bone="Hull", limbs=dict(head=(0, -6)))
    standin.figure(mb, (-0.7, -51.0, z), pose="stand", yaw=14, bone="Hull", limbs=dict(head=(0, -10)))
    standin.figure(mb, (0.8, -46.5, z), pose="wave", yaw=-30, bone="Hull")


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -10.0, 0)),
    dict(name="Hull", head=(0, 40.0, 0), tail=(0, -60.0, 0), parent="Root"),
    dict(name="SailPlanes", head=(0, -48.5, 31.0), tail=(0, -55.0, 31.0), parent="Hull"),
    dict(name="SternPlanes", head=(0, 96.0, 0), tail=(0, 88.0, 0), parent="Hull"),
    dict(name="Rudder", head=(0, 96.0, 0), tail=(0, 96.0, 8.0), parent="Hull"),
    dict(name="Prop", head=(0, PROP_Y, 0), tail=(0, PROP_Y + 6.0, 0), parent="Hull"),
] + [dict(name="Hatch%d" % n, head=hinge(n)[0], tail=geo.add(hinge(n)[0], (0.0, -2.0, 0.0)), parent="Hull")
     for n in range(1, 8)]


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


def hatches(open_all=False):
    """Open every lid (the built-open ones stay open), or close the two built open."""
    out = {}
    for n in range(1, 8):
        side = hinge(n)[1]
        if open_all and n not in OPEN:
            out["Hatch%d" % n] = (0, side * 112.0, 0)
        if not open_all and n in OPEN:
            out["Hatch%d" % n] = (0, -side * 112.0, 0)
    return out


def spin(deg):
    return {"Prop": (0, deg, 0)}


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=420.0, height=60.0, target=(0, 0, 4.0), lens=50, size=(800, 560), sun=3.4, ambient=0.9)
POSE_CAMERA = dict(distance=380.0, height=90.0, target=(0, -5.0, 6.0))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 35)}),
    ("ALL HATCHES OPEN", pose({"Root": (0, 0, 35)}, hatches(True))),
    ("HATCHES SHUT", pose({"Root": (0, 0, 35)}, hatches(False))),
    ("DIVE", pose({"Root": (12, 0, 30)}, {"SailPlanes": (14, 0, 0), "SternPlanes": (14, 0, 0)}, spin(25))),
]
DETAILS = [
    dict(label="THE EYE", pose={"Root": (0, 0, 22)}, focus=(0, -113.0, 1.0), camera=dict(distance=46.0, height=6.0)),
    dict(label="HEAD ON", pose={}, focus=(0, -100.0, 4.0), camera=dict(distance=130.0, height=10.0)),
    dict(label="BRIDGE AND CREW", pose={"Root": (0, 0, 40)}, focus=(0, -50.0, 45.0), camera=dict(distance=36.0, height=8.0)),
    dict(label="MISSILE HATCHES", pose={"Root": (0, 0, 60)}, focus=(0, 10.0, 21.0), camera=dict(distance=70.0, height=30.0)),
    dict(label="PROPELLER", pose={"Root": (0, 0, 150)}, focus=(0, 106.0, 0), camera=dict(distance=70.0, height=10.0)),
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 0.0, 8.0), camera=dict(distance=320.0, height=4.0)),
    dict(label="TOP", pose={}, focus=(0, 0.0, 0), camera=dict(distance=2.0, height=330.0)),
    dict(label="TILES AND BAND", pose={"Root": (0, 0, -70)}, focus=(12.0, -70.0, 6.0), camera=dict(distance=30.0, height=5.0)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0.0, 8.0), camera=dict(distance=320.0, height=0.3)),
]
HERO = dict(pose=pose({"Root": (-6, 0, 24)}, spin(10)), focus=(0, -62.0, 6.0), camera=dict(distance=185.0, height=-26.0),
            phone_px=(96, 48))
FOLLOW = dict(pose={"Root": (0, 0, 180)}, focus=(0, 0, 10.0), camera=dict(distance=300.0, height=90.0))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'sub', 'frames': 16, 'bulkheads': (0.2, 0.4, 0.6, 0.8)}
