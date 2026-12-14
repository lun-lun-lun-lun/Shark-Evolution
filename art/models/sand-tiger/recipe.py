"""Sand tiger shark: a Large (L) player shark, in the advanced stud style.

Built from the animal's general shape, with no references downloaded, on the
lemon shark's rig through studkit.shark (the same bones, face rig and mouth
machinery) on a body of its own, drawn at the template's size and built at
4.50 times it (L: each tier is 1.2 x 3.2^(1/6) times the one below; user,
2026-10-31), on shared stud tiles: 1.9 studs, 3 variants, with its small
faces (nose dome, fin tips, caps) on the tiles too. The gill slits are built
as thin dark plates on the skin, so the plates under them share the tiles.

The sand tiger (Carcharias taurus) looks fiercer than it is: rows of long,
thin, crooked teeth stick out of its mouth even when it's closed. It's bulky
and humpbacked, with a pointed, flattened snout, small yellow eyes, two dorsal
fins of nearly one size set well back, a long upper tail lobe, and a light
bronze coat with reddish-brown spots on its back half. The design pushes
those, following reports/Shark character design appeal.md (the juvenile
band):
- Signature: the snaggle-toothed grin. Long, crooked fangs jut out of the
  closed mouth every which way: down and out from the upper lip, and forward
  and up from the jaw's front, over the regular rows.
- Outline (v5, pushed past the real shark): a big hump rising behind the
  low, pointed head, a bulky body over a soft, round belly, and the whole
  back half hanging tail-down, the way a sand tiger hovers, with a long, low
  upper lobe drooping behind. Two big, soft-tipped dorsals of nearly one
  size set well back, an anal fin to match, and soft, rounded pectorals and
  pelvics. Toned down: a short lower lobe. The great white is a robust
  torpedo, the tiger shark big-headed and pot-bellied, the great hammerhead
  hammer-headed under a towering sickle, and the thresher compact with a
  scythe tail.
- Light bronze with reddish-brown stud spots on its back half.
- Eyes and brows (v6): big, round, soft eyes drooping at the outer corners
  over a smiling lower lid, big pupils with three glints in a warm amber-gold
  iris round a honey ring; thin, arched brows with raised inner ends, worried
  and kind.
- Mouth (v8): a deep mouth with light gums: a thin pink gum line and one
  spare row behind ragged needles that stick out every way and hook into the
  mouth, the front ones longest, under the snaggle fangs; a trough of a lower
  jaw, fleshy corners and a ridged throat into black.
- v13 (user, 2026-11-24: "I want each one to feel more unique from each-other
  while still best representing the shark. Also I feel like the teeth and jaw
  are a bit lacking for a lot of sharks", with Hungry Shark World pictures as
  examples of the qualities, never the designs): a mouth that never quite
  shuts. It runs back behind the eye on a deeper jaw, its lips parted nearly
  to the corner, and both rows show at rest: 45 solid daggers (slender fangs
  that curve in), twice as wide and half as long again as the 73 flat needles
  they replace, crooked, the front ones longest, on a pink gum (the lower rim
  is gum now; the upper gum line stays thin, with one spare row). The snaggle
  fangs are solid too, 14 where there were 19. The hunch is half as high
  again over a stouter body, the flattened snout tips up at its end, and the
  two dorsals are twins, the second as big as the first. The gills and
  pectorals moved back behind the new corner. The eyes and brows are as they
  were: it is still the softie.

Size (proposed): 4.50 times the lemon shark's drawing, 39.3 studs. Axes: the
shark faces -Y, +Z is up, and its left side is +X.
"""
import random

from studkit import geo
from studkit import weights as W
from studkit.shark import Shark, bend, curve, curved_fin, fin_bone, mirror, pose, sculpt, solid_tooth, station

NAME = "sand-tiger"
OBJECT_NAME = "SandTiger"
# What its face and shape say (creatures.md, "Personality").
PERSONALITY = ("The Softie (gentle): scary snaggle teeth always showing, but big, soft, smiling eyes with three"
               " glints, drooping at their outer corners, under worried, raised inner brows")
