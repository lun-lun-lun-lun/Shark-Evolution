"""Goldfish: the ??? tier's player, a fancy goldfish so big it eats planets.

The user's words: "The Goldfish (Tasty Blue, its so big it could eat earth)". Tasty Blue is another game,
so this goldfish is our own design: built from what real fancy goldfish look like (an oranda: a round, deep
body, a bumpy hood on its head and a long double tail), with no reference images saved. It's the secret top
tier, past Unbound, so it's the one player that isn't a shark; it rides the shark rig (studkit.shark: the
same bone names, face rig and mouth machinery) so the sharks' animations drive it.

Personality: The Bottomless Appetite (foodie). Real goldfish have no stomach, so they're always ready for
more, and a goldfish shoots its mouth forward like a tube to slurp food in: two true facts a child can say.
This one is innocent and dopey-cute: huge glossy round eyes with big pupils and white sclera, gazing up a
little, soft lids, high arched brows, puffy cheeks and a tiny pouting "o" of a mouth, until it opens. Then
the pout splits, the jaw drops and the head tips back into a gape wider than Earth (520 studs).

- Signature: the bumpy raspberry-red crown (an oranda's wen) over the top of its head, and the gape.
- Outline, pushed: a near-round ball of a body, a big head with the pout poking out in front, and a huge
  flowing double veil tail (two tails side by side, splayed into a V from behind) about as long as the
  body; a tall sail of a dorsal, rounded paddle pectorals, and paired pelvic and anal fins that hang and
  flow. Every fin has a lighter, peachy edge.
- Colour and surface: metallic orange-gold scales ("scales": part metal, so they flash), a staggered
  lattice of lighter scale plates over the flanks, a pearly belly (a soft pearl sheen), wet fins, glossy
  eyes and a peach pout. No teeth in the jaws; its real teeth are in its throat (goldfish grind food with
  throat teeth), a row of blunt grinders that only the gape shows.

Size: 1,552 studs long (brief: 1,575, the ??? tier, 1.457 times Unbound). Player class, 5,000 triangles and
a 512 map, with macro studs K = 22 (brief, "Macro studs for giants past XXL": about 20; 22 fits the double
tail in the budget): studs 2.6 studs wide, on shared tiles of 84 studs in one variant, 8 tiled parts. Drawn
at the lemon shark's template scale (about 7.7 long) and built at SCALE times it.

The gape: GULP opens the jaws 120 degrees between them and spreads the mouth's corners 160 studs each side,
a mouth about 620 studs wide and 680 tall: Earth (520) fits (build/gulp-earth.png, from a scratchpad script,
draws its outline in).

Axes: the fish faces -Y, +Z is up, and its left side is +X.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import g_cosmic as kit  # noqa: E402
from studkit import body, geo, paint  # noqa: E402
from studkit import weights as W  # noqa: E402
from studkit.shark import SPINE, Shark, bend, curve, curved_fin, fin_bone, lift, mirror, pose, scatter, station  # noqa


NAME = "goldfish"
OBJECT_NAME = "Goldfish"
PERSONALITY = ("The Bottomless Appetite (foodie): an innocent, dopey-cute goldfish with no stomach, always ready for "
               "more; huge glossy round eyes gazing up under soft lids and high arched brows, puffy cheeks and a "
               "tiny pout, until the jaw drops into a gape as wide as Earth")
CLASS = "player"
TEXTURE_SIZE = 512
SEED = 157
SCALE = 202.0  # drawn on the template (about 7.8 long), built 1,575 studs long
K = 22.0       # macro studs (brief: about 20): 22 times the usual size
TILE = 84.0    # the shared stud tile and the plates' size, in built studs: 22 macro studs across

PALETTE = {
    "back": (232, 116, 30),      # deep orange-gold along the back
    "body": (246, 146, 44),      # metallic orange-gold scales
    "scale": (252, 176, 72),     # the lighter scales of the lattice
    "belly": (252, 238, 220),    # pearly
    "jaw": (248, 158, 76),       # the lower jaw, a touch lighter than the head
    "lip": (250, 158, 130),      # the peach-coral pout
    "fin": (246, 136, 48),
    "fin_tip": (255, 214, 168),  # the fins' lighter, peachy edges
    "crown": (206, 38, 76),      # raspberry red
    "mouth": (150, 40, 58),
    "tongue": (226, 110, 120),
    "bag": (64, 14, 28),
    "tooth": (250, 246, 232),
    "tooth_side": (214, 206, 190),
    "eye_white": (252, 252, 248),
    "eye_iris": (34, 64, 150),    # deep space blue: the eyes of a fish that eats stars
    "eye_ring": (92, 150, 232),
    "eye_pupil": (12, 12, 24),
    "eye_hi": (255, 255, 255),
    "brow": (150, 22, 56),        # dark raspberry, like the crown
    "lid": (246, 146, 44),
    "lash": (150, 56, 28),
    "gum": (150, 40, 58),
    "gill_slit": (176, 72, 30),
}
PALETTE_PARTS = ["bag", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_ring", "eye_pupil", "eye_hi", "brow",
                 "lid", "lash", "mouth", "tongue", "gum", "gill_slit", "lip"]
TILED = ["back", "body", "scale", "belly", "jaw", "fin", "fin_tip", "crown"]
STUD_TILES = dict(size=TILE, parts=TILED, variants=1, seed=SEED, ngons=True)

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12, chance=1.0)
_SMALL = dict(_FIELD, fill=(0.3, 0.7))
_SOLID = (0.55, 0.85)
_FAINT = (0.30, 0.55)
STAMPS = paint.scale_stamps({
    "back": dict(field=_FIELD, alpha=_SOLID),
    "body": dict(field=_FIELD, alpha=_SOLID),
    "scale": dict(field=_FIELD, alpha=_SOLID),
    "belly": dict(field=_SMALL, alpha=_FAINT),
    "jaw": dict(field=_SMALL, alpha=_FAINT),
    "fin": dict(field=_FIELD, alpha=_SOLID),
    "fin_tip": dict(field=_FIELD, alpha=_SOLID),
    "crown": dict(field=_FIELD, alpha=_SOLID),
}, K)
SHADE = paint.scale_shade(K)

MATERIALS = {
    "back": "scales", "body": "scales", "scale": "scales", "lid": "scales",
    "belly": (0.25, 0.3),        # pearly: a little metal, a soft sheen
    "jaw": (0.15, 0.35), "lip": "wet",
    "fin": "wet", "fin_tip": "wet", "crown": "wet",
    "eye_white": "gloss", "eye_iris": "glass", "eye_ring": "glass", "eye_pupil": "glass", "eye_hi": "glass",
    "mouth": "slime", "tongue": "slime", "bag": "slime", "gum": "slime",
    "tooth": "shell", "tooth_side": "shell", "brow": "skin", "lash": "skin", "gill_slit": "skin",
}

# ---------------------------------------------------------------- shape


def fish_half(st):
    """round_profile with puffy cheeks: the lower flank pushed out by the station's `cheek`."""
    pts = body.round_profile(st["w"], st["h"], st["zc"], line=st.get("line", -0.20))
    c = st.get("cheek", 0.0)
    push = (0.0, 0.0, 0.30, 0.85, 1.0, 1.0, 0.70, 0.25, 0.0)
    return [(x + c * f, z) for (x, z), f in zip(pts, push)]


