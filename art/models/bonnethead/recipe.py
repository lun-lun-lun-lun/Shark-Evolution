"""Bonnethead: a Small (S) player shark, at the middle one of S's sizes, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark: the same bones, face rig and mouth
machinery, on a body of its own (the user, 2026-10-31: sharks must differ in
shape). Drawn at the template's scale and built at 1.46 times it, on
shared stud tiles (STUD_TILES) since v8.

The real bonnethead (Sphyrna tiburo) is the smallest hammerhead: its head is a
smooth, rounded spade (a "bonnet") with an eye at each tip, its mouth sits
underneath behind the bonnet, and it has a tall, swept first dorsal fin, a
small second dorsal and a long upper tail lobe. The design pushes those,
following reports/Shark character design appeal.md (the pup band):
- Signature: the bonnet, a flat, round spade of a head much wider than the
  body, with big eyes on its tips turned a little forward. It reads from
  every side, the follow camera included, since it sticks out past the body.
- A tall, swept, hammerhead-style dorsal over a sleek body.
- Pushed (v6): a slimmer body bent into a gentle, relaxed arch, highest under
  the dorsal, with the bonnet tipped down toward the sand in front of it and
  the tail sinking lazily behind. The dorsal is taller than the rest of the
  tier's, with a soft, rounded tip, leaning back at ease, and the upper tail
  lobe is long, low and drooping at its tip. Toned down: small pectorals,
  pelvics, anal fin and second dorsal, and a small lower lobe.
- A slate blue-grey body over a pale belly, with warm orange eyes.
- Eyes and brows (v7): mellow and contented. Soft, round eyes with
  medium-large pupils and two glints, a relaxed upper lid drooping a little at
  the back and the lower lid raised a touch, as if after a good meal; a warm
  tangerine iris with a light peach ring; soft, thin brows.
- Studs and gills (v8): at this new size, studs drawn straight into the map
  fell under 4.5 px, so every stamped part shares stud tiles of 1.2 studs, 3
  variants each, its small faces (nose dome, fin tips, caps) on the tiles
  too. The gill slits are built as thin dark plates on the skin, so the
  plates under them share the tiles; the back slits drop a little less, so
  the last one stays off the colour line's chamfer.
- Mouth (v9): a clean deep mouth: no gum ridge and no spare rows, as befits
  the mellow beachcomber, but a trough of a lower jaw, fleshy corners and a
  ridged throat running from red at the lips into a black gullet, like every
  shark's. Its nibbling teeth with crushers behind stay as they were.
- v13 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): a wider, rounder shovel.
  The bonnet's front edge is half an ellipse, a fifth wider and two thirds
  deeper front to back, so from above it is a round spade (the great
  hammerhead keeps the straight bar); the body behind it is slimmer; and the
  dorsal is a third taller, with its soft tip. The small mouth stays small,
  under the bonnet: its pointed teeth are solid and a little bigger (45,
  where it had 59 flat ones), with the flat crushers behind them in the lower
  row, on a jaw a little deeper.

Size (proposed): 12.1 studs (9.9 in v7, at 1.2 times the drawing; 9.5 before
v6's longer tail lobe), 1.46 times the lemon shark's drawing: each tier is
1.2 x 3.2^(1/6) times the one below (user, 2026-10-31; wiki size-tiers). Axes:
the shark faces -Y, +Z is up, and its left side is +X.
"""
from studkit import body, geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, station

NAME = "bonnethead"
OBJECT_NAME = "Bonnethead"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Beachcomber (foodie): mellow and friendly, soft half-lidded eyes as content as after a good "
               "meal, an easy smile, nibbling teeth with crushers behind")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 79
SCALE = 1.456709  # S, its middle size: 1.2 x 3.2^(1/6) times the lemon shark's (user, 2026-10-31)
TILE = 1.2  # shared stud tile size in built studs

PALETTE = {
    "body": (128, 144, 164),     # slate blue-grey
    "back": (112, 128, 150),
    "head": (128, 144, 164),
    "head_top": (112, 128, 150),
    "ledge": (100, 114, 132),
    "belly": (238, 240, 244),
    "jaw": (234, 236, 240),
    "fin": (116, 132, 152),
    "fin_tip": (116, 132, 152),  # plain tips: the segment stays for skins to use
    "mouth": (128, 36, 52),      # coral-pink inside, as on the lemon shark
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (248, 118, 56),  # a warm tangerine orange on a cool shark
    "eye_ring": (255, 184, 118),  # a light, sunny peach ring round the pupil
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),
    "brow": (70, 80, 98),
    "lid": (128, 144, 164),      # eyelids are head-coloured skin
    "lash": (54, 62, 78),
    "gum": (150, 56, 76),
    "gill_slit": (45, 50, 57),   # the slits, built as thin dark plates on the skin: the flank at 35%
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
# Smooth, flat-colour parts: no stamps, no bevel (style.md, "Smooth parts").
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow",
                 "lid", "lash", "gum", "mouth", "tongue", "gill_slit", "gullet"]
