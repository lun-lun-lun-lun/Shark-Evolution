"""Dwarf lanternshark: a Small (S) player shark, at the smallest of S's sizes, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark: the same bones, face rig and mouth
machinery, so one set of animations drives both, but a body of its own. v1
copied the lemon shark's head and body, and the user found the sharks too
alike (2026-10-31: "very similar shapes, I want them to be more different").

The real dwarf lanternshark (Etmopterus perryi) is one of the smallest
sharks: a slim, dark deep-sea shark with a long, flattened snout, huge eyes, a
spine in front of each dorsal fin, no anal fin, a long, low tail, and light
organs that make its belly glow. The design pushes those, following
reports/Shark character design appeal.md like the lemon shark:
- Outline (v7), an exaggerated, shy lanternshark: it curls in a gentle
  banana, its head tucked down and its tail tipped down. Pushed: the biggest
  head for its size, a domed cranium round the huge eyes over the long, flat
  spoon of a snout, on a body slimmed behind it to a long, thin tail stock and
  a long, low paddle of a tail. Toned down: tiny, rounded fins held close,
  and two tiny dorsals moved far back. From the side it's a curled dart with
  a big head; from above a spoon on a stick.
- Signature: the glowing belly (GLOW_PARTS). The follow camera can't see a
  belly, so the glow also rises up the flank in a narrow band and wraps right
  round the tail's base, like a tail light. Three glowing studs on the head are
  a close-up mark.
- Huge eyes with whites and a bright green iris (real lanternsharks' eyes
  shine green), on a midnight-blue body, with brows in a lighter blue.
- Eyes and brows (v8), the Night-Light's: the roster's biggest, roundest
  eyes (corner cut 0.56), wide open with no resting lids and drooping a touch
  at the outer corners, huge soft pupils (0.50 of the eye) and three
  catchlights. The iris glows green round a bright mint ring, and a thin cyan
  glow rims the white: its light organs, in GLOW_PARTS. Thin, worried brows,
  inner ends raised and the backs drooping, with the gaze down and away.
- Two tiny dorsal fins far back, the second a little bigger, each with a pale
  spine along its front edge, and no anal fin.
- Mouth (v9): a clean deep mouth: no gum ridge and no spare rows, as befits
  the shy Night-Light, but a trough of a lower jaw, fleshy corners and a
  ridged throat running from red at the lips into a black gullet, like every
  shark's. Its tiny needles stay as they were.
- v13 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks"): a big-headed pup. The cranium
  domes 0.2 studs higher and bulges 0.16 wider each side round bigger eyes
  (0.42 from 0.362), the spoon is broader at its tip, and the body behind
  slims harder to a thinner tail stock, so the head is about twice as deep as
  the body. Its mouth stays small, with the real shark's two kinds of teeth,
  solid: needles (daggers) hanging from the upper lip, and along the lower
  jaw a neat saw of broad blades side by side, leaning toward the corners,
  on a chin 0.1 deeper. Its own feature: a pale thorn of a spine standing
  clear in front of each low dorsal, taller than the fin and raked back over
  it, the second the longer (they were slivers on the fins' front edges).
- The same length as the lemon shark (7.9 studs), so the tier shares one size
  (proposed).

Axes: the shark faces -Y, +Z is up, and its left side is +X. 1 unit = 1 stud.
"""
from studkit import body, geo
from studkit import weights as W
import math

from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, solid_tooth, station

NAME = "dwarf-lanternshark"
OBJECT_NAME = "DwarfLanternshark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Night-Light (gentle): shy and wide-eyed, the roster's biggest eyes glancing down and away, "
               "worried brows, a small smile of tiny needles")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 61

