"""Basking shark: an Extra Large (XL) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own. Drawn at the template's scale and built at
6.56 times it (XL: each tier is 1.2 x 3.2^(1/6), about 1.46, times the one
below; user, 2026-10-31), on shared stud tiles of 2.6 studs in 1 variant
(2.2 in 2 until the deep mouth, v10), small faces included. Its gill slits are whole tiled bands with flaps, so it
needs no built slits.

The real basking shark (Cetorhinus maximus) is the second-biggest fish: a
pointed, conical snout over an enormous mouth that it holds wide open to sieve
plankton, gill slits so huge they nearly ring its head, small eyes, a big
triangular dorsal, a crescent tail and a grey-brown back. The design pushes
those, following reports/Shark character design appeal.md (the adult band):
- Signature: the giant open mouth. The jaw runs far back, so it gapes wide
  (FEEDING opens both jaws into a round gape), and its hero shot shows it
  open. It's dark inside, floor included, so the gape reads as a cavern.
- Mouth (v10): a deep mouth with no teeth and clean lips, the filter
  feeder's: a tube runs back into a black gullet, its gill arches lined with
  pale combs of gill rakers (studkit's `rakers`) that show through its
  hanging-open lips even at rest, over a trough of a lower jaw, with fleshy
  corners.
- Five dark gill bands ringing the neck behind the head: its huge gill slits,
  as whole plates, reading from every side and from the follow camera.
- Outline, pushed (v7): a lazy droop, the body sinking behind the gills so
  the head floats up, gazing, and the tail hangs low; a pot belly swelling
  from mid-body under a flatter back; a big triangular dorsal whose top flops
  over to one side and wilts back; pectorals hanging down; and a thin, keeled
  tail stock before a near-even crescent. Toned down: the second dorsal, pelvic and anal
  fins. Grey-brown, with no teeth: it's a filter feeder.
- Eyes (v8): the Daydreamer's spacey, drowsy eyes: soft and round under heavy
  lids that droop at the back, big dilated pupils gazing up at nothing, two
  glints and a hazy grey-blue iris with a pale ring; thin brows set high,
  drooping at the back.
- v14 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): no teeth, so its work is
  outline and mouth. The mouth is a hoop now: the head is half as wide again
  at the front of the mouth and a quarter wider at its corner, wider than
  the body behind it, under a rounder arch of an upper lip, with a broader
  chin. Over it the snout is longer and hooked, its point turned down, where
  the whale shark's front is flat. The dark gill bands run a segment further
  down the flanks with longer flaps, so the slits nearly circle the head.
  24 rakers an arch where there were 28, a little longer: the wider head's
  plates took their triangles.

Size (proposed): 53.8 studs. Axes: the shark faces -Y, +Z is up, and its left
side is +X.
"""
from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, brow, curve, curved_fin, fin_bone, mirror, pose, sculpt, station

NAME = "basking-shark"
OBJECT_NAME = "BaskingShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Daydreamer (chill): spacey, drowsy eyes with big dreamy pupils gazing up at nothing under droopy "
               "brows, its huge toothless mouth always hanging open")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 137
SCALE = 6.559406  # XL: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
# One variant of 2.6-stud tiles: the retopo lever (fewer, wider tiles) paid for the deep mouth's throat and
# rakers (2026-10-31). It was 2.2 studs in 2 variants; studs 6.85 px.
TILE = 2.6  # shared stud tile size in built studs

