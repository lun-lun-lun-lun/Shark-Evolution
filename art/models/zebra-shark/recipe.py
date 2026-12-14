"""Zebra shark: a Small (S) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own. Drawn at the template's scale and built at
2.12 times it (S), on shared stud tiles.

The real zebra shark (Stegostoma tigrinum) is a carpet shark with ridges along
its back and flanks, a short, broad snout with small barbels, and a tail fin
that's a long ribbon nearly half its length. The pups are dark brown with
yellow stripes, hence the name, and the adults turn spotted. The design takes
the pup, following reports/Shark character design appeal.md:
- Signature: yellow stripes across a dark chocolate body, from behind the
  head to the tip of the tail, so they read from every side.
- Outline (v6, pushed past the real shark): a long, gentle S, the back
  arched over the trunk and the tail sagging, then lifting at its end. The
  tail is a tall, flat ribbon nearly as long as the body, with a long, low
  web of a tail fin under it, and the ridges down the back and along each
  upper flank stand taller (the profile has them built in).
- Round paddles of pectorals spread wide and flat. Toned down: small,
  rounded dorsals, pelvics and anal. Two short barbels, turquoise eyes, and
  brows the colour of the stripes so they read on a dark head.
- Eyes and brows (v7): long almond eyes half closed by level lids top and
  bottom, drooping a little at the back, a turquoise iris ringed pale round a
  medium pupil with one soft glint, and long, thin, tapering brows set low
  and level over them: serene.
- Mouth (v9): a clean deep mouth, as befits a calm shark: no gum ridge and no
  spare rows, but a trough of a lower jaw, fleshy corners and a ridged throat
  into black, with its small, hidden pegs.
- v14 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): the giant tail and the
  ridges. The tail is a quarter longer on a trunk a little shorter, so it is
  longer than the rest of the shark; the three ridges stand nearly twice as
  tall (0.22, from 0.12) on a trunk that humps up and widens behind the
  head; and the head is small and blunt, with a rounder snout. The small
  mouth is smaller: its corner is a station further forward, so it is a
  short slot under the front of the snout, half as long, shut on its teeth,
  and the few little teeth it shows when it opens are solid.

Size (proposed): 18.3 studs. Axes: the shark faces -Y, +Z is up, and its left
side is +X.
"""
from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, station

NAME = "zebra-shark"
OBJECT_NAME = "ZebraShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Yogi (chill): serene half-closed almond eyes under long, level brows, a faint smile, its "
               "mouth resting slightly open")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 89
SCALE = 2.122002  # S, its biggest size: two steps of 1.2 x 3.2^(1/6) above the lemon shark's (user, 2026-10-31)
TILE = 1.2  # shared stud tile size in built studs

PALETTE = {
    "body": (74, 58, 48),        # dark chocolate brown, like the pups
    "back": (66, 52, 44),
    "ridge": (84, 66, 54),
    "head": (74, 58, 48),
    "stripe": (240, 224, 164),   # the signature: narrow cream-yellow stripes
    "belly": (234, 216, 182),
    "jaw": (228, 210, 178),
    "gills": (74, 58, 48),
    "fin": (66, 52, 44),
    "fin_tip": (66, 52, 44),
    "barbel": (96, 76, 60),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (22, 168, 148),  # turquoise, greener than the blacktip's cyan
    "eye_ring": (170, 236, 220), # a pale mint ring round the pupil: a calm, lit eye
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),
    "brow": (220, 200, 140),     # stripe-coloured, so the brows read on a dark head
    "lid": (74, 58, 48),
    "lash": (36, 28, 24),
    "gum": (150, 56, 76),
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow",
                 "lid", "lash", "mouth", "tongue", "barbel", "gum", "gullet"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "ridge", "head", "stripe", "belly", "jaw", "fin", "fin_tip"],
                  variants=3, seed=SEED, ngons=True)

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.65, 0.95)  # studs show less on a dark body
_FAINT = (0.35, 0.60)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "ridge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "head": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "stripe": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

RIDGE = 0.22  # how far the ridges stand out, at the drawing's scale (v5: 0.08; v6: 0.12)

