"""Stingray v2, "The Shy Glider": prey from M; its barb stings S sharks.

Remade in the coordinator's review (2026-10-31): v1's hero, from below, read as a grey balloon with a smiley
face on a string. v2 is a blue-spotted maskray (Neotrygon kuhlii, long sold as Kuhl's stingray), from what
Wikipedia says of it and general knowledge of the animal (no pictures): a rhomboid disc with angular corners
and a very short, broadly angular snout; bright yellow eyes on top with the spiracles right behind them;
an olive-brown back with bright blue spots; a white underside; venomous spines at the base of a tail that
is striped black and white behind them.

PERSONALITY = "The Shy Glider" (gentle): shy and sweet, it glides off at the first fright and hides under
the sand, and stings only when it's stepped on. A true fact a child could say out loud: "it only stings if
you step on it". Big soft yellow eyes with big pupils glancing aside and down, under soft lids whose dark
edges drop toward the outer corners (worried; separate brows read as stray sticks beside the spiracles, so
the lids do a brow's work), its wingtips curled up like a hug; underneath, the sweet smile every child who
has seen a ray from below remembers. Nothing about it is sharp but the barb.

- Signature: the kite of a ray: a broad, thin rounded-diamond disc with pointed wingtips and a slight snout
  point, its back speckled with electric-blue spots, trailing a long whip of a tail striped black and white,
  with a big ivory barb near its base. The spots are the real fish's, and in it they're thought to warn
  that it stings.
- Silhouette, pushed: wingtips sharper and the disc thinner at its rim than the real fish, a raised dome
  over the head and gut, the tail pushed to a long whip (the maskray's is shorter), the barb about twice
  its real size and lifted off the tail so it reads from the side.
- Face on top: the eyes stand on raised turrets of skin, each with a dark spiracle opening just behind it
  under a little lip. Underneath: two nostrils that look like eyes over a wide smile, five gill slits a
  side, a touch of blush.
- Colour (real): olive-brown back with electric-blue spots (flat plates of their own, so every tinted
  variant keeps them), bright yellow eyes, a white underside, the tail's tip striped black and white,
  an ivory barb.
- Surfaces (MATERIALS): wet skin at roughness 0.45 (0.35 mirrored the studio sky off big flat facets as
  white patches on the eel and the jelly); the barb is polished bone (0.40); the eyes glossy at 0.55 and
  the pupils 0.65 (at "gloss", 0.22, and then 0.38, the hero's near iris mirrored the studio sky and
  rendered white, then grey), with painted glints for the shine.

Size (brief, 2026-10-31): a disc 6 studs wide, 12 studs long with the tail. Prey from M; the barb hurts S. An NPC: 600 triangles, a 256 map on shared stud tiles, a rigid copy for the pool, tints and a metal
golden version. It rests in its commonest state, gliding with the wingtips curled a little, since the rigid
copy is its rest pose.

Rig: Body; WingL and WingR flap the inner wings and WingL2 and WingR2 curl the tips; Tail1 to Tail3 swing
the whip; Sting raises the barb.

Axes: the ray faces -Y, +Z is up, and its left side is +X. 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import i_creatures as K  # noqa: E402

from studkit import body, geo  # noqa: E402
from studkit import weights as W  # noqa: E402

NAME = "stingray"
OBJECT_NAME = "Stingray"
CLASS = "npc"
TEXTURE_SIZE = 256
SEED = 41
EXPORTS = [dict(suffix="_rigid")]
PERSONALITY = ("The Shy Glider: shy and sweet, big soft yellow eyes glancing aside under soft worried lids, "
               "wingtips curled up like a hug, the sweet smile underneath; it hides in the sand and stings only "
               "when stepped on")

TILE = 1.5
STUD_TILES = dict(size=TILE, parts=["back", "belly"], variants=3, seed=SEED, ngons=True)

PALETTE = {
    "back": (144, 126, 72),       # olive-brown (the maskray's back)
    "turret": (132, 114, 64),     # the skin round the eyes, a shade darker
    "spot": (74, 172, 255),       # electric blue
    "belly": (238, 234, 222),     # white
    "tail": (128, 110, 62),
    "band_dark": (40, 34, 34),
    "band_white": (240, 238, 230),
    "barb": (232, 220, 186),      # ivory
    "spiracle": (40, 30, 30),
    "nostril": (50, 36, 44),
    "glint": (255, 255, 255),
    "mouth": (128, 58, 70),
    "gill": (150, 136, 140),
    "blush": (252, 172, 170),
    "eye_white": (252, 250, 242),
    "eye_iris": (250, 204, 40),   # bright yellow (the maskray's)
    "eye_pupil": (26, 20, 24),
    "eye_hi": (255, 255, 250),
    "lid": (126, 108, 60),
    "lash": (60, 44, 28),
}
PALETTE_PARTS = ["turret", "spot", "tail", "band_dark", "band_white", "barb", "spiracle", "nostril", "glint",
                 "mouth", "gill", "blush", "eye_white", "eye_iris", "eye_pupil", "eye_hi", "lid", "lash"]

SKIN = (0.0, 0.45)
EYE = (0.0, 0.55)  # not "gloss" (0.22), nor 0.38: at the hero's angle both mirrored the studio sky, and the near
                   # iris and pupil rendered white, then grey; the painted glints carry the shine
MATERIALS = {"back": SKIN, "turret": SKIN, "belly": SKIN, "tail": SKIN, "band_dark": SKIN, "band_white": SKIN,
             "spot": (0.0, 0.40), "lid": SKIN, "lash": SKIN, "spiracle": "matte", "nostril": "matte",
             "mouth": "wet", "gill": "matte", "blush": SKIN, "barb": (0.0, 0.40), "eye_white": EYE,
             "eye_iris": EYE, "eye_pupil": (0.0, 0.65), "eye_hi": EYE, "glint": EYE}

# The back, its eye turrets, lids and the tail's root take a variant's tint; the blue spots, the white
# underside, the striped tip, the barb and the face keep their colours.
TINT_PARTS = ["back", "turret", "lid", "tail"]
TINTS = [
    ("CORAL", (255, 140, 104)),
    ("MOSS", (156, 204, 112)),
    ("NIGHT", (104, 106, 140)),
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.30, 0.75), drop=0.22)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=0.9), alpha=(0.40, 0.72)),
    "belly": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.75), alpha=(0.28, 0.50)),
}

# ---------------------------------------------------------------- disc

# The rim seen from above, snout to tail: (y, half width). A rounded diamond: convex front edges that run
# straight into a pointed wingtip at the widest station, convex rear edges curving in to the tail.
OUTLINE = [(-2.62, 0.10), (-2.36, 0.90), (-1.84, 1.80), (-1.16, 2.46), (-0.42, 3.00), (0.24, 2.54),
           (0.96, 2.00), (1.66, 1.24), (2.30, 0.17)]
# The dome over the head and gut at each station: (its half width, top, bottom).
DOME = [(0.06, 0.05, -0.03), (0.38, 0.17, -0.09), (0.72, 0.30, -0.15), (0.92, 0.40, -0.19),
        (1.02, 0.46, -0.21), (1.00, 0.46, -0.21), (0.90, 0.40, -0.19), (0.66, 0.31, -0.15),
        (0.14, 0.13, -0.05)]
STATIONS = [dict(y=y, w=w, bw=bw, t=t, b=b) for (y, w), (bw, t, b) in zip(OUTLINE, DOME)]
CURL = 0.22  # the wingtips' resting curl, studs at the tip


def curl(x):
    f = max(0.0, (abs(x) - 1.10) / 1.90)
    return CURL * f * f


def half(st):
    """Half a section, top to bottom: the dome's flat crown, its shoulder, the thin wing (a ridge halfway
    out), the rim, the wing's underside and the flat underside of the dome. The underside's corner sits
    halfway out the wing, under the top's, so a curled wingtip bends both together (with the corner at
    the dome's edge, the underside cut up through the top when the tips curled)."""
    w, bw, t, b = st["w"], st["bw"], st["t"], st["b"]
    cw = 0.40 * bw
    mw = bw + 0.5 * (w - bw)
    tw = 0.035 + 0.16 * t
    return [(cw, t), (bw, 0.62 * t + curl(bw)), (mw, tw + curl(mw)), (w, curl(w)), (mw, -0.45 * tw + curl(mw)),
            (cw, b)]


