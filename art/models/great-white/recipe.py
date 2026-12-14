"""Great white shark: a Large (L) player shark, in the advanced stud style.

The user's pick for L. Built from the animal's general shape, with no
references downloaded, on the lemon shark's rig through studkit.shark (the
same bones, face rig and mouth machinery) on a body of its own. Drawn at the
template's scale and built at 4.50 times it, since each tier is
1.2 x 3.2^(1/6) times the one below (user, 2026-10-31), on shared stud tiles:
2.25 studs, 3 variants, with its small faces (nose dome, fin tips, caps) on
the tiles too. The gill slits are built as thin dark plates on the skin, so
the plates under them share the tiles.

The real great white (Carcharodon carcharias) is the classic big shark: a
thick, conical snout, a robust torpedo of a body, a tall triangular first
dorsal, long pectorals, a crescent tail with keels on the tail stock, big
triangular teeth, and a grey back over a white belly with a ragged line
between. It's also Hungry Shark's mascot, so everything here is our own
(D14): the colours come from the real shark, and the face from our style.
Following reports/Shark character design appeal.md (the juvenile band):
- Signature: the jagged line where the grey meets the white, built as whole
  plates in a zigzag, and a row of big triangular teeth that shows at rest.
- Outline: the robust torpedo, the tall straight-edged triangle of a dorsal
  and the crescent tail; bulkier than the mako, which shares its family.
- Slate grey over white, darker fin tips, and a dark slate iris for the
  famous dark eye, with whites so it stays friendly.
- Mouth (v10): a deep mouth with realistic gums, the Jaws look: thick pink
  gums carrying the triangles, two spare rows folded behind each, a trough of
  a lower jaw, fleshy corners and a ridged throat into black.
- v16 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): a heavy jaw, deep under the
  front of the mouth, so the resting slot has room for big teeth; the mouth
  runs back under the eye and its lips stay parted nearly to the corner, a
  long grin; 29 solid triangles (blades, thick at the root), the biggest a
  little way round from the front; the chest humped higher and wider over a
  thinner tail stock; a taller dorsal with two notches out of its trailing
  edge (real great whites are told apart by theirs); a bigger crescent; and
  old scars, a rake of three on the left cheek and a cut on the right flank.

Size (proposed): 36.1 studs. Axes: the shark faces -Y, +Z is up, and its left
side is +X.
"""
import bisect
import random

from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, station, torn

NAME = "great-white"
OBJECT_NAME = "GreatWhite"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Curious Champion (leader): a fierce, focused stare under a firm brow, hard-cornered eyes tipped"
               " up with one glint, and a wide grin of big interlocking triangles")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 1109  # new stud patches: its old map was flagged (the user, 2026-11-06: "fix the flagged sharks and remaining risks"; AGENTS.md, "Uploading to Roblox")
FIXED_SEED = 109  # what its shape and chunks keep, so the mesh and SectionData stay as they were
SCALE = 4.502893  # L: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
TILE = 2.25  # shared stud tile size in built studs: bigger plates on a bigger shark, for fewer triangles

PALETTE = {
    "back": (98, 110, 126),      # slate grey
    "body": (118, 130, 146),
    "head": (118, 130, 146),
    "white": (246, 246, 244),    # the belly, and the white teeth of the jagged line
    "jaw": (240, 240, 238),
    "gill_slit": (41, 46, 51),   # the slits, built as thin dark plates on the skin
    "fin": (104, 116, 132),
    "fin_tip": (78, 88, 102),    # darker fin tips
    "keel": (90, 100, 116),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (32, 38, 54),    # dark slate: the famous dark eye, with whites
    "eye_ring": (82, 100, 126),  # a steel ring round the pupil: the dark eye lit, bright and curious
    "eye_pupil": (12, 12, 18),
    "eye_hi": (246, 244, 236),
    "brow": (60, 68, 82),
    "lid": (118, 130, 146),
    "lash": (44, 50, 62),
    "scar": (206, 214, 224),     # old scars, pale on the slate: a champion has been in fights
    "gum": (222, 110, 124),      # thick, wet, flesh-pink gums: the Jaws look (realistic gums)
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow", "lid",
                 "lash", "mouth", "tongue", "gum", "gill_slit", "gullet", "scar"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "white", "jaw", "fin", "fin_tip", "keel"],
                  variants=2, seed=SEED, ngons=True)

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "head": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "white": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "keel": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: a thick conical snout
# and a robust, deep middle.
_REAL = [
    station(-3.95, 0.10, 0.09, -0.07),  # snout tip
    station(-3.78, 0.30, 0.25, -0.20),
    station(-3.55, 0.50, 0.42, -0.36),
    station(-3.28, 0.70, 0.58, -0.60),  # front of the mouth: a deep, heavy chin under it
    station(-2.98, 0.86, 0.72, -0.72),
    station(-2.66, 0.98, 0.84, -0.80),
    station(-2.40, 1.05, 0.93, -0.85),
    station(-2.14, 1.09, 1.00, -0.88),  # mouth corner, well back under the eye
    station(-1.90, 1.11, 1.05, -0.89),
    station(-1.40, 1.14, 1.12, -0.90),
    station(-0.75, 1.14, 1.14, -0.88),  # the deep, robust middle
    station(-0.10, 1.04, 1.06, -0.80),
    station(0.55, 0.86, 0.90, -0.66),
    station(1.15, 0.64, 0.70, -0.48),
    station(1.65, 0.44, 0.52, -0.32),
    station(2.05, 0.28, 0.38, -0.19),
    station(2.38, 0.19, 0.29, -0.10),  # the tail stock, with a keel on each side
    station(2.62, 0.16, 0.25, -0.05),
    station(2.82, 0.10, 0.22, -0.01),
    station(2.96, 0.05, 0.21, 0.02),
]
# The champion's build, pushed past the real shark (style.md, "Silhouettes"):
# the back arched high over a deep chest, a narrow waist, and the tail stock
# sweeping up into the crescent. The head is left as it was.
RISE = curve([(-1.6, 0.0), (-0.6, 0.08), (0.8, 0.0), (2.0, 0.08), (2.96, 0.26)])
STATIONS = bend(sculpt(_REAL, [("top", -0.9, 1.5, 0.42), ("bottom", -0.9, 1.4, 0.20), ("width", -0.9, 1.6, 0.10),
                               ("top", 1.3, 1.0, -0.16), ("bottom", 1.1, 1.0, -0.12), ("width", 1.4, 1.2, -0.06)]),
                RISE)
