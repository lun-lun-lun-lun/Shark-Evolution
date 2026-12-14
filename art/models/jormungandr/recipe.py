"""Jormungandr: a mythic boss, fought at the Unbound (U) tier, in the advanced stud style.

The World Serpent of Norse myth (the Prose Edda and the Poetic Edda): Loki's child, thrown into the sea by
Odin, it grew until it circled the whole world and bit its own tail; when it lets go, Ragnarok begins. This
design is ours (D14), with no references downloaded: no film's, game's or artist's serpent, and an original
interlace, not a copy of any carving.

- Archetype: The World Serpent. Wrathful and apocalyptic: the end of the world, holding its own tail.
- Signature: a gold Norse-style interlace running the length of its back, two strands plaited over and
  under each other, with a dark sail fin rising in every loop; and a horned dragon's head with a spiked frill.
- Face: burning green eyes that glow, no white sclera (a villain), a black snake's slit in each, under heavy
  horned brows in a hard V and lids slanting down to the snout; a snarl parted on rows of hooked teeth, two
  long fangs hanging past the chin and dripping glowing green venom.
- Outline, pushed: a very long body (25 times its width), thickest a third of the way back and tapering to
  a whip of a tail; a big wedge of a head wider than the neck; long swept-back horns; a frill fanning out
  behind the jaw. Toned down: no legs, no wings.
- Colour: dark sea-green scales with darker scattered plates, a pale gold belly of scutes in alternating
  rows, a teal frill and sails tipped in gold, ivory horns and the gold interlace. The green glow is the accent.
- Surfaces (MATERIALS): glossy scales with a little sheen, keratin scutes, horns and brows, wet fins, a gold
  interlace, slime venom; the eyes and venom glow (GLOW_PARTS).
- Rig: studkit.shark's head (jaws, teeth, throat, eyes, lids, brows, mouth corners) on a chain of 28 spine
  bones (e_mythic.Serpent), so it swims in S-waves, coils, and bites its own tail (the ouroboros pose).

Size: 1,375 studs long (boss class), drawn at 1/45 and built at 45 times it, on macro studs (K below).
Axes: the head faces -Y, +Z is up, its left is +X. 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

from studkit import geo, paint  # noqa: E402
from studkit import weights as W  # noqa: E402
from studkit.shark import curve, curved_fin, mirror, pose, scatter, station  # noqa: E402

import e_mythic as E  # noqa: E402

NAME = "jormungandr"
OBJECT_NAME = "Jormungandr"
PERSONALITY = ("The World Serpent (wrathful): the end of the world biting its own tail, burning green eyes under "
               "horned brows in a hard V, a snarl of hooked teeth and two long fangs dripping glowing venom")
CLASS = "boss"
TEXTURE_SIZE = 512
SEED = 1400
S = 45.0  # drawn at 1/45: built 45 times bigger
K = 10.0  # macro studs: see brief (12.7 there, from its length; a serpent is thin, so 10 fits)
# Retopo (2026-10-31): one shared tile 1.4 times as wide (studs keep their size, at 5.2 px rather than 7.3), so the
# long body carries a ring every 0.75 drawn studs instead of every 0.5.
TILE = 3.4 * K / 1.4 * 1.4  # shared stud tile, in built studs
CUT = 1.2 * TILE  # plates are cut up to this: studs stretch at most 1.2 times, for the budget
T = CUT / S  # the cut at the drawn size

PALETTE = {
    "jaw": (214, 186, 110),       # the lower jaw, gold like the belly (Shark builds it as "jaw")
    "back": (32, 74, 62),        # dark sea-green
    "scale": (42, 90, 74),
    "scale2": (28, 62, 54),      # darker scattered scales
    "head": (38, 84, 70),
    "belly": (226, 198, 120),    # pale gold scutes, in alternating rows
    "belly2": (204, 170, 94),
    "mouth": (112, 30, 42),
    "tongue": (168, 58, 76),
    "bag": (40, 10, 18),
    "gum": (88, 22, 34),
    "tooth": (244, 240, 222),
    "tooth_side": (200, 196, 176),
    "eye_white": (44, 210, 96),   # burning green: the whole eye glows, no white sclera (a villain)
    "eye_iris": (172, 255, 92),
    "eye_ring": (238, 255, 176),
    "eye_pupil": (8, 16, 10),     # a black snake's slit
    "eye_hi": (240, 255, 220),    # unused: no catchlight, a cold stare
    "eye_rim": (12, 30, 20),      # a dark socket
    "brow": (168, 156, 116),      # horned ridges, paler than the head so they read
    "lid": (30, 66, 56),
    "lash": (10, 22, 18),
    "horn": (226, 214, 178),      # ivory
    "horn_tip": (140, 124, 92),
    "fin": (22, 96, 90),          # the teal frill and sails
    "fin_tip": (212, 168, 66),    # tipped in gold
    "band": (228, 184, 72),       # the gold interlace
    "band_edge": (140, 100, 36),
    "venom": (130, 255, 96),
    "nostril": (16, 30, 24),
}
PALETTE_PARTS = ["mouth", "tongue", "bag", "gum", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring",
                 "eye_pupil", "eye_hi", "eye_rim", "brow", "lid", "lash", "band", "band_edge", "venom", "nostril",
                 "horn_tip", "fin_tip"]
STUD_TILES = dict(size=TILE, parts=["back", "scale", "scale2", "head", "belly", "belly2", "horn", "fin", "jaw"],
                  variants=1,  # one tile per part, as the megalodon: two pushed the studs under 4.5 px at 512
                  seed=SEED, ngons=True)
GLOW_PARTS = ["eye_white", "eye_iris", "eye_ring", "venom"]
GLOW_STRENGTH = 0.8
_SCALES = (0.25, 0.38)  # a snake's glossy scales: a little sheen
MATERIALS = {"back": _SCALES, "scale": _SCALES, "scale2": _SCALES, "head": _SCALES,
             "belly": "shell", "belly2": "shell", "horn": "shell", "horn_tip": "shell",
             "brow": "shell", "fin": "wet", "fin_tip": "shell",
             "band": "gold", "band_edge": "gold", "venom": "slime", "mouth": "wet", "tongue": "wet",
             "lid": _SCALES}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID, _FAINT = (0.65, 0.95), (0.35, 0.60)
STAMPS = paint.scale_stamps({
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "scale": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "scale2": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "head": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "belly2": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "horn": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN, chance=1.0), alpha=_SOLID),
}, K)
SHADE = paint.scale_shade(K)

# ---------------------------------------------------------------- shape

# A dragon's head: a long snout over the mouth's front, the eyes under a heavy brow, the jaw widest at its
# corner and the back of the head wider than the neck.
_HEAD = [
    station(-15.55, 0.16, -0.02, -0.24),  # the snout's tip
    station(-15.42, 0.30, 0.08, -0.34),   # front of the mouth
    station(-15.15, 0.40, 0.16, -0.40),
    station(-14.85, 0.47, 0.22, -0.45),
    station(-14.55, 0.55, 0.34, -0.50),   # the eyes, under a heavy brow
    station(-14.25, 0.64, 0.46, -0.56),
    station(-14.00, 0.72, 0.50, -0.62),   # mouth corner, the jaw at its widest
    station(-13.70, 0.74, 0.50, -0.62),   # the back of the head: horns and frill
    station(-13.35, 0.62, 0.44, -0.52),
    station(-12.95, 0.54, 0.42, -0.46),   # the neck
]
BODY_W = curve([(-12.4, 0.56), (-9.0, 0.64), (-5.0, 0.66), (0.0, 0.60), (5.0, 0.50), (9.0, 0.36), (12.0, 0.22),
                (13.8, 0.12), (14.8, 0.05), (15.0, 0.02)])
TAIL_TIP = 15.0
# Retopo (2026-10-31): stations an even 0.85 drawn studs apart (38 built, 1.12 tiles: the stretch it had), where
# the drawn ones, 1.5 apart, were cut into 0.75s; closer at the tip, where it tapers to a point.
_BODY = [station(y, BODY_W(y), 0.92 * BODY_W(y), -0.86 * BODY_W(y))
         for y in [-12.4 + (13.0 + 12.4) * k / 30 for k in range(31)] + [13.75, 14.6, TAIL_TIP]]
STATIONS = _HEAD + _BODY
MOUTH = [(-15.42, -0.20), (-15.15, -0.24), (-14.85, -0.26), (-14.55, -0.26), (-14.25, -0.22), (-14.00, -0.18),
         (-13.85, -0.15)]

N_SPINE = 28
J0, J1, TAIL_END = -13.25, -12.3, 14.6  # Head | Chest, Chest | Spine01, where the last spine bone ends
SPINE = ["Spine%02d" % k for k in range(1, N_SPINE + 1)]
JOINTS = [J0, J1] + [J1 + (TAIL_END - J1) * k / N_SPINE for k in range(1, N_SPINE)]

SHARK = E.Serpent(STATIONS, MOUTH, corner=-14.00, eye=(-14.55, 0.10, 0.17), chain=SPINE, chain_joints=JOINTS,
                  tail_end=TAIL_END, chain_blend=0.30, scale=S, tile=CUT, arch=0.25, chin=0.62, nose=0.6,
                  belly=[(-15.6, -0.05), (-13.0, -0.10), (0.0, -0.12), (15.0, -0.10)],
                  eye_turn=(-0.10, 0.12), iris=0.70, pupil=0.16, pupil_aspect=0.32, gaze=(0.2, -0.15),
                  lid_rest=(0.30, 0.10), lid_tilt=(24.0, 6.0), eye_aspect=1.35, eye_round=0.30, eye_slant=10.0,
                  sparkle=0, eye_rim=0.22, iris_ring=0.55, brow_half=(0.25, 0.075, 0.09), brow_lift=0.05,
                  brow_tilt=-14.0, brow_sink=0.05, brow_end=0.05, brow_taper=0.7, rest_gape=6.0, gape=75,
                  rest_smile=(-0.3, -0.3), palate_lip="gum")
GAPE = SHARK.gape
BODY = SHARK.body
HEAD_END = -13.05


def body_half(st):
    """The body's cross-section behind the neck (retopo, 2026-10-31): body.round_profile's outline on seven
    points a side instead of nine, one corner fewer above the colour line and one below, each kept just
    outside the chord it replaces so the rope stays round (fourteen sides, not eighteen). The top, the sides
    and the belly sit where they were, so the plait, the sails and the silhouette don't move."""
    w, h, zc = st["w"], st["h"], st["zc"]
    ledge = min(0.06, 0.12 * w)
    line = max(-0.45, -0.56 + 0.6 * ledge / max(h, 1e-6), min(0.06, st.get("line", -0.20)))
    return [(0.34 * w, zc + h), (0.88 * w, zc + 0.70 * h), (w, zc + 0.18 * h), (w, zc + line * h),
            (w - ledge, zc + line * h - ledge * 0.6), (0.80 * w, zc - 0.74 * h), (0.30 * w, zc - h)]


