"""Goblin shark: a Medium (M) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own. Drawn at the template's scale and built at
3.09 times it (M), on shared stud tiles.

The real goblin shark (Mitsukurina owstoni) is a deep-sea oddity: a long,
flat, blade-like snout far out over its mouth, jaws that shoot forward like a
slingshot to grab prey, slender protruding teeth, small eyes, soft pinkish
skin, low rounded dorsal fins and a long tail with no lower lobe. The design
pushes those, following reports/Shark character design appeal.md:
- Signature: the blade of a snout, and the jaws: its bite poses move the Jaw
  bone forward as well as open it (BITE, ANGRY BITE), so the game's bite
  animation can shoot them out.
- Outline (v6, an exaggerated jack-in-the-box): pushed are the flat blade of a
  snout, about half as long again as the real one and cocked up a little, a
  soft belly sagging deep and wide under a low, flabby back, big round pelvic
  and anal paddles, and a long, low ribbon of a tail held drooping. Toned
  down: two small, round dorsals and small pectoral paddles.
- Orchid over a pale belly, with blue-grey fins. Bubblegum pink until 2026-11-06:
  flat, 57% flesh pink with dark slits read as bare skin.
- Eyes and brows (v7, psycho; with the megalodon, one of the only two evil
  sharks, user 2026-10-31): wide, staring, sickly yellow eyes in dark plum
  sockets; a small, pale ice-blue iris with a blood-red ring round mismatched
  pinpoint pupils (white shows all round it), and no catchlight; one brow
  cocked wildly high in an arch while the other drops into a low, hooked V.
- Mouth (v9): a deep mouth with realistic gums, the Jaws look: thick pink gums
  round long, crooked nails hooked in toward the throat, two spare rows folded
  behind each, a trough of a lower jaw, fleshy corners and a ridged throat
  into black, its lips hanging parted at rest.
- v14 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): the blade a third longer,
  wider and flatter, a paddle cocked up; the jaws moved forward to jut out
  right under the blade's base, on a head deep under the front of the mouth;
  the mouth hanging further open at rest (14 degrees) with its lips parted
  nearly to the corner; 37 solid nails (they were 75 flat ones), long, thin,
  crooked and splayed, four upper and two lower fangs crossing into the other
  jaw; a belly sagging deeper; and a tail ribbon longer and lower still. The
  slingshot bite still moves the Jaw bone forward.

Size (proposed): 31.5 studs, most of the extra in the blade and the tail fin.
Axes: the shark faces -Y, +Z is up, and its left
side is +X.
"""
from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, station

NAME = "goblin-shark"
OBJECT_NAME = "GoblinShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Jack-in-the-Box (psycho): an unhinged clown with wide, staring, bloodshot yellow eyes, "
               "mismatched pinpoint pupils and one brow cocked wildly high, a lopsided grin hanging open on splayed "
               "nail fangs, ready to spring")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 107
SCALE = 3.09114  # M: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
TILE = 1.2  # shared stud tile size in built studs

