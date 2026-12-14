"""Ptychodus: an Extra Extra Large (XXL) player shark, in the advanced stud style.

Built from general reconstructions, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own, drawn at the template's size and built at
9.56 times it, XXL's scale since the tiers were spread out (user,
2026-10-31), on shared stud tiles: 3.9 studs (3.6 until the deep mouth, v8),
one variant (plates cut up to 1.25 times a tile to fit 5,000 triangles), its
small faces on the tiles too, and built gill slits.

Ptychodus was a giant shark of the Cretaceous seas, known mostly from its
teeth: flat, ridged, square crushers set side by side in a pavement, for
cracking ammonites and giant clams. Reconstructions give it a big, heavy body
and a broad head. The design pushes those, following
reports/Shark character design appeal.md (the adult band: brows in a V, a
darker back):
- Signature: the cobblestone jaws. When it opens, a pavement of flat, square
  crushing teeth covers its jaw and palate like cobbles, or studs; with its
  mouth shut, a row of blunt, square teeth grins along the lip. Since v7 the
  pavement is 4 by 4 bigger stones, which keeps it in 5,000 triangles at
  XXL's size.
- Outline (v5, the Gentle Strongman): a strongman's torso behind a smaller
  spade head bowed humbly. Broad shoulders rise in a hump and swell out wider
  than the head, over a huge, deep chest, and it stays thick all the way into
  a thick tail stock. Every fin is thick and round, the gentle side of its
  strength: broad paddle pectorals held out like big arms, a broad, upright
  dorsal with a rounded top, small round second dorsal, pelvic and anal fins,
  and a broad tail of two wide lobes with blunt tips. Its tier-mates differ by
  outline: the Megalodon is a massive king with pointed fins, the Helicoprion
  slim and curled, the Cretoxyrhina a jet.
- Rust and terracotta over sand, with warm blue eyes.
- Eyes and brows (v6; user, 2026-10-31: eyes per shark): humble and shy.
  Big, round, soft eyes with big pupils and three glints, their outer corners
  drooping under a lid that droops at the back, looking down; a warm
  cornflower-blue iris; thin, arched brows with their inner ends raised,
  worried and kind.
- Pattern: a pavement down the back, its plates checkered in two tones like
  its crushing teeth.
- Mouth (v8): a clean deep mouth, no gum ridge, as befits the gentle one: a
  shallow trough of a lower jaw with the cobbled pavement on its flat floor
  and the other half on the palate, fleshy corners and a throat into black.
- v12 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): a shell-cracker's head. The
  lower jaw is nearly twice as deep, deepest at the mouth's corners, under a
  taller head; the jaw muscles bulge out at the cheeks, with a neck behind
  them before the shoulders; the chest is a little deeper. The teeth along
  the lips are half as many and twice the size, 12 above and 11 below, still
  blunt, flat crushers, and the pavement is 5 by 5 stones again. The eyes,
  brows and smile are as they were: the Gentle Strongman stays gentle.

Size (proposed): 76.9 studs, 9.56 times the lemon shark's drawing. Axes: the shark faces
-Y, +Z is up, and its left side is +X.
"""
from studkit import geo
from studkit import weights as W
from studkit.shark import (TROUGH_LIP, Shark, bend, curve, curved_fin, fin_bone, gill_slit, lift, mirror, pose,
                           sculpt, station)

NAME = "ptychodus"
OBJECT_NAME = "Ptychodus"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Gentle Strongman (gentle): humble and shy, raised inner brows, big soft eyes looking down with "
               "drooping outer corners, a big closed smile of cobblestone teeth")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 229
SCALE = 9.555149  # XXL: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
TILE = 3.9  # shared stud tile size in built studs: big plates at XXL keep the triangles down (3.6 before the
# deep mouth: the retopo lever, one wider tile, paid for its 360 triangles; studs 4.57 px)
CUT = TILE * 1.25  # plates are cut up to this size: studs stretch at most 1.25 times, for the budget

