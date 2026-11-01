"""Bluntnose sixgill shark: an Extra Large (XL) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own, drawn at the template's size and built at
6.56 times it (XL: each tier is 1.2 x 3.2^(1/6), about 1.46, times the one
below; user, 2026-10-31), on shared stud tiles of 2.6 studs in 2 variants,
small faces included. Its six gill slits are built as thin dark plates folded
onto the skin, stopping at the colour line, so the plates under them share
the tiles.

The bluntnose sixgill (Hexanchus griseus) is a big, ancient deep-sea shark.
Most sharks have five gill slits; it has six. It has a broad, blunt head,
big eyes that shine green in the dark, a single dorsal fin set far back near
the tail (no fin on the middle of its back), saw-edged comb teeth in the
lower jaw, and a long tail. It's dark grey-brown. The design pushes those,
following reports/Shark character design appeal.md (the adult band: brows in
a slight V, a full row of teeth, a darker back):
- Signature: six long gill slits, and big eyes that glow green from the
  deep (GLOW_PARTS).
- Outline, pushed (v5): a low, flat prowl. The back runs long and dead level
  from behind the head to its one small dorsal, pushed far back right before
  the tail, over the anal fin, and the broad, blunt head hangs low in front;
  a broad, heavy body over a level belly; broad pectorals held out flat; and
  a long, low upper tail lobe trailing far behind. The whale shark has a
  wide, flat head and a high back, the basking shark a huge gape and a droop,
  and the Greenland shark a short, hunched lump.
- Dark grey-brown, broad comb teeth below and pointed teeth above.
- Eyes (v6): the Night Watchman's lantern eyes, gruff but not evil: wide and
  level under a heavy, straight lid, a steady stare with small pupils and one
  glint, a glowing green iris with a brighter ring and a soft green glow round
  the white; a flat, thick, dark brow set low on the eye (it sat up on top of
  the flat head before).
- Mouth (v8): a deep mouth with realistic gums, thick and pink with two spare
  rows: comb teeth below, each a row of points stepping down toward the
  mouth's corner, and small hooks above, spaced apart; a trough of a lower
  jaw, fleshy corners and a ridged throat into black.

Size (proposed): 59.0 studs. Axes: the shark faces -Y, +Z is up, and its left
side is +X.
"""
import math

from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, mirror, pose, sculpt, station

NAME = "sixgill-shark"
OBJECT_NAME = "SixgillShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Night Watchman (tough): gruff, a flat, thick, dark brow over glowing green lantern eyes, a steady "
               "stare, comb teeth in the lower jaw")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 227
SCALE = 6.559406  # XL: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
# 2 variants, since its strips and fin edges were cut to tile size (2026-10-31), 3 no longer fit at XL.
TILE = 2.6  # shared stud tile size in built studs

PALETTE = {
    "back": (82, 78, 76),        # dark grey-brown
    "body": (102, 98, 94),
    "head": (102, 98, 94),
    "ledge": (90, 86, 82),
    "belly": (172, 166, 160),
    "jaw": (166, 160, 154),
    "fin": (92, 88, 84),
    "fin_tip": (72, 68, 66),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 250, 244),
    "eye_iris": (52, 210, 100),   # the signature: eyes that glow green from the deep
    "eye_ring": (150, 250, 160),  # a brighter ring round the pupil: the lantern's light
    "eye_rim": (54, 150, 96),     # a soft green glow round the white
    "eye_pupil": (14, 22, 18),
    "eye_hi": (248, 250, 244),
    "brow": (58, 54, 52),        # a dark, heavy brow over the lantern eyes
    "lid": (102, 98, 94),
    "lash": (60, 56, 54),
    "gum": (222, 110, 124),      # thick, wet, flesh-pink gums (realistic gums)
    "gill_slit": (36, 34, 33),   # the slits, built as thin dark plates on the skin
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_rim", "eye_pupil", "eye_hi",
                 "brow", "lid", "lash", "mouth", "tongue", "gum", "gill_slit", "gullet"]
