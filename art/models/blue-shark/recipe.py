"""Blue shark: a Medium (M) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own, drawn at the template's size and built at
3.09 times it, on shared stud tiles.

The blue shark (Prionace glauca) is the long-distance wanderer of the open
ocean. It's long and slender, with a long, pointed snout, big eyes, very long,
narrow pectoral fins swept back like scythes, and a deep indigo back over
bright blue flanks and a white belly. The design pushes those, following
reports/Shark character design appeal.md (the juvenile band):
- Signature: the scythe fins. Its pectorals are the longest in the roster
  for its size, swept far back, so it glides like a glider.
- Outline (v5, an exaggerated wanderer): pushed are enormous scythe
  pectorals, the roster's longest, swept back and drooping like a glider's
  wings; a long, pointed snout drawn longer than the real one; a long,
  slender body swimming in a gentle S; and a long, elegant upper tail lobe.
  Toned down: a medium dorsal set back, and small second dorsal, pelvic, anal
  and lower tail fins. The mako is a deep missile with jet-wing fins and a
  crescent tail; the bull shark is humped and bulky, and the goblin a blade of
  a snout.
- Cobalt over bright azure: lighter and brighter than the mako's indigo,
  with violet-blue eyes.
- Eyes and brows (v6, "eyes changed per shark", user 2026-10-31): the
  biggest, roundest eyes in M, a deep violet-blue iris with a periwinkle ring
  round a big, dilated pupil and three catchlights, gazing up and away, under
  gentle arched brows that hug the eye.
- Pattern: sunlight dapples, scattered pale-blue plates over the back and
  upper flanks.
- Mouth (v8): a clean deep mouth: no gum ridge and no spare rows, as befits a
  gentle shark, but a trough of a lower jaw, fleshy corners and a ridged
  throat like every shark's.
- v14 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): the snout longer still, with
  a soft rounded tip where the mako's is a needle; the body slimmer; the
  scythes a fifth longer, swept further back; the upper tail lobe longer; a
  slim jaw a little deeper under the mouth; and 27 solid teeth (they were 41
  flat ones), slim triangles curving toward the corners above and slim points
  below. The mouth stays small and clean, with no gums: it is the gentle one,
  and its small mouth is part of what sets it apart from the mako's grin.

Size (proposed): 3.09 times the lemon shark's drawing. Axes: the shark faces
-Y, +Z is up, and its left side is +X.
"""
from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, scatter, sculpt, station

NAME = "blue-shark"
OBJECT_NAME = "BlueShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Wanderer (explorer): big, soft, starry eyes gazing far away under gentle arched brows, a gentle "
               "smile, slim teeth")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 197
SCALE = 3.09114  # M: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
TILE = 1.2  # shared stud tile size in built studs

PALETTE = {
    "back": (32, 86, 182),       # cobalt
    "dapple": (120, 194, 248),   # sunlight dapples on the back
    "body": (68, 158, 234),      # bright azure flanks
    "head": (68, 158, 234),
    "ledge": (54, 132, 208),
    "belly": (246, 248, 252),
    "jaw": (240, 244, 250),
    "gills": (68, 158, 234),
    "fin": (48, 118, 210),
    "fin_tip": (34, 92, 186),
    "keel": (40, 104, 196),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (58, 50, 168),   # deep violet-blue, the open ocean at dusk
    "eye_ring": (126, 132, 236), # a lighter periwinkle ring round the pupil: soft and dreamy
    "eye_pupil": (18, 16, 30),
    "eye_hi": (246, 244, 236),
    "brow": (24, 60, 130),
    "lid": (68, 158, 234),
    "lash": (20, 50, 110),
    "gum": (92, 26, 40),
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow",
                 "lid", "lash", "mouth", "tongue", "gum", "gullet"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "ledge", "belly", "dapple", "jaw", "fin", "fin_tip",
                                    "keel"], variants=3, seed=SEED, ngons=True)

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "dapple": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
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

