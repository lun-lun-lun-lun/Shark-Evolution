"""Mako shark: a Medium (M) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own. Drawn at the template's scale and built at
3.09 times it, M's scale since the tiers were spread out, on shared stud tiles.

The real shortfin mako (Isurus oxyrinchus) is the fastest shark: a pointed,
conical snout, a deep torpedo of a body that narrows to a thin tail stock with
a keel on each side, a crescent tail with nearly equal lobes, long narrow
pectorals, an electric blue back over a white belly, and slender teeth that
show even with its mouth shut. The design pushes those, following
reports/Shark character design appeal.md (the juvenile band):
- Signature: built for speed. A bullet of a body with a needle-sharp snout and
  a big crescent tail, in electric blue over white with a sharp line between.
- Outline (v6, an exaggerated missile): pushed are a needle snout drawn longer
  than the real one, a back arched high over a deep middle, the thinnest tail
  stock in its tier with big keels, pitched up in a tense forward lean, the
  biggest crescent tail in M, a tall dorsal blade swept hard back, and long,
  narrow pectorals swept back like a jet's wings. Toned down: the second
  dorsal, anal and pelvic fins are tiny.
- Slender, pointed teeth show at rest.
- Eyes and brows (v7, "eyes changed per shark", user 2026-10-31): cocky
  almond eyes tipped up hard at the back and narrowed by both lids, a huge
  near-black iris with an electric navy ring and one cool glint, under thin
  brows that taper to a flick.
- Pattern: a bright speed stripe along each upper flank, from the gills to the
  tail stock.
- Mouth (v9): a deep mouth with realistic gums: the daggers in thick pink gums
  with two spare rows folded behind each, a trough of a lower jaw, fleshy
  corners and a ridged throat into black.
- v15 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): the snout a longer cone to a
  point (first drawn out to a needle, then shortened on review: it read as a bill); a deeper, wider chest over a thinner tail stock; a crescent
  half again as big; a chin under the front of the mouth, the mouth run back
  behind the eye and its lips parted nearly to the corner; and 33 solid
  daggers (they were 73 flat ones), curved in, uneven, the longest a little way
  round from the front, with the two front lower ones long enough to stand up
  into the upper jaw: the snaggle no other shark has.

Size (proposed): 27.5 studs, the extra in the snout and the tail. Axes: the shark faces -Y, +Z is up, and its left
side is +X.
"""
from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, station

NAME = "mako-shark"
OBJECT_NAME = "MakoShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Hotshot (ace): cocky almond eyes narrowed and tipped up, huge dark irises with a navy ring and "
               "one cool glint, thin flicked brows, a one-sided smirk and long daggers jutting from its grin")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 101
SCALE = 3.09114  # M: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
TILE = 1.2  # shared stud tile size in built studs