def cheeky(st, cheek):
    return dict(st, cheek=cheek)


# (y, half width, top, bottom) at the drawing's scale: a big round head behind the pout, a near-round
# ball of a body and a short tail stock.
_REAL = [
    station(-2.95, 0.12, 0.02, -0.24),   # a tiny snout, hidden inside the pout
    station(-2.88, 0.27, 0.20, -0.42),   # front of the mouth
    cheeky(station(-2.74, 0.48, 0.54, -0.62), 0.04),
    cheeky(station(-2.52, 0.70, 0.86, -0.80), 0.11),
    cheeky(station(-2.32, 0.86, 1.08, -0.94), 0.17),  # mouth corner: puffy cheeks
    cheeky(station(-2.06, 0.97, 1.28, -1.10), 0.18),  # the eye
    cheeky(station(-1.78, 1.05, 1.44, -1.26), 0.11),
    cheeky(station(-1.48, 1.10, 1.58, -1.40), 0.03),  # gill cover
    # spaced just under a tile apart, so refine adds no rings between them
    station(-1.08, 1.13, 1.67, -1.52),
    station(-0.68, 1.135, 1.71, -1.58),  # deepest: a round belly
    station(-0.28, 1.10, 1.68, -1.59),
    station(0.12, 1.03, 1.57, -1.52),
    station(0.50, 0.92, 1.38, -1.33),
    station(0.88, 0.72, 1.07, -1.02),
    station(1.22, 0.48, 0.72, -0.62),
    station(1.44, 0.30, 0.47, -0.36),    # the tail stock
    station(1.58, 0.20, 0.38, -0.25),
    station(1.68, 0.12, 0.33, -0.17),
]
RISE = curve([(-2.95, 0.0), (-1.5, 0.0), (0.6, 0.02), (1.68, 0.10)])
STATIONS = bend([dict(st, cheek=st.get("cheek", 0.0)) for st in _REAL], RISE)  # every station needs a cheek
FRONT, CORNER = -2.88, -2.32
MOUTH = lift([(FRONT, -0.12), (-2.74, -0.19), (-2.52, -0.29), (CORNER, -0.38), (-2.20, -0.40)], RISE)
EYE = (-2.06, 0.42, 0.38)
SHARK = Shark(STATIONS, MOUTH, corner=CORNER, eye=EYE, joints=[-1.66, -0.40, 0.30, 0.85, 1.22, 1.50],
              tail_end=1.66, half_fn=fish_half, scale=SCALE, tile=TILE,
              # the face: huge, round, glossy eyes, big pupils gazing up and ahead, soft resting lids,
              # high arched brows with their inner ends raised
              eye_turn=(-0.30, 0.08), iris=0.70, pupil=0.50, gaze=(0.35, 0.30), lid_rest=(0.10, 0.0),
              lid_tilt=(-6.0, 0.0), sparkle=3, iris_ring=0.78, eye_round=0.62, eye_aspect=1.0,
              eye_slant=-3.0, brow_half=(0.22, 0.045, 0.055), brow_lift=0.07, brow_tilt=24.0, brow_sink=0.04,
              brow_curve=0.16, brow_taper=0.7, brow_turn=6.0,
              # the mouth: a small one whose jaws pivot far back in the head, so the gape is huge
              arch=0.30, chin=1.0, gape=75, hinge=(1.4, 0.45, 0.55), nose=0.0, snout_lift=0.0,
              front_round=0.55, lid_park=0.30,
              # the pearly belly stays low on the head, so the face is orange
              belly=[(-2.95, -0.40), (-2.2, -0.42), (-1.5, -0.36), (-0.8, -0.28), (0.0, -0.34), (0.8, -0.28),
                     (1.6, -0.34)],
              spine_blend="smooth")
