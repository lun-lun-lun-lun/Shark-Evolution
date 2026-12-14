"""Horn shark: a Small (S) player shark, at the middle one of S's sizes, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark: the same bones, face rig and mouth
machinery, on a body of its own (the user, 2026-10-31: sharks must differ in
shape). Drawn at the template's scale and built at 1.46 times it, on
shared stud tiles (STUD_TILES) since v8.

The real horn shark (Heterodontus francisci) is a stout bottom-dweller with a
short, blunt, pig-like snout, a tall head with a high forehead, a ridge over
each eye that looks like a horn, a stout spine in front of each of its two big
dorsal fins, an anal fin, and flat crushing teeth for sea urchins. The design
pushes those, following reports/Shark character design appeal.md (the pup
band: paddle fins, big eyes, small blunt teeth):
- Outline: a tall, boxy head with a steep forehead and a blunt snout, a body
  that tapers fast behind it, and two tall dorsals with stout pale spines, like
  a little dragon's back.
- Pushed (v6): it glowers with its head lowered, its snout tipped down under
  a taller, brick-fronted forehead, and a hunch rises behind the head. The
  stout front tapers fast to a shorter, stubby tail. Its dorsals are stiff,
  upright wedges, the first standing on the hunch, and its pectorals are big,
  broad, round paddles splayed out like a bulldog's front paws. Toned down:
  small pelvics, a small anal fin and a short, blunt tail fin.
- Signature: the horns, big blocky ridges over the eyes. They're its brows,
  on the brow bones, so the horns also make its faces.
- Its bite: flat, square-ended crushing teeth instead of sharp ones.
- A warm grey body with a darker back and a pale belly, and amber eyes.
- Eyes and brows (v7): gruff, not sinister. Small, deep-set eyes in a soft
  crease under the horns, a heavy upper lid slanting down to the snout in a
  scowl, small pupils with one glint looking sullenly down, and an amber iris
  with a darker ring; the horns stay blocky brows, in a steeper V.
- Pattern: dense small dark spots all over, fins too: its studs are the spots.
- Studs and gills (v8): at this new size, studs drawn straight into the map
  fell under 4.5 px, so every stamped part shares stud tiles of 1.2 studs, 3
  variants each, its small faces (nose dome, fin tips, caps) on the tiles
  too; the dark spots are the tiles' studs, so they ride the tiles. The gill
  slits are built as thin dark plates on the skin, so the plates under them
  share the tiles.
- Mouth (v9): a deep mouth with light gums: a thin line of dusky pink gum over
  the teeth and one spare row folded behind each front row, since the grouch
  is tough but no villain; a trough of a lower jaw, fleshy corners and a
  ridged throat running from red at the lips into a black gullet. Both rows
  now have small points at the front and flat crushers behind, as a real horn
  shark's do.
- v13 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks"): more of a horn shark. The pig head
  is taller and blunter (the forehead 0.13 higher, the snout wider), the
  hunch higher (0.46 from 0.26) over broader shoulders, and the body tapers
  harder behind them. The lower jaw is 0.15 deeper under the mouth, a
  crusher's. The horns are a third bigger in every direction. Each dorsal's
  spine is a solid four-sided spike twice as thick, rooted in the back in
  front of the fin and leaning back to meet its edge, so it shows as a horn
  of its own (it lay along the edge as a pale stripe). The mouth stays small
  and downturned: its teeth are bigger and fewer (21 from 31), the pointed
  front ones solid blades, the squared crushers behind them flat plates.

Size (proposed): 10.7 studs (8.8 in v7, at 1.2 times the drawing; 9.5 before
v6's stubbier tail), 1.46 times the lemon shark's drawing: each tier is
1.2 x 3.2^(1/6) times the one below (user, 2026-10-31; wiki size-tiers). Axes:
the shark faces -Y, +Z is up, and its left side is +X.
"""
from studkit import body, geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, solid_tooth, station

NAME = "horn-shark"
OBJECT_NAME = "HornShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Grouch (tough): horn brows in a scowl over small, deep-set, half-shut amber eyes glowering "
               "sullenly down, a downturned mouth and purple-stained teeth, head lowered")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 73
SCALE = 1.456709  # S, its middle size: 1.2 x 3.2^(1/6) times the lemon shark's (user, 2026-10-31)
TILE = 1.2  # shared stud tile size in built studs

