"""Helper H's kit for the five SCP bosses (2026-10-31): scp-169, scp-3000, scp-3700-1, scp-3700-2, scp-1128.

Shared pieces for recipes drawn at their built size (studs), not on a template, with macro studs (the
overnight brief): a tiled loft, a boss's eye with its lids, rocks and trees for an island back, decals for
markings on a curved skin, balls, tentacles, bone chains and pose helpers. Plain Python, no Blender.

A recipe imports it with:

    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
    import h_scp as H
"""
import math
import random

from studkit import body, geo
from studkit import weights as W
from studkit.shark import SPARKLE, _clip, brow, curve  # noqa: F401  (re-exported for the recipes)

UP = (0.0, 0.0, 1.0)
FWD = (0.0, -1.0, 0.0)


# ---------------------------------------------------------------- bodies

def tiled_loft(mb, key_stations, half_fn, tile, weight_fn, part_fn, caps=(True, True), name="body", uncut=(),
               cut_caps=True):
    """A body lofted through key stations, refined so its plates come out about tile-sized (body.refine,
    body.refine_caps), as studkit.shark does for a tiled shark. part_fn(kind, k, a, b, pts) names each face:
    kind is "top", "bottom", "side" or "cap", k the original profile segment of a side face, a and b the
    stations at the face's two ends (the same station for a cap), pts its corners. `uncut` lists profile
    segments never cut (palette parts that carry no studs). Returns the refined stations."""
    stations, counts, _ = body.refine(key_stations, half_fn, tile)
    for k in uncut:
        counts[k] = 1
    seg_map = [k for k in range(len(counts)) for _ in range(counts[k])]
    capn = body.refine_caps(stations, half_fn, tile) if cut_caps else (0, 0)
    halves = [body.refine_half(half_fn(st), counts, capn) for st in stations]
    rings = [body.ring_from_half(h, st["y"]) for h, st in zip(halves, stations)]
    n_half = len(halves[0])
    last = len(stations) - 1

    def part(i, j, pts):
        if j == -1:
            return part_fn("cap", -1, stations[i], stations[i], pts)
        kind, k = body.ring_edge(j, n_half, capn)
        return part_fn(kind, seg_map[k] if kind == "side" else -1, stations[i], stations[min(i + 1, last)], pts)

    geo.loft(mb, rings, lambda p, i: weight_fn(p, i), part, caps=caps, name=name)
    return stations


def zmid(pts):
    return sum(p[2] for p in pts) / len(pts)


def ymid(pts):
    return sum(p[1] for p in pts) / len(pts)


# ---------------------------------------------------------------- eyes

