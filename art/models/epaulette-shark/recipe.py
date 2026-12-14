"""Epaulette shark: a Small (S) player shark, at the middle one of S's sizes, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark: the same bones, face rig and mouth
machinery, so one set of animations drives both, but a body of its own (the
user, 2026-10-31: "very similar shapes, I want them to be more different").
It's drawn at the template's size and scaled up at the end (SCALE), since this size
is bigger than the template's; the studs keep their size, so it carries more of them, on
shared stud tiles (STUD_TILES) since v8.

The real epaulette shark (Hemiscyllium ocellatum) is a slim reef carpet shark
that walks over the reef on its paddle-shaped pectoral and pelvic fins. It has
a small, flat head with the eyes on top, a big black spot ringed in white
behind each pectoral fin (the "epaulette"), small dark spots all over, short
barbels under its snout, a long, thick tail with both dorsal fins far back on
it, and a low tail fin. The design pushes those, following
reports/Shark character design appeal.md (the pup band: paddle fins, big eyes,
small blunt teeth):
- Outline: low and flat, with a small head, a short mouth at the front, eyes
  on top, and a tail longer than the rest of it. Its big paddle fins stick out
  sideways like legs, so from above it reads like a lizard.
- Pushed (v6): it walks chin up, the front of its body tilted up and the head
  held high, and its tail is stretched longer still, running low and level
  into a long, low ribbon of a tail fin. Its legs are pushed too: broad,
  round paddles that bend out at the elbow and reach down and forward like
  planted feet. Toned down: two small, round dorsals far back on the tail and
  a small, round lower tail lobe.
- Signature: the epaulettes, raised black discs on white rings on top of the
  flanks, where the follow camera sees them.
- A khaki body (warm caramel until 2026-11-06, off skin tones now) with blocky
  chocolate spots (whole plates) and a cream belly, eyes with an aqua iris, and two short barbels.
- Eyes and brows (v7): determined. Round, clear eyes with medium pupils and
  two glints, held steady straight ahead under a firm, focused upper lid; an
  aqua iris with a light ring; level, straight, thick brows.
- Studs and gills (v8): at this new size, studs drawn straight into the map
  fell under 4.5 px, so every stamped part shares stud tiles of 1.2 studs, 3
  variants each, its small faces (nose dome, fin tips, caps) on the tiles
  too; the chocolate spots get tiles of their own. The gill slits are built
  as thin dark plates on the skin, so the plates under them share the tiles.
- Mouth (v9): a clean deep mouth: no gum ridge and no spare rows, as befits
  the brave little cadet, but a trough of a lower jaw, fleshy corners and a
  ridged throat running from red at the lips into a black gullet, like every
  shark's. Its small teeth stay as they were.
- v14 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks"): an eel of a tail on four paddles.
  The tail behind the legs is stretched 1.24 times (1.12 before), half a
  drawn stud longer, and slimmer from above. The walking legs are bigger and
  rounder: each ends in a paddle nearly as broad as its root, where they
  tapered to narrow ends that read as sticks from the front. The small head
  is a little rounder and held a touch higher; the shoulder eyespots are a
  sixth bigger. Its barbels are short and splayed to the sides (hanging in
  front of the mouth they read as tusks). The mouth stays small, its teeth
  solid blades, a quarter wider and so fewer.

Size (proposed): 13.3 studs (11.0 in v7, at 1.2 times the template; 9.7
before v6's longer tail), drawn on the lemon shark's template and built at
1.46 times it: each tier is 1.2 x 3.2^(1/6) times the one below (user,
2026-10-31; wiki size-tiers: sizes are open). Axes: the shark faces -Y, +Z is
up, and its left side is +X.
"""
import random

from studkit import body, geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, station

NAME = "epaulette-shark"
OBJECT_NAME = "EpauletteShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Little Cadet (explorer): brave and determined, thick level brows over round, clear aqua eyes "
               "with a steady, focused look ahead, its chin up, the eyespots worn like shoulder badges")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 1071  # new stud patches: its old map was flagged (the user, 2026-11-06: "fix the flagged sharks and remaining risks"; AGENTS.md, "Uploading to Roblox")
