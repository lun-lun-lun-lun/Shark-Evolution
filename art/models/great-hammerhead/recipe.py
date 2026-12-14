"""Great hammerhead: a Large (L) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own. Drawn at the template's scale and built at
4.50 times it (L: each tier is 1.2 x 3.2^(1/6) times the one below; user,
2026-10-31), on shared stud tiles: 1.9 studs, 3 variants, with its small
faces (nose dome, fin tips, caps) on the tiles too. The gill slits are built
as thin dark plates on the skin, so the plates under them share the tiles.

The real great hammerhead (Sphyrna mokarran) is the biggest hammerhead: a
wide, flat, T-shaped head with a nearly straight front edge and an eye at
each end, a towering, sickle-shaped first dorsal (the tallest for its size of
any shark), a small second dorsal, a long upper tail lobe, and a bronze-grey
back over a white belly. The design pushes those, following
reports/Shark character design appeal.md (the juvenile band):
- Signature: the hammer, straight across the front and wider than anything
  else in the ocean at its size, with big eyes on its tips. It's a mallet,
  not the bonnethead's round spade.
- The towering sickle of a dorsal, which reads from every side.
- Outline (v6, pushed past the real shark): a level, stoic carriage. The back
  humps up under the dorsal, the tallest sickle in the roster with its tip
  hooked back, over a flat belly, then drops away to a long, thin tail stock.
  Tall sickle pelvics and anal fin, and a long sickle upper lobe. Toned down:
  short sickle pectorals, a small second dorsal and a short lower lobe.
- Bronze-grey over white.
- Eyes and brows (v7): the stoic's flat, unimpressed stare: heavy level lids
  above and below narrow square-cornered eyes to a slit, with small pupils,
  one glint and a cool grey-blue iris, under flat, straight, thick brows.
- Mouth (v9): a deep mouth with light gums: a thin pink gum line and one
  spare row behind notched triangles above and narrow, upright blades below;
  a trough of a lower jaw, fleshy corners and a ridged throat into black.
- v14 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): the hammer a seventh wider,
  with a notch in the middle of its front edge, as a great hammerhead's has
  (a lobe each side of it bulges forward of the straight edge); the dorsal a
  quarter taller still; a firm jaw that drops under the hammer, so the mouth
  is a mass below the blade and its slot has room for teeth; and 19 solid
  teeth a quarter bigger than the 27 flat ones: above, triangles with a
  shoulder each side of the point (three-cusped blades, which read as
  serrated), below, narrow upright blades. The mouth is as wide and as long
  as it was: modest, under the hammer.

Size (proposed): 40.1 studs. Axes: the shark faces -Y, +Z is up, and its left
side is +X.
"""
from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, mirror, pose, sculpt, station

NAME = "great-hammerhead"
OBJECT_NAME = "GreatHammerhead"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Stoic (tough): a loner, heavy, level, unimpressed lids narrowing the eyes at the hammer's ends,"
               " flat thick brows and a flat downturned mouth")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 1127  # new stud patches: its old map was flagged (the user, 2026-11-06: "fix the flagged sharks and remaining risks"; AGENTS.md, "Uploading to Roblox")
FIXED_SEED = 127  # what its shape and chunks keep, so the mesh and SectionData stay as they were
SCALE = 4.502893  # L: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
TILE = 1.9  # shared stud tile size in built studs

PALETTE = {
    "back": (126, 118, 100),     # bronze-grey
    "body": (148, 140, 122),
    "head": (148, 140, 122),
    "hammer": (138, 130, 112),
    "ledge": (116, 108, 92),
    "belly": (244, 242, 236),
    "jaw": (238, 236, 230),
    "gill_slit": (52, 49, 43),   # the slits, built as thin dark plates on the skin
    "fin": (130, 122, 104),
    "fin_tip": (112, 104, 88),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (116, 148, 184),  # cool grey-blue
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),
    "brow": (76, 70, 58),
    "lid": (148, 140, 122),
    "lash": (60, 56, 46),
    "gum": (200, 118, 128),      # a thin, duller flesh-pink gum line (light gums)
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_pupil", "eye_hi", "brow", "lid", "lash",
                 "mouth", "tongue", "gum", "gill_slit", "gullet"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "hammer", "ledge", "belly", "jaw", "fin", "fin_tip"],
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
    "hammer": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "ledge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: the hammer, full width