class BossEye:
    """One eye of a boss, built like a shark's (geo.eye, geo.eyelid, resting lids) at any size: every depth,
    layer and park distance is a share of the eye's half size, the shares the 0.19-stud shark eye uses.

    base: where the eye's plates start (set a little into the skin); out: the way it faces; size: half
    height of the white. L is "L" or "R" (bone names get it). The iris, pupil and glints ride Eye<L>; the
    blink lids LidUpper<L> and LidLower<L> wait `park` behind the eye; resting lids (rest=(upper, lower)
    shares of the eye's height, tilt in degrees, the edge dropping toward the front for tilt > 0) ride
    LidRest<L>. prefix names the bones of a creature with more than one pair of eyes."""

    def __init__(self, base, out, size, L, weights, iris=0.68, pupil=0.40, look=(0.0, 0.0), sparkle=1,
                 ring=None, rim=None, aspect=1.0, round_=0.42, slant=0.0, pupil_aspect=1.0, rest=(0.0, 0.0),
                 tilt=(0.0, 0.0), park=1.6, lids=True, parts=geo.EYE_PARTS, prefix="", up=UP,
                 lid_parts=("lid", "lash"), front_sign=None):
        self.base, self.out, self.size, self.L = base, geo.norm(out), size, L
        self.weights, self.iris, self.pupil, self.look = weights, iris, pupil, look
        self.sparkle, self.ring, self.rim = sparkle, ring, rim
        self.aspect, self.round, self.slant, self.pupil_aspect = aspect, round_, slant, pupil_aspect
        self.rest, self.tilt, self.park, self.lids, self.parts = rest, tilt, park * size, lids, parts
        self.prefix, self.up, self.lid_parts = prefix, up, lid_parts
        self.depth, self.layer = 0.53 * size, 0.032 * size
        self.front = geo.eye_front(self.depth, self.layer, parts)
        o = self.out
        v = geo.norm(geo.sub(up, geo.mul(o, geo.dot(up, o))))
        self.u, self.v = geo.cross(v, o), v
        # +1 when the eye's u axis points toward the creature's front (-Y): glints and lid tilts mirror by it
        self.fsign = front_sign if front_sign is not None else (1.0 if geo.dot(FWD, self.u) >= 0 else -1.0)
        self.frame = None

    def name(self, what):
        return self.prefix + what + self.L

    def glints(self):
        """SPARKLE's glints, moved clear of the resting lids (studkit.shark.Shark._glints)."""
        out = []
        for x, y, hs in SPARKLE[self.sparkle]:
            x *= self.fsign
            gx = self.look[0] + x
            for cover, tilt, upper in ((self.rest[0], self.tilt[0], True), (self.rest[1], self.tilt[1], False)):
                if cover <= 0:
                    continue
                m = math.tan(math.radians(tilt)) * self.fsign
                edge = (1.02 * (1.0 - 2.0 * cover) if upper else -1.02 * (1.0 - 2.0 * cover)) - m * gx
                if upper and self.look[1] + y + hs + 0.03 > edge:
                    y = max(edge - hs - 0.03 - self.look[1], -self.iris + hs)
                elif not upper and self.look[1] + y - hs - 0.03 < edge:
                    y = min(edge + hs + 0.03 - self.look[1], self.iris - hs)
            out.append((x, y, hs))
        return tuple(out)

    def build(self, mb):
        s = self.size
        self.frame = geo.eye(mb, self.base, self.out, self.up, s, self.weights, parts=self.parts,
                             iris=self.iris, pupil=self.pupil, look=self.look, highlights=self.glints(),
                             base_depth=self.depth, layer=self.layer, chamfer=self.round,
                             moving_weights={self.name("Eye"): 1.0}, pupil_aspect=self.pupil_aspect,
                             aspect=self.aspect, slant=-self.slant * self.fsign, rim=self.rim, ring=self.ring)
        resting = self.rest[0] > 0 or self.rest[1] > 0
        if self.lids:
            for upper in (True, False):
                geo.eyelid(mb, self.base, self.frame, s, {self.name("LidUpper" if upper else "LidLower"): 1.0},
                           upper=upper, park=self.park, back=0.32 * s, plate=0.042 * s, chamfer=self.round,
                           parts=self.lid_parts, lift_extra=0.053 * s if resting else 0.0)
        if resting:
            self._resting(mb, {self.name("LidRest"): 1.0})
        return self.frame

    def _resting(self, mb, weights):
        """Skin over the top (or bottom) of the eye at rest, with walls down the eye's sides and a lash line
        (studkit.shark.Shark._resting_lids, at this eye's size)."""
        f = self.frame
        u, v, o, front = f["u"], f["v"], f["o"], f["front"]
        s = self.size
        h = 1.02 * s
        c = min(self.round * h, 0.9 * h * self.aspect)
        w = h * self.aspect
        outline = [(w - c, h), (w, h - c), (w, -(h - c)), (w - c, -h), (-(w - c), -h), (-w, -(h - c)),
                   (-w, h - c), (-(w - c), h)]
        plane = geo.add(self.base, geo.mul(o, front + 0.005 * s))

        def at(q):
            return geo.add(plane, geo.add(geo.mul(u, q[0]), geo.mul(v, q[1])))

        for cover, tilt, upper in ((self.rest[0], self.tilt[0], True), (self.rest[1], self.tilt[1], False)):
            if cover <= 0:
                continue
            m = math.tan(math.radians(tilt)) * self.fsign
            e = h - cover * 2.0 * h if upper else -h + cover * 2.0 * h
            sign = 1.0 if upper else -1.0
            poly, cut = _clip(outline, lambda q, e=e, m=m, sign=sign: sign * (q[1] - (e - m * q[0])))
            if len(poly) < 3:
                continue
            geo.prism(mb, [at(q) for q in poly], geo.mul(o, 0.032 * s), weights, self.lid_parts[0], name="lid")
            back = geo.mul(o, -(front + 0.32 * s))
            cx = sum(q[0] for q in poly) / len(poly)
            cy = sum(q[1] for q in poly) / len(poly)
            mid = geo.add(at((cx, cy)), geo.mul(back, 0.5))
            for k, a in enumerate(poly):
                b = poly[(k + 1) % len(poly)]
                if cut and {a, b} == set(cut):
                    continue
                quad = [at(a), at(b), geo.add(at(b), back), geo.add(at(a), back)]
                mb.face([mb.vert(p, weights) for p in quad], self.lid_parts[0], inside=mid, prism="lid")
            if cut:
                a, b = at(cut[0]), at(cut[1])
                d = geo.norm(geo.sub(b, a))
                n = geo.cross(o, d)
                if geo.dot(n, v) * sign < 0:
                    n = geo.mul(n, -1.0)
                mid = geo.add(geo.mul(geo.add(a, b), 0.5), geo.add(geo.mul(o, 0.037 * s), geo.mul(n, 0.03 * s)))
                geo.box(mb, mid, (d, n, o), (math.dist(a, b) * 0.48, 0.06 * s, 0.013 * s), weights,
                        self.lid_parts[1], name="lid")

    def bones(self, parent):
        """Eye, blink lids and resting lid bones for this eye (built size)."""
        o, v, s = self.out, self.v, self.size
        pivot = geo.add(self.base, geo.mul(o, self.front - 1.8 * s))
        out = [dict(name=self.name("Eye"), head=pivot, tail=geo.add(pivot, geo.mul(o, 1.3 * s)), parent=parent)]
        if self.lids:
            c = geo.add(self.base, geo.mul(o, self.front - self.park))
            for upper in (True, False):
                out.append(dict(name=self.name("LidUpper" if upper else "LidLower"), head=c,
                                tail=geo.add(c, geo.mul(v, (0.8 if upper else -0.8) * s)), parent=parent))
        if self.rest[0] > 0 or self.rest[1] > 0:
            c = geo.add(self.base, geo.mul(o, self.front))
            out.append(dict(name=self.name("LidRest"), head=c, tail=geo.add(c, geo.mul(v, 0.6 * s)), parent=parent))
        return out

    # poses
    def gaze(self, ahead=0.0, up=0.0, room=0.30):
        """Slide the iris: ahead > 0 toward the front, up > 0 up, as shares of `room` (of the eye's size)."""
        off = geo.add(geo.mul(self.u, ahead * self.fsign * room * self.size), geo.mul(self.v, up * room * self.size))
        return {self.name("Eye"): {"loc": off}}

    def blink(self, upper=True, lower=True):
        pose = {}
        for closed, what in ((upper, "LidUpper"), (lower, "LidLower")):
            if closed and self.lids:
                pose[self.name(what)] = {"loc": geo.mul(self.out, self.park)}
        return pose

    def wide(self):
        """Resting lids back into the head: the eye opens wide."""
        if self.rest[0] <= 0 and self.rest[1] <= 0:
            return {}
        return {self.name("LidRest"): {"loc": geo.mul(self.out, -(self.front + 0.36 * self.size))}}

    def droop(self, share):
        """Resting lids slid further over the eye by `share` of its height (a heavier, sleepier lid)."""
        if self.rest[0] <= 0:
            return {}
        return {self.name("LidRest"): {"loc": geo.mul(self.v, -2.0 * share * self.size)}}


