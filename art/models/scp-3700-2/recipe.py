"""SCP-3700-2, the hostile entity of the Seas of Orcadia: the boss at the ??? tier, in the advanced stud style.

Designed from the words of the SCP Wiki article (https://scp-wiki.wikidot.com/scp-3700, "SCP-3700 - Tides Of
War", by DrBleep per the Seas of Orcadia Hub's byline; CC BY-SA 3.0), never from images on the wiki. The article
describes SCP-3700-2 as a ray-finned fish that "closely resembles Eurypharynx pelecanoides" (the pelican eel),
"with the exception of 13 appendages encircling the middle section of its body", octopus-like tentacles "with
accompanying suckers" that "tuck into the entity's torso when not in use"; 32 km long, "the majority of its
length being composed of a whip-like tail ending in a sharpened point" (a "barbed tail" in the incident log),
about 1 km "from top to bottom" at its widest, with a mouth that reaches "3 km in depth when opened"; "black in
pigmentation, and bio-luminescent, with white, purple, and red luminescent lines forming the facsimile of a
man's face on either side of its torso"; a jaw that "opens, unhinged, revealing several rows of serrated
teeth"; a roar, high-energy sound and "streams of blue fire from its esophagus"; storms past category 5; and a
torso it can bend "in the semblance of a joint" to spin a maelstrom.

v4 (remade 2026-10-31, after the user's "they just look weird and not scary either", with six reference
pictures of SCP-3700 and SCP-1128; reference pictures supplied by the user (fan art), used for qualities only):
v1-v3 read as "a cartoon face in a hairdo": a round black head with a scowling emoji face of light, ringed by
13 tentacles. The fan art agrees on other qualities, and this version is built from them and from the article:
- Archetype: The Gulper of Storms (villain). Pure hunger and malice, a deep-sea horror rather than a cartoon:
  a head that is almost all mouth, a gape three times deeper than its body (the article's 3 km mouth on a 1 km
  body) that opens into a black void ringed with needle teeth, two tiny dead eyes glowing pale at the snout,
  and crimson veins burning under black skin.
- Signature: the crimson veins (GLOW_PARTS), a branching network of light over the head and neck, white-hot
  in the trunks and fading to purple in the twigs (the article's white, purple and red lines). On the side of
  the torso, just behind the neck, the veins knot into a gaunt, screaming face: two hollow sockets weeping
  purple tears and a mouth stretched open in an O. It's the article's "facsimile of a man's face", there to
  be noticed second (in the hero it's only a knot in the veins), never a cartoon.
- Shape: a very long black serpent. A gulper's head: a long tapering beak with a rounded snout and a tiny
  pale eye near its tip, the mouth running back to a hinge at the neck, the lower jaw a deep pouch that
  drops into a scoop and, unhinged, splits wide (JawL and JawR spread its halves, stretching the pouch
  between them); rows of thin crooked needle teeth along both jaws (an outer row and a shorter inner one:
  "several rows"); a thick neck, then a body tapering into a whip of a tail that ends in a barbed spear
  point with a red light, as a real gulper's tail tip glows. Fine bristles in two rows down the back; the 13
  appendages hang as long tendrils trailing under the middle of the body, suckers along them. Pushed: the
  body is a twelfth of its length tall (the article's is a thirty-second), the tendrils are long (the
  article's are tiny), and the jaws are a fifth of its length.
- Colours: black with a cold violet sheen and a dark slate belly; the gums dark crimson, the mouth's inside
  black-red into a black gullet; white teeth; pale glowing eyes with no pupil in black sockets; crimson veins.
  Surfaces: wet, inky skin (roughness 0.42, which keeps the studio horizon off its facets); the mouth's inside
  matte (0.7-0.85), so it stays a void instead of mirroring the sky; glossy teeth; horn bristles and barbs; the
  glowing parts matte so their colour holds.
- Left out: the blue fire, the sound, the storms and the maelstrom's water are effects; the tendrils don't
  fold into the torso (a TUCKED pose lays them along the belly instead); no lids or brows (a gulper has
  none, and dead eyes that never change are the point), so its expressions are its jaws and head.
- Scale: a stand-in diver (details only) floats beside the upper needles; each front needle is about six times
  the diver's height.

Size: 1,900 studs long. Macro studs K = 17 (the ??? tier's), one shared 138-stud tile. Axes: the head faces -Y,
+Z is up, 1 unit = 1 stud.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import h_scp as H  # noqa: E402
from studkit import body, geo, paint  # noqa: E402
from studkit import weights as W  # noqa: E402


NAME = "scp-3700-2"
OBJECT_NAME = "SCP3700_2"
PERSONALITY = ("The Gulper of Storms (villain): pure hunger and malice; a head that is almost all mouth, a gape "
               "three times deeper than its body opening into a black void ringed with needle teeth, tiny dead "
               "eyes glowing pale at the snout, and crimson veins burning under black skin")
CLASS = "boss"
TEXTURE_SIZE = 1024
SEED = 3702
K = 17.0  # macro studs: the ??? tier's (overnight brief)
TILE = (46.0) * 3  # one shared tile 3 times as wide as the overnight 46-stud tiles (retopo, 2026-10-31)
STUD_TILES = dict(size=TILE, parts=["skin", "back", "belly"], variants=1, seed=SEED, ngons=True)
GLOW_PARTS = ["vein", "vein_hot", "vein_cool", "eye_glow", "eye_core", "tail_glow"]
GLOW_STRENGTH = 0.7

PALETTE = {
    "skin": (26, 24, 34),          # black with a cold violet sheen
    "back": (20, 19, 27),
    "belly": (44, 39, 56),         # dark slate violet
    "gum": (104, 22, 42),          # dark crimson gums: the only flesh you see
    "palate": (30, 8, 20),         # the roof of the mouth, black-red
    "pouch_in": (14, 5, 13),       # the pouch's inside: as near black as the void it opens into
    "throat": (9, 3, 8),
    "gullet": (2, 1, 3),           # the void
    "tooth": (238, 236, 242),
    "tooth_side": (178, 176, 192),
    "bristle": (15, 14, 21),
    "tendril": (32, 29, 42),
    "sucker": (140, 112, 160),
    "vein": (222, 26, 54),         # crimson light under the skin
    "vein_hot": (255, 222, 226),   # the trunks' white-hot core
    "vein_cool": (156, 56, 214),   # purple, where the twigs fade out
    "socket": (8, 6, 10),
    "eye_glow": (206, 218, 196),   # pale, milky and dead: no pupil
    "eye_core": (255, 255, 238),
    "barb": (16, 14, 21),
    "tail_glow": (255, 46, 78),
}
PALETTE_PARTS = ["gum", "palate", "pouch_in", "throat", "gullet", "tooth", "tooth_side", "bristle", "tendril",
                 "sucker", "vein", "vein_hot", "vein_cool", "socket", "eye_glow", "eye_core", "barb", "tail_glow"]
WET = (0.0, 0.42)  # wet skin; 0.35 mirrored the studio horizon as white squares on big facets (scp-3000)
# The inside of the mouth is matte: wet, its big facets mirrored the studio's sky and the void came out grey.
MATERIALS = {"skin": WET, "back": WET, "belly": WET, "gum": (0.0, 0.5), "palate": (0.0, 0.7),
             "pouch_in": (0.0, 0.8), "throat": (0.0, 0.85), "gullet": "matte", "tooth": "gloss",
             "tooth_side": "gloss", "bristle": "shell", "tendril": WET, "sucker": (0.0, 0.5), "vein": (0.0, 0.6),
             "vein_hot": (0.0, 0.6), "vein_cool": (0.0, 0.6), "socket": "matte", "eye_glow": (0.0, 0.6),
             "eye_core": (0.0, 0.6), "barb": "shell", "tail_glow": (0.0, 0.6)}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.4, 0.9), drop=0.18, chance=1.0)
STAMPS = paint.scale_stamps({  # studs in the skin's own colour, about half see-through: a texture up close
    "skin": dict(field=dict(_FIELD), alpha=(0.55, 0.85)),
    "back": dict(field=dict(_FIELD), alpha=(0.55, 0.85)),
    "belly": dict(field=dict(_FIELD, fill=(0.3, 0.7)), alpha=(0.45, 0.70)),
}, K)
SHADE = paint.scale_shade(K, dict(variation=0.03))

curve = H.curve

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
    """h_scp.tiled_loft that keeps its rings, so markings can be laid flush on its facets: SCP-3000's Loft
    (its recipe, round 2), with the tile passed in. Markings are polygons in (y, s) on one side: y along the
    body, s the distance round the section from the half profile's first point."""

    def __init__(self, mb, key_stations, half_fn, weight_fn, part_fn, tile, caps=(True, True), name="body"):
        stations, counts, _ = body.refine(key_stations, half_fn, tile)
        seg_map = [k for k in range(len(counts)) for _ in range(counts[k])]
        capn = body.refine_caps(stations, half_fn, tile)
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

    def a_of(self, y):
        ys = self.ys
        if y <= ys[0]:
            return 0.0
        for i in range(len(ys) - 1):
            if ys[i] <= y <= ys[i + 1]:
                return i + (y - ys[i]) / max(ys[i + 1] - ys[i], 1e-9)
        return float(self.last)

    def s_of(self, y, k):
        """Distance round the section from its first point to original profile point k, at y."""
        i, u = self._iu(self.a_of(y))
        idx = self.orig[k]
        return self.cum[i][idx] * (1 - u) + self.cum[i + 1][idx] * u

    def s_at(self, y, z, k_from=0, k_to=None):
        """s on the +X side where the surface between original points k_from and k_to is at height z (the first
        crossing), or None."""
        a = self.a_of(y)
        i, u = self._iu(a)
        lo = self.orig[k_from]
        hi = self.orig[k_to] if k_to is not None else self.m - 1
        for k in range(lo, hi):
            p0 = geo.lerp(self.rings[i][k], self.rings[i + 1][k], u)
            p1 = geo.lerp(self.rings[i][k + 1], self.rings[i + 1][k + 1], u)
            if min(p0[2], p1[2]) <= z <= max(p0[2], p1[2]) and abs(p1[2] - p0[2]) > 1e-9:
                t = (z - p0[2]) / (p1[2] - p0[2])
                c0 = self.cum[i][k] * (1 - u) + self.cum[i + 1][k] * u
                c1 = self.cum[i][k + 1] * (1 - u) + self.cum[i + 1][k + 1] * u
                return c0 + (c1 - c0) * t
        return None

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

    def decal(self, mb, poly, side, part, lift, weight_fn=None):
        """A marking (a convex polygon of (y, s) points on one side) cut to every facet it crosses and laid flush
        on each, `lift` off the skin along its smoothed normal, so neighbouring pieces meet with no seam."""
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


