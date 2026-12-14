"""Bamboo shark: a Small (S) player shark, at the smallest of S's sizes, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own.

The brownbanded bamboo shark (Chiloscyllium punctatum) is a small carpet shark
of reef flats. Its pups are banded in bold dark stripes over a pale body,
which fade as it grows. It's slim and round in section, with a short, blunt
snout, a pair of barbels, a small mouth, two equal dorsal fins set far back,
and a tail as long as the rest of it that ends in a long, low fin with no
lower lobe. The design pushes those, following
reports/Shark character design appeal.md (the pup band: big eyes, paddle
fins, the lightest colours):
- Signature: the bands. Bold chocolate stripes ring the back and flanks over
  cream, every other plate from the gills to the tail tip, so the follow
  camera sees them.
- Outline (v5), an exaggerated, lazy bamboo shark: a slim body on a thick,
  muscular tail more than half its length, lying in a lazy S like a cat's:
  the belly low behind the head, the hips up, the tail drooping and its tip
  curled back up. Pushed: round paw pectorals and pelvics set low and splayed
  flat, as if resting on the floor, and a tail fin that's a long, low ribbon
  along the tail's underside. Toned down: two small round dorsals far back
  over the tail and a low anal fin. The lanternshark is a big-headed dart,
  the cookiecutter a fat cigar and the lemon shark a classic shark with twin
  sickle dorsals.
- Eyes and brows (v6), the House Cat's: drowsy cat's eyes, almond (1.28
  wide) and tipped up a little at the back, half shut by a heavy, drooping
  upper lid over a contented lower one, gazing lazily down. Slit pupils in a
  green-gold iris round a yellow ring, with one glint. Short, thin, relaxed
  brows, level and low just over the lids.
- Mouth (v7): a clean deep mouth: no gum ridge and no spare rows, as befits
  the chill House Cat, but a trough of a lower jaw, fleshy corners and a
  ridged throat running from red at the lips into a black gullet, like every
  shark's. Its tiny pegs stay as they were.
- v11 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks"): a tail longer than its body, and
  lower. The tail behind the second dorsal is drawn a quarter longer (0.5
  studs), the pelvics and both dorsals sit half a stud further forward, the
  first dorsal just behind the pelvics as on the real shark, and the tail
  droops lower all the way back with a longer ribbon of a fin under it. The
  head is rounder, wider and higher over the eyes. Its own feature besides
  the bands: whisker barbels, long and thin, sweeping out past the sides of
  the head (they were short pegs hanging straight down, which read as
  tusks). The mouth stays small, its pegs half again as wide and so fewer
  (squared teeth are flat plates whatever their form).

Size: the lemon shark's tier, at its drawing's size. Axes: the shark faces -Y,
+Z is up, and its left side is +X.
"""
from studkit import body, geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, station

NAME = "bamboo-shark"
OBJECT_NAME = "BambooShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The House Cat (chill): drowsy half-lidded cat's-slit eyes, whisker barbels, a tiny smile of small "
               "pegs")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 163

PALETTE = {
    "body": (240, 224, 190),     # cream
    "back": (240, 224, 190),
    "head": (240, 224, 190),
    "head_top": (240, 224, 190),
    "band": (96, 64, 46),        # the signature: bold chocolate bands
    "ledge": (214, 196, 160),
    "belly": (252, 246, 232),
    "jaw": (248, 240, 222),
    "fin": (228, 208, 170),
    "fin_tip": (228, 208, 170),  # plain tips: the segment stays for skins to use
    "barbel": (214, 190, 150),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (150, 178, 40),  # green-gold, a cat's
    "eye_ring": (246, 214, 64),  # a yellow ring round the slit
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),   # one glint
    "brow": (120, 84, 60),
    "lid": (240, 224, 190),
    "lash": (96, 64, 46),
    "gum": (150, 56, 76),
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow",
                 "lid", "lash", "barbel", "gum", "mouth", "tongue", "gullet"]

