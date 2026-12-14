"""Helicoprion: an Extra Extra Large (XXL) player shark, in the advanced stud style.

The prehistoric "buzz-saw shark", built from general reconstructions, with no
references downloaded, on the lemon shark's rig through studkit.shark (the
same bones, face rig and mouth machinery) on a body of its own. Drawn at the
template's scale and built at 9.56 times it, since each tier is
1.2 x 3.2^(1/6) times the one below (user, 2026-10-31), on shared stud tiles
of 3.4 studs, one set per part, with its triangles and other small faces on
the tiles too.

Helicoprion is known from its tooth whorl: a spiral of teeth set in the middle
of the lower jaw. It was a eugeneodont, a relative of the ratfishes rather
than a true shark, and reconstructions give it a long, pointed snout, one
dorsal fin, no pelvic or anal fins and a crescent tail. Following
reports/Shark character design appeal.md (the adult band: smaller eyes, brows
in a V):
- Signature: the saw. A bone-white wheel of teeth sticks out of its chin, on
  its own bone so a bite can spin it.
- Outline (v6, pushed into an odd one for the Puzzle): a high, domed
  forehead over the long, pointed snout and the deep chin that holds the
  saw; a slim body whose tail curls up and over like a question mark, its
  upper lobe hooking forward. A quirky fin set, still clearly fins: one
  upright dorsal whose tip flicks forward like a breaking wave, and big,
  round gull-wing pectorals like its ratfish kin's. Toned down: a short lower
  tail lobe, and, as in reconstructions, no second dorsal, pelvic or anal
  fins.
- Deep teal over a pale belly and darker fin tips.
- Eyes and brows (v7, user, 2026-10-31: eyes per shark): quizzical. Big,
  round eyes rolled up and away in thought, medium pupils with two glints, a
  green iris with a yellow ring round the pupil; the near (right) brow cocked
  high in an arch, the left one low and squinting.
- Pattern: dark chevrons down the flanks, stepped bands pointing back like the
  turns of its tooth whorl.
- Gills: one gill cover with a single slit behind it, as on the ratfish, its
  living kin. The slit is built as a thin dark plate on the skin (v8), so the
  plates under it share the stud tiles. The cover is wider than a tile, so
  it's a flat plate in the skin's colour, studless as before.
- Mouth (v9): a deep mouth with light gums, a thin pink gum line and one
  spare row: the Puzzle is a trickster, not a brute, so its small teeth and
  lopsided grin stay, and the whorl stays the signature. Open, the lower jaw
  is a trough with the saw standing up out of its middle, with fleshy
  corners and a ridged throat into black.
- v14 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): the whorl is a spiral, as
  the fossils are, where it was a wheel. Its bone grows round one turn and
  its 11 teeth with it, solid blades from 0.2 to 0.47 drawn studs tall (were
  16 flat wedges of 0.17), so the newest and biggest stands beside the
  oldest across a step like a snail shell's mouth, and the turn before shows
  as small teeth lying on the bone's faces. It stands in the tip of a lower
  jaw a third longer, its biggest blades leading under the snout, the middle
  ones under the chin and the small ones up in the mouth. The jaw has no
  other teeth, as on the real animal, and the upper row is fewer small solid
  blades. The body tapers longer and thinner to the curled tail, and the
  snout is a little longer. Still on the Saw bone, so a bite spins it.

Size (proposed): 75.9 studs. Axes: the shark faces -Y, +Z is up, and its
left side is +X.
"""
import math

from studkit import body, geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, mirror, pose, sculpt, solid_tooth, station

NAME = "helicoprion"
OBJECT_NAME = "Helicoprion"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Puzzle (trickster): odd and quizzical, one brow cocked high in an arch, round green eyes rolled "
               "up in thought, a lopsided grin and a spinning saw")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 1151  # new stud patches: its old map was flagged (the user, 2026-11-06: "fix the flagged sharks and remaining risks"; AGENTS.md, "Uploading to Roblox")
