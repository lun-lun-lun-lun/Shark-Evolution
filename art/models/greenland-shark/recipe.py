"""Greenland shark: an Extra Large (XL) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own. Drawn at the template's scale and built at
6.56 times it (XL: each tier is 1.2 x 3.2^(1/6), about 1.46, times the one
below; user, 2026-10-31), on shared stud tiles of 3.0 studs in 1 variant,
small faces included; its frost keeps v7's patches. Its gill slits are built
as thin dark plates on the skin, so the plates under them share the tiles.

The real Greenland shark (Somniosus microcephalus) lives for centuries in the
cold, dark Arctic: a slow, heavy, cylindrical body, a short rounded snout,
tiny eyes, small dorsal fins, no anal fin, a short tail with a long upper
lobe, and a dark grey-brown skin. Many carry a glowing copepod on each eye,
which may lure prey. The design pushes those, following
reports/Shark character design appeal.md (the adult band):
- Signature: the ancient one. Frost on its back and fin tips, and a glowing
  lure dangling from each eye (GLOW_PARTS), like the real shark's copepods.
- Outline, pushed (v6): an old back stooped in one long arc, so the short,
  round head droops in front of it and the tail sags behind; a thick, lumpy
  cylinder with a heavy belly that stays thick far back, into a stubby tail;
  and everything else toned down: tiny, rounded paddle fins (two little
  dorsals, small pectorals and pelvics, no anal fin) and a short tail with a
  small lower lobe. Nothing tall about it.
- Dark slate-brown, with pale, cloudy blue eyes.
- Eyes (v7): the Ancient's calm, cloudy eyes, the smallest in its tier: wide,
  narrowed by heavy, level lids above and below, with tiny pupils in a pale,
  milky iris, a whiter haze round them and one glint; long, bushy, silver old
  brows, nearly level and drooping a little at their ends.
- Mouth (v9): a deep mouth with light gums: a thin pink gum line and one
  spare row; thin needles above and broad, oblique blades below that overlap
  into one cutting edge, as a real Greenland shark's do; a trough of a lower
  jaw, fleshy corners and a ridged throat into black.
- v14 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): older and heavier. A heavy
  old jaw sags under the mouth, a fifth deeper, into jowls; the belly sags
  twice as far, widest and deepest mid-body, under a higher stoop; the tail
  droops further and is smaller, with an old nick out of its upper lobe; the
  snout is blunter. Both rows of teeth are solid and show at rest: 18
  slender fangs above (were 40 flat needles) over one interlocked band of
  19 broad blades, each leaning hard toward the mouth's corner onto the
  next. Old scars: three long scratches down the right flank and two on the
  left of the tail stock, a pale grey darker than the frost. The small
  cloudy eyes, the silver brows, the lures and the frost are as they were.

Size (proposed): 51.0 studs. Axes: the shark faces -Y, +Z is up, and its left
side is +X.
"""
import bisect
import random

from studkit import body, geo
from studkit import weights as W
from studkit.shark import (Shark, bend, brow, curve, curved_fin, fin_bone, gill_slit, mirror, pose, sculpt, station,
                           torn)

NAME = "greenland-shark"
OBJECT_NAME = "GreenlandShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Ancient (sage): heavy calm lids over cloudy eyes with tiny pupils, bushy silver old brows, a faint "
               "wise smile with needle tips, a slight hunch")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 1139  # new stud patches: its old map was flagged (the user, 2026-11-06: "fix the flagged sharks and remaining risks"; AGENTS.md, "Uploading to Roblox")
FIXED_SEED = 139  # what its shape and chunks keep, so the mesh and SectionData stay as they were
SCALE = 6.559406  # XL: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
# 1 variant, since its strips and fin edges were cut to tile size (2026-10-31), 2 no longer fit at XL.
# 3.0 studs since the deep mouth (v9): at 2.8 it came to 5,650 triangles (toolkit.md, "Fewer, wider tiles").
TILE = 3.0  # shared stud tile size in built studs