PALETTE = {
    "back": (104, 100, 94),      # grey-brown
    "body": (124, 120, 112),
    "head": (124, 120, 112),
    "gillband": (52, 48, 46),    # the signature: dark gill bands round the neck
    "ledge": (96, 92, 86),
    "belly": (226, 222, 214),
    "jaw": (220, 216, 208),
    "fin": (108, 104, 98),
    "fin_tip": (108, 104, 98),
    "mouth": (128, 36, 52),    # a pale, cavernous mouth
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (248, 248, 244),
    "eye_iris": (116, 136, 172),  # hazy grey-blue
    "eye_ring": (204, 214, 232),  # a pale ring round the big pupil: a glassy, faraway look
    "eye_pupil": (20, 22, 30),
    "eye_hi": (246, 248, 250),
    "brow": (60, 56, 52),
    "lid": (124, 120, 112),
    "lash": (48, 44, 40),
    "gum": (92, 26, 40),
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
    "raker": (206, 174, 166),    # the gill rakers: pale, fleshy combs on the gill arches (white read as teeth)
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow", "lid",
                 "lash", "mouth", "tongue", "gum", "gullet", "raker"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "gillband", "ledge", "belly", "jaw", "fin", "fin_tip"],
                  variants=1, seed=SEED, ngons=True)

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "head": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "gillband": dict(field=dict(_SMALL, chance=1.0), alpha=(0.65, 0.95)),
    "ledge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: a pointed snout over a
# long, deep jaw, then even gaps round the neck for the gill bands.
_REAL = [
    station(-4.12, 0.07, -0.05, -0.17),  # snout tip (v14: longer and hooked, its point turned down)
    station(-3.84, 0.26, 0.22, -0.13),
    station(-3.56, 0.52, 0.42, -0.26),
    station(-3.30, 0.96, 0.56, -0.38),  # front of the mouth: the jaw is huge (v14: and wide, a hoop)
    station(-2.98, 1.10, 0.68, -0.52),
    station(-2.62, 1.21, 0.80, -0.66),
    station(-2.26, 1.27, 0.90, -0.78),
    station(-1.92, 1.29, 0.98, -0.86),  # mouth corner, far back: the hoop is the widest thing on the shark
    station(-1.75, 1.27, 1.00, -0.88),
    *[station(-1.58 + 0.17 * k, 1.24 - 0.016 * k, 1.02 + 0.005 * k, -0.88 + 0.002 * k) for k in range(9)],
    station(-0.05, 1.10, 1.06, -0.86),
    station(0.60, 1.00, 1.00, -0.78),
    station(1.20, 0.84, 0.88, -0.66),
    station(1.75, 0.64, 0.72, -0.50),
    station(2.20, 0.44, 0.55, -0.34),
    station(2.55, 0.28, 0.40, -0.20),
    station(2.80, 0.18, 0.30, -0.10),
    station(2.98, 0.12, 0.25, -0.04),
    station(3.10, 0.06, 0.23, 0.01),
]
# The Daydreamer's build, pushed past the real shark (style.md, "Silhouettes"):
# a lazy droop, the body sinking from behind the gills to a tail hanging low,
# so the head floats up, gazing; a pot belly that swells from mid-body (not
# hanging behind the jaw, which would read as a hooked neck) under a flatter
# back; and a thin tail stock with keels before the crescent. The head and its
# huge mouth, to just behind the corner, are left as they were.
RISE = curve([(-1.60, 0.0), (-0.60, -0.03), (0.60, -0.14), (1.80, -0.32), (3.10, -0.54)])
STATIONS = bend(sculpt(_REAL, [("bottom", 0.45, 1.60, 0.46), ("top", 1.30, 1.30, -0.06),
                               ("top", 2.40, 0.80, -0.04), ("bottom", 2.30, 0.80, -0.04)]), RISE)
MOUTH = [(-3.30, -0.22), (-2.98, -0.34), (-2.62, -0.44), (-2.26, -0.46), (-1.92, -0.40), (-1.80, -0.34)]
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal"): a filter feeder's, with no teeth and no gums. Open,
# a tube runs back into a black gullet, each of its three gill arches lined
# with a comb of 28 thin, pale gill rakers (studkit `rakers`, two triangles
# each) leaning back over the dark gap behind it, so it reads as a sieve, not a
# mouthful of teeth: they're a fleshy pale pink, since white ones read as
# needle teeth. They show through its hanging-open lips even at rest. Its
# inside stays the mouth's red, as the blue shark's, into a black throat.
# The skin wall from the palate's back edge down to the throat outside the
# jaw hung into the open mouth's far corner as a pale spike, in the hero
# shot too, since the jaw hangs open at rest (the user, 2026-10-31: "Remove
# the side mouth things on the sharks"): side_walls=False leaves them out;
# the throat and cheek close the mouth.
DEEP = dict(gums="none", rakers=24, raker_len=0.40, side_walls=False,
            parts=dict(raker="raker", tongue="mouth", lining="gullet", arch="bag", throat="gullet", gullet="gullet"))