BODY_SEGS = [0, 2, 3, 4, 5, 7]  # body_half's segments as round_profile's numbers, for part()


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "scale"
    if kind == "bottom" or k >= 5:
        if y < -13.9:
            return "belly"
        return "belly2" if i % 2 else "belly"  # scutes in alternating rows of gold
    if k == 4:
        return "scale2"  # the ledge, a darker line
    if y < HEAD_END:
        return "head"
    if kind == "top" or k <= 1:
        return "back"
    return "scale2" if scatter(i, j, 5) < 0.25 else "scale"


def _side(y, f, inset=0.03):
    """A point on the left flank at y, f of the way from the middle to the top (f > 0) or bottom (f < 0)."""
    p = BODY.params_at(y)
    z = p["zc"] + f * p["h"]
    return (BODY.surface_x(y, z) - inset, y, z)


def _top(y, inset=0.03):
    return (0.0, y, BODY.top_z(y) - inset)


def head_w(p, *_):
    return SHARK.jaw_mix({"Head": 1.0}, p)


# ---------------------------------------------------------------- horns, frill and venom

def _horns(mb):
    """Two long ivory horns sweeping back from the top of the head, and a short spike at each jaw corner."""
    for s in (1, -1):
        for start, d, length, r0, pitch0, yaw0 in (((s * 0.34, -13.88, 0.40), (0.0, 1.0, 0.0), 1.9, 0.11, 0.55, 0.35),
                                                    ((s * 0.66, -13.78, -0.30), (s * 0.4, 1.0, 0.0), 0.75, 0.065, 0.1,
                                                     0.3)):
            path = E.heading_path(start, d, length, T / 5.0, lambda q, p0=pitch0, L=length: p0 - 0.75 * q / L,
                                  lambda q, y0=yaw0, L=length: -s * y0 * q / L)
            rings, fr = E.fit_rings(path, lambda f, r0=r0: r0 * (1.0 - 0.9 * f), T)
            E.tube(mb, rings, lambda i, r0=r0, fr=fr: r0 * (1.0 - 0.9 * fr[i]), 6, lambda q, i: head_w(rings[0]),
                   lambda i, j, pts, a, fr=fr: "horn_tip" if j == -1 or fr[i] > 0.78 else "horn", caps=(False, True),
                   name="horn")


