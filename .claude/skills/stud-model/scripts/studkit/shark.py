"""Tier sharks on the lemon shark's rig, built from a shape.

The lemon shark's recipe (art/models/lemon-shark/recipe.py) holds its head,
mouth, jaw, face rig and bones as code tied to its own measurements. Copying
that recipe gave every tier shark the lemon shark's head, mouth line and body,
and the user found them too alike (2026-10-31: "the sharks so far have had
very similar shapes, I want them to be more different"). This module holds the
same machinery as functions of a shape, so a tier shark's recipe is its shape:
stations, mouth line, eyes, fins and joints. Every shark built with it has the
lemon shark's bone names and pose helpers, so one set of animations drives
them all. The lemon shark keeps its own recipe; it was approved before this
module existed.

Axes as everywhere: the shark faces -Y, +Z is up, its left side is +X.
"""
import bisect
import math
import random

from . import body, geo
from . import weights as W

SPINE = ["Head", "Chest", "Spine1", "Spine2", "Spine3", "Spine4", "Tail"]
SPINE_BLEND = 0.22  # the body weights' blend either side of each spine joint, in drawn studs (Shark(spine_blend=))
SMOOTH_BLEND = 0.45  # spine_blend="smooth": each joint behind the neck blends over this share of its shorter bone
TAIL_BONES = ("Spine1", "Spine2", "Spine3", "Spine4", "Tail")
UP = (0.0, 0.0, 1.0)
FWD = (0.0, -1.0, 0.0)

# The lemon shark's eye and lid constants (see its recipe for why each is so).
EYE_DEPTH = 0.10
EYE_FRONT = geo.eye_front(EYE_DEPTH)
EYE_PIVOT = 0.35
LID_PARK = 0.42
EYE_LOOK = (0.0, 0.02)
# Catchlights by `sparkle` level, (x toward the snout, y up, half size) as shares
# of the eye's size (user, 2026-10-31: "Different shapes, pupil sizes,
# sparliness, innocence or evil, colour, eyebrow shape"). 1 is the old single
# small catchlight; 0 is a dull, cold eye; 2 and 3 read wetter and more
# innocent.
SPARKLE = {0: (), 1: ((0.22, 0.24, 0.13),), 2: ((0.20, 0.26, 0.16), (-0.20, -0.20, 0.08)),
           3: ((0.18, 0.27, 0.18), (-0.22, -0.18, 0.09), (0.32, -0.04, 0.05))}


def brow(mb, c, n, d, half, weights, curve=0.0, end=0.0, taper=1.0, tufts=0, part="brow", surface=None,
         sink=0.05, segments=4):
    """A brow lying on the head: centre c, the head's normal n there, running
    along d toward the snout, half sizes (length, height, thickness). It's
    bent and shaped (user, 2026-10-31: eyebrow shape per shark):
    - curve raises its middle by that share of its length: an arch; negative dips it.
    - end raises its back (outer) end by that share: a sly flick; negative droops it.
    - taper is the back end's height as a share of the front's: a tapering stroke.
    - tufts stand that many little blocks along its top: bushy.
    surface(q) -> (point, normal) lays each joint on the skin (Shark: the body),
    so a long, curved brow hugs the head instead of floating off it."""
    hl, hh, ht = half
    up = geo.norm(geo.cross(n, d))
    if up[2] < 0:  # cross(n, d) points down on the left side (+X): keep "up" up on both sides, so they mirror
        up = geo.mul(up, -1.0)

    def at(s):  # s runs from -1 at the back end to 1 at the front
        off = 2.0 * hl * (curve * (1.0 - s * s) + end * ((1.0 - s) / 2.0) ** 2)
        q = geo.add(c, geo.add(geo.mul(d, s * hl), geo.mul(up, off)))
        if surface:
            p, nn = surface(q)
            q = geo.add(p, geo.mul(nn, ht - sink))
        return q

    pts = [at(-1.0 + 2.0 * i / segments) for i in range(segments + 1)]
    tall = [hh * (taper + (1.0 - taper) * i / segments) for i in range(segments + 1)]
    for i in range(segments):
        a, b = pts[i], pts[i + 1]
        ax = geo.norm(geo.sub(b, a))
        across = geo.norm(geo.cross(n, ax))
        if geo.dot(across, up) < 0:
            across = geo.mul(across, -1.0)
        normal = geo.norm(geo.cross(ax, across))
        if geo.dot(normal, n) < 0:
            normal = geo.mul(normal, -1.0)
        geo.box(mb, geo.lerp(a, b, 0.5), (ax, across, normal),
                (0.5 * geo.length(geo.sub(b, a)) * 1.15, 0.5 * (tall[i] + tall[i + 1]), ht), weights, part)
    for k in range(tufts):
        s = -0.8 + 1.6 * (k + 0.5) / tufts
        i = min(segments - 1, int((s + 1.0) / 2.0 * segments))
        q = at(s)
        h = tall[i]
        lean = math.radians(28.0 if k % 2 else -22.0)
        ax = geo.add(geo.mul(d, math.cos(lean)), geo.mul(up, math.sin(lean)))
        across = geo.norm(geo.cross(n, ax))
        if geo.dot(across, up) < 0:
            across = geo.mul(across, -1.0)
        geo.box(mb, geo.add(q, geo.mul(up, h * 1.15)), (ax, across, n), (h * 0.55, h * 0.6, ht * 0.85), weights, part)


def station(y, w, top, bottom):
    """A body station from its half width and the heights of its top and bottom."""
    return dict(y=y, w=w, h=(top - bottom) * 0.5, zc=(top + bottom) * 0.5)


def sculpt(stations, bumps):
    """Push a body's side profile for personality (user, 2026-10-31: "The
    designs and faces of the sharks should be stylized to the sharks
    personality"). bumps is a list of (edge, y, reach, amount): raise the
    top ("top") or lower the bottom ("bottom") by up to `amount` studs around
    y, fading out over `reach` either side. A raised top over the head is a
    heavy brow or forehead, behind it a hump or hunch; a lowered bottom under
    the head is a heavy jaw, further back a pot belly. A negative amount
    slims it instead. "width" widens the half width the same way (2026-11-24):
    shoulders and jaw muscles seen from above, or, negative, a wasp waist and
    a thin tail stock."""
    out = []
    for st in stations:
        top, bottom, w = st["zc"] + st["h"], st["zc"] - st["h"], st["w"]
        for edge, y, reach, amount in bumps:
            t = max(0.0, 1.0 - abs(st["y"] - y) / reach)
            push = amount * t * t * (3.0 - 2.0 * t)  # smooth
            if edge == "top":
                top += push
            elif edge == "width":
                w = max(0.02, w + push)
            else:
                bottom -= push
        out.append(dict(st, w=w, h=(top - bottom) * 0.5, zc=(top + bottom) * 0.5))
    return out


# ---------------------------------------------------------------- outlines
#
# Every shark's outline is an exaggerated, stylised take on the real animal
# and its personality (user, 2026-10-31: "Try to have every sharks' shape be
# an exaggerated stylized version of the real shark and their personality
# ... certain parts limbs sizes and bends are exaggerated while others are less
# pronounced"; "the fins shape is differently exaggerated or lessed or curved
# or positioned between all sharks too"). These bend a body and curve its
# fins; style.md, "Silhouettes", says how far to push them.

def curve(points):
    """A smooth function of y through (y, value) points, a cubic with no kinks
    at the points, level past the first and last: how far a body's centreline
    rises along it (bend), or anything else that varies along a shark."""
    pts = sorted(points)
    ys, vs = [p[0] for p in pts], [p[1] for p in pts]
    n = len(pts)
    if n == 1:
        return lambda y: vs[0]
    m = [(vs[min(i + 1, n - 1)] - vs[max(i - 1, 0)]) / (ys[min(i + 1, n - 1)] - ys[max(i - 1, 0)])
         for i in range(n)]

    def f(y):
        if y <= ys[0]:
            return vs[0]
        if y >= ys[-1]:
            return vs[-1]
        i = bisect.bisect_right(ys, y) - 1
        h = ys[i + 1] - ys[i]
        t = (y - ys[i]) / h
        return ((2 * t ** 3 - 3 * t ** 2 + 1) * vs[i] + (t ** 3 - 2 * t ** 2 + t) * h * m[i]
                + (3 * t ** 2 - 2 * t ** 3) * vs[i + 1] + (t ** 3 - t ** 2) * h * m[i + 1])

    return f


def bend(stations, rise):
    """Bend a body: every station's centre rises by rise(y) (curve()). A rise
    over the chest arches the back; one falling toward the tail drops it, and
    coming back up at the tail stock sweeps the tail up. The fins, bones,
    mouth line, eyes and gills are drawn where the body is, so move them with
    it (lift); keep the rise level over the head and the face stays as it was."""
    return [dict(st, zc=st["zc"] + rise(st["y"])) for st in stations]


def lift(thing, rise):
    """Move drawn parts with a bent body (bend): a point (x, y, z), a (y, z)
    pair such as a mouth line's, a fin station (le, te) or a bone (head, tail)
    rises by rise(y) at its own y; a list is lifted item by item."""
    if isinstance(thing, list):
        return [lift(t, rise) for t in thing]
    if isinstance(thing, dict):
        keys = [k for k in ("le", "te", "head", "tail") if k in thing]
        return dict(thing, **{k: lift(thing[k], rise) for k in keys})
    if len(thing) == 2:
        return (thing[0], thing[1] + rise(thing[0]))
    return (thing[0], thing[1], thing[2] + rise(thing[1]))


def _bezier(a, c, b, t):
    return geo.add(geo.add(geo.mul(a, (1 - t) ** 2), geo.mul(c, 2 * (1 - t) * t)), geo.mul(b, t * t))


def curved_fin(root_le, root_te, tip, n=5, bow=0.0, hollow=0.0, tip_chord=0.06, thick=(0.16, 0.04), arc=None):
    """A fin's chord stations for geo.fin, from its root's leading and
    trailing edge points and its tip, with its edges curved. bow bows the
    leading edge out by that share of its length: a rounded, swept front.
    hollow pulls the trailing edge in by that share of its length: a sickle,
    or, negative, a bulging paddle. tip_chord is the chord left at the tip,
    along the root's; thick the thickness at root and tip. arc, a vector,
    bends the whole fin out of its plane by that much at mid-span: a pectoral
    that arcs down like a wing, a dorsal that leans."""
    span = geo.sub(tip, root_le)
    chord = geo.sub(root_te, root_le)
    out = geo.cross(span, geo.cross(chord, span))  # in the fin's plane, square to the leading edge
    out = geo.norm(geo.mul(out, -1.0 if geo.dot(out, chord) > 0 else 1.0))  # away from the trailing edge
    tip_te = geo.add(tip, geo.mul(geo.norm(chord), tip_chord))
    c_le = geo.add(geo.lerp(root_le, tip, 0.5), geo.mul(out, bow * geo.length(span)))
    c_te = geo.add(geo.lerp(root_te, tip_te, 0.5), geo.mul(out, hollow * geo.length(geo.sub(tip_te, root_te))))
    stations = []
    for k in range(n):
        t = k / (n - 1)
        shift = geo.mul(arc, 4.0 * t * (1.0 - t)) if arc else (0.0, 0.0, 0.0)
        stations.append(dict(s=t, le=geo.add(_bezier(root_le, c_le, tip, t), shift),
                             te=geo.add(_bezier(root_te, c_te, tip_te, t), shift),
                             t=thick[0] + (thick[1] - thick[0]) * t))
    return stations


def torn(stations, notches):
    """A fin with bites out of its trailing edge (user, 2026-11-24, on why the
    sharks read alike: ragged fins are one of the things that make a design a
    character). notches: (s, depth, width) each, a notch at span s whose point
    is cut in toward the leading edge by `depth` of the chord there, `width`
    of the span wide. Stations are added at each notch and either side of it;
    the fin keeps its outline between them."""
    def at(s):
        for a, b in zip(stations, stations[1:]):
            if s <= b["s"] + 1e-9:
                t = max(0.0, min(1.0, (s - a["s"]) / max(1e-9, b["s"] - a["s"])))
                return dict(s=s, le=geo.lerp(a["le"], b["le"], t), te=geo.lerp(a["te"], b["te"], t),
                            t=a["t"] + (b["t"] - a["t"]) * t)
        return dict(stations[-1], s=s)

    out = {round(st["s"], 5): dict(st) for st in stations}
    lo, hi = stations[0]["s"], stations[-1]["s"]
    for s, depth, width in notches:
        for q, d in ((s - 0.5 * width, 0.0), (s, depth), (s + 0.5 * width, 0.0)):
            q = max(lo, min(hi, q))
            st = at(q)
            if d:
                st["te"] = geo.lerp(st["te"], st["le"], d)
            key = round(q, 5)
            if d or key not in out:
                out[key] = st
    # a station that falls inside a notch would bridge it: drop those
    keep = []
    for key in sorted(out):
        inside = any(abs(key - s) < 0.5 * width - 1e-6 and abs(key - s) > 1e-6 for s, _d, width in notches)
        if not inside:
            keep.append(out[key])
    return keep


def fin_bone(name, stations, parent, span=(0.0, 1.0)):
    """A bone along a fin from the middle of its chord at span[0] to the
    middle at span[1] (shares of its span), so the bone follows the fin's
    shape: fin_bone("PectoralL", PECTORAL, "Chest", (0, 0.5)) and
    fin_bone("PectoralL2", PECTORAL, "PectoralL", (0.5, 1))."""
    def mid(s):
        for a, b in zip(stations, stations[1:]):
            if s <= b["s"] + 1e-9:
                t = (s - a["s"]) / max(1e-9, b["s"] - a["s"])
                return geo.lerp(geo.lerp(a["le"], a["te"], 0.5), geo.lerp(b["le"], b["te"], 0.5), t)
        return geo.lerp(stations[-1]["le"], stations[-1]["te"], 0.5)

    return dict(name=name, head=mid(span[0]), tail=mid(span[1]), parent=parent)


def scatter(i, j, salt=0):
    """A fixed random number in [0, 1) for the body plate on ring i, edge j: a
    part_fn draws patterns with it that look scattered but rebuild the same,
    and differ on the two sides (user, 2026-10-31: "give some sharks patterned
    bodies/fins, depends on the shark, pattern shouldnt be the same")."""
    return random.Random(i * 7919 + j * 104729 + salt * 1299709).random()


# ---------------------------------------------------------------- snouts
#
# A shark's nose is a rounded dome over its mouth (user, 2026-10-31: "the noses
# look flattened down instead of rounded like a sharks"). A cone ending in a
# flat cap read as a pig's nose, and a snout hanging below the front of the
# mouth hid it: the mouth's front sat tucked up behind a drooping nose, its
# front teeth out of sight ("the front of the mouth looks flattened in").

def lift_snout(stations, front, z_front, lip, amount=1.0):
    """Raise the snout's underside off the mouth: each station between the tip
    and the mouth's front (y = front, the mouth line there at z_front) has its
    underside raised, `amount` of the way, to at least a line from `lip` above
    the front of the mouth to the tip's underside. That leaves an upper lip
    over the front teeth, with the snout rising from it to the nose."""
    tip = stations[0]
    y0, b0, z1 = tip["y"], tip["zc"] - tip["h"], z_front + lip
    out = []
    for st in stations:
        if amount > 0 and y0 < st["y"] < front - 1e-6:
            line = z1 + (b0 - z1) * (front - st["y"]) / (front - y0)
            top, bottom = st["zc"] + st["h"], st["zc"] - st["h"]
            if line > bottom:
                bottom += amount * (line - bottom)
                st = dict(st, h=(top - bottom) * 0.5, zc=(top + bottom) * 0.5)
        out.append(st)
    return out


def belly_line(stations, corner, joints, tail_end, belly=1.0):
    """The colour line along a shark, round_profile's `line` as a function of
    y (user, 2026-10-31: "Make the colour and white border not just a straight
    line"). As on a real shark, the pale belly comes up the face toward the
    eye, the back's colour runs down over the gills and the pectoral fins'
    roots, a pale patch rises behind them, and the line eases down along the
    tail. belly scales the wave (1 usual, 0 straight) or is a list of (y,
    line) of its own; each shark's wave also shifts a little with its own
    shape, so no two match."""
    if isinstance(belly, (int, float)):
        j0, j1, j3 = joints[0], joints[1], joints[3]
        rng = random.Random(int(1000 * sum(st["w"] + st["h"] for st in stations)))
        raw = [(stations[0]["y"], -0.10), (corner - 0.1, -0.06), (j0 + 0.25 * (j1 - j0), -0.36),
               (j0 + 0.65 * (j1 - j0), -0.08), (j1 + 0.4 * (j3 - j1), -0.30), (j3, -0.16), (tail_end, -0.24)]
        pts = sorted((y, -0.20 + belly * (line * rng.uniform(0.8, 1.2) + 0.20)) for y, line in raw)
    else:
        pts = sorted(belly)

    def line(y):
        if y <= pts[0][0]:
            return pts[0][1]
        for (y1, l1), (y2, l2) in zip(pts, pts[1:]):
            if y1 <= y <= y2:
                t = 0.5 - 0.5 * math.cos(math.pi * (y - y1) / max(1e-6, y2 - y1))
                return l1 + (l2 - l1) * t
        return pts[-1][1]

    return line


def gill_flap(mb, p, n, length, width, lean, side, raise_, weights, part, ahead=None):
    """A raised skin flap along the front edge of a gill slit centred on p
    (n the skin's outward normal there), so gills read in relief and not only
    as paint: a plate `length` long and 1.4 widths across, leaning back
    `lean` degrees, standing `raise_` off the skin, its middle `ahead` in
    front of the slit (0.9 widths)."""
    d, b = _gill_axes(n, lean, side)
    c = geo.add(geo.sub(p, geo.mul(b, width * 0.9 if ahead is None else ahead)), geo.mul(n, raise_ * 0.5 - 0.004))
    geo.box(mb, c, (d, b, n), (length * 0.5, width * 0.7, raise_ * 0.5 + 0.004), weights, part, name="gill")


def _gill_axes(n, lean, side):
    """A gill slit's direction along the skin (up, leaning back `lean` degrees
    at the top) and across it (toward the tail), from the skin's normal n."""
    up = geo.norm(geo.sub(UP, geo.mul(n, geo.dot(UP, n))))
    back = geo.norm(geo.cross(up, n)) if side > 0 else geo.norm(geo.cross(n, up))
    if back[1] < 0:
        back = geo.mul(back, -1.0)
    a = math.radians(lean)
    d = geo.norm(geo.add(geo.mul(up, math.cos(a)), geo.mul(back, math.sin(a))))  # leaning back at the top
    b = geo.norm(geo.cross(n, d))
    if geo.dot(b, back) < 0:
        b = geo.mul(b, -1.0)
    return d, b


def gill_slit(mb, surface, p, n, length, width, lean, side, weights, part, segments=3):
    """A gill slit as geometry: a thin dark plate in palette part `part`
    along the slit centred on p, laid on the skin in `segments` pieces so it
    follows the body's curve (surface(y, z) -> point, normal). On a big shark
    a stamped slit needs untiled plates under it, which outgrew the colour
    map once the tiers were scaled up (user, 2026-10-31: "make the size
    difference between the biggest and smallest sharks 3.2x bigger"); a plate
    costs a few triangles and no map room."""
    d, _b = _gill_axes(n, lean, side)
    seg = length / segments
    for i in range(segments):
        t = (i + 0.5) / segments - 0.5
        q = geo.add(p, geo.mul(d, t * length))
        sp, sn = surface(q[1], q[2])
        sd, sb = _gill_axes(sn, lean, side)
        geo.box(mb, geo.add(sp, geo.mul(sn, 0.002)), (sd, sb, sn), (seg * 0.5 * 1.12, width * 0.5, 0.007), weights,
                part, name="gill")


def dome_depth(st0, st1, nose):
    """How far a snout's dome reaches ahead of its base: `nose` times the
    base's mean radius, the base lying on the cone between the first two
    stations, and at most 0.85 of the way to the second. A pointed snout gets
    a small round tip; a blunt one a broad dome."""
    r0, r1 = math.sqrt(st0["w"] * st0["h"]), math.sqrt(st1["w"] * st1["h"])
    gap = st1["y"] - st0["y"]
    m = (r1 - r0) / gap
    d = nose * r0 / (1.0 - nose * m) if nose * m < 0.85 else gap
    return min(d, 0.85 * gap)


def nose_dome(ring, y, depth, zc, steps=((0.85, 0.53), (0.55, 0.835), (0.15, 0.99))):
    """Rings rounding a snout's tip into a dome ahead of `ring` (a loft ring at
    y), front first. Each (scale, reach) ring is `ring` shrunk by scale toward
    its centre line at height zc, `reach` of `depth` ahead of it, on a quarter
    ellipse. Loft them with `ring` behind, capping the front."""
    return [[(x * s, y - depth * t, zc + (z - zc) * s) for x, _y, z in ring] for s, t in reversed(steps)]


def front_bend(x, x_e, r):
    """How far forward a point at |x| on the front of the mouth comes, so the
    front of the lips, palate and chin curves round in a U from below rather
    than running straight across: r in the middle, none at the lips' half
    width x_e (user, 2026-10-31: "the front of the mouth looks flattened
    in")."""
    if r <= 0 or x_e <= 1e-6:
        return 0.0
    u = min(1.0, abs(x) / x_e)
    return r * math.sqrt(1.0 - u * u)


