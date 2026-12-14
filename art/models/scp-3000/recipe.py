"""SCP-3000, "Anantashesha": a boss at the U tier, in the advanced stud style.

Designed from the words of the SCP Wiki article (https://scp-wiki.wikidot.com/scp-3000, "SCP-3000 -
Anantashesha", co-authored by A Random Day, djkaktus and Joreth; CC BY-SA 3.0), never from its pictures.
The article describes a massive, serpentine being "strongly resembling a giant moray eel" (Gymnothorax
javanicus), 600-900 km long, mostly sedentary, "coiled up in there like a snake" in the canyons of the
Ganges Fan; "a single pair of dark eyes"; "the entity turned slowly to look at us"; "just hanging there,
with its mouth open"; "the now fully expanded jaw"; a viscous, dark grey fluid (Y-909) that it excretes
through its skin, "seeping through the skin around its head, about a meter back"; and one witness saw it
"illuminated by a light I cannot source". Looking at it costs people their memories. The text gives no
colours, fins, nostrils or teeth: those come from the real giant moray (general knowledge of the animal the
article names), pushed for menace.

v2 (remade in the coordinator's review, 2026-10-31; v1 was "a plain brown sausage with a tiny head"):
- Archetype: The Forgetting Deep (hunter). Patient, vast and hungry, a cognitohazard that only ever looks
  back at you: small dead eyes with no whites and no glint, each in a thin ring of sourceless light, under a
  heavy V of bony brow; a moray's mouth always hanging open.
- Signature: the second jaws. A real moray has pharyngeal jaws in its throat that shoot forward to drag
  prey down; here they sit in a dark throat chamber, two flesh arches ringed with hooked fangs, and lunge
  out into the gaping mouth on their own bones (Pharynx slides forward, PharynxJaw opens). The throat behind
  them is black: "the darkness past the end of time".
- Shape: a giant moray pushed for menace: a big head (16% of its length, nearly as tall as the body) with
  a high, humped nape on a thick, muscular neck; a long gape reaching far behind the eyes; long, crooked
  fangs raked back, three dagger fangs down the middle of the palate, as giant morays have; tube nostrils at
  the snout; a gill opening in a black blotch. One continuous fin ridge from the nape along the whole back,
  round the tail and forward under it to mid-body (dorsal and anal fins merged at a paddle tail), built into
  the body loft so it bends with it. No pectoral fins (a giant moray has none).
- Pattern: the giant moray's leopard blotches pushed into a bold reticulation: near-black blotches on a pale
  olive-ochre skin, small and dense on the head, big on the body, sparse on the paler belly. Each blotch is
  cut to the facets it crosses and laid flush on them (Loft.decal), so it bends with the skin and costs no
  map space beyond one shared stud tile.
- The eerie part (from the article): the Y-909 film, a glossy dark slate coat over the whole head that runs
  back down the neck in streaks and drips off the chin; the dead eyes that turn to look at you; the mouth
  that never closes; the black throat; and
  the "light I cannot source": the fin ridge's pale margin and the eye rings glow faintly (GLOW_PARTS), so
  in the dark deep you see a pale line snaking and two rings, before you see the eel.
- Surfaces: wet skin, the Y-909 film glossier, long tinted highlights pointed at both ends on the back's
  shoulder and the jaw (a cartoon wet sheen that reads in any light), glossy teeth, slime drips.
  Strings of slime across the gape were tried and dropped: at boss scale they read as bent grey wire.
- Hero: the neck rears out of a long S whose loops swing wide as they recede to a curled tail, and the head
  turns back to the camera with the mouth gaping and the second jaws out (v1's flat coil read as a swim
  ring; v1.1's S, seen down its length, foreshortened into a stub). The body tapers hard behind the head
  and neck (mid-body 156 tall against the nape's 246), or no S reads on a 6:1 sausage.
- Texture (why v1 was muddy): v1 drew its speckles as near-black studs at full contrast on every plate. At
  K 14.5 a stud is 1.74 studs, about a pixel in the hero, so they averaged into grey noise; each 36-stud
  plate showed one of four tile shades, so the skin read as a checker of blocks; and wet roughness 0.35 on
  big flat facets mirrored the studio's horizon band as white squares. Tiles weren't stretched (1.05x). Now
  the studs are the skin's own colour at low alpha (they read up close and drop out at range), tile shade
  variation is 3%, the facets' roughness 0.42, and the pattern is geometry with clean edges.

Size: 1,600 studs long. Macro studs K = 14.5 (the U tier's, as v1), 42-stud tiles in 3 variants. Axes: the
head faces -Y, +Z is up, 1 unit = 1 stud.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import h_scp as H  # noqa: E402
from studkit import body, geo, paint  # noqa: E402
from studkit import weights as W  # noqa: E402


NAME = "scp-3000"
OBJECT_NAME = "SCP3000"
PERSONALITY = ("The Forgetting Deep (hunter): patient, vast and hungry; small dead eyes in rings of sourceless "
               "light under a V of bony brow, a moray's mouth always hanging open, and a second jaw waiting in "
               "the dark of its throat")
CLASS = "boss"
TEXTURE_SIZE = 1024
SEED = 3000
K = 14.5  # macro studs: the U tier's (overnight brief)
TILE = (42.0) * 2  # retopo (2026-10-31): one shared tile 2 times as wide, not 3 variants, so plates are cut 2 times less often; studs keep their size
STUD_TILES = dict(size=TILE, parts=["skin", "spot", "belly", "fin", "slick"], variants=1, seed=SEED, ngons=True)
GLOW_PARTS = ["eye_rim", "fin_edge"]
GLOW_STRENGTH = 0.5

PALETTE = {
    "skin": (150, 136, 86),      # pale olive-ochre: the net between the blotches
    "spot": (34, 29, 24),        # the near-black blotches
    "belly": (184, 172, 128),    # the paler belly
    "fin": (104, 92, 58),        # the fin ridge, darker, so it reads as a fin above the flank
    "fin_edge": (206, 226, 204),  # its pale margin, faintly glowing: the light you can't find
    "slick": (74, 79, 80),       # Y-909: the dark grey film over the head and neck
    "streak": (66, 71, 73),      # Y-909 running back down the neck
    "sheen": (156, 170, 174),    # wet highlights on the film: a pale slate, not white
    "sheen_skin": (226, 222, 186),  # wet highlights on the skin: a pale cream
    "slime": (150, 158, 160),    # Y-909 dripping off the chin
    "gum": (86, 22, 30),
    "mouth": (116, 34, 44),      # the palate
    "floor": (66, 18, 28),       # the floor of the mouth, dark so it never reads as a tongue
    "throat": (40, 10, 16),
    "gullet": (6, 4, 6),         # the black throat
    "pharynx": (156, 62, 76),    # the second jaws' arches
    "tooth": (238, 232, 214),
    "tooth_side": (198, 190, 170),
    "eye_white": (22, 24, 28),   # dark eyes, no whites (the article: "a single pair of dark eyes")
    "eye_iris": (60, 66, 66),    # a dull ring: dead
    "eye_pupil": (4, 4, 6),
    "eye_rim": (196, 232, 210),  # the faint glowing ring
    "brow": (52, 56, 56),
    "nostril": (112, 118, 110),
    "nostril_hole": (8, 8, 10),
    "gill": (6, 6, 8),
    "gill_patch": (22, 20, 18),  # the giant moray's black patch round its gill opening
}
PALETTE_PARTS = ["fin_edge", "streak", "sheen", "sheen_skin", "slime", "gum", "mouth", "floor", "throat", "gullet",
                 "pharynx", "tooth", "tooth_side", "eye_white", "eye_iris", "eye_pupil", "eye_rim", "brow", "nostril",
                 "nostril_hole", "gill", "gill_patch"]
# Roughness 0.42 on big facets: at wet's 0.35 they mirrored the studio's horizon band as white squares (v1).
MATERIALS = {"skin": (0.0, 0.42), "spot": (0.0, 0.42), "belly": (0.0, 0.45), "fin": (0.0, 0.42),
             "fin_edge": (0.0, 0.5), "slick": (0.0, 0.40), "streak": (0.0, 0.38), "sheen": (0.0, 0.3),
             "sheen_skin": (0.0, 0.3),
             "slime": (0.0, 0.22), "gum": "wet", "mouth": "wet", "floor": "wet", "throat": (0.0, 0.45),
             "gullet": (0.0, 0.7), "pharynx": (0.0, 0.3), "tooth": "gloss", "tooth_side": "gloss",
             "eye_white": (0.0, 0.32), "eye_iris": (0.0, 0.34), "eye_pupil": (0.0, 0.32), "eye_rim": (0.0, 0.5),
             "brow": (0.0, 0.4), "nostril": (0.0, 0.34), "nostril_hole": (0.0, 0.7), "gill": (0.0, 0.7),
             "gill_patch": (0.0, 0.4)}

# Studs in each part's own colour at low alpha: up close they say "Roblox toy", at range they drop out.
# v1's near-black stud speckles at full contrast averaged into grey mud there.
_F = dict(size=0.12, gap=0.05, fill=(0.35, 0.8), drop=0.25, chance=1.0)
STAMPS = paint.scale_stamps({
    "skin": dict(field=_F, alpha=(0.40, 0.62), variation=0.03),
    "spot": dict(field=dict(_F, fill=(0.4, 0.9)), alpha=(0.55, 0.85), variation=0.03),
    "belly": dict(field=dict(_F, fill=(0.3, 0.6)), alpha=(0.30, 0.50), variation=0.03),
    "fin": dict(field=_F, alpha=(0.40, 0.62), variation=0.03),
    "slick": dict(field=dict(_F, fill=(0.3, 0.7)), alpha=(0.35, 0.55), variation=0.03),
}, K)
SHADE = paint.scale_shade(K, dict(variation=0.03))

curve = H.curve
LIFT = 1.2  # markings stand this far off the skin (about 0.08 at K 1): clear of z-fighting at boss range
STREAK_LIFT, SHEEN_LIFT = 1.7, 2.2  # what lies over the blotches stands a little further off

# ---------------------------------------------------------------- the body

NECK = -600.0  # where Head meets Body1
BODY_FRONT = -612.0  # the body's front ring, hidden inside the head
HALF_W = curve([(-612.0, 60.0), (-585.0, 64.0), (-555.0, 66.0), (-500.0, 65.0), (-400.0, 59.0), (-250.0, 50.0),
                (-50.0, 42.0), (150.0, 35.0), (350.0, 27.0), (500.0, 20.0), (620.0, 13.5), (710.0, 9.0),
                (765.0, 5.5), (792.0, 2.8), (800.0, 1.2)])
TOP = curve([(-612.0, 106.0), (-585.0, 120.0), (-555.0, 131.0), (-515.0, 133.0), (-460.0, 128.0), (-380.0, 118.0),
             (-250.0, 100.0), (-50.0, 80.0), (150.0, 64.0), (350.0, 49.0), (500.0, 37.0), (620.0, 26.0),
             (710.0, 17.0), (765.0, 10.0), (792.0, 4.5), (800.0, 1.5)])
BOTTOM = curve([(-612.0, -100.0), (-585.0, -107.0), (-555.0, -112.0), (-500.0, -113.0), (-400.0, -106.0),
                (-250.0, -94.0), (-50.0, -76.0), (150.0, -61.0), (350.0, -47.0), (500.0, -36.0), (620.0, -26.0),
                (710.0, -17.0), (765.0, -10.0), (792.0, -4.5), (800.0, -1.5)])
FIN = curve([(-612.0, 4.0), (-570.0, 12.0), (-530.0, 28.0), (-470.0, 42.0), (-380.0, 50.0), (-100.0, 52.0),
             (300.0, 50.0), (550.0, 46.0), (680.0, 42.0), (750.0, 34.0), (790.0, 20.0), (800.0, 6.0)])
ANAL = curve([(-612.0, 3.0), (-160.0, 3.0), (-90.0, 9.0), (0.0, 22.0), (150.0, 34.0), (400.0, 40.0),
              (600.0, 40.0), (700.0, 38.0), (760.0, 31.0), (790.0, 18.0), (800.0, 6.0)])


def half(st):
    """A moray's tall, flattened section with the fin ridge built in: a thick fleshy dorsal on top and the
    anal fin below, each with a pale margin. Points: 0 the dorsal's edge, 1 its margin's foot, 2-3 its side
    and fleshy root, 4-5 the back, 6-8 the flank, 9-10 the belly, 11-12 the anal fin's root and side, 13 its
    margin's foot, 14 its edge."""
    w, top, bot = st["w"], st["top"], st["bottom"]
    fin, anal = st["fin"], st["anal"]
    h = top - bot
    zc = 0.5 * (top + bot)
    ft = 0.06 * w + 1.4
    at = 0.05 * w + 1.2
    edge = min(8.0, 0.3 * fin)
    aedge = min(7.0, 0.3 * anal)
    xs = [0.55 * ft, 0.85 * ft, ft, 1.6 * ft, 0.32 * w, 0.64 * w, 0.89 * w, w, 0.93 * w, 0.70 * w, 0.30 * w,
          1.5 * at, at, 0.85 * at, 0.55 * at]
    for k in range(1, 8):  # keep the section from folding on the thin tail
        xs[k] = max(xs[k], xs[k - 1] + 0.3)
    zs = [top + fin, top + fin - edge, top + 0.5 * fin, top + 0.1 * fin, top - 0.025 * h, top - 0.10 * h,
          top - 0.27 * h, zc + 0.02 * h, zc - 0.28 * h, bot + 0.10 * h, bot + 0.012 * h, bot - 0.1 * anal,
          bot - 0.5 * anal, bot - anal + aedge, bot - anal]
    return list(zip(xs, zs))