# ---------------------------------------------------------------- the body

NECK = -490.0        # where Head meets Body1
BODY_FRONT = -522.0  # the body's front ring, hidden inside the head
TAIL_END = 905.0     # the body's last ring; the barbed point runs on to 952
HALF_W = curve([(-522.0, 48.0), (-490.0, 57.0), (-430.0, 60.0), (-340.0, 59.0), (-250.0, 56.0), (-150.0, 51.0),
                (-50.0, 45.0), (60.0, 39.0), (180.0, 32.0), (320.0, 25.0), (460.0, 18.5), (600.0, 12.5),
                (720.0, 8.5), (820.0, 5.6), (880.0, 4.0), (905.0, 3.0)])
TOP = curve([(-522.0, 62.0), (-490.0, 74.0), (-430.0, 77.0), (-340.0, 76.0), (-250.0, 72.0), (-150.0, 66.0),
             (-50.0, 58.0), (60.0, 50.0), (180.0, 41.0), (320.0, 32.0), (460.0, 24.0), (600.0, 16.5),
             (720.0, 11.0), (820.0, 7.5), (880.0, 5.2), (905.0, 3.8)])
BOTTOM = curve([(-522.0, -64.0), (-490.0, -76.0), (-430.0, -79.0), (-340.0, -78.0), (-250.0, -74.0),
                (-150.0, -67.0), (-50.0, -59.0), (60.0, -50.0), (180.0, -41.0), (320.0, -32.0), (460.0, -24.0),
                (600.0, -16.5), (720.0, -11.0), (820.0, -7.5), (880.0, -5.2), (905.0, -3.8)])


def half(st):
    """An eel's section, a little taller than wide: back, flank, belly."""
    w, top, bot = st["w"], st["top"], st["bottom"]
    h = top - bot
    zc = 0.5 * (top + bot)
    return [(0.30 * w, top), (0.70 * w, top - 0.08 * h), (0.95 * w, top - 0.27 * h), (1.00 * w, zc),
            (0.93 * w, bot + 0.25 * h), (0.66 * w, bot + 0.07 * h), (0.28 * w, bot)]


def _st(y):
    return dict(y=y, w=HALF_W(y), top=TOP(y), bottom=BOTTOM(y))


BODY_YS = [BODY_FRONT, NECK, -445.0, -400.0, -355.0, -310.0, -265.0, -220.0, -175.0, -130.0, -85.0, -40.0, 5.0,
           55.0, 108.0, 163.0, 220.0, 280.0, 342.0, 406.0, 472.0, 540.0, 608.0, 676.0, 742.0, 802.0, 852.0,
           886.0, TAIL_END]
KEY_STATIONS = [_st(y) for y in BODY_YS]
BODY = body.Body(KEY_STATIONS, half)

SPINE = ["Body%d" % (k + 1) for k in range(16)]
JOINT_YS = [NECK + (900.0 - NECK) * k / 16.0 for k in range(17)]  # bone k runs JOINT_YS[k] -> JOINT_YS[k + 1]
CHAIN = ["Head"] + SPINE
CHAIN_JOINTS = JOINT_YS[:-1]


def body_w(p, *_):
    return W.chain(p[1], CHAIN, CHAIN_JOINTS, 30.0)


def spine_at(y):
    """The spine bone that carries a point at y."""
    k = sum(1 for j in JOINT_YS[1:-1] if y >= j)
    return SPINE[k]


def _zc(y):
    return 0.5 * (TOP(y) + BOTTOM(y))


def part(kind, k, a, b, pts):
    if kind == "cap":
        return "skin"
    if kind == "top" or k == 0:
        return "back"
    if kind == "bottom" or k >= 4:
        return "belly"
    return "skin"


# ---------------------------------------------------------------- the head: almost all mouth

