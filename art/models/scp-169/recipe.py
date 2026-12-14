"""SCP-169, "The Leviathan": the ??? tier's colossus, a boss mostly seen in part, in the advanced stud style.

Designed from the words of the SCP Wiki article (https://scp-wiki.wikidot.com/scp-169, "SCP-169 - The
Leviathan", by Unknown Author per the wiki's citation box; CC BY-SA 3.0), never from pictures. The article
says it is "a marine arthropod of enormous size", that an archipelago of islands is "protrusions of rock-like
plates covering an enormous organic mass", that it drifts, seemingly dormant, "breathing" every three months
with tremors that shift its terrain, and that a deep, ultra-low sound comes from its "head". It never
describes an eye, a face, legs or colours, so those are ours.

The design (overnight, 2026-10-31):
- Archetype: The Sleeping Continent (sage). A dormant, ancient, unbothered giant: heavy rock lids over
  sleepy amber eyes, level stony brows, mouthparts shut. It isn't a villain, so its eyes keep white sclera
  and one glint.
- Signature: its back is an island chain. Each body segment is a rock-like plate, and every plate carries a
  craggy peak along the spine with smaller crags on its flanks, mossy on top, a few blocky trees at true
  size: from above the water, a ridged range of rocky islands. Between the plates the organic mass shows in
  dark rose grooves; under the water its plates are dark and wet.
- Shape: a trilobite's three-lobed back on an isopod's long oval, 2,000 studs from the rounded head shield
  to the tail fan (Roblox's part cap is 2,048), floating with its back just above the waterline (z = 0) so
  only the peaks, the plates' crests and its eyes break the surface. Pushed: the peaks rise highest in the
  middle like a mountain range; the eyes sit on raised mounds on top of the head shield so they watch from
  just above the water (a trilobite's eye lobes, exaggerated). Toned down: its legs, tucked underneath,
  thin antennae trailing back along its sides, and a small tail fan.
- Surfaces: dry rock (stone) above the water and wet rock (wet) below; moss (matte) on the peaks; wet,
  slick flesh in the grooves (slime); a shell-like underside; glossy eyes; wooden trunks.

Size: 2,000 studs long (y), about 1,250 wide across its antennae, 600 tall from its feet to its peaks.
Macro studs K = 18 (the overnight brief's boss rule, length / 110), 2.2 studs wide.
Axes as in every recipe: the head faces -Y, +Z is up, 1 unit = 1 stud. The origin sits on the waterline.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import h_scp as H  # noqa: E402
from studkit import body, geo, paint, standin  # noqa: E402
from studkit import weights as W  # noqa: E402


NAME = "scp-169"
OBJECT_NAME = "SCP169"
PERSONALITY = ("The Sleeping Continent (sage): dormant and ancient, heavy rock lids over sleepy amber eyes "
               "watching from just above the water, level stony brows, its mouthparts shut; its back an island chain")
CLASS = "boss"
TEXTURE_SIZE = 1024
SEED = 169
K = 18.0  # macro studs: see the overnight brief
TILE = (80.0) * 1.75  # retopo (2026-10-31): one shared tile 1.75 times as wide, not 3 variants, so plates are cut 1.75 times less often; studs keep their size
STUD_TILES = dict(size=TILE, parts=["crust", "crust_wet", "margin", "belly", "rock", "moss"], variants=1,
                  seed=SEED, ngons=True)
WATER = 0.0  # the sea's surface

PALETTE = {
    "crust": (164, 154, 138),     # dry rock-like plates above the water
    "crust_wet": (84, 96, 94),    # the same plates below the water, wet and dark
    "margin": (70, 78, 80),       # the plates' flared margins, always under water
    "belly": (160, 138, 126),     # the underside, a pale shell
    "rock": (150, 141, 128),      # the crags: islands
    "moss": (104, 146, 72),       # green island tops
    "rim": (58, 52, 52),          # the plates' back edges, a dark step
    "flesh": (158, 82, 98),       # the organic mass between the plates
    "leg": (104, 98, 98),
    "leg_tip": (56, 52, 58),
    "antenna": (112, 104, 100),
    "mandible": (118, 104, 96),
    "mouth": (66, 24, 34),
    "trunk": (112, 82, 56),
    "leaves": (66, 124, 60),
    "eye_white": (246, 242, 230),
    "eye_iris": (226, 150, 44),   # amber: the one warm accent
    "eye_ring": (252, 212, 112),
    "eye_pupil": (26, 20, 18),
    "eye_hi": (255, 253, 246),
    "lid": (138, 128, 116),       # rock lids
    "lash": (52, 46, 42),
    "brow": (124, 114, 102),      # stony brows
}
PALETTE_PARTS = ["rim", "flesh", "leg", "leg_tip", "antenna", "mandible", "mouth", "trunk", "leaves", "eye_white",
                 "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "lid", "lash", "brow"]
MATERIALS = {"crust": "stone", "rock": "stone", "brow": "stone", "lid": "stone", "crust_wet": "wet",
             "margin": "wet", "moss": "matte", "leaves": "matte", "flesh": "slime", "mouth": "slime",
             "belly": "shell", "leg": "shell", "leg_tip": "shell", "antenna": "shell", "mandible": "shell",
             "trunk": "wood", "eye_white": "gloss", "eye_iris": "gloss", "eye_ring": "gloss", "eye_pupil": "gloss",
             "eye_hi": "gloss"}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_SOLID = (0.60, 0.90)
_FAINT = (0.35, 0.60)
STAMPS = paint.scale_stamps({
    "crust": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "rock": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "crust_wet": dict(field=dict(_FIELD, chance=1.0), alpha=(0.65, 0.95)),  # a dark, wet plate: stronger studs
    "margin": dict(field=dict(_FIELD, fill=(0.3, 0.8), chance=1.0), alpha=(0.65, 0.95)),
    "belly": dict(field=dict(_FIELD, fill=(0.2, 0.6), chance=1.0), alpha=_FAINT),
    "moss": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=1.0), alpha=_FAINT),
}, K)
SHADE = paint.scale_shade(K)

# ---------------------------------------------------------------- shape

curve = H.curve
# The head shield's front is a half ellipse from above; the body an isopod's long oval; the tail shield tapers.
_HEAD = [(-1000.0, 40.0), (-992.0, 104.0), (-975.0, 168.0), (-950.0, 228.0), (-915.0, 282.0), (-870.0, 326.0),
         (-820.0, 358.0), (-770.0, 375.0)]
HALF_W = curve(_HEAD + [(-640.0, 398.0), (-440.0, 418.0), (-200.0, 428.0), (40.0, 424.0), (250.0, 408.0),
                        (385.0, 384.0), (475.0, 356.0), (565.0, 326.0), (655.0, 300.0), (740.0, 282.0),
                        (820.0, 246.0), (890.0, 192.0), (945.0, 126.0), (980.0, 70.0), (1000.0, 30.0)])
TOP = curve([(-1000.0, -24.0), (-975.0, 14.0), (-940.0, 44.0), (-880.0, 62.0), (-780.0, 70.0), (-500.0, 74.0),
             (-150.0, 72.0), (200.0, 64.0), (450.0, 48.0), (700.0, 24.0), (880.0, 4.0), (1000.0, -26.0)])
BOTTOM = curve([(-1000.0, -46.0), (-975.0, -96.0), (-930.0, -146.0), (-830.0, -196.0), (-500.0, -222.0),
                (-100.0, -228.0), (300.0, -216.0), (600.0, -184.0), (850.0, -124.0), (1000.0, -62.0)])

# A trilobite's three-lobed back: a raised spine (axial lobe), a furrow, then the flanks (pleurae) sloping
# to a flared margin that turns under to the belly. (x share of the half width, depth share of the height
# below the top), top centre to belly centre.
PROFILE = [(0.06, 0.00), (0.13, 0.03), (0.19, 0.11), (0.27, 0.08), (0.55, 0.20), (0.82, 0.38), (1.00, 0.58),
           (0.95, 0.68), (0.84, 0.70), (0.62, 0.92), (0.18, 1.00)]


def half(st):
    """The half section at a station; shrink pulls it in about its middle (the grooves between plates)."""
    w, top, bottom, s = st["w"], st["top"], st["bottom"], st.get("shrink", 1.0)
    h = top - bottom
    zc = 0.5 * (top + bottom)
    return [(fx * w * s, zc + (top - fz * h - zc) * s) for fx, fz in PROFILE]


def _st(y, shrink=1.0):
    return dict(y=y, w=HALF_W(y), top=TOP(y), bottom=BOTTOM(y), shrink=shrink)


# Body segments and their bones: the head shield, seven thorax plates, the pleon (three short plates on one
# bone) and the tail shield.
SEGS = [("Head", -1000.0, -770.0), ("Seg1", -770.0, -605.0), ("Seg2", -605.0, -440.0), ("Seg3", -440.0, -275.0),
        ("Seg4", -275.0, -110.0), ("Seg5", -110.0, 55.0), ("Seg6", 55.0, 220.0), ("Seg7", 220.0, 385.0),
        ("Pleon", 385.0, 655.0), ("Telson", 655.0, 1000.0)]
BOUNDS = [(-770.0, 0.90), (-605.0, 0.90), (-440.0, 0.90), (-275.0, 0.90), (-110.0, 0.90), (55.0, 0.90),
          (220.0, 0.90), (385.0, 0.90), (475.0, 0.94), (565.0, 0.94), (655.0, 0.90)]
BONE_ORDER = [s[0] for s in SEGS]
JOINTS = [s[2] + 10.0 for s in SEGS[:-1]]  # the groove behind each plate


def _stations():
    out = [_st(y) for y, _w in _HEAD]
    for b, shrink in BOUNDS:
        out += [_st(b + 6.0, shrink), _st(b + 16.0, shrink), _st(b + 28.0, 0.985)]
        nxt = [nb for nb, _s in BOUNDS if nb > b]
        if nxt:
            out.append(_st(nxt[0]))
    out += [_st(y) for y in (740.0, 820.0, 890.0, 945.0, 980.0, 1000.0)]
    return out


KEY_STATIONS = _stations()
BODY = body.Body([s for s in KEY_STATIONS if s.get("shrink", 1.0) >= 0.98], half)


def seg_of(y):
    """The body bone a point at y rides."""
    for name, y0, y1 in SEGS:
        if y < y1 + 10.0:
            return name
    return SEGS[-1][0]


def body_w(p, *_):
    return W.chain(p[1], BONE_ORDER, JOINTS, 12.0)


def top_z_at(x, y):
    """The back's height at (x, y): the upper half of the section, top centre to the margin."""
    hp = half(BODY.params_at(y))
    ax = abs(x)
    if ax <= hp[0][0]:
        return hp[0][1]
    for (x1, z1), (x2, z2) in zip(hp, hp[1:7]):
        if x1 <= ax <= x2:
            return z1 + (z2 - z1) * (ax - x1) / max(1e-9, x2 - x1)
    return hp[6][1]