# (y, half width, top, bottom), at the drawing's scale: a long, pointed snout
# and the slimmest body in the tier. The snout ahead of -3.72 is drawn longer
# than the real one.
_REAL = [
    station(-4.86, 0.08, 0.06, -0.04),  # the long snout: a soft, rounded tip, not the mako's needle
    station(-4.68, 0.16, 0.12, -0.08),
    station(-4.25, 0.24, 0.18, -0.12),
    station(-3.80, 0.31, 0.26, -0.18),
    station(-3.40, 0.38, 0.35, -0.35),  # front of the mouth: a slim jaw under it
    station(-3.06, 0.46, 0.42, -0.39),
    station(-2.74, 0.51, 0.47, -0.40),  # mouth corner
    station(-2.30, 0.55, 0.52, -0.40),
    station(-1.70, 0.57, 0.56, -0.38),
    station(-1.05, 0.56, 0.57, -0.38),
    station(-0.40, 0.52, 0.55, -0.35),
    station(0.25, 0.46, 0.50, -0.31),
    station(0.90, 0.38, 0.43, -0.25),
    station(1.50, 0.29, 0.36, -0.19),
    station(2.05, 0.21, 0.29, -0.13),
    station(2.50, 0.15, 0.24, -0.08),  # a slim tail stock with low keels
    station(2.85, 0.11, 0.21, -0.04),
    station(3.10, 0.07, 0.20, -0.01),
    station(3.25, 0.03, 0.19, 0.01),
]
# The wanderer, pushed past the real shark: long and slender, swimming in a
# gentle S, the back rising behind the head, dipping through the middle and
# lifting again into a long tail. The rise is 0 over the head, so the face is
# as it was.
RISE = curve([(-2.7, 0.0), (-1.5, 0.09), (0.3, -0.13), (2.0, 0.0), (3.25, 0.20)])
STATIONS = bend(sculpt(_REAL, [("top", -1.2, 1.5, 0.06), ("top", 2.3, 1.0, -0.04), ("bottom", 2.3, 1.0, -0.03),
                               ("width", -0.6, 2.2, -0.07), ("bottom", 0.2, 1.6, -0.04)]),
                RISE)
MOUTH = [(-3.40, -0.16), (-3.06, -0.22), (-2.74, -0.16), (-2.58, -0.10)]
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "Currently a lot of them look like they just have flaps
# especially for the lower jaw on big bites"): the wanderer is gentle, so its
# mouth is clean, with no gum ridge and no spare rows ("doesnt need to have gums
# or thick gums for all sharks"), but it gets the same trough of a lower jaw,
# fleshy corners and ridged throat as the hunters. Its throat runs into black
# (DEEP_PARTS), and its tongue is the mouth's red, not a pink one.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and dropped
# they left holes beside the jaw at rest: side_walls paints each wall's
# inner half, which shows only inside the open mouth, as the throat, and
# its outer half, the skin closing the jaw's seam at rest, stays skin.
DEEP = dict(gums="none", side_walls="gullet",
            parts=dict(tongue="mouth", lining="gullet", arch="bag", throat="gullet", gullet="gullet"))