SNOUT, EYE_Y, CORNER, HEAD_END = -950.0, -902.0, -575.0, NECK
HINGE = (-552.0, -30.0)  # (y, z): the jaw swings from the back of the skull, behind the mouth's corner
REST_GAPE = 9.0          # the gulper's mouth hangs a little open: needles always showing
MOUTH_Z = curve([(-950.0, 4.0), (-900.0, 2.0), (-800.0, -3.0), (-700.0, -8.0), (CORNER, -14.0)])
HEAD_W = curve([(-950.0, 4.0), (-947.0, 11.0), (-940.0, 18.0), (-928.0, 24.0), (-910.0, 28.0), (-885.0, 31.0),
                (-850.0, 34.0), (-800.0, 38.0), (-740.0, 42.0), (-680.0, 47.0), (-620.0, 51.0), (-575.0, 54.0),
                (-530.0, 56.5), (-490.0, 57.8)])
HEAD_TOP = curve([(-950.0, 8.0), (-947.0, 16.0), (-940.0, 25.0), (-928.0, 32.0), (-910.0, 38.0), (-885.0, 42.0),
                  (-850.0, 45.0), (-800.0, 49.0), (-740.0, 54.0), (-680.0, 59.0), (-620.0, 65.0), (-575.0, 70.0),
                  (-530.0, 72.6), (-490.0, 74.8)])
HEAD_BOT = curve([(-948.0, -2.0), (-943.0, -11.0), (-934.0, -24.0), (-918.0, -40.0), (-895.0, -58.0),
                  (-862.0, -79.0), (-815.0, -102.0), (-755.0, -121.0), (-690.0, -131.0), (-630.0, -130.0),
                  (-585.0, -118.0), (-552.0, -100.0), (-522.0, -84.0), (-490.0, -78.0)])  # the pouch's keel


def head_half(st):
    """The upper jaw, above the mouth line: crown, cheek, lip, the gum just inside it, then the palate vaulted
    high, so the shut mouth holds the teeth and the open one is a cavern."""
    w, top, m = st["w"], st["top"], st["m"]
    d = max(top - m, 2.0)
    return [(0.40 * w, top), (0.78 * w, top - 0.10 * d), (0.98 * w, top - 0.42 * d), (1.00 * w, m + 0.16 * d),
            (0.94 * w, m), (0.80 * w, m - 0.02 * d), (0.62 * w, m + 0.22 * d), (0.25 * w, m + 0.36 * d)]


def jaw_half(st):
    """The lower jaw, below the mouth line: the pouch's deep floor, the gum, the lip, then the pouch's side and
    keel. Its walls are thin, so the open pouch is a deep scoop."""
    w, m, bot = 0.95 * st["w"], st["m"], st["bottom"]
    d = max(m - bot, 2.0)
    return [(0.25 * w, m - 0.62 * d), (0.62 * w, m - 0.48 * d), (0.80 * w, m + 0.02 * d), (0.94 * w, m),
            (1.00 * w, m - 0.20 * d), (1.06 * w, m - 0.55 * d), (0.82 * w, m - 0.87 * d), (0.32 * w, bot)]


def _hst(y):
    return dict(y=y, w=HEAD_W(y), top=HEAD_TOP(y), bottom=HEAD_BOT(y), m=MOUTH_Z(min(y, CORNER)))


HEAD_STATIONS = [_hst(y) for y in (SNOUT, -947.0, -941.0, -932.0, -919.0, -902.0, -880.0, -850.0, -810.0, -762.0,
                                   -710.0, -658.0, -612.0, CORNER, -545.0, -518.0, HEAD_END)]
HEAD_BODY = body.Body(HEAD_STATIONS, head_half)
JAW_STATIONS = [_hst(y) for y in (-948.0, -944.0, -937.0, -926.0, -910.0, -888.0, -860.0, -822.0, -778.0, -730.0,
                                  -680.0, -630.0, CORNER, -548.0, -518.0, HEAD_END)]
CHIN = -948.0


def head_w(p, *_):
    return body_w(p)


def jaw_share(y):
    """How much of a jaw point follows the Jaw bone: all of it to just behind the corner, none by the neck."""
    return 1.0 - W.ramp(y, CORNER + 4.0, -526.0)


def spread_share(p):
    """How much of a lower-jaw point follows its side's spreading bone (JawL, JawR): the rims at mid-jaw all of it,
    the chin and the hinge none, and the floor's middle none, so the open pouch stretches wide between them."""
    y, x = p[1], abs(p[0])
    t = min(1.0, max(0.0, (HINGE[0] - y) / (HINGE[0] - CHIN)))  # 0 at the hinge, 1 at the chin
    along = math.sin(math.pi * t ** 0.85) ** 0.8
    w = max(HEAD_W(y), 1.0)
    across = W.smoothstep((x / w - 0.18) / 0.55)
    return along * across


def jaw_w(p, *_):
    f = spread_share(p)
    side = "JawL" if p[0] > 0 else "JawR"
    wj = W.mix(({"Jaw": 1.0}, 1.0 - f), ({side: 1.0}, f)) if f > 1e-3 else {"Jaw": 1.0}
    t = jaw_share(p[1])
    return W.mix((wj, t), (body_w(p), 1.0 - t)) if t < 1.0 else wj


def head_part(kind, k, a, b, pts):
    y = 0.5 * (a["y"] + b["y"])
    inside = "palate" if y < CORNER + 2.0 else "throat"
    if kind == "cap":
        return "skin"
    if kind == "bottom" or (kind == "side" and k >= 5):
        return inside
    if kind == "side" and k == 4:
        return "gum" if y < CORNER + 2.0 else "throat"
    if kind == "top" or (kind == "side" and k == 0):
        return "back"
    return "skin"


def jaw_part(kind, k, a, b, pts):
    y = 0.5 * (a["y"] + b["y"])
    front = y < CORNER + 2.0
    if kind == "cap":
        return "skin"
    if kind == "top" or (kind == "side" and k <= 1):
        return "pouch_in" if front else "throat"
    if kind == "side" and k == 2:
        return "gum" if front else "throat"
    if kind == "bottom" or (kind == "side" and k >= 5):
        return "belly"
    return "skin"


def needle(mb, root, down, out, width, height, weights, lean=None, sink=0.15, parts=("tooth", "tooth_side")):
    """A needle: a three-sided spike, its base sunk into the skin (so no base face is needed), the side facing
    `out` in parts[0]. 3 triangles. Teeth, bristles, barbs."""
    d = geo.norm(down)
    o = geo.norm(geo.sub(out, geo.mul(d, geo.dot(out, d))))
    a = geo.cross(d, o)
    base_c = geo.sub(root, geo.mul(d, sink * height))
    r = 0.5 * width
    base = [geo.add(base_c, geo.add(geo.mul(o, r * math.cos(t)), geo.mul(a, r * math.sin(t))))
            for t in (math.radians(60.0), math.radians(180.0), math.radians(300.0))]
    tip = geo.add(root, geo.mul(d, height))
    if lean is not None:
        tip = geo.add(tip, lean)
    w = weights if callable(weights) else (lambda p, w=weights: w)
    bi = [mb.vert(p, w(p)) for p in base]
    ti = mb.vert(tip, w(tip))
    inside = geo.lerp(base_c, tip, 0.25)
    for k in range(3):
        j = (k + 1) % 3
        mid = geo.centroid([base[k], base[j], tip])
        pt = parts[0] if geo.dot(geo.sub(mid, inside), o) > 0.2 * r else parts[1]
        mb.face([bi[k], bi[j], ti], pt, inside=inside, prism="needle")


