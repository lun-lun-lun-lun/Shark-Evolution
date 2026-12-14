"""Lionfish, "The Diva": a beam-firing hazard to S to L sharks; prey from XL.

Asked for as Deepwoken's lionfish that fires a beam; this is our own design for that role (a showy reef
fish that charges a glowing blast in its mouth), built from what lionfish look like (Pterois), with nothing
taken from Deepwoken's creature (D14). Its name and its beam are ours.

PERSONALITY = "The Diva": a flamboyant show-off. Smug, heavy-lidded eyes with a flick of lashes, the
frilly tentacles over its eyes worn as arched brows (one cocked high), pouty coral lips with its charge
glowing between them, chin up, every fin fanned like a feather boa.

- Signature: the mohawk crest of long venomous dorsal spines, banded red and white with a membrane at
  their base, plus the beam: a hot-pink glowing core between the lips that shows more as the jaw drops.
- Silhouette, pushed: the crest taller than the body is deep, the pectoral fans huge, feathery and spread
  wide like wings (their rays run past the membrane's scalloped edge), long feathery pelvic fins, a deep
  body with a big head, a rounded fan of a tail.
- Colour (real): bold maroon-red and cream-white zebra stripes, the stripe through the eye red, a pale
  belly; fins pale pink with red-brown bands and freckles (stud fields drawn red ride the shared tiles).
  The one accent is the beam's hot pink, which also glows (GLOW_PARTS).
- Surfaces (MATERIALS): wet skin and fins; the spines and rays are shell (bone); the lips gloss (a diva's
  lip gloss); the beam's core glass; the eyes gloss.

Size (brief, 2026-10-31): 9 studs long, snout to tail. A prop (1,500 triangles, 256 map) on shared stud
tiles, with a rigid copy for the pool, tints and a metal golden version (it's prey from XL).

Rig: Body, Tail and Caudal sway; Jaw drops the lower lip to show the charge; PectoralL and PectoralR swing
the fans out and PectoralL2 and PectoralR2 fan their back rays open; Crest raises or folds the spines;
BrowL and BrowR lift the frilly brows.

Axes: the fish faces -Y, +Z is up, and its left side is +X. 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import i_creatures as K  # noqa: E402

from studkit import body, geo  # noqa: E402
from studkit import weights as W  # noqa: E402

NAME = "lionfish"
OBJECT_NAME = "Lionfish"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 77
EXPORTS = [dict(suffix="_rigid")]
PERSONALITY = ("The Diva: a flamboyant show-off, smug heavy-lidded eyes with a flick of lashes, frilly tentacle "
               "brows with one cocked high, pouty coral lips with its beam glowing between them, chin up, fins "
               "fanned like a feather boa")

TILE = 1.15
STUD_TILES = dict(size=TILE, parts=["red", "white", "fin"], variants=3, seed=SEED, ngons=True)

PALETTE = {
    "red": (186, 40, 42),         # maroon-red stripes
    "white": (250, 240, 226),     # cream stripes and belly
    "fin": (252, 214, 206),       # pale pink membranes, freckled red
    "band": (176, 46, 44),        # red-brown bands across the fans
    "ray": (250, 238, 226),       # cream rays and feather tips
    "spine_red": (186, 40, 42),
    "spine_white": (250, 240, 226),
    "lip": (240, 112, 136),       # pouty coral lips
    "mouth": (58, 14, 30),
    "beam": (255, 92, 212),       # the charge: hot pink, glowing
    "eye_white": (250, 248, 240),
    "eye_iris": (236, 160, 40),   # amber-gold
    "eye_pupil": (26, 10, 18),
    "eye_hi": (255, 255, 250),
    "lid": (176, 36, 40),
    "lash": (34, 12, 18),
}
PALETTE_PARTS = ["band", "ray", "spine_red", "spine_white", "lip", "mouth", "beam", "eye_white", "eye_iris",
                 "eye_pupil", "eye_hi", "lid", "lash"]

GLOW_PARTS = ["beam"]
GLOW_STRENGTH = 0.6

SKIN = (0.0, 0.42)
MATERIALS = {"red": SKIN, "white": SKIN, "fin": "wet", "band": "wet", "ray": "shell", "spine_red": "shell",
             "spine_white": "shell", "lip": "gloss", "mouth": "wet", "beam": "glass", "lid": SKIN, "lash": "matte",
             "eye_white": "gloss", "eye_iris": "gloss", "eye_pupil": "gloss", "eye_hi": "gloss"}

TINT_PARTS = ["red", "band", "spine_red", "lid"]  # the red stripes take the tint; the cream stays cream
TINTS = [
    ("BROWN", (150, 96, 60)),
    ("PURPLE", (176, 120, 255)),
    ("BLUE", (100, 150, 255)),
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = {
    "red": dict(field=dict(_FIELD, chance=1.0), alpha=(0.55, 0.85)),
    "white": dict(field=dict(_FIELD, fill=(0.4, 0.8), chance=0.9), alpha=(0.35, 0.60)),
    # the fans' freckles: red studs
    "fin": dict(field=dict(_FIELD, size=0.11, fill=(0.4, 0.9), chance=1.0, color=(196, 70, 60)),
                alpha=(0.55, 0.85)),
}

# ---------------------------------------------------------------- body

# (y, half width, top, bottom). The gaps alternate red and cream: wide red, narrow cream, red through the eye.
STATIONS_RAW = [(-4.00, 0.30, 0.22, -0.50), (-3.62, 0.48, 0.64, -0.82), (-3.30, 0.60, 0.94, -1.00),
                (-2.65, 0.71, 1.30, -1.20), (-2.30, 0.75, 1.46, -1.28), (-1.65, 0.78, 1.60, -1.33),
                (-1.30, 0.78, 1.64, -1.34), (-0.65, 0.75, 1.62, -1.30), (-0.30, 0.72, 1.56, -1.26),
                (0.35, 0.65, 1.42, -1.14), (0.65, 0.61, 1.32, -1.06), (1.25, 0.51, 1.10, -0.88),
                (1.55, 0.46, 0.98, -0.78), (2.10, 0.35, 0.74, -0.58), (2.38, 0.30, 0.62, -0.48),
                (2.85, 0.21, 0.44, -0.34), (3.30, 0.15, 0.36, -0.26)]
STATIONS = [dict(y=y, w=w, h=0.5 * (t - b), zc=0.5 * (t + b)) for y, w, t, b in STATIONS_RAW]
HALF = lambda st: body.fish_profile(st["w"], st["h"], st["zc"])  # noqa: E731
COUNTS = [1, 2, 1, 1]  # the tall flank is cut in two, so its plates fit the tile
SEG_MAP = [k for k in range(4) for _ in range(COUNTS[k])]
BODY = body.Body(STATIONS, HALF)

SPINE = ["Body", "Tail", "Caudal"]
JOINTS = [0.80, 3.00]


def weights(p, *_):
    return W.chain(p[1], SPINE, JOINTS, blend=0.40)


def stripe(i):
    return "red" if i % 2 == 0 else "white"


def _body(mb):
    rings = [body.ring_from_half(body.refine_half(HALF(s), COUNTS), s["y"]) for s in STATIONS]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return "red" if i == 0 else "white"
        kind, k = body.ring_edge(j, n_half)
        if kind == "bottom":
            return "white"
        if kind == "top":
            return stripe(i)
        return stripe(i) if SEG_MAP[k] <= 1 else "white"  # the belly stays pale

    geo.loft(mb, rings, weights, part, name="body")


def top(y):
    return (0.0, y, BODY.top_z(y))


# ---------------------------------------------------------------- the crest

# The mohawk: eleven long spines in three bands, leaning back, with a membrane over their lower part.
SPINE_YS = [-2.45 + 0.37 * k for k in range(11)]
SPINE_LEN = [2.8, 3.4, 3.7, 3.6, 3.4, 3.1, 2.8, 2.5, 2.2, 1.9, 1.6]
LEAN = math.radians(24.0)


def crest_w(p, frac):
    base = weights(p)
    r = W.ramp(frac, 0.15, 0.6)
    return W.normalize(W.mix((base, 1.0 - r), ({"Crest": 1.0}, r))) if r > 0 else base


def _crest(mb):
    bases, mids = [], []
    for k, (y, ln) in enumerate(zip(SPINE_YS, SPINE_LEN)):
        lean = LEAN + math.radians(1.2 * k)
        d = (0.0, math.sin(lean), math.cos(lean))
        b = geo.sub(top(y), (0, 0, 0.10))
        fr = [0.0, 0.38, 0.70, 1.0]
        pts = [geo.add(b, geo.mul(d, ln * f)) for f in fr]
        K.tube(mb, pts, [0.11, 0.08, 0.05, 0.012], lambda p, i, f=fr: crest_w(p, f[i]), "spine_red", sides=4,
               ref=(1, 0, 0), phase=45.0, caps=(False, True),
               part_fn=lambda i: "spine_white" if i == 1 else "spine_red", name="spine")
        bases.append(geo.add(b, (0, 0, 0.06)))
        mids.append(geo.add(b, geo.mul(d, min(ln * 0.32, 1.0))))
    # the membrane between the spines' lower parts, scalloped
    for k in range(len(bases) - 1):
        a = [bases[k], bases[k + 1]]
        top_pts = [mids[k], geo.lerp(mids[k + 1], bases[k + 1], 0.18)]
        K.sheet(mb, a, top_pts, lambda p, i: crest_w(p, 0.3 * i), "fin", name="crest_web")


# ---------------------------------------------------------------- the fans

def _fan_dirs(s):
    back = geo.norm((0.55 * s, 1.0, 0.05))
    down = geo.norm((0.30 * s, 0.10, -1.0))
    n = geo.norm(geo.cross(back, down))
    return back, down, n


PEC_ROOT = {1: (0.62, -1.95, -0.50), -1: (-0.62, -1.95, -0.50)}
RAYS = 9


def _ray_dir(s, k):
    back, down, _ = _fan_dirs(s)
    a = math.radians(-18.0 + 14.5 * k)
    return geo.norm(geo.add(geo.mul(back, math.cos(a)), geo.mul(down, math.sin(a))))


def _ray_len(k):
    return 2.7 + 0.7 * math.sin(math.pi * k / (RAYS - 1))


def _pec_w(s, k):
    a, b = ("PectoralL", "PectoralL2") if s > 0 else ("PectoralR", "PectoralR2")
    f = k / (RAYS - 1)

    def w(p, *_):
        d = geo.length(geo.sub(p, PEC_ROOT[s]))
        root = 1.0 - W.ramp(d, 0.05, 0.45)
        fin = W.mix(({a: 1.0}, 1.0 - f), ({b: 1.0}, f))
        return W.normalize(W.mix(({"Body": 1.0}, root), (fin, 1.0 - root)))
    return w


def _fans(mb):
    for s in (1, -1):
        root = PEC_ROOT[s]
        inner, outer, rows_in, rows_out = [], [], [], []
        for k in range(RAYS):
            d, ln = _ray_dir(s, k), _ray_len(k)
            tip = geo.add(root, geo.mul(d, ln))
            # the ray: a thin cream rod running past the membrane, a feather's tip
            K.tube(mb, [geo.add(root, geo.mul(d, 0.2)), tip], [0.045, 0.012], _pec_w(s, k), "ray", sides=3,
                   ref=_fan_dirs(s)[2], phase=90.0, caps=(False, False), name="ray")
            rows_in.append((geo.add(root, geo.mul(d, ln * 0.36)), k))
            rows_out.append((geo.add(root, geo.mul(d, ln * 0.74)), k))
        # the scalloped edge: notches between the rays
        for k in range(RAYS):
            inner.append(rows_in[k])
            outer.append(rows_out[k])
            if k < RAYS - 1:
                m_in = geo.lerp(rows_in[k][0], rows_in[k + 1][0], 0.5)
                mid_d = geo.norm(geo.sub(geo.lerp(rows_out[k][0], rows_out[k + 1][0], 0.5), root))
                notch = geo.add(root, geo.mul(mid_d, 0.58 * 0.5 * (_ray_len(k) + _ray_len(k + 1))))
                inner.append((m_in, k + 0.5))
                outer.append((notch, k + 0.5))

        def w(p, i, rows=inner, s=s):
            return _pec_w(s, rows[min(i, len(rows) - 1)][1])(p)

        K.fan_sheet(mb, geo.add(root, geo.mul(_fan_dirs(s)[0], 0.05)), [p for p, _ in inner],
                    lambda p, i: _pec_w(s, 0)(p), "fin", name="fan_inner")
        K.sheet(mb, [p for p, _ in inner], [p for p, _ in outer], w, "band", name="fan_outer")


# ---------------------------------------------------------------- other fins

def _sheet_fin(mb, inner, outer, part, name, wfn=weights):
    K.sheet(mb, inner, outer, wfn, part, name=name)


def _fins(mb):
    # soft dorsal: low and rounded, behind the crest
    ys = [1.45, 2.05, 2.70]
    _sheet_fin(mb, [geo.sub(top(y), (0, 0, 0.05)) for y in ys],
               [geo.add(top(y), (0, 0.15, h)) for y, h in zip(ys, (0.85, 0.95, 0.45))], "fin", "dorsal2")
    # anal fin
    ys = [1.30, 1.95, 2.60]
    _sheet_fin(mb, [(0.0, y, BODY.bottom_z(y) + 0.05) for y in ys],
               [(0.0, y + 0.15, BODY.bottom_z(y) - h) for y, h in zip(ys, (0.80, 0.90, 0.40))], "fin", "anal")
    # long feathery pelvics under the chest, banded
    for s in (1, -1):
        r0 = (0.22 * s, -1.75, BODY.bottom_z(-1.75) + 0.05)
        r1 = (0.22 * s, -1.35, BODY.bottom_z(-1.35) + 0.05)
        m0 = (0.62 * s, -1.25, BODY.bottom_z(-1.5) - 0.95)
        m1 = (0.62 * s, -0.95, BODY.bottom_z(-1.5) - 0.85)
        t0 = (0.85 * s, -0.75, BODY.bottom_z(-1.5) - 1.85)
        t1 = (0.88 * s, -0.60, BODY.bottom_z(-1.5) - 1.70)
        K.sheet(mb, [r0, m0, t0], [r1, m1, t1], weights, "fin", part_fn=lambda k: "fin" if k == 0 else "band",
                name="pelvic")
    # the tail: a rounded fan, in two rings so no plate outgrows a stud tile
    root = (0.0, 3.10, 0.05)
    angles = (78, 52, 26, 0, -26, -52, -78)

    def ring(r):
        return [(0.0, 3.10 + 1.85 * r * math.cos(math.radians(a)), 0.05 + 1.55 * r * math.sin(math.radians(a)))
                for a in angles]

    cw = lambda p, i: {"Caudal": 1.0} if p[1] > 3.2 else weights(p)  # noqa: E731
    K.fan_sheet(mb, root, ring(0.5), cw, "fin", name="caudal")
    K.sheet(mb, ring(0.5), ring(1.0), cw, "fin", name="caudal")


# ---------------------------------------------------------------- face

EYE_Y, EYE_Z, EYE_SIZE = -2.95, 0.46, 0.34
BROW_COCK = "R"  # the near side in the hero and face shots


def eye_spot(side):
    p, n = BODY.surface_frame(EYE_Y, EYE_Z, side=side)
    out = geo.norm(geo.add(n, (0.0, -0.22, 0.06)))
    return geo.sub(p, geo.mul(out, 0.05)), out


def brow_spot(side):
    base, out = eye_spot(side)
    return geo.add(base, (0.10 * side, 0.02, EYE_SIZE * 1.15))


def _eyes(mb):
    for s in (1, -1):
        base, out = eye_spot(s)
        fr = K.plate_eye(mb, base, out, (0, 0, 1), EYE_SIZE, {"Body": 1.0}, iris=0.66, pupil=0.36,
                         look=(-0.08 * s, -0.04), highlights=((0.20, 0.24, 0.14), (-0.20, -0.20, 0.07)),
                         depth=0.10, layer=0.006)
        # Heavy, smug lids: the upper drooping over the top, the lower raised.
        K.rest_lid(mb, fr, {"Body": 1.0}, cover=0.40, tilt=-8.0 * s, part="lid", lash="lash", lash_w=0.12)
        K.rest_lid(mb, fr, {"Body": 1.0}, cover=0.16, tilt=4.0 * s, part="lid", lash=None, lower=True)
        # a flick of lashes off the lid's back corner
        u, v, o = fr["u"], fr["v"], fr["o"]
        back_u = geo.mul(u, -1.0 * s)  # toward the tail on this side
        for k, (a, ln) in enumerate(((25, 0.20), (45, 0.24), (65, 0.18))):
            r = math.radians(a)
            corner = geo.add(base, geo.add(geo.mul(back_u, EYE_SIZE * 0.92), geo.mul(v, EYE_SIZE * (0.20 + 0.18 * k))))
            corner = geo.add(corner, geo.mul(o, fr["front"]))
            tip = geo.add(corner, geo.add(geo.mul(back_u, ln * math.cos(r)), geo.mul(v, ln * math.sin(r))))
            K.cone(mb, corner, tip, 0.03, {"Body": 1.0}, "lash", sides=3, ref=o, name="lash")


def _brows(mb):
    """The frilly tentacles over the eyes, worn as brows: three banded leaves in an arch, the inner one
    low and forward, the outer flicked up and back. The right brow is cocked high."""
    for s in (1, -1):
        bone = "BrowL" if s > 0 else "BrowR"
        c = brow_spot(s)
        cock = 0.22 if (s < 0) == (BROW_COCK == "R") else 0.0
        for k, (dy, h, lean) in enumerate(((-0.26, 0.48, -32), (0.0, 0.72 + cock, -6), (0.26, 0.62 + cock, 26))):
            b = geo.add(c, (0.02 * s, dy, -0.08 + (cock * 0.5 if k else 0.0)))
            a = math.radians(lean)
            up = geo.norm((0.35 * s, math.sin(a), math.cos(a)))
            wdir = (0.0, 0.10, 0.0)
            mid = geo.add(b, geo.mul(up, h * 0.5))
            tip = geo.add(b, geo.mul(up, h))
            row_a = [geo.sub(b, wdir), geo.sub(geo.add(mid, (0, 0, 0.0)), geo.mul(wdir, 1.6)),
                     geo.sub(tip, geo.mul(wdir, 0.25))]
            row_b = [geo.add(b, wdir), geo.add(mid, geo.mul(wdir, 1.6)), geo.add(tip, geo.mul(wdir, 0.25))]
            K.sheet(mb, row_a, row_b, {bone: 1.0}, "spine_red", part_fn=lambda q: "spine_red" if q == 0 else
                    "spine_white", name="brow")


def _mouth(mb):
    """Pouty coral lips at the snout's front, the lower one fuller and on the Jaw, the dark mouth between
    them, and the beam's glowing core peeking out: it charges as the jaw drops."""
    up_lip = [(-0.30, -3.95, -0.02), (0.0, -4.13, 0.04), (0.30, -3.95, -0.02)]
    lo_lip = [(-0.28, -3.93, -0.40), (0.0, -4.17, -0.45), (0.28, -3.93, -0.40)]
    K.tube(mb, up_lip, [0.07, 0.095, 0.07], {"Body": 1.0}, "lip", sides=4, ref=(0, -1, 0), phase=45.0,
           name="lip")
    K.tube(mb, lo_lip, [0.08, 0.115, 0.08], {"Jaw": 1.0}, "lip", sides=4, ref=(0, -1, 0), phase=45.0,
           name="lip")
    mouth = K.polygon((0.0, -3.99, -0.21), (1, 0, 0), (0, 0, 1), K.rounded(0.27, 0.17, 0.08, sides=6))
    K.plate(mb, mouth, (0, -1, 0), 0.02, {"Body": 1.0}, "mouth", name="mouth")
    K.octa(mb, (0.0, -4.05, -0.21), 0.11, {"Body": 1.0}, "beam", up=(0, -1, 0), stretch=1.3)


