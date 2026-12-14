"""Swell shark: a Small (S) player shark, at the middle one of S's sizes, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own, drawn at the template's size and built at
1.46 times it, on shared stud tiles (STUD_TILES) since v7.

The swell shark (Cephaloscyllium ventriosum) is a stout catshark of kelp
forests. When it's threatened, it swallows water and swells to about twice
its size, wedging itself into rock cracks. It has a broad, flat head, a wide
mouth, cat-like eyes, its dorsal fins far back, and a mottled brown coat of
dark saddles and pale spots. The design pushes those, following
reports/Shark character design appeal.md (the pup band):
- Signature: it puffs up. Three bones (PuffL, PuffR, PuffDown) push its belly
  and flanks out, so an ability can blow it up like a balloon. They sit on
  Chest, and so does the stretch that swells, so it bends as before.
- Outline: a chubby, pot-bellied body behind a wide, flat, frog-like head,
  with small fins set far back and a long, low tail. The epaulette is a flat
  walker, the horn shark a blunt-headed crusher, and the bonnethead a small
  hammer.
- Pushed (v6): a pear even unpuffed. Its belly swells deep and round from just
  behind the broad, flat head, and wider too, under a rounded back, and it
  curls up shyly: the head tucked a little and the tail stock tucked down
  behind the belly. Toned down: every fin is small, round and held close, the
  pectorals tucked back along the belly, the first dorsal a low, soft hump far
  back, with a broad, low, rounded tail fin.
- Tan with dark saddles over pale stud spots, and big gold cat's eyes.
- Eyes and brows (v6): scared. Huge, round gold eyes, wide open, with tiny
  pupils in a pale ring and two wet glints, glancing back over its shoulder;
  thin, worried, arched brows with their inner ends up.
- Studs and gills (v7): at this new size, studs drawn straight into the map
  fell under 4.5 px, so every stamped part shares stud tiles of 1.2 studs, 3
  variants each, its small faces (nose dome, fin tips, caps) on the tiles
  too; the pale spots are the tiles' studs, and the saddles, whole plates,
  get tiles of their own. The gill slits are built as thin dark plates on
  the skin, so the plates under them share the tiles.
- Mouth (v8): a clean deep mouth: no gum ridge and no spare rows, as befits
  the timid scaredy-puff, but a trough of a lower jaw, fleshy corners and a
  ridged throat running from red at the lips into a black gullet, like every
  shark's. Its nervous little grimace of small teeth stays as it was.
- v12 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): a tadpole from above. The
  head is a third wider, a frog's, as wide as the belly and twice as wide as
  it is deep; the belly hangs deeper; and everything behind the belly is
  three quarters of its length and a quarter narrower, a short thin tail with
  the dorsals far back on it. The mouth runs right round the wide head (the
  corner a station further back, a flatter arch, a broader chin) with 63
  small solid needles, wide rather than tall. The puff: the ring behind the
  mouth corner carries the jaw's seam, so the swell starts a ring further
  back than the corner, and it runs further along the belly, a rounder
  balloon.

Size (proposed): 11.9 studs (9.8 in v6, at 1.2 times the drawing), 1.46 times
the lemon shark's drawing: each tier is 1.2 x 3.2^(1/6) times the one below
(user, 2026-10-31). Axes: the shark faces -Y, +Z is up, and its left side is
+X.
"""
from studkit import body, geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, station

NAME = "swell-shark"
OBJECT_NAME = "SwellShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Scaredy-Puff (gentle): huge, wide, wet gold eyes with tiny pupils glancing back, worried "
               "arched brows, a nervous little grimace of teeth")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 167
SCALE = 1.456709  # S, its middle size: 1.2 x 3.2^(1/6) times the lemon shark's (user, 2026-10-31)
TILE = 1.2  # shared stud tile size in built studs