# ---------------------------------------------------------------- rocks and trees

def crag(mb, base, radius, height, weights, tile, parts=("rock", "rock_top"), seed=0, top=0.45, lean=(0.0, 0.0),
         sink=None, jag=0.22, sides=7, cap_rise=0.08, flat=1.0, shape=None, levels=None, lower=0.0):
    """A faceted rock rising from `base` (x, y, z): an island peak on a giant's back. Rings of `sides` (more
    when needed, so no face is wider than `tile`) narrow toward the top, each corner jittered by `jag`; rings
    are added up its height so no face is taller than `tile`; the top is a low dome cut into a fan (with an
    inner ring on a big top), in parts[1]. `flat` squashes it across Y (an elongated ridge when < 1, along
    the body when > 1 stretches it along Y). Its foot sinks `sink` below base (default a fifth of its height)
    so it grows out of the skin. shape(t) gives the radius share up its height (t from 0 at the sunk foot to
    1 at the top; default a cone narrowing to `top`); with parts[2], the sides below `lower` of its height
    above base take parts[2] (green lower slopes under a rocky peak). Returns the top's centre."""
    rng = random.Random(seed)
    sink = 0.2 * height if sink is None else sink
    sides = max(sides, math.ceil(2.0 * math.pi * radius * max(1.0, flat) / tile - 1e-6))
    levels = max(levels or 2, math.ceil((height + sink) / tile - 1e-6))
    jit = [1.0 + rng.uniform(-jag, jag) for _ in range(sides)]
    ang0 = rng.uniform(0, 2 * math.pi)
    shape = shape or (lambda t: 1.0 - (1.0 - top) * t ** 0.9)
    rings = []
    for k in range(levels + 1):
        t = k / levels
        z = base[2] - sink + (height + sink) * t
        r = radius * shape(t)
        cx = base[0] + lean[0] * height * t
        cy = base[1] + lean[1] * height * t
        ring = []
        for a in range(sides):
            ang = ang0 + 2.0 * math.pi * a / sides
            rr = r * (jit[a] if 0 < k < levels else 0.5 * (1.0 + jit[a]))
            ring.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang) * flat, z))
        rings.append(ring)
    w = weights if callable(weights) else (lambda p: weights)
    rows = [[mb.vert(p, w(p)) for p in ring] for ring in rings]
    for k in range(levels):
        inside = geo.centroid(rings[k] + rings[k + 1])
        z_mid = 0.5 * (rings[k][0][2] + rings[k + 1][0][2]) - base[2]
        side = parts[2] if len(parts) > 2 and z_mid < lower * height else parts[0]
        for a in range(sides):
            b = (a + 1) % sides
            mb.face([rows[k][a], rows[k][b], rows[k + 1][b], rows[k + 1][a]], side, inside=inside, prism="crag")
    top_ring = rings[-1]
    c = geo.centroid(top_ring)
    apex = (c[0], c[1], c[2] + cap_rise * height)
    r_top = radius * shape(1.0)
    below = (c[0], c[1], c[2] - height)
    if r_top > 0.9 * tile:
        inner = [geo.lerp(apex, p, 0.5) for p in top_ring]
        inner = [(p[0], p[1], p[2] + 0.35 * (apex[2] - c[2])) for p in inner]
        ri = [mb.vert(p, w(p)) for p in inner]
        for a in range(sides):
            b = (a + 1) % sides
            mb.face([rows[-1][a], rows[-1][b], ri[b], ri[a]], parts[1], inside=below, prism="crag")
        ring_ids = ri
    else:
        ring_ids = rows[-1]
    ai = mb.vert(apex, w(apex))
    for a in range(sides):
        b = (a + 1) % sides
        mb.face([ring_ids[a], ring_ids[b], ai], parts[1], inside=below, prism="crag")
    return apex