PALETTE = {
    "back": (70, 68, 74),        # dark slate-brown
    "body": (84, 82, 88),
    "head": (84, 82, 88),
    "frost": (214, 228, 238),    # the signature: Arctic frost
    "ledge": (66, 64, 70),
    "belly": (150, 148, 152),
    "jaw": (142, 140, 146),
    "fin": (74, 72, 78),
    "fin_tip": (214, 228, 238),  # frosted fin tips
    "lure_stalk": (190, 170, 150),
    "lure": (150, 255, 210),     # the glowing copepod lures on its eyes
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (244, 246, 246),
    "eye_iris": (140, 184, 210),  # pale, milky blue: cloudy old eyes
    "eye_ring": (194, 218, 232),   # a milky haze round the tiny pupil
    "eye_pupil": (50, 58, 72),
    "eye_hi": (250, 250, 248),
    "brow": (168, 168, 174),      # silver old brows: lighter than its dark head, darker than its frost
    "lid": (84, 82, 88),
    "lash": (34, 32, 38),
    "scar": (150, 154, 166),      # old scars, a pale grey on the dark slate: darker than its frost, so they read apart
    "gum": (200, 118, 128),      # a thin, duller flesh-pink gum line (light gums)
    "gill_slit": (29, 29, 31),   # the slits, built as thin dark plates on the skin
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow", "lid",
                 "lash", "mouth", "tongue", "lure_stalk", "lure", "gum", "gill_slit", "gullet", "scar"]
GLOW_PARTS = ["lure"]
GLOW_STRENGTH = 0.6
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "frost", "ledge", "belly", "jaw", "fin", "fin_tip"],
                  variants=1, seed=SEED, ngons=True)

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.65, 0.95)  # studs show less on a dark body
_FAINT = (0.35, 0.60)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "head": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "frost": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "ledge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_FAINT),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: a short, rounded snout
# and a thick cylinder of a body.
_REAL = [
    station(-3.95, 0.38, 0.24, -0.24),  # the short, rounded snout (v14: blunter)
    station(-3.84, 0.62, 0.48, -0.44),
    station(-3.66, 0.80, 0.66, -0.60),
    station(-3.42, 0.92, 0.78, -0.82),  # front of the mouth: a heavy old jaw under it, sagging into jowls
    station(-3.14, 1.01, 0.88, -0.96),
    station(-2.84, 1.07, 0.96, -1.04),
    station(-2.54, 1.10, 1.02, -1.06),  # mouth corner
    station(-2.20, 1.12, 1.06, -1.04),
    station(-1.60, 1.14, 1.10, -1.00),
    station(-0.90, 1.14, 1.10, -0.96),
    station(-0.20, 1.10, 1.06, -0.92),
    station(0.50, 1.00, 0.98, -0.84),
    station(1.15, 0.84, 0.86, -0.70),
    station(1.70, 0.64, 0.70, -0.54),
    station(2.15, 0.44, 0.54, -0.37),
    station(2.50, 0.28, 0.40, -0.22),
    station(2.75, 0.18, 0.30, -0.11),
    station(2.92, 0.11, 0.25, -0.04),
    station(3.04, 0.05, 0.22, 0.01),
]


def widen(stations, dw):
    """Each station's half width plus dw(y) (a curve())."""
    return [dict(st, w=st["w"] + dw(st["y"])) for st in stations]


