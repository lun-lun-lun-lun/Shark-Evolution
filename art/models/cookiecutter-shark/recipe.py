"""Cookiecutter shark: a Small (S) player shark, at the smallest of S's sizes, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark: the same bones, face rig and mouth
machinery, so one set of animations drives both, but a body of its own. v1
copied the lemon shark's head and body, and the user found the sharks too
alike (2026-10-31: "very similar shapes, I want them to be more different").

The real cookiecutter shark (Isistius brasiliensis) is a small, cigar-shaped
shark with a short, blunt snout, big eyes, a dark collar round its throat, two
small dorsal fins set far back, no anal fin and a broad tail. It latches on
with sucking lips and spins to cut out a round plug of flesh with a saw of big
lower teeth. The design pushes those, following reports/Shark character
design appeal.md like the lemon shark:
- Outline (v7), an exaggerated, cheeky cookiecutter: the plumpest body in the
  tier, a fat cigar behind a round nose. It swells behind the collar into a
  round belly that sags more than the back, holds its girth far back, then
  pinches into a short tail stock that flicks a short paddle of a tail up
  cockily, its lobes nearly equal and rounded. Toned down: tiny fins, stubby
  paddle pectorals and two little dorsals near the tail. From the side it's
  a fat capsule; head-on, a circle.
- Signature: the dark collar, a band over the back and sides just behind the
  head. It stops at the belly (2026-11-06: all the way round, from underneath a
  pale tube with a dark ring near its round end could be misread). It reads
  from above and the sides, the follow camera included.
- The bite: a short, round sucker of a mouth near the front of the nose,
  with a saw of big, broad triangles along the lower jaw under tiny upper
  teeth. At rest its lips are parted on the saw.
- Mouth (v9): a clean deep mouth: no gum ridge and no spare rows, as befits a
  comic trickster, but a trough of a lower jaw, fleshy corners and a ridged
  throat running from red at the lips into a black gullet, like every
  shark's. The saw stands on the trough's rim, over dark gums.
- A warm cookie-brown body over a cream belly, with big eyes set well forward
  and a bright blue iris.
- Eyes and brows (v8), the Cheeky Nibbler's: sly almonds (1.3 wide) tipped
  up 12 degrees at the back, under a smug raised lower lid, glancing sideways;
  small pupils (0.28) with one glint, in the bright blue iris round a darker
  blue ring. Arched brows flicked up at the back, the right one, which the
  hero shot shows, cocked high over the other's low, sly slant.
- The same length as the lemon shark (7.9 studs), so the tier shares one size
  (proposed).
- v14 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks"): a cigar, where it was a fat capsule
  with a sagging belly. The nose is a bigger, rounder bulb; behind the collar
  the body is a straight tube, slimmer than the head, holding one thickness
  right back to the little dorsals before it pinches to the tail. The chin is
  0.16 deeper, a heavy jaw for a bigger saw: five solid blades (seven flat
  ones before), edge to edge in one band, the middle one half again as tall
  (0.33), under a row of tiny hooked points. The mouth's arch is rounder
  (arch 0.72), a sucker's.

Axes: the shark faces -Y, +Z is up, and its left side is +X. 1 unit = 1 stud.
"""
from studkit import body, geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, station

NAME = "cookiecutter-shark"
OBJECT_NAME = "CookiecutterShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Cheeky Nibbler (trickster): a cocked brow, a smug lower lid and a lopsided grin with its lips "
               "parted on a saw of huge lower teeth")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 1067  # new stud patches: its old map was flagged (the user, 2026-11-06: "fix the flagged sharks and remaining risks"; AGENTS.md, "Uploading to Roblox")
FIXED_SEED = 67  # what its shape and chunks keep, so the mesh and SectionData stay as they were

PALETTE = {
    "body": (112, 100, 90),      # cool dark taupe, off skin tones (the user, 2026-11-06); it was warm cookie brown
    "back": (112, 100, 90),
    "head": (112, 100, 90),
    "head_top": (112, 100, 90),
    "collar": (44, 34, 32),      # the signature: a dark band behind the head, over the back and sides (see part)
    "ledge": (92, 82, 74),
    "belly": (176, 206, 190),    # its glow: the real shark's belly is lit, a soft green. It was a pale cream
    "jaw": (186, 210, 196),
    "fin": (100, 90, 82),
    "fin_tip": (100, 90, 82),   # plain tips: the segment stays for skins to use
    "mouth": (128, 36, 52),      # coral-pink inside, as on the lemon shark
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (72, 160, 244),  # bright blue: it stands out on a brown shark
    "eye_ring": (30, 82, 176),   # a darker blue ring round the small pupil
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),   # one small catchlight: a sly glint
    "brow": (64, 54, 48),
    "lid": (112, 100, 90),       # eyelids are head-coloured skin
    "lash": (52, 44, 38),
    "gum": (92, 26, 40),
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
# Smooth, flat-colour parts: no stamps, no bevel (style.md, "Smooth parts").
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow",
                 "lid", "lash", "gum", "mouth", "tongue", "gullet"]

