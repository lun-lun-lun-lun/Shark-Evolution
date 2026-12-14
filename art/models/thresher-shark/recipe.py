"""Thresher shark: a Large (L) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own, drawn at the template's size and built at
4.50 times it (L: each tier is 1.2 x 3.2^(1/6) times the one below; user,
2026-10-31), on shared stud tiles: 1.9 studs, 3 variants, with its small
faces (nose dome, fin tips, caps) on the tiles too. The gill slits are built
as thin dark plates on the skin, so the plates under them share the tiles.

Thresher sharks (Alopias) hunt with their tails: the upper lobe is a scythe
about as long as the rest of the shark, and they crack it like a whip to stun
schools of fish. They have a short, pointed snout, big eyes, a small mouth,
long pectorals, a tall first dorsal and a tiny second one, and a white belly
that rises in a flash over the pectorals. The design pushes those, following
reports/Shark character design appeal.md (the juvenile band):
- Signature: the scythe tail, as long as its body. Its outer half rides on
  its own bone (TailWhip), so a slap can crack it like a whip.
- Outline (v5, pushed past the real shark): a compact torso, shorter and
  deeper than the real one, tapering hard to a thin tail stock, trailing the
  scythe, as long as the rest of the shark, which sweeps up and back in one
  arc like a fox's brush. Long, curved sickle pectorals held out flat like
  wings. Toned down: a small first dorsal, and a tiny second dorsal, anal
  fin and lower lobe. The great white is a robust torpedo, the tiger shark
  big-headed and pot-bellied, the great hammerhead hammer-headed under a
  towering sickle, and the sand tiger humped and drooping.
- Gunmetal blue-grey over white, with a white flash over the pectorals.
- Pattern: white speckles over its fin tips.
- Eyes and brows (v6): big, clever fox eyes, wide almonds tipped up hard at
  the back between a lid and a smug raised lower lid, with two glints in the
  violet iris round a lilac ring; low brows in a sly V, the near one cocked
  up, each with a flick.
- Mouth (v8): a deep mouth with light gums: a thin pink gum line and one
  spare row behind small, curved hooks that all lean toward the corners and
  into the mouth, a trickster's sly blades; a trough of a lower jaw, fleshy
  corners and a ridged throat into black.
- v12 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): the tail is everything. The
  scythe is a quarter longer, longer than the rest of the shark, twice as
  curved and a little broader in the blade: it climbs out of a thinner tail
  stock, arcs over and levels toward its tip. The snout is a third shorter, a
  blunt little cone, so the big eyes are the face, and the chest is rounder.
  The mouth stays small, as a thresher's is, which now sets it apart from
  the tier's long grins; its 33 teeth are solid little hooks (daggers that
  curve in toward the throat), a quarter wider than the 45 flat ones.

Size (proposed): 4.50 times the lemon shark's drawing, 47.4 studs with the
tail. Axes: the shark faces -Y, +Z is up, and its left side is +X.
"""
from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, mirror, pose, sculpt, station

NAME = "thresher-shark"
OBJECT_NAME = "ThresherShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Fox (trickster): the tier's showman, big clever almond eyes tipped up over a smug lower lid, a"
               " cocked, flicked brow and a sly lopsided grin")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 211
SCALE = 4.502893  # L: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
TILE = 1.9  # shared stud tile size in built studs

