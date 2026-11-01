"""Leopard shark: a Small (S) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own, drawn at the template's size and built at
2.12 times it, on shared stud tiles.

The leopard shark (Triakis semifasciata) is a slim houndshark of shallow bays.
It's silvery bronze-grey with bold black saddles across its back and big black
spots along its sides. It has a short, rounded snout, two dorsal fins of
nearly one size, and a long tail. The design pushes those, following
reports/Shark character design appeal.md (the juvenile band: level brows, a
small row of teeth):
- Signature: the leopard coat. Black saddles lie over the back, every other
  plate, and black stud spots are scattered down the flanks.
- Outline (v5, pushed past the real shark): the tier's long, slim swimmer
  in a lively wave, the head lifted and the tail perked up into a long,
  elegant upper lobe over a small lower one. Smooth, round-tipped fins: a
  medium first dorsal with a second nearly as big (the real shark's), and
  broad pectorals. Toned down: small pelvics and anal. The blacktip is its
  opposite, short and deep under one towering fin.
- Silvery bronze with gold eyes.
- Eyes and brows (v6): big, round eyes squeezed into a smile by raised lower
  lids, big pupils with three glints in a sunny gold iris, and soft charcoal
  brows in a high arch: beaming.
- Mouth (v8): a clean deep mouth, as befits a sunny shark: no gum ridge and no
  spare rows, but a trough of a lower jaw, fleshy corners and a ridged throat
  into black, with its easy grin of neat teeth.

Size (proposed): 2.12 times the lemon shark's drawing. Axes: the shark faces
-Y, +Z is up, and its left side is +X.
"""
from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, station

NAME = "leopard-shark"
OBJECT_NAME = "LeopardShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Sun-Chaser (sunny): sociable and bright, round smiling eyes that sparkle under arched "
               "brows, an easy grin of neat teeth, head up")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 179
SCALE = 2.122002  # S: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
TILE = 1.2  # shared stud tile size in built studs

PALETTE = {
    "body": (174, 168, 156),     # silvery bronze-grey
    "back": (160, 154, 142),
    "head": (174, 168, 156),
    "saddle": (52, 48, 46),      # the signature: black saddles
    "ledge": (150, 144, 132),
    "belly": (242, 240, 234),
    "jaw": (236, 234, 228),
    "gills": (174, 168, 156),
    "fin": (162, 156, 144),
    "fin_tip": (162, 156, 144),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (246, 190, 28),  # sunny golden yellow
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),
    "brow": (96, 88, 80),        # soft charcoal: dark enough to read, light enough to stay sunny
    "lid": (174, 168, 156),
    "lash": (60, 56, 50),
    "gum": (150, 56, 76),
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_pupil", "eye_hi", "brow", "lid", "lash",
                 "mouth", "tongue", "gum", "gullet"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "saddle", "ledge", "belly", "jaw", "fin", "fin_tip"],
                  variants=3, seed=SEED)

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
SPOTS = dict(_FIELD, fill=(0.4, 0.9), drop=0.7, chance=1.0, color=(44, 40, 38))  # black spots, as studs
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "saddle": dict(field=dict(_FIELD, chance=1.0), alpha=(0.65, 0.95)),  # a dark part: stronger
    "body": dict(field=SPOTS, alpha=_SOLID),
    "head": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "ledge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: the v4 shape, a short,
# rounded snout and a long, low, slim body on a long tail.
_REAL = [
    station(-3.90, 0.10, 0.07, -0.05),  # a short, rounded snout
    station(-3.76, 0.26, 0.18, -0.14),
    station(-3.56, 0.40, 0.30, -0.23),
    station(-3.30, 0.50, 0.40, -0.30),  # front of the mouth
    station(-3.00, 0.56, 0.48, -0.36),
    station(-2.70, 0.60, 0.54, -0.40),  # mouth corner
    station(-2.30, 0.62, 0.58, -0.43),
    station(-1.70, 0.62, 0.60, -0.44),
    station(-1.05, 0.59, 0.59, -0.42),
    station(-0.40, 0.54, 0.55, -0.39),
    station(0.25, 0.47, 0.50, -0.34),
    station(0.90, 0.39, 0.43, -0.28),
    station(1.50, 0.31, 0.37, -0.22),
    station(2.05, 0.24, 0.31, -0.16),
    station(2.55, 0.18, 0.26, -0.10),  # a long, slim tail stock
    station(2.95, 0.13, 0.23, -0.05),
    station(3.25, 0.09, 0.21, -0.01),
    station(3.42, 0.04, 0.20, 0.01),
]
# The Sun-Chaser, pushed past the real shark (style.md, "Silhouettes"): the
# tier's long, slim swimmer. Behind the chest it's an eighth slimmer, the
# tail stock slimmer still, and it swims in a lively wave: the head lifted,
# the body dipping behind the first dorsal and the tail perked up into a long
# upper lobe. The blacktip is its opposite, short and deep.
SLIM = curve([(-2.00, 1.0), (-0.60, 0.88), (2.60, 0.82)])
RISE = curve([(-3.90, 0.23), (-2.70, 0.14), (-1.20, 0.0), (0.60, -0.11), (2.10, -0.03), (3.42, 0.30)])
STATIONS = bend(sculpt([dict(st, w=st["w"] * SLIM(st["y"]), h=st["h"] * SLIM(st["y"])) for st in _REAL],
                       [("top", -1.00, 1.50, 0.05), ("top", 2.50, 0.90, -0.04), ("bottom", 2.50, 0.90, -0.03)]),
               RISE)