def _rest_gap(y):
    """How far the lips stand apart at y once the rest gape is hung (studs, roughly)."""
    return max(0.0, (HINGE[0] - y)) * math.sin(math.radians(REST_GAPE))


def _teeth(mb):
    """Several rows of needle teeth along both jaws, crooked and splayed: an outer row and a shorter inner one in
    each, the lower rows set between the upper ones. Longest at the front, short by the corner, and never longer
    than the other jaw's hollow can take when the mouth shuts."""
    rng = random.Random(SEED + 7)
    y0, y1 = -936.0, CORNER - 16.0
    for s in (1, -1):
        for row, (n, xin, scale) in enumerate(((18, 0.90, 1.0), (13, 0.78, 0.62))):
            for upper in (True, False):
                for k in range(n):
                    t = (k + (0.0 if upper else 0.5) + (0.25 if row else 0.0)) / (n - 0.5)
                    if t > 1.0:
                        continue
                    y = y0 + (y1 - y0) * t
                    st = _hst(y)
                    jw = 0.95 if not upper else 1.0
                    x = s * xin * st["w"] * jw
                    m = st["m"]
                    cavity = 0.62 * (m - st["bottom"]) if upper else 0.36 * (st["top"] - m)
                    h = (34.0 - 15.0 * t) * scale * rng.uniform(0.84, 1.14)
                    h = min(h, 0.95 * cavity + 0.6 * _rest_gap(y))
                    rake = rng.uniform(-0.12, 0.18)
                    splay = rng.uniform(-0.14, 0.10)
                    down = (s * (-0.16 + splay), 0.20 + rake, -1.0 if upper else 1.0)
                    root = (x, y, m + (-1.0 if upper else 1.0))
                    wts = {"Head": 1.0} if upper else jaw_w(root)
                    needle(mb, root, down, (s, 0.0, 0.0), (9.0 - 3.0 * t) * (0.8 + 0.2 * scale), h, wts)


def _throat(mb):
    """The inside past the mouth's corner: a throat narrowing into a black gullet. Faces point inward (seen from
    inside); the floor follows the jaw by its share, less the deeper it is."""
    st = _hst(CORNER)
    m = st["m"]
    up0 = 0.36 * (st["top"] - m)
    down0 = 0.62 * (m - st["bottom"])
    rings = [(CORNER - 2.0, 0.60 * st["w"], up0, down0, 1.0, "throat"),
             (-560.0, 32.0, 26.0, 40.0, 0.7, "throat"),
             (-542.0, 23.0, 18.0, 27.0, 0.35, "gullet"),
             (-526.0, 12.0, 9.0, 14.0, 0.1, "gullet"),
             (-516.0, 4.0, 3.0, 5.0, 0.0, None)]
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
    for r, (_y, _w, _u, _d, _s, part_) in enumerate(rings[:-1]):
        axis = geo.lerp(centres[r], centres[r + 1], 0.5)
        for k in range(n):
            q = [rows[r][k], rows[r][(k + 1) % n], rows[r + 1][(k + 1) % n], rows[r + 1][k]]
            mid = geo.centroid([mb.verts[i] for i in q])
            mb.face(q, part_, outward=geo.sub(axis, mid))  # seen from inside
    mb.face(rows[-1], "gullet", outward=(0.0, -1.0, 0.0))
    geo.unify_winding(mb, range(start, len(mb.faces)),
                      lambda fi, pts: geo.sub((0.0, geo.centroid(pts)[1], m), geo.centroid(pts)))


def _open_prism(mb, outline, offset, weights, part, name):
    """A plate: its outline extruded by `offset`, with walls and a front but no back (the back is sunk in the
    head, where no one sees it)."""
    n = len(outline)
    w = weights if callable(weights) else (lambda p, w=weights: w)
    bot = [mb.vert(p, w(p)) for p in outline]
    top = [mb.vert(geo.add(p, offset), w(geo.add(p, offset))) for p in outline]
    inside = geo.add(geo.centroid(outline), geo.mul(offset, 0.5))
    for i in range(n):
        j = (i + 1) % n
        mb.face([bot[i], bot[j], top[j], top[i]], part, inside=inside, prism=name)
    mb.face(top, part, inside=inside, prism=name)


def _disc(c, u, v, r, n, start=0.5):
    return [geo.add(c, geo.add(geo.mul(u, r * math.cos(2.0 * math.pi * (k + start) / n)),
                               geo.mul(v, r * math.sin(2.0 * math.pi * (k + start) / n)))) for k in range(n)]


EYE_R = 11.0


def _eye_frame(s):
    st = _hst(EYE_Y)
    z = st["m"] + 0.58 * (st["top"] - st["m"])
    p, n = HEAD_BODY.surface_frame(EYE_Y, z, side=s)
    out = geo.norm(geo.add(n, (0.0, -0.35, 0.12)))
    up = geo.norm(geo.sub((0.0, 0.0, 1.0), geo.mul(out, out[2])))
    u = geo.cross(up, out)
    return p, out, u, up


def _eyes(mb):
    """A small pale eye on each side near the snout, glowing, with no pupil and no lid: a milky dome set in a black
    socket that stands a little proud of the skin, its bright core off centre toward the snout."""
    w = {"Head": 1.0}
    for s in (1, -1):
        p, o, u, v = _eye_frame(s)
        base = geo.sub(p, geo.mul(o, 5.0))
        _open_prism(mb, _disc(base, u, v, EYE_R * 1.32, 8), geo.mul(o, 7.0), w, "socket", "eye")
        front = geo.add(base, geo.mul(o, 7.2))
        fwd = geo.norm(geo.sub((0.0, -1.0, 0.0), geo.mul(o, -o[1])))
        top = geo.add(geo.add(front, geo.mul(o, 0.32 * EYE_R)), geo.mul(fwd, 0.12 * EYE_R))
        ids0 = [mb.vert(q, w) for q in _disc(front, u, v, EYE_R, 10)]
        ids1 = [mb.vert(q, w) for q in _disc(top, u, v, 0.56 * EYE_R, 10)]
        inside = geo.sub(front, geo.mul(o, 3.0))
        for k in range(10):
            j = (k + 1) % 10
            mb.face([ids0[k], ids0[j], ids1[j], ids1[k]], "eye_glow", inside=inside, prism="eye")
        mb.face(ids1, "eye_core", outward=o, prism="eye")


def _rest_gape(mb, start):
    """Hang the jaw open by REST_GAPE about the hinge: everything on the lower jaw turns by its share of it (Jaw rx
    > 0 opens: the front swings down). JawL and JawR ride Jaw, so they count as Jaw here."""
    hy, hz = HINGE
    a = math.radians(REST_GAPE)
    c, s = math.cos(a), math.sin(a)
    for i in range(start, len(mb.verts)):
        wt = mb.weights[i]
        f = wt.get("Jaw", 0.0) + wt.get("JawL", 0.0) + wt.get("JawR", 0.0)
        if f > 0:
            x, y, z = mb.verts[i]
            dy, dz = y - hy, z - hz
            mb.verts[i] = (x, hy + dy + f * (dy * c - dz * s - dy), hz + dz + f * (dy * s + dz * c - dz))


# ---------------------------------------------------------------- bristles, tendrils and the barbed tail