PALETTE = {
    "body": (58, 66, 104),       # midnight blue: a deep-sea shark, light enough for its stamps to show
    "back": (58, 66, 104),
    "head": (58, 66, 104),
    "head_top": (58, 66, 104),
    "ledge": (40, 44, 74),
    "belly": (34, 38, 62),       # the dark underside around the light organs
    "glow": (110, 236, 255),     # the light organs: the one accent hue
    "lamp": (150, 244, 255),     # three glowing studs on the head
    "jaw": (44, 50, 82),
    "fin": (52, 60, 96),
    "fin_tip": (52, 60, 96),     # plain tips: the segment stays for skins to use
    "spine": (214, 220, 236),    # pale dorsal spines
    "mouth": (128, 36, 52),      # coral-pink inside, as on the lemon shark
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (46, 204, 116),  # glowing green: lanternsharks' eyes shine green
    "eye_ring": (172, 255, 210), # a bright mint ring round the pupil
    "eye_rim": (64, 192, 230),   # a soft cyan glow round the white: its light organs
    "eye_pupil": (14, 16, 24),
    "eye_hi": (246, 244, 236),   # three catchlights: innocent and wide-eyed
    "brow": (128, 142, 194),     # lighter than the head, so the brows read on a dark shark
    "lid": (58, 66, 104),        # eyelids are head-coloured skin
    "lash": (24, 26, 44),
    "gum": (150, 56, 76),
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
# Smooth, flat-colour parts: no stamps, no bevel (style.md, "Smooth parts").
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_rim", "eye_pupil", "eye_hi",
                 "brow", "lid", "lash", "spine", "lamp", "gum", "mouth", "tongue", "gullet"]

# The light organs glow in their own colour (toolkit.md, GLOW_PARTS), and so do
# its eyes: the iris, its ring and the rim round the white. The jellyfish found
# 0.45 keeps a glowing colour from blowing out to white.
GLOW_PARTS = ["glow", "lamp", "eye_iris", "eye_ring", "eye_rim"]
GLOW_STRENGTH = 0.5

_QUIET = {"x": {"depth": 0.30}, "slash": {"depth": 0.28}, "zigzag": {"depth": 0.28},
          "studs": {"lift": 0.28}, "inlet": {"lift": 0.24}}
# The lemon shark's stamps, a little stronger: studs show less on a dark body.
_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))  # small patches where studs must stay quiet
_SOLID = (0.65, 0.95)  # stud strength on the back, head top, flanks and fins
_FAINT = (0.35, 0.60)  # on the face, belly, glow and jaw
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
                  kinds={"studs": 2, "x": 1, "inlet": 1}, params=_QUIET, seams=(0.30, 1, 0.16)),
    "glow": dict(field=dict(_SMALL, chance=0.6), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=0.25), alpha=_FAINT, chance=0.10, max=1, kinds={"x": 2, "inlet": 1},
                params=_QUIET),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID, chance=0.30, max=1,
                kinds={"studs": 2, "x": 2, "slash": 1}, params=_QUIET),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=0.75), alpha=_SOLID, chance=0.15, max=1,
                    kinds={"x": 1}, params=_QUIET),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom): a long, flat, spoon-shaped snout, a head wider