# The Ancient's build, pushed past the real shark (style.md, "Silhouettes"):
# an old back stooped in a hunch, the centreline arched so the head droops in
# front of it and the tail sags behind; a thick, lumpy cylinder that stays
# thick far back, into a stubby tail; and tiny fins. The face, to just behind
# the mouth's corner, is left as it was.
WIDTH = curve([(-2.30, 0.0), (-1.20, 0.04), (0.40, 0.04), (1.40, 0.08), (2.20, 0.10), (2.80, 0.07), (3.04, 0.04)])
RISE = curve([(-2.40, 0.0), (-1.20, 0.14), (-0.20, 0.18), (1.00, 0.07), (2.10, -0.13), (3.04, -0.32)])
STATIONS = sculpt(widen(_REAL, WIDTH), [
    ("top", -0.90, 1.70, 0.38),                                 # the stooped back, one long arc
    ("bottom", -0.30, 1.60, 0.40),                              # a heavy old belly, sagging deepest mid-body (v14)
    ("width", -0.30, 1.60, 0.10),
    ("top", 0.70, 0.55, 0.07), ("top", 1.85, 0.50, 0.05),      # old lumps along the back
    ("bottom", 0.80, 0.60, 0.06),
    ("top", 2.20, 1.00, 0.10), ("bottom", 2.20, 1.00, 0.08),   # a thick tail stock
])
STATIONS = bend(STATIONS, RISE)
MOUTH = [(-3.42, -0.30), (-3.14, -0.40), (-2.84, -0.43), (-2.54, -0.37), (-2.38, -0.31)]
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal and menacing"): the lower jaw a trough, fleshy
# corners, and a ridged throat into black. Light gums, a thin pink gum line and
# one spare row: the Ancient is a calm sage, not a villain ("doesnt need to
# have gums or thick gums for all sharks").
# Painted darker the deeper it goes (DEEP_PARTS), as on the great white: red at
# the lips, then dark, then black, so the open mouth reads as a hole ringed by
# pink gums and white teeth, even on phones that draw no shadows.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and dropped
# they left holes beside the jaw at rest: side_walls paints each wall's
# inner half, which shows only inside the open mouth, as the throat, and
# its outer half, the skin closing the jaw's seam at rest, stays skin.
DEEP = dict(gums="light", side_walls="gullet",
            parts=dict(palate=("bag", "gullet"), gum_in=("mouth", "bag"), ridge=("mouth", "bag"),
                       wall=("mouth", "bag", "gullet"), floor=("bag", "gullet"), tongue="bag", lining="gullet",
                       arch="bag", throat="gullet", gullet="gullet", fold="gum"))
