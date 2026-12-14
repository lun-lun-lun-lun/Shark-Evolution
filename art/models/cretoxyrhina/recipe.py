"""Cretoxyrhina: an Extra Extra Large (XXL) player shark, in the advanced stud style.

The prehistoric "ginsu shark", built from general reconstructions, with no
references downloaded, on the lemon shark's rig through studkit.shark (the
same bones, face rig and mouth machinery) on a body of its own. Drawn at the
template's scale and built at 9.56 times it, since each tier is
1.2 x 3.2^(1/6) times the one below (user, 2026-10-31), on shared stud tiles
of 3.4 studs, one set per part, with its triangles and other small faces on
the tiles too.

Cretoxyrhina mantelli hunted the seas of the Late Cretaceous. Its nickname
comes from its long, smooth, knife-like teeth, and reconstructions give it a
fast, powerful lamniform build. Following reports/Shark character design
appeal.md (the adult band: smaller eyes, brows in a V, a full row of teeth),
everything here is themed on knives:
- Signature: long blade teeth that hang over the closed jaw like knives, and
  fins edged in silver like blades.
- Outline (v6, the Ace as a jet, past the M-tier mako): a needle snout pushed
  far out; a slim fuselage, narrower than it is deep so it's still a blade
  from the front, deepest a third of the way back, with a fierce taper to the
  tier's thinnest tail stock between big keels. Fins like a fighter's, long,
  narrow and swept back hard: a tall, raked sickle of a dorsal, long scythe
  wings held out flat, and the tier's tallest, narrowest crescent. It flies
  almost straight, a tense arrow. Toned down: tiny second dorsal, pelvic and
  anal fins.
- Deep plum over lavender-white, silver fin edges and golden eyes.
- Eyes and brows (v7; user, 2026-10-31: eyes per shark): the Ace's focus.
  Very large, wide eyes narrowed to slits by lids above and below and tipped
  up hard at the back, cat's-slit pupils fixed ahead with one cool glint, a
  golden iris with an orange ring; thin, sharp brows in a shallow V that
  taper to a flick.
- Gills: five very long, straight slits, a fast lamniform's, built as thin
  dark plates on the skin (v8), so the plates under them share the stud
  tiles. The row rises toward the head with the colour line, so no slit
  crosses it.
- Mouth (v10): a deep mouth with realistic gums, the Jaws look, for the
  Ace, the tier's fiercest hunter after the King: thick pink gums carrying
  big, smooth blades between a great white's triangles and a mako's
  daggers, two spare rows folded behind each front row, a trough of a lower
  jaw, fleshy corners and a ridged throat into black.
- v15 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): the Ace pushed until it is
  no purple great white or mako. The needle snout runs further out over a
  deep jaw; the mouth is a third longer, its corner back behind the eye and
  its lips parted nearly to the corner; 12 solid upper blades (were 8 flat
  wedges) hang over the jaw, up to 0.45 drawn studs long where they were
  0.29, under a thinner gum so more of each shows, with 11 more on the jaw.
  A deep chest behind the jaw tapers to a tail stock thinner from every side,
  and the crescent is a sixth taller; the wings are longer and swept further
  back. No scars or torn fins: the Ace is clean.

Size (proposed): 84.5 studs. Axes: the shark faces -Y, +Z is up, and its
left side is +X.
"""
from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, gill_slit, mirror, pose, sculpt, station

NAME = "cretoxyrhina"
OBJECT_NAME = "Cretoxyrhina"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Ace (ace): sleek and focused, very large golden eyes narrowed to slits round slit pupils and "
               "tipped up at the back under thin, flicked brows, a straight mouth and long clean blades")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 1157  # new stud patches: its old map was flagged (the user, 2026-11-06: "fix the flagged sharks and remaining risks"; AGENTS.md, "Uploading to Roblox")
FIXED_SEED = 157  # what its shape and chunks keep, so the mesh and SectionData stay as they were
SCALE = 9.555149  # XXL: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
TILE = 3.4  # shared stud tile size in built studs: big plates at XXL keep the triangles down

PALETTE = {
    "back": (70, 46, 96),        # deep plum
    "body": (92, 64, 122),
    "head": (92, 64, 122),
    "ledge": (60, 40, 84),
    "belly": (228, 222, 238),
    "jaw": (222, 216, 234),
    "fin": (80, 56, 108),
    "fin_tip": (198, 194, 216),  # silver edges, like blades
    "keel": (60, 40, 84),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 250, 252),
    "tooth_side": (206, 210, 222),
    "eye_white": (250, 248, 240),
    "eye_iris": (252, 212, 40),  # golden yellow
    "eye_ring": (236, 116, 24),  # an orange ring round the slit
    "eye_pupil": (14, 12, 12),
    "eye_hi": (246, 244, 236),
    "brow": (32, 20, 46),
    "lid": (92, 64, 122),
    "lash": (28, 18, 40),
    "gum": (222, 110, 124),      # thick, wet, flesh-pink gums: the Jaws look (realistic gums)
    "gill_slit": (32, 22, 43),   # the slits, built as thin dark plates on the skin
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow",
                 "lid", "lash", "mouth", "tongue", "gum", "gill_slit", "gullet"]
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
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_FAINT),
    "keel": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: deeper than it is