PALETTE = {
    "body": (180, 142, 100),     # tan
    "back": (180, 142, 100),
    "head": (180, 142, 100),
    "head_top": (180, 142, 100),
    "saddle": (100, 72, 52),     # dark saddles over the back
    "ledge": (156, 120, 84),
    "belly": (242, 230, 206),
    "jaw": (236, 222, 196),
    "fin": (166, 128, 90),
    "fin_tip": (166, 128, 90),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 249, 244),
    "eye_iris": (244, 192, 34),  # big gold cat's eyes
    "eye_ring": (255, 232, 132),  # a pale gold ring round the tiny pupil: wide, wet and startled
    "eye_pupil": (18, 16, 22),
    "eye_hi": (248, 247, 242),
    "brow": (96, 68, 48),
    "lid": (180, 142, 100),
    "lash": (90, 62, 44),
    "gum": (92, 26, 40),
    "gill_slit": (63, 50, 35),   # the slits, built as thin dark plates on the skin: the flank at 35%
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow",
                 "lid", "lash", "gum", "mouth", "tongue", "gill_slit", "gullet"]
# Shared stud tiles for every stamped skin part (toolkit.md, STUD_TILES): at this
# size the studs drawn straight into the map fell under 4.5 px. The pale spots
# are the tiles' studs, so they ride the tiles; the saddles are whole plates,
# so they get tiles of their own.
STUD_TILES = dict(size=TILE, parts=["back", "saddle", "head_top", "body", "head", "belly", "jaw", "fin", "fin_tip"],
                  variants=3, seed=SEED, ngons=True)

_QUIET = {"x": {"depth": 0.30}, "slash": {"depth": 0.28}, "zigzag": {"depth": 0.28},
          "studs": {"lift": 0.28}, "inlet": {"lift": 0.24}}