def part(kind, k, a, b, pts):
    if kind == "cap":
        return "crust_wet"
    sa, sb = a.get("shrink", 1.0), b.get("shrink", 1.0)
    if sa > 0.98 and sb < 0.98:
        return "rim"  # a plate's back edge, stepping down into the groove
    if sa < 0.98 and sb < 0.98:
        return "flesh"  # the organic mass between the plates
    if kind == "bottom" or (kind == "side" and k >= 8):
        return "belly"
    if kind == "side" and k in (6, 7):
        return "margin"
    return "crust" if H.zmid(pts) > WATER + 4.0 else "crust_wet"


# ---------------------------------------------------------------- the island range

# Each plate carries an island: a rocky peak on the spine with green lower slopes, and a lower, forested
# hill on each flank. Pushed (style.md, "Silhouettes"): the range rises to its highest peaks mid-back.
# Crags: (y, x, radius, height, top share, flat across y, kind, trees); kind "peak" or "hill".
_PEAKS = {"Seg1": 118.0, "Seg2": 150.0, "Seg3": 192.0, "Seg4": 232.0, "Seg5": 208.0, "Seg6": 166.0, "Seg7": 124.0}


def _crags():
    rng = random.Random(SEED)
    out = []
    for name, y0, y1 in SEGS:
        if name not in _PEAKS:
            continue
        ym = 0.5 * (y0 + y1) + 14.0  # the plate's crest, clear of the groove in front
        tall = _PEAKS[name]
        out.append((ym + rng.uniform(-5, 5), rng.uniform(-20, 20), min(118.0, 0.62 * tall), tall,
                    rng.uniform(0.16, 0.26), 0.62, "peak", 0))
        for s in (1, -1):
            hh = tall * rng.uniform(0.36, 0.52)
            out.append((ym + rng.uniform(-14, 14), s * rng.uniform(158.0, 196.0), rng.uniform(60.0, 72.0), hh,
                        rng.uniform(0.52, 0.64), 0.84, "hill", 2 if hh > 80 else 1))
    for yy in (432.0, 522.0, 612.0):  # three low hills on the pleon's short plates
        out.append((yy, rng.uniform(-10, 10), 44.0, 42.0 + rng.uniform(-6, 8), 0.6, 0.80, "hill", 1))
    out.append((770.0, 0.0, 58.0, 62.0, 0.56, 0.9, "hill", 2))  # and one on the tail shield
    return out