MOUTH = [(-3.28, -0.26), (-2.98, -0.38), (-2.66, -0.44), (-2.40, -0.40), (-2.14, -0.26), (-1.98, -0.18)]
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal and menacing"): the lower jaw a trough under thick,
# wet, flesh-pink gums, two spare rows folded behind each front row, fleshy
# corners, and a ridged throat into black. Realistic gums because the champion
# is a hunter, the Jaws look the user asked for ("the realistic gums read as
# more scary, menacing, or evil like jaws").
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
# Eyes (style.md, "Eyes by shark"): the champion's predator stare, fierce but not
# evil (user, 2026-10-31: "the great white looks too kind"). Wide, hard-cornered
# eyes tipped up at the back under a heavy, focused upper lid; smaller pupils with
# one hard glint in the famous dark eye; thick, low brows set in a firm V with a
# flick at the back.
SHARK = Shark(STATIONS, MOUTH, corner=-2.14, eye=(-2.86, 0.22, 0.20), joints=[-2.00, -0.60, 0.40, 1.15, 1.75, 2.30],
              tail_end=2.82, brow_half=(0.24, 0.062, 0.065), brow_lift=0.03, brow_tilt=-12.0, scale=SCALE, tile=TILE,
              pupil=0.34, gaze=(0.5, 0.0), lid_rest=(0.30, 0.0), lid_tilt=(14.0, 0.0), chin=0.95, palate_lip="gum",
              gape=75, eye_aspect=1.2, eye_round=0.30, eye_slant=8.0, sparkle=1, iris_ring=0.80, brow_end=0.12,
              brow_taper=0.75, deep_mouth=DEEP, slot_close=0.2, hinge=(0.55, 0.5, 0.5),
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HEAD_END = -2.05
DRAWN_YS = [st["y"] for st in STATIONS]  # the drawn stations, before the tiles cut in more


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    # The jagged line: grey teeth hang from the ledge down into the white, at
    # random plates. White teeth rising into the grey read as white patches
    # stuck on the flank, since the ledge's shaded step cuts them off. Each
    # tooth fills one gap between drawn stations, as it did before the scale-up
    # (2026-10-31), so the extra stations the tiles cut in keep it as wide.
    gap = bisect.bisect_right(DRAWN_YS, y) - 1
    tooth = -2.6 < y < 2.2 and random.Random(FIXED_SEED * 31 + gap).random() < 0.45
    if kind == "side" and k == 5 and tooth:
        return "back"
    if kind == "bottom" or k >= 5:
        return "white"
    # The plates under the gill slits are plain skin on the shared tiles: the slits are built on top.
    if k == 4:
        return "back"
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
PECTORAL = curved_fin(_side(-1.98, -0.50), _side(-1.12, -0.62), (2.80, -0.52, -1.66), bow=0.08, hollow=0.20,
                      tip_chord=0.05, thick=(0.19, 0.05), arc=(0.0, 0.0, -0.10))  # left (+X): long swept arms
DORSAL = torn(curved_fin(_top(-1.16), _top(0.22), (0, 0.30, 3.70), n=6, bow=0.05, hollow=0.12, tip_chord=0.06,
                         thick=(0.22, 0.05)), [(0.42, 0.34, 0.16), (0.70, 0.30, 0.12)])  # the tall triangle, its back edge a little hollow
DORSAL2 = curved_fin(_top(1.66, 0.04), _top(1.96, 0.04), (0, 1.90, BODY.top_z(1.86) + 0.24), n=3, bow=0.04,
                     hollow=0.15, tip_chord=0.04, thick=(0.09, 0.04))  # tiny
PELVIC = curved_fin(_side(0.94, BODY.bottom_z(0.94) + 0.10), _side(1.30, BODY.bottom_z(1.30) + 0.10),
                    (0.66, 1.34, BODY.bottom_z(1.30) - 0.26), n=3, bow=0.06, hollow=0.15, tip_chord=0.05,
                    thick=(0.09, 0.03))  # left fin (+X)
ANAL = curved_fin(_under(1.72, 0.03), _under(1.98, 0.03), (0, 1.94, BODY.bottom_z(1.86) - 0.20), n=3, bow=0.04,
                  hollow=0.12, tip_chord=0.03, thick=(0.08, 0.03))  # tiny
KEEL = lift([  # left keel (+X), mirrored for the right
    dict(s=0.00, le=(0.18, 2.02, 0.10), te=(0.10, 2.85, 0.10), t=0.08),
    dict(s=1.00, le=(0.34, 2.25, 0.10), te=(0.26, 2.72, 0.10), t=0.04),
], RISE)
CAUDAL_UPPER = curved_fin(_top(2.30, 0.02), (0, 2.86, RISE(2.86) + 0.12), (0, 4.20, 2.80), bow=0.08, hollow=0.24,
                          tip_chord=0.06, thick=(0.15, 0.04))  # a bigger crescent
CAUDAL_LOWER = curved_fin(_under(2.38, 0.02), (0, 2.88, RISE(2.88) + 0.10), (0, 3.96, -1.90), bow=0.08,
                          hollow=0.20, tip_chord=0.06, thick=(0.14, 0.04))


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
    # Big, broad triangles, a row of which shows at rest. v11 (user, 2026-10-31:
    # "certain sharks (ex: Megalodon, great white) could do with bigger more
    # exaggerated teeth or teeth shapes specifc to the shark"): a quarter bigger,
    # broad as they're tall like a great white's, leaning a little into the mouth.
    # The lower row stands up from its lip, square to it (2026-11-01): leaning all the way out to the upper
    # lip, the side teeth lay on the gum as slanted sticks, as the megalodon's did.
    # v16: solid blades, thick at the root (TOOTH_STYLE form), the biggest a little way round from the front
    # (profile), on a jaw deep enough for them, with the lips parted nearly to the corner (slot_close).
    T = dict(form="blade", thick=0.5, profile=[(0.0, 0.85), (0.2, 1.0), (0.75, 0.8), (1.0, 0.5)])
    SHARK.build_head(mb, part, upper=(0.20, 0.36), lower=(0.18, 0.30), bite="grin", shrink=0.15,
                      upper_style=dict(T, hook=8), lower_style=dict(T, hook=8, square=True, stand=0.35))
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five long slits, all ahead of the pectoral fin, the middle ones longest.
    SHARK.gills(mb, (-1.97, -1.84, -1.71, -1.58, -1.47), z=0.14, length=0.40,
                sizes=(0.9, 1.0, 1.0, 0.95, 0.85), lean=6, flap=0.026,
                stamp=False, slit="gill_slit")  # built slits: stamped ones need untiled plates, too big at L
    # Scars: a rake of three across the left cheek and one long cut on the right flank.
    SHARK.scars(mb, [(-2.52, 0.62, 0.42, 38), (-2.38, 0.66, 0.50, 38), (-2.24, 0.62, 0.40, 38)], side=1)
    SHARK.scars(mb, [(-0.2, 0.45, 0.9, 62)], side=-1)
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

CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.2), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=14.0 * SCALE, height=0.8 * SCALE, target=at(0, 0, 0.2))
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
            focus=at(0, -0.6, 0.55), camera=cam(12.5, 0.8), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, 0.0, 0.5), camera=cam(10.0, 3.2))
EXPRESSIONS = SHARK.expressions(focus=at(0, -2.9, 0.2), camera=cam(4.4, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.1, 0.1), camera=cam(5.2, 0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -2.8, 0.1),
         camera=cam(6.0, 0.6)),
    dict(label="BITE", pose={"Root": (-10, 0, 30), "Jaw": (GAPE, 0, 0)}, focus=at(0, -2.9, -0.5), camera=cam(8.0, 0.8)),
    # The deep mouth, wide open (studkit.shark, deep_mouth).
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -2.6, -0.50),
         camera=cam(9.5, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -2.6, -0.50),
         camera=cam(9.5, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -2.14, -0.40),
         camera=cam(10.0, 0.15)),
    dict(label="JAGGED LINE", pose={"Root": (0, 0, 90)}, focus=at(0, -0.6, -0.1), camera=cam(6.0, 0.2)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 2.6, 0.3), camera=cam(6.6, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.0, 0.3), camera=cam(13.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark', 'seed': FIXED_SEED}
