"""Blacktip reef shark: a Small (S) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own. Drawn at the template's scale and built at
2.12 times it, S's scale since the tiers were spread out. At that size fixed-size
studs need shared stud tiles (STUD_TILES), like the big NPCs.

The real blacktip reef shark (Carcharhinus melanopterus) is the classic sleek
reef shark: a short, rounded snout, a slim torpedo of a body, a tall pointed
first dorsal that often breaks the surface in shallow water, and a black tip on
every fin. It's the first of the juvenile band (style.md, "Size tiers"): a
torpedo, the first points on the fins, level brows and a small row of teeth.
- Signature: black tips on every fin, the dorsal's above all. They read from
  the follow camera and at 48 px.
- Outline (v6, pushed past the real shark): compact and nimble, a short,
  deep body under a high arched back, the head tilted up and alert, and a
  very thin tail stock sweeping up into a tall fork with a long upper lobe.
  The first dorsal towers, upright, with a deep sickle edge, and long
  sickle pectorals are held out flat. Toned down: the second dorsal, the
  anal fin and the pelvics stay small.
- A light sand body, a white belly with a white flash along the lower flank,
  and cyan eyes.
- Eyes and brows (v7): tall eyes opened so wide the white shows all round a
  small-pupilled cyan iris with two wet glints, outlined in soft sand, under
  thin brows raised high and worried, inner ends up: the jumpy lookout.
- Mouth (v9): a clean deep mouth, as befits a gentle shark: no gum ridge and
  no spare rows, but a trough of a lower jaw, fleshy corners and a ridged
  throat into black, with its small, neat, even teeth.
- v14 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): the sleek requiem shark
  pushed sleek. The body is longer and a quarter shallower, with a pointed
  snout and a waist that narrows from above; the dorsal is taller and swept
  into a sickle whose tip hangs back past its root, and the tail's upper lobe
  is longer over a short lower one. A hunter's mouth, narrow: a chin under
  the front of the mouth, the corner back behind the eye, the lips parted
  nearly to it, and 17 slim solid blades in the upper row where it had 28
  small flat ones. Still a clean mouth: the lookout is jumpy, not fierce. Its
  own mark: a pale band under the black tip of the dorsal, the pectorals and
  both tail lobes, as the real shark's dorsal has.

Size (proposed): 15.5 studs. Axes: the shark faces -Y, +Z is up, and its left
side is +X.
"""
from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, station

NAME = "blacktip-reef-shark"
OBJECT_NAME = "BlacktipReefShark"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Lookout (gentle): jumpy and alert, tall wide-open eyes with small pupils and two glints, high "
               "worried brows, a small worried mouth, head up")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 83
SCALE = 2.122002  # S, its biggest size: two steps of 1.2 x 3.2^(1/6) above the lemon shark's (user, 2026-10-31)
TILE = 1.2  # shared stud tile size in built studs

PALETTE = {
    "body": (200, 188, 164),     # light sand
    "back": (178, 166, 142),
    "head": (200, 188, 164),
    "ledge": (162, 150, 128),
    "belly": (246, 244, 238),
    "flash": (246, 244, 238),    # the white flash along the lower flank
    "jaw": (242, 240, 232),
    "gills": (200, 188, 164),
    "fin": (186, 174, 150),
    "fin_tip": (30, 30, 36),     # the signature: black tips on every fin
    "fin_band": (246, 244, 238), # and a pale band under each tip, as on the real shark's dorsal
    "mouth": (128, 36, 52),      # coral-pink inside, as on the lemon shark
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (18, 168, 226),  # bright cyan: the lookout's clear reef-water eyes
    "eye_ring": (132, 226, 248), # a pale cyan ring pinning the small pupil
    "eye_rim": (156, 142, 116),  # a soft sand outline, so the tall white reads on the pale head
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),   # two wet glints
    "brow": (110, 98, 80),
    "lid": (200, 188, 164),      # eyelids are head-coloured skin
    "lash": (90, 80, 64),
    "gum": (92, 26, 40),         # a clean mouth: dark, colouring the resting slot
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
# Smooth, flat-colour parts: no stamps, no bevel (style.md, "Smooth parts").
# The mouth is flat too, so a big shark's palate takes no room in the map.
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_rim", "eye_pupil", "eye_hi",
                 "brow", "lid", "lash", "mouth", "tongue", "gum", "gullet"]