# Eyes (style.md, "Eyes by shark"): the Daydreamer's spacey, drowsy eyes. Soft
# and round, drooping at the back, under heavy upper lids that droop too; big
# dilated pupils gazing up at nothing, two glints and a hazy grey-blue iris
# with a pale ring; thin brows set high, raised inside and drooping outside.
SHARK = Shark(STATIONS, MOUTH, corner=-1.92, eye=(-3.05, 0.26, 0.18), joints=[-1.75, 0.80, 1.40, 1.95, 2.45, 2.80],
              tail_end=3.05, brow_half=(0.21, 0.036, 0.055), brow_lift=0.09, brow_tilt=6.0, scale=SCALE, tile=TILE,
              arch=0.5, chin=0.95, iris=0.68, pupil=0.50, gaze=(-0.1, 0.65), lid_rest=(0.32, 0.0),
              lid_tilt=(-12.0, 0.0), rest_gape=18, gape=90, palate_lip="mouth", eye_round=0.50, eye_slant=-6.0,
              sparkle=2, iris_ring=0.86, brow_curve=0.06, brow_end=-0.22, brow_taper=0.6, deep_mouth=DEEP,
              spine_blend="smooth")
# (palate_lip: the roof of its wide mouth is mouth-red all the way out, as its
# mouth hangs open anyway; skin there showed as white columns in a gape)
BODY = SHARK.body
HEAD_END = -1.80
GILL_BANDS = (-1.75, -0.05)  # five bands in alternate gaps round the neck


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    # v14: the bands run a segment further down the flank, so the slits nearly circle the head.
    band = GILL_BANDS[0] < y < GILL_BANDS[1] and int((y - GILL_BANDS[0]) / 0.17) % 2 == 0
    if kind == "bottom" or k >= 6 or (k == 5 and not band):
        return "belly"
    if band:
        return "gillband"
    if k == 4:
        return "ledge"
    if kind == "top" or k <= 1:
        return "head" if y < HEAD_END else "back"
    return "head" if y < HEAD_END else "body"


def _mid(y, share=0.0):
    """A height on the body at y: its centre plus `share` of its half depth."""
    p = BODY.params_at(y)
    return p["zc"] + share * p["h"]


def _side(y, share, inset=0.04):
    """A point on the left flank at y, `share` of the half depth above the centre, set into the skin."""
    z = _mid(y, share)
    return (BODY.surface_x(y, z) - inset, y, z)


def _top(y, inset=0.06):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


# The signature fins are pushed, the small ones kept small (style.md, "Silhouettes").
PECTORAL = curved_fin(_side(-0.06, -0.50), _side(0.86, -0.58), (1.92, 1.10, BODY.bottom_z(1.0) - 0.62), bow=0.07,
                      hollow=0.10, tip_chord=0.11, thick=(0.19, 0.05), arc=(0.10, 0.0, -0.06))  # left (+X): hanging down
# The big triangle, its tip flopped over as a big basking shark's does. It
# leans out to one side as the square of its height (x = FLOP t^2: the tip's
# offset, and an arc a quarter of it back), so it stands straight at the root
# and bends over near the top; and the arc lifts its middle (WILT) over a tip
# set lower and further back, so from the side too its top wilts back and down.
FLOP = -0.66  # toward its right side (-X), the side the hero and side views see
WILT = 0.34
DORSAL = curved_fin(_top(0.28), _top(1.50), (FLOP, 1.86, BODY.top_z(1.0) + 0.92), n=6, bow=0.16, hollow=0.06,
                    tip_chord=0.14, thick=(0.22, 0.05), arc=(-FLOP / 4.0, -0.06, WILT))
DORSAL2 = curved_fin(_top(2.04, 0.04), _top(2.34, 0.04), (0, 2.34, BODY.top_z(2.2) + 0.24), n=3, bow=0.05, hollow=0.12,
                     tip_chord=0.04, thick=(0.10, 0.04))  # tiny
