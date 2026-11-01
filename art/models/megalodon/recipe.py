"""Megalodon: an Extra Extra Large (XXL) player shark, in the advanced stud style.

The biggest shark that ever lived, built from general reconstructions, with
no references downloaded, on the lemon shark's rig through studkit.shark (the
same bones, face rig and mouth machinery) on a body of its own. Drawn at the
template's scale and built at 9.56 times it, XXL's scale since the tiers
were spread out (user, 2026-10-31), on shared stud tiles of 3.9 studs in 1
variant, its plates cut up to 1.25 times a tile to fit 5,000 triangles (3.4
until the deep mouth, v9).

Otodus megalodon is known mostly from its teeth, hand-sized and serrated, so
reconstructions give it a great white's build, only far bigger and heavier,
with a shorter, blunter snout and a huge jaw. Many games have a Megalodon, so
everything here is our own (D14). Following
reports/Shark character design appeal.md (the adult band: tall triangular
fins with serrated edges, smaller eyes, brows in a V, a full row of teeth):
- Signature: the jaw. The biggest mouth in the ocean, with a full row of
  giant triangular teeth that shows even at rest.
- Outline (v6, pushed far past the real shark for the King): the roster's
  most massive shoulders, a great hump rising behind a big, deep head held
  chin up, over a deep chest that eases down from the jaw; then a long,
  concave sweep down to a thin tail stock that rises into the tier's biggest
  crescent. A towering, wide-based dorsal on the hump with a serrated
  trailing edge, and broad, heavy pectorals. Toned down: the snout, short and
  round, and tiny second dorsal, pelvic and anal fins. Bigger in head, jaw
  and mass than the great white, its smaller cousin.
- Dark charcoal-slate over pale grey and darker fin tips.
- Eyes and brows (v7; user, 2026-10-31: one of only two sharks meant to be
  evil): an evil king's glare. Black sclera in a dark red socket, a fiery red
  iris burning yellow round a pinpoint slit, no catchlight; wide,
  hard-cornered eyes tipped up at the back, narrowed by heavy, shadowed lids
  slanting hard down to the snout, glancing down its nose; thick, hard brows
  in a V, heaviest at the inner end.
- Mouth (v9): a deep mouth with realistic gums, the Jaws look, for the evil
  one: thick pink gums carrying the roster's biggest teeth, broad triangles
  wider than tall in a grin of interlocking rows, two spare rows folded
  behind each front row and two more standing inside the lower jaw, a trough
  of a lower jaw, fleshy corners and a ridged throat into black.

Size (proposed): 79.3 studs. Axes: the shark faces -Y, +Z is up, and its left
side is +X.
"""
from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, station

NAME = "megalodon"
OBJECT_NAME = "Megalodon"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The King (evil): a cruel tyrant who rules the sea, chin up and glaring down from black eyes rimmed "
               "in red, each burning round a pinpoint under heavy, angry lids and hard, slashing brows, over the "
               "biggest teeth in the sea")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 149
SCALE = 9.555149  # XXL: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31: "make the size
# difference between the biggest and smallest sharks 3.2x bigger")
TILE = 3.9  # shared stud tile size in built studs: big plates at XXL keep the triangles down (3.4 before the
# deep mouth: the retopo lever, one wider tile, paid for its 280 triangles; studs 4.57 px)
CUT = TILE * 1.25  # plates are cut up to this size: studs stretch at most 1.25 times, for the budget

