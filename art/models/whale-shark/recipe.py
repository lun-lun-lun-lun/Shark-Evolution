"""Whale shark: an Extra Large (XL) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own. Drawn at the template's scale and built at
6.56 times it (XL: each tier is 1.2 x 3.2^(1/6), about 1.46, times the one
below; user, 2026-10-31), on shared stud tiles of 2.6 studs in 1 variant
(2.2 in 2 until the deep mouth, v9), small faces included. Its gill slits are built as thin dark plates folded
onto the skin over the ridges, so the plates under them share the tiles.

The real whale shark (Rhincodon typus) is the biggest fish alive: a huge,
broad, flat head with a wide mouth right at the front, small eyes behind the
mouth corners, ridges running down its flanks, a tall first dorsal, a big
crescent tail, and a dark blue-grey back covered in white spots and pale
lines. It's a gentle filter feeder with tiny teeth. The design pushes those,
following reports/Shark character design appeal.md (the adult band: slight-V
brows, smaller eyes, a darker back):
- Signature: white spots all over a dark blue back, made of the studs
  themselves (a stud field with its own colour), with pale lines along its
  ridges; and the broad, flat face with a wide mouth across its front.
- Outline, pushed (v6): broadest at the front, the shoulders spread wide
  behind the flat, squared-off face and the rear slimmed, so from above it's
  a big friendly tadpole; a big, round back rising behind the flat head, its
  ridges pushed out (two a side, in the profile); a sunny forward lean, the
  tail perked up into a tall, broad crescent with the bigger upper lobe; big,
  wide wing pectorals; and a tall dorsal set well back. Toned down: the
  second dorsal, pelvic and anal fins stay tiny.
- Tiny teeth: it sieves its food.
- Mouth (v9): a deep mouth with no teeth and clean lips, the filter
  feeder's: open, a wide tube runs back into a black gullet, its gill arches
  lined with pale combs of gill rakers (studkit's `rakers`), over a trough of
  a lower jaw, with fleshy corners. Its mouth stays redder, the friendly one's.
- Eyes (v7): the Big Friend's smiling eyes, the biggest and softest in its
  tier: round, the lower lids raised in a smile, three glints and a warm
  brown iris with a honey ring; thin arched brows, their inner ends raised.
- v13 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): no teeth, so its work is
  outline and mouth. The head is a quarter wider and flatter, the widest
  thing on the shark from its flat front to behind the eyes, and the mouth
  right across that front is a quarter wider with it: a letterbox. Behind
  the head the body narrows harder, so from above it is more of a tadpole,
  and the flank ridges stand out half as far again. The gill rakers are a
  little shorter, so none shows through the thinner jaw. Its face, spots
  and colours are as they were.

Size (proposed): 54.4 studs. Axes: the shark faces -Y, +Z is up, and its left
side is +X.
"""
import math

from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, brow, curve, curved_fin, fin_bone, mirror, pose, sculpt, station

NAME = "whale-shark"
OBJECT_NAME = "WhaleShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Big Friend (sunny): warm and kind, big smiling eyes that sparkle under arched brows, the widest "
               "smile of all, no teeth")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 131
SCALE = 6.559406  # XL: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
TILE = 2.6  # shared stud tile size in built studs (2.2 in 2 variants before the deep mouth: the retopo lever,
# one wider tile, paid for its rakers and throat; studs 6.85 px)