def _serrate(fin, notches, depth):
    """A fin's trailing edge cut into spikes: in toward the leading edge by `depth` of the chord at each
    notch's first share of the span, then straight back out at its second."""
    def at(sv):
        for a, b in zip(fin, fin[1:]):
            if sv <= b["s"] + 1e-9:
                t = (sv - a["s"]) / (b["s"] - a["s"])
                return dict(s=sv, le=geo.lerp(a["le"], b["le"], t), te=geo.lerp(a["te"], b["te"], t),
                            t=a["t"] + (b["t"] - a["t"]) * t)
        return dict(fin[-1])

    out = [at(0.0)]
    for s_in, s_out in notches:
        st = at(s_in)
        out.append(dict(st, te=geo.lerp(st["te"], st["le"], depth)))
        if s_out is not None:
            out.append(at(s_out))
    out.append(at(1.0))
    return out


FRILL = _serrate(curved_fin(_side(-13.85, 0.45), _side(-13.05, -0.55), (1.30, -12.62, 0.30), n=6, bow=0.12,
                            hollow=-0.05, tip_chord=0.10, thick=(0.07, 0.03), arc=(0.0, 0.25, 0.10)),
                 ((0.30, 0.42), (0.58, 0.70), (0.84, None)), 0.45)


def _frill(mb):
    for s in (1, -1):
        geo.fin(mb, mirror(FRILL, s), lambda p, sp: head_w(p), parts=("fin", "fin_tip"), tip_s=0.80,
                hint=(0.3 * s, 0.2, 1.0), name="frill", tile=T, cut_edges=True, section="diamond")  # (retopo)