PALETTE = {
    "back": (50, 58, 72),        # dark charcoal-slate
    "body": (68, 78, 94),
    "head": (68, 78, 94),
    "ledge": (46, 54, 66),
    "belly": (220, 224, 228),
    "jaw": (214, 218, 222),
    "fin": (56, 64, 78),
    "fin_tip": (38, 44, 54),
    "keel": (46, 54, 66),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (22, 12, 14),   # black sclera: one of the two sharks allowed it (user, 2026-10-31)
    "eye_rim": (128, 16, 22),    # a dark red socket round it
    "eye_iris": (228, 54, 20),   # fiery red-orange
    "eye_ring": (255, 200, 44),  # burning yellow at the core, round the pinpoint
    "eye_pupil": (10, 6, 6),
    "eye_hi": (246, 244, 236),   # unused: no catchlight, a cold, dead stare
    "brow": (20, 22, 28),
    "lid": (50, 56, 70),         # lids in shadow: the eyes burn out of a dark hood
    "lash": (20, 24, 30),
    "gum": (222, 110, 124),      # thick, wet, flesh-pink gums: the Jaws look (realistic gums)
    "gill_slit": (22, 26, 34),  # the slits, built as thin dark plates on the skin
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_rim", "eye_iris", "eye_ring", "eye_pupil", "eye_hi",
                 "brow", "lid", "lash", "mouth", "tongue", "gum", "gill_slit", "gullet"]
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

# (y, half width, top, bottom), at the drawing's scale: a short, blunt snout
# over a huge, deep jaw, and a massive body.
_REAL = [
    station(-3.95, 0.20, 0.14, -0.14),  # the blunt snout
    station(-3.82, 0.46, 0.38, -0.32),
    station(-3.62, 0.70, 0.58, -0.48),
    station(-3.36, 0.90, 0.74, -0.62),  # front of the mouth: a huge jaw
    station(-3.04, 1.06, 0.88, -0.76),
    station(-2.70, 1.18, 1.00, -0.88),
    station(-2.36, 1.26, 1.08, -0.96),
    station(-2.02, 1.30, 1.14, -1.00),  # mouth corner, far back
    station(-1.70, 1.32, 1.18, -1.02),
    station(-1.10, 1.34, 1.22, -1.02),
    station(-0.45, 1.30, 1.20, -0.98),
    station(0.20, 1.16, 1.10, -0.88),
    station(0.85, 0.96, 0.94, -0.72),
    station(1.45, 0.72, 0.74, -0.54),
    station(1.95, 0.50, 0.56, -0.37),
    station(2.35, 0.32, 0.41, -0.22),  # the tail stock, with a keel on each side
    station(2.65, 0.22, 0.31, -0.11),
    station(2.86, 0.15, 0.26, -0.04),
    station(3.00, 0.08, 0.23, 0.01),
    station(3.10, 0.04, 0.22, 0.02),
]

# The King's build, pushed far past the real shark (style.md, "Silhouettes"):
# the roster's most massive shoulders, a great hump rising behind the head
# over a deep chest, the head held chin up, and a long concave sweep down to a
# thin tail stock that rises into the crescent. The heavy jaw is deepened too.
def _widen(stations, f):
    return [dict(st, w=st["w"] * f(st["y"])) for st in stations]


RISE = curve([(-3.95, 0.16), (-2.7, 0.07), (-1.6, 0.0), (0.4, -0.05), (1.6, -0.07), (2.5, 0.03), (3.1, 0.22)])
WIDTH = curve([(-2.4, 1.0), (-1.1, 1.08), (0.4, 1.02), (1.6, 0.92), (2.4, 0.80), (3.1, 0.80)])
STATIONS = bend(sculpt(_widen(_REAL, WIDTH), [("bottom", -2.55, 0.9, 0.16), ("top", -2.45, 0.8, 0.10),
                                              ("top", -1.45, 1.6, 0.48), ("bottom", -0.90, 1.5, 0.22),
                                              ("top", 1.7, 1.1, -0.14), ("bottom", 1.6, 1.1, -0.10)]), RISE)
