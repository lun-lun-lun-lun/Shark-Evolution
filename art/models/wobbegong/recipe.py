"""Wobbegong: a Small (S) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own. Drawn at the template's scale and built at
2.12 times it (S), on shared stud tiles.

The real wobbegong (Orectolobus) is a carpet shark that lies flat on the
seabed in disguise: a broad, flat head ringed by a fringe of branching skin
flaps (its "beard"), a wide mouth at the front, small eyes on top, blotchy
camouflage saddles, big rounded fins and both dorsals far back on a short
tail. The design pushes those, following reports/Shark character design
appeal.md:
- Signature: the frilly beard, tassels all round the front and sides of the
  head.
- Outline (v6, pushed past the real shark): a low, front-heavy rug. The
  frying pan of a head is a quarter wider, the shoulders hump up behind it,
  stubborn, the belly lies flat, and the tail is short and thick. The
  pectorals and pelvics are enormous round paddles spread almost flat (the
  angel shark's are pointed wings). Toned down: small rounded dorsals far
  back and a short, low tail fin.
- Camouflage: dark saddles across the back and pale blotches (whole plates),
  over sandy tan, and mossy green eyes on top of the head.
- Eyes and brows (v7): small, square-cornered eyes under a flat, heavy lid,
  slit pupils with one glint in a mossy iris lit yellow-green round the slit,
  glancing down, and short, bushy brows like its beard, turned in a little:
  stubborn and unimpressed, never mean.
- Mouth (v9): a deep mouth with light gums, a thin pink line and one spare row
  behind each front row, a trough of a lower jaw, fleshy corners and a ridged
  throat into black; long hooked fangs at the front, small teeth behind.
- v14 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): the head two fifths wider
  than the real shark's (it was a quarter), a pan that pinches in to the neck;
  a frog mouth right at its front edge, running back under the eyes, over a
  deep slab of a lower jaw; 55 solid daggers curving in, where it had some 130
  bristles, with two upper fangs standing between three lower ones; and the
  beard grown: the lobes half again as long, every other one forked, parted in
  front so the fangs show, and seven more on the chin that swing with the jaw.

Size (proposed): 16.2 studs. Axes: the shark faces -Y, +Z is up, and its left
side is +X.
"""
import random

from studkit import body, geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, station

NAME = "wobbegong"
OBJECT_NAME = "Wobbegong"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Shaggy Stubborn (tough): unimpressed flat, heavy lids over small slit-pupil ambush eyes, bushy "
               "brows like its beard, a flat mouth in its beard with two upper and three lower fangs peeking out")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 97
SCALE = 2.122002  # S, its biggest size: two steps of 1.2 x 3.2^(1/6) above the lemon shark's (user, 2026-10-31)
TILE = 1.2  # shared stud tile size in built studs

PALETTE = {
    "body": (196, 168, 120),     # sandy tan
    "back": (180, 152, 108),
    "head": (196, 168, 120),
    "saddle": (110, 84, 60),     # dark camouflage saddles
    "blotch": (232, 214, 172),   # pale blotches
    "ledge": (164, 136, 96),
    "belly": (240, 230, 206),
    "jaw": (236, 226, 200),
    "gills": (196, 168, 120),
    "fin": (180, 152, 108),
    "fin_tip": (180, 152, 108),
    "fringe": (160, 126, 84),    # the beard's tassels
    "fringe_side": (136, 104, 68),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (116, 144, 44),  # mossy green
    "eye_ring": (190, 200, 72),  # lit yellow-green round the slit, like a reef ambusher's
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),
    "brow": (118, 88, 58),       # bushy, a shade darker than the beard's tassels
    "lid": (196, 168, 120),
    "lash": (90, 68, 48),
    "gum": (190, 118, 126),      # a thin line of dull flesh-pink gum (light gums)
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow",
                 "lid", "lash", "mouth", "tongue", "fringe", "fringe_side", "gum", "gullet"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "saddle", "blotch", "ledge", "belly", "jaw", "fin",
                                    "fin_tip"], variants=3, seed=SEED, ngons=True)

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "head": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "saddle": dict(field=dict(_FIELD, chance=1.0), alpha=(0.65, 0.95)),
    "blotch": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "ledge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: a broad, flat head,
