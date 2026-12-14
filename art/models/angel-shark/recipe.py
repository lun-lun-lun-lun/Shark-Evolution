"""Angel shark: a Small (S) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own, drawn at the template's size and built at
2.12 times it, on shared stud tiles.

Angel sharks (Squatina) are flat ambush hunters that lie buried in sand. They
look half like a ray: a flat, rounded head with the mouth at its front edge
and the eyes on top, huge wing-like pectoral fins, smaller pelvic wings, and
a slim tail with two small dorsals and a tail fin whose lower lobe is the
bigger. Sandy, freckled skin hides them. The design pushes those, following
reports/Shark character design appeal.md (the juvenile band):
- Signature: the wings. The pectorals spread wide from behind the head like
  a ray's, so from above it reads as an angel or a plane.
- Outline (v5, pushed past the real shark): the lowest profile in the
  roster, the body pressed about a quarter flatter behind the eyes and the
  tail thinner. From above it's a diamond: huge pointed wing pectorals swept
  back from just behind the head, and pointed pelvic wings tucked in behind
  them (the wobbegong's are round paddles). Toned down: two small dorsals
  far back on the thin tail, whose lower lobe is the bigger.
- Sandy with dark freckle studs, a white belly and pale icy-blue eyes on top.
- Eyes and brows (v6): long, hard-cornered eyes narrowed to a slit by level
  lids top and bottom, tipped up a little at the back, slit pupils with one
  glint in a pale icy-blue iris lit white round the slit, and thin, straight
  brows: a calm ninja's watch.
- Mouth (v8): a deep mouth with light gums, a thin pink line and one spare row
  behind each front row, a trough of a lower jaw, fleshy corners and a ridged
  throat into black; its needles hook back into the mouth.
- v14 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): flatter to the eye and more
  of a ray, the wings a fifth wider with broad, blunt tips and front corners
  that bulge forward beside the head, free of it, the pelvic wings spread
  wider, the head a round disc three tenths wider over a pinched neck, and the
  tail's lower lobe longer; the mouth a trap across the head's front edge,
  running back behind the eyes over a deeper jaw, parted nearly to its corners
  on 54 solid needles (daggers) where it had 79 flat ones, with the real
  shark's bare gap at the middle of each row; and a row of nine dark thorns
  down the middle of the back, which no other shark has.

Size (proposed): 2.12 times the lemon shark's drawing. Axes: the shark faces
-Y, +Z is up, and its left side is +X.
"""
from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, solid_tooth, station

NAME = "angel-shark"
OBJECT_NAME = "AngelShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Sand Ninja (sage): patient and calm, narrowed slit-pupil eyes of pale ice watching up from "
               "the sand under thin, straight brows, needle tips peeking from a closed trap of a mouth")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 181
SCALE = 2.122002  # S, its biggest size: two steps of 1.2 x 3.2^(1/6) above the lemon shark's (user, 2026-10-31)
TILE = 1.2  # shared stud tile size in built studs