PALETTE = {
    "back": (58, 78, 108),       # dark blue-grey
    "body": (70, 92, 124),
    "head": (70, 92, 124),
    "ridge": (150, 172, 198),    # pale lines along the ridges
    "ledge": (56, 72, 98),
    "belly": (238, 240, 242),
    "jaw": (232, 234, 238),
    "fin": (62, 82, 112),
    "fin_tip": (62, 82, 112),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (150, 90, 46),    # warm brown
    "eye_ring": (238, 180, 86),   # a honey ring round the pupil: a warm, lit eye
    "eye_pupil": (22, 14, 12),
    "eye_hi": (250, 248, 240),
    "brow": (34, 46, 66),
    "lid": (70, 92, 124),
    "lash": (28, 36, 50),
    "gum": (92, 26, 40),
    "gill_slit": (24, 32, 43),   # the slits, built as thin dark plates on the skin
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
    "raker": (206, 170, 172),    # the gill rakers: pale, fleshy combs on the gill arches (white read as teeth)
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow", "lid",
                 "lash", "mouth", "tongue", "gum", "gill_slit", "gullet", "raker"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "ridge", "ledge", "belly", "jaw", "fin", "fin_tip"],
                  variants=1, seed=SEED, ngons=True)

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.60, 0.90)
_FAINT = (0.30, 0.55)
SPOTS = dict(_FIELD, fill=(0.6, 1.0), drop=0.55, chance=1.0, color=(236, 240, 244))  # the white spots are studs
STAMPS = {
    "back": dict(field=SPOTS, alpha=_SOLID),
    "body": dict(field=SPOTS, alpha=_SOLID),
    "head": dict(field=dict(SPOTS, fill=(0.3, 0.7)), alpha=_FAINT),
    "ridge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "ledge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

RIDGE = 0.19  # how far the flank ridges stand out, at the drawing's scale: pushed (v13: half as far again)


def ridge_at(y):
    """The ridges rise behind the head and fade out on the tail."""
    return RIDGE * max(0.0, min(1.0, (y + 3.0) / 0.6, (2.9 - y) / 1.0))


def ridged_profile(st):
    """A flat-topped body with two ridges down each flank. Segments top to
    bottom: back, back, ridge, ridge, body, ridge, ridge, body, ledge, belly, belly."""
    w, h, zc, r = st["w"], st["h"], st["zc"], ridge_at(st["y"])
    # The ledge rides the colour line's wave (studkit.shark.belly_line), so
    # the pale belly's edge isn't one straight line.
    dz = max(-0.2, min(0.1, st.get("line", -0.20) + 0.20)) * h
    return [
        (0.30 * w, zc + h),
        (0.62 * w, zc + 0.92 * h),
        (0.82 * w, zc + 0.72 * h),
        (0.90 * w + r, zc + 0.62 * h),  # the upper ridge's crest
        (0.95 * w, zc + 0.48 * h),
        (w, zc + 0.20 * h),
        (w + r, zc + 0.06 * h),         # the middle ridge's crest
        (w, zc - 0.10 * h),
        (0.96 * w, zc - 0.24 * h + dz),
        (0.86 * w, zc - 0.56 * h + dz),
        (0.62 * w, zc - 0.86 * h),
        (0.30 * w, zc - h),
    ]


SEGMENT_PARTS = ("back", "back", "ridge", "ridge", "body", "ridge", "ridge", "body", "ledge", "belly", "belly")

# (y, half width, top, bottom), at the drawing's scale: a broad, flat,
# squared-off head with the mouth right across its front, and a heavy body.
_REAL = [
    station(-3.95, 1.14, 0.17, -0.18),  # the flat front, where the mouth is (v13: a quarter wider, and flatter)
    station(-3.86, 1.30, 0.25, -0.26),  # front of the mouth
    station(-3.66, 1.40, 0.35, -0.35),
    station(-3.40, 1.46, 0.46, -0.44),
    station(-3.10, 1.50, 0.56, -0.53),  # mouth corner
    station(-2.80, 1.52, 0.67, -0.59),  # the head stays its widest behind the eyes, so their parked lids stay inside
    station(-2.40, 1.48, 0.80, -0.64),
    station(-1.80, 1.24, 0.94, -0.70),
    station(-1.10, 1.18, 1.00, -0.72),
    station(-0.40, 1.08, 1.00, -0.70),
    station(0.30, 0.94, 0.94, -0.64),
    station(0.95, 0.78, 0.84, -0.56),
    station(1.55, 0.60, 0.70, -0.46),
    station(2.05, 0.44, 0.56, -0.34),
    station(2.45, 0.30, 0.43, -0.22),
    station(2.75, 0.20, 0.33, -0.12),
    station(2.98, 0.14, 0.27, -0.05),
    station(3.14, 0.08, 0.24, 0.00),
    station(3.24, 0.04, 0.23, 0.02),
]


def widen(stations, dw):
    """Each station's half width plus dw(y) (a curve())."""
    return [dict(st, w=st["w"] + dw(st["y"])) for st in stations]


# The Big Friend's build, pushed past the real shark (style.md, "Silhouettes"):
# broadest at the front, the shoulders spread wider behind the flat face and
# the rear slimmed, so from above it's a big friendly tadpole; a big, round,
# ridged back rising behind the flat head; and a sunny forward lean, the tail
# perked up into a tall crescent. The face, ahead of the mouth's corner, is
# left as it was.
# v13: the head is the widest thing on it now (the stations), so the shoulders no longer spread past it and the
# rear slims harder: more tadpole.
WIDTH = curve([(-3.10, 0.0), (-2.40, 0.0), (-1.60, 0.10), (-0.70, 0.02), (0.40, -0.10), (1.50, -0.14),
               (2.50, -0.07), (3.24, 0.0)])
RISE = curve([(-2.90, 0.0), (-1.00, 0.04), (0.80, 0.10), (2.20, 0.24), (3.24, 0.42)])
STATIONS = bend(sculpt(widen(_REAL, WIDTH), [("top", -0.8, 2.3, 0.30), ("bottom", -1.0, 1.8, 0.08)]), RISE)
MOUTH = [(-3.86, -0.08), (-3.66, -0.11), (-3.40, -0.10), (-3.10, -0.02), (-2.95, 0.00)]
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal"): a filter feeder's, with no teeth and no gums. Open,
# a wide tube runs back into a black gullet, each of its three gill arches
# lined with a comb of 28 thin, pale gill rakers (studkit `rakers`, two
# triangles each) leaning back over the dark gap behind it, so it reads as a
# sieve, not a mouthful of teeth: they're a fleshy pale pink, since white ones
# hanging from the roof read as needle teeth. The Big Friend's mouth stays redder (the
# clean ramps, as the blue shark's), and its throat still ends in black.
# The skin walls from the palate's back edge down to the throat at each
# corner stay skin (side_walls=True): dropped, they opened holes in big
# bites and at rest, and most of what shows of them is their outer half,
# which stays skin when they're painted.
DEEP = dict(gums="none", rakers=28, raker_len=0.24, side_walls=True,
            parts=dict(raker="raker", tongue="mouth", lining="gullet", arch="bag", throat="gullet", gullet="gullet"))
# Its eyes sit low, just behind the mouth's corners, so blink lids parked straight
# behind them hung into the open mouth's corners: they wait further back and
# higher (lid_shift, drawn studs: inward, back, up), as the blue shark's do.
LIDS = (0.08, 0.3, 0.18)  # v13: a little inward too, on the wider, flatter head
# Eyes (style.md, "Eyes by shark"): the Big Friend's smiling eyes. Big, round
# and soft, turned a little toward the front, with the lower lids raised in a
# smile, big pupils and three glints; a warm brown iris with a honey ring; thin
# arched brows set high, their inner ends raised.
SHARK = Shark(STATIONS, MOUTH, corner=-3.10, eye=(-3.20, 0.12, 0.24), joints=[-2.40, -0.80, 0.40, 1.40, 2.10, 2.70],
              tail_end=3.14, half_fn=ridged_profile, brow_half=(0.20, 0.045, 0.06), brow_lift=0.03, brow_tilt=12.0,
              scale=SCALE, tile=TILE, arch=0.15, chin=0.96, iris=0.66, pupil=0.42, gaze=(0.25, 0.05),
              lid_rest=(0.0, 0.28), lid_tilt=(0.0, 6.0), gape=55, eye_turn=(-0.16, 0.09), eye_aspect=0.96,
              eye_round=0.55, eye_slant=-4.0, sparkle=3, iris_ring=0.80, brow_curve=0.15, brow_taper=0.8,
              deep_mouth=DEEP, lid_shift=LIDS,
              spine_blend="smooth")
BODY = SHARK.body
HEAD_END = -2.45
GILL_YS = (-2.70, -2.56, -2.42, -2.28, -2.15)
GILL_PLATES = SHARK.plates_under(GILL_YS)  # exactly the plates under the slits, where the ridge's pale line breaks


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if kind == "bottom" or (kind == "side" and k >= 9):
        return "belly"
    if kind == "side" and i in GILL_PLATES and k in (5, 6, 7):
        # The plates under the slits, in the skin's own colour: the slits are built plates, so these share its tiles.
        return "head" if y < HEAD_END else "body"
    p = "back" if kind == "top" else SEGMENT_PARTS[k]
    if p == "ledge":
        return p
    if y < HEAD_END and p in ("back", "body"):
        return "head" if kind == "side" else p
    return p


def _mid(y, share=0.0):
    """A height on the body at y: its centre plus `share` of its half depth."""
    p = BODY.params_at(y)
    return p["zc"] + share * p["h"]


def _side(y, share, inset=0.04):
    """A point on the left flank at y, `share` of the half depth above the centre, set into the skin."""
    z = _mid(y, share)
    return (BODY.surface_x(y, z) - inset, y, z)


def _top(y, inset=0.06):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


# The signature fins are pushed, the small ones kept small (style.md, "Silhouettes").
PECTORAL = curved_fin(_side(-2.14, -0.50), _side(-0.96, -0.56), (3.42, -0.52, _mid(-0.52) - 1.46), bow=0.11,
                      hollow=0.15, tip_chord=0.13, thick=(0.20, 0.05), arc=(0.0, 0.0, -0.16))  # left (+X): big, wide wings
DORSAL = curved_fin(_top(0.10), _top(1.18), (0, 1.12, BODY.top_z(1.0) + 1.36), bow=0.10, hollow=0.18, tip_chord=0.09,
                    thick=(0.22, 0.05))  # tall, set well back, its tip soft
DORSAL2 = curved_fin(_top(2.04, 0.04), _top(2.36, 0.04), (0, 2.36, BODY.top_z(2.2) + 0.26), n=3, bow=0.05, hollow=0.12,
                     tip_chord=0.04, thick=(0.10, 0.04))  # tiny
PELVIC = curved_fin(_side(1.36, -0.62), _side(1.74, -0.62), (0.70, 1.84, BODY.bottom_z(1.7) - 0.26), n=3, bow=0.06,
                    hollow=0.12, tip_chord=0.05, thick=(0.11, 0.04))  # left fin (+X), small
ANAL = curved_fin(_under(2.12, 0.03), _under(2.40, 0.03), (0, 2.42, BODY.bottom_z(2.3) - 0.20), n=3, bow=0.04,
                  hollow=0.10, tip_chord=0.03, thick=(0.10, 0.04))  # tiny
# A tall, broad-bladed crescent, the upper lobe the bigger, both roots running
# past the tail's end so no notch shows between them.
FORK = (0, 3.28, _mid(3.24) + 0.02)  # where both lobes' roots meet, just past the body's end
CAUDAL_UPPER = curved_fin(_top(2.62, 0.02), FORK, (0, 4.24, _mid(3.2) + 2.10), bow=0.12,
                          hollow=0.18, tip_chord=0.11, thick=(0.16, 0.04))
CAUDAL_LOWER = curved_fin(_under(2.74, 0.02), FORK, (0, 3.86, _mid(3.2) - 1.36), bow=0.10,
                          hollow=0.16, tip_chord=0.10, thick=(0.15, 0.04))


def _fins(mb):
    t = SHARK.fin_tile
    for s in (1, -1):
        a, b = ("PectoralL", "PectoralL2") if s > 0 else ("PectoralR", "PectoralR2")

        def pec(p, sp, a=a, b=b):
            if sp < 0.15:
                return {"Chest": 1.0}
            r = W.ramp(sp, 0.5, 0.85)
            return W.mix(({a: 1.0}, 1.0 - r), ({b: 1.0}, r))

        geo.fin(mb, mirror(PECTORAL, s), pec, hint=(0.25 * s, 0, 1), tip_s=0.75, name="pectoral",
                tile=t, cut_edges=True)
        geo.fin(mb, mirror(PELVIC, s), lambda p, sp: SHARK.weights(p), hint=(0.4 * s, 0, 1), tip_s=0.65,
                name="pelvic", tile=t, cut_edges=True)
    geo.fin(mb, DORSAL, lambda p, sp: SHARK.weights(p) if sp < 0.2 else {"Dorsal": 1.0},
            hint=(1, 0, 0), tip_s=0.75, name="dorsal", tile=t, cut_edges=True)
    geo.fin(mb, DORSAL2, lambda p, sp: SHARK.weights(p) if sp < 0.2 else {"Dorsal2": 1.0},
            hint=(1, 0, 0), tip_s=0.75, name="dorsal2", tile=t, cut_edges=True)
    geo.fin(mb, ANAL, lambda p, sp: SHARK.weights(p), hint=(1, 0, 0), tip_s=0.65, name="anal", tile=t, cut_edges=True)

    def lobe(bone):
        def w(p, sp):
            if sp < 0.2:
                return {"Tail": 1.0}
            return W.mix(({"Tail": 1.0}, 1.0 - W.ramp(sp, 0.2, 0.6)), ({bone: 1.0}, W.ramp(sp, 0.2, 0.6)))
        return w

    geo.fin(mb, CAUDAL_UPPER, lobe("TailUpper"), hint=(1, 0, 0), tip_s=0.75, root_cap=True, name="caudal",
            tile=t, cut_edges=True)
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.75, root_cap=True, name="caudal",
            tile=t, cut_edges=True)