BODY = body.Body(STATIONS, half)
RINGS = [body.ring_from_half(half(s), s["y"]) for s in STATIONS]
N_HALF = len(RINGS[0]) // 2


def side_name(x, base):
    return base + ("L" if x > 0 else "R")


def disc_weights(p, *_):
    """The middle rides Body; the wings flap in two stages out from the dome; the back blends into the tail."""
    x, y = abs(p[0]), p[1]
    w = {"Body": 1.0}
    if x > 0.75:
        w = W.chain(x, ["Body", side_name(p[0], "Wing"), side_name(p[0], "Wing") + "2"], [1.15, 2.15], blend=0.35)
    if y > 1.75:
        t = W.ramp(y, 1.75, 2.35)
        w = W.normalize(W.mix((w, 1.0 - t), ({"Tail1": 1.0}, t)))
    return w


def _disc_part(i, j, pts):
    if j == -1:
        return "back"
    kind, k = body.ring_edge(j, N_HALF)
    if kind == "top":
        return "back"
    if kind == "bottom":
        return "belly"
    return "back" if k <= 2 else "belly"


def _disc(mb):
    # No back cap: the disc's last ring is inside the tail's root.
    geo.loft(mb, RINGS, disc_weights, _disc_part, caps=(True, False), name="disc")