CRAGS = _crags()


def _range(mb):
    """Build the crags into mb; returns the trees' spots and the stand-in's spot on the tallest hill."""
    rng = random.Random(SEED + 7)
    trees_at, standin_at, best = [], None, 0.0
    for n, (y, x, r, hgt, top, flat, kind, trees) in enumerate(CRAGS):
        base = (x, y, top_z_at(x, y))
        if kind == "peak":  # bare rock above green lower slopes, a jagged top
            apex = H.crag(mb, base, r, hgt, {seg_of(y): 1.0}, TILE, parts=("rock", "rock", "moss"),
                          seed=SEED * 31 + n, top=top, flat=flat, jag=0.28, sink=0.25 * hgt + 20.0, cap_rise=0.12,
                          lean=(rng.uniform(-0.12, 0.12), rng.uniform(-0.08, 0.08)), lower=0.34)
        else:  # a rounded, forested hill
            apex = H.crag(mb, base, r, hgt, {seg_of(y): 1.0}, TILE, parts=("rock", "moss", "moss"),
                          seed=SEED * 31 + n, top=top, flat=flat, jag=0.20, sink=0.25 * hgt + 20.0, cap_rise=0.14,
                          shape=lambda t, top=top: top + (1.0 - top) * math.sqrt(max(0.0, 1.0 - t ** 2.2)),
                          lower=0.55)
        r_top = r * top
        for t in range(trees):
            ang = rng.uniform(0, 2 * math.pi)
            d = rng.uniform(0.10, 0.50) * r_top
            foot = (apex[0] + d * math.cos(ang), apex[1] + d * math.sin(ang) * flat,
                    apex[2] - 0.14 * hgt * (d / r_top) - 2.0)
            trees_at.append((foot, rng.uniform(18.0, 28.0), SEED + 100 * n + t, seg_of(y), rng.random() < 0.5))
        if kind == "hill" and hgt > best and abs(x) > 100:
            best = hgt
            standin_at = ((apex[0] - 0.35 * r_top * (1 if x > 0 else -1), apex[1] - 0.25 * r_top,
                           apex[2] - 0.14 * hgt * 0.4 - 1.0), seg_of(y))
    return trees_at, standin_at