GLOW_PARTS = ["eye_iris", "eye_ring", "eye_rim"]
GLOW_STRENGTH = 0.6
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "ledge", "belly", "jaw", "fin", "fin_tip"],
                  variants=2, seed=SEED, ngons=True)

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
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: a broad, blunt head
# and a long, heavy body.
_REAL = [
    station(-3.85, 0.30, 0.10, -0.10),  # a broad, blunt snout
    station(-3.70, 0.52, 0.22, -0.20),
    station(-3.48, 0.70, 0.34, -0.30),  # front of the mouth
    station(-3.20, 0.82, 0.46, -0.40),
    station(-2.88, 0.90, 0.56, -0.48),
    station(-2.56, 0.94, 0.64, -0.54),  # mouth corner
    station(-2.10, 0.96, 0.72, -0.60),
    station(-1.50, 0.96, 0.78, -0.64),
    station(-0.85, 0.92, 0.80, -0.64),
    station(-0.20, 0.84, 0.78, -0.60),
    station(0.45, 0.72, 0.72, -0.53),
    station(1.05, 0.58, 0.62, -0.43),
    station(1.60, 0.44, 0.50, -0.32),
    station(2.10, 0.32, 0.40, -0.22),
    station(2.55, 0.23, 0.32, -0.13),
    station(2.95, 0.16, 0.26, -0.06),
    station(3.25, 0.10, 0.22, -0.01),
    station(3.45, 0.05, 0.20, 0.01),
]


def widen(stations, dw):
    """Each station's half width plus dw(y) (a curve())."""
    return [dict(st, w=st["w"] + dw(st["y"])) for st in stations]


# The Night Watchman's build, pushed past the real shark (style.md,
# "Silhouettes"): a low, flat prowl. The back runs long and dead level from
# behind the head to the dorsal far back, the body lifted behind the head so
# the broad head hangs low in front of it; a broad, heavy body with a level
# belly; and a long tail. The face, to just behind the mouth's corner, is left
# as it was.
WIDTH = curve([(-2.56, 0.0), (-1.60, 0.12), (0.00, 0.16), (1.50, 0.10), (2.60, 0.04), (3.45, 0.0)])
RISE = curve([(-2.50, 0.0), (-1.60, 0.09), (0.00, 0.16), (1.40, 0.23), (2.40, 0.25), (3.45, 0.25)])
STATIONS = bend(sculpt(widen(_REAL, WIDTH), [("top", 1.60, 1.70, 0.12), ("bottom", -0.40, 1.70, 0.15)]), RISE)
MOUTH = [(-3.48, -0.17), (-3.20, -0.25), (-2.88, -0.29), (-2.56, -0.29), (-2.40, -0.25)]
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal and menacing"): the lower jaw a trough under thick,
# wet, flesh-pink gums, two spare rows folded behind each front row, fleshy
# corners, and a ridged throat into black. Realistic gums: the night watchman
# is the tough one of its tier, and the user found realistic gums "more scary,
# menacing, or evil like jaws".
# Painted darker the deeper it goes (DEEP_PARTS), as on the great white: red at
# the lips, then dark, then black, so the open mouth reads as a hole ringed by
# pink gums and white teeth, even on phones that draw no shadows.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and dropped
# they left holes beside the jaw at rest: side_walls paints each wall's
# inner half, which shows only inside the open mouth, as the throat, and
# its outer half, the skin closing the jaw's seam at rest, stays skin.
DEEP = dict(gums="realistic", side_walls="gullet",
            parts=dict(palate=("bag", "gullet"), gum_in=("mouth", "bag"), ridge=("mouth", "bag"),
                       wall=("mouth", "bag", "gullet"), floor=("bag", "gullet"), tongue="bag", lining="gullet",
                       arch="bag", throat="gullet", gullet="gullet", fold="gum"))
# Its teeth (user, 2026-10-31: "teeth shapes specifc to the shark"): a real
# sixgill's lower teeth are combs, broad blades cut into a row of points that
# step down from the front of each tooth toward the mouth's corner; its upper
# teeth are small hooks. Each comb is four cusps, lowest toward the corner;
# teeth() lays cusps out one way round the whole lip, so they step down
# toward the corner on the right side, the one the hero and close-ups show, and
# toward the front on the left. The hooks tip back into the mouth.
# The combs stand up from their lip, square to it (2026-11-01): leaning all the way out to the upper lip, the
# side ones lay on the gum as slanted sticks, as the megalodon's did.
COMB = dict(cusps=4, cusp_heights=[0.4, 0.55, 0.72, 1.0], square=True, stand=0.35)
HOOKS = dict(hook=16)
# Eyes (style.md, "Eyes by shark"): the Night Watchman's lantern eyes, gruff
# but not evil. Wide, square-cornered and level, under a heavy, straight upper
# lid tilted in a little, with a hint of lower lid: a steady stare ahead; small
# pupils, one glint, a glowing green iris with a brighter ring and a soft green
# glow round the white; a flat, thick, low brow, brought down off the top of
# its flat head onto the eye.
SHARK = Shark(STATIONS, MOUTH, corner=-2.56, eye=(-3.12, 0.20, 0.20), joints=[-2.30, -0.70, 0.40, 1.30, 2.10, 2.90],
              tail_end=3.30, brow_half=(0.24, 0.068, 0.07), brow_lift=-0.04, brow_tilt=-2.0, scale=SCALE, tile=TILE,
              arch=0.35, chin=0.7, iris=0.64, pupil=0.24, gaze=(0.35, 0.0), lid_rest=(0.32, 0.08),
              lid_tilt=(6.0, 0.0), gape=65, eye_aspect=1.12, eye_round=0.36, sparkle=1, eye_rim=0.08,
              iris_ring=0.74, brow_taper=1.1, deep_mouth=DEEP)
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HEAD_END = -2.30
GILL_YS = (-2.44, -2.30, -2.16, -2.02, -1.88, -1.74)  # six, not five; built on the skin, which keeps its tiles


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if kind == "bottom" or k >= 5:
        return "belly"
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