# wide even at its front edge, the mouth right at that edge over a deep slab of
# a lower jaw (v14), on a body that tapers to a short tail.
_REAL = [
    station(-3.97, 0.64, 0.05, -0.16),  # the broad front edge
    station(-3.90, 0.95, 0.09, -0.26),
    station(-3.80, 1.10, 0.12, -0.34),  # front of the mouth, right behind the edge
    station(-3.55, 1.20, 0.17, -0.38),  # the jaw: a deep slab for the fangs to stand in
    station(-3.28, 1.24, 0.21, -0.38),
    station(-3.02, 1.22, 0.25, -0.34),  # mouth corner, under the eye
    station(-2.62, 1.08, 0.28, -0.28),
    station(-2.20, 0.96, 0.31, -0.25),
    station(-1.70, 0.90, 0.33, -0.26),
    station(-1.10, 0.82, 0.33, -0.25),
    station(-0.50, 0.70, 0.31, -0.23),
    station(0.10, 0.58, 0.29, -0.21),
    station(0.70, 0.46, 0.27, -0.18),
    station(1.30, 0.36, 0.25, -0.15),
    station(1.90, 0.28, 0.23, -0.12),
    station(2.40, 0.21, 0.21, -0.09),
    station(2.85, 0.15, 0.19, -0.06),
    station(3.20, 0.10, 0.17, -0.03),
    # The tail runs on into the low tail fin and tapers out inside it.
    station(3.45, 0.05, 0.16, 0.00),
    station(3.58, 0.02, 0.15, 0.02),
]
# The Shaggy Stubborn, pushed past the real shark (style.md, "Silhouettes"):
# a low, front-heavy rug. The head is two fifths wider (v14; it was a quarter),
# a round frying pan that pinches in to the neck behind it; the shoulders hump
# up a little behind a lowered head; the belly lies flat; and the tail is a
# fifth shorter and a third to a half thicker, a stubby carpet shark's.
WIDE = curve([(-3.97, 1.30), (-3.28, 1.42), (-3.02, 1.38), (-2.62, 1.12), (-2.20, 1.0), (-0.80, 0.96)])
THICK = curve([(0.10, 1.0), (1.30, 1.30), (2.85, 1.55)])
SHORT = (0.70, 0.80)  # behind y=0.70, every length times 0.80


def shorten(y):
    return y if y <= SHORT[0] else SHORT[0] + (y - SHORT[0]) * SHORT[1]


def resample(stations, ys):
    """The stations' shape at ys, along smooth curves through them: dense
    stations, so the bumps and the bend come out as curves, not as a tent."""
    w = curve([(st["y"], st["w"]) for st in stations])
    top = curve([(st["y"], st["zc"] + st["h"]) for st in stations])
    bottom = curve([(st["y"], st["zc"] - st["h"]) for st in stations])
    return [station(y, w(y), top(y), bottom(y)) for y in ys]


_SQUAT = [dict(st, y=shorten(st["y"]), w=st["w"] * WIDE(st["y"]) * THICK(st["y"]), h=st["h"] * THICK(st["y"]))
          for st in _REAL]
_BODY_YS = [-2.74, -2.44, -2.16, -1.88, -1.60, -1.30, -1.00, -0.68, -0.36, -0.04, 0.28, 0.60, 0.92, 1.22,
            1.52, 1.80, 2.06, 2.30, 2.52, 2.70, 2.84, 2.93, 3.00]
RISE = curve([(-3.95, -0.07), (-2.90, -0.02), (-2.0, 0.0), (1.5, 0.0), (3.0, 0.03)])
STATIONS = bend(sculpt(_SQUAT[:6] + resample(_SQUAT[5:], _BODY_YS),
                       [("top", -1.85, 1.45, 0.16), ("bottom", -1.40, 1.30, 0.03)]), RISE)
# A wide frog mouth right at the front edge of the head, running back under the eyes.
MOUTH = lift([(-3.80, -0.03), (-3.55, -0.07), (-3.28, -0.10), (-3.02, -0.09), (-2.86, -0.07)], RISE)
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal and menacing"): the lower jaw a trough, fleshy
# corners, and a ridged throat into black. Light gums, a thin pink line and one
# spare row folded behind each front row: the stubborn ambusher is tough, not a
# villain, so it gets less than the hunters' thick Jaws gums ("doesnt need to
# have gums or thick gums for all sharks"). Painted darker the deeper it goes
# (DEEP_PARTS), red at the lips, then dark, then black.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and nothing
# opens where they were: side_walls=False leaves them out.
DEEP = dict(gums="light", side_walls=False,
            parts=dict(palate=("bag", "gullet"), gum_in=("mouth", "bag"), ridge=("mouth", "bag"),
                       wall=("mouth", "bag", "gullet"), floor=("bag", "gullet"), tongue="bag", lining="gullet",
                       arch="bag", throat="gullet", gullet="gullet", fold="gum"))