# wide all along, so it's a blade from the front; a sharp conical snout, and
# a back that rises to the dorsal. The snout's stations sit closer than a
# tile, so no extra station lands ahead of the mouth.
_REAL = [
    station(-4.52, 0.04, 0.06, -0.02),  # the needle snout tip, pushed further out still (v15)
    station(-4.24, 0.11, 0.15, -0.09),
    station(-3.94, 0.20, 0.27, -0.19),
    station(-3.64, 0.29, 0.39, -0.32),
    station(-3.36, 0.38, 0.50, -0.52),  # front of the mouth: a deep jaw under it, for the blades to stand in
    station(-3.04, 0.48, 0.66, -0.72),
    station(-2.72, 0.57, 0.80, -0.84),
    station(-2.40, 0.63, 0.93, -0.90),
    station(-2.10, 0.67, 1.03, -0.92),  # mouth corner, back behind the eye
    station(-1.76, 0.70, 1.10, -0.92),
    station(-1.30, 0.72, 1.16, -0.90),  # the deep, narrow chest
    station(-0.78, 0.72, 1.14, -0.84),
    station(-0.12, 0.66, 1.04, -0.76),
    station(0.52, 0.56, 0.88, -0.62),
    station(1.10, 0.44, 0.70, -0.46),
    station(1.60, 0.33, 0.53, -0.32),
    station(2.02, 0.23, 0.39, -0.20),
    station(2.36, 0.17, 0.30, -0.10),  # the tail stock, with big keels
    station(2.62, 0.14, 0.25, -0.05),
    station(2.82, 0.10, 0.23, -0.01),
    station(2.96, 0.05, 0.22, 0.02),
    station(3.06, 0.03, 0.21, 0.02),
]


# The Ace's build, pushed into a jet (style.md, "Silhouettes"): a needle
# snout, a slim, narrow fuselage, deepest a third of the way back, and a fierce
# taper to the thinnest tail stock in the tier, between big keels. It flies
# almost straight: a tense arrow, the tail stock lifting a touch into the
# tail. The rise is 0 over the head, so the face stays where it was.
def _widen(stations, f):
    return [dict(st, w=st["w"] * f(st["y"])) for st in stations]


RISE = curve([(-1.8, 0.0), (0.2, -0.03), (1.6, 0.0), (2.4, 0.06), (3.06, 0.14)])
WIDTH = curve([(-2.3, 1.0), (-1.2, 0.94), (0.5, 0.88), (2.0, 0.86), (3.06, 0.86)])
# v15: a deep chest behind the jaw where the fuselage was slimmed all along, and the tail stock razor-thin from
# every side, so the chest is some six times as deep as the stock.
STATIONS = bend(sculpt(_widen(_REAL, WIDTH), [("top", -0.4, 2.0, -0.16), ("bottom", -1.1, 1.3, 0.12),
                                              ("bottom", 0.4, 1.4, -0.08),
                                              ("top", 1.9, 1.2, -0.13), ("bottom", 1.8, 1.2, -0.09),
                                              ("width", 1.9, 1.3, -0.06)]), RISE)
MOUTH = [(-3.36, -0.26), (-3.04, -0.38), (-2.72, -0.46), (-2.40, -0.48), (-2.10, -0.44), (-1.94, -0.38)]
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal and menacing"): the lower jaw a trough under thick,
# wet, flesh-pink gums, two spare rows folded behind each front row, fleshy
# corners, and a ridged throat into black. Realistic gums because the Ace is a
# fierce hunter, the Jaws look the user asked for ("the realistic gums read as
# more scary, menacing, or evil like jaws"), as on its kin the mako and the
# great white. Painted darker the deeper it goes (DEEP_PARTS), as theirs is.
# On this narrow head the palate's back edge runs from the lip 0.34 drawn
# studs in outside the jaw, so in a big bite the skin wall from it down to
# the throat stood in the open mouth as a pale wall down each side (the
# user, 2026-10-31: "Remove the side mouth things on the sharks"):
# side_walls=False leaves them out; the throat and cheek close the mouth.
# v15: the upper gum ridge is half a realistic one's (gum), so it hangs over less of each blade.
DEEP = dict(gums="realistic", side_walls=False, gum=0.14,
            parts=dict(palate=("bag", "gullet"), gum_in=("mouth", "bag"), ridge=("mouth", "bag"),
                       wall=("mouth", "bag", "gullet"), floor=("bag", "gullet"), tongue="bag", lining="gullet",
                       arch="bag", throat="gullet", gullet="gullet", fold="gum"))