# The Yogi, pushed past the real shark (style.md, "Silhouettes"): the trunk is
# a little shorter and the tail much longer, so the tail and its ribbon run
# nearly as long as the body; the ridges stand taller; the tail narrows into a
# tall, flat ribbon; and the whole shark lies in a long, gentle S, the back
# arched over the trunk and the tail sloping down to lie flat at its end,
# serene and in no hurry.
# v14: the trunk a little shorter again and the tail a quarter longer, so the tail is longer than the rest of
# the shark (1.58 keeps each tail gap just under a stud tile, so every stripe is still one whole gap).
TRUNK = (-2.55, 1.00, 0.86, 1.58)  # behind y=-2.55, lengths times 0.86 to y=1.00, then times 1.58


def stretch(y):
    """Where a point of the v5 shark lies on the v6 one."""
    a, b, k1, k2 = TRUNK
    if y <= a:
        return y
    if y <= b:
        return a + (y - a) * k1
    return a + (b - a) * k1 + (y - b) * k2


def unstretch(y):
    a, b, k1, k2 = TRUNK
    if y <= a:
        return y
    yb = a + (b - a) * k1
    return a + (y - a) / k1 if y <= yb else b + (y - yb) / k2


def ridge_at(y):
    """Ridges rise behind the head and fade out along the tail."""
    y = unstretch(y)
    return RIDGE * max(0.0, min(1.0, (y + 3.2) / 0.6, (2.6 - y) / 1.2))


def ridged_profile(st):
    """A round body with three ridges: one down the middle of the back and one
    along each upper flank. Segments top to bottom: ridge, back, back, ridge,
    ridge, body, body, belly, belly, belly."""
    w, h, zc, r = st["w"], st["h"], st["zc"], ridge_at(st["y"])
    return [
        (0.06 * w, zc + h + r),       # the back ridge's crest
        (0.20 * w, zc + h),
        (0.56 * w, zc + 0.90 * h),
        (0.78 * w, zc + 0.66 * h),
        (0.86 * w + r, zc + 0.56 * h),  # the flank ridge's crest
        (0.94 * w, zc + 0.40 * h),
        (w, zc + 0.10 * h),
        (w, zc + max(-0.45, min(0.06, st.get("line", -0.20))) * h),  # the colour line's wave (belly_line)
        (0.88 * w, zc - 0.56 * h),
        (0.62 * w, zc - 0.86 * h),
        (0.30 * w, zc - h),
    ]


SEGMENT_PARTS = ("ridge", "back", "back", "ridge", "ridge", "body", "body", "belly", "belly", "belly")

# (y, half width, top, bottom), at the drawing's scale: the v5 shape, a short,
# broad snout, a body even all the way, and a thin tail for the ribbon to hang
# from. Even gaps behind the head make even stripes.
_REAL = [
    # v14: a small, blunt head: the snout rounder at its tip and the head a little narrower, under a trunk that
    # humps up and widens behind it.
    station(-3.93, 0.30, 0.13, -0.13),  # snout tip
    station(-3.82, 0.45, 0.23, -0.21),
    station(-3.62, 0.54, 0.31, -0.28),  # front of the mouth
    station(-3.40, 0.61, 0.38, -0.34),  # mouth corner (v14: it was at -3.16): a mouth half as long
    station(-3.16, 0.66, 0.44, -0.38),
    station(-2.90, 0.71, 0.50, -0.42),
    *[station(-2.55 + 0.35 * k, w, t, b) for k, (w, t, b) in enumerate([
        (0.79, 0.56, -0.45), (0.80, 0.60, -0.47), (0.80, 0.63, -0.48), (0.79, 0.65, -0.48),
        (0.77, 0.66, -0.48), (0.74, 0.65, -0.46), (0.70, 0.63, -0.44), (0.65, 0.60, -0.41),
        (0.58, 0.55, -0.37), (0.50, 0.49, -0.33), (0.41, 0.43, -0.28), (0.33, 0.37, -0.23),
        (0.27, 0.32, -0.18), (0.22, 0.28, -0.14), (0.18, 0.26, -0.11), (0.15, 0.24, -0.08),
        (0.12, 0.22, -0.06), (0.09, 0.21, -0.04)])],
    station(3.85, 0.05, 0.20, -0.01),
    station(4.00, 0.02, 0.19, 0.02),
]
FLAT = curve([(0.2, 1.0), (1.6, 0.80), (3.2, 0.66)])  # the tail narrows into a flat ribbon (by v5 y)
_LONG = [dict(st, y=stretch(st["y"]), w=st["w"] * FLAT(st["y"])) for st in _REAL]
RISE = curve([(-3.95, 0.0), (-2.70, 0.03), (stretch(-1.05), 0.24), (stretch(0.73), 0.05), (stretch(2.37), -0.34),
              (stretch(3.23), -0.42), (stretch(4.00), -0.24)])
