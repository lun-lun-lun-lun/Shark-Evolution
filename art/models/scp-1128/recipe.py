"""SCP-1128, "Aquatic Horror": a stalker boss at the C tier, in the advanced stud style.

The article (https://scp-wiki.wikidot.com/scp-1128, "SCP-1128 - Aquatic Horror", by MrCobalt per the wiki's
citation box; CC BY-SA 3.0) never describes the creature: a written description is kept under lock, because
reading, hearing or seeing one is what spreads it. Anyone who has one perceives a "massive aquatic predator",
and if they go fully under water, at any depth, they vanish into a "vast ocean" where it pursues them. The look
is ours. It takes the qualities the fan community reads in it, from three reference pictures the user supplied
(fan art, used for qualities only, never traced): a colossal shark-whale predator in grey-blue, a living reef and
a ship's graveyard riding on its back, tall spines, a gape far too big for it, and tiny, dead white eyes.

The design (remake, 2026-10-31; the user on v3: "they just look weird and not scary either"):
- Archetype: The Pursuer (dread). It never hurries and never stops. Nothing in the face to read: two pairs of
  tiny, beady eyes, white and pupil-less, glowing faintly in dark sockets, set high on a head that is mostly
  mouth. No brows, no lids: the eyes never close.
- Signature: the gape. The lower jaw drops into a red cavern far too big for the body, a trough rimmed with
  crooked, jagged teeth in rows. It hangs open at rest, and the whole head lifts when it bites.
- Wrongness and scale: a reef grows on its living back (corals in many colours, kelp, anemones, sea fans), and
  a swallowed ship rides in it: two broken masts with tattered sails and a crow's nest, spars and planks.
  Tall spines rise from a hump behind the reef, webbed with torn skin.
- Shape: a heavy head over a quarter of its length on a deep body that rises into the hump, then tapers to a
  spined tail stock and a torn tail. Big, torn pectoral fins. Pushed: the gape, the hump and spines, the reef.
  Toned down: the eyes (tiny on purpose), the small fins.
- Colours: grey-blue over a pale belly; a red mouth (flesh, not blood: no gore for 8-15); bone-white teeth and
  spine tips; the reef's pinks, oranges, purples, yellows and greens; brown wood and dirty canvas.
- Surfaces (MATERIALS): damp skin, wet mouth, glossy teeth, rough coral and sponge, wood, canvas sails.

Size: about 750 studs from the snout to the tail's tip, drawn on the template's scale and built S times it.
Macro studs K = 6.4 (the overnight brief), one shared stud tile 54 studs wide. Axes: it faces -Y, +Z is up,
its left is +X. 1 unit = 1 stud once built.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import h_scp as H  # noqa: E402
from studkit import geo, paint, standin  # noqa: E402
from studkit import weights as W  # noqa: E402
from studkit.shark import Shark, curved_fin, fin_bone, mirror, pose, station  # noqa: E402

NAME = "scp-1128"
OBJECT_NAME = "SCP1128"
PERSONALITY = ("The Pursuer (dread): it never hurries and never stops; tiny, dead white eyes with no pupils and no "
               "lids, a jaw that drops into a red cavern rimmed with crooked teeth, a reef and a swallowed ship "
               "riding on its back")
CLASS = "boss"
TEXTURE_SIZE = 1024
SEED = 1128
S = 87.0  # drawn on the template's scale, built 87 times bigger: about 754 studs from the snout to the tail's tip
K = 6.4  # macro studs: see the overnight brief
TILE = (18.0) * 3  # one shared tile 3 times as wide (retopo, 2026-10-31): studs keep their size, plates are cut less
CUT = TILE

PALETTE = {
    "back": (54, 66, 90),         # grey-blue, dark against the water
    "belly": (180, 188, 198),     # pale
    "fin_tip": (40, 50, 70),      # torn edges, darker
    "spine": (54, 66, 90),
    "spine_tip": (226, 220, 200), # bone-white points
    "web": (46, 56, 78),          # torn skin between the spines
    "scar": (146, 158, 180),      # old scars, healed pale
    "mouth": (138, 22, 34),       # a red mouth: flesh, not blood
    "tongue": (164, 36, 48),
    "bag": (30, 4, 10),
    "throat": (72, 10, 18),       # the throat darkens as it goes down
    "throat_ridge": (96, 16, 26),
    "gum": (112, 20, 32),
    "tooth": (238, 232, 212),
    "tooth_side": (194, 186, 164),
    "socket": (20, 22, 32),       # dark sockets round tiny eyes
    "eye_white": (198, 210, 216), # dead, milky white, no pupil
    "eye_core": (244, 250, 252),
    "gill_slit": (34, 40, 56),
    # the reef
    "coral_pink": (238, 112, 146),
    "coral_orange": (246, 146, 58),
    "coral_purple": (150, 94, 206),
    "coral_yellow": (240, 204, 72),
    "coral_red": (214, 62, 62),
    "coral_teal": (56, 182, 168),
    "brain": (198, 170, 112),
    "brain_green": (128, 158, 84),
    "sponge": (124, 76, 168),
    "sponge_hole": (38, 22, 48),
    "anemone": (246, 150, 180),
    "tentacle": (255, 214, 228),
    "kelp": (104, 132, 52),
    "crust": (120, 94, 104),      # reef rock grown over the skin
    "barnacle": (206, 198, 178),
    "barnacle_hole": (52, 46, 44),
    # the wreck
    "wood": (124, 86, 52),
    "wood_dark": (86, 58, 38),
    "sail": (212, 200, 172),      # dirty canvas
    "rope": (66, 56, 44),
}
PALETTE_PARTS = [p for p in PALETTE if p not in ("back", "belly", "crust")]
STUD_TILES = dict(size=TILE, parts=["back", "belly", "crust"], variants=1, seed=SEED, ngons=True)
GLOW_PARTS = ["eye_white", "eye_core"]
GLOW_STRENGTH = 0.5
_DAMP = (0.0, 0.5)  # damp rather than glistening: wet (0.35) threw white sheens across big bodies
_ROUGH = (0.0, 0.85)
MATERIALS = {"back": _DAMP, "belly": _DAMP, "fin_tip": _DAMP, "spine": _DAMP, "web": _DAMP, "scar": _DAMP,
             "spine_tip": "shell",
             "mouth": (0.0, 0.42), "tongue": (0.0, 0.42), "gum": (0.0, 0.42), "bag": _ROUGH,
             "throat": (0.0, 0.45), "throat_ridge": (0.0, 0.45),
             "tooth": "gloss", "tooth_side": "gloss", "socket": _ROUGH, "eye_white": (0.0, 0.55),
             "eye_core": (0.0, 0.55), "gill_slit": _ROUGH,
             "coral_pink": _ROUGH, "coral_orange": _ROUGH, "coral_purple": _ROUGH, "coral_yellow": _ROUGH,
             "coral_red": _ROUGH, "coral_teal": _ROUGH, "brain": _ROUGH, "brain_green": _ROUGH, "sponge": _ROUGH,
             "sponge_hole": _ROUGH, "anemone": (0.0, 0.5), "tentacle": (0.0, 0.5), "kelp": (0.0, 0.6),
             "crust": "stone", "barnacle": "stone",
             "barnacle_hole": "stone", "wood": "wood", "wood_dark": "wood", "sail": "fabric", "rope": "fabric"}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = paint.scale_stamps({
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=(0.5, 0.8)),
    "belly": dict(field=dict(_FIELD, fill=(0.3, 0.8), chance=1.0), alpha=(0.3, 0.55)),
    "crust": dict(field=dict(_FIELD, fill=(0.6, 1.0), drop=0.3, chance=1.0), alpha=(0.6, 0.9)),
}, K)
SHADE = paint.scale_shade(K)

# ---------------------------------------------------------------- shape (drawn units, S studs each)

# (y, half width, top, bottom): a heavy head a quarter of its length, mostly mouth; heavy shoulders rising into
# a hump behind the reef, where the spines stand; a long taper to a slim tail stock.
STATIONS = [
    station(-4.05, 0.34, 0.22, -0.26),   # a blunt, broad snout
    station(-3.92, 0.66, 0.46, -0.48),
    station(-3.76, 0.90, 0.66, -0.66),   # front of the mouth
    station(-3.40, 1.08, 0.86, -0.88),
    station(-3.00, 1.22, 1.00, -1.04),
    station(-2.55, 1.32, 1.12, -1.14),
    station(-2.10, 1.38, 1.24, -1.20),
    station(-1.80, 1.42, 1.34, -1.22),   # the mouth's corner, far back
    station(-1.30, 1.44, 1.50, -1.20),   # the hump rising
    station(-0.70, 1.40, 1.60, -1.14),   # the hump's crown, where the spines stand
    station(0.00, 1.26, 1.48, -1.02),
    station(0.70, 1.04, 1.20, -0.82),
    station(1.35, 0.80, 0.92, -0.58),
    station(1.95, 0.56, 0.64, -0.36),
    station(2.45, 0.38, 0.44, -0.20),
    station(2.85, 0.26, 0.32, -0.08),
    station(3.15, 0.17, 0.26, 0.00),
    station(3.32, 0.09, 0.22, 0.06),
    station(3.44, 0.03, 0.18, 0.10),
]
MOUTH = [(-3.76, -0.12), (-3.40, -0.24), (-3.00, -0.33), (-2.55, -0.40), (-2.10, -0.44), (-1.80, -0.46),
         (-1.62, -0.46)]
# The colour line: below the mouth along the head, so the upper jaw is grey-blue to the lip over a pale lower jaw
# (a pale band above the teeth read as a great white's), then the usual wave down the body.
BELLY = [(-4.1, -0.45), (-1.80, -0.45), (-1.25, -0.30), (-0.45, -0.10), (0.60, -0.30), (1.80, -0.16), (3.40, -0.24)]
EYE = (-2.95, 0.30, 0.075)  # the front pair (y, z, half size); a smaller pair sits behind and above
SHARK = Shark(STATIONS, MOUTH, corner=-1.80, eye=EYE, joints=[-1.56, -0.40, 0.55, 1.35, 2.05, 2.65],
              tail_end=3.40, scale=S, tile=CUT, arch=0.35, chin=0.78, nose=0.55, front_round=0.40, gape=85.0,
              rest_gape=14.0, sparkle=0, belly=BELLY)
BODY = SHARK.body
REEF = (-3.48, -0.95)  # where the reef grows along the back

# A lower jaw that opens into a cavern: its floor sinks into a trough below the lips, so the open jaw reads as a
# bowl rimmed with teeth, not as a tongue laid out (studkit's jaw follows the palate's arch, a dome).
_jaw_half = SHARK.jaw_half


def _trough(y):
    """The jaw's half profile with its floor sunk: deepest along the front two thirds, rising to meet the
    throat's floor at the mouth's corner (sunk there too, it left a gap into the head behind the jaw)."""
    half = _jaw_half(y)
    (x0, z0), (x1, z1), lip, flank, bottom = half
    depth = lip[1] - bottom[1]
    t = (y - SHARK.front) / (SHARK.corner - SHARK.front)
    f = 1.0 - W.smoothstep(min(1.0, max(0.0, (t - 0.55) / 0.45)))
    return [(x0, z0 - 0.52 * depth * f), (x1, z1 - 0.34 * depth * f), lip, flank, bottom]


SHARK.jaw_half = _trough


def part(kind, k, y, i, j):
    """The body's faces: grey-blue over a pale belly, and a crust of reef rock on top where the reef grows."""
    if kind == "cap":
        return "back"
    if kind == "bottom" or k >= 5:
        return "belly"
    if k == 4:
        return "back"
    if REEF[0] < y < REEF[1]:
        t = (y - REEF[0]) / (REEF[1] - REEF[0])
        if kind == "top" or k == 0 or (k == 1 and 0.3 < t < 0.7):
            return "crust"
    return "back"