# The blink lids wait hidden in the head behind the eyes (lid_park). With the
# mouth open wide they poked through its roof like two tusks, and out of the
# cheek from the side, so they wait higher (lid_shift, drawn studs: inward,
# back, up) and close as before.
LIDS = (0.0, 0.08, 0.15)
# Small eyes on top of the head, facing up and out; the head is thin, so the
# lids wait a short way behind the eyes (lid_park), where the head still hides them.
# Eyes (style.md, "Personality"): the Shaggy Stubborn's, unimpressed but not
# mean. Small, square-cornered ambush eyes under a flat, heavy upper lid that
# covers half the eye, slit pupils with one glint in a mossy iris lit
# yellow-green round the slit, and short, bushy brows like its beard, low and
# turned in a little: stubborn.
SHARK = Shark(STATIONS, MOUTH, corner=-3.02, eye=(-3.08, 0.19 + RISE(-3.08), 0.15),
              joints=[shorten(y) for y in (-2.96, -1.50, -0.20, 1.00, 2.10, 2.90)], tail_end=shorten(3.40),
              eye_turn=(-0.10, 0.10), iris=0.66, brow_half=(0.17, 0.05, 0.06), brow_lift=-0.11,
              brow_tilt=-6.0, lid_park=0.30, scale=SCALE, tile=TILE, arch=0.2, chin=0.92, pupil=0.30, pupil_aspect=0.42,
              gaze=(0.3, -0.5), lid_rest=(0.42, 0.0), lid_tilt=(3.0, 0.0), palate_lip="gum", gape=70,
              eye_aspect=1.15, eye_round=0.28, sparkle=1, iris_ring=0.70, brow_tufts=3, brow_taper=1.1,
              deep_mouth=DEEP, lid_shift=LIDS, slot_close=0.25, hinge=(0.5, 0.5, 0.5),
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
# brow_lift puts the brows on the head just inside the eyes, clear of them when
# they swing: any higher, and the flat head's top pulls them in to its middle.
BODY = SHARK.body
TAIL_END = STATIONS[-1]["y"]


def _on_head(p, *_):
    """A head part's weights: it rides whichever jaw carries the skin under it (studkit.shark.Shark.jaw_mix)."""
    return SHARK.jaw_mix({"Head": 1.0}, p)
HEAD_END = -2.96
GILLS = (-2.96, -2.36)
SADDLES = ((-2.62, -2.20), (-1.70, -1.10), (-0.50, 0.10), (0.70, 1.30), (1.90, 2.40), (2.85, 3.20))
SADDLES = tuple((shorten(a), shorten(b)) for a, b in SADDLES)  # where they lie on the shorter tail
BLOTCH_CHANCE = 0.14


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if kind == "bottom" or (kind == "side" and k >= 5):
        return "belly"
    if kind == "side" and GILLS[0] < y < GILLS[1] and k in (3, 4):
        return "gills"
    if kind == "side" and k == 4:
        return "ledge"
    upper = kind == "top" or k <= 2
    if upper and any(a < y < b for a, b in SADDLES) and (i + j) % 2 == 0:
        return "saddle"  # checkered, so the saddles read as blotches, not the zebra shark's stripes
    if y < HEAD_END:
        return "head"
    if random.Random(SEED * 7919 + i * 101 + j).random() < BLOTCH_CHANCE:
        return "blotch"
    return "back" if upper else "body"


# The beard: (y, length) of the lobes down each side of the head, front to
# back. Broad and blunt, and angled out: long thin ones read as legs. v14: half
# again as long, every other one forked (a second, smaller lobe beside it, as
# the real shark's skin flaps branch), the four across the front edge parted in
# the middle so the fangs show between them, and a real beard: five lobes on
# the chin, under the lower lip, that swing with the jaw.
TASSELS = [(-3.93, 0.20), (-3.84, 0.30), (-3.73, 0.22), (-3.61, 0.32), (-3.49, 0.22), (-3.37, 0.30),
           (-3.25, 0.22), (-3.13, 0.26)]
FRINGE = ("fringe", "fringe_side")


def _beard(mb):
    """Branching skin flaps all round the front and sides of the head, as
    blocky tassels hanging down and out from its lower edge."""
    for s in (1, -1):
        for k, (y, length) in enumerate(TASSELS):
            p = BODY.params_at(y)
            z = p["zc"] + 0.10 * p["h"]
            x = BODY.surface_x(y, z) * 0.97
            out = geo.norm((s * 1.0, -0.6 if k < 2 else 0.0, 0.0))
            down = geo.norm(geo.add(out, (0.0, 0.0, -0.8)))
            along = geo.norm(geo.cross(down, out))
            geo.tooth(mb, (x * s, y, z), along, down, out, 0.17, length, 0.06, _on_head, parts=FRINGE, tip=0.6)
            if k % 2 == 1:  # forked: a smaller lobe off its back edge, splayed further out
                fork = geo.norm(geo.add(out, (0.0, 0.35, -0.35)))
                geo.tooth(mb, (x * s, y + 0.06, z), geo.norm(geo.cross(fork, out)), fork, out, 0.11, length * 0.62,
                          0.05, _on_head, parts=FRINGE, tip=0.6)
    y = STATIONS[0]["y"] + 0.02
    z = BODY.params_at(y)["zc"]
    for x, length in ((-0.62, 0.19), (-0.30, 0.14), (0.30, 0.14), (0.62, 0.19)):  # across the front edge
        geo.tooth(mb, (x, y, z), (1, 0, 0), geo.norm((0.3 * x, -1.0, -0.7)), (0, -1, 0), 0.16, length, 0.06,
                  _on_head, parts=FRINGE, tip=0.6)


def _chin_beard(mb):
    """The beard proper: lobes on the chin under the lower lip, on the Jaw bone. Each is rooted just under the
    lip where the lip is at its x: rooted at the middle's depth, the outer ones hung in the water ahead of the
    chin, which rounds away under the corners."""
    _top_lip, jaw = SHARK.lips()
    front = sorted(q for q in jaw if q[1] < SHARK.front - 0.01)  # the lip across the front, by x

    def lip(x):
        for a, b in zip(front, front[1:]):
            if a[0] <= x <= b[0]:
                t = (x - a[0]) / max(1e-9, b[0] - a[0])
                return geo.lerp(a, b, t)
        return front[0] if x < front[0][0] else front[-1]

    # Short, broad and jutting forward, like the lobes over them: hanging straight down they read as legs.
    for x, length in ((-1.08, 0.13), (-0.72, 0.20), (-0.36, 0.14), (0.0, 0.24), (0.36, 0.14), (0.72, 0.20),
                      (1.08, 0.13)):
        q = lip(x)
        geo.tooth(mb, (q[0], q[1] + 0.035, q[2] - 0.045), (1, 0, 0), geo.norm((0.3 * x, -0.85, -0.75)), (0, -1, 0),
                  0.19, length + 0.03, 0.06, {"Jaw": 1.0}, parts=FRINGE, tip=0.6)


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


# The rug's fins: enormous round paddles of pectorals and pelvics spread
# almost flat, as if pressed to the seabed (round where the angel shark's are
# pointed wings), and small rounded dorsals far back, toned down.
# The pectoral's root is set deep (0.15): the head narrows into the neck
# under it, and a shallower root's middle stood off the body.
PECTORAL = curved_fin(_flank(-2.80, -0.30, 0.15), _flank(-1.62, -0.42, 0.15), (2.58, -2.06, _zc(-2.2) - 0.20),
                      bow=0.12, hollow=-0.36, tip_chord=0.56, thick=(0.18, 0.05))  # left (+X): an enormous round paddle
PELVIC = curved_fin(_flank(-0.42, -0.42), _flank(0.40, -0.48), (1.62, 0.20, _zc(0.0) - 0.17), bow=0.10,
                    hollow=-0.32, tip_chord=0.42, thick=(0.16, 0.05))  # left (+X): a big round paddle
DORSAL = curved_fin(_top(shorten(1.36)), _top(shorten(1.88)), (0, shorten(1.72), BODY.top_z(shorten(1.62)) + 0.36),
                    n=4, bow=0.08, hollow=-0.12, tip_chord=0.12, thick=(0.15, 0.05))  # small, far back
DORSAL2 = curved_fin(_top(shorten(2.24)), _top(shorten(2.72)), (0, shorten(2.60), BODY.top_z(shorten(2.48)) + 0.30),
                     n=3, bow=0.06, hollow=-0.10, tip_chord=0.10, thick=(0.13, 0.04))  # smaller still
CAUDAL_UPPER = curved_fin(_top(shorten(2.95), 0.03), (0, TAIL_END - 0.02, _zc(TAIL_END) + 0.03),
                          (0, TAIL_END + 0.40, _zc(TAIL_END) + 0.26), n=4, bow=0.06, hollow=-0.18, tip_chord=0.16,
                          thick=(0.13, 0.05))  # short and low
CAUDAL_LOWER = curved_fin(_under(shorten(3.10), 0.03), (0, TAIL_END - 0.02, _zc(TAIL_END) - 0.01),
                          (0, TAIL_END + 0.24, _zc(TAIL_END) - 0.20), n=3, bow=0.05, hollow=-0.12, tip_chord=0.10,
                          thick=(0.11, 0.04))  # a small fold under the end of the tail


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
    # Small, even teeth along the wide jaws and long fangs at the front, as a
    # real wobbegong's: v9 (user, 2026-10-31: "teeth shapes specifc to the
    # shark") makes the fangs longer and hooks every tooth back into the mouth,
    # an ambusher's grip.
    # v14: solid daggers, curving in toward the throat, a third as many and twice the size, on a deep slab of a
    # jaw; the fangs at the front still the longest.
    T = dict(form="dagger", thick=0.6, bend=0.3)
    SHARK.build_head(mb, part, upper=(0.135, 0.14), lower=(0.135, 0.12), bite='grin', shrink=0.15,
                      upper_style=dict(T, fangs=2, fang_scale=1.5, hook=6),
                      lower_style=dict(T, fangs=3, fang_scale=2.2, hook=10, square=True, stand=0.5))
    _beard(mb)
    _chin_beard(mb)
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five small slits on the flat head's side.
    SHARK.gills(mb, (-2.90, -2.80, -2.70, -2.60, -2.50), z=0.0 + RISE(-2.70), length=0.16, width=0.035,
                sizes=(0.75, 0.8, 0.8, 0.75, 0.7), lean=4, flap=0.014)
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

swing, at, cam = SHARK.swing, SHARK.at, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)

CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, -0.3, 0.0), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=14.0 * SCALE, height=0.8 * SCALE, target=at(0, -0.3, 0.0))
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
# A flat shark carries its eyes on top, so the hero shot looks down a little.
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (0, 0, -6), "Jaw": (10, 0, 0)}, swing(18, False)),
            focus=at(0, -1.0, 0.0), camera=cam(11.0, 3.6), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, -0.4, 0.1), camera=cam(10.0, 3.2))
EXPRESSIONS = SHARK.expressions(focus=at(*lift((0, -3.2, 0.1), RISE)), camera=cam(4.0, 1.2))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(*lift((0, -3.4, 0.0), RISE)), camera=cam(5.4, 1.0)),
    dict(label="BEARD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(*lift((0, -3.3, -0.1), RISE)),
         camera=cam(4.6, 0.6)),
    # The deep mouth, wide open (studkit.shark, deep_mouth), framed for the wide, flat head.
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -3.45, -0.55),
         camera=cam(7.6, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -3.45, -0.55),
         camera=cam(7.8, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -3.06, -0.50),
         camera=cam(6.6, 0.15)),
    dict(label="FROM ABOVE", pose={"Root": (0, 0, 180)}, focus=at(0, -0.7, 0.1), camera=cam(6.0, 9.0)),
    dict(label="FLANK", pose={"Root": (0, 0, 90)}, focus=at(0, 0.0, 0.0), camera=cam(6.6, 1.0)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 2.4, 0.2), camera=cam(6.0, 1.0)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, -0.3, 0.0), camera=cam(13.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark', 'view': {'turn': (28, 0, 36), 'back': (28, 0, -56), 'height': 0.2}}