def facets(top=True):
    """The disc's top (or underside) quads: (ring gap i, edge j, corner points)."""
    out = []
    n = len(RINGS[0])
    for i in range(len(RINGS) - 1):
        for j in range(n):
            pts = [RINGS[i][j], RINGS[i][(j + 1) % n], RINGS[i + 1][(j + 1) % n], RINGS[i + 1][j]]
            if (_disc_part(i, j, pts) == "back") == top:
                out.append((i, j, pts))
    return out


# ---------------------------------------------------------------- flat pieces laid on the skin


def decal(mb, center, u, v, n, pts2, part, weights, lift=0.008):
    """A flat polygon lying `lift` off the skin (no walls, no back): spots, pupils, slits, the smile."""
    c = geo.add(center, geo.mul(n, lift))
    vs = [mb.vert(p, weights) for p in K.polygon(c, u, v, pts2)]
    mb.face(vs, part, outward=n, prism="decal")


def frame(n, along):
    """Axes on a face with normal n: u along `along` (projected), v = n x u."""
    u = geo.norm(geo.sub(along, geo.mul(n, geo.dot(along, n))))
    return u, geo.cross(n, u)


def top_z(x, y):
    h = half(BODY.params_at(y))[:4]
    ax = abs(x)
    if ax <= h[0][0]:
        return h[0][1]
    for (x0, z0), (x1, z1) in zip(h, h[1:]):
        if ax <= x1:
            return z0 + (z1 - z0) * (ax - x0) / max(1e-6, x1 - x0)
    return h[-1][1]


def under_z(x, y):
    h = half(BODY.params_at(y))
    pts = [h[5], h[4], h[3]]
    ax = abs(x)
    if ax <= pts[0][0]:
        return pts[0][1]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        if ax <= x1:
            return z0 + (z1 - z0) * (ax - x0) / max(1e-6, x1 - x0)
    return pts[-1][1]