def _st(y):
    return dict(y=y, w=HALF_W(y), top=TOP(y), bottom=BOTTOM(y), fin=FIN(y), anal=ANAL(y))


# key stations just under a tile apart, so body.refine adds none
KEY_STATIONS = [_st(y) for y in [BODY_FRONT + 40.0 * k for k in range(35)] + [772.0, 790.0, 797.0, 800.0]]
BODY = body.Body(KEY_STATIONS, half)

SPINE = ["Body%d" % (k + 1) for k in range(18)]
JOINT_YS = [NECK + (800.0 - NECK) * k / 18.0 for k in range(19)]  # bone k runs JOINT_YS[k] -> JOINT_YS[k + 1]
CHAIN = ["Head"] + SPINE
CHAIN_JOINTS = JOINT_YS[:-1]


def body_w(p, *_):
    return W.chain(p[1], CHAIN, CHAIN_JOINTS, 30.0)


def part(kind, k, a, b, pts):
    if kind == "cap":
        return "fin"
    if kind in ("top", "bottom") or k in (0, 13):
        return "fin_edge"
    if k in (1, 2, 11, 12):
        return "fin"
    if k in (9, 10):
        return "belly"
    return "skin"


# ---------------------------------------------------------------- lofts that keep their rings

def _clip(poly, axis, value, keep_greater):
    out = []
    n = len(poly)
    for k in range(n):
        p, q = poly[k], poly[(k + 1) % n]
        pin = (p[axis] >= value) if keep_greater else (p[axis] <= value)
        qin = (q[axis] >= value) if keep_greater else (q[axis] <= value)
        if pin:
            out.append(p)
        if pin != qin:
            t = (value - p[axis]) / (q[axis] - p[axis])
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def _area2(poly):
    return abs(sum(poly[k][0] * poly[(k + 1) % len(poly)][1] - poly[(k + 1) % len(poly)][0] * poly[k][1]
                   for k in range(len(poly)))) * 0.5