def top_at(x, y):
    """The point on the body's upper surface over (x, y) and the surface's outward normal there."""
    def z_at(xx, yy):
        half = BODY.half(yy)
        ax = abs(xx)
        for (x1, z1), (x2, z2) in zip(half, half[1:]):
            if x2 > x1 and x1 - 1e-9 <= ax <= x2 + 1e-9:
                return z1 + (z2 - z1) * (ax - x1) / (x2 - x1)
            if x2 <= x1:
                break
        return half[0][1]

    z = z_at(x, y)
    e = 0.01
    dzdx = (z_at(x + e, y) - z_at(x - e, y)) / (2 * e)
    dzdy = (z_at(x, y + e) - z_at(x, y - e)) / (2 * e)
    return (x, y, z), geo.norm((-dzdx, -dzdy, 1.0))


def side_at(y, f, inset=0.03, s=1):
    """A point on a flank at y, f of the way from the body's middle up to its top (f > 0) or down (f < 0)."""
    p = BODY.params_at(y)
    z = p["zc"] + f * p["h"]
    return (s * (BODY.surface_x(y, z) - inset), y, z)


def W_(p):
    return SHARK.weights(p)


# ---------------------------------------------------------------- small pieces (recipe-local primitives)

def _axes(n, ref=(0.0, 1.0, 0.0)):
    a = geo.sub(ref, geo.mul(n, geo.dot(ref, n)))
    if geo.length(a) < 1e-4:
        a = geo.sub((1.0, 0.0, 0.0), geo.mul(n, n[0]))
    a = geo.norm(a)
    return a, geo.cross(n, a)