FIXED_SEED = 71  # what its shape and chunks keep, so the mesh and SectionData stay as they were
SCALE = 1.456709  # S, its middle size: 1.2 x 3.2^(1/6) times the lemon shark's (user, 2026-10-31)
TILE = 1.2  # shared stud tile size in built studs

PALETTE = {
    "body": (206, 196, 150),     # khaki, off skin tones (the user, 2026-11-06); it was warm caramel, the closest to a human skin tone on the roster
    "back": (206, 196, 150),
    "head": (206, 196, 150),
    "head_top": (206, 196, 150),
    "spot": (92, 78, 60),        # blocky chocolate spots
    "ledge": (170, 160, 122),
    "belly": (250, 238, 216),
    "jaw": (244, 232, 208),
    "fin": (196, 186, 142),
    "fin_tip": (196, 186, 142),  # plain tips: the segment stays for skins to use
    "epaulette_ring": (250, 248, 240),
    "epaulette": (30, 26, 32),   # the signature: black discs on white rings
    "barbel": (186, 176, 130),
    "mouth": (128, 36, 52),      # coral-pink inside, as on the lemon shark
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (28, 182, 196),  # aqua: it stands out on khaki
    "eye_ring": (150, 232, 232),  # a light ring round the pupil: a bright, clear eye
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),
    "brow": (92, 74, 54),
    "lid": (206, 196, 150),      # eyelids are head-coloured skin
    "lash": (86, 70, 52),
    "gum": (92, 26, 40),
    "gill_slit": (67, 49, 32),   # the slits, built as thin dark plates on the skin: the ledge at 35%
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
# Smooth, flat-colour parts: no stamps, no bevel (style.md, "Smooth parts").
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow",
                 "lid", "lash", "epaulette_ring", "epaulette", "barbel", "gum", "mouth", "tongue", "gill_slit",
                 "gullet"]
# Shared stud tiles for every stamped skin part (toolkit.md, STUD_TILES): at this
# size the studs drawn straight into the map fell under 4.5 px. The spots are
# whole plates, so they get tiles of their own.
STUD_TILES = dict(size=TILE, parts=["back", "spot", "head_top", "body", "head", "belly", "jaw", "fin", "fin_tip"],
                  variants=2, seed=SEED, ngons=True)

_QUIET = {"x": {"depth": 0.30}, "slash": {"depth": 0.28}, "zigzag": {"depth": 0.28},
          "studs": {"lift": 0.28}, "inlet": {"lift": 0.24}}
# The lemon shark's stamps.
_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))  # small patches where studs must stay quiet
_SOLID = (0.55, 0.85)  # stud strength on the back, spots, head top, flanks and fins
_FAINT = (0.30, 0.55)  # on the face, belly and jaw
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID, chance=0.40, max=1,
                 kinds={"studs": 3, "x": 1, "inlet": 1}, params=_QUIET, seams=(0.30, 1, 0.16)),
    "spot": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID, params=_QUIET),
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

# (y, half width, top, bottom), at the drawing's size: a small, flat, rounded
# head, a low body twice as wide as it is tall, and a long, thick tail.
_REAL = [
    station(-3.95, 0.24, 0.07, -0.08),  # a short, rounded, flat snout
    station(-3.86, 0.40, 0.15, -0.14),
    station(-3.72, 0.50, 0.23, -0.19),  # front of the mouth
    station(-3.52, 0.57, 0.30, -0.23),
    station(-3.30, 0.61, 0.35, -0.26),  # mouth corner
    station(-3.05, 0.63, 0.38, -0.29),
    station(-2.50, 0.65, 0.40, -0.32),
    station(-1.80, 0.63, 0.42, -0.32),
    station(-1.10, 0.58, 0.41, -0.30),
    station(-0.40, 0.50, 0.38, -0.28),
    station(0.30, 0.42, 0.35, -0.26),
    station(1.00, 0.35, 0.32, -0.23),
    station(1.70, 0.29, 0.29, -0.20),
    station(2.40, 0.23, 0.26, -0.16),
    station(3.00, 0.17, 0.22, -0.10),
    station(3.40, 0.12, 0.19, -0.06),
    # The tail runs on into the low tail fin and tapers out inside it.
    station(3.65, 0.07, 0.17, -0.02),
    station(3.78, 0.03, 0.15, 0.01),
]
# v14 (user, 2026-11-24: "I want each one to feel more unique from each-other while still best representing the
# shark"): 1.24, where it was 1.12: an eel of a tail, half a drawn stud longer.
TAIL_FROM, TAIL_STRETCH = -0.6, 1.24  # the long tail, stretched further behind the walking legs


