"""Cachalot: "The Grumpy Bruiser", a rival that rams XXL and SP sharks, and prey from SPL.

Built overnight from the user's list (2026-10-31), from what a sperm whale looks like rather than a photo.
The user asked to keep the word "sperm" off Roblox, so this model and everything visible is "Cachalot".
A grumpy old bruiser: it lowers its huge battering ram of a head under a low hump and charges, glaring
from one tiny squinting eye under a heavy wrinkle, its mouth line turned down.

- Signature: the enormous blocky head, about 40% of its length (a real one's is about a third), with a
  narrow underslung lower jaw that drops open on big peg teeth, on the lower jaw only, as on the real
  whale, over a white mouth lining.
- Outline, pushed (style.md, "Silhouettes"): the box of a head with a blunt front, prune-like wrinkles
  behind it, a low hump two-thirds back and a row of knuckles down the tail stock instead of a dorsal fin,
  small paddle flippers and broad triangular flukes with a notch.
- Battle marks: round sucker scars from giant-squid fights in trails over its head, pale on the dark skin.
  Its S-shaped blowhole sits at the front of the head on the left, as a real one's does.
- Face: a tiny eye set low and back, just above the mouth's corner, half shut by a heavy lid sloping down
  toward the front and a raised lower lid, a heavy wrinkle of a brow in a V over it; white sclera, a warm
  amber iris with a small pupil and one hard glint: grumpy, not evil.
- Colours: dark slate grey with a lighter belly, pale grey lips on the lower jaw, a white mouth lining.
- Surfaces (MATERIALS): wet skin, matte scars, shell teeth, gloss eyes.

Rig: Root, Head (the head and the front of the body), Jaw, Spine1, Spine2, Tail, Flukes (it swims by
sweeping its tail up and down, so the tail bones bend about X), FlipperL, FlipperR, and the face's
LidUpperL/R, LidLowerL/R (blinks) and BrowL/R.

Size (brief, 2026-10-31): 110 studs long. A vehicle-class model (5,000 triangles, a 512 map). It uses the
brief's macro studs, K 1.4 on 3.4-stud tiles: with the usual studs it came to 6,800 triangles. No tints:
it's a one-off rival, not a crowd. Axes: it faces -Y, +Z is up, its left side is +X.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

from studkit import body, geo, paint  # noqa: E402
from studkit import weights as W  # noqa: E402
from studkit.shark import brow as shaped_brow  # noqa: E402
import sea_life as SL  # noqa: E402

NAME = "cachalot"
OBJECT_NAME = "Cachalot"
PERSONALITY = ("The Grumpy Bruiser (tough): a battering ram of a head lowered under a low hump, one tiny eye glaring "
               "from under a heavy wrinkle, the mouth line turned down over a jaw of peg teeth")
CLASS = "vehicle"
TEXTURE_SIZE = 512
SEED = 401
K = 1.4  # macro studs, as the brief proposes for a model this big: with the usual studs it came to 6,800 triangles
TILE = 3.4 * K / 1.4
STUD_TILES = dict(size=TILE, parts=["skin", "belly", "jaw"], variants=3, seed=SEED, ngons=True)

PALETTE = {
    "skin": (64, 68, 80),         # dark slate grey
    "belly": (96, 102, 116),      # a lighter belly, so back and belly separate by value
    "jaw": (150, 156, 168),       # pale grey lips on the lower jaw
    "lining": (238, 238, 232),    # the white mouth lining
    "tooth": (242, 236, 214),
    "tooth_side": (204, 196, 176),
    "scar": (182, 188, 198),      # sucker scars from giant squid
    "wrinkle": (76, 81, 94),      # just lighter than the skin: the folds catch the light
    "blowhole": (26, 28, 34),
    "eye_white": (250, 248, 240),
    "eye_iris": (168, 108, 48),   # warm amber
    "eye_pupil": (18, 14, 12),
    "eye_hi": (255, 252, 240),
    "lid": (64, 68, 80),
    "lash": (24, 26, 32),
    "brow": (118, 126, 140),      # lighter than the dark head, so the brow reads (creatures.md: a dark shark)
}
PALETTE_PARTS = ["lining", "tooth", "tooth_side", "scar", "wrinkle", "blowhole", "eye_white", "eye_iris",
                 "eye_pupil", "eye_hi", "lid", "lash", "brow"]

MATERIALS = {
    "skin": "wet", "belly": "wet", "jaw": "wet", "lining": "wet", "wrinkle": "wet",
    "lid": "wet", "brow": "wet", "blowhole": "wet",
    "scar": "matte", "tooth": "shell", "tooth_side": "shell",
    "eye_white": "gloss", "eye_iris": "gloss", "eye_pupil": "gloss", "eye_hi": "gloss",
}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = paint.scale_stamps({
    "skin": dict(field=dict(_FIELD, chance=1.0), alpha=(0.75, 1.0)),  # dark skin: stronger studs
    "belly": dict(field=dict(_FIELD, fill=(0.3, 0.8), chance=1.0), alpha=(0.5, 0.8)),
    "jaw": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=1.0), alpha=(0.35, 0.6)),
}, K)
SHADE = paint.scale_shade(K)

UP = (0.0, 0.0, 1.0)

# ---------------------------------------------------------------- body

# (y, half width, top z, bottom z, squareness): the head a chamfered box with a blunt front, about 40% of
# the length; behind it the body rounds, a low hump rises two-thirds back, and the tail stock narrows.


def st(y, w, top, bottom, sq):
    return dict(y=y, w=w, h=0.5 * (top - bottom), zc=0.5 * (top + bottom), sq=sq)


KEY_STATIONS = [
    st(-56.2, 2.6, 2.6, -2.2, 1.0),     # the blunt front, its edges rounded off
    st(-55.6, 4.8, 4.8, -4.2, 1.0),
    st(-55.0, 6.4, 6.8, -6.4, 1.0),
    st(-53.4, 7.8, 8.8, -8.6, 1.0),
    st(-49.0, 8.3, 9.8, -9.4, 1.0),
    st(-38.0, 8.5, 10.3, -9.6, 1.0),    # the box of the head
    st(-27.0, 8.7, 10.5, -9.8, 1.0),
    st(-17.0, 8.9, 10.0, -10.2, 0.85),  # the mouth's corner
    st(-9.0, 8.7, 8.6, -10.2, 0.55),    # where the wrinkles start
    st(2.0, 8.8, 8.4, -10.0, 0.25),
    st(13.0, 8.4, 8.8, -9.2, 0.1),
    st(23.0, 7.4, 11.0, -7.8, 0.0),     # the low hump
    st(30.0, 6.2, 10.2, -6.4, 0.0),
    st(37.0, 4.8, 6.8, -4.8, 0.0),      # knuckles down the tail stock
    st(44.0, 3.6, 5.4, -3.8, 0.0),
    st(50.0, 2.8, 4.2, -3.0, 0.0),      # a deep tail stock that stays thick to the flukes
    st(54.0, 2.4, 3.2, -2.4, 0.0),
    st(56.4, 1.6, 2.0, -1.4, 0.0),      # ends blunt between the flukes' roots, not in a point
]
HALF = SL.whale_profile
STATIONS, COUNTS, SEG_MAP = body.refine(KEY_STATIONS, HALF, TILE)
CAPS = body.refine_caps(STATIONS, HALF, TILE)
BODY = body.Body(KEY_STATIONS, HALF)

SPINE = ["Head", "Spine1", "Spine2", "Tail", "Flukes"]
JOINTS = [-8.0, 20.0, 40.0, 51.0]
CORNER_Y = -17.0
JAW_FRONT = -48.0
LINING_HALF = 2.6  # the white lining runs this wide down the middle of the head's underside, ahead of the corner


def weights(p, *_):
    return W.chain(p[1], SPINE, JOINTS, blend=4.0)


def _body(mb):
    rings = [body.ring_from_half(body.refine_half(HALF(s), COUNTS, CAPS), s["y"]) for s in STATIONS]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return "skin"
        kind, k = body.ring_edge(j, n_half, CAPS)
        c = geo.centroid(pts)
        if kind == "bottom" or (kind == "side" and SL.WHALE_SEGMENTS[SEG_MAP[k]] == "belly"):
            if kind == "bottom" and JAW_FRONT - 1.0 < c[1] < CORNER_Y + 1.0 and abs(c[0]) < LINING_HALF:
                return "lining"  # the groove the lower jaw closes into
            return "belly"
        return "skin"

    geo.loft(mb, rings, weights, part, name="body")


# ---------------------------------------------------------------- jaw and teeth

# (y, half width, top z, bottom z): narrow and underslung, from its tip well behind the head's front to the
# hinge behind the mouth's corner.
JAW_ST = [(-48.0, 1.5, -9.8, -12.0), (-42.0, 1.9, -9.8, -12.6), (-34.0, 2.2, -9.9, -13.0), (-26.0, 2.5, -10.0, -13.2),
          (-18.0, 2.9, -10.1, -13.0), (-13.0, 2.6, -8.8, -11.4)]
HINGE = (0.0, -15.0, -10.0)
TEETH_YS = [-46.0 + 1.85 * k for k in range(13)]


def jaw_half(w, top, bottom):
    d = top - bottom
    return [(0.55 * w, top), (w, top - 0.18 * d), (w, bottom + 0.35 * d), (0.70 * w, bottom)]


def _jaw(mb):
    jw = {"Jaw": 1.0}
    rings = [body.ring_from_half(jaw_half(w, t, b), y) for y, w, t, b in JAW_ST]
    # cut the jaw's long strips to tile size along y
    fine = []
    for a, b in zip(rings, rings[1:]):
        n = max(1, math.ceil(abs(b[0][1] - a[0][1]) / TILE - 1e-6))
        fine += [[geo.lerp(p, q, t / n) for p, q in zip(a, b)] for t in range(n)]
    fine.append(rings[-1])

    def part(i, j, pts):
        if j == -1:
            return "jaw"
        kind, k = body.ring_edge(j, 4)
        if kind == "top":
            return "lining"
        if kind == "bottom":
            return "belly"
        return "jaw" if k <= 1 else "belly"

    geo.loft(mb, fine, lambda p, i: jw, part, name="jaw")
    for s in (1, -1):
        for k, y in enumerate(TEETH_YS):
            w = _jaw_w(y)
            size = 1.0 - 0.25 * k / len(TEETH_YS)  # biggest at the front
            geo.tooth(mb, (0.62 * w * s, y, _jaw_top(y) - 0.2), (0, 1, 0), (0, 0, 1), (s, 0, 0), 1.05 * size,
                      2.1 * size, 0.9 * size, jw, tip=0.28)


def _jaw_w(y):
    for (y1, w1, _t1, _b1), (y2, w2, _t2, _b2) in zip(JAW_ST, JAW_ST[1:]):
        if y1 <= y <= y2:
            return w1 + (w2 - w1) * (y - y1) / (y2 - y1)
    return JAW_ST[-1][1]


def _jaw_top(y):
    for (y1, _w1, t1, _b1), (y2, _w2, t2, _b2) in zip(JAW_ST, JAW_ST[1:]):
        if y1 <= y <= y2:
            return t1 + (t2 - t1) * (y - y1) / (y2 - y1)
    return JAW_ST[-1][2]


# ---------------------------------------------------------------- face

EYE_Y, EYE_Z, EYE_SIZE = -13.0, -5.6, 1.25
EYE_TURN = (-0.28, 0.06)
LIDS = [(0.42, 18.0, True), (0.20, -10.0, False)]  # a heavy lid sloping down toward the front, a raised lower lid
SPOTS = ((0.22, 0.24, 0.14),)
LID_PARK = 1.6
BROW_HALF = (2.2, 0.46, 0.40)
BROW_TILT = -16.0  # degrees: its front end low, a grumpy V


def eye_frames(side):
    p, n = BODY.surface_frame(EYE_Y, EYE_Z, side=side)
    out = geo.norm(geo.add(n, (0.0, EYE_TURN[0], EYE_TURN[1])))
    base = geo.sub(p, geo.mul(out, 0.25))
    v = geo.norm(geo.sub(UP, geo.mul(out, geo.dot(UP, out))))
    u = geo.cross(v, out)
    return base, out, (1.0 if u[1] < 0 else -1.0)


def brow_frame(side):
    p, n = BODY.surface_frame(EYE_Y + 0.2, EYE_Z + EYE_SIZE + 0.62, side=side)
    d = (0.0, -math.cos(math.radians(BROW_TILT)), math.sin(math.radians(BROW_TILT)))
    d = geo.norm(geo.sub(d, geo.mul(n, geo.dot(d, n))))
    return geo.add(p, geo.mul(n, BROW_HALF[2] - 0.2)), n, d


def _face(mb):
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        hw = {"Head": 1.0}
        base, out, fsign = eye_frames(s)
        look = (0.10 * fsign, -0.02)
        fr = geo.eye(mb, base, out, UP, EYE_SIZE, hw, iris=0.62, pupil=0.30, look=look,
                     highlights=SL.glints(SPOTS, look, LIDS, 0.62, fsign), base_depth=0.32, layer=0.05, chamfer=0.45)
        for cover, tilt, upper in LIDS:
            SL.resting_lid(mb, base, fr, EYE_SIZE, cover, tilt, upper, fsign, hw, chamfer=0.45, depth=0.4,
                           plate=0.05, lash="lash" if upper else None)
        for upper in (True, False):
            name = ("LidUpper" if upper else "LidLower") + L
            geo.eyelid(mb, base, fr, EYE_SIZE, {name: 1.0}, upper=upper, park=LID_PARK, back=0.5, plate=0.06,
                       chamfer=0.45, lift_extra=0.08)
        c, n, d = brow_frame(s)
        shaped_brow(mb, c, n, d, BROW_HALF, {"Brow" + L: 1.0}, curve=-0.06, end=-0.10, taper=0.7, sink=0.2,
                    segments=3, surface=lambda q, s=s: BODY.surface_frame(q[1], q[2], side=s))
    # the S-shaped blowhole at the front of the head, on the left
    hw = {"Head": 1.0}
    for (x0, y0), (x1, y1) in (((1.2, -51.5), (3.0, -49.6)), ((3.0, -49.6), (3.6, -47.4))):
        a = (x0, y0, BODY.top_z(y0) + 0.05)
        b = (x1, y1, BODY.top_z(y1) + 0.05)
        SL.ridge(mb, [(a, UP), (b, UP)], 0.7, 0.12, hw, "blowhole", sink=0.3, name="blowhole")


# ---------------------------------------------------------------- scars and wrinkles

# Trails of sucker scars from a giant squid's arms: (side, start (y, z), step (dy, dz), count, first radius)
SCAR_TRAILS = [(1, (-46.0, 4.0), (3.2, -1.6), 5, 1.5), (1, (-36.0, -1.0), (2.8, 1.8), 4, 1.3),
               (1, (-30.0, 6.5), (3.0, -0.4), 4, 1.1), (-1, (-48.0, 1.5), (3.0, 1.2), 5, 1.5),
               (-1, (-34.0, 5.5), (2.6, -1.9), 4, 1.25), (-1, (-24.0, 1.0), (3.0, 0.9), 3, 1.0)]


def _scars(mb):
    hw = {"Head": 1.0}
    for side, (y, z), (dy, dz), count, r in SCAR_TRAILS:
        for k in range(count):
            rr = r * (1.0 - 0.13 * k)
            p, n = BODY.surface_frame(y + dy * k, z + dz * k, side=side)
            SL.annulus(mb, p, n, rr, rr * 0.55, hw, "scar", segments=6, lift=0.08)
    # and a few on the blunt front, where it rams
    for x, z, r in ((2.5, 2.0, 1.3), (-1.8, -1.5, 1.1), (0.6, -3.6, 0.8)):
        SL.annulus(mb, (x, -56.2, z), (0.0, -1.0, 0.0), r, r * 0.55, hw, "scar", segments=6, lift=0.08)


# Prune-like wrinkles behind the head: three wavy folds along each flank, each a few short ridges that
# step up and down, the rows out of step with each other: (z of the row, phase).
WRINKLE_ROWS = [(-6.4, 0.0), (-2.6, 1.0), (1.4, 0.0)]
WRINKLE_YS = (-9.0, -0.5, 8.0, 16.5)


def _wrinkles(mb):
    for s in (1, -1):
        for z, phase in WRINKLE_ROWS:
            path = []
            for k, y in enumerate(WRINKLE_YS):
                wob = 0.9 if (k + phase) % 2 else -0.9
                p, n = BODY.surface_frame(y, z + wob, side=s)
                path.append((p, n))
            SL.ridge(mb, path, 1.3, 0.5, lambda q: weights(q), "wrinkle", sink=0.3)


def _knuckles(mb):
    """A row of knuckles down the tail stock, where another whale would have a dorsal fin."""
    for k, y in enumerate((33.0, 36.5, 40.0, 43.5, 47.0)):
        r = 1.5 - 0.18 * k
        pts = [(r * math.cos(a) * 0.8, y + r * math.sin(a), BODY.top_z(y + r * math.sin(a)) - 0.1) for a in
               [2 * math.pi * i / 6 for i in range(6)]]
        SL.raised_plate(mb, pts, UP, 0.9 - 0.08 * k, 0.6, lambda q: weights(q), "skin", name="knuckle")


# ---------------------------------------------------------------- flippers and flukes

FLIPPER = [  # small paddles, low behind the head; left side
    dict(s=0.0, le=(7.6, -9.8, -6.0), te=(7.6, -3.4, -6.8), t=1.2),
    dict(s=0.5, le=(11.2, -7.2, -8.8), te=(10.6, -1.8, -9.4), t=0.9),
    dict(s=1.0, le=(14.2, -4.0, -11.0), te=(13.4, -1.0, -11.4), t=0.5),
]
FLUKE = [  # broad and triangular, swept back, with a notch where the two meet; left lobe
    dict(s=0.0, le=(0.3, 50.0, 0.6), te=(0.3, 56.6, 0.6), t=3.2),   # thick at the root, as a real one's
    dict(s=0.5, le=(11.0, 52.8, 0.8), te=(10.4, 58.2, 0.8), t=1.9),
    dict(s=1.0, le=(21.5, 57.4, 1.1), te=(20.8, 59.4, 1.1), t=0.9),
]


def _m(stations, side):
    return [dict(d, le=(d["le"][0] * side, d["le"][1], d["le"][2]), te=(d["te"][0] * side, d["te"][1], d["te"][2]))
            for d in stations]


def _fins(mb):
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        geo.fin(mb, _m(FLIPPER, s), lambda p, sp, L=L: {"Head": 1.0} if sp < 0.15 else {"Flipper" + L: 1.0},
                parts=("skin", "skin"), hint=(0.3 * s, 0, 1), tip_s=2.0, name="flipper", tile=TILE, cut_edges=True)
        geo.fin(mb, _m(FLUKE, s), lambda p, sp: {"Flukes": 1.0} if sp > 0.05 else W.normalize(
            {"Tail": 0.5, "Flukes": 0.5}), parts=("skin", "skin"), hint=UP, tip_s=2.0, root_cap=False, name="fluke",
            tile=TILE, cut_edges=True)


def build(mb):
    _body(mb)
    _jaw(mb)
    _face(mb)
    _scars(mb)
    _wrinkles(mb)
    _knuckles(mb)
    _fins(mb)


# ---------------------------------------------------------------- rig


def _bones():
    out = [
        dict(name="Root", head=(0, 0, 0), tail=(0, -10, 0)),
        dict(name="Head", head=(0, -8.0, 0.0), tail=(0, -54.0, 0.0), parent="Root"),
        dict(name="Jaw", head=HINGE, tail=(0, -48.0, -11.5), parent="Head"),
        dict(name="Spine1", head=(0, -8.0, 0.0), tail=(0, 20.0, 0.5), parent="Root"),
        dict(name="Spine2", head=(0, 20.0, 0.5), tail=(0, 40.0, 0.5), parent="Spine1"),
        dict(name="Tail", head=(0, 40.0, 0.5), tail=(0, 51.0, 0.5), parent="Spine2"),
        dict(name="Flukes", head=(0, 51.0, 0.5), tail=(0, 61.0, 0.8), parent="Tail"),
    ]
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        out.append(dict(name="Flipper" + L, head=(7.6 * s, -6.5, -6.3), tail=(13.5 * s, -2.6, -10.9), parent="Head"))
        base, out_dir, _ = eye_frames(s)
        front = geo.eye_front(0.32, 0.05)
        for upper in (True, False):
            nm = ("LidUpper" if upper else "LidLower") + L
            h = geo.add(base, geo.mul(out_dir, front - LID_PARK))
            out.append(dict(name=nm, head=h, tail=geo.add(h, geo.mul(out_dir, -1.0)), parent="Head"))
        c, n, d = brow_frame(s)
        out.append(dict(name="Brow" + L, head=c, tail=geo.add(c, geo.mul(d, 2.0)), parent="Head"))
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
    """Swing both brows about the head's normal under them: + drops their front ends (angrier)."""
    out = {}
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        _c, n, _d = brow_frame(s)
        out["Brow" + L] = {"axes": [(n, deg * s)]}
    return out