STATIONS = bend(sculpt(_LONG, [("top", -1.30, 1.50, 0.17), ("width", -1.30, 1.50, 0.08),
                               ("bottom", -1.20, 1.40, 0.05)]), RISE)
MOUTH = lift([(-3.62, -0.14), (-3.40, -0.17), (-3.26, -0.13)], RISE)
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "Currently a lot of them look like they just have flaps
# especially for the lower jaw on big bites"): the yogi is calm, not a menace,
# so its mouth is clean, with no gum ridge and no spare rows ("doesnt need to
# have gums or thick gums for all sharks"), but it gets the same trough of a
# lower jaw, fleshy corners and ridged throat as the hunters. Its throat runs
# into black (DEEP_PARTS), and its tongue is the mouth's red.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and dropped
# they left holes beside the jaw at rest: side_walls paints each wall's
# inner half, which shows only inside the open mouth, as the throat, and
# its outer half, the skin closing the jaw's seam at rest, stays skin.
DEEP = dict(gums="none", side_walls="gullet",
            parts=dict(tongue="mouth", lining="gullet", arch="bag", throat="gullet", gullet="gullet"))
# The blink lids wait hidden in the head behind the eyes (lid_park). With the
# mouth open wide they poked down through its roof like two brown fangs, so
# they wait higher (lid_shift, drawn studs: inward, back, up) and close as
# before.
LIDS = (0.0, 0.0, 0.1)
# Eyes (style.md, "Personality"): the Yogi's, serene. Long almond eyes half
# closed by level lids top and bottom and lowered in thought, medium pupils with
# one soft glint in a turquoise iris ringed pale, and long, thin, level brows
# that taper away, set low over the calm lids (turned on the skin, brow_turn, so
# they read level against the eye on a head that slopes under them).
SHARK = Shark(STATIONS, MOUTH, corner=-3.40, eye=(-3.10, 0.18 + RISE(-3.10), 0.19),
              joints=[stretch(y) for y in (-2.90, -1.40, -0.10, 1.10, 2.10, 3.00)], tail_end=stretch(3.70),
              half_fn=ridged_profile, brow_half=(0.25, 0.024, 0.06), brow_lift=0.03, brow_tilt=6.0,
              scale=SCALE, tile=TILE, arch=0.3, chin=0.75, pupil=0.36, gaze=(0.15, -0.2), lid_rest=(0.36, 0.24),
              rest_gape=5, gape=50, eye_aspect=1.35, eye_round=0.45, eye_slant=-6.0, sparkle=1, iris_ring=0.78,
              brow_curve=0.06, brow_taper=0.45, brow_turn=10.0, deep_mouth=DEEP, lid_shift=LIDS,
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
TAIL_END = STATIONS[-1]["y"]


def _on_head(p, *_):
    """A head part's weights: it rides whichever jaw carries the skin under it (studkit.shark.Shark.jaw_mix)."""
    return SHARK.jaw_mix({"Head": 1.0}, p)
HEAD_END = -2.95
GILLS = (-2.92, stretch(-2.30))  # the plates under the five gill stamps, kept off the shared tiles
# A narrow stripe in every third station gap behind the head: equal bands of
# yellow and brown read as a bee, not a zebra.
STRIPE_FROM, STRIPE_STEP = -2.55, 1.05


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if kind == "bottom" or (kind == "side" and k >= 7):
        return "belly"
    if kind == "side" and GILLS[0] < y < GILLS[1] and k in (5, 6):
        return "gills"
    u = unstretch(y)  # the stripes keep their v5 count and spacing along the stretched body
    if u > STRIPE_FROM and (u - STRIPE_FROM) % STRIPE_STEP < STRIPE_STEP / 3:
        return "stripe"
    if y < HEAD_END:
        return "head"
    return "ridge" if kind == "top" else SEGMENT_PARTS[k]


def _barbels(mb):
    for s in (1, -1):
        geo.limb(mb, lift([(0.14 * s, -3.84, -0.10), (0.18 * s, -3.76, -0.30)], RISE), (0.032, 0.020), _on_head,
                 "barbel", name="barbel")


def _flank(y, f, inset=0.04):
    """A point on the left flank (+X) at y, f of the way from the body's centre
    line to its top (f > 0) or bottom (f < 0), set into the skin."""
    p = BODY.params_at(y)
    z = p["zc"] + f * p["h"]
    return (BODY.surface_x(y, z) - inset, y, z)


def _top(y, inset=0.06):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


def _zc(y):
    return BODY.params_at(y)["zc"]


# The Yogi's fins: round paddles of pectorals spread wide and flat, small
# rounded dorsals, pelvics and anal (toned down), and the ribbon pushed: a
# long, low web under the tail, its free edge bulging, nearly half the shark.
PECTORAL = curved_fin(_flank(-2.42, -0.50), _flank(-1.52, -0.58), (2.06, -1.70, _zc(-2.0) - 0.62), bow=0.12,
                      hollow=-0.28, tip_chord=0.40, thick=(0.17, 0.05))  # left (+X): a broad round paddle
DORSAL = curved_fin(_top(stretch(-0.66)), _top(stretch(0.06)),
                    (0, stretch(-0.20), BODY.top_z(stretch(-0.30)) + 0.46), n=4, bow=0.08, hollow=-0.10,
                    tip_chord=0.16, thick=(0.16, 0.05))  # small and rounded
DORSAL2 = curved_fin(_top(stretch(0.50), 0.05), _top(stretch(0.94), 0.05),
                     (0, stretch(0.76), BODY.top_z(stretch(0.72)) + 0.30), n=3, bow=0.06, hollow=-0.08,
                     tip_chord=0.12, thick=(0.13, 0.04))  # smaller still
PELVIC = curved_fin(_flank(stretch(-0.10), -0.64), _flank(stretch(0.40), -0.64),
                    (0.64, stretch(0.36), BODY.bottom_z(stretch(0.30)) - 0.18), n=3, bow=0.08, hollow=-0.15,
                    tip_chord=0.12, thick=(0.10, 0.04))  # left fin (+X), a small round paddle
ANAL = curved_fin(_under(stretch(0.62), 0.03), _under(stretch(0.98), 0.03),
                  (0, stretch(0.90), BODY.bottom_z(stretch(0.80)) - 0.20), n=3, bow=0.06, hollow=-0.10,
                  tip_chord=0.08, thick=(0.10, 0.04))
# The ribbon runs from front to back: its root is its front end under the
# tail, its tip the tail's end, its leading edge along the tail's underside
# and its trailing edge the free edge, bulging down like the real fin's web.
RIBBON = curved_fin(_under(stretch(1.10), 0.06), (0, stretch(1.22), BODY.bottom_z(stretch(1.10)) - 0.16),
                    (0, TAIL_END - 0.02, _zc(TAIL_END) - 0.02), n=7, bow=0.03, hollow=-0.14, tip_chord=0.26,
                    thick=(0.12, 0.05), arc=(0.0, 0.0, -0.24))  # arced down with the tail's sag
TIP_FOLD = curved_fin(_top(stretch(3.05), 0.04), (0, stretch(3.14), BODY.top_z(stretch(3.05)) + 0.06),
                      (0, TAIL_END + 0.10, _zc(TAIL_END) + 0.02), n=3, bow=0.04, hollow=-0.25, tip_chord=0.12,
                      thick=(0.08, 0.04))  # a low fold over the end of the tail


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

    def ribbon(p, sp):
        # The ribbon follows the tail along its length, and toward the tip
        # its free edge also rides the TailLower bone.
        w = SHARK.weights(p)
        r = W.ramp(p[1], stretch(2.6), stretch(3.6)) * W.ramp(BODY.bottom_z(p[1]) - p[2], 0.05, 0.30)
        return W.mix((w, 1.0 - r), ({"TailLower": 1.0}, r))

    geo.fin(mb, RIBBON, ribbon, parts=("fin", "fin"), hint=(1, 0, 0), root_cap=True, name="caudal",
            tile=t, cut_edges=True)
    geo.fin(mb, TIP_FOLD, lambda p, sp: {"TailUpper": 1.0} if sp > 0.4 else {"Tail": 1.0}, hint=(1, 0, 0),
            tip_s=1.1, root_cap=True, name="caudal", tile=t, cut_edges=True)


def build(mb):
    # v14: the small mouth stays small and shut on its teeth; the little teeth it shows when it opens are solid
    # (blades, thick at the root).
    T = dict(form="blade", thick=0.5)
    SHARK.build_head(mb, part, upper=(0.07, 0.09), lower=(0.07, 0.10), bite="closed", upper_style=dict(T),
                     lower_style=dict(T))
    _barbels(mb)
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five small slits, the last three over the pectoral fin.
    # (a little higher than the colour line's dip behind the head, so the
    # first slit stays on its gill plate and off the tiled belly)
    ys = [stretch(y) for y in (-2.84, -2.74, -2.64, -2.54, -2.45)]
    # v14: the back slits drop less (0.04; 0.08 before), since the colour line rides higher under the last one now
    # that the trunk is shorter, and a slit that crosses it has no gill plate to be stamped on.
    SHARK.gills(mb, ys, z=0.03 + RISE(ys[2]), length=0.24, sizes=(0.8, 0.85, 0.85, 0.8, 0.7), lean=6, flap=0.016,
                drop=0.04)
    SHARK.finish(mb)


# ---------------------------------------------------------------- rig

BONES = SHARK.bones([
    fin_bone("TailUpper", TIP_FOLD, "Tail"),
    fin_bone("TailLower", RIBBON, "Tail", (0.55, 1.0)),
    fin_bone("PectoralL", PECTORAL, "Chest", (0.0, 0.5)),
    fin_bone("PectoralL2", PECTORAL, "PectoralL", (0.5, 1.0)),
    fin_bone("PectoralR", mirror(PECTORAL, -1), "Chest", (0.0, 0.5)),
    fin_bone("PectoralR2", mirror(PECTORAL, -1), "PectoralR", (0.5, 1.0)),
    fin_bone("Dorsal", DORSAL, "Spine1"),
    fin_bone("Dorsal2", DORSAL2, "Spine1"),
])

# ---------------------------------------------------------------- sheets

swing, at, cam = SHARK.swing, SHARK.at, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)

