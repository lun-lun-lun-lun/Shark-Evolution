"""Frilled shark: a Medium (M) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own, drawn at the template's size and built at
3.09 times it, on shared stud tiles.

The frilled shark (Chlamydoselachus anguineus) is a deep-sea "living fossil"
that looks like an eel. It has a long, slim body, a broad, flat, snake-like
head with its mouth right at the front, rows of small, many-pointed teeth,
and six pairs of frilly gill slits; the first pair meets across the throat
like a collar. Its small fins sit far back, with one dorsal, and its tail
ends in a long, low fin. It's a dark chocolate brown. The design pushes those,
following reports/Shark character design appeal.md (the juvenile band):
- Signature: the frills. A rosy collar rings the neck, with six frilled
  ridges standing out of it down each side; the first wraps under the throat.
- Outline (v5, an exaggerated phantom): pushed are an eel's body lying in a
  serpentine S, a broad snake's head, widest at its back over a narrower
  neck, and every fin but the pectorals crowded back near the tail round a
  long, low tail fin that closes in one spear point. Toned down: tiny
  pectoral paddles and one small dorsal. The mako is a missile, the bull
  shark a humped brawler, the goblin a blade of a snout, the nurse shark a
  slumped bean-bag, and the blue shark a glider.
- Dark chocolate, with a rosy collar and big, pale eyes from the deep.
- Eyes (v6, "eyes changed per shark", user 2026-10-31): big, calm eyes with
  level lids top and bottom, a pale ghostly mint iris round a white ring and a
  small pupil, one glint, and no brows: eerie, not evil, so the whites stay.
- Mouth (v8): a deep mouth with light gums, a thin pink line and one spare row
  behind each front row, a trough of a lower jaw, fleshy corners and a ridged
  throat into black; tridents hooked back into the mouth, three rows of them
  standing inside the lower jaw.
- v13 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): the head half as long again,
  a long flat snake's jaw with the mouth at its very front and its corner
  back behind the eye, the mouth twice as long as it was and opening 85
  degrees; 50 tridents (they were 70 bristles), each nearly twice as wide,
  every point a solid blade, in three rows along the lower jaw; taller frills
  flaring further back; and the tail behind the fins drawn a third longer, an
  eel's ribbon.

Size (proposed): 3.09 times the lemon shark's drawing. Axes: the shark faces
-Y, +Z is up, and its left side is +X.
"""
from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, station

NAME = "frilled-shark"
OBJECT_NAME = "FrilledShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Phantom (sage): calm, browless and eerie, big level-lidded eyes with pale, ghostly irises and "
               "small pupils, a half-smile parted on rows of trident teeth")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 199
SCALE = 3.09114  # M: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
TILE = 1.2  # shared stud tile size in built studs