def bend_jaw(ring, x_e, r):
    """The jaw's front ring curved round in the U of the mouth's front
    (front_bend, with the lips' half width x_e): fully at its top, under the
    lip, and half as far at the bottom, so the chin rounds back beneath."""
    zt, zb = max(p[2] for p in ring), min(p[2] for p in ring)
    return [(x, y - front_bend(x, x_e, r) * (1.0 - 0.5 * (zt - z) / max(1e-6, zt - zb)), z) for x, y, z in ring]


def chin_fan(mb, row, ring, inside, r, weights, part):
    """Close the jaw's bent front ring (`ring`, its vertices `row`) in a
    rounded chin rather than a flat plate: a smaller ring a little ahead, then
    a fan to a point ahead of its middle. inside is a point inside the jaw;
    weights(point) a vertex's."""
    zt, zb = max(p[2] for p in ring), min(p[2] for p in ring)
    y = sum(p[1] for p in ring) / len(ring)
    c = (0.0, y, zb + 0.45 * (zt - zb))
    mid = [(c[0] + (x - c[0]) * 0.6, py - 0.3 * r, c[2] + (z - c[2]) * 0.6) for x, py, z in ring]
    tip = (0.0, min(p[1] for p in mid) - 0.12 * r, c[2])
    ids = [mb.vert(p, weights(p)) for p in mid]
    ti = mb.vert(tip, weights(tip))
    for j in range(len(row)):
        k = (j + 1) % len(row)
        mb.face([row[j], row[k], ids[k], ids[j]], part, inside=inside, loft="jaw")
        mb.face([ids[j], ids[k], ti], part, inside=inside, loft="jaw")


# ---------------------------------------------------------------- mouths
#
# A mouth is cut out of the head: the palate is the head's underside inside
# the mouth, and the jaw is its own chunk below it. A flat cut across the head
# made square mouths: a straight upper lip, a boxy jaw and teeth in straight
# rows (user, 2026-10-31: "fix the square mouths. Sharks should have
# different mouth shapes of course, but theyre usually not square"). So the
# cut arches: it drops toward the lips most at the mouth's front, the jaw
# narrows to a rounded chin, and the teeth run along the curved lips. These
# work on any body.Body, so the lemon shark's own recipe uses them too.

def arch_cut(bd, y, zm, front, corner, arch):
    """The mouth's cut at station y of body bd: z = zm - a x², an arch that
    drops toward the lips by `arch` of the jaw's depth at the mouth's front
    (zm is the mouth line's height there), flattening out by the corner.
    Returns (a, x_e, z_e), with (x_e, z_e) where it meets the head's surface:
    the lip."""
    p = bd.params_at(y)
    s = min(1.0, max(0.0, (y - front) / (corner - front)))
    drop = arch * max(0.0, zm - (p["zc"] - p["h"])) * (1.0 - s)
    z_e = zm - drop
    x_e = bd.surface_x(y, z_e)
    return (drop / (x_e * x_e) if x_e > 1e-6 else 0.0), x_e, z_e


def cut_half(half, zm, cut):
    """Clamp a half profile's points that lie below the cut up onto it (the
    palate), with the outermost exactly on the lip. Returns the half and
    which points were clamped."""
    a, x_e, z_e = cut
    half, flags, lip = list(half), [False] * len(half), None
    for k, (x, z) in enumerate(half):
        c = zm - a * x * x
        if z < c:
            half[k] = (x, c)
            flags[k] = True
            if lip is None:
                lip = k
    if lip is not None:
        half[lip] = (x_e, z_e)
    return half, flags


def groove(half, flags, x_in, z_in, lip, surface_x):
    """Part the lips over a resting slot that closes inside the mouth: the
    palate of a cut half profile (cut_half's result and flags) keeps its arch
    inside x_in and ramps up from (x_in, z_in) to the raised lip `lip` (x, z)
    outside it, a gum the upper teeth hang from. Skin points the raised lip
    passes move up the face above it; surface_x(z) is the head's surface."""
    xl, zl = lip
    half = list(half)
    k_lip = flags.index(True)
    x0 = half[k_lip][0]  # the lip before it rose
    for k, (x, z) in enumerate(half):
        if flags[k] and x > x_in:
            t = (x - x_in) / max(1e-6, x0 - x_in)
            half[k] = (x_in + (xl - x_in) * t, z_in + (zl - z_in) * t)
    half[k_lip] = (xl, zl)
    passed = [k for k in range(k_lip) if half[k][1] < zl + 0.02]
    if passed:
        z_top = half[passed[0] - 1][1] if passed[0] > 0 else zl + 0.1
        for m, k in enumerate(passed):  # spread evenly up the face, above the lip
            z = zl + (z_top - zl) * (len(passed) - m) / (len(passed) + 1)
            half[k] = (surface_x(z), z)
    return half


def jaw_half(bd, y, zm, cut, taper, drop=0.0):
    """The jaw's half profile at y (5 points): its top follows the palate's
    arch out to just inside the lip, then its flank and bottom follow the
    head's underside. taper narrows it toward its tip, so the lip overhangs
    it and the chin is round. drop lowers the lip alone, the gum the lower
    teeth stand on over a resting slot."""
    a, x_e, _z_e = cut
    p = bd.params_at(y)
    bottom = p["zc"] - p["h"]
    xj = x_e * taper * 0.97
    zj = zm - a * xj * xj - drop
    zmid = zj - 0.55 * (zj - bottom)
    return [(0.35 * xj, zm - a * (0.35 * xj) ** 2), (0.7 * xj, zm - a * (0.7 * xj) ** 2), (xj, zj),
            (bd.surface_x(y, zmid) * 1.03 * taper, zmid), (0.34 * p["w"] * 1.03 * taper, bottom - 0.02)]


def jaw_part(j, n_half=5, part="jaw", tongue="tongue", rim="mouth"):
    """A jaw_half ring's face names: the middle of the arched top is the
    tongue, its outer strip the mouth's darker floor, so a wide-open mouth
    reads as a tongue in a mouth rather than one flat pink slab."""
    kind, k = body.ring_edge(j, n_half)
    if kind == "top" or (kind == "side" and k == 0):
        return tongue
    return rim if kind == "side" and k == 1 else part


def lip_path(right, front_arch):
    """A lip from one mouth corner round the front to the other: `right` is
    the +X side's lip points (x, y, z) from the front back to the corner, and
    front_arch the points across the front from -X to +X."""
    left = [(-x, y, z) for x, y, z in reversed(right)]
    return left[:-1] + front_arch + right[1:]


def lips(ys, mouth_z, cut, taper, bend=0.0, palate=None, drop=None, lip_x=None):
    """The upper lip and the jaw's lip through the cut stations ys (front to
    corner), each as a lip_path for teeth(). mouth_z(y), cut(y) (arch_cut's
    result) and taper(y) (the jaw's narrowing) describe the mouth, and bend
    how far the middle of its front comes forward (front_bend). The jaw's
    lip runs just inside the upper one, along the top of the narrower jaw.
    Where the lips rest apart over a slot, palate(y) is the palate's own cut
    (raise_cut) and drop(y) how far the jaw's lip is lowered; lip_x(y), if
    given, is the jaw's lip's x (a deep jaw's, kept inside the body). Both
    paths have one point per station and seven across the front, so their
    points pair up."""
    palate = palate or cut
    drop = drop or (lambda y: 0.0)
    upper, lower = [], []
    for y in ys:
        a, x_e, _z = cut(y)
        _pa, xu, zu = palate(y)
        xj = x_e * taper(y) * 0.97 if lip_x is None else lip_x(y)
        upper.append((xu, y, zu))
        lower.append((xj, y, mouth_z(y) - drop(y) - a * xj * xj))
    y0, zm0, a0 = ys[0], mouth_z(ys[0]), cut(ys[0])[0]
    pa0, xe0, ze0 = palate(y0)

    def across(x0, zc, a):
        return [(x, y0 - front_bend(x, xe0, bend), zc - a * x * x) for x in (x0 * (k / 3.0 - 1.0) for k in range(7))]

    return (lip_path(upper, across(xe0, ze0 + pa0 * xe0 * xe0, pa0)),
            lip_path(lower, across(lower[0][0], zm0 - drop(y0), a0)))


def raise_cut(bd, y, zm, a):
    """A palate's cut raised over a resting slot: the arch z = zm - a x² at
    station y of body bd, and where it meets the head's surface, as
    arch_cut's (a, x_e, z_e)."""
    lo, hi = 0.0, 2.0 * bd.params_at(y)["w"] + 0.5
    for _ in range(40):
        x = 0.5 * (lo + hi)
        if bd.surface_x(y, zm - a * x * x) > x:
            lo = x
        else:
            hi = x
    return a, lo, zm - a * lo * lo


def jaw_x(half, z):
    """x of a jaw_half profile's outer flank at height z, below its lip."""
    pts = half[2:]
    if z >= pts[0][1]:
        return pts[0][0]
    for (x1, z1), (x2, z2) in zip(pts, pts[1:]):
        if z2 <= z <= z1:
            return x1 + (x2 - x1) * (z1 - z) / (z1 - z2) if z1 > z2 else x1
    return pts[-1][0]


def corner_mix(w, p, corner, reach, tie=0.5):
    """Blend a mouth corner's bones into the weights w of a point p within
    `reach` of the corner (corner is the +X one, on the lip), so smiles and
    frowns bend the lips, gums, teeth and cheek there (user, 2026-10-31: "You
    can make the rigs animate smiles and frowns"). Each corner has two bones,
    one on each jaw: MouthUpperL on UpperJaw for the upper lip and MouthLowerL
    on Jaw for the lower, shared by w's Jaw weight, so an opening mouth parts
    at its corners instead of pinching shut there (user, 2026-10-31: "the
    mouth should open up"). `tie` holds the lips together right at the corner
    (1 shut, 0 free), letting go along the lips, so the open mouth rounds off
    at its corners rather than ending in straight sides."""
    d = math.dist((abs(p[0]), p[1], p[2]), corner)
    if d >= reach:
        return w
    near = (1.0 - d / reach) ** 2
    f = 0.85 * near
    lo = w.get("Jaw", 0.0)
    lo += (0.5 - lo) * tie * near
    L = "L" if p[0] >= 0 else "R"
    return W.mix((w, 1.0 - f), ({"MouthUpper" + L: 1.0}, f * (1.0 - lo)), ({"MouthLower" + L: 1.0}, f * lo))


# ---------------------------------------------------------------- teeth
#
# Teeth run along the curved lips in two rows that interlock: each upper tooth
# hangs between two lower ones, so a closed mouth meshes like a zip (user,
# 2026-10-31: "Most of the sharks here have teeth that'd properly interlock
# with eachother"). How much of them shows at rest is part of a shark's
# personality (`bite`), and so are their size, count and shape (`style`):
# "Some dont have teeth because their real world counterparts dont. Others
# have more or less teeth, of varying sizes and shapes".
#
# Both rows are spaced along one lip, the upper one, so they alternate all the
# way round: spaced along their own lips they drifted apart, until teeth met
# tip to tip at the sides (user, 2026-10-31: "The teeth on the sides look to
# be clipping up or down and not interlocking/interlockable"). Teeth shrink
# toward the corners and close up with it, so the rows stay meshed.
#
# Teeth sit in the mouth, never on the face (user, 2026-10-31: "Fix the teeth
# being extended out of the mouth of the sharks (it looks almost like they're
# glued onto its lips right now, instead of being in their mouth"). A closed
# mouth that shows them rests with its lips a little apart, a slot sized to
# its teeth (Shark.plan_mouth): the upper row hangs from just inside the upper
# lip, the lower row stands on just inside the jaw's, and every tip stops
# short of the other lip.

# A row's shape. rake leans every tooth toward the mouth corner, in degrees
# (blades, cockscombs); crooked leans each a random way, up to that many
# degrees, with random heights (snaggle teeth); cusps splits a tooth into
# that many points side by side, cusp_heights giving each one's height
# (tridents, combs); the `fangs` teeth nearest the front are fang_scale times
# the size, and may reach past the slot (in a deep mouth only into the
# other jaw, teeth(clear=)); tip > 0 squares their ends
# (crushers), tip_front the front third's own; gap leaves that share of the
# row's front bare; hook tips every tooth that many degrees in toward the
# throat, as a real shark's teeth lean back into its mouth (the mako's and
# the sand tiger's daggers most). In a deep mouth's showing rows (2026-11-01),
# square stands each tooth square to its lip, with no lean along it, and stand
# is the share of its lean out toward the other lip it keeps (1 all of it, 0
# straight up or down): on a lower lip well inside the upper one, leaning all
# the way laid the megalodon's lower side teeth flat as slanted sticks, and the
# lean along the lip round the front made a jumble of its lower rows. end
# leaves that share of the row's ends bare, at the corners, as gap does its
# front: the last upper tooth at the far corner of some small sharks' big
# bites stood out past the stretched cheek.
#
# Solid teeth (user, 2026-11-24: "the teeth and jaw are a bit lacking for a lot
# of sharks"). The wedge is a flat plate: side-on it is a sliver, and at the
# sides of a big bite the rows shrank to bristles. form picks the solid:
# "wedge", the plate, as before; "blade", a pyramid on a diamond base, ridged
# down its front and back so it has a root with thickness and two facets that
# catch the light (4 triangles to the wedge with 8); "dagger", a slender fang in
# two lengths that curves in toward the throat by `bend` of its height (9
# triangles). thick is a solid tooth depth front to back as a share of its
# width, where that is more than depth. profile is the row size curve:
# (place, size) points from the front of the mouth (0) to its corner (1), the
# size multiplying each tooth height and width there, since the biggest teeth
# of a real jaw stand a little way round from its front and its last ones are
# small. A showing tooth is never taller than the resting slot where it stands,
# so big teeth want a mouth built for them: a deep jaw under the front of the
# mouth (the slot takes at most half the jaw's depth), lips parted nearly to
# the corner (Shark(slot_close=)), and a corner set well back.
TOOTH_STYLE = dict(rake=0.0, crooked=0.0, cusps=1, cusp_heights=None, fangs=0, fang_scale=1.4, tip=0.0,
                   tip_front=None, gap=0.0, depth=0.05, hook=0.0, square=False, stand=1.0, end=0.0,
                   form="wedge", thick=0.0, bend=0.25, profile=None)
FORMS = ("wedge", "blade", "dagger")

# How a closed mouth shows its teeth: both rows meshing in its resting slot
# ("grin"); the same with the slot set lower, the upper row long and the lower
# row's tips standing between ("overbite"); the lower row jutting from the
# jaw's lip in front of the upper ("underbite"); none showing, the lips shut
# ("closed"); or no teeth at all, as on a filter feeder ("none").
BITES = ("grin", "overbite", "underbite", "closed", "none")
INSET = 0.04  # how far inside the lips a showing row is rooted
# How far inside the mouth a deep mouth's teeth keep, in drawn studs
# (teeth(clear=)): every base inside its own lip, every tip behind the opening
# between the lips (user, 2026-11-01: "try to reposition or reorient or
# reshape/cut the teeth so they dont clip through the lips and out of the
# mouth").
CLEAR = 0.012


def _length(path):
    return sum(math.dist(a, b) for a, b in zip(path, path[1:]))


def _at(path, u):
    """The point at fraction u of a polyline's length, and its level tangent there."""
    seg = [math.dist(a, b) for a, b in zip(path, path[1:])]
    d = sum(seg) * u
    for i, (a, b) in enumerate(zip(path, path[1:])):
        if d <= seg[i] or i == len(seg) - 1:
            t = min(1.0, d / seg[i]) if seg[i] > 1e-9 else 0.0
            return tuple(a[c] + (b[c] - a[c]) * t for c in range(3)), geo.norm((b[0] - a[0], b[1] - a[1], 0.0))
        d -= seg[i]


def _rotate(v, k, angle):
    """v turned by angle (radians) about the unit axis k."""
    c, s = math.cos(angle), math.sin(angle)
    return geo.add(geo.add(geo.mul(v, c), geo.mul(geo.cross(k, v), s)), geo.mul(k, geo.dot(k, v) * (1.0 - c)))


def _tooth_depth(style, width):
    """How far a tooth stands out from its root line and how far in behind it,
    (front, back): the plate's (half its `depth` out, 0.35 of it in), and on a
    solid form with `thick` the same front with the rest of thick * width
    behind it. The thickness goes in toward the mouth: out toward the lip it
    pushed the whole tooth up behind the gum (teeth(clear=))."""
    front = style["depth"] * 0.5
    back = style["depth"] * 0.35
    if style.get("form", "wedge") != "wedge" and style.get("thick"):
        back = max(back, style["thick"] * width - front)
    return front, back


def _profile(style, c):
    """A row size at c (0 at the front of the mouth, 1 at its corner), from
    the style `profile` points; 1 without one."""
    pts = style.get("profile")
    if not pts:
        return 1.0
    if c <= pts[0][0]:
        return pts[0][1]
    for (c1, k1), (c2, k2) in zip(pts, pts[1:]):
        if c1 <= c <= c2:
            return k1 + (k2 - k1) * (c - c1) / max(1e-9, c2 - c1)
    return pts[-1][1]


def solid_tooth(mb, root, along, down, out, width, height, depth, weights, form="blade", bend=0.25,
                parts=("tooth", "tooth_side")):  # depth: (out from the root line, in behind it)
    """A tooth with thickness at its root (TOOTH_STYLE `form`). "blade": a
    pyramid on a diamond base `width` along the lip and `depth` across it,
    ridged down its front and its back, the two front facets in parts[0] and
    the back ones in parts[1]. "dagger": a slender fang of triangular section
    in two lengths, its front a ridge, curving in (against `out`) by `bend` of
    its height. Neither has a base: it is rooted in the gum."""
    a, d, o = geo.norm(along), geo.norm(down), geo.norm(out)
    w = weights if callable(weights) else (lambda q: weights)
    left = geo.sub(root, geo.mul(a, width * 0.5))
    right = geo.add(root, geo.mul(a, width * 0.5))
    front = geo.add(root, geo.mul(o, depth[0]))
    inside = geo.sub(geo.add(root, geo.mul(d, height / 3.0)), geo.mul(o, 0.3 * (depth[1] - depth[0])))
    if form == "dagger":
        mid_c = geo.sub(geo.add(root, geo.mul(d, height * 0.55)), geo.mul(o, bend * height * 0.3))
        tip = geo.sub(geo.add(root, geo.mul(d, height)), geo.mul(o, bend * height))
        k = 0.58
        ring0 = [geo.sub(left, geo.mul(o, depth[1])), front, geo.sub(right, geo.mul(o, depth[1]))]
        ring1 = [geo.add(mid_c, geo.mul(geo.sub(q, root), k)) for q in ring0]
        i0 = [mb.vert(q, w(q)) for q in ring0]
        i1 = [mb.vert(q, w(q)) for q in ring1]
        it = mb.vert(tip, w(tip))
        inside2 = geo.lerp(mid_c, tip, 0.3)
        for j in range(3):
            n = (j + 1) % 3
            part = parts[0] if j < 2 else parts[1]  # the two front facets, then the flat back
            mb.face([i0[j], i0[n], i1[n], i1[j]], part, inside=inside, prism="tooth")
            mb.face([i1[j], i1[n], it], part, inside=inside2, prism="tooth")
        return
    back = geo.sub(root, geo.mul(o, depth[1]))
    tip = geo.add(root, geo.mul(d, height))
    il, ifr, ir, ib, it = (mb.vert(q, w(q)) for q in (left, front, right, back, tip))
    mb.face([il, ifr, it], parts[0], inside=inside, prism="tooth")
    mb.face([ifr, ir, it], parts[1], inside=inside, prism="tooth")
    mb.face([ir, ib, it], parts[1], inside=inside, prism="tooth")
    mb.face([ib, il, it], parts[1], inside=inside, prism="tooth")


