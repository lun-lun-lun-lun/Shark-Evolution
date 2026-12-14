"""Sawshark: a Small (S) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own, drawn at the template's size and built at
2.12 times it, on shared stud tiles.

Sawsharks (Pristiophorus) carry a long, flat, blade-like snout edged with
teeth, which they swipe through the sand and through schools of fish, and a
pair of long barbels hangs halfway along it. Behind the saw they're slim,
small sharks with two dorsal fins and no anal fin. The design pushes those,
following reports/Shark character design appeal.md (the juvenile band):
- Signature: the saw. A long, pale blade sticks out past the snout, edged
  with teeth on both sides, alternating big and small, with two barbels
  hanging from its middle.
- Outline (v5, pushed past the real shark): a slender, straight arrow
  behind a longer saw, thick enough to read side-on. Only the head tilts,
  raised a touch along the saw as if sighting down it. Two slim, raked
  dorsals of one size like a pair of blades (the leopard's are round), and
  a long tail ending in a long, low streamer of an upper lobe. Toned down:
  small pelvics, a nub of a lower lobe, and no anal fin, as on the real
  shark.
- Plain tan, darker on the back, with a pale saw and amber eyes.
- Eyes and brows (v6): big, round, open eyes sighting along the saw, the
  tier's biggest pupils with two bright glints in a warm amber iris, and
  arched brows raised on top of the head, the right one cocked: curious.
- Pattern: a marked saw, dark bands across the pale blade like a ruler's, for
  the tinkerer that sights along it.
- Mouth (v8): a clean deep mouth, as befits a curious shark: no gum ridge and
  no spare rows, but a trough of a lower jaw, fleshy corners and a ridged
  throat into black, with its small, neat teeth.
- v13 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): the saw nearly half again as
  long and a third broader at its root, on a snout that widens into it; 13
  solid teeth a side where it had 10 flat ones, the big ones twice the length
  and longest toward the middle, small ones between; the barbels twice as
  long, streaming out and back like whiskers; the body a fifth slimmer behind
  the head and the tail's streamer two fifths longer. The mouth stays small
  under the saw's base (that is the sawshark's look), with 31 solid blades
  where it had 41 flat teeth.

Size (proposed): 2.12 times the lemon shark's drawing, plus the saw. Axes:
the shark faces -Y, +Z is up, and its left side is +X.
"""
from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, solid_tooth, station

NAME = "sawshark"
OBJECT_NAME = "Sawshark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Tinkerer (explorer): big round curious eyes sighting along its saw, raised arched brows with one "
               "cocked, a pleased little smile")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 191
SCALE = 2.122002  # S, its biggest size: two steps of 1.2 x 3.2^(1/6) above the lemon shark's (user, 2026-10-31)
TILE = 1.2  # shared stud tile size in built studs

PALETTE = {
    "body": (206, 180, 122),     # tan
    "back": (182, 156, 102),
    "head": (206, 180, 122),
    "ledge": (178, 152, 102),
    "belly": (248, 240, 222),
    "jaw": (244, 234, 214),
    "gills": (206, 180, 122),
    "fin": (194, 168, 112),
    "fin_tip": (194, 168, 112),
    "saw": (236, 222, 180),      # the signature: a pale blade
    "saw_mark": (150, 120, 76),  # dark bands across it, like a ruler's marks
    "barbel": (220, 196, 140),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (230, 128, 26),  # warm amber, oranger than the leopard's gold
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),
    "brow": (98, 76, 46),        # darker than v5, so brows on the head top still read
    "lid": (206, 180, 122),
    "lash": (100, 80, 50),
    "gum": (92, 26, 40),         # a clean mouth: dark, colouring the resting slot
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_pupil", "eye_hi", "brow", "lid", "lash",
                 "mouth", "tongue", "saw", "saw_mark", "barbel", "gum", "gullet"]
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