FIXED_SEED = 151  # what its shape and chunks keep, so the mesh and SectionData stay as they were
SCALE = 9.555149  # XXL: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
TILE = 3.4  # shared stud tile size in built studs: big plates at XXL keep the triangles down

PALETTE = {
    "back": (30, 84, 92),        # deep teal
    "body": (44, 112, 118),
    "head": (44, 112, 118),
    "ledge": (34, 92, 100),
    "belly": (214, 232, 222),
    "jaw": (206, 226, 216),
    "fin": (36, 96, 104),
    "fin_tip": (20, 60, 68),
    "keel": (34, 92, 100),
    "saw": (104, 84, 62),        # the whorl's old, dark bone, so the white teeth stand out
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (46, 170, 80),   # green
    "eye_ring": (244, 224, 60),  # a yellow ring round the pupil
    "eye_pupil": (14, 12, 12),
    "eye_hi": (246, 244, 236),
    "brow": (14, 42, 48),
    "lid": (44, 112, 118),
    "lash": (12, 34, 38),
    "gum": (196, 112, 124),      # a thin, duller flesh-pink gum line (light gums)
    "gill_slit": (15, 39, 41),   # the slit, built as a thin dark plate on the skin
    "gill_cover": (44, 112, 118),  # the gill cover: a flat plate in the skin's colour, studless as before
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["saw", "bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi",
                 "brow", "lid", "lash", "mouth", "tongue", "gum", "gill_slit", "gill_cover", "gullet"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "ledge", "belly", "jaw", "fin", "fin_tip", "keel"],
                  variants=1, seed=SEED, ngons=True)  # one set of tiles: two outgrow the map at XXL

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.65, 0.95)  # studs show less on a dark body
_FAINT = (0.35, 0.60)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "head": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "ledge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "keel": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: a long, pointed snout
# over a deep chin that holds the saw, and a long body. The snout's stations
# sit closer than a tile, so no extra station lands ahead of the mouth.
_REAL = [
    station(-4.24, 0.05, 0.10, 0.02),  # the long, pointed snout
    station(-3.96, 0.17, 0.21, -0.08),
    station(-3.66, 0.30, 0.32, -0.18),
    station(-3.34, 0.43, 0.42, -0.40),  # front of the mouth (v14: a long lower jaw, its tip slim so the whorl shows)
    station(-3.00, 0.53, 0.52, -0.58),
    station(-2.70, 0.61, 0.60, -0.70),
    station(-2.40, 0.67, 0.67, -0.76),
    station(-2.10, 0.72, 0.73, -0.78),  # mouth corner
    station(-1.75, 0.76, 0.78, -0.76),
    station(-1.15, 0.79, 0.84, -0.72),
    station(-0.45, 0.78, 0.84, -0.66),
    station(0.25, 0.68, 0.76, -0.56),
    station(0.90, 0.53, 0.61, -0.42),
    station(1.50, 0.38, 0.46, -0.28),
    station(2.00, 0.26, 0.35, -0.18),
    station(2.38, 0.18, 0.28, -0.10),  # the tail stock, with a keel on each side
    station(2.66, 0.14, 0.24, -0.05),
    station(2.86, 0.10, 0.22, -0.01),
    station(3.00, 0.05, 0.21, 0.02),
    station(3.10, 0.03, 0.21, 0.02),
]


# The Puzzle's build, pushed into an odd one (style.md, "Silhouettes"): a high
# domed forehead over the long snout and the saw, a slim body, and a tail that
# curls up and over like a question mark. The rise is 0 over the head, so the
# face and the saw stay where they were.
def _widen(stations, f):
    return [dict(st, w=st["w"] * f(st["y"])) for st in stations]


RISE = curve([(-1.9, 0.0), (-0.2, -0.06), (1.0, 0.0), (1.9, 0.20), (2.5, 0.50), (3.1, 0.92)])
WIDTH = curve([(-2.0, 1.0), (-0.8, 0.90), (1.0, 0.86), (2.0, 0.84), (3.1, 0.90)])
STATIONS = bend(sculpt(_widen(_REAL, WIDTH), [("top", -2.52, 0.95, 0.52), ("top", -0.3, 1.8, -0.14),
                                              ("bottom", -0.2, 1.8, -0.08)]), RISE)