# Its teeth (user, 2026-10-31: "teeth shapes specifc to the shark"): a real
# Greenland shark has thin, pointed teeth above and broad, flat blades below,
# each lower one's point turned hard toward the mouth's corner, so they overlap
# into one cutting edge. The needles tip back into the mouth (hook); the
# blades lean steeply toward the corners (rake), nearly lying along the jaw.
# v14: both rows are solid. Half as many needles, each a slender fang that curves in (dagger); the blades are
# pyramids thick at the root, still leaning hard toward the corners so each lies on the next, one interlocked band,
# and they show at rest now (a grin, where the overbite hid them).
NEEDLES = dict(hook=8, end=0.12, form="dagger", bend=0.3, thick=0.7)  # end: the last needles at each corner left out
BLADES = dict(rake=48, form="blade", thick=0.5)
# Eyes (style.md, "Eyes by shark"): the Ancient's calm, cloudy eyes. Small and
# wide, narrowed by heavy, level lids above and below; tiny pupils in a pale,
# milky iris with a whiter haze round them, one glint and a steady gaze; long,
# bushy, silver old brows, drooping a little at their ends.
SHARK = Shark(STATIONS, MOUTH, corner=-2.54, eye=(-3.05, 0.34, 0.15), joints=[-2.20, -0.50, 0.50, 1.30, 2.00, 2.50],
              tail_end=2.95, brow_half=(0.25, 0.050, 0.06), brow_lift=0.04, brow_tilt=2.0, scale=SCALE, tile=TILE,
              arch=0.35, chin=0.7, iris=0.64, pupil=0.18, gaze=(0.1, -0.2), lid_rest=(0.34, 0.14), lid_tilt=(0.0, 0.0),
              gape=55, eye_aspect=1.18, eye_round=0.40, sparkle=1, iris_ring=0.70, brow_curve=0.04, brow_end=-0.16,
              brow_taper=1.15, brow_tufts=4, deep_mouth=DEEP, slot_close=0.25,
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body


def _on_head(p, *_):
    """A head part's weights: it rides whichever jaw carries the skin under it (studkit.shark.Shark.jaw_mix)."""
    return SHARK.jaw_mix({"Head": 1.0}, p)
HEAD_END = -2.25
GILL_YS = (-2.10, -1.96, -1.84, -1.72, -1.61)  # the slits, built on the skin (the plates under them share its tiles)
FROST_CHANCE = 0.35  # share of the back's plates that are frosted
# The frost keeps v7's patches. Frost is drawn per plate, and the bigger shark has many more, smaller plates, which
# broke it into a busy checker; so each plate takes the draw of the v7 plate it lies on (v7: built at 2.48832 times
# the template on 1.8-stud tiles).
_V7_LOFT, _V7_COUNTS, _ = body.refine(SHARK.stations, SHARK.half_fn, 1.8 / 2.48832)
_V7_YS = [st["y"] for st in _V7_LOFT]


def _v7_plate(kind, y, j):
    """The v7 plate (ring i, edge j) under a face at y on ring edge j, for the frost's draw."""
    i = max(0, min(len(_V7_YS) - 2, bisect.bisect_right(_V7_YS, y) - 1))
    n, n7 = sum(SHARK.counts) + 1, sum(_V7_COUNTS) + 1  # points in each half ring, now and in v7
    if kind == "top":
        return i, 2 * n7 - 1
    r = j if j < n - 1 else 2 * n - 2 - j  # the refined segment, counted down the +X side
    k = SHARK.seg_map[r]
    share = (r - SHARK.seg_map.index(k) + 0.5) / SHARK.counts[k]  # how far down profile segment k it lies
    r7 = sum(_V7_COUNTS[:k]) + min(_V7_COUNTS[k] - 1, int(share * _V7_COUNTS[k]))
    return i, (r7 if j < n - 1 else 2 * n7 - 2 - r7)


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if kind == "bottom" or k >= 5:
        return "belly"
    if k == 4:
        return "ledge"
    if kind == "top" or k <= 1:
        i7, j7 = _v7_plate(kind, y, j)
        if random.Random(FIXED_SEED * 7919 + i7 * 101 + j7).random() < FROST_CHANCE:
            return "frost"
        return "head" if y < HEAD_END else "back"
    return "head" if y < HEAD_END else "body"


def _lures(mb):
    """A copepod dangling from the bottom of each eye, its tip glowing."""
    for s in (1, -1):
        base, _u, v, out = SHARK.eye_frame(s)
        top = geo.add(base, geo.add(geo.mul(v, -0.10), geo.mul(out, 0.02)))
        mid = geo.add(top, (0.04 * s, 0.06, -0.20))
        tip = geo.add(mid, (0.02 * s, 0.10, -0.18))
        geo.limb(mb, [top, mid, tip], (0.025, 0.022, 0.018), _on_head, "lure_stalk", name="lure")
        geo.box(mb, tip, ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.045, 0.045, 0.045), _on_head, "lure",
                name="lure")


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


# Tiny, rounded, stubby fins on the big old body: everything toned down but
# the hunch (style.md, "Silhouettes"). Still chunky, so they read as a toy's.
PECTORAL = curved_fin(_side(-1.96, -0.56), _side(-1.44, -0.62), (1.62, -1.30, _mid(-1.3) - 1.02), n=4, bow=0.10,
                      hollow=-0.22, tip_chord=0.16, thick=(0.18, 0.05), arc=(0.0, 0.0, -0.05))  # left (+X): a round paddle
DORSAL = curved_fin(_top(-0.26), _top(0.36), (0, 0.32, BODY.top_z(0.1) + 0.44), n=4, bow=0.12, hollow=-0.18,
                    tip_chord=0.13, thick=(0.17, 0.05))  # two small, rounded humps of fins
DORSAL2 = curved_fin(_top(1.02), _top(1.56), (0, 1.54, BODY.top_z(1.3) + 0.40), n=4, bow=0.12, hollow=-0.16,
                     tip_chord=0.12, thick=(0.15, 0.05))
PELVIC = curved_fin(_side(1.46, -0.64), _side(1.86, -0.64), (0.82, 1.96, BODY.bottom_z(1.9) - 0.18), n=3, bow=0.08,
                    hollow=-0.18, tip_chord=0.08, thick=(0.12, 0.04))  # left fin (+X), tiny; no anal fin