PALETTE = {
    "back": (44, 76, 168),       # electric indigo-blue
    "stripe": (96, 158, 246),    # the speed stripe: a brighter electric blue
    "body": (58, 94, 186),
    "head": (58, 94, 186),
    "ledge": (38, 62, 146),
    "belly": (246, 248, 252),    # bright white, with a sharp line to the blue
    "jaw": (240, 242, 248),
    "gills": (58, 94, 186),
    "fin": (48, 82, 172),
    "fin_tip": (48, 82, 172),
    "keel": (38, 62, 146),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (16, 22, 52),    # near-black navy: a mako's eyes look black
    "eye_ring": (40, 92, 210),   # an electric navy ring round the pupil: the dark eye lit, cool and cocky
    "eye_pupil": (6, 6, 12),
    "eye_hi": (246, 244, 236),
    "brow": (24, 40, 96),
    "lid": (58, 94, 186),
    "lash": (18, 28, 64),
    "gum": (222, 110, 124),      # thick, wet, flesh-pink gums (realistic gums)
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow",
                 "lid", "lash", "mouth", "tongue", "gum", "gullet"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "ledge", "belly", "stripe", "jaw", "fin", "fin_tip",
                                    "keel"], variants=3, seed=SEED, ngons=True)

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.60, 0.90)
_FAINT = (0.30, 0.55)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "stripe": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "head": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "ledge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "keel": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: a needle-sharp conical
# snout, the deepest point a third of the way back, and a thin tail stock.
# The snout ahead of -3.55 is a stout pointed cone (2026-11-24: drawn out to -4.62 it read as a bill).
_REAL = [
    station(-4.30, 0.05, 0.04, -0.03),  # snout tip: a stout cone to a point (as long as -4.62 it read as a bill)
    station(-4.05, 0.17, 0.14, -0.11),
    station(-3.80, 0.28, 0.24, -0.19),
    station(-3.55, 0.38, 0.34, -0.28),
    station(-3.25, 0.47, 0.46, -0.52),  # front of the mouth: a chin under it, for the daggers
    station(-2.95, 0.58, 0.57, -0.62),
    station(-2.65, 0.67, 0.66, -0.67),
    station(-2.35, 0.74, 0.73, -0.69),
    station(-2.05, 0.79, 0.79, -0.69),  # mouth corner, back behind the eye
    station(-1.50, 0.85, 0.87, -0.68),
    station(-0.85, 0.86, 0.90, -0.68),  # the deepest point
    station(-0.20, 0.80, 0.85, -0.62),
    station(0.45, 0.68, 0.74, -0.52),
    station(1.05, 0.52, 0.60, -0.40),
    station(1.60, 0.36, 0.45, -0.28),
    station(2.05, 0.24, 0.34, -0.18),
    station(2.40, 0.17, 0.27, -0.10),  # the thin tail stock, with a keel on each side
    station(2.65, 0.15, 0.23, -0.05),
    station(2.85, 0.10, 0.21, -0.01),
    station(3.00, 0.05, 0.20, 0.02),
]
# The ace's missile, pushed past the real shark: the back arched high over a
# deep middle with a flatter belly, a fierce taper to the thinnest tail stock in
# its tier, and the whole body pitched into a tense forward lean, the tail stock
# riding high into the crescent. The rise is 0 over the head, so the face is
# as it was.
RISE = curve([(-2.4, 0.0), (-1.2, 0.03), (0.4, 0.08), (1.8, 0.20), (3.0, 0.34)])
STATIONS = bend(sculpt(_REAL, [("top", -1.0, 1.7, 0.36), ("bottom", -0.7, 1.4, 0.30), ("width", -0.8, 1.5, 0.08),
                               ("top", 2.1, 1.2, -0.11), ("bottom", 2.1, 1.2, -0.06), ("width", 2.0, 1.3, -0.06)]),
                RISE)
MOUTH = [(-3.25, -0.25), (-2.95, -0.34), (-2.65, -0.38), (-2.35, -0.35), (-2.05, -0.24), (-1.92, -0.18)]
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal and menacing"): the slender daggers set in thick, wet,
# flesh-pink gums with two spare rows folded behind each front row, as a real
# mako's open mouth shows them, a trough of a lower jaw, fleshy corners and a
# dark, ridged throat. Realistic gums: the ace is a fast predator, and the user
# found realistic gums "more scary, menacing, or evil like jaws".
# Painted darker the deeper it goes (DEEP_PARTS; user, 2026-10-31: "Looks
# better"): red at the lips, then dark, then black, so the open mouth reads as
# a hole ringed by pink gums and white teeth, as in the references, even on
# phones that draw no shadows.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and dropped
# they left holes beside the jaw at rest: side_walls paints each wall's
# inner half, which shows only inside the open mouth, as the throat, and
# its outer half, the skin closing the jaw's seam at rest, stays skin.
DEEP = dict(gums="realistic", side_walls="gullet",
            parts=dict(palate=("bag", "gullet"), gum_in=("mouth", "bag"), ridge=("mouth", "bag"),
                       wall=("mouth", "bag", "gullet"), floor=("bag", "gullet"), tongue="bag", lining="gullet",
                       arch="bag", throat="gullet", gullet="gullet", fold="gum"))