def _long(y):
    """y on the stretched shark: everything behind TAIL_FROM moves back."""
    return y if y <= TAIL_FROM else TAIL_FROM + (y - TAIL_FROM) * TAIL_STRETCH


# The cadet's build, pushed past the real shark (style.md, "Silhouettes"): the
# tail stretched longer still behind short legs, the chest swelling a little
# under raised shoulders, and the centreline lifted toward the front, so it
# walks chin up; behind the legs it runs low and level and flicks up at the
# end. The head keeps its shape, tilted up with the rest.
RISE = curve([(-3.95, 0.56), (-3.05, 0.40), (-2.0, 0.19), (-0.9, 0.04), (0.6, -0.04), (2.8, -0.06),
              (4.85, 0.07)])
# v14: the small head is rounder (a little higher over the eyes and fuller at the cheeks) and held a touch higher,
# and the long tail is slimmer from above, an eel's.
STATIONS = bend(sculpt([dict(st, y=_long(st["y"])) for st in _REAL],
                       [("top", -2.35, 1.0, 0.07), ("bottom", -2.0, 1.2, 0.06),
                        ("top", 0.4, 1.4, -0.04), ("bottom", 0.2, 1.4, -0.03),
                        ("top", -3.42, 0.50, 0.06), ("width", -3.50, 0.45, 0.05), ("width", 1.6, 2.2, -0.05)]), RISE)
# A short mouth at the front of the snout, smiling up at the corner.
MOUTH = lift([(-3.72, -0.08), (-3.52, -0.11), (-3.30, -0.07), (-3.14, -0.05)], RISE)
# Eyes on top of the head, turned well up, like a frog's; brows lie on top.
# The lids wait close behind the eyes (lid_park) and the eyes sit high enough
# that the lower lids' outer edges stay inside the flat head: parked deeper,
# they poked out under it (v5).
# Eyes (v7): the cadet's determined look. Round, clear eyes with medium pupils
# and two glints, held steady straight ahead under a firm, focused upper lid,
# an aqua iris with a light ring, and level, straight, thick brows.
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "Currently a lot of them look like they just have flaps
# especially for the lower jaw on big bites"): the cadet is brave but no
# hunter, so its mouth is clean, with no gum ridge and no spare rows ("doesnt
# need to have gums or thick gums for all sharks"), but it gets the same trough
# of a lower jaw, fleshy corners and ridged throat as the hunters, painted from
# red at the lips into a black gullet (DEEP_PARTS ramps), as the blue shark's is.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and dropped
# they left holes beside the jaw at rest: side_walls paints each wall's
# inner half, which shows only inside the open mouth, as the throat, and
# its outer half, the skin closing the jaw's seam at rest, stays skin.
DEEP = dict(gums="none", side_walls="gullet",
            parts=dict(tongue="mouth", lining="gullet", arch="bag", throat="gullet", gullet="gullet"))