PALETTE = {
    "back": (132, 74, 48),       # rust
    "body": (162, 100, 66),      # terracotta
    "head": (162, 100, 66),
    "ledge": (140, 84, 54),
    "belly": (236, 214, 186),
    "jaw": (230, 208, 180),
    "fin": (146, 86, 56),
    "fin_tip": (112, 64, 42),
    "keel": (124, 70, 46),
    "molar": (196, 184, 156),    # the signature: stony cobblestone crushers, not white like the biting teeth
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (84, 138, 224),  # warm cornflower blue
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),
    "brow": (70, 38, 26),
    "lid": (162, 100, 66),
    "lash": (60, 34, 24),
    "gum": (150, 56, 76),
    "gill_slit": (57, 35, 23),   # the slits, built as thin dark plates on the skin
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_pupil", "eye_hi", "brow", "lid", "lash",
                 "mouth", "tongue", "molar", "gum", "gill_slit", "gullet"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "ledge", "belly", "jaw", "fin", "fin_tip", "keel"],
                  variants=1, seed=SEED, ngons=True)  # one set of tiles: two outgrow the map at XXL

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.60, 0.90)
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

# (y, half width, top, bottom), at the drawing's scale: a broad, flat,
# spade-shaped head, and a body about twice as wide as it is deep.
_REAL = [
    station(-3.90, 0.60, 0.10, -0.12),  # a broad, spade-shaped snout
    station(-3.78, 0.86, 0.20, -0.24),
    station(-3.58, 1.04, 0.32, -0.50),  # front of the mouth: wide, over a massive jaw for cracking shells (v12)
    station(-3.30, 1.16, 0.44, -0.66),
    station(-2.98, 1.22, 0.56, -0.78),
    station(-2.64, 1.24, 0.66, -0.86),  # mouth corner: the jaw at its deepest
    station(-2.20, 1.22, 0.70, -0.80),
    station(-1.60, 1.16, 0.72, -0.66),
    station(-0.95, 1.08, 0.74, -0.58),
    station(-0.30, 0.98, 0.72, -0.55),
    station(0.35, 0.84, 0.66, -0.49),
    station(0.95, 0.68, 0.57, -0.40),
    station(1.50, 0.52, 0.47, -0.30),
    station(2.00, 0.37, 0.37, -0.20),
    station(2.40, 0.26, 0.30, -0.12),  # the tail stock, with keels
    station(2.70, 0.19, 0.26, -0.06),
    station(2.90, 0.13, 0.24, -0.02),
    station(3.04, 0.07, 0.23, 0.01),
    station(3.12, 0.03, 0.22, 0.02),
]


# The Gentle Strongman's build (style.md, "Silhouettes"): a strongman's torso
# behind a smaller head bowed humbly. The shoulders rise in a broad hump and
# swell out wider than the head, over a huge, deep chest that eases down from
# the jaw to its deepest mid-body, and the body stays thick all the way into a
# thick tail stock. The spade head keeps its shape, only tipped down.
def _widen(stations, f):
    return [dict(st, w=st["w"] * f(st["y"])) for st in stations]


RISE = curve([(-3.9, -0.26), (-2.9, -0.22), (-1.2, 0.0), (0.6, 0.02), (2.0, -0.02), (3.12, 0.04)])
# v12: the jaw muscles bulge at the cheeks, over and behind the mouth's corners, with a neck behind them before
# the shoulders swell out, so from above and head on the head is a heavy block of its own.
WIDTH = curve([(-3.9, 0.90), (-2.6, 0.90), (-2.0, 0.96), (-1.2, 1.42), (-0.5, 1.36), (0.6, 1.20), (1.6, 1.18),
               (2.4, 1.26), (3.12, 1.2)])
STATIONS = bend(sculpt(_widen(_REAL, WIDTH), [("top", -3.0, 0.8, 0.08), ("width", -2.62, 0.55, 0.34),
                                              ("top", -2.62, 0.5, 0.08),
                                              ("top", -1.40, 1.3, 0.42), ("top", -0.65, 1.7, 0.34), ("bottom", -0.85, 1.75, 0.54),
                                              ("top", 2.2, 1.1, 0.12), ("bottom", 2.2, 1.1, 0.12)]), RISE)