def _ring(c, u, v, r, sides, phase=0.0, squash=1.0):
    return [geo.add(c, geo.add(geo.mul(u, r * math.cos(phase + 2 * math.pi * k / sides)),
                               geo.mul(v, r * squash * math.sin(phase + 2 * math.pi * k / sides))))
            for k in range(sides)]


def cone(mb, base, tip, r, weights, part, sides=5, tip_part=None, split=0.7, phase=0.0, sink=0.0):
    """A spike from base to tip, r at the base: one cone, or with tip_part a frustum to `split` of the way and
    a cone in tip_part beyond. sink pushes the base back past `base` along the axis, into the skin."""
    d = geo.norm(geo.sub(tip, base))
    b = geo.sub(base, geo.mul(d, sink))
    u, v = _axes(d, (0.0, 0.0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.0, 0.0))
    w = weights if callable(weights) else (lambda q: weights)
    ring0 = _ring(b, u, v, r, sides, phase)
    i0 = [mb.vert(q, w(q)) for q in ring0]
    inside = geo.lerp(b, tip, 0.3)
    if tip_part:
        m = geo.lerp(b, tip, split)
        ring1 = _ring(m, u, v, r * (1.0 - split) * 1.1, sides, phase)
        i1 = [mb.vert(q, w(q)) for q in ring1]
        for k in range(sides):
            j = (k + 1) % sides
            mb.face([i0[k], i0[j], i1[j], i1[k]], part, inside=inside, prism="cone")
        top, ring_ids, top_part = tip, i1, tip_part
    else:
        top, ring_ids, top_part = tip, i0, part
    it = mb.vert(top, w(top))
    for k in range(sides):
        j = (k + 1) % sides
        mb.face([ring_ids[k], ring_ids[j], it], top_part, inside=inside, prism="cone")


def frustum(mb, p, n, r0, r1, h, weights, part, top_part=None, sides=6, sink=0.0, squash=1.0, lean=(0.0, 0.0),
            spin=0.0, top=True):
    """A frustum standing on the skin at p (normal n), base radius r0 sunk `sink`, top radius r1 at height h,
    its top leaning by lean (shares of h); the base is left open inside the skin. Returns the top's centre."""
    u, v = _axes(n)
    c, s = math.cos(spin), math.sin(spin)
    u, v = geo.add(geo.mul(u, c), geo.mul(v, s)), geo.sub(geo.mul(v, c), geo.mul(u, s))
    w = weights if callable(weights) else (lambda q: weights)
    b0 = geo.sub(p, geo.mul(n, sink))
    b1 = geo.add(geo.add(p, geo.mul(n, h)), geo.add(geo.mul(u, lean[0] * h), geo.mul(v, lean[1] * h)))
    i0 = [mb.vert(q, w(q)) for q in _ring(b0, u, v, r0, sides, 0.3, squash)]
    i1 = [mb.vert(q, w(q)) for q in _ring(b1, u, v, r1, sides, 0.3, squash)]
    inside = geo.lerp(b0, b1, 0.5)
    for k in range(sides):
        j = (k + 1) % sides
        mb.face([i0[k], i0[j], i1[j], i1[k]], part, inside=inside, prism="frustum")
    if top and r1 > 1e-6:
        mb.face(i1, top_part or part, inside=inside, prism="frustum")
    return b1


def sheet2(mb, rows, weights, part):
    """A two-sided sheet through rows of points: sails, sea fans, kelp, the web between the spines."""
    w = weights if callable(weights) else (lambda q: weights)
    H.sheet(mb, rows, w, part, two_sided=True, name="sheet")


def plate(mb, outline, normal, depth, weights, part, **meta):
    """A flat plate standing `depth` along normal from a planar outline (its back, set into what's under it):
    a front face and walls, no back."""
    n = geo.norm(normal)
    w = weights if callable(weights) else (lambda q: weights)
    ccw = geo.dot(geo.newell(outline), n) > 0
    front = [geo.add(p, geo.mul(n, depth)) for p in outline]
    bi = [mb.vert(p, w(p)) for p in outline]
    fi = [mb.vert(p, w(p)) for p in front]
    m = len(outline)
    for k in range(m):
        j = (k + 1) % m
        e = geo.sub(outline[j], outline[k])
        out = geo.cross(e, n) if ccw else geo.cross(n, e)
        mb.face([bi[k], bi[j], fi[j], fi[k]], part, outward=out, prism="plate", **meta)
    mb.face(fi, part, outward=n, prism="plate", **meta)


# ---------------------------------------------------------------- the face: tiny, dead eyes

EYES = [(-2.95, 0.30, 0.075, 8), (-2.62, 0.56, 0.055, 6)]  # (y, z, half size, sides): two pairs


def _eye_frame(y, z, s):
    """The eye's centre on the skin and its frame: it faces straight out of the head, so its flat plates lie on
    the skin (turned forward, their back edges sank into it)."""
    p, n = BODY.surface_frame(y, z, side=s)
    up = geo.norm(geo.sub((0.0, 0.0, 1.0), geo.mul(n, n[2])))
    return p, n, geo.cross(up, n), up