# Short and stubby: a blunt upper lobe and a small lower one, rounded, both
# roots running past the tail's end so no notch shows between them.
FORK = (0, 3.08, _mid(3.04) + 0.02)  # where both lobes' roots meet, just past the body's end
# v14: smaller still, with an old nick out of the upper lobe.
CAUDAL_UPPER = torn(curved_fin(_top(2.34, 0.02), FORK, (0, 3.70, _mid(3.0) + 0.92), n=4, bow=0.10,
                               hollow=-0.10, tip_chord=0.16, thick=(0.17, 0.05)), [(0.60, 0.5, 0.2)])
CAUDAL_LOWER = curved_fin(_under(2.46, 0.02), FORK, (0, 3.24, _mid(3.0) - 0.62), n=3, bow=0.08,
                          hollow=-0.14, tip_chord=0.12, thick=(0.15, 0.05))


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

    def lobe(bone):
        def w(p, sp):
            if sp < 0.2:
                return {"Tail": 1.0}
            return W.mix(({"Tail": 1.0}, 1.0 - W.ramp(sp, 0.2, 0.6)), ({bone: 1.0}, W.ramp(sp, 0.2, 0.6)))
        return w

    geo.fin(mb, CAUDAL_UPPER, lobe("TailUpper"), hint=(1, 0, 0), tip_s=0.80, root_cap=True, name="caudal",
            tile=t, cut_edges=True)
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.80, root_cap=True, name="caudal",
            tile=t, cut_edges=True)


def _brows(mb):
    """The shaped brows, laid on the head as Shark.build_eyes lays them.
    studkit.shark.brow() bends a brow along the cross of the head's normal and
    the brow's direction, which points down on the left side, so the left
    brow's tufts hung under it, toward the eye; the normal is turned over
    there so both brows are mirror images (harmless once brow() itself points
    it up)."""
    for s in (1, -1):
        c, n, d = SHARK.brow_frame(s)
        if geo.cross(n, d)[2] < 0:
            n = geo.mul(n, -1.0)
        brow(mb, c, n, d, SHARK.brow_half, {"Brow" + ("L" if s > 0 else "R"): 1.0}, curve=SHARK.brow_curve,
             end=SHARK.brow_end, taper=SHARK.brow_taper, tufts=SHARK.brow_tufts, sink=SHARK.brow_sink,
             surface=lambda q, s=s: BODY.surface_frame(q[1], q[2], side=s))


def build(mb):
    # The Ancient's faint smile with needle tips (v14): 18 slender fangs above (NEEDLES), where v9 had 40 flat
    # needles, over one interlocked band of 19 broad, oblique blades (BLADES), on a heavy old jaw.
    SHARK.build_head(mb, part, upper=(0.08, 0.20), lower=(0.24, 0.20), bite='grin', count=20, shrink=0.15,
                     upper_style=NEEDLES, lower_style=BLADES)
    SHARK.build_eyes(mb, brows=False)
    _brows(mb)
    _lures(mb)
    _fins(mb)
    # Gills: Five small openings low on the neck.
    for y, size in zip(GILL_YS, (0.7, 0.75, 0.75, 0.7, 0.65)):  # each slit at its height on the hunched body
        SHARK.gills(mb, (y,), z=0.10 + RISE(y), length=0.36, sizes=(size,), lean=6, flap=0.016,
                    stamp=False, slit="gill_slit")  # built slits: stamped ones need untiled plates, too big at XL
    # Old scars (v14): centuries of them. Three long scratches down the right flank, under the frost, and two on
    # the left side of the tail stock, each a thin plate in two pieces.
    for y, z, length, lean, side in ((-0.74, 0.34, 0.62, 50, -1), (-0.46, 0.28, 0.84, 50, -1),
                                     (-0.20, 0.32, 0.56, 50, -1), (1.50, 0.16, 0.50, -35, 1),
                                     (1.74, 0.10, 0.40, -35, 1)):
        zz = z + RISE(y)
        pt, n = BODY.surface_frame(y, zz, side=side)
        gill_slit(mb, lambda yy, z2, side=side: BODY.surface_frame(yy, z2, side=side), pt, n, length, 0.04, lean,
                  side, SHARK.weights(pt), "scar", segments=2)
    SHARK.finish(mb)