# Broad, flat-held fins for a prowler near the bottom, and the signature
# pushed: its one small dorsal sits far back, right before the tail, over the
# anal fin, so the long back stays bare (style.md, "Silhouettes").
PECTORAL = curved_fin(_side(-2.06, -0.56), _side(-1.26, -0.62), (2.30, -0.86, _mid(-0.86) - 0.86), bow=0.08,
                      hollow=0.06, tip_chord=0.13, thick=(0.18, 0.05), arc=(0.0, 0.0, 0.06))  # left (+X): broad, held out
PELVIC = curved_fin(_side(0.84, -0.62), _side(1.44, -0.66), (1.12, 1.52, BODY.bottom_z(1.4) - 0.24), n=4, bow=0.06,
                    hollow=0.08, tip_chord=0.09, thick=(0.13, 0.05))  # left fin (+X)
DORSAL = curved_fin(_top(2.02), _top(2.52), (0, 2.56, BODY.top_z(2.3) + 0.48), n=4, bow=0.08, hollow=0.14, tip_chord=0.08,
                    thick=(0.16, 0.05))  # its only dorsal: small, far back
ANAL = curved_fin(_under(2.06, 0.03), _under(2.50, 0.03), (0, 2.56, BODY.bottom_z(2.3) - 0.28), n=3, bow=0.06,
                  hollow=0.10, tip_chord=0.05, thick=(0.12, 0.04))
# A long, low upper lobe trailing far behind, blunt at its end, and a small
# lower lobe; both roots run past the tail's end so no notch shows.
FORK = (0, 3.49, _mid(3.45) + 0.02)  # where both lobes' roots meet, just past the body's end
CAUDAL_UPPER = curved_fin(_top(2.74, 0.02), FORK, (0, 5.00, _mid(3.4) + 0.84), n=6, bow=0.05,
                          hollow=-0.08, tip_chord=0.15, thick=(0.15, 0.05))
CAUDAL_LOWER = curved_fin(_under(2.86, 0.02), FORK, (0, 3.60, _mid(3.4) - 0.56), n=3, bow=0.06,
                          hollow=0.06, tip_chord=0.08, thick=(0.13, 0.05))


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

    geo.fin(mb, CAUDAL_UPPER, lobe("TailUpper"), hint=(1, 0, 0), tip_s=0.75, root_cap=True, name="caudal",
            tile=t, cut_edges=True)
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.65, root_cap=True, name="caudal",
            tile=t, cut_edges=True)


def _slit(mb, y, z, length, lean, width=0.04, floor=4):
    """A gill slit built as thin dark plates (gill_slit) folded onto the skin, one plate per face of the profile
    it crosses: `length` along the profile, centred at (y, z), its top leaning back `lean` degrees, and stopping
    above profile point `floor`, the colour line. Stamped slits need untiled plates, too big at XL; SHARK.gills'
    built slit is three straight pieces, and where the front three crossed the colour line their lowest piece
    stood up to half a stud off the ledge's step, so these stop above the line and fold at the creases."""
    half = SHARK.half_fn(BODY.params_at(y))  # (x, z) down the left side, top first
    arcs = [0.0]
    for (x1, z1), (x2, z2) in zip(half, half[1:]):
        arcs.append(arcs[-1] + math.hypot(x2 - x1, z2 - z1))

    def arc_at(zz):  # how far down the profile height zz lies
        for k, ((_x1, z1), (_x2, z2)) in enumerate(zip(half, half[1:])):
            if z2 <= zz <= z1:
                return arcs[k] + (z1 - zz) / max(1e-9, z1 - z2) * (arcs[k + 1] - arcs[k])
        return arcs[0] if zz > half[0][1] else arcs[-1]

    def z_at(a):
        for k in range(len(half) - 1):
            if arcs[k] <= a <= arcs[k + 1]:
                return half[k][1] + (a - arcs[k]) / max(1e-9, arcs[k + 1] - arcs[k]) * (half[k + 1][1] - half[k][1])
        return half[-1][1]

    mid = arc_at(z)
    top, bottom = mid - 0.5 * length, min(mid + 0.5 * length, arcs[floor] - 0.005)
    cuts = [top] + [a for a in arcs if top < a < bottom] + [bottom]  # a plate per face, folding at the creases
    for s in (1, -1):
        weights = SHARK.weights((s * BODY.surface_x(y, z), y, z))
        for a1, a2 in zip(cuts, cuts[1:]):
            if a2 - a1 < 0.012:
                continue
            ends = [(s * BODY.surface_x(y + (mid - a) * math.tan(math.radians(lean)), z_at(a)),
                     y + (mid - a) * math.tan(math.radians(lean)), z_at(a)) for a in (a1, a2)]
            c = geo.lerp(ends[0], ends[1], 0.5)
            n = BODY.surface_frame(c[1], c[2], side=s)[1]
            u = geo.norm(geo.sub(ends[1], ends[0]))
            b = geo.norm(geo.cross(n, u))
            n = geo.cross(u, b)
            geo.box(mb, geo.add(c, geo.mul(n, 0.002)), (u, b, n),
                    (0.5 * geo.length(geo.sub(ends[1], ends[0])) + 0.004, 0.5 * width, 0.007), weights, "gill_slit",
                    name="gill")