def _eyes(mb):
    """Each eye a dark socket with a small white disc in it and a brighter core, flat and staring: no iris, no
    pupil, no lids. The white and the core glow faintly."""
    for y, z, size, sides in EYES:
        for s in (1, -1):
            p, o, u, v = _eye_frame(y, z, s)
            w = SHARK.jaw_mix({"Head": 1.0}, p)
            base = geo.sub(p, geo.mul(o, 0.30 * size))
            for part_name, r, d in (("socket", 1.55, 0.42), ("eye_white", 1.0, 0.52), ("eye_core", 0.52, 0.58)):
                ring = _ring(base, u, v, r * size, sides, math.pi / sides)
                plate(mb, ring, o, d * size, w, part_name, decal=True)  # (decal: drawn on top in quick previews)


# ---------------------------------------------------------------- gills: five long slits

def _gills(mb):
    for k, y in enumerate((-1.64, -1.50, -1.36, -1.22, -1.08)):
        length = 0.62 - 0.05 * k
        for s in (1, -1):
            pts = []
            for t in (-0.5, -0.17, 0.17, 0.5):
                z = 0.02 + t * length
                q, n = BODY.surface_frame(y + 0.10 * t, z, side=s)
                pts.append((q, n))
            rows = []
            for q, n in pts:
                a = geo.norm(geo.cross(n, (0.0, 0.0, 1.0)))
                lift = geo.mul(n, 0.012)
                rows.append([geo.add(geo.add(q, lift), geo.mul(a, 0.022)), geo.add(geo.sub(q, geo.mul(a, 0.022)),
                                                                                    lift)])
            ids = [[mb.vert(p, W_(p)) for p in r] for r in rows]
            for r in range(len(rows) - 1):
                quad = [ids[r][0], ids[r][1], ids[r + 1][1], ids[r + 1][0]]
                mb.face(quad, "gill_slit", outward=pts[r][1], prism="gill")


# ---------------------------------------------------------------- old scars

# (y, z) start and end of each slash on the flank: three parallel rakes behind the gills, as from something bigger
SCARS = [((-0.95, 0.75), (-0.35, -0.15)), ((-0.78, 0.80), (-0.18, -0.10)), ((-0.61, 0.82), (-0.02, -0.02)),
         ((0.55, 0.55), (0.95, -0.05))]


def _scars(mb):
    for (y0, z0), (y1, z1) in SCARS:
        for s in (1, -1):
            rows = []
            for k in range(5):
                t = k / 4
                y, z = y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
                q, n = BODY.surface_frame(y, z, side=s)
                d = geo.norm((0.0, y1 - y0, z1 - z0))
                a = geo.norm(geo.cross(n, d))
                hw = 0.028 * math.sin(math.pi * (0.12 + 0.76 * t))  # tapering at both ends
                lift = geo.mul(n, 0.012)
                rows.append(([geo.add(geo.add(q, lift), geo.mul(a, hw)), geo.sub(geo.add(q, lift), geo.mul(a, hw))],
                             n))
            ids = [[mb.vert(p, W_(p)) for p in r] for r, _n in rows]
            for r in range(len(rows) - 1):
                mb.face([ids[r][0], ids[r][1], ids[r + 1][1], ids[r + 1][0]], "scar", outward=rows[r][1],
                        prism="scar", decal=True)


# ---------------------------------------------------------------- fins, torn

def _rag(st, seed, depth=(0.3, 0.65)):
    return H.ragged(st, random.Random(seed), depth)


# The pectorals root behind the gills, past where the cheek's skin opens with the jaw (studkit weights it to
# Jaw just behind the mouth's corner, so a root there swung away from its fin in a bite).
PECTORAL = _rag(curved_fin(side_at(-1.22, -0.52), side_at(-0.30, -0.62), (2.90, 0.30, -1.95), n=9, bow=0.12,
                           hollow=-0.06, tip_chord=0.62, thick=(0.17, 0.05), arc=(0.0, 0.0, -0.12)), SEED + 1)
PELVIC = _rag(curved_fin(side_at(0.95, -0.72), side_at(1.30, -0.72), (0.86, 1.55, BODY.bottom_z(1.1) - 0.42), n=5,
                         bow=0.05, hollow=0.06, tip_chord=0.14, thick=(0.10, 0.04)), SEED + 2)
ANAL = _rag(curved_fin((0.0, 2.05, BODY.bottom_z(2.05) + 0.03), (0.0, 2.35, BODY.bottom_z(2.35) + 0.03),
                       (0.0, 2.50, BODY.bottom_z(2.2) - 0.32), n=5, bow=0.05, hollow=0.06, tip_chord=0.10,
                       thick=(0.08, 0.03)), SEED + 3)
CAUDAL_UPPER = _rag(curved_fin((0.0, 2.80, BODY.top_z(2.8) - 0.02), (0.0, 3.40, 0.18), (0.0, 4.32, 1.78), n=9,
                               bow=0.10, hollow=0.18, tip_chord=0.30, thick=(0.16, 0.04)), SEED + 4)
CAUDAL_LOWER = _rag(curved_fin((0.0, 2.90, BODY.bottom_z(2.9) + 0.02), (0.0, 3.42, 0.12), (0.0, 3.92, -1.10), n=7,
                               bow=0.10, hollow=0.16, tip_chord=0.24, thick=(0.14, 0.04)), SEED + 5)


def _fins(mb):
    t = SHARK.fin_tile
    for s in (1, -1):
        a, b = ("PectoralL", "PectoralL2") if s > 0 else ("PectoralR", "PectoralR2")

        def pec(p, sp, a=a, b=b):
            if sp < 0.15:
                return {"Chest": 1.0}
            r = W.ramp(sp, 0.45, 0.8)
            return W.mix(({a: 1.0}, 1.0 - r), ({b: 1.0}, r))

        geo.fin(mb, mirror(PECTORAL, s), pec, parts=("back", "fin_tip"), hint=(0.25 * s, 0, 1), tip_s=0.8,
                name="pectoral", tile=t, cut_edges=True, root_cap=True)
        geo.fin(mb, mirror(PELVIC, s), lambda p, sp: SHARK.weights(p), parts=("back", "fin_tip"),
                hint=(0.4 * s, 0, 1), tip_s=0.75, name="pelvic", tile=t, root_cap=True)
    geo.fin(mb, ANAL, lambda p, sp: SHARK.weights(p), parts=("back", "fin_tip"), hint=(1, 0, 0), tip_s=0.75,
            name="anal", tile=t, root_cap=True)

    def lobe(bone):
        def w(p, sp):
            if sp < 0.2:
                return {"Tail": 1.0}
            r = W.ramp(sp, 0.2, 0.6)
            return W.mix(({"Tail": 1.0}, 1.0 - r), ({bone: 1.0}, r))
        return w

    geo.fin(mb, CAUDAL_UPPER, lobe("TailUpper"), parts=("back", "fin_tip"), hint=(1, 0, 0), tip_s=0.8,
            root_cap=True, name="caudal", tile=t)
    geo.fin(mb, CAUDAL_LOWER, lobe("TailLower"), parts=("back", "fin_tip"), hint=(1, 0, 0), tip_s=0.8,
            root_cap=True, name="caudal", tile=t)