def _fang_tips(mb, first):
    """The two lowest points of the upper teeth (the fangs), one on each side: where the venom drips."""
    tips = {}
    for f, part_name in zip(mb.faces[first:], mb.parts[first:]):
        if part_name not in ("tooth", "tooth_side"):
            continue
        for vi in f:
            p, w = mb.verts[vi], mb.weights[vi]
            if w.get("Jaw", 0.0) + w.get("MouthLowerL", 0.0) + w.get("MouthLowerR", 0.0) > 0.3:
                continue  # a lower tooth
            side = 1 if p[0] > 0 else -1
            if side not in tips or p[2] < tips[side][2]:
                tips[side] = p
    return tips


def _venom(mb, tips):
    for side, p in tips.items():
        w = SHARK.mouth_mix({"Head": 1.0}, p)
        geo.box(mb, geo.add(p, (0.0, 0.0, -0.06)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.012, 0.012, 0.07), w,
                "venom", name="venom")
        E.drop(mb, geo.add(p, (0.0, 0.0, -0.11)), 0.16, 0.05, w, "venom")
        E.drop(mb, geo.add(p, (side * 0.02, -0.03, -0.36)), 0.10, 0.03, w, "venom")  # a drop falling


def _nostrils(mb):
    for s in (1, -1):
        p = (s * 0.09, -15.47, BODY.top_z(-15.47) - 0.005)
        E.open_box(mb, p, ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.035, 0.045, 0.02), head_w(p), "nostril",
                   skip=("-w",), name="nostril")  # (retopo: its floor, sunk in the snout, left out)