def _brows(mb):
    """The shaped brows, laid on the head as Shark.build_eyes lays them.
    studkit.shark.brow() bends a brow along the cross of the head's normal and
    the brow's direction, which points down on the left side, so the left
    brow's arch came out as a dip; the normal is turned over there so both
    brows are mirror images (harmless once brow() itself points it up)."""
    for s in (1, -1):
        c, n, d = SHARK.brow_frame(s)
        if geo.cross(n, d)[2] < 0:
            n = geo.mul(n, -1.0)
        brow(mb, c, n, d, SHARK.brow_half, {"Brow" + ("L" if s > 0 else "R"): 1.0}, curve=SHARK.brow_curve,
             end=SHARK.brow_end, taper=SHARK.brow_taper, tufts=SHARK.brow_tufts, sink=SHARK.brow_sink,
             surface=lambda q, s=s: BODY.surface_frame(q[1], q[2], side=s))


def _slit(mb, y, z, length, lean, width=0.04, floor=8):
    """A gill slit built as thin dark plates (gill_slit) folded onto the skin, one plate per face of the profile
    it crosses: `length` along the profile, centred at (y, z), its top leaning back `lean` degrees, and stopping
    above profile point `floor`, the top of the ledge, so it stays off the pale belly. Stamped slits need untiled
    plates, too big at XL; SHARK.gills' built slit is three straight pieces, which floated up to 0.6 studs off the
    middle ridge's crest, so these fold over it instead."""
    half = SHARK.half_fn(BODY.params_at(y))  # (x, z) down the left side, top first
    arcs = [0.0]
    for (x1, z1), (x2, z2) in zip(half, half[1:]):
        arcs.append(arcs[-1] + math.hypot(x2 - x1, z2 - z1))

    def arc_at(zz):  # how far down the profile height zz lies
        for k, ((_x1, z1), (_x2, z2)) in enumerate(zip(half, half[1:])):
            if z2 <= zz <= z1:
                return arcs[k] + (z1 - zz) / max(1e-9, z1 - z2) * (arcs[k + 1] - arcs[k])
        return arcs[0] if zz > half[0][1] else arcs[-1]

    def z_at(a):
        for k in range(len(half) - 1):
            if arcs[k] <= a <= arcs[k + 1]:
                return half[k][1] + (a - arcs[k]) / max(1e-9, arcs[k + 1] - arcs[k]) * (half[k + 1][1] - half[k][1])
        return half[-1][1]

    mid = arc_at(z)
    top, bottom = mid - 0.5 * length, min(mid + 0.5 * length, arcs[floor] - 0.005)
    cuts = [top] + [a for a in arcs if top < a < bottom] + [bottom]  # a plate per face, folding at the creases
    for s in (1, -1):
        weights = SHARK.weights((s * BODY.surface_x(y, z), y, z))
        for a1, a2 in zip(cuts, cuts[1:]):
            if a2 - a1 < 0.012:
                continue
            ends = [(s * BODY.surface_x(y + (mid - a) * math.tan(math.radians(lean)), z_at(a)),
                     y + (mid - a) * math.tan(math.radians(lean)), z_at(a)) for a in (a1, a2)]
            c = geo.lerp(ends[0], ends[1], 0.5)
            n = BODY.surface_frame(c[1], c[2], side=s)[1]
            u = geo.norm(geo.sub(ends[1], ends[0]))
            b = geo.norm(geo.cross(n, u))
            n = geo.cross(u, b)
            geo.box(mb, geo.add(c, geo.mul(n, 0.002)), (u, b, n),
                    (0.5 * geo.length(geo.sub(ends[1], ends[0])) + 0.004, 0.5 * width, 0.007), weights, "gill_slit",
                    name="gill")