# Shared stud tiles for every stamped skin part (toolkit.md, STUD_TILES): at this
# size the studs drawn straight into the map fell under 4.5 px.
STUD_TILES = dict(size=TILE, parts=["back", "head_top", "body", "head", "belly", "jaw", "fin", "fin_tip"],
                  variants=3, seed=SEED, ngons=True)

_QUIET = {"x": {"depth": 0.30}, "slash": {"depth": 0.28}, "zigzag": {"depth": 0.28},
          "studs": {"lift": 0.28}, "inlet": {"lift": 0.24}}
# The lemon shark's stamps.
_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))  # small patches where studs must stay quiet
_SOLID = (0.55, 0.85)  # stud strength on the back, head top, flanks and fins
_FAINT = (0.30, 0.55)  # on the face, belly and jaw
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID, chance=0.40, max=1,
                 kinds={"studs": 3, "x": 1, "inlet": 1}, params=_QUIET, seams=(0.30, 1, 0.16)),
    "head_top": dict(field=dict(_FIELD, chance=0.90), alpha=_SOLID, chance=0.20, max=1,
                     kinds={"studs": 1}, params=_QUIET, seams=(0.25, 1, 0.16)),
    "body": dict(field=dict(_FIELD, chance=0.85), alpha=_SOLID, chance=0.32, max=1,
                 kinds={"studs": 3, "x": 2, "slash": 1, "inlet": 1}, params=_QUIET, seams=(0.35, 1, 0.16)),
    # The face stays quiet: stamps compete with the eyes (report, "Readability").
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

# (y, half width, top, bottom), at the drawing's scale: the bonnet, a flat,
# round spade much wider than the body; then a neck where the mouth sits, and a
# sleek body.
_REAL = [
    # v13: a wider, rounder shovel. The front edge is half an ellipse 1.52 across each way and 0.94 deep (it was
    # 1.28 and 0.55, nearer a bar), so from above it is a round spade and not a small hammer.
    station(-4.42, 0.34, 0.06, -0.06),  # the bonnet's round front edge
    station(-4.36, 0.62, 0.10, -0.10),
    station(-4.24, 0.90, 0.14, -0.14),
    station(-4.06, 1.16, 0.19, -0.19),
    station(-3.80, 1.38, 0.24, -0.24),
    # Its widest, with the eyes on the tips. The lids wait well inside the
    # bonnet (lid_park), where it's thick enough to hide them.
    station(-3.48, 1.52, 0.28, -0.28),
    station(-3.24, 1.44, 0.29, -0.29),
    station(-3.03, 1.14, 0.26, -0.26),  # its back edge sweeps in to the neck
    station(-2.84, 0.78, 0.34, -0.37),  # front of the mouth
    station(-2.62, 0.68, 0.44, -0.46),
    station(-2.40, 0.66, 0.52, -0.51),
    station(-2.20, 0.67, 0.58, -0.54),  # mouth corner
    station(-1.90, 0.70, 0.62, -0.55),
    station(-1.20, 0.72, 0.66, -0.56),
    station(-0.50, 0.68, 0.64, -0.52),
    station(0.20, 0.60, 0.58, -0.46),
    station(0.90, 0.50, 0.50, -0.38),
    station(1.50, 0.40, 0.42, -0.30),
    station(2.05, 0.30, 0.35, -0.22),
    station(2.50, 0.22, 0.29, -0.15),
    station(2.85, 0.15, 0.25, -0.09),
    # The tail runs on into the tail fin and tapers out between the lobes.
    station(3.08, 0.09, 0.22, -0.04),
    station(3.20, 0.04, 0.20, 0.00),
]


def _slim(stations, y0, k):
    """Narrow every station behind y0 to k of its width: a slender body."""
    return [dict(st, w=st["w"] * (k + (1.0 - k) * max(0.0, min(1.0, (y0 - st["y"]) / 0.6)))) for st in stations]


# The beachcomber's build, pushed past the real shark (style.md,
# "Silhouettes"): the bonnet kept as it is, on a slender body bent into a
# gentle, relaxed arch, highest under the dorsal; the head tips down toward
# the sand in front of it and the tail sinks lazily behind.
RISE = curve([(-4.42, -0.40), (-3.0, -0.22), (-2.2, -0.08), (-0.8, 0.10), (0.6, 0.06), (2.0, -0.06),
              (3.2, -0.10)])
