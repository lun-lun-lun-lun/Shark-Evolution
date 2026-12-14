"""Nurse shark: a Medium (M) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own, drawn at the template's size and built at
3.09 times it, on shared stud tiles.

The nurse shark (Ginglymostoma cirratum) is a big, slow carpet shark that
rests on the bottom by day and sucks prey out of crevices at night. It has a
broad, blunt head with small eyes, a small mouth near its front with two
fleshy barbels like a moustache, both dorsal fins far back, rounded fins, and
a long tail whose upper lobe makes up a quarter of its length. It's a plain,
warm brown. The design pushes those, following
reports/Shark character design appeal.md (the juvenile band):
- Signature: the moustache. Two thick barbels hang from the front of the
  snout, and a sleepy face of small eyes under drooping brows.
- Outline (v5, an exaggerated napper): pushed are a slumped bean-bag of a
  body, its belly sagging deep and spreading wide in the middle under a flat
  back; two big, round dorsals of nearly the same size far back, leaning back
  lazily; big, floppy paddle pectorals drooping like a sleeper's arms; and a
  long, low tail drooping behind with hardly any lower lobe. The broad, blunt
  head stays as it was. The mako is a sleek speedster, the bull shark a humped
  brawler, and the goblin a long blade of a snout.
- Plain warm brown, a cream belly and soft brown eyes.
- Eyes and brows (v6, "eyes changed per shark", user 2026-10-31): the
  laziest eyes in M, half shut under heavy lids that droop at the back, the
  soft cocoa iris (a milky caramel ring) drifting down with one glint, under
  thin brows that arch over the eye and droop at the back.
- Mouth (v8): a clean deep mouth, as befits the laziest shark: no gum ridge and
  no spare rows, but a trough of a lower jaw, fleshy corners and a ridged
  throat into black, with its small, hidden teeth.
- v13 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): a small-mouthed shark is told
  apart by not having the grin, so the mouth is half as long, all of it ahead
  of the eyes under the snout, on a head a fifth broader and flatter, a wide
  shovel; its 37 little teeth are solid (it had 55 flat ones). The rest goes
  into the outline: the belly sags a third deeper and spreads wider, both
  dorsals sit a quarter of a stud further back, the tail droops further under
  an upper lobe half again as long, and the moustache is a third thicker and
  longer, drooping out to the sides and back round the mouth like a walrus's.

Size (proposed): 3.09 times the lemon shark's drawing. Axes: the shark faces
-Y, +Z is up, and its left side is +X.
"""
from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, station

NAME = "nurse-shark"
OBJECT_NAME = "NurseShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Napper (chill): the laziest, heavy drooping lids under drooping brows, eyes drifting down, a "
               "slack mouth under its moustache, belly sagging")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 193
SCALE = 3.09114  # M: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
TILE = 1.2  # shared stud tile size in built studs

PALETTE = {
    "body": (178, 138, 98),      # warm brown
    "back": (160, 122, 86),
    "head": (178, 138, 98),
    "ledge": (150, 114, 80),
    "belly": (238, 222, 198),
    "jaw": (232, 216, 192),
    "gills": (178, 138, 98),
    "fin": (166, 128, 90),
    "fin_tip": (166, 128, 90),
    "barbel": (196, 154, 112),   # the signature: a moustache of barbels
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (150, 104, 70),  # a soft cocoa brown
    "eye_ring": (198, 152, 104),  # a lighter, milky caramel round the pupil: drowsy and glassy
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),
    "brow": (104, 76, 52),
    "lid": (178, 138, 98),
    "lash": (90, 66, 46),
    "gum": (150, 56, 76),
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow",
                 "lid", "lash", "mouth", "tongue", "barbel", "gum", "gullet"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "ledge", "belly", "jaw", "fin", "fin_tip"],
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
    "ledge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: a broad, blunt head,