# Its eyes sit on top of the flat head, over the back of the mouth, so blink
# lids parked straight behind them poked through the roof of the open mouth
# (and a little out under the head): they wait a little further in and higher
# (lid_shift, drawn studs: inward, back, up), and close as before. Any higher
# and they poke out of the top of the head.
LIDS = (0.15, 0.0, 0.11)
SHARK = Shark(STATIONS, MOUTH, corner=-3.30, eye=(-3.10, 0.31 + RISE(-3.10), 0.21),
              joints=[-3.05, -1.60, _long(-0.30), _long(0.90), _long(2.00), _long(2.90)],
              tail_end=_long(3.55), eye_turn=(-0.12, 0.30), brow_half=(0.20, 0.05, 0.045), brow_lift=-0.13,
              lid_park=0.28, scale=SCALE, tile=TILE, arch=0.35, chin=0.7, pupil=0.42, gaze=(0.65, 0.0),
              lid_rest=(0.20, 0.0), lid_tilt=(10.0, 0.0), brow_tilt=0.0, gape=55, eye_round=0.50, eye_slant=4.0,
              sparkle=2, iris_ring=0.84, brow_taper=0.92, deep_mouth=DEEP, lid_shift=LIDS,
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
END = _long(3.78)  # where the body ends, inside the tail fin


def _on_head(p, *_):
    """A head part's weights: it rides whichever jaw carries the skin under it (studkit.shark.Shark.jaw_mix)."""
    return SHARK.jaw_mix({"Head": 1.0}, p)
HEAD_END = -3.10  # body faces in front of this are "head": fewer stamps
SPOT_CHANCE = 0.16  # share of the back and flank plates behind the head that are dark spots


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    p = "belly" if kind == "bottom" else "body" if kind == "top" else body.ROUND_SEGMENT_PARTS[k]
    upper = kind == "top" or (kind == "side" and k <= 1)  # the back, seen from above and behind
    if p == "body" and y < HEAD_END:
        return "head_top" if upper else "head"
    if p == "body" and random.Random(FIXED_SEED * 7919 + i * 101 + j).random() < SPOT_CHANCE:
        return "spot"  # whole plates as spots: blocky, like the style
    if p == "body" and upper:
        return "back"
    return p


def _barbels(mb):
    """Two short barbels hang from the nostrils under the snout, as on a carpet shark."""
    for s in (1, -1):
        # v14: short and splayed out to the sides. Hanging straight down in front of the mouth they read as tusks.
        geo.limb(mb, lift([(0.19 * s, -3.84, -0.05), (0.33 * s, -3.86, -0.15), (0.41 * s, -3.80, -0.22)], RISE),
                 (0.030, 0.021, 0.011), _on_head, "barbel", overlap=0.01, name="barbel")


EPAULETTE_Y = -1.25
EPAULETTE_Z = 0.30 + RISE(EPAULETTE_Y) + 0.04  # on top of the flank, just behind the pectoral fin
# The discs are flat and the body curves away under their edges, so their base
# sits this far inside it; the ring and disc stand clear of it.
EPAULETTE_SINK = 0.05


def _epaulettes(mb):
    """The signature: a black disc on a white ring on each side of the back."""
    for s in (1, -1):
        p, n = BODY.surface_frame(EPAULETTE_Y, EPAULETTE_Z, side=s)
        u = geo.norm(geo.sub((0.0, 1.0, 0.0), geo.mul(n, n[1])))
        v = geo.cross(n, u)
        c = geo.sub(p, geo.mul(n, EPAULETTE_SINK))
        geo.prism(mb, geo.rounded_square(c, u, v, 0.28, 0.10), geo.mul(n, 0.09), {"Chest": 1.0}, "epaulette_ring",
                  name="epaulette")
        geo.prism(mb, geo.rounded_square(c, u, v, 0.19, 0.07), geo.mul(n, 0.13), {"Chest": 1.0}, "epaulette",
                  name="epaulette")


def _side(y, z, inset=0.04):
    """A point on the left flank at (y, z), set into the skin."""
    return (BODY.surface_x(y, z) - inset, y, z)


def _low(y, up=0.10, inset=0.04):
    """A point low on the left flank, `up` above the belly: where the legs join."""
    return _side(y, BODY.bottom_z(y) + up, inset)


def _top(y, inset=0.05):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


def _mid(y, dz=0.0):
    """On the centreline at y, dz above the body's middle."""
    p = BODY.params_at(y)
    return (0, y, p["zc"] + dz)


# Its legs are pushed and everything else kept small (style.md, "Silhouettes"):
# the pectorals and pelvics are walking legs, broad round paddles that bend out
# at the elbow and reach down and forward like planted feet.
# v14: bigger and rounder. Each ends in a paddle nearly as broad as its root (tip_chord), its front edge bowed and
# its back edge bulging, and reaches further out: they tapered to narrow ends, which from the front read as sticks.
PECTORAL = curved_fin(_low(-2.55, 0.12), _low(-1.82, 0.12), (1.80, -2.92, BODY.bottom_z(-2.4) - 0.48), bow=0.14,
                      hollow=-0.34, tip_chord=0.64, thick=(0.18, 0.06), arc=(0.0, 0.0, 0.16))  # left (+X)
PELVIC = curved_fin(_low(-0.86, 0.10), _low(-0.22, 0.10), (1.30, -1.06, BODY.bottom_z(-0.6) - 0.40), n=4,
                    bow=0.12, hollow=-0.32, tip_chord=0.52, thick=(0.16, 0.06), arc=(0.0, 0.0, 0.12))  # left
# Two small round dorsals, far back on the tail.
DORSAL = curved_fin(_top(_long(1.00)), _top(_long(1.62)), (0, _long(1.40), BODY.top_z(_long(1.30)) + 0.40), n=4,
                    bow=0.14, hollow=-0.22, tip_chord=0.16, thick=(0.15, 0.05))
DORSAL2 = curved_fin(_top(_long(2.04)), _top(_long(2.60)), (0, _long(2.42), BODY.top_z(_long(2.32)) + 0.34), n=4,
                     bow=0.14, hollow=-0.22, tip_chord=0.14, thick=(0.14, 0.05))
# A long, low ribbon of a tail fin along the tail's end, as on a carpet shark,
# and a small round lobe under it.
CAUDAL_UPPER = curved_fin(_top(_long(2.80), 0.02), _mid(END - 0.10, 0.04), (0, END + 0.62, RISE(END) + 0.36),
                          bow=0.09, hollow=-0.14, tip_chord=0.28, thick=(0.13, 0.05))
CAUDAL_LOWER = curved_fin(_under(_long(3.05), 0.02), _mid(END - 0.08, -0.02), (0, END - 0.12, RISE(END) - 0.28),
                          n=4, bow=0.06, hollow=-0.18, tip_chord=0.26, thick=(0.12, 0.05))


def _fins(mb):
    t = SHARK.fin_tile
    for s in (1, -1):
        a, b = ("PectoralL", "PectoralL2") if s > 0 else ("PectoralR", "PectoralR2")

        def pec(p, sp, a=a, b=b):
            if sp < 0.15:
                return {"Chest": 1.0}
            r = W.ramp(sp, 0.5, 0.85)
            return W.mix(({a: 1.0}, 1.0 - r), ({b: 1.0}, r))

        geo.fin(mb, mirror(PECTORAL, s), pec, hint=(0.1 * s, 0, 1), tip_s=0.75, name="pectoral", tile=t, cut_edges=True)
        geo.fin(mb, mirror(PELVIC, s), lambda p, sp: SHARK.weights(p), hint=(0.1 * s, 0, 1), tip_s=0.65,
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

    geo.fin(mb, CAUDAL_UPPER, lobe("TailUpper"), hint=(1, 0, 0), tip_s=0.70, root_cap=True, name="caudal",
            tile=t, cut_edges=True)
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.50, root_cap=True, name="caudal",
            tile=t, cut_edges=True)


def build(mb):
    # The last upper teeth at each corner are left out (end, 2026-11-01): in BIG BITE 3/4 the far corner's stood
    # out past the stretched cheek.
    # v14: small solid blades, thick at the root, a quarter wider and so fewer, the side ones kept bigger (shrink).
    T = dict(form="blade", thick=0.5)
    SHARK.build_head(mb, part, upper=(0.10, 0.11), lower=(0.10, 0.12), bite='overbite', shrink=0.2,
                     upper_style=dict(T, end=0.08), lower_style=T)
    _barbels(mb)
    SHARK.build_eyes(mb)
    _epaulettes(mb)
    _fins(mb)
    # Gills: Five small slits, the last two over the pectoral fin, built as thin
    # dark plates on the skin so the plates under them can share the stud tiles.
    SHARK.gills(mb, (-2.95, -2.86, -2.77, -2.68, -2.59), z=-0.02 + RISE(-2.77), length=0.18, width=0.035,
                sizes=(0.8, 0.85, 0.85, 0.8, 0.7), lean=6, flap=0.014, drop=0.06, stamp=False, slit="gill_slit")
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

swing, cam = SHARK.swing, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)