STATIONS = bend(sculpt(_slim(_REAL, -2.0, 0.80),
                       [("bottom", -3.10, 0.34, 0.07),  # thicker where the lids wait, under the tipped bonnet
                        ("top", -0.7, 1.8, -0.09), ("bottom", -0.7, 1.8, -0.12),  # slender
                        ("top", 1.6, 1.4, -0.04), ("bottom", 1.6, 1.4, -0.05)]), RISE)
# The mouth sits underneath, behind the bonnet, as on a real hammerhead.
MOUTH = lift([(-2.84, -0.16), (-2.62, -0.21), (-2.40, -0.22), (-2.20, -0.15), (-2.05, -0.11)], RISE)
# The eyes face out from the bonnet's tips, turned well forward so both show
# from the front, and level, so their lids park straight in; the brows lie on
# top of the bonnet, inside the eyes.
# Eyes (v7): the beachcomber's mellow, contented look. Soft, round eyes with
# medium-large pupils and two glints, half-lidded at ease: a relaxed upper lid
# drooping a little at the back and a lower lid raised a touch, as if after a
# good meal; a warm tangerine iris with a light peach ring; soft, thin brows,
# their inner ends raised a little.
# The brows stay straight bars: a shaped (arched) brow lays its joints on the
# head sideways at their height, and on the flat bonnet's rounded tip that
# bent its front end into a hook. They sit a little lower than v6's, on the
# bonnet's rim just over the eyes.
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "Currently a lot of them look like they just have flaps
# especially for the lower jaw on big bites"): the beachcomber is mellow, so
# its mouth is clean, with no gum ridge and no spare rows ("doesnt need to
# have gums or thick gums for all sharks"), but it gets the same trough of a
# lower jaw, fleshy corners and ridged throat as the hunters, painted from red
# at the lips into a black gullet (DEEP_PARTS ramps), as the blue shark's is.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and dropped
# they left holes beside the jaw at rest: side_walls paints each wall's
# inner half, which shows only inside the open mouth, as the throat, and
# its outer half, the skin closing the jaw's seam at rest, stays skin.
DEEP = dict(gums="none", side_walls="gullet",
            parts=dict(tongue="mouth", lining="gullet", arch="bag", throat="gullet", gullet="gullet"))
SHARK = Shark(STATIONS, MOUTH, corner=-2.20, eye=(-3.48, 0.0 + RISE(-3.48), 0.18),
              joints=[-1.90, -0.60, 0.30, 1.10, 1.80, 2.40], tail_end=2.95, eye_turn=(-0.45, 0.0),
              brow_half=(0.17, 0.03, 0.045), brow_lift=0.02, brow_sink=0.06, lid_park=0.70, scale=SCALE, tile=TILE,
              arch=0.45, pupil=0.46, gaze=(0.3, 0.05), lid_rest=(0.26, 0.08), lid_tilt=(-4.0, 0.0), brow_tilt=8.0,
              gape=55, snout_lift=0,  # the bonnet, not a nose, is the front: it stays flat
              eye_round=0.55, eye_slant=-3.0, sparkle=2, iris_ring=0.88, deep_mouth=DEEP,
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HEAD_END = -2.00  # body faces in front of this are "head": fewer stamps
END = 3.20  # where the body ends, between the tail lobes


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


def _top(y, inset=0.06):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


def _mid(y, dz=0.0):
    """On the centreline at y, dz above the body's middle."""
    p = BODY.params_at(y)
    return (0, y, p["zc"] + dz)


# One fin pushed, the rest toned down (style.md, "Silhouettes"): a tall
# hammerhead dorsal with a soft, rounded tip, leaning back at ease; small
# pectorals, pelvics, anal fin and second dorsal; and a long, lazy upper tail
# lobe, low and drooping at its tip.
DORSAL = curved_fin(_top(-1.08), _top(-0.14), (0, 0.16, BODY.top_z(-0.50) + 1.92), n=6, bow=0.15, hollow=0.17,
                    tip_chord=0.13, thick=(0.19, 0.05))  # v13: a third taller
DORSAL2 = curved_fin(_top(1.56, 0.04), _top(1.96, 0.04), (0, 1.98, BODY.top_z(1.76) + 0.30), n=3, bow=0.06,
                     hollow=0.10, tip_chord=0.07, thick=(0.11, 0.04))  # small
PECTORAL = curved_fin(_low(-1.70), _low(-1.16), (0.98, -0.98, BODY.bottom_z(-1.4) - 0.36), n=4, bow=0.08,
                      hollow=0.12, tip_chord=0.10, thick=(0.15, 0.05), arc=(0.0, 0.0, -0.04))  # left: small
PELVIC = curved_fin(_low(0.60, 0.08), _low(1.00, 0.08), (0.50, 1.10, BODY.bottom_z(0.80) - 0.24), n=3, bow=0.05,
                    hollow=0.08, tip_chord=0.06, thick=(0.09, 0.04))  # left fin (+X): small
ANAL = curved_fin(_under(1.58, 0.03), _under(1.94, 0.03), (0, 1.96, BODY.bottom_z(1.76) - 0.24), n=3, bow=0.04,
                  hollow=0.08, tip_chord=0.05, thick=(0.08, 0.04))  # small
CAUDAL_UPPER = curved_fin(_top(2.42, 0.02), _mid(END - 0.08, 0.04), (0, END + 1.02, RISE(END) + 0.92), bow=0.07,
                          hollow=0.12, tip_chord=0.11, thick=(0.14, 0.05), arc=(0.0, 0.0, 0.07))  # long and lazy
CAUDAL_LOWER = curved_fin(_under(2.72, 0.02), _mid(END - 0.06, -0.02), (0, END + 0.16, RISE(END) - 0.50), n=4,
                          bow=0.06, hollow=0.10, tip_chord=0.08, thick=(0.12, 0.05))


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
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.50, root_cap=True, name="caudal",
            tile=t, cut_edges=True)


