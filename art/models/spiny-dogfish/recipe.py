"""Spiny dogfish: a Small (S) player shark, at the middle one of S's sizes, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own, drawn at the template's size and built at
1.46 times it, on shared stud tiles (STUD_TILES) since v7.

The spiny dogfish (Squalus acanthias) is a small, slim shark that hunts in
packs. It's named for the sharp, mildly venomous spine in front of each of
its two dorsal fins. It's slate grey with scattered white spots along its
flanks, has big green eyes and a pointed snout, and has no anal fin. The
design pushes those, following reports/Shark character design appeal.md (the
pup band):
- Signature: the spines. A tall ivory spike leans back in front of each
  dorsal fin, sticking up out of the outline, on the dorsal's bone.
- Outline: a slim, pointed torpedo with two small, spiked dorsals and no anal
  fin. The epaulette is a flat walker, the horn shark a blunt-headed crusher,
  the bonnethead a small hammer, and the swell shark a chubby balloon.
- Pushed (v6): a slimmer, sleeker body and a thinner tail stock, leaning
  forward eagerly with the snout dipped, while the tail sweeps up behind into
  a tall, sharp upper lobe, like a dog's tail mid-wag. The spines are taller,
  the pectorals swept-back sickles. Toned down: two small dorsals behind the
  spines, small pelvics and a small lower tail lobe.
- Slate grey with white stud spots, a pale belly and big green eyes.
- Eyes and brows (v6): puppy eyes. Big and round, with a big, bright green
  iris, big pupils and three glints, looking eagerly ahead; happy lower lids
  raised in a smile; raised, arched brows.
- Studs and gills (v7): every stamped part shares stud tiles of 1.2 studs, 3
  variants each, its small faces (nose dome, fin tips, caps) on the tiles
  too, as on the bigger tiers; the white spots are the flank tiles' studs, so
  they ride the tiles. The gill slits are built as thin dark plates on the
  skin, so the plates under them share the tiles.
- Mouth (v8): a clean deep mouth: no gum ridge and no spare rows, as befits
  the sunny pack pup, but a trough of a lower jaw, fleshy corners and a
  ridged throat running from red at the lips into a black gullet, like every
  shark's. Its panting zigzag of small blades stays as it was.
- v13 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): the slim pack hunter pushed.
  The snout runs a third longer, a flat pointed wedge; the spines are half
  again as long and thicker at the root, standing clear of small swept
  dorsals; and it has a hunter's mouth in miniature: a chin under the front
  of the mouth, the corner back behind the eye, the lips parted nearly to
  it, and each row one saw edge of solid oblique blades all raked toward the
  corners, as the real dogfish's teeth are (15 above, 14 below, where it had
  45 small flat ones in all). The pant is a little shallower (6 degrees, not
  8), since the longer mouth opens further at the front.

Size (proposed): 11.2 studs (9.2 in v6, at 1.2 times the drawing; 8.8 in v4,
before the tail swept up), 1.46 times the lemon shark's drawing: each tier is
1.2 x 3.2^(1/6) times the one below (user, 2026-10-31). Axes: the shark faces
-Y, +Z is up, and its left side is +X.
"""
from studkit import body, geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, station

NAME = "spiny-dogfish"
OBJECT_NAME = "SpinyDogfish"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Pack Pup (sunny): perky and happy, big sparkling puppy eyes smiling from below, raised arched "
               "brows, an open-mouthed pant showing a zigzag of small blades")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 1173  # new stud patches: its old map was flagged (the user, 2026-11-06: "fix the flagged sharks and remaining risks"; AGENTS.md, "Uploading to Roblox")
FIXED_SEED = 173  # what its shape and chunks keep, so the mesh and SectionData stay as they were
SCALE = 1.456709  # S, its middle size: 1.2 x 3.2^(1/6) times the lemon shark's (user, 2026-10-31)
TILE = 1.2  # shared stud tile size in built studs