MOUTH = lift([(-3.30, -0.15), (-3.00, -0.21), (-2.70, -0.15), (-2.54, -0.11)], RISE)
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "Currently a lot of them look like they just have flaps
# especially for the lower jaw on big bites"): the sun-chaser is sunny, not a
# menace, so its mouth is clean, with no gum ridge and no spare rows ("doesnt
# need to have gums or thick gums for all sharks"), but it gets the same trough
# of a lower jaw, fleshy corners and ridged throat as the hunters. Its throat
# runs into black (DEEP_PARTS), and its tongue is the mouth's red.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and dropped
# they left holes beside the jaw at rest: side_walls paints each wall's
# inner half, which shows only inside the open mouth, as the throat, and
# its outer half, the skin closing the jaw's seam at rest, stays skin.
DEEP = dict(gums="none", side_walls="gullet",
            parts=dict(tongue="mouth", lining="gullet", arch="bag", throat="gullet", gullet="gullet"))
# The blink lids wait hidden in the head behind the eyes (lid_park). With the
# mouth open wide their tips poked through its roof, so they wait higher
# (lid_shift, drawn studs: inward, back, up) and close as before.
LIDS = (0.0, 0.0, 0.1)
# Eyes (style.md, "Personality"): the Sun-Chaser's, beaming. Big, round, soft
# eyes squeezed up from below by smiling lower lids, big pupils sparkling with
# three glints in a sunny gold iris, and arched brows raised over them.
SHARK = Shark(STATIONS, MOUTH, corner=-2.70, eye=(-3.05, 0.18 + RISE(-3.05), 0.215),
              joints=[-2.45, -0.90, 0.25, 1.20, 2.10, 2.90], tail_end=3.30, brow_half=(0.20, 0.028, 0.06),
              brow_lift=0.0, brow_tilt=10.0, scale=SCALE, tile=TILE, iris=0.68, pupil=0.46, gaze=(0.3, 0.15),
              lid_rest=(0.0, 0.34), gape=60, eye_round=0.56, sparkle=3, brow_curve=0.18, brow_taper=0.8,
              brow_turn=10.0, deep_mouth=DEEP, lid_shift=LIDS)
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
TAIL_END = STATIONS[-1]["y"]
HEAD_END = -2.45
GILL_YS = (-2.42, -2.32, -2.22, -2.12, -2.03)
GILL_PLATES = SHARK.plates_under(GILL_YS)


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if kind == "bottom" or k >= 5:
        return "belly"
    if i in GILL_PLATES and k in (2, 3):
        return "gills"
    if k == 4:
        return "ledge"
    if kind == "top" or k <= 1:
        if y < HEAD_END:
            return "head"
        return "saddle" if i % 2 == 0 else "back"  # saddles over every other plate
    return "head" if y < HEAD_END else "body"


def _flank(y, f, inset=0.04):
    """A point on the left flank (+X) at y, f of the way from the body's centre
    line to its top (f > 0) or bottom (f < 0), set into the skin."""
    p = BODY.params_at(y)
    z = p["zc"] + f * p["h"]
    return (BODY.surface_x(y, z) - inset, y, z)


def _top(y, inset=0.06):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


def _zc(y):
    return BODY.params_at(y)["zc"]


# Smooth, rounded fins for a friendly swimmer: a medium dorsal with a round
# top and a second nearly as big (the real shark's two near-equal dorsals),
# broad pectorals with round tips swept back a little, small pelvics and
# anal, and the signature pushed: a long, elegant upper tail lobe sweeping up
# and back over a small lower one.
PECTORAL = curved_fin(_flank(-2.34, -0.50), _flank(-1.66, -0.58), (1.66, -1.24, _zc(-2.0) - 0.64), bow=0.12,
                      hollow=0.05, tip_chord=0.22, thick=(0.16, 0.05),
                      arc=(0.0, 0.0, -0.04))  # left (+X): broad, its tip round
DORSAL = curved_fin(_top(-1.32), _top(-0.42), (0, -0.62, BODY.top_z(-0.90) + 0.80), n=5, bow=0.14, hollow=0.04,
                    tip_chord=0.20, thick=(0.17, 0.05))  # medium, its top round