def tree(mb, foot, height, weights, parts=("trunk", "leaves"), seed=0, kind="round"):
    """A blocky Roblox-classic tree standing on `foot`: a trunk and a canopy of two stacked boxes ("round")
    or a tall cone of three ("pine"). Trees at true size (15-30 studs) say how big the back they stand on is."""
    rng = random.Random(seed)
    X, Y, Z = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)
    a = rng.uniform(0, math.pi / 2)
    u = (math.cos(a), math.sin(a), 0.0)
    v = (-math.sin(a), math.cos(a), 0.0)
    trunk_h = height * (0.42 if kind == "round" else 0.30)
    tw = height * 0.07
    geo.box(mb, (foot[0], foot[1], foot[2] + trunk_h * 0.5 - height * 0.05), (u, v, Z),
            (tw, tw, trunk_h * 0.5 + height * 0.05), weights, parts[0], name="tree")
    if kind == "round":
        z0 = foot[2] + trunk_h
        geo.box(mb, (foot[0], foot[1], z0 + height * 0.18), (u, v, Z), (height * 0.30, height * 0.30, height * 0.18),
                weights, parts[1], name="tree")
        geo.box(mb, (foot[0], foot[1], z0 + height * 0.44), (v, u, Z), (height * 0.20, height * 0.20, height * 0.12),
                weights, parts[1], name="tree")
    else:
        z = foot[2] + trunk_h
        for k, (r, hh) in enumerate(((0.26, 0.16), (0.19, 0.14), (0.11, 0.12))):
            geo.box(mb, (foot[0], foot[1], z + hh * height), (u if k % 2 == 0 else v, v if k % 2 == 0 else u, Z),
                    (r * height, r * height, hh * height), weights, parts[1], name="tree")
            z += 1.6 * hh * height
    del X, Y


