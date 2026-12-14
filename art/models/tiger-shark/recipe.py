"""Tiger shark: a Large (L) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own. Drawn at the template's scale and built at
4.50 times it (L: each tier is 1.2 x 3.2^(1/6) times the one below; user,
2026-10-31), on shared stud tiles: 1.9 studs, 3 variants, with its small
faces (nose dome, fin tips, caps) on the tiles too. The gill slits are built
as thin dark plates on the skin, so the plates under them share the tiles;
the bars still stop above them.

The real tiger shark (Galeocerdo cuvier) eats almost anything: a broad, blunt,
nearly square snout over a wide mouth, dark vertical bars down its back (the
"tiger" stripes, boldest when young), a slender tail with a long, pointed
upper lobe, and a grey-green back over a pale belly. The design pushes those,
following reports/Shark character design appeal.md (the juvenile band):
- Signature: dark tiger bars down the back and upper flanks, and a wide,
  square head with a wide mouth, for a shark that eats anything.
- Outline (v6, pushed past the real shark): a big, broad, deep skull behind
  a rounded nose, a round, full belly hanging low under a level back, and a
  long, hard taper to a thin tail stock that perks up into a long, whippy,
  needle-pointed upper lobe. Broad paddle pectorals and a broad dorsal whose
  back edge curves in. Toned down: the second dorsal, anal and pelvic fins
  and the lower lobe, all small.
- Grey-green over cream.
- Eyes and brows (v8): lit up at food, hungry rather than innocent: wide
  open and tipped up, big dilated cat's pupils with one glint in a
  yellow-green iris round a gold ring, under raised, arched brows that taper
  to a hungry flick.
- Mouth (v10): a deep mouth with light gums: a thin pink gum line and one
  spare row behind big cockscomb teeth, each leaning toward its corner with
  a notch and hooked into the mouth (a can opener); a trough of a lower jaw,
  fleshy corners and a ridged throat into black.
- v14 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): the widest grin of its tier,
  nearly as wide as the head and running back behind the eye, on a heavy jaw
  deep under the front of the mouth, its lips parted nearly to the corner; 21
  solid cockscombs (two-cusped blades, thick at the root, the tall cusp raked
  toward the corner), a third bigger than before, standing on a pink gum
  (the lower rim is gum now, so white teeth no longer stand on white skin;
  the upper gum line stays thin and there is still one spare row); the skull
  wider and squarer at the snout, the belly rounder and lower, the tail stock
  thinner and the upper lobe a quarter longer, so it is a wedge that ends in
  a whip where the great white is a humped torpedo. The gills and pectorals
  moved back behind the new corner.

Size (proposed): 42.6 studs, its long tail included. Axes: the shark faces -Y, +Z is up, and its left
side is +X.
"""
from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, mirror, pose, sculpt, station

NAME = "tiger-shark"
OBJECT_NAME = "TigerShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Bottomless Foodie (foodie): eyes lit up at food, wide open with big dilated pupils and one"
               " glint, raised brows with a hungry flick, a huge grin of hooked can-opener teeth and a round belly")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 113
SCALE = 4.502893  # L: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
TILE = 1.9  # shared stud tile size in built studs

PALETTE = {
    "back": (118, 130, 116),     # grey-green
    "body": (136, 148, 132),
    "head": (136, 148, 132),
    "bar": (62, 68, 62),         # the signature: dark tiger bars
    "ledge": (110, 120, 106),
    "belly": (238, 236, 222),
    "jaw": (232, 230, 216),
    "gill_slit": (48, 52, 46),   # the slits, built as thin dark plates on the skin
    "fin": (122, 134, 118),
    "fin_tip": (104, 114, 100),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (168, 204, 48),  # yellow-green, lit up at food
    "eye_ring": (250, 196, 40),  # a gold ring round the pupil
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),
    "brow": (62, 68, 62),
    "lid": (136, 148, 132),
    "lash": (50, 54, 48),
    "gum": (200, 118, 128),      # a thin, duller flesh-pink gum line (light gums)
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow", "lid",
                 "lash", "mouth", "tongue", "gum", "gill_slit", "gullet"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "bar", "ledge", "belly", "jaw", "fin", "fin_tip"],
                  variants=3, seed=SEED, ngons=True)

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "head": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "bar": dict(field=dict(_FIELD, chance=1.0), alpha=(0.65, 0.95)),
    "ledge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: a broad, flat head with