def at(x, y, z):
    """A focus point drawn on the old, straight body, moved with the stretch and the bend."""
    return SHARK.at(x, _long(y), z + RISE(_long(y)))


def walk(deg):
    """A walking step: one pectoral reaches forward as the other pushes back,
    with the body bent the other way, as an epaulette shark walks."""
    return pose({"PectoralL": (0, 12, deg), "PectoralR": (0, -12, deg)}, swing(1.4 * deg, deg > 0))


CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.1), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=15.6 * SCALE, height=0.8 * SCALE, target=at(0, 0.4, 0.1))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 90)}),
    ("TAIL LEFT", pose({"Root": (90, 0, 0)}, swing(60, True))),
    ("TAIL RIGHT", pose({"Root": (90, 0, 0)}, swing(60, False))),
    ("WALK", pose({"Root": (90, 0, 0)}, walk(26))),
    ("PITCH", pose({"Root": (0, 0, 90), "Head": (-10, 0, 0)}, SHARK.pitch(40))),
    ("FRIENDLY", pose({"Root": (-6, 0, 28), "Jaw": (10, 0, 0)}, HAPPY)),
    ("ANGRY BITE", pose({"Root": (-10, 0, 28), "Jaw": (GAPE, 0, 0)}, ANGRY)),
    ("BIG BITE", pose({"Root": (-10, 0, 28)}, SHARK.chomp(), ANGRY)),  # both jaws: the upper swings up too
    ("FINS UP", pose({"Root": (-8, 0, 0)}, SHARK.fins_down(-28),
                     {"PectoralL2": (0, -18, 0), "PectoralR2": (0, 18, 0)})),
]
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (-6, 0, -6), "Jaw": (10, 0, 0)}, swing(18, False)),
            focus=at(0, -0.6, 0.0), camera=cam(11.8, 3.6), phone_px=(96, 48))  # from above: its eyes are on top