PALETTE = {
    "body": (118, 124, 134),     # slate grey
    "back": (104, 110, 120),
    "head": (118, 124, 134),
    "head_top": (104, 110, 120),
    "ledge": (100, 106, 116),
    "belly": (236, 238, 240),
    "jaw": (230, 232, 234),
    "fin": (108, 114, 124),
    "fin_tip": (108, 114, 124),
    "spine": (240, 232, 210),    # the signature: ivory spines
    "spine_side": (206, 198, 178),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 249, 244),
    "eye_iris": (52, 206, 96),   # big, bright green eyes, as the real fish has
    "eye_pupil": (18, 16, 22),
    "eye_hi": (250, 250, 246),
    "brow": (70, 74, 84),
    "lid": (118, 124, 134),
    "lash": (60, 64, 72),
    "gum": (150, 56, 76),
    "gill_slit": (41, 43, 47),   # the slits, built as thin dark plates on the skin: the flank at 35%
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_pupil", "eye_hi", "brow", "lid", "lash",
                 "spine", "spine_side", "gum", "mouth", "tongue", "gill_slit", "gullet"]
# Shared stud tiles for every stamped skin part (toolkit.md, STUD_TILES), as on
# the bigger tiers. The white spots are the flank tiles' studs, so they ride
# the tiles.
STUD_TILES = dict(size=TILE, parts=["back", "head_top", "body", "head", "belly", "jaw", "fin", "fin_tip"],
                  variants=2, seed=SEED, ngons=True)

_QUIET = {"x": {"depth": 0.30}, "slash": {"depth": 0.28}, "zigzag": {"depth": 0.28},
          "studs": {"lift": 0.28}, "inlet": {"lift": 0.24}}
_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
SPOTS = dict(_FIELD, fill=(0.4, 0.9), drop=0.75, chance=1.0, color=(244, 246, 248))  # scattered white spots
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID, chance=0.40, max=1,
                 kinds={"studs": 3, "x": 1, "inlet": 1}, params=_QUIET, seams=(0.30, 1, 0.16)),
    "head_top": dict(field=dict(_FIELD, chance=0.90), alpha=_SOLID, chance=0.20, max=1,
                     kinds={"studs": 1}, params=_QUIET, seams=(0.25, 1, 0.16)),
    "body": dict(field=SPOTS, alpha=_SOLID),
    "head": dict(field=dict(_SMALL, chance=0.25), alpha=_FAINT, chance=0.06, max=1, kinds={"studs": 1, "x": 1},
                 params=_QUIET, seams=(0.25, 1, 0.16)),
    "belly": dict(field=dict(_SMALL, chance=0.45), alpha=_FAINT, chance=0.12, max=1,
                  kinds={"studs": 2, "x": 1, "inlet": 1, "zigzag": 1}, params=_QUIET,
                  checker=0.012, checker_cell=0.42, seams=(0.30, 1, 0.16)),
    "jaw": dict(field=dict(_SMALL, chance=0.25), alpha=_FAINT, chance=0.10, max=1, kinds={"x": 2, "inlet": 1},
                params=_QUIET),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID, chance=0.30, max=1,
                kinds={"studs": 2, "x": 2, "slash": 1}, params=_QUIET),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=0.75), alpha=_SOLID, chance=0.15, max=1,
                    kinds={"x": 1}, params=_QUIET),
}

# ---------------------------------------------------------------- shape