# right from its straight front edge and thick enough at its tips to hold the
# eyes and their parked lids; then a neck with the mouth under it, and a body.
_REAL = [
    station(-3.95, 1.96, 0.12, -0.12),  # the hammer's straight front edge (v14: a seventh wider all along)
    station(-3.85, 2.13, 0.17, -0.17),
    station(-3.70, 2.18, 0.24, -0.24),  # its widest, with the eyes on the tips
    station(-3.52, 2.08, 0.26, -0.26),
    station(-3.34, 1.56, 0.29, -0.29),  # the back edge sweeps in to the neck
    station(-3.16, 0.96, 0.34, -0.30),
    station(-2.96, 0.68, 0.42, -0.70),  # front of the mouth: a firm jaw drops under the hammer (v14)
    station(-2.72, 0.70, 0.52, -0.75),
    station(-2.48, 0.73, 0.60, -0.77),
    station(-2.24, 0.76, 0.66, -0.77),  # mouth corner
    station(-1.90, 0.80, 0.74, -0.74),
    station(-1.30, 0.86, 0.82, -0.70),
    station(-0.60, 0.86, 0.86, -0.68),
    station(0.10, 0.78, 0.82, -0.62),
    station(0.80, 0.64, 0.70, -0.50),
    station(1.40, 0.48, 0.56, -0.38),
    station(1.95, 0.34, 0.44, -0.26),
    station(2.40, 0.23, 0.33, -0.16),
    station(2.75, 0.15, 0.26, -0.08),
    station(3.00, 0.09, 0.23, -0.03),
    station(3.14, 0.04, 0.22, 0.01),
]


def _between(stations, ys):
    """Extra stations at ys, on straight lines between the old ones, so a bump
    pushed over them comes out round rather than as a ridge."""
    out = list(stations)
    for y in ys:
        a, b = next((a, b) for a, b in zip(stations, stations[1:]) if a["y"] < y < b["y"])
        t = (y - a["y"]) / (b["y"] - a["y"])
        out.append({k: a[k] + (b[k] - a[k]) * t for k in ("y", "w", "h", "zc")})
    return sorted(out, key=lambda st: st["y"])


# The stoic's build, pushed past the real shark (style.md, "Silhouettes"): a
# level carriage, the back humping up under the towering dorsal over a flat
# belly, then dropping away to a long, thin tail stock. The hammer and the
# face are left as they were.
RISE = curve([(-1.2, 0.0), (1.4, 0.0), (2.5, 0.05), (3.14, 0.12)])
STATIONS = bend(sculpt(_between(_REAL, (-1.60, -0.95, -0.25, 0.45, 1.10)),
                       [("top", -0.50, 1.30, 0.34), ("bottom", 0.50, 1.40, -0.07),
                        ("top", 1.60, 1.60, -0.20), ("bottom", 1.80, 1.30, -0.08)]), RISE)
# v14: the mouth line lower, under the hammer's underside, so the upper lip has room to rise off the teeth.
MOUTH = [(-2.96, -0.40), (-2.72, -0.45), (-2.48, -0.48), (-2.24, -0.46), (-2.08, -0.42)]
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal and menacing"): the lower jaw a trough, fleshy
# corners, and a ridged throat into black. Light gums, a thin pink gum line and
# one spare row: the stoic is tough, not a villain ("doesnt need to have gums or
# thick gums for all sharks").
# Painted darker the deeper it goes (DEEP_PARTS), as on the great white: red at
# the lips, then dark, then black, so the open mouth reads as a hole ringed by
# pink gums and white teeth, even on phones that draw no shadows.
# The skin walls from the palate's back edge down to the throat at each
# corner stay skin (side_walls=True): they never show in a big bite.
DEEP = dict(gums="light", side_walls=True,
            parts=dict(palate=("bag", "gullet"), gum_in=("mouth", "bag"), ridge=("mouth", "bag"),
                       wall=("mouth", "bag", "gullet"), floor=("bag", "gullet"), tongue="bag", lining="gullet",
                       arch="bag", throat="gullet", gullet="gullet", fold="gum"))