# ---------------------------------------------------------------- spines on the hump, webbed with torn skin

# (y of the base, height, rake back in degrees, lean to a side in degrees)
SPINES = [(-1.10, 1.70, 40.0, 4.0), (-0.66, 2.15, 42.0, -3.0), (-0.20, 2.00, 45.0, 3.0), (0.26, 1.62, 48.0, -4.0),
          (0.70, 1.15, 52.0, 2.0)]
TAIL_SPINES = [(1.25, 0.48, 55.0), (1.62, 0.40, 58.0), (1.98, 0.32, 60.0), (2.32, 0.24, 62.0)]


def _spine_line(y, h, rake, lean):
    p, _n = top_at(0.0, y)
    a, b = math.radians(rake), math.radians(lean)
    d = geo.norm((math.sin(b), math.sin(a), math.cos(a)))
    return geo.sub(p, (0.0, 0.0, 0.06)), geo.add(p, geo.mul(d, h))


def _spines(mb):
    lines = [_spine_line(*sp) for sp in SPINES]
    for (base, tip), (y, h, _r, _l) in zip(lines, SPINES):
        cone(mb, base, tip, 0.085 + 0.02 * h, W_, "spine", sides=6, tip_part="spine_tip", split=0.68, sink=0.05)
    # the web: torn skin between neighbouring spines, up to about half their height, notched in the middle
    rng = random.Random(SEED + 9)
    for k in range(len(lines) - 1):
        (b0, t0), (b1, t1) = lines[k], lines[k + 1]
        f0, f1 = rng.uniform(0.42, 0.55), rng.uniform(0.42, 0.55)
        p0, p1 = geo.lerp(b0, t0, f0), geo.lerp(b1, t1, f1)
        mid_b = geo.sub(top_at(0.0, 0.5 * (b0[1] + b1[1]))[0], (0.0, 0.0, 0.04))
        notch = geo.lerp(geo.lerp(p0, p1, 0.5), mid_b, rng.uniform(0.35, 0.6))
        q0 = geo.lerp(p0, notch, 0.45)
        q1 = geo.lerp(notch, p1, 0.55)
        q0 = geo.add(q0, (0.0, 0.0, 0.06))
        bottom = [b0, geo.lerp(b0, mid_b, 0.5), mid_b, geo.lerp(mid_b, b1, 0.5), b1]
        top = [p0, q0, notch, q1, p1]
        sheet2(mb, [bottom, top], W_, "web")
    # a ragged lead-in before the first spine
    b0, t0 = lines[0]
    front = geo.sub(top_at(0.0, SPINES[0][0] - 0.45)[0], (0, 0, 0.04))
    sheet2(mb, [[front, geo.lerp(front, b0, 0.5), b0],
                [front, geo.add(geo.lerp(front, b0, 0.5), (0, 0, 0.22)), geo.lerp(b0, t0, 0.4)]], W_, "web")
    for y, h, rake in TAIL_SPINES:
        base, tip = _spine_line(y, h, rake, 0.0)
        cone(mb, base, tip, 0.05 + 0.03 * h, W_, "spine", sides=5, tip_part="spine_tip", split=0.6, sink=0.03)


# ---------------------------------------------------------------- the reef

def _coral_branch(mb, p, n, size, part, rng):
    """Staghorn: a fan of tapering branches from one spot."""
    u, v = _axes(n, (rng.uniform(-1, 1), rng.uniform(-1, 1), 0.0))
    for k in range(4):
        a = 2.0 * math.pi * k / 4 + rng.uniform(-0.4, 0.4)
        tilt = rng.uniform(0.35, 0.8)
        d = geo.norm(geo.add(n, geo.mul(geo.add(geo.mul(u, math.cos(a)), geo.mul(v, math.sin(a))), tilt)))
        tip = geo.add(p, geo.mul(d, size * rng.uniform(0.7, 1.0)))
        cone(mb, p, tip, size * 0.13, W_, part, sides=4, sink=size * 0.15, phase=rng.uniform(0, 1.5))


def _brain(mb, p, n, size, part, rng):
    frustum(mb, p, n, size, size * 0.62, size * 0.55, W_, part, sides=6, sink=0.2 * size,
            squash=rng.uniform(0.75, 1.0), spin=rng.uniform(0, 3.0))


def _table(mb, p, n, size, part, rng):
    top = frustum(mb, p, n, size * 0.18, size * 0.14, size * 0.55, W_, part, sides=4, sink=0.1 * size, top=False)
    frustum(mb, geo.sub(top, geo.mul(n, 0.06 * size)), n, size * 0.85, size, size * 0.12, W_, part, sides=6,
            spin=rng.uniform(0, 3.0))


def _sponges(mb, p, n, size, rng):
    u, v = _axes(n)
    for k in range(3):
        a = 2.0 * math.pi * k / 3 + rng.uniform(-0.3, 0.3)
        q = geo.add(p, geo.mul(geo.add(geo.mul(u, math.cos(a)), geo.mul(v, math.sin(a))), size * 0.32))
        h = size * rng.uniform(0.7, 1.2)
        frustum(mb, q, n, size * 0.20, size * 0.24, h, W_, "sponge", top_part="sponge_hole", sides=5,
                sink=0.1 * size, lean=(rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2)))