TEXTURE_SIZE = 512
TRI_BUDGET = 5000
SEED = 1223  # new stud patches: its old map was flagged (the user, 2026-11-06: "fix the flagged sharks and remaining risks"; AGENTS.md, "Uploading to Roblox")
FIXED_SEED = 223  # what its shape and chunks keep, so the mesh and SectionData stay as they were
SCALE = 4.502893  # L: each tier is 1.2 x 3.2^(1/6) times the one below (user, 2026-10-31)
TILE = 1.9  # shared stud tile size in built studs

PALETTE = {
    "back": (146, 140, 126),     # grey-brown, as the real shark, and off skin tones (the user, 2026-11-06); it was light bronze
    "body": (164, 158, 142),
    "rear": (164, 158, 142),     # the spotted back half
    "rear_back": (146, 140, 126),
    "head": (164, 158, 142),
    "ledge": (148, 142, 128),
    "belly": (242, 234, 220),
    "jaw": (238, 228, 212),
    "gill_slit": (64, 53, 40),   # the slits, built as thin dark plates on the skin
    "fin": (150, 144, 130),
    "fin_tip": (150, 144, 130),
    "mouth": (128, 36, 52),
    "tongue": (204, 96, 110),
    "bag": (64, 16, 28),
    "tooth": (250, 249, 242),
    "tooth_side": (206, 210, 218),
    "eye_white": (250, 248, 240),
    "eye_iris": (236, 156, 44),  # warm amber-gold
    "eye_ring": (252, 210, 120),  # a honey ring round the pupil: warm and glassy
    "eye_pupil": (18, 16, 22),
    "eye_hi": (246, 244, 236),
    "brow": (92, 84, 72),
    "lid": (164, 158, 142),
    "lash": (84, 74, 62),
    "gum": (200, 118, 128),      # a thin, duller flesh-pink gum line (light gums)
    "gullet": (24, 6, 12),       # the throat's far end, nearly black
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow", "lid",
                 "lash", "mouth", "tongue", "gum", "gill_slit", "gullet"]
STUD_TILES = dict(size=TILE, parts=["back", "body", "rear", "rear_back", "head", "ledge", "belly", "jaw", "fin",
                                    "fin_tip"], variants=2, seed=SEED, ngons=True)

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
SPOTS = dict(_FIELD, fill=(0.4, 0.9), drop=0.7, chance=1.0, color=(92, 66, 52))  # dark reddish-brown spots, as studs
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "rear": dict(field=SPOTS, alpha=_SOLID),
    "rear_back": dict(field=SPOTS, alpha=_SOLID),
    "head": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "ledge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
}

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), at the drawing's scale: a low, pointed,
# flattened head, and a hump that rises behind it.
_REAL = [
    station(-3.85, 0.10, 0.27, 0.16),  # a pointed, flattened snout, tipped up at its end (v13)
    station(-3.66, 0.28, 0.28, 0.00),
    station(-3.40, 0.44, 0.31, -0.16),
    station(-3.10, 0.58, 0.36, -0.52),  # front of the mouth: long and low, over a deep jaw (v13)
    station(-2.80, 0.68, 0.48, -0.60),
    station(-2.48, 0.76, 0.62, -0.64),
    station(-2.10, 0.82, 0.78, -0.66),  # mouth corner, behind the eye (v13)
    station(-1.60, 0.84, 0.94, -0.64),  # the hump rises behind the head
    station(-1.00, 0.85, 1.02, -0.62),
    station(-0.35, 0.82, 1.00, -0.60),
    station(0.30, 0.74, 0.90, -0.54),
    station(0.95, 0.62, 0.76, -0.45),
    station(1.55, 0.48, 0.60, -0.34),
    station(2.10, 0.34, 0.45, -0.23),
    station(2.55, 0.23, 0.34, -0.13),
    station(2.90, 0.16, 0.27, -0.06),
    station(3.15, 0.10, 0.23, -0.01),
    station(3.30, 0.05, 0.21, 0.01),
]