_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
SPOTS = dict(_FIELD, fill=(0.25, 0.55), drop=0.6, chance=1.0, color=(240, 226, 192))  # pale spots, as studs:
# small patches, since on the shared tiles (v7) full ones turned them into speckles all over
STAMPS = {
    "back": dict(field=SPOTS, alpha=_SOLID),
    "saddle": dict(field=SPOTS, alpha=_SOLID),
    "head_top": dict(field=dict(SPOTS, fill=(0.3, 0.7)), alpha=_SOLID),
    "body": dict(field=SPOTS, alpha=_SOLID),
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

# (y, half width, top, bottom), at the drawing's size: a broad, flat head, a
# round pot belly, and a tail that thins out fast behind it.
_REAL = [
    # v12: the head a third wider, a frog's, as wide as the belly behind it and twice as wide as it is deep, with
    # a little more jaw under the mouth; and the tail a quarter narrower, so the pear ends in a thin stalk.
    station(-3.80, 0.34, 0.10, -0.08),  # a broad, rounded, flat snout
    station(-3.66, 0.62, 0.20, -0.16),
    station(-3.46, 0.82, 0.30, -0.27),  # front of the mouth: very wide
    station(-3.20, 0.94, 0.38, -0.36),
    station(-2.90, 1.00, 0.45, -0.43),
    station(-2.55, 1.02, 0.52, -0.50),  # mouth corner (v12: it was at -2.90)
    station(-2.28, 1.00, 0.56, -0.54),  # the ring behind the corner, which carries the jaw's seam: it doesn't swell
    station(-2.00, 0.96, 0.60, -0.58),
    station(-1.40, 0.90, 0.64, -0.66),  # the round belly
    station(-0.80, 0.80, 0.64, -0.66),
    station(-0.20, 0.70, 0.60, -0.58),
    station(0.40, 0.52, 0.52, -0.46),
    station(1.00, 0.36, 0.43, -0.33),
    station(1.60, 0.26, 0.35, -0.22),
    station(2.15, 0.19, 0.28, -0.14),
    station(2.65, 0.14, 0.23, -0.08),
    station(3.05, 0.11, 0.20, -0.03),
    # The tail runs on into the low tail fin and tapers out inside it.
    station(3.35, 0.07, 0.17, 0.00),
    station(3.55, 0.03, 0.17, 0.01),
]
BELLY_Y = -1.15  # where the pear is fattest
# v12: short and stout. Everything behind the belly is three quarters of its length, so the pear ends in a short
# tail.
TUCK = (-0.20, 0.75)


def tuck(y):
    return y if y <= TUCK[0] else TUCK[0] + (y - TUCK[0]) * TUCK[1]


_REAL = [dict(st, y=tuck(st["y"])) for st in _REAL]


def _round(stations, y, reach, amount):
    """Widen the body around y by up to `amount`, fading out over `reach`: the
    pear seen from above."""
    out = []
    for st in stations:
        t = max(0.0, 1.0 - abs(st["y"] - y) / reach)
        out.append(dict(st, w=st["w"] + amount * t * t * (3.0 - 2.0 * t)))
    return out


# The scaredy-puff's build, pushed past the real shark (style.md,
# "Silhouettes"): a pear even unpuffed, its belly swelling deep and round from
# just behind the broad, flat head, under a rounded back; it curls up shyly,
# the head tucked a little and the tail stock tucked down behind the belly.
RISE = curve([(-3.80, -0.08), (-2.70, 0.0), (-1.20, 0.04), (tuck(0.20), 0.0), (tuck(1.40), -0.12),
              (tuck(2.60), -0.24), (tuck(3.55), -0.28)])
STATIONS = bend(sculpt(_round(_REAL, BELLY_Y, 1.8, 0.10),
                       [("bottom", BELLY_Y, 1.75, 0.40),  # the pear belly, eased in behind the head
                        ("top", -1.30, 1.50, 0.08),  # a rounded back
                        ("top", tuck(1.6), 1.1, -0.05), ("bottom", tuck(1.5), 1.1, -0.05)]), RISE)  # a thin tail
# A wide mouth across the front of the flat head.
MOUTH = lift([(-3.46, -0.10), (-3.20, -0.19), (-2.90, -0.23), (-2.55, -0.19), (-2.40, -0.15)], RISE)
JOINTS = [-2.45, -0.60] + [tuck(y) for y in (0.40, 1.30, 2.10, 2.90)]  # a long Chest: the swell bends as one
# The eyes sit a little lower than v4's, so their lids wait inside the head
# (they poked out under it), and the brows lie on the head (they floated
# above the flat head).
# Eyes (v6): the scaredy-puff's startled look. Huge, round, slightly tall gold
# eyes, wide open with no resting lids, the outer corners drooping a little;
# tiny pupils, a hint of a cat's oval, in a pale gold ring, with two glints
# that make them wet; glancing back over its shoulder. Thin, worried brows,
# arched, their inner ends up. Their tilt is steep because the head slopes
# away under them: brow_tilt turns a brow about the body's side axis before
# it's laid on the head, and a smaller one left the inner ends lower than the
# outer, a stern V (v5). The bigger eyes' lids wait a little nearer (lid_park), so
# they stay inside the head.
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "Currently a lot of them look like they just have flaps
# especially for the lower jaw on big bites"): the scaredy-puff is timid, so
# its mouth is clean, with no gum ridge and no spare rows ("doesnt need to have
# gums or thick gums for all sharks"), but it gets the same trough of a lower
# jaw, fleshy corners and ridged throat as the hunters, painted from red at the
# lips into a black gullet (DEEP_PARTS ramps), as the blue shark's is.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and dropped
# they left holes beside the jaw at rest: side_walls paints each wall's
# inner half, which shows only inside the open mouth, as the throat, and
# its outer half, the skin closing the jaw's seam at rest, stays skin.
DEEP = dict(gums="none", side_walls="gullet",
            parts=dict(tongue="mouth", lining="gullet", arch="bag", throat="gullet", gullet="gullet"))
# Its huge eyes sit low on the flat head, right over the wide mouth, so blink
# lids parked straight behind them poked through the roof of the open mouth:
# they wait further back and higher (lid_shift, drawn studs: inward, back, up),
# and close as before.
LIDS = (0.1, 0.15, 0.15)
SHARK = Shark(STATIONS, MOUTH, corner=-2.55, eye=(-3.12, 0.20 + RISE(-3.12), 0.25), joints=JOINTS, tail_end=tuck(3.40),
              eye_turn=(-0.10, 0.20), brow_half=(0.19, 0.03, 0.045), brow_lift=-0.06, scale=SCALE, tile=TILE,
              arch=0.24, chin=0.97, pupil=0.18, pupil_aspect=0.75, gaze=(-0.6, 0.05), brow_tilt=66.0, palate_lip="gum",
              gape=55, lid_park=0.40, eye_aspect=0.94, eye_round=0.56, eye_slant=-4.0, sparkle=2, iris_ring=0.55,
              brow_curve=0.12, brow_taper=0.7, deep_mouth=DEEP, lid_shift=LIDS, slot_close=0.25,
              hinge=(0.5, 0.5, 0.5),
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HEAD_END = -2.48  # body faces in front of this are "head": fewer stamps
SADDLES = (7, 9, 11, 13, 15)  # loft gaps with a dark saddle over the back
END = tuck(3.55)  # where the body ends, inside the tail fin

# The stretch of body that swells: ramping in, full, then ramping out, all
# inside Chest, so bones that ride on Chest can push it out.
PUFF_ZONE = (-2.28, -2.02, -0.95, -0.45)


def _swell_weights(p, *_):
    """The body's chain weights, with the belly and flanks of PUFF_ZONE partly
    on PuffDown and PuffL or PuffR, which push them out."""
    x, y, z = p
    base = _SHARK_WEIGHTS(p)  # the spine, throat and mouth corners, as on every shark
    t = W.ramp(y, PUFF_ZONE[0], PUFF_ZONE[1]) * (1.0 - W.ramp(y, PUFF_ZONE[2], PUFF_ZONE[3]))
    if t <= 0.0:
        return base
    st = BODY.params_at(y)
    down = max(0.0, min(1.0, (st["zc"] + 0.3 * st["h"] - z) / (1.3 * st["h"])))  # 0 on the back, 1 underneath
    f = 0.95 * t * (0.3 + 0.7 * down)  # the back swells a little too, so it rounds out like a balloon
    if f < 0.01:
        return base
    side = min(1.0, abs(x) / st["w"])
    puff = W.normalize({"PuffDown": down * (1.0 - 0.5 * side) + 1e-6, ("PuffL" if x >= 0 else "PuffR"): side + 1e-6})
    return W.mix((base, 1.0 - f), (puff, f))


_SHARK_WEIGHTS = SHARK.weights
SHARK.weights = _swell_weights  # the body loft and the fins on the body use it


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    p = "belly" if kind == "bottom" else "body" if kind == "top" else body.ROUND_SEGMENT_PARTS[k]
    upper = kind == "top" or (kind == "side" and k <= 1)  # the back, seen from above and behind
    if p == "body" and y < HEAD_END:
        return "head_top" if upper else "head"
    if upper and i in SADDLES:
        return "saddle"
    if p == "body" and upper:
        return "back"
    return p


def _side(y, z, inset=0.04):
    """A point on the left flank at (y, z), set into the skin."""
    return (BODY.surface_x(y, z) - inset, y, z)


def _low(y, up=0.14, inset=0.04):
    """A point low on the left flank, `up` above the belly."""
    return _side(y, BODY.bottom_z(y) + up, inset)


def _top(y, inset=0.05):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


def _mid(y, dz=0.0):
    """On the centreline at y, dz above the body's middle."""
    p = BODY.params_at(y)
    return (0, y, p["zc"] + dz)


# The pear is the push; every fin is toned down (style.md, "Silhouettes"):
# small, round, timid fins held close to the body, the pectorals tucked back
# along the belly, two small round dorsals far back on the tucked tail, and a
# broad, low, rounded tail fin.
PECTORAL = curved_fin(_low(-2.30, 0.20), _low(-1.78, 0.20), (BODY.surface_x(-1.80, BODY.bottom_z(-1.8) + 0.1) + 0.42,
                                                              -1.70, BODY.bottom_z(-1.8) - 0.04), n=4, bow=0.06,
                      hollow=-0.18, tip_chord=0.18, thick=(0.15, 0.05), arc=(0.04, 0.0, 0.0))  # left (+X)
PELVIC = curved_fin(_low(tuck(0.02), 0.10), _low(tuck(0.46), 0.10),
                    (BODY.surface_x(tuck(0.5), BODY.bottom_z(tuck(0.5)) + 0.1) + 0.30, tuck(0.56),
                     BODY.bottom_z(tuck(0.40)) - 0.10), n=3, bow=0.05, hollow=-0.14,
                    tip_chord=0.12, thick=(0.11, 0.04))  # left fin (+X): small and round
DORSAL = curved_fin(_top(tuck(0.72)), _top(tuck(1.38)), (0, tuck(1.24), BODY.top_z(tuck(1.05)) + 0.30), n=4, bow=0.14,
                    hollow=-0.24, tip_chord=0.20, thick=(0.15, 0.05))  # a low, soft hump, far back
DORSAL2 = curved_fin(_top(tuck(1.88), 0.04), _top(tuck(2.26), 0.04), (0, tuck(2.18), BODY.top_z(tuck(2.07)) + 0.22),
                     n=3, bow=0.12, hollow=-0.18, tip_chord=0.10, thick=(0.12, 0.04))  # smaller, further back
ANAL = curved_fin(_under(tuck(1.66), 0.03), _under(tuck(2.02), 0.03),
                  (0, tuck(1.96), BODY.bottom_z(tuck(1.84)) - 0.20), n=3, bow=0.05, hollow=-0.10, tip_chord=0.08,
                  thick=(0.10, 0.04))
# A broad, low tail fin, its long upper lobe notched near the end as on a catshark.
CAUDAL_UPPER = curved_fin(_top(tuck(2.72), 0.02), _mid(END - 0.08, 0.03), (0, END + 0.52, RISE(END) + 0.30), bow=0.08,
                          hollow=-0.16, tip_chord=0.30, thick=(0.12, 0.05))
CAUDAL_LOWER = curved_fin(_under(tuck(2.86), 0.02), _mid(END - 0.06, -0.02), (0, END + 0.16, RISE(END) - 0.34), n=4,
                          bow=0.06, hollow=-0.16, tip_chord=0.24, thick=(0.11, 0.05))


def _fins(mb):
    t = SHARK.fin_tile
    for s in (1, -1):
        a, b = ("PectoralL", "PectoralL2") if s > 0 else ("PectoralR", "PectoralR2")

        def pec(p, sp, a=a, b=b):
            if sp < 0.15:
                return {"Chest": 1.0}
            r = W.ramp(sp, 0.5, 0.85)
            return W.mix(({a: 1.0}, 1.0 - r), ({b: 1.0}, r))

        geo.fin(mb, mirror(PECTORAL, s), pec, hint=(0.2 * s, 0, 1), tip_s=0.75, name="pectoral", tile=t, cut_edges=True)
        geo.fin(mb, mirror(PELVIC, s), lambda p, sp: SHARK.weights(p), hint=(0.3 * s, 0, 1), tip_s=0.65,
                name="pelvic", tile=t, cut_edges=True)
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

    geo.fin(mb, CAUDAL_UPPER, lobe("TailUpper"), hint=(1, 0, 0), tip_s=0.70, root_cap=True, name="caudal",
            tile=t, cut_edges=True)
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.60, root_cap=True, name="caudal",
            tile=t, cut_edges=True)


def build(mb):
    # The last upper teeth at each corner are left out (end, 2026-11-01): in BIG BITE 3/4 the far corner's stood
    # out past the stretched cheek.
    # v12: the frog's mouth, wide rather than tall: many small solid needles (blades, thick at the root) right
    # round the wide jaw, where it had flat ones.
    T = dict(form="blade", thick=0.55)
    SHARK.build_head(mb, part, upper=(0.085, 0.14), lower=(0.085, 0.13), bite="grin", shrink=0.25,
                     upper_style=dict(T, end=0.12), lower_style=dict(T))
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five small slits, the last two over the pectoral fin, built as thin
    # dark plates on the skin so the plates under them can share the stud tiles.
    SHARK.gills(mb, (-2.42, -2.32, -2.22, -2.12, -2.02), z=0.02 + RISE(-2.22), length=0.24, width=0.035,
                sizes=(0.8, 0.85, 0.85, 0.8, 0.7), lean=6, flap=0.016, drop=0.06, stamp=False, slit="gill_slit")
    SHARK.finish(mb)


# ---------------------------------------------------------------- rig

_PUFF = BODY.params_at(-1.65)  # the swell's middle
BONES = SHARK.bones([
    fin_bone("TailUpper", CAUDAL_UPPER, "Tail"),
    fin_bone("TailLower", CAUDAL_LOWER, "Tail"),
    fin_bone("PectoralL", PECTORAL, "Chest", (0.0, 0.5)),
    fin_bone("PectoralL2", PECTORAL, "PectoralL", (0.5, 1.0)),
    fin_bone("PectoralR", mirror(PECTORAL, -1), "Chest", (0.0, 0.5)),
    fin_bone("PectoralR2", mirror(PECTORAL, -1), "PectoralR", (0.5, 1.0)),
    fin_bone("Dorsal", DORSAL, "Spine1"),
    fin_bone("Dorsal2", DORSAL2, "Spine4"),
    # The swell: push these out (pose "loc") and the belly and flanks follow.
    dict(name="PuffDown", head=(0, -1.65, _PUFF["zc"] - 0.4 * _PUFF["h"]),
         tail=(0, -1.65, _PUFF["zc"] - 0.8 * _PUFF["h"]), parent="Chest"),
    dict(name="PuffL", head=(0.45 * _PUFF["w"], -1.65, _PUFF["zc"] - 0.1 * _PUFF["h"]),
         tail=(0.80 * _PUFF["w"], -1.65, _PUFF["zc"] - 0.1 * _PUFF["h"]), parent="Chest"),
    dict(name="PuffR", head=(-0.45 * _PUFF["w"], -1.65, _PUFF["zc"] - 0.1 * _PUFF["h"]),
         tail=(-0.80 * _PUFF["w"], -1.65, _PUFF["zc"] - 0.1 * _PUFF["h"]), parent="Chest"),
])

# ---------------------------------------------------------------- sheets

swing, cam = SHARK.swing, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)