def build(mb):
    _body(mb)
    _crest(mb)
    _fans(mb)
    _fins(mb)
    _eyes(mb)
    _brows(mb)
    _mouth(mb)


# ---------------------------------------------------------------- rig

def _pec_bones(s):
    back, down, _ = _fan_dirs(s)
    root = PEC_ROOT[s]
    mid = _ray_dir(s, 3)
    aft = _ray_dir(s, 7)
    a, b = ("PectoralL", "PectoralL2") if s > 0 else ("PectoralR", "PectoralR2")
    return [dict(name=a, head=root, tail=geo.add(root, geo.mul(mid, 1.6)), parent="Body"),
            dict(name=b, head=root, tail=geo.add(root, geo.mul(aft, 2.4)), parent=a)]


BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -0.8, 0)),
    dict(name="Body", head=(0, 0.80, 0.15), tail=(0, -4.0, 0.0), parent="Root"),
    dict(name="Jaw", head=(0, -3.80, -0.30), tail=(0, -4.20, -0.45), parent="Body"),
    dict(name="Tail", head=(0, 0.80, 0.15), tail=(0, 3.0, 0.05), parent="Root"),
    dict(name="Caudal", head=(0, 3.0, 0.05), tail=(0, 4.95, 0.05), parent="Tail"),
    dict(name="Crest", head=(0, -0.6, 1.45), tail=(0, 0.4, 3.4), parent="Body"),
    dict(name="BrowL", head=brow_spot(1), tail=geo.add(brow_spot(1), (0.1, 0, 0.4)), parent="Body"),
    dict(name="BrowR", head=brow_spot(-1), tail=geo.add(brow_spot(-1), (-0.1, 0, 0.4)), parent="Body"),
] + _pec_bones(1) + _pec_bones(-1)


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