def _widen(stations, k):
    """Each station's half width times k(y)."""
    return [dict(st, w=st["w"] * k(st["y"])) for st in stations]


def _between(stations, ys):
    """Extra stations at ys, on straight lines between the old ones, so a bump
    pushed over them comes out round rather than as a ridge."""
    out = list(stations)
    for y in ys:
        a, b = next((a, b) for a, b in zip(stations, stations[1:]) if a["y"] < y < b["y"])
        t = (y - a["y"]) / (b["y"] - a["y"])
        out.append({k: a[k] + (b[k] - a[k]) * t for k in ("y", "w", "h", "zc")})
    return sorted(out, key=lambda st: st["y"])


# The softie's build, pushed past the real shark (style.md, "Silhouettes"): a
# big hump rising behind the low, pointed head, a bulky body over a soft, round
# belly, and the whole back half hanging tail-down, the way a sand tiger
# hovers, with the tail lobe drooping behind. The head and face are left as
# they were.
WIDE = curve([(-2.4, 1.0), (-1.4, 1.16), (0.2, 1.18), (1.4, 1.0)])
RISE = curve([(-2.2, 0.0), (-1.2, 0.0), (0.2, -0.10), (1.6, -0.34), (3.30, -0.66)])
# v13: the hunch higher and the body stouter under it (the hump, WIDE and the belly), behind a snout tipped up.
STATIONS = bend(sculpt(_widen(_between(_REAL, (-1.85, -1.30, -0.68, -0.02)), WIDE),
                       [("top", -1.30, 1.30, 0.46), ("bottom", -0.30, 1.60, 0.30)]), RISE)
# v13: the mouth runs back a station, behind the eye, as a real sand tiger's does.
MOUTH = [(-3.10, -0.20), (-2.80, -0.28), (-2.48, -0.30), (-2.10, -0.24), (-1.94, -0.20)]
# A deep mouth (studkit.shark, deep_mouth; style.md, "Mouths have depth"; user,
# 2026-10-31: "I want the mouths and interior on creatures to be more accurate
# to the specific animal and menacing"): the lower jaw a trough, fleshy
# corners, and a ridged throat into black. Light gums, a thin pink gum line and
# one spare row: the softie only looks fierce ("doesnt need to have gums or
# thick gums for all sharks").
# v13: the lower rim is painted gum (gums="realistic" paints it; gum= and rows=
# keep the light level's thin upper gum and single spare row): from the front
# the lower daggers stood on a white band of skin and didn't read.
# Painted darker the deeper it goes (DEEP_PARTS), as on the great white: red at
# the lips, then dark, then black, so the open mouth reads as a hole ringed by
# pink gums and white teeth, even on phones that draw no shadows. The gentle
# shark's roof stays red a little further in before it darkens.
# The skin walls from the palate's back edge down to the throat at each
# corner showed as pale slivers in the open mouth in big bites, and dropped
# they left holes beside the jaw at rest: side_walls paints each wall's
# inner half, which shows only inside the open mouth, as the throat, and
# its outer half, the skin closing the jaw's seam at rest, stays skin.
DEEP = dict(gums="realistic", gum=0.15, rows=1, side_walls="gullet",
            parts=dict(palate=("mouth", "bag", "gullet"), gum_in=("mouth", "bag"), ridge=("mouth", "bag"),
                       wall=("mouth", "bag", "gullet"), floor=("bag", "gullet"), tongue="bag", lining="gullet",
                       arch="bag", throat="gullet", gullet="gullet", fold="gum"))