# ---------------------------------------------------------------- the interlace and the sails

BAND_Y0, BAND_Y1, PERIOD = -12.1, 12.3, 2.4


PLAIT_STEPS = 6  # points a period (retopo, 2026-10-31: 10 before)


def _plait(mb):
    """Two gold strands weaving down the back, crossing on the spine twice a period, one over and one under
    in turn, as Norse interlace does: an original two-strand plait. Its points sit half a step off the
    crossings (retopo): six a period then put one on each strand's crest and leave each crossing a straight
    run, where ten evenly spaced points had a corner on it."""
    step = PERIOD / PLAIT_STEPS
    ys = [BAND_Y0] + [BAND_Y0 + step * (k + 0.5) for k in range(int((BAND_Y1 - BAND_Y0) / step))] + [BAND_Y1]
    ys = [y for y in ys if y <= BAND_Y1]
    for sign in (1, -1):
        pts, nrm = [], []
        for y in ys:
            phi = 2.0 * math.pi * (y - BAND_Y0) / PERIOD
            a = 0.42 * BODY_W(y)
            p, nn = E.body_top(BODY, sign * a * math.sin(phi), y)
            lift = 0.012 + 0.032 * (1.0 + sign * math.cos(phi)) / 2.0  # over at one crossing, under at the next
            pts.append(geo.add(p, geo.mul(nn, lift)))
            nrm.append(nn)
        widths = [BODY_W(y) / 0.62 for y in ys]
        E.ribbon(mb, pts, nrm, 0.11, lambda q: SHARK.weights(q), "band", thick=0.022, side_part="band_edge",
                 taper=lambda k: widths[k], depth=0.05)


def _sails(mb):
    """A dark sail fin rising in every loop of the plait, swept back and tipped in gold: the frills along
    its spine."""
    k = 0
    while True:
        y = BAND_Y0 + (k + 0.5) * PERIOD / 2.0
        if y > BAND_Y1 - 0.4:
            break
        f = BODY_W(y) / 0.62
        top = BODY.top_z(y)
        fin = curved_fin((0.0, y - 0.16 * PERIOD * f, top - 0.03), (0.0, y + 0.16 * PERIOD * f, top - 0.03),
                         (0.0, y + 0.24 * PERIOD * f, top + 0.46 * f), n=3, bow=0.10, hollow=0.18, tip_chord=0.05,
                         thick=(0.07 * f, 0.025 * f))
        geo.fin(mb, fin, lambda p, sp: SHARK.weights(p), parts=("fin", "fin_tip"), tip_s=0.7, hint=(1, 0, 0),
                name="sail", tile=T, cut_edges=True, section="diamond")  # (retopo: a thin sail's ridge, 4 sides not 6)
        k += 1