PALETTE = {
    "body": (150, 146, 140),     # warm grey
    "back": (122, 112, 104),     # a darker back over the warm grey
    "head": (150, 146, 140),
    "head_top": (122, 112, 104),
    "ledge": (124, 118, 112),
    "belly": (238, 230, 216),
    "jaw": (234, 226, 212),
    "fin": (128, 120, 112),
    "fin_tip": (128, 120, 112),  # plain tips: the segment stays for skins to use
    "spine": (236, 226, 196),    # pale ivory dorsal spines
    "mouth": (128, 36, 52),      # coral-pink inside, as on the lemon shark
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (236, 214, 240),
    "tooth_side": (196, 168, 206),
    "eye_white": (248, 245, 234),  # white, a hair warm
    "eye_iris": (236, 152, 28),  # amber-orange: it stands out on grey
    "eye_ring": (172, 74, 22),   # a darker, smouldering ring round the pupil
    "eye_rim": (124, 114, 106),  # a soft, deep-set crease round the eye: skin in shadow, not a dark socket
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),   # one small catchlight
    "brow": (88, 74, 64),        # the horns: dark, blocky ridges
    "lid": (150, 146, 140),      # eyelids are head-coloured skin
    "lash": (70, 58, 50),
    "gum": (196, 110, 128),      # a thin line of dusky pink gum (light gums), duller than the hunters'
    "gill_slit": (52, 51, 49),   # the slits, built as thin dark plates on the skin: the flank at 35%
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
# Smooth, flat-colour parts: no stamps, no bevel (style.md, "Smooth parts").
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_rim", "eye_pupil", "eye_hi",
                 "brow", "lid", "lash", "spine", "gum", "mouth", "tongue", "gill_slit", "gullet"]