_QUIET = {"x": {"depth": 0.30}, "slash": {"depth": 0.28}, "zigzag": {"depth": 0.28},
          "studs": {"lift": 0.28}, "inlet": {"lift": 0.24}}
_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID, chance=0.40, max=1,
                 kinds={"studs": 3, "x": 1, "inlet": 1}, params=_QUIET, seams=(0.30, 1, 0.16)),
    "band": dict(field=dict(_FIELD, chance=1.0), alpha=(0.65, 0.95), params=_QUIET),  # a dark part: stronger
    "head_top": dict(field=dict(_FIELD, chance=0.90), alpha=_SOLID, chance=0.20, max=1,
                     kinds={"studs": 1}, params=_QUIET, seams=(0.25, 1, 0.16)),
    "body": dict(field=dict(_FIELD, chance=0.85), alpha=_SOLID, chance=0.32, max=1,
                 kinds={"studs": 3, "x": 2, "slash": 1, "inlet": 1}, params=_QUIET, seams=(0.35, 1, 0.16)),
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

# (y, half width, top, bottom), at the lemon shark's scale: a short, blunt
# snout, a slim, round body, and a long tail that tapers into the tail fin.
# These are v4's stations; STATIONS (below) thickens and bends them.
_REAL = [
    station(-3.70, 0.16, 0.10, -0.10),  # the short, blunt snout
    station(-3.58, 0.32, 0.20, -0.18),
    station(-3.40, 0.42, 0.30, -0.24),  # front of the mouth
    station(-3.18, 0.48, 0.38, -0.28),
    station(-2.96, 0.52, 0.44, -0.31),  # mouth corner
    station(-2.70, 0.54, 0.48, -0.33),
    station(-2.20, 0.55, 0.52, -0.35),
    station(-1.60, 0.53, 0.53, -0.35),
    station(-1.00, 0.49, 0.51, -0.33),
    station(-0.40, 0.44, 0.48, -0.30),
    station(0.20, 0.38, 0.44, -0.27),
    station(0.80, 0.32, 0.39, -0.23),
    station(1.40, 0.26, 0.34, -0.19),
    station(2.00, 0.21, 0.29, -0.15),
    station(2.60, 0.16, 0.24, -0.11),
    station(3.10, 0.12, 0.20, -0.07),
    # The tail runs on into the low tail fin and tapers out inside it.
    station(3.50, 0.08, 0.17, -0.03),
    station(3.80, 0.05, 0.15, 0.00),
    station(3.98, 0.03, 0.14, 0.01),
]
# The House Cat's build, pushed past the real shark (user, 2026-10-31: "Try to
# have every sharks' shape be an exaggerated stylized version of the real shark
# and their personality"): a slim body on a thick, muscular tail that's more
# than half its length, lying in a lazy S like a cat's: the belly sags low
# behind the head, the hips rise over the first dorsal, the tail droops and its
# tip curls back up. The head stays level, as it was.
THICK = curve([(-1.60, 1.0), (-1.00, 1.05), (0.20, 1.12), (1.40, 1.32), (2.60, 1.52), (3.10, 1.55), (3.50, 1.45),
               (3.98, 1.25)])
# v11 (user, 2026-11-24: "I want each one to feel more unique from each-other while
# still best representing the shark"): a tail longer than its body, and lower.
# Everything behind TAIL_FROM is drawn a quarter longer (_t), so the tail runs
# 0.5 studs further; the pelvics and both dorsals sit further forward (below),
# so the tail behind the pelvics is well over half the shark; and it droops
# lower all the way back, its tip only just lifting. The head is rounder: wider
# and higher over the eyes, on the same short snout.
TAIL_FROM, TAIL_STRETCH = 2.0, 1.25


def _t(y):
    """Where v10's y is now: the tail behind TAIL_FROM is TAIL_STRETCH times as long."""
    return y if y <= TAIL_FROM else TAIL_FROM + (y - TAIL_FROM) * TAIL_STRETCH


RISE = curve([(-2.80, 0.0), (-1.10, -0.15), (0.40, 0.14), (2.30, -0.20), (3.60, -0.44), (4.20, -0.42),
              (4.475, -0.32)])