PALETTE = {
    "body": (96, 80, 74),        # dark chocolate
    "back": (82, 68, 64),
    "head": (96, 80, 74),
    "ledge": (86, 72, 66),
    "belly": (150, 128, 118),
    "jaw": (146, 124, 114),
    "collar": (178, 92, 100),    # the signature: a rosy, frilled collar
    "frill": (226, 128, 134),
    "gills": (96, 80, 74),
    "fin": (90, 74, 68),
    "fin_tip": (90, 74, 68),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (128, 220, 186), # a pale, ghostly mint
    "eye_ring": (236, 250, 244), # a white ring round the small pupil: a ghost's lantern
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),
    "brow": (150, 128, 118),     # lighter than its head, or it vanishes
    "lid": (96, 80, 74),
    "lash": (60, 48, 44),
    "gum": (190, 118, 126),      # a thin line of dull flesh-pink gum (light gums)
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow",
                 "lid", "lash", "mouth", "tongue", "frill", "gum", "gullet"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "ledge", "belly", "jaw", "collar", "fin", "fin_tip"],
                  variants=3, seed=SEED, ngons=True)

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.65, 0.95)  # studs show less on a dark body
_FAINT = (0.40, 0.65)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "head": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "ledge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "collar": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: a broad, flat, snake-
# like head and a long, thin, round body.
_REAL = [
    station(-4.40, 0.27, 0.07, -0.08),  # a broad, flat, rounded snout, like a snake's: the head half as long again
    station(-4.30, 0.37, 0.12, -0.15),
    station(-4.14, 0.43, 0.17, -0.21),  # front of the mouth: right at the front
    station(-3.80, 0.46, 0.21, -0.25),
    station(-3.46, 0.48, 0.24, -0.26),
    station(-3.14, 0.48, 0.26, -0.25),  # mouth corner: a snake's jaw, back behind the eye
    station(-2.86, 0.45, 0.28, -0.24),
    station(-2.50, 0.40, 0.30, -0.25),  # the frilled neck
    station(-2.10, 0.38, 0.32, -0.26),
    station(-1.50, 0.37, 0.33, -0.27),
    station(-0.80, 0.36, 0.33, -0.27),
    station(-0.10, 0.35, 0.32, -0.27),
    station(0.60, 0.33, 0.31, -0.26),
    station(1.30, 0.30, 0.29, -0.24),
    station(1.95, 0.25, 0.26, -0.21),
    station(2.50, 0.20, 0.22, -0.17),
    station(3.00, 0.15, 0.18, -0.12),
    station(3.40, 0.10, 0.15, -0.08),
    # The tail runs on into the long, low tail fin and tapers out inside it.
    station(3.70, 0.06, 0.12, -0.04),
    station(3.90, 0.03, 0.10, -0.02),
]


def _far(y, start=2.5, k=1.35):
    """The tail drawn longer: everything behind `start` is stretched, an eel's ribbon of a tail."""
    return y if y <= start else start + (y - start) * k


def _widen(stations, y, reach, k):
    """Widen (k > 0) or narrow (k < 0) the body by up to k of its width around y."""
    out = []
    for st in stations:
        t = max(0.0, 1.0 - abs(st["y"] - y) / reach)
        out.append(dict(st, w=st["w"] * (1.0 + k * t * t * (3.0 - 2.0 * t))))
    return out


# The phantom, pushed past the real shark: an eel lying in a serpentine S, and
# a broad snake's head, widest at its back over a narrower neck. The rise is 0
# over the head, so the face is as it was; the frills are built from the
# body's own sections, so they ride the bend.
RISE = curve([(-3.0, 0.0), (-1.9, 0.20), (-0.3, -0.16), (1.4, 0.14), (_far(2.9), -0.08), (_far(3.9), 0.02)])
# The tail runs on as a thin taper inside the tail fin, so both halves of the
# fin close on its tip in one spear point, with no fork between them.
_TIP = [station(4.03, 0.022, 0.085, -0.012), station(4.16, 0.010, 0.065, 0.005)]
STATIONS = bend(_widen(_widen([dict(st, y=_far(st["y"])) for st in _REAL + _TIP], -3.25, 0.75, 0.20),
                       -2.45, 0.45, -0.10), RISE)
MOUTH = [(-4.14, -0.04), (-3.80, -0.07), (-3.46, -0.07), (-3.14, -0.04), (-2.98, -0.02)]
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal and menacing"): the lower jaw a trough, fleshy
# corners, and a ridged throat into black. Light gums, a thin pink line and one
# spare row folded behind each front row: the phantom is eerie, not a villain,
# so it gets less than the hunters' thick Jaws gums ("doesnt need to have gums
# or thick gums for all sharks"). Painted darker the deeper it goes
# (DEEP_PARTS), red at the lips, then dark, then black.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and nothing
# opens where they were: side_walls=False leaves them out.
DEEP = dict(gums="light", side_walls=False, throat=0.5,
            parts=dict(palate=("bag", "gullet"), gum_in=("mouth", "bag"), ridge=("mouth", "bag"),
                       wall=("mouth", "bag", "gullet"), floor=("bag", "gullet"), tongue="bag", lining="gullet",
                       arch="bag", throat="gullet", gullet="gullet", fold="gum"))