def at(x, y, z):
    """A focus point drawn on the old, straight body, moved with the bend."""
    return SHARK.at(x, y, z + RISE(y))

# Moves, not points: SHARK.at scales them without the bend.
PUFF = {"PuffL": {"loc": SHARK.at(0.60, 0, 0)}, "PuffR": {"loc": SHARK.at(-0.60, 0, 0)},
        "PuffDown": {"loc": SHARK.at(0, 0, -0.80)}}

CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.0), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=14.0 * SCALE, height=0.8 * SCALE, target=at(0, 0, 0.0))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 90)}),
    ("TAIL LEFT", pose({"Root": (90, 0, 0)}, swing(60, True))),
    ("TAIL RIGHT", pose({"Root": (90, 0, 0)}, swing(60, False))),
    ("PUFFED UP", pose({"Root": (0, 0, 90)}, PUFF)),
    ("PUFFED, FROM ABOVE", pose({"Root": (90, 0, 0)}, PUFF, swing(30, True))),
    ("FRIENDLY", pose({"Root": (-6, 0, 28), "Jaw": (10, 0, 0)}, HAPPY)),
    ("ANGRY BITE", pose({"Root": (-10, 0, 28), "Jaw": (GAPE, 0, 0)}, ANGRY)),
    ("BIG BITE", pose({"Root": (-10, 0, 28)}, SHARK.chomp(), ANGRY)),  # both jaws: the upper swings up too
    ("FINS UP", pose({"Root": (-8, 0, 0)}, SHARK.fins_down(-28),
                     {"PectoralL2": (0, -18, 0), "PectoralR2": (0, 18, 0)})),
]
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (4, 0, -6), "Jaw": (10, 0, 0)}, swing(18, False)),
            focus=at(0, -0.8, 0.0), camera=cam(11.0, 1.6), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, -0.3, 0.1), camera=cam(10.0, 3.2))
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.1, 0.05), camera=cam(4.0, 0.6))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(0, -3.3, 0.0), camera=cam(5.6, 0.6)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -3.0, 0.0),
         camera=cam(6.2, 0.8)),
    dict(label="BITE", pose={"Root": (0, 0, 0), "Jaw": (GAPE, 0, 0)}, focus=at(0, -3.2, -0.45), camera=cam(6.4, 0.3)),
    # The deep mouth, wide open (studkit.shark, deep_mouth). These focus points are on the bent body as built
    # (SHARK.at), since the mouth line already bends with it.
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY),
         focus=SHARK.at(0, -3.1, -0.30), camera=cam(7.0, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY),
         focus=SHARK.at(0, -3.1, -0.30), camera=cam(7.0, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY),
         focus=SHARK.at(0, -2.70, -0.30), camera=cam(7.0, 0.15)),
    dict(label="PUFFED, FRONT", pose=pose({"Root": (0, 0, 0)}, PUFF), focus=at(0, -1.6, 0.0), camera=cam(7.0, 0.4)),
    dict(label="SADDLES FROM ABOVE", pose={"Root": (0, 0, 180)}, focus=at(0, -0.4, 0.1), camera=cam(6.0, 7.0)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.0, 0.0), camera=cam(13.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark'}