MOUTH = lift([(-3.36, -0.28), (-3.04, -0.40), (-2.70, -0.47), (-2.36, -0.47), (-2.02, -0.38), (-1.86, -0.32)], RISE)
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal and menacing"): the lower jaw a trough under thick,
# wet, flesh-pink gums, two spare rows folded behind each front row, fleshy
# corners, and a ridged throat into black. Realistic gums because the King is
# the evil one, the Jaws look the user asked for ("the realistic gums read as
# more scary, menacing, or evil like jaws"). Painted darker the deeper it goes
# (DEEP_PARTS), as the great white's, so the open mouth reads as a black hole
# ringed by pink gums and white teeth even on phones that draw no shadows.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and nothing
# opens where they were: side_walls=False leaves them out. The trough's walls
# stay the mouth's red over the front half (v10's tidy, 2026-11-01): from the
# side in a big bite, the far wall's dark middle showed between the gums as a
# dark crack near the front teeth.
DEEP = dict(gums="realistic", side_walls=False,
            parts=dict(palate=("bag", "gullet"), gum_in=("mouth", "bag"), ridge=("mouth", "bag"),
                       wall=("mouth", "mouth", "bag", "gullet"), floor=("bag", "gullet"), tongue="bag", lining="gullet",
                       arch="bag", throat="gullet", gullet="gullet", fold="gum"))
# Eyes (user, 2026-10-31: the megalodon is one of only two sharks meant to be
# evil): an evil king's glare. Black sclera in a dark red socket, a fiery red
# iris burning yellow round a pinpoint of a slit, no catchlight; wide,
# hard-cornered eyes tipped up at the back and narrowed by heavy, shadowed lids,
# the upper slanting hard down toward the snout, glancing down its nose; thick,
# hard brows in a V, heaviest at the inner end and tapering toward the back. A
# small tilt already reads as a steep V from the front on this round head.
SHARK = Shark(STATIONS, MOUTH, corner=-2.02, eye=(-2.96, 0.28 + RISE(-2.96), 0.19),
              joints=[-1.70, -0.30, 0.60, 1.30, 1.95, 2.45],
              tail_end=2.86, brow_half=(0.30, 0.065, 0.09), brow_lift=0.02, brow_tilt=-14.0, brow_sink=0.08,
              scale=SCALE, tile=CUT, chin=0.9, lip=0.30, pupil=0.14, pupil_aspect=0.5, gaze=(0.25, -0.3),
              lid_rest=(0.34, 0.20), lid_tilt=(18.0, 4.0), gape=100, iris=0.66, eye_aspect=1.3, eye_round=0.28,
              eye_slant=6.0, sparkle=0, eye_rim=0.26, iris_ring=0.45, brow_end=0.04, brow_taper=0.6,
              eye_turn=(-0.14, 0.07), deep_mouth=DEEP)
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HEAD_END = -1.75

GILL_YS = (-1.66, -1.50, -1.34, -1.18, -1.04)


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


def _serrate(fin, notches=((0.22, 0.34), (0.48, 0.60), (0.74, None)), depth=0.28):
    """The adult band's serrated trailing edge on a curved fin: the edge runs in
    toward the leading edge by `depth` of the chord at each notch's first share
    of the span, then steps straight back out at its second, a row of teeth
    pointing back like the megalodon's own serrated teeth."""
    def at(s):
        for a, b in zip(fin, fin[1:]):
            if s <= b["s"] + 1e-9:
                t = (s - a["s"]) / (b["s"] - a["s"])
                return dict(s=s, le=geo.lerp(a["le"], b["le"], t), te=geo.lerp(a["te"], b["te"], t),
                            t=a["t"] + (b["t"] - a["t"]) * t)
        return dict(fin[-1])

    out = [at(0.0)]
    for s_in, s_out in notches:
        st = at(s_in)
        out.append(dict(st, te=geo.lerp(st["te"], st["le"], depth)))
        if s_out is not None:
            out.append(at(s_out))
    out.append(at(1.0))
    return out


# The signature fins are pushed and the small ones kept small (style.md,
# "Silhouettes"): a towering, wide-based dorsal on the hump, broad, heavy
# pectorals, and the tier's biggest crescent.
PECTORAL = curved_fin(_side(-1.95, -0.52), _side(-0.80, -0.62), (3.05, -0.30, -1.95), bow=0.07, hollow=0.12,
                      tip_chord=0.08, thick=(0.22, 0.05), arc=(0.0, 0.0, -0.10))  # left (+X): broad and heavy