# The blink lids wait hidden in the head behind the eyes (lid_park), but the
# big eyes stand taller than the snake's head, and parked straight behind them
# the lids hung in the mouth like two brown blocks, at rest and wide open
# alike. They wait further in, back and up, where the head is deepest
# (lid_shift, drawn studs: inward, back, up), and close as before; a tip still
# shows deep in the throat and behind the eye in some big-bite views.
LIDS = (0.15, 0.74, 0.25)
SHARK = Shark(STATIONS, MOUTH, corner=-3.14, eye=(-3.56, 0.12, 0.196),
              joints=[-2.95, -1.80, -0.50, 0.80, 2.00, _far(3.00)], tail_end=_far(3.70), eye_turn=(-0.10, 0.12),
              brow_half=(0.17, 0.035, 0.05), brow_lift=-0.11, brow_tilt=0.0,
              scale=SCALE, tile=TILE, arch=0.2, chin=0.92, iris=0.62, pupil=0.26, iris_ring=0.60,
              lid_rest=(0.24, 0.16), lid_tilt=(0.0, 0.0), eye_aspect=1.12, eye_round=0.45, sparkle=1, rest_gape=5,
              palate_lip="gum", gape=85, deep_mouth=DEEP, lid_shift=LIDS, slot_close=0.2, hinge=(0.5, 0.5, 0.5),
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
# brow_lift: the head is lower than its big eyes, so the brows come down onto it, or they float.
HEAD_END = -3.00
COLLAR = (-3.05, -2.30)  # the rosy collar under the frills
FRILL_YS = (-2.98, -2.86, -2.74, -2.62, -2.50, -2.38)  # six gill frills; the first meets under the throat


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if COLLAR[0] < y < COLLAR[1] and (kind == "bottom" or k >= 2):
        return "collar"
    if kind == "bottom" or k >= 5:
        return "belly"
    if k == 4:
        return "ledge"
    if kind == "top" or k <= 1:
        return "head" if y < HEAD_END else "back"
    return "head" if y < HEAD_END else "body"


def _sheet(mb, inner, outer, part):
    """A two-sided strip between two rows of points: a frill is thin."""
    vi = [mb.vert(p, SHARK.weights(p)) for p in inner]
    vo = [mb.vert(p, SHARK.weights(p)) for p in outer]
    for a in range(len(inner) - 1):
        quad = [vi[a], vi[a + 1], vo[a + 1], vo[a]]
        n = geo.newell([inner[a], inner[a + 1], outer[a + 1], outer[a]])
        mb.face(quad, part, outward=n)
        mb.face(quad, part, outward=geo.mul(n, -1.0))


def _frills(mb):
    """The signature: six frilled ridges stand out of the collar and flare
    back down each side of the neck; the first pair meets under the throat."""
    for k, y in enumerate(FRILL_YS):
        zc = BODY.params_at(y)["zc"]
        half = BODY.half(y)
        side = half[3:] if k == 0 else half[2:7]  # the first runs on round the throat
        runs = [[(x, z) for x, z in side] + [(-x, z) for x, z in reversed(side)]] if k == 0 else \
            [side, [(-x, z) for x, z in side]]
        lift = 0.16 - 0.010 * k
        for run in runs:
            inner, outer = [], []
            for x, z in run:
                n = geo.norm((x, 0.0, z - zc))
                inner.append((x * 0.98, y, zc + (z - zc) * 0.98))
                outer.append((x + n[0] * lift, y + 0.10, z + n[2] * lift))
            _sheet(mb, inner, outer, "frill")


def _side(y, z, inset=0.04):
    """A point on the left flank at (y, z), set into the skin."""
    return (BODY.surface_x(y, z) - inset, y, z)


def _top(y, inset=0.05):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


def _mid(y):
    return BODY.params_at(y)["zc"]


# An eel's fins (style.md, "Silhouettes"): tiny pectoral paddles, and every
# other fin pushed back near the tail, where they crowd round a long, low tail
# fin like a ribbon's end.
PECTORAL = curved_fin(_side(-2.22, _mid(-2.22) - 0.20), _side(-1.94, _mid(-1.94) - 0.22),
                      (0.64, -2.02, _mid(-2.02) - 0.34), n=3, bow=0.10, hollow=-0.20, tip_chord=0.12,
                      thick=(0.10, 0.04))  # left (+X): tiny paddles
PELVIC = curved_fin(_side(1.68, BODY.bottom_z(1.68) + 0.07), _side(2.18, BODY.bottom_z(2.18) + 0.07),
                    (0.56, 2.12, BODY.bottom_z(2.00) - 0.20), n=3, bow=0.08, hollow=-0.18, tip_chord=0.14,
                    thick=(0.10, 0.04))  # left fin (+X): low, far back
# Everything behind 2.5 is placed through _far, with the longer tail.
DORSAL = curved_fin(_top(_far(2.42)), _top(_far(2.92)), (0, _far(2.80), BODY.top_z(_far(2.70)) + 0.26), n=3,
                    bow=0.08, hollow=-0.12, tip_chord=0.10, thick=(0.10, 0.04))  # one small dorsal, far back
ANAL = curved_fin(_under(_far(2.26), 0.03), _under(_far(2.90), 0.03),
                  (0, _far(2.74), BODY.bottom_z(_far(2.60)) - 0.30), n=4, bow=0.08,
                  hollow=-0.16, tip_chord=0.16, thick=(0.11, 0.04))  # bigger than the dorsal, under it
_END = _far(4.14)  # where both halves of the tail fin close on the tail's tip
CAUDAL_UPPER = curved_fin(_top(_far(3.02), 0.03), (0, _END, _mid(_END)), (0, _far(3.64), RISE(_far(3.64)) + 0.34),
                          n=3, bow=0.06, hollow=0.04, tip_chord=0.14,
                          thick=(0.10, 0.05))  # a long, low fin over the tail
CAUDAL_LOWER = curved_fin(_under(_far(2.98), 0.05), (0, _END, _mid(_END)), (0, _far(3.30), RISE(_far(3.30)) - 0.48),
                          n=3, bow=0.06, hollow=0.04, tip_chord=0.22,
                          thick=(0.10, 0.05))  # and under it, deeper: one spear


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
    geo.fin(mb, ANAL, lambda p, sp: SHARK.weights(p), hint=(1, 0, 0), tip_s=0.65, name="anal", tile=t, cut_edges=True)

    def lobe(bone):
        def w(p, sp):
            if sp < 0.2:
                return {"Tail": 1.0}
            return W.mix(({"Tail": 1.0}, 1.0 - W.ramp(sp, 0.2, 0.6)), ({bone: 1.0}, W.ramp(sp, 0.2, 0.6)))
        return w

    geo.fin(mb, CAUDAL_UPPER, lobe("TailUpper"), hint=(1, 0, 0), tip_s=0.70, root_cap=True, name="caudal",
            tile=t, cut_edges=True)
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.70, root_cap=True, name="caudal",
            tile=t, cut_edges=True)