# a heavy front, and a long tail. v13: the head a fifth broader and flatter
# behind the eyes, a wide shovel, and the mouth half as long, all of it ahead
# of the eyes under the snout, where the head is still narrow: a small mouth on
# a big head, the nurse shark's own look.
_RAW = [
    station(-3.80, 0.34, 0.10, -0.10),  # a broad, blunt, rounded snout
    station(-3.66, 0.56, 0.21, -0.18),
    station(-3.50, 0.67, 0.29, -0.24),  # front of the mouth: small, right under the snout
    station(-3.36, 0.74, 0.34, -0.28),
    station(-3.22, 0.79, 0.39, -0.31),  # mouth corner, ahead of the eye
    station(-2.98, 0.89, 0.45, -0.36),
    station(-2.65, 0.98, 0.51, -0.42),
    station(-2.10, 1.01, 0.58, -0.48),  # the head's broadest, at the gills
    station(-1.45, 0.92, 0.64, -0.50),
    station(-0.80, 0.76, 0.66, -0.48),
    station(-0.15, 0.66, 0.62, -0.43),
    station(0.50, 0.54, 0.55, -0.36),
    station(1.10, 0.42, 0.47, -0.28),
    station(1.70, 0.31, 0.39, -0.20),
    station(2.25, 0.22, 0.31, -0.13),
    station(2.75, 0.15, 0.25, -0.07),
    station(3.15, 0.10, 0.21, -0.02),
    # The tail runs on into the long upper lobe and tapers out inside it.
    station(3.45, 0.06, 0.19, 0.01),
    station(3.62, 0.03, 0.18, 0.02),
]
_REAL = sculpt(_RAW, [('bottom', -0.8, 1.2, 0.08)])  # the v4 shape


def _fatten(stations, y, reach, k):
    """Widen the body by up to k (a share of its width) around y: a bean-bag's spread."""
    out = []
    for st in stations:
        t = max(0.0, 1.0 - abs(st["y"] - y) / reach)
        out.append(dict(st, w=st["w"] * (1.0 + k * t * t * (3.0 - 2.0 * t))))
    return out


# The napper, pushed past the real shark: slumped like a bean-bag, its belly
# sagging deep in the middle under a flat back and spreading wide, and its long
# tail drooping behind. The rise is 0 over the head, so the face is as it was.
# v13: the belly sags a third deeper and spreads wider, and the tail droops further.
RISE = curve([(-2.6, 0.0), (-1.0, 0.0), (0.6, -0.06), (2.0, -0.20), (3.62, -0.42)])
STATIONS = bend(sculpt(_fatten(_REAL, -0.4, 1.8, 0.17),
                       [("bottom", -0.40, 1.95, 0.50), ("top", -0.6, 1.6, -0.04)]), RISE)
MOUTH = [(-3.50, -0.12), (-3.36, -0.17), (-3.22, -0.17), (-3.10, -0.15)]
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "Currently a lot of them look like they just have flaps
# especially for the lower jaw on big bites"): the napper is the laziest shark
# of all, not a menace, so its mouth is clean, with no gum ridge and no spare
# rows ("doesnt need to have gums or thick gums for all sharks"), but it gets
# the same trough of a lower jaw, fleshy corners and ridged throat as the
# hunters. Its throat runs into black (DEEP_PARTS), and its tongue is the
# mouth's red.
# Its palate's edge has few points, so the skin walls from it down to the
# throat at each corner were wide pale slabs beside the throat in a big
# bite: side_walls=False leaves them out, and the jaw's skin and the cheek
# close the outside.
DEEP = dict(gums="none", side_walls=False,
            parts=dict(tongue="mouth", lining="gullet", arch="bag", throat="gullet", gullet="gullet"))