PALETTE = {
    "body": (212, 188, 142),     # sand
    "back": (198, 174, 130),
    "head": (212, 188, 142),
    "ledge": (190, 166, 124),
    "belly": (248, 244, 234),
    "jaw": (244, 238, 226),
    "gills": (212, 188, 142),
    "fin": (206, 182, 136),
    "fin_tip": (206, 182, 136),
    "caudal_root": (206, 182, 136),  # where the tail fin's lobes close inside the tail, as a flat swatch (see _fins)
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (104, 180, 228), # pale icy blue: the sage's unusual eye
    "eye_ring": (228, 243, 252), # lit white round the slit
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),
    "brow": (120, 96, 66),
    "lid": (212, 188, 142),
    "lash": (100, 78, 54),
    "gum": (190, 118, 126),      # a thin line of dull flesh-pink gum (light gums)
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow",
                 "lid", "lash", "mouth", "tongue", "gum", "gullet", "caudal_root"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "ledge", "belly", "jaw", "fin", "fin_tip"],
                  variants=3, seed=SEED, ngons=True)  # no island for the chin's white dome (the user, 2026-11-06)

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
FRECKLES = dict(_FIELD, fill=(0.4, 0.9), drop=0.7, chance=1.0, color=(112, 84, 60))  # dark freckles, as studs
STAMPS = {
    "back": dict(field=FRECKLES, alpha=_SOLID),
    "body": dict(field=FRECKLES, alpha=_SOLID),
    "head": dict(field=dict(FRECKLES, fill=(0.3, 0.7)), alpha=_SOLID),
    "ledge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(FRECKLES, size=0.11), alpha=_SOLID),
    "fin_tip": dict(field=dict(FRECKLES, size=0.11), alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: flat as a board, with
# a round disc of a head three tenths wider than it was (v14), the mouth right at
# its front edge over a jaw deep enough for needles, a neck pinched in where
# the wings start, and a thin tail.
_REAL = [
    station(-3.75, 0.44, 0.05, -0.09),  # the rounded front edge: the mouth is right at the front
    station(-3.66, 0.68, 0.09, -0.17),
    station(-3.56, 0.82, 0.12, -0.23),  # front of the mouth
    station(-3.30, 0.95, 0.18, -0.28),  # the trap's lower jaw
    station(-3.04, 1.01, 0.22, -0.28),
    station(-2.82, 0.98, 0.24, -0.25),  # mouth corner, behind the eye
    station(-2.30, 0.58, 0.27, -0.19),  # the neck, where the wings begin
    station(-1.80, 0.64, 0.29, -0.20),
    station(-1.20, 0.62, 0.30, -0.20),
    station(-0.60, 0.55, 0.29, -0.19),
    station(0.00, 0.46, 0.27, -0.17),
    station(0.60, 0.36, 0.24, -0.14),
    station(1.20, 0.27, 0.21, -0.11),
    station(1.80, 0.20, 0.18, -0.08),
    station(2.35, 0.15, 0.16, -0.06),
    station(2.80, 0.11, 0.14, -0.04),
    station(3.15, 0.07, 0.13, -0.02),
    station(3.35, 0.03, 0.12, -0.01),
]
# The Sand Ninja, pushed past the real shark (style.md, "Silhouettes"): the
# lowest profile in the roster. Behind the eyes the body is pressed about a
# quarter flatter, the tail is thinner, and from above the wings make a
# diamond. The head keeps its height where the eyes sit on top, so the lids
# still wait hidden inside it (lid_park).
FLAT = curve([(-3.00, 1.0), (-2.40, 0.80), (-1.30, 0.70), (0.60, 0.74), (2.60, 0.82)])
THIN = curve([(0.0, 1.0), (1.2, 0.84), (2.8, 0.80)])
STATIONS = [dict(st, w=st["w"] * THIN(st["y"]), h=st["h"] * FLAT(st["y"]) * THIN(st["y"])) for st in _REAL]
MOUTH = [(-3.56, -0.04), (-3.30, -0.07), (-3.04, -0.08), (-2.82, -0.05), (-2.68, -0.03)]  # a wide trap at the very front
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal and menacing"): the lower jaw a trough, fleshy
# corners, and a ridged throat into black, the trap the ninja springs from the
# sand. Light gums, a thin pink line and one spare row folded behind each front
# row: the sage is patient, not a villain, so it gets less than the hunters'
# thick Jaws gums ("doesnt need to have gums or thick gums for all sharks").
# Painted darker the deeper it goes (DEEP_PARTS), red at the lips, then dark,
# then black.
# The skin walls from the palate's edge down to the throat at each corner
# stood as pale wedges in the open mouth's top corners: side_walls=False
# leaves them out, and the jaw's skin and the cheek close the outside.
DEEP = dict(gums="light", side_walls=False,
            parts=dict(palate=("bag", "gullet"), gum_in=("mouth", "bag"), ridge=("mouth", "bag"),
                       wall=("mouth", "bag", "gullet"), floor=("bag", "gullet"), tongue="bag", lining="gullet",
                       arch="bag", throat="gullet", gullet="gullet", fold="gum"))
# The blink lids wait close behind the eyes on the thin head (lid_park); with
# the mouth open they poked through its roof, so they wait a little higher
# (lid_shift, drawn studs: inward, back, up).
LIDS = (0.0, 0.0, 0.06)
# Eyes (style.md, "Personality"): the Sand Ninja's, calm and watchful. Long,
# hard-cornered eyes narrowed to a slit by level lids top and bottom, tipped up
# a little at the back, slit pupils with one glint in a pale icy-blue iris lit
# white round the slit, and thin, straight brows.
SHARK = Shark(STATIONS, MOUTH, corner=-2.82, eye=(-3.10, 0.17, 0.16), joints=[-2.76, -1.10, 0.30, 1.30, 2.20, 2.95],
              tail_end=3.25, eye_turn=(-0.10, 0.25), iris=0.64, brow_half=(0.15, 0.024, 0.035), brow_lift=-0.12,
              brow_sink=0.025, brow_tilt=-3.0, lid_park=0.12, scale=SCALE, tile=TILE, arch=0.25, chin=0.85, pupil=0.30,
              pupil_aspect=0.36, gaze=(0.0, 0.5), lid_rest=(0.30, 0.24), gape=60, eye_aspect=1.40, eye_round=0.25,
              eye_slant=5.0, sparkle=1, iris_ring=0.42, brow_taper=0.6, deep_mouth=DEEP, lid_shift=LIDS,
              slot_close=0.25, hinge=(0.5, 0.5, 0.5), spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
# The lids wait just behind each eye: behind an eye on top of a head this flat is straight down, and parked
# any further they poked out underneath.
BODY = SHARK.body
TAIL_END = STATIONS[-1]["y"]
HEAD_END = -2.72
GILL_YS = (-2.62, -2.55, -2.48, -2.41, -2.34)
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


def _flank(y, f, inset=0.04):
    """A point on the left flank (+X) at y, f of the way from the body's centre
    line to its top (f > 0) or bottom (f < 0), set into the skin."""
    p = BODY.params_at(y)
    z = p["zc"] + f * p["h"]
    return (BODY.surface_x(y, z) - inset, y, z)


def _top(y, inset=0.04):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.03):
    return (0, y, BODY.bottom_z(y) + inset)


def _zc(y):
    return BODY.params_at(y)["zc"]


# The wings are the signature, pushed (v14: a fifth wider again): huge
# pectorals whose front corners bulge forward beside the head, free of it, as
# only an angel shark's do (a ray's are joined to its head), with broad,
# blunt tips, and pelvic wings spread behind them, so the outline from above is
# a kite (sharp where the wobbegong's paddles are round). Their tips droop a
# touch, pressing on the sand. The dorsals stay small, far back on the thin
# tail, and the tail's lower lobe is the bigger.
PECTORAL = curved_fin(_flank(-2.50, -0.05, 0.07), _flank(-0.62, -0.10, 0.07), (3.25, -1.62, _zc(-1.6) - 0.06), n=6,
                      bow=0.20, hollow=0.05, tip_chord=0.40, thick=(0.16, 0.04),
                      arc=(0.0, 0.0, 0.05))  # left wing (+X): its middle a touch up, its tip down
PELVIC = curved_fin(_flank(-0.46, -0.10), _flank(0.62, -0.14), (1.96, 0.62, _zc(0.2) - 0.05), n=5, bow=0.14,
                    hollow=0.06, tip_chord=0.22, thick=(0.15, 0.04), arc=(0.0, 0.0, 0.03))  # left (+X): smaller wings
DORSAL = curved_fin(_top(1.24), _top(1.66), (0, 1.60, BODY.top_z(1.45) + 0.28), n=3, bow=0.06, hollow=0.10,
                    tip_chord=0.05, thick=(0.11, 0.04))  # two small dorsals on the tail
DORSAL2 = curved_fin(_top(2.04), _top(2.42), (0, 2.38, BODY.top_z(2.25) + 0.23), n=3, bow=0.06, hollow=0.10,
                     tip_chord=0.04, thick=(0.10, 0.04))
CAUDAL_UPPER = curved_fin(_top(2.88, 0.02), (0, TAIL_END - 0.02, _zc(TAIL_END) + 0.03),
                          (0, TAIL_END + 0.06, _zc(TAIL_END) + 0.34), n=3, bow=0.06, hollow=0.12, tip_chord=0.05,
                          thick=(0.10, 0.04))  # the smaller lobe
CAUDAL_LOWER = curved_fin(_under(2.88, 0.02), (0, TAIL_END - 0.02, _zc(TAIL_END) - 0.01),
                          (0, TAIL_END + 0.20, _zc(TAIL_END) - 0.80), n=4, bow=0.08, hollow=0.14, tip_chord=0.05,
                          thick=(0.11, 0.04))  # the bigger lobe is underneath


def _fins(mb):
    t = SHARK.fin_tile
    for s in (1, -1):
        a, b = ("PectoralL", "PectoralL2") if s > 0 else ("PectoralR", "PectoralR2")

        def pec(p, sp, a=a, b=b):
            if sp < 0.15:
                return SHARK.weights(p)  # the wing's root runs along the body: it bends with it
            r = W.ramp(sp, 0.5, 0.85)
            return W.mix(({a: 1.0}, 1.0 - r), ({b: 1.0}, r))

        geo.fin(mb, mirror(PECTORAL, s), pec, hint=(0.05 * s, 0, 1), tip_s=0.80, name="pectoral",
                tile=t, cut_edges=True)
        geo.fin(mb, mirror(PELVIC, s), lambda p, sp: SHARK.weights(p), hint=(0.05 * s, 0, 1), tip_s=0.75,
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

    # Their root caps sit inside the tail, out of sight. As "fin" each was an oval island in the colour map with
    # one dark freckle in it, and the two lay side by side: flat, that could be misread (AGENTS.md, "Uploading
    # to Roblox"). So they're a flat swatch. The user, 2026-11-06, "Yes, redraw them".
    geo.fin(mb, CAUDAL_UPPER, lobe("TailUpper"), hint=(1, 0, 0), tip_s=0.75, root_cap=True, root_part="caudal_root",
            name="caudal", tile=t, cut_edges=True)
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.75, root_cap=True, root_part="caudal_root",
            name="caudal", tile=t, cut_edges=True)


# Thorns (v14): a row of small dark thorns down the middle of the back, from behind the head to the first
# dorsal, as the sawback angel shark and young angel sharks carry. They show from above, where the game's
# camera sits, and no other shark has them.
THORN_YS = (-2.05, -1.70, -1.35, -1.00, -0.65, -0.30, 0.05, 0.40, 0.75)


def _thorns(mb):
    for k, y in enumerate(THORN_YS):
        root = (0.0, y, BODY.top_z(y) - 0.015)
        size = 1.0 - 0.04 * k
        solid_tooth(mb, root, (1, 0, 0), geo.norm((0.0, 0.45, 1.0)), (0, -1, 0), 0.13 * size, 0.11 * size,
                    (0.07 * size, 0.09 * size), SHARK.weights(root), form="blade", parts=("brow", "lash"))


def build(mb):
    # Needles, as a real angel shark's: v8 (user, 2026-10-31: "teeth shapes
    # specifc to the shark") hooks them back into the mouth, the grip of a trap
    # that snaps shut on passing fish.
    # v14: solid needles (daggers, curving in), half as many and nearly twice as thick, in a trap that stays
    # parted on them nearly to its corners, with the real shark's bare gap at the middle of each row.
    T = dict(form="dagger", thick=0.6, bend=0.3, gap=0.05)
    SHARK.build_head(mb, part, upper=(0.09, 0.14), lower=(0.09, 0.14), bite='overbite', shrink=0.15,
                      upper_style=dict(T, hook=10), lower_style=dict(T, hook=10, square=True, stand=0.5))
    SHARK.build_eyes(mb)
    _fins(mb)
    _thorns(mb)
    # Gills: Five small slits low on the flat head's side, on the flank: the body is too flat for lower.
    SHARK.gills(mb, GILL_YS, z=_zc(GILL_YS[2]) + 0.03, length=0.14, width=0.03, sizes=(0.8, 0.85, 0.85, 0.8, 0.7),
                lean=4, flap=0.012)
    SHARK.finish(mb)


# ---------------------------------------------------------------- rig

BONES = SHARK.bones([
    fin_bone("TailUpper", CAUDAL_UPPER, "Tail"),
    fin_bone("TailLower", CAUDAL_LOWER, "Tail"),
    fin_bone("PectoralL", PECTORAL, "Chest", (0.0, 0.5)),
    fin_bone("PectoralL2", PECTORAL, "PectoralL", (0.5, 1.0)),
    fin_bone("PectoralR", mirror(PECTORAL, -1), "Chest", (0.0, 0.5)),
    fin_bone("PectoralR2", mirror(PECTORAL, -1), "PectoralR", (0.5, 1.0)),
    fin_bone("Dorsal", DORSAL, "Spine2"),
    fin_bone("Dorsal2", DORSAL2, "Spine3"),
])

# ---------------------------------------------------------------- sheets

swing, at, cam = SHARK.swing, SHARK.at, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)

CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.0), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=15.5 * SCALE, height=0.8 * SCALE, target=at(0, 0, 0.0))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 90)}),
    ("TAIL LEFT", pose({"Root": (90, 0, 0)}, swing(60, True))),
    ("TAIL RIGHT", pose({"Root": (90, 0, 0)}, swing(60, False))),
    ("WINGS FLAP", pose({"Root": (-8, 0, 0)}, SHARK.fins_down(-24),
                        {"PectoralL2": (0, -16, 0), "PectoralR2": (0, 16, 0)})),
    ("PITCH", pose({"Root": (0, 0, 90), "Head": (-10, 0, 0)}, SHARK.pitch(40))),
    ("FRIENDLY", pose({"Root": (-6, 0, 28), "Jaw": (10, 0, 0)}, HAPPY)),
    ("AMBUSH BITE", pose({"Root": (-20, 0, 28), "Head": (-12, 0, 0), "Jaw": (GAPE, 0, 0)}, ANGRY)),
    ("BIG BITE", pose({"Root": (-10, 0, 28)}, SHARK.chomp(), ANGRY)),  # both jaws: the upper swings up too
    ("FROM ABOVE", {"Root": (90, 0, 0)}),
]
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (0, 0, -6), "Jaw": (10, 0, 0)}, swing(18, False)),
            focus=at(0, -0.6, 0.0), camera=cam(12.4, 4.2), phone_px=(96, 48))  # from above: wings and eyes on top
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, -0.4, 0.0), camera=cam(11.0, 3.4))
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.1, 0.05), camera=cam(3.8, 1.0))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.3, -0.05), camera=cam(5.0, 0.8)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -3.0, 0.0),
         camera=cam(5.4, 1.4)),
    dict(label="BITE", pose={"Root": (0, 0, 0), "Jaw": (GAPE, 0, 0)}, focus=at(0, -3.3, -0.35), camera=cam(5.6, 0.4)),
    # The deep mouth, wide open (studkit.shark, deep_mouth), framed for the wide, flat head.
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -3.27, -0.25),
         camera=cam(6.0, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -3.27, -0.25),
         camera=cam(6.2, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -2.90, -0.30),
         camera=cam(5.6, 0.15)),
    dict(label="WINGS FROM ABOVE", pose={"Root": (0, 0, 180)}, focus=at(0, -0.5, 0.0), camera=cam(8.6, 9.6)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 2.6, 0.1), camera=cam(6.0, 1.2)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.0, 0.0), camera=cam(13.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark', 'view': {'turn': (28, 0, 36), 'back': (28, 0, -56), 'height': 0.2}}