def _fan(mb, p, n, size, part, rng):
    """A sea fan: a flat, two-sided fan standing across the body, so it shows from the side."""
    side = geo.norm(geo.cross(n, (0.0, 1.0, 0.0)))
    side = geo.norm(geo.add(side, (0.0, rng.uniform(-0.4, 0.4), 0.0)))
    root = geo.sub(p, geo.mul(n, 0.05 * size))
    edge = []
    for k in range(5):
        a = math.radians(-70 + 35 * k)
        r = size * rng.uniform(0.8, 1.05)
        edge.append(geo.add(p, geo.add(geo.mul(n, r * math.cos(a)), geo.mul(side, r * math.sin(a)))))
    w = W_
    for sgn in (1, -1):
        ri = mb.vert(root, w(root))
        ei = [mb.vert(q, w(q)) for q in edge]
        for k in range(len(edge) - 1):
            nn = geo.newell([root, edge[k], edge[k + 1]])
            mb.face([ri, ei[k], ei[k + 1]], part, outward=geo.mul(nn, sgn), prism="fan")


def _anemone(mb, p, n, size, rng):
    top = frustum(mb, p, n, size * 0.30, size * 0.26, size * 0.45, W_, "anemone", sides=6, sink=0.1 * size)
    u, v = _axes(n)
    for k in range(7):
        a = 2.0 * math.pi * k / 7 + rng.uniform(-0.2, 0.2)
        d = geo.norm(geo.add(n, geo.mul(geo.add(geo.mul(u, math.cos(a)), geo.mul(v, math.sin(a))), 1.1)))
        base = geo.add(top, geo.mul(geo.add(geo.mul(u, math.cos(a)), geo.mul(v, math.sin(a))), size * 0.16))
        cone(mb, base, geo.add(base, geo.mul(d, size * rng.uniform(0.5, 0.75))), size * 0.07, W_, "tentacle",
             sides=4)


def _kelp(mb, p, n, length, rng):
    """A strand of kelp rising off the reef and trailing back: a two-sided ribbon in three pieces."""
    side = geo.norm(geo.cross(n, (0.0, 1.0, 0.0)))
    sway = rng.uniform(-0.25, 0.25)
    pts = []
    for k in range(4):
        t = k / 3
        c = geo.add(p, geo.add(geo.mul(n, length * (0.75 * t)), (sway * length * t * t, length * 0.75 * t * t, 0.0)))
        hw = length * (0.07 - 0.03 * t)
        pts.append((geo.sub(c, geo.mul(side, hw)), geo.add(c, geo.mul(side, hw))))
    sheet2(mb, [[a for a, _b in pts], [b for _a, b in pts]], W_, "kelp")


def _barnacles(mb, rng):
    """Barnacles crusting the snout and the jaw's chin."""
    spots = [(0.25, -3.88), (-0.30, -3.84), (0.05, -3.97), (0.55, -3.62), (-0.62, -3.58), (0.36, -3.70)]
    for x, y in spots:
        p, n = top_at(x, y)
        r = rng.uniform(0.045, 0.07)
        frustum(mb, p, n, r, r * 0.5, r * 0.7, lambda q: SHARK.jaw_mix(SHARK.weights(q), q), "barnacle",
                top_part="barnacle_hole", sides=5, sink=0.35 * r)


MASTS = [(0.30, -1.62), (-0.42, -0.42)]  # where the masts stand (x, y), kept clear of the reef's pieces
KINDS = [("branch", 30), ("brain", 18), ("fan", 15), ("kelp", 15), ("anemone", 8), ("sponge", 7), ("table", 7)]
SIZES = {"branch": (0.36, 0.50), "brain": (0.18, 0.28), "fan": (0.40, 0.58), "anemone": (0.34, 0.44),
         "sponge": (0.32, 0.42), "table": (0.28, 0.36), "kelp": (0.80, 1.20)}


def _reef_layout():
    """Where each reef piece grows: (kind, x, y, size, colour pick), on a jittered grid over the head and
    shoulders, fixed by the seed."""
    rng = random.Random(SEED + 21)
    total = sum(w for _k, w in KINDS)
    out = []
    y = REEF[0] + 0.16
    row = 0
    while y < REEF[1] - 0.04:
        half_w = 0.66 * BODY.params_at(y)["w"]
        n = max(2, int(round(2 * half_w / 0.28)))
        for c in range(n):
            if rng.random() > 0.86:
                continue
            x = -half_w + (c + 0.5 + (0.5 if row % 2 else 0.0) * 0.5) * 2 * half_w / n + rng.uniform(-0.07, 0.07)
            yy = y + rng.uniform(-0.07, 0.07)
            if any(math.hypot(x - mx, yy - my) < 0.2 for mx, my in MASTS):
                continue
            r = rng.uniform(0, total)
            for kind, wgt in KINDS:
                r -= wgt
                if r <= 0:
                    break
            lo, hi = SIZES[kind]
            out.append((kind, x, yy, rng.uniform(lo, hi), rng.random()))
        y += 0.26
        row += 1
    return out


def _reef(mb):
    rng = random.Random(SEED + 22)
    branch_colours = ("coral_pink", "coral_orange", "coral_purple", "coral_yellow")
    fan_colours = ("coral_red", "coral_purple", "coral_orange")
    for kind, x, y, size, c in _reef_layout():
        p, n = top_at(x, y)
        if kind == "branch":
            _coral_branch(mb, p, n, size, branch_colours[int(c * 4) % 4], rng)
        elif kind == "brain":
            _brain(mb, p, n, size, "brain" if c < 0.6 else "brain_green", rng)
        elif kind == "fan":
            _fan(mb, p, n, size, fan_colours[int(c * 3) % 3], rng)
        elif kind == "anemone":
            _anemone(mb, p, n, size, rng)
        elif kind == "sponge":
            _sponges(mb, p, n, size, rng)
        elif kind == "table":
            _table(mb, p, n, size, "coral_teal", rng)
        else:
            _kelp(mb, p, n, size, rng)
    _barnacles(mb, rng)


# ---------------------------------------------------------------- the swallowed ship