def build(mb):
    # The night watchman's combs (v8): 22 small hooks above (HOOKS), spaced
    # apart, where v7's width made 32, and broad four-pointed combs below
    # (COMB), one between each pair of hooks, as wide as that space allows.
    # Fewer, wider teeth pay for the deep mouth: it fits 5,000 triangles on
    # v7's tiles.
    SHARK.build_head(mb, part, upper=(0.08, 0.17), lower=(0.20, 0.15), bite='overbite', count=22,
                      upper_style=HOOKS, lower_style=COMB)
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Six long slits: the old line's extra pair.
    for y, size in zip(GILL_YS, (1.0, 1.0, 0.97, 0.94, 0.9, 0.85)):  # each slit at its height on the bent body
        SHARK.gills(mb, (y,), z=0.10 + RISE(y), length=0.44, sizes=(size,), lean=6, flap=0.024, stamp=False)
        _slit(mb, y, 0.10 + RISE(y), 0.44 * size, lean=6)  # built, not stamped: the plates under it share the tiles
    SHARK.finish(mb)


# ---------------------------------------------------------------- rig

BONES = SHARK.bones([
    fin_bone("TailUpper", CAUDAL_UPPER, "Tail"),
    fin_bone("TailLower", CAUDAL_LOWER, "Tail"),
    fin_bone("PectoralL", PECTORAL, "Chest", (0.0, 0.5)),
    fin_bone("PectoralL2", PECTORAL, "PectoralL", (0.5, 1.0)),
    fin_bone("PectoralR", mirror(PECTORAL, -1), "Chest", (0.0, 0.5)),
    fin_bone("PectoralR2", mirror(PECTORAL, -1), "PectoralR", (0.5, 1.0)),
    fin_bone("Dorsal", DORSAL, "Spine4"),  # far back now, over Spine4
])

# ---------------------------------------------------------------- sheets

swing, cam = SHARK.swing, SHARK.cam


def at(x, y, z):
    """A focus point on the drawing, moved with the body's bend (RISE)."""
    return SHARK.at(x, y, z + RISE(y))


ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)

CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, 0.5, 0.1), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=17.5 * SCALE, height=0.8 * SCALE, target=at(0, 0.5, 0.1))  # its long tail fits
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
            focus=at(0, -0.4, 0.1), camera=cam(11.5, 1.4), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, 0.0, 0.2), camera=cam(10.5, 3.2))
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.1, 0.05), camera=cam(4.6, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.2, -0.05), camera=cam(5.0, 0.4)),
    dict(label="SIX GILLS", pose={"Root": (0, 0, 90)}, focus=at(0, -2.3, 0.0), camera=cam(4.0, 0.3)),
    dict(label="BITE", pose={"Root": (0, 0, 0), "Jaw": (GAPE, 0, 0)}, focus=at(0, -3.2, -0.2), camera=cam(5.0, 0.3)),
    # The deep mouth, wide open (studkit.shark, deep_mouth).
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -2.81, -0.30),
         camera=cam(8.4, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -2.81, -0.30),
         camera=cam(8.4, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -2.44, -0.26),
         camera=cam(8.4, 0.15)),
    dict(label="BARE BACK, DORSAL FAR BACK", pose={"Root": (0, 0, 90)}, focus=at(0, 0.8, 0.3), camera=cam(7.0, 1.4)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 3.0, 0.3), camera=cam(6.8, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.2, 0.1), camera=cam(13.5, 0.3)),
]