STATIONS = bend(sculpt([dict(st, y=_t(st["y"]), w=st["w"] * THICK(st["y"])) for st in _REAL],
                       [("bottom", -1.20, 1.30, 0.08), ("top", 1.9, 2.0, 0.05), ("bottom", 1.9, 2.0, 0.06),
                        ("width", -3.22, 0.55, 0.08), ("top", -3.12, 0.70, 0.07)]), RISE)
# A small mouth under the front of the snout, smiling up at the corner.
MOUTH = [(-3.40, -0.12), (-3.18, -0.16), (-2.96, -0.12), (-2.80, -0.09)]
JOINTS = [-2.75, -1.30, -0.10, 1.00, _t(2.10), _t(3.00)]
# The colour line keeps v4's wave: studkit.shark.belly_line seeds it from the
# stations, and new ones would reshuffle it, face and all.
_WAVE = [(_t(st["y"]), st["line"]) for st in Shark(_REAL, MOUTH, corner=-2.96, eye=(-3.05, 0.20, 0.20),
                                                    joints=[-2.75, -1.30, -0.10, 1.00, 2.10, 3.00],
                                                    tail_end=3.70).stations]
# Eyes (user, 2026-10-31: "I wanna see the eyes changed per shark the same way
# the bodies were just now"): the House Cat's: drowsy cat's eyes, almond and
# tipped up a little at the back, half shut by a heavy upper lid over a
# contented lower one, with slit pupils in a green-gold iris round a yellow ring
# and one glint, gazing lazily down. Short, thin, relaxed brows, low on the brow
# ridge just over the lids. The eye sits a touch lower than before, so the brows
# lie on the forehead instead of on top of the head. The head slopes down to the
# snout under them, which set them in a stern V (18 degrees down to the front,
# against the eye), so a turn on the skin (brow_turn) levels them, the back end
# drooping a little.
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "Currently a lot of them look like they just have flaps
# especially for the lower jaw on big bites"): the House Cat is chill, so its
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
# Its eyes sit right over the back of the mouth on a low head, so blink lids
# parked straight behind them poked through the roof of the open mouth: they
# wait a little further in and higher (lid_shift, drawn studs: inward, back,
# up), and close as before.
LIDS = (0.1, 0.0, 0.12)
SHARK = Shark(STATIONS, MOUTH, corner=-2.96, eye=(-3.05, 0.17, 0.19), joints=JOINTS, belly=_WAVE,
              tail_end=_t(3.70), brow_half=(0.13, 0.026, 0.05), brow_lift=0.02, arch=0.35, chin=0.7, iris=0.64,
              pupil=0.44, pupil_aspect=0.28, gaze=(0.0, -0.40), lid_rest=(0.40, 0.10), lid_tilt=(-8.0, 0.0),
              brow_tilt=2.0, brow_turn=34.0, gape=45, eye_aspect=1.28, eye_round=0.58, eye_slant=6.0, sparkle=1,
              iris_ring=0.60, brow_end=-0.06, brow_taper=0.8, deep_mouth=DEEP, lid_shift=LIDS,
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body


def _on_head(p, *_):
    """A head part's weights: it rides whichever jaw carries the skin under it (studkit.shark.Shark.jaw_mix)."""
    return SHARK.jaw_mix({"Head": 1.0}, p)
HEAD_END = -2.75  # body faces in front of this are "head": fewer stamps
BANDS = (6, 8, 10, 12, 14, 16)  # the loft gaps that are bands: every other one, from behind the gills to the tail fin


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if i in BANDS and (kind == "top" or (kind == "side" and k <= 4)):
        return "band"
    p = "belly" if kind == "bottom" else "body" if kind == "top" else body.ROUND_SEGMENT_PARTS[k]
    upper = kind == "top" or (kind == "side" and k <= 1)  # the back, seen from above and behind
    if p == "body" and y < HEAD_END:
        return "head_top" if upper else "head"
    if p == "body" and upper:
        return "back"
    return p


def _barbels(mb):
    """Two whisker barbels from the nostrils under the snout, as on a carpet shark: long and thin, sweeping out past
    the sides of the head and down, like a cat's whiskers (v11: they were short pegs hanging straight down, which
    read as tusks)."""
    for s in (1, -1):
        geo.limb(mb, [(0.20 * s, -3.59, -0.09), (0.37 * s, -3.64, -0.17), (0.53 * s, -3.58, -0.25),
                      (0.63 * s, -3.46, -0.31)], (0.027, 0.021, 0.014, 0.008), _on_head, "barbel", overlap=0.01,
                 name="barbel")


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


# A cat's fins (user, 2026-10-31: "the fins shape is differently exaggerated or
# lessed or curved or positioned between all sharks too"; studkit.shark.curved_fin):
# round paws for pectorals and pelvics, set low and splayed flat as if resting
# on the floor, two small round dorsals far back over the tail, a long, low anal
# fin, and the tail fin a long, low ribbon along the tail's underside.
PECTORAL = curved_fin(_side(-2.34, _low(-2.34, 0.12)), _side(-1.68, _low(-1.68, 0.12)),
                      (BODY.surface_x(-1.68, _low(-1.68, 0.12)) + 0.54, -1.88, _low(-1.80, -0.16)), n=4, bow=0.16,
                      hollow=-0.36, tip_chord=0.32, thick=(0.15, 0.05))  # left fin (+X), mirrored for the right
# v11: the pelvics and both dorsals sit further forward, the first dorsal just behind the pelvics as on the real
# shark, so the long tail behind them is most of the animal; the anal fin and the tail fin moved back with the tail.
PELVIC = curved_fin(_side(-1.02, _low(-1.02, 0.09)), _side(-0.60, _low(-0.60, 0.09)),
                    (BODY.surface_x(-0.60, _low(-0.60, 0.09)) + 0.40, -0.68, _low(-0.68, -0.05)), n=4, bow=0.12,
                    hollow=-0.32, tip_chord=0.20, thick=(0.13, 0.05))  # left fin (+X): a smaller paw
DORSAL = curved_fin(_top(0.02), _top(0.58), (0, 0.54, BODY.top_z(0.30) + 0.40), n=4, bow=0.12, hollow=-0.20,
                    tip_chord=0.16, thick=(0.15, 0.05))  # two round dorsals of one size
DORSAL2 = curved_fin(_top(1.22), _top(1.74), (0, 1.70, BODY.top_z(1.48) + 0.38), n=4, bow=0.12, hollow=-0.20,
                     tip_chord=0.15, thick=(0.14, 0.05))
ANAL = curved_fin(_under(_t(2.48), 0.03), _under(_t(3.02), 0.03), (0, _t(2.99), _low(_t(2.86), -0.20)), n=3, bow=0.08,
                  hollow=-0.20, tip_chord=0.18, thick=(0.11, 0.04))  # long and low, just ahead of the tail fin
# The tail fin: a low fringe over the end of the tail and a long, low ribbon
# under it, with no lower lobe; both roots overlap the tail's end.
CAUDAL_UPPER = curved_fin(_top(_t(3.20), 0.03), (0, _t(3.96), _mid(_t(3.96))), (0, _t(3.98), BODY.top_z(_t(3.8)) + 0.12),
                          n=4, bow=0.04, hollow=-0.10, tip_chord=0.16, thick=(0.11, 0.04))
CAUDAL_LOWER = curved_fin(_under(_t(3.02), 0.03), (0, _t(3.98), _mid(_t(3.98))),
                          (0, _t(3.86), BODY.bottom_z(_t(3.8)) - 0.34), n=4, bow=0.06, hollow=-0.16, tip_chord=0.36,
                          thick=(0.12, 0.04))


def _fins(mb):
    for s in (1, -1):
        a, b = ("PectoralL", "PectoralL2") if s > 0 else ("PectoralR", "PectoralR2")

        def pec(p, sp, a=a, b=b):
            if sp < 0.15:
                return {"Chest": 1.0}
            t = W.ramp(sp, 0.5, 0.85)
            return W.mix(({a: 1.0}, 1.0 - t), ({b: 1.0}, t))

        geo.fin(mb, mirror(PECTORAL, s), pec, hint=(0.2 * s, 0, 1), tip_s=0.75, name="pectoral")
        geo.fin(mb, mirror(PELVIC, s), lambda p, sp: SHARK.weights(p), hint=(0.3 * s, 0, 1), tip_s=0.65,
                name="pelvic")
    geo.fin(mb, DORSAL, lambda p, sp: SHARK.weights(p) if sp < 0.2 else {"Dorsal": 1.0},
            hint=(1, 0, 0), tip_s=0.75, name="dorsal")
    geo.fin(mb, DORSAL2, lambda p, sp: SHARK.weights(p) if sp < 0.2 else {"Dorsal2": 1.0},
            hint=(1, 0, 0), tip_s=0.75, name="dorsal2")
    geo.fin(mb, ANAL, lambda p, sp: SHARK.weights(p), hint=(1, 0, 0), tip_s=0.65, name="anal")

    def lobe(bone):
        def w(p, sp):
            if sp < 0.2:
                return {"Tail": 1.0}
            return W.mix(({"Tail": 1.0}, 1.0 - W.ramp(sp, 0.2, 0.6)), ({bone: 1.0}, W.ramp(sp, 0.2, 0.6)))
        return w

    geo.fin(mb, CAUDAL_UPPER, lobe("TailUpper"), hint=(1, 0, 0), tip_s=0.70, root_cap=True, name="caudal")
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.60, root_cap=True, name="caudal")