# (y, half width, top, bottom), at the drawing's scale: a flattened head
# behind the saw, its snout a broad wedge that runs into the blade (v13: it
# pinched in to a point narrower than the saw, which then read as stuck on),
# and a slim body.
_REAL = [
    station(-3.75, 0.21, 0.06, -0.05),  # the saw's root at the snout tip, as wide as the blade
    station(-3.58, 0.30, 0.13, -0.10),
    station(-3.36, 0.39, 0.21, -0.17),
    station(-3.08, 0.46, 0.30, -0.23),  # front of the mouth, under the head
    station(-2.80, 0.52, 0.36, -0.27),
    station(-2.52, 0.55, 0.41, -0.30),  # mouth corner
    station(-2.10, 0.56, 0.46, -0.33),
    station(-1.50, 0.55, 0.49, -0.34),
    station(-0.85, 0.51, 0.49, -0.33),
    station(-0.20, 0.45, 0.46, -0.30),
    station(0.45, 0.38, 0.41, -0.26),
    station(1.10, 0.30, 0.35, -0.21),
    station(1.70, 0.23, 0.29, -0.16),
    station(2.25, 0.17, 0.24, -0.11),
    station(2.70, 0.12, 0.21, -0.06),
    station(3.05, 0.08, 0.19, -0.02),
    station(3.25, 0.04, 0.18, 0.00),
]
# The Tinkerer, pushed past the real shark (style.md, "Silhouettes"): a
# slender, straight arrow behind a long saw. Behind the head it's about a
# fifth slimmer (v13; it was a sixth), the tail a sixth longer, and only the
# head tilts, raised a touch along the saw as if sighting down it. The leopard
# shark swims in a wave; this one holds still and looks.
SLIM = curve([(-2.40, 1.0), (-1.00, 0.82), (2.00, 0.76)])
LONG = (1.10, 1.16)  # behind y=1.10, every length times 1.16


def longer(y):
    return y if y <= LONG[0] else LONG[0] + (y - LONG[0]) * LONG[1]


RISE = curve([(-3.75, 0.13), (-2.50, 0.06), (-1.20, 0.0), (3.80, 0.0)])
STATIONS = bend(sculpt([dict(st, y=longer(st["y"]), w=st["w"] * SLIM(st["y"]), h=st["h"] * SLIM(st["y"]))
                        for st in _REAL], [("top", 2.40, 1.00, -0.03), ("bottom", 2.40, 1.00, -0.02)]), RISE)
MOUTH = lift([(-3.08, -0.11), (-2.80, -0.15), (-2.52, -0.11), (-2.38, -0.08)], RISE)
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "Currently a lot of them look like they just have flaps
# especially for the lower jaw on big bites"): the tinkerer is curious, not a
# menace, so its mouth is clean, with no gum ridge and no spare rows ("doesnt
# need to have gums or thick gums for all sharks"), but it gets the same trough
# of a lower jaw, fleshy corners and ridged throat as the hunters. Its throat
# runs into black (DEEP_PARTS), and its tongue is the mouth's red.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and dropped
# they left holes beside the jaw at rest: side_walls paints each wall's
# inner half, which shows only inside the open mouth, as the throat, and
# its outer half, the skin closing the jaw's seam at rest, stays skin.
DEEP = dict(gums="none", side_walls="gullet",
            parts=dict(tongue="mouth", lining="gullet", arch="bag", throat="gullet", gullet="gullet"))