# Shared stud tiles for every stamped skin part (toolkit.md, STUD_TILES): at this
# size the studs drawn straight into the map fell under 4.5 px. The dark spots
# are the tiles' studs, so they ride the tiles.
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
# Dense small dark spots all over, fins too (user, 2026-10-31: "give some sharks
# patterned bodies/fins, depends on the shark, pattern shouldnt be the same"): its studs are the spots.
SPOTS = dict(_FIELD, fill=(0.25, 0.55), drop=0.45, chance=1.0, color=(52, 40, 32))  # small patches: on the
# shared tiles (v8) every plate shows a tile, and full patches turned the spots into speckles all over
STAMPS = {
    "back": dict(field=SPOTS, alpha=_SOLID, chance=0.40, max=1,
                 kinds={"studs": 3, "x": 1, "inlet": 1}, params=_QUIET, seams=(0.30, 1, 0.16)),
    "head_top": dict(field=SPOTS, alpha=_SOLID, chance=0.20, max=1,
                     kinds={"studs": 1}, params=_QUIET, seams=(0.25, 1, 0.16)),
    "body": dict(field=SPOTS, alpha=_SOLID, chance=0.32, max=1,
                 kinds={"studs": 3, "x": 2, "slash": 1, "inlet": 1}, params=_QUIET, seams=(0.35, 1, 0.16)),
    # The face stays quiet: stamps compete with the eyes (report, "Readability").
    "head": dict(field=dict(SPOTS, fill=(0.2, 0.6), chance=0.5), alpha=_FAINT, chance=0.06, max=1,
                 kinds={"studs": 1, "x": 1}, params=_QUIET, seams=(0.25, 1, 0.16)),
    "belly": dict(field=dict(_SMALL, chance=0.45), alpha=_FAINT, chance=0.12, max=1,
                  kinds={"studs": 2, "x": 1, "inlet": 1, "zigzag": 1}, params=_QUIET,
                  checker=0.012, checker_cell=0.42, seams=(0.30, 1, 0.16)),
    "jaw": dict(field=dict(_SMALL, chance=0.25), alpha=_FAINT, chance=0.10, max=1, kinds={"x": 2, "inlet": 1},
                params=_QUIET),
    "fin": dict(field=dict(SPOTS, size=0.11), alpha=_SOLID, chance=0.30, max=1,
                kinds={"studs": 2, "x": 2, "slash": 1}, params=_QUIET),
    "fin_tip": dict(field=dict(SPOTS, size=0.11), alpha=_SOLID, chance=0.15, max=1,
                    kinds={"x": 1}, params=_QUIET),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: a blunt snout with a
# tall, flat front, a steep forehead into a tall, boxy head, and a body that
# tapers fast behind it.
_REAL = [
    station(-3.95, 0.30, 0.16, -0.30),  # the blunt, pig-like snout
    station(-3.86, 0.44, 0.42, -0.38),
    station(-3.74, 0.54, 0.64, -0.44),  # front of the mouth
    station(-3.54, 0.62, 0.82, -0.50),
    station(-3.30, 0.68, 0.94, -0.55),  # mouth corner
    station(-3.05, 0.72, 1.00, -0.58),
    station(-2.70, 0.76, 1.02, -0.60),
    station(-2.20, 0.78, 0.98, -0.60),
    station(-1.60, 0.76, 0.90, -0.58),
    station(-0.90, 0.70, 0.80, -0.53),
    station(-0.20, 0.61, 0.68, -0.46),
    station(0.50, 0.51, 0.56, -0.38),
    station(1.20, 0.41, 0.45, -0.30),
    station(1.80, 0.32, 0.37, -0.23),
    station(2.35, 0.24, 0.30, -0.16),
    station(2.80, 0.17, 0.25, -0.10),
    station(3.10, 0.11, 0.22, -0.05),
    # The tail runs on into the tail fin and tapers out between the lobes.
    station(3.28, 0.06, 0.20, -0.01),
    station(3.38, 0.03, 0.19, 0.01),
]
TAIL_FROM, TAIL_SQUASH = 0.0, 0.76  # the stubby tail: everything behind the first dorsal pulled forward


def _short(y):
    """y on the squashed shark: everything behind TAIL_FROM moves forward."""
    return y if y <= TAIL_FROM else TAIL_FROM + (y - TAIL_FROM) * TAIL_SQUASH


# The grouch's build, pushed past the real shark (style.md, "Silhouettes"): a
# taller, brick-fronted forehead, a hunch rising behind the head, a stout
# chest, and a fast taper to a short, stubby tail. The centreline drops toward
# the snout, so it glowers with its head lowered, and the tail stock comes
# level again behind the hunch.
RISE = curve([(-3.95, -0.30), (-3.30, -0.15), (-2.40, 0.02), (-1.40, 0.08), (0.2, 0.04), (1.6, -0.02),
              (2.9, 0.02)])
# v13 (user, 2026-11-24: "I want each one to feel more unique from each-other while still best representing the
# shark. Also I feel like the teeth and jaw are a bit lacking"): the pig head taller and blunter (a higher forehead,
# a wider snout), a heavier lower jaw under the mouth for crushing shells, a higher hunch, broader shoulders and a
# harder taper behind them.
STATIONS = bend(sculpt([dict(st, y=_short(st["y"])) for st in _REAL],
                       [("top", -3.05, 0.6, 0.19), ("top", -3.30, 0.45, 0.15),  # the brick forehead
                        ("width", -3.80, 0.40, 0.07),  # a blunter snout
                        ("bottom", -3.50, 0.55, 0.15),  # the crusher's jaw
                        ("top", -1.45, 1.10, 0.46),  # the hunch, set back so the horns show from behind
                        ("width", -2.20, 1.20, 0.08),  # shoulders
                        ("bottom", -1.70, 1.30, 0.07),  # a stout chest, eased in behind the jaw
                        ("top", 1.15, 1.20, -0.08), ("bottom", 0.95, 1.20, -0.06),
                        ("width", 1.10, 1.30, -0.06)]), RISE)  # a fast taper
# A small mouth low on the front of the snout.
MOUTH = lift([(-3.74, -0.24), (-3.54, -0.33), (-3.30, -0.36), (-3.14, -0.32)], RISE)
# The horns are its brows: long, thick ridges high on the head that sweep up
# toward the back, set clear of the eyes so they can swing into an angry V.
# Eyes (v7): the grouch's glare, gruff but not sinister. Small, deep-set eyes
# under the horns, with a soft crease round them; a heavy upper lid slanting
# down toward the snout in a scowl; small pupils with one glint, sullenly
# low (its glint still shows under the lid), in an amber-orange iris with a
# darker ring. The horns stay thick, blocky brows, in a steeper V.
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "Currently a lot of them look like they just have flaps
# especially for the lower jaw on big bites"; "doesnt need to have gums or
# thick gums for all sharks, the realistic gums read as more scary, menacing,
# or evil like jaws"): the grouch is tough but no villain, so it gets light
# gums, a thin pink gum line and one spare row folded behind each front row,
# over the same trough of a lower jaw, fleshy corners and ridged throat as the
# hunters. The inside darkens from red at the lips to a black gullet, as the
# great white's does (DEEP_PARTS ramps). Its trough is a little shallower
# than the default (0.5 of the jaw under the rim, not 0.6): on this short, low
# mouth the deeper trough's steep inner wall showed see-through slivers along
# the chin in big bites (a culled count of 135 px over six views, 28 now).
# This coarse head's palate is two points wide at the corner, so the skin
# wall from its outer strip down to the throat ran half the mouth's width
# and stood in the open mouth as a pale wall on each side ("Remove the side
# mouth things on the sharks", user, 2026-10-31): side_walls=False leaves
# them out. Shut, the jaw's skin covers their place.
DEEP = dict(gums="light", trough=0.5, side_walls=False,
            parts=dict(palate=("bag", "gullet"), gum_in=("mouth", "bag"), ridge=("mouth", "bag"),
                       wall=("mouth", "bag", "gullet"), floor=("bag", "gullet"), tongue="bag", lining="gullet",
                       arch="bag", throat="gullet", gullet="gullet", fold="gum"))
SHARK = Shark(STATIONS, MOUTH, corner=-3.30, eye=(-3.05, 0.52 + RISE(-3.05), 0.18),
              joints=[-3.05, -1.20, -0.20, _short(0.80), _short(1.70), _short(2.50)], tail_end=_short(3.05),
              brow_half=(0.35, 0.105, 0.15), brow_lift=0.20, brow_tilt=-20.0, brow_sink=0.07, scale=SCALE, tile=TILE,
              chin=0.65, pupil=0.28, gaze=(0.0, -0.8), lid_rest=(0.40, 0.06), lid_tilt=(18.0, 0.0), gape=55,
              eye_aspect=1.08, eye_round=0.34, sparkle=1, iris_ring=0.62, eye_rim=0.13, deep_mouth=DEEP,
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HEAD_END = -3.10  # body faces in front of this are "head": fewer stamps
END = _short(3.38)  # where the body ends, between the tail lobes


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


def _low(y, up=0.14, inset=0.04):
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


# Its signature fins are pushed and the rest kept small (style.md,
# "Silhouettes"): big, broad paddle pectorals splayed out like a bulldog's
# front paws, two stiff, upright wedges of dorsals with straight edges, and a
# short, broad, blunt tail.
PECTORAL = curved_fin(_low(-2.62), _low(-1.62), (1.80, -1.84, BODY.bottom_z(-2.1) - 0.52), bow=0.10, hollow=-0.30,
                      tip_chord=0.44, thick=(0.21, 0.05), arc=(0.0, 0.0, -0.06))  # left (+X)
DORSAL = curved_fin(_top(-1.86), _top(-0.80), (0, -1.30, BODY.top_z(-1.30) + 1.02), bow=0.03, hollow=0.08,
                    tip_chord=0.16, thick=(0.22, 0.05))  # upright, on the hunch
DORSAL2 = curved_fin(_top(_short(0.30)), _top(_short(1.12)), (0, _short(0.66), BODY.top_z(_short(0.66)) + 0.86),
                     bow=0.03, hollow=0.08, tip_chord=0.14, thick=(0.20, 0.05))
PELVIC = curved_fin(_low(_short(-0.24), 0.08), _low(_short(0.34), 0.08),
                    (0.80, _short(0.30), BODY.bottom_z(_short(0.10)) - 0.30), n=3, bow=0.06, hollow=-0.16,
                    tip_chord=0.16, thick=(0.12, 0.04))  # left fin (+X): small
ANAL = curved_fin(_under(_short(1.50), 0.03), _under(_short(1.96), 0.03),
                  (0, _short(1.90), BODY.bottom_z(_short(1.80)) - 0.28), n=3, bow=0.04, hollow=0.04, tip_chord=0.08,
                  thick=(0.11, 0.04))  # small
# The short, broad tail: a blunt upper lobe and a stubby lower one.
CAUDAL_UPPER = curved_fin(_top(_short(2.62), 0.02), _mid(END - 0.08, 0.04), (0, END + 0.56, RISE(END) + 0.66),
                          bow=0.10, hollow=-0.08, tip_chord=0.26, thick=(0.15, 0.05))
CAUDAL_LOWER = curved_fin(_under(_short(2.85), 0.02), _mid(END - 0.06, -0.02), (0, END + 0.22, RISE(END) - 0.44),
                          n=4, bow=0.06, hollow=-0.08, tip_chord=0.18, thick=(0.13, 0.05))


def _spine(fin, k=0.80, ahead=0.20):
    """A stout spine standing in front of a dorsal, rooted in the back `ahead` of the fin and leaning back to meet its
    leading edge at `k` of its height (v13: it lay along the edge as a pale stripe)."""
    le0, le1 = fin[0]["le"], fin[-1]["le"]
    root = (0.0, le0[1] - ahead, BODY.top_z(le0[1] - ahead) - 0.08)
    tip = geo.add(geo.lerp(le0, le1, k), (0.0, -0.10, 0.04))
    return root, tip


# (root inside the back, tip, bone)
SPINES = [_spine(DORSAL) + ("Dorsal",), _spine(DORSAL2) + ("Dorsal2",)]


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
    for root, tip, bone in SPINES:
        # A solid horn of a spine (studkit.shark.solid_tooth, "blade"): a four-sided spike, twice as thick as the
        # flat wedge it was.
        d = geo.sub(tip, root)
        fwd = geo.norm((0.0, -d[2], d[1]))  # square to the spine, toward the snout
        solid_tooth(mb, root, (1.0, 0.0, 0.0), d, fwd, 0.30, geo.length(d), (0.15, 0.17), {bone: 1.0}, form="blade",
                    parts=("spine", "spine"))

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
    # Small points at the front and flat, square-ended crushers behind them in
    # both rows, as a horn shark's are (v9: the upper row was all points).
    # v13: bigger and fewer. The pointed front teeth are solid blades, thick at the root; the squared crushers
    # behind them stay flat plates (TOOTH_STYLE: a squared tooth is the plate whatever its form).
    SHARK.build_head(mb, part, upper=(0.14, 0.15), lower=(0.17, 0.17), bite='overbite', shrink=0.2,
                      upper_style=dict(form="blade", thick=0.6, tip=0.6, tip_front=0.0),
                      lower_style=dict(form="blade", thick=0.6, tip=0.7, tip_front=0.0))
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five small slits, the last three over the pectoral fin, built as
    # thin dark plates on the skin so the plates under them can share the tiles.
    SHARK.gills(mb, (-2.92, -2.80, -2.68, -2.56, -2.45), z=0.10 + RISE(-2.68), length=0.30,
                sizes=(0.8, 0.85, 0.85, 0.8, 0.7), lean=6, flap=0.016, drop=0.08, stamp=False, slit="gill_slit")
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
    fin_bone("Dorsal2", DORSAL2, "Spine2"),
])