MOUTH = [(-3.34, -0.20), (-3.00, -0.30), (-2.70, -0.36), (-2.40, -0.40), (-2.10, -0.38), (-1.94, -0.32)]
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal and menacing"): the lower jaw a trough, fleshy corners
# and a ridged throat into black, painted darker the deeper it goes
# (DEEP_PARTS), as the great white's. Light gums, a thin gum line and one spare
# row: the Puzzle is a trickster, so it gets some of the menace but not the
# hunters' thick Jaws gums ("doesnt need to have gums or thick gums for all
# sharks").
# Here the palate's back edge runs from the lip a long way in outside the
# jaw, so in a big bite the skin wall from it down to the throat stood in
# the open mouth as a pale wall down each side (the user, 2026-10-31:
# "Remove the side mouth things on the sharks"): side_walls=False leaves
# them out; the throat and cheek close the mouth.
DEEP = dict(gums="light", side_walls=False,
            parts=dict(palate=("bag", "gullet"), gum_in=("mouth", "bag"), ridge=("mouth", "bag"),
                       wall=("mouth", "bag", "gullet"), floor=("bag", "gullet"), tongue="bag", lining="gullet",
                       arch="bag", throat="gullet", gullet="gullet", fold="gum"))
# Eyes: the Puzzle, quizzical. Big, round eyes rolled up and away in thought,
# medium pupils and two glints, a green iris with a yellow ring. One brow cocked
# high in an arch and the other low and squinting. brow_cock lifts only the
# left (+X) brow, which is the far one in every 3/4 view, so the arch is the
# base and brow_cock pulls the left one down instead: the raised brow is the
# near one, where it shows.
SHARK = Shark(STATIONS, MOUTH, corner=-2.10, eye=(-3.06, 0.20, 0.205), joints=[-1.85, -0.40, 0.55, 1.30, 1.95, 2.45],
              tail_end=2.86, brow_half=(0.22, 0.05, 0.055), brow_lift=0.16, brow_tilt=10.0, scale=SCALE, tile=TILE,
              pupil=0.28, gaze=(-0.3, 0.95), brow_cock=(-24.0, -0.13), rest_smile=(0.4, -0.2), chin=0.92,
              palate_lip="gum", gape=65, iris=0.56, eye_aspect=0.94, eye_round=0.55, sparkle=2, iris_ring=0.78,
              brow_curve=0.26, brow_end=0.08, brow_taper=0.7, deep_mouth=DEEP, hinge=(0.7, 0.5, 0.5),
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HEAD_END = -1.95

GILL_YS = (-1.84, -1.70, -1.56, -1.42, -1.30)
# Dark chevrons down the flanks (user, 2026-10-31: "give some sharks patterned
# bodies/fins, depends on the shark, pattern shouldnt be the same"):
# stepped bands pointing back, like the turns of its tooth whorl.
CHEVRONS = (GILL_YS[-1] + 0.15, SHARK.joints[4])

# The whorl (v14): a spiral, as the fossils are, not a wheel. Its bone grows from SAW_R[0] to SAW_R[1] round one
# turn, and its teeth with it, so the newest and biggest stands beside the oldest of the turn, a step like a snail
# shell's mouth; the turn before it shows as small teeth lying on the bone's faces.
SAW_C = (0.0, -3.20, -0.56)  # the whorl's centre, in the tip of the long lower jaw
SAW_R = (0.21, 0.52)
SAW_TEETH = 11
SAW_INNER = 9  # teeth of the turn before, on each face
SAW_START = math.radians(-25.0)  # where the newest tooth stands: 0 is straight ahead, 90 straight down
SAW_THICK = 0.14


def _saw_r(u):
    """The whorl's bone radius u turns along the spiral: 0 the outer turn's oldest end, 1 its newest."""
    return SAW_R[0] * (SAW_R[1] / SAW_R[0]) ** u


def _saw_at(u, r):
    """The point r from the whorl's centre at u turns along the spiral, and the directions out from the centre
    and along the spiral toward newer teeth there. The spiral winds from the newest tooth, up at the front, down
    under the chin and round the back."""
    a = SAW_START + (1.0 - u) * 2.0 * math.pi
    out = (0.0, -math.cos(a), -math.sin(a))
    newer = (0.0, -math.sin(a), math.cos(a))
    return (0.0, SAW_C[1] + out[1] * r, SAW_C[2] + out[2] * r), out, newer


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if kind == "bottom" or k >= 5:
        return "belly"
    if kind == "side" and 1 <= k <= 3 and CHEVRONS[0] < y < CHEVRONS[1] and (i + abs(k - 2)) % 3 == 0:
        return "fin_tip"  # a dark chevron
    if k == 4:
        return "ledge"
    if kind == "top" or k <= 1:
        return "head" if y < HEAD_END else "back"
    return "head" if y < HEAD_END else "body"


def _side(y, f, inset=0.04):
    """A point on the left flank at y, f of the way from the body's middle to its top (f > 0) or bottom
    (f < 0), set into the skin: it follows the body wherever the shape moves it."""
    p = BODY.params_at(y)
    z = p["zc"] + f * p["h"]
    return (BODY.surface_x(y, z) - inset, y, z)


def _top(y, inset=0.06):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


def _end(y, f):
    """A point on the midline at y, f of the way from the middle to the top or bottom: the tail lobes' roots."""
    p = BODY.params_at(y)
    return (0, y, p["zc"] + f * p["h"])


def _keel(y0, y1, out, t):
    """A keel along the tail stock's flank from y0 to y1, standing `out` off the skin."""
    def p(y, d):
        st = BODY.params_at(y)
        return (0.6 * st["w"] + d, y, st["zc"])
    return [dict(s=0.0, le=p(y0, 0.0), te=p(y1, 0.0), t=t[0]),
            dict(s=1.0, le=p(y0 + 0.20, out), te=p(y1 - 0.10, out), t=t[1])]


# A quirky fin set, still clearly fins: big round wings like its ratfish kin's,
# bent down at the elbow and up at the tips; one dorsal whose tip curls
# forward like a breaking wave; and the curled tail, its upper lobe hooking
# forward over the body like the top of a question mark. Like reconstructions,
# it has no second dorsal, pelvic or anal fins.
PECTORAL = curved_fin(_side(-1.86, -0.50), _side(-0.98, -0.60), (2.30, -0.92, -0.62), bow=0.10, hollow=-0.28,
                      tip_chord=0.34, thick=(0.18, 0.05), arc=(0.0, 0.0, -0.34))  # left (+X): a gull wing
DORSAL = curved_fin(_top(-1.00), _top(0.20), (0, -0.24, BODY.top_z(-0.4) + 1.56), n=7, bow=0.04, hollow=0.18,
                    tip_chord=0.10, thick=(0.20, 0.05), arc=(0.0, 0.40, 0.0))  # its tip flicks forward
KEEL = _keel(2.24, 2.92, 0.22, (0.08, 0.05))  # left keel (+X), mirrored for the right
CAUDAL_UPPER = curved_fin(_top(2.20, 0.02), _end(3.02, 0.2), (0, 2.62, BODY.top_z(2.9) + 1.82), n=7, bow=0.06,
                          hollow=0.10, tip_chord=0.12, thick=(0.18, 0.04), arc=(0.0, 0.92, 0.0))  # the curl
CAUDAL_LOWER = curved_fin(_under(2.40, 0.02), _end(3.04, -0.4), (0, 3.62, BODY.bottom_z(3.0) - 0.78), n=4,
                          bow=0.08, hollow=0.18, tip_chord=0.05, thick=(0.15, 0.04))  # short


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
        geo.fin(mb, mirror(KEEL, s), lambda p, sp: SHARK.weights(p), parts=("keel", "keel"), hint=(0, 0, 1),
                name="keel", tile=t, cut_edges=True)
    geo.fin(mb, DORSAL, lambda p, sp: SHARK.weights(p) if sp < 0.2 else {"Dorsal": 1.0},
            hint=(1, 0, 0), tip_s=0.75, name="dorsal", tile=t, cut_edges=True)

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


def _saw(mb):
    """The whorl: a spiral of bone in the jaw's midline with a blade on every step of its outer turn, each bigger
    than the last, on its own bone (Saw, along X) so a bite can spin it. Its top sits up inside the head while the
    mouth is shut; the front and the bottom stick out of the chin."""
    w = {"Saw": 1.0}
    half = (SAW_THICK * 0.5, 0.0, 0.0)
    n = 20
    rim = [_saw_at(k / n, _saw_r(k / n))[0] for k in range(n + 1)]
    sides = []
    for s in (1, -1):
        hub = mb.vert(geo.add(SAW_C, geo.mul(half, s)), w)
        ring = [mb.vert(geo.add(q, geo.mul(half, s)), w) for q in rim]
        for k in range(n):
            mb.face([hub, ring[k], ring[k + 1]], "saw", outward=(s, 0, 0), prism="saw")
        sides.append(ring)
    left, right = sides
    for k in range(n):
        mid = geo.lerp(rim[k], rim[k + 1], 0.5)
        mb.face([left[k], left[k + 1], right[k + 1], right[k]], "saw", outward=geo.sub(mid, SAW_C), prism="saw")
    mb.face([left[n], left[0], right[0], right[n]], "saw", outward=_saw_at(1.0, 1.0)[2], prism="saw")  # the step
    # The outer turn's blades: solid, thick as the bone, each raked a little toward the newer end.
    for k in range(SAW_TEETH):
        u = (k + 0.5) / SAW_TEETH
        r = _saw_r(u)
        root, out, newer = _saw_at(u, r - 0.02)
        solid_tooth(mb, root, newer, geo.norm(geo.add(out, geo.mul(newer, 0.22))), (1, 0, 0),
                    2.0 * math.pi * r / SAW_TEETH * 0.98, 0.90 * r, (SAW_THICK * 0.5, SAW_THICK * 0.5), w,
                    parts=("tooth", "tooth_side"))
    # The turn before: small teeth lying on the bone's faces, so the spiral reads from the side.
    for s in (1, -1):
        for k in range(SAW_INNER):
            u = (k + 0.5) / SAW_INNER - 1.0
            r = _saw_r(u)
            x = (s * (SAW_THICK * 0.5 + 0.004), 0.0, 0.0)
            c, out, newer = _saw_at(u, r)
            wide = 2.0 * math.pi * r / SAW_INNER * 0.42
            tri = [geo.add(geo.sub(c, geo.mul(newer, wide)), x), geo.add(geo.add(c, geo.mul(newer, wide)), x),
                   geo.add(geo.add(c, geo.mul(geo.add(out, geo.mul(newer, 0.22)), 0.78 * r)), x)]
            mb.face([mb.vert(q, w) for q in tri], "tooth", outward=(s, 0, 0), prism="saw")


def build(mb):
    # No front teeth on the jaw, where the saw stands: the whorl is the signature, so the rows stay small (user,
    # 2026-10-31: "teeth shapes specifc to the shark"), and open, the saw stands up out of the trough's middle.
    # v14: the real animal had no teeth on its lower jaw but the whorl, so the lower row is left out altogether
    # (gap=1), and the upper row is fewer, small solid blades.
    SHARK.build_head(mb, part, upper=(0.12, 0.15), lower=(0.08, 0.12), bite='grin',
                     upper_style=dict(form="blade", thick=0.5), lower_style=dict(gap=1.0))
    _saw(mb)
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: One gill cover with a single slit behind it, as on the ratfish, its living kin.
    first = len(mb.faces)
    SHARK.gills(mb, GILL_YS, z=0.12 + RISE(-1.57), length=0.36, lean=4, flap=0.03, cover=True,
                stamp=False, slit="gill_slit")  # a built slit: a stamped one needs untiled plates, too big at XXL
    # The cover is wider than a tile, so on the tiles its studs came out 1.7 times too big: it's a flat plate in
    # the skin's colour instead, studless as it was before XXL grew (2026-10-31).
    for f in range(first, len(mb.faces)):
        if mb.parts[f] != "gill_slit":
            mb.parts[f] = "gill_cover"
    SHARK.finish(mb)


# ---------------------------------------------------------------- rig

BONES = SHARK.bones([
    fin_bone("TailUpper", CAUDAL_UPPER, "Tail"),
    fin_bone("TailLower", CAUDAL_LOWER, "Tail"),
    fin_bone("PectoralL", PECTORAL, "Chest", (0.0, 0.5)),
    fin_bone("PectoralL2", PECTORAL, "PectoralL", (0.5, 1.0)),
    fin_bone("PectoralR", mirror(PECTORAL, -1), "Chest", (0.0, 0.5)),
    fin_bone("PectoralR2", mirror(PECTORAL, -1), "PectoralR", (0.5, 1.0)),
    fin_bone("Dorsal", DORSAL, "Chest"),
    dict(name="Saw", head=SAW_C, tail=(0.3, SAW_C[1], SAW_C[2]), parent="Jaw"),  # spins about its own length
])

# ---------------------------------------------------------------- sheets

swing, at, cam = SHARK.swing, SHARK.at, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)
SPIN = {"Saw": (360.0 / SAW_TEETH / 2, 0, 0)}  # half a tooth on, about X (poses turn about armature axes)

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
    ("SAW BITE", pose({"Root": (-10, 0, 28), "Jaw": (GAPE, 0, 0)}, ANGRY, SPIN)),
    ("BIG BITE", pose({"Root": (-10, 0, 28)}, SHARK.chomp(), ANGRY)),  # both jaws: the upper swings up too
    ("FINS UP", pose({"Root": (-8, 0, 0)}, SHARK.fins_down(-28),
                     {"PectoralL2": (0, -18, 0), "PectoralR2": (0, 18, 0)})),
]
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (0, 0, -6), "Jaw": (14, 0, 0)}, swing(18, False)),
            focus=at(0, -0.6, 0.2), camera=cam(11.0, 0.8), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, 0.0, 0.5), camera=cam(10.0, 3.2))