_QUIET = {"x": {"depth": 0.30}, "slash": {"depth": 0.28}, "zigzag": {"depth": 0.28},
          "studs": {"lift": 0.28}, "inlet": {"lift": 0.24}}
# The lemon shark's stamps.
_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))  # small patches where studs must stay quiet
_SOLID = (0.55, 0.85)  # stud strength on the back, collar, head top, flanks and fins
_FAINT = (0.30, 0.55)  # on the face, belly and jaw
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID, chance=0.40, max=1,
                 kinds={"studs": 3, "x": 1, "inlet": 1}, params=_QUIET, seams=(0.30, 1, 0.16)),
    "collar": dict(field=dict(_FIELD, chance=1.0, fill=(0.6, 1.0)), alpha=(0.65, 0.95), chance=0.30, max=1,
                   kinds={"studs": 1}, params=_QUIET),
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

# (y, half width, top, bottom): a rounded nose, then a tube as thick at the head
# as at the middle, tapering only behind the dorsals. These are v6's stations;
# STATIONS (below) plumps and bends them.
_REAL = [
    station(-4.00, 0.16, 0.10, -0.20),  # a short, round cone of a nose
    station(-3.90, 0.38, 0.32, -0.42),
    station(-3.76, 0.56, 0.52, -0.60),
    station(-3.58, 0.69, 0.66, -0.72),  # front of the mouth
    station(-3.36, 0.77, 0.76, -0.80),
    station(-3.12, 0.81, 0.80, -0.82),  # mouth corner
    station(-2.90, 0.82, 0.82, -0.82),
    station(-2.40, 0.82, 0.82, -0.82),
    station(-1.60, 0.82, 0.82, -0.82),
    station(-0.80, 0.81, 0.81, -0.80),
    station(0.00, 0.78, 0.78, -0.77),
    station(0.80, 0.70, 0.71, -0.68),
    station(1.40, 0.58, 0.61, -0.55),
    station(1.90, 0.45, 0.50, -0.42),
    station(2.30, 0.34, 0.41, -0.30),
    station(2.62, 0.24, 0.33, -0.20),
    station(2.86, 0.16, 0.27, -0.11),
    # The tail runs on into the tail fin and tapers out between the lobes.
    station(3.02, 0.10, 0.23, -0.05),
    station(3.12, 0.05, 0.20, 0.00),
]
# The Cheeky Nibbler's build, pushed past the real shark (user, 2026-10-31: "Try
# to have every sharks' shape be an exaggerated stylized version of the real
# shark and their personality"): the plumpest body in the tier, a fat cigar
# that swells behind the collar into a round belly and holds its girth far
# back, then pinches into a short tail stock that flicks up cockily. The face
# and collar ahead of -2.4 stay as they were.
# v14 (user, 2026-11-24: "I want each one to feel more unique from each-other while
# still best representing the shark"): a cigar, where it was a fat capsule with
# a sagging belly. The nose is a bigger, rounder bulb; behind the collar the
# body is a straight tube, slimmer than the head, that holds one thickness
# right back to the little dorsals and only then pinches to the tail stock;
# and the chin is deep under the mouth, a heavy jaw for the saw to stand in.
PLUMP = curve([(-2.60, 1.0), (-2.00, 0.90), (-0.60, 0.88), (0.80, 0.92), (1.60, 1.0), (2.40, 1.0)])
RISE = curve([(0.40, 0.0), (1.60, 0.08), (2.50, 0.22), (3.12, 0.40)])
STATIONS = bend(sculpt([dict(st, w=st["w"] * PLUMP(st["y"])) for st in _REAL],
                       [("top", -3.30, 0.90, 0.10), ("width", -3.30, 0.90, 0.10), ("bottom", -3.48, 0.60, 0.16),
                        ("top", -0.6, 1.7, -0.09), ("bottom", -0.6, 1.7, -0.09),
                        ("width", 1.75, 0.95, 0.15), ("top", 1.75, 0.95, 0.10), ("bottom", 1.75, 0.95, 0.12)]),
                RISE)
# A short mouth near the front of the nose, smiling up at the corner.
MOUTH = [(-3.58, -0.40), (-3.36, -0.48), (-3.12, -0.44), (-2.98, -0.40)]
JOINTS = [-2.90, -1.20, -0.20, 0.80, 1.60, 2.30]
# The colour line keeps v6's wave: studkit.shark.belly_line seeds it from the
# stations, and new ones would reshuffle it, face and all.
_WAVE = [(st["y"], st["line"]) for st in Shark(_REAL, MOUTH, corner=-3.12, eye=(-3.26, 0.30, 0.27), joints=JOINTS,
                                                tail_end=2.86).stations]