def surface(x, y, top=True, e=0.02):
    """A point on the top (or underside) at (x, y) and the outward normal there, taper along y included."""
    zf = top_z if top else under_z
    dzx = (zf(x + e, y) - zf(x - e, y)) / (2 * e)
    dzy = (zf(x, y + e) - zf(x, y - e)) / (2 * e)
    n = geo.norm((-dzx, -dzy, 1.0)) if top else geo.norm((dzx, dzy, -1.0))
    return (x, y, zf(x, y)), n


# ---------------------------------------------------------------- face on top

EYE_X, EYE_Y = 0.50, -1.60
EYE_R = 0.205        # the white's half size, on top of its turret
TURRET_H = 0.13      # how far the eye stands off the skin
LOOK = (-0.16, -0.12)  # a shy glance aside (to its right) and down toward its snout
LID_TILT = 16.0        # degrees: the lid's edge drops toward the outer corner
BODY_W = {"Body": 1.0}


def octagon(r, rx=None):
    return K.rounded(rx if rx is not None else r, r, r * 0.42, sides=8)


def _eye(mb, s):
    p, n = surface(EYE_X * s, EYE_Y)
    out = geo.norm((0.40 * s, -0.34, 1.0))
    # The eye's frame: v points toward the tail, the way "up" reads from the hero's camera ahead and above.
    v = geo.norm(geo.sub((0.0, 1.0, 0.25), geo.mul(out, geo.dot((0.0, 1.0, 0.25), out))))
    u = geo.cross(v, out)
    base_c = geo.sub(p, geo.mul(out, 0.05))
    top_c = geo.add(p, geo.mul(out, TURRET_H))
    base = K.polygon(base_c, u, v, octagon(EYE_R * 1.30))
    top = K.polygon(top_c, u, v, octagon(EYE_R))
    bi = [mb.vert(q, BODY_W) for q in base]
    ti = [mb.vert(q, BODY_W) for q in top]
    m = len(base)
    for k in range(m):
        j = (k + 1) % m
        mb.face([bi[k], bi[j], ti[j], ti[k]], "turret", inside=geo.add(p, geo.mul(out, -0.2)), prism="turret")
    mb.face(ti, "eye_white", outward=out, prism="turret")
    # Iris, pupil and glints: flat layers on the white, sliding together for the gaze.
    lx, ly = LOOK
    ic = geo.add(top_c, geo.add(geo.mul(u, lx * EYE_R), geo.mul(v, ly * EYE_R)))
    decal(mb, ic, u, v, out, octagon(EYE_R * 0.70), "eye_iris", BODY_W, lift=0.004)
    decal(mb, ic, u, v, out, octagon(EYE_R * 0.47), "eye_pupil", BODY_W, lift=0.008)
    for hx, hy, hs in ((0.24, 0.26, 0.13), (-0.20, -0.24, 0.07)):
        hc = geo.add(ic, geo.add(geo.mul(u, hx * EYE_R), geo.mul(v, hy * EYE_R)))
        hh = hs * EYE_R
        decal(mb, hc, u, v, out, [(hh, hh), (-hh, hh), (-hh, -hh), (hh, -hh)], "eye_hi", BODY_W, lift=0.012)
    # A soft upper lid over the back of the eye (its top, as the hero sees it), its edge dropping toward
    # the outer corner: worried and shy. The dark lash along it does a brow's work.
    fr = dict(u=u, v=v, o=out, center=top_c, size=EYE_R)
    _lid(mb, fr, cover=0.30, tilt=-LID_TILT * s)
    return top_c, out, u, v