def stroke(deg):
    """A swimming stroke: the tail and flukes sweep up (+) or down (-), the head dips against it. The flukes
    end up 1.3 x deg from level."""
    return {"Head": (0.08 * deg, 0, 0), "Spine2": (0.3 * deg, 0, 0), "Tail": (0.4 * deg, 0, 0),
            "Flukes": (0.6 * deg, 0, 0)}


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


BITE = {"Jaw": (62, 0, 0)}

# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=230.0, height=30.0, target=(0, 0, 0), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=210.0, height=40.0, target=(0, 2.0, 0))
POSE_TESTS = [
    ("CRUISE", {"Root": (0, 0, -60)}),
    ("STROKE UP", pose({"Root": (0, 0, -90)}, stroke(22))),
    ("STROKE DOWN", pose({"Root": (0, 0, -90)}, stroke(-22))),
    ("RAM", pose({"Root": (12, 0, -50)}, stroke(-10), {"Jaw": (8, 0, 0)}, brows(10))),
    ("BITE", pose({"Root": (-6, 0, -55)}, BITE)),
    ("FLIPPERS", pose({"Root": (0, 0, 20)}, {"FlipperL": (0, 25, 0), "FlipperR": (0, -25, 0)})),
]
DETAILS = [
    dict(label="SIDE", pose=pose({"Root": (0, 0, -90)}, stroke(16)), focus=(0, 0, 0),
         camera=dict(distance=180.0, height=40.0)),  # mid-stroke and a little from above, so the flukes show
    dict(label="HEAD 3/4", pose={"Root": (-4, 0, 38)}, focus=(0, -36.0, 0.0), camera=dict(distance=95.0, height=12.0)),
    dict(label="THE EYE", pose={"Root": (0, 0, -64)}, focus=(8.6, -13.0, -5.0), camera=dict(distance=20.0, height=2.0)),
    dict(label="BITE", pose=pose({"Root": (0, 0, -40)}, BITE), focus=(0, -32.0, -14.0),
         camera=dict(distance=80.0, height=4.0)),
    dict(label="TEETH FROM BELOW", pose=pose({"Root": (0, 0, 20)}, BITE), focus=(0, -30.0, -22.0),
         camera=dict(distance=60.0, height=-34.0)),
    dict(label="SCARS AND BLOWHOLE", pose={"Root": (0, 0, 30)}, focus=(0, -45.0, 4.0),
         camera=dict(distance=60.0, height=28.0)),
    dict(label="WRINKLES, HUMP, KNUCKLES", pose={"Root": (0, 0, -105)}, focus=(0, 18.0, 2.0),
         camera=dict(distance=95.0, height=18.0)),
    dict(label="FLUKES FROM ABOVE", pose={"Root": (0, 0, 180)}, focus=(0, 45.0, 0.0), camera=dict(distance=50.0, height=70.0)),
    dict(label="FRONT", pose={}, focus=(0, -50.0, 0.0), camera=dict(distance=110.0, height=8.0)),
]
EXPRESSIONS = dict(
    base_pose={"Root": (0, 0, -64)}, focus=(8.6, -13.0, -4.6), camera=dict(distance=16.0, height=1.5),
    items=[
        ("NEUTRAL (GRUMPY)", {}),
        ("BLINK", lids(upper=True, lower=True)),
        ("GLARE", pose(lids(upper=True), brows(12))),
        ("SURPRISED", brows(-22)),
        ("SATISFIED", pose(lids(lower=True), brows(-10))),
        ("BITE", pose(BITE, brows(10))),
    ],
)
# Mid-stroke, the flukes swept up about 31 degrees, so they show broad instead of edge-on (coordinator, v1 review).
HERO = dict(pose=pose({"Root": (6, 0, -50)}, stroke(24), {"Jaw": (16, 0, 0)}, brows(6)), focus=(0, -6.0, 0.0),
            camera=dict(distance=195.0, height=85.0), phone_px=(96, 48))  # from above, so the flukes' tops show
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, stroke(10)), focus=(0, 12.0, 4.0),
              camera=dict(distance=118.0, height=118.0))  # high, so the flukes spread across the bottom

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'whale',
 'skull_end': 0.3,
 'jaw_width': 0.2,
 'jaw_front': 0.03,
 'skull_top': 0.08,
 'skull_scale': 0.8,
 'flesh': 'whale_dark'}