# Notched triangles (user, 2026-10-31: "teeth shapes specifc to the shark"): a
# great hammerhead's upper teeth are broad triangles with a notch low on the
# edge toward the corner, its lower ones narrower and upright. Each upper tooth
# leans a little toward its corner (rake) and splits into a tall point and a
# low shoulder (the notch); less of both than the tiger shark's cockscombs.
# teeth() lays the cusps out one way round the whole lip, so the notch faces
# the corner on the right side, the one the hero and close-ups show, and the
# front on the left.
# v14: solid (form="blade"), and a shoulder each side of the point (three cusps), which reads as a serrated
# triangle; bigger and fewer, the biggest a little way round from the front.
NOTCH = dict(rake=10, cusps=3, cusp_heights=[0.5, 1.0, 0.5], hook=6, form="blade", thick=0.5,
             profile=[(0.0, 0.85), (0.25, 1.0), (0.75, 0.85), (1.0, 0.55)])
# The eyes face out from the hammer's tips, turned forward so both show from
# the front, and level, so their lids park straight in, deep in the hammer.
# Turned less far forward than before (-0.34, was -0.40) and parked deeper
# (0.85, was 0.60): the parked blink lids stuck out of the hammer's swept-back
# edge behind each eye.
# Eyes and brows (user, 2026-10-31: "I wanna see the eyes changed per shark"):
# the stoic's flat, unimpressed stare. Square-cornered eyes a little wider than
# tall, narrowed by heavy level lids above and below, small pupils lowered just
# enough that the one glint shows under the lid, a cool grey-blue iris, and
# flat, straight, thick block brows. Shaped brows can't be used here: laid on
# the skin, they slid along the hammer's top edge into long bars.
SHARK = Shark(STATIONS, MOUTH, corner=-2.24, eye=(-3.70, 0.0, 0.17), joints=[-1.90, -0.40, 0.50, 1.20, 1.90, 2.50],
              tail_end=3.00, eye_turn=(-0.34, 0.0), brow_half=(0.21, 0.06, 0.065), brow_lift=-0.02, brow_tilt=0.0,
              lid_park=0.85, scale=SCALE, tile=TILE, arch=0.45, pupil=0.28, gaze=(0.4, -0.3), lid_rest=(0.38, 0.20),
              lid_tilt=(0.0, 0.0), gape=65, snout_lift=0,  # the hammer, not a nose, is the front: it stays flat
              eye_aspect=1.08, eye_round=0.30, sparkle=1, deep_mouth=DEEP, slot_close=0.25,
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HAMMER_END = -3.10  # body faces in front of this are the hammer
HEAD_END = -1.95


def part(kind, k, y, i, j):
    if kind == "cap":
        return "hammer" if i == 0 else "body"
    if kind == "bottom" or k >= 5:
        return "belly"
    if y < HAMMER_END:
        return "hammer"
    # The plates under the gill slits are plain skin on the shared tiles: the slits are built on top.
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
DORSAL = curved_fin(_top(-1.12), _top(0.14), (0, 1.16, BODY.top_z(-0.5) + 3.40), n=6, bow=0.10, hollow=0.24,
                    tip_chord=0.13, thick=(0.24, 0.05))  # the towering sickle, its tip hooked back (v14: taller)
# v14: the hammer's front edge. A great hammerhead's has a notch in its middle: a lobe each side of it bulges
# forward of the straight edge, flat in the hammer's plane and rooted inside it.
LOBE = curved_fin((0.06, -3.90, 0.0), (0.06, -3.70, 0.0), (1.92, -3.90, 0.0), n=5, bow=0.34, hollow=0.0,
                  tip_chord=0.10, thick=(0.20, 0.16))  # left (+X)
PECTORAL = curved_fin(_side(-1.84, -0.42), _side(-1.20, -0.52), (1.62, -1.02, -1.02), bow=0.08, hollow=0.22,
                      tip_chord=0.04, thick=(0.17, 0.04))  # left (+X): short sickles, toned down
DORSAL2 = curved_fin(_top(1.86, 0.04), _top(2.14, 0.04), (0, 2.16, BODY.top_z(2.0) + 0.22), n=3, bow=0.04,
                     hollow=0.18, tip_chord=0.03, thick=(0.09, 0.04))  # small
PELVIC = curved_fin(_side(0.84, BODY.bottom_z(0.84) + 0.10), _side(1.30, BODY.bottom_z(1.30) + 0.10),
                    (0.60, 1.46, BODY.bottom_z(1.30) - 0.64), n=4, bow=0.08, hollow=0.30, tip_chord=0.04,
                    thick=(0.14, 0.04))  # left fin (+X): tall sickles
ANAL = curved_fin(_under(1.70, 0.03), _under(2.10, 0.03), (0, 2.22, BODY.bottom_z(1.90) - 0.40), n=4, bow=0.06,
                  hollow=0.26, tip_chord=0.03, thick=(0.11, 0.04))  # a sickle too
CAUDAL_UPPER = curved_fin(_top(2.38, 0.02), (0, 3.06, RISE(3.06) + 0.12), (0, 4.62, 2.02), n=6, bow=0.08,
                          hollow=0.20, tip_chord=0.07, thick=(0.15, 0.04))  # a long sickle
CAUDAL_LOWER = curved_fin(_under(2.52, 0.02), (0, 3.08, RISE(3.08) + 0.10), (0, 3.44, -0.70), n=4, bow=0.06,
                          hollow=0.20, tip_chord=0.04, thick=(0.13, 0.04))  # much shorter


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
        geo.fin(mb, mirror(LOBE, s), lambda p, sp: SHARK.weights(p), parts=("hammer", "hammer"), hint=(0, 0, 1),
                name="lobe", tile=t, cut_edges=True)
    geo.fin(mb, DORSAL, lambda p, sp: SHARK.weights(p) if sp < 0.2 else {"Dorsal": 1.0},
            hint=(1, 0, 0), tip_s=0.80, name="dorsal", tile=t, cut_edges=True)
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
    # The stoic's set mouth (v9): notched triangles above (NOTCH), wider than
    # v8's plain ones (0.13 by 0.20) so each half still reads; narrow, upright
    # blades below, their tips standing between.
    # v14: solid, and a quarter bigger on the firmer jaw.
    SHARK.build_head(mb, part, upper=(0.22, 0.27), lower=(0.14, 0.24), bite='overbite', shrink=0.2, upper_style=NOTCH,
                      lower_style=dict(hook=6, form="blade", thick=0.6, square=True, stand=0.4))
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five slits, the last over the pectoral fin.
    SHARK.gills(mb, (-1.86, -1.74, -1.62, -1.50, -1.47), z=0.08, length=0.34,
                sizes=(0.9, 1.0, 1.0, 0.95, 0.85), lean=8, flap=0.022, drop=0.04,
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
    fin_bone("Dorsal", DORSAL, "Chest"),
    fin_bone("Dorsal2", DORSAL2, "Spine4"),
])