# than the slim body behind it, and a long tail. These are v6's stations;
# STATIONS (below) bends and sculpts them.
_REAL = [
    station(-4.00, 0.20, 0.02, -0.08),  # the tip of the spoon
    station(-3.80, 0.40, 0.08, -0.14),
    station(-3.55, 0.56, 0.16, -0.22),
    station(-3.25, 0.68, 0.26, -0.32),  # front of the mouth
    station(-2.95, 0.78, 0.38, -0.42),
    station(-2.62, 0.84, 0.50, -0.52),
    station(-2.30, 0.86, 0.58, -0.58),  # mouth corner
    station(-2.00, 0.84, 0.62, -0.60),
    station(-1.40, 0.76, 0.62, -0.58),
    station(-0.70, 0.68, 0.60, -0.54),
    station(0.00, 0.60, 0.56, -0.48),
    station(0.70, 0.51, 0.51, -0.41),
    station(1.30, 0.42, 0.46, -0.34),
    station(1.90, 0.33, 0.41, -0.27),
    station(2.40, 0.25, 0.36, -0.20),
    station(2.80, 0.18, 0.32, -0.13),
    station(3.10, 0.12, 0.29, -0.07),
    # The tail runs on into the tail fin and tapers out inside it.
    station(3.30, 0.07, 0.27, -0.02),
    station(3.42, 0.03, 0.26, 0.01),
]
# The Night-Light's build, pushed past the real shark (user, 2026-10-31: "Try to
# have every sharks' shape be an exaggerated stylized version of the real shark
# and their personality"): shy, so it curls in a gentle banana, its head tucked
# down and its tail tipped down, the back rounded over it. The head is the
# biggest part, a domed cranium round the roster's biggest eyes, on a body
# slimmed behind it to a long, thin tail stock.
RISE = curve([(-4.00, -0.32), (-2.30, -0.10), (-0.60, 0.08), (1.10, 0.05), (2.60, -0.12), (3.42, -0.30)])
# v13 (user, 2026-11-24: "I want each one to feel more unique from each-other while
# still best representing the shark"): a big-headed pup. The cranium domes higher
# and bulges wider round bigger eyes, the spoon of the snout is broader at its
# tip, the chin a little deeper for the lower jaw's saw, and the body behind
# slims harder to a thinner tail stock, so the head is twice as deep as the
# body where it was half again.
SLIM = curve([(-2.00, 1.0), (-1.20, 0.84), (0.00, 0.70), (1.30, 0.64), (2.40, 0.60), (3.10, 0.75)])
STATIONS = bend(sculpt([dict(st, w=st["w"] * SLIM(st["y"])) for st in _REAL],
                       [("top", -2.40, 1.00, 0.36), ("bottom", -2.60, 0.80, 0.10), ("width", -2.45, 1.10, 0.16),
                        ("width", -3.72, 0.45, 0.08),
                        ("top", 0.5, 2.0, -0.22), ("bottom", 0.5, 2.0, -0.12),
                        ("top", 2.6, 0.9, -0.07), ("bottom", 2.6, 0.9, -0.05)]), RISE)
# The mouth sits well back under the snout and smiles up at the corner.
_MOUTH = [(-3.25, -0.16), (-2.95, -0.26), (-2.62, -0.29), (-2.30, -0.23), (-2.10, -0.19)]
MOUTH = lift(_MOUTH, RISE)
JOINTS = [-2.00, -0.60, 0.20, 0.90, 1.60, 2.30]
# The colour line keeps v6's wave: studkit.shark.belly_line seeds it from the
# stations, and new ones would reshuffle it.
_WAVE = [(st["y"], st["line"]) for st in Shark(_REAL, _MOUTH, corner=-2.30, eye=(-2.58, 0.06, 0.362), joints=JOINTS,
                                                tail_end=2.95).stations]
# Eyes (user, 2026-10-31: "I wanna see the eyes changed per shark the same way
# the bodies were just now"): the Night-Light's, the biggest and roundest in the
# roster and wide open (no resting lids), drooping a little at the outer
# corners, with huge soft pupils and three catchlights. A glowing green iris
# round a bright mint ring, and a soft cyan glow round the white: its light
# organs (GLOW_PARTS). Thin, worried brows, inner ends raised and drooping at
# the back, and the gaze down and away. The head slopes down to the snout under
# the brows, which flattens their tilt, so a turn on the skin (brow_turn) raises
# the inner ends about 17 degrees against the eye. They're short enough that the
# inner ends stay below the top of the head as it drops toward the snout.
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "Currently a lot of them look like they just have flaps
# especially for the lower jaw on big bites"): the Night-Light is shy and
# gentle, so its mouth is clean, with no gum ridge and no spare rows ("doesnt
# need to have gums or thick gums for all sharks"), but it gets the same trough
# of a lower jaw, fleshy corners and ridged throat as the hunters. The inside
# darkens from red at the lips to a black gullet (DEEP_PARTS ramps), and its
# tongue is the mouth's red, as on the blue shark.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and dropped
# they left holes beside the jaw at rest: side_walls paints each wall's
# inner half, which shows only inside the open mouth, as the throat, and
# its outer half, the skin closing the jaw's seam at rest, stays skin.
DEEP = dict(gums="none", side_walls="gullet",
            parts=dict(tongue="mouth", lining="gullet", arch="bag", throat="gullet", gullet="gullet"))