BRISTLE_H = curve([(-660.0, 18.0), (-560.0, 40.0), (-470.0, 52.0), (-300.0, 54.0), (-100.0, 48.0), (150.0, 38.0),
                   (400.0, 28.0), (600.0, 19.0), (760.0, 10.0)])


def _top_at(y):
    """The top of the back at y, its half width there, and the weights of a point on it."""
    if y < HEAD_END:
        st = _hst(y)
        return st["top"], 0.40 * st["w"], head_w
    st = BODY.params_at(y)
    return st["top"], 0.30 * st["w"], body_w


def _bristles(mb):
    """Fine bristles in two staggered rows down the back, from the back of the skull to the tail, leaning back and
    splayed a little: a ragged crest that breaks the outline."""
    rng = random.Random(SEED + 11)
    y, k = -660.0, 0
    while y < 770.0:
        s = 1 if k % 2 == 0 else -1
        top, hw, wf = _top_at(y)
        x = s * 0.55 * hw
        root = (x, y, top - 1.0)
        h = BRISTLE_H(y) * rng.uniform(0.72, 1.22)
        down = (s * rng.uniform(0.12, 0.40), rng.uniform(0.50, 0.85), 1.0)
        width = max(3.0, 0.16 * BRISTLE_H(y))
        needle(mb, root, down, (s, 0.0, 0.0), width, h, wf(root), sink=0.25, parts=("bristle", "bristle"))
        y += max(8.0, 0.26 * BRISTLE_H(y)) * rng.uniform(0.8, 1.2)
        k += 1


N_TENT = 13
TENT_YS = [-330.0 + 24.0 * k for k in range(N_TENT)]
TENT_ANG = [0.0, 52.0, -52.0, 24.0, -78.0, 78.0, -24.0, 44.0, -44.0, 10.0, -64.0, 64.0, -10.0]  # from the belly
TENT_SEGS = 7


def _frames(path, ref=(0.0, 0.0, 1.0)):
    """Twist-free frames along a polyline: (tangent, u, v) per point (e_mythic.frames)."""
    n = len(path)
    tans = [geo.norm(geo.sub(path[min(n - 1, i + 1)], path[max(0, i - 1)])) for i in range(n)]
    u = geo.sub(ref, geo.mul(tans[0], geo.dot(ref, tans[0])))
    if geo.length(u) < 1e-6:
        u = geo.sub((1.0, 0.0, 0.0), geo.mul(tans[0], tans[0][0]))
    u = geo.norm(u)
    out = []
    for t in tans:
        u = geo.norm(geo.sub(u, geo.mul(t, geo.dot(u, t))))
        out.append((t, u, geo.cross(t, u)))
    return out


def _tendril_path(k):
    """Tendril k: rooted round the belly and lower flanks of the middle of the body, it leaves the skin, then
    hangs and sweeps back in a slow curve, swaying a little. Returns (points, radii)."""
    rng = random.Random(SEED + 100 + k)
    y0, th = TENT_YS[k], math.radians(TENT_ANG[k])
    st = BODY.params_at(y0)
    w, hh, zc = st["w"], 0.5 * (st["top"] - st["bottom"]), 0.5 * (st["top"] + st["bottom"])
    root = (0.86 * w * math.sin(th), y0, zc - 0.86 * hh * math.cos(th))
    out = geo.norm((math.sin(th) / w, 0.0, -math.cos(th) / hh))
    back, down = (0.0, 1.0, 0.0), (0.0, 0.0, -1.0)
    side = geo.norm(geo.cross(back, out)) if abs(geo.dot(back, out)) < 0.99 else (1.0, 0.0, 0.0)
    length = rng.uniform(380.0, 560.0)
    phase = rng.uniform(0.0, 2.0 * math.pi)
    n = TENT_SEGS
    pts, p = [root], root
    for i in range(n):
        t = (i + 0.5) / n * length
        f = t / length
        d = geo.add(geo.mul(out, max(0.0, 0.8 - t / 70.0)), geo.mul(down, 0.85 - 0.55 * f))
        d = geo.add(d, geo.mul(back, 0.50 + 0.55 * f))
        d = geo.add(d, geo.mul(side, 0.32 * math.sin(2.0 * math.pi * t / 460.0 + phase)))
        p = geo.add(p, geo.mul(geo.norm(d), length / n))
        pts.append(p)
    radii = [13.0 * (1.0 - 0.85 * (i / n)) ** 0.85 for i in range(n + 1)]
    return pts, radii


TENDRILS = [_tendril_path(k) for k in range(N_TENT)]
TENT_MID = 3  # the path point where a tendril's second bone starts


def _tendril_w(k, f, p):
    a, b = "Tent%da" % (k + 1), "Tent%db" % (k + 1)
    if f < 0.10:
        t = W.smoothstep(f / 0.10)
        return W.mix((body_w(p), 1.0 - t), ({a: 1.0}, t))
    if f < 0.25:
        return {a: 1.0}
    if f > 0.66:
        return {b: 1.0}
    t = W.smoothstep((f - 0.25) / 0.41)  # a wide blend, so a curl bends it along its length, not at a knee
    return W.mix(({a: 1.0}, 1.0 - t), ({b: 1.0}, t))


def _tendrils(mb):
    """The 13 appendages as tendrils: five-sided tubes tapering to a point, with a row of suckers along the side
    that faces forward and down, toward what they grab."""
    sides = 5
    for k, (path, radii) in enumerate(TENDRILS):
        fr = _frames(path)
        n = len(path) - 1
        rings = []
        for i, (c, (_t, u, v)) in enumerate(zip(path, fr)):
            r = radii[i]
            rings.append([geo.add(c, geo.add(geo.mul(u, r * math.cos(2.0 * math.pi * (j + 0.5) / sides)),
                                             geo.mul(v, r * math.sin(2.0 * math.pi * (j + 0.5) / sides))))
                          for j in range(sides)])
        rows = [[mb.vert(q, _tendril_w(k, i / n, q)) for q in ring] for i, ring in enumerate(rings)]
        for i in range(n):
            axis = geo.lerp(path[i], path[i + 1], 0.5)
            for j in range(sides):
                jj = (j + 1) % sides
                mb.face([rows[i][j], rows[i][jj], rows[i + 1][jj], rows[i + 1][j]], "tendril", inside=axis,
                        prism="tendril")
        tip = geo.add(path[-1], geo.mul(fr[-1][0], 2.0 * radii[-1] + 6.0))
        ti = mb.vert(tip, _tendril_w(k, 1.0, tip))
        for j in range(sides):
            mb.face([rows[-1][j], rows[-1][(j + 1) % sides], ti], "tendril", inside=path[-1], prism="tendril")
        want = geo.norm((0.0, -0.55, -0.85))
        for i in (1, 3, 5):  # suckers, each flush on the face of its segment that looks most forward and down
            best = None
            for j in range(sides):
                jj = (j + 1) % sides
                quad = [rings[i][j], rings[i][jj], rings[i + 1][jj], rings[i + 1][j]]
                nrm = geo.norm(geo.newell(quad))
                if geo.dot(nrm, geo.sub(geo.centroid(quad), geo.lerp(path[i], path[i + 1], 0.5))) < 0:
                    nrm = geo.mul(nrm, -1.0)
                if best is None or geo.dot(nrm, want) > best[0]:
                    best = (geo.dot(nrm, want), quad, nrm)
            _d, quad, nrm = best
            ctr = geo.add(geo.centroid(quad), geo.mul(nrm, 0.6))
            along = geo.norm(geo.sub(geo.lerp(quad[2], quad[3], 0.5), geo.lerp(quad[0], quad[1], 0.5)))
            across = geo.norm(geo.cross(nrm, along))
            wide = 0.5 * (math.dist(quad[0], quad[1]) + math.dist(quad[2], quad[3]))
            ring = [geo.add(ctr, geo.add(geo.mul(along, 0.46 * wide * math.cos(2.0 * math.pi * q / 6)),
                                         geo.mul(across, 0.36 * wide * math.sin(2.0 * math.pi * q / 6))))
                    for q in range(6)]
            mb.face([mb.vert(q, _tendril_w(k, (i + 0.5) / n, q)) for q in ring], "sucker", outward=nrm,
                    prism="sucker")