# Shared stud tiles for every big stamped part (toolkit.md, STUD_TILES). The
# gills stay their own small plates, since stamps can't land on a shared tile.
STUD_TILES = dict(size=TILE, parts=["back", "body", "head", "ledge", "belly", "flash", "jaw", "fin", "fin_tip",
                                           "fin_band"],
                  variants=3, seed=SEED, ngons=True)

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))  # sparse patches where studs must stay quiet
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "head": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),  # the face stays quiet
    "ledge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "flash": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=(0.7, 1.0)),
    "fin_band": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_FAINT),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: the v5 shape, a short,
# rounded snout and a slim torpedo with a narrow tail stock.
_REAL = [
    station(-3.95, 0.12, 0.10, -0.06),  # snout tip
    station(-3.80, 0.32, 0.26, -0.18),
    station(-3.58, 0.50, 0.42, -0.30),
    station(-3.30, 0.55, 0.55, -0.48),  # front of the mouth: a chin under it (v14), so the teeth have a slot
    station(-3.00, 0.69, 0.66, -0.57),
    station(-2.70, 0.78, 0.74, -0.62),
    station(-2.40, 0.84, 0.80, -0.64),
    station(-2.10, 0.86, 0.84, -0.64),  # mouth corner (v14: it was at -2.40), behind the eye
    station(-1.50, 0.86, 0.88, -0.63),
    station(-0.80, 0.80, 0.86, -0.58),
    station(-0.10, 0.70, 0.78, -0.50),
    station(0.60, 0.57, 0.66, -0.40),
    station(1.20, 0.44, 0.54, -0.30),
    station(1.75, 0.32, 0.42, -0.21),
    station(2.20, 0.22, 0.33, -0.13),
    station(2.55, 0.15, 0.27, -0.07),
    # The tail runs on into the tail fork and tapers out between the lobes.
    station(2.80, 0.10, 0.24, -0.02),
    station(2.95, 0.05, 0.22, 0.02),
]
# The Lookout, pushed past the real shark (style.md, "Silhouettes"): compact
# and nimble. The snout is shorter and rounder (still a cone with its nose
# dome); the body behind the mouth is 14% shorter; the back arches high over
# it and the belly deepens mid-body, never right behind the jaw; the waist
# slims to a thin tail stock that sweeps up into the tall tail; and the head
# tilts up, alert.
# v14 (user, 2026-11-24: "I want each one to feel more unique from each-other
# while still best representing the shark"): the sleek requiem shark pushed
# sleek. The body is nearly its real length again (0.93, not 0.86) and a
# quarter shallower (the hump and the belly bump mostly gone), the snout comes
# to a point, and the waist narrows from above ("width") into the tail stock.
SQUASH = (-2.40, 0.93)  # behind the head, every length times 0.93


def squash(y):
    return y if y <= SQUASH[0] else SQUASH[0] + (y - SQUASH[0]) * SQUASH[1]


def resample(stations, ys):
    """The stations' shape at ys, along smooth curves through them: dense
    stations, so the bumps and the bend come out as curves, not as a tent."""
    w = curve([(st["y"], st["w"]) for st in stations])
    top = curve([(st["y"], st["zc"] + st["h"]) for st in stations])
    bottom = curve([(st["y"], st["zc"] - st["h"]) for st in stations])
    return [station(y, w(y), top(y), bottom(y)) for y in ys]


_SNOUT = [station(-3.96, 0.08, 0.09, -0.03), station(-3.79, 0.22, 0.22, -0.13), station(-3.56, 0.39, 0.38, -0.28)]
CORNER = squash(-2.10)  # the mouth corner: a station
_BODY_YS = [-2.40, CORNER, -1.83, -1.53, -1.22, -0.91, -0.60, -0.29, 0.02, 0.33, 0.64, 0.95, 1.25, 1.54, 1.80, 2.04,
            2.24, 2.40, 2.50, squash(2.95)]
_SHORT = _SNOUT + _REAL[3:6] + resample([dict(st, y=squash(st["y"])) for st in _REAL[6:]], _BODY_YS)
RISE = curve([(-3.96, 0.16), (-2.40, 0.07), (-1.10, 0.0), (0.50, -0.02), (1.60, 0.04), (2.58, 0.27)])
STATIONS = bend(sculpt(_SHORT, [("top", -1.10, 2.00, 0.24), ("bottom", -0.50, 1.60, 0.07),
                                ("top", 1.60, 1.00, -0.12), ("bottom", 1.60, 1.00, -0.08),
                                ("width", -1.30, 1.20, 0.05), ("width", 1.10, 1.50, -0.09)]), RISE)