# a square front, then even gaps down the body, so the bars come out even.
_REAL = [
    station(-3.95, 0.50, 0.14, -0.14),  # the square snout, wide even at its tip
    station(-3.86, 0.70, 0.30, -0.28),
    station(-3.68, 0.86, 0.46, -0.44),
    station(-3.42, 0.97, 0.60, -0.72),  # front of the mouth: a deep, heavy chin under it (v14)
    station(-3.12, 1.05, 0.72, -0.82),
    station(-2.80, 1.10, 0.82, -0.88),
    station(-2.48, 1.12, 0.90, -0.90),
    *[station(-2.14 + 0.34 * k, w, t, b) for k, (w, t, b) in enumerate([  # the first is the mouth corner (v14)
        (1.12, 0.96, -0.90), (1.11, 0.99, -0.88), (1.09, 1.01, -0.86), (1.06, 1.01, -0.83),
        (1.02, 1.00, -0.80), (0.97, 0.97, -0.77), (0.91, 0.93, -0.73), (0.84, 0.88, -0.67),
        (0.76, 0.82, -0.61), (0.67, 0.75, -0.54), (0.58, 0.67, -0.47), (0.49, 0.59, -0.40),
        (0.40, 0.51, -0.33), (0.31, 0.43, -0.25), (0.23, 0.35, -0.17)])],
    station(2.85, 0.13, 0.26, -0.06),
    station(3.02, 0.07, 0.23, -0.01),
    station(3.12, 0.03, 0.22, 0.02),
]


def _widen(stations, k):
    """Each station's half width times k(y)."""
    return [dict(st, w=st["w"] * k(st["y"])) for st in stations]


# The foodie's build, pushed past the real shark (style.md, "Silhouettes"): a
# big, broad, deep skull behind a rounded nose, a round, full belly hanging low
# under a level back, then a long, hard taper to a thin tail stock that perks
# up into the whip of a tail. The face's eyes, brows, mouth and teeth are as
# they were, on the bigger head.
WIDE = curve([(-3.95, 1.20), (-2.60, 1.22), (-1.80, 1.08), (-0.50, 1.10), (0.60, 0.98), (1.70, 0.76),
              (3.12, 0.66)])
RISE = curve([(-2.0, 0.0), (-0.6, 0.0), (0.8, 0.02), (1.9, 0.08), (2.7, 0.17), (3.12, 0.24)])
# v14: the skull wider still against a rounder, lower belly and a thinner tail stock (WIDE, and the last
# three bumps), so from above and from the side it is a wedge: all head and belly, then a whip.
STATIONS = bend(sculpt(_widen(_REAL, WIDE), [("top", -3.30, 0.90, 0.11), ("bottom", -0.30, 1.80, 0.56),
                                              ("top", 1.90, 1.50, -0.23), ("bottom", 1.80, 1.30, -0.12),
                                              ("width", -0.40, 1.50, 0.08)]), RISE)
# v14: the mouth runs back to the station behind the eye, a grin nearly as wide as the head and as long as it.
MOUTH = [(-3.42, -0.24), (-3.12, -0.34), (-2.80, -0.38), (-2.48, -0.36), (-2.14, -0.25), (-1.98, -0.19)]
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal and menacing"): the lower jaw a trough, fleshy
# corners, and a ridged throat into black. Light gums, a thin pink gum line and
# one spare row: the foodie is the tier's biggest eater, toothy but no villain
# ("doesnt need to have gums or thick gums for all sharks").
# v14: the lower rim is painted gum (gums="realistic" paints it; gum= and rows=
# keep the light level's thin upper gum and single spare row): on the wider
# jaw the rim showed as a broad white band, and white teeth on it didn't read.
# Painted darker the deeper it goes (DEEP_PARTS), as on the great white: red at
# the lips, then dark, then black, so the open mouth reads as a hole ringed by
# pink gums and white teeth, even on phones that draw no shadows.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and dropped
# they left holes beside the jaw at rest: side_walls paints each wall's
# inner half, which shows only inside the open mouth, as the throat, and
# its outer half, the skin closing the jaw's seam at rest, stays skin.
DEEP = dict(gums="realistic", gum=0.18, rows=1, side_walls="gullet",
            parts=dict(palate=("bag", "gullet"), gum_in=("mouth", "bag"), ridge=("mouth", "bag"),
                       wall=("mouth", "bag", "gullet"), floor=("bag", "gullet"), tongue="bag", lining="gullet",
                       arch="bag", throat="gullet", gullet="gullet", fold="gum"))