BROW_LIFT = 0.02  # low enough that the brows lie on the head (v4: their back corners floated)
# (y, half width, top, bottom), at the drawing's size: a long, pointed snout
# and a slim body that tapers evenly to the tail.
_REAL = [
    # v13: the snout runs 0.35 further forward, a long flat wedge, and the head is deep under the mouth, a chin.
    station(-4.30, 0.05, 0.06, -0.04),  # the pointed snout tip
    station(-4.10, 0.14, 0.13, -0.09),
    station(-3.84, 0.23, 0.20, -0.14),
    station(-3.56, 0.32, 0.28, -0.20),
    station(-3.28, 0.40, 0.35, -0.33),  # front of the mouth
    station(-2.98, 0.48, 0.43, -0.40),
    station(-2.68, 0.53, 0.49, -0.44),
    station(-2.30, 0.56, 0.54, -0.45),  # mouth corner (v13: it was at -2.68), behind the eye
    station(-1.70, 0.57, 0.57, -0.44),
    station(-1.05, 0.55, 0.57, -0.41),
    station(-0.40, 0.50, 0.53, -0.38),
    station(0.25, 0.43, 0.47, -0.33),
    station(0.90, 0.35, 0.40, -0.27),
    station(1.50, 0.27, 0.33, -0.20),
    station(2.05, 0.20, 0.27, -0.14),
    station(2.50, 0.15, 0.23, -0.08),  # the slim tail stock
    station(2.80, 0.11, 0.21, -0.04),
    station(3.00, 0.07, 0.20, -0.01),
    station(3.12, 0.04, 0.19, 0.01),
]


def _slim(stations, y0, k):
    """Narrow every station behind y0 to k of its width: a sleeker body."""
    return [dict(st, w=st["w"] * (k + (1.0 - k) * max(0.0, min(1.0, (y0 - st["y"]) / 0.6)))) for st in stations]


# The pup's build, pushed past the real shark (style.md, "Silhouettes"): a
# slimmer, sleeker body and a thinner tail stock, leaning forward eagerly,
# its snout dipped a little, while the tail sweeps up behind into a tall,
# sharp upper lobe, like a dog's tail mid-wag.
RISE = curve([(-4.30, -0.14), (-2.70, -0.05), (-1.20, 0.02), (0.20, 0.0), (1.30, 0.07), (2.30, 0.24),
              (3.12, 0.40)])
STATIONS = bend(sculpt(_slim(_REAL, -2.3, 0.90),
                       [("top", -0.9, 1.6, -0.03), ("bottom", -0.9, 1.6, -0.05),  # sleek
                        ("top", 1.9, 1.2, -0.04), ("bottom", 1.9, 1.2, -0.05)]), RISE)  # a thin tail stock
MOUTH = lift([(-3.28, -0.13), (-2.98, -0.19), (-2.68, -0.20), (-2.30, -0.13), (-2.16, -0.09)], RISE)
# Eyes (v6): the pack pup's puppy eyes. Big, round eyes with a big iris, big
# pupils and three glints, looking eagerly ahead and up; happy lower lids
# raised in a smile, higher at the back, where a cheek would push them; a
# bright green iris. Raised, arched brows, their inner ends
# up. Their tilt is steep because the head slopes away under them: brow_tilt
# turns a brow about the body's side axis before it's laid on the head, and
# v5's 10 degrees left the inner ends lower than the outer, a stern V.
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "Currently a lot of them look like they just have flaps
# especially for the lower jaw on big bites"): the pack pup is sunny, so its
# mouth is clean, with no gum ridge and no spare rows ("doesnt need to have
# gums or thick gums for all sharks"), but it gets the same trough of a lower
# jaw, fleshy corners and ridged throat as the hunters, painted from red at the
# lips into a black gullet (DEEP_PARTS ramps), as the blue shark's is.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and dropped
# they left holes beside the jaw at rest: side_walls paints each wall's
# inner half, which shows only inside the open mouth, as the throat, and
# its outer half, the skin closing the jaw's seam at rest, stays skin.
DEEP = dict(gums="none", side_walls="gullet",
            parts=dict(tongue="mouth", lining="gullet", arch="bag", throat="gullet", gullet="gullet"))