def _tail(mb):
    """The whip's sharpened point: a flat arrowhead with two pairs of barbs hooked back, and a red light at its
    tip, as a real gulper's tail tip glows."""
    wts = {SPINE[-1]: 1.0}
    c = [(0.0, 888.0, 0.0), (13.0, 914.0, 0.0), (0.0, 952.0, 0.0), (-13.0, 914.0, 0.0)]
    top, bot = (0.0, 912.0, 6.0), (0.0, 912.0, -6.0)
    ids = [mb.vert(p, wts) for p in c]
    it, ib = mb.vert(top, wts), mb.vert(bot, wts)
    mid = (0.0, 914.0, 0.0)
    for i in range(4):
        j = (i + 1) % 4
        mb.face([ids[i], ids[j], it], "barb", inside=mid, prism="tail")
        mb.face([ids[j], ids[i], ib], "barb", inside=mid, prism="tail")
    for y, length in ((900.0, 26.0), (922.0, 20.0)):
        for s in (1, -1):
            needle(mb, (s * 4.0, y, 0.0), (s * 0.9, 0.75, 0.0), (0.0, 0.0, 1.0), 7.0, length, wts, sink=0.3,
                   parts=("barb", "barb"))
    glow = [(0.0, 936.0, 0.0), (6.0, 944.0, 0.0), (0.0, 958.0, 0.0), (-6.0, 944.0, 0.0)]
    gi = [mb.vert(p, wts) for p in glow]
    gt, gb = mb.vert((0.0, 944.0, 3.5), wts), mb.vert((0.0, 944.0, -3.5), wts)
    gm = (0.0, 945.0, 0.0)
    for i in range(4):
        j = (i + 1) % 4
        mb.face([gi[i], gi[j], gt], "tail_glow", inside=gm, prism="tail")
        mb.face([gi[j], gi[i], gb], "tail_glow", inside=gm, prism="tail")


# ---------------------------------------------------------------- the veins and the face in them

VEIN_LIFT = {"vein_cool": 1.2, "vein": 1.7, "vein_hot": 2.4}
VEIN_SOURCE = (-506.0, 6.0)   # where the network wells up: the side of the neck, behind the jaw's hinge
FACE_Y, FACE_Z = -385.0, 2.0  # the face in the veins, on the side of the torso just behind the neck


def _region(y, z):
    """Which loft carries a side-drawing point (y, z) on its flank; None off the skin (over the top, under the
    belly, in the mouth)."""
    if y < HEAD_END:
        st = _hst(y)
        m = MOUTH_Z(min(y, CORNER))
        if z >= m + 6.0:
            return "head" if z <= st["top"] - 3.0 else None
        lo = m - 0.24 * (m - st["bottom"])
        return "jaw" if st["bottom"] + 14.0 <= z <= lo and y > -935.0 else None
    st = BODY.params_at(y)
    return "body" if 0.90 * st["bottom"] <= z <= 0.94 * st["top"] else None