TREES, STANDIN_AT = _range(geo.MeshBuilder())  # a dry run: where the trees and the stand-in go


def _islands(mb):
    _range(mb)
    for foot, hh, seed, bone, pine in TREES:
        H.tree(mb, foot, hh, {bone: 1.0}, parts=("trunk", "leaves"), seed=seed, kind="pine" if pine else "round")


# ---------------------------------------------------------------- the face

EYE_SIZE = 62.0
# The eye lobes: two domes on the head shield, big enough to hide the parked blink lids.
MOUND = dict(y=-856.0, xs=0.52, r=136.0, h=136.0, top=0.42, sink=44.0)
EYE_UP = 0.36  # the eye's height up its dome, as a share of the dome's height


def _mound_base(s):
    y = MOUND["y"]
    x = s * MOUND["xs"] * HALF_W(y)
    return (x, y, top_z_at(x, y))


def _dome(t):
    """The eye lobe's radius share up its height: a rounded dome."""
    return MOUND["top"] + (1.0 - MOUND["top"]) * math.sqrt(max(0.0, 1.0 - t ** 2.0))


def _mound_r(z_rel):
    """The dome's radius (before its jitter) at z_rel above its base."""
    return MOUND["r"] * _dome((z_rel + MOUND["sink"]) / (MOUND["h"] + MOUND["sink"]))


def _eye_out(s):
    return geo.norm((0.80 * s, -0.56, 0.20))


def _eyes():
    eyes = []
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        b = _mound_base(s)
        z_rel = EYE_UP * MOUND["h"]
        c = (b[0], b[1], b[2] + z_rel)
        o = _eye_out(s)
        front = geo.eye_front(0.53 * EYE_SIZE, 0.032 * EYE_SIZE)
        # set into the dome: its front stands just proud of the dome's face
        reach = 0.95 * _mound_r(z_rel) / math.hypot(o[0], o[1]) - 0.92 * front
        eyes.append(H.BossEye(geo.add(c, geo.mul(o, reach)), o, EYE_SIZE, L, {"Head": 1.0}, iris=0.70, pupil=0.36,
                              look=(0.0, -0.06), sparkle=1, ring=(0.62, "eye_ring"), aspect=1.06, round_=0.48,
                              slant=-4.0, rest=(0.46, 0.14), tilt=(-6.0, 0.0), park=1.05))
    return eyes