# Retopo: 35 upper teeth where 41 fitted (and 32 lower for 38), each a sixth wider, so the rows read as dense;
# the fangs keep their length.
MOUTH_STYLE = dict(upper=(0.087, 0.12), lower=(0.081, 0.10), bite="overbite", count=35,
                   upper_style=dict(fangs=2, fang_scale=2.8), lower_style=dict(fangs=2, fang_scale=1.5))


def build(mb):
    # Retopo (2026-10-31): SHARK.build_head's steps, with the body behind the neck on its own 14-sided section
    # (lean_body, body_half), the teeth's roots (set in the gums) left out, and the eyes, lids and brows built
    # without their hidden faces (lean_eyes).
    SHARK.plan_mouth(**MOUTH_STYLE)
    E.lean_body(SHARK, mb, part, split=[st["y"] for st in SHARK.loft_stations].index(_BODY[0]["y"]),
                half_fn=body_half, seg_names=BODY_SEGS)
    SHARK.build_jaw(mb)
    first = E.lean_mouth(SHARK, mb, **MOUTH_STYLE)  # the throat on 8 sides, not 12
    tips = _fang_tips(mb, first)
    E.drop_tooth_roots(mb, first)
    E.lean_eyes(SHARK, mb)
    _horns(mb)
    _frill(mb)
    _nostrils(mb)
    _venom(mb, tips)
    _plait(mb)
    _sails(mb)
    SHARK.finish(mb)


# ---------------------------------------------------------------- rig

BONES = SHARK.bones([])

# ---------------------------------------------------------------- poses


def wave(amp, waves=2.5, phase=0.0, axis=2):
    """An S-wave down the spine: each bone turns by amp * sin(...) degrees about Z (axis 2, side to side) or
    X (axis 0, up and down)."""
    out = {}
    for k, name in enumerate(SPINE):
        a = amp * math.sin(2.0 * math.pi * waves * k / N_SPINE + phase)
        out[name] = (a, 0, 0) if axis == 0 else (0, 0, a)
    return out


def coil(start=6.0, step=0.75):
    """A flat coil, tighter toward the tail, as a resting snake lies."""
    return {name: (0, 0, start + step * k) for k, name in enumerate(SPINE)}


def _ouroboros():
    """Spine, Chest and Head turns (degrees about Z) that bend the serpent into one ring with the tip of its
    tail in its mouth: solved here with a little forward kinematics on the rest bones."""
    heads = {b["name"]: b["head"] for b in BONES}
    tail = (0.0, TAIL_TIP * S, 0.0)
    mouth = (0.0, -15.15 * S, 0.0)

    def rot(p, c, a):
        x, y = p[0] - c[0], p[1] - c[1]
        ca, sa = math.cos(a), math.sin(a)
        return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca, p[2])

    def where(alpha, beta):
        t = tail
        for name in reversed(SPINE):
            t = rot(t, heads[name], alpha)
        m = rot(rot(mouth, heads["Head"], -beta), heads["Chest"], -beta)
        return t, m

    best = None
    for i in range(80):
        for j in range(80):
            a, b = math.radians(9.0 + 4.0 * i / 79), math.radians(5.0 + 30.0 * j / 79)
            t, m = where(a, b)
            d = math.dist(t[:2], m[:2])
            if best is None or d < best[0]:
                best = (d, a, b)
    return best


_OB = _ouroboros()
OUROBOROS = pose({name: (0, 0, math.degrees(_OB[1])) for name in SPINE},
                 {"Chest": (0, 0, -math.degrees(_OB[2])), "Head": (0, 0, -math.degrees(_OB[2]))},
                 {"Jaw": (34, 0, 0), "UpperJaw": (-10, 0, 0)})

swing, cam = SHARK.swing, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)


def at(x, y, z):
    return (x * S, y * S, z * S)


SNARL = pose({"Jaw": (14, 0, 0)}, SHARK.smile(-0.6), ANGRY)