class Loft:
    """h_scp.tiled_loft that keeps its rings, so markings can be laid on its facets (decal). Markings are
    given in (y, s) on one side: y along the body, s the distance round the section from the top centre."""

    def __init__(self, mb, key_stations, half_fn, weight_fn, part_fn, caps=(True, True), name="body"):
        stations, counts, _ = body.refine(key_stations, half_fn, TILE)
        seg_map = [k for k in range(len(counts)) for _ in range(counts[k])]
        capn = body.refine_caps(stations, half_fn, TILE)
        halves = [body.refine_half(half_fn(st), counts, capn) for st in stations]
        rings = [body.ring_from_half(hf, st["y"]) for hf, st in zip(halves, stations)]
        m = len(halves[0])
        last = len(stations) - 1

        def pfn(i, j, pts):
            if j == -1:
                return part_fn("cap", -1, stations[i], stations[i], pts)
            kind, k = body.ring_edge(j, m, capn)
            return part_fn(kind, seg_map[k] if kind == "side" else -1, stations[i], stations[min(i + 1, last)], pts)

        geo.loft(mb, rings, lambda p, i: weight_fn(p), pfn, caps=caps, name=name)
        self.name, self.weight_fn = name, weight_fn
        self.stations, self.rings, self.m, self.last = stations, rings, m, last
        self.ys = [st["y"] for st in stations]
        self.orig = [capn[0] + sum(counts[:k]) for k in range(len(counts) + 1)]  # original points' indices
        self.cum = []
        for hf in halves:
            c = [0.0]
            for (x0, z0), (x1, z1) in zip(hf, hf[1:]):
                c.append(c[-1] + math.hypot(x1 - x0, z1 - z0))
            self.cum.append(c)
        n2 = 2 * m
        self.normals = []
        for i, ring in enumerate(rings):
            row = []
            for j in range(n2):
                around = geo.sub(ring[(j + 1) % n2], ring[(j - 1) % n2])
                along = geo.sub(rings[min(i + 1, last)][j], rings[max(i - 1, 0)][j])
                row.append(geo.norm(geo.cross(around, along)))
            self.normals.append(row)

    def _iu(self, a):
        i = min(max(int(math.floor(a)), 0), self.last - 1)
        return i, a - i

    def point(self, a, b):
        i, u = self._iu(a)
        n2 = 2 * self.m
        j = int(math.floor(b))
        v = b - j
        r0, r1 = self.rings[i], self.rings[i + 1]
        p = [r0[j % n2], r0[(j + 1) % n2], r1[j % n2], r1[(j + 1) % n2]]
        return geo.add(geo.add(geo.mul(p[0], (1 - u) * (1 - v)), geo.mul(p[1], (1 - u) * v)),
                       geo.add(geo.mul(p[2], u * (1 - v)), geo.mul(p[3], u * v)))

    def normal(self, a, b):
        i, u = self._iu(a)
        n2 = 2 * self.m
        j = int(math.floor(b))
        v = b - j
        r0, r1 = self.normals[i], self.normals[i + 1]
        n = [r0[j % n2], r0[(j + 1) % n2], r1[j % n2], r1[(j + 1) % n2]]
        return geo.norm(geo.add(geo.add(geo.mul(n[0], (1 - u) * (1 - v)), geo.mul(n[1], (1 - u) * v)),
                                geo.add(geo.mul(n[2], u * (1 - v)), geo.mul(n[3], u * v))))

    def s_of(self, y, k):
        """Distance round the section from the top centre to original profile point k, at y."""
        i, u = self._iu(self.a_of(y))
        idx = self.orig[k]
        return self.cum[i][idx] * (1 - u) + self.cum[i + 1][idx] * u

    def a_of(self, y):
        ys = self.ys
        if y <= ys[0]:
            return 0.0
        for i in range(len(ys) - 1):
            if ys[i] <= y <= ys[i + 1]:
                return i + (y - ys[i]) / max(ys[i + 1] - ys[i], 1e-9)
        return float(self.last)

    def ab(self, y, s, side):
        a = self.a_of(y)
        i, u = self._iu(a)
        c0, c1 = self.cum[i], self.cum[i + 1]
        cs = [c0[k] * (1 - u) + c1[k] * u for k in range(self.m)]
        s = min(max(s, 0.0), cs[-1])
        b = float(self.m - 1)
        for k in range(self.m - 1):
            if cs[k] <= s <= cs[k + 1]:
                b = k + (s - cs[k]) / max(cs[k + 1] - cs[k], 1e-9)
                break
        return (a, b if side > 0 else 2 * self.m - 1 - b)

    def at(self, y, s, side, lift=0.0):
        """The skin's point and outward normal at (y, s) on one side, lifted `lift` off it."""
        a, b = self.ab(y, s, side)
        n = self.normal(a, b)
        return geo.add(self.point(a, b), geo.mul(n, lift)), n

    def decal(self, mb, poly, side, part, lift=LIFT, weight_fn=None):
        """A marking (a polygon of (y, s) points on one side) cut to every facet it crosses and laid flush on
        each, `lift` off the skin along its smoothed normal, so neighbouring pieces meet with no seam."""
        wf = weight_fn or self.weight_fn
        pts = [self.ab(y, s, side) for y, s in poly]
        amin, amax = min(p[0] for p in pts), max(p[0] for p in pts)
        bmin, bmax = min(p[1] for p in pts), max(p[1] for p in pts)
        count = 0
        for i in range(max(0, int(math.floor(amin))), min(self.last, int(math.ceil(amax)))):
            for jj in range(int(math.floor(bmin)), int(math.ceil(bmax))):
                piece = pts
                for axis, lo, hi in ((0, i, i + 1), (1, jj, jj + 1)):
                    piece = _clip(piece, axis, lo, True)
                    if len(piece) >= 3:
                        piece = _clip(piece, axis, hi, False)
                    if len(piece) < 3:
                        break
                if len(piece) < 3 or _area2(piece) < 0.004:
                    continue
                cn = self.normal(i + 0.5, jj + 0.5)
                idx = []
                for a, b in piece:
                    p = self.point(a, b)
                    q = geo.add(p, geo.mul(self.normal(a, b), lift))
                    idx.append(mb.vert(q, wf(p)))
                mb.face(idx, part, outward=cn, decal=self.name)
                count += 1
        return count


def blotch(cy, cs, r, rng, n=6, stretch=1.15, rough=0.16):
    """An irregular, roughly round blotch outline in (y, s), a little longer along the body."""
    a0 = rng.uniform(0.0, 2.0 * math.pi)
    out = []
    for k in range(n):
        a = a0 + 2.0 * math.pi * (k + rng.uniform(-0.22, 0.22)) / n
        rr = r * (1.0 + rng.uniform(-rough, rough))
        out.append((cy + rr * math.cos(a) * stretch, cs + rr * math.sin(a)))
    return hull(out)