DORSAL = _serrate(curved_fin(_top(-1.15), _top(0.35), (0, 0.42, 3.50), n=9, bow=0.07, hollow=0.04,
                             tip_chord=0.08, thick=(0.24, 0.05)))  # towering, its back edge serrated
DORSAL2 = curved_fin(_top(1.86, 0.04), _top(2.14, 0.04), (0, 2.12, BODY.top_z(2.06) + 0.22), n=3, bow=0.04,
                     hollow=0.12, tip_chord=0.04, thick=(0.10, 0.04))  # tiny
PELVIC = curved_fin(_side(1.18, -0.70), _side(1.48, -0.70), (0.60, 1.56, BODY.bottom_z(1.40) - 0.24), n=3,
                    bow=0.05, hollow=0.12, tip_chord=0.05, thick=(0.10, 0.04))  # left fin (+X): small
ANAL = curved_fin(_under(1.96, 0.03), _under(2.20, 0.03), (0, 2.18, BODY.bottom_z(2.10) - 0.18), n=3, bow=0.04,
                  hollow=0.10, tip_chord=0.03, thick=(0.09, 0.04))  # tiny
def _keel(y0, y1, out, t):
    """A keel along the tail stock's flank from y0 to y1, standing `out` off the skin."""
    def p(y, d):
        st = BODY.params_at(y)
        return (0.6 * st["w"] + d, y, st["zc"])
    return [dict(s=0.0, le=p(y0, 0.0), te=p(y1, 0.0), t=t[0]),
            dict(s=1.0, le=p(y0 + 0.22, out), te=p(y1 - 0.10, out), t=t[1])]


KEEL = _keel(2.20, 2.94, 0.26, (0.10, 0.05))  # left keel (+X), mirrored for the right: big, on the thin tail stock
CAUDAL_UPPER = curved_fin(_top(2.36, 0.02), (0, 3.02, RISE(3.02) + 0.10), (0, 4.28, 3.00), bow=0.10, hollow=0.24,
                          tip_chord=0.07, thick=(0.18, 0.05))  # a huge crescent
CAUDAL_LOWER = curved_fin(_under(2.42, 0.02), (0, 3.04, RISE(3.04) + 0.02), (0, 4.04, -1.92), bow=0.10,
                          hollow=0.22, tip_chord=0.07, thick=(0.17, 0.05))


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
                tile=t, cut_edges=False)
        geo.fin(mb, mirror(PELVIC, s), lambda p, sp: SHARK.weights(p), hint=(0.4 * s, 0, 1), tip_s=0.65,
                name="pelvic", tile=t, cut_edges=False)
        geo.fin(mb, mirror(KEEL, s), lambda p, sp: SHARK.weights(p), parts=("keel", "keel"), hint=(0, 0, 1),
                name="keel", tile=t, cut_edges=False)
    geo.fin(mb, DORSAL, lambda p, sp: SHARK.weights(p) if sp < 0.2 else {"Dorsal": 1.0},
            hint=(1, 0, 0), tip_s=0.75, name="dorsal", tile=t, cut_edges=True)
    geo.fin(mb, DORSAL2, lambda p, sp: SHARK.weights(p) if sp < 0.2 else {"Dorsal2": 1.0},
            hint=(1, 0, 0), tip_s=0.75, name="dorsal2", tile=t, cut_edges=False)
    geo.fin(mb, ANAL, lambda p, sp: SHARK.weights(p), hint=(1, 0, 0), tip_s=0.65, name="anal", tile=t, cut_edges=False)

    def lobe(bone):
        def w(p, sp):
            if sp < 0.2:
                return {"Tail": 1.0}
            return W.mix(({"Tail": 1.0}, 1.0 - W.ramp(sp, 0.2, 0.6)), ({bone: 1.0}, W.ramp(sp, 0.2, 0.6)))
        return w

    geo.fin(mb, CAUDAL_UPPER, lobe("TailUpper"), hint=(1, 0, 0), tip_s=0.75, root_cap=True, name="caudal",
            tile=t, cut_edges=False)
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.75, root_cap=True, name="caudal",
            tile=t, cut_edges=False)