# The roster's biggest eyes nearly fill the head's height, so blink lids parked
# straight behind them poked through the roof of the open mouth: they wait
# further in and higher, where the domed cranium is tallest (lid_shift, drawn
# studs: inward, back, up). Any higher and they poke out of the top of the head.
LIDS = (0.25, 0.0, 0.175)
SHARK = Shark(STATIONS, MOUTH, corner=-2.30, eye=(-2.58, 0.12 + RISE(-2.58), 0.42), joints=JOINTS, belly=_WAVE,
              tail_end=2.95, brow_half=(0.20, 0.036, 0.06), brow_lift=0.06, iris=0.70, pupil=0.50,
              gaze=(-0.40, -0.40), brow_tilt=32.0, brow_turn=10.0, gape=55, eye_round=0.56, eye_slant=-6.0,
              sparkle=3, eye_rim=0.14, iris_ring=0.85, brow_curve=0.04, brow_end=-0.20, brow_taper=0.6,
              deep_mouth=DEEP, lid_shift=LIDS,
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body


def _on_head(p, *_):
    """A head part's weights: it rides whichever jaw carries the skin under it (studkit.shark.Shark.jaw_mix)."""
    return SHARK.jaw_mix({"Head": 1.0}, p)
HEAD_END = -2.05  # body faces in front of this are "head": fewer stamps
GLOW_BELLY = (-1.90, 3.20)  # y range of the glowing belly, from behind the gills to the tail
FLANK_MARK = (0.70, 1.30)  # where the glow rises up the flank in a narrow band
TAIL_RING = (1.90, 2.80)  # where it wraps right round the tail's base: the follow camera's view of it


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if GLOW_BELLY[0] < y < GLOW_BELLY[1] and (kind == "bottom" or (kind == "side" and k >= 6)):
        return "glow"  # the light organs along the belly
    if FLANK_MARK[0] < y < FLANK_MARK[1] and kind == "side" and k >= 1:
        return "glow"
    if TAIL_RING[0] < y < TAIL_RING[1]:
        return "glow"
    p = "belly" if kind == "bottom" else "body" if kind == "top" else body.ROUND_SEGMENT_PARTS[k]
    upper = kind == "top" or (kind == "side" and k <= 1)  # the back, seen from above and behind
    if p == "body" and y < HEAD_END:
        return "head_top" if upper else "head"
    if p == "body" and upper:
        return "back"
    return p


LAMPS = (-2.20, -1.98, -1.76)  # y of the three glowing studs along the top of the head


def _lamps(mb):
    for y in LAMPS:
        c = (0.0, y, BODY.top_z(y) - 0.02)
        base = geo.rounded_square(c, (1, 0, 0), (0, 1, 0), 0.085, 0.03)
        geo.prism(mb, base, (0, 0, 0.09), _on_head, "lamp", name="lamp")


def _side(y, z, inset=0.04):
    """A point on the left flank at (y, z), set into the skin: fins root on the
    body wherever its shape puts it."""
    return (BODY.surface_x(y, z) - inset, y, z)


def _top(y, inset=0.05):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


def _low(y, up):
    """A height `up` above the body's underside at y."""
    return BODY.bottom_z(y) + up


def _mid(y):
    return BODY.params_at(y)["zc"]


# Timid fins (user, 2026-10-31: "the fins shape is differently exaggerated or
# lessed or curved or positioned between all sharks too"; studkit.shark.curved_fin):
# tiny rounded paddles held in close to the body, two tiny dorsals far back,
# each with its spine, and a long, low paddle of a tail, tipped down with the
# tail. No anal fin, as on the real species.
PECTORAL = curved_fin(_side(-1.86, _low(-1.86, 0.30)), _side(-1.38, _low(-1.38, 0.26)),
                      (BODY.surface_x(-1.30, _low(-1.30, 0.20)) + 0.30, -1.14, _low(-1.20, -0.14)), n=4, bow=0.12,
                      hollow=-0.25, tip_chord=0.18, thick=(0.15, 0.05))  # left fin (+X), mirrored for the right
DORSAL = curved_fin(_top(0.36), _top(0.80), (0, 0.84, BODY.top_z(0.60) + 0.30), n=4, bow=0.12, hollow=-0.20,
                    tip_chord=0.14, thick=(0.15, 0.05))
DORSAL2 = curved_fin(_top(1.46), _top(2.00), (0, 2.02, BODY.top_z(1.72) + 0.38), n=4, bow=0.12, hollow=-0.20,
                     tip_chord=0.14, thick=(0.15, 0.05))  # a little bigger, as on a real lanternshark


def _spine(fin, bone, length, lean=30.0):
    """A pale spine standing clear in front of a dorsal, taller than the fin
    and raked back over it, as a real lanternshark's (v13: they were slivers
    lying on the fins' front edges): (root, direction, length, bone)."""
    y = fin[0]["le"][1] - 0.13
    a = math.radians(lean)
    return (0.0, y, BODY.top_z(y) - 0.06), (0.0, math.sin(a), math.cos(a)), length, bone


SPINES = [_spine(DORSAL, "Dorsal", 0.66), _spine(DORSAL2, "Dorsal2", 0.86)]  # the second is the longer, as in life
PELVIC = curved_fin(_side(1.02, _low(1.02, 0.07)), _side(1.34, _low(1.34, 0.07)),
                    (BODY.surface_x(1.34, _low(1.34, 0.07)) + 0.20, 1.42, _low(1.34, -0.16)), n=3, bow=0.08,
                    hollow=-0.20, tip_chord=0.12, thick=(0.10, 0.04))  # left fin (+X): tiny, tucked in
# A long, low paddle; both roots overlap the tail's end, so the fork shows no notch.
CAUDAL_UPPER = curved_fin(_top(2.72, 0.03), (0, 3.30, _mid(3.30)), (0, 3.82, _mid(3.30) + 0.30), bow=0.06,
                          hollow=-0.18, tip_chord=0.22, thick=(0.13, 0.05))
CAUDAL_LOWER = curved_fin(_under(2.98, 0.02), (0, 3.32, _mid(3.32)), (0, 3.48, _mid(3.32) - 0.34), n=3, bow=0.06,
                          hollow=-0.10, tip_chord=0.10, thick=(0.11, 0.04))  # tiny


def _fins(mb):
    for s in (1, -1):
        a, b = ("PectoralL", "PectoralL2") if s > 0 else ("PectoralR", "PectoralR2")

        def pec(p, sp, a=a, b=b):
            if sp < 0.15:
                return {"Chest": 1.0}
            t = W.ramp(sp, 0.5, 0.85)
            return W.mix(({a: 1.0}, 1.0 - t), ({b: 1.0}, t))

        geo.fin(mb, mirror(PECTORAL, s), pec, hint=(0.25 * s, 0, 1), tip_s=0.75, name="pectoral")
        geo.fin(mb, mirror(PELVIC, s), lambda p, sp: SHARK.weights(p), hint=(0.4 * s, 0, 1), tip_s=0.65,
                name="pelvic")
    geo.fin(mb, DORSAL, lambda p, sp: SHARK.weights(p) if sp < 0.2 else {"Dorsal": 1.0},
            hint=(1, 0, 0), tip_s=0.75, name="dorsal")
    geo.fin(mb, DORSAL2, lambda p, sp: SHARK.weights(p) if sp < 0.2 else {"Dorsal2": 1.0},
            hint=(1, 0, 0), tip_s=0.75, name="dorsal2")
    for root, d, length, bone in SPINES:
        # A solid thorn (studkit.shark.solid_tooth, "dagger"): ridged down its front and curving back over the fin.
        solid_tooth(mb, root, (1.0, 0.0, 0.0), d, (0.0, -d[2], d[1]), 0.20, length, (0.09, 0.10), {bone: 1.0},
                    form="dagger", bend=0.22, parts=("spine", "spine"))

    def lobe(bone):
        def w(p, sp):
            if sp < 0.2:
                return {"Tail": 1.0}
            return W.mix(({"Tail": 1.0}, 1.0 - W.ramp(sp, 0.2, 0.6)), ({bone: 1.0}, W.ramp(sp, 0.2, 0.6)))
        return w

    geo.fin(mb, CAUDAL_UPPER, lobe("TailUpper"), hint=(1, 0, 0), tip_s=0.70, root_cap=True, name="caudal")
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.50, root_cap=True, name="caudal")