SHARK = Shark(STATIONS, MOUTH, corner=-2.05, eye=(-2.90, 0.16, 0.19), joints=[-1.95, -0.60, 0.40, 1.20, 1.80, 2.30],
              tail_end=2.85, brow_half=(0.22, 0.032, 0.05), brow_lift=0.04, brow_tilt=-4.0, brow_end=0.12,
              brow_taper=0.45, scale=SCALE, tile=TILE, arch=0.25, chin=0.9, iris=0.76, pupil=0.34, iris_ring=0.66,
              gaze=(0.5, 0.0), lid_rest=(0.28, 0.24), lid_tilt=(10.0, -4.0), eye_aspect=1.38, eye_round=0.32,
              eye_slant=15.0, sparkle=1, rest_smile=(0.5, 0.0), palate_lip="gum", gape=70, deep_mouth=DEEP,
              slot_close=0.2, hinge=(0.55, 0.5, 0.5), spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HEAD_END = -2.00
GILLS = (-1.98, -1.36)
# A speed stripe (user, 2026-10-31: "give some sharks patterned
# bodies/fins, depends on the shark, pattern shouldnt be the same"):
# a bright band along each upper flank, from the gills to the tail stock.
STRIPE = (GILLS[1], SHARK.joints[4])


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if kind == "bottom" or k >= 5:
        return "belly"
    if GILLS[0] < y < GILLS[1] and k in (2, 3):
        return "gills"
    if kind == "side" and k == 2 and STRIPE[0] < y < STRIPE[1]:
        return "stripe"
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


# The speed fins are pushed, the small ones kept tiny (style.md, "Silhouettes").
PECTORAL = curved_fin(_side(-2.04, -0.46), _side(-1.46, -0.54), (2.34, -0.56, -1.12), bow=0.05, hollow=0.12,
                      tip_chord=0.05, thick=(0.18, 0.05), arc=(0.0, 0.0, -0.05))  # left (+X): narrow jet wings
DORSAL = curved_fin(_top(-1.34), _top(-0.30), (0, 0.46, 2.92), n=6, bow=0.12, hollow=0.28, tip_chord=0.05,
                    thick=(0.20, 0.05))  # a tall blade, swept hard back
DORSAL2 = curved_fin(_top(1.74, 0.03), _top(2.00, 0.03), (0, 2.06, BODY.top_z(1.90) + 0.20), n=3, bow=0.04,
                     hollow=0.15, tip_chord=0.04, thick=(0.08, 0.04))  # tiny
PELVIC = curved_fin(_side(0.96, BODY.bottom_z(0.96) + 0.08), _side(1.24, BODY.bottom_z(1.24) + 0.08),
                    (0.44, 1.38, BODY.bottom_z(1.24) - 0.20), n=3, bow=0.05, hollow=0.15, tip_chord=0.04,
                    thick=(0.08, 0.03))  # left fin (+X): small
ANAL = curved_fin(_under(1.80, 0.03), _under(2.04, 0.03), (0, 2.08, BODY.bottom_z(1.94) - 0.17), n=3, bow=0.04,
                  hollow=0.12, tip_chord=0.03, thick=(0.07, 0.03))  # tiny
KEEL = lift([  # left keel (+X), mirrored for the right: big ridges on the side of the tail stock
    dict(s=0.00, le=(0.12, 2.00, 0.09), te=(0.07, 2.90, 0.09), t=0.08),
    dict(s=1.00, le=(0.40, 2.26, 0.09), te=(0.30, 2.76, 0.09), t=0.05),
], RISE)
CAUDAL_UPPER = curved_fin(_top(2.36, 0.02), (0, 2.92, RISE(2.92) + 0.12), (0, 4.22, RISE(3.98) + 2.50), bow=0.10,
                          hollow=0.28, tip_chord=0.05, thick=(0.16, 0.04))  # the biggest crescent in M, half again
CAUDAL_LOWER = curved_fin(_under(2.42, 0.02), (0, 2.94, RISE(2.94) + 0.08), (0, 4.08, RISE(3.86) - 2.24), bow=0.10,
                          hollow=0.28, tip_chord=0.05, thick=(0.15, 0.04))  # nearly as big: a symmetric crescent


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
        geo.fin(mb, mirror(KEEL, s), lambda p, sp: SHARK.weights(p), parts=("keel", "keel"), hint=(0, 0, 1),
                name="keel", tile=t, cut_edges=True)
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


def build(mb):
    # Slender, pointed teeth, which show even at rest, as a mako's do. v10 (user,
    # 2026-10-31: "teeth shapes specifc to the shark"): a mako's daggers hook
    # back into its mouth, so each leans inward (16 degrees then, 10 on the daggers).
    # The lower row stands up from its lip, square to it (2026-11-01): leaning all the way out to the upper
    # lip, the side teeth lay on the gum as slanted sticks, as the megalodon's did.
    # v15: solid daggers (TOOTH_STYLE form), far fewer and far bigger, curved in toward the throat, uneven, the
    # longest a little way round from the front, on a jaw with a chin deep enough to carry them.
    T = dict(form="dagger", thick=0.6, bend=0.3, profile=[(0.0, 0.9), (0.22, 1.0), (0.7, 0.8), (1.0, 0.5)])
    SHARK.build_head(mb, part, upper=(0.125, 0.40), lower=(0.12, 0.38), bite='grin', shrink=0.15, count=17,
                      upper_style=dict(T, crooked=9, hook=10),
                      lower_style=dict(T, crooked=11, hook=10, square=True, stand=0.35, fangs=2, fang_scale=1.35))
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five very long, straight slits, a fast lamniform's.
    SHARK.gills(mb, (-1.94, -1.83, -1.72, -1.62, -1.53), z=0.10, length=0.34,
                sizes=(0.95, 1.0, 1.0, 1.0, 0.92), lean=3, flap=0.022)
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
    fin_bone("Dorsal2", DORSAL2, "Spine4"),
])