MOUTH = lift([(-3.58, -0.12), (-3.30, -0.17), (-2.98, -0.19), (-2.64, -0.14), (-2.46, -0.10)], RISE)
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal and menacing"): the lower jaw a trough, fleshy corners
# and a throat into black (DEEP_PARTS). The Gentle Strongman is gentle, so its
# mouth is clean, with no gum ridge and no spare rows ("doesnt need to have gums
# or thick gums for all sharks"), as the blue shark's. Its signature pavement
# replaces the palate's ridges (ridges 0), and the lower half lies on the
# trough's floor, kept flat (no tongue) and shallow (0.35, was 0.6) so the
# cobbles show when it opens.
# The skin walls from the palate's back edge down to the throat at each
# corner stay skin (side_walls=True): dropped, they opened holes in big
# bites, and painting their inner half would hide only a fifth of what
# shows of them while darkening the corners at rest.
DEEP = dict(gums="none", trough=0.35, tongue=(0.2, 0.0), ridges=0, side_walls=True,
            parts=dict(tongue="mouth", lining="gullet", arch="bag", throat="gullet", gullet="gullet"))
# Its eyes sit low on the flat spade head, so blink lids parked straight behind
# them poked through the roof of the open mouth: they wait further back and
# higher (lid_shift, drawn studs: inward, back, up), as the blue shark's do.
LIDS = (0.0, 0.3, 0.18)
# Eyes: the Gentle Strongman, humble and shy. Big, round, soft eyes with big
# pupils and three glints, their outer corners drooping, under a slightly
# lowered lid that droops at the back, looking down; a warm blue iris. Thin
# brows with their inner ends raised, worried and kind, drooping at the back.
# The head's edge over the eyes faces well up and forward, and a brow laid on
# it keeps only the height its tilt gives it, so it needs a steep tilt (50)
# before its inner end reads raised. Lifted 0.04 it sits on that edge just
# clear of the eye; a little higher it jumps onto the flat top of the head.
SHARK = Shark(STATIONS, MOUTH, corner=-2.64, eye=(-3.12, 0.18 + RISE(-3.12), 0.20), joints=[-2.40, -0.70, 0.40, 1.20, 1.90, 2.50],
              tail_end=2.90, brow_half=(0.19, 0.045, 0.05), brow_lift=0.04, brow_tilt=50.0, scale=SCALE, tile=CUT,
              arch=0.3, chin=0.97, pupil=0.48, gaze=(0.15, -0.7), lid_rest=(0.16, 0.0), lid_tilt=(-18.0, 0.0),
              palate_lip="gum", gape=60, iris=0.68, eye_round=0.56, eye_slant=-10.0, sparkle=3, brow_curve=0.12,
              brow_end=-0.10, brow_taper=0.7, eye_turn=(-0.16, 0.10), deep_mouth=DEEP,
              lid_shift=LIDS, slot_close=0.25,
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HEAD_END = -2.40

GILL_YS = (-2.48, -2.34, -2.20, -2.06, -1.93)
# A pavement down the back (user, 2026-10-31: "give some sharks patterned
# bodies/fins, depends on the shark, pattern shouldnt be the same"):
# its plates checkered in two tones like the crushing teeth it is named for.
PAVEMENT = (HEAD_END, SHARK.joints[4])


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if kind == "bottom" or k >= 5:
        return "belly"
    if k == 4:
        return "ledge"
    if (kind == "top" or k <= 1) and PAVEMENT[0] < y < PAVEMENT[1]:
        return "body" if (i + j) % 2 else "back"  # the pavement
    if kind == "top" or k <= 1:
        return "head" if y < HEAD_END else "back"
    return "head" if y < HEAD_END else "body"


def _pavement(mb, rows=5, cols=5):
    """The signature: flat, square crushing teeth set side by side like
    cobbles, on the floor of the jaw's trough (on Jaw) and under the palate
    (on Head), so they show only when it opens. Their gaps keep them from
    fighting. The lower ones sit a little closer together (0.8), to stay on
    the trough's floor (v8)."""
    y0, y1 = SHARK.front + 0.16, SHARK.corner - 0.12
    dy = (y1 - y0) / (rows - 1)
    for r in range(rows):
        y = y0 + dy * r
        a = SHARK.cut(y)[0]
        zm = SHARK.mouth_z(y)
        half, _kinds = SHARK.trough_half(y)
        xj = half[TROUGH_LIP][0] * 0.72  # inside the jaw's lip as built (kept in over the resting slot)
        dx = 2.0 * xj / (cols - 1)
        hu, hv = min(0.17, dx * 0.40), min(0.17, dy * 0.42)  # bigger stones when there are fewer
        z_floor = half[2][1]  # the deep jaw's trough: its flat floor
        for c in range(cols):
            x = -xj + dx * c
            z = zm - a * x * x
            for bone, up in (("Jaw", 1.0), ("Head", -1.0)):
                # Low and stone-coloured: a cobbled pavement, not a row of human teeth.
                c = (x * 0.8, y, z_floor + 0.02) if bone == "Jaw" else (x, y, z - 0.02)
                geo.box(mb, c, ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (hu * 0.8, hv * 0.8, 0.022),
                        SHARK.corner_mix({"Jaw": 1.0}, c) if bone == "Jaw" else SHARK.jaw_mix({"Head": 1.0}, c),
                        "molar", name="molar")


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


# Thick, rounded fins, the gentle side of a strongman: broad paddle
# pectorals held out like big arms, a broad, upright dorsal with a rounded
# top, small round second dorsal, pelvic and anal fins, and a broad tail of
# two wide lobes with blunt, rounded tips; no sickles.
PECTORAL = curved_fin(_side(-2.05, -0.50), _side(-0.95, -0.60), (2.86, -1.15, -1.18), bow=0.12, hollow=-0.26,
                      tip_chord=0.42, thick=(0.24, 0.06), arc=(0.0, 0.0, -0.14))  # left (+X): a broad paddle
DORSAL = curved_fin(_top(-0.70, 0.10), _top(0.50, 0.10), (0, 0.12, BODY.top_z(-0.1) + 1.42), bow=0.14,
                    hollow=-0.14,
                    tip_chord=0.36, thick=(0.24, 0.07))  # broad and upright, its top rounded
DORSAL2 = curved_fin(_top(1.70, 0.04), _top(2.08, 0.04), (0, 1.94, BODY.top_z(1.90) + 0.30), n=3, bow=0.10,
                     hollow=-0.12, tip_chord=0.16, thick=(0.12, 0.05))  # small and round
PELVIC = curved_fin(_side(0.62, -0.72), _side(1.12, -0.72), (1.02, 1.16, BODY.bottom_z(0.95) - 0.22), n=3,
                    bow=0.10, hollow=-0.14, tip_chord=0.20, thick=(0.12, 0.05))  # left fin (+X): small paddles
ANAL = curved_fin(_under(1.84, 0.03), _under(2.18, 0.03), (0, 2.06, BODY.bottom_z(2.0) - 0.24), n=3, bow=0.10,
                  hollow=-0.12, tip_chord=0.14, thick=(0.11, 0.05))  # small and round
KEEL = _keel(2.26, 2.90, 0.20, (0.10, 0.05))  # left keel (+X), mirrored for the right
CAUDAL_UPPER = curved_fin(_top(2.38, 0.02), _end(3.02, 0.2), (0, 3.86, BODY.top_z(2.9) + 1.62), bow=0.10,
                          hollow=0.06, tip_chord=0.30, thick=(0.20, 0.06))  # broad, its tip blunt
CAUDAL_LOWER = curved_fin(_under(2.44, 0.02), _end(3.04, -0.3), (0, 3.74, BODY.bottom_z(2.9) - 1.30), bow=0.10,
                          hollow=0.04, tip_chord=0.28, thick=(0.19, 0.06))


def _fins(mb):
    t = SHARK.fin_tile
    for s in (1, -1):
        a, b = ("PectoralL", "PectoralL2") if s > 0 else ("PectoralR", "PectoralR2")

        def pec(p, sp, a=a, b=b):
            if sp < 0.15:
                return {"Chest": 1.0}
            r = W.ramp(sp, 0.5, 0.85)
            return W.mix(({a: 1.0}, 1.0 - r), ({b: 1.0}, r))

        geo.fin(mb, mirror(PECTORAL, s), pec, hint=(0.2 * s, 0, 1), tip_s=0.75, name="pectoral",
                tile=t, cut_edges=False)
        geo.fin(mb, mirror(PELVIC, s), lambda p, sp: SHARK.weights(p), hint=(0.3 * s, 0, 1), tip_s=0.65,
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


def build(mb):
    # Blunt, square crushers along the lips: they grin with the mouth shut.
    # v12: half as many, twice the size, on the massive jaw. Squared teeth are plates whatever their form; the front
    # third keep their blunted points (tip_front), so the crushers sit behind pointed teeth and never read as a
    # person's, and the Gentle Strongman keeps its cobblestone smile.
    T = dict(tip=0.8, tip_front=0.35)
    SHARK.build_head(mb, part, upper=(0.26, 0.18), lower=(0.26, 0.18), bite='grin', shrink=0.15,
                     upper_style=T, lower_style=T)
    # 5 by 5 stones again (v12): fewer, bigger lip teeth and gill slits in two pieces pay for the pavement that
    # XXL's size had cut to 4 by 4 (2026-10-31).
    _pavement(mb, rows=5, cols=5)
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five long slits, built as thin dark plates on the skin (stamped ones need untiled plates), each in two
    # pieces where the kit lays three: the triangles go to the jaw.
    gz, sizes = 0.08 + RISE(-2.2), (0.9, 1.0, 1.0, 0.95, 0.85)
    SHARK.gills(mb, GILL_YS, z=gz, length=0.38, sizes=sizes, lean=6, flap=0.024, stamp=False)
    for s in (1, -1):
        for y, k in zip(GILL_YS, sizes):
            pt, n = BODY.surface_frame(y, gz, side=s)
            gill_slit(mb, lambda yy, zz, s=s: BODY.surface_frame(yy, zz, side=s), pt, n, 0.38 * k, 0.04, 6, s,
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
    ("CRUSHING BITE", pose({"Root": (-10, 0, 28), "Jaw": (GAPE, 0, 0)}, ANGRY)),
    ("BIG BITE", pose({"Root": (-10, 0, 28)}, SHARK.chomp(), ANGRY)),  # both jaws: the upper swings up too
    ("FINS UP", pose({"Root": (-8, 0, 0)}, SHARK.fins_down(-28),
                     {"PectoralL2": (0, -18, 0), "PectoralR2": (0, 18, 0)})),
]
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (4, 0, -6)}, swing(18, False)),
            focus=at(0, -0.6, 0.3), camera=cam(11.0, 1.6), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, 0.0, 0.5), camera=cam(10.0, 3.2))