def _lid(mb, fr, cover, tilt):
    u, v, o = fr["u"], fr["v"], fr["o"]
    size = fr["size"] * 1.02
    outline = octagon(size)
    t = math.tan(math.radians(tilt))
    edge = (1.0 - 2.0 * cover) * size
    pts2 = K._clip(outline, t, 1.0, edge)
    if len(pts2) < 3:
        return
    decal(mb, fr["center"], u, v, o, pts2, "lid", BODY_W, lift=0.016)
    ends = [q for q in pts2 if abs(t * q[0] + q[1] - edge) < 1e-6]
    if len(ends) >= 2:
        (x0, y0), (x1, y1) = ends[0], ends[-1]
        ang = math.atan2(y1 - y0, x1 - x0)
        hl = 0.065 * size
        half_len = 0.5 * math.hypot(x1 - x0, y1 - y0) * 0.98
        xc, yc = 0.5 * (x0 + x1) - math.sin(ang) * hl, 0.5 * (y0 + y1) + math.cos(ang) * hl
        lu = geo.add(geo.mul(u, math.cos(ang)), geo.mul(v, math.sin(ang)))
        lv = geo.cross(o, lu)
        lc = geo.add(fr["center"], geo.add(geo.mul(u, xc), geo.mul(v, yc)))
        decal(mb, lc, lu, lv, o, [(half_len, hl), (-half_len, hl), (-half_len, -hl), (half_len, -hl)], "lash",
              BODY_W, lift=0.020)


SPIRACLE = (0.60, -1.04)


def _spiracle(mb, s):
    """The spiracle: a dark opening just behind the eye, under a little lip of skin along its front."""
    x, y = SPIRACLE[0] * s, SPIRACLE[1]
    p, n = surface(x, y)
    u, v = frame(n, (0.18 * s, 1.0, 0.0))      # u runs back along the opening, a little outward
    decal(mb, p, u, v, n, [(0.17, 0.0), (0.10, 0.085), (-0.12, 0.085), (-0.17, 0.0), (-0.12, -0.085),
                           (0.10, -0.085)], "spiracle", BODY_W, lift=0.006)
    # the lip: a low skin flap along the front edge, so the dark reads as a hole
    lip = K.polygon(geo.add(p, geo.mul(u, -0.17)), u, v, [(0.0, -0.10), (0.07, -0.08), (0.07, 0.08), (0.0, 0.10)])
    K.plate(mb, [geo.sub(q, geo.mul(n, 0.02)) for q in lip], n, 0.055, BODY_W, "turret", name="lip")


def _face_top(mb):
    for s in (1, -1):
        _eye(mb, s)
        _spiracle(mb, s)


# ---------------------------------------------------------------- blue spots


def _rand(i, j, salt):
    """A fixed pseudo-random number in [0, 1) per (i, j, salt). Not hash(): Python salts that per process."""
    v = math.sin(i * 12.9898 + j * 78.233 + salt * 37.719) * 43758.5453
    return v - math.floor(v)


SPOT_CHANCE = 0.85


def _spots(mb):
    """Electric-blue spots, each a flat hexagon inside one plate of the back."""
    for i, j, pts in facets(top=True):
        c = geo.centroid(pts)
        if abs(c[0]) < 1.15 and c[1] < -0.62:
            continue  # leave the face (eyes, spiracles) clear
        if (i + j) % 2 and _rand(i, j, 1) > 0.15:
            continue  # every other plate, checkerwise, so the spots spread evenly (a scatter clumped)
        if _rand(i, j, 6) > SPOT_CHANCE:
            continue
        n = geo.newell(pts)
        if n[2] < 0:
            n = geo.mul(n, -1.0)
        # how far the plate reaches from its centre: keep the spot well inside
        reach = min(geo.length(geo.sub(q, c)) for q in pts)
        r = min(0.10 + 0.08 * _rand(i, j, 2), 0.45 * reach)
        if r < 0.07:
            continue
        jit = geo.mul(geo.sub(pts[int(_rand(i, j, 3) * 4) % 4], c), 0.25 * _rand(i, j, 4))
        u, v = frame(n, (math.cos(_rand(i, j, 5) * 3.0), math.sin(_rand(i, j, 5) * 3.0), 0.0))
        w = disc_weights(c)
        decal(mb, geo.add(c, jit), u, v, n, K.rounded(r, r * 0.88, r * 0.5, sides=6), "spot", w, lift=0.008)