PALETTE = {
    "back": (82, 94, 120),       # gunmetal blue-grey
    "body": (104, 116, 142),
    "head": (104, 116, 142),
    "ledge": (92, 104, 130),
    "belly": (244, 246, 248),
    "flash": (244, 246, 248),    # the white flash over the pectorals
    "jaw": (238, 240, 244),
    "gill_slit": (36, 41, 50),   # the slits, built as thin dark plates on the skin
    "fin": (90, 102, 128),
    "fin_tip": (74, 84, 108),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (150, 108, 232),  # big violet eyes
    "eye_ring": (204, 180, 250),  # a lilac ring round the pupil: a lit, glassy eye
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),
    "brow": (52, 60, 80),
    "lid": (104, 116, 142),
    "lash": (44, 50, 66),
    "gum": (200, 118, 128),      # a thin, duller flesh-pink gum line (light gums)
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow", "lid",
                 "lash", "mouth", "tongue", "gum", "gill_slit", "gullet"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "ledge", "belly", "flash", "jaw", "fin", "fin_tip"],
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
    "flash": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    # White speckles on the fin tips (user, 2026-10-31: "give some sharks
    # patterned bodies/fins, depends on the shark, pattern shouldnt be the same").
    "fin_tip": dict(field=dict(_FIN_FIELD, fill=(0.8, 1.0), drop=0.25, chance=1.0, color=(236, 240, 246)),
                    alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: a short, pointed
# snout and a stocky torpedo.
_REAL = [
    station(-3.48, 0.10, 0.08, -0.06),  # a short cone of a snout (v12: a third shorter, so the eyes are the face)
    station(-3.37, 0.28, 0.22, -0.17),
    station(-3.20, 0.44, 0.35, -0.28),
    station(-3.00, 0.54, 0.46, -0.36),  # front of the mouth
    station(-2.70, 0.63, 0.56, -0.43),
    station(-2.40, 0.69, 0.64, -0.48),  # mouth corner
    station(-2.00, 0.74, 0.72, -0.53),
    station(-1.40, 0.77, 0.79, -0.57),
    station(-0.75, 0.76, 0.80, -0.57),
    station(-0.10, 0.70, 0.76, -0.52),
    station(0.55, 0.60, 0.67, -0.44),
    station(1.15, 0.47, 0.56, -0.34),
    station(1.70, 0.34, 0.44, -0.24),
    station(2.15, 0.23, 0.34, -0.15),
    station(2.50, 0.16, 0.28, -0.08),  # the tail stock
    station(2.75, 0.12, 0.25, -0.03),
    station(2.92, 0.07, 0.24, 0.01),
    station(3.02, 0.03, 0.23, 0.02),
]


def _squeeze(stations, y0, k):
    """The body behind y0 shortened to k of its length: a compact torso."""
    return [dict(st, y=y0 + (st["y"] - y0) * k) if st["y"] > y0 else st for st in stations]


# The fox's build, pushed past the real shark (style.md, "Silhouettes"): a
# compact torso, shorter and deeper, its back arched over a round chest, then a
# hard taper to a thin tail stock that sweeps up into the scythe, which is as
# long as the rest of the shark and curves up and back like a fox's brush. The
# head and face are left as they were.
SQUEEZE = 0.78  # behind the head the body is this share of its old length
RISE = curve([(-2.0, 0.0), (-1.0, 0.04), (0.4, 0.04), (1.4, 0.14), (2.02, 0.26)])
# v12: the chest rounder and the tail stock thinner from above, so the scythe starts from a wrist.
STATIONS = bend(sculpt(_squeeze(_REAL, -2.0, SQUEEZE), [("top", -1.10, 1.30, 0.20), ("bottom", -0.90, 1.30, 0.20),
                                                         ("top", 1.10, 1.10, -0.08), ("bottom", 1.00, 1.00, -0.05),
                                                         ("width", -0.90, 1.30, 0.06), ("width", 1.25, 0.90, -0.05)]),
                RISE)
MOUTH = [(-3.00, -0.16), (-2.70, -0.22), (-2.40, -0.22), (-2.25, -0.18)]
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal and menacing"): the lower jaw a trough, fleshy
# corners, and a ridged throat into black. Light gums, a thin pink gum line and
# one spare row: the fox is a trickster, not a villain ("doesnt need to have
# gums or thick gums for all sharks").
# Painted darker the deeper it goes (DEEP_PARTS), as on the great white: red at
# the lips, then dark, then black, so the open mouth reads as a hole ringed by
# pink gums and white teeth, even on phones that draw no shadows.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and nothing
# opens where they were: side_walls=False leaves them out.
DEEP = dict(gums="light", side_walls=False,
            parts=dict(palate=("bag", "gullet"), gum_in=("mouth", "bag"), ridge=("mouth", "bag"),
                       wall=("mouth", "bag", "gullet"), floor=("bag", "gullet"), tongue="bag", lining="gullet",
                       arch="bag", throat="gullet", gullet="gullet", fold="gum"))
# Small curved hooks (user, 2026-10-31: "teeth shapes specifc to the shark"): a
# thresher's teeth are small, smooth, curved blades. Each leans toward its
# corner (rake) and tips back into the mouth (hook), so the rows read as sly,
# oblique blades all leaning one way (style.md, "Personality": sly).
# v12: solid (form="dagger": a small fang that curves in toward the throat), a quarter wider, so about three
# quarters as many go round the small mouth.
HOOKS = dict(rake=22, hook=14, form="dagger", bend=0.45, thick=0.7)
# Eyes and brows (user, 2026-10-31: "I wanna see the eyes changed per shark"): the fox's big, clever eyes. Wide
# almonds tipped up hard at the back, narrowed by a lid above and a smug raised lower lid, both sloping with the
# slant; medium pupils with two glints in the violet iris round a lilac ring. Brows low over the eyes in a sly V,
# the near (right) one cocked up so it shows in the hero and face views (brow_cock_side), each flicking up at the
# back. The parked blink lids showed through the roof of the open mouth (both sides, worst from below): the eye
# now sits a little higher and smaller, turned a touch less up (eye_turn) so its lids park level rather than down
# toward the palate, and nearer it (lid_park).
SHARK = Shark(STATIONS, MOUTH, corner=-2.40, eye=(-2.88, 0.21, 0.25), joints=[-2.10, -0.88, -0.10, 0.52, 1.07, 1.54],
              tail_end=1.82, brow_half=(0.23, 0.045, 0.055), brow_lift=-0.02, brow_tilt=-12.0, scale=SCALE, tile=TILE,
              chin=0.6, iris=0.64, pupil=0.36, lid_rest=(0.22, 0.28), lid_tilt=(4.0, 8.0), brow_cock=(44.0, 0.0),
              brow_cock_side="R", rest_smile=(0.6, 0.1), gape=60, lid_park=0.30, eye_aspect=1.38, eye_slant=14.0,
              eye_round=0.38, sparkle=2, iris_ring=0.78, brow_curve=0.06, brow_end=0.14, brow_taper=0.55,
              brow_turn=6.0,  # against the eye: the near brow cocked up about 15 degrees, the far one a V of about 19
              eye_turn=(-0.10, -0.08), deep_mouth=DEEP,
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HEAD_END = -2.15
GILL_YS = (-2.20, -2.08, -1.96, -1.84, -1.73)
FLASH = (-1.84, -0.91)  # the white flash rises over the pectorals here, on the ledge only: a white plate any
# higher reads as a patch stuck on the flank, cut off by the ledge's shaded step (as on the great white)


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if kind == "bottom" or k >= 5:
        return "belly"
    # The plates under the gill slits are plain skin on the shared tiles: the slits are built on top.
    if k == 4:
        return "flash" if FLASH[0] < y < FLASH[1] else "ledge"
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
PECTORAL = curved_fin(_side(-2.04, -0.42), _side(-1.36, -0.50), (2.46, -0.40, -1.00), bow=0.14, hollow=0.24,
                      tip_chord=0.07, thick=(0.17, 0.04), arc=(0.0, 0.0, -0.08))  # left (+X): long curved sickles
PELVIC = curved_fin(_side(0.06, BODY.bottom_z(0.06) + 0.10), _side(0.42, BODY.bottom_z(0.42) + 0.10),
                    (0.56, 0.54, BODY.bottom_z(0.42) - 0.24), n=3, bow=0.06, hollow=0.15, tip_chord=0.05,
                    thick=(0.10, 0.04))  # left fin (+X): small
DORSAL = curved_fin(_top(-1.02), _top(-0.36), (0, -0.20, BODY.top_z(-0.7) + 0.86), n=4, bow=0.08, hollow=0.20,
                    tip_chord=0.05, thick=(0.16, 0.05))  # smallish
DORSAL2 = curved_fin(_top(1.04, 0.04), _top(1.22, 0.04), (0, 1.24, BODY.top_z(1.13) + 0.14), n=3, bow=0.04,
                     hollow=0.15, tip_chord=0.03, thick=(0.07, 0.04))  # tiny
ANAL = curved_fin(_under(1.06, 0.03), _under(1.24, 0.03), (0, 1.26, BODY.bottom_z(1.15) - 0.14), n=3, bow=0.04,
                  hollow=0.15, tip_chord=0.03, thick=(0.07, 0.04))  # tiny
CAUDAL_UPPER = curved_fin(_top(1.20, 0.02), (0, 1.86, RISE(1.86) + 0.12), (0, 6.95, 2.85), n=9, bow=0.10,
                          hollow=-0.05, tip_chord=0.10, thick=(0.15, 0.04),
                          arc=(0.0, -0.50, 0.88))  # the signature: a scythe longer than the shark (v12: a quarter
# longer and twice as curved), arcing up and back and levelling toward its tip
CAUDAL_LOWER = curved_fin(_under(1.42, 0.02), (0, 1.88, RISE(1.88) + 0.10), (0, 2.34, -0.42), n=3, bow=0.05,
                          hollow=0.15, tip_chord=0.04, thick=(0.11, 0.04))  # small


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

    def whip(p, sp):
        """The scythe: the tail at its root, TailUpper along it, TailWhip at its end,
        each blending into the next over a long stretch, so the curved blade bends
        in one smooth sweep rather than kinking at the joints."""
        root, end = 1.0 - W.ramp(sp, 0.0, 0.45), W.ramp(sp, 0.45, 0.95)
        return W.mix(({"Tail": 1.0}, root), ({"TailUpper": 1.0}, 1.0 - root - end), ({"TailWhip": 1.0}, end))

    def lobe(p, sp):
        if sp < 0.2:
            return {"Tail": 1.0}
        return W.mix(({"Tail": 1.0}, 1.0 - W.ramp(sp, 0.2, 0.6)), ({"TailLower": 1.0}, W.ramp(sp, 0.2, 0.6)))

    geo.fin(mb, CAUDAL_UPPER, whip, hint=(1, 0, 0), tip_s=0.85, root_cap=True, name="caudal", tile=t, cut_edges=True)
    geo.fin(mb, CAUDAL_LOWER, lobe, hint=(1, 0, 0), tip_s=0.65, root_cap=True, name="caudal", tile=t, cut_edges=True)


def build(mb):
    # The fox's sly grin (v8): small curved hooks (HOOKS), a little longer than
    # v7's plain points (0.08 by 0.13), so the lean reads.
    SHARK.build_head(mb, part, upper=(0.115, 0.17), lower=(0.10, 0.16), bite='overbite', shrink=0.25,
                      upper_style=HOOKS, lower_style=dict(HOOKS, stand=0.5))
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five short slits, the last two over the pectoral fin.
    SHARK.gills(mb, GILL_YS, z=0.08, length=0.32, sizes=(0.8, 0.85, 0.85, 0.75, 0.7), lean=8, flap=0.02, drop=0.06,
                stamp=False, slit="gill_slit")  # built slits: stamped ones need untiled plates, too big at L
    SHARK.finish(mb)


# ---------------------------------------------------------------- rig

BONES = SHARK.bones([
    fin_bone("TailUpper", CAUDAL_UPPER, "Tail", (0.0, 0.5)),
    fin_bone("TailWhip", CAUDAL_UPPER, "TailUpper", (0.5, 1.0)),  # cracks like a whip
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
WHIP = pose(SHARK.pitch(50), {"TailUpper": (35, 0, 0), "TailWhip": (45, 0, 0)})  # the tail cracks up over its back

CAMERA = dict(distance=22.0 * SCALE, height=1.0 * SCALE, target=at(0, 0.8, 0.4), lens=50, size=(800, 560),
              sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=22.5 * SCALE, height=0.8 * SCALE, target=at(-1.7, 0, 1.2))  # side-on, y runs along -x
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 90)}),
    ("TAIL LEFT", pose({"Root": (90, 0, 0)}, swing(60, True))),
    ("TAIL RIGHT", pose({"Root": (90, 0, 0)}, swing(60, False))),
    ("TAIL WHIP", pose({"Root": (0, 0, 90)}, WHIP)),
    ("PITCH", pose({"Root": (0, 0, 90), "Head": (-10, 0, 0)}, SHARK.pitch(40))),
    ("FRIENDLY", pose({"Root": (-6, 0, 28), "Jaw": (10, 0, 0)}, HAPPY)),
    ("ANGRY BITE", pose({"Root": (-10, 0, 28), "Jaw": (GAPE, 0, 0)}, ANGRY)),
    ("BIG BITE", pose({"Root": (-10, 0, 28)}, SHARK.chomp(), ANGRY)),  # both jaws: the upper swings up too
    ("FINS UP", pose({"Root": (-8, 0, 0)}, SHARK.fins_down(-28),
                     {"PectoralL2": (0, -18, 0), "PectoralR2": (0, 18, 0)})),
]
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (0, 0, -6), "Jaw": (10, 0, 0)}, swing(18, False)),
            focus=at(0, 0.9, 0.6), camera=cam(15.0, 1.6), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, 0.8, 0.6), camera=cam(13.5, 3.4))
EXPRESSIONS = SHARK.expressions(focus=at(0, -2.9, 0.05), camera=cam(4.4, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.0, -0.05), camera=cam(5.0, 0.4)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -2.7, -0.05),
         camera=cam(5.8, 0.6)),
    dict(label="BITE", pose={"Root": (0, 0, 0), "Jaw": (GAPE, 0, 0)}, focus=at(0, -2.9, -0.5), camera=cam(6.4, 0.3)),
    # The deep mouth, wide open (studkit.shark, deep_mouth).
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -2.65, -0.22),
         camera=cam(6.3, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -2.65, -0.22),
         camera=cam(6.3, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -2.20, -0.22),
         camera=cam(6.5, 0.15)),
    dict(label="THE SCYTHE", pose={"Root": (0, 0, 90)}, focus=at(0, 4.1, 1.7), camera=cam(10.0, 0.6)),
    dict(label="TAIL WHIP", pose=pose({"Root": (0, 0, 90)}, WHIP), focus=at(0, -0.6, 2.4), camera=cam(15.0, 0.6)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 1.7, 1.0), camera=cam(18.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark', 'lobe_vertebrae': 6}