# The gameplay camera follows behind the player's own shark: the epaulettes
# have to read from here.
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, -0.1, 0.1), camera=cam(11.6, 3.7))
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.2, 0.1), camera=cam(3.6, 0.8))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.4, 0.0), camera=cam(4.6, 0.8)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -3.1, 0.0),
         camera=cam(5.4, 1.0)),
    # The deep mouth, wide open (studkit.shark, deep_mouth). These focus points are on the bent body as built
    # (SHARK.at), since the mouth line already rises with it.
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY),
         focus=SHARK.at(0, -3.55, 0.30), camera=cam(4.0, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY),
         focus=SHARK.at(0, -3.55, 0.34), camera=cam(4.6, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY),
         focus=SHARK.at(0, -3.20, 0.32), camera=cam(4.4, 0.15)),
    dict(label="FROM ABOVE", pose={"Root": (0, 0, 180)}, focus=at(0, -1.2, 0.1), camera=cam(5.0, 7.0)),
    dict(label="EPAULETTE", pose={"Root": (0, 0, 90)}, focus=at(0, -1.3, 0.2), camera=cam(3.2, 1.6)),
    dict(label="FLANK", pose={"Root": (0, 0, 90)}, focus=at(0, 0.6, 0.0), camera=cam(6.4, 0.6)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 2.7, 0.2), camera=cam(7.6, 0.9)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.2, 0.0), camera=cam(14.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark', 'seed': FIXED_SEED, 'view': {'turn': (28, 0, 36), 'back': (28, 0, -56), 'height': 0.2}}