# Eyes: the Ace's focus. Very large, wide eyes narrowed to slits by lids above
# and below, tipped up hard at the back, with cat's-slit pupils fixed ahead on
# the target and one cool glint; a golden iris with an orange ring. Thin,
# sharp brows in a shallow V, tapering to a flick at the back.
SHARK = Shark(STATIONS, MOUTH, corner=-2.10, eye=(-2.97, 0.26, 0.228), joints=[-1.95, -0.55, 0.45, 1.20, 1.80, 2.32],
              tail_end=2.82, brow_half=(0.26, 0.032, 0.05), brow_lift=0.05, brow_tilt=-5.0, scale=SCALE, tile=TILE,
              arch=0.45, chin=0.55, lip=0.18, pupil=0.36, pupil_aspect=0.30, gaze=(0.7, -0.3), lid_rest=(0.38, 0.27),
              lid_tilt=(8.0, 4.0), gape=72, eye_aspect=1.45, eye_round=0.24, eye_slant=14.0, sparkle=1,
              iris_ring=0.70, brow_end=0.24, brow_taper=0.35, deep_mouth=DEEP, slot_close=0.2,
              hinge=(0.55, 0.5, 0.5),
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HEAD_END = -2.00

GILL_YS = (-1.95, -1.81, -1.67, -1.53, -1.40)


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
            dict(s=1.0, le=p(y0 + 0.22, out), te=p(y1 - 0.10, out), t=t[1])]


# Fins like a fighter's: long, narrow and swept back hard. A tall, raked
# sickle of a dorsal, long scythe wings held out flat, big keels and the
# tallest, narrowest crescent in the tier; the small fins kept tiny.
PECTORAL = curved_fin(_side(-1.84, -0.50), _side(-1.26, -0.58), (2.86, 0.62, -1.40), bow=0.08, hollow=0.22,
                      tip_chord=0.05, thick=(0.17, 0.04), arc=(0.0, 0.0, -0.12))  # left (+X): a swept wing
DORSAL = curved_fin(_top(-1.26), _top(-0.42), (0, 0.98, BODY.top_z(-0.8) + 2.02), n=6, bow=0.10, hollow=0.26,
                    tip_chord=0.07, thick=(0.19, 0.04))  # raked back hard
DORSAL2 = curved_fin(_top(1.70, 0.03), _top(1.94, 0.03), (0, 1.98, BODY.top_z(1.86) + 0.20), n=3, bow=0.04,
                     hollow=0.14, tip_chord=0.04, thick=(0.09, 0.04))  # tiny
PELVIC = curved_fin(_side(1.08, -0.72), _side(1.34, -0.72), (0.52, 1.50, BODY.bottom_z(1.30) - 0.22), n=3,
                    bow=0.05, hollow=0.14, tip_chord=0.04, thick=(0.09, 0.03))  # left fin (+X): small
ANAL = curved_fin(_under(1.86, 0.03), _under(2.08, 0.03), (0, 2.10, BODY.bottom_z(2.00) - 0.16), n=3, bow=0.04,
                  hollow=0.12, tip_chord=0.03, thick=(0.08, 0.03))  # tiny
KEEL = _keel(2.16, 2.92, 0.30, (0.10, 0.05))  # left keel (+X), mirrored for the right: big
CAUDAL_UPPER = curved_fin(_top(2.34, 0.02), _end(2.98, 0.3), (0, 4.26, BODY.top_z(2.9) + 3.05), n=6, bow=0.10,
                          hollow=0.24, tip_chord=0.06, thick=(0.16, 0.04))  # a tall, narrow crescent