BODY = SHARK.body
HEAD_END = -1.50
CROWN_YS = (-2.66, -1.30)  # the crown's skin, front to back


def part(kind, k, y, i, j):
    if kind == "cap" or y < FRONT:
        return "mouth" if (i == 0 or y < FRONT) else "body"  # the snout inside the pout is the mouth's dark
    if kind == "bottom" or (kind == "side" and k >= 5):
        return "belly"
    if kind == "side" and k == 4:
        return "back"  # the ledge over the belly
    if CROWN_YS[0] < y < CROWN_YS[1] and (kind == "top" or (kind == "side" and k == 0)):
        return "crown"
    if kind == "top" or (kind == "side" and k == 0):
        return "back"
    if y > HEAD_END - 0.1 and kind == "side" and k in (1, 2, 3):
        # the scales: a staggered lattice of single lighter plates, every other plate on every other ring,
        # shifting a plate each time, so they read as rows of scales rather than a chessboard
        return "scale" if i % 2 == 0 and (j + i // 2) % 2 == 0 else "body"
    return "body"


def _side(y, f, inset=0.04):
    p = BODY.params_at(y)
    z = p["zc"] + f * p["h"]
    return (BODY.surface_x(y, z) - inset, y, z)


def _top(y, inset=0.05):
    return (0, y, BODY.top_z(y) - inset)


# ---------------------------------------------------------------- fins: flowing, with lighter edges

def stations(pts, thick=(0.10, 0.03)):
    """Fin chord stations from (le, te) pairs, root first: an explicit outline for the flowing fins."""
    n = len(pts) - 1
    return [dict(s=k / n, le=le, te=te, t=thick[0] + (thick[1] - thick[0]) * k / n) for k, (le, te) in enumerate(pts)]


def _t(y, dz=0.0):
    return (0.0, y, BODY.top_z(y) + dz)


def _bez(a, c, b, t):
    return geo.add(geo.add(geo.mul(a, (1 - t) ** 2), geo.mul(c, 2 * (1 - t) * t)), geo.mul(b, t * t))


def veil(le, te, n=7, ripple=0.0, thick=(0.10, 0.03), round_end=0.4):
    """A flowing fin: its leading and trailing edges each a curve through (root, bend, tip) points, the
    whole sheet rippling `ripple` studs side to side along its span, so it reads as a veil, not a flag, and
    its last `round_end` of the span rounding off, so the lobe ends soft rather than cut square."""
    out = []
    for k in range(n + 1):
        t = k / n
        wave = (ripple * math.sin(2.0 * math.pi * t) * t, 0.0, 0.0)
        a, b = geo.add(_bez(*le, t), wave), geo.add(_bez(*te, t), wave)
        u = max(0.0, (t - (1.0 - round_end)) / round_end) if round_end else 0.0
        c = 0.30 + 0.70 * math.sqrt(max(0.0, 1.0 - u * u))
        m = geo.lerp(a, b, 0.5)
        out.append((geo.add(m, geo.mul(geo.sub(a, m), c)), geo.add(m, geo.mul(geo.sub(b, m), c))))
    return stations(out, thick)


# A tall sail of a dorsal, its back edge flowing down toward the tail.
DORSAL = stations([
    (_t(-1.28, -0.06), _t(0.92, -0.06)),
    (_t(-1.05, 0.55), (0.0, 0.98, BODY.top_z(0.98) + 0.36)),
    ((0.0, -0.78, BODY.top_z(-0.78) + 1.05), (0.0, 1.06, BODY.top_z(1.06) + 0.72)),
    ((0.0, -0.42, BODY.top_z(-0.42) + 1.42), (0.0, 1.02, BODY.top_z(1.02) + 1.05)),
    ((0.0, -0.10, BODY.top_z(-0.10) + 1.58), (0.0, 0.86, BODY.top_z(0.86) + 1.30)),
], thick=(0.12, 0.04))
PECTORAL = curved_fin(_side(-1.28, -0.40), _side(-0.92, -0.55), (1.78, -0.52, -1.28), n=4, bow=0.10, hollow=-0.28,
                      tip_chord=0.40, thick=(0.10, 0.04), arc=(0.0, 0.0, -0.06))  # left: a rounded paddle
PELVIC = curved_fin(_side(-0.36, -0.80), _side(-0.02, -0.84), (0.66, 0.44, -2.22), n=4, bow=0.08, hollow=-0.12,
                    tip_chord=0.34, thick=(0.08, 0.03), arc=(0.10, 0.0, 0.0))  # left: hanging, flowing
ANAL = curved_fin((0.10, 0.62, BODY.bottom_z(0.62) + 0.06), (0.08, 1.06, BODY.bottom_z(1.06) + 0.05),
                  (0.48, 1.70, -1.74), n=4, bow=0.08, hollow=-0.12, tip_chord=0.38, thick=(0.08, 0.03),
                  arc=(0.06, 0.0, 0.0))  # left of the pair (fancy goldfish have two)
# The double veil tail: two tails side by side, joined along the top and splayed into a V below, each with
# a broad upper lobe and a longer, drooping lower one, a deep fork between. Left half here, mirrored for
# the right. Each lobe's outer edge leads (le) and the fork side trails (te), as on a shark's tail; their
# roots run past the tail stock's end, so no notch shows between them.
TAIL_UP = veil(((0.03, 1.36, 0.52 + RISE(1.36)), (0.22, 2.55, 1.80), (0.58, 4.10, 1.30)),   # arcs up, curls down
               ((0.03, 1.86, 0.08 + RISE(1.86)), (0.22, 3.05, 0.24), (0.50, 4.46, -0.20)), ripple=0.10)
TAIL_LOW = veil(((0.05, 1.38, -0.28 + RISE(1.38)), (0.46, 2.35, -1.66), (1.08, 4.16, -2.16)),  # hangs, longer
                ((0.03, 1.88, 0.04 + RISE(1.88)), (0.34, 3.10, -0.10), (0.90, 4.86, -0.46)), ripple=0.12)


def _fins(mb):
    t = SHARK.fin_tile
    for s in (1, -1):
        a, b = ("PectoralL", "PectoralL2") if s > 0 else ("PectoralR", "PectoralR2")

        def pec(p, sp, a=a, b=b):
            if sp < 0.15:
                return {"Chest": 1.0}
            r = W.ramp(sp, 0.45, 0.85)
            return W.mix(({a: 1.0}, 1.0 - r), ({b: 1.0}, r))

        geo.fin(mb, mirror(PECTORAL, s), pec, hint=(0.25 * s, 0, 1), tip_s=0.62, name="pectoral", tile=t,
                cut_edges=True)
        geo.fin(mb, mirror(PELVIC, s), lambda p, sp: SHARK.weights(p), hint=(0.6 * s, 0, 1), tip_s=0.6,
                name="pelvic", tile=t, cut_edges=True)
        geo.fin(mb, mirror(ANAL, s), lambda p, sp: SHARK.weights(p), hint=(s, 0, 0), tip_s=0.6, name="anal",
                tile=t, cut_edges=True)

        def lobe(bone):
            def w(p, sp):
                if sp < 0.12:
                    return {"Tail": 1.0}
                r = W.ramp(sp, 0.12, 0.5)
                return W.mix(({"Tail": 1.0}, 1.0 - r), ({bone: 1.0}, r))
            return w

        geo.fin(mb, mirror(TAIL_UP, s), lobe("TailUpper"), hint=(s, 0, 0), tip_s=0.66, root_cap=True,
                name="caudal", tile=t, cut_edges=True)
        geo.fin(mb, mirror(TAIL_LOW, s), lobe("TailLower"), hint=(s, 0, 0), tip_s=0.66, root_cap=True,
                name="caudal", tile=t, cut_edges=True)

    def dorsal(p, sp):
        if sp < 0.15:
            return SHARK.weights(p)
        back = W.ramp(p[1], -0.2, 0.6)  # the flowing back of the sail rides Dorsal2
        return W.mix(({"Dorsal": 1.0}, 1.0 - back), ({"Dorsal2": 1.0}, back))

    geo.fin(mb, DORSAL, dorsal, hint=(1, 0, 0), tip_s=0.70, name="dorsal", tile=t, cut_edges=True)


# ---------------------------------------------------------------- the pout

POUT = dict(y=-2.84, z=-0.12 + RISE(-2.84), rx=0.30, rz=0.23)  # where the lips stand off the face, and their size


def _pout(mb):
    """The tiny pouting "o" of a mouth: a ring of puffy lips standing out of the face round a dark hole,
    its top half riding the upper jaw and its bottom half the jaw, so the gape splits it open. Each half is
    closed at the split, so an open mouth shows solid lips."""
    y0, zc, rx, rz = POUT["y"], POUT["z"], POUT["rx"], POUT["rz"]
    # the lips' section, from the face out round the rim and back in: (y, radius share)
    section = [(y0 + 0.04, 0.92), (y0 - 0.10, 1.12), (y0 - 0.21, 0.92), (y0 - 0.23, 0.58), (y0 - 0.15, 0.42)]
    n = 6  # segments per half

    def at(a, y, r):
        return (rx * r * math.cos(a), y, zc + rz * r * math.sin(a))

    for upper in (True, False):
        angles = [math.pi * k / n for k in range(n + 1)] if upper else [-math.pi * k / n for k in range(n + 1)]
        base = {"Head": 1.0} if upper else {"Jaw": 1.0}
        lip = "Upper" if upper else "Lower"

        def w(q, base=base, lip=lip):
            # The pout's sides ride the mouth corners' bones too, so smiles, frowns and smirks bend it and the
            # gulp's spread corners stretch it wide round the gape.
            c = (q[0] / rx) ** 2 if rx else 0.0
            f = 0.6 * min(1.0, c)
            side = "L" if q[0] >= 0 else "R"
            return W.mix((SHARK.mouth_mix(base, q), 1.0 - f), ({"Mouth" + lip + side: 1.0}, f))

        rings = [[mb.vert(at(a, y, r), w(at(a, y, r))) for (y, r) in section] for a in angles]
        mid = (0.0, y0 - 0.12, zc + (0.6 if upper else -0.6) * rz)
        start, guess = len(mb.faces), {}
        for k in range(n):
            for m in range(len(section) - 1):
                q = [rings[k][m], rings[k][m + 1], rings[k + 1][m + 1], rings[k + 1][m]]
                c = geo.centroid([mb.verts[v] for v in q])
                axis = (0.0, c[1], zc)
                inner = m >= 2  # the inner lip faces the hole
                out = geo.sub(axis, c) if inner else geo.sub(c, axis)
                guess[mb.face(q, "lip", outward=out)] = out
        for k in (0, n):  # close each half at the split
            out = (0.0, 0.0, -1.0 if upper else 1.0)
            guess[mb.face(rings[k], "lip", outward=out)] = out
        # Those guesses turn the faces where the lip rolls over into the mouth inside out (holes in Roblox,
        # which draws one side), so wind each half one way, the way most of them face.
        geo.unify_winding(mb, range(start, len(mb.faces)), lambda fi, pts: guess[fi])
        # the dark inside of the "o", set back in the hole, in front of the snout
        hole = [mb.vert(at(a, y0 - 0.15, 0.40), w(at(a, y0 - 0.15, 0.40))) for a in angles]
        centre = mb.vert((0.0, y0 - 0.15, zc), w((0.0, y0 - 0.15, zc)))
        for k in range(n):
            mb.face([centre, hole[k], hole[k + 1]], "bag", outward=(0.0, -1.0, 0.0))
        del mid


# ---------------------------------------------------------------- the crown (an oranda's wen)

def _lump(mb, c, n, r, h, part, weights):
    """A raspberry bump: a faceted dome on the skin at c (n its normal), r wide and h tall."""
    e = geo.norm(geo.cross(n, (0.0, 1.0, 0.0)) if abs(n[1]) < 0.9 else geo.cross(n, (1.0, 0.0, 0.0)))
    f = geo.cross(n, e)
    base = geo.sub(c, geo.mul(n, 0.35 * r))
    mid = geo.add(c, geo.mul(n, 0.45 * h))
    top = geo.add(c, geo.mul(n, h))
    sides = 5
    angles = [2 * math.pi * k / sides + 0.3 for k in range(sides)]

    def ring(o, s):
        return [geo.add(o, geo.add(geo.mul(e, s * math.cos(a)), geo.mul(f, s * math.sin(a)))) for a in angles]

    r0, r1, r2 = ring(base, r), ring(mid, 0.92 * r), ring(top, 0.5 * r)
    inside = geo.lerp(base, top, 0.4)
    w = geo._const(weights)
    for a, b in ((r0, r1), (r1, r2)):
        for k in range(sides):
            j = (k + 1) % sides
            mb.face([mb.vert(q, w(q)) for q in (a[k], a[j], b[j], b[k])], part, inside=inside)
    mb.face([mb.vert(q, w(q)) for q in r2], part, inside=inside)


def skin_at(y, a, side=1):
    """The point `a` (drawn studs) down the skin from the top centre line at y, on the given side, and the
    skin's outward normal there."""
    half = SHARK.half_fn(BODY.params_at(y))
    pts = [(0.0, half[0][1])] + half
    for (x1, z1), (x2, z2) in zip(pts, pts[1:]):
        length = math.hypot(x2 - x1, z2 - z1)
        if a <= length or (x2, z2) == pts[-1]:
            t = min(1.0, a / length) if length > 1e-9 else 0.0
            nx, nz = -(z2 - z1), (x2 - x1)
            n = geo.norm((side * nx, -0.12 * abs(nz), nz))
            return (side * (x1 + (x2 - x1) * t), y, z1 + (z2 - z1) * t), n
        a -= length
    return (side * pts[-1][0], y, pts[-1][1]), (side * 1.0, 0.0, 0.0)


def skin_reach(y, z_low):
    """How far down the skin from the top centre line it is to height z_low at y."""
    half = SHARK.half_fn(BODY.params_at(y))
    pts = [(0.0, half[0][1])] + half
    a = 0.0
    for (x1, z1), (x2, z2) in zip(pts, pts[1:]):
        if z2 <= z_low <= z1 and z1 > z2:
            return a + math.hypot(x2 - x1, z2 - z1) * (z1 - z_low) / (z1 - z2)
        a += math.hypot(x2 - x1, z2 - z1)
    return a


CROWN_ROWS = [  # (y, lumps across, size): over the top of the head from the brow back past the eyes
    (-2.56, 3, 0.22), (-2.34, 4, 0.25), (-2.11, 4, 0.28), (-1.88, 4, 0.29), (-1.65, 4, 0.27), (-1.44, 3, 0.23),
    (-1.28, 2, 0.18)]


def crown_spots():
    """Where the crown's lumps sit, (y, share of the way down toward the brows, side, size): rows across
    the head, each row offset half a lump from the last like a raspberry's drupelets."""
    out = []
    for r, (y, n, size) in enumerate(CROWN_ROWS):
        for k in range(n):
            u = -1.0 + 2.0 * (k + 0.5) / n + (0.45 / n if r % 2 else 0.0)
            u = max(-1.0, min(1.0, u))
            jitter = 0.04 * (scatter(r, k, 5) - 0.5)
            out.append((y + jitter, abs(u), 1 if u >= 0 else -1, size * (0.85 + 0.3 * scatter(r, k))))
    return out


def _crown(mb):
    for y, u, side, size in crown_spots():
        reach = skin_reach(y, BODY.params_at(y)["zc"] + 0.70 * BODY.params_at(y)["h"])
        c, n = skin_at(y, u * reach, side)
        _lump(mb, c, n, size * 0.62, size * 0.60, "crown", SHARK.weights)


# ---------------------------------------------------------------- inside: the throat's grinding teeth

def _throat_teeth(mb):
    """Goldfish have no teeth in their jaws, but grind food with teeth in their throat: a row of blunt
    grinders on the throat's floor and roof, deep inside, that only a wide gape shows."""
    yb = CORNER - 0.03
    length = 0.5 * (CORNER - FRONT)
    x = SHARK.cut(yb)[1] * 0.95 * SHARK.jaw_taper(yb)
    z = SHARK.mouth_z(yb)
    rise = 0.25 * (BODY.params_at(CORNER)["zc"] - z)
    yy, zz = yb + 0.82 * length, z + rise * 0.82  # deep in the throat, by the gullet
    for floor in (True, False):
        for k in (-1, 0, 1):
            root = (x * 0.56 * 0.42 * k, yy, zz + (-1 if floor else 1) * x * 0.13 * 0.9)
            down = (0.0, 0.0, 1.0) if floor else (0.0, 0.0, -1.0)

            def w(q, floor=floor):  # as the throat's own walls there move (Shark.build_mouth)
                base = W.chain(q[1], SPINE, SHARK.joints, blend=SHARK.spine_blends)
                share, f = (0.14, 1.0) if floor else (0.0, 0.0)
                roof = SHARK.jaw_mix(base, q, split=False)
                return SHARK.corner_mix(W.mix((roof, 1.0 - f), (base, f * (1.0 - share)), ({"Jaw": 1.0}, f * share)),
                                        q)

            geo.tooth(mb, root, (1.0, 0.0, 0.0), down, (0.0, -1.0, 0.0), 0.07, 0.05, 0.06, w, tip=0.7)


def build(mb):
    SHARK.build_head(mb, part, bite="none")
    SHARK.build_eyes(mb)
    _pout(mb)
    _crown(mb)
    _fins(mb)
    _throat_teeth(mb)
    # One gill cover behind the cheek, as on every bony fish, with its slit behind.
    SHARK.gills(mb, (-1.42, -1.30), z=-0.12, length=0.86, width=0.05, lean=-8, flap=0.025, stamp=False, cover=True,
                slit="gill_slit")
    SHARK.finish(mb)


# ---------------------------------------------------------------- rig

BONES = SHARK.bones([
    fin_bone("TailUpper", TAIL_UP, "Tail"),
    fin_bone("TailLower", TAIL_LOW, "Tail"),
    fin_bone("PectoralL", PECTORAL, "Chest", (0.0, 0.5)),
    fin_bone("PectoralL2", PECTORAL, "PectoralL", (0.5, 1.0)),
    fin_bone("PectoralR", mirror(PECTORAL, -1), "Chest", (0.0, 0.5)),
    fin_bone("PectoralR2", mirror(PECTORAL, -1), "PectoralR", (0.5, 1.0)),
    fin_bone("Dorsal", DORSAL, "Spine1", (0.0, 0.6)),
    fin_bone("Dorsal2", DORSAL, "Spine3", (0.4, 1.0)),
])

# ---------------------------------------------------------------- sheets

swing, at, cam = SHARK.swing, SHARK.at, SHARK.cam
HAPPY, ANGRY = SHARK.brows(-12), SHARK.brows(20)


def gulp(deg=118.0, upper=0.38, spread=0.0):
    """The planet-sized gape: the jaw drops and the head tips back far past a shark's biggest bite, and
    the mouth's corners stretch `spread` (drawn studs) out to each side."""
    out = {"Jaw": (deg * (1.0 - upper), 0, 0), "UpperJaw": (-deg * upper, 0, 0)}
    if spread:
        for L, sx in (("L", 1.0), ("R", -1.0)):
            for lip in ("Upper", "Lower"):
                out["Mouth" + lip + L] = {"loc": (sx * spread * SCALE, 0.0, 0.0)}
    return out


GULP = pose(gulp(deg=120.0, spread=0.8), SHARK.wide(), SHARK.brows(-18))
CAMERA = dict(distance=20.0 * SCALE, height=1.0 * SCALE, target=at(0, 0.2, 0.0), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=18.0 * SCALE, height=0.8 * SCALE, target=at(0, 0.4, 0.0))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 90)}),
    ("TAIL LEFT", pose({"Root": (90, 0, 0)}, swing(50, True))),
    ("TAIL RIGHT", pose({"Root": (90, 0, 0)}, swing(50, False))),
    ("C TURN", pose({"Root": (90, 0, 0), "Chest": (0, 0, 12), "Head": (0, 0, 8)}, swing(40, True))),
    ("PITCH", pose({"Root": (0, 0, 90), "Head": (-8, 0, 0)}, SHARK.pitch(30))),
    ("FRIENDLY", pose({"Root": (-6, 0, 28), "Jaw": (8, 0, 0)}, HAPPY)),
    ("NIBBLE", pose({"Root": (-6, 0, 28), "Jaw": (30, 0, 0)}, HAPPY)),
    ("BIG BITE", pose({"Root": (-8, 0, 28)}, SHARK.chomp(), HAPPY)),
    ("GULP", pose({"Root": (-6, 0, 30)}, GULP)),
]
HERO = dict(pose=pose({"Root": (-8, -4, 32)}, swing(16, False)), focus=at(0, -0.4, 0.1),
            camera=cam(12.5, 1.6), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(12, True)), focus=at(0, 0.2, 0.6), camera=cam(12.0, 3.6))