# The blink lids wait hidden in the head behind the eyes (lid_park). The big
# eyes on a narrow head left them sticking out under the snout, even at rest,
# and hanging in the open mouth like a tan V, so they wait higher and further
# back (lid_shift, drawn studs: inward, back, up) and close as before.
LIDS = (0.0, 0.3, 0.18)
# Eyes (style.md, "Personality"): the Tinkerer's, curious. Big, round, open
# eyes sighting along the saw, big pupils with two bright glints in a warm
# amber iris, and raised, arched brows, the right one (the one the hero and
# face close-ups show) cocked higher: "hm, what's this?" The eyes sit a little
# lower than v5's and the brows lie on top of the narrow head: v5's floated
# above it, since the eyes reach nearly to the top.
SHARK = Shark(STATIONS, MOUTH, corner=-2.52, eye=(-3.08, 0.12 + RISE(-3.08), 0.225),
              joints=[longer(y) for y in (-2.30, -0.80, 0.30, 1.20, 2.00, 2.75)], tail_end=longer(3.10),
              eye_turn=(-0.10, 0.16), brow_half=(0.21, 0.046, 0.06), brow_lift=-0.085, brow_tilt=12.0,
              brow_cock=(40.0, 0.015), brow_cock_side="R", scale=SCALE, tile=TILE, chin=0.65, iris=0.66,
              pupil=0.50, gaze=(0.6, 0.2), gape=60, eye_round=0.55, sparkle=2, brow_curve=0.18, brow_taper=0.85,
              brow_turn=13.0, deep_mouth=DEEP, lid_shift=LIDS,
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
TAIL_END = STATIONS[-1]["y"]


def _on_head(p, *_):
    """A head part's weights: it rides whichever jaw carries the skin under it (studkit.shark.Shark.jaw_mix)."""
    return SHARK.jaw_mix({"Head": 1.0}, p)
HEAD_END = -2.30
GILL_YS = (-2.26, -2.17, -2.08, -1.99, -1.90)
GILL_PLATES = SHARK.plates_under(GILL_YS)

# The saw: (y, half width) along the blade from its root inside the snout
# to its tip, SAW_T thick either side of its centre line, which runs from
# the snout tip and tilts up SAW_TILT per stud (the curious look along it).
# v13: nearly half again as long (2.14 to 3.10 drawn studs, two fifths of the
# body behind it) and a third broader at the root, a tapering blade.
SAW = [(-3.66, 0.23), (-4.40, 0.20), (-5.20, 0.16), (-6.00, 0.12), (-6.52, 0.09), (-6.76, 0.04)]
SAW_Z, SAW_T, SAW_TILT = 0.002 + RISE(-3.66), 0.06, 0.08
SAW_TEETH = 13  # per side, alternating big and small
SAW_BANDS = 13  # lengths along the blade, every other one a dark band


def saw_z(y):
    """The saw's centre height at y: it carries on the head's tilt, a little steeper."""
    return SAW_Z + (SAW[0][0] - y) * SAW_TILT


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


def _saw_half(y):
    for (y1, w1), (y2, w2) in zip(SAW, SAW[1:]):
        if y2 <= y <= y1:
            return w1 + (w2 - w1) * (y - y1) / (y2 - y1)
    return SAW[-1][1]


def _saw(mb):
    """The signature: a flat blade edged with teeth, big and small in turn,
    and two barbels hanging from its middle. All on Head."""
    # Marked like a ruler (user, 2026-10-31: "give some sharks patterned bodies/fins, depends on the shark,
    # pattern shouldnt be the same"): the blade in lengths, every other one a dark band, the root's pale.
    ys = [SAW[0][0] + (SAW[-1][0] - SAW[0][0]) * k / SAW_BANDS for k in range(SAW_BANDS + 1)]
    rings = [[(w, y, saw_z(y) + SAW_T), (w, y, saw_z(y) - SAW_T), (-w, y, saw_z(y) - SAW_T), (-w, y, saw_z(y) + SAW_T)]
             for y, w in ((y, _saw_half(y)) for y in ys)]
    geo.loft(mb, rings, _on_head, lambda i, j, pts: "saw_mark" if i % 2 and j != -1 else "saw", name="saw")
    # v13: the teeth are solid (a pyramid on a diamond base as thick as the blade, where they were flat plates
    # that vanished edge-on), bigger, raked back a little, and the big ones grow toward the middle of the blade.
    y0, y1 = SAW[0][0] - 0.34, SAW[-1][0] + 0.22
    for s in (1, -1):
        for k in range(SAW_TEETH):
            u = k / (SAW_TEETH - 1)
            y = y0 + (y1 - y0) * u
            big = k % 2 == 0
            swell = 1.0 - 0.45 * abs(u - 0.45) / 0.55  # the longest stand just short of the middle
            length = (0.58 if big else 0.26) * swell
            width = 0.17 if big else 0.11
            solid_tooth(mb, (s * (_saw_half(y) - 0.02), y, saw_z(y)), (0, 1, 0), geo.norm((s, 0.32, 0)), (0, 0, 1),
                        width, length, (SAW_T * 0.9, SAW_T * 0.9), _on_head, form="blade")
        # The barbels: a pair of long whiskers from the middle of the blade, twice as long as they were, streaming
        # out and back in the water like a catfish's: hanging straight down they read as a pair of legs.
        yb = -5.05
        geo.limb(mb, [(s * 0.07, yb, saw_z(yb) - 0.03), (s * 0.26, yb + 0.22, saw_z(yb) - 0.22),
                      (s * 0.40, yb + 0.58, saw_z(yb) - 0.36), (s * 0.46, yb + 0.98, saw_z(yb) - 0.42)],
                 (0.036, 0.028, 0.020, 0.012), _on_head, "barbel", overlap=0.01, name="barbel")


def _flank(y, f, inset=0.04):
    """A point on the left flank (+X) at y, f of the way from the body's centre
    line to its top (f > 0) or bottom (f < 0), set into the skin."""
    p = BODY.params_at(y)
    z = p["zc"] + f * p["h"]
    return (BODY.surface_x(y, z) - inset, y, z)


def _top(y, inset=0.05):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


def _zc(y):
    return BODY.params_at(y)["zc"]


# The fins of a slender explorer: two slim dorsals of one size, raked back
# like a pair of blades (the leopard's are round), broad pectorals with round
# tips, small pelvics, no anal fin (true of the real shark), and a long, low
# streamer of an upper tail lobe with only a nub below.
PECTORAL = curved_fin(_flank(-2.18, -0.50), _flank(-1.50, -0.58), (1.44, -1.24, _zc(-1.9) - 0.62), bow=0.10,
                      hollow=-0.05, tip_chord=0.18, thick=(0.15, 0.05))  # left (+X): broad, its tip round
DORSAL = curved_fin(_top(-0.70), _top(-0.20), (0, 0.10, BODY.top_z(-0.45) + 0.62), n=4, bow=0.08, hollow=0.20,
                    tip_chord=0.05, thick=(0.15, 0.05))  # slim and raked
DORSAL2 = curved_fin(_top(longer(1.40)), _top(longer(1.40) + 0.50),
                     (0, longer(1.40) + 0.80, BODY.top_z(longer(1.40) + 0.25) + 0.62), n=4, bow=0.08, hollow=0.20,
                     tip_chord=0.05, thick=(0.15, 0.05))  # its twin
PELVIC = curved_fin(_flank(longer(0.42), -0.62), _flank(longer(0.88), -0.62),
                    (0.52, longer(0.92), BODY.bottom_z(longer(0.80)) - 0.22), n=3, bow=0.06, hollow=0.10,
                    tip_chord=0.05, thick=(0.10, 0.04))  # left fin (+X), small
CAUDAL_UPPER = curved_fin(_top(longer(2.66), 0.02), (0, TAIL_END - 0.02, _zc(TAIL_END) + 0.03),
                          (0, TAIL_END + 1.25, _zc(TAIL_END) + 0.50), n=5, bow=0.06, hollow=0.12, tip_chord=0.12,
                          thick=(0.13, 0.04))  # a long, low streamer
CAUDAL_LOWER = curved_fin(_under(longer(2.84), 0.02), (0, TAIL_END - 0.02, _zc(TAIL_END) - 0.01),
                          (0, TAIL_END + 0.08, _zc(TAIL_END) - 0.24), n=3, bow=0.05, hollow=0.08, tip_chord=0.05,
                          thick=(0.11, 0.04))  # a nub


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
    # The last upper teeth at each corner are left out (end, 2026-11-01): in BIG BITE 3/4 the far corner's stood
    # out past the stretched cheek.
    # v13: small still (a small mouth under the saw is the sawshark's look), but solid: blades, thick at the root,
    # a quarter wider, so fewer of them.
    T = dict(form="blade", thick=0.5, profile=[(0.0, 0.9), (0.25, 1.0), (1.0, 0.6)])
    SHARK.build_head(mb, part, upper=(0.10, 0.12), lower=(0.10, 0.12), bite='overbite', shrink=0.2,
                     upper_style=dict(T, end=0.12), lower_style=dict(T, square=True, stand=0.5))
    _saw(mb)
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five slits.
    SHARK.gills(mb, GILL_YS, z=0.02 + RISE(GILL_YS[2]), length=0.24, sizes=(0.85, 0.9, 0.9, 0.85, 0.8), lean=6,
                flap=0.016)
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
SWIPE = {"Head": (0, 0, 22), "Chest": (0, 0, 8)}  # a sideways swipe of the saw

CAMERA = dict(distance=26.5 * SCALE, height=1.0 * SCALE, target=at(0, -1.0, 0.1), lens=50, size=(800, 560),
              sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=22.0 * SCALE, height=0.8 * SCALE, target=at(0, -1.2, 0.1))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 90)}),
    ("TAIL LEFT", pose({"Root": (90, 0, 0)}, swing(60, True))),
    ("TAIL RIGHT", pose({"Root": (90, 0, 0)}, swing(60, False))),
    ("SAW SWIPE", pose({"Root": (90, 0, 0)}, SWIPE, swing(30, True))),
    ("PITCH", pose({"Root": (0, 0, 90), "Head": (-10, 0, 0)}, SHARK.pitch(40))),
    ("FRIENDLY", pose({"Root": (-6, 0, 28), "Jaw": (10, 0, 0)}, HAPPY)),
    ("ANGRY BITE", pose({"Root": (-10, 0, 28), "Jaw": (GAPE, 0, 0)}, ANGRY)),
    ("BIG BITE", pose({"Root": (-10, 0, 28)}, SHARK.chomp(), ANGRY)),  # both jaws: the upper swings up too
    ("FINS UP", pose({"Root": (-8, 0, 0)}, SHARK.fins_down(-28),
                     {"PectoralL2": (0, -18, 0), "PectoralR2": (0, 18, 0)})),
]
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (0, 0, -6), "Jaw": (10, 0, 0)}, swing(18, False)),
            focus=at(0, -1.5, 0.15), camera=cam(14.2, 1.5), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, -1.0, 0.2), camera=cam(12.4, 3.6))
EXPRESSIONS = SHARK.expressions(focus=at(*lift((0, -3.0, 0.05), RISE)), camera=cam(4.2, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(*lift((0, -3.6, 0.0), RISE)),
         camera=cam(6.8, 0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(*lift((0, -4.0, 0.05), RISE)),
         camera=cam(8.2, 0.8)),
    dict(label="THE SAW", pose={"Root": (0, 0, 180)}, focus=at(0, -5.0, saw_z(-5.0)), camera=cam(4.4, 5.6)),
    # From under the saw, which hides the mouth from straight ahead.
    dict(label="BITE", pose={"Root": (0, 0, 24), "Jaw": (GAPE, 0, 0)}, focus=at(*lift((0, -3.0, -0.35), RISE)),
         camera=cam(6.4, -1.6)),
    # The deep mouth, wide open (studkit.shark, deep_mouth).
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -2.77, 0.02),
         camera=cam(5.0, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -2.77, 0.02),
         camera=cam(5.2, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -2.60, 0.00),
         camera=cam(5.0, 0.15)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 3.4, 0.4), camera=cam(7.2, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, -1.1, 0.1), camera=cam(17.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark'}