def _beam(mb, a, b, half, part, weights=W_, sides=4, phase=math.pi / 4, caps=True):
    """A squared timber from a to b, `half` thick: a mast, a yard, a plank."""
    d = geo.norm(geo.sub(b, a))
    u, v = _axes(d, (0.0, 0.0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.0, 0.0))
    w = weights if callable(weights) else (lambda q: weights)
    ra, rb = _ring(a, u, v, half, sides, phase), _ring(b, u, v, half * 0.85, sides, phase)
    ia, ib = [mb.vert(q, w(q)) for q in ra], [mb.vert(q, w(q)) for q in rb]
    inside = geo.lerp(a, b, 0.5)
    for k in range(sides):
        j = (k + 1) % sides
        mb.face([ia[k], ia[j], ib[j], ib[k]], part, inside=inside, prism="beam")
    if caps:
        mb.face(ib, "wood_dark", inside=inside, prism="beam")
        mb.face(ia, "wood_dark", inside=inside, prism="beam")
    return ra, rb


def _sail(mb, left, right, drop, rng, holes=0):
    """A tattered sail hanging from a yard between left and right: a two-sided sheet whose lower edge is torn
    into tatters."""
    n = 5
    top = [geo.lerp(left, right, k / (n - 1)) for k in range(n)]
    mid, bot = [], []
    for k, q in enumerate(top):
        belly = 0.05 * math.sin(math.pi * k / (n - 1))
        mid.append(geo.add(q, (0.0, belly, -0.5 * drop)))
        tear = rng.uniform(0.45, 1.0) if k % 2 else rng.uniform(0.8, 1.05)
        bot.append(geo.add(q, (0.0, 1.6 * belly, -drop * tear)))
    sheet2(mb, [top, mid, bot], W_, "sail")


def _mast(mb, base_xy, height, lean, yard_at, yard_len, yard_turn, sail_drop, rng, nest=False, broken=0.0):
    """A broken mast standing in the reef: a squared pole leaning by lean (degrees forward, to the side), a
    yard across it with a torn sail, rigging down to the back, and a crow's nest on the tallest."""
    p, _n = top_at(*base_xy)
    a, b = math.radians(lean[0]), math.radians(lean[1])
    d = geo.norm((math.sin(b), -math.sin(a), math.cos(a) * math.cos(b)))
    base = geo.sub(p, geo.mul(d, 0.10))
    tip = geo.add(p, geo.mul(d, height))
    _beam(mb, base, tip, 0.068, "wood")
    if broken:  # a splintered top: a short, thinner stub leaning off the break
        e = geo.norm(geo.add(d, (0.25, 0.1, 0.0)))
        _beam(mb, tip, geo.add(tip, geo.mul(e, broken)), 0.035, "wood_dark")
    yc = geo.add(p, geo.mul(d, height * yard_at))
    t = math.radians(yard_turn)
    across = (math.cos(t), math.sin(t), 0.0)
    left = geo.add(yc, geo.mul(across, -0.5 * yard_len))
    right = geo.add(yc, geo.mul(across, 0.5 * yard_len))
    _beam(mb, left, right, 0.04, "wood_dark")
    _sail(mb, geo.add(left, (0.0, 0.035, -0.03)), geo.add(right, (0.0, 0.035, -0.03)), sail_drop, rng)
    if nest:
        q = geo.add(p, geo.mul(d, height * 0.84))
        frustum(mb, geo.sub(q, (0, 0, 0.05)), (0.0, 0.0, 1.0), 0.11, 0.13, 0.10, W_, "wood", top_part="wood_dark",
                sides=6)
    # rigging: ropes from near the top down to the back on either side
    for sx in (-1.0, 1.0):
        foot, _fn = top_at(base_xy[0] + sx * 0.55, base_xy[1] + 0.25)
        top_pt = geo.add(p, geo.mul(d, height * 0.92))
        sheet2(mb, [[top_pt, foot], [geo.add(top_pt, (0.0, 0.012, 0.0)), geo.add(foot, (0.0, 0.012, 0.0))]], W_,
               "rope")


def _wreck(mb):
    rng = random.Random(SEED + 31)
    # the foremast, the tallest, with its crow's nest, standing in the reef on the shoulders
    _mast(mb, MASTS[0], 1.85, (8.0, 14.0), 0.64, 1.10, 52.0, 0.66, rng, nest=True)
    # the mainmast, snapped and leaning back among the spines
    _mast(mb, MASTS[1], 1.38, (-18.0, -12.0), 0.70, 0.86, -48.0, 0.48, rng, broken=0.24)
    # planks of the hull, sticking up out of the reef at angles
    for x, y, ang, tilt, length in ((0.55, -2.30, 30.0, 35.0, 0.55), (-0.45, -2.05, -40.0, 50.0, 0.48),
                                    (0.10, -1.20, 70.0, 28.0, 0.62), (-0.70, -1.45, 10.0, 40.0, 0.42)):
        p, n = top_at(x, y)
        a, t = math.radians(ang), math.radians(tilt)
        d = geo.norm(geo.add(geo.mul(n, math.sin(t)), (math.cos(a) * math.cos(t), math.sin(a) * math.cos(t), 0.0)))
        a0 = geo.sub(p, geo.mul(d, 0.12))
        _plank(mb, a0, geo.add(p, geo.mul(d, length)), 0.06, 0.016)
    # the bowsprit, broken off, lying across the head
    p, _n = top_at(-0.15, -2.75)
    _beam(mb, geo.add(p, (0.62, 0.20, -0.02)), geo.add(p, (-0.70, -0.25, 0.14)), 0.04, "wood_dark")


def _plank(mb, a, b, half_w, half_t):
    d = geo.norm(geo.sub(b, a))
    side = geo.norm(geo.cross(d, (0.0, 0.0, 1.0)))
    if geo.length(side) < 1e-6:
        side = (1.0, 0.0, 0.0)
    up = geo.cross(side, d)
    c = geo.lerp(a, b, 0.5)
    geo.box(mb, c, (d, side, up), (0.5 * geo.length(geo.sub(b, a)), half_w, half_t), W_, "wood", name="plank")


# ---------------------------------------------------------------- build

MOUTH_STYLE = dict(upper=(0.21, 0.36), lower=(0.19, 0.32), bite="grin", lower_rows=2, shrink=0.45, seed=SEED,
                   upper_style=dict(crooked=24.0, fangs=2, fang_scale=1.35), lower_style=dict(crooked=28.0))