PALETTE = {
    "back": (178, 132, 192),     # orchid: the clown's, and flat the map no longer reads as bare skin. It was bubblegum pink,
    "body": (192, 148, 204),     # 57% of the map, with dark slits (the user, 2026-11-06: "fix the flagged sharks and remaining risks")
    "head": (192, 148, 204),
    "blade": (200, 160, 212),
    "ledge": (164, 118, 178),
    "belly": (232, 220, 236),
    "jaw": (226, 212, 232),
    "gills": (192, 148, 204),
    "fin": (150, 160, 190),      # blue-grey fins, as on the real shark
    "fin_tip": (128, 138, 172),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (228, 208, 104),  # sickly, bloodshot yellow: one of only two evil sharks (user, 2026-10-31)
    "eye_iris": (150, 214, 236),   # a pale, washed-out ice blue
    "eye_ring": (206, 34, 48),     # a blood-red ring round the pinpoint pupils
    "eye_rim": (74, 22, 56),       # a dark plum socket
    "eye_pupil": (10, 6, 10),
    "eye_hi": (246, 244, 236),
    "brow": (120, 44, 76),         # a hard, dark plum brow
    "lid": (192, 148, 204),
    "lash": (112, 70, 120),
    "gum": (222, 110, 124),        # thick, wet, flesh-pink gums: the Jaws look (realistic gums)
    "gullet": (24, 6, 12),         # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_rim", "eye_pupil", "eye_hi",
                 "brow", "lid", "lash", "mouth", "tongue", "gum", "gullet"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "blade", "ledge", "belly", "jaw", "fin", "fin_tip"],
                  variants=2, seed=SEED, ngons=True)

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.50, 0.80)
_FAINT = (0.30, 0.55)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "head": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "blade": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "ledge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: a long, thin, flat
# blade of a snout, then a soft, rounded body and a long tail. The blade is
# drawn half as long again as the real one.
_REAL = [
    station(-5.10, 0.15, 0.05, -0.015),  # the blade's rounded tip: longer and flatter, a paddle
    station(-4.93, 0.30, 0.07, -0.025),
    station(-4.50, 0.38, 0.085, -0.03),
    station(-4.00, 0.41, 0.10, -0.04),
    station(-3.50, 0.44, 0.13, -0.05),
    station(-3.22, 0.47, 0.19, -0.08),  # the blade meets the head
    station(-3.02, 0.54, 0.30, -0.42),  # front of the mouth: the jaws jut out right under the blade's base
    station(-2.80, 0.60, 0.38, -0.50),
    station(-2.55, 0.66, 0.46, -0.56),
    station(-2.30, 0.72, 0.54, -0.60),
    station(-2.05, 0.76, 0.60, -0.62),  # mouth corner
    station(-1.75, 0.78, 0.64, -0.63),
    station(-1.10, 0.80, 0.68, -0.62),
    station(-0.40, 0.76, 0.66, -0.58),
    station(0.30, 0.66, 0.60, -0.50),
    station(0.95, 0.54, 0.52, -0.42),
    station(1.50, 0.42, 0.44, -0.32),
    station(2.00, 0.32, 0.36, -0.22),
    station(2.45, 0.24, 0.30, -0.14),
    station(2.85, 0.17, 0.25, -0.08),
    station(3.20, 0.11, 0.22, -0.03),
    # The tail runs on into the long tail fin and tapers out inside it.
    station(3.45, 0.06, 0.20, 0.00),
    station(3.58, 0.02, 0.19, 0.02),
]
# The jack-in-the-box, pushed past the real shark: the long blade jutting
# forward and cocked up a little, a soft belly sagging under a low, flabby back,
# and a long, low ribbon of a tail held drooping behind. The rise is 0 from the
# mouth back to the gills, so the face is as it was.
RISE = curve([(-5.10, 0.16), (-3.0, 0.0), (-1.5, 0.0), (0.5, -0.02), (2.0, -0.07), (3.6, -0.14)])


def _fatten(stations, y, reach, k):
    """Widen the body by up to k (a share of its width) around y: flab."""
    out = []
    for st in stations:
        t = max(0.0, 1.0 - abs(st["y"] - y) / reach)
        out.append(dict(st, w=st["w"] * (1.0 + k * t * t * (3.0 - 2.0 * t))))
    return out


STATIONS = bend(sculpt(_fatten(_REAL, -0.35, 1.6, 0.12),
                       [("bottom", -0.25, 1.70, 0.44), ("top", -0.40, 1.50, -0.07), ("width", 2.3, 1.4, -0.05)]), RISE)
MOUTH = [(-3.02, -0.14), (-2.80, -0.22), (-2.55, -0.28), (-2.30, -0.31), (-2.05, -0.28), (-1.90, -0.24)]
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal and menacing"): the lower jaw a trough under thick,
# wet, flesh-pink gums, two spare rows folded behind each front row, fleshy
# corners, and a ridged throat into black. Realistic gums because the goblin
# is one of the two villains, the Jaws look the user asked for ("the realistic
# gums read as more scary, menacing, or evil like jaws"); its lips still hang
# parted at rest (rest_gape). Painted darker the deeper it goes (DEEP_PARTS):
# red at the lips, then dark, then black, so the open mouth reads as a hole
# ringed by pink gums and white nails.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and dropped
# they left holes beside the jaw at rest: side_walls paints each wall's
# inner half, which shows only inside the open mouth, as the throat, and
# its outer half, the skin closing the jaw's seam at rest, stays skin.
DEEP = dict(gums="realistic", side_walls="gullet",
            parts=dict(palate=("bag", "gullet"), gum_in=("mouth", "bag"), ridge=("mouth", "bag"),
                       wall=("mouth", "bag", "gullet"), floor=("bag", "gullet"), tongue="bag", lining="gullet",
                       arch="bag", throat="gullet", gullet="gullet", fold="gum"))