def centred(rot, *poses, at_=(0.0, 0.0, 0.0), back=0.0):
    """A pose turned by Root `rot`, moved so its middle sits at at_ (studs) in front of the pose camera, and
    pushed `back` studs away from it so a long pose fits the frame."""
    return pose({"Root": {"rot": rot, "loc": (at_[0], at_[1] + back, at_[2])}}, *poses)


CAMERA = dict(distance=15.5 * S, height=3.0 * S, target=at(0, 0, 0), lens=35, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=14.5 * S, height=3.0 * S, target=at(0, 0, 0))
TOP = (90, 90, 0)  # seen from straight above, the head to the left
POSE_TESTS = [
    ("REST", centred((0, 0, 90), at_=(-20, 0, 0), back=760)),
    ("S SWIM, FROM ABOVE", centred(TOP, wave(24.0, 2.5), at_=(236, 0, -332), back=440)),
    ("COIL", centred((55, 0, 20), coil(), {"Chest": (-30, 0, 0), "Head": (10, 0, 0)}, at_=(67, 315, 382), back=60)),
    ("OUROBOROS, FROM ABOVE", centred(TOP, OUROBOROS, at_=(575, -17, -207), back=120)),
    ("OUROBOROS 3/4", centred((45, 0, 30), OUROBOROS, at_=(-30, 460, 406), back=60)),
    ("REARING STRIKE", centred((-30, 0, 50), {"Chest": (-34, 0, 0), "Head": (14, 0, 0)},
                               {name: (5.0 if k < 6 else 0.0, 0, 10.0 * math.sin(k / 2.6)) for k, name in
                                enumerate(SPINE)}, SHARK.chomp(), ANGRY, at_=(-250, 321, -250), back=150)),
    ("SEA-SERPENT HUMPS", centred((0, 0, 90), wave(14.0, 2.5, axis=0), at_=(-60, 0, -60), back=700)),
]
HERO_ROOT, HERO_AT = (0, 0, 28), (-69, 471, -46)  # coiled to strike, its middle moved to the origin
HERO = dict(pose=centred(HERO_ROOT, coil(5.0, 0.9), {"Chest": (-60, 0, -8), "Head": (25, 0, -4)}, SNARL, at_=HERO_AT),
            focus=E.unpose(HERO_ROOT, HERO_AT, (0.0, 0.0, 30.0)), camera=cam(16.0, 7.0), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, wave(10.0, 2.0)), focus=at(0, -12.0, 0.5), camera=cam(17.0, 6.5))
EXPRESSIONS = SHARK.expressions(focus=at(0, -14.7, 0.0), camera=cam(3.4, 0.4))
DETAILS = [
    dict(label="FACE", pose=pose({"Root": (-4, 0, 16)}, SNARL), focus=at(0, -14.8, 0.0), camera=cam(3.8, 0.5)),
    dict(label="HEAD 3/4: HORNS AND FRILL", pose={"Root": (-8, 0, 40)}, focus=at(0, -14.0, 0.2),
         camera=cam(5.2, 1.3)),
    dict(label="FANGS AND VENOM", pose=pose({"Root": (-6, 0, 10)}, {"Jaw": (40, 0, 0)}), focus=at(0, -15.2, -0.4),
         camera=cam(2.5, 0.15)),
    dict(label="INTERLACE FROM ABOVE", pose={"Root": (0, 0, 150)}, focus=at(0, -8.0, 0.6), camera=cam(7.3, 5.0)),
    dict(label="BITING ITS TAIL", pose=pose({"Root": (40, 0, 30)}, OUROBOROS), focus=at(0, -14.6, 0.0),
         camera=cam(5.8, 1.7)),
    dict(label="BELLY SCUTES", pose={"Root": (-70, 0, 20)}, focus=at(0, -6.0, -0.4), camera=cam(7.3, 0.0)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'serpent',
 'vertebrae': 30,
 'flesh': 'venom',
 'palette': {'bone': (230, 217, 168), 'bone_dark': (184, 168, 120)}}