def _throat_colours(mb, first):
    """The throat's roof and walls (the faces build_mouth adds that aren't teeth) in darker reds than the jaws,
    so the open gape reads as a cavern going down into the dark, not as a red pipe. Its floor keeps the jaw's
    colours: the floor's rings pass through the jaw's floor as it opens, which matching colours hide (darker,
    they showed as bands across it), and so does its first band, where it meets the palate."""
    walls = [fi for fi in range(first, len(mb.faces)) if mb.meta[fi].get("prism") != "tooth"]
    for idx, fi in enumerate(walls[:60]):  # studkit's throat: 5 bands of 12 faces round, front band first
        band, k = divmod(idx, 12)
        if band == 0 or 6 <= k <= 10:  # k 6-10 run along the floor
            continue
        if mb.parts[fi] == "mouth":
            mb.parts[fi] = "throat"
        elif mb.parts[fi] == "tongue":
            mb.parts[fi] = "throat_ridge"


def build(mb):
    SHARK.plan_mouth(**MOUTH_STYLE)
    SHARK.build_body(mb, part)
    SHARK.build_jaw(mb, part="belly", tongue="tongue")
    first = len(mb.faces)
    SHARK.build_mouth(mb, **MOUTH_STYLE)
    _throat_colours(mb, first)
    _eyes(mb)
    _gills(mb)
    _scars(mb)
    _fins(mb)
    _spines(mb)
    _reef(mb)
    _wreck(mb)
    SHARK.finish(mb)


# ---------------------------------------------------------------- stand-ins (renders only): a diver for scale

PREVIEW_VIEWS = ["details"]
DIVER = SHARK.at(-0.20, -3.95, -0.62)  # where the diver treads water: in front of the open jaw, seen against it


def preview(mb):
    # treading water in front of the open jaw, its back to it
    standin.figure(mb, DIVER, pose="tread", yaw=-25, bone="Root")


# ---------------------------------------------------------------- rig

BONES = SHARK.bones([
    fin_bone("TailUpper", CAUDAL_UPPER, "Tail"),
    fin_bone("TailLower", CAUDAL_LOWER, "Tail"),
    fin_bone("PectoralL", PECTORAL, "Chest", (0.0, 0.5)),
    fin_bone("PectoralL2", PECTORAL, "PectoralL", (0.5, 1.0)),
    fin_bone("PectoralR", mirror(PECTORAL, -1), "Chest", (0.0, 0.5)),
    fin_bone("PectoralR2", mirror(PECTORAL, -1), "PectoralR", (0.5, 1.0)),
])

# ---------------------------------------------------------------- poses and sheets

swing, at, cam = SHARK.swing, SHARK.at, SHARK.cam
GAPE = SHARK.chomp(95.0, 0.28)  # the vast gape: the jaw drops, the head lifts


def jaw(deg):
    """The jaw from its resting gape to `deg` degrees open in all."""
    return {"Jaw": (deg - SHARK.rest_gape, 0, 0)}


CAMERA = dict(distance=14.0 * S, height=2.0 * S, target=at(0, 0, 0), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
VIEWS = [
    dict(ref="none.png", pose={"Root": (0, 0, -90)}, focus=at(0, 0.1, 0.3), camera=cam(15.5, 0.3)),
    dict(ref="none.png", pose={}, focus=at(0, 0.1, 0.0), camera=cam(0.01, 15.0)),
    dict(ref="none.png", pose={}, focus=at(0, -3.0, 0.4), camera=cam(9.5, 0.6)),
]
SIDE_VIEW = 1
POSE_CAMERA = dict(distance=14.5 * S, height=3.5 * S, target=at(0, 0.2, 0.2))
_WIDE = {"camera": cam(16.5, 2.5), "focus": at(0, -0.6, -0.4)}
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 90)}),
    ("STALKING", pose({"Root": (0, 0, 40)}, swing(22, True))),
    ("THE GAPE", pose({"Root": (-6, 0, 30)}, GAPE), _WIDE),
    ("TURN", pose({"Root": (70, 0, 0)}, swing(40, True)), {"camera": cam(17.0, 3.0), "focus": at(0, -0.4, 0.0)}),
    ("FROM BELOW", pose({"Root": (35, 0, 25)}, jaw(60)), {"camera": cam(15.5, 2.0), "focus": at(0, -0.4, 0.0)}),
    ("FINS", pose({"Root": (-8, 0, 0)}, SHARK.fins_down(-24), {"PectoralL2": (0, -18, 0), "PectoralR2": (0, 18, 0)})),
]
HERO = dict(pose=pose({"Root": (-16, -4, 40)}, GAPE, swing(14, False)), focus=at(-0.36, 0.15, 0.30),
            camera=cam(15.0, 3.4), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swing(12, True)), focus=at(0, -0.2, 0.8), camera=cam(10.0, 4.4))
_FACE = at(0, -3.0, -0.5)
EXPRESSIONS = dict(base_pose={"Root": (-4, 0, 30)}, focus=_FACE, camera=cam(7.6, 0.3),
                   items=[("AT REST", {}), ("SHUT", jaw(0)), ("PARTED", jaw(30)), ("OPEN", jaw(60)),
                          ("THE GAPE", GAPE), ("FROM ABOVE", {"Root": (32, 0, 30)})])
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 34)}, focus=at(0, -3.0, 0.2), camera=cam(5.2, 0.6)),
    dict(label="THE GAPE", pose=pose({"Root": (-10, 0, 20)}, GAPE), focus=at(0, -2.7, -1.2), camera=cam(11.0, 0.3)),
    dict(label="REEF", pose={"Root": (0, 0, 40)}, focus=at(0, -2.4, 1.2), camera=cam(3.8, 1.8)),
    dict(label="WRECK AND SPINES", pose={"Root": (0, 0, -70)}, focus=at(0, -0.9, 2.0), camera=cam(5.4, 0.8)),
    dict(label="DIVER FOR SCALE", pose=pose({"Root": (-6, 0, 30)}, jaw(55)), focus=at(-0.10, -3.80, -0.50),
         camera=cam(3.5, 0.2)),
    dict(label="TORN TAIL", pose={"Root": (0, 0, -120)}, focus=at(0, 3.4, 0.4), camera=cam(5.0, 0.6)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'serpent',
 'vertebrae': 20,
 'flesh': 'lilac',
 'palette': {'bone': (216, 199, 154), 'bone_dark': (169, 131, 78)}}