EXPRESSIONS = SHARK.expressions(focus=at(0, -2.45, 0.3), camera=cam(5.6, 0.9), base_pose={"Root": (-4, 0, 12)})
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 16)}, focus=at(0, -2.6, 0.25), camera=cam(5.8, 0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 40)}, focus=at(0, -2.3, 0.3), camera=cam(6.4, 0.9)),
    dict(label="GULP FROM THE FRONT", pose=pose({"Root": (-4, 0, 6)}, GULP), focus=at(0, -2.4, -0.35),
         camera=cam(9.6, 0.6)),
    dict(label="GULP 3/4", pose=pose({"Root": (-6, 0, 36)}, GULP), focus=at(0, -2.2, -0.2), camera=cam(10.0, 0.9)),
    dict(label="CROWN FROM ABOVE", pose={"Root": (0, 0, 18)}, focus=at(0, -2.0, 1.0), camera=cam(4.2, 4.6)),
    dict(label="DOUBLE TAIL FROM BEHIND", pose={"Root": (0, 0, 180)}, focus=at(0, 3.0, 0.0), camera=cam(8.0, 1.0)),
    dict(label="SIDE", pose={"Root": (0, 0, 90)}, focus=at(0, 0.8, 0.0), camera=cam(15.0, 0.4)),
    dict(label="TAIL 3/4", pose={"Root": (6, 0, 140)}, focus=at(0, 2.8, 0.0), camera=cam(9.0, 1.0)),
    dict(label="SCALES AND STUDS", pose={"Root": (0, 0, 80)}, focus=at(0, -0.6, 0.6), camera=cam(4.4, 0.6)),
]