# ---------------------------------------------------------------- rig

BONES = SHARK.bones([
    fin_bone("TailUpper", CAUDAL_UPPER, "Tail"),
    fin_bone("TailLower", CAUDAL_LOWER, "Tail"),
    fin_bone("PectoralL", PECTORAL, "Chest", (0.0, 0.5)),
    fin_bone("PectoralL2", PECTORAL, "PectoralL", (0.5, 1.0)),
    fin_bone("PectoralR", mirror(PECTORAL, -1), "Chest", (0.0, 0.5)),
    fin_bone("PectoralR2", mirror(PECTORAL, -1), "PectoralR", (0.5, 1.0)),
    fin_bone("Dorsal", DORSAL, "Spine1"),
    fin_bone("Dorsal2", DORSAL2, "Spine2"),
])

# ---------------------------------------------------------------- sheets

swing, cam = SHARK.swing, SHARK.cam


def at(x, y, z):
    """A focus point on the drawing, moved with the body's bend (RISE)."""
    return SHARK.at(x, y, z + RISE(y))


ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)

CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.2), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=16.0 * SCALE, height=0.8 * SCALE, target=at(0, -0.1, 0.2))  # the top views fit
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 90)}),
    ("TAIL LEFT", pose({"Root": (90, 0, 0)}, swing(60, True))),
    ("TAIL RIGHT", pose({"Root": (90, 0, 0)}, swing(60, False))),
    ("C TURN", pose({"Root": (90, 0, 0), "Chest": (0, 0, 14), "Head": (0, 0, 10)}, swing(44, True))),
    ("PITCH", pose({"Root": (0, 0, 90), "Head": (-10, 0, 0)}, SHARK.pitch(40))),
    ("FRIENDLY", pose({"Root": (-6, 0, 28), "Jaw": (10, 0, 0)}, HAPPY)),
    ("ANGRY BITE", pose({"Root": (-10, 0, 28), "Jaw": (GAPE, 0, 0)}, ANGRY)),
    ("BIG BITE", pose({"Root": (-10, 0, 28)}, SHARK.chomp(), ANGRY)),  # both jaws: the upper swings up too
    ("FINS UP", pose({"Root": (-8, 0, 0)}, SHARK.fins_down(-28),
                     {"PectoralL2": (0, -18, 0), "PectoralR2": (0, 18, 0)})),
]
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (0, 0, -6), "Jaw": (10, 0, 0)}, swing(18, False)),
            focus=at(0, -0.8, 0.3), camera=cam(11.0, 1.2), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, -0.2, 0.5), camera=cam(10.0, 3.2))
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.1, 0.2), camera=cam(4.6, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.3, 0.1), camera=cam(5.6, 0.5)),
    dict(label="EYE LURE", pose={"Root": (-4, 0, 14)}, focus=at(-0.95, -3.0, 0.0), camera=cam(2.6, 0.2)),
    dict(label="BITE", pose={"Root": (-10, 0, 30), "Jaw": (GAPE, 0, 0)}, focus=at(0, -3.0, -0.9), camera=cam(8.6, 0.8)),
    # The deep mouth, wide open (studkit.shark, deep_mouth).
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -2.79, -0.50),
         camera=cam(9.8, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -2.79, -0.50),
         camera=cam(9.8, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -2.42, -0.30),
         camera=cam(8.6, 0.15)),
    dict(label="FROST FROM ABOVE", pose={"Root": (0, 0, 160)}, focus=at(0, -0.6, 0.6), camera=cam(6.4, 4.0)),
    dict(label="FLANK", pose={"Root": (0, 0, 90)}, focus=at(0, -0.2, 0.2), camera=cam(7.4, 0.6)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 2.8, 0.4), camera=cam(6.8, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.0, 0.3), camera=cam(13.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark', 'seed': FIXED_SEED}