EYES = _eyes()


def _mounds(mb):
    for s in (1, -1):
        H.crag(mb, _mound_base(s), MOUND["r"], MOUND["h"], {"Head": 1.0}, TILE, parts=("rock", "rock"),
               seed=SEED + (11 if s > 0 else 13), jag=0.04, sides=12, sink=MOUND["sink"], cap_rise=0.10,
               shape=_dome, levels=5)


def _brows(mb):
    """A stony ridge over each eye, lying on the dome: level and heavy, its outer end drooping a touch."""
    for e in EYES:
        f = e.frame
        u, v, o = f["u"], f["v"], f["o"]
        c = geo.add(e.base, geo.add(geo.mul(o, f["front"] - 0.34 * e.size), geo.mul(v, 1.20 * e.size)))
        a = math.radians(-7.0 * e.fsign)
        d = geo.add(geo.mul(u, math.cos(a)), geo.mul(v, math.sin(a)))
        n = geo.norm(geo.add(o, geo.mul(v, 0.55)))  # the dome's face tips back above the eye
        across = geo.norm(geo.cross(n, d))
        geo.box(mb, c, (d, across, n), (1.10 * e.size, 0.17 * e.size, 0.22 * e.size), {"Brow" + e.L: 1.0}, "brow",
                name="brow")