# ---------------------------------------------------------------- the face underneath

# On the underside, "up" on the face is toward the snout (-Y): the nostrils sit above the smile.
FACE_U = (1.0, 0.0, 0.0)


def _under_decal(mb, x, y, pts2, part, lift=0.008, turn=0.0):
    p, n = surface(x, y, top=False)
    u, v = frame(n, (math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0.0))
    if geo.dot(v, (0.0, -1.0, 0.0)) < 0:
        v = geo.mul(v, -1.0)
        u = geo.mul(u, -1.0)
    decal(mb, p, u, v, n, pts2, part, BODY_W, lift=lift)


def _face_under(mb):
    for s in (1, -1):
        # the nostrils: dark ovals with a catchlight each, so they read as eyes
        _under_decal(mb, 0.27 * s, -2.02, K.rounded(0.10, 0.13, 0.05, sides=6), "nostril")
        _under_decal(mb, 0.30 * s, -2.07, [(0.03, 0.03), (-0.03, 0.03), (-0.03, -0.03), (0.03, -0.03)], "glint",
                     lift=0.014)
        # a little blush by each corner of the smile
        _under_decal(mb, 0.66 * s, -1.80, [(0.08, 0.045), (-0.08, 0.045), (-0.08, -0.045), (0.08, -0.045)],
                     "blush")
        # five gill slits a side, in a gentle arc behind the mouth
        for k in range(5):
            y = -1.34 + 0.25 * k
            x = (0.70 + 0.05 * k - 0.012 * (k - 2) ** 2) * s
            _under_decal(mb, x, y, [(0.12, 0.022), (-0.12, 0.022), (-0.12, -0.022), (0.12, -0.022)], "gill",
                         turn=(8.0 * (k - 2)) * s)
    # The smile: a band curving up at its corners (toward the snout).
    xs = [-0.46, -0.32, -0.16, 0.0, 0.16, 0.32, 0.46]
    curve = [(x, -0.20 + 0.75 * x * x) for x in xs]
    th = 0.045
    outline = [(x, y + th * (1.25 if abs(x) > 0.4 else 1.0)) for x, y in curve] + \
              [(x, y - th) for x, y in reversed(curve)]
    _under_decal(mb, 0.0, -1.42, outline, "mouth")


# ---------------------------------------------------------------- tail, barb and pelvic fins

TAIL = [(0.00, 1.95, 0.05), (0.02, 2.65, 0.07), (0.06, 3.45, 0.09), (0.10, 4.35, 0.10), (0.10, 5.25, 0.11),
        (0.05, 6.15, 0.12), (-0.05, 7.05, 0.13), (-0.18, 7.95, 0.14), (-0.30, 8.75, 0.16), (-0.40, 9.40, 0.19)]
TAIL_R = [0.30, 0.22, 0.165, 0.13, 0.105, 0.088, 0.072, 0.056, 0.040, 0.016]
TAIL_PARTS = ["tail", "tail", "tail", "tail", "band_dark", "band_white", "band_dark", "band_white", "band_dark"]


def tail_weights(p, *_):
    return W.chain(p[1], ["Body", "Tail1", "Tail2", "Tail3"], [2.30, 4.70, 7.00], blend=0.45)


BARB_BASE = (0.03, 2.92, 0.20)
BARB_LEN = 1.45
BARB_RISE = 18.0  # degrees off the tail