# Its big eye sits low on a thin head, so blink lids parked straight behind it
# poked through the roof of the open mouth: they wait further back and higher
# (lid_shift, drawn studs: inward, back, up).
LIDS = (0.0, 0.3, 0.18)
SHARK = Shark(STATIONS, MOUTH, corner=-2.74, eye=(-3.24, 0.12, 0.232), joints=[-2.45, -0.90, 0.25, 1.20, 2.00, 2.75],
              tail_end=3.10, brow_half=(0.21, 0.034, 0.05), brow_lift=-0.04, brow_tilt=10.0, brow_curve=0.14,
              brow_end=-0.06, brow_taper=0.7, scale=SCALE, tile=TILE, arch=0.25, chin=0.6, iris=0.72, pupil=0.54,
              iris_ring=0.86, gaze=(-0.4, 0.6), lid_rest=(0.12, 0.0), lid_tilt=(-6.0, 0.0), eye_aspect=1.0,
              eye_round=0.56, eye_slant=-5.0, sparkle=3, gape=60, deep_mouth=DEEP, lid_shift=LIDS,
              slot_close=0.25, spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HEAD_END = -2.50
GILL_YS = (-2.50, -2.40, -2.29, -2.20, -2.11)  # the third just off the ring at -2.30, so it lands on one plate
GILL_PLATES = SHARK.plates_under(GILL_YS)
# Sunlight dapples (user, 2026-10-31: "give some sharks patterned
# bodies/fins, depends on the shark, pattern shouldnt be the same"):
# scattered pale-blue plates over the back and upper flanks of an open-ocean
# wanderer, as light through the waves falls on it.
DAPPLES = (GILL_YS[-1] + 0.15, SHARK.joints[4])


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if kind == "bottom" or k >= 5:
        return "belly"
    if i in GILL_PLATES and k in (2, 3):
        return "gills"
    if (kind == "top" or k <= 2) and DAPPLES[0] < y < DAPPLES[1] and scatter(i, j, 9) < 0.28:
        return "dapple"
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


# The scythes are pushed past the real shark's, the roster's longest, and the
# upper tail lobe drawn long; the rest are toned down (style.md, "Silhouettes").
PECTORAL = curved_fin(_side(-2.24, -0.26 + RISE(-2.24)), _side(-1.52, -0.32 + RISE(-1.52)), (3.78, 0.86, -1.52),
                      n=6, bow=0.20, hollow=0.27,
                      tip_chord=0.05, thick=(0.18, 0.05), arc=(0.0, 0.0, -0.30))  # left (+X): huge drooping scythes
DORSAL = curved_fin(_top(-0.62), _top(0.12), (0, 0.24, BODY.top_z(-0.20) + 0.78), bow=0.08, hollow=0.18,
                    tip_chord=0.05, thick=(0.16, 0.05))  # medium, set back, a small sickle
DORSAL2 = curved_fin(_top(1.64, 0.03), _top(1.96, 0.03), (0, 2.00, BODY.top_z(1.80) + 0.22), n=3, bow=0.04,
                     hollow=0.15, tip_chord=0.04, thick=(0.09, 0.04))  # small
PELVIC = curved_fin(_side(0.52, BODY.bottom_z(0.52) + 0.08), _side(0.94, BODY.bottom_z(0.94) + 0.08),
                    (0.56, 1.04, BODY.bottom_z(0.94) - 0.20), n=3, bow=0.05, hollow=0.15, tip_chord=0.04,
                    thick=(0.09, 0.04))  # left fin (+X): small
ANAL = curved_fin(_under(1.70, 0.03), _under(2.02, 0.03), (0, 2.06, BODY.bottom_z(1.90) - 0.18), n=3, bow=0.04,
                  hollow=0.12, tip_chord=0.04, thick=(0.08, 0.04))  # small
KEEL = lift([  # low keels on the tail stock
    dict(s=0.00, le=(0.12, 2.40, 0.08), te=(0.08, 2.94, 0.08), t=0.07),
    dict(s=1.00, le=(0.26, 2.56, 0.08), te=(0.20, 2.86, 0.08), t=0.04),
], RISE)
CAUDAL_UPPER = curved_fin(_top(2.50, 0.02), (0, 3.08, RISE(3.08) + 0.10), (0, 4.72, RISE(4.12) + 1.52), bow=0.09,
                          hollow=0.20, tip_chord=0.05, thick=(0.15, 0.04))  # longer still, and elegant
CAUDAL_LOWER = curved_fin(_under(2.62, 0.02), (0, 3.10, RISE(3.10) + 0.06), (0, 3.40, RISE(3.40) - 0.66), n=4,
                          bow=0.06, hollow=0.14, tip_chord=0.04, thick=(0.13, 0.04))  # short


def _fins(mb):
    t = SHARK.fin_tile
    for s in (1, -1):
        a, b = ("PectoralL", "PectoralL2") if s > 0 else ("PectoralR", "PectoralR2")

        def pec(p, sp, a=a, b=b):
            if sp < 0.15:
                return {"Chest": 1.0}
            r = W.ramp(sp, 0.45, 0.80)
            return W.mix(({a: 1.0}, 1.0 - r), ({b: 1.0}, r))

        geo.fin(mb, mirror(PECTORAL, s), pec, hint=(0.25 * s, 0, 1), tip_s=0.80, name="pectoral",
                tile=t, cut_edges=True)
        geo.fin(mb, mirror(PELVIC, s), lambda p, sp: SHARK.weights(p), hint=(0.3 * s, 0, 1), tip_s=0.65,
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
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.65, root_cap=True, name="caudal",
            tile=t, cut_edges=True)


def build(mb):
    # The last upper teeth at each corner are left out (end, 2026-11-01): in BIG BITE 3/4 the far corner's stood
    # out past the stretched cheek.
    # v14: solid teeth (TOOTH_STYLE form "blade"), fewer and bigger: slim triangles curving toward the corners
    # above (rake), as a blue shark's upper teeth do, and slim points below. Still a small, clean mouth.
    T = dict(form="blade", thick=0.5, profile=[(0.0, 0.9), (0.25, 1.0), (0.75, 0.85), (1.0, 0.55)])
    SHARK.build_head(mb, part, upper=(0.115, 0.25), lower=(0.10, 0.22), bite='overbite', shrink=0.2,
                     upper_style=dict(T, rake=14, end=0.12), lower_style=dict(T))
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five short slits on a slender neck, just under the middle of the
    # flank as it rises behind the head.
    zc = [BODY.params_at(y)["zc"] - 0.04 for y in GILL_YS]
    SHARK.gills(mb, GILL_YS, z=zc[0], length=0.26, sizes=(0.8, 0.85, 0.85, 0.8, 0.75), lean=6, flap=0.018,
                drop=zc[0] - zc[-1])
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


def here(y, z):
    """A focus point drawn on the v4 body, moved with the bend."""
    return at(*lift((0, y, z), RISE))

CAMERA = dict(distance=23.0 * SCALE, height=1.0 * SCALE, target=at(0, -0.3, 0.0), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=16.5 * SCALE, height=0.8 * SCALE, target=at(0, -0.3, 0.0))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 90)}),
    ("TAIL LEFT", pose({"Root": (90, 0, 0)}, swing(60, True))),
    ("TAIL RIGHT", pose({"Root": (90, 0, 0)}, swing(60, False))),
    ("GLIDE, FROM ABOVE", {"Root": (90, 0, 0)}),
    ("PITCH", pose({"Root": (0, 0, 90), "Head": (-10, 0, 0)}, SHARK.pitch(40))),
    ("FRIENDLY", pose({"Root": (-6, 0, 28), "Jaw": (10, 0, 0)}, HAPPY)),
    ("ANGRY BITE", pose({"Root": (-10, 0, 28), "Jaw": (GAPE, 0, 0)}, ANGRY)),
    ("BIG BITE", pose({"Root": (-10, 0, 28)}, SHARK.chomp(), ANGRY)),  # both jaws: the upper swings up too
    ("FINS UP", pose({"Root": (-8, 0, 0)}, SHARK.fins_down(-28),
                     {"PectoralL2": (0, -18, 0), "PectoralR2": (0, 18, 0)})),
]
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (0, 0, -6), "Jaw": (10, 0, 0)}, swing(18, False)),
            focus=at(0, -0.5, -0.1), camera=cam(13.6, 1.6), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, -0.4, 0.1), camera=cam(12.0, 3.6))
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.3, 0.0), camera=cam(4.2, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.7, -0.05), camera=cam(5.6, 0.4)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -3.45, -0.05),
         camera=cam(6.6, 0.6)),
    dict(label="BITE", pose={"Root": (0, 0, 0), "Jaw": (GAPE, 0, 0)}, focus=at(0, -3.3, -0.45), camera=cam(6.4, 0.3)),
    # The deep mouth, wide open (studkit.shark, deep_mouth).
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -3.35, 0.30),
         camera=cam(8.8, 0.2)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -3.35, 0.30),
         camera=cam(8.8, 0.4)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -2.90, -0.09),
         camera=cam(7.0, 0.15)),
    dict(label="SCYTHE FINS", pose={"Root": (0, 0, 180)}, focus=at(0, -1.0, 0.0), camera=cam(8.0, 8.6)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=here(3.1, 0.4), camera=cam(7.4, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, -0.2, 0.0), camera=cam(15.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark'}