DORSAL2 = curved_fin(_top(1.12, 0.05), _top(1.82, 0.05), (0, 1.62, BODY.top_z(1.45) + 0.68), n=4, bow=0.12,
                     hollow=0.04, tip_chord=0.17, thick=(0.15, 0.05))  # nearly as big
PELVIC = curved_fin(_flank(0.32, -0.62), _flank(0.80, -0.62), (0.60, 0.86, BODY.bottom_z(0.80) - 0.22), n=3,
                    bow=0.08, hollow=-0.05, tip_chord=0.10, thick=(0.11, 0.04))  # left fin (+X)
ANAL = curved_fin(_under(1.66, 0.03), _under(2.06, 0.03), (0, 2.02, BODY.bottom_z(1.90) - 0.20), n=3, bow=0.06,
                  hollow=0.0, tip_chord=0.08, thick=(0.10, 0.04))
CAUDAL_UPPER = curved_fin(_top(2.74, 0.02), (0, TAIL_END - 0.02, _zc(TAIL_END) + 0.04),
                          (0, TAIL_END + 1.24, _zc(TAIL_END) + 1.02), n=6, bow=0.08, hollow=0.12, tip_chord=0.10,
                          thick=(0.14, 0.04))  # the long, elegant upper lobe
CAUDAL_LOWER = curved_fin(_under(2.92, 0.02), (0, TAIL_END - 0.02, _zc(TAIL_END)),
                          (0, TAIL_END + 0.14, _zc(TAIL_END) - 0.44), n=3, bow=0.06, hollow=0.10, tip_chord=0.07,
                          thick=(0.12, 0.04))  # small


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
        geo.fin(mb, mirror(PELVIC, s), lambda p, sp: SHARK.weights(p), hint=(0.3 * s, 0, 1), tip_s=0.65,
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
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.65, root_cap=True, name="caudal",
            tile=t, cut_edges=True)


def build(mb):
    # The last upper teeth at each corner are left out (end, 2026-11-01): in BIG BITE 3/4 the far corner's stood
    # out past the stretched cheek.
    SHARK.build_head(mb, part, upper=(0.09, 0.13), lower=(0.09, 0.14), bite='overbite',
                     upper_style=dict(end=0.12))
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five small slits, the last two over the pectoral fin.
    SHARK.gills(mb, GILL_YS, z=0.04 + RISE(GILL_YS[2]), length=0.26, sizes=(0.85, 0.9, 0.9, 0.8, 0.7), lean=8,
                flap=0.018, drop=0.05)
    SHARK.finish(mb)


# ---------------------------------------------------------------- rig

BONES = SHARK.bones([
    fin_bone("TailUpper", CAUDAL_UPPER, "Tail"),
    fin_bone("TailLower", CAUDAL_LOWER, "Tail"),
    fin_bone("PectoralL", PECTORAL, "Chest", (0.0, 0.5)),
    fin_bone("PectoralL2", PECTORAL, "PectoralL", (0.5, 1.0)),
    fin_bone("PectoralR", mirror(PECTORAL, -1), "Chest", (0.0, 0.5)),
    fin_bone("PectoralR2", mirror(PECTORAL, -1), "PectoralR", (0.5, 1.0)),
    fin_bone("Dorsal", DORSAL, "Chest"),
    fin_bone("Dorsal2", DORSAL2, "Spine3"),
])

# ---------------------------------------------------------------- sheets

swing, at, cam = SHARK.swing, SHARK.at, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)

CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, 0.3, 0.2), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=14.5 * SCALE, height=0.8 * SCALE, target=at(0, 0.3, 0.2))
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
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (-4, 0, -6), "Jaw": (10, 0, 0)}, swing(18, False)),
            focus=at(0, -0.4, 0.15), camera=cam(11.6, 1.4), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, 0.0, 0.2), camera=cam(10.0, 3.2))
EXPRESSIONS = SHARK.expressions(focus=at(*lift((0, -3.0, 0.05), RISE)), camera=cam(4.2, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(*lift((0, -3.2, 0.0), RISE)), camera=cam(4.8, 0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(*lift((0, -2.9, 0.0), RISE)),
         camera=cam(5.6, 0.6)),
    dict(label="BITE", pose={"Root": (0, 0, 0), "Jaw": (GAPE, 0, 0)}, focus=at(*lift((0, -3.0, -0.15), RISE)), camera=cam(4.6, 0.3)),
    # The deep mouth, wide open (studkit.shark, deep_mouth).
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -2.95, 0.06),
         camera=cam(5.4, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -2.95, 0.06),
         camera=cam(5.6, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -2.80, 0.04),
         camera=cam(5.4, 0.15)),
    dict(label="COAT FROM ABOVE", pose={"Root": (0, 0, 180)}, focus=at(0, 0.0, 0.1), camera=cam(6.6, 7.0)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 3.3, 0.6), camera=cam(6.8, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.3, 0.15), camera=cam(13.5, 0.3)),
]
