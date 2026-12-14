"""Moby: "The Legend", the White Whale, the boss at H.

Built overnight from the user's list (2026-10-31). Moby Dick is from Herman Melville's 1851 novel, which is
in the public domain; this design is our own, drawn from the novel's words (a snow-white wrinkled
forehead, a high pyramid of a white hump, a crooked jaw, a hide pricked with old harpoons), not from any
film or picture. A vengeful old legend: an albino whale far bigger than the cachalot, battle-scarred and
crusted with barnacles, carrying the wreckage of every hunt that failed.

It must not read as a white cachalot (brief), so against the Cachalot it pushes:
- Size: 240 studs, more than twice as long.
- A high, lopsided pyramid of a hump, and a jagged ridge of blade-like crests running from it down to the
  tail where the cachalot has low knuckles.
- A crooked jaw: bent to one side and twisted along its length, with teeth missing and broken.
- Signature: a forest of old rusted harpoons and snapped lances in its back, trailing frayed ropes, one
  dragging a broken whaleboat plank.
- A deeply wrinkled forehead and hide, long grey scars, and clusters of barnacles.
- Face: a milky pale eye in a dark, scarred socket, half shut by a heavy lid sloping hard toward the
  front, under a heavy V of a brow: a cold glare, with no glint. It's a boss, and the brief asks for menace.
- Colours: ivory-white hide, a greyer belly, grey scars, stone-grey barnacles, rust-red iron, weathered wood
  and hemp-coloured rope.
- Surfaces (MATERIALS): wet skin; iron and rust; fabric rope; wood; stone barnacles; shell teeth; gloss eye.

Rig: as the cachalot's (Root, Head, Jaw, Spine1, Spine2, Tail, Flukes, FlipperL/R, LidUpperL/R,
LidLowerL/R, BrowL/R). The harpoons, ropes and plank ride the body.

Size (brief): 240 studs. Boss class (10,000 triangles, a 1024 map), on macro studs (K 1.9: the brief proposed
2.2, and 1.9 is as small as they go within the budget) with shared stud tiles. No tints: there is one White Whale.
Axes: it faces -Y, +Z is up, its left side is +X.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

from studkit import body, geo, paint  # noqa: E402
from studkit import weights as W  # noqa: E402
from studkit.shark import brow as shaped_brow  # noqa: E402
import sea_life as SL  # noqa: E402

NAME = "moby"
OBJECT_NAME = "Moby"
PERSONALITY = ("The Legend (vengeful boss): a milky eye glaring cold from a scarred socket under a heavy V brow, a "
               "crooked jaw of broken teeth, a high pyramid hump bristling with old harpoons")
CLASS = "boss"
TEXTURE_SIZE = 1024
SEED = 523
K = 1.9  # macro studs: the brief proposed 2.2; 1.9 is as small as they go within the triangle budget
TILE = (3.4 * K / 1.4) * 3  # retopo (2026-10-31): one shared tile 3 times as wide, not 3 variants, so plates are cut 3 times less often; studs keep their size
STUD_TILES = dict(size=TILE, parts=["hide", "belly", "jaw"], variants=1, seed=SEED, ngons=True)

PALETTE = {
    "hide": (222, 214, 192),      # ivory white, a little warm so its plates and studs still show
    "belly": (194, 190, 178),     # a greyer belly
    "jaw": (210, 202, 182),
    "lining": (246, 244, 236),
    "wrinkle": (184, 174, 148),   # the folds, darker than the hide so they read
    "scar": (150, 150, 148),      # grey scars
    "barnacle": (132, 128, 118),  # stone grey
    "barnacle_hole": (58, 56, 52),
    "tooth": (232, 216, 172),     # old, yellowed
    "tooth_side": (196, 180, 140),
    "iron": (74, 70, 68),
    "rust": (146, 76, 40),
    "wood": (122, 88, 54),
    "wood_end": (168, 132, 88),   # splintered, lighter wood where it snapped
    "rope": (178, 158, 112),
    "eye_white": (214, 220, 222), # milky
    "eye_iris": (186, 202, 212),  # milky pale blue-grey
    "eye_pupil": (34, 38, 44),
    "eye_rim": (84, 76, 70),      # a dark, scarred socket
    "lid": (222, 214, 192),
    "lash": (90, 82, 74),
    "brow": (132, 126, 118),      # darker than the hide, so it reads
    "blowhole": (60, 56, 52),
}
PALETTE_PARTS = ["lining", "wrinkle", "scar", "barnacle", "barnacle_hole", "tooth", "tooth_side", "iron", "rust",
                 "wood", "wood_end", "rope", "eye_white", "eye_iris", "eye_pupil", "eye_rim", "lid", "lash", "brow",
                 "blowhole"]

MATERIALS = {
    "hide": "wet", "belly": "wet", "jaw": "wet", "lining": "wet", "wrinkle": "wet", "lid": "wet", "brow": "wet",
    "blowhole": "wet", "scar": "matte",
    "barnacle": "stone", "barnacle_hole": "stone",
    "tooth": "shell", "tooth_side": "shell",
    "iron": "iron", "rust": "rust", "wood": "wood", "wood_end": "wood", "rope": "fabric",
    "eye_white": "gloss", "eye_iris": "gloss", "eye_pupil": "gloss", "eye_rim": "wet",
}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = paint.scale_stamps({
    "hide": dict(field=dict(_FIELD, chance=1.0), alpha=(0.7, 1.0)),
    "belly": dict(field=dict(_FIELD, fill=(0.3, 0.8), chance=1.0), alpha=(0.5, 0.8)),
    "jaw": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=1.0), alpha=(0.35, 0.6)),
}, K)
SHADE = paint.scale_shade(K)

UP = (0.0, 0.0, 1.0)

# ---------------------------------------------------------------- body


def st(y, w, top, bottom, sq, peak=0.0):
    return dict(y=y, w=w, h=0.5 * (top - bottom), zc=0.5 * (top + bottom), sq=sq, peak=peak)


# (y, half width, top, bottom, squareness, peak): a battered box of a head a third of its length, then the
# body rises into a high, pointed hump (peak raises the back's middle into a ridge) and tapers to the flukes.
KEY_STATIONS = [
    st(-123.0, 5.6, 5.0, -5.0, 1.0),
    st(-122.0, 10.6, 10.8, -9.8, 1.0),
    st(-119.5, 14.8, 16.6, -15.6, 1.0),
    st(-110.0, 16.6, 19.6, -18.6, 1.0),
    st(-90.0, 17.6, 21.0, -19.6, 1.0),
    st(-70.0, 18.0, 21.4, -20.2, 1.0),
    st(-50.0, 18.4, 20.4, -21.2, 0.85),   # the mouth's corner
    st(-34.0, 18.4, 19.4, -21.6, 0.55),
    st(-16.0, 18.6, 20.0, -21.0, 0.3, 2.0),
    st(0.0, 18.0, 23.0, -19.6, 0.15, 7.0),
    st(10.0, 17.2, 25.0, -18.6, 0.0, 15.0),  # the hump's peak
    st(22.0, 15.8, 22.4, -16.6, 0.0, 6.0),
    st(38.0, 13.2, 18.4, -13.4, 0.0, 1.5),
    st(56.0, 10.2, 14.0, -10.2, 0.0),
    st(74.0, 7.0, 9.4, -7.0, 0.0),
    st(90.0, 5.8, 8.0, -6.0, 0.0),
    st(100.0, 4.8, 6.4, -4.8, 0.0),     # a deep tail stock that stays thick to the flukes
    st(110.0, 3.8, 4.6, -3.6, 0.0),
    st(118.6, 1.8, 2.0, -1.6, 0.0),     # ends blunt between the flukes' roots, not in a point
]


def half(st_):
    pts = SL.whale_profile(st_)
    pk = st_.get("peak", 0.0)
    if pk > 0:
        f = min(1.0, pk / max(st_["h"], 1e-6))
        (x0, z0), (x1, z1) = pts[0], pts[1]
        pts[0] = (x0 * (1.0 - 0.7 * f), z0 + pk)
        pts[1] = (x1 * (1.0 - 0.3 * f), z1 + 0.42 * pk)
    return pts


STATIONS, COUNTS, SEG_MAP = body.refine(KEY_STATIONS, half, TILE)
CAPS = body.refine_caps(STATIONS, half, TILE)
BODY = body.Body(KEY_STATIONS, half)

SPINE = ["Head", "Spine1", "Spine2", "Tail", "Flukes"]
JOINTS = [-30.0, 30.0, 80.0, 104.0]
CORNER_Y = -50.0
JAW_FRONT = -112.0
LINING_HALF = 6.0


def weights(p, *_):
    return W.chain(p[1], SPINE, JOINTS, blend=8.0)


def _body(mb):
    rings = [body.ring_from_half(body.refine_half(half(s), COUNTS, CAPS), s["y"]) for s in STATIONS]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return "hide"
        kind, k = body.ring_edge(j, n_half, CAPS)
        c = geo.centroid(pts)
        if kind == "bottom" or (kind == "side" and SL.WHALE_SEGMENTS[SEG_MAP[k]] == "belly"):
            if kind == "bottom" and JAW_FRONT - 2.0 < c[1] < CORNER_Y + 2.0 and abs(c[0]) < LINING_HALF + 4.0:
                return "lining"
            return "belly"
        return "hide"

    geo.loft(mb, rings, weights, part, name="body")


# ---------------------------------------------------------------- the crooked jaw

JAW_ST = [(-112.0, 3.4, -20.8, -25.6), (-100.0, 4.2, -20.9, -26.8), (-86.0, 4.8, -21.0, -27.6),
          (-70.0, 5.4, -21.2, -28.0), (-56.0, 6.2, -21.4, -27.6), (-44.0, 5.6, -19.0, -24.6)]
HINGE = (0.0, -47.0, -21.0)
BEND, TWIST = 13.0, 34.0  # how far the jaw's tip bends toward its left (+X), and how far it's rolled, degrees


def jaw_t(y):
    """0 at the hinge, 1 at the tip: how crooked the jaw is there."""
    return max(0.0, min(1.0, (HINGE[1] - y) / (HINGE[1] - JAW_ST[0][0])))


def jaw_xform(p):
    """Bend and twist a point of the straight jaw into the crooked one."""
    t = jaw_t(p[1])
    zc = -23.4
    a = math.radians(TWIST * t)
    x, z = p[0], p[2] - zc
    x, z = x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a)
    return (x + BEND * t * t, p[1], z + zc)


def _jaw_at(y, k):
    for a, b in zip(JAW_ST, JAW_ST[1:]):
        if a[0] <= y <= b[0]:
            return a[k] + (b[k] - a[k]) * (y - a[0]) / (b[0] - a[0])
    return JAW_ST[-1][k]


def jaw_half(w, top, bottom):
    d = top - bottom
    return [(0.55 * w, top), (w, top - 0.18 * d), (w, bottom + 0.35 * d), (0.70 * w, bottom)]


MISSING, BROKEN = {3, 9, 14}, {5, 11}  # teeth lost and snapped in old fights
TEETH_YS = [-108.5 + 3.6 * k for k in range(16)]


def _jaw(mb):
    jw = {"Jaw": 1.0}
    # the jaw's broad top and bottom are cut across too (caps), so no plate stretches its tile's studs
    rings = [body.ring_from_half(body.refine_half(jaw_half(w, t, b), [1, 1, 1], (1, 1)), y) for y, w, t, b in JAW_ST]
    fine = []
    for a, b in zip(rings, rings[1:]):
        n = max(1, math.ceil(abs(b[0][1] - a[0][1]) / TILE - 1e-6))
        fine += [[geo.lerp(p, q, t / n) for p, q in zip(a, b)] for t in range(n)]
    fine.append(rings[-1])
    fine = [[jaw_xform(p) for p in ring] for ring in fine]

    def part(i, j, pts):
        if j == -1:
            return "jaw"
        kind, k = body.ring_edge(j, 6, (1, 1))
        if kind == "top":
            return "lining"
        if kind == "bottom":
            return "belly"
        return "jaw" if k <= 1 else "belly"

    geo.loft(mb, fine, lambda p, i: jw, part, name="jaw")
    for s in (1, -1):
        for k, y in enumerate(TEETH_YS):
            if (k + (s < 0)) in MISSING:
                continue
            w = _jaw_at(y, 1)
            size = 1.0 - 0.25 * k / len(TEETH_YS)
            tall = 0.5 if k in BROKEN else 1.0
            root = jaw_xform((0.62 * w * s, y, _jaw_at(y, 2) - 0.4))
            tip = jaw_xform((0.62 * w * s, y, _jaw_at(y, 2) + 4.4 * size * tall))
            up = geo.norm(geo.sub(tip, root))
            out = geo.norm(geo.sub(jaw_xform((s * 2.0 * w, y, _jaw_at(y, 2))), jaw_xform((0.0, y, _jaw_at(y, 2)))))
            geo.tooth(mb, root, (0, 1, 0), up, out, 2.2 * size, 4.4 * size * tall, 1.9 * size, jw,
                      tip=0.55 if k in BROKEN else 0.28)


# ---------------------------------------------------------------- face

EYE_Y, EYE_Z, EYE_SIZE = -42.0, -11.0, 3.0
EYE_TURN = (-0.26, 0.05)
LIDS = [(0.46, 24.0, True), (0.18, -12.0, False)]  # a heavy lid sloping hard toward the front: a cold glare
LID_PARK = 3.6
BROW_HALF = (5.2, 1.05, 0.9)
BROW_TILT = -20.0


def eye_frames(side):
    p, n = BODY.surface_frame(EYE_Y, EYE_Z, side=side)
    out = geo.norm(geo.add(n, (0.0, EYE_TURN[0], EYE_TURN[1])))
    base = geo.sub(p, geo.mul(out, 0.55))
    v = geo.norm(geo.sub(UP, geo.mul(out, geo.dot(UP, out))))
    u = geo.cross(v, out)
    return base, out, (1.0 if u[1] < 0 else -1.0)


def brow_frame(side):
    p, n = BODY.surface_frame(EYE_Y + 0.4, EYE_Z + EYE_SIZE + 1.5, side=side)
    d = (0.0, -math.cos(math.radians(BROW_TILT)), math.sin(math.radians(BROW_TILT)))
    d = geo.norm(geo.sub(d, geo.mul(n, geo.dot(d, n))))
    return geo.add(p, geo.mul(n, BROW_HALF[2] - 0.45)), n, d


def _face(mb):
    hw = {"Head": 1.0}
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        base, out, fsign = eye_frames(s)
        look = (0.12 * fsign, -0.04)
        fr = geo.eye(mb, base, out, UP, EYE_SIZE, hw, iris=0.60, pupil=0.18, look=look, highlights=(),
                     base_depth=0.7, layer=0.1, chamfer=0.40, rim=(0.28, "eye_rim"))
        for cover, tilt, upper in LIDS:
            SL.resting_lid(mb, base, fr, EYE_SIZE, cover, tilt, upper, fsign, hw, chamfer=0.40, depth=0.9,
                           plate=0.1, lash="lash" if upper else None)
        for upper in (True, False):
            name = ("LidUpper" if upper else "LidLower") + L
            geo.eyelid(mb, base, fr, EYE_SIZE, {name: 1.0}, upper=upper, park=LID_PARK, back=1.0, plate=0.12,
                       chamfer=0.40, lift_extra=0.16)
        c, n, d = brow_frame(s)
        shaped_brow(mb, c, n, d, BROW_HALF, {"Brow" + L: 1.0}, curve=-0.05, end=-0.12, taper=0.65, sink=0.45,
                    segments=3, surface=lambda q, s=s: BODY.surface_frame(q[1], q[2], side=s))
        # a scar across the socket
        a = BODY.surface_frame(EYE_Y - 4.5, EYE_Z + 6.5, side=s)
        b = BODY.surface_frame(EYE_Y + 3.0, EYE_Z - 5.5, side=s)
        SL.ridge(mb, [a, b], 0.9, 0.3, hw, "scar", sink=0.3)
    for (x0, y0), (x1, y1) in (((2.5, -116.0), (6.5, -111.5)), ((6.5, -111.5), (7.6, -106.5))):
        a = (x0, y0, BODY.top_z(y0) + 0.1)
        b = (x1, y1, BODY.top_z(y1) + 0.1)
        SL.ridge(mb, [(a, UP), (b, UP)], 1.5, 0.25, hw, "blowhole", sink=0.6, name="blowhole")


# ---------------------------------------------------------------- hide: wrinkles, scars, barnacles


def _on(y, z, side, out=0.0):
    p, n = BODY.surface_frame(y, z, side=side)
    return geo.add(p, geo.mul(n, out)), n


def _across_top(y, share):
    """Points over the top of the head at y, from one flank at `share` of the half height to the other."""
    p = BODY.params_at(y)
    z = p["zc"] + share * p["h"]
    a = _on(y, z, 1)
    b = _on(y, z, -1)
    top = ((0.0, y, BODY.top_z(y)), UP)
    return [a, ((0.5 * a[0][0], y, 0.5 * (z + BODY.top_z(y)) + 0.35 * (BODY.top_z(y) - z)), geo.norm((0.5, 0, 1))),
            top, ((0.5 * b[0][0], y, 0.5 * (z + BODY.top_z(y)) + 0.35 * (BODY.top_z(y) - z)), geo.norm((-0.5, 0, 1))),
            b]


FOREHEAD_YS = (-116.0, -109.0, -102.0, -95.0)  # the snow-white wrinkled forehead
WRINKLE_ROWS = [(-12.0, 0.0), (-2.0, 1.0), (8.0, 0.0)]
WRINKLE_YS = (-38.0, -24.0, -10.0, 4.0)
SCARS = [  # long grey scars: (side, [(y, z), ...])
    (1, [(-100.0, 12.0), (-84.0, 4.0), (-70.0, 0.0)]), (1, [(-60.0, 14.0), (-44.0, 10.0)]),
    (1, [(40.0, 6.0), (58.0, 2.0), (70.0, -2.0)]), (1, [(-20.0, -10.0), (-6.0, -14.0)]),
    (-1, [(-104.0, -2.0), (-88.0, 6.0), (-74.0, 10.0)]), (-1, [(-30.0, 8.0), (-12.0, 4.0), (2.0, 6.0)]),
    (-1, [(46.0, 10.0), (60.0, 4.0)]), (-1, [(66.0, -4.0), (82.0, -1.0)]),
]
BARNACLES = [  # (side, y, z, radius)
    (1, -112.0, 15.0, 1.8), (1, -108.0, 17.5, 1.4), (1, -106.0, 13.0, 1.6), (1, -101.0, 16.0, 1.1),
    (-1, -100.0, 4.0, 1.7), (-1, -96.0, 7.5, 1.3), (-1, -104.0, 9.0, 1.5), (-1, -98.0, 11.5, 1.0),
    (1, -30.0, -12.0, 1.6), (1, -26.0, -15.0, 1.2), (1, -34.0, -16.0, 1.4),
    (-1, 80.0, 2.0, 1.4), (-1, 84.0, 5.0, 1.1), (-1, 78.0, 6.5, 1.0), (1, 90.0, 1.0, 1.2), (1, 94.0, 3.0, 0.9),
    (-1, 18.0, 10.0, 1.5), (-1, 24.0, 7.0, 1.2), (1, 60.0, -6.0, 1.3), (1, 64.0, -3.0, 1.0),
]


def _hide(mb):
    for y in FOREHEAD_YS:
        SL.ridge(mb, _across_top(y, 0.25), 3.4, 1.8, lambda q: weights(q), "wrinkle", sink=0.8)
    for s in (1, -1):
        for z, phase in WRINKLE_ROWS:
            path = [_on(y, z + (2.0 if (k + phase) % 2 else -2.0), s) for k, y in enumerate(WRINKLE_YS)]
            SL.ridge(mb, path, 2.4, 0.9, lambda q: weights(q), "wrinkle", sink=0.6)
    for s, pts in SCARS:
        SL.ridge(mb, [_on(y, z, s) for y, z in pts], 1.2, 0.35, lambda q: weights(q), "scar", sink=0.4)
    for s, y, z, r in BARNACLES:
        p, n = _on(y, z, s)
        a, b = SL.surface_axes(n)
        ring = [geo.add(p, geo.add(geo.mul(a, r * math.cos(2 * math.pi * k / 6)),
                                   geo.mul(b, r * math.sin(2 * math.pi * k / 6)))) for k in range(6)]
        top, nn = SL.raised_plate(mb, ring, n, 1.1 * r, 0.8, lambda q: weights(q), "barnacle", name="barnacle")
        hole = [geo.add(geo.add(top, geo.mul(nn, 0.02)), geo.add(geo.mul(a, 0.4 * r * math.cos(2 * math.pi * k / 6)),
                                                               geo.mul(b, 0.4 * r * math.sin(2 * math.pi * k / 6))))
                for k in range(6)]
        mb.face([mb.vert(q, weights(q)) for q in hole], "barnacle_hole", outward=nn, prism="barnacle")


# ---------------------------------------------------------------- the jagged ridge


def _ridge_crests(mb):
    """A jagged ridge of blade-like crests from the hump down to the tail: irregular, leaning back."""
    heights = (9.5, 6.0, 8.0, 4.8, 6.8, 4.2, 5.6, 3.2, 4.0, 2.4)
    for k, h in enumerate(heights):
        y = 26.0 + 8.0 * k
        chord = 5.0 - 0.3 * k
        top = BODY.top_z(y)
        crest = [dict(s=0.0, le=(0.0, y - 0.5 * chord, top - 0.8), te=(0.0, y + 0.5 * chord, BODY.top_z(y + 0.5 * chord) - 0.8),
                      t=1.4),
                 dict(s=1.0, le=(0.0, y + 0.4 * chord, top + h), te=(0.0, y + 0.55 * chord, top + h * 0.92), t=0.4)]
        geo.fin(mb, crest, lambda p, sp: weights(p), parts=("hide", "hide"), hint=(1, 0, 0), tip_s=2.0,
                name="crest", tile=TILE)


# ---------------------------------------------------------------- harpoons, ropes and the plank

# (y, z, side, kind, length, lean back, lean up): kind "pole" (iron head and a long wooden pole),
# "lance" (iron and a snapped pole), "iron" (a rusted iron alone).
HARPOONS = [
    (2.0, 22.0, 1, "pole", 30.0, 0.85, 0.7), (11.0, 33.0, -1, "pole", 27.0, 0.6, 1.1),
    (16.0, 28.0, 1, "lance", 14.0, 0.9, 0.5), (-8.0, 19.0, -1, "lance", 12.0, 0.5, 0.6),
    (24.0, 20.0, -1, "pole", 25.0, 1.0, 0.55), (31.0, 17.0, 1, "iron", 10.0, 0.7, 0.35),
    (-20.0, 17.0, 1, "iron", 9.0, 0.6, 0.7), (42.0, 14.0, -1, "lance", 12.0, 0.8, 0.45),
    (6.0, 12.0, 1, "pole", 22.0, 0.45, 0.25), (50.0, 9.0, 1, "iron", 8.0, 0.9, 0.25),
    (36.0, 22.0, 1, "lance", 10.0, 0.7, 0.8),
]
ROPES_FROM = (0, 1, 4, 8)  # which harpoons trail ropes; the last drags the plank


def _harpoon_axis(h):
    y, z, side, _kind, _length, back, up = h
    p, n = _on(y, z, side)
    d = geo.norm(geo.add(n, (0.0, back, up)))
    return p, d


def _harpoons(mb):
    ends = []
    for h in HARPOONS:
        y, z, side, kind, length, back, up = h
        p, d = _harpoon_axis(h)
        w = weights(p)
        length *= 1.35  # pushed: toy-thick and long, so the forest reads at phone size
        iron = 9.0 if kind != "iron" else length
        root = geo.sub(p, geo.mul(d, 3.5))           # the head is buried in the hide
        neck = geo.add(p, geo.mul(d, iron - 3.5))
        geo.limb(mb, [root, neck], (1.3, 1.05), w, "rust" if kind == "iron" else "iron", name="harpoon")
        if kind == "iron":
            # a toggle bar across the end of a lone iron
            geo.limb(mb, [geo.add(neck, (-2.6, 0.8, 0.4)), geo.add(neck, (2.6, -0.8, -0.4))], (0.9, 0.9), w, "rust",
                     name="harpoon")
            ends.append(neck)
            continue
        # a socket of rust where the iron meets the pole
        geo.limb(mb, [geo.sub(neck, geo.mul(d, 2.0)), geo.add(neck, geo.mul(d, 1.0))], (1.9, 1.8), w, "rust",
                 name="harpoon")
        pole = length - iron
        tip = geo.add(neck, geo.mul(d, pole))
        if kind == "pole":
            geo.limb(mb, [neck, tip], (1.45, 1.25), w, "wood", name="harpoon")
        else:
            # snapped: a stub of pole with a splintered, lighter end
            geo.limb(mb, [neck, geo.sub(tip, geo.mul(d, 2.0))], (1.45, 1.35), w, "wood", name="harpoon")
            geo.limb(mb, [geo.sub(tip, geo.mul(d, 2.2)), tip], (1.35, 0.35), w, "wood_end", name="harpoon")
        ends.append(tip)
    return ends


def _rope(mb, start, side, drop, length, w):
    """A frayed rope from start, sagging down and back along the flank, kept just off the hide."""
    pts = [start]
    for k in range(1, 5):
        t = k / 4.0
        y = start[1] + length * t
        z = start[2] - drop * (t * t * 0.7 + 0.3 * t)
        p0 = BODY.params_at(y)
        z = max(z, p0["zc"] - 0.75 * p0["h"])
        x = side * (BODY.surface_x(y, z) + 1.6)
        pts.append((x, y, z))
    geo.limb(mb, pts, [0.95] * len(pts), w, "rope", overlap=0.6, name="rope")
    end = pts[-1]
    for a in (-0.6, 0.6):  # the frayed end splits
        geo.limb(mb, [end, geo.add(end, (side * 1.2, 6.0, a * 4.0))], (0.7, 0.15), w, "rope", name="rope")
    return pts


def _ropes_and_plank(mb, ends):
    for k in ROPES_FROM:
        h = HARPOONS[k]
        side = h[2]
        start = ends[k]
        w = weights(start)
        drop = 24.0 if k != ROPES_FROM[-1] else 30.0
        pts = _rope(mb, start, side, drop, 34.0 if k != ROPES_FROM[-1] else 30.0, w)
        if k == ROPES_FROM[-1]:
            _plank(mb, pts[-1], side, w)


def _plank(mb, at, side, w):
    """A broken whaleboat plank dragging from the last rope: a weathered board snapped off at one end."""
    d = geo.norm((0.25 * side, 0.9, -0.35))
    across = geo.norm(geo.cross(d, (side * 1.0, 0.0, 0.0)))
    n = geo.cross(d, across)
    c = geo.add(at, geo.add(geo.mul(d, 13.0), (side * 1.2, 0.0, -1.5)))
    geo.box(mb, c, (d, across, n), (12.0, 3.0, 0.8), w, "wood", name="plank")
    # the snapped end: three splinters
    tip = geo.add(c, geo.mul(d, 12.0))
    for k, (o, ln) in enumerate(((-2.0, 4.2), (0.0, 2.2), (1.9, 5.0))):
        a = geo.add(tip, geo.mul(across, o))
        geo.limb(mb, [geo.sub(a, geo.mul(d, 0.5)), geo.add(a, geo.mul(d, ln))], (0.8, 0.15), w, "wood_end",
                 twist=n, name="plank")


# ---------------------------------------------------------------- flippers and flukes

FLIPPER = [
    dict(s=0.0, le=(16.4, -40.0, -14.0), te=(16.4, -26.0, -15.6), t=2.6),
    dict(s=0.5, le=(24.0, -35.0, -20.0), te=(22.8, -22.6, -21.2), t=1.9),
    dict(s=1.0, le=(30.4, -29.0, -25.0), te=(28.8, -22.0, -25.8), t=1.1),
]
FLUKE = [  # broad, swept, its trailing edge torn: a notch bitten out near the tip
    dict(s=0.0, le=(0.6, 104.0, 1.0), te=(0.6, 119.0, 1.0), t=6.8),   # thick at the root
    dict(s=0.45, le=(20.0, 109.0, 1.4), te=(19.0, 124.0, 1.4), t=4.2),
    dict(s=0.62, le=(27.0, 112.0, 1.6), te=(25.2, 120.4, 1.6), t=3.4),   # the torn notch
    dict(s=1.0, le=(44.0, 121.0, 2.2), te=(42.6, 125.6, 2.2), t=1.8),
]


def _m(stations, side):
    return [dict(d, le=(d["le"][0] * side, d["le"][1], d["le"][2]), te=(d["te"][0] * side, d["te"][1], d["te"][2]))
            for d in stations]


def _fins(mb):
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        geo.fin(mb, _m(FLIPPER, s), lambda p, sp, L=L: {"Head": 1.0} if sp < 0.15 else {"Flipper" + L: 1.0},
                parts=("hide", "hide"), hint=(0.3 * s, 0, 1), tip_s=2.0, name="flipper", tile=TILE, cut_edges=True)
        geo.fin(mb, _m(FLUKE, s), lambda p, sp: {"Flukes": 1.0} if sp > 0.05 else W.normalize(
            {"Tail": 0.5, "Flukes": 0.5}), parts=("hide", "hide"), hint=UP, tip_s=2.0, root_cap=False, name="fluke",
            tile=TILE, cut_edges=True)


def build(mb):
    _body(mb)
    _jaw(mb)
    _face(mb)
    _hide(mb)
    _ridge_crests(mb)
    ends = _harpoons(mb)
    _ropes_and_plank(mb, ends)
    _fins(mb)


# ---------------------------------------------------------------- rig


def _bones():
    out = [
        dict(name="Root", head=(0, 0, 0), tail=(0, -20, 0)),
        dict(name="Head", head=(0, -30.0, 0.0), tail=(0, -120.0, 0.0), parent="Root"),
        dict(name="Jaw", head=HINGE, tail=jaw_xform((0, -112.0, -24.0)), parent="Head"),
        dict(name="Spine1", head=(0, -30.0, 0.0), tail=(0, 30.0, 1.0), parent="Root"),
        dict(name="Spine2", head=(0, 30.0, 1.0), tail=(0, 80.0, 1.0), parent="Spine1"),
        dict(name="Tail", head=(0, 80.0, 1.0), tail=(0, 104.0, 1.0), parent="Spine2"),
        dict(name="Flukes", head=(0, 104.0, 1.0), tail=(0, 125.0, 1.6), parent="Tail"),
    ]
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        out.append(dict(name="Flipper" + L, head=(16.4 * s, -33.0, -14.8), tail=(29.6 * s, -25.5, -25.4), parent="Head"))
        base, out_dir, _ = eye_frames(s)
        front = geo.eye_front(0.7, 0.1)
        for upper in (True, False):
            nm = ("LidUpper" if upper else "LidLower") + L
            h = geo.add(base, geo.mul(out_dir, front - LID_PARK))
            out.append(dict(name=nm, head=h, tail=geo.add(h, geo.mul(out_dir, -2.0)), parent="Head"))
        c, n, d = brow_frame(s)
        out.append(dict(name="Brow" + L, head=c, tail=geo.add(c, geo.mul(d, 4.0)), parent="Head"))
    return out


BONES = _bones()


def lids(upper=False, lower=False, sides="LR"):
    out = {}
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        if L not in sides:
            continue
        _b, out_dir, _f = eye_frames(s)
        mv = geo.mul(out_dir, LID_PARK)
        if upper:
            out["LidUpper" + L] = {"loc": mv}
        if lower:
            out["LidLower" + L] = {"loc": mv}
    return out


def brows(deg):
    out = {}
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        _c, n, _d = brow_frame(s)
        out["Brow" + L] = {"axes": [(n, deg * s)]}
    return out


def stroke(deg):
    """A swimming stroke: the tail and flukes sweep up (+) or down (-), the head dips against it. The flukes
    end up 1.3 x deg from level."""
    return {"Head": (0.06 * deg, 0, 0), "Spine2": (0.3 * deg, 0, 0), "Tail": (0.4 * deg, 0, 0),
            "Flukes": (0.6 * deg, 0, 0)}


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


BITE = {"Jaw": (58, 0, 0)}

# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=480.0, height=60.0, target=(0, 0, 0), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=450.0, height=80.0, target=(0, 4.0, 4.0))
POSE_TESTS = [
    ("CRUISE", {"Root": (0, 0, -60)}),
    ("STROKE UP", pose({"Root": (0, 0, -90)}, stroke(20))),
    ("STROKE DOWN", pose({"Root": (0, 0, -90)}, stroke(-20))),
    ("BREACH", pose({"Root": (-38, 0, -70)}, stroke(-14), {"Jaw": (20, 0, 0)}, brows(10))),
    ("BITE", pose({"Root": (-6, 0, -50)}, BITE, brows(12))),
    ("FROM BEHIND", pose({"Root": (0, 0, 160)}, stroke(8))),
]
DETAILS = [
    dict(label="SIDE", pose=pose({"Root": (0, 0, -90)}, stroke(16)), focus=(0, 0, 4.0),
         camera=dict(distance=390.0, height=80.0)),  # mid-stroke and a little from above, so the flukes show
    dict(label="HEAD 3/4", pose={"Root": (-4, 0, 38)}, focus=(0, -80.0, 0.0), camera=dict(distance=200.0, height=26.0)),
    dict(label="THE EYE", pose={"Root": (0, 0, -64)}, focus=(18.6, -41.0, -10.5), camera=dict(distance=46.0, height=4.0)),
    dict(label="CROOKED JAW, BITE", pose=pose({"Root": (0, 0, -30)}, BITE), focus=(0, -78.0, -34.0),
         camera=dict(distance=170.0, height=10.0)),
    dict(label="JAW FROM BELOW", pose=pose({"Root": (0, 0, 15)}, BITE), focus=(0, -76.0, -46.0),
         camera=dict(distance=120.0, height=-80.0)),
    dict(label="HUMP AND HARPOONS", pose={"Root": (0, 0, -110)}, focus=(0, 14.0, 26.0),
         camera=dict(distance=140.0, height=40.0)),
    dict(label="ROPES AND PLANK", pose={"Root": (0, 0, -70)}, focus=(12.0, 40.0, -4.0),
         camera=dict(distance=110.0, height=10.0)),
    dict(label="FOREHEAD AND BARNACLES", pose={"Root": (0, 0, 30)}, focus=(0, -105.0, 8.0),
         camera=dict(distance=110.0, height=50.0)),
    dict(label="TORN FLUKES", pose={"Root": (0, 0, 180)}, focus=(0, 108.0, 0.0), camera=dict(distance=100.0, height=140.0)),
]
EXPRESSIONS = dict(
    base_pose={"Root": (0, 0, -64)}, focus=(17.6, -42.0, -9.0), camera=dict(distance=36.0, height=3.0),
    items=[
        ("NEUTRAL (COLD GLARE)", {}),
        ("BLINK", lids(upper=True, lower=True)),
        ("RAGE", pose(lids(upper=True), brows(14))),
        ("SURPRISED", brows(-24)),
        ("NARROWED", lids(lower=True)),
        ("BITE", pose(BITE, brows(12))),
    ],
)
# Mid-stroke, the flukes swept up about 31 degrees, so they show broad instead of edge-on (coordinator, v1 review).
HERO = dict(pose=pose({"Root": (6, 0, -50)}, stroke(24), {"Jaw": (18, 0, 0)}, brows(8)), focus=(0, 0.0, 8.0),
            camera=dict(distance=430.0, height=190.0), phone_px=(96, 48))  # from above, so the flukes' tops show
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, stroke(8)), focus=(0, 24.0, 10.0),
              camera=dict(distance=250.0, height=250.0))  # high, so the flukes spread across the bottom

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'whale',
 'skull_end': 0.3,
 'jaw_width': 0.2,
 'jaw_front': 0.03,
 'skull_top': 0.08,
 'skull_scale': 0.8,
 'flesh': 'whale_dark'}