# ---------------------------------------------------------------- sheets

swing, at, cam = SHARK.swing, SHARK.at, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)

CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.3), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=18.5 * SCALE, height=0.8 * SCALE, target=at(-0.3, 0, 1.0))  # side-on, y runs along -x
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
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (0, 0, -6), "Jaw": (10, 0, 0)}, swing(18, False)),
            focus=at(0, -0.6, 1.25), camera=cam(14.2, 2.0), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, -0.4, 1.9), camera=cam(13.8, 3.2))
# Framed on the near eye at the hammer's end, with the mouth beside it: framed on the hammer's middle, the sheet
# showed the far eye edge-on and cut the near one off, so the lids and brows couldn't be judged.
EXPRESSIONS = SHARK.expressions(focus=at(-1.4, -3.4, -0.1), camera=cam(3.0, 0.5), base_pose={"Root": (-6, 0, 40)})
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 6), "Jaw": (8, 0, 0)}, focus=at(0, -3.4, -0.2), camera=cam(7.6, 0.8)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -3.2, 0.0),
         camera=cam(6.6, 1.0)),
    # The deep mouth, wide open (studkit.shark, deep_mouth).
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -2.60, -0.16),
         camera=cam(8.8, 0.25)),  # the whole hammer in view
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -2.60, -0.16),
         camera=cam(8.8, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -2.50, -0.06),
         camera=cam(8.2, 0.15)),
    dict(label="HAMMER FROM ABOVE", pose={"Root": (0, 0, 180)}, focus=at(0, -3.2, 0.2), camera=cam(5.6, 5.6)),
    dict(label="NOTCHED EDGE", pose={"Root": (0, 0, 0)}, focus=at(0, -3.6, 0.0), camera=cam(5.6, 7.0)),
    dict(label="UNDER THE HAMMER", pose={"Root": (-10, 0, 30), "Jaw": (30, 0, 0)}, focus=at(0, -2.8, -0.3),
         camera=cam(6.6, -1.6)),
    dict(label="DORSAL", pose={"Root": (0, 0, 90)}, focus=at(0, 0.3, 2.6), camera=cam(9.6, 0.8)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 2.9, 1.1), camera=cam(9.0, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.33, 1.3), camera=cam(15.6, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark', 'seed': FIXED_SEED, 'skull_scale': 0.6}