def build(mb):
    # Tridents in many rows, as a real frilled shark's: v8 (user, 2026-10-31:
    # "teeth shapes specifc to the shark") gives each tooth three slender,
    # nearly equal points hooked back into the mouth, and three rows of them
    # standing inside the lower jaw.
    # v13: each point a solid blade (TOOTH_STYLE form), the tridents nearly twice as wide so their three points
    # read, and far fewer of them: they were bristles.
    tridents = dict(cusps=3, cusp_heights=(0.72, 1.0, 0.72), hook=12, form="blade", thick=0.6,
                    profile=[(0.0, 0.9), (0.3, 1.0), (0.8, 0.9), (1.0, 0.6)])
    SHARK.build_head(mb, part, upper=(0.17, 0.16), lower=(0.17, 0.16), bite='grin', shrink=0.15, upper_style=tridents,
                      lower_style=tridents, lower_rows=3)
    SHARK.build_eyes(mb, brows=False)
    _frills(mb)
    _fins(mb)
    SHARK.finish(mb)


# ---------------------------------------------------------------- rig

BONES = SHARK.bones([
    fin_bone("TailUpper", CAUDAL_UPPER, "Tail"),
    fin_bone("TailLower", CAUDAL_LOWER, "Tail"),
    fin_bone("PectoralL", PECTORAL, "Chest", (0.0, 0.5)),
    fin_bone("PectoralL2", PECTORAL, "PectoralL", (0.5, 1.0)),
    fin_bone("PectoralR", mirror(PECTORAL, -1), "Chest", (0.0, 0.5)),
    fin_bone("PectoralR2", mirror(PECTORAL, -1), "PectoralR", (0.5, 1.0)),
    fin_bone("Dorsal", DORSAL, "Spine4"),
])