def build(mb):
    # No teeth: a filter feeder. Its open mouth shows the gill rakers instead (DEEP).
    SHARK.build_head(mb, part, bite='none')
    SHARK.build_eyes(mb, brows=False)
    _brows(mb)
    _fins(mb)
    # Gills: Five huge slits, the biggest on any fish, with heavy flaps.
    for y, size in zip(GILL_YS, (1.0, 1.05, 1.05, 1.0, 0.95)):  # each slit at its height on the bent body
        SHARK.gills(mb, (y,), z=0.08 + RISE(y), length=0.40, sizes=(size,), lean=4, flap=0.035, stamp=False)
        _slit(mb, y, 0.08 + RISE(y), 0.40 * size, lean=4)  # built, not stamped: the plates under it share the tiles
    SHARK.finish(mb)


# ---------------------------------------------------------------- rig

BONES = SHARK.bones([
    fin_bone("TailUpper", CAUDAL_UPPER, "Tail"),
    fin_bone("TailLower", CAUDAL_LOWER, "Tail"),
    fin_bone("PectoralL", PECTORAL, "Chest", (0.0, 0.5)),
    fin_bone("PectoralL2", PECTORAL, "PectoralL", (0.5, 1.0)),
    fin_bone("PectoralR", mirror(PECTORAL, -1), "Chest", (0.0, 0.5)),
    fin_bone("PectoralR2", mirror(PECTORAL, -1), "PectoralR", (0.5, 1.0)),
    fin_bone("Dorsal", DORSAL, "Spine2"),  # set back now, over Spine2
    fin_bone("Dorsal2", DORSAL2, "Spine4"),
])