def hull(pts):
    """The convex hull of 2D points, counter-clockwise (a clipped non-convex outline leaves zero-width
    bridges along the cut, which render as hairline cracks)."""
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts

    def turn(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and turn(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and turn(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def scatter(loft, mb, side, y0, y1, band, spacing, size, rng, part="spot", avoid=(), lift=LIFT, weight_fn=None):
    """Blotches over a band of one side: rows along y `spacing(y)` apart, each row's blotches the same apart
    round the band (from band(y)[0] to band(y)[1] in s), every other row offset by half, all jittered: a
    close-packed leopard pattern that reads as a net where they nearly touch. `avoid` holds (y, s, radius)
    spots to keep clear (an eye, a gill)."""
    y = y0
    row = 0
    while y < y1:
        sp = spacing(y)
        lo, hi = band(y)
        s = lo + (0.5 if row % 2 else 0.0) * sp
        while s < hi:
            cy = y + rng.uniform(-0.2, 0.2) * sp
            cs = s + rng.uniform(-0.2, 0.2) * sp
            r = size * sp * rng.uniform(0.85, 1.12)
            ok = lo + 0.3 * r < cs < hi - 0.3 * r and y0 <= cy <= y1
            for ay, as_, ar in avoid:
                if math.hypot((cy - ay) / 1.15, cs - as_) < ar + r:
                    ok = False
            if ok:
                loft.decal(mb, blotch(cy, cs, r, rng), side, part, lift, weight_fn)
            s += sp * 0.92
        y += sp * 0.82
        row += 1


def lens(y0, s0, length, width, drift=0.0):
    """A long thin highlight in (y, s), pointed at both ends."""
    return [(y0, s0), (y0 + 0.25 * length, s0 - 0.5 * width + 0.25 * drift),
            (y0 + 0.75 * length, s0 - 0.5 * width + 0.75 * drift), (y0 + length, s0 + drift),
            (y0 + 0.75 * length, s0 + 0.5 * width + 0.75 * drift),
            (y0 + 0.25 * length, s0 + 0.5 * width + 0.25 * drift)]


def streak(y0, s0, length, width, drift, taper=0.15):
    """A long tapering drip in (y, s): Y-909 running back and down."""
    return [(y0, s0 - 0.5 * width), (y0, s0 + 0.5 * width), (y0 + length, s0 + drift + 0.5 * width * taper),
            (y0 + length, s0 + drift - 0.5 * width * taper)]


# ---------------------------------------------------------------- the head

HEAD_TIP, EYE_Y, CORNER, HEAD_END = -800.0, -728.0, -652.0, -560.0
HINGE = (-622.0, -56.0)  # (y, z): the jaw swings well behind the mouth's corner, so the corner gapes
REST_GAPE = 14.0  # a moray's mouth hangs open, always
MOUTH_Z = curve([(-798.0, -12.0), (-770.0, -19.0), (-740.0, -27.0), (-710.0, -34.0), (-680.0, -41.0),
                 (CORNER, -47.0)])
HEAD_W = curve([(-800.0, 8.0), (-792.0, 16.0), (-775.0, 26.0), (-750.0, 36.0), (-725.0, 45.0), (-700.0, 52.0),
                (-675.0, 58.0), (-650.0, 63.0), (-625.0, 66.0), (-600.0, 66.0), (-580.0, 64.0), (-560.0, 62.0)])
HEAD_TOP = curve([(-800.0, 4.0), (-792.0, 16.0), (-775.0, 30.0), (-750.0, 44.0), (-725.0, 58.0), (-700.0, 72.0),
                  (-675.0, 88.0), (-650.0, 102.0), (-625.0, 114.0), (-600.0, 121.0), (-580.0, 124.0),
                  (-560.0, 126.0)])  # a moray's high crown, rising into the nape's hump
HEAD_BOT = curve([(-797.0, -28.0), (-790.0, -36.0), (-775.0, -46.0), (-750.0, -57.0), (-725.0, -68.0),
                  (-700.0, -78.0), (-675.0, -88.0), (-650.0, -97.0), (-625.0, -104.0), (-600.0, -106.0),
                  (-585.0, -104.0), (-572.0, -100.0)])


def head_half(st):
    """The upper head, above the mouth line: crown, cheek, lip, then the palate folded back in."""
    w, top, m = st["w"], st["top"], st["m"]
    d = top - m
    return [(0.5, top), (0.50 * w, top - 0.06 * d), (0.86 * w, top - 0.34 * d), (1.00 * w, m + 0.36 * d),
            (0.95 * w, m + 0.08 * d), (0.80 * w, m), (0.50 * w, m + 0.05 * d), (0.18 * w, m + 0.07 * d)]


def jaw_half(st):
    """The lower jaw, below the mouth line: the floor of the mouth, the lip, then the chin and throat."""
    w, m, bot = 0.92 * st["w"], st["m"], st["bottom"]
    d = m - bot
    return [(0.18 * w, m - 0.07 * d), (0.50 * w, m - 0.05 * d), (0.80 * w, m), (0.95 * w, m - 0.10 * d),
            (1.00 * w, m - 0.42 * d), (0.76 * w, bot + 0.10 * d), (0.30 * w, bot)]


def _hst(y):
    return dict(y=y, w=HEAD_W(y), top=HEAD_TOP(y), bottom=HEAD_BOT(y), m=MOUTH_Z(min(y, CORNER)))


HEAD_STATIONS = [_hst(y) for y in (-800.0, -796.0, -788.0, -775.0, -758.0, -738.0, -716.0, -694.0, -672.0, CORNER,
                                   -630.0, -606.0, -583.0, HEAD_END)]
HEAD_BODY = body.Body(HEAD_STATIONS, head_half)
JAW_STATIONS = [_hst(y) for y in (-797.0, -792.0, -783.0, -770.0, -754.0, -734.0, -712.0, -690.0, -668.0, CORNER,
                                  -630.0, -606.0, -585.0, -572.0)]


def head_w(p, *_):
    return body_w(p)


def jaw_share(y):
    """How much of a jaw point follows the Jaw bone: all of it to just behind the corner, none by the neck."""
    return 1.0 - W.ramp(y, CORNER + 4.0, -598.0)


def jaw_w(p, *_):
    t = jaw_share(p[1])
    return W.mix(({"Jaw": 1.0}, t), (body_w(p), 1.0 - t)) if t < 1.0 else {"Jaw": 1.0}


def head_part(kind, k, a, b, pts):
    y = 0.5 * (a["y"] + b["y"])
    inside = "mouth" if y < CORNER + 2.0 else "throat"
    if kind == "cap":
        return "slick"
    if kind == "bottom" or (kind == "side" and k >= 5):
        return inside
    if kind == "side" and k == 4:
        return "gum" if y < CORNER + 2.0 else "slick"
    return "slick"


def jaw_part(kind, k, a, b, pts):
    y = 0.5 * (a["y"] + b["y"])
    if kind == "cap":
        return "slick"
    if kind == "top" or (kind == "side" and k <= 1):
        return "floor" if y < CORNER + 2.0 else "throat"
    if kind == "side" and k == 2:
        return "gum" if y < CORNER + 2.0 else "slick"
    return "slick"


def fang(mb, root, down, back, out, length, width, weights, hook=0.35):
    """A long fang curving back: a four-sided cone in two segments, its tip hooked toward `back`. Its root
    sits a little inside the gum, so there's no base to see."""
    d, bk, o = geo.norm(down), geo.norm(back), geo.norm(out)
    side = geo.norm(geo.cross(d, o))
    hw = 0.5 * width

    def ring(c, r):
        return [geo.add(c, geo.add(geo.mul(o, x * r), geo.mul(side, y * r))) for x, y in ((1, 0), (0, 1), (-1, 0),
                                                                                            (0, -1))]

    base = ring(geo.sub(root, geo.mul(d, 0.12 * length)), hw)
    mid_c = geo.add(root, geo.add(geo.mul(d, 0.5 * length), geo.mul(bk, 0.12 * hook * length)))
    mid = ring(mid_c, 0.62 * hw)
    tip = geo.add(root, geo.add(geo.mul(d, length), geo.mul(bk, 0.45 * hook * length)))
    w = weights if callable(weights) else (lambda p, w=weights: w)
    bi = [mb.vert(p, w(p)) for p in base]
    mi = [mb.vert(p, w(p)) for p in mid]
    ti = mb.vert(tip, w(tip))
    inside = geo.lerp(root, mid_c, 0.6)
    for k in range(4):
        j = (k + 1) % 4
        pts = [base[k], base[j], mid[j], mid[k]]
        part = "tooth" if geo.dot(geo.sub(geo.centroid(pts), inside), o) > 0 else "tooth_side"
        mb.face([bi[k], bi[j], mi[j], mi[k]], part, inside=inside, prism="tooth")
        tpts = [mid[k], mid[j], tip]
        part = "tooth" if geo.dot(geo.sub(geo.centroid(tpts), inside), o) > 0 else "tooth_side"
        mb.face([mi[k], mi[j], ti], part, inside=inside, prism="tooth")


def _teeth(mb):
    """Fangs in both jaws, alternating so they mesh: long, crooked and raked back, the longest at the front;
    three daggers down the middle of the palate and two at the chin, as a giant moray has."""
    rng = random.Random(SEED + 7)
    for s in (1, -1):
        n = 10
        for k in range(n):
            t = k / (n - 1)
            y = -790.0 + (CORNER + 10.0 + 790.0) * t
            st = _hst(y)
            length = (12.0 + 24.0 * (1.0 - t) ** 1.25) * rng.uniform(0.86, 1.12)
            splay = rng.uniform(-0.12, 0.12)
            root = (s * 0.80 * st["w"] * 0.96, y, st["m"] + 2.5)
            fang(mb, root, (s * (-0.10 + splay), 0.0, -1.0), (0.0, 1.0, 0.0), (s, 0.0, 0.0), length,
                 4.2 - 1.6 * t, {"Head": 1.0})
        n = 9
        for k in range(n):
            t = (k + 0.5) / n
            y = -790.0 + (CORNER + 10.0 + 790.0) * t
            st = _hst(y)
            length = (12.0 + 24.0 * (1.0 - t) ** 1.25) * rng.uniform(0.86, 1.12)
            splay = rng.uniform(-0.12, 0.12)
            root = (s * 0.80 * 0.92 * st["w"] * 0.95, y, st["m"] - 2.5)
            fang(mb, root, (s * (-0.10 + splay), 0.0, 1.0), (0.0, 1.0, 0.0), (s, 0.0, 0.0), length,
                 4.4 - 1.6 * t, jaw_w(root))
        st = _hst(-788.0)
        root = (s * 6.0, -788.0, st["m"] - 2.0)
        fang(mb, root, (s * 0.15, -0.25, 1.0), (0.0, 1.0, 0.0), (0.0, -1.0, 0.0), 32.0, 5.0, jaw_w(root))
    for y, length in ((-784.0, 40.0), (-767.0, 32.0), (-750.0, 24.0)):  # the palate's daggers
        st = _hst(y)
        root = (0.0, y, st["m"] + 0.07 * (st["top"] - st["m"]) + 2.0)
        fang(mb, root, (0.0, 0.18, -1.0), (0.0, 1.0, 0.0), (0.0, -1.0, 0.0), length, 5.2, {"Head": 1.0}, hook=0.5)


def _throat(mb):
    """The inside past the mouth's corner: a narrow throat opening into a chamber where the second jaws
    wait, then a black gullet. Faces point inward (seen from inside); the floor follows the jaw by its
    share, less the deeper it is."""
    m = MOUTH_Z(CORNER)
    # (y, half width, top above m, bottom below m, the floor's jaw share, part of the band behind)
    rings = [(CORNER, 0.60 * HEAD_W(CORNER), 12.0, 7.0, 1.0, "throat"),
             (-640.0, 32.0, 16.0, 14.0, 0.75, "throat"),
             (-626.0, 34.0, 24.0, 24.0, 0.45, "throat"),
             (-608.0, 32.0, 24.0, 24.0, 0.2, "gullet"),
             (-592.0, 18.0, 13.0, 13.0, 0.0, "gullet"),
             (-580.0, 8.0, 6.0, 6.0, 0.0, None)]
    n = 12
    rows, centres = [], []
    for y, hw, up, down, share, _part in rings:
        row = []
        for k in range(n):
            a = 2.0 * math.pi * (k + 0.5) / n
            z = m + (up if math.sin(a) > 0 else down) * math.sin(a)
            p = (hw * math.cos(a), y, z)
            floor = W.smoothstep(0.5 - 0.75 * math.sin(a))
            jw = share * floor
            wts = W.mix(({"Jaw": 1.0}, jw), (body_w(p), 1.0 - jw)) if jw > 0 else body_w(p)
            row.append(mb.vert(p, wts))
        rows.append(row)
        centres.append((0.0, y, m))
    start = len(mb.faces)
    for r, (_y, _w, _u, _d, _s, part) in enumerate(rings[:-1]):
        axis = geo.lerp(centres[r], centres[r + 1], 0.5)
        for k in range(n):
            q = [rows[r][k], rows[r][(k + 1) % n], rows[r + 1][(k + 1) % n], rows[r + 1][k]]
            mid = geo.centroid([mb.verts[i] for i in q])
            mb.face(q, part, outward=geo.sub(axis, mid))  # seen from inside
    mb.face(rows[-1], "gullet", outward=(0.0, -1.0, 0.0))
    geo.unify_winding(mb, range(start, len(mb.faces)),
                      lambda fi, pts: geo.sub((0.0, geo.centroid(pts)[1], m), geo.centroid(pts)))


PHARYNX = (-616.0, MOUTH_Z(CORNER))  # (y, z) of the second jaws at rest, in the chamber


def _pad(mb, cy, cz, upper, weights):
    """One of the second jaws: a horseshoe arch (open at the back, toward the gullet) ringed with hooked teeth
    pointing at the other arch, like a small jaw of its own."""
    sgn = 1.0 if upper else -1.0
    R, r, ht = 22.0, 12.0, 4.5
    angles = [math.radians(a) for a in (-20.0, 15.0, 50.0, 90.0, 130.0, 165.0, 200.0)]
    rings = []
    for a in angles:
        c, sn = math.cos(a), -math.sin(a)  # 90 deg is the arch's front (-Y)
        ring = []
        for rad, dz in ((R, ht), (R, -ht), (r, -ht), (r, ht)):
            ring.append((rad * c, cy + rad * sn, cz + sgn * dz))
        rings.append(ring)
    geo.loft(mb, rings, lambda p, i: weights, lambda i, j, pts: "pharynx", caps=(True, True), name="pharynx")
    for k, a in enumerate((-5.0, 30.0, 62.0, 90.0, 118.0, 150.0, 185.0)):
        ar = math.radians(a + (6.0 if upper else -6.0))
        mid = 0.5 * (R + r)
        root = (mid * math.cos(ar), cy - mid * math.sin(ar), cz - sgn * 1.5 * ht)
        front = abs(a - 90.0) < 40.0
        length = (20.0 if front else 15.0) * (1.0 if upper else 0.92)
        fang(mb, root, (0.0, 0.3, -sgn), (0.0, 1.0, 0.0), (math.cos(ar), -math.sin(ar), 0.0), length, 4.2,
             weights, hook=0.8)


def _pharynx(mb):
    py, pz = PHARYNX
    _pad(mb, py, pz + 9.0, True, {"Pharynx": 1.0})
    _pad(mb, py, pz - 9.0, False, {"PharynxJaw": 1.0})


def _nostrils(mb):
    """A moray's tube nostrils at the snout: short tubes pointing forward and up, open at the end."""
    for s in (1, -1):
        a = (s * 6.5, -789.0, HEAD_TOP(-789.0) - 6.0)
        d = geo.norm((s * 0.30, -0.80, 0.90))
        b = geo.add(a, geo.mul(d, 16.0))
        u = geo.norm(geo.cross(d, (0.0, 0.0, 1.0)))
        v = geo.cross(u, d)
        rings = []
        for c, r in ((a, 5.8), (b, 4.8)):
            rings.append([geo.add(c, geo.add(geo.mul(u, r * math.cos(2 * math.pi * k / 6)),
                                             geo.mul(v, r * math.sin(2 * math.pi * k / 6)))) for k in range(6)])
        ids = [[mb.vert(p, {"Head": 1.0}) for p in ring] for ring in rings]
        for k in range(6):
            j = (k + 1) % 6
            mb.face([ids[0][k], ids[0][j], ids[1][j], ids[1][k]], "nostril", inside=geo.lerp(a, b, 0.5),
                    prism="nostril")
        hole = [mb.vert(geo.add(geo.lerp(p, b, 0.25), geo.mul(d, -0.6)), {"Head": 1.0}) for p in rings[1]]
        mb.face(ids[1], "nostril", outward=d, prism="nostril")
        mb.face(hole, "nostril_hole", outward=d, prism="nostril")


def _eyes():
    eyes = []
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        st = _hst(EYE_Y)
        z = st["m"] + 0.64 * (st["top"] - st["m"])
        p, n = HEAD_BODY.surface_frame(EYE_Y, z, side=s)
        out = geo.norm(geo.add(n, (0.0, -0.30, 0.10)))
        eyes.append(H.BossEye(geo.sub(p, geo.mul(out, 1.0)), out, 8.0, L, {"Head": 1.0}, iris=0.86, pupil=0.62,
                              parts=("eye_white", "eye_iris", "eye_pupil", None), sparkle=0,
                              rim=(0.34, "eye_rim"), round_=0.5, aspect=1.1, slant=6.0, lids=False))
    return eyes


EYES = _eyes()


def _brows(mb):
    """A heavy bony ridge over each eye, its front end low: a V that glowers."""
    for e in EYES:
        s = 1 if e.L == "L" else -1
        c, n = HEAD_BODY.surface_frame(EYE_Y + 4.0, e.base[2] + 1.45 * e.size, side=s)
        tilt = math.radians(-20.0)  # the front (inner) end dropped
        d = (0.0, -math.cos(tilt), math.sin(tilt))
        d = geo.norm(geo.sub(d, geo.mul(n, geo.dot(d, n))))
        H.brow(mb, geo.add(c, geo.mul(n, 1.0)), n, d, (2.3 * e.size, 0.7 * e.size, 0.6 * e.size),
               {"Brow" + e.L: 1.0}, curve=-0.04, end=0.14, taper=0.6, part="brow", sink=0.35 * e.size,
               surface=lambda q, s=s: HEAD_BODY.surface_frame(q[1], q[2], side=s))


def _rest_gape(mb, start):
    """Hang the jaw open by REST_GAPE about the hinge, as studkit.shark's finish() does: everything on Jaw
    turns by its share of Jaw (Jaw rx > 0 opens: the front swings down)."""
    hy, hz = HINGE
    a = math.radians(REST_GAPE)
    c, s = math.cos(a), math.sin(a)
    for i in range(start, len(mb.verts)):
        f = mb.weights[i].get("Jaw", 0.0)
        if f > 0:
            x, y, z = mb.verts[i]
            dy, dz = y - hy, z - hz
            mb.verts[i] = (x, hy + dy + f * (dy * c - dz * s - dy), hz + dz + f * (dy * s + dz * c - dz))


def _gaped(p):
    """Where a point on the jaw sits once the rest gape is hung (for things built after it)."""
    hy, hz = HINGE
    f = jaw_share(p[1])
    a = math.radians(REST_GAPE * f)
    dy, dz = p[1] - hy, p[2] - hz
    return (p[0], hy + dy * math.cos(a) - dz * math.sin(a), hz + dy * math.sin(a) + dz * math.cos(a))


def _drips(mb):
    """Y-909 dripping off the chin. (Strings of it across the gape read as bent grey wire at boss scale, so
    they went; the sheen and the glossy film carry the wet.)"""
    for x, y, length in ((-9.0, -786.0, 30.0), (7.0, -782.0, 22.0), (-2.0, -776.0, 16.0)):  # drips off the chin
        st = _hst(y)
        p = _gaped((x, y, st["bottom"] + 3.0))
        _drip(mb, p, length, 3.2, {"Jaw": 1.0})


def _drip(mb, p, length, width, weights):
    """A hanging drop: a long diamond from p down `length`, widest a third of the way (e_mythic.drop)."""
    bot = geo.add(p, (0.0, 0.0, -length))
    mid = geo.add(p, (0.0, 0.0, -length * 0.62))
    ring = [geo.add(mid, (width * math.cos(a), width * math.sin(a), 0.0)) for a in (0.4, 2.0, 3.5, 5.1)]
    it, ib = mb.vert(p, weights), mb.vert(bot, weights)
    ir = [mb.vert(q, weights) for q in ring]
    for k in range(4):
        j = (k + 1) % 4
        mb.face([it, ir[k], ir[j]], "slime", inside=mid, prism="drip")
        mb.face([ib, ir[j], ir[k]], "slime", inside=mid, prism="drip")


def _marks(mb, body_loft, head_loft, jaw_loft):
    """The pattern, the Y-909 film's streaks, the gill and the wet sheen, laid on the lofts' facets."""
    rng = random.Random(SEED)
    GILL_Y = -538.0
    gill_s = {}
    for side in (1, -1):
        # the gill opening, in its black blotch, halfway up the neck
        s_mid = 0.5 * (body_loft.s_of(GILL_Y, 7) + body_loft.s_of(GILL_Y, 8))
        gill_s[side] = s_mid
        body_loft.decal(mb, blotch(GILL_Y, s_mid, 30.0, rng, n=9, stretch=1.2, rough=0.08), side, "gill_patch")
        body_loft.decal(mb, [(GILL_Y - 12.0, s_mid - 6.0), (GILL_Y + 12.0, s_mid - 7.0), (GILL_Y + 13.0, s_mid + 6.0),
                             (GILL_Y - 11.0, s_mid + 7.0)], side, "gill", lift=SHEEN_LIFT)
        avoid = [(GILL_Y, s_mid, 44.0)]
        # the body: big blotches over the fin, back and flank; small sparse ones on the belly and anal fin
        sp_body = curve([(-600.0, 40.0), (-520.0, 54.0), (-400.0, 70.0), (-150.0, 80.0), (300.0, 80.0),
                         (550.0, 68.0), (700.0, 52.0), (800.0, 38.0)])
        scatter(body_loft, mb, side, -592.0, 788.0,
                lambda y: (body_loft.s_of(y, 1) + 2.0, body_loft.s_of(y, 9)), sp_body, 0.40, rng, avoid=avoid)
        scatter(body_loft, mb, side, -560.0, 760.0,
                lambda y: (body_loft.s_of(y, 9) + 4.0, body_loft.s_of(y, 11)),
                lambda y: 1.0 * sp_body(y), 0.22, rng)
        scatter(body_loft, mb, side, -60.0, 780.0,
                lambda y: (body_loft.s_of(y, 11) + 2.0, body_loft.s_of(y, 13) - 1.0),
                lambda y: 0.8 * sp_body(y), 0.36, rng)
        # the head: small dense spots under the film, clear of the eye and nostrils
        e = EYES[0 if side > 0 else 1]
        eye_sv = _s_at(head_loft, EYE_Y, e.base[2])
        scatter(head_loft, mb, side, -778.0, -578.0, lambda y: (3.0, head_loft.s_of(y, 3)),
                lambda y: 22.0 + 0.05 * (y + 780.0), 0.36, rng,
                avoid=[(EYE_Y, eye_sv, 2.0 * e.size), (EYE_Y + 4.0, eye_sv - 1.8 * e.size, 1.6 * e.size)])
        scatter(jaw_loft, mb, side, -778.0, -600.0, lambda y: (jaw_loft.s_of(y, 3) + 2.0, jaw_loft.s_of(y, 6)),
                lambda y: 21.0 + 0.05 * (y + 780.0), 0.34, rng)
        # Y-909 running back down the neck from under the head's film, above the gill
        for k in range(8):
            t = (k + rng.uniform(-0.3, 0.3)) / 7.0
            s0 = body_loft.s_of(-585.0, 3) + t * (body_loft.s_of(-585.0, 7) - body_loft.s_of(-585.0, 3))
            length = rng.uniform(60.0, 150.0) * (1.0 - 0.4 * abs(t - 0.4))
            body_loft.decal(mb, streak(-596.0, s0, length, rng.uniform(10.0, 18.0), rng.uniform(6.0, 20.0)),
                            side, "streak", lift=STREAK_LIFT)
        # wet sheen: long highlights pointed at both ends along the back's shoulder, where the key light
        # catches a wet tube, and one on the jaw (white strips mid-flank read as scratches)
        y = -545.0
        while y < 600.0:
            length = rng.uniform(170.0, 260.0) * (1.0 - 0.3 * max(0.0, y) / 600.0)
            s0 = 0.5 * (body_loft.s_of(y + 0.5 * length, 4) + body_loft.s_of(y + 0.5 * length, 5))
            body_loft.decal(mb, lens(y, s0, length, 7.0, rng.uniform(-4.0, 4.0)), side, "sheen_skin",
                            lift=SHEEN_LIFT)
            y += length + rng.uniform(130.0, 210.0)
        # None on the crown: on its ridge a lifted highlight floated over the outline side-on, and on the cheek
        # it lined up with the eye as a stroke through it. The film's own gloss (roughness 0.40) wets the head.
        js = 0.5 * (jaw_loft.s_of(-720.0, 3) + jaw_loft.s_of(-720.0, 4))
        jaw_loft.decal(mb, lens(-772.0, js, 90.0, 5.0, 8.0), side, "sheen", lift=SHEEN_LIFT)
        # the posterior nostril: a small dark pit above the front of the eye
        head_loft.decal(mb, blotch(EYE_Y - 22.0, eye_sv - 1.6 * e.size, 3.6, rng, n=6, rough=0.05),
                        side, "nostril_hole", lift=STREAK_LIFT)
    return gill_s


def _s_at(loft, y, z):
    """s round a loft's +X side where its surface is at height z (the first crossing from the top)."""
    a = loft.a_of(y)
    i, u = loft._iu(a)
    best = None
    for k in range(loft.m - 1):
        p0 = geo.lerp(loft.rings[i][k], loft.rings[i + 1][k], u)
        p1 = geo.lerp(loft.rings[i][k + 1], loft.rings[i + 1][k + 1], u)
        if min(p0[2], p1[2]) <= z <= max(p0[2], p1[2]) and abs(p1[2] - p0[2]) > 1e-9:
            t = (z - p0[2]) / (p1[2] - p0[2])
            c0 = loft.cum[i][k] * (1 - u) + loft.cum[i + 1][k] * u
            c1 = loft.cum[i][k + 1] * (1 - u) + loft.cum[i + 1][k + 1] * u
            best = c0 + (c1 - c0) * t
            break
    return best if best is not None else 0.0


def build(mb):
    body_loft = Loft(mb, KEY_STATIONS, half, body_w, part, caps=(False, True), name="body")
    start = len(mb.verts)
    head_loft = Loft(mb, HEAD_STATIONS, head_half, head_w, head_part, caps=(True, False), name="head")
    jaw_loft = Loft(mb, JAW_STATIONS, jaw_half, jaw_w, jaw_part, caps=(True, False), name="jaw")
    _teeth(mb)
    _throat(mb)
    _nostrils(mb)
    for e in EYES:
        e.build(mb)
    _brows(mb)
    _marks(mb, body_loft, head_loft, jaw_loft)
    _rest_gape(mb, start)
    _pharynx(mb)
    _drips(mb)


# ---------------------------------------------------------------- rig

def _zc(y):
    return 0.5 * (TOP(y) + BOTTOM(y))


def _bones():
    out = [dict(name="Root", head=(0, 0, 0), tail=(0, -60.0, 0))]
    pts = [(0.0, y, _zc(y)) for y in JOINT_YS]
    out += H.chain(SPINE, pts, parent="Root")
    out.append(dict(name="Head", head=(0.0, NECK, _zc(NECK)), tail=(0.0, HEAD_TIP, 0.0), parent=SPINE[0]))
    out.append(dict(name="Jaw", head=(0.0, HINGE[0], HINGE[1]), tail=(0.0, -790.0, MOUTH_Z(-790.0) - 14.0),
                    parent="Head"))
    py, pz = PHARYNX
    out.append(dict(name="Pharynx", head=(0.0, py + 10.0, pz + 9.0), tail=(0.0, py - 30.0, pz + 9.0),
                    parent="Head"))
    out.append(dict(name="PharynxJaw", head=(0.0, py + 12.0, pz - 9.0), tail=(0.0, py - 28.0, pz - 9.0),
                    parent="Pharynx"))
    for e in EYES:
        out += e.bones("Head")
        c = geo.add(e.base, geo.mul(e.v, 1.45 * e.size))
        out.append(dict(name="Brow" + e.L, head=c, tail=geo.add(c, (0.0, -8.0, 0.0)), parent="Head"))
    return out


BONES = _bones()

# ---------------------------------------------------------------- poses and sheets

pose = H.pose


def jaw(deg):
    """The jaw from its resting gape to `deg` degrees open in all (the rest is REST_GAPE)."""
    return {"Jaw": (deg - REST_GAPE, 0, 0)}


def lunge(t=1.0, gape=30.0):
    """The second jaws shoot forward out of the throat into the mouth by share t, and open by `gape`."""
    return {"Pharynx": {"loc": (0.0, -88.0 * t, -2.0 * t)}, "PharynxJaw": (gape, 0, 0)}


def brows(deg):
    """deg > 0 lowers the brows' front ends further (anger), < 0 lifts them."""
    out = {}
    for e in EYES:
        out["Brow" + e.L] = {"loc": (0.0, -0.2 * deg, -0.45 * deg)}  # down over the eye
    return out


def look(ahead=0.0, up=0.0):
    out = {}
    for e in EYES:
        out.update(e.gaze(ahead, up, room=0.14))
    return out


def s_curve(swing=40.0, pitch=6.0, waves=1.2, phase=0.0, start=2, sink=0.0):
    """A long S from SPINE[start] back. The body's heading swings `swing` degrees either side of straight back
    along a sine, so it snakes but keeps running away from the head (turning each bone by a sine instead adds
    the turns up and swings the body round); its height rises and falls by `pitch`, and `sink` tips it down
    as it goes, so the loops sit at different heights instead of lying in one flat ring."""
    names = SPINE[start:]
    n = len(names)
    out, prev_h, prev_p = {}, 0.0, 0.0
    for k, nm in enumerate(names):
        t = 2.0 * math.pi * waves * (k + 1) / n
        head = swing * math.sin(t + phase)
        pt = pitch * math.sin(0.7 * t + 1.1) + sink * (k + 1) / n
        out[nm] = (pt - prev_p, 0.0, head - prev_h)
        prev_h, prev_p = head, pt
    return out


def coil(turn=24.0, rise=0.0, start=2):
    """Coil the body: every spine bone from `start` on turns `turn` degrees about Z, pitching by `rise`."""
    return {nm: (rise, 0.0, turn) for nm in SPINE[start:]}


SWIM = H.wave(SPINE, 24.0, phase=0.4, waves=1.3, start=0.25)
COILED = pose(coil(23.0, -3.6, 3), {SPINE[0]: (-26.0, 0.0, -24.0), SPINE[1]: (14.0, 0.0, -20.0),
                                    SPINE[2]: (8.0, 0.0, 10.0), "Head": (20.0, 0.0, 26.0)}, jaw(30.0))
WRAPPED = pose({nm: (5.0 * (1 if k % 3 == 0 else -0.4), 0.0, 29.0) for k, nm in enumerate(SPINE[2:])},
               {SPINE[0]: (-14.0, 0, -18.0), SPINE[1]: (-10.0, 0, -12.0), "Head": (16.0, 0, 26.0)})
STRIKE = pose({SPINE[0]: (8.0, 0, 0), "Head": (-10.0, 0, 0)}, H.wave(SPINE[2:], 14.0, phase=1.4, waves=1.0),
              jaw(72.0), lunge(1.0, 34.0))
GAPE = pose({"Head": (-20.0, 0, 0)}, jaw(86.0))  # the "fully expanded jaw"
HANG = pose({nm: (2.5, 0, 0) for nm in SPINE}, {"Head": (16.0, 0, 0)}, jaw(46.0))  # after feeding: mouth open

def rear(lift):
    """The neck rears: Body1 tips the front three spine bones up by `lift` (the body behind drops away from the
    neck) and Body4 levels the rest."""
    return {SPINE[0]: (-lift, 0.0, 0.0), SPINE[3]: (lift, 0.0, 0.0)}


# The hero (v1's flat coil read as "an inflatable swim ring with a snake head on it"; v1.1's receding S, seen
# down its length, foreshortened into a stub): the neck rears out of a long S whose loops swing wide as they
# recede up and away to a curled tail; the head turns back to the camera (aimed by solving for the head's
# angles), mouth gaping and the second jaws lunging out of the throat, so you look straight into it.
RISEN = pose(rear(55.0), s_curve(swing=65.0, pitch=8.0, waves=1.2, phase=-0.6, start=4, sink=8.0),
             {"Head": (24.0, 0, 8.0)})
HERO = dict(pose=pose({"Root": (0, 0, 25)}, RISEN, jaw(62.0), lunge(1.0, 30.0)), focus=(-19, -213, -125),
            camera=dict(distance=1600.0, height=1010.0), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, SWIM), focus=(0, -200, 60), camera=dict(distance=1500.0, height=650.0))

CAMERA = dict(distance=2350.0, height=260.0, target=(0, 0, 0), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
VIEWS = [
    dict(ref="none.png", pose={"Root": (0, 0, -90)}, focus=(0, 0, 0), camera=dict(distance=2350.0, height=40.0)),
    dict(ref="none.png", pose={}, focus=(0, -60, 0), camera=dict(distance=1.0, height=2400.0)),
    dict(ref="none.png", pose=pose({"Root": (0, 0, 30)}, COILED), focus=(0, -150, 0),
         camera=dict(distance=1700.0, height=1100.0)),
]
SIDE_VIEW = 1
POSE_CAMERA = dict(distance=1900.0, height=1500.0, target=(0, -150, 0))
POSE_TESTS = [
    ("STRAIGHT", {"Root": (0, 0, 30)}),
    ("SWIM", pose({"Root": (0, 0, 30)}, SWIM)),
    ("COILED", pose({"Root": (0, 0, 30)}, COILED)),
    ("WRAPPED IN ITSELF", pose({"Root": (0, 0, 30)}, WRAPPED)),
    ("STRIKE", pose({"Root": (0, 0, 30)}, STRIKE)),
    ("HANGS WITH ITS MOUTH OPEN", pose({"Root": (0, 0, 30)}, HANG)),
]
_FACE = (0.0, -718.0, 0.0)
EXPRESSIONS = dict(base_pose={"Root": (-4, 0, 32)}, focus=_FACE, camera=dict(distance=330.0, height=50.0),
                   items=[("REST", {}), ("GLOWER", brows(10.0)), ("LOOKS AT YOU", look(1.0, 0.3)),
                          ("BITE", pose(jaw(60.0), brows(10.0))), ("FULLY EXPANDED JAW", GAPE),
                          ("SECOND JAWS", pose(jaw(70.0), lunge(1.0, 34.0), brows(6.0)))])
DETAILS = [
    dict(label="HEAD 3/4", pose={"Root": (-4, 0, 36)}, focus=(0, -700, 10), camera=dict(distance=340.0, height=60.0)),
    dict(label="SIDE OF THE HEAD", pose={"Root": (0, 0, -90)}, focus=(0, -690, 0),
         camera=dict(distance=330.0, height=16.0)),
    dict(label="FRONT", pose=pose(jaw(62.0), lunge(1.0, 30.0)), focus=(0, -770, -30),
         camera=dict(distance=330.0, height=70.0)),
    dict(label="SECOND JAWS", pose=pose({"Root": (-8, 0, 24)}, jaw(80.0), lunge(1.0, 36.0)),
         focus=(0, -720, -50), camera=dict(distance=230.0, height=40.0)),
    dict(label="GILL AND Y-909", pose={"Root": (0, 0, -70)}, focus=(40, -580, 0),
         camera=dict(distance=400.0, height=40.0)),
    dict(label="PATTERN AND FIN", pose={"Root": (0, 0, -60)}, focus=(0, 0, 60),
         camera=dict(distance=430.0, height=160.0)),
    dict(label="TAIL PADDLE", pose={"Root": (0, 0, -90)}, focus=(0, 700, 0), camera=dict(distance=420.0, height=30.0)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'serpent',
 'vertebrae': 30,
 'flesh': 'pale',
 'palette': {'bone': (232, 221, 190), 'bone_dark': (184, 172, 142)}}