SHARK = Shark(STATIONS, MOUTH, corner=-3.22, eye=(-3.08, 0.20, 0.15), joints=[-2.80, -1.20, 0.10, 1.10, 2.10, 3.00],
              tail_end=3.50, eye_turn=(-0.10, 0.14), brow_half=(0.25, 0.04, 0.055), brow_lift=0.0, brow_tilt=6.0,
              brow_curve=0.10, brow_end=-0.40, brow_taper=0.7, scale=SCALE, tile=TILE, arch=0.35, chin=0.75,
              iris=0.66, pupil=0.46, iris_ring=0.76, gaze=(-0.1, -0.7), lid_rest=(0.56, 0.06), lid_tilt=(-14.0, 0.0),
              eye_aspect=1.18, eye_round=0.52, eye_slant=-10.0, sparkle=1, rest_gape=4, gape=50, deep_mouth=DEEP,
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body


def _on_head(p, *_):
    """A head part's weights: it rides whichever jaw carries the skin under it (studkit.shark.Shark.jaw_mix)."""
    return SHARK.jaw_mix({"Head": 1.0}, p)
HEAD_END = -2.80
GILL_YS = (-2.74, -2.63, -2.52, -2.43, -2.38)  # the fourth and fifth almost touch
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
        return "head" if y < HEAD_END else "back"
    return "head" if y < HEAD_END else "body"


def _barbels(mb):
    """The signature: two thick barbels hang from the front of the snout, like a moustache. v13: a third thicker
    and a third longer, and they droop out to the sides and back round the little mouth, a walrus moustache;
    longer and straight down they read as a pair of legs."""
    for s in (1, -1):
        geo.limb(mb, [(0.17 * s, -3.72, -0.12), (0.36 * s, -3.68, -0.30), (0.52 * s, -3.58, -0.47),
                      (0.60 * s, -3.42, -0.58)],
                 (0.078, 0.066, 0.048, 0.026), _on_head, "barbel", overlap=0.012, name="barbel")


def _side(y, z, inset=0.04):
    """A point on the left flank at (y, z), set into the skin."""
    return (BODY.surface_x(y, z) - inset, y, z)


def _top(y, inset=0.06):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


def _mid(y):
    return BODY.params_at(y)["zc"]


# Big, soft, rounded paddles (style.md, "Silhouettes"): two big dorsals of
# nearly the same size far back (v13: a quarter of a stud further still, so
# the long front half of the back is bare), floppy pectorals drooping like a
# sleeper's arms, and a long, low tail fin with hardly any lower lobe, drooping
# behind (v13: half again as long).
PECTORAL = curved_fin(_side(-2.46, -0.36, 0.07), _side(-1.50, -0.46, 0.07), (2.00, -1.60, -1.16), bow=0.12, hollow=-0.28,
                      tip_chord=0.34, thick=(0.17, 0.05), arc=(0.0, 0.0, -0.18))  # left (+X): floppy paddles
DORSAL = curved_fin(_top(0.44), _top(1.32), (0, 1.22, BODY.top_z(0.88) + 0.92), bow=0.14, hollow=-0.28,
                    tip_chord=0.26, thick=(0.17, 0.05))  # big and round, far back, leaning back lazily
DORSAL2 = curved_fin(_top(1.70, 0.05), _top(2.42, 0.05), (0, 2.34, BODY.top_z(2.06) + 0.80), bow=0.14, hollow=-0.28,
                     tip_chord=0.24, thick=(0.15, 0.05))  # nearly as big, further back
PELVIC = curved_fin(_side(0.30, BODY.bottom_z(0.30) + 0.10), _side(1.00, BODY.bottom_z(1.00) + 0.10),
                    (0.96, 0.92, BODY.bottom_z(0.70) - 0.34), n=4, bow=0.12, hollow=-0.26, tip_chord=0.22,
                    thick=(0.13, 0.05))  # left fin (+X): rounded, under the first dorsal
ANAL = curved_fin(_under(1.80, 0.03), _under(2.34, 0.03), (0, 2.26, BODY.bottom_z(2.06) - 0.30), n=4, bow=0.12,
                  hollow=-0.24, tip_chord=0.18, thick=(0.12, 0.05))
CAUDAL_UPPER = curved_fin(_top(2.66, 0.02), (0, 3.44, _mid(3.44)), (0, 4.90, RISE(4.90) + 0.22), n=6, bow=0.05,
                          hollow=-0.06, tip_chord=0.34, thick=(0.15, 0.05))  # long and low: a third of its length
CAUDAL_LOWER = curved_fin(_under(2.96, 0.02), (0, 3.40, _mid(3.40) - 0.02), (0, 3.42, BODY.bottom_z(3.40) - 0.14),
                          n=3, bow=0.04, hollow=0.0, tip_chord=0.14, thick=(0.10, 0.04))  # hardly any lower lobe


def _fins(mb):
    t = SHARK.fin_tile
    for s in (1, -1):
        a, b = ("PectoralL", "PectoralL2") if s > 0 else ("PectoralR", "PectoralR2")

        def pec(p, sp, a=a, b=b):
            if sp < 0.15:
                return {"Chest": 1.0}
            r = W.ramp(sp, 0.5, 0.85)
            return W.mix(({a: 1.0}, 1.0 - r), ({b: 1.0}, r))

        geo.fin(mb, mirror(PECTORAL, s), pec, hint=(0.2 * s, 0, 1), tip_s=0.75, name="pectoral", tile=t, cut_edges=True)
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
    # v13: the little teeth it shows when it opens are solid (blades, thick at the root), a fifth wider.
    T = dict(form="blade", thick=0.5)
    SHARK.build_head(mb, part, upper=(0.085, 0.09), lower=(0.085, 0.10), bite='closed', upper_style=T, lower_style=T)
    _barbels(mb)
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five small slits, the fourth and fifth almost touching, over the pectoral fin.
    SHARK.gills(mb, GILL_YS, z=0.02, length=0.28, sizes=(0.85, 0.9, 0.9, 0.75, 0.7), lean=6, flap=0.018, drop=0.04)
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
    fin_bone("Dorsal2", DORSAL2, "Spine3"),
])