# ---------------------------------------------------------------- sheets

swing, at, cam = SHARK.swing, SHARK.at, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)


def here(y, z):
    """A focus point drawn on the v4 body, moved with the bend."""
    return at(*lift((0, y, z), RISE))
EEL = {"Chest": (0, 0, -10), "Spine1": (0, 0, 22), "Spine2": (0, 0, -24), "Spine3": (0, 0, 22), "Spine4": (0, 0, -18),
       "Tail": (0, 0, 14)}  # an S-bend, as an eel swims

CAMERA = dict(distance=23.0 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.0), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=16.5 * SCALE, height=0.8 * SCALE, target=at(0, 0, 0.0))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 90)}),
    ("TAIL LEFT", pose({"Root": (90, 0, 0)}, swing(60, True))),
    ("TAIL RIGHT", pose({"Root": (90, 0, 0)}, swing(60, False))),
    ("EEL SWIM", pose({"Root": (90, 0, 0)}, EEL)),
    ("PITCH", pose({"Root": (0, 0, 90), "Head": (-10, 0, 0)}, SHARK.pitch(40))),
    ("FRIENDLY", pose({"Root": (-6, 0, 28), "Jaw": (10, 0, 0)}, HAPPY)),
    ("ANGRY BITE", pose({"Root": (-10, 0, 28), "Jaw": (GAPE, 0, 0)}, ANGRY)),
    ("BIG BITE", pose({"Root": (-10, 0, 28)}, SHARK.chomp(), ANGRY)),  # both jaws: the upper swings up too
    ("FINS UP", pose({"Root": (-8, 0, 0)}, SHARK.fins_down(-28),
                     {"PectoralL2": (0, -18, 0), "PectoralR2": (0, 18, 0)})),
]
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (0, 0, -6), "Jaw": (10, 0, 0)}, swing(18, False)),
            focus=here(-0.7, 0.0), camera=cam(12.8, 1.4), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=here(-0.2, 0.1), camera=cam(11.4, 3.6))
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.7, 0.0), camera=cam(4.6, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.8, -0.05), camera=cam(5.0, 0.4)),
    dict(label="FRILLS 3/4", pose={"Root": (-6, 0, 50), "Jaw": (12, 0, 0)}, focus=at(0, -3.2, -0.05),
         camera=cam(5.8, 0.4)),
    dict(label="BITE", pose={"Root": (0, 0, 0), "Jaw": (GAPE, 0, 0)}, focus=at(0, -3.8, -0.35), camera=cam(5.8, 0.3)),
    # The deep mouth, wide open (studkit.shark, deep_mouth), framed for the broad snake's head.
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -3.6, -0.10),
         camera=cam(6.6, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -3.6, -0.10),
         camera=cam(6.8, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -3.40, -0.10),
         camera=cam(6.6, 0.15)),
    dict(label="FRILLS FROM BELOW", pose={"Root": (0, 0, 180)}, focus=here(-2.7, -0.2), camera=cam(3.0, -3.0)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=here(_far(3.1), 0.0), camera=cam(7.6, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=here(0.2, 0.0), camera=cam(15.6, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark', 'gills': 6, 'vertebrae': 22, 'rib_end': 0.7}