# Its big puppy eyes sit low on a slim head, so blink lids parked straight
# behind them poked through the roof of the open mouth: they wait a little
# further in and higher (lid_shift, drawn studs: inward, back, up), and close
# as before. The head is slim there, so the room is narrow: 0.02 lower and they
# show in the open mouth again, 0.02 higher and they poke out of the top.
LIDS = (0.1, 0.0, 0.125)
SHARK = Shark(STATIONS, MOUTH, corner=-2.30, eye=(-3.05, 0.17 + RISE(-3.05), 0.23),
              joints=[-2.18, -0.90, 0.20, 1.10, 1.90, 2.60], tail_end=3.00, brow_half=(0.19, 0.035, 0.05),
              brow_lift=BROW_LIFT, scale=SCALE, tile=TILE, arch=0.45, chin=0.92, iris=0.68, pupil=0.50,
              gaze=(0.35, 0.15), lid_rest=(0.0, 0.22), lid_tilt=(0.0, 8.0), brow_tilt=60.0, rest_gape=6,
              palate_lip="gum", gape=60, eye_round=0.54, sparkle=3, brow_curve=0.2, brow_taper=0.75,
              deep_mouth=DEEP, lid_shift=LIDS, slot_close=0.2, hinge=(0.55, 0.5, 0.5),
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HEAD_END = -2.22  # body faces in front of this are "head": fewer stamps
END = 3.12  # where the body ends, between the tail lobes


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    p = "belly" if kind == "bottom" else "body" if kind == "top" else body.ROUND_SEGMENT_PARTS[k]
    upper = kind == "top" or (kind == "side" and k <= 1)  # the back, seen from above and behind
    if p == "body" and y < HEAD_END:
        return "head_top" if upper else "head"
    if p == "body" and upper:
        return "back"
    return p


def _side(y, z, inset=0.04):
    """A point on the left flank at (y, z), set into the skin."""
    return (BODY.surface_x(y, z) - inset, y, z)


def _low(y, up=0.12, inset=0.04):
    """A point low on the left flank, `up` above the belly."""
    return _side(y, BODY.bottom_z(y) + up, inset)


def _top(y, inset=0.05):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


def _mid(y, dz=0.0):
    """On the centreline at y, dz above the body's middle."""
    p = BODY.params_at(y)
    return (0, y, p["zc"] + dz)


# Pushed: the spines, the swept pectorals and the tall, sharp upper tail
# lobe. Toned down: two small dorsals behind the spines, small pelvics, a
# small lower lobe and, as on the real fish, no anal fin (style.md,
# "Silhouettes").
PECTORAL = curved_fin(_low(-1.92), _low(-1.32), (1.36, -0.86, BODY.bottom_z(-1.4) - 0.40), bow=0.10, hollow=0.20,
                      tip_chord=0.06, thick=(0.15, 0.05), arc=(0.0, 0.0, -0.05))  # left (+X): swept sickles
PELVIC = curved_fin(_low(0.40, 0.08), _low(0.84, 0.08), (0.58, 1.00, BODY.bottom_z(0.70) - 0.20), n=3, bow=0.05,
                    hollow=0.12, tip_chord=0.05, thick=(0.10, 0.04))  # left fin (+X): small
DORSAL = curved_fin(_top(-0.66), _top(-0.02), (0, 0.10, BODY.top_z(-0.40) + 0.40), n=4, bow=0.10, hollow=0.18,
                    tip_chord=0.06, thick=(0.14, 0.05))  # small and swept, behind its spine
DORSAL2 = curved_fin(_top(1.42, 0.04), _top(1.88, 0.04), (0, 1.98, BODY.top_z(1.63) + 0.30), n=3, bow=0.08,
                     hollow=0.16, tip_chord=0.05, thick=(0.11, 0.04))  # smaller, over the rising tail
CAUDAL_UPPER = curved_fin(_top(2.42, 0.02), _mid(END - 0.08, 0.04), (0, END + 0.56, RISE(END) + 0.98), bow=0.09,
                          hollow=0.22, tip_chord=0.04, thick=(0.13, 0.04))  # tall, sharp and perked up
CAUDAL_LOWER = curved_fin(_under(2.62, 0.02), _mid(END - 0.06, -0.02), (0, END + 0.16, RISE(END) - 0.40), n=4,
                          bow=0.06, hollow=0.14, tip_chord=0.04, thick=(0.11, 0.04))  # small
# v13: half again as long and thicker at the root, standing well clear of the small swept fins behind them.
SPINES = [  # (y, height, bone): ivory spikes leaning back in front of each dorsal
    (-0.78, 1.34, "Dorsal"),
    (1.31, 1.06, "Dorsal2"),
]


def _spines(mb):
    """The signature: a tall spike leaning back in front of each dorsal fin."""
    for y, h, bone in SPINES:
        geo.tooth(mb, (0.0, y, BODY.top_z(y) - 0.05), (0, 1, 0), geo.norm((0, 0.46, 1)), (1, 0, 0), 0.22, h, 0.13,
                  {bone: 1.0}, parts=("spine", "spine_side"))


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
    # v13: a hunter's mouth in miniature. Each row is one saw edge, as the real dogfish's is: solid oblique blades
    # all raked toward the corners (rake), fewer and bigger, in a grin that runs back behind the eye.
    T = dict(form="blade", thick=0.5, rake=32, profile=[(0.0, 0.9), (0.25, 1.0), (0.8, 0.85), (1.0, 0.55)])
    SHARK.build_head(mb, part, upper=(0.15, 0.16), lower=(0.15, 0.16), bite="grin", shrink=0.15,
                     upper_style=dict(T), lower_style=dict(T, square=True, stand=0.5))
    SHARK.build_eyes(mb)
    _fins(mb)
    _spines(mb)
    # Gills: Five small slits, all ahead of the pectoral fin, built as thin dark
    # plates on the skin so the plates under them can share the stud tiles.
    SHARK.gills(mb, (-2.14, -2.04, -1.94, -1.84, -1.74), z=0.04 + RISE(-1.94), length=0.24, width=0.035,
                sizes=(0.8, 0.85, 0.85, 0.8, 0.7), lean=6, flap=0.014, stamp=False, slit="gill_slit")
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

swing, cam = SHARK.swing, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)