# Ragged needles (user, 2026-10-31: "teeth shapes specifc to the shark"): a
# sand tiger's teeth are long, thin and crooked, sticking out every way. Each
# leans a random way (crooked), tips back into the mouth (hook), and the four
# nearest the front of each row are half as long again (fangs), as a real sand
# tiger's front teeth are the longest; the snaggle fangs (_snaggle) jut over
# them.
# v13: solid (form="dagger": slender fangs that curve in), twice as wide and half as long again, so about half
# as many go round, the longest at the front.
NEEDLES = dict(crooked=22, hook=10, fangs=4, fang_scale=1.35, form="dagger", bend=0.3, thick=0.6,
               profile=[(0.0, 1.0), (0.5, 0.92), (0.85, 0.75), (1.0, 0.5)])
# Eyes and brows (user, 2026-10-31: "I wanna see the eyes changed per shark"): the softie's kind eyes, all the
# softer against the snaggle teeth. Bigger (0.20, was 0.16), round, soft-cornered eyes drooping at their outer
# corners, where a sliver of upper lid slopes down (lid_tilt < 0), over a smiling lower lid; big round pupils,
# three glints and a warm amber-gold iris round a honey ring, looking a little down; thin, arched brows with
# their inner ends raised, worried and kind, drooping at the back. On this low, sloping head brow_tilt alone
# laid the brows in a stern V, so brow_turn turns them up on the skin: about 24 degrees against the eye.
SHARK = Shark(STATIONS, MOUTH, corner=-2.10, eye=(-2.98, 0.17, 0.20), joints=[-1.98, -0.60, 0.50, 1.30, 2.00, 2.70],
              tail_end=3.15, brow_half=(0.20, 0.035, 0.05), brow_lift=0.03, brow_tilt=14.0, scale=SCALE, tile=TILE,
              arch=0.35, chin=0.65, iris=0.68, pupil=0.48, gaze=(0.3, -0.1), lid_rest=(0.07, 0.16),
              lid_tilt=(-14.0, 0.0), gape=60, eye_round=0.55, eye_slant=-10.0, sparkle=3, iris_ring=0.86,
              brow_turn=62.0, brow_curve=0.08, brow_end=-0.10, brow_taper=0.6, deep_mouth=DEEP,
              slot_close=0.2, hinge=(0.55, 0.5, 0.5),
              spine_blend="smooth")
GAPE = SHARK.gape  # how wide it opens to bite
BODY = SHARK.body
HEAD_END = -2.25
REAR = -0.30  # the spots cover the body behind here
GILL_YS = (-1.96, -1.85, -1.74, -1.63, -1.53)  # behind the mouth's corner


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if kind == "bottom" or k >= 5:
        return "belly"
    # The plates under the gill slits are plain skin on the shared tiles: the slits are built on top.
    if k == 4:
        return "ledge"
    if kind == "top" or k <= 1:
        return "head" if y < HEAD_END else "rear_back" if y > REAR else "back"
    return "head" if y < HEAD_END else "rear" if y > REAR else "body"


def _fang(mb, root, down, out, width, height, bone):
    """A long, thin tooth: `down` is where it points, `out` the way its face looks."""
    d = geo.norm(down)
    o = geo.norm(geo.sub(out, geo.mul(d, geo.dot(out, d))))
    solid_tooth(mb, root, geo.cross(d, o), d, o, width, height, (0.03, 0.05),
                {bone: 1.0} if bone != "Head" else SHARK.jaw_mix({"Head": 1.0}, root), form="dagger", bend=0.25)