# Cockscomb teeth (user, 2026-10-31: "teeth shapes specifc to the shark"): a
# tiger shark's are broad, notched blades that lean toward the mouth's corners,
# made for cutting through shells. Each leans toward its corner (rake), splits
# into two cusps with the corner's one lower (the notch) and tips into the
# mouth (hook). teeth() lays the cusps out one way round the whole lip, so the
# notch faces the corner on the right side, the one the hero and close-ups
# show, and the front on the left.
# v14: solid (form="blade", thick at the root), fewer and bigger, the biggest a little way round from the front.
COMB = dict(rake=30, cusps=2, cusp_heights=[0.55, 1.0], hook=8, form="blade", thick=0.5,
            profile=[(0.0, 0.85), (0.2, 1.0), (0.75, 0.85), (1.0, 0.55)])
# Eyes and brows (user, 2026-10-31: "I wanna see the eyes changed per shark"): lit up at food, but a big hunter's,
# hungry rather than innocent. Bigger eyes, turned a little more forward and wide open (no resting lids), tipped
# up at the back with harder corners; big dilated cat's pupils locked ahead on the food, with one glint (the user
# took one off: "take one sparkle off the lemon and tiger shark"), in a
# yellow-green iris round a gold ring; thick, raised, arched brows that taper to a hungry flick at the back.
SHARK = Shark(STATIONS, MOUTH, corner=-2.14, eye=(-3.00, 0.22, 0.245), joints=[-2.02, -0.70, 0.30, 1.10, 1.80, 2.40],
              tail_end=2.90, eye_turn=(-0.14, 0.09), brow_half=(0.23, 0.055, 0.065), brow_lift=0.06, brow_tilt=10.0,
              scale=SCALE, tile=TILE, arch=0.35, chin=0.95, iris=0.68, pupil=0.50, pupil_aspect=0.8, gaze=(0.5, 0.0),
              palate_lip="gum", gape=85, eye_round=0.34, eye_slant=8.0, sparkle=1, iris_ring=0.86, brow_curve=0.12,
              brow_end=0.16, brow_taper=0.6, brow_turn=14.0,  # brow_turn: on this head brow_tilt alone read as a V
              deep_mouth=DEEP, slot_close=0.2, hinge=(0.55, 0.5, 0.5),
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HEAD_END = -2.20
GILLS = (-2.38, -1.02)  # 0.4 past the first and last slit: plain skin there, so the bars stop above the slits
BAR_FROM, BAR_STEP = -2.14, 0.68  # a dark bar in every other station gap behind the head


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if kind == "bottom" or k >= 5:
        return "belly"
    if GILLS[0] < y < GILLS[1] and k in (2, 3):
        return "head" if y < HEAD_END else "body"  # on the shared tiles: the slits are built on top
    upper = kind == "top" or k <= 3
    if upper and y > BAR_FROM and (y - BAR_FROM) % BAR_STEP < BAR_STEP / 2:
        return "bar"
    if k == 4:
        return "ledge"
    if kind == "top" or k <= 1:
        return "head" if y < HEAD_END else "back"
    return "head" if y < HEAD_END else "body"


def _side(y, z, inset=0.04):
    """A point on the left flank at (y, z), set into the skin."""
    return (BODY.surface_x(y, z) - inset, y, z)


def _top(y, inset=0.06):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


# The signature fins are pushed, the small ones kept small (style.md, "Silhouettes").
PECTORAL = curved_fin(_side(-1.92, -0.50), _side(-0.90, -0.64), (2.24, -0.96, -1.50), bow=0.10, hollow=0.08,
                      tip_chord=0.20, thick=(0.20, 0.05), arc=(0.0, 0.0, -0.06))  # left (+X): broad paddles
DORSAL = curved_fin(_top(-1.16), _top(0.46), (0, 0.80, BODY.top_z(-0.3) + 1.36), n=6, bow=0.08, hollow=0.28,
                    tip_chord=0.06, thick=(0.22, 0.05))  # a broad base, its back edge curving in
DORSAL2 = curved_fin(_top(1.86, 0.04), _top(2.10, 0.04), (0, 2.12, BODY.top_z(1.98) + 0.22), n=3, bow=0.04,
                     hollow=0.15, tip_chord=0.04, thick=(0.09, 0.04))  # tiny
PELVIC = curved_fin(_side(1.02, BODY.bottom_z(1.02) + 0.10), _side(1.36, BODY.bottom_z(1.36) + 0.10),
                    (0.58, 1.44, BODY.bottom_z(1.36) - 0.24), n=3, bow=0.06, hollow=0.15, tip_chord=0.05,
                    thick=(0.09, 0.03))  # left fin (+X): small
ANAL = curved_fin(_under(1.86, 0.03), _under(2.10, 0.03), (0, 2.08, BODY.bottom_z(1.98) - 0.18), n=3, bow=0.04,
                  hollow=0.12, tip_chord=0.03, thick=(0.08, 0.03))  # tiny
CAUDAL_UPPER = curved_fin(_top(2.42, 0.02), (0, 3.04, RISE(3.04) + 0.14), (0, 5.50, 2.14), n=6, bow=0.05,
                          hollow=0.12, tip_chord=0.02, thick=(0.15, 0.04),
                          arc=(0.0, 0.0, -0.12))  # the long whip of a lobe, flicking up to a needle point
CAUDAL_LOWER = curved_fin(_under(2.56, 0.02), (0, 3.06, RISE(3.06) + 0.10), (0, 3.40, -0.62), n=3, bow=0.05,
                          hollow=0.16, tip_chord=0.04, thick=(0.13, 0.04))  # short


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

    geo.fin(mb, CAUDAL_UPPER, lobe("TailUpper"), hint=(1, 0, 0), tip_s=0.70, root_cap=True, name="caudal",
            tile=t, cut_edges=True)
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.50, root_cap=True, name="caudal",
            tile=t, cut_edges=True)