def _tail(mb):
    K.tube(mb, TAIL, TAIL_R, tail_weights, "tail", sides=4, ref=(1.0, 0.0, 0.0), phase=0.0, flat=0.72,
           caps=(False, True), part_fn=lambda i: TAIL_PARTS[i], name="tail")
    # The barb: a long serrated spine on top of the tail, lifted a little off it, front and back faces.
    right = [(0.075, 0.00), (0.150, 0.15), (0.096, 0.40), (0.132, 0.45), (0.072, 0.71), (0.102, 0.76),
             (0.040, 1.04)]
    outline = right + [(0.0, BARB_LEN)] + [(-x, y) for x, y in reversed(right)]
    rise = math.radians(BARB_RISE)
    along = (0.0, math.cos(rise), math.sin(rise))
    n = (0.0, -math.sin(rise), math.cos(rise))
    pts = [geo.add(BARB_BASE, geo.add(geo.mul((1.0, 0.0, 0.0), x), geo.mul(along, y))) for x, y in outline]
    K.plate(mb, pts, n, 0.03, {"Sting": 1.0}, "barb", back=True, skip=range(len(pts)), name="barb")


def _pelvics(mb):
    """Small rounded pelvic fins either side of the tail's root, pale underneath."""
    for s in (1, -1):
        a = [(0.28 * s, 1.85, -0.05), (0.22 * s, 2.30, -0.02), (0.16 * s, 2.66, 0.00)]
        b = [(0.62 * s, 2.06, -0.07), (0.68 * s, 2.42, -0.06), (0.40 * s, 2.80, -0.03)]
        K.sheet(mb, a, b, disc_weights, "back", two_sided=False, name="pelvic")
        drop = (0.0, 0.0, -0.012)
        K.sheet(mb, [geo.add(q, drop) for q in b], [geo.add(q, drop) for q in a], disc_weights, "belly",
                two_sided=False, name="pelvic")


def _fix_pelvic_winding(mb, first):
    """K.sheet faces each quad along its own winding; make the top face up and the underside down."""
    for fi in range(first, len(mb.faces)):
        pts = [mb.verts[k] for k in mb.faces[fi]]
        nz = geo.newell(pts)[2]
        want_up = mb.parts[fi] == "back"
        if (nz > 0) != want_up:
            mb.faces[fi] = tuple(reversed(mb.faces[fi]))


def build(mb):
    _disc(mb)
    _face_top(mb)
    _spots(mb)
    _face_under(mb)
    _tail(mb)
    first = len(mb.faces)
    _pelvics(mb)
    _fix_pelvic_winding(mb, first)


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -0.8, 0)),
    dict(name="Body", head=(0, 0.0, 0.05), tail=(0, -2.6, 0.05), parent="Root"),
    dict(name="WingL", head=(1.15, -0.42, 0.04), tail=(2.15, -0.42, 0.04), parent="Body"),
    dict(name="WingL2", head=(2.15, -0.42, 0.04), tail=(3.0, -0.42, 0.10), parent="WingL"),
    dict(name="WingR", head=(-1.15, -0.42, 0.04), tail=(-2.15, -0.42, 0.04), parent="Body"),
    dict(name="WingR2", head=(-2.15, -0.42, 0.04), tail=(-3.0, -0.42, 0.10), parent="WingR"),
    dict(name="Tail1", head=(0, 2.30, 0.07), tail=(0, 4.70, 0.10), parent="Body"),
    dict(name="Tail2", head=(0, 4.70, 0.10), tail=(0, 7.00, 0.13), parent="Tail1"),
    dict(name="Tail3", head=(0, 7.00, 0.13), tail=(-0.4, 9.40, 0.19), parent="Tail2"),
    dict(name="Sting", head=BARB_BASE, tail=(0.03, 2.92 + BARB_LEN * math.cos(math.radians(BARB_RISE)),
                                             0.20 + BARB_LEN * math.sin(math.radians(BARB_RISE))), parent="Tail1"),
]


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


def wings(flap=0.0, tip=0.0):
    """The whole wing up (flap > 0) or down, and the outer half curled up (tip > 0) on top of it."""
    return {"WingL": (0, -flap, 0), "WingL2": (0, -tip, 0), "WingR": (0, flap, 0), "WingR2": (0, tip, 0)}