def build(mb):
    # v13: solid teeth of the real lanternshark's two kinds. Upper: tiny needles (daggers) hanging in the slot.
    # Lower: a neat little saw, broad blades side by side, each as wide as its place in the row (a width over the
    # row's spacing is cut to it), all leaning toward the corners.
    SHARK.build_head(mb, part, upper=(0.09, 0.13), lower=(0.30, 0.12), bite="overbite", shrink=0.2,
                     upper_style=dict(form="dagger", thick=0.7, bend=0.2),
                     lower_style=dict(form="blade", thick=0.6, rake=22, square=True, stand=0.4))
    SHARK.build_eyes(mb)
    _lamps(mb)
    _fins(mb)
    # Gills: Five tiny slits.
    SHARK.gills(mb, (-1.95, -1.84, -1.73, -1.62, -1.52), z=-0.02 + RISE(-1.73), length=0.24,
                sizes=(0.8, 0.85, 0.85, 0.8, 0.7), lean=6, flap=0.012)
    SHARK.finish(mb)


# ---------------------------------------------------------------- rig

BONES = SHARK.bones([
    fin_bone("TailUpper", CAUDAL_UPPER, "Tail"),
    fin_bone("TailLower", CAUDAL_LOWER, "Tail"),
    fin_bone("PectoralL", PECTORAL, "Chest", (0.0, 0.5)),
    fin_bone("PectoralL2", PECTORAL, "PectoralL", (0.5, 1.0)),
    fin_bone("PectoralR", mirror(PECTORAL, -1), "Chest", (0.0, 0.5)),
    fin_bone("PectoralR2", mirror(PECTORAL, -1), "PectoralR", (0.5, 1.0)),
    # The dorsals moved back, so each rides the spine bone under it now.
    fin_bone("Dorsal", DORSAL, "Spine2"),
    fin_bone("Dorsal2", DORSAL2, "Spine4"),
])