def _snaggle(mb):
    """The signature: long, crooked fangs that stick out of the closed mouth
    every which way, over the regular rows. The upper ones splay down and out
    from the lip; the jaw's front ones jut forward and up, in front of it."""
    rng = random.Random(FIXED_SEED * 13)
    front, corner = SHARK.front, SHARK.corner
    for s in (1, -1):
        for k in range(4):  # v13: four a side where there were six, each a solid fang
            y = front + 0.14 + (corner - 0.30 - front - 0.14) * k / 3
            _a, x_e, z_e = SHARK.palate_cut(y)  # the upper lip, raised over the resting slot
            _fang(mb, (s * x_e * 0.97, y, z_e + 0.02), (s * rng.uniform(0.15, 0.50), rng.uniform(-0.35, 0.15), -1.0),
                  (s, 0.0, 0.0), 0.10, rng.uniform(0.30, 0.42), "Head")
    a0, x0, _z0 = SHARK.cut(front)
    zm0 = SHARK.mouth_z(front)
    up0, down0 = SHARK.slot_at(front)
    for f in (-0.5, 0.0, 0.5):  # across the front of the upper lip
        x = f * x0
        _fang(mb, (x, front, zm0 + up0 - a0 * x * x + 0.02),
              (x * 0.9 + rng.uniform(-0.1, 0.1), -rng.uniform(0.3, 0.6), -1.0),
              (0.0, -1.0, 0.0), 0.10, rng.uniform(0.32, 0.42), "Head")
    xj = x0 * SHARK.jaw_taper(front) * 0.97
    for f in (-0.5, 0.0, 0.5):  # jutting forward and up from the jaw's front
        x = f * xj
        _fang(mb, (x, front + 0.03, zm0 - down0 - a0 * x * x - 0.03), (x * 0.6, -0.9, 0.55), (0.0, -0.4, 1.0), 0.10,
              rng.uniform(0.28, 0.36), "Jaw")


def _side(y, z, inset=0.04):
    """A point on the left flank at (y, z), set into the skin."""
    return (BODY.surface_x(y, z) - inset, y, z)


def _top(y, inset=0.06):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.04):
    return (0, y, BODY.bottom_z(y) + inset)


# The signature fins are pushed, the small ones kept small (style.md, "Silhouettes").
PECTORAL = curved_fin(_side(-1.86, -0.52, 0.06), _side(-1.06, -0.64, 0.06), (1.98, -1.08, -1.30), bow=0.10,
                      hollow=-0.10, tip_chord=0.18, thick=(0.17, 0.05),
                      arc=(0.0, 0.0, -0.08))  # left (+X): soft, rounded
PELVIC = curved_fin(_side(0.36, BODY.bottom_z(0.36) + 0.10), _side(0.88, BODY.bottom_z(0.88) + 0.10),
                    (0.74, 0.86, BODY.bottom_z(0.88) - 0.30), n=3, bow=0.06, hollow=-0.06, tip_chord=0.12,
                    thick=(0.11, 0.05))  # left fin (+X): rounded
DORSAL = curved_fin(_top(-0.06), _top(0.82), (0, 0.74, BODY.top_z(0.38) + 1.12), n=5, bow=0.10, hollow=0.04,
                    tip_chord=0.16, thick=(0.18, 0.05))  # set back behind the hump: a broad, soft-tipped sail
DORSAL2 = curved_fin(_top(1.12), _top(1.98), (0, 1.94, BODY.top_z(1.55) + 1.10), n=5, bow=0.10, hollow=0.04,
                     tip_chord=0.16, thick=(0.18, 0.05))  # v13: its twin, the same size (it was a little smaller)
ANAL = curved_fin(_under(1.46, 0.03), _under(2.06, 0.03), (0, 1.98, BODY.bottom_z(1.76) - 0.44), n=4, bow=0.08,
                  hollow=0.02, tip_chord=0.12, thick=(0.13, 0.05))  # about the second dorsal's size
CAUDAL_UPPER = curved_fin(_top(2.52, 0.02), (0, 3.26, RISE(3.26) + 0.12), (0, 4.80, RISE(3.3) + 0.54), n=6,
                          bow=0.08, hollow=0.04, tip_chord=0.09, thick=(0.15, 0.04),
                          arc=(0.0, 0.0, -0.12))  # a long, low lobe, drooping behind