PELVIC = curved_fin(_side(1.56, -0.62), _side(1.92, -0.62), (0.62, 2.02, BODY.bottom_z(1.9) - 0.24), n=3, bow=0.06,
                    hollow=0.12, tip_chord=0.05, thick=(0.11, 0.04))  # left fin (+X), small
ANAL = curved_fin(_under(2.16, 0.03), _under(2.42, 0.03), (0, 2.44, BODY.bottom_z(2.3) - 0.18), n=3, bow=0.04,
                  hollow=0.10, tip_chord=0.03, thick=(0.10, 0.04))  # tiny
# Keels along the thin tail stock, the basking shark's like a mackerel
# shark's: a flat blade out each side.
KEEL = [  # left keel (+X), mirrored for the right
    dict(s=0.00, le=(BODY.surface_x(2.26, _mid(2.26)) - 0.06, 2.26, _mid(2.26)),
         te=(BODY.surface_x(3.02, _mid(3.02)) - 0.03, 3.02, _mid(3.02)), t=0.09),
    dict(s=1.00, le=(BODY.surface_x(2.56, _mid(2.56)) + 0.22, 2.56, _mid(2.56)),
         te=(BODY.surface_x(2.92, _mid(2.92)) + 0.17, 2.92, _mid(2.92)), t=0.04),
]
# A crescent, nearly even (the upper lobe only a little the longer), both
# roots running past the tail's end so no notch shows between them.
FORK = (0, 3.14, _mid(3.10) + 0.02)  # where both lobes' roots meet, just past the body's end
CAUDAL_UPPER = curved_fin(_top(2.60, 0.02), FORK, (0, 4.02, _mid(3.06) + 1.86), bow=0.10,
                          hollow=0.26, tip_chord=0.07, thick=(0.15, 0.04))
CAUDAL_LOWER = curved_fin(_under(2.66, 0.02), FORK, (0, 3.90, _mid(3.06) - 1.52), bow=0.10,
                          hollow=0.24, tip_chord=0.07, thick=(0.14, 0.04))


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
        geo.fin(mb, mirror(KEEL, s), lambda p, sp: SHARK.weights(p), parts=("fin", "fin"), hint=(0, 0, 1),
                name="keel", tile=t, cut_edges=True)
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

    geo.fin(mb, CAUDAL_UPPER, lobe("TailUpper"), hint=(1, 0, 0), tip_s=0.75, root_cap=True, name="caudal",
            tile=t, cut_edges=True)
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.75, root_cap=True, name="caudal",
            tile=t, cut_edges=True)


def _brows(mb):
    """The shaped brows, laid on the head as Shark.build_eyes lays them.
    studkit.shark.brow() bends a brow along the cross of the head's normal and
    the brow's direction, which points down on the left side, so the left
    brow's droop came out as a flick; the normal is turned over there so both
    brows are mirror images (harmless once brow() itself points it up)."""
    for s in (1, -1):
        c, n, d = SHARK.brow_frame(s)
        if geo.cross(n, d)[2] < 0:
            n = geo.mul(n, -1.0)
        brow(mb, c, n, d, SHARK.brow_half, {"Brow" + ("L" if s > 0 else "R"): 1.0}, curve=SHARK.brow_curve,
             end=SHARK.brow_end, taper=SHARK.brow_taper, tufts=SHARK.brow_tufts, sink=SHARK.brow_sink,
             surface=lambda q, s=s: BODY.surface_frame(q[1], q[2], side=s))


def build(mb):
    # No teeth: a filter feeder. Its open mouth shows the gill rakers instead (DEEP). The jaw's floor is as dark
    # as the roof: pink, its long open jaw read as a tongue hanging out.
    SHARK.build_head(mb, part, bite='none', tongue="mouth")
    SHARK.build_eyes(mb, brows=False)
    _brows(mb)
    _fins(mb)
    # Gills: a raised flap at the front of each dark band, the huge slits that nearly ring its neck
    # (the bands are shared stud tiles, so no slit stamps).
    for y in (-1.75, -1.41, -1.07, -0.73, -0.39):  # each flap at its band's height on the drooping body
        SHARK.gills(mb, (y,), z=0.0 + RISE(y), length=0.95, width=0.05, sizes=(1.0,), lean=3, flap=0.03, stamp=False)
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