MOUTH = lift([(-3.30, -0.20), (-3.00, -0.29), (-2.70, -0.35), (-2.40, -0.37), (CORNER, -0.31), (CORNER + 0.14, -0.26)],
             RISE)
EYE_Y, EYE_Z = -2.95, 0.22
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "Currently a lot of them look like they just have flaps
# especially for the lower jaw on big bites"): the lookout is gentle and jumpy,
# not a menace, so its mouth is clean, with no gum ridge and no spare rows
# ("doesnt need to have gums or thick gums for all sharks"), but it gets the
# same trough of a lower jaw, fleshy corners and ridged throat as the hunters.
# Its throat runs into black (DEEP_PARTS), and its tongue is the mouth's red.
# Its palate's edge has few points, so the skin walls from it down to the
# throat at each corner were wide pale slabs beside the throat in a big
# bite: side_walls=False leaves them out, and the jaw's skin and the cheek
# close the outside.
DEEP = dict(gums="none", side_walls=False,
            parts=dict(tongue="mouth", lining="gullet", arch="bag", throat="gullet", gullet="gullet"))
# Eyes (style.md, "Personality"): the Lookout's, jumpy and alert. Tall, soft eyes
# opened so wide the white shows all round a small cyan iris, small pupils with
# two wet glints, a soft sand outline so the tall shape reads on the pale head,
# and thin brows raised high in a worried arch, inner ends up.
SHARK = Shark(STATIONS, MOUTH, corner=CORNER, eye=(EYE_Y, EYE_Z + RISE(EYE_Y), 0.25),
              joints=[CORNER + 0.12] + [squash(y) for y in (-0.70, 0.20, 1.00, 1.70, 2.30)], tail_end=squash(2.80),
              brow_half=(0.20, 0.030, 0.06), brow_lift=0.12, brow_tilt=30.0, scale=SCALE, tile=TILE, iris=0.58,
              pupil=0.24, gaze=(0.5, 0.3), gape=65, eye_aspect=0.80, eye_round=0.50, eye_slant=-4.0, sparkle=2,
              eye_rim=0.13, iris_ring=0.72, brow_curve=0.10, brow_end=-0.08, brow_taper=0.7,
              brow_turn=8.0, deep_mouth=DEEP, slot_close=0.2, hinge=(0.55, 0.5, 0.5),
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HEAD_END = CORNER + 0.10  # body faces in front of this are "head": quieter studs
GILL_YS = [squash(y) for y in (-1.90, -1.80, -1.70, -1.60, -1.51)]  # the first slit behind the mouth corner
GILLS = (squash(-1.97), squash(-1.47))  # y range of the gill plates, which carry the gill stamps
FLASH = (squash(-0.50), squash(1.70))  # y range of the white flash along the lower flank
TAIL_END = STATIONS[-1]["y"]


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if kind == "bottom":
        return "belly"
    if kind == "top" or k <= 1:
        return "head" if y < HEAD_END else "back"
    if GILLS[0] < y < GILLS[1] and k in (2, 3):
        return "gills"
    if k == 4:
        return "flash" if FLASH[0] < y < FLASH[1] else "ledge"
    if k >= 5:
        return "belly"
    return "head" if y < HEAD_END else "body"


def _flank(y, f, inset=0.04):
    """A point on the left flank (+X) at y, f of the way from the body's centre
    line to its top (f > 0) or bottom (f < 0), set into the skin."""
    p = BODY.params_at(y)
    z = p["zc"] + f * p["h"]
    return (BODY.surface_x(y, z) - inset, y, z)


def _top(y, inset=0.06):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


def _end(dz):
    """A point inside the tail's last station, dz above its centre."""
    return (0, TAIL_END - 0.02, BODY.params_at(TAIL_END)["zc"] + dz)


# The Lookout's fins are pushed where it's alert and toned down elsewhere
# (style.md, "Silhouettes"): a towering upright sickle of a dorsal and a tall
# fork of a tail, like ears pricked up, and long sickle pectorals held out flat;
# the second dorsal, the anal and the pelvics stay small.
PECTORAL = curved_fin(_flank(-1.92, -0.52), _flank(-1.30, -0.60), (2.55, -0.10, BODY.params_at(-1.6)["zc"] - 1.00),
                      n=6, bow=0.10, hollow=0.28, tip_chord=0.05, thick=(0.18, 0.05),
                      arc=(0.0, 0.0, 0.06))  # left (+X): a long sickle held out, its middle a touch up
# v14: taller still and swept, a sickle whose tip hangs back past its root.
DORSAL = curved_fin(_top(-1.12), _top(-0.14), (0, 0.22, BODY.top_z(-0.6) + 2.30), n=7, bow=0.13, hollow=0.30,
                    tip_chord=0.06, thick=(0.22, 0.05))
DORSAL2 = curved_fin(_top(1.50, 0.04), _top(1.76, 0.04), (0, 1.84, BODY.top_z(1.62) + 0.24), n=3, bow=0.04,
                     hollow=0.15, tip_chord=0.04, thick=(0.10, 0.04))  # tiny
PELVIC = curved_fin(_flank(0.60, -0.62), _flank(0.90, -0.62), (0.50, 1.04, BODY.bottom_z(0.90) - 0.22), n=3,
                    bow=0.06, hollow=0.15, tip_chord=0.05, thick=(0.09, 0.04))  # left fin (+X), small
ANAL = curved_fin(_under(1.48, 0.03), _under(1.74, 0.03), (0, 1.82, BODY.bottom_z(1.62) - 0.21), n=3, bow=0.04,
                  hollow=0.12, tip_chord=0.04, thick=(0.09, 0.04))  # tiny
# The requiem sharks' tail (style.md, "Silhouettes"): a long upper lobe, longer still in v14, over a short lower one.
CAUDAL_UPPER = curved_fin(_top(2.02, 0.02), _end(0.05), (0, 4.10, BODY.params_at(TAIL_END)["zc"] + 2.50), n=7,
                          bow=0.08, hollow=0.22, tip_chord=0.06, thick=(0.15, 0.04))
CAUDAL_LOWER = curved_fin(_under(2.16, 0.02), _end(0.0), (0, 3.16, BODY.params_at(TAIL_END)["zc"] - 1.20),
                          bow=0.08, hollow=0.18, tip_chord=0.06, thick=(0.14, 0.04))  # a short, strong lower lobe


def _cut(stations, s):
    """The fin's stations with one more at span s."""
    if any(abs(st["s"] - s) < 1e-6 for st in stations):
        return stations
    out = []
    for a, b in zip(stations, stations[1:]):
        out.append(a)
        if a["s"] < s < b["s"]:
            f = (s - a["s"]) / (b["s"] - a["s"])
            out.append(dict(s=s, le=geo.lerp(a["le"], b["le"], f), te=geo.lerp(a["te"], b["te"], f),
                            t=a["t"] + (b["t"] - a["t"]) * f))
    return out + [stations[-1]]


def banded(mb, stations, weight_fn, band, tip, root_cap=False, **kw):
    """A fin with the blacktip's own mark (v14; user, 2026-11-24: each shark
    with something no other has): a pale band from span `band` to `tip`, and
    the black tip beyond it. geo.fin paints two parts, so the fin is built in
    two lengths that meet on one chord station."""
    sts = _cut(_cut(stations, band), tip)
    low = [st for st in sts if st["s"] <= tip + 1e-6]
    high = [st for st in sts if st["s"] >= tip - 1e-6]
    geo.fin(mb, low, weight_fn, parts=("fin", "fin_band"), tip_s=band, root_cap=root_cap, tip_cap=False, **kw)
    geo.fin(mb, high, weight_fn, parts=("fin_tip", "fin_tip"), tip_s=0.0, **kw)


def _fins(mb):
    t = SHARK.fin_tile
    for s in (1, -1):
        a, b = ("PectoralL", "PectoralL2") if s > 0 else ("PectoralR", "PectoralR2")

        def pec(p, sp, a=a, b=b):
            if sp < 0.15:
                return {"Chest": 1.0}
            r = W.ramp(sp, 0.5, 0.85)
            return W.mix(({a: 1.0}, 1.0 - r), ({b: 1.0}, r))

        banded(mb, mirror(PECTORAL, s), pec, 0.66, 0.78, hint=(0.25 * s, 0, 1), name="pectoral", tile=t,
               cut_edges=True)
        geo.fin(mb, mirror(PELVIC, s), lambda p, sp: SHARK.weights(p), hint=(0.4 * s, 0, 1), tip_s=0.65,
                name="pelvic", tile=t, cut_edges=True)
    # The dorsal's tip is the biggest, over the widest band: it is what breaks the surface.
    banded(mb, DORSAL, lambda p, sp: SHARK.weights(p) if sp < 0.2 else {"Dorsal": 1.0}, 0.50, 0.68,
           hint=(1, 0, 0), name="dorsal", tile=t, cut_edges=True)
    geo.fin(mb, DORSAL2, lambda p, sp: SHARK.weights(p) if sp < 0.2 else {"Dorsal2": 1.0},
            hint=(1, 0, 0), tip_s=0.75, name="dorsal2", tile=t, cut_edges=True)
    geo.fin(mb, ANAL, lambda p, sp: SHARK.weights(p), hint=(1, 0, 0), tip_s=0.65, name="anal", tile=t, cut_edges=True)

    def lobe(bone):
        def w(p, sp):
            if sp < 0.2:
                return {"Tail": 1.0}
            return W.mix(({"Tail": 1.0}, 1.0 - W.ramp(sp, 0.2, 0.6)), ({bone: 1.0}, W.ramp(sp, 0.2, 0.6)))
        return w

    banded(mb, CAUDAL_UPPER, lobe("TailUpper"), 0.62, 0.74, root_cap=True, hint=(1, 0, 0), name="caudal", tile=t,
           cut_edges=True)
    banded(mb, CAUDAL_LOWER, lobe("TailLower"), 0.36, 0.52, root_cap=True, hint=(1, 0, 0), name="caudal", tile=t,
           cut_edges=True)


def build(mb):
    # v14: a hunter's mouth, narrow. Slim pointed solid blades, fewer and bigger, the biggest a little way round
    # from the front (profile), in a grin that runs back behind the eye with the lips parted nearly to the corner
    # (slot_close). Still a clean mouth with no gums: the lookout is jumpy, not fierce.
    T = dict(form="blade", thick=0.45, profile=[(0.0, 0.85), (0.2, 1.0), (0.75, 0.8), (1.0, 0.5)])
    SHARK.build_head(mb, part, upper=(0.17, 0.26), lower=(0.15, 0.19), bite="overbite", shrink=0.15,
                     upper_style=dict(T, hook=6), lower_style=dict(T, square=True, stand=0.4))
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five short slits, on the body's side wherever the bend puts it.
    SHARK.gills(mb, GILL_YS, z=BODY.params_at(GILL_YS[2])["zc"] - 0.01, length=0.30,
                sizes=(0.85, 0.95, 1.0, 0.95, 0.8), lean=8, flap=0.02)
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
    fin_bone("Dorsal2", DORSAL2, "Spine4"),
])