def at(x, y, z):
    """A focus point drawn on the old, straight body, moved with the bend."""
    return SHARK.at(x, y, z + RISE(y))


CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.1), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=14.0 * SCALE, height=0.8 * SCALE, target=at(0, 0, 0.1))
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
            focus=at(0, -0.8, 0.2), camera=cam(11.8, 1.2), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, 0.0, 0.2), camera=cam(10.0, 3.2))
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.0, 0.05), camera=cam(4.0, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.4, 0.0), camera=cam(5.2, 0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -3.1, 0.0),
         camera=cam(6.2, 0.6)),
    dict(label="BITE", pose={"Root": (0, 0, 0), "Jaw": (GAPE, 0, 0)}, focus=at(0, -3.0, -0.45), camera=cam(6.6, 0.3)),
    # The deep mouth, wide open (studkit.shark, deep_mouth). These focus points are on the bent body as built
    # (SHARK.at), since the mouth line already bends with it.
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY),
         focus=SHARK.at(0, -2.9, -0.35), camera=cam(7.6, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY),
         focus=SHARK.at(0, -2.9, -0.35), camera=cam(7.6, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY),
         focus=SHARK.at(0, -2.60, -0.40), camera=cam(8.0, 0.15)),
    dict(label="SPINES", pose={"Root": (0, 0, 90)}, focus=at(0, 0.2, 0.8), camera=cam(6.0, 0.8)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 2.5, 0.3), camera=cam(6.0, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.0, 0.1), camera=cam(13.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark', 'seed': FIXED_SEED, 'fin_spines': True}