# Eyes (user, 2026-10-31: "I wanna see the eyes changed per shark the same way
# the bodies were just now"): the Cheeky Nibbler's sly almonds, wide and tipped
# up at the back, under a smug raised lower lid, glancing sideways at its next
# nibble. Small pupils with one glint, in a bright blue iris round a darker
# ring. A cocked brow: both brows sit low in a sly slant, arched and flicked up
# at the back, and the right one, which the hero shot and close-ups show, is
# cocked high (brow_cock_side "R").
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "Currently a lot of them look like they just have flaps
# especially for the lower jaw on big bites"): the Cheeky Nibbler is a comic
# trickster, so its mouth is clean, with no gum ridge and no spare rows
# ("doesnt need to have gums or thick gums for all sharks"), but it gets the
# same trough of a lower jaw, fleshy corners and ridged throat as the hunters,
# painted from red at the lips into a black gullet (DEEP_PARTS ramps).
# The saw's resting slot is tall for so short a mouth, and a clean mouth's rim
# is skin, so the saw stood against a wall of cream skin, as if stuck on the
# jaw: the rim takes the dark gums instead, the dark gums of an ordinary grin.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and dropped
# they left holes beside the jaw at rest: side_walls paints each wall's
# inner half, which shows only inside the open mouth, as the throat, and
# its outer half, the skin closing the jaw's seam at rest, stays skin.
DEEP = dict(gums="none", side_walls="gullet",
            parts=dict(tongue="mouth", lining="gullet", arch="bag", throat="gullet", gullet="gullet", rim="gum"))
SHARK = Shark(STATIONS, MOUTH, corner=-3.12, eye=(-3.26, 0.30, 0.26), joints=JOINTS, belly=_WAVE,
              tail_end=2.86, brow_half=(0.27, 0.04, 0.06), brow_lift=-0.05, arch=0.72, chin=0.95, front_round=0.62, pupil=0.28,
              lid_rest=(0.0, 0.26), brow_tilt=-6.0, brow_cock=(10.0, 0.10), brow_cock_side="R",
              rest_smile=(0.7, 0.1), rest_gape=6, palate_lip="gum", gape=65, eye_aspect=1.30, eye_round=0.62,
              eye_slant=12.0, sparkle=1, iris_ring=0.72, gaze=(0.4, 0.05), brow_curve=0.13, brow_end=0.20,
              brow_taper=0.6, deep_mouth=DEEP,
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HEAD_END = -2.95  # body faces in front of this are "head": fewer stamps
COLLAR = (-2.95, -2.35)  # y range of the collar: one ring of plates round the gills


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    p = "belly" if kind == "bottom" else "body" if kind == "top" else body.ROUND_SEGMENT_PARTS[k]
    # Over the back and sides, stopping at the belly. All the way round, from underneath a pale tube with a dark ring near
    # its round end could be misread (the user, 2026-11-06: "fix the flagged sharks and remaining risks").
    if COLLAR[0] < y < COLLAR[1] and p != "belly":
        return "collar"
    upper = kind == "top" or (kind == "side" and k <= 1)  # the back, seen from above and behind
    if p == "body" and y < HEAD_END:
        return "head_top" if upper else "head"
    if p == "body" and upper:
        return "back"
    return p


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


# Tiny fins, all pushed far back but the pectorals (user, 2026-10-31: "the fins
# shape is differently exaggerated or lessed or curved or positioned between all
# sharks too"; studkit.shark.curved_fin): stubby paddle pectorals, two little
# rounded dorsals near the tail, and a short paddle of a tail with nearly equal
# lobes, flicked up. No anal fin, as on the real species.
PECTORAL = curved_fin(_side(-2.24, _low(-2.24, 0.42)), _side(-1.86, _low(-1.86, 0.40)),
                      (BODY.surface_x(-1.86, _low(-1.86, 0.40)) + 0.34, -1.74, _low(-1.80, 0.12)), n=4, bow=0.12,
                      hollow=-0.30, tip_chord=0.16, thick=(0.15, 0.05))  # left fin (+X), mirrored for the right
PELVIC = curved_fin(_side(1.08, _low(1.08, 0.08)), _side(1.40, _low(1.40, 0.08)),
                    (BODY.surface_x(1.40, _low(1.40, 0.08)) + 0.22, 1.48, _low(1.40, -0.16)), n=3, bow=0.08,
                    hollow=-0.20, tip_chord=0.10, thick=(0.10, 0.04))  # left fin (+X): tiny
DORSAL = curved_fin(_top(1.34), _top(1.80), (0, 1.80, BODY.top_z(1.56) + 0.42), n=4, bow=0.10, hollow=-0.12,
                    tip_chord=0.12, thick=(0.15, 0.05))  # two little dorsals near the tail
DORSAL2 = curved_fin(_top(2.10), _top(2.46), (0, 2.46, BODY.top_z(2.28) + 0.34), n=4, bow=0.10, hollow=-0.12,
                     tip_chord=0.10, thick=(0.13, 0.05))
# A short paddle, both lobes nearly equal and rounded at the ends, cocked up
# with the tail stock. The roots overlap the tail's end, so the fork shows no notch.
CAUDAL_UPPER = curved_fin(_top(2.56, 0.03), (0, 3.06, _mid(3.06)), (0, 3.60, _mid(3.06) + 0.96), bow=0.10,
                          hollow=-0.30, tip_chord=0.28, thick=(0.15, 0.05))
CAUDAL_LOWER = curved_fin(_under(2.70, 0.03), (0, 3.08, _mid(3.08)), (0, 3.70, _mid(3.08) - 0.72), bow=0.10,
                          hollow=-0.30, tip_chord=0.26, thick=(0.14, 0.05))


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

    def lobe(bone):
        def w(p, sp):
            if sp < 0.2:
                return {"Tail": 1.0}
            return W.mix(({"Tail": 1.0}, 1.0 - W.ramp(sp, 0.2, 0.6)), ({bone: 1.0}, W.ramp(sp, 0.2, 0.6)))
        return w

    geo.fin(mb, CAUDAL_UPPER, lobe("TailUpper"), hint=(1, 0, 0), tip_s=0.70, root_cap=True, name="caudal")
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.70, root_cap=True, name="caudal")