def sway(deg):
    return {"Body": (0, 0, -0.12 * deg), "Tail": (0, 0, 0.5 * deg), "Caudal": (0, 0, deg)}


def fan(deg):
    """Open (deg > 0) or close the fans: the back rays swing away from the front ones in the fan's plane."""
    return {"PectoralL2": {"axes": [(_fan_dirs(1)[2], deg)]}, "PectoralR2": {"axes": [(_fan_dirs(-1)[2], -deg)]}}


def spread(deg):
    """Swing the whole fans out from the body (deg > 0) or fold them back."""
    return {"PectoralL": {"axes": [((0, 0, 1), deg)]}, "PectoralR": {"axes": [((0, 0, 1), -deg)]}}


def crest(deg):
    """Raise the crest forward (deg > 0) or fold it back."""
    return {"Crest": (deg, 0, 0)}


def brows(deg, side=None):
    out = {}
    for s, bone in ((1, "BrowL"), (-1, "BrowR")):
        if side is None or side == bone[-1]:
            out[bone] = {"loc": (0.0, 0.0, 0.003 * deg), "axes": [((0, 1, 0), -deg * 0.45 * s)]}
    return out


def charge(deg):
    return {"Jaw": (deg, 0, 0)}


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=26.0, height=2.0, target=(0, 0.3, 0.2), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=24.0, height=3.0, target=(0, 0.3, 0.2))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 32)}),
    ("SHOW-OFF: FANS OPEN, CREST UP", pose({"Root": (-8, 0, 32)}, fan(14), spread(14), crest(8))),
    ("FANS FOLDED, CREST DOWN", pose({"Root": (0, 0, 32)}, fan(-16), spread(-24), crest(-22))),
    ("CHARGING THE BEAM", pose({"Root": (-6, 0, 20)}, charge(30), crest(6), brows(60))),
    ("SWAY", pose({"Root": (0, 0, 32)}, sway(20))),
    ("SIDE", {"Root": (0, 0, -90)}),
]
DETAILS = [
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 0.4, 0.3), camera=dict(distance=22.0, height=0.6)),
    dict(label="FRONT", pose={}, focus=(0, -2.0, 0.4), camera=dict(distance=20.0, height=1.0)),
    dict(label="FACE", pose={"Root": (0, 0, 28)}, focus=(0, -3.3, 0.2), camera=dict(distance=6.0, height=0.8)),
    dict(label="CHARGE (JAW OPEN)", pose=pose({"Root": (0, 0, 22)}, charge(32)), focus=(0, -3.6, -0.1),
         camera=dict(distance=5.0, height=0.4)),
    dict(label="CREST AND FANS FROM ABOVE", pose={}, focus=(0, 0.0, 0.0), camera=dict(distance=0.6, height=22.0)),
    dict(label="FAN, CLOSE", pose={"Root": (0, 0, -60)}, focus=(-1.5, -0.6, -1.4), camera=dict(distance=9.0,
                                                                                               height=0.6)),
    dict(label="FROM BEHIND", pose={"Root": (0, 0, 180)}, focus=(0, 0, 0.4), camera=dict(distance=20.0, height=3.0)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0.4, 0.3),
         camera=dict(distance=24.0, height=0.3)),
]
EXPRESSIONS = dict(base_pose={"Root": (0, 0, 30)}, focus=(0, -3.2, 0.4), camera=dict(distance=5.6, height=0.6),
                   items=[("REST (SMUG)", {}), ("BROWS UP", brows(70)), ("COCKED", brows(90, "R")),
                          ("CHARGE", pose(charge(30), brows(40))), ("SHOW-OFF", pose(crest(10), fan(12),
                                                                                    brows(50)))])
HERO = dict(pose=pose({"Root": (-9, 0, 30)}, fan(10), spread(8), crest(6), sway(8), charge(8)),
            focus=(0, -0.2, 0.2), camera=dict(distance=19.0, height=2.2), phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'fish', 'rays': 7, 'vertebrae': 8, 'ribs': 4, 'skull_end': 0.3}