def _tooth(mb, root, along, down, out, width, height, style, weights, tip):
    cusps = style["cusps"]
    form = style.get("form", "wedge")
    if form not in FORMS:
        raise ValueError("a tooth form must be one of %s" % ", ".join(FORMS))
    depth = _tooth_depth(style, width)

    def one(c, w, h):
        if form == "wedge" or tip > 0:  # a squared end (crushers, pegs) is the plate
            geo.tooth(mb, c, along, down, out, w, h, style["depth"], weights, tip=tip)
        else:
            solid_tooth(mb, c, along, down, out, w, h, depth, weights, form=form, bend=style.get("bend", 0.25))

    if cusps <= 1:
        one(root, width, height)
        return
    hs = style["cusp_heights"] or [1.0 if k == cusps // 2 else 0.62 for k in range(cusps)]
    w = width / cusps
    for k in range(cusps):
        c = geo.add(root, geo.mul(along, (k - (cusps - 1) / 2.0) * w))
        one(c, w * 0.98, height * hs[k])


def _tooth_points(root, along, down, out, width, height, style, tip):
    """Where _tooth puts a tooth corners, cusp by cusp, each on its front and
    back face: (its base ends, its tips). A solid form has the plate of its
    depth, which holds it."""
    cusps = style["cusps"]
    depth = _tooth_depth(style, width)
    faces = (depth[0], -depth[1])
    if cusps <= 1:
        spots = [(root, width, height)]
    else:
        hs = style["cusp_heights"] or [1.0 if k == cusps // 2 else 0.62 for k in range(cusps)]
        w = width / cusps
        spots = [(geo.add(root, geo.mul(along, (k - (cusps - 1) / 2.0) * w)), w * 0.98, height * hs[k])
                 for k in range(cusps)]
    base, tips = [], []
    for c, w, h in spots:
        end = geo.add(c, geo.mul(down, h))
        ends = [end] if tip <= 0 else [geo.add(end, geo.mul(along, s * w * tip * 0.5)) for s in (-1.0, 1.0)]
        for f in faces:
            base += [geo.add(geo.add(c, geo.mul(along, s * w * 0.5)), geo.mul(out, f)) for s in (-1.0, 1.0)]
            tips += [geo.add(e, geo.mul(out, f)) for e in ends]
    return base, tips


def _plan_side(q, path, k0=0, k1=None):
    """Where q is against a lip path seen from above, its segments k0 to k1:
    (how far outside the lip q lies, negative inside; the lip's height at the
    nearest point). Outside is the side the path's outward normals point to;
    past a vertex where the lip turns in, outside both segments there."""
    k1 = len(path) - 1 if k1 is None else k1
    best = None
    for k in range(k0, k1):
        a, b = path[k], path[k + 1]
        ab = (b[0] - a[0], b[1] - a[1])
        ll = ab[0] * ab[0] + ab[1] * ab[1]
        t = max(0.0, min(1.0, ((q[0] - a[0]) * ab[0] + (q[1] - a[1]) * ab[1]) / ll)) if ll > 1e-18 else 0.0
        c = (a[0] + ab[0] * t, a[1] + ab[1] * t)
        dist = math.hypot(q[0] - c[0], q[1] - c[1])
        if best is None or dist < best[0] - 1e-12:
            n = geo.norm((ab[1], -ab[0], 0.0))  # cross(segment, UP): outward
            out = (q[0] - c[0]) * n[0] + (q[1] - c[1]) * n[1] > 0
            j = k + (1 if t >= 1.0 else -1)
            if not 0.0 < t < 1.0 and dist > 1e-12 and 0 <= j < len(path) - 1:
                a2, b2 = path[j], path[j + 1]
                n2 = geo.norm((b2[1] - a2[1], -(b2[0] - a2[0]), 0.0))
                out2 = (q[0] - c[0]) * n2[0] + (q[1] - c[1]) * n2[1] > 0
                out = (out and out2) if _turns_in(path, min(k, j)) else (out or out2)
            best = (dist, dist if out else -dist, a[2] + (b[2] - a[2]) * t)
    return (best[1], best[2]) if best else (0.0, q[2])


def _turns_in(path, k):
    """Whether a lip path turns toward the mouth (left seen from above, as a lip
    from the -X corner round the front to the +X corner does) where its
    segments k and k + 1 meet."""
    a, b, c = path[k], path[k + 1], path[k + 2]
    return (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) > 0


def _outward(path, i):
    """The level outward normal of a lip path at its point i."""
    a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
    return geo.norm(geo.cross(geo.norm((b[0] - a[0], b[1] - a[1], 0.0)), UP))


def teeth(mb, top, jaw, head_x, jaw_x_at, upper=(0.13, 0.18), lower=(0.13, 0.20), bite="overbite", count=None,
          lower_count=None, shrink=0.35, upper_style=None, lower_style=None, floor=None, seed=1, weight_fn=None,
          lower_rows=1, rigid=False, mirror_cusps=False, clear=0.0):
    """Both rows of teeth along the lips (lips()), set in the mouth.

    top, jaw:  the upper lip and the jaw's lip, as lip paths with paired
               points; a grin or overbite rests with them a slot apart
    head_x, jaw_x_at: (y, z) -> the skin's x on the head above the lip, and
               on the jaw's flank below its lip (for teeth tucked inside)
    upper, lower: the front tooth's width and height in each row; teeth
               shrink by `shrink` toward the corners, closing up with it, and
               a showing row stays inside the slot
    bite:      how the closed mouth shows them (BITES)
    count:     upper teeth (default: as many as fit); the lower row puts one
               between each pair, so they interlock, unless lower_count is
               given
    upper_style, lower_style: TOOTH_STYLE overrides for each row
    floor(y):  the lowest a hidden upper tooth may reach
    weight_fn(weights, point): adjusts each vertex's weights, such as
               blending in the mouth corners' bones (Shark.corner_mix)
    lower_rows: rows of lower teeth; the extra ones stand further inside, each
               smaller, as the replacement rows of a real shark's jaw do
    rigid:     each tooth takes weight_fn's weights at its root, so it moves
               as one piece (a deep mouth's teeth)
    mirror_cusps: cusp_heights run from the mouth's front toward its corner on
               both sides of the mouth (a deep mouth's teeth)
    clear:     keep each tooth this far inside the mouth (a deep mouth's
               teeth, CLEAR): its root moves in until its base is inside its
               own lip seen from above, a lower tooth's base sits on its lip
               rather than below it on the skin, an upper one's front face moves
               up behind the opening between the lips; then a showing tooth is
               tipped in until its tips are behind that opening and, where they
               reach past the other lip, inside the other jaw, else cut at that
               lip
    """
    if bite == "none":
        return
    us, ls = dict(TOOTH_STYLE, **(upper_style or {})), dict(TOOTH_STYLE, **(lower_style or {}))
    rng = random.Random(seed)
    zipper = bite in ("grin", "overbite")
    seg = [max(1e-9, math.dist(a, b)) for a, b in zip(top, top[1:])]
    run = [0.0]
    for d in seg:
        run.append(run[-1] + d)
    total = run[-1]

    def size(s):  # 1 at the front, 1 - shrink at the corners
        return 1.0 - shrink * abs(2.0 * s / total - 1.0)

    # tau counts teeth along the lip, each tooth's spacing following its size
    grid = [total * k / 240.0 for k in range(241)]
    acc = [0.0]
    for a, b in zip(grid, grid[1:]):
        acc.append(acc[-1] + (b - a) / size(0.5 * (a + b)))
    n = count or max(4, int(round(acc[-1] * 0.75 / upper[0])))  # a tooth is 3/4 of its spacing, gum between
    pitch = acc[-1] / n  # lip per tooth at the front, and size(s) times that elsewhere

    def s_at(tau):
        target = acc[-1] * tau / n
        k = min(len(acc) - 2, max(0, bisect.bisect_right(acc, target) - 1))
        return grid[k] + (grid[k + 1] - grid[k]) * (target - acc[k]) / (acc[k + 1] - acc[k])

    def outside(q, path, i):  # (how far q lies outside a lip seen from above, the lip's height there)
        return _plan_side(q, path, max(0, i - 4), min(len(path) - 1, i + 5))

    mid = [geo.lerp(p, q, 0.5) for p, q in zip(top, jaw)]

    def opening(q):
        """Where q is against the opening between the lips nearest it, in the
        section across them there: (how far outside the band from the jaw's
        lip to the upper lip it lies, across the band; how far above the
        upper lip; how far below the jaw's; the band's outward normal, out
        from a steep band and down from a flat one)."""
        best = None
        for k2, (a, b) in enumerate(zip(mid, mid[1:])):
            ab = (b[0] - a[0], b[1] - a[1])
            t2 = max(0.0, min(1.0, ((q[0] - a[0]) * ab[0] + (q[1] - a[1]) * ab[1]) /
                              max(1e-12, ab[0] * ab[0] + ab[1] * ab[1])))
            dd = (a[0] + ab[0] * t2 - q[0]) ** 2 + (a[1] + ab[1] * t2 - q[1]) ** 2
            if best is None or dd < best[0]:
                best = (dd, k2, t2)
        _dd, k2, t2 = best
        pu, pl = geo.lerp(top[k2], top[k2 + 1], t2), geo.lerp(jaw[k2], jaw[k2 + 1], t2)
        a, b = top[k2], top[k2 + 1]
        o2 = geo.norm(geo.cross(geo.norm((b[0] - a[0], b[1] - a[1], 0.0)), UP))
        dh, dv = geo.dot(geo.sub(pu, pl), o2), pu[2] - pl[2]
        n = geo.norm(geo.add(geo.mul(o2, dv), geo.mul(UP, -dh))) if dh * dh + dv * dv > 1e-12 else o2
        return geo.dot(geo.sub(q, pl), n), q[2] - pu[2], pl[2] - q[2], n

    def lip_at(s):  # segment, place on it, upper lip point, level tangent, outward normal, jaw's lip point
        i = min(len(seg) - 1, max(0, bisect.bisect_right(run, s) - 1))
        t = min(1.0, max(0.0, (s - run[i]) / seg[i]))
        a, b = top[i], top[i + 1]
        tan = geo.norm((b[0] - a[0], b[1] - a[1], 0.0))
        pj = geo.lerp(jaw[i], jaw[i + 1], t) if len(jaw) == len(top) else _at(jaw, s / total)[0]
        return i, t, geo.lerp(a, b, t), tan, geo.norm(geo.cross(tan, UP)), pj

    # Where a showing row is rooted: just inside each lip, a touch into the
    # palate above and the jaw below, so every tooth grows out of its gum.
    rims = None
    if zipper:
        rims = [(geo.add(geo.sub(p, geo.mul(_outward(top, i), INSET)), (0.0, 0.0, 0.01)),
                 geo.sub(geo.sub(q, geo.mul(_outward(top, i), INSET)), (0.0, 0.0, 0.01)))
                for i, (p, q) in enumerate(zip(top, jaw))]

    rows = [(us, upper, True, [s_at(k + 0.5) for k in range(n)], 0, 1.0),
            (ls, lower, False, [s_at((k + 0.5) * n / lower_count) for k in range(lower_count)] if lower_count
             else [s_at(k + 1.0) for k in range(n - 1)], 0, 1.0)]
    if zipper:
        for r in range(1, lower_rows):  # the replacement rows: further in, smaller, staggered
            rows.append((ls, lower, False, [s_at(k + 1.0 + 0.5 * r) for k in range(n - 1 - r)], r, 0.8 ** r))
    for style, wh, hang, where, row, scale in rows:
        cs = [abs(2.0 * s / total - 1.0) for s in where]  # 0 at the front, 1 at the corners
        fang = set(sorted(range(len(where)), key=lambda k: cs[k])[:style["fangs"]]) if not row else set()
        for k, s in enumerate(where):
            if cs[k] < style["gap"] or cs[k] > 1.0 - style["end"]:
                continue
            i, t, pt, tan, o, pj = lip_at(s)
            side = abs(o[0]) > 0.7
            big = k in fang
            f = size(s) * scale * (style["fang_scale"] if big else 1.0) * _profile(style, cs[k])
            w, h = min(wh[0] * f, pitch * size(s) * (1.3 if big else 0.95)), wh[1] * f
            if style["crooked"]:
                h *= rng.uniform(0.85, 1.15)
            out = o
            if rims:
                # In the slot: hanging from inside the upper lip, or standing
                # on inside the jaw's, with each tip short of the other lip.
                (u1, l1), (u2, l2) = rims[i], rims[i + 1]
                U, L = geo.lerp(u1, u2, t), geo.lerp(l1, l2, t)
                if row:
                    L = geo.sub(L, geo.mul(o, row * 0.07))
                out = geo.cross(geo.sub(L, U), tan)
                out = geo.norm(out if geo.dot(out, o) >= 0 else geo.mul(out, -1.0))
                if not big:
                    h = min(h, math.dist(U, L) * (0.9 if hang or bite == "grin" else 0.6))
                root = U if hang else L
                d = geo.norm(geo.sub(L, U) if hang else geo.sub(U, L))
                if clear and (style["square"] or style["stand"] < 1.0):
                    # A deep mouth's row may stand square to its lip (`square`):
                    # the paired lip points run apart along it where it bends
                    # round the front, which leaned those teeth sideways into a
                    # jumble; and a tooth leaning out toward the other lip may
                    # lean only `stand` as much: on a lower lip well inside the
                    # upper one, the lower side teeth lay on it as slanted sticks
                    # (the megalodon's, 2026-11-01).
                    if style["square"]:
                        d = geo.sub(d, geo.mul(tan, geo.dot(d, tan)))
                    o_h = geo.norm((o[0], o[1], 0.0))
                    lean = geo.dot(d, o_h)
                    if lean > 0:
                        d = geo.sub(d, geo.mul(o_h, lean * (1.0 - style["stand"])))
                    d = geo.norm(d)
                    out = geo.norm(geo.cross(d if hang else geo.mul(d, -1.0), tan))
                    out = out if geo.dot(out, o) >= 0 else geo.mul(out, -1.0)
            elif bite == "underbite" and not hang:
                # Standing on the jaw's lip, jutting out from under the snout.
                root = geo.sub(pj, geo.mul(o, 0.02))
                d = geo.norm(geo.add(UP, geo.mul(o, 0.6)))
            elif hang:
                # Tucked inside the jaw while the mouth is shut, leaning in with its flank.
                inset = (abs(pt[0]) - abs(pj[0]) if side else 0.0) + style["depth"] * 0.6 + 0.03
                root = geo.sub(pt, geo.mul(o, inset))
                d = (0.0, 0.0, -1.0)
                if side:
                    need = abs(root[0]) + style["depth"] * 0.6 + 0.02 - jaw_x_at(root[1], root[2] - h)
                    if need > 0:
                        d = geo.norm(geo.add(d, geo.mul(o, -min(1.0, need / h))))
                if floor is not None:
                    h = min(h, root[2] - floor(root[1]))
            else:
                root, d = geo.sub(pj, geo.mul(o, 0.03)), UP  # standing inside the head
            if h < 0.03:
                continue
            if clear:
                # Inside its own lip (the megalodon's, 2026-11-01: lower teeth
                # poked out below the lip and past the jaw's skin): a straight
                # base on a lip that curves round the front, or a front face set
                # out from it, stuck out where the lip turns, and the lip slopes,
                # so one end of a base could hang below it. The root moves in
                # until the base is inside its lip seen from above; a lower
                # tooth's then rises until its whole base is on its lip, and an
                # upper one's moves up behind the opening between the lips.
                path = top if hang else jaw
                o_h = geo.norm((o[0], o[1], 0.0))
                for _ in range(4):
                    base = _tooth_points(root, tan, d, out, w, h, style, 0.0)[0]
                    e = max(outside(q, path, i)[0] for q in base) + clear
                    if e <= 1e-6:
                        break
                    root = geo.sub(root, geo.mul(o_h, e))
                if not hang:
                    base = _tooth_points(root, tan, d, out, w, h, style, 0.0)[0]
                    lift = max(outside(q, path, i)[1] - q[2] for q in base)
                    if lift > 0:
                        root = (root[0], root[1], root[2] + lift)
                elif rims:
                    for _ in range(3):
                        base = _tooth_points(root, tan, d, out, w, h, style, 0.0)[0]
                        e, _above, _below, n = opening(max(base, key=lambda q: opening(q)[0]))
                        if e + clear <= 1e-6:
                            break
                        root = geo.sub(root, geo.mul(n, e + clear))
            if style["rake"]:
                r = geo.mul(tan, 1.0 if s >= 0.5 * total else -1.0)  # toward the nearer corner
                a = math.radians(style["rake"])
                d = geo.norm(geo.add(geo.mul(d, math.cos(a)), geo.mul(r, math.sin(a))))
            if style["crooked"]:
                d = _rotate(d, out, math.radians(rng.uniform(-style["crooked"], style["crooked"])))
            if style["hook"]:
                a = math.radians(style["hook"])
                d = geo.norm(geo.add(geo.mul(d, math.cos(a)), geo.mul(out, -math.sin(a))))
            tip = style["tip_front"] if style["tip_front"] is not None and cs[k] < 0.35 else style["tip"]
            if clear and rims:
                # Its tips behind the opening between the lips too: a rake, a
                # crooked lean or a lip turning under it carried some out, and a
                # hook or a fang some past the other lip. Past it, a tip may only
                # go into the other jaw: inside that lip seen from above, and an
                # upper one at most a third of the way down to the chin (the
                # sand tiger's fangs went out through its thin chin). Tipped in
                # across the lip first, whichever way brings it back, and only
                # then cut at the other lip.
                other = jaw if hang else top

                def out_of(dd):  # how far its tips are outside the opening, or out of the other jaw past its lip
                    worst = -1.0
                    for q in _tooth_points(root, tan, dd, out, w, h, style, tip)[1]:
                        e, above, below, _n = opening(q)
                        worst = max(worst, e)
                        over = below if hang else above
                        if over > 0:
                            worst = max(worst, outside(q, other, i)[0])
                            if hang and floor is not None:
                                worst = max(worst, over - 0.35 * (q[2] + below - floor(q[1])))
                    return worst

                for _ in range(6):
                    e = out_of(d) + clear
                    if e <= 1e-6:
                        break
                    a = min(math.radians(20.0), 1.15 * math.atan2(e, h))
                    d = min((_rotate(d, tan, sg * a) for sg in (1.0, -1.0)), key=out_of)
                if out_of(d) + clear > 1e-6:
                    over = opening(geo.add(root, geo.mul(d, h)))[2 if hang else 1]
                    if over > 0:
                        h -= over / max(0.25, abs(d[2]))
                if h < 0.03:
                    continue
            base = {("Head" if hang else "Jaw"): 1.0}
            if weight_fn and rigid:
                # One set of weights for the whole tooth, its root's: a tooth at
                # a corner whose tip and root fell on different jaws stretched up
                # to 8 times long in a big bite (the mako's, 2026-11-01).
                wts = weight_fn(base, root)
            else:
                wts = (lambda q, base=base: weight_fn(base, q)) if weight_fn else base
            st = style
            if mirror_cusps and style["cusps"] > 1 and s < 0.5 * total:
                # cusp_heights run from the mouth's front toward its corner on
                # both sides: run along the lip, a notch toward one corner faced
                # the other one on the far side (the tiger's and sixgill's).
                hs = style["cusp_heights"] or [1.0 if k == style["cusps"] // 2 else 0.62 for k in range(style["cusps"])]
                st = dict(style, cusp_heights=list(reversed(hs)))
            _tooth(mb, root, tan, d, out, w, h, st, wts, tip)


def throat(mb, y, x, z, length, weights, rise=0.0):
    """The inside of the mouth past its corner (user, 2026-10-31: "Give the
    sharks an interior"): a throat running back into the head from the mouth's
    back at y, as wide as 2x, its middle at height z. Its walls ridge into
    gill arches, pale pink over dark red, and it narrows into a dark gullet
    `length` behind, rising by `rise`. weights(point, jaw_share, floor) gives
    a vertex's weights: `floor` is how much of the floor it is (1 at the
    bottom, 0 at the roof, a half at the sides), and the floor follows the jaw
    open by jaw_share, less the deeper it is. Its sides blend round between
    the jaws, so an open mouth shows a rounded tunnel, not flat walls."""
    # (how far back, half width, half height, the floor's share of the jaw, the
    # wall up to the next ring); alternate rings bulge, so the walls ridge
    rings = [(0.00, 1.00, 0.03, 1.00, "mouth"), (0.16, 0.86, 0.14, 0.75, "tongue"),
             (0.32, 0.86, 0.18, 0.55, "mouth"), (0.52, 0.66, 0.17, 0.35, "tongue"),
             (0.72, 0.62, 0.15, 0.18, "mouth"), (1.00, 0.36, 0.09, 0.0, None)]
    n = 12
    rows, centres = [], []
    for back, hw, hh, share, _part in rings:
        yy, zz = y + back * length, z + rise * back
        row = []
        for k in range(n):
            a = 2.0 * math.pi * (k + 0.5) / n
            p = (x * hw * math.cos(a), yy, zz + x * hh * math.sin(a))
            row.append(mb.vert(p, weights(p, share, W.smoothstep(0.5 - 0.75 * math.sin(a)))))
        rows.append(row)
        centres.append((0.0, yy, zz))
    for r, (_b, _w, _h, _s, part) in enumerate(rings[:-1]):
        axis = geo.lerp(centres[r], centres[r + 1], 0.5)
        for k in range(n):
            q = [rows[r][k], rows[r][(k + 1) % n], rows[r + 1][(k + 1) % n], rows[r + 1][k]]
            mid = geo.centroid([mb.verts[i] for i in q])
            mb.face(q, part, outward=geo.sub(axis, mid))  # seen from inside
    mb.face(rows[-1], "bag", outward=(0.0, -1.0, 0.0))


def _clip(poly, f):
    """Clip a convex 2D polygon to f(p) >= 0, f linear. Returns the polygon and
    the two points where the cut line crosses it, or None."""
    out, cut = [], []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        fp, fq = f(p), f(q)
        if fp >= 0:
            out.append(p)
        if (fp >= 0) != (fq >= 0):
            t = fp / (fp - fq)
            x = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            out.append(x)
            cut.append(x)
    return out, (cut if len(cut) == 2 else None)


# ---------------------------------------------------------------- deep mouths
#
# The user, 2026-10-31: "Okay, now I want the mouths and interior on creatures
# to be more accurate to the specific animal and menacing. Currently a lot of
# them look like they just have flaps especially for the lower jaw on big
# bites". The first mouth opened on a flat pink panel (the jaw's arched top)
# that swung down like a lid, nothing closed its sides, and the throat was a
# small dark slot. A real shark's open mouth is a hole with depth: the lower
# jaw is a U-shaped trough whose thick rim carries the teeth, fleshy folds
# close its corners, a ridged tunnel of gill arches fills its middle and runs
# from red to black, and ridges cross the palate. Shark(deep_mouth=...) builds
# that; without it a shark's mouth is built as before.
#
# Gums are personality (user, 2026-10-31: "doesnt need to have gums or thick
# gums for all sharks, the realistic gums read as more scary, menacing, or evil
# like jaws"): every deep mouth gets the trough, the folds and the throat, and
# `gums` picks how much gum shows on them.

# A deep mouth's options (Shark(deep_mouth=dict(...)); dict() takes them all):
# gums:     "none" (clean: the rim is skin, no gum ridge, no spare rows),
#           "light" (a thin gum line and one spare row) or "realistic" (thick,
#           wet gums on both jaws and two spare rows folded behind each front
#           row: the Jaws look, for menacing, fierce or evil sharks)
# trough:   how deep the lower jaw's trough is, as a share of the jaw's depth
#           under its rim
# rim:      the rim's width (where the teeth stand), as a share of the lips'
#           half width; None takes the gum level's
# floor_at: where the trough's inner wall meets its floor, as a share of the
#           lips' half width
# tongue:   the tongue's (half width, height), as shares of the lips' half
#           width and of the trough's depth
# corners:  how far forward of each corner its fold reaches, as a share of the
#           mouth's length
# tuck:     how far the folds tuck in behind the teeth at rest, in drawn
#           studs; None tucks them just behind the teeth's roots
# throat:   the throat's length, as a share of the mouth's length
# arches:   gill arches ridging the throat
# ridges:   ridges across the palate (0 for a smooth palate)
# rows:     spare tooth rows behind each front row; None takes the gum level's
# gum:      the upper gum ridge's size, as a share of the front upper tooth's
#           height; None takes the gum level's
# side_walls: the skin walls from the palate's outer edge down to the throat
#           at each corner, beside the jaw. In a big bite they hang into the
#           open mouth as pale slabs or slivers (every rollout group found
#           them). True keeps them as skin; False drops them, which closed them
#           on most heads but opened a hole on the whale shark's, where the
#           cheek doesn't cover their place; a palette part paints each wall's
#           inner half that part, such as the throat's, and keeps its outer
#           half as skin (_split_walls): the inner half is what shows in the
#           open mouth, the outer one closes the jaw's seam at rest. Painted
#           whole, a wall showed as a dark wedge behind the corners at rest
#           (the sixgill's). Check holes and the resting face each way.
# parts:    palette parts, overriding DEEP_PARTS; a tuple is a ramp from the
#           mouth's front to its corner (deep_part), so the inside darkens
#           with depth
# rakers:   gill rakers, for the filter feeders (the whale and basking sharks;
#           style.md, "Mouths have depth": no teeth, the open mouth a huge
#           tube with gill rakers): that many pale comb teeth round each gill
#           arch, pointing into the throat (part `raker`), and the throat stays
#           a wide, round tube into a black gullet instead of narrowing. 0, the
#           default, builds none and the throat as before.
# raker_len: each raker's length, as a share of its arch's half width
DEEP_MOUTH = dict(gums="none", trough=0.6, rim=None, floor_at=0.5, tongue=(0.2, 0.4), corners=0.4, tuck=None,
                  throat=1.0, arches=3, ridges=3, rows=None, gum=None, parts=None, rakers=0, raker_len=0.3,
                  side_walls=True)
# The palette parts a deep mouth paints (every shark recipe has these): gum,
# the gums (the lower rim and the upper gum ridge's outer slope), gum_in, the
# upper gum's inner slope; palate, the roof of the mouth, and ridge, the
# ridges across it; wall, the trough's inner walls and the folds' lining;
# floor and tongue, the trough's floor and its tongue; lining, the throat's
# mouth; arch and throat, the gill arches' crests and the dark gaps between
# them; gullet, the throat's end; rim, a clean mouth's rim; fold, the corner
# folds' face; cheek, the skin behind each corner; raker, a filter feeder's
# gill rakers (`rakers`).
#
# The inside is painted darker the deeper it is (user, 2026-10-31: "Looks
# better"; the first deep mouth's palate, floor and throat were all mid red,
# so the open mouth read as a red box with ladder rungs, not a hole): the
# references' open mouths are white teeth round pink gums round a black hole.
# Shading can't be trusted for that, since low-end phones draw no shadows, so
# the ramps paint it in.
DEEP_PARTS = dict(gum="gum", gum_in=("mouth", "bag"), palate=("mouth", "bag"), ridge=("tongue", "mouth"),
                  wall=("mouth", "bag"), floor="bag", tongue="tongue", lining="bag", arch="mouth", throat="bag",
                  gullet="bag", rim="jaw", fold="mouth", cheek="jaw", raker="tooth")
# Where a deep mouth's jaws pivot (Shark's `hinge`): a whole mouth's length
# behind the corner, not 0.3 of it. The user, 2026-10-31, on the first deep
# mouth's big bite: "it still feels like the body doesnt adjust with the jaw
# and head how it'd make sense to", circling a crease across the top of the
# head behind the eyes and the throat breaking off under the jaw. Each jaw's
# pull fades out toward its pivot, so pivots further back spread the bend: the
# head lifts in one curve and the throat drops with the jaw into the belly.
DEEP_HINGE = (1.0, 0.5, 0.5)
# The jaws swing from further back, so the same angle opens the mouth wider:
# a deep mouth's chomp() opens this share of the old big bite by default.
DEEP_CHOMP = 0.8
# What each gum level sets: the rim's width, the upper gum ridge's size (a
# share of the front upper tooth's height; 0 for none) and the spare rows.
GUM_LEVELS = dict(none=dict(rim=0.2, gum=0.0, rows=0), light=dict(rim=0.24, gum=0.15, rows=1),
                  realistic=dict(rim=0.26, gum=0.3, rows=2))
TROUGH_LIP = 6  # the lip's index in a trough_half profile
TONGUE_FROM = 0.55  # where the tongue starts, as a share of the way from the mouth's front to its corner
# A filter feeder's throat (deep_mouth `rakers`): how much it narrows by its
# last gill arch and its gullet's size, as shares of the mouth's back (a
# hunter's narrows by 0.62 of it and ends at 0.22), and how soon it rounds.
TUBE_NARROW, TUBE_END, TUBE_ROUND = 0.24, 0.62, 4.0
# A gill raker's base, as a share of the room each has round its arch (thin
# bristles, not teeth), and how far back it leans, as a share of the gap to
# the next arch, so each comb lies over the dark gap behind its arch.
RAKER_WIDTH, RAKER_LEAN = 0.3, 0.9


def ramp_part(part, t):
    """A palette part, or a ramp's part at t (0 at the ramp's start, 1 at its
    end, each part an equal share)."""
    if isinstance(part, str):
        return part
    return part[max(0, min(len(part) - 1, int(t * len(part))))]


def deep_mouth_options(opts):
    """DEEP_MOUTH with `opts` over it and the gum level's settings filled in."""
    d = dict(DEEP_MOUTH, **(opts or {}))
    if d["gums"] not in GUM_LEVELS:
        raise ValueError("gums must be one of %s" % ", ".join(GUM_LEVELS))
    level = GUM_LEVELS[d["gums"]]
    for k in ("rim", "gum", "rows"):
        if d[k] is None:
            d[k] = level[k]
    d["parts"] = dict(DEEP_PARTS, **(d["parts"] or {}))
    return d


def lip_inside(bd, y, zm, a, x0, k):
    """The x of a jaw's lip on the arch z = zm - a x² (zm already lowered by a
    resting slot), at most x0 and no further out than k times the body's
    width at its own height. Lowered straight down, the lip of a round head
    that narrows underneath stuck out past it as a shelf, and its teeth poked
    out below it (the megalodon's, 2026-11-01)."""
    if k * bd.surface_x(y, zm - a * x0 * x0) >= x0:
        return x0
    lo, hi = 0.0, x0
    for _ in range(40):
        x = 0.5 * (lo + hi)
        if k * bd.surface_x(y, zm - a * x * x) >= x:
            lo = x
        else:
            hi = x
    return lo


def trough_half(bd, y, zm, cut, taper, drop=0.0, trough=0.6, rim=0.3, floor_at=0.5, tongue=(0.2, 0.4), ramp=1.0,
                tongue_ramp=1.0, keep_in=False):
    """A deep lower jaw's half profile at y (jaw_half's with a trough in its
    top), from the top centre to the bottom centre, and each segment's kind:
    the tongue's top and side ("tongue"), the floor out to the inner wall's
    foot ("floor"), the wall up to the gum ("wall"), the gum's inner slope up
    to its crest ("gum"), its outer slope down to the lip ("rim"), then the
    flank and underside as jaw_half's ("skin"). The crest lies on the palate's
    arch, so the shut mouth closes over the trough, and drop lowers the lip
    alone over a resting slot, as jaw_half's does: the slot stays a pocket
    that closes inside the mouth, with the teeth on its floor. ramp scales the
    trough's depth (0 flat, at the chin, where the front teeth stand) and
    tongue_ramp the tongue's height. keep_in moves the lowered lip in so it
    stays inside the body at its own height (lip_inside), taper * 0.97 of its
    width there as the lip of a shut jaw is."""
    a, x_e, _z = cut
    p = bd.params_at(y)
    bottom = p["zc"] - p["h"]
    xj = x_e * taper * 0.97
    if keep_in:
        xj = lip_inside(bd, y, zm - drop, a, xj, taper * 0.97)
    zj = zm - a * xj * xj - drop  # the lip
    xc = xj * (1.0 - rim)  # the gum's crest, on the palate's arch
    zc = zm - a * xc * xc
    depth = trough * ramp * max(0.0, zc - bottom)
    xg = xc * 0.88  # the gum's inner edge, where the wall drops away
    zg = zc - 0.22 * depth
    xw = min(xj * floor_at, xg * 0.9)  # the wall's foot
    zf = zc - depth
    xt = xj * tongue[0]
    ht = depth * tongue[1] * tongue_ramp
    zmid = zj - 0.55 * (zj - bottom)
    half = [(0.55 * xt, zf + ht), (xt, zf + 0.55 * ht), (1.45 * xt, zf), (xw, zf - 0.06 * depth), (xg, zg), (xc, zc),
            (xj, zj), (bd.surface_x(y, zmid) * 1.03 * taper, zmid), (0.34 * p["w"] * 1.03 * taper, bottom - 0.02)]
    kinds = ["tongue", "tongue", "floor", "wall", "gum", "rim", "skin", "skin"]
    return half, kinds


def trough_part(kind, gums, parts, skin):
    """The palette part of a trough_half segment (`kind`), by gum level: a clean
    mouth's rim is skin and its gum slope the wall's red; a light one's gum
    slope is gum; a realistic one's whole rim is gum. It may be a ramp
    (ramp_part)."""
    if kind == "skin":
        return skin
    if kind == "rim":
        return parts["gum"] if gums == "realistic" else parts["rim"] if gums == "none" else skin
    if kind == "gum":
        return parts["wall"] if gums == "none" else parts["gum"]
    return parts[kind]


def lying_tooth(mb, root, along, tip, up, width, weights, parts=("tooth", "tooth_side")):
    """A spare tooth folded back against its gum: two facets from a base
    `width` wide along `along` at `root` to the tip, ridged `up` (away from
    the gum) so it reads as a tooth, not a painted triangle. Two triangles;
    its back lies on the gum."""
    w = weights if callable(weights) else (lambda q: weights)
    a = geo.sub(root, geo.mul(along, 0.5 * width))
    b = geo.add(root, geo.mul(along, 0.5 * width))
    r = geo.add(geo.lerp(root, tip, 0.3), geo.mul(up, 0.3 * width))
    ids = [mb.vert(q, w(q)) for q in (a, r, b, tip)]
    mb.face([ids[0], ids[1], ids[3]], parts[0], outward=up, prism="tooth")
    mb.face([ids[1], ids[2], ids[3]], parts[1], outward=up, prism="tooth")


def _tooth_spots(top, upper_w, shrink, count):
    """Where teeth() spaces a lip's teeth: the lip's length, tooth count and
    s_at(tau), the distance along the lip of tooth slot tau (as teeth() does)."""
    seg = [max(1e-9, math.dist(a, b)) for a, b in zip(top, top[1:])]
    total = sum(seg)

    def size(s):
        return 1.0 - shrink * abs(2.0 * s / total - 1.0)

    grid = [total * k / 240.0 for k in range(241)]
    acc = [0.0]
    for a, b in zip(grid, grid[1:]):
        acc.append(acc[-1] + (b - a) / size(0.5 * (a + b)))
    n = count or max(4, int(round(acc[-1] * 0.75 / upper_w)))

    def s_at(tau):
        target = acc[-1] * tau / n
        k = min(len(acc) - 2, max(0, bisect.bisect_right(acc, target) - 1))
        return grid[k] + (grid[k + 1] - grid[k]) * (target - acc[k]) / (acc[k + 1] - acc[k])

    return total, n, s_at, size


def _path_at(path, s):
    """A polyline's point and segment (index, fraction) at distance s along it."""
    for i, (a, b) in enumerate(zip(path, path[1:])):
        d = math.dist(a, b)
        if s <= d or i == len(path) - 2:
            t = min(1.0, max(0.0, s / d)) if d > 1e-9 else 0.0
            return geo.lerp(a, b, t), i, t
        s -= d


def stitch(mb, ring_a, ta, ring_b, tb, part):
    """Triangles joining two closed rings of vertex indices with different
    counts, each point at its share ta/tb (0 to 1, rising) of the way round,
    walking both rings in step. Wound as the quads (a[i], a[i+1], b[j+1],
    b[j]) are, so rings running counter-clockwise seen from ring_a's side face
    into the tube."""
    i = j = 0
    na, nb = len(ring_a), len(ring_b)
    while i < na or j < nb:
        ta1 = ta[i + 1] if i + 1 < na else 1.0 + ta[0]
        tb1 = tb[j + 1] if j + 1 < nb else 1.0 + tb[0]
        if j >= nb or (i < na and ta1 <= tb1):
            mb.face([ring_a[i % na], ring_a[(i + 1) % na], ring_b[j % nb]], part)
            i += 1
        else:
            mb.face([ring_a[i % na], ring_b[(j + 1) % nb], ring_b[j % nb]], part)
            j += 1


class Shark:
    """A shark's shape and the machinery that builds a head, jaw, mouth and
    face on it.

    stations: body stations front to back (station() makes them).
    mouth:    the mouth line as (y, z) points front to back, where the palate
              meets the jaw. It runs from the front of the mouth to `corner`
              and one point past it, as the lemon shark's MOUTH does.
    corner:   y of the mouth corner, a station.
    eye:      (y, z, half size) of the eye on the body's surface.
    joints:   the 6 joint positions along Y between Head, Chest, Spine1-4 and
              Tail (studkit.weights.chain); joints[1] is where Chest and Spine1
              meet, near the middle of the body.
    tail_end: y where the Tail bone ends, before the tail fin's lobe bones.
    scale:    the shark is drawn at one size and built at scale times it
              (geo.scale_mesh); bones, pose moves and cameras follow.
    tile:     for a big shark with shared stud tiles (STUD_TILES), the tile
              size in built studs: the body gets extra stations and profile
              cuts so its plates come out about tile-sized, and fin_tile is the
              size to pass to geo.fin(tile=). None builds the stations as given.
    arch:     the mouth's shape from the front: how far the cut drops toward
              the lips at the mouth's front, as a share of the jaw's depth
              (arch_cut). About 0.4 gives a rounded arch; a wide, straight
              filter-feeder mouth wants less.
    chin:     the jaw's width at its tip, as a share of the lips' width there.
              Narrower is a rounder, more pointed U; nearer 1 a broad mouth.
              A "grin" bite (teeth) wants 0.9 or more, so the lips meet.

    The face's personality at rest (user, 2026-10-31: "The eyes change, the
    expressions do too"):
    pupil:    the pupil's half size as a share of the eye's (0.40 default):
              small stares, big is soft
    gaze:     (ahead, up) where the eyes look at rest, as a share of the room
              the iris has: sideways is shifty, up dreamy, down sullen
    lid_rest: (upper, lower) share of the eye's height that resting lids
              cover: a heavy upper lid is sleepy, sly or bored, a raised lower
              lid smug or happy. They're skin on the head; blinks close over
              them.
    lid_tilt: (upper, lower) degrees the resting lids' edges slope, lower
              toward the snout when positive: an angry or focused slant, or,
              negative, a sad or sleepy droop
    gape:     how far the jaw opens to bite, in degrees (bite())
    pupil_aspect: the pupil's width over its height: well under 1 is a cat's
              slit, for ambush hunters and catsharks
    brow_cock: (degrees, lift) more tilt and height on one brow than the
              other: a cocked, quizzical or sceptical brow. It's the left
              brow (+X) unless brow_cock_side="R"; the hero and face close-ups
              show the right side, so "R" is the one that reads there
    rest_smile: (left, right) smile() built into the mesh: a resting smile or
              frown, or one corner only for a lopsided grin or smirk
    rest_gape: degrees the jaw hangs open at rest, built into the mesh: lips
              parted on the teeth for a manic, creepy or gormless face (the
              goblin shark rests about 20 degrees open)
    hinge:    (back, up, down) where the jaws pivot (jaw_hinges): `back` of the
              mouth's length behind its corner, the upper jaw's pivot `up` of
              the way from the mouth line to the head's top, the lower jaw's
              `down` of the way to its underside. None takes (0.3, 0.5, 0.5),
              or DEEP_HINGE for a deep mouth

    The snout and the front of the mouth (user, 2026-10-31: "the noses look
    flattened down instead of rounded like a sharks"; "the front of the mouth
    looks flattened in"):
    nose:     how far the snout's tip rounds into a dome, as a share of its
              radius there (dome_depth); 0 keeps a flat tip
    snout_lift: how far the snout's underside rises off the mouth (lift_snout):
              1 all the way, 0 not at all, for a head that isn't a nose, such
              as a hammer
    lip:      how far above the front of the mouth the lifted snout starts, in
              drawn studs (default: 0.35 of the jaw's depth there)
    front_round: how far the middle of the mouth's front comes forward into a
              U, as a share of the lips' half width there (front_bend)
    belly:    how far the colour line (the ledge where the back's colour
              meets the belly's) waves along the body (belly_line): 1 the
              usual wave, 0 straight, or a list of (y, line) of its own
              (user, 2026-10-31: "Make the colour and white border not just a
              straight line")

    Eyes and brows by shark (user, 2026-10-31: "I wanna see the eyes changed
    per shark the same way the bodies were just now. Different shapes, pupil
    sizes, sparliness, innocence or evil, colour, eyebrow shape"; style.md,
    "Eyes by shark"). The defaults build the old eye:
    eye_aspect: the white's width over its height: wide and narrow, or tall
              and round; the lids follow it
    eye_round: how far the white's corners are cut (0.42): more is rounder,
              less is squarer and harder
    eye_slant: degrees the eye tips, its back (outer) corner up when
              positive (sly, fierce, cool), down when negative (sweet, sad)
    sparkle:  catchlights, 0 to 3 (SPARKLE): 0 dull and cold, 1 the old one,
              2 and 3 wetter and more innocent
    eye_rim:  a plate round the white ("eye_rim" in the palette), that share
              of the eye's size wider: a dark socket or a coloured glow
    iris_ring: a two-tone iris: a plate that share of the iris's size
              ("eye_ring" in the palette) round the pupil
    pupil:    a number, or (left, right) for mismatched pupils
    brow_curve, brow_end, brow_taper, brow_tufts: the brow's shape (brow()):
              an arch or a dip, a flicked or drooping back end, a tapering
              stroke, bushy tufts
    brow_turn: degrees the brow turns on the skin, its front (inner) end up
              when positive. brow_tilt turns it before it's laid on the head,
              so a head sloping under the brow flattens that tilt away;
              brow_turn reads against the eye as given
    slot_close: the share of the mouth's length, back from its corner, over
              which the resting slot of a grin or an overbite closes (0.4):
              less keeps the lips parted on the teeth nearly to the corner, a
              long grin
    spine_blend: how far the body's weights blend across each spine joint
              (SPINE_BLEND): None keeps every joint at 0.22 studs either side;
              "smooth" blends each joint behind the neck over SMOOTH_BLEND of
              the shorter bone beside it, so the swimming body (the swim viewer,
              wiki animation.md) bends in a curve instead of at elbows. The
              neck keeps 0.22, so the face and jaws keep their weights. A
              number or a list (one per joint) sets the half-widths directly.
    """

    def __init__(self, stations, mouth, corner, eye, joints, tail_end, half_fn=None,
                 eye_turn=(-0.10, 0.09), iris=0.62, brow_half=(0.21, 0.04, 0.06), brow_lift=0.07,
                 brow_tilt=10.0, brow_sink=0.05, lid_park=LID_PARK, scale=1.0, tile=None, arch=0.4, chin=0.6,
                 pupil=0.40, gaze=(0.0, 0.0), lid_rest=(0.0, 0.0), lid_tilt=(0.0, 0.0), gape=60.0,
                 hinge=None,
                 rest_gape=0.0, corner_reach=None, palate_lip="jaw", pupil_aspect=1.0, brow_cock=(0.0, 0.0),
                 rest_smile=(0.0, 0.0), nose=0.8, snout_lift=1.0, lip=None, front_round=0.45, belly=1.0,
                 eye_aspect=1.0, eye_round=0.42, eye_slant=0.0, sparkle=1, eye_rim=0.0, iris_ring=0.0,
                 brow_curve=0.0, brow_end=0.0, brow_taper=1.0, brow_tufts=0, brow_cock_side="L", brow_turn=0.0,
                 deep_mouth=None, lid_shift=(0.0, 0.0, 0.0), spine_blend=None, slot_close=0.4):
        self.slot_close = slot_close  # the share of the mouth, back from its corner, the resting slot closes over
        self.brow_cock_side = brow_cock_side
        self.brow_turn = brow_turn
        self.eye_aspect = eye_aspect
        self.eye_round = eye_round
        self.eye_slant = eye_slant
        self.sparkle = sparkle
        self.eye_rim = eye_rim
        self.iris_ring = iris_ring
        self.brow_curve = brow_curve
        self.brow_end = brow_end
        self.brow_taper = brow_taper
        self.brow_tufts = brow_tufts
        self.pupil_aspect = pupil_aspect
        self.brow_cock = brow_cock
        self.rest_smile = rest_smile
        self.palate_lip = palate_lip  # the palate's strip outside the jaw: skin, or gums on a grinning face
        self.rest_gape = rest_gape
        self.corner_reach = corner_reach  # how far round each mouth corner its bone bends the face
        self.pupil = pupil
        self.gaze = gaze
        self.lid_rest = lid_rest
        self.lid_tilt = lid_tilt
        self.gape = gape
        self.hinge = hinge if hinge is not None else DEEP_HINGE if deep_mouth is not None else (0.3, 0.5, 0.5)
        self.mouth = mouth
        self.arch = arch  # how far the cut drops toward the lips at the mouth's front: arch_cut
        self.chin = chin  # the jaw's width at its tip, as a share of the lips': a narrow chin is rounder
        self.front = mouth[0][0]
        self.corner = corner
        self.half_fn = half_fn or (lambda st: body.round_profile(st["w"], st["h"], st["zc"],
                                                                 line=st.get("line", -0.20)))
        self.nose = nose
        if snout_lift:
            p = body.Body(stations, self.half_fn).params_at(self.front)
            depth = mouth[0][1] - (p["zc"] - p["h"])  # the jaw's depth at the front of the mouth
            stations = lift_snout(stations, self.front, mouth[0][1], 0.35 * depth if lip is None else lip,
                                  snout_lift)
        if belly:
            line = belly_line(stations, corner, joints, tail_end, belly)
            stations = [dict(st, line=line(st["y"])) for st in stations]
        self.stations = stations
        self.body = body.Body(stations, self.half_fn)
        self.eye_y, self.eye_z, self.eye_size = eye
        self.joints = joints
        self.tail_end = tail_end
        self.spine_blend = spine_blend
        self.eye_turn = eye_turn
        self.iris = iris
        self.brow_half = brow_half
        self.brow_lift = brow_lift
        self.brow_tilt = brow_tilt
        self.brow_sink = brow_sink
        self.lid_park = lid_park  # how far behind the eye the lids wait: further on a thin head, so they stay hidden
        self.lid_shift = lid_shift  # and how far off that line, (inward, back, up): see lid_offset
        self.scale = scale
        # Gaze slides the iris flat across the white; this is how far it can
        # slide from rest and still leave a sliver of white showing.
        self.gaze_max = self.eye_size * (min(1.0, eye_aspect) - iris - abs(EYE_LOOK[1])) - 0.02
        # Plates about tile-sized on a tiled shark: stations and profile cuts
        # at the drawn size, so the tile is too.
        self.fin_tile = tile / scale if tile else None
        if tile:
            self.loft_stations, self.counts, self.seg_map = body.refine(stations, self.half_fn, self.fin_tile)
            self.caps = body.refine_caps(self.loft_stations, self.half_fn, self.fin_tile)
        else:
            self.loft_stations, self.counts, self.seg_map = stations, None, None
            self.caps = (0, 0)
        ys = [st["y"] for st in self.loft_stations]
        self.cut_ys = [y for y in ys if self.front - 1e-6 <= y <= corner + 1e-6]
        behind = [y for y in ys if y > corner + 1e-6]
        self.jaw_rings = self.cut_ys + behind[:1]
        # The front of the mouth comes forward into a U, at most 0.7 of the way
        # to the ring ahead (the nose's dome when that's the nearest).
        ahead = [y for y in ys if y < self.cut_ys[0] - 1e-6]
        if ahead and nose and len(ahead) == 1:
            ahead[0] += dome_depth(self.loft_stations[0], self.loft_stations[1], nose)
        room = self.cut_ys[0] - ahead[-1] if ahead else 0.0
        self.front_r = min(front_round * self.cut(self.cut_ys[0])[1], 0.7 * room)
        # How far the upper lip can rise at the front of the mouth before it
        # meets the snout's underside on the ring ahead.
        zf = self.mouth_z(self.front)
        p = self.body.params_at(ahead[-1]) if ahead else None
        self.front_room = 0.7 * max(0.0, p["zc"] - p["h"] - zf) if p else 0.0
        self.slot0, self.slot_share = 0.0, 0.5  # no resting slot until plan_mouth
        self.hinges = self.jaw_hinges()
        # A deep mouth (deep_mouth_options): None builds the mouth as before.
        self.deep = deep_mouth_options(deep_mouth) if deep_mouth is not None else None

    # ------------------------------------------------------------ queries

    @property
    def spine_blends(self):
        """The blend half-width at each spine joint, as spine_blend sets them."""
        sb = self.spine_blend
        if sb is None:
            return SPINE_BLEND
        if sb == "smooth":
            front = min(st["y"] for st in self.stations)
            ends = [front] + list(self.joints) + [self.tail_end]
            lens = [b - a for a, b in zip(ends, ends[1:])]  # Head, Chest, Spine1-4, Tail along Y
            return [SPINE_BLEND] + [max(SPINE_BLEND, SMOOTH_BLEND * min(lens[i], lens[i + 1]))
                                    for i in range(1, len(self.joints))]
        return sb

    def at(self, x, y, z):
        """A drawn point at the built size, for focus points and camera targets."""
        return (x * self.scale, y * self.scale, z * self.scale)

    def cam(self, distance, height):
        return dict(distance=distance * self.scale, height=height * self.scale)

    def weights(self, p, *_):
        """The body's weights: the spine chain, the head's share split onto the
        jaws (jaw_mix), then the mouth corners."""
        return self.corner_mix(self.jaw_mix(W.chain(p[1], SPINE, self.joints, blend=self.spine_blends), p), p)

    # How the head opens. The jaws pivot behind the mouth's corner, the upper
    # jaw's up in the head and the lower jaw's down in the throat, and the
    # skin between them bends with both: the snout and the top of the head
    # swing up in one curve, the jaw and the throat drop in another, and the
    # cheek behind each corner stretches open between them. Hinged at the
    # corner, the jaws swung as two plates on a body that stayed still (user,
    # 2026-10-31: "the body doesnt bend or open with how the jaw parts bend and
    # the mouth should open up").

    def jaw_hinges(self):
        """Where the jaws pivot, ((y, z) of UpperJaw's, (y, z) of Jaw's), from
        `hinge` (back, up, down): Jaw's `back` of the mouth's length behind its
        corner and `down` of the way from the mouth line to the underside
        there; UpperJaw's as far back, or 0.25 behind the eyes if they sit
        further back, and `up` of the way to the head's top. The upper jaw
        carries everything to `upper_full` (the corner, or just behind the
        eyes), and `cheek` is how far either side of the mouth line the skin
        behind the corner blends between the jaws."""
        back, up, down = self.hinge
        zm = self.mouth_z(self.corner)
        self.upper_full = max(self.corner, self.eye_y + self.eye_size + 0.05)
        yj = self.corner + max(0.12, back * (self.corner - self.front))
        yu = max(yj, self.upper_full + 0.25)
        pu, pj = self.body.params_at(yu), self.body.params_at(yj)
        bottom = self.body.params_at(self.corner)
        self.cheek = max(0.05, 0.3 * (zm - (bottom["zc"] - bottom["h"])))
        return ((yu, zm + up * (pu["zc"] + pu["h"] - zm)), (yj, zm - down * (zm - (pj["zc"] - pj["h"]))))

    def jaw_fields(self, p, split=True):
        """How much of a head point's weight rides each jaw, (upper, lower).
        Ahead of the corner it's all the upper jaw's: the snout, the palate
        and the upper lip. Behind the corner the skin splits at the mouth line,
        the head above it riding the upper jaw and the throat below it the
        lower, blended over the cheek; each fades out toward its jaw's pivot,
        so the skin there bends rather than creases. split=False keeps the
        mouth line out of it (the throat's roof)."""
        y = p[1]
        (yu, _zu), (yj, _zj) = self.hinges
        u = 1.0 - W.smoothstep((y - self.upper_full) / (yu - self.upper_full))
        if y <= self.corner + 1e-6 or not split:
            return u, 0.0
        s = W.smoothstep((p[2] - self.mouth_z(self.corner) + self.cheek) / (2.0 * self.cheek))
        return u * s, (1.0 - W.smoothstep((y - self.corner) / (yj - self.corner))) * (1.0 - s)

    def jaw_mix(self, w, p, split=True):
        """Weights w with their head's share (Head and Chest) moved onto the
        jaws by jaw_fields: a point on the head, such as an eye, a brow or a
        barbel, rides whichever jaw carries the skin under it."""
        u, j = self.jaw_fields(p, split)
        if u <= 0 and j <= 0:
            return w
        h = w.get("Head", 0.0) + w.get("Chest", 0.0)
        rest = {b: v for b, v in w.items() if b not in ("Head", "Chest")}
        keep = 1.0 - u - j
        return W.mix((rest, 1.0), ({"Head": w.get("Head", 0.0), "Chest": w.get("Chest", 0.0)}, keep),
                     ({"UpperJaw": h}, u), ({"Jaw": h}, j))

    def tooth_mix(self, w, p):
        """A deep mouth's tooth weights: mouth_mix without the cheek's split, so
        an upper tooth rides the upper jaw and a lower one the jaw, even right
        at a corner (teeth(rigid=True) takes them at the tooth's root)."""
        return self.corner_mix(self.jaw_mix(w, p, split=False), p)

    def mouth_mix(self, w, p):
        """The weights of a piece in the mouth (teeth, the throat): the head's
        share onto the jaws (jaw_mix), then the mouth corners (corner_mix)."""
        return self.corner_mix(self.jaw_mix(w, p), p)

    def corner_point(self):
        """The +X mouth corner on the lip, where MouthL's head sits."""
        _a, x_e, z_e = self.cut(self.corner)
        return (x_e, self.corner, z_e)

    def corner_mix(self, w, p):
        """corner_mix() at this shark's mouth corners. A deep mouth's lips
        aren't tied there (tie 0): its folds round the corners off instead
        (_folds), and tied lips, blended unevenly along the lip, pulled the
        folds' edges off them into slits once the jaws swung from further back
        (DEEP_HINGE)."""
        if not hasattr(self, "_corner_pt"):
            self._corner_pt = self.corner_point()
        return corner_mix(w, p, self._corner_pt, self.corner_reach or max(0.3, 0.65 * (self.corner - self.front)),
                          tie=0.0 if self.deep else 0.5)

    def jaw_half(self, y):
        """The jaw's half profile at y (jaw_half), its lip lowered by the
        resting slot: its whole top at the front of the mouth, where the slot
        runs across."""
        a, x_e, z_e = self.cut(y)
        down = self.slot_at(y)[1]
        if y <= self.front + 1e-6:
            return jaw_half(self.body, y, self.mouth_z(y) - down, (a, x_e, z_e - down), self.jaw_taper(y))
        return jaw_half(self.body, y, self.mouth_z(y), (a, x_e, z_e), self.jaw_taper(y), drop=down)

    def jaw_x(self, y, z):
        """x of the jaw's outer skin at height z below its lip."""
        if self.deep:
            return jaw_x(self.trough_half(y)[0][TROUGH_LIP - 2:], z)
        return jaw_x(self.jaw_half(y), z)

    def plan_mouth(self, upper=(0.13, 0.18), lower=(0.13, 0.20), bite="overbite", **_):
        """Size the mouth's resting slot to its teeth, before the head and jaw
        are built (build_head does it). A grin or an overbite rests with its
        lips apart, so its teeth show in the mouth rather than on the face
        (user, 2026-10-31: "it looks almost like they're glued onto its lips
        right now, instead of being in their mouth"): the slot is as tall as
        the teeth at the front, closing toward the corners, and an overbite's
        sits lower. Other bites keep the lips shut."""
        if bite in ("grin", "overbite"):
            self.slot0 = max(upper[1], lower[1]) if bite == "grin" else upper[1]
            self.slot_share = 0.5 if bite == "grin" else 0.4
            if self.deep:
                # A deep mouth's upper gum hangs over its teeth: the lips part
                # by its height too, so the gum shows over the whole teeth.
                self.slot0 += self.deep["gum"] * upper[1]
        else:
            self.slot0 = 0.0

    def slot_at(self, y):
        """How far the resting slot raises the upper lip and lowers the jaw's
        at station y, (up, down): the slot's height there, split between
        them, closing over the last 40% of the mouth to the corner. The upper
        lip rises no closer than the snout allows at the front, and the jaw
        drops at most half its depth; each takes what the other can't."""
        if not self.slot0:
            return 0.0, 0.0
        t = max(0.0, min(1.0, (self.corner - y) / (self.slot_close * (self.corner - self.front))))
        s = self.slot0 * t * t * (3.0 - 2.0 * t)
        zm = self.mouth_z(y)
        p = self.body.params_at(y)
        room_up = 0.6 * max(0.0, p["zc"] - zm)
        if y <= self.front + 1e-6:
            room_up = min(room_up, self.front_room)
        room_down = 0.5 * max(0.0, zm - (p["zc"] - p["h"]))
        up = min(s * self.slot_share, room_up)
        down = min(s - up, room_down)
        return min(s - down, room_up), down

    def palate_cut(self, y):
        """The palate's cut at y: the mouth's cut raised by the resting slot
        (raise_cut), or the cut itself with the lips shut."""
        up = self.slot_at(y)[0]
        a, x_e, z_e = self.cut(y)
        return raise_cut(self.body, y, self.mouth_z(y) + up, a) if up > 0 else (a, x_e, z_e)

    def mouth_z(self, y):
        m = self.mouth
        if y <= m[0][0]:
            return m[0][1]
        for (y1, z1), (y2, z2) in zip(m, m[1:]):
            if y1 <= y <= y2:
                return z1 + (z2 - z1) * (y - y1) / (y2 - y1)
        return m[-1][1]

    def jaw_taper(self, y):
        """The jaw narrows toward its tip, from 1.0 at the corner to `chin` at
        the front of the mouth (the lemon shark's JAW_TAPER as a curve)."""
        t = max(0.0, min(1.0, (y - self.front) / (self.corner - self.front)))
        return 1.0 - (1.0 - self.chin) * (1.0 - t) ** 2

    def cut(self, y):
        """The mouth's cut at y, (a, x_e, z_e): arch_cut with this shark's arch."""
        return arch_cut(self.body, y, self.mouth_z(y), self.front, self.corner, self.arch)

    def palate_part(self, pts, inside="mouth", lip=None):
        """A palate face's part: "mouth" over the jaw, and the jaw's own skin
        beside it, where the narrower jaw leaves the palate showing from below
        while the mouth is shut. Red there read as a mouth open at the sides."""
        y = geo.centroid(pts)[1]
        if self.over_jaw(pts):
            return self.deep_part("palate", y) if self.deep and inside == "mouth" else inside
        return lip or ("gum" if self.slot0 else self.palate_lip)  # seen through the slot, it's gum

    def over_jaw(self, pts):
        """Whether a palate face lies over the jaw (palate_part)."""
        y = geo.centroid(pts)[1]
        return max(abs(p[0]) for p in pts) <= self.cut(y)[1] * self.jaw_taper(y) * 0.97 + 1e-6

    def deep_part(self, key, y):
        """A deep mouth's palette part for `key` (DEEP_PARTS) at depth y: a
        tuple is a ramp from the mouth's front to its corner, each part taking
        an equal share of the way; behind the corner, its last."""
        return ramp_part(self.deep["parts"][key], (y - self.front) / max(1e-9, self.corner - self.front))

    def lips(self):
        """The upper lip and the jaw's lip, as paths for teeth() (lips),
        parted by the resting slot. A deep mouth's jaw's lip is the trough's
        as built: kept inside the body where it's lowered (trough_half), and
        across the front the top of its front ring, bent round in the U, flat
        over the trough and sloping down the rim to the lip at each side.
        Before, the front teeth stood on an arch below that top and ahead of
        it, and poked out through the chin."""
        if not self.deep:
            return lips(self.cut_ys, self.mouth_z, self.cut, self.jaw_taper, bend=self.front_r,
                        palate=self.palate_cut, drop=lambda y: self.slot_at(y)[1])
        top, jaw = lips(self.cut_ys, self.mouth_z, self.cut, self.jaw_taper, bend=self.front_r,
                        palate=self.palate_cut, drop=lambda y: self.slot_at(y)[1],
                        lip_x=lambda y: self.trough_half(y)[0][TROUGH_LIP][0])
        edge = self._front_edge()
        n = len(self.cut_ys)
        for k in range(n - 1, n + 6):  # the seven points across the front
            x = jaw[k][0]
            for a, b in zip(edge, edge[1:]):
                if a[0] - 1e-9 <= x <= b[0] + 1e-9:
                    u = (x - a[0]) / max(1e-9, b[0] - a[0])
                    jaw[k] = (x, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)
                    break
        return top, jaw

    def _front_edge(self):
        """The top of a deep jaw's front ring as _build_trough builds it
        (trough_half, bent round by bend_jaw), from the -X lip to the +X lip."""
        y0 = self.jaw_rings[0]
        half, _kinds = self.trough_half(y0)
        ring = body.ring_from_half(half, y0)
        if self.front_r > 0:
            ring = bend_jaw(ring, self.palate_cut(y0)[1], self.front_r)
        m = len(half)
        return [ring[2 * m - 1 - k] for k in range(TROUGH_LIP, -1, -1)] + ring[:TROUGH_LIP + 1]

    # ------------------------------------------------------------ building

    def build_body(self, mb, part_fn):
        """The lofted body. In the mouth, the stations are cut along the mouth's
        arch (cut) into a palate ("mouth"), its front curving round in a U
        (front_bend), and the snout's tip rounds into a dome (nose_dome).
        part_fn(kind, k, y, i, j) names every other face: kind is "top",
        "bottom", "side" (k is then the profile segment) or "cap" (i is 0 for
        the snout's cap)."""
        self._part_fn = part_fn
        rings, clamped = [], []
        for st in self.loft_stations:
            half = self.half_fn(st)
            if self.counts:
                half = body.refine_half(half, self.counts, self.caps)
            flags = [False] * len(half)
            if st["y"] in self.cut_ys:
                y = st["y"]
                up = self.slot_at(y)[0]
                if up > 0 and y > self.front + 1e-6:
                    # The lips part over the resting slot, a groove that closes inside.
                    a, x_e, _z = self.cut(y)
                    half, flags = cut_half(half, self.mouth_z(y), (a, x_e, _z))
                    x_in = x_e * self.jaw_taper(y) * 0.97
                    half = groove(half, flags, x_in, self.mouth_z(y) - a * x_in * x_in, self.palate_cut(y)[1:],
                                  lambda z, y=y: self.body.surface_x(y, z))
                else:  # at the front the slot runs across: the whole palate rises
                    half, flags = cut_half(half, self.mouth_z(y) + up, self.palate_cut(y))
            rings.append(body.ring_from_half(half, st["y"]))
            clamped.append(flags + list(reversed(flags)))
        n = len(rings[0])
        n_half = n // 2
        f = [st["y"] for st in self.loft_stations].index(self.cut_ys[0])
        x_e = self.palate_cut(self.cut_ys[0])[1]
        rings[f] = [(x, y - front_bend(x, x_e, self.front_r), z) if c else (x, y, z)
                    for (x, y, z), c in zip(rings[f], clamped[f])]
        dome = None
        if self.nose:
            st0 = self.loft_stations[0]
            d = dome_depth(st0, self.loft_stations[1], self.nose)
            p = self.body.params_at(st0["y"] + d)
            half = self.half_fn(p)
            if self.counts:
                half = body.refine_half(half, self.counts, self.caps)
            rings[0] = body.ring_from_half(half, p["y"])
            dome = nose_dome(rings[0], p["y"], d, p["zc"]) + [rings[0]]

        def kind(j):
            kd, k = body.ring_edge(j, n_half, self.caps)
            if kd == "side" and self.seg_map:
                k = self.seg_map[k]  # the profile segment it was cut from
            return kd, k

        ic = [st["y"] for st in self.loft_stations].index(self.cut_ys[-1])  # the corner's ring
        wall_skin = {}  # a painted corner wall's edge -> the skin its outer half keeps (_split_walls)

        def part(i, j, pts):
            y = geo.centroid(pts)[1]
            if j == -1:
                return part_fn("cap", -1, y, i, j)
            jj = (j + 1) % n
            if i + 1 < len(rings) and all((clamped[i][j], clamped[i][jj], clamped[i + 1][j], clamped[i + 1][jj])):
                return self.palate_part(pts)
            if i + 1 < len(rings) and clamped[i][j] and clamped[i][jj]:
                # No wall from the palate's back down to the throat: the open
                # mouth stretched it across the throat's tunnel (build_mouth),
                # and shut, the jaw covers the gap. Beside the jaw a deep mouth
                # keeps, drops or paints its walls by side_walls, at the corner
                # only: ahead of it such a face is the palate's strip rising to
                # the skin where the cut narrows between two stations, which
                # dropped left a hole by the lip (the angel shark's, 2026-11-01).
                if self.deep:
                    walls = self.deep["side_walls"]
                    if self.over_jaw(pts[:2]):
                        return None
                    if i == ic and walls is not True:
                        if walls is not False:
                            wall_skin[j] = part_fn(*kind(j), y, i, j)
                        return None if walls is False else walls
                elif self.palate_part(pts[:2]) == "mouth":
                    return None
            return part_fn(*kind(j), y, i, j)

        def dome_part(_i, j, pts):
            y = geo.centroid(pts)[1]
            return part_fn("cap", -1, y, 0, j) if j == -1 else part_fn(*kind(j), y, 0, j)

        rows = geo.loft(mb, rings, self.weights, part, caps=(dome is None, True), name="body")
        if self.deep:
            # The palate's back edge, from the +X lip to the -X lip: the throat joins it (_deep_throat).
            ic = [st["y"] for st in self.loft_stations].index(self.cut_ys[-1])
            flags = clamped[ic]
            self._palate_edge = [rows[ic][k] for k in range(len(flags)) if flags[k]]
            # Where the skin behind each corner meets the cheek: the next ring's
            # point at the lip's place in the profile (+X, then -X).
            k_lip = flags.index(True)
            self._cheek_back = (rows[ic + 1][k_lip], rows[ic + 1][len(flags) - 1 - k_lip])
            # The palate's surface across each cut station, (x, z) from the middle
            # out, for laying ridges on it (_palate_ridges).
            ys = [st["y"] for st in self.loft_stations]
            self._palate_profiles = []
            for y in self.cut_ys:
                i = ys.index(y)
                pts = sorted((abs(mb.verts[rows[i][k]][0]), mb.verts[rows[i][k]][2])
                             for k in range(len(clamped[i])) if clamped[i][k])
                self._palate_profiles.append((y, pts))
            # A painted corner wall's corners: P the lip and Q the next point in
            # on the palate's edge, T and R the next ring's at their places.
            self._wall_split = {}
            for j, skin in wall_skin.items():
                jj = (j + 1) % n
                a, b = rows[ic][j], rows[ic][jj]
                out_j = abs(mb.verts[a][0]) >= abs(mb.verts[b][0])
                self._wall_split[j] = dict(P=a if out_j else b, Q=b if out_j else a,
                                           T=rows[ic + 1][j if out_j else jj], R=rows[ic + 1][jj if out_j else j],
                                           ring=ic, skin=skin)
        if dome:
            geo.loft(mb, dome, self.weights, dome_part, caps=(True, False), name="body")

    def build_jaw(self, mb, part="jaw", tongue="tongue"):
        """The lower jaw: its own chunk under the palate's arch (jaw_half),
        narrower than the head and rounding to its tip, so the lip and the
        upper teeth overhang it. Its front curves round with the mouth's and
        closes in a rounded chin (bend_jaw, chin_fan). It runs back to the
        first full station behind the corner, so its underside meets the
        chest's with no notch; behind the corner it follows the throat, as
        the skin there does (jaw_fields), so its back stays inside the head
        when it opens."""
        if self.deep:
            return self._build_trough(mb, part)
        halves = [self.jaw_half(y) for y in self.jaw_rings]
        counts, caps, seg_map = None, (0, 0), None
        if self.fin_tile:
            # On a tiled shark the jaw's skin is cut into tile-sized plates like
            # the body's (refine): its outer segments (2 and 3, the lip's flank
            # and the underside's) and the face across its underside. Whole, they
            # stretched one tile's studs up to 2.7 times on the scaled-up tiers.
            # The arched top (tongue and floor) stays whole, inside the mouth.
            counts = [1] * (len(halves[0]) - 1)
            for half in halves:
                for k in (2, 3):
                    length = math.hypot(half[k + 1][0] - half[k][0], half[k + 1][1] - half[k][1])
                    counts[k] = max(counts[k], math.ceil(length / self.fin_tile - 1e-6))
            caps = (0, max(body.centre_pieces(h[-1][0], self.fin_tile) for h in halves))
            seg_map = [k for k in range(len(counts)) for _ in range(counts[k])]
            halves = [body.refine_half(h, counts, caps) for h in halves]
        rings = [body.ring_from_half(h, y) for h, y in zip(halves, self.jaw_rings)]
        n_half = len(halves[0])
        r = self.front_r
        if r > 0:
            rings[0] = bend_jaw(rings[0], self.palate_cut(self.jaw_rings[0])[1], r)
        if self.fin_tile:
            # And along it: the chin's bend and the jaw's slope make the faces
            # between rings longer than the stations' spacing, so rings are
            # added between, straight between their neighbours (the same shape).
            cut = [rings[0]]
            for a, b in zip(rings, rings[1:]):
                n = max(1, math.ceil(max(math.dist(p, q) for p, q in zip(a, b)) / self.fin_tile - 1e-6))
                cut += [[geo.lerp(p, q, i / n) for p, q in zip(a, b)] for i in range(1, n)] + [b]
            rings = cut

        def name(i, j, _pts):
            if j == -1:  # the back's cap faces into the open mouth; the chin's is skin
                return "mouth" if i > 0 else part
            if counts is None:
                return jaw_part(j, part=part, tongue=tongue)
            kd, k = body.ring_edge(j, n_half, caps)
            if kd == "side":
                k = seg_map[k]  # the jaw_half segment it was cut from, named as jaw_part names it
            if kd == "top" or (kd == "side" and k == 0):
                return tongue
            return "mouth" if kd == "side" and k == 1 else part

        def weights(p, *_):
            if p[1] <= self.corner + 1e-6:
                return self.corner_mix({"Jaw": 1.0}, p)
            t = 1.0 - W.smoothstep((p[1] - self.corner) / (self.hinges[1][0] - self.corner))
            w = W.chain(p[1], SPINE, self.joints, blend=self.spine_blends)
            return self.corner_mix(W.mix((w, 1.0 - t), ({"Jaw": 1.0}, t)), p)

        rows = geo.loft(mb, rings, weights, name, caps=(r <= 0, True), name="jaw")
        if r > 0:
            chin_fan(mb, rows[0], rings[0], geo.centroid(rings[1]), r, weights, part)

    def build_head(self, mb, part_fn, tongue="tongue", **mouth):
        """The body, jaw and mouth, in that order (build_body, build_jaw with
        `tongue` as its floor's middle, build_mouth with `mouth` as its
        options), the mouth's resting slot first sized to its teeth
        (plan_mouth). A long jaw that hangs wide open reads as a tongue
        hanging out; tongue="mouth" makes its floor as dark as the roof."""
        self.plan_mouth(**mouth)
        self.build_body(mb, part_fn)
        self.build_jaw(mb, tongue=tongue)
        self.build_mouth(mb, **mouth)

    def build_mouth(self, mb, upper=(0.13, 0.18), lower=(0.13, 0.20), bite="overbite", count=None,
                    lower_count=None, shrink=0.35, upper_style=None, lower_style=None, seed=1, lower_rows=1):
        """Teeth and the inside of the mouth.

        Two rows of interlocking teeth run along the curved lips (teeth()),
        biggest at the front: the upper jaw's on Head and the lower jaw's on
        Jaw. upper and lower are the front tooth's width and height, `bite`
        how many show with the mouth shut (BITES), and the styles their shape
        (TOOTH_STYLE). A grin or overbite shows them in its resting slot
        (plan_mouth, so build the head with build_head); lower_rows adds
        replacement rows inside the lower jaw.

        Behind the corner a throat runs back into the head, ridged with gill
        arches (throat()). The mouth has no side walls: walls standing in an
        open mouth read as boxes (user, 2026-10-31: "Remove the side mouth
        things on the sharks")."""
        if self.deep:
            return self._build_deep_mouth(mb, upper=upper, lower=lower, bite=bite, count=count,
                                          lower_count=lower_count, shrink=shrink, upper_style=upper_style,
                                          lower_style=lower_style, seed=seed, lower_rows=lower_rows)
        top, jaw = self.lips()

        def floor(y):  # a hidden tooth stops short of the chin's underside, under the snout too
            p = self.body.params_at(max(y, self.front))
            return p["zc"] - p["h"] + 0.04

        teeth(mb, top, jaw, self.body.surface_x, self.jaw_x, upper=upper, lower=lower, bite=bite, count=count,
              lower_count=lower_count, shrink=shrink, upper_style=upper_style, lower_style=lower_style,
              floor=floor, seed=seed, weight_fn=self.mouth_mix, lower_rows=lower_rows)
        yb = self.corner - 0.03
        x, z = self.cut(yb)[1] * 0.95 * self.jaw_taper(yb), self.mouth_z(yb)  # as wide as the back of the mouth
        st = self.body.params_at(self.corner)

        def weights(p, share, floor):  # the floor follows the jaw by its share, the roof the upper jaw
            w = W.chain(p[1], SPINE, self.joints, blend=self.spine_blends)
            roof = self.jaw_mix(w, p, split=False)
            return self.corner_mix(W.mix((roof, 1.0 - floor), (w, floor * (1.0 - share)), ({"Jaw": 1.0}, floor * share)),
                                   p)

        throat(mb, yb, x, z, 0.5 * (self.corner - self.front), weights, rise=0.25 * (st["zc"] - z))

    # ------------------------------------------------------------ deep mouths
    # Shark(deep_mouth=...): a lower jaw that's a trough, folds closing the
    # corners, a ridged throat, a ridged palate and gums by personality (the
    # "deep mouths" functions above). None of it runs without deep_mouth.

    def trough_half(self, y):
        """The deep jaw's half profile at y and its segments' kinds
        (trough_half), lowered by the resting slot as jaw_half is: its lip
        alone, kept inside the body (keep_in), and at the front of the mouth,
        where the slot runs across, its whole top, easing back to the lip
        alone by the next station. With the top left up there, the front teeth
        stood below it and poked out through the chin (the megalodon's,
        2026-11-01)."""
        d = self.deep
        a, x_e, z_e = self.cut(y)
        down = self.slot_at(y)[1]
        zm, drop = self.mouth_z(y), down
        y1 = self.cut_ys[1] if len(self.cut_ys) > 1 else self.corner
        k = max(0.0, min(1.0, (y1 - y) / max(1e-9, y1 - self.front)))
        if k > 0:
            zm, z_e, drop = zm - down * k, z_e - down * k, down * (1.0 - k)
        t = max(0.0, min(1.0, (y - self.front) / (self.corner - self.front)))
        return trough_half(self.body, y, zm, (a, x_e, z_e), self.jaw_taper(y), drop=drop,
                           trough=d["trough"], rim=d["rim"], floor_at=d["floor_at"], tongue=d["tongue"],
                           ramp=W.smoothstep(t / 0.3), tongue_ramp=W.smoothstep((t - TONGUE_FROM) / 0.35),
                           keep_in=down > 0)

    def _jaw_weights(self, p, *_):
        """The lower jaw's weights: Jaw ahead of the corner, and behind it the
        body's own (weights), since there the jaw's skin lies on the body's.
        build_jaw's blend there sent all of it down with the jaw, so with the
        pivots a mouth's length back (DEEP_HINGE) its top tore away from the
        body's skin, which splits round the mouth line."""
        if p[1] <= self.corner + 1e-6:
            return self.corner_mix({"Jaw": 1.0}, p)
        return self.weights(p)

    def _build_trough(self, mb, part="jaw"):
        """build_jaw for a deep mouth: the same chunk, lofted from trough_half,
        so its top is a trough with a rim instead of an arched lid. Its rings
        are kept for the throat and folds to join (_deep_throat, _folds)."""
        d, P = self.deep, self.deep["parts"]
        halves, kinds = [], None
        for y in self.jaw_rings:
            h, kinds = self.trough_half(y)
            halves.append(h)
        counts, caps, seg_map = None, (0, 0), None
        if self.fin_tile:
            # The skin segments are cut into tile-sized plates, as build_jaw cuts its own.
            counts = [1] * (len(halves[0]) - 1)
            for half in halves:
                for k, kd in enumerate(kinds):
                    if kd == "skin":
                        length = math.hypot(half[k + 1][0] - half[k][0], half[k + 1][1] - half[k][1])
                        counts[k] = max(counts[k], math.ceil(length / self.fin_tile - 1e-6))
            caps = (0, max(body.centre_pieces(h[-1][0], self.fin_tile) for h in halves))
            seg_map = [k for k in range(len(counts)) for _ in range(counts[k])]
            halves = [body.refine_half(h, counts, caps) for h in halves]
        rings = [body.ring_from_half(h, y) for h, y in zip(halves, self.jaw_rings)]
        ring_ys = list(self.jaw_rings)
        n_half = len(halves[0])
        r = self.front_r
        if r > 0:
            rings[0] = bend_jaw(rings[0], self.palate_cut(self.jaw_rings[0])[1], r)
        if self.fin_tile:
            cut, cut_ys = [rings[0]], [ring_ys[0]]
            for a, b, yb in zip(rings, rings[1:], ring_ys[1:]):
                n = max(1, math.ceil(max(math.dist(p, q) for p, q in zip(a, b)) / self.fin_tile - 1e-6))
                cut += [[geo.lerp(p, q, i / n) for p, q in zip(a, b)] for i in range(1, n)] + [b]
                cut_ys += [None] * (n - 1) + [yb]
            rings, ring_ys = cut, cut_ys
        ic = ring_ys.index(self.cut_ys[-1])
        gums = d["gums"]

        tongue_from = self.front + TONGUE_FROM * (self.corner - self.front)

        def name(i, j, pts):
            # Behind the corner only the skin is built: the throat joins the
            # trough at the corner, and the trough's inside behind it, which
            # follows the jaw less than the throat does, poked into it.
            if j == -1:
                return None if i > 0 else part
            kd, k = body.ring_edge(j, n_half, caps)
            if kd == "bottom":
                return part
            if kd == "top":
                kind = "tongue"
            else:
                kind = kinds[seg_map[k] if seg_map else k]
            if kind != "skin" and i >= ic:
                return None
            if kind == "tongue" and geo.centroid(pts)[1] < tongue_from:
                kind = "floor"  # the tongue sits at the back, by the throat
            return ramp_part(trough_part(kind, gums, P, part),
                             (geo.centroid(pts)[1] - self.front) / (self.corner - self.front))

        rows = geo.loft(mb, rings, self._jaw_weights, name, caps=(r <= 0, True), name="jaw")
        # Behind the corner the jaw's skin meets the cheek (_folds), whose fan
        # runs from the corner back to the body's point at the lip's place
        # (_cheek_back): the jaw's lip there moves onto that line, with the
        # body's weights, so the two share an edge. Its own lip, higher up and
        # following the jaw, left a slit open in big bites.
        m = n_half
        for k, back in ((TROUGH_LIP, self._cheek_back[0]), (2 * m - 1 - TROUGH_LIP, self._cheek_back[1])):
            a, b = mb.verts[rows[ic][k]], mb.verts[back]
            for i in range(ic + 1, len(rows)):
                v = rows[i][k]
                t = min(1.0, (mb.verts[v][1] - a[1]) / max(1e-9, b[1] - a[1]))
                mb.verts[v] = geo.lerp(a, b, t)
                mb.weights[v] = dict(mb.weights[back]) if t >= 1.0 - 1e-6 else self.weights(mb.verts[v])
        if r > 0:
            chin_fan(mb, rows[0], rings[0], geo.centroid(rings[1]), r, self._jaw_weights, part)
        # The trough at the corner, from the +X lip round the floor to the -X lip.
        m = n_half
        right = [rows[ic][k] for k in range(TROUGH_LIP, -1, -1)]
        left = [rows[ic][2 * m - 1 - k] for k in range(0, TROUGH_LIP + 1)]
        self._trough_corner = right + left

    def _folds(self, mb, top, jaw):
        """The corners' fleshy folds (the references: "fleshy folds join the
        upper and lower jaws at the corners and stretch as the mouth opens, so
        the gape is a rounded hole with walls all round"). Each joins the
        upper lip to the lower one from the corner forward `corners` of the
        mouth's length, its free edge curving back toward the corner. Its rows
        blend the two lips' weights, so it stretches open between the jaws.
        At rest it tucks in behind the teeth (`tuck`), out of sight in the
        shut mouth; open, that tuck is a groove down the side of the gape. A
        groove shows some faces' backs from some angles, which Roblox doesn't
        draw, so each fold is three skins: its face (part `fold`) and a lining
        facing out behind it, and a lining facing in. Behind the corner a fan
        of skin (`cheek`) closes the side of the head between the open jaws.
        Returns each side's inner back column (top to bottom), for the throat."""
        d, P = self.deep, self.deep["parts"]
        R, C = 4, 3
        reach = d["corners"] * (self.corner - self.front)
        x_c = self.cut(self.corner)[1]
        tuck = d["tuck"] if d["tuck"] is not None else INSET + 0.6 * TOOTH_STYLE["depth"] + 0.012
        th = 0.012 * x_c  # the fold's thickness, outer skin to inner lining
        wu, wl = self.weights, self._jaw_weights  # the upper lip's weights (the palate's) and the lower's
        out = {}
        for side in (1, -1):
            up = top[::-1] if side > 0 else top  # the lips from this corner forward
            lo = jaw[::-1] if side > 0 else jaw
            o = (float(side), 0.0, 0.0)

            def at(path, y):
                for a, b in zip(path, path[1:]):
                    if (a[1] - y) * (b[1] - y) <= 0 and abs(a[1] - b[1]) > 1e-9:
                        return geo.lerp(a, b, (y - a[1]) / (b[1] - a[1]))
                return path[0]

            ends = (self._palate_edge[0] if side > 0 else self._palate_edge[-1],
                    self._trough_corner[0] if side > 0 else self._trough_corner[-1])
            layers = ([], [], [])  # outer, mid, inner: [c][r] vertex ids
            for c in range(C + 1):
                rows = ([], [], [])
                for r in range(R + 1):
                    f = r / R
                    if c == 0 and r in (0, R):
                        for row in rows:
                            row.append(ends[0 if r == 0 else 1])
                        continue
                    y = self.corner - reach * (c / C) * (1.0 - 0.55 * 4.0 * f * (1.0 - f))
                    pu, pl = at(up, y), at(lo, y)
                    fold = math.sin(math.pi * f)
                    fold *= c / C  # none at the corner itself, so the throat's mouth has straight sides
                    q = geo.sub(geo.lerp(pu, pl, f), geo.mul(o, tuck * fold))
                    w = W.mix((wu(pu), 1.0 - W.smoothstep(f)), (wl(pl), W.smoothstep(f)))
                    for k, row in enumerate(rows):  # the layers part only inside the fold
                        if k and c and 0 < r < R:
                            row.append(mb.vert(geo.sub(q, geo.mul(o, 0.5 * k * th * fold)), w))
                        else:
                            row.append(rows[0][-1] if k else mb.vert(q, w))
                for layer, row in zip(layers, rows):
                    layer.append(row)
            outer, mid, inner = layers

            # Faces are wound by the grid, not by their rest-pose normals: shut,
            # a fold lies nearly flat, and a normal test there picks either
            # side. (c, r), (c+1, r), (c+1, r+1), (c, r+1) faces +X (forward
            # along the lip, then down).
            def put(q, part, flip):
                q = q[::-1] if flip else q
                q = [k for n_, k in enumerate(q) if k not in q[:n_]]
                if len(q) >= 3:
                    y = geo.centroid([mb.verts[k] for k in q])[1]
                    mb.face(q, ramp_part(part, (y - self.front) / (self.corner - self.front)))

            for c in range(C):
                for r in range(R):
                    for layer, part, faces_in in ((outer, P["fold"], False), (mid, P["wall"], False),
                                                  (inner, P["wall"], True)):
                        put([layer[c][r], layer[c + 1][r], layer[c + 1][r + 1], layer[c][r + 1]], part,
                            (side > 0) == faces_in)
            for r in range(R):  # the free edge, facing forward
                put([outer[C][r], outer[C][r + 1], inner[C][r + 1], inner[C][r]], P["wall"], side > 0)
            # The cheek behind the corner: opening, the skin between the upper
            # jaw's corner and the body behind it tore open down to the jaw,
            # showing the throat's outside from the side. A fan from the body's
            # point there to the fold's back edge closes it.
            back = self._cheek_back[0 if side > 0 else 1]
            for r in range(R):
                put([back, outer[0][r + 1], outer[0][r]], P["cheek"], side > 0)
            out[side] = [inner[0][r] for r in range(1, R)]
        return out

    def _deep_throat(self, mb, folds):
        """The throat (user, 2026-10-31: "Give the sharks an interior"; the
        references: "a ridged tunnel into darkness"): a tunnel from the whole
        back of the mouth, joined to the palate's back edge, the folds and the
        trough at the corner, ridged with `arches` gill arches, pale crests
        over dark gaps, narrowing into a black gullet `throat` mouth-lengths
        back. Its rings follow the jaws less the deeper they are, so it
        stretches open like a funnel."""
        d, P = self.deep, self.deep["parts"]
        ring0 = list(self._palate_edge) + folds[-1] + list(reversed(self._trough_corner)) + list(reversed(folds[1]))
        pts = [mb.verts[k] for k in ring0]
        # Its faces are wound by the ring's order, which runs counter-clockwise
        # seen from the front (the palate's edge leftward, the trough rightward),
        # so each faces into the tunnel: shut, the mouth's ring is too flat for
        # a normal test.
        if sum(a[0] * b[2] - b[0] * a[2] for a, b in zip(pts, pts[1:] + pts[:1])) < 0:
            ring0, pts = ring0[::-1], pts[::-1]
        zs = [p[2] for p in pts]
        y0 = self.corner
        c0 = (0.0, y0, 0.5 * (max(zs) + min(zs)))
        hw = max(abs(p[0]) for p in pts)
        hh = 0.5 * (max(zs) - min(zs))
        # Arc-length shares round ring0.
        seg = [math.dist(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
        total = sum(seg)
        t0 = [sum(seg[:i]) / total for i in range(len(pts))]
        length = d["throat"] * (self.corner - self.front)
        st = self.body.params_at(self.corner)
        rise = 0.25 * (st["zc"] - c0[2])
        # (how far back, scale, part of the strip up to it): a lining, then
        # arches (a crest, smaller, whose front faces the mouth: pale; then a
        # gap behind it: dark), then the gullet.
        last = {k: ramp_part(P[k], 1.0) for k in ("lining", "throat", "arch", "gullet")}
        # A filter feeder's throat (`rakers`) stays a wide, round tube.
        tube = d["rakers"] > 0
        steps = [(0.08, 0.93, last["lining"], "lining")]
        n_arch = max(1, d["arches"])
        for k in range(n_arch):
            u = (k + 1) / (n_arch + 1)
            s = 0.97 - (TUBE_NARROW if tube else 0.62) * u
            steps += [(0.08 + 0.84 * (u - 0.5 / (n_arch + 1)), s + 0.06, last["throat"], "gap"),
                      (0.08 + 0.84 * u, s, last["arch"], "arch")]
        steps += [(1.0, TUBE_END if tube else 0.22, last["gullet"], "gullet")]
        N = 16
        # Points of ring0 at even shares round it, for the rings behind.
        def ring0_at(t):
            t %= 1.0
            i = max(0, bisect.bisect_right(t0, t) - 1)
            a, b = pts[i], pts[(i + 1) % len(pts)]
            u = (t - t0[i]) / max(1e-9, seg[i] / total)
            return geo.lerp(a, b, u), (mb.weights[ring0[i]], mb.weights[ring0[(i + 1) % len(pts)]], u)

        tj = [(j + 0.5) / N for j in range(N)]
        base = [ring0_at(t) for t in tj]
        pivot = self.hinges[1][0] - self.corner
        prev, prev_t = ring0, t0
        crests = []  # each gill arch's crest ring, its centre and size, for the rakers
        for k, (back, scale, part, kind) in enumerate(steps):
            y = y0 + back * length
            c = (0.0, y, c0[2] + rise * back)
            still = W.smoothstep(back * length / max(1e-6, 1.6 * pivot))  # how little it follows the jaws
            round_ = min(1.0, back * (TUBE_ROUND if tube else 1.6))  # rounder the deeper it goes
            ids = []
            for (q, (wa, wb, u)) in base:
                x, z = q[0], q[2] - c0[2]
                ang = math.atan2(z / max(1e-6, hh), x / max(1e-6, hw))
                ex, ez = hw * math.cos(ang), hh * math.sin(ang)
                x = (x + (ex - x) * round_) * scale
                z = (z + (ez - z) * round_) * scale
                p = (x, y, c[2] + z)
                w0 = W.mix((wa, 1.0 - u), (wb, u))
                w = W.mix((w0, 1.0 - still), (W.chain(y, SPINE, self.joints, blend=self.spine_blends), still))
                ids.append(mb.vert(p, w))
            if k == 0:
                stitch(mb, prev, prev_t, ids, tj, part)
            else:
                for j in range(N):
                    mb.face([prev[j], prev[(j + 1) % N], ids[(j + 1) % N], ids[j]], part)
            if kind == "arch":
                crests.append((ids, c, scale))
            prev, prev_t = ids, tj
        mb.face(prev, last["gullet"])
        if tube:
            angles = [math.atan2((q[2] - c0[2]) / max(1e-6, hh), q[0] / max(1e-6, hw)) for q, _w in base]
            self._rakers(mb, crests, angles, hw, hh, 0.84 * length / (n_arch + 1))

    def _rakers(self, mb, crests, angles, hw, hh, spacing):
        """A filter feeder's gill rakers (deep_mouth `rakers`; style.md,
        "Mouths have depth": no teeth, the open mouth a huge tube with gill
        rakers): a comb of pale teeth round each gill arch's crest, `rakers`
        to an arch and `raker_len` of its half width long, so the open mouth
        reads as a round tube lined with sieves. The crests are ellipses (hw
        by hh, times their scale) whose points sit at `angles` round them;
        the rakers are spaced evenly by angle, not along the ring, which
        crowds its points onto the roof and floor of the shut mouth's flat
        throat, and each points along the ellipse's inward normal (straight
        down from the roof, straight in from the sides) and leans back over
        the dark gap behind its arch. Each is two triangles ridged toward the
        mouth (as lying_tooth's) in part `raker`, on its arch's weights where
        it stands, so it opens with the arch. In the shut mouth the ones on
        the roof and floor cross the flat throat into the head, out of sight;
        in the open one they stand in the tube."""
        d, P = self.deep, self.deep["parts"]
        part = ramp_part(P["raker"], 1.0)
        n = d["rakers"]
        order = sorted(range(len(angles)), key=lambda k: angles[k])
        ring_a = [angles[k] for k in order]
        for ring, c, scale in crests:
            a_, b_ = hw * scale, hh * scale
            width = RAKER_WIDTH * 2.0 * math.pi * math.sqrt(0.5 * (a_ * a_ + b_ * b_)) / n
            reach = d["raker_len"] * a_
            for j in range(n):
                th = -math.pi + 2.0 * math.pi * (j + 0.5) / n
                p = (a_ * math.cos(th), c[1], c[2] + b_ * math.sin(th))
                # its weights: the arch's two points either side of it, by angle
                k = bisect.bisect_right(ring_a, th) % len(ring_a)
                lo, hi = ring_a[k - 1], ring_a[k]
                span = (hi - lo) % (2.0 * math.pi) or 2.0 * math.pi
                u = ((th - lo) % (2.0 * math.pi)) / span
                w = W.mix((mb.weights[ring[order[k - 1]]], 1.0 - u), (mb.weights[ring[order[k]]], u))
                along = geo.norm((-a_ * math.sin(th), 0.0, b_ * math.cos(th)))
                inward = geo.norm((-math.cos(th) / max(1e-6, a_), 0.0, -math.sin(th) / max(1e-6, b_)))
                tip = geo.add(geo.add(p, geo.mul(inward, reach)), (0.0, RAKER_LEAN * spacing, 0.0))
                ridge = geo.add(geo.lerp(p, tip, 0.3), (0.0, -0.3 * width, 0.0))
                ids = [mb.vert(q, w) for q in (geo.sub(p, geo.mul(along, 0.5 * width)), ridge,
                                                geo.add(p, geo.mul(along, 0.5 * width)), tip)]
                mb.face([ids[0], ids[1], ids[3]], part, outward=(0.0, -1.0, 0.0), prism="tooth")
                mb.face([ids[1], ids[2], ids[3]], part, outward=(0.0, -1.0, 0.0), prism="tooth")

    def _build_deep_mouth(self, mb, upper=(0.13, 0.18), lower=(0.13, 0.20), bite="overbite", count=None,
                          lower_count=None, shrink=0.35, upper_style=None, lower_style=None, seed=1, lower_rows=1):
        """build_mouth for a deep mouth: the same front rows of teeth, then
        the folds and the throat (and, by gum level, the gums and spare rows)."""
        top, jaw = self.lips()

        def floor(y):
            p = self.body.params_at(max(y, self.front))
            return p["zc"] - p["h"] + 0.04

        teeth(mb, top, jaw, self.body.surface_x, self.jaw_x, upper=upper, lower=lower, bite=bite, count=count,
              lower_count=lower_count, shrink=shrink, upper_style=upper_style, lower_style=lower_style,
              floor=floor, seed=seed, weight_fn=self.tooth_mix, lower_rows=lower_rows, rigid=True,
              mirror_cusps=True, clear=CLEAR)
        d = self.deep
        if d["gum"] > 0:
            self._upper_gum(mb, top, upper, shrink, count)
        if d["rows"]:
            self._spare_rows(mb, top, jaw, upper, lower, shrink, count)
        if d["ridges"]:
            self._palate_ridges(mb)
        folds = self._folds(mb, top, jaw)
        self._deep_throat(mb, folds)

    def _palate_z(self, x, y):
        """The palate's height at (x, y), between the cut stations' profiles."""
        prof = self._palate_profiles

        def at(pts):
            x_ = abs(x)
            if x_ <= pts[0][0]:
                return pts[0][1]
            for (x1, z1), (x2, z2) in zip(pts, pts[1:]):
                if x1 <= x_ <= x2:
                    return z1 + (z2 - z1) * (x_ - x1) / max(1e-9, x2 - x1)
            return pts[-1][1]

        if y <= prof[0][0]:
            return at(prof[0][1])
        for (y1, p1), (y2, p2) in zip(prof, prof[1:]):
            if y1 <= y <= y2:
                t = (y - y1) / (y2 - y1)
                return at(p1) + (at(p2) - at(p1)) * t
        return at(prof[-1][1])

    def _upper_gum(self, mb, top, upper, shrink, count):
        """The upper gum (gums "light" or "realistic"): a ridge along the inside
        of the upper lip that the upper teeth grow out of, `gum` of the front
        tooth's height deep, shrinking toward the corners with the teeth. Its
        outer slope shows between the lip and the teeth at rest, the whole of
        it from below when the mouth opens (user, 2026-10-31: "the realistic
        gums read as more scary, menacing, or evil like jaws")."""
        d, P = self.deep, self.deep["parts"]
        total, _n, _s_at, size = _tooth_spots(top, upper[0], shrink, count)
        depth = TOOTH_STYLE["depth"]
        run, rows = 0.0, []
        for i, t_ in enumerate(top):
            if i:
                run += math.dist(top[i - 1], t_)
            o = _outward(top, i)
            k = size(run)
            gh = d["gum"] * upper[1] * k
            gw = INSET + depth + 1.2 * gh
            pts = [geo.add(geo.sub(t_, geo.mul(o, 0.006)), (0.0, 0.0, 0.012)),
                   geo.sub(geo.sub(t_, geo.mul(o, INSET + 0.6 * depth)), (0.0, 0.0, gh)),
                   geo.add(geo.sub(t_, geo.mul(o, gw)), (0.0, 0.0, 0.03))]
            rows.append([mb.vert(q, self.mouth_mix({"Head": 1.0}, q)) for q in pts])
        self._gum_rows = [[mb.verts[k] for k in row] for row in rows]  # where the spare rows lie
        for i in range(len(top) - 1):
            a, b = rows[i], rows[i + 1]
            o = _outward(top, i)
            for k in range(2):
                q = [a[k], b[k], b[k + 1], a[k + 1]]
                # The outer slope is the pink gum; the inner one, wide, darkens
                # into the mouth (gum_in), or the roof read as a pink field.
                part = P["gum"] if k == 0 else self.deep_part("gum_in", 0.5 * (top[i][1] + top[i + 1][1]))
                mb.face(q, ramp_part(part, 0.0), outward=geo.add(geo.mul(o, 1.0 if k == 0 else -1.0),
                                                                 (0.0, 0.0, -1.0)))

    def _spare_rows(self, mb, top, jaw, upper, lower, shrink, count):
        """Spare teeth folded behind each jaw's front row, as a real shark's
        replacement rows lie (the references show two or three rows): `rows`
        rows, each smaller, staggered between the row in front, lying flat on
        the gum's inner slope with their tips pointing into the mouth, the
        upper ones up toward the palate, the lower ones down into the trough.
        Two triangles each (lying_tooth)."""
        d = self.deep
        total, n, s_at, size = _tooth_spots(top, upper[0], shrink, count)
        L = self.corner - self.front
        gum = getattr(self, "_gum_rows", None)
        depth = TOOTH_STYLE["depth"]
        for r in range(1, d["rows"] + 1):
            scale, u = 0.72 ** r, 0.3 + 0.32 * (r - 1)
            for k in range(n - r):
                s = s_at(k + 0.5 + 0.5 * r)
                if abs(2.0 * s / total - 1.0) > 0.86:
                    continue
                f = size(s) * scale
                p, i, t = _path_at(top, s)
                o = geo.norm(geo.lerp(_outward(top, i), _outward(top, i + 1), t))
                along = geo.norm(geo.cross(UP, o))
                if gum:  # the upper gum's inner slope, crest to palate
                    K, B = geo.lerp(gum[i][1], gum[i + 1][1], t), geo.lerp(gum[i][2], gum[i + 1][2], t)
                else:  # the palate behind the teeth
                    K = geo.sub(p, geo.mul(o, INSET + depth))
                    B = geo.sub(K, geo.mul(o, 0.12 * L))
                way = geo.norm(geo.sub(B, K))
                up = geo.norm(geo.cross(along, way))
                if geo.dot(up, geo.add(geo.mul(o, -1.0), (0.0, 0.0, -1.0))) < 0:
                    up = geo.mul(up, -1.0)
                root = geo.add(geo.lerp(K, B, u), geo.mul(up, 0.003))
                lying_tooth(mb, root, along, geo.add(root, geo.mul(way, 0.75 * upper[1] * f)), up, upper[0] * f,
                            self.tooth_mix({"Head": 1.0}, root))
            for k in range(n - 1 - r):
                s = s_at(k + 1.0 + 0.5 * r)
                if abs(2.0 * s / total - 1.0) > 0.86:
                    continue
                f = size(s) * scale
                _p, i, t = _path_at(top, s)
                o = geo.norm(geo.lerp(_outward(top, i), _outward(top, i + 1), t))
                along = geo.norm(geo.cross(UP, o))
                pj = geo.lerp(jaw[i], jaw[i + 1], t)
                half, _kinds = self.trough_half(max(self.front, min(self.corner, pj[1])))
                (xg, zg), (xc, zc), xj = half[4], half[5], half[TROUGH_LIP][0]
                C = geo.sub(pj, geo.mul(o, xj - xc))
                C = (C[0], C[1], zc)  # the crest
                G = geo.sub(pj, geo.mul(o, xj - xg))
                G = (G[0], G[1], zg)  # the foot of the gum's inner slope
                way = geo.norm(geo.sub(G, C))
                up = geo.norm(geo.cross(along, way))
                if geo.dot(up, geo.add(geo.mul(o, -1.0), (0.0, 0.0, 1.0))) < 0:
                    up = geo.mul(up, -1.0)
                root = geo.add(geo.lerp(C, G, u), geo.mul(up, 0.003))
                lying_tooth(mb, root, along, geo.add(root, geo.mul(way, 0.75 * lower[1] * f)), up, lower[0] * f,
                            self.tooth_mix({"Jaw": 1.0}, root))

    def _palate_ridges(self, mb):
        """Ridges across the palate (the references: "the ridged palate"), pale
        over the dark roof of the mouth: low tents from gum to gum, between the
        front third of the mouth and its corner."""
        d, P = self.deep, self.deep["parts"]
        L = self.corner - self.front
        n = d["ridges"]
        K = 6
        for j in range(n):
            y = self.front + L * (0.34 + 0.5 * j / max(1, n - 1))
            xr = 0.8 * self.cut(y)[1] * self.jaw_taper(y) * 0.97
            hw, h = 0.035 * L, 0.028 * L
            rows = []
            for k in range(K + 1):
                x = -xr + 2.0 * xr * k / K
                pts = [(x, y - hw, self._palate_z(x, y - hw) + 0.004), (x, y, self._palate_z(x, y) - h),
                       (x, y + hw, self._palate_z(x, y + hw) + 0.004)]
                rows.append([mb.vert(q, self.weights(q)) for q in pts])
            ridge = self.deep_part("ridge", y)
            for k in range(K):
                a, b = rows[k], rows[k + 1]
                mb.face([a[0], b[0], b[1], a[1]], ridge, outward=(0.0, -1.0, -1.0))
                mb.face([a[1], b[1], b[2], a[2]], ridge, outward=(0.0, 1.0, -1.0))
            for row, sx in ((rows[0], -1.0), (rows[-1], 1.0)):
                mb.face(row, ridge, outward=(sx, 0.0, -0.2))

    def lid_offset(self, side):
        """Where a parked blink lid waits, off straight behind its closed spot:
        lid_shift (inward, back, up) in drawn studs. On a thin head over a big
        eye, lids parked straight behind it poked through the roof of the open
        mouth (the blue shark's, 2026-10-31); the lid moves back by the same
        amount when it closes (lids())."""
        i, b, u = self.lid_shift
        return (-side * i, b, u)

    def eye_frame(self, side):
        """Where each eye sits and which way it faces: off the surface normal,
        turned by eye_turn (forward, up). Returns (base, u, v, out)."""
        p, n = self.body.surface_frame(self.eye_y, self.eye_z, side=side)
        out = geo.norm(geo.add(n, (0.0, self.eye_turn[0], self.eye_turn[1])))
        v = geo.norm(geo.sub(UP, geo.mul(out, geo.dot(UP, out))))
        return geo.sub(p, geo.mul(out, 0.05)), geo.cross(v, out), v, out

    def brow_frame(self, side):
        """The brow's centre, the head's normal there, and the brow's direction.
        The brow lies flat on the head along its whole length."""
        cocked = 1 if self.brow_cock_side == "L" else -1
        cock_tilt, cock_lift = self.brow_cock if side == cocked else (0.0, 0.0)
        p, n = self.body.surface_frame(self.eye_y + 0.02, self.eye_z + self.eye_size + self.brow_lift + cock_lift,
                                       side=side)
        tilt = math.radians(self.brow_tilt + cock_tilt)  # front (inner) end raised: friendly and eager
        d = (0.0, -math.cos(tilt), math.sin(tilt))
        d = geo.norm(geo.sub(d, geo.mul(n, geo.dot(d, n))))
        if self.brow_turn:
            # brow_tilt turns the brow before it's laid on the head, so a head
            # that slopes under it flattens the tilt away; brow_turn turns it
            # on the skin, so the angle reads against the eye as given.
            up = geo.norm(geo.cross(n, d))
            if up[2] < 0:
                up = geo.mul(up, -1.0)
            a = math.radians(self.brow_turn)
            d = geo.norm(geo.add(geo.mul(d, math.cos(a)), geo.mul(up, math.sin(a))))
        return geo.add(p, geo.mul(n, self.brow_half[2] - self.brow_sink)), n, d

    def build_eyes(self, mb, brows=True):
        """Eyes with whites, an iris that slides on an eye bone, half-eye lids,
        resting lids if the face has them (lid_rest), and a brow on its own
        bone over each eye (brows=False for an eerie, browless face)."""
        rest = self.lid_rest[0] > 0 or self.lid_rest[1] > 0
        k = self.gaze_max / self.eye_size
        shaped = self.brow_curve or self.brow_end or self.brow_taper != 1.0 or self.brow_tufts
        for s in (1, -1):
            L = "L" if s > 0 else "R"
            base, u, v, out = self.eye_frame(s)
            fsign = 1.0 if geo.dot(FWD, u) >= 0 else -1.0
            look = (self.gaze[0] * fsign * k, EYE_LOOK[1] + self.gaze[1] * k)
            pupil = self.pupil if isinstance(self.pupil, (int, float)) else self.pupil[0 if s > 0 else 1]
            frame = geo.eye(mb, base, out, UP, self.eye_size, self.jaw_mix({"Head": 1.0}, base),
                            moving_weights={"Eye" + L: 1.0},
                            iris=self.iris, pupil=pupil, look=look,
                            highlights=self._glints(look, fsign),
                            base_depth=EYE_DEPTH, pupil_aspect=self.pupil_aspect, chamfer=self.eye_round,
                            aspect=self.eye_aspect, slant=-self.eye_slant * fsign,
                            rim=(self.eye_rim, "eye_rim") if self.eye_rim else None,
                            ring=(self.iris_ring, "eye_ring") if self.iris_ring else None)
            for upper in (True, False):
                name = ("LidUpper" if upper else "LidLower") + L
                # Blink lids close a little further out over resting lids, so the two never share a plane.
                geo.eyelid(mb, geo.add(base, self.lid_offset(s)), frame, self.eye_size, {name: 1.0}, upper=upper,
                           park=self.lid_park,
                           lift_extra=0.010 if rest else 0.0, chamfer=self.eye_round)
            if rest:
                self._resting_lids(mb, base, frame, fsign, {"LidRest" + L: 1.0})
            if brows:
                c, n, d = self.brow_frame(s)
                if shaped:
                    brow(mb, c, n, d, self.brow_half, {"Brow" + L: 1.0}, curve=self.brow_curve, end=self.brow_end,
                         taper=self.brow_taper, tufts=self.brow_tufts, sink=self.brow_sink,
                         surface=lambda q, s=s: self.body.surface_frame(q[1], q[2], side=s))
                else:
                    geo.box(mb, c, (d, geo.cross(n, d), n), self.brow_half, {"Brow" + L: 1.0}, "brow")

    def _glints(self, look, fsign):
        """The eye's catchlights (SPARKLE), each kept clear of the resting lids:
        a heavy upper lid covered the high glint and left a friendly shark's
        eye dead, and a smiling lower lid covered the low ones. A glint the
        lids don't reach stays where it is. Units are shares of the eye's size."""
        out = []
        for x, y, hs in SPARKLE[self.sparkle]:
            x *= fsign
            gx = look[0] + x
            margin = 0.03
            for cover, tilt, upper in ((self.lid_rest[0], self.lid_tilt[0], True),
                                       (self.lid_rest[1], self.lid_tilt[1], False)):
                if cover <= 0:
                    continue
                m = math.tan(math.radians(tilt)) * fsign
                edge = (1.02 * (1.0 - 2.0 * cover) if upper else -1.02 * (1.0 - 2.0 * cover)) - m * gx
                if upper and look[1] + y + hs + margin > edge:
                    y = max(edge - hs - margin - look[1], -self.iris + hs)
                elif not upper and look[1] + y - hs - margin < edge:
                    y = min(edge + hs + margin - look[1], self.iris - hs)
            out.append((x, y, hs))
        return tuple(out)

    def _resting_lids(self, mb, base, frame, fsign, weights):
        """Skin over the top (or bottom) of the eye at rest, with a dark lash
        along its edge: the face's resting lids (lid_rest, lid_tilt). They ride
        on LidRestL/R, which wide() pulls back into the head for wide eyes."""
        u, v, o, front = frame["u"], frame["v"], frame["o"], frame["front"]
        h = 1.02 * self.eye_size
        c = self.eye_round * h
        w = h * self.eye_aspect  # a wide or narrow eye's lids are its width
        c = min(c, 0.9 * w)
        outline = [(w - c, h), (w, h - c), (w, -(h - c)), (w - c, -h), (-(w - c), -h), (-w, -(h - c)),
                   (-w, h - c), (-(w - c), h)]
        plane = geo.add(base, geo.mul(o, front + 0.001))

        def at(q):
            return geo.add(plane, geo.add(geo.mul(u, q[0]), geo.mul(v, q[1])))

        for cover, tilt, upper in ((self.lid_rest[0], self.lid_tilt[0], True),
                                   (self.lid_rest[1], self.lid_tilt[1], False)):
            if cover <= 0:
                continue
            m = math.tan(math.radians(tilt)) * fsign  # the edge drops toward the snout when tilt > 0
            e = h - cover * 2.0 * h if upper else -h + cover * 2.0 * h
            sign = 1.0 if upper else -1.0
            poly, cut = _clip(outline, lambda q, e=e, m=m, sign=sign: sign * (q[1] - (e - m * q[0])))
            if len(poly) < 3:
                continue
            geo.prism(mb, [at(q) for q in poly], geo.mul(o, 0.006), weights, "lid", name="lid")
            # Walls down the eye's sides into the head, along every edge but the
            # lid's line: from the side, the white's own walls showed past a flat
            # lid (user, 2026-10-31: "the eye still pokes past the eyelid").
            back = geo.mul(o, -(front + 0.06))
            cx = sum(q[0] for q in poly) / len(poly)
            cy = sum(q[1] for q in poly) / len(poly)
            mid = geo.add(at((cx, cy)), geo.mul(back, 0.5))
            for k, a in enumerate(poly):
                b = poly[(k + 1) % len(poly)]
                if cut and {a, b} == set(cut):
                    continue
                quad = [at(a), at(b), geo.add(at(b), back), geo.add(at(a), back)]
                mb.face([mb.vert(p, weights) for p in quad], "lid", inside=mid, prism="lid")
            if cut:
                a, b = at(cut[0]), at(cut[1])
                d = geo.norm(geo.sub(b, a))
                n = geo.cross(o, d)
                if geo.dot(n, v) * sign < 0:
                    n = geo.mul(n, -1.0)  # toward the lid
                mid = geo.add(geo.mul(geo.add(a, b), 0.5), geo.add(geo.mul(o, 0.007), geo.mul(n, 0.03 * self.eye_size)))
                geo.box(mb, mid, (d, n, o), (math.dist(a, b) * 0.48, 0.06 * self.eye_size, 0.0025), weights, "lash",
                        name="lid")

    def plates_under(self, ys):
        """The loft's ring indices i whose plates (between stations i and i+1)
        hold any of the given y values. Stamps can't land on shared tiles, so a
        tiled shark keeps exactly these plates off the tiles for its gill
        stamps; extra untiled plates cost room in the map."""
        loft = [st["y"] for st in self.loft_stations]
        return {i for i, (a, b) in enumerate(zip(loft, loft[1:])) if any(a - 1e-6 <= y <= b + 1e-6 for y in ys)}

    def gills(self, mb, ys, z=0.0, length=0.28, width=0.04, sizes=None, lean=8.0, flap=0.022, drop=0.0,
              stamp=True, cover=False, slit=None):
        """Gill slits per side, one per y: each an inset slit in the colour map
        with a raised skin flap along its front edge, so they read in relief
        (user, 2026-10-31: "Add a bit more detail to the gills on the sharks,
        specified to each shark type"). sizes gives each slit's length as a
        share of `length` (default: shortening toward the back); lean tilts
        their tops back, in degrees; flap is how far the flaps stand off the
        skin (0 for slits alone); drop lowers the back slits, over the
        pectoral fin as on catsharks and nurse sharks; stamp=False leaves the
        slits out where stud tiles cover the skin; cover=True gives one gill
        cover over them all with a single slit behind, as on the ratfish and
        their kin. The flaps take the skin's own part (the part_fn given to
        build_body). slit, a palette part, builds each slit as a thin dark
        plate on the skin (gill_slit) instead of stamping it, so the plates
        under it can share the stud tiles; give stamp=False with it."""
        sizes = sizes or [1.0 - 0.05 * k for k in range(len(ys))]
        if cover:
            y, half = 0.5 * (ys[0] + ys[-1]), 0.5 * (ys[-1] - ys[0]) + width
            for s in (1, -1):
                p, n = self.body.surface_frame(y, z, side=s)
                gill_flap(mb, p, n, length, half / 0.7, lean, s, flap, self.weights(p), self.skin_part(y, z),
                          ahead=0.0)
                q, m = self.body.surface_frame(ys[-1] + 1.2 * width, z, side=s)
                if stamp:
                    mb.stamp("gill", q, m, length=length, width=width, depth=0.32, align="up", angle=-lean * s)
                if slit:
                    gill_slit(mb, lambda yy, zz, s=s: self.body.surface_frame(yy, zz, side=s), q, m, length, width,
                              lean, s, self.weights(q), slit)
            return
        for s in (1, -1):
            for k, y in enumerate(ys):
                zz = z - drop * k / max(1, len(ys) - 1)
                p, n = self.body.surface_frame(y, zz, side=s)
                size = length * sizes[k]
                if stamp:
                    mb.stamp("gill", p, n, length=size, width=width, depth=0.32, align="up", angle=-lean * s)
                if slit:
                    gill_slit(mb, lambda yy, zz2, s=s: self.body.surface_frame(yy, zz2, side=s), p, n, size, width,
                              lean, s, self.weights(p), slit)
                if flap:
                    gill_flap(mb, p, n, size, width, lean, s, flap, self.weights(p), self.skin_part(y, zz))

    def scars(self, mb, marks, side=1, width=0.035, part="scar"):
        """Scars on one side (user, 2026-11-24: each shark more its own): each
        of `marks`, (y, z, length, lean), a thin plate on the skin in palette
        part `part`, as a built gill slit is (gill_slit), `length` long and
        leaning `lean` degrees back from upright. Two or three side by side
        read as a rake of claws or teeth; one long one as a cut. Keep them
        pale on a dark shark and dark on a pale one, and off skin tones."""
        for y, z, length, lean in marks:
            pt, n = self.body.surface_frame(y, z, side=side)
            gill_slit(mb, lambda yy, zz: self.body.surface_frame(yy, zz, side=side), pt, n, length, width, lean,
                      side, self.weights(pt), part)

    def skin_part(self, y, z):
        """The part the body's own skin takes at (y, z) on its side, from the
        part_fn build_body was given."""
        st = self.body.params_at(y)
        half = self.half_fn(st)
        k = 0
        for k, ((_x1, z1), (_x2, z2)) in enumerate(zip(half, half[1:])):
            if min(z1, z2) <= z <= max(z1, z2):
                break
        i = max(0, len([s for s in self.loft_stations if s["y"] <= y]) - 1)
        return self._part_fn("side", k, y, i, k)

    def _split_walls(self, mb):
        """A painted corner wall (deep_mouth side_walls a part) as two
        triangles split from the lip at the corner (P) to the next ring's inner
        point (R): the inner one (P, Q, R), which shows inside the open mouth,
        takes the part, and the outer one (P, R, T), which closes the skin at
        the jaw's seam at rest and never shows in a big bite, keeps the body's.
        Left a quad, the export split most heads' walls along the other
        diagonal, so either half showed in both: painted, a dark notch behind
        the corner at rest; skin, a pale sliver in the open mouth (the great
        white's, 2026-11-01). The outer half goes on the end, so no other
        face moves."""
        for j, w in getattr(self, "_wall_split", {}).items():
            f = next((k for k, m in enumerate(mb.meta) if m.get("loft") == "body" and m.get("ring") == w["ring"]
                      and m.get("edge") == j), None)
            if f is None or len(mb.faces[f]) != 4:
                continue
            face = list(mb.faces[f])
            face = face[face.index(w["P"]):] + face[:face.index(w["P"])]  # P first, so R is opposite it
            halves = (face[:3], [face[0], face[2], face[3]])
            inner, outer = halves if w["Q"] in halves[0] else halves[::-1]
            mb.faces[f] = tuple(inner)
            mb.faces.append(tuple(outer))
            mb.parts.append(w["skin"])
            mb.meta.append(dict(mb.meta[f]))

    def finish(self, mb):
        """Hang the jaw open by its resting gape, then scale the finished mesh to
        its built size. The gape turns everything on Jaw about its pivot, as the
        skin would; a part weighted partly to Jaw (the throat) turns partly. A
        deep mouth's painted corner walls are split first (_split_walls)."""
        if self.deep:
            self._split_walls(mb)
        if any(self.rest_smile):
            for i, (p, w) in enumerate(zip(mb.verts, mb.weights)):
                for L, k in (("L", self.rest_smile[0]), ("R", self.rest_smile[1])):
                    f = w.get("MouthUpper" + L, 0.0) + w.get("MouthLower" + L, 0.0)
                    if f > 0 and k:
                        d = k * 0.26 * (self.corner - self.front)
                        p = (p[0], p[1] + f * 0.3 * abs(d), p[2] + f * d)
                mb.verts[i] = p
        if self.rest_gape:
            hy, hz = self.hinges[1]
            a = math.radians(self.rest_gape)
            c, s = math.cos(a), math.sin(a)
            for i, (p, w) in enumerate(zip(mb.verts, mb.weights)):
                f = w.get("Jaw", 0.0) + w.get("MouthLowerL", 0.0) + w.get("MouthLowerR", 0.0)  # these ride Jaw
                if f > 0:
                    y, z = p[1] - hy, p[2] - hz
                    mb.verts[i] = (p[0], hy + y + f * (y * c - z * s - y), hz + z + f * (y * s + z * c - z))
        if self.scale != 1.0:
            geo.scale_mesh(mb, self.scale)

    # ------------------------------------------------------------ rig

    def _z(self, y):
        return self.body.params_at(y)["zc"]

    def bones(self, extra):
        """Root, the spine chain, Jaw, the face bones, then `extra` (fins and tail
        lobes, drawn at the shark's drawn size), all scaled to the built size."""
        j = self.joints
        tip = self.stations[0]["y"]
        out = [
            dict(name="Root", head=(0, 0, 0), tail=(0, -0.6, 0)),
            dict(name="Chest", head=(0, j[1], self._z(j[1])), tail=(0, j[0], self._z(j[0])), parent="Root"),
            dict(name="Head", head=(0, j[0], self._z(j[0])), tail=(0, tip + 0.04, self._z(tip)), parent="Chest"),
            # The jaws pivot behind the mouth's corner, the lower one down in
            # the throat and the upper one up in the head, which it carries
            # with the snout, palate, upper teeth, eyes and brows (jaw_hinges,
            # jaw_fields; chomp()).
            dict(name="Jaw", head=(0, *self.hinges[1]), tail=(0, self.front, self.mouth_z(self.front)),
                 parent="Head"),
            dict(name="UpperJaw", head=(0, *self.hinges[0]), tail=(0, self.front, self.mouth_z(self.front) + 0.15),
                 parent="Head"),
        ]
        for s in (1, -1):
            c, _n, d = self.brow_frame(s)
            out.append(dict(name="Brow" + ("L" if s > 0 else "R"), head=c, tail=geo.add(c, geo.mul(d, 0.2)),
                            parent="UpperJaw"))
        for s in (1, -1):
            L = "L" if s > 0 else "R"
            base, _u, v, o = self.eye_frame(s)
            pivot = geo.add(base, geo.mul(o, EYE_FRONT - EYE_PIVOT))
            out.append(dict(name="Eye" + L, head=pivot, tail=geo.add(pivot, geo.mul(o, 0.25)), parent="UpperJaw"))
            for upper in (True, False):
                c = geo.add(geo.add(base, geo.mul(o, EYE_FRONT - self.lid_park)), self.lid_offset(s))  # parked
                out.append(dict(name=("LidUpper" if upper else "LidLower") + L, head=c,
                                tail=geo.add(c, geo.mul(v, 0.15 if upper else -0.15)), parent="UpperJaw"))
            c = geo.add(base, geo.mul(o, EYE_FRONT))  # the resting lids, in front of the eye
            out.append(dict(name="LidRest" + L, head=c, tail=geo.add(c, geo.mul(v, 0.12)), parent="UpperJaw"))
        cx, cy, cz = self.corner_point()
        for s in (1, -1):  # each corner's upper lip rides the upper jaw, its lower lip the jaw (corner_mix)
            c = (s * cx, cy, cz)
            for lip, parent in (("Upper", "UpperJaw"), ("Lower", "Jaw")):
                out.append(dict(name="Mouth" + lip + ("L" if s > 0 else "R"), head=c, tail=(s * cx, cy + 0.15, cz),
                                parent=parent))
        chain = [("Spine1", j[1], j[2], "Root"), ("Spine2", j[2], j[3], "Spine1"), ("Spine3", j[3], j[4], "Spine2"),
                 ("Spine4", j[4], j[5], "Spine3"), ("Tail", j[5], self.tail_end, "Spine4")]
        for name, a, b, parent in chain:
            out.append(dict(name=name, head=(0, a, self._z(a)), tail=(0, b, self._z(b)), parent=parent))
        out += extra
        k = self.scale
        return [dict(b, head=geo.mul(b["head"], k), tail=geo.mul(b["tail"], k)) for b in out]

    # ------------------------------------------------------------ poses
    # The lemon shark's conventions: Root rz > 0 turns the snout toward +X;
    # Root rx < 0 lifts the snout; Jaw rx > 0 opens the mouth; tail bones
    # rz < 0 swing the tail toward +X; left pectoral ry > 0 lowers it.

    @staticmethod
    def swing(total, toward_left=True):
        """Spread a tail swing over the spine, more toward the tail."""
        share = (0.10, 0.18, 0.24, 0.26, 0.22)
        sign = -1.0 if toward_left else 1.0
        return {b: (0.0, 0.0, sign * total * f) for b, f in zip(TAIL_BONES, share)}

    @staticmethod
    def pitch(total):
        return {b: (f * total, 0, 0) for b, f in zip(TAIL_BONES, (0.10, 0.18, 0.24, 0.26, 0.22))}

    @staticmethod
    def fins_down(deg):
        return {"PectoralL": (0, deg, 0), "PectoralR": (0, -deg, 0)}

    def brows(self, deg):
        """Swing both brows about their centre in the plane of the head's surface:
        deg > 0 drops the front (inner) end into an angry V, deg < 0 raises it."""
        pose = {}
        for s in (1, -1):
            _c, n, d = self.brow_frame(s)
            sign = -1.0 if geo.cross(n, d)[2] > 0 else 1.0  # +angle about n turns d toward n x d
            pose["Brow" + ("L" if s > 0 else "R")] = {"axes": [(n, sign * deg)]}
        return pose

    def look(self, ahead=0.0, up=0.0):
        """Gaze as a fraction of the room the iris has: ahead > 0 looks toward
        the snout, up > 0 looks up, 1 is as far as it goes. It's where the eyes
        end up, so the move is from the resting gaze."""
        pose = {}
        length = math.hypot(ahead, up)
        if length > 1.0:
            ahead, up = ahead / length, up / length
        ahead, up = ahead - self.gaze[0], up - self.gaze[1]
        for s in (1, -1):
            _b, u, v, _o = self.eye_frame(s)
            toward_snout = 1.0 if geo.dot(FWD, u) > 0 else -1.0
            offset = geo.add(geo.mul(u, ahead * toward_snout * self.gaze_max), geo.mul(v, up * self.gaze_max))
            pose["Eye" + ("L" if s > 0 else "R")] = {"loc": geo.mul(offset, self.scale)}
        return pose

    def bite(self, deg=None):
        """The jaw open to bite: `gape` degrees unless given."""
        return {"Jaw": (self.gape if deg is None else deg, 0, 0)}

    def chomp(self, deg=None, upper=0.35):
        """A big bite: the mouth open `deg` degrees in all (gape plus a third,
        at most 100, unless given), `upper` of it the upper jaw swinging up
        (UpperJaw rx < 0) and the rest the lower jaw dropping, for big bites
        and stretched, cartoony ones. A deep mouth's jaws swing from further
        back, so its default is DEEP_CHOMP of that."""
        if deg is None:
            deg = min(100.0, self.gape * 1.35) * (DEEP_CHOMP if self.deep else 1.0)
        return {"Jaw": (deg * (1.0 - upper), 0, 0), "UpperJaw": (-deg * upper, 0, 0)}

    def smile(self, k=1.0, sides="LR"):
        """Mouth corners up and back (k > 0, a smile) or down (k < 0, a frown),
        scaled to the mouth; one side alone is a smirk."""
        d = k * 0.26 * (self.corner - self.front)
        return {"Mouth" + lip + L: {"loc": geo.mul((0.0, 0.3 * abs(d), d), self.scale)}
                for L in sides for lip in ("Upper", "Lower")}

    def wide(self, sides="LR"):
        """Resting lids pulled back into the head: eyes wide open."""
        pose = {}
        for L in sides:
            _b, _u, _v, o = self.eye_frame(1 if L == "L" else -1)
            pose["LidRest" + L] = {"loc": geo.mul(o, -(EYE_FRONT + 0.06) * self.scale)}
        return pose

    def lids(self, upper=False, lower=False, sides="LR"):
        """Close lids over their half of each eye. Upper alone is an angry or
        sleepy squint, lower alone a happy squint, both a blink."""
        pose = {}
        for L in sides:
            _b, _u, _v, out = self.eye_frame(1 if L == "L" else -1)
            for closed, name in ((upper, "LidUpper"), (lower, "LidLower")):
                if closed:
                    move = geo.sub(geo.mul(out, self.lid_park), self.lid_offset(1 if L == "L" else -1))
                    pose[name + L] = {"loc": geo.mul(move, self.scale)}
        return pose

    def expressions(self, focus, camera, base_pose=None):
        """The lemon shark's EXPRESSIONS sheet for this shark. ANGRY swings the
        brows to the same V on every shark: one already set in a V at rest
        (brow_tilt < 0) swings less, or it stood up like a horn."""
        angry, happy = self.brows(max(6.0, 22.0 + min(0.0, self.brow_tilt))), self.brows(-12)
        return dict(
            base_pose=base_pose or {"Root": (-4, 0, 22)}, focus=focus, camera=camera,
            items=[
                ("NEUTRAL", {}),
                ("LOOK AHEAD", self.look(ahead=1.0)),
                ("LOOK UP", self.look(up=1.0)),
                ("BLINK", self.lids(upper=True, lower=True)),
                ("HAPPY", pose(self.lids(lower=True), happy, self.smile(0.8), {"Jaw": (8, 0, 0)})),
                ("ANGRY", pose(self.lids(upper=True), angry, self.smile(-0.6), {"Jaw": (14, 0, 0)})),
                ("SLEEPY", pose(self.lids(upper=True), self.brows(6), self.look(up=-0.7))),
                ("SURPRISED", pose(self.brows(-22), self.wide(), {"Jaw": (24, 0, 0)}, self.look(up=0.3))),
                ("WINK", pose(self.lids(upper=True, lower=True, sides="R"), happy, self.smile(0.6),
                              {"Jaw": (6, 0, 0)})),
                ("SMILE", pose(happy, self.smile(1.0))),
                ("FROWN", pose(self.brows(8), self.smile(-1.0))),
                ("SMIRK", pose(self.brows(-8), self.smile(1.0, sides="R"), self.look(ahead=0.6))),
            ],
        )


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


def mirror(stations, side):
    """A left (+X) fin's stations mirrored to the given side."""
    return [dict(d, le=(d["le"][0] * side, d["le"][1], d["le"][2]), te=(d["te"][0] * side, d["te"][1], d["te"][2]))
            for d in stations]