def build(mb):
    # The cookie cutter: a saw of big, broad triangles along the lower jaw,
    # edge to edge, under tiny upper teeth (v9). Eight upper teeth space the
    # rows so the seven lower ones can be as broad as they're tall (teeth()
    # caps a tooth's width at the upper row's spacing); they stand on the
    # trough's rim, leaning a little into the mouth (hook), and show in the
    # resting slot: a grin with its lips parted on the saw. The old underbite
    # jutted thin spikes out of the jaw's lip, which in a big bite stuck out
    # sideways from the jaw.
    # v14: an even bigger saw. Six upper places, so five lower blades, each as wide as its place in the row
    # (edge to edge: one fused band) and half again as tall as before, solid and thick at the root. The upper
    # row is tiny hooked teeth, four little points in each place (cusps).
    SHARK.build_head(mb, part, upper=(0.40, 0.09), lower=(0.29, 0.33), bite="grin", count=6, shrink=0.2,
                      upper_style=dict(form="blade", thick=0.6, cusps=4, cusp_heights=[1.0, 0.85, 1.0, 0.85], hook=25),
                      lower_style=dict(form="blade", thick=0.45, hook=14))
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five tiny slits.
    SHARK.gills(mb, (-2.84, -2.75, -2.66, -2.57, -2.48), z=0.0, length=0.28,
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
    fin_bone("Dorsal", DORSAL, "Spine3"),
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
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (0, 0, -6)}, swing(18, False)),
            focus=(0, -0.8, 0.0), camera=dict(distance=11.0, height=0.6), phone_px=(96, 48))
# The gameplay camera follows behind the player's own shark: the collar has to
# read from here.
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=(0, 0.0, 0.3),
              camera=dict(distance=10.0, height=3.2))
EXPRESSIONS = SHARK.expressions(focus=(0, -3.3, 0.2), camera=dict(distance=4.6, height=0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=(0, -3.4, 0.0),
         camera=dict(distance=5.4, height=0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=(0, -3.0, 0.0),
         camera=dict(distance=6.4, height=0.6)),
    dict(label="BITE", pose={"Root": (-10, 0, 30), "Jaw": (GAPE, 0, 0)}, focus=(0, -3.3, -0.3),
         camera=dict(distance=5.4, height=0.8)),
    # The deep mouth, wide open (studkit.shark, deep_mouth). Its mouth is short for its round head, so the pilots'
    # framing for its length cut the open jaw off: further out, and lower.
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=(0, -3.37, -0.48),
         camera=dict(distance=6.8, height=0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=(0, -3.37, -0.48),
         camera=dict(distance=6.8, height=0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=(0, -3.20, -0.42),
         camera=dict(distance=7.0, height=0.15)),
    dict(label="COLLAR FROM ABOVE", pose={"Root": (0, 0, 180)}, focus=(0, -2.6, 0.5),
         camera=dict(distance=4.0, height=4.0)),
    dict(label="FLANK", pose={"Root": (0, 0, 90)}, focus=(0, -0.4, 0.0), camera=dict(distance=6.6, height=0.5)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=lift((0, 2.6, 0.2), RISE),
         camera=dict(distance=7.0, height=0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, -0.1, 0.0),
         camera=dict(distance=13.5, height=0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark', 'seed': FIXED_SEED}