# The psycho's brows (v7): both are set wildly high and arched (brow_tilt 26), and
# brow_cock drops the left (+X, far) one into a low, hooked V, so the wild one
# is the right brow, the one the hero and face close-ups show. Cocking the right
# brow up from a V (brow_cock_side="R") builds the same mesh, but ANGRY would
# then swing the brows only 6 degrees, since it reads brow_tilt as a resting V.
SHARK = Shark(STATIONS, MOUTH, corner=-2.05, eye=(-2.55, 0.17, 0.158), joints=[-1.75, -0.40, 0.50, 1.30, 2.10, 2.80],
              tail_end=3.40, brow_half=(0.18, 0.036, 0.05), brow_lift=0.06, brow_tilt=26.0, brow_curve=0.22,
              brow_taper=0.5, brow_cock=(-52.0, -0.08), scale=SCALE, tile=TILE, arch=0.30, chin=0.9, iris=0.50,
              iris_ring=0.56, pupil=(0.22, 0.11), gaze=(0.3, 0.1), eye_aspect=0.96, eye_round=0.50, sparkle=0,
              eye_rim=0.20, rest_smile=(0.6, 0.2), rest_gape=14,
              palate_lip="gum", gape=100, deep_mouth=DEEP, slot_close=0.2, hinge=(0.75, 0.5, 0.5), front_round=0.6,
              spine_blend="smooth")
BODY = SHARK.body
BLADE_END = -3.12  # body faces in front of this are the blade
HEAD_END = -1.80
GILLS = (-2.16, -0.89)  # 0.4 past the first and last slit, so every plate under a slit is a gill plate


def part(kind, k, y, i, j):
    if kind == "cap":
        return "blade" if i == 0 else "body"
    if y < BLADE_END:
        return "blade"
    if kind == "bottom" or k >= 5:
        return "belly"
    if GILLS[0] < y < GILLS[1] and k in (2, 3):
        return "gills"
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


# Soft, rounded paddles, sized as the real shark's are and then pushed
# (style.md, "Silhouettes"): small dorsals and pectorals, big pelvic and anal
# fins hanging under the sagging belly, and a long, low ribbon of a tail.
PECTORAL = curved_fin(_side(-1.58, -0.38), _side(-1.06, -0.44), (1.06, -1.10, -0.76), n=4, bow=0.10, hollow=-0.20,
                      tip_chord=0.16, thick=(0.15, 0.05), arc=(0.0, 0.0, -0.04))  # left (+X): small paddles
DORSAL = curved_fin(_top(-0.12, 0.05), _top(0.52, 0.05), (0, 0.34, BODY.top_z(0.20) + 0.34), n=4, bow=0.12,
                    hollow=-0.22, tip_chord=0.16, thick=(0.15, 0.05))  # small, low and rounded
DORSAL2 = curved_fin(_top(1.30, 0.04), _top(1.88, 0.04), (0, 1.74, BODY.top_z(1.58) + 0.31), n=4, bow=0.12,
                     hollow=-0.22, tip_chord=0.15, thick=(0.13, 0.05))  # its twin
PELVIC = curved_fin(_side(0.50, BODY.bottom_z(0.50) + 0.10), _side(1.22, BODY.bottom_z(1.22) + 0.10),
                    (0.82, 1.16, BODY.bottom_z(0.95) - 0.44), n=4, bow=0.12, hollow=-0.26, tip_chord=0.22,
                    thick=(0.13, 0.05))  # left fin (+X): big, round paddles
ANAL = curved_fin(_under(1.66, 0.03), _under(2.40, 0.03), (0, 2.22, BODY.bottom_z(2.02) - 0.46), n=4, bow=0.12,
                  hollow=-0.26, tip_chord=0.20, thick=(0.13, 0.05))  # big and round
CAUDAL_UPPER = curved_fin(_top(2.62, 0.02), (0, 3.46, RISE(3.46) + 0.06), (0, 4.80, RISE(4.18) + 0.22), bow=0.05,
                          hollow=0.02, tip_chord=0.30, thick=(0.14, 0.05))  # a longer, lower ribbon
CAUDAL_LOWER = curved_fin(_under(3.00, 0.02), (0, 3.44, RISE(3.44) + 0.04), (0, 3.50, RISE(3.50) - 0.12), n=3,
                          bow=0.04, hollow=0.0, tip_chord=0.12, thick=(0.10, 0.04))  # no lower lobe: a low web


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
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.70, root_cap=True, name="caudal",
            tile=t, cut_edges=True)