# The signature: the roster's biggest teeth (user, 2026-10-31: "certain sharks (ex: Megalodon, great white)
# could do with bigger more exaggerated teeth or teeth shapes specifc to the shark"). Broad triangles wider than
# tall, as a megalodon's were, more than twice the great white's across (0.22) and the broadest of all, each
# leaning a little into the mouth (hook). They show at rest in a grin of interlocking rows over the gums (was an
# overbite: its lower row stood only 0.6 of the slot, too small for the King), so the chin is broader (0.9, was
# 0.7) for the lips to meet over them, and the snout's underside starts higher over the mouth's front (lip 0.30
# drawn studs, was about 0.13), so the resting slot there opens as tall as the front teeth.
UPPER, LOWER, STYLE = (0.50, 0.40), (0.46, 0.36), dict(hook=6)
# The lower rows stand up from their lip, square to it (v10's tidy, 2026-11-01): with the lower lip well inside the
# upper one, leaning all the way out to it laid the side teeth on the pink lip as slanted white sticks, and the
# lean along the lip round the front made the lower rows a jumble of shards in big bites. Each now reads as its
# own triangle in a row meshing with the upper one, and none pokes out of the mouth.
LOWER_STYLE = dict(STYLE, square=True, stand=0.35)


def build(mb):
    # Two replacement rows stand inside the lower jaw (user, 2026-10-31: "Give the megalodon is extra lower
    # teeth"), besides the deep mouth's spare rows folded on the gums.
    SHARK.build_head(mb, part, upper=UPPER, lower=LOWER, bite='grin', lower_rows=3, upper_style=STYLE,
                     lower_style=LOWER_STYLE)
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five long slits, as on its great white relatives, with heavy flaps.
    SHARK.gills(mb, GILL_YS, z=0.14 + RISE(-1.35), length=0.46, sizes=(0.9, 1.0, 1.0, 0.95, 0.85), lean=6, flap=0.03,
                stamp=False, slit="gill_slit")  # built slits: stamped ones need untiled plates, too big at XXL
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
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (-8, 0, -6), "Jaw": (14, 0, 0)}, swing(18, False)),
            focus=at(0, -0.6, 0.3), camera=cam(11.0, 0.8), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, 0.0, 0.6), camera=cam(10.0, 3.2))
_OPEN = at(0, SHARK.corner - 0.25, SHARK.mouth_z(SHARK.corner))  # the open mouth's middle
_FAR = 7.0 * (SHARK.corner - SHARK.front) / 0.94 * 1.05  # the pilots' framing, for a mouth this long
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.0, 0.2 + RISE(-3.0)), camera=cam(4.8, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.2, RISE(-3.2)),
         camera=cam(5.8, 0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -2.8, RISE(-2.8)),
         camera=cam(6.6, 0.6)),
    dict(label="BITE", pose={"Root": (-10, 0, 30), "Jaw": (GAPE, 0, 0)}, focus=at(0, -2.8, -0.3 + RISE(-2.8)),
         camera=cam(6.0, 0.8)),
    # The deep mouth, wide open (studkit.shark, deep_mouth), framed by the mouth's length as the pilots' are.
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=_OPEN,
         camera=cam(_FAR, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=_OPEN,
         camera=cam(_FAR, 0.5)),
    # From the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and head how it'd
    # make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY),
         focus=at(0, SHARK.corner + 0.2, SHARK.mouth_z(SHARK.corner) + 0.05), camera=cam(_FAR * 1.15 / 1.05, 0.15)),
    dict(label="SERRATED DORSAL", pose={"Root": (0, 0, 90)}, focus=at(0, -0.2, 2.6), camera=cam(6.6, 0.6)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 2.7, 0.4), camera=cam(7.0, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.0, 0.4), camera=cam(13.5, 0.3)),
]