def _crack(rng, p, ang, n, step, width, depth, out, fork=0.45, jitter=0.40):
    """A vein like a crack or a bolt of lightning: n steps of about `step` from p, heading `ang` (radians in the side
    drawing: 0 runs back along the body, pi/2 up), turning a little at each, narrowing as it goes and forking now
    and then. A step that would leave the skin turns back onto it, or the vein ends. Forks are narrower; the
    finest (depth 2) are purple. Segments are (p, q, width at p, width at q, depth)."""
    w = width
    for i in range(n):
        ang += rng.uniform(-jitter, jitter)
        L = step * rng.uniform(0.8, 1.2)
        for turn in (0.0, 0.35, -0.35, 0.7, -0.7, 1.05, -1.05):
            q = (p[0] + L * math.cos(ang + turn), p[1] + L * math.sin(ang + turn))
            if _region(*q) is not None:
                ang += turn
                break
        else:
            return
        w1 = w * 0.86
        out.append((p, q, w, w1, depth))
        if depth < 2 and i < n - 1 and rng.random() < fork:
            side = rng.choice((-1.0, 1.0))
            _crack(rng, q, ang + side * rng.uniform(0.55, 1.1), max(1, (n - i) // 2 + rng.randint(0, 1)),
                   step * 0.78, w1 * 0.66, depth + 1, out, fork=fork * 0.8, jitter=jitter)
        p, w = q, w1


def _ring(rng, cy, cz, ry, rz, n=7, droop=0.0, jit=0.12):
    """An irregular closed loop in the side drawing (the scream): n jittered points round (cy, cz), its lower half
    pulled down by `droop`. Yields its run of points."""
    pts = []
    for k in range(n + 1):
        a = 2.0 * math.pi * k / n
        r = 1.0 + rng.uniform(-jit, jit) if 0 < k < n else 1.0
        y, z = ry * r * math.cos(a), rz * r * math.sin(a)
        if z < 0:
            z *= 1.0 + droop
        pts.append((cy + y, cz + z))
    yield pts


def _veins_side(rng):
    """The network on one side as segments, in a side drawing (y along the body, z up). It wells up on the neck
    behind the jaw's hinge and cracks outward like lightning: forward over the temple toward the eye and along
    the cheek, up over the nape, down onto the pouch behind the corner and the throat, and back along the
    torso into the face. The face is drawn by veins that run on past it: a brow arc dipping at the bridge,
    an arc under each eye that weeps down the cheek, a nose, and a mouth stretched open in a scream; the eyes
    are the dark hollows the veins leave."""
    out = []
    p = VEIN_SOURCE
    for ang, n, width in ((math.pi - 0.20, 10, 10.0),      # over the temple, toward the eye
                          (math.pi + 0.05, 7, 8.5),        # along the cheek, above the lip
                          (0.5 * math.pi + 0.45, 3, 7.5),  # up over the nape
                          (math.pi + 0.95, 4, 7.5),        # down onto the pouch, behind the corner
                          (-0.5 * math.pi + 0.3, 3, 7.5),  # down the throat
                          (0.30, 3, 9.0),                  # back along the torso, into the face's brow
                          (-0.35, 4, 7.5)):                # back and down, under the face
        _crack(rng, p, ang, n, 30.0, width, 0, out)
    fy, fz = FACE_Y, FACE_Z

    def F(pts):
        return [(fy + a, fz + b) for a, b in pts]

    face = [
        (F([(-62.0, 24.0), (-46.0, 40.0), (-24.0, 42.0), (-7.0, 31.0), (7.0, 31.0), (24.0, 42.0), (46.0, 40.0),
            (62.0, 24.0)]), 6.5, 1),                                                  # the brow
        (F([(-56.0, 22.0), (-46.0, 7.0), (-31.0, 1.0), (-17.0, 4.0), (-9.0, 15.0), (-8.0, 26.0)]), 5.5, 1),
        (F([(56.0, 22.0), (46.0, 7.0), (31.0, 1.0), (17.0, 4.0), (9.0, 15.0), (8.0, 26.0)]), 5.5, 1),  # sockets
        (F([(-35.0, 1.0), (-40.0, -22.0), (-35.0, -50.0)]), 4.5, 2),                  # the tears
        (F([(35.0, 1.0), (40.0, -22.0), (35.0, -50.0)]), 4.5, 2),
        (F([(0.0, 30.0), (2.0, 12.0), (-1.0, -4.0)]), 5.0, 1),                        # the nose
        (F([(-1.0, -4.0), (-7.0, -9.0)]), 4.0, 1),
        (F([(-1.0, -4.0), (6.0, -9.0)]), 4.0, 1),
    ]
    for pts in _ring(rng, fy, fz - 38.0, 15.0, 21.0, n=10, droop=0.12, jit=0.08):  # the scream, stretched open
        face.append((pts, 6.0, 1))
    for pts, width, depth in face:
        for p0, q0 in zip(pts, pts[1:]):
            out.append((p0, q0, width, width, depth))
    for start, ang, n in (((fy - 62.0, fz + 24.0), math.pi - 0.5, 3), ((fy + 62.0, fz + 24.0), 0.5, 3),
                          ((fy - 15.0, fz - 38.0), math.pi + 0.5, 2), ((fy + 15.0, fz - 38.0), -0.5, 2),
                          ((fy, fz - 64.0), -0.5 * math.pi + 0.2, 2), ((fy, fz + 36.0), 0.5 * math.pi, 2)):
        _crack(rng, start, ang, n, 24.0, 5.5, 1, out)  # the face bleeds out into the network
    return out


def _veins(mb, lofts):
    """Lay each side's network on the lofts' facets: crimson, the first strokes from the source with a white-hot
    core, the finest forks purple (the article's white, purple and red lines). Each segment goes on the loft
    under its middle."""
    for side in (1, -1):
        rng = random.Random(SEED + (21 if side > 0 else 57))
        for (p, q, w0, w1, depth) in _veins_side(rng):
            mid = (0.5 * (p[0] + q[0]), 0.5 * (p[1] + q[1]))
            region = _region(*mid)
            if region is None:
                continue
            loft = lofts[region]
            k_from, k_to = {"head": (0, 4), "jaw": (3, 7), "body": (0, 6)}[region]
            s0 = loft.s_at(p[0], p[1], k_from, k_to)
            s1 = loft.s_at(q[0], q[1], k_from, k_to)
            if s0 is None or s1 is None:
                continue
            near = math.dist(p, VEIN_SOURCE) < 75.0 and depth == 0
            parts = ["vein_cool"] if depth >= 2 else (["vein", "vein_hot"] if near else ["vein"])
            for pt in parts:
                k = 0.32 if pt == "vein_hot" else 1.0
                loft.decal(mb, _band((p[0], s0), (q[0], s1), k * w0, k * w1), side, pt, VEIN_LIFT[pt])


def _band(a, b, w0, w1):
    """A band from a to b in (y, s), w0 wide at a and w1 at b, running a little past both ends so bends close up."""
    d = (b[0] - a[0], b[1] - a[1])
    L = math.hypot(*d) or 1.0
    d = (d[0] / L, d[1] / L)
    a2 = (a[0] - d[0] * w0 * 0.4, a[1] - d[1] * w0 * 0.4)
    b2 = (b[0] + d[0] * w1 * 0.4, b[1] + d[1] * w1 * 0.4)
    n0, n1 = (-d[1] * w0 * 0.5, d[0] * w0 * 0.5), (-d[1] * w1 * 0.5, d[0] * w1 * 0.5)
    return [(a2[0] + n0[0], a2[1] + n0[1]), (b2[0] + n1[0], b2[1] + n1[1]), (b2[0] - n1[0], b2[1] - n1[1]),
            (a2[0] - n0[0], a2[1] - n0[1])]


def build(mb):
    body_loft = Loft(mb, KEY_STATIONS, half, body_w, part, TILE, caps=(False, True), name="body")
    start = len(mb.verts)
    head_loft = Loft(mb, HEAD_STATIONS, head_half, head_w, head_part, TILE, caps=(True, False), name="head")
    jaw_loft = Loft(mb, JAW_STATIONS, jaw_half, jaw_w, jaw_part, TILE, caps=(True, False), name="jaw")
    _teeth(mb)
    _throat(mb)
    _eyes(mb)
    _veins(mb, {"body": body_loft, "head": head_loft, "jaw": jaw_loft})
    _rest_gape(mb, start)
    _bristles(mb)
    _tendrils(mb)
    _tail(mb)


# ---------------------------------------------------------------- rig

def _bones():
    out = [dict(name="Root", head=(0, 0, 0), tail=(0, -80.0, 0))]
    pts = [(0.0, y, _zc(y)) for y in JOINT_YS]
    out += H.chain(SPINE, pts, parent="Root")
    out.append(dict(name="Head", head=(0.0, NECK, _zc(NECK)), tail=(0.0, SNOUT, MOUTH_Z(SNOUT)), parent=SPINE[0]))
    out.append(dict(name="Jaw", head=(0.0, HINGE[0], HINGE[1]), tail=(0.0, CHIN, MOUTH_Z(CHIN) - 30.0),
                    parent="Head"))
    mid = 0.5 * (HINGE[0] + CHIN)
    for s, L in ((1, "L"), (-1, "R")):
        st = _hst(mid)
        out.append(dict(name="Jaw" + L, head=(s * 0.9 * st["w"], HINGE[0] - 60.0, st["m"] - 20.0),
                        tail=(s * 0.9 * st["w"], mid, st["m"] - 30.0), parent="Jaw"))
    for k, (path, _r) in enumerate(TENDRILS):
        par = spine_at(path[0][1])
        out.append(dict(name="Tent%da" % (k + 1), head=path[0], tail=path[TENT_MID], parent=par))
        out.append(dict(name="Tent%db" % (k + 1), head=path[TENT_MID], tail=path[-1], parent="Tent%da" % (k + 1)))
    return out


BONES = _bones()

# ---------------------------------------------------------------- poses and sheets

pose = H.pose


def jaw(deg):
    """The jaw from its resting gape to `deg` degrees open in all."""
    return {"Jaw": (deg - REST_GAPE, 0, 0)}


def gape(deg, lift=None, spread=0.0, turn=0.0):
    """The unhinged gape: the lower jaw drops to `deg`, the head lifts (a third as much by default) and turns
    `turn` degrees (toward +X, the creature's left, for turn > 0), and the jaw's two halves spread `spread` studs
    apart each, stretching the pouch wide between them."""
    out = {"Jaw": (deg - REST_GAPE, 0, 0), "Head": (-(deg / 3.0 if lift is None else lift), 0, turn)}
    if spread:
        out["JawL"] = {"loc": (spread, 0.0, 0.0)}
        out["JawR"] = {"loc": (-spread, 0.0, 0.0)}
    return out


def _tent_axes(k, out_deg, fwd_deg=0.0, which="a"):
    """Swing tendril k's bone `which` out from the body by out_deg (about the axis square to its root's normal and
    the body) and forward by fwd_deg."""
    th = math.radians(TENT_ANG[k])
    n = geo.norm((math.sin(th), 0.0, -math.cos(th)))
    axis_out = geo.norm(geo.cross(n, (0.0, 1.0, 0.0)))
    return {"Tent%d%s" % (k + 1, which): {"axes": [(axis_out, -out_deg), ((1.0, 0.0, 0.0), -fwd_deg)]}}


def tendrils(out_deg=0.0, fwd_deg=0.0, curl=0.0):
    """All 13 tendrils: out_deg > 0 flares them away from the body (reaching to grip), < 0 draws them in;
    fwd_deg swings them forward; curl bends their second halves the same way."""
    out = {}
    for k in range(N_TENT):
        out.update(_tent_axes(k, out_deg, fwd_deg, "a"))
        if curl:
            out.update(_tent_axes(k, curl, 0.0, "b"))
    return out


def rear(lift, at=3):
    """The neck rears: Body1 tips the front of the body (and the head) up by `lift`, the body behind it dropping
    away, and the bone after SPINE[at] levels the rest again."""
    return {SPINE[0]: (-lift, 0.0, 0.0), SPINE[at]: (lift, 0.0, 0.0)}


def wave(pitch, yaw=0.0, waves=1.0, phase=0.0, yphase=0.0, start=3):
    """A slow S down the body from SPINE[start]: its pitch rises and falls by `pitch` degrees and its heading by
    `yaw`, along sines of the angle reached (not of each bone's turn, which would add up and curl the body round),
    so it snakes on and keeps running away from the head (scp-3000's s_curve)."""
    names = SPINE[start:]
    n = len(names)
    out, prev_p, prev_h = {}, 0.0, 0.0
    for k, nm in enumerate(names):
        t = 2.0 * math.pi * waves * (k + 1) / n
        p, h = pitch * math.sin(t + phase), yaw * math.sin(t + yphase)
        out[nm] = (p - prev_p, 0.0, h - prev_h)
        prev_p, prev_h = p, h
    return out


def maelstrom(bend=95.0, spin=24.0, at=5):
    """The article's maelstrom: the torso bends "in the semblance of a joint" at SPINE[at] and the lower body
    coils round, while the head keeps facing ahead."""
    out = {SPINE[at]: (0.0, 0.0, bend)}
    for nm in SPINE[at + 1:]:
        out[nm] = (-3.0, 0.0, spin)
    return out


SWIM = wave(5.0, 24.0, 1.3, 0.0, 0.4, start=1)
RISE = pose(rear(24.0), wave(55.0, 26.0, 0.55, -0.5 * math.pi, 2.0))  # neck up, body down, tail up
TRAIL = tendrils(-6.0, -30.0, -14.0)  # swept back: it lunges
GRIP = tendrils(46.0, 38.0, 34.0)
TUCK = tendrils(-24.0, -10.0, -18.0)
SIDE_ON = {"Root": (0, 0, -90)}
THREE_Q = {"Root": (0, 0, -55)}

CAMERA = dict(distance=2700.0, height=300.0, target=(0, 0, 0), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
VIEWS = [
    dict(ref="none.png", pose=SIDE_ON, focus=(0, 0, 0), camera=dict(distance=2750.0, height=40.0)),
    dict(ref="none.png", pose={}, focus=(0, 0, 0), camera=dict(distance=1.0, height=3900.0)),
    dict(ref="none.png", pose=pose({"Root": (-6, 0, 0)}, gape(88.0, lift=30.0, spread=44.0)), focus=(0, -700, -80),
         camera=dict(distance=1500.0, height=120.0)),
]
SIDE_VIEW = 1
POSE_CAMERA = dict(distance=2900.0, height=1400.0, target=(0, -100, 0))
POSE_TESTS = [
    ("REST", THREE_Q),
    ("SWIM", pose(THREE_Q, SWIM)),
    ("UNHINGED GAPE", pose(THREE_Q, rear(20.0), gape(88.0, lift=30.0, spread=44.0))),
    ("TENDRILS GRIP", pose(THREE_Q, GRIP)),
    ("TENDRILS TUCKED", pose(THREE_Q, TUCK)),
    ("MAELSTROM", pose(THREE_Q, maelstrom()), {"camera": dict(distance=1500.0, height=2700.0), "focus": (0, -150, 0)}),
]
# The hero: the neck rears out of a long slow S (the body dips, the whip sweeps back up), the head turned back
# toward the camera with the jaws wide, so you look into the pouch's black scoop past the needles; the tendrils
# trail beneath, swept back as it lunges.
HERO = dict(pose=pose({"Root": (0, 0, -95)}, RISE, gape(74.0, lift=24.0, spread=34.0, turn=55.0), TRAIL),
            focus=(0, -170, 0), camera=dict(distance=2350.0, height=520.0), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, SWIM), focus=(0, -300, 60), camera=dict(distance=1900.0, height=900.0))
_FACE = (0.0, -760.0, -20.0)
EXPRESSIONS = dict(base_pose={"Root": (-4, 0, -55)}, focus=_FACE, camera=dict(distance=1250.0, height=120.0),
                   items=[("REST", {}), ("SNAP", jaw(32.0)), ("GAPE", gape(64.0, spread=16.0)),
                          ("UNHINGED", gape(88.0, lift=30.0, spread=44.0)), ("ROAR", gape(66.0, lift=40.0)),
                          ("TURNS ON YOU", gape(52.0, lift=16.0, turn=22.0))])
DIVER = (52.0, -856.0, -24.0)  # a stand-in diver floating beside the upper needles, for scale (details only)
DETAILS = [
    dict(label="HEAD 3/4", pose=pose({"Root": (-4, 0, -50)}, gape(74.0, lift=24.0, spread=30.0)),
         focus=(0, -760, -40), camera=dict(distance=1050.0, height=220.0)),
    dict(label="THE FACE IN THE VEINS", pose=SIDE_ON, focus=(60, FACE_Y - 40.0, 0),
         camera=dict(distance=540.0, height=20.0)),
    dict(label="INTO THE VOID", pose=pose({"Root": (-8, 0, -12)}, gape(88.0, lift=30.0, spread=44.0)),
         focus=(0, -700, -90), camera=dict(distance=1250.0, height=160.0)),
    dict(label="NEEDLES AND A DIVER", pose=pose(SIDE_ON, jaw(26.0)), focus=(40, -858, -16),
         camera=dict(distance=240.0, height=24.0)),
    dict(label="TENDRILS AND SUCKERS", pose={"Root": (0, 0, -30)}, focus=(-100, -135, -180),
         camera=dict(distance=1200.0, height=-120.0)),
    dict(label="BARBED TAIL", pose=SIDE_ON, focus=(0, 880, 10), camera=dict(distance=330.0, height=40.0)),
]
PREVIEW_VIEWS = ["details"]
PREVIEW_PALETTE = {"diver_suit": (250, 196, 36)}  # a bright suit, so the speck shows


def preview(mb):
    from studkit import standin
    standin.figure(mb, DIVER, pose="tread", yaw=90.0, bone="Head", torso_part="diver_suit", legs_part="diver_suit")

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'serpent',
 'vertebrae': 26,
 'ribs': False,
 'flesh': 'night',
 'palette': {'bone': (189, 185, 196), 'bone_dark': (134, 130, 142)}}