def build(mb):
    # v11: the same small pegs, half again as wide and so fewer, the side ones kept bigger (shrink). Squared
    # teeth are flat plates whatever their form (TOOTH_STYLE); the mouth stays modest.
    SHARK.build_head(mb, part, upper=(0.075, 0.08), lower=(0.075, 0.08), bite='overbite', shrink=0.2,
                      upper_style=dict(tip=0.4), lower_style=dict(tip=0.4))
    _barbels(mb)
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five small slits.
    SHARK.gills(mb, (-2.64, -2.55, -2.46, -2.37, -2.28), z=0.02 + RISE(-2.46), length=0.22, width=0.035,
                sizes=(0.8, 0.85, 0.85, 0.8, 0.7), lean=6, flap=0.014, drop=0.04)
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
    fin_bone("Dorsal2", DORSAL2, "Spine3"),  # it moved forward (v11), so it rides the spine bone under it
])

# ---------------------------------------------------------------- sheets

swing, at, cam = SHARK.swing, SHARK.at, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)

CAMERA = dict(distance=20.0, height=1.0, target=(0, 0, 0.1), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=14.0, height=0.8, target=(0, 0, 0.1))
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
            focus=at(*lift((0, -0.4, 0.0), RISE)), camera=cam(11.6, 1.2), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(*lift((0, 0.6, 0.2), RISE)),
              camera=cam(12.4, 3.9))
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.0, 0.05), camera=cam(3.8, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.2, 0.0), camera=cam(4.4, 0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -3.0, 0.0),
         camera=cam(5.2, 0.6)),
    dict(label="BITE", pose={"Root": (0, 0, 0), "Jaw": (GAPE, 0, 0)}, focus=at(0, -3.1, -0.15), camera=cam(4.0, 0.3)),
    # The deep mouth, wide open (studkit.shark, deep_mouth).
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -3.21, -0.18),
         camera=cam(4.0, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -3.21, -0.18),
         camera=cam(4.4, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -2.90, -0.12),
         camera=cam(4.6, 0.15)),
    dict(label="BANDS FROM ABOVE", pose={"Root": (0, 0, 180)}, focus=at(*lift((0, 0.2, 0.1), RISE)),
         camera=cam(6.0, 7.0)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(*lift((0, 3.3, 0.1), RISE)), camera=cam(6.4, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(*lift((0, 0.35, 0.0), RISE)),
         camera=cam(14.0, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark'}