# ---------------------------------------------------------------- sheets

swing, at, cam = SHARK.swing, SHARK.at, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)

CAMERA = dict(distance=22.0 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.2), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=15.5 * SCALE, height=0.8 * SCALE, target=at(0, 0, 0.2))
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
            focus=at(0, -0.5, 0.35), camera=cam(12.6, 0.8), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, 0.0, 0.4), camera=cam(10.0, 3.2))
EXPRESSIONS = SHARK.expressions(focus=at(0, -2.9, 0.15), camera=cam(4.2, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.1, 0.05), camera=cam(5.0, 0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -2.8, 0.05),
         camera=cam(5.8, 0.6)),
    dict(label="BITE", pose={"Root": (-10, 0, 30), "Jaw": (GAPE, 0, 0)}, focus=at(0, -2.9, -0.85),
         camera=cam(8.4, 0.8)),
    # The deep mouth, wide open (studkit.shark, deep_mouth).
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -2.6, -0.36),
         camera=cam(8.6, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -2.6, -0.36),
         camera=cam(8.6, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -2.35, -0.35),
         camera=cam(9.4, 0.15)),
    dict(label="FLANK", pose={"Root": (0, 0, 90)}, focus=at(0, -0.4, 0.2), camera=cam(6.6, 0.5)),
    dict(label="KEELS AND TAIL", pose={"Root": (6, 0, 140)}, focus=at(*lift((0, 2.7, 0.1), RISE)),
         camera=cam(6.6, 1.2)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.0, 0.2), camera=cam(13.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark'}