def build(mb):
    # Slender, nail-like teeth that show at rest. v9 (user, 2026-10-31: "teeth
    # shapes specifc to the shark"): longer nails, more crooked, and hooked in
    # toward the throat, as the real goblin shark's protruding teeth are.
    # v14: solid nails (TOOTH_STYLE form "dagger"), far fewer and far longer, thin, curved in, crooked and
    # splayed, the four front upper ones and the two front lower ones fangs that cross into the other jaw. (A long thin
    # dagger with more bend than its root is deep turns its lower faces inside out: keep bend low and thick high.)
    T = dict(form="dagger", thick=0.8, bend=0.18, crooked=22, hook=10,
             profile=[(0.0, 1.0), (0.3, 0.95), (0.75, 0.8), (1.0, 0.5)])
    SHARK.build_head(mb, part, upper=(0.085, 0.38), lower=(0.085, 0.36), bite='grin', shrink=0.15, count=19,
                      upper_style=dict(T, fangs=4, fang_scale=1.3),
                      lower_style=dict(T, fangs=2, fang_scale=1.25))
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five short slits.
    SHARK.gills(mb, (-1.76, -1.64, -1.52, -1.40, -1.29), z=0.0, length=0.30,
                sizes=(0.75, 0.8, 0.8, 0.75, 0.7), lean=8, flap=0.018)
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
    """A focus point drawn on the v5 body, moved with the bend."""
    return at(*lift((0, y, z), RISE))


def slingshot(deg, reach):
    """The goblin shark's bite: the jaw opens and shoots forward under the
    blade (reach in drawn studs)."""
    return {"Jaw": {"rot": (deg, 0, 0), "loc": at(0, -reach, -0.25 * reach)}}


CAMERA = dict(distance=22.5 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.1), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=16.0 * SCALE, height=0.8 * SCALE, target=at(0, 0, 0.1))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 90)}),
    ("TAIL LEFT", pose({"Root": (90, 0, 0)}, swing(60, True))),
    ("TAIL RIGHT", pose({"Root": (90, 0, 0)}, swing(60, False))),
    ("C TURN", pose({"Root": (90, 0, 0), "Chest": (0, 0, 14), "Head": (0, 0, 10)}, swing(44, True))),
    ("PITCH", pose({"Root": (0, 0, 90), "Head": (-10, 0, 0)}, SHARK.pitch(40))),
    ("FRIENDLY", pose({"Root": (-6, 0, 28), "Jaw": (10, 0, 0)}, HAPPY)),
    ("ANGRY BITE", pose({"Root": (-10, 0, 28)}, slingshot(38, 0.45), ANGRY)),
    ("BIG BITE", pose({"Root": (-10, 0, 28)}, SHARK.chomp(), ANGRY)),  # both jaws: the upper swings up too
    ("FINS UP", pose({"Root": (-8, 0, 0)}, SHARK.fins_down(-28),
                     {"PectoralL2": (0, -18, 0), "PectoralR2": (0, 18, 0)})),
]
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (0, 0, -6)}, swing(18, False)),
            focus=at(0, -0.6, 0.1), camera=cam(12.6, 0.8), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, -0.2, 0.3), camera=cam(10.0, 3.2))
EXPRESSIONS = SHARK.expressions(focus=at(0, -2.6, 0.1), camera=cam(4.6, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.3, -0.05), camera=cam(6.2, 0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -3.1, -0.05),
         camera=cam(7.2, 0.6)),
    dict(label="SLINGSHOT BITE", pose=pose({"Root": (0, 0, -80)}, slingshot(38, 0.45)), focus=at(0, -3.1, -0.45),
         camera=cam(7.0, 0.2)),
    # The deep mouth, wide open (studkit.shark, deep_mouth).
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -2.50, -0.30),
         camera=cam(10.0, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -2.50, -0.30),
         camera=cam(10.0, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -2.70, -0.40),
         camera=cam(9.6, 0.15)),
    dict(label="BLADE FROM ABOVE", pose={"Root": (0, 0, 180)}, focus=here(-3.7, 0.2), camera=cam(5.6, 5.0)),
    dict(label="FLANK", pose={"Root": (0, 0, 90)}, focus=here(0.0, 0.0), camera=cam(6.8, 0.5)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=here(3.2, 0.1), camera=cam(7.4, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, -0.1, 0.1), camera=cam(15.0, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark'}