class HeightField:
    """The height of a surface given as quads (4 corner points each, any orientation), looked up at (x, y)
    from above: for laying decals exactly on a loft whose rings aren't lined up with X or Y (the guardian's
    crescent shield). z(x, y) returns the highest surface there, or `default`."""

    def __init__(self, quads, cell=20.0):
        self.cell = cell
        self.tris = []
        self.grid = {}
        for q in quads:
            for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                idx = len(self.tris)
                self.tris.append(tri)
                xs, ys = [p[0] for p in tri], [p[1] for p in tri]
                for gx in range(int(math.floor(min(xs) / cell)), int(math.floor(max(xs) / cell)) + 1):
                    for gy in range(int(math.floor(min(ys) / cell)), int(math.floor(max(ys) / cell)) + 1):
                        self.grid.setdefault((gx, gy), []).append(idx)

    def z(self, x, y, default=None):
        best = None
        for idx in self.grid.get((int(math.floor(x / self.cell)), int(math.floor(y / self.cell))), ()):
            a, b, c = self.tris[idx]
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(d) < 1e-12:
                continue
            l1 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d
            l2 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d
            l3 = 1.0 - l1 - l2
            if min(l1, l2, l3) >= -1e-6:
                zz = l1 * a[2] + l2 * b[2] + l3 * c[2]
                best = zz if best is None else max(best, zz)
        return default if best is None else best


def decal(mb, outline, surface, lift, weights, part, rings=2):
    """A thin flat marking laid on a surface: a convex 2D outline (x, y points) cut into a fan with `rings`
    rings from its centre, every point dropped onto surface(x, y) -> z and lifted `lift` above it, facing up.
    For markings on a dome (the face on a carapace) that one flat plate would float off at its edges."""
    w = weights if callable(weights) else (lambda p: weights)
    cx = sum(p[0] for p in outline) / len(outline)
    cy = sum(p[1] for p in outline) / len(outline)

    def at(x, y):
        return (x, y, surface(x, y) + lift)

    centre = mb.vert(at(cx, cy), w(at(cx, cy)))
    layers = []
    for r in range(1, rings + 1):
        f = r / rings
        layers.append([mb.vert(at(cx + (x - cx) * f, cy + (y - cy) * f), w(at(cx + (x - cx) * f, cy + (y - cy) * f)))
                       for x, y in outline])
    n = len(outline)
    for k in range(n):
        mb.face([centre, layers[0][k], layers[0][(k + 1) % n]], part, outward=UP, prism="decal")
        for r in range(rings - 1):
            mb.face([layers[r][k], layers[r + 1][k], layers[r + 1][(k + 1) % n], layers[r][(k + 1) % n]], part,
                    outward=UP, prism="decal")


def ribbon(mb, p0, p1, width, surface, lift, weights, part, step=8.0):
    """A long thin decal (a scar, a crack) from p0 to p1 (2D), laid on surface(x, y) -> z as a ladder of
    quads every `step` studs, so it follows a curved surface. One flat strip() sank under a convex dome
    between its corners and vanished."""
    w = weights if callable(weights) else (lambda p: weights)
    d = (p1[0] - p0[0], p1[1] - p0[1])
    L = math.hypot(*d) or 1.0
    nx, ny = -d[1] / L * width * 0.5, d[0] / L * width * 0.5
    n = max(1, int(math.ceil(L / step)))
    rows = []
    for k in range(n + 1):
        t = k / n
        cx, cy = p0[0] + d[0] * t, p0[1] + d[1] * t
        pair = []
        for sx, sy in ((cx + nx, cy + ny), (cx - nx, cy - ny)):
            q = (sx, sy, surface(sx, sy) + lift)
            pair.append(mb.vert(q, w(q)))
        rows.append(pair)
    for k in range(n):
        mb.face([rows[k][0], rows[k + 1][0], rows[k + 1][1], rows[k][1]], part, outward=UP, prism="decal")