def build(mb):
    # v13: the small mouth stays small. Its pointed teeth are solid (blades, thick at the root) and a little
    # bigger; the lower row's crushers behind them are squared, so they stay flat plates.
    T = dict(form="blade", thick=0.5)
    SHARK.build_head(mb, part, upper=(0.10, 0.13), lower=(0.10, 0.12), bite="overbite", shrink=0.25,
                     upper_style=dict(T), lower_style=dict(T, tip=0.6, tip_front=0.0))
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five slits, the last over the pectoral fin, built as thin dark
    # plates on the skin so the plates under them can share the stud tiles.
    # The back slits drop only a little (0.04 in v7): lower, the last one's
    # middle fell on the colour line's chamfer and the built slit lay along it.
    SHARK.gills(mb, (-1.86, -1.76, -1.66, -1.56, -1.47), z=0.0 + RISE(-1.66), length=0.30,
                sizes=(0.85, 0.9, 0.95, 0.9, 0.8), lean=8, flap=0.018, drop=0.01, stamp=False, slit="gill_slit")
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

swing, cam = SHARK.swing, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)


def at(x, y, z):
    """A focus point drawn on the old, straight body, moved with the bend."""
    return SHARK.at(x, y, z + RISE(y))


CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.15), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=14.0 * SCALE, height=0.8 * SCALE, target=at(0, 0, 0.15))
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
            focus=at(0, -1.0, 0.2), camera=cam(11.0, 2.0), phone_px=(96, 48))
# The gameplay camera follows behind the player's own shark: the bonnet sticks
# out past the body, so it reads from here.
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, -0.6, 0.3), camera=cam(10.0, 3.2))
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.4, 0.0), camera=cam(5.6, 0.8), base_pose={"Root": (-6, 0, 30)})
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 6), "Jaw": (8, 0, 0)}, focus=at(0, -3.3, -0.2), camera=cam(6.4, 0.15)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -3.2, 0.0),
         camera=cam(6.8, 1.0)),
    dict(label="BONNET FROM ABOVE", pose={"Root": (0, 0, 180)}, focus=at(0, -3.2, 0.2), camera=cam(5.0, 6.0)),
    dict(label="UNDER THE BONNET", pose={"Root": (-10, 0, 30), "Jaw": (30, 0, 0)}, focus=at(0, -3.0, -0.3),
         camera=cam(6.0, -1.6)),
    # The deep mouth, wide open (studkit.shark, deep_mouth). These focus points are on the bent body as built
    # (SHARK.at), since the mouth line already bends with it; the cameras stand back far enough for the bonnet,
    # which the upper jaw lifts over the open mouth.
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY),
         focus=SHARK.at(0, -2.55, -0.08), camera=cam(8.4, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY),
         focus=SHARK.at(0, -2.70, -0.08), camera=cam(8.4, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY),
         focus=SHARK.at(0, -2.60, -0.10), camera=cam(7.4, 0.15)),
    dict(label="FLANK", pose={"Root": (0, 0, 90)}, focus=at(0, -0.6, 0.7), camera=cam(7.4, 0.6)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 2.6, 0.3), camera=cam(7.0, 0.9)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.0, 0.2), camera=cam(13.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark', 'skull_scale': 0.6}