def build(mb):
    # The foodie's huge grin (v10): cockscombs (COMB), wider and taller than v9's
    # plain blades (0.15 by 0.22) but split in two, so the great white's
    # triangles stay the tier's biggest. The lower row leans less and doesn't
    # hook, so it stands up in the slot at rest.
    # v14: solid, and a third bigger on the heavier jaw, so fewer go round the longer grin; the side teeth
    # stay big (shrink). Broad as they are tall: the great white's are still the tier's tallest.
    SHARK.build_head(mb, part, upper=(0.36, 0.31), lower=(0.32, 0.27), bite='grin', shrink=0.15, upper_style=COMB,
                      lower_style=dict(COMB, rake=20, hook=0, square=True, stand=0.35))
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five slits behind the mouth's corner, the last over the pectoral fin's root.
    SHARK.gills(mb, (-1.98, -1.85, -1.72, -1.59, -1.42), z=0.10, length=0.40,
                sizes=(0.85, 0.95, 1.0, 0.95, 0.8), lean=10, flap=0.024, drop=0.04,
                stamp=False, slit="gill_slit")  # built slits: stamped ones need untiled plates, too big at L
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
    fin_bone("Dorsal2", DORSAL2, "Spine4"),
])

# ---------------------------------------------------------------- sheets

swing, at, cam = SHARK.swing, SHARK.at, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)

CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.2), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=17.0 * SCALE, height=0.8 * SCALE, target=at(-0.8, 0, 0.5))  # side-on, y runs along -x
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
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (0, 0, -6)}, swing(18, False)),
            focus=at(0, -0.6, 0.3), camera=cam(11.0, 1.2), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, 0.0, 0.5), camera=cam(10.0, 3.2))
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.0, 0.2), camera=cam(4.6, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.2, 0.1), camera=cam(5.4, 0.6)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -2.9, 0.1),
         camera=cam(6.2, 0.8)),
    dict(label="BITE", pose={"Root": (-10, 0, 30), "Jaw": (GAPE, 0, 0)}, focus=at(0, -2.9, -0.8), camera=cam(8.6, 0.8)),
    # The deep mouth, wide open (studkit.shark, deep_mouth).
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -2.73, -0.38),
         camera=cam(8.8, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -2.73, -0.38),
         camera=cam(8.8, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -2.28, -0.28),
         camera=cam(9.2, 0.15)),
    dict(label="TIGER BARS", pose={"Root": (0, 0, 160)}, focus=at(0, 0.0, 0.5), camera=cam(6.0, 3.0)),
    dict(label="FLANK", pose={"Root": (0, 0, 90)}, focus=at(0, 0.0, 0.2), camera=cam(7.0, 0.5)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 3.7, 1.0), camera=cam(9.0, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.8, 0.4), camera=cam(16.0, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark'}