def at(x, y, z):
    """A focus point on the drawing, moved with the body's bend (RISE)."""
    return SHARK.at(x, y, z + RISE(y))


ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)
# The giant open mouth, as it sieves the water: both jaws open, so it gapes round. Its long jaw dropped 50 degrees
# alone hung down like a flap.
FEEDING = {"Jaw": (14, 0, 0), "UpperJaw": (-22, 0, 0)}

# The pilots' framing for a mouth this long, lowered and drawn back a third: the long jaw drops far below the
# mouth line (no bend there), and the whole open head should show.
_OPEN = SHARK.at(0, SHARK.corner - 0.25, SHARK.mouth_z(SHARK.corner) - 0.55)
_FAR = 7.0 * (SHARK.corner - SHARK.front) / 0.94 * 1.05 * 1.3

CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.2), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=16.0 * SCALE, height=0.8 * SCALE, target=at(0, 0.0, 0.2))  # the top views fit
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 90)}),
    ("TAIL LEFT", pose({"Root": (90, 0, 0)}, swing(60, True))),
    ("TAIL RIGHT", pose({"Root": (90, 0, 0)}, swing(60, False))),
    ("C TURN", pose({"Root": (90, 0, 0), "Chest": (0, 0, 14), "Head": (0, 0, 10)}, swing(44, True))),
    ("FEEDING", pose({"Root": (0, 0, 70)}, FEEDING)),
    ("BIG BITE", pose({"Root": (-10, 0, 28)}, SHARK.chomp(), HAPPY)),  # both jaws: the upper swings up too
    ("FRIENDLY", pose({"Root": (-6, 0, 28), "Jaw": (10, 0, 0)}, HAPPY)),
    ("ANGRY BITE", pose({"Root": (-10, 0, 28), "Jaw": (SHARK.gape, 0, 0)}, ANGRY)),
    ("FINS UP", pose({"Root": (-8, 0, 0)}, SHARK.fins_down(-28),
                     {"PectoralL2": (0, -18, 0), "PectoralR2": (0, 18, 0)})),
]
# Its signature is the open mouth, so its hero shot shows it feeding.
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (0, 0, -6)}, FEEDING, swing(18, False)),
            focus=at(0, -0.8, 0.0), camera=cam(11.0, 0.8), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, -0.2, 0.4), camera=cam(10.0, 3.2))
EXPRESSIONS = SHARK.expressions(focus=at(0, -2.9, 0.1), camera=cam(4.8, 0.5))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.0, 0.0), camera=cam(5.6, 0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -2.6, 0.0),
         camera=cam(6.4, 0.8)),
    dict(label="FEEDING", pose=pose({"Root": (-6, 0, 50)}, FEEDING), focus=at(0, -2.6, -0.4), camera=cam(7.0, 0.6)),
    # The deep mouth, wide open (studkit.shark, deep_mouth), framed by the mouth's length as the pilots' are.
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), HAPPY), focus=_OPEN,
         camera=cam(_FAR, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), HAPPY), focus=_OPEN,
         camera=cam(_FAR, 0.5)),
    # From the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and head how it'd
    # make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), HAPPY),
         focus=SHARK.at(0, SHARK.corner + 0.2, SHARK.mouth_z(SHARK.corner) - 0.65),
         camera=cam(_FAR * 1.15 / 1.05, 0.15)),
    dict(label="GILL BANDS", pose={"Root": (0, 0, 120)}, focus=at(0, -0.9, 0.3), camera=cam(6.0, 2.0)),
    dict(label="FLANK", pose={"Root": (0, 0, 90)}, focus=at(0, 0.0, 0.2), camera=cam(7.4, 0.6)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 2.8, 0.4), camera=cam(6.8, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.0, 0.3), camera=cam(13.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark', 'rakers': 7}