# ---------------------------------------------------------------- sheets

swing, at, cam = SHARK.swing, SHARK.at, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)


def here(y, z):
    """A focus point drawn on the v4 body, moved with the bend."""
    return at(*lift((0, y, z), RISE))

CAMERA = dict(distance=21.5 * SCALE, height=1.0 * SCALE, target=at(0, 0.4, 0.0), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=16.0 * SCALE, height=0.8 * SCALE, target=at(0, 0.5, 0.0))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 90)}),
    ("TAIL LEFT", pose({"Root": (90, 0, 0)}, swing(60, True))),
    ("TAIL RIGHT", pose({"Root": (90, 0, 0)}, swing(60, False))),
    ("C TURN", pose({"Root": (90, 0, 0), "Chest": (0, 0, 14), "Head": (0, 0, 10)}, swing(44, True))),
    ("RESTING ON THE BOTTOM", pose({"Root": (0, 0, 90)}, SHARK.lids(upper=True), SHARK.fins_down(14))),
    ("FRIENDLY", pose({"Root": (-6, 0, 28), "Jaw": (10, 0, 0)}, HAPPY)),
    ("ANGRY BITE", pose({"Root": (-10, 0, 28), "Jaw": (GAPE, 0, 0)}, ANGRY)),
    ("BIG BITE", pose({"Root": (-10, 0, 28)}, SHARK.chomp(), ANGRY)),  # both jaws: the upper swings up too
    ("FINS UP", pose({"Root": (-8, 0, 0)}, SHARK.fins_down(-28),
                     {"PectoralL2": (0, -18, 0), "PectoralR2": (0, 18, 0)})),
]
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (4, 0, -6), "Jaw": (10, 0, 0)}, swing(18, False)),
            focus=at(0, -0.2, 0.0), camera=cam(12.0, 1.4), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, 0.3, 0.2), camera=cam(11.0, 3.4))
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.1, 0.0), camera=cam(4.2, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.3, -0.1), camera=cam(4.8, 0.4)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -3.0, -0.1),
         camera=cam(5.6, 0.6)),
    dict(label="BITE", pose={"Root": (0, 0, 0), "Jaw": (GAPE, 0, 0)}, focus=at(0, -3.2, -0.2), camera=cam(4.8, 0.3)),
    # The deep mouth, wide open (studkit.shark, deep_mouth), framed for the broad, blunt head.
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -3.23, -0.12),
         camera=cam(5.0, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -3.23, -0.12),
         camera=cam(5.2, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -3.00, -0.14),
         camera=cam(5.0, 0.15)),
    dict(label="DORSALS FAR BACK", pose={"Root": (0, 0, 90)}, focus=here(1.4, 0.5), camera=cam(6.8, 0.8)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=here(3.4, 0.3), camera=cam(8.0, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.5, 0.0), camera=cam(15.0, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark'}