# ---------------------------------------------------------------- sheets

swing, cam = SHARK.swing, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)


def at(x, y, z):
    """A focus point on the drawing, moved with the body's bend (RISE)."""
    return SHARK.at(x, y, z + RISE(y))

_OPEN = SHARK.at(0, SHARK.corner - 0.25, SHARK.mouth_z(SHARK.corner))  # the open mouth's middle (no bend there)
_FAR = 7.0 * (SHARK.corner - SHARK.front) / 0.94 * 1.05  # the pilots' framing, for a mouth this long

CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.2), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=16.0 * SCALE, height=0.8 * SCALE, target=at(0, 0.2, 0.2))  # the top views fit
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 90)}),
    ("TAIL LEFT", pose({"Root": (90, 0, 0)}, swing(60, True))),
    ("TAIL RIGHT", pose({"Root": (90, 0, 0)}, swing(60, False))),
    ("C TURN", pose({"Root": (90, 0, 0), "Chest": (0, 0, 14), "Head": (0, 0, 10)}, swing(44, True))),
    ("PITCH", pose({"Root": (0, 0, 90), "Head": (-10, 0, 0)}, SHARK.pitch(40))),
    ("FRIENDLY", pose({"Root": (-6, 0, 28), "Jaw": (10, 0, 0)}, HAPPY)),
    ("FEEDING", pose({"Root": (-10, 0, 28), "Jaw": (30, 0, 0)}, HAPPY)),
    ("BIG BITE", pose({"Root": (-10, 0, 28)}, SHARK.chomp(), HAPPY)),  # both jaws: the upper swings up too
    ("FINS UP", pose({"Root": (-8, 0, 0)}, SHARK.fins_down(-28),
                     {"PectoralL2": (0, -18, 0), "PectoralR2": (0, 18, 0)})),
]
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (0, 0, -6), "Jaw": (10, 0, 0)}, swing(18, False)),
            focus=at(0, -0.8, 0.2), camera=cam(11.0, 1.4), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, -0.2, 0.4), camera=cam(10.0, 3.2))
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.4, 0.0), camera=cam(4.8, 0.5))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.6, 0.0), camera=cam(5.6, 0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -3.2, 0.0),
         camera=cam(6.2, 0.8)),
    dict(label="FEEDING", pose={"Root": (-10, 0, 30), "Jaw": (30, 0, 0)}, focus=at(0, -3.4, -0.1),
         camera=cam(5.6, 0.8)),
    # The deep mouth, wide open (studkit.shark, deep_mouth), framed by the mouth's length as the pilots' are.
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), HAPPY), focus=_OPEN,
         camera=cam(_FAR, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), HAPPY), focus=_OPEN,
         camera=cam(_FAR, 0.5)),
    # From the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and head how it'd
    # make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), HAPPY),
         focus=at(0, SHARK.corner + 0.2, SHARK.mouth_z(SHARK.corner) + 0.05), camera=cam(_FAR * 1.15 / 1.05, 0.15)),
    dict(label="SPOTS FROM ABOVE", pose={"Root": (0, 0, 160)}, focus=at(0, -0.6, 0.5), camera=cam(6.4, 4.0)),
    dict(label="FLANK RIDGES", pose={"Root": (0, 0, 90)}, focus=at(0, -0.4, 0.1), camera=cam(7.0, 0.6)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 2.8, 0.4), camera=cam(6.8, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.0, 0.3), camera=cam(13.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark', 'rakers': 5}