CAUDAL_LOWER = curved_fin(_under(2.80, 0.02), (0, 3.28, RISE(3.28) + 0.10), (0, 3.56, RISE(3.3) - 0.42), n=3,
                          bow=0.06, hollow=0.06, tip_chord=0.08, thick=(0.12, 0.04))  # short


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
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), hint=(1, 0, 0), tip_s=0.65, root_cap=True, name="caudal",
            tile=t, cut_edges=True)


def build(mb):
    # The softie's scary grin (v8): ragged needles (NEEDLES), a little longer
    # than v7's (0.20 and 0.22 tall).
    # v13: both rows show in a mouth that never quite shuts (a grin's slot, parted nearly to the corner).
    SHARK.build_head(mb, part, upper=(0.12, 0.34), lower=(0.12, 0.34), bite='grin', shrink=0.2, upper_style=NEEDLES,
                      lower_style=dict(NEEDLES, stand=0.5))
    _snaggle(mb)
    SHARK.build_eyes(mb)
    _fins(mb)
    # Gills: Five long slits, all ahead of the pectoral fin.
    SHARK.gills(mb, GILL_YS, z=0.34, length=0.34, sizes=(0.9, 1.0, 1.0, 0.95, 0.85), lean=6, flap=0.022,
                stamp=False, slit="gill_slit")  # built slits: stamped ones need untiled plates, too big at L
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
    fin_bone("Dorsal2", DORSAL2, "Spine3"),
])

# ---------------------------------------------------------------- sheets

swing, at, cam = SHARK.swing, SHARK.at, SHARK.cam
ANGRY, HAPPY = SHARK.brows(22), SHARK.brows(-12)

CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, 0, 0.2), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=14.5 * SCALE, height=0.8 * SCALE, target=at(-0.45, 0, 0.1))  # side-on, y runs along -x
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
# The mouth shut: the snaggle fangs show anyway.
HERO = dict(pose=pose({"Root": (-8, -6, 32), "Head": (0, 0, -6)}, swing(18, False)),
            focus=at(0, -0.6, 0.2), camera=cam(11.0, 1.4), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(14, True)), focus=at(0, 0.2, 0.0), camera=cam(10.5, 3.2))
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.0, 0.0), camera=cam(4.6, 0.4))
DETAILS = [
    dict(label="SNAGGLE GRIN", pose={"Root": (-4, 0, 20)}, focus=at(0, -3.1, -0.2), camera=cam(4.6, 0.3)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 38), "Jaw": (12, 0, 0)}, focus=at(0, -2.8, -0.1),
         camera=cam(5.8, 0.6)),
    dict(label="BITE", pose={"Root": (0, 0, 0), "Jaw": (GAPE, 0, 0)}, focus=at(0, -3.0, -0.6), camera=cam(7.0, 0.3)),
    # The deep mouth, wide open (studkit.shark, deep_mouth).
    dict(label="BIG BITE FRONT", pose=pose({"Root": (-12, 0, 0)}, SHARK.chomp(), ANGRY), focus=at(0, -2.73, -0.36),
         camera=cam(7.4, 0.25)),
    dict(label="BIG BITE 3/4", pose=pose({"Root": (-10, 0, 35)}, SHARK.chomp(), ANGRY), focus=at(0, -2.73, -0.36),
         camera=cam(7.4, 0.5)),
    # The big bite from the side (user, 2026-10-31: "it still feels like the body doesnt adjust with the jaw and
    # head how it'd make sense to"): the head lifts in one curve and the throat drops with the jaw.
    dict(label="BIG BITE SIDE", pose=pose({"Root": (0, 0, 90)}, SHARK.chomp(), ANGRY), focus=at(0, -2.36, -0.34),
         camera=cam(7.8, 0.15)),
    dict(label="HUMP AND SPOTS", pose={"Root": (0, 0, 90)}, focus=at(0, 0.0, 0.4), camera=cam(7.8, 0.8)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 3.2, -0.3), camera=cam(6.8, 0.8)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=at(0, 0.48, 0.0), camera=cam(14.0, 0.3)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'shark', 'seed': FIXED_SEED}