_OPEN = at(0, SHARK.corner - 0.25, SHARK.mouth_z(SHARK.corner))  # the open mouth's middle
_FAR = 7.0 * (SHARK.corner - SHARK.front) / 0.94 * 1.05  # the pilots' framing, for a mouth this long
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.1, RISE(-3.1)), camera=cam(4.8, 0.5))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.3, -0.05 + RISE(-3.3)),
         camera=cam(5.6, 0.5)),
    dict(label="COBBLESTONE JAWS", pose={"Root": (-20, 0, 0), "Jaw": (GAPE, 0, 0)}, focus=at(0, -3.0, -0.7 + RISE(-3.0)),
         camera=cam(7.6, 1.6)),
    dict(label="BITE 3/4", pose={"Root": (-10, 0, 30), "Jaw": (GAPE, 0, 0)}, focus=at(0, -3.0, -0.7 + RISE(-3.0)),
         camera=cam(8.4, 0.8)),
    # The deep mouth, wide open (studkit.shark, deep_mouth), framed by the mouth's length as the pilots' are.
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=_OPEN,
         camera=cam(_FAR, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=_OPEN,
         camera=cam(_FAR, 0.5)),
    # From the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and head how it'd
    # make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY),
         focus=at(0, SHARK.corner + 0.2, SHARK.mouth_z(SHARK.corner) + 0.05), camera=cam(_FAR * 1.15 / 1.05, 0.15)),
    dict(label="HEAD ON: BROAD SHOULDERS", pose={"Root": (0, 0, 0)}, focus=at(0, 0.0, 0.3), camera=cam(9.0, 0.4)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 2.7, 0.4), camera=cam(7.0, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.0, 0.3), camera=cam(13.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark'}