# ---------------------------------------------------------------- sheets

swing, cam = SHARK.swing, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)


def at(x, y, z):
    """A focus point drawn on the old, straight body, moved with the squash and the bend."""
    return SHARK.at(x, _short(y), z + RISE(_short(y)))


CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.2), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=14.0 * SCALE, height=0.8 * SCALE, target=at(0, 0, 0.2))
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
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (6, 0, -6), "Jaw": (10, 0, 0)}, swing(18, False)),
            focus=at(0, -1.0, 0.3), camera=cam(11.0, 1.0), phone_px=(96, 48))
# The gameplay camera follows behind the player's own shark: the horns and the
# spined dorsals have to read from here.
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, -0.6, 0.4), camera=cam(10.0, 3.2))
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.1, 0.45), camera=cam(4.0, 0.5))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.3, 0.3), camera=cam(4.8, 0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -3.0, 0.3),
         camera=cam(5.6, 0.7)),
    dict(label="BITE", pose={"Root": (-10, 0, 30), "Jaw": (GAPE, 0, 0)}, focus=at(0, -3.4, -0.1), camera=cam(4.6, 0.8)),
    # The deep mouth, wide open (studkit.shark, deep_mouth). These focus points are on the bent body as built
    # (SHARK.at), since the mouth line already drops with it; the cameras stand back far enough for the tall head.
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY),
         focus=SHARK.at(0, -3.55, -0.22), camera=cam(6.4, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY),
         focus=SHARK.at(0, -3.55, -0.22), camera=cam(6.4, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY),
         focus=SHARK.at(0, -3.20, -0.16), camera=cam(6.8, 0.15)),
    dict(label="FROM ABOVE", pose={"Root": (0, 0, 180)}, focus=at(0, -2.0, 0.6), camera=cam(4.6, 5.0)),
    dict(label="FLANK", pose={"Root": (0, 0, 90)}, focus=at(0, -0.6, 0.4), camera=cam(6.4, 0.6)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 2.6, 0.3), camera=cam(7.0, 0.9)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.0, 0.2), camera=cam(13.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark', 'fin_spines': True}