# ---------------------------------------------------------------- sheets

swing, at, cam = SHARK.swing, SHARK.at, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)

CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, -0.3, 0.45), lens=50, size=(800, 560),
              sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=14.0 * SCALE, height=0.8 * SCALE, target=at(0, -0.3, 0.45))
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
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (-4, 0, -6), "Jaw": (10, 0, 0)}, swing(18, False)),
            focus=at(0, -0.8, 0.55), camera=cam(11.5, 0.9), phone_px=(96, 48))
# The gameplay camera follows behind the player's own shark: the black tips
# have to read from here.
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, -0.4, 0.7), camera=cam(10.0, 3.2))
EXPRESSIONS = SHARK.expressions(focus=at(*lift((0, -2.95, 0.2), RISE)), camera=cam(4.2, 0.4))
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 14), "Jaw": (8, 0, 0)}, focus=at(*lift((0, -3.1, 0.1), RISE)),
         camera=cam(5.0, 0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(*lift((0, -2.8, 0.1), RISE)),
         camera=cam(5.8, 0.6)),
    # The deep mouth, wide open (studkit.shark, deep_mouth).
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -2.5, -0.25),
         camera=cam(9.0, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -2.5, -0.25),
         camera=cam(9.0, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -2.10, -0.30),
         camera=cam(9.0, 0.15)),
    dict(label="DORSAL", pose={"Root": (0, 0, 90)}, focus=at(0, -0.4, 2.0), camera=cam(8.6, 0.8)),
    dict(label="FLANK", pose={"Root": (0, 0, 90)}, focus=at(0, -0.6, 0.3), camera=cam(6.6, 0.5)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 2.8, 0.8), camera=cam(7.6, 0.8)),
    dict(label="TAIL JOINT", pose={"Root": (0, 0, 70)}, focus=at(0, TAIL_END, BODY.params_at(TAIL_END)["zc"]),
         camera=cam(3.0, 0.3)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, -0.3, 0.4), camera=cam(13.5, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark'}