CAMERA = dict(distance=22.0 * SCALE, height=1.0 * SCALE, target=at(0, 0.7, 0.0), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=18.0 * SCALE, height=0.8 * SCALE, target=at(0, 0.9, 0.0))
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
            focus=at(0, 0.2, 0.0), camera=cam(12.8, 1.2), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, 0.6, 0.1), camera=cam(11.4, 3.2))
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.1, 0.15), camera=cam(4.2, 0.5))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.4, 0.0), camera=cam(4.8, 0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -3.0, 0.0),
         camera=cam(5.6, 0.8)),
    # The deep mouth, wide open (studkit.shark, deep_mouth).
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -3.41, -0.06),
         camera=cam(4.2, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -3.41, -0.06),
         camera=cam(4.6, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -2.96, -0.09),
         camera=cam(4.4, 0.15)),
    dict(label="RIDGES", pose={"Root": (0, 0, 160)}, focus=at(*lift((0, -1.2, 0.5), RISE)), camera=cam(4.6, 2.6)),
    dict(label="FLANK", pose={"Root": (0, 0, 90)}, focus=at(*lift((0, -0.6, 0.1), RISE)), camera=cam(6.6, 0.6)),
    dict(label="RIBBON TAIL", pose={"Root": (0, 0, 90)}, focus=at(0, 3.0, -0.6), camera=cam(8.8, 0.5)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 3.4, -0.4), camera=cam(8.2, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.7, 0.0), camera=cam(14.6, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark'}