def decal_on(mb, outline, place, lift, weights, part, rings=2):
    """decal() on any surface: outline in a 2D frame (a, b), place(a, b) -> (point, unit normal) on the
    surface there; every vertex is lifted `lift` along the normal. For markings on a flank (the hostile
    guardian's glowing face), where decal()'s straight-down drop doesn't apply."""
    w = weights if callable(weights) else (lambda p: weights)
    ca = sum(p[0] for p in outline) / len(outline)
    cb = sum(p[1] for p in outline) / len(outline)

    def at(a, b):
        p, n = place(a, b)
        return geo.add(p, geo.mul(n, lift))

    _p, n0 = place(ca, cb)
    c = at(ca, cb)
    centre = mb.vert(c, w(c))
    layers = []
    for r in range(1, rings + 1):
        f = r / rings
        row = []
        for a, b in outline:
            q = at(ca + (a - ca) * f, cb + (b - cb) * f)
            row.append(mb.vert(q, w(q)))
        layers.append(row)
    n = len(outline)
    for k in range(n):
        mb.face([centre, layers[0][k], layers[0][(k + 1) % n]], part, outward=n0, prism="decal")
        for r in range(rings - 1):
            mb.face([layers[r][k], layers[r + 1][k], layers[r + 1][(k + 1) % n], layers[r][(k + 1) % n]], part,
                    outward=n0, prism="decal")


def polyline(points, width):
    """Thin bands along a 2D polyline, one strip() per leg: a glowing line drawn on a flank."""
    return [strip(a, b, width) for a, b in zip(points, points[1:])]


def ellipse(cx, cy, rx, ry, n=10, angle=0.0, pinch=0.0):
    """A 2D ellipse outline for decal(); pinch > 0 sharpens its ends into an almond (an eye shape)."""
    a = math.radians(angle)
    out = []
    for k in range(n):
        t = 2.0 * math.pi * k / n
        x, y = rx * math.cos(t), ry * math.sin(t) * (1.0 - pinch * abs(math.cos(t)) ** 2)
        out.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    return out


def strip(p0, p1, width):
    """A thin straight band from p0 to p1 (2D), as a decal() outline: a scar."""
    d = (p1[0] - p0[0], p1[1] - p0[1])
    L = math.hypot(*d) or 1.0
    n = (-d[1] / L * width * 0.5, d[0] / L * width * 0.5)
    return [(p0[0] + n[0], p0[1] + n[1]), (p1[0] + n[0], p1[1] + n[1]), (p1[0] - n[0], p1[1] - n[1]),
            (p0[0] - n[0], p0[1] - n[1])]


def ball(mb, c, r, weights, part, seg=8, rows=5, scale=(1.0, 1.0, 1.0), axes=None):
    """A faceted ball (a UV sphere of `seg` sides and `rows` bands) of radius r about c, stretched by scale
    along its axes (default x, y, z): an eye's bulb, a club's head. Returns nothing; faces point outward."""
    u, v, n = axes or ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
    w = weights if callable(weights) else (lambda p: weights)

    def at(a, b):
        x, y, z = math.sin(b) * math.cos(a) * scale[0], math.sin(b) * math.sin(a) * scale[1], math.cos(b) * scale[2]
        return geo.add(c, geo.add(geo.mul(u, x * r), geo.add(geo.mul(v, y * r), geo.mul(n, z * r))))

    top = mb.vert(at(0.0, 0.0), w(at(0.0, 0.0)))
    bot = mb.vert(at(0.0, math.pi), w(at(0.0, math.pi)))
    bands = [[mb.vert(at(2 * math.pi * k / seg, math.pi * j / rows), w(at(2 * math.pi * k / seg, math.pi * j / rows)))
              for k in range(seg)] for j in range(1, rows)]
    for k in range(seg):
        k2 = (k + 1) % seg
        mb.face([top, bands[0][k], bands[0][k2]], part, inside=c, prism="ball")
        mb.face([bot, bands[-1][k2], bands[-1][k]], part, inside=c, prism="ball")
        for j in range(rows - 2):
            mb.face([bands[j][k], bands[j + 1][k], bands[j + 1][k2], bands[j][k2]], part, inside=c, prism="ball")


# ---------------------------------------------------------------- limbs