CAUDAL_LOWER = curved_fin(_under(2.40, 0.02), _end(3.00, -0.3), (0, 4.12, BODY.bottom_z(2.9) - 2.62), n=6,
                          bow=0.10, hollow=0.22, tip_chord=0.06, thick=(0.15, 0.04))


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
        geo.fin(mb, mirror(KEEL, s), lambda p, sp: SHARK.weights(p), parts=("keel", "keel"), hint=(0, 0, 1),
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


# The signature (user, 2026-10-31: "certain sharks (ex: Megalodon, great white) could do with bigger more
# exaggerated teeth or teeth shapes specifc to the shark"): the "ginsu shark's" big, smooth blades, between a
# great white's broad triangles (0.22 by 0.33) and a mako's slender daggers (0.07 by 0.28): long, as the Ace's
# daggers jut, but broad enough to cut. Smooth, so nothing crooked; each hooks a little into the mouth, as the
# mako's do, and the upper ones still lean toward the corners like knives (rake, a little less than before).
# v15: solid blades, thick at the root (form), fewer and bigger on a jaw deep enough for them, the biggest a
# little way round from the front (profile), the side ones kept big (shrink).
UPPER, LOWER = (0.23, 0.62), (0.19, 0.42)
STYLE = dict(rake=6, hook=10, form="blade", thick=0.45, profile=[(0.0, 0.85), (0.25, 1.0), (0.75, 0.85), (1.0, 0.5)])
# The lower row stands up from its lip, square to it (2026-11-01): leaning all the way out to the upper lip, the
# side teeth lay on the gum as slanted sticks, as the megalodon's did.
LOWER_STYLE = dict(hook=10, square=True, stand=0.35, form="blade", thick=0.45, profile=STYLE["profile"])


def build(mb):
    # Eight blades hanging over the closed jaw like knives (an overbite), and more on the jaw when it opens.
    SHARK.build_head(mb, part, upper=UPPER, lower=LOWER, bite='overbite', shrink=0.15, upper_style=STYLE,
                     lower_style=LOWER_STYLE)
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five very long, straight slits, a fast lamniform's. They're built (stamped ones need untiled plates,
    # too big at XXL), and a built slit bends onto the colour line's ledge where it crosses it, so the row rises
    # toward the head with the line: the front slit 0.08 higher, the back one where it was (2026-10-31).
    # v15: each slit is laid in two pieces where the kit lays three (the flank is nearly flat under them), which
    # pays for the bigger crescent in triangles.
    gz, sizes = 0.20 + RISE(-1.67), (0.95, 1.0, 1.0, 1.0, 0.92)
    SHARK.gills(mb, GILL_YS, z=gz, length=0.40, sizes=sizes, lean=3, flap=0.024, drop=0.08, stamp=False)
    for s in (1, -1):
        for k, y in enumerate(GILL_YS):
            zz = gz - 0.08 * k / (len(GILL_YS) - 1)
            pt, n = BODY.surface_frame(y, zz, side=s)
            gill_slit(mb, lambda yy, z2, s=s: BODY.surface_frame(yy, z2, side=s), pt, n, 0.40 * sizes[k], 0.04, 3, s,
                      SHARK.weights(pt), "gill_slit", segments=2)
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
    fin_bone("Dorsal2", DORSAL2, "Spine4"),
])

# ---------------------------------------------------------------- sheets

swing, at, cam = SHARK.swing, SHARK.at, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)

CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.3), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=14.0 * SCALE, height=0.8 * SCALE, target=at(0, 0, 0.3))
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
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (0, 0, -6), "Jaw": (14, 0, 0)}, swing(18, False)),
            focus=at(0, -0.6, 0.4), camera=cam(11.0, 0.8), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, 0.0, 0.7), camera=cam(10.0, 3.2))
_OPEN = at(0, SHARK.corner - 0.25, SHARK.mouth_z(SHARK.corner))  # the open mouth's middle
_FAR = 7.0 * (SHARK.corner - SHARK.front) / 0.94 * 1.05  # the pilots' framing, for a mouth this long
EXPRESSIONS = SHARK.expressions(focus=at(0, -2.95, 0.2), camera=cam(4.8, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.2, 0.0), camera=cam(5.8, 0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -2.8, 0.0),
         camera=cam(6.6, 0.6)),
    dict(label="BLADE TEETH", pose={"Root": (0, 0, 90)}, focus=at(0, -2.9, -0.3), camera=cam(5.2, 0.2)),
    dict(label="BITE", pose={"Root": (-10, 0, 30), "Jaw": (GAPE, 0, 0)}, focus=at(0, -2.8, -1.0), camera=cam(9.5, 0.8)),
    # The deep mouth, wide open (studkit.shark, deep_mouth), framed by the mouth's length as the pilots' are.
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=_OPEN,
         camera=cam(_FAR * 1.2, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=_OPEN,
         camera=cam(_FAR * 1.2, 0.5)),
    # From the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and head how it'd
    # make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY),
         focus=at(0, SHARK.corner + 0.2, SHARK.mouth_z(SHARK.corner) + 0.05), camera=cam(_FAR * 1.15 / 1.05, 0.15)),
    dict(label="HEAD ON: A BLADE", pose={"Root": (0, 0, 0)}, focus=at(0, 0.0, 0.3), camera=cam(9.0, 0.4)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 2.8, 0.3 + RISE(2.8)), camera=cam(7.6, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.0, 0.4), camera=cam(13.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark', 'seed': FIXED_SEED}