# ---------------------------------------------------------------- sheets

swing = SHARK.swing
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)

CAMERA = dict(distance=20.0, height=1.0, target=(0, 0, 0.15), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=14.0, height=0.8, target=(0, 0, 0.15))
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
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (4, 0, -6), "Jaw": (10, 0, 0)}, swing(18, False)),
            focus=lift((0, -0.6, 0.1), RISE), camera=dict(distance=11.0, height=0.6), phone_px=(96, 48))
# The gameplay camera follows behind the player's own shark: the glow has to
# read from here.
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=lift((0, 0.2, 0.3), RISE),
              camera=dict(distance=10.0, height=3.2))
EXPRESSIONS = SHARK.expressions(focus=lift((0, -2.6, 0.05), RISE), camera=dict(distance=4.4, height=0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=lift((0, -2.8, 0.0), RISE),
         camera=dict(distance=5.4, height=0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=lift((0, -2.6, 0.0), RISE),
         camera=dict(distance=6.2, height=0.8)),
    dict(label="HEAD TOP", pose={"Root": (0, 0, 180)}, focus=lift((0, -2.6, 0.4), RISE),
         camera=dict(distance=3.4, height=4.4)),
    # The deep mouth, wide open (studkit.shark, deep_mouth), framed as the pilots' are for its mouth's length.
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=(0, -2.55, -0.33),
         camera=dict(distance=7.4, height=0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=(0, -2.55, -0.33),
         camera=dict(distance=7.4, height=0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=(0, -2.10, -0.28),
         camera=dict(distance=8.1, height=0.15)),
    dict(label="FLANK", pose={"Root": (0, 0, 90)}, focus=lift((0, 0.8, 0.0), RISE),
         camera=dict(distance=6.4, height=0.5)),
    dict(label="BELLY", pose={"Root": (0, 0, 90)}, focus=lift((0, 0.4, -0.4), RISE),
         camera=dict(distance=5.0, height=-7.0)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=lift((0, 2.6, 0.3), RISE),
         camera=dict(distance=7.0, height=0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=lift((0, 0.0, 0.1), RISE),
         camera=dict(distance=13.5, height=0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark'}