def bezier(points, t):
    """A point on the Bezier curve through control points `points` at t in [0, 1]."""
    pts = list(points)
    while len(pts) > 1:
        pts = [geo.lerp(a, b, t) for a, b in zip(pts, pts[1:])]
    return pts[0]


def tentacle(mb, controls, n, radii, weight_fn, part, twist=UP, overlap=0.0, name="tentacle"):
    """A tapering limb along a Bezier curve through `controls`, in n square-section segments (geo.limb), its
    radius running from radii[0] at the root to radii[1] at the tip. weight_fn(t) -> weights, with t the
    share of the way along (0 root, 1 tip). Returns the joint points."""
    joints = [bezier(controls, k / n) for k in range(n + 1)]
    rs = [radii[0] + (radii[1] - radii[0]) * (k / n) ** 0.9 for k in range(n + 1)]
    geo.limb(mb, joints, rs, lambda p, i: weight_fn((i + 0.5) / n), part, twist=twist, overlap=overlap, name=name)
    return joints


def sheet(mb, rows, weight_fn, part, two_sided=True, name="sheet"):
    """A thin sheet through rows of points (each row a list, all the same length): quads between rows, added
    twice facing opposite ways when two_sided (the frilled shark's frills), so it shows from both sides."""
    ids = [[mb.vert(p, weight_fn(p)) for p in row] for row in rows]
    for r in range(len(rows) - 1):
        for c in range(len(rows[r]) - 1):
            pts = [rows[r][c], rows[r][c + 1], rows[r + 1][c + 1], rows[r + 1][c]]
            n = geo.newell(pts)
            q = [ids[r][c], ids[r][c + 1], ids[r + 1][c + 1], ids[r + 1][c]]
            mb.face(q, part, outward=n, prism=name)
            if two_sided:
                mb.face(q, part, outward=geo.mul(n, -1.0), prism=name)


def ragged(stations, rng, depth=(0.15, 0.55)):
    """A fin's chord stations (studkit.shark.curved_fin) with a torn trailing edge: every other station's
    trailing edge pulls in toward the leading edge by a random share in `depth`, cutting notches."""
    out = []
    for k, st in enumerate(stations):
        if 0 < k < len(stations) - 1 and k % 2 == 1:
            out.append(dict(st, te=geo.lerp(st["te"], st["le"], rng.uniform(*depth))))
        else:
            out.append(st)
    return out


# ---------------------------------------------------------------- rig and poses

def chain(names, points, parent="Root"):
    """Bones along a chain of points: names[k] runs from points[k] to points[k + 1], each the child of the
    one before (the first of `parent`)."""
    out = []
    for k, nm in enumerate(names):
        out.append(dict(name=nm, head=points[k], tail=points[k + 1], parent=parent if k == 0 else names[k - 1]))
    return out


def spread(names, total, shares=None, axis=2):
    """A pose turning each bone of a chain by its share of `total` degrees about one armature axis
    (0 = X: pitch, 1 = Y: roll, 2 = Z: yaw)."""
    shares = shares or [1.0 / len(names)] * len(names)
    out = {}
    for nm, f in zip(names, shares):
        r = [0.0, 0.0, 0.0]
        r[axis] = total * f
        out[nm] = tuple(r)
    return out


def wave(names, amplitude, phase=0.0, waves=1.0, axis=2, start=0.0):
    """A travelling S-bend down a chain: bone k turns amplitude * sin(phase + 2 pi waves k / n) degrees about
    `axis`, growing from `start` of the amplitude at the front to all of it at the back (an eel's swim)."""
    out = {}
    n = len(names)
    for k, nm in enumerate(names):
        g = start + (1.0 - start) * k / max(1, n - 1)
        r = [0.0, 0.0, 0.0]
        r[axis] = amplitude * g * math.sin(phase + 2.0 * math.pi * waves * k / n)
        out[nm] = tuple(r)
    return out


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


def scale_points(thing, k):
    """Points, lists of points or bone dicts scaled by k about the origin."""
    if isinstance(thing, list):
        return [scale_points(t, k) for t in thing]
    if isinstance(thing, dict):
        return dict(thing, **{key: geo.mul(thing[key], k) for key in ("head", "tail") if key in thing})
    return geo.mul(thing, k)


def chain_weights(y, bones, joints, blend):
    return W.chain(y, bones, joints, blend)