def _mouth(mb):
    y = -936.0
    z = BOTTOM(y)
    geo.box(mb, (0.0, y + 6.0, z + 6.0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (92.0, 30.0, 10.0), {"Head": 1.0}, "mouth",
            name="mouth")
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        a = math.radians(18.0 * s)
        u = (math.cos(a), -math.sin(a) * 1.0, 0.0)
        v = (math.sin(a), math.cos(a), 0.0)
        geo.box(mb, (s * 52.0, y - 4.0, z - 6.0), (u, v, (0, 0, 1)), (40.0, 46.0, 16.0), {"Mandible" + L: 1.0},
                "mandible", name="mandible")
        geo.box(mb, (s * 112.0, y + 30.0, z + 2.0), (u, v, (0, 0, 1)), (30.0, 40.0, 12.0), {"Head": 1.0}, "mandible",
                name="mandible")


# ---------------------------------------------------------------- limbs

ANTENNA = {s: [(s * 210.0, -982.0, -36.0), (s * 560.0, -996.0, -64.0), (s * 650.0, -760.0, -150.0),
               (s * 600.0, -430.0, -230.0)] for s in (1, -1)}


def _antennae(mb):
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        H.tentacle(mb, ANTENNA[s], 7, (17.0, 6.0),
                   lambda t, L=L: {"Antenna" + L: 1.0} if t < 0.45 else {"Antenna" + L + "2": 1.0}, "antenna",
                   overlap=4.0, name="antenna")


def _legs(mb):
    """Seven pairs of walking legs folded under the thorax: it drifts, dormant."""
    for name, y0, y1 in SEGS[1:8]:
        ym = 0.5 * (y0 + y1)
        w = HALF_W(ym)
        bz = BOTTOM(ym)
        for s in (1, -1):
            joints = [(s * 0.52 * w, ym, bz + 30.0), (s * (0.84 * w), ym - 12.0, bz - 26.0),
                      (s * (0.86 * w), ym + 20.0, bz - 98.0), (s * (0.70 * w), ym + 44.0, bz - 140.0)]
            geo.limb(mb, joints[:3], (22.0, 19.0, 15.0), {name: 1.0}, "leg", overlap=8.0, name="leg")
            geo.limb(mb, joints[2:], (15.0, 4.0), {name: 1.0}, "leg_tip", overlap=6.0, name="leg")


UROPOD = [dict(s=0.0, le=(200.0, 700.0, -36.0), te=(150.0, 830.0, -40.0), t=26.0),
          dict(s=0.5, le=(300.0, 760.0, -46.0), te=(255.0, 880.0, -50.0), t=20.0),
          dict(s=1.0, le=(372.0, 860.0, -56.0), te=(318.0, 968.0, -60.0), t=12.0)]


def _uropods(mb):
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        st = [dict(d, le=(d["le"][0] * s, d["le"][1], d["le"][2]), te=(d["te"][0] * s, d["te"][1], d["te"][2]))
              for d in UROPOD]
        geo.fin(mb, st, lambda p, sp, L=L: {"Telson": 1.0} if sp < 0.25 else {"Uropod" + L: 1.0},
                parts=("margin", "margin"), hint=(0, 0, 1), tip_s=2.0, name="uropod", tile=TILE, cut_edges=True)


def build(mb):
    H.tiled_loft(mb, KEY_STATIONS, half, TILE, body_w, part, name="body")
    _islands(mb)
    _mounds(mb)
    for e in EYES:
        e.build(mb)
    _brows(mb)
    _mouth(mb)
    _antennae(mb)
    _legs(mb)
    _uropods(mb)


def preview(mb):
    """One avatar standing on the tallest island, for scale (never exported)."""
    if STANDIN_AT:
        at, bone = STANDIN_AT
        standin.figure(mb, at, pose="wave", yaw=-30.0, bone=bone)


# ---------------------------------------------------------------- rig

def _z(y):
    return 0.5 * (TOP(y) + BOTTOM(y))


def _bones():
    out = [dict(name="Root", head=(0, 0, 0), tail=(0, -60.0, 0))]
    piv = {name: (0.0, y0 + (10.0 if y0 > -1000 else 0.0), _z(y0)) for name, y0, _y1 in SEGS}
    piv_end = {name: (0.0, y1 + 10.0, _z(y1)) for name, _y0, y1 in SEGS}
    out.append(dict(name="Seg4", head=piv_end["Seg4"], tail=piv["Seg4"], parent="Root"))
    fwd = ["Seg3", "Seg2", "Seg1", "Head"]
    for k, nm in enumerate(fwd):
        out.append(dict(name=nm, head=piv_end[nm], tail=piv[nm] if nm != "Head" else (0.0, -1000.0, _z(-1000.0)),
                        parent="Seg4" if k == 0 else fwd[k - 1]))
    back = ["Seg5", "Seg6", "Seg7", "Pleon", "Telson"]
    for k, nm in enumerate(back):
        out.append(dict(name=nm, head=piv[nm], tail=piv_end[nm] if nm != "Telson" else (0.0, 1000.0, _z(1000.0)),
                        parent="Seg4" if k == 0 else back[k - 1]))
    for e in EYES:
        out += e.bones("Head")
        c = geo.add(e.base, geo.mul(e.v, 1.22 * e.size))
        out.append(dict(name="Brow" + e.L, head=c, tail=geo.add(c, geo.mul(e.u, 0.8 * e.size)), parent="Head"))
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        out.append(dict(name="Mandible" + L, head=(s * 80.0, -930.0, BOTTOM(-930.0)), tail=(s * 40.0, -990.0,
                                                                                            BOTTOM(-990.0)),
                        parent="Head"))
        a = ANTENNA[s]
        mid = H.bezier(a, 0.45)
        out.append(dict(name="Antenna" + L, head=a[0], tail=mid, parent="Head"))
        out.append(dict(name="Antenna" + L + "2", head=mid, tail=a[-1], parent="Antenna" + L))
        out.append(dict(name="Uropod" + L, head=(s * 230.0, 760.0, -40.0), tail=(s * 345.0, 914.0, -58.0),
                        parent="Telson"))
    return out


BONES = _bones()

# ---------------------------------------------------------------- poses and sheets

pose = H.pose
FWD_CHAIN = ["Seg3", "Seg2", "Seg1", "Head"]
BACK_CHAIN = ["Seg5", "Seg6", "Seg7", "Pleon", "Telson"]


def breath(k=1.0):
    """The three-monthly breath: the back arches up, its plates part and the head and tail dip."""
    out = {nm: (-1.4 * k, 0, 0) for nm in FWD_CHAIN}
    out.update({nm: (1.4 * k, 0, 0) for nm in BACK_CHAIN})
    return out


def curl(deg):
    """The whole body bends sideways: deg > 0 swings head and tail toward +X."""
    out = {nm: (0, 0, -deg / len(FWD_CHAIN)) for nm in FWD_CHAIN}
    out.update({nm: (0, 0, deg / len(BACK_CHAIN)) for nm in BACK_CHAIN})
    return out


def awake():
    out = {}
    for e in EYES:
        out.update(e.wide())
        # up the dome's face, which tips back above the eye, so the brow stays on it
        out["Brow" + e.L] = {"loc": geo.add(geo.mul(e.v, 0.24 * e.size), geo.mul(e.out, -0.16 * e.size))}
    return out


def blink():
    out = {}
    for e in EYES:
        out.update(e.blink())
    return out


def look(ahead=0.0, up=0.0):
    out = {}
    for e in EYES:
        out.update(e.gaze(ahead, up))
    return out


def mandibles(deg):
    return {"MandibleL": (0, 0, -deg), "MandibleR": (0, 0, deg)}


def antennae(lift):
    return {"AntennaL": (lift, 0, 0), "AntennaR": (lift, 0, 0), "AntennaL2": (lift * 0.6, 0, 0),
            "AntennaR2": (lift * 0.6, 0, 0)}


CAMERA = dict(distance=3000.0, height=500.0, target=(0, 0, 0), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
VIEWS = [
    dict(ref="none.png", pose={"Root": (0, 0, -90)}, focus=(0, 0, -60), camera=dict(distance=3000.0, height=60.0)),
    dict(ref="none.png", pose={}, focus=(0, 0, 0), camera=dict(distance=1.0, height=3000.0)),
    dict(ref="none.png", pose={}, focus=(0, -600, -40), camera=dict(distance=1900.0, height=160.0)),
]
SIDE_VIEW = 1
POSE_CAMERA = dict(distance=3100.0, height=900.0, target=(0, 0, 0))
POSE_TESTS = [
    ("DORMANT", {"Root": (0, 0, 35)}),
    ("BREATH", pose({"Root": (0, 0, 35)}, breath(1.0))),
    ("CURL", pose({"Root": (0, 0, 35)}, curl(16))),
    ("AWAKE", pose({"Root": (0, 0, 35)}, awake(), antennae(-10))),
    ("SLEEPING", pose({"Root": (0, 0, 35)}, blink())),
    ("BLOOP", pose({"Root": (0, 0, 35)}, mandibles(18), awake())),
]
HERO = dict(pose={"Root": (0, 0, 38)}, focus=(0, -120, 0), camera=dict(distance=2700.0, height=760.0),
            phone_px=(96, 48))
FOLLOW = dict(pose={"Root": (0, 0, 180)}, focus=(0, 0, 40), camera=dict(distance=2200.0, height=1100.0))
_FACE = (0.0, -900.0, 30.0)
EXPRESSIONS = dict(base_pose={"Root": (0, 0, 22)}, focus=_FACE, camera=dict(distance=1000.0, height=140.0),
                   items=[("DORMANT", {}), ("AWAKE", awake()), ("SLEEPING", blink()), ("LOOK AHEAD", look(1.0)),
                          ("LOOK UP", look(0.0, 1.0)), ("BLOOP", pose(mandibles(18), awake()))])
DETAILS = [
    dict(label="HEAD AND EYE MOUNDS", pose={"Root": (0, 0, 28)}, focus=(0, -860, 30),
         camera=dict(distance=1100.0, height=260.0)),
    dict(label="EYE", pose={"Root": (0, 0, 44)}, focus=EYES[1].base, camera=dict(distance=460.0, height=60.0)),
    dict(label="ISLAND RANGE", pose={"Root": (0, 0, -90)}, focus=(0, -100, 120), camera=dict(distance=1300.0,
                                                                                               height=120.0)),
    dict(label="AVATAR ON AN ISLAND", pose={"Root": (0, 0, 20)},
         focus=(geo.add(STANDIN_AT[0], (0, 0, 3.0)) if STANDIN_AT else (0, -190, 300)),
         camera=dict(distance=90.0, height=24.0)),
    dict(label="PLATES AND FLESH", pose=pose({"Root": (0, 0, -90)}, breath(1.0)), focus=(380.0, -100.0, -10.0),
         camera=dict(distance=520.0, height=110.0)),
    dict(label="UNDERSIDE", pose={"Root": (0, 0, 30)}, focus=(0, 0, -200), camera=dict(distance=2400.0,
                                                                                         height=-1200.0)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'whale',
 'skull_end': 0.2,
 'jaw_width': 0.5,
 'flesh': 'dark_hide',
 'palette': {'bone': (216, 210, 190), 'bone_dark': (158, 152, 132)}}