def whip(deg):
    """The tail in an S, swinging toward +X (deg < 0) or -X at its root."""
    return {"Tail1": (0, 0, deg * 0.45), "Tail2": (0, 0, -deg * 0.9), "Tail3": (0, 0, deg * 0.8)}


def sting(deg=1.0):
    """Stepped on: the tail whips up and over the back like a scorpion's, the barb raised, pointing forward."""
    return {"Tail1": (38 * deg, 0, 0), "Tail2": (62 * deg, 0, 0), "Tail3": (48 * deg, 0, 0),
            "Sting": (22 * deg, 0, 0)}


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=24.0, height=6.0, target=(0, 2.5, 0), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=17.0, height=6.5, target=(0, 2.4, 0))
GLIDE = wings(6, 20)
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 30)}),
    ("GLIDE, TIPS CURLED", pose({"Root": (0, 0, 30)}, wings(8, 26))),
    ("FLAP DOWN", pose({"Root": (0, 0, 30)}, wings(-16, -10))),
    ("BANKED TURN", pose({"Root": (0, -28, 30)}, wings(4, 14), whip(-14)),
     {"camera": dict(distance=15.0, height=10.0), "focus": (0, 2.0, 0.2)}),
    ("STING (STEPPED ON)", pose({"Root": (0, 0, -70)}, wings(-4, 10), sting()),
     {"camera": dict(distance=15.0, height=3.0), "focus": (0, 1.5, 0.6)}),
    ("STARTLED", pose({"Root": (-8, 0, 30)}, wings(22, 30), whip(24)),
     {"camera": dict(distance=16.0, height=10.0), "focus": (0, 2.0, 0.2)}),
]
DETAILS = [
    dict(label="TOP", pose={}, focus=(0, 3.4, 0.0), camera=dict(distance=0.6, height=24.0)),
    dict(label="HEAD-ON", pose=GLIDE, focus=(0, -1.0, 0.15), camera=dict(distance=10.0, height=2.6)),
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 3.4, 0.0), camera=dict(distance=17.0, height=0.9)),
    dict(label="EYES AND SPIRACLES", pose={"Root": (0, 0, 22)}, focus=(0, -1.4, 0.3),
         camera=dict(distance=3.0, height=2.4)),
    dict(label="BARB", pose={"Root": (0, 0, -58)}, focus=(0, 3.5, 0.3), camera=dict(distance=2.8, height=1.4)),
    dict(label="UNDERSIDE: THE SMILE", pose={"Root": (0, 180, 180)}, focus=(0, -1.4, 0.0),
         camera=dict(distance=0.5, height=8.0)),
    dict(label="OVERHEAD, FROM BELOW", pose=pose({"Root": (-10, 0, 20)}, GLIDE), focus=(0, 0.6, 0.0),
         camera=dict(distance=12.0, height=-6.5)),
    dict(label="STING, FROM ABOVE", pose=pose({"Root": (0, 0, 40)}, sting()), focus=(0, 0.6, 0.6),
         camera=dict(distance=10.0, height=8.0)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 3.4, 0.0),
         camera=dict(distance=19.0, height=0.3)),
]
# The hero: from above and ahead, three-quarters, gliding with the wingtips curled and the tail in an S.
HERO = dict(pose=pose({"Root": (8, -16, 20)}, wings(10, 32), whip(-16)), focus=(0, 1.0, 0.1),
            camera=dict(distance=12.5, height=6.8), phone_px=(96, 48))
# The variants from higher still, so the tinted back fills the frame.
VARIANTS_POSE = dict(pose=pose({"Root": (0, -6, 34)}, wings(5, 16), whip(-10)), focus=(0, 2.1, 0.1),
                     camera=dict(distance=10.0, height=15.5))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'ray', 'radials': 8, 'view': {'turn': (52, 0, 28), 'back': (52, 0, -60), 'height': 0.3}}