_OPEN = at(0, SHARK.corner - 0.25, SHARK.mouth_z(SHARK.corner) - 0.35)  # the open mouth's middle, and the whorl
_FAR = 7.0 * (SHARK.corner - SHARK.front) / 0.94 * 1.3  # the pilots' framing, for a mouth this long with the whorl
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.0, 0.0), camera=cam(4.8, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.2, -0.45), camera=cam(6.8, 0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -2.9, -0.45),
         camera=cam(7.6, 0.6)),
    dict(label="SAW", pose={"Root": (0, 0, 90)}, focus=at(0, -3.1, -0.6), camera=cam(6.2, 0.2)),
    dict(label="SAW BITE", pose=pose({"Root": (-10, 0, 30), "Jaw": (GAPE, 0, 0)}, SPIN), focus=at(0, -2.8, -1.1),
         camera=cam(9.5, 0.8)),
    # The deep mouth, wide open (studkit.shark, deep_mouth), framed by the mouth's length as the pilots' are.
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=_OPEN,
         camera=cam(_FAR, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=_OPEN,
         camera=cam(_FAR, 0.5)),
    # From the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and head how it'd
    # make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY),
         focus=at(0, SHARK.corner + 0.2, SHARK.mouth_z(SHARK.corner) + 0.05), camera=cam(_FAR * 1.15 / 1.3, 0.15)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 2.8, 0.5 + RISE(2.8)), camera=cam(7.8, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.0, 0.3), camera=cam(13.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark', 'seed': FIXED_SEED}
