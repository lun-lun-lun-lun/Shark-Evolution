"""Shared code for helper E's mythic giants (2026-10-31): the kraken, Jormungandr, Lyngbakr and the umibozu.

A recipe imports it with

    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
    import e_mythic as E

Plain Python on studkit (no bpy), so estimate.py, stretch.py and lineup.py run it too. Every model here is
drawn small, at a scale where studkit's eye and lid constants hold (an eye about 0.2-0.4 across), and scaled
up at the end of build() with geo.scale_mesh, as the tier sharks are.

What's here:
- Column: a body lofted up the Z axis (an octopus's head and mantle, a monk's torso and head), with surface
  queries, as body.Body is along Y.
- tube(), heading_path(), frames(): limbs and arms lofted round a 3D path, cut to tile size.
- chain_bones(), chain_weights(): bone chains along a path, for arms, tentacles and a serpent's spine.
- Face: eyes with whites, sliding irises, blink lids, resting lids and shaped brows on any head, on the shark
  face rig's bone names, with its pose helpers and an expressions sheet. studkit.shark.Shark's face, lifted
  off the shark's body.
- Small parts: barnacle(), sucker(), rock(), coral(), blade(), pine(), drop(), ribbon().
- Retopo (2026-10-31, at the end): the same looks in fewer triangles. lean_eyes() (lean_eye, lean_lid,
  lean_rest_lids, lean_brow) is Shark.build_eyes without the faces no pose shows; open_box() a box set into
  a surface; drop_tooth_roots(); cone() and lean_pine(); lean_mouth() (lean_throat), Shark.build_mouth with
  an 8-sided throat; lean_body(), Shark.build_body with each ring cut by its own girth (transition() joins
  rings of different counts); respace(), stations spaced by the surface.
"""
import math
import random

from studkit import body, geo
from studkit import shark as SH
from studkit import weights as W

UP = (0.0, 0.0, 1.0)


# ---------------------------------------------------------------- columns

def _lerp_dict(a, b, t):
    out = {}
    for k in set(a) | set(b):
        va, vb = a.get(k), b.get(k)
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            out[k] = va + (vb - va) * t
        else:
            out[k] = va if t < 0.5 else vb
    return out


class Column:
    """A body lofted up the Z axis. Each station is dict(z, w, df, db, yc, sq): a superellipse ring round
    (0, yc) with half width w along X, half depth df toward the front (-Y) and db toward the back, and
    squareness sq (2 an ellipse, more is squarer). bump(z, t) adds that share to the radius there (craggy
    lumps, eye turrets). t is the angle round a ring: 0 at the front, rising toward +X (the model's left)."""

    def __init__(self, stations, bump=None, tilt=None):
        """tilt(z), a share 0-1: how far each ring turns to stand square to the column's lean (yc changing
        with z) rather than lying level. A leaning column of level rings sheared its plates into
        parallelograms, which stretch a shared stud tile's studs (uvpack fits a face's bounding box)."""
        self.stations = sorted(stations, key=lambda s: s["z"])
        self.bump = bump
        self.tilt = tilt

    def lean(self, z):
        """The ring's tilt at z, radians: the column's lean there times tilt(z)."""
        if not self.tilt:
            return 0.0
        e = 0.02
        slope = (self.params_at(z + e)["yc"] - self.params_at(z - e)["yc"]) / (2.0 * e)
        return math.atan(slope) * self.tilt(z)

    def params_at(self, z):
        st = self.stations
        if z <= st[0]["z"]:
            return dict(st[0], z=z)
        if z >= st[-1]["z"]:
            return dict(st[-1], z=z)
        for a, b in zip(st, st[1:]):
            if a["z"] <= z <= b["z"]:
                return dict(_lerp_dict(a, b, (z - a["z"]) / (b["z"] - a["z"])), z=z)
        return dict(st[-1], z=z)

    def point(self, z, t, bump=True):
        p = self.params_at(z)
        s, c = math.sin(t), math.cos(t)
        e = 2.0 / p.get("sq", 2.0)
        sx = math.copysign(abs(s) ** e, s)
        cy = math.copysign(abs(c) ** e, c)
        k = 1.0 + (self.bump(z, t) if (bump and self.bump) else 0.0)
        ly = -(p["df"] if cy >= 0 else p["db"]) * cy * k
        a = self.lean(z)
        if a:
            return (p["w"] * sx * k, p["yc"] + ly * math.cos(a), z - ly * math.sin(a))
        return (p["w"] * sx * k, p["yc"] + ly, z)

    def normal(self, z, t):
        e = 1e-3
        a = geo.sub(self.point(z, t + e), self.point(z, t - e))
        b = geo.sub(self.point(z + e, t), self.point(z - e, t))
        return geo.norm(geo.cross(a, b))

    def frame(self, z, t):
        return self.point(z, t), self.normal(z, t)

    def angle_of(self, q, z=None):
        """The ring angle t of the direction from the axis to q, on the ring at z (q's height)."""
        z = q[2] if z is None else z
        p = self.params_at(z)
        dy = p["yc"] - q[1]
        return math.atan2(q[0] / p["w"], dy / (p["df"] if dy >= 0 else p["db"]))

    def project(self, q):
        """The surface point (and its normal) in the direction of q from the axis, at q's height (found on
        tilted rings by a few steps)."""
        z = q[2]
        t = self.angle_of(q, z)
        for _ in range(4):
            p = self.point(z, t)
            z += q[2] - p[2]
            t = self.angle_of(q, z)
        return self.point(z, t), self.normal(z, t)

    def levels(self, tile, z0=None, z1=None):
        """Ring heights from z0 to z1 (the end stations by default), no surface gap between them longer
        than tile."""
        zs = [s["z"] for s in self.stations]
        z0 = zs[0] if z0 is None else z0
        z1 = zs[-1] if z1 is None else z1
        keys = sorted({z0, z1} | {z for z in zs if z0 < z < z1})
        out = [keys[0]]
        for a, b in zip(keys, keys[1:]):
            gap = max(math.dist(self.point(a, t), self.point(b, t)) for t in
                      (2.0 * math.pi * k / 16.0 for k in range(16)))
            n = max(1, math.ceil(gap / tile - 1e-6))
            out += [a + (b - a) * i / n for i in range(1, n + 1)]
        return out

    def sides(self, tile, levels, even=True):
        """Points round each ring, so no side is longer than tile anywhere (even, so the halves mirror)."""
        worst = 0.0
        for z in levels:
            pts = [self.point(z, 2.0 * math.pi * k / 64.0) for k in range(64)]
            worst = max(worst, sum(math.dist(a, b) for a, b in zip(pts, pts[1:] + pts[:1])))
        n = max(8, math.ceil(worst / tile - 1e-6))
        return n + (n % 2) if even else n

    def even_ts(self, z, n, samples=256):
        """n ring angles at z spaced evenly by length round the ring, the first half a space from the front.
        Even angles crowd the points on a squarish ring and spread them at its front, where plates then
        outgrew a stud tile."""
        ts = [2.0 * math.pi * k / samples for k in range(samples + 1)]
        pts = [self.point(z, t) for t in ts]
        run = [0.0]
        for a, b in zip(pts, pts[1:]):
            run.append(run[-1] + math.dist(a, b))
        out, j = [], 0
        for k in range(n):
            target = run[-1] * (k + 0.5) / n
            while run[j + 1] < target:
                j += 1
            f = (target - run[j]) / max(1e-12, run[j + 1] - run[j])
            out.append(ts[j] + (ts[j + 1] - ts[j]) * f)
        return out

    def loft(self, mb, levels, n, weight_fn, part_fn, caps=(True, True), name="column", even=False):
        """Loft rings at `levels` with n points each (at t = 2 pi (k + 0.5) / n, so none sits on the centre
        line; with even, spaced evenly by length round each ring instead). part_fn(i, j, pts, z, t) names
        each face: i the ring below, j the side, z and t its middle; caps get j = -1."""
        if even:
            tss = [self.even_ts(z, n) for z in levels]
        else:
            tss = [[2.0 * math.pi * (k + 0.5) / n for k in range(n)]] * len(levels)
        rings = [[self.point(z, t) for t in ts] for z, ts in zip(levels, tss)]

        def part(i, j, pts):
            if j == -1:
                return part_fn(i, -1, pts, levels[i], 0.0)
            i2 = min(i + 1, len(levels) - 1)
            zm = 0.5 * (levels[i] + levels[i2])
            a, b = tss[i][j], tss[i][(j + 1) % n] + (2.0 * math.pi if j + 1 == n else 0.0)
            return part_fn(i, j, pts, zm, 0.5 * (a + b))

        return geo.loft(mb, rings, weight_fn, part, caps=caps, name=name)


# ---------------------------------------------------------------- paths and tubes

def frames(path, ref=UP):
    """Twist-free frames along a polyline: (tangent, u, v) per point, u starting as `ref` squared to the
    first tangent and carried along (parallel transport), v = tangent x u."""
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


def arc_lengths(path):
    out = [0.0]
    for a, b in zip(path, path[1:]):
        out.append(out[-1] + math.dist(a, b))
    return out


def resample(path, step):
    """The polyline cut evenly so no piece is longer than step."""
    out = [path[0]]
    for a, b in zip(path, path[1:]):
        n = max(1, math.ceil(math.dist(a, b) / step - 1e-6))
        out += [geo.lerp(a, b, i / n) for i in range(1, n + 1)]
    return out


def heading_path(start, base_dir, length, step, pitch, yaw=None, roll_up=UP):
    """A smooth path from `start`, `length` long in pieces of about `step`: at arc length s it heads
    pitch(s) radians above level (negative dips it) and yaw(s) radians round the vertical from the
    horizontal direction base_dir (positive turns toward base_dir x up's side... anticlockwise seen from
    above)."""
    n = max(2, math.ceil(length / step))
    d0 = geo.norm((base_dir[0], base_dir[1], 0.0))
    p = start
    pts = [p]
    ds = length / n
    for i in range(n):
        s = (i + 0.5) * ds
        a = yaw(s) if yaw else 0.0
        h = (d0[0] * math.cos(a) - d0[1] * math.sin(a), d0[0] * math.sin(a) + d0[1] * math.cos(a), 0.0)
        e = pitch(s)
        d = geo.add(geo.mul(h, math.cos(e)), geo.mul(roll_up, math.sin(e)))
        p = geo.add(p, geo.mul(d, ds))
        pts.append(p)
    return pts


def fit_rings(path, radius_f, cut):
    """Ring points picked from a finely sampled path so that no plate of the tube round it is longer than
    `cut`, a bend's outside included: a gap of arc length ds that turns by dtheta is ds + r dtheta long on
    its outer side, and a tight curl stretched a shared tile's studs there. radius_f(f) is the radius at
    share f of the length. Returns (points, shares)."""
    L = arc_lengths(path)
    total = L[-1]
    n = len(path)
    tans = [geo.norm(geo.sub(path[min(n - 1, i + 1)], path[max(0, i - 1)])) for i in range(n)]

    def outside(j, i):
        ang = math.acos(max(-1.0, min(1.0, geo.dot(tans[j], tans[i]))))
        return (L[i] - L[j]) + max(radius_f(L[j] / total), radius_f(L[i] / total)) * ang

    picks = [0]
    i = 1
    while i < n:
        if outside(picks[-1], i) > cut and i - 1 > picks[-1]:
            picks.append(i - 1)
        else:
            i += 1
    if picks[-1] != n - 1:
        picks.append(n - 1)
    return [path[i] for i in picks], [L[i] / total for i in picks]


def tube(mb, path, radius, sides, weight_fn, part_fn, ref=UP, caps=(False, True), name="tube", phase=0.5):
    """A tube round a polyline: one ring of `sides` points per path point, radius(i) out from it (a number,
    or (ru, rv) along the frame's u and v for an oval). Ring point k sits at angle 2 pi (k + phase) / sides
    from u. weight_fn(point, i) gives each vertex's weights; part_fn(i, j, pts, angle) names each face, with
    angle the middle of its side from u (j = -1, angle None for the caps). Returns the frames."""
    fr = frames(path, ref)
    rings = []
    for i, (c, (_t, u, v)) in enumerate(zip(path, fr)):
        r = radius(i)
        ru, rv = (r, r) if isinstance(r, (int, float)) else r
        ring = []
        for k in range(sides):
            a = 2.0 * math.pi * (k + phase) / sides
            ring.append(geo.add(c, geo.add(geo.mul(u, ru * math.cos(a)), geo.mul(v, rv * math.sin(a)))))
        rings.append(ring)

    def part(i, j, pts):
        if j == -1:
            return part_fn(i, -1, pts, None)
        return part_fn(i, j, pts, 2.0 * math.pi * (j + phase + 0.5) / sides)

    geo.loft(mb, rings, weight_fn, part, caps=caps, name=name)
    return fr


def surface_at(path, fr, radius, i, angle):
    """A point on a tube's skin at path point i, `angle` round from u, and its outward normal."""
    _t, u, v = fr[i]
    r = radius(i)
    ru, rv = (r, r) if isinstance(r, (int, float)) else r
    p = geo.add(path[i], geo.add(geo.mul(u, ru * math.cos(angle)), geo.mul(v, rv * math.sin(angle))))
    n = geo.add(geo.mul(u, math.cos(angle) / max(ru, 1e-9)), geo.mul(v, math.sin(angle) / max(rv, 1e-9)))
    return p, geo.norm(n)


# ---------------------------------------------------------------- chains

def chain_bones(names, path, marks, parent):
    """Bones along a path, bone k from the point at marks[k] to marks[k + 1] (shares of its length, so
    marks has one more entry than names), each the child of the one before and the first of `parent`."""
    L = arc_lengths(path)
    total = L[-1]

    def at(f):
        d = f * total
        for i in range(len(path) - 1):
            if d <= L[i + 1] + 1e-9:
                t = (d - L[i]) / max(1e-9, L[i + 1] - L[i])
                return geo.lerp(path[i], path[i + 1], t)
        return path[-1]

    out = []
    for k, name in enumerate(names):
        out.append(dict(name=name, head=at(marks[k]), tail=at(marks[k + 1]), parent=parent if k == 0 else names[k - 1]))
    return out


def chain_weights(f, names, marks, blend, root=None, root_blend=None):
    """Weights at share f of a chain's length: the chain bones `names` split at marks[1:-1] (chain_bones'
    marks), blended over +-blend; with root, the first bone's start blends into it over root_blend."""
    w = W.chain(f, names, marks[1:-1], blend=blend)
    if root and root_blend:
        t = W.smoothstep((f - marks[0]) / root_blend)
        if t < 1.0:
            return W.mix(({root: 1.0}, 1.0 - t), (w, t))
    return w


# ---------------------------------------------------------------- faces

EYE_DEPTH = SH.EYE_DEPTH
EYE_PIVOT = SH.EYE_PIVOT
LAYER = 0.006


class Face:
    """Eyes and brows for a creature with a head of its own, on the shark face rig's bone names
    (rig-and-export.md): EyeL/R slide the iris across the white, LidUpperL/R and LidLowerL/R blink,
    LidRestL/R carry the resting lids, BrowL/R swing the brows. It is studkit.shark.Shark's face
    (build_eyes, _resting_lids, _glints and the pose helpers) on any surface:

    eye_at(side) -> (point, normal): the eye's centre on the skin
    skin(q, side) -> (point, normal): the skin under q, for laying brows (Column.project, Body.surface_frame)
    inner(side) -> the direction toward the eye's inner corner (the snout on a side-eyed head, the nose on
                   a front-facing one): "ahead" for gaze, and which end of a lid or brow tilts

    The options are Shark's (lid_rest, lid_tilt, gaze, pupil, eye_aspect, sparkle, brow_* ...). brow_tilt
    turns the brow on the skin, inner end up when positive, as Shark's brow_turn does. Everything is in
    drawn units; scale is the build's scale, for bones and pose moves."""

    def __init__(self, eye_at, skin, inner, eye_size, weights, scale=1.0, eye_turn=(0.0, 0.0), parent="Head",
                 iris=0.62, pupil=0.40, pupil_aspect=1.0, gaze=(0.0, 0.0), lid_rest=(0.0, 0.0), lid_tilt=(0.0, 0.0),
                 eye_aspect=1.0, eye_round=0.42, eye_slant=0.0, sparkle=1, eye_rim=0.0, iris_ring=0.0,
                 eye_parts=geo.EYE_PARTS, lid_park=SH.LID_PARK, look_y=0.02, moving=True,
                 brows=True, brow_half=(0.21, 0.04, 0.06), brow_lift=0.07, brow_tilt=10.0, brow_sink=0.05,
                 brow_curve=0.0, brow_end=0.0, brow_taper=1.0, brow_tufts=0, brow_cock=(0.0, 0.0),
                 brow_cock_side="R", brow_part="brow", lid_parts=("lid", "lash"), sides=(1, -1)):
        self.eye_at, self.skin, self.inner = eye_at, skin, inner
        self.eye_size, self.head_weights, self.scale = eye_size, weights, scale
        self.eye_turn, self.parent = eye_turn, parent
        self.iris, self.pupil, self.pupil_aspect, self.gaze = iris, pupil, pupil_aspect, gaze
        self.lid_rest, self.lid_tilt = lid_rest, lid_tilt
        self.eye_aspect, self.eye_round, self.eye_slant = eye_aspect, eye_round, eye_slant
        self.sparkle, self.eye_rim, self.iris_ring = sparkle, eye_rim, iris_ring
        self.eye_parts, self.lid_park, self.look_y, self.moving = eye_parts, lid_park, look_y, moving
        self.has_brows, self.brow_half, self.brow_lift, self.brow_tilt = brows, brow_half, brow_lift, brow_tilt
        self.brow_sink, self.brow_curve, self.brow_end = brow_sink, brow_curve, brow_end
        self.brow_taper, self.brow_tufts, self.brow_cock = brow_taper, brow_tufts, brow_cock
        self.brow_cock_side, self.brow_part, self.lid_parts, self.sides = brow_cock_side, brow_part, lid_parts, sides
        self.eye_front = geo.eye_front(EYE_DEPTH, LAYER, eye_parts)
        self.gaze_max = max(0.0, eye_size * (min(1.0, eye_aspect) - iris - abs(look_y)) - 0.02)

    # ---- frames

    def eye_frame(self, side):
        p, n = self.eye_at(side)
        inner = self.inner(side)
        out = geo.norm(geo.add(n, geo.add(geo.mul(inner, self.eye_turn[0]), geo.mul(UP, self.eye_turn[1]))))
        v = geo.norm(geo.sub(UP, geo.mul(out, geo.dot(UP, out))))
        return geo.sub(p, geo.mul(out, 0.05)), geo.cross(v, out), v, out

    def fsign(self, side, u):
        return 1.0 if geo.dot(self.inner(side), u) >= 0 else -1.0

    def brow_frame(self, side):
        cocked = 1 if self.brow_cock_side == "L" else -1
        tilt_extra, lift_extra = self.brow_cock if side == cocked else (0.0, 0.0)
        base, _u, v, out = self.eye_frame(side)
        q = geo.add(geo.add(base, geo.mul(out, 0.05)), geo.mul(v, self.eye_size + self.brow_lift + lift_extra))
        p, n = self.skin(q, side)
        inner = self.inner(side)
        d = geo.norm(geo.sub(inner, geo.mul(n, geo.dot(inner, n))))
        up = geo.norm(geo.cross(n, d))
        if up[2] < 0:
            up = geo.mul(up, -1.0)
        a = math.radians(self.brow_tilt + tilt_extra)
        d = geo.norm(geo.add(geo.mul(d, math.cos(a)), geo.mul(up, math.sin(a))))
        return geo.add(p, geo.mul(n, self.brow_half[2] - self.brow_sink)), n, d

    # ---- building

    def build(self, mb):
        rest = self.lid_rest[0] > 0 or self.lid_rest[1] > 0
        k = self.gaze_max / self.eye_size
        shaped = self.brow_curve or self.brow_end or self.brow_taper != 1.0 or self.brow_tufts
        for s in self.sides:
            L = "L" if s > 0 else "R"
            base, u, v, out = self.eye_frame(s)
            fs = self.fsign(s, u)
            look = (self.gaze[0] * fs * k, self.look_y + self.gaze[1] * k)
            pupil = self.pupil if isinstance(self.pupil, (int, float)) else self.pupil[0 if s > 0 else 1]
            frame = geo.eye(mb, base, out, UP, self.eye_size, self.head_weights(base),
                            parts=self.eye_parts, moving_weights={"Eye" + L: 1.0} if self.moving else None,
                            iris=self.iris, pupil=pupil, look=look, highlights=self._glints(look, fs),
                            base_depth=EYE_DEPTH, layer=LAYER, pupil_aspect=self.pupil_aspect,
                            chamfer=self.eye_round, aspect=self.eye_aspect, slant=-self.eye_slant * fs,
                            rim=(self.eye_rim, "eye_rim") if self.eye_rim else None,
                            ring=(self.iris_ring, "eye_ring") if self.iris_ring else None)
            for upper in (True, False):
                name = ("LidUpper" if upper else "LidLower") + L
                geo.eyelid(mb, base, frame, self.eye_size, {name: 1.0}, upper=upper, park=self.lid_park,
                           lift_extra=0.010 if rest else 0.0, chamfer=self.eye_round, parts=self.lid_parts)
            if rest:
                self._resting_lids(mb, base, frame, fs, {"LidRest" + L: 1.0})
            if self.has_brows:
                c, n, d = self.brow_frame(s)
                if shaped:
                    SH.brow(mb, c, n, d, self.brow_half, {"Brow" + L: 1.0}, curve=self.brow_curve, end=self.brow_end,
                            taper=self.brow_taper, tufts=self.brow_tufts, sink=self.brow_sink, part=self.brow_part,
                            surface=lambda q, s=s: self.skin(q, s))
                else:
                    geo.box(mb, c, (d, geo.cross(n, d), n), self.brow_half, {"Brow" + L: 1.0}, self.brow_part)

    def _glints(self, look, fsign):
        out = []
        for x, y, hs in SH.SPARKLE[self.sparkle]:
            x *= fsign
            gx = look[0] + x
            for cover, tilt, upper in ((self.lid_rest[0], self.lid_tilt[0], True),
                                       (self.lid_rest[1], self.lid_tilt[1], False)):
                if cover <= 0:
                    continue
                m = math.tan(math.radians(tilt)) * fsign
                edge = (1.02 * (1.0 - 2.0 * cover) if upper else -1.02 * (1.0 - 2.0 * cover)) - m * gx
                if upper and look[1] + y + hs + 0.03 > edge:
                    y = max(edge - hs - 0.03 - look[1], -self.iris + hs)
                elif not upper and look[1] + y - hs - 0.03 < edge:
                    y = min(edge + hs + 0.03 - look[1], self.iris - hs)
            out.append((x, y, hs))
        return tuple(out)

    def _resting_lids(self, mb, base, frame, fsign, weights):
        """Shark._resting_lids: skin over the top (or bottom) of the eye at rest, with walls into the head
        and a dark lash on its edge, on LidRestL/R."""
        u, v, o, front = frame["u"], frame["v"], frame["o"], frame["front"]
        h = 1.02 * self.eye_size
        c = self.eye_round * h
        w = h * self.eye_aspect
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
            m = math.tan(math.radians(tilt)) * fsign
            e = h - cover * 2.0 * h if upper else -h + cover * 2.0 * h
            sign = 1.0 if upper else -1.0
            poly, cut = SH._clip(outline, lambda q, e=e, m=m, sign=sign: sign * (q[1] - (e - m * q[0])))
            if len(poly) < 3:
                continue
            geo.prism(mb, [at(q) for q in poly], geo.mul(o, 0.006), weights, self.lid_parts[0], name="lid")
            back = geo.mul(o, -(front + 0.06))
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
                mid = geo.add(geo.mul(geo.add(a, b), 0.5), geo.add(geo.mul(o, 0.007), geo.mul(n, 0.03 * self.eye_size)))
                geo.box(mb, mid, (d, n, o), (math.dist(a, b) * 0.48, 0.06 * self.eye_size, 0.0025), weights,
                        self.lid_parts[1], name="lid")

    # ---- rig

    def bones(self):
        """The face bones at the drawn size (scale them with the rest)."""
        out = []
        if self.has_brows:
            for s in self.sides:
                c, _n, d = self.brow_frame(s)
                out.append(dict(name="Brow" + ("L" if s > 0 else "R"), head=c, tail=geo.add(c, geo.mul(d, 0.2)),
                                parent=self.parent))
        for s in self.sides:
            L = "L" if s > 0 else "R"
            base, _u, v, o = self.eye_frame(s)
            if self.moving:
                pivot = geo.add(base, geo.mul(o, self.eye_front - EYE_PIVOT))
                out.append(dict(name="Eye" + L, head=pivot, tail=geo.add(pivot, geo.mul(o, 0.25)), parent=self.parent))
            for upper in (True, False):
                c = geo.add(base, geo.mul(o, self.eye_front - self.lid_park))
                out.append(dict(name=("LidUpper" if upper else "LidLower") + L, head=c,
                                tail=geo.add(c, geo.mul(v, 0.15 if upper else -0.15)), parent=self.parent))
            if self.lid_rest[0] > 0 or self.lid_rest[1] > 0:
                c = geo.add(base, geo.mul(o, self.eye_front))
                out.append(dict(name="LidRest" + L, head=c, tail=geo.add(c, geo.mul(v, 0.12)), parent=self.parent))
        return out

    # ---- poses

    def brows(self, deg):
        """Swing both brows on the skin: deg > 0 drops their inner ends into a V, deg < 0 raises them."""
        if not self.has_brows:
            return {}
        pose = {}
        for s in self.sides:
            _c, n, d = self.brow_frame(s)
            sign = -1.0 if geo.cross(n, d)[2] > 0 else 1.0
            pose["Brow" + ("L" if s > 0 else "R")] = {"axes": [(n, sign * deg)]}
        return pose

    def look(self, ahead=0.0, up=0.0):
        """Gaze as a share of the iris's room: ahead > 0 toward the inner corner, up > 0 up."""
        if not self.moving:
            return {}
        pose = {}
        length = math.hypot(ahead, up)
        if length > 1.0:
            ahead, up = ahead / length, up / length
        ahead, up = ahead - self.gaze[0], up - self.gaze[1]
        for s in self.sides:
            _b, u, v, _o = self.eye_frame(s)
            fs = self.fsign(s, u)
            off = geo.add(geo.mul(u, ahead * fs * self.gaze_max), geo.mul(v, up * self.gaze_max))
            pose["Eye" + ("L" if s > 0 else "R")] = {"loc": geo.mul(off, self.scale)}
        return pose

    def lids(self, upper=False, lower=False, sides="LR"):
        pose = {}
        for L in sides:
            s = 1 if L == "L" else -1
            if s not in self.sides:
                continue
            _b, _u, _v, out = self.eye_frame(s)
            for closed, name in ((upper, "LidUpper"), (lower, "LidLower")):
                if closed:
                    pose[name + L] = {"loc": geo.mul(out, self.lid_park * self.scale)}
        return pose

    def wide(self, sides="LR"):
        if not (self.lid_rest[0] > 0 or self.lid_rest[1] > 0):
            return {}
        pose = {}
        for L in sides:
            s = 1 if L == "L" else -1
            if s not in self.sides:
                continue
            _b, _u, _v, o = self.eye_frame(s)
            pose["LidRest" + L] = {"loc": geo.mul(o, -(self.eye_front + 0.06) * self.scale)}
        return pose

    def expressions(self, focus, camera, base_pose=None, extra=None):
        """The face sheet: the shark set without the mouth's own items; `extra` adds poses (a mouth, a
        jaw) to an item by its label."""
        extra = extra or {}
        angry, happy = self.brows(max(6.0, 22.0 + min(0.0, -self.brow_tilt))), self.brows(-12)
        items = [
            ("NEUTRAL", {}),
            ("LOOK AHEAD", self.look(ahead=1.0)),
            ("LOOK UP", self.look(up=1.0)),
            ("BLINK", self.lids(upper=True, lower=True)),
            ("HAPPY", SH.pose(self.lids(lower=True), happy)),
            ("ANGRY", SH.pose(self.lids(upper=True), angry)),
            ("SLEEPY", SH.pose(self.lids(upper=True), self.brows(6), self.look(up=-0.7))),
            ("SURPRISED", SH.pose(self.brows(-22), self.wide(), self.look(up=0.3))),
            ("WINK", SH.pose(self.lids(upper=True, lower=True, sides="R"), happy)),
        ]
        items = [(label, SH.pose(p, extra.get(label, {}))) for label, p in items]
        items += [(label, p) for label, p in extra.items() if label not in dict(items)]
        return dict(base_pose=base_pose or {}, focus=focus, camera=camera, items=items)


# ---------------------------------------------------------------- round eyes (no pupils)

def disc(centre, u, v, radius, sides=16, start=0.5):
    """A round outline of `sides` points in the plane of u and v, the first half a side from u."""
    return [geo.add(centre, geo.add(geo.mul(u, radius * math.cos(2.0 * math.pi * (k + start) / sides)),
                                    geo.mul(v, radius * math.sin(2.0 * math.pi * (k + start) / sides))))
            for k in range(sides)]


def round_eye(mb, base, u, v, o, radius, weights, depth=0.14, core=0.66, parts=("eye_white", "eye_iris"),
              sides=16, layer=0.006):
    """A big round eye with no pupil (a glowing disc), rounder than geo.eye's octagon: a `sides`-sided plate
    from `base` out along o by `depth`, and a brighter core `core` of its size a layer proud. Sunk deep, so a
    curved head doesn't leave its rim floating. Returns how far its front stands from `base`."""
    geo.prism(mb, disc(base, u, v, radius, sides), geo.mul(o, depth), weights, parts[0], name="eye")
    if parts[1]:
        geo.prism(mb, disc(geo.add(base, geo.mul(o, depth - layer)), u, v, radius * core, sides),
                  geo.mul(o, 2.0 * layer), weights, parts[1], name="eye")
        return depth + layer
    return depth


def round_lid(mb, base, u, v, o, radius, front, weights, upper=True, park=0.42, back=0.08, plate=0.010,
              overlap=0.05, sides=16, part="lid", lift=0.003):
    """A blink lid for round_eye: a thin half-disc shell (the round eye's own outline cut across its middle,
    crossing it by `overlap`), with walls along its arc back into the head, parked `park` straight behind its
    closed spot. Close it with a "loc" move of `park` along o, as geo.eyelid. Returns the parked middle of its
    closing edge (a bone's head)."""
    s = 1.0 if upper else -1.0
    n = sides // 2
    r = radius * 1.04
    arc = [(r * math.cos(math.pi * k / n), s * r * math.sin(math.pi * k / n)) for k in range(n + 1)]
    arc[0] = (arc[0][0], -s * overlap * radius)
    arc[-1] = (arc[-1][0], -s * overlap * radius)
    if not upper:
        arc.reverse()

    def at(c, q):
        return geo.add(c, geo.add(geo.mul(u, q[0]), geo.mul(v, q[1])))

    parked = geo.add(base, geo.mul(o, -park))
    plane = geo.add(parked, geo.mul(o, front + lift))
    outline = [at(plane, q) for q in arc]
    geo.prism(mb, outline, geo.mul(o, plate), weights, part, name="lid")
    deep = geo.add(parked, geo.mul(o, -back))
    outline_deep = [at(deep, q) for q in arc]
    mid = geo.add(plane, geo.mul(o, -0.5 * (front + lift + back)))
    w = weights if callable(weights) else (lambda q, w=weights: w)
    for k in range(len(arc) - 1):  # walls along the arc; the closing edge stays thin
        quad = [outline_deep[k], outline_deep[k + 1], outline[k + 1], outline[k]]
        mb.face([mb.vert(p, w(p)) for p in quad], part, inside=mid, prism="lid")
    return geo.add(base, geo.mul(o, front - park))


# ---------------------------------------------------------------- small parts

def _basis(n, spin=0.0):
    """Two unit vectors square to n, turned `spin` radians about it."""
    a = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)
    u = geo.norm(geo.sub(a, geo.mul(n, geo.dot(a, n))))
    v = geo.cross(n, u)
    c, s = math.cos(spin), math.sin(spin)
    return geo.add(geo.mul(u, c), geo.mul(v, s)), geo.sub(geo.mul(v, c), geo.mul(u, s))


def frustum(mb, p, n, r0, r1, h, weights, part, top_part=None, sides=6, spin=0.0, sink=0.0, squash=1.0, top=True,
            lean=(0.0, 0.0), name="frustum"):
    """A `sides`-sided frustum standing on the skin at p (normal n): base radius r0 sunk `sink` below the
    skin, top radius r1 at height h, the top leaning by lean (shares of h along its two square axes),
    squashed to `squash` of its width along the second axis. The top is one face of `top_part`; the base
    is left open, inside the skin."""
    u, v = _basis(n, spin)
    w = weights if callable(weights) else (lambda q, w=weights: w)
    b0 = geo.sub(p, geo.mul(n, sink))
    b1 = geo.add(geo.add(p, geo.mul(n, h)), geo.add(geo.mul(u, lean[0] * h), geo.mul(v, lean[1] * h)))
    ring0, ring1 = [], []
    for k in range(sides):
        a = 2.0 * math.pi * (k + 0.5) / sides
        d = geo.add(geo.mul(u, math.cos(a)), geo.mul(v, math.sin(a) * squash))
        ring0.append(geo.add(b0, geo.mul(d, r0)))
        ring1.append(geo.add(b1, geo.mul(d, r1)))
    i0 = [mb.vert(q, w(q)) for q in ring0]
    i1 = [mb.vert(q, w(q)) for q in ring1]
    inside = geo.lerp(b0, b1, 0.5)
    for k in range(sides):
        j = (k + 1) % sides
        mb.face([i0[k], i0[j], i1[j], i1[k]], part, inside=inside, prism=name)
    if top:
        if r1 > 1e-6:
            mb.face(i1, top_part or part, inside=inside, prism=name)
    return b1


def barnacle(mb, p, n, r, weights, part="barnacle", hole="barnacle_hole", rng=None, sides=6):
    """A barnacle on the skin at p (normal n): a squat cone of plates r across at the base with a dark
    crater on top. 16 triangles at 6 sides."""
    rng = rng or random.Random(0)
    h = r * rng.uniform(0.55, 0.85)
    frustum(mb, p, n, r, r * rng.uniform(0.42, 0.55), h, weights, part, top_part=hole, sides=sides,
            spin=rng.uniform(0.0, math.pi), sink=0.35 * r, squash=rng.uniform(0.8, 1.0),
            lean=(rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15)), name="barnacle")


def barnacle_cluster(mb, centre_fn, count, r, weights_fn, rng, spread=1.8, **kw):
    """`count` barnacles round a spot: centre_fn(du, dv) -> (point, normal) on the skin at that offset from
    the cluster's centre (studs, drawn), sizes falling off toward the edge."""
    for k in range(count):
        a = rng.uniform(0.0, 2.0 * math.pi)
        d = spread * r * math.sqrt(rng.random()) if k else 0.0
        p, n = centre_fn(d * math.cos(a), d * math.sin(a))
        barnacle(mb, p, n, r * (1.0 - 0.45 * d / (spread * r + 1e-9)) * rng.uniform(0.75, 1.1), weights_fn(p), rng=rng,
                 **kw)


def sucker(mb, p, n, r, weights, part="sucker", top_part="sucker_top", sides=6, spin=0.0):
    """A stud-like sucker: a short pale cylinder on the skin with a flat top, as the classic Roblox stud
    is. 16 triangles at 6 sides."""
    frustum(mb, p, n, r, r * 0.92, r * 0.42, weights, part, top_part=top_part, sides=sides, spin=spin,
            sink=0.25 * r, name="sucker")


def rock(mb, p, n, size, weights, part="rock", top_part=None, rng=None, sides=5):
    """A craggy boulder on the ground at p: a skewed, squashed frustum, wider than tall."""
    rng = rng or random.Random(0)
    return frustum(mb, p, n, size, size * rng.uniform(0.45, 0.7), size * rng.uniform(0.55, 0.95), weights, part,
                   top_part=top_part, sides=sides, spin=rng.uniform(0, math.pi), sink=0.25 * size,
                   squash=rng.uniform(0.65, 0.95), lean=(rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25)),
                   name="rock")


def coral(mb, p, n, size, weights, part="coral", rng=None, branches=3):
    """Branching coral on the skin at p: a stub that forks into `branches` tapering arms, each forking
    once more (square limbs, 12 triangles a segment)."""
    rng = rng or random.Random(0)
    u, v = _basis(n, rng.uniform(0, math.pi))
    top = geo.add(p, geo.mul(n, size * 0.45))
    geo.limb(mb, [geo.sub(p, geo.mul(n, size * 0.15)), top], (size * 0.16, size * 0.13), weights, part,
             overlap=size * 0.04, name="coral")
    for k in range(branches):
        a = 2.0 * math.pi * k / branches + rng.uniform(-0.3, 0.3)
        out = geo.add(geo.mul(u, math.cos(a)), geo.mul(v, math.sin(a)))
        d = geo.norm(geo.add(n, geo.mul(out, rng.uniform(0.7, 1.1))))
        mid = geo.add(top, geo.mul(d, size * rng.uniform(0.45, 0.6)))
        end = geo.add(mid, geo.mul(geo.norm(geo.add(n, geo.mul(out, 0.35))), size * rng.uniform(0.35, 0.5)))
        geo.limb(mb, [top, mid, end], (size * 0.12, size * 0.09, size * 0.05), weights, part, overlap=size * 0.03,
                 name="coral")


def blade(mb, p, n, length, width, weights, part, lean=(0.0, 0.0), spin=0.0, segments=2):
    """A two-sided blade of grass or weed rising from p: a strip of quads narrowing to a point, bending
    by `lean` (shares of its length) at the tip."""
    u, v = _basis(n, spin)
    pts = []
    for k in range(segments + 1):
        t = k / segments
        c = geo.add(p, geo.add(geo.mul(n, length * t), geo.add(geo.mul(u, lean[0] * length * t * t),
                                                               geo.mul(v, lean[1] * length * t * t))))
        hw = 0.5 * width * (1.0 - t) + 0.02 * width
        pts.append((geo.sub(c, geo.mul(u, hw)), geo.add(c, geo.mul(u, hw))))
    w = weights if callable(weights) else (lambda q, w=weights: w)
    for (a0, b0), (a1, b1) in zip(pts, pts[1:]):
        quad = [mb.vert(q, w(q)) for q in (a0, b0, b1, a1)]
        nn = geo.newell([a0, b0, b1, a1])
        mb.face(quad, part, outward=nn)
        mb.face(quad, part, outward=geo.mul(nn, -1.0))


def pine(mb, p, n, height, weights, trunk="bark", needles="pine", tiers=3, sides=6, rng=None):
    """A small stud-style pine at p: a square trunk and `tiers` stacked cones, the lowest widest."""
    rng = rng or random.Random(0)
    spin = rng.uniform(0, math.pi)
    tw = height * 0.06
    frustum(mb, p, n, tw, tw * 0.8, height * 0.35, weights, trunk, sides=4, spin=spin, sink=height * 0.05, name="pine")
    base = height * 0.22
    for k in range(tiers):
        f = k / max(1, tiers - 1)
        r = height * (0.34 - 0.13 * f)
        h = height * (0.42 - 0.08 * f)
        q = geo.add(p, geo.mul(n, base + k * height * 0.22))
        frustum(mb, q, n, r, r * 0.08, h, weights, needles, sides=sides, spin=spin + 0.3 * k, name="pine")


def drop(mb, p, length, width, weights, part, up=UP):
    """A hanging drop: a long diamond (8 triangles) from p down `length`, widest a third of the way."""
    d = geo.mul(up, -1.0)
    u, v = _basis(up)
    top = p
    bot = geo.add(p, geo.mul(d, length))
    mid = geo.add(p, geo.mul(d, length * 0.62))
    ring = [geo.add(mid, geo.add(geo.mul(u, width * math.cos(a)), geo.mul(v, width * math.sin(a))))
            for a in (0.0, 0.5 * math.pi, math.pi, 1.5 * math.pi)]
    w = weights if callable(weights) else (lambda q, w=weights: w)
    it, ib = mb.vert(top, w(top)), mb.vert(bot, w(bot))
    ir = [mb.vert(q, w(q)) for q in ring]
    for k in range(4):
        j = (k + 1) % 4
        mb.face([it, ir[k], ir[j]], part, inside=mid)
        mb.face([ib, ir[j], ir[k]], part, inside=mid)


def ribbon(mb, pts, normals, width, weights, part, lift=0.0, thick=0.0, side_part=None, taper=None, depth=None):
    """A flat band along points on a skin (normals the skin's there): `width` across, raised `lift` off it,
    and with `thick`, sides from its top down to `depth` below the points (a quarter of thick by default),
    so it reads as a raised strip. taper(k) scales its width at point k. One quad per piece on top, plus
    two with sides."""
    depth = 0.25 * thick if depth is None else depth
    w = weights if callable(weights) else (lambda q, w=weights: w)
    tops, lows = [], []
    n_pts = len(pts)
    for k, (p, n) in enumerate(zip(pts, normals)):
        a, b = pts[max(0, k - 1)], pts[min(n_pts - 1, k + 1)]
        t = geo.norm(geo.sub(b, a))
        across = geo.norm(geo.cross(n, t))
        hw = 0.5 * width * (taper(k) if taper else 1.0)
        top = geo.add(p, geo.mul(n, lift + thick))
        tops.append((geo.sub(top, geo.mul(across, hw)), geo.add(top, geo.mul(across, hw))))
        low = geo.add(p, geo.mul(n, -depth))
        lows.append((geo.sub(low, geo.mul(across, hw)), geo.add(low, geo.mul(across, hw))))
    for k in range(n_pts - 1):
        (a0, b0), (a1, b1) = tops[k], tops[k + 1]
        n = normals[k]
        quad = [mb.vert(q, w(q)) for q in (a0, b0, b1, a1)]
        mb.face(quad, part, outward=n)
        if thick > 0:
            (la0, lb0), (la1, lb1) = lows[k], lows[k + 1]
            mid = geo.lerp(geo.lerp(la0, lb1, 0.5), geo.lerp(a0, b1, 0.5), 0.5)
            for p0, p1, q0, q1 in ((a0, a1, la0, la1), (b0, b1, lb0, lb1)):
                mb.face([mb.vert(q, w(q)) for q in (p0, p1, q1, q0)], side_part or part, inside=mid)


def scale_bones(bones, k):
    return [dict(b, head=geo.mul(b["head"], k), tail=geo.mul(b["tail"], k)) for b in bones]


# ---------------------------------------------------------------- serpents

class Serpent(SH.Shark):
    """A studkit.shark.Shark whose body rides a long spine chain instead of Spine1-4 and Tail: a sea
    serpent's head and mouth (both jaws, teeth, throat, eyes, lids, brows, mouth corners, every pose helper)
    on a body that can coil. chain names the bones behind Chest, head to tail; chain_joints are the y of the
    joints between Head, Chest and each chain bone in turn (len(chain) + 1 values: Shark's joints[0] and
    joints[1] first). The jaw and throat take their weights from Shark's own chain, which is the same as
    this one ahead of joints[1], so keep the throat ahead of it."""

    def __init__(self, stations, mouth, corner, eye, chain, chain_joints, tail_end, chain_blend=0.22, **kw):
        kw.setdefault("belly", [(stations[0]["y"], -0.20), (stations[-1]["y"], -0.20)])
        super().__init__(stations, mouth, corner, eye, list(chain_joints[:6]), tail_end, **kw)
        self.chain, self.chain_joints, self.chain_blend = list(chain), list(chain_joints), chain_blend
        self.chain_names = ["Head", "Chest"] + self.chain

    def weights(self, p, *_):
        w = W.chain(p[1], self.chain_names, self.chain_joints, blend=self.chain_blend)
        return self.corner_mix(self.jaw_mix(w, p), p)

    def bones(self, extra):
        """Root, Chest, Head, the jaws and face bones (Shark.bones), then the chain from joints[1] to
        tail_end, each bone the child of the one before and the first of Root, then `extra`."""
        out = [b for b in super().bones([]) if b["name"] not in SH.TAIL_BONES]
        ends = self.chain_joints[1:] + [self.tail_end]
        k = self.scale
        for n, (name, a, b) in enumerate(zip(self.chain, ends, ends[1:])):
            out.append(dict(name=name, head=geo.mul((0, a, self._z(a)), k), tail=geo.mul((0, b, self._z(b)), k),
                            parent="Root" if n == 0 else self.chain[n - 1]))
        return out + [dict(b, head=geo.mul(b["head"], k), tail=geo.mul(b["tail"], k)) for b in extra]


def body_top(bd, x, y):
    """The point on a body.Body's upper surface over (x, y) (its +X half mirrored for x < 0) and the
    surface's outward normal there, for laying bands and crests along a back."""
    def z_at(xx, yy):
        half = bd.half(yy)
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


def euler(rot):
    """The rotation matrix of a pose's (rx, ry, rz) in degrees, as render.apply_pose turns it: about the
    armature's X, then Y, then Z."""
    def axis(k, deg):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return [((1, 0, 0), (0, c, -s), (0, s, c)), ((c, 0, s), (0, 1, 0), (-s, 0, c)), ((c, -s, 0), (s, c, 0), (0, 0, 1))][k]

    def mul(a, b):
        return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]

    return mul(axis(2, rot[2]), mul(axis(1, rot[1]), axis(0, rot[0])))


def unpose(rot, loc, world):
    """The rest-pose point that a Root turned by `rot` and moved by `loc` carries to `world`: a camera focus
    (render.focus_point follows Root) for a pose moved off the origin."""
    m = euler(rot)
    d = [world[i] - loc[i] for i in range(3)]
    return tuple(sum(m[k][i] * d[k] for k in range(3)) for i in range(3))


# ---------------------------------------------------------------- retopo: the same look in fewer triangles
#
# Added for the retopo of Lyngbakr and Jormungandr (2026-10-31). Nothing above changes: these are new
# functions beside studkit's, building the same shapes without the faces no pose shows, and a body loft
# whose rings carry only as many points as their girth needs.


def _wfn(weights):
    return weights if callable(weights) else (lambda q, w=weights: w)


def _flat(mb, pts, weights, part, outward, **meta):
    w = _wfn(weights)
    return mb.face([mb.vert(p, w(p)) for p in pts], part, outward=outward, **meta)


def lean_eye(mb, center, out, up, size, weights, parts=geo.EYE_PARTS, iris=0.68, pupil=0.40, look=(0.0, 0.0),
             highlights=((0.24, 0.26, 0.14),), base_depth=0.08, layer=0.006, chamfer=0.42, moving_weights=None,
             pupil_aspect=1.0, aspect=1.0, slant=0.0, rim=None, ring=None):
    """geo.eye with the same arguments, outlines, layers and returned frame, without the faces nothing sees:
    the white keeps its walls (they show where the eye stands out of the head) but loses its back, buried in
    the head; the rim, iris, ring, pupil and glints are their front faces alone, since their walls stood one
    layer proud and their backs lay inside the white. About 44 triangles an eye instead of 124-140."""
    o = geo.norm(out)
    v = geo.norm(geo.sub(up, geo.mul(o, geo.dot(up, o))))
    u = geo.cross(v, o)
    if slant:
        a = math.radians(slant)
        u, v = (geo.add(geo.mul(u, math.cos(a)), geo.mul(v, math.sin(a))),
                geo.sub(geo.mul(v, math.cos(a)), geo.mul(u, math.sin(a))))
    mw = moving_weights or weights
    if rim:
        frac, part = rim
        c = geo.add(center, geo.mul(o, base_depth - layer))  # geo.eye's rim plate front, a layer behind the white's
        poly = geo.rounded_rect(c, u, v, size * (aspect + frac), size * (1.0 + frac), size * (1.0 + frac) * chamfer)
        _flat(mb, poly, weights, part, o, prism="eye")
    depth = base_depth
    stack = [(parts[0], 1.0, (0.0, 0.0), weights), (parts[1], iris, look, mw)]
    if ring:
        stack.append((ring[1], iris * ring[0], look, mw))
    stack.append((parts[2], pupil, look, mw))
    for part, frac, (lx, ly), w in stack:
        if not part:
            continue
        c = geo.add(center, geo.add(geo.mul(u, lx * size), geo.mul(v, ly * size)))
        if part == parts[2] and pupil_aspect != 1.0:
            base = geo.rounded_rect(c, u, v, size * frac * pupil_aspect, size * frac, size * frac * pupil_aspect * chamfer)
        elif part == parts[0] and aspect != 1.0:
            base = geo.rounded_rect(c, u, v, size * aspect, size, size * chamfer)
        else:
            base = geo.rounded_square(c, u, v, size * frac, size * frac * chamfer)
        wf = _wfn(w)
        top = [geo.add(p, geo.mul(o, depth)) for p in base]
        it = [mb.vert(p, wf(p)) for p in top]
        mb.face(it, part, outward=o, prism="eye")
        if part == parts[0]:
            ib = [mb.vert(p, wf(p)) for p in base]
            inside = geo.add(geo.centroid(base), geo.mul(o, 0.5 * depth))
            for i in range(len(base)):
                j = (i + 1) % len(base)
                mb.face([ib[i], ib[j], it[j], it[i]], part, inside=inside, prism="eye")
        depth += layer
    if parts[3]:
        for hx, hy, hs in highlights:
            c = geo.add(center, geo.add(geo.mul(u, (look[0] + hx) * size), geo.mul(v, (look[1] + hy) * size)))
            c = geo.add(c, geo.mul(o, depth))  # geo.eye's glint box front
            quad = [geo.add(c, geo.add(geo.mul(u, x * hs * size), geo.mul(v, y * hs * size)))
                    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            _flat(mb, quad, mw, parts[3], o, prism="eye")
    return dict(u=u, v=v, o=o, front=depth if parts[3] else depth - layer, aspect=aspect)


def lean_lid(mb, center, frame, size, weights, upper=True, park=0.42, back=0.06, plate=0.008, overlap=0.04,
             chamfer=0.42, parts=("lid", "lash"), lift_extra=0.0):
    """geo.eyelid's lid, placed and parked exactly as it is, without its hidden faces: the plate's front, its
    thin closing edge, and walls from deep in the head straight up to that front (they stand in for the
    plate's own sides); the plate's back, which only ever faces the eye, and the lash's sides and back are
    gone. 18 triangles instead of 42."""
    u, v, o, front = frame["u"], frame["v"], frame["o"], frame["front"]
    aspect = frame.get("aspect", 1.0)
    grow = 1.0 if upper else 1.015
    h = 1.04 * size * grow
    hw = h * aspect if aspect != 1.0 else None
    lift = (0.002 if upper else 0.005) + lift_extra
    base = geo.add(center, geo.mul(o, -park))
    plate_back = geo.add(base, geo.mul(o, front + lift))
    kw = dict(upper=upper, overlap=overlap * size, half_w=hw)
    outline = geo.rounded_half(geo.add(plate_back, geo.mul(o, plate)), u, v, h, h * chamfer, **kw)
    outline_back = geo.rounded_half(plate_back, u, v, h, h * chamfer, **kw)
    outline_deep = geo.rounded_half(geo.add(base, geo.mul(o, -back)), u, v, h, h * chamfer, **kw)
    wf = _wfn(weights)
    i_front = [mb.vert(p, wf(p)) for p in outline]
    mb.face(i_front, parts[0], outward=o, prism="lid")
    mid = geo.add(plate_back, geo.mul(o, -0.5 * (front + lift + back)))
    s = 1.0 if upper else -1.0
    n = len(outline)
    closing = 0 if upper else n - 2  # rounded_half lists the lower lid reversed
    for i in range(n):
        j = (i + 1) % n
        if i == closing:
            ib = [mb.vert(outline_back[k], wf(outline_back[k])) for k in (i, j)]
            mb.face([ib[0], ib[1], i_front[j], i_front[i]], parts[0], outward=geo.mul(v, -s), prism="lid")
            continue
        q = [mb.vert(outline_deep[k], wf(outline_deep[k])) for k in (i, j)]
        mb.face([q[0], q[1], i_front[j], i_front[i]], parts[0], inside=mid, prism="lid")
    lash = geo.add(plate_back, geo.add(geo.mul(o, plate + 0.002 + 0.003), geo.mul(v, s * 0.03 * size)))
    hu, hv = (hw or h) * 0.95, 0.07 * size
    _flat(mb, [geo.add(lash, geo.add(geo.mul(u, x * hu), geo.mul(v, y * hv))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
          weights, parts[1], o, prism="lid")
    return geo.add(center, geo.mul(o, front - park))


def lean_rest_lids(sh, mb, base, frame, fsign, weights, parts=("lid", "lash")):
    """Shark._resting_lids' lids on a Shark (or Serpent) `sh`, placed exactly as they are, without their
    hidden faces: the front, the lid's thin edge over the eye, walls from that front down into the head,
    and the lash's front."""
    u, v, o, front = frame["u"], frame["v"], frame["o"], frame["front"]
    h = 1.02 * sh.eye_size
    c = sh.eye_round * h
    w = h * sh.eye_aspect
    c = min(c, 0.9 * w)
    outline = [(w - c, h), (w, h - c), (w, -(h - c)), (w - c, -h), (-(w - c), -h), (-w, -(h - c)),
               (-w, h - c), (-(w - c), h)]
    plane = geo.add(base, geo.mul(o, front + 0.001))
    wf = _wfn(weights)

    def at(q, lift=0.0):
        return geo.add(plane, geo.add(geo.add(geo.mul(u, q[0]), geo.mul(v, q[1])), geo.mul(o, lift)))

    for cover, tilt, upper in ((sh.lid_rest[0], sh.lid_tilt[0], True), (sh.lid_rest[1], sh.lid_tilt[1], False)):
        if cover <= 0:
            continue
        m = math.tan(math.radians(tilt)) * fsign
        e = h - cover * 2.0 * h if upper else -h + cover * 2.0 * h
        sign = 1.0 if upper else -1.0
        poly, cut = SH._clip(outline, lambda q, e=e, m=m, sign=sign: sign * (q[1] - (e - m * q[0])))
        if len(poly) < 3:
            continue
        top = [mb.vert(at(q, 0.006), wf(at(q, 0.006))) for q in poly]
        mb.face(top, parts[0], outward=o, prism="lid")
        back = geo.mul(o, -(front + 0.06))
        cx = sum(q[0] for q in poly) / len(poly)
        cy = sum(q[1] for q in poly) / len(poly)
        mid = geo.add(at((cx, cy)), geo.mul(back, 0.5))
        for k, a in enumerate(poly):
            k2 = (k + 1) % len(poly)
            b = poly[k2]
            if cut and {a, b} == set(cut):
                lo = [mb.vert(at(q), wf(at(q))) for q in (a, b)]  # the lid's edge over the eye
                mb.face([lo[0], lo[1], top[k2], top[k]], parts[0], inside=mid, prism="lid")
                continue
            deep = [geo.add(at(q), back) for q in (a, b)]
            mb.face([mb.vert(deep[0], wf(deep[0])), mb.vert(deep[1], wf(deep[1])), top[k2], top[k]], parts[0],
                    inside=mid, prism="lid")
        if cut:
            a, b = at(cut[0]), at(cut[1])
            d = geo.norm(geo.sub(b, a))
            n = geo.cross(o, d)
            if geo.dot(n, v) * sign < 0:
                n = geo.mul(n, -1.0)
            mid_l = geo.add(geo.mul(geo.add(a, b), 0.5),
                            geo.add(geo.mul(o, 0.007 + 0.0025), geo.mul(n, 0.03 * sh.eye_size)))
            hd, hn = math.dist(a, b) * 0.48, 0.06 * sh.eye_size
            _flat(mb, [geo.add(mid_l, geo.add(geo.mul(d, x * hd), geo.mul(n, y * hn))) for x, y in
                       ((-1, -1), (1, -1), (1, 1), (-1, 1))], weights, parts[1], o, prism="lid")


def open_box(mb, center, axes, half, weights, part, skip=(), name="box"):
    """geo.box without the faces named in skip: "-w" its bottom (the face toward -axes[2]), "-v" and "+v"
    its sides along axes[1], "-u" and "+u" its ends. For blocks set into a surface, whose buried faces no
    pose shows."""
    u, v, w = axes
    hu, hv, hw = half
    c0 = geo.sub(center, geo.mul(w, hw))
    base = [geo.add(c0, geo.add(geo.mul(u, x * hu), geo.mul(v, y * hv))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    top = [geo.add(p, geo.mul(w, 2.0 * hw)) for p in base]
    wf = _wfn(weights)
    ib = [mb.vert(p, wf(p)) for p in base]
    it = [mb.vert(p, wf(p)) for p in top]
    inside = center
    for i, name_i in enumerate(("-v", "+u", "+v", "-u")):
        if name_i in skip:
            continue
        j = (i + 1) % 4
        mb.face([ib[i], ib[j], it[j], it[i]], part, inside=inside, prism=name)
    if "-w" not in skip:
        mb.face(ib, part, inside=inside, prism=name)
    if "+w" not in skip:
        mb.face(it, part, inside=inside, prism=name)


def lean_brow(mb, c, n, d, half, weights, curve=0.0, end=0.0, taper=1.0, tufts=0, part="brow", surface=None,
              sink=0.05, segments=4):
    """studkit.shark.brow's brow, block for block, without the faces sunk under the skin: each segment's
    bottom, and each tuft's bottom (inside the brow) and back (under the skin)."""
    hl, hh, ht = half
    up = geo.norm(geo.cross(n, d))
    if up[2] < 0:
        up = geo.mul(up, -1.0)

    def at(s):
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
        open_box(mb, geo.lerp(a, b, 0.5), (ax, across, normal),
                 (0.5 * geo.length(geo.sub(b, a)) * 1.15, 0.5 * (tall[i] + tall[i + 1]), ht), weights, part,
                 skip=("-w",))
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
        open_box(mb, geo.add(q, geo.mul(up, h * 1.15)), (ax, across, n), (h * 0.55, h * 0.6, ht * 0.85), weights,
                 part, skip=("-w", "-v"))


def lean_eyes(sh, mb, brows=True):
    """Shark.build_eyes on a Shark or Serpent `sh`, from lean_eye, lean_lid, lean_rest_lids and lean_brow:
    the same eyes, lids, resting lids and brows in the same places on the same bones, at about a third of
    the triangles."""
    rest = sh.lid_rest[0] > 0 or sh.lid_rest[1] > 0
    k = sh.gaze_max / sh.eye_size
    shaped = sh.brow_curve or sh.brow_end or sh.brow_taper != 1.0 or sh.brow_tufts
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        base, u, _v, out = sh.eye_frame(s)
        fsign = 1.0 if geo.dot(SH.FWD, u) >= 0 else -1.0
        look = (sh.gaze[0] * fsign * k, SH.EYE_LOOK[1] + sh.gaze[1] * k)
        pupil = sh.pupil if isinstance(sh.pupil, (int, float)) else sh.pupil[0 if s > 0 else 1]
        frame = lean_eye(mb, base, out, UP, sh.eye_size, sh.jaw_mix({"Head": 1.0}, base),
                         moving_weights={"Eye" + L: 1.0}, iris=sh.iris, pupil=pupil, look=look,
                         highlights=sh._glints(look, fsign), base_depth=SH.EYE_DEPTH,
                         pupil_aspect=sh.pupil_aspect, chamfer=sh.eye_round, aspect=sh.eye_aspect,
                         slant=-sh.eye_slant * fsign, rim=(sh.eye_rim, "eye_rim") if sh.eye_rim else None,
                         ring=(sh.iris_ring, "eye_ring") if sh.iris_ring else None)
        for upper in (True, False):
            name = ("LidUpper" if upper else "LidLower") + L
            lean_lid(mb, base, frame, sh.eye_size, {name: 1.0}, upper=upper, park=sh.lid_park,
                     lift_extra=0.010 if rest else 0.0, chamfer=sh.eye_round)
        if rest:
            lean_rest_lids(sh, mb, base, frame, fsign, {"LidRest" + L: 1.0})
        if brows:
            c, n, d = sh.brow_frame(s)
            if shaped:
                lean_brow(mb, c, n, d, sh.brow_half, {"Brow" + L: 1.0}, curve=sh.brow_curve, end=sh.brow_end,
                          taper=sh.brow_taper, tufts=sh.brow_tufts, sink=sh.brow_sink,
                          surface=lambda q, s=s: sh.body.surface_frame(q[1], q[2], side=s))
            else:
                open_box(mb, c, (d, geo.cross(n, d), n), sh.brow_half, {"Brow" + L: 1.0}, "brow", skip=("-w",))


def drop_tooth_roots(mb, first=0):
    """Remove the root face of every wedge tooth (geo.tooth) built since face `first`: the side between its
    two base corners, set into the gum (a little inside the palate or the jaw), facing into it, and moving
    with it in every pose. Returns how many went."""
    drop, i = [], first
    while i < len(mb.faces):
        if mb.meta[i].get("prism") == "tooth":
            drop.append(i + 2)  # geo.tooth adds its front, its back, then its sides from the root round
            i += 2 + len(mb.faces[i])
        else:
            i += 1
    for fi in reversed(drop):
        del mb.faces[fi]
        del mb.parts[fi]
        del mb.meta[fi]
    return len(drop)


def cone(mb, p, n, r, h, weights, part, sides=6, spin=0.0, sink=0.0, name="cone"):
    """A pointed cone standing on p (normal n): `sides` triangles from a ring of radius r, sunk `sink`, up to
    a tip h above p. Its base is left open."""
    u, v = _basis(n, spin)
    wf = _wfn(weights)
    b0 = geo.sub(p, geo.mul(n, sink))
    tip = geo.add(p, geo.mul(n, h))
    ring = [geo.add(b0, geo.add(geo.mul(u, r * math.cos(2.0 * math.pi * (k + 0.5) / sides)),
                                geo.mul(v, r * math.sin(2.0 * math.pi * (k + 0.5) / sides)))) for k in range(sides)]
    it = mb.vert(tip, wf(tip))
    ir = [mb.vert(q, wf(q)) for q in ring]
    inside = geo.lerp(b0, tip, 0.3)
    for k in range(sides):
        mb.face([ir[k], ir[(k + 1) % sides], it], part, inside=inside, prism=name)


def lean_pine(mb, p, n, height, weights, trunk="bark", needles="pine", tiers=3, sides=6, rng=None):
    """pine()'s tree, tier for tier and from the same random numbers, in under half its triangles: each tier
    a pointed cone (pine's had a tiny flat top), and the trunk without its top, inside the lowest tier."""
    rng = rng or random.Random(0)
    spin = rng.uniform(0, math.pi)
    tw = height * 0.06
    frustum(mb, p, n, tw, tw * 0.8, height * 0.35, weights, trunk, sides=4, spin=spin, sink=height * 0.05, top=False,
            name="pine")
    base = height * 0.22
    for k in range(tiers):
        f = k / max(1, tiers - 1)
        r = height * (0.34 - 0.13 * f)
        h = height * (0.42 - 0.08 * f)
        q = geo.add(p, geo.mul(n, base + k * height * 0.22))
        cone(mb, q, n, r, h, weights, needles, sides=sides, spin=spin + 0.3 * k, name="pine")


# ---- a body loft whose rings carry only the points their girth needs

def _half_params(nseg, counts, caps):
    """Where each point of a half profile cut by body.refine_half(half, counts, caps) lies along it, as a
    share from the top centre line (0) to the bottom one (1): the same profile cut alike gives the same
    numbers, so two rings' matching points can be found exactly."""
    counts = counts or [1] * nseg
    top, bottom = caps
    R = nseg + 2.0
    s = [(2 * i - 1) / (2 * top + 1) / R for i in range(1, top + 1)]
    s.append(1.0 / R)
    for k, n in enumerate(counts):
        s += [(1 + k + i / n) / R for i in range(1, n + 1)]
    s += [(nseg + 1 + 1.0 - (2 * i - 1) / (2 * bottom + 1)) / R for i in range(bottom, 0, -1)]
    return s


def _ring_params(s):
    """_half_params round a mirrored ring (body.ring_from_half): down the +X side, then up the -X side."""
    return [v / 2.0 for v in s] + [1.0 - v / 2.0 for v in reversed(s)]


def _ring_t(ring):
    """Each ring point's angle round its ring from the top, as a share of a turn (0 at the top centre line,
    rising down the +X side): a parameter that lines up rings with different point counts or profiles."""
    zc = 0.5 * (max(p[2] for p in ring) + min(p[2] for p in ring))
    out = []
    for p in ring:
        t = math.atan2(p[0], p[2] - zc) / (2.0 * math.pi)
        out.append(t + 1.0 if t < 0 else t)
    for k in range(1, len(out)):  # keep it rising round the ring
        while out[k] < out[k - 1]:
            out[k] += 1.0
    return out


def transition(mb, ia, ib, ta, tb, axis, part_a, part_b, name="body", ring=0, quads=False):
    """Triangles joining two rings with different point counts (vertex ids ia and ib, round the same way,
    parameters ta and tb rising round them from about the same start): walking round both, each step joins
    the next point of whichever ring makes the shorter new edge across the band (a tie goes to the one whose
    next point comes first round the ring). So every point is used, corners line up, and where one ring has
    two pieces to the other's one, the triangles fan from the middle point (no long diagonals, which
    stretched a shared tile's studs). With quads, a stretch where both rings have points at the same
    parameters (the same profile, cut alike there) is joined with quads instead. Wound away from `axis`.
    part_a(j) / part_b(j) name a face on edge j of ring a / ring b."""
    na, nb = len(ia), len(ib)
    V = mb.verts
    i = j = 0
    while i < na or j < nb:
        if quads and i < na and j < nb:
            tan = ta[i + 1] if i + 1 < na else ta[0] + 1.0
            tbn = tb[j + 1] if j + 1 < nb else tb[0] + 1.0
            if abs(ta[i] - tb[j]) < 1e-9 and abs(tan - tbn) < 1e-9:
                part = part_a(i)
                if part:
                    mb.face([ia[i], ia[(i + 1) % na], ib[(j + 1) % nb], ib[j]], part, inside=axis, loft=name,
                            ring=ring, edge=i)
                i += 1
                j += 1
                continue
        if i < na and j < nb:
            da = math.dist(V[ia[(i + 1) % na]], V[ib[j]])  # the new edge if ring a steps on
            db = math.dist(V[ia[i]], V[ib[(j + 1) % nb]])  # ... if ring b does
            if abs(da - db) < 1e-9:  # a tie: the one whose next point comes first round the ring
                da, db = (ta[i + 1] if i + 1 < na else ta[0] + 1.0), (tb[j + 1] if j + 1 < nb else tb[0] + 1.0)
            go_a = da <= db
        else:
            go_a = j >= nb
        if go_a:
            tri, part, edge = [ia[i % na], ia[(i + 1) % na], ib[j % nb]], part_a(i % na), i % na
            i += 1
        else:
            tri, part, edge = [ia[i % na], ib[(j + 1) % nb], ib[j % nb]], part_b(j % nb), j % nb
            j += 1
        if part:
            mb.face(tri, part, inside=axis, loft=name, ring=ring, edge=edge)


def lean_body(sh, mb, part_fn, split=None, tile=None, half_fn=None, seg_names=None):
    """Shark.build_body (the palate cut, the U at the mouth's front, the nose dome, the parts) with its
    stations from `split` on (default: the first behind the jaw) cut by their own girth rather than by the
    fattest station's: each ring's profile segments in as many tile-sized pieces as that ring needs
    (body.refine's rule, ring by ring), and the faces across the top and bottom centre lines likewise.
    Rings that share a cut join with quads, as before; where the cut changes, transition() joins them with
    triangles. On a body that tapers to a slim tail, the tail's rings no longer carry the head's points.
    half_fn gives the stations from split on a profile of their own (fewer sides on a slim body), and
    seg_names maps its segments to the numbers part_fn knows (the default profile's)."""
    sh._part_fn = part_fn
    stations = sh.loft_stations
    tile = tile or sh.fin_tile
    if split is None:
        split = next(i for i, st in enumerate(stations) if st["y"] > sh.jaw_rings[-1] + 1e-6)
    tail_f = half_fn or sh.half_fn
    need = {}
    for i in range(len(stations) - 1, split - 1, -1):
        # each ring's own cut, but never less than any ring behind it: the cut only ever drops toward the tail,
        # in whole steps (two pieces to one), so the triangles where it drops stay small and few
        raw = tail_f(stations[i])
        c = [max(1, math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / tile - 1e-6)) for a, b in zip(raw, raw[1:])]
        cp = [body.centre_pieces(raw[0][0], tile), body.centre_pieces(raw[-1][0], tile)]
        if i + 1 in need:
            c = [max(x, y) for x, y in zip(c, need[i + 1][0])]
            cp = [max(x, y) for x, y in zip(cp, need[i + 1][1])]
        need[i] = (c, cp)
    rings, clamped, topo = [], [], []
    for i, st in enumerate(stations):
        if i < split or not tile:
            f, counts, caps, names = sh.half_fn, sh.counts, sh.caps, None
        else:
            f, names = tail_f, seg_names if half_fn else None
            counts, caps = need[i][0], tuple(need[i][1])
        half = f(st)
        if counts:
            half = body.refine_half(half, counts, caps)
        flags = [False] * len(half)
        if i < split and st["y"] in sh.cut_ys:
            y = st["y"]
            up = sh.slot_at(y)[0]
            if up > 0 and y > sh.front + 1e-6:
                a, x_e, _z = sh.cut(y)
                half, flags = SH.cut_half(half, sh.mouth_z(y), (a, x_e, _z))
                x_in = x_e * sh.jaw_taper(y) * 0.97
                half = SH.groove(half, flags, x_in, sh.mouth_z(y) - a * x_in * x_in, sh.palate_cut(y)[1:],
                                 lambda z, y=y: sh.body.surface_x(y, z))
            else:
                half, flags = SH.cut_half(half, sh.mouth_z(y) + up, sh.palate_cut(y))
        rings.append(body.ring_from_half(half, st["y"]))
        clamped.append(flags + list(reversed(flags)))
        seg_map = [k for k in range(len(counts)) for _ in range(counts[k])] if counts else None
        if names and seg_map:
            seg_map = [names[k] for k in seg_map]
        nseg = len(f(st)) - 1
        topo.append((f is sh.half_fn and i < split, tuple(counts) if counts else None, tuple(caps), len(half), seg_map,
                     f, _ring_params(_half_params(nseg, counts, caps)) if len(half) == nseg + 1 + sum(c - 1 for c in counts or []) + sum(caps) else None))
    f0 = [st["y"] for st in stations].index(sh.cut_ys[0])
    x_e = sh.palate_cut(sh.cut_ys[0])[1]
    rings[f0] = [(x, y - SH.front_bend(x, x_e, sh.front_r), z) if c else (x, y, z)
                 for (x, y, z), c in zip(rings[f0], clamped[f0])]
    dome = None
    if sh.nose:
        st0 = stations[0]
        dd = SH.dome_depth(st0, stations[1], sh.nose)
        p = sh.body.params_at(st0["y"] + dd)
        half = sh.half_fn(p)
        if sh.counts:
            half = body.refine_half(half, sh.counts, sh.caps)
        rings[0] = body.ring_from_half(half, p["y"])
        dome = SH.nose_dome(rings[0], p["y"], dd, p["zc"]) + [rings[0]]

    def kind(i, j):
        _head, _c, caps, n_half, seg_map = topo[i][:5]
        kd, k = body.ring_edge(j, n_half, caps)
        if kd == "side" and seg_map:
            k = seg_map[k]
        return kd, k

    def part(i, j, pts):
        y = geo.centroid(pts)[1]
        if j == -1:
            return part_fn("cap", -1, y, i, j)
        n = len(rings[i])
        jj = (j + 1) % n
        if i + 1 < len(rings) and len(rings[i + 1]) == n:
            c0, c1 = clamped[i], clamped[i + 1]
            if all((c0[j], c0[jj], c1[j], c1[jj])):
                return sh.palate_part(pts)
            if c0[j] and c0[jj] and sh.palate_part(pts[:2]) == "mouth":
                return None
        return part_fn(*kind(i, j), y, i, j)

    runs = [[0]]
    for i in range(1, len(rings)):
        same = topo[i][:4] == topo[i - 1][:4] and len(rings[i]) == len(rings[i - 1])
        if same:
            runs[-1].append(i)
        else:
            runs.append([i])
    rows = {}
    for r, run in enumerate(runs):
        a = run[0]
        got = geo.loft(mb, [rings[i] for i in run], sh.weights, lambda i, j, pts, a=a: part(a + i, j, pts),
                       caps=(r == 0 and dome is None, r == len(runs) - 1), name="body")
        for i, row in zip(run, got):
            rows[i] = row
    for run in runs[1:]:
        b = run[0]
        a = b - 1
        axis = geo.lerp(geo.centroid(rings[a]), geo.centroid(rings[b]), 0.5)
        ym = 0.5 * (rings[a][0][1] + rings[b][0][1])  # a band's triangles are named at its middle, as its quads
        alike = topo[a][5] is topo[b][5] and topo[a][6] is not None and topo[b][6] is not None
        ta, tb = (topo[a][6], topo[b][6]) if alike else (_ring_t(rings[a]), _ring_t(rings[b]))
        transition(mb, rows[a], rows[b], ta, tb, axis,
                   lambda j, a=a, ym=ym: part_fn(*kind(a, j), ym, a, j),
                   lambda j, a=a, b=b, ym=ym: part_fn(*kind(b, j), ym, a, j), name="body", ring=a, quads=alike)
    if dome:
        def dome_part(_i, j, pts):
            y = geo.centroid(pts)[1]
            return part_fn("cap", -1, y, 0, j) if j == -1 else part_fn(*kind(0, j), y, 0, j)

        geo.loft(mb, dome, sh.weights, dome_part, caps=(True, False), name="body")


def respace(stations, y0, y1, step, half_fn=None):
    """The stations from y0 to y1 resampled so that no point of the cross-section moves further than `step`
    from one to the next (studs, drawn), the shape interpolated between the drawn stations
    (body.Body.params_at); the stations outside are kept. body.refine cuts each drawn gap along Y into
    ceil(gap / tile) pieces, so drawn stations a little over a tile apart doubled the rings, and where the
    body tapers its plates ran longer than the gap: spaced by the surface itself, a straight run carries one
    ring per tile and a taper as many as its slope needs."""
    half_fn = half_fn or (lambda st: body.round_profile(st["w"], st["h"], st["zc"]))
    bd = body.Body(stations, half_fn)
    samples = 400
    ys = [y0 + (y1 - y0) * k / samples for k in range(samples + 1)]
    prof = [half_fn(bd.params_at(y)) for y in ys]
    run = [0.0]
    for a, b, ya, yb in zip(prof, prof[1:], ys, ys[1:]):
        run.append(run[-1] + max(math.sqrt((p[0] - q[0]) ** 2 + (ya - yb) ** 2 + (p[1] - q[1]) ** 2)
                                 for p, q in zip(a, b)))
    n = max(1, math.ceil(run[-1] / step - 1e-6))
    keep = [st for st in stations if st["y"] < y0 - 1e-6 or st["y"] > y1 + 1e-6]
    new, k = [], 0
    for m in range(n + 1):
        target = run[-1] * m / n
        while k < samples - 1 and run[k + 1] < target:
            k += 1
        f = (target - run[k]) / max(1e-12, run[k + 1] - run[k])
        p = bd.params_at(ys[k] + (ys[k + 1] - ys[k]) * min(1.0, max(0.0, f)))
        new.append({key: p[key] for key in stations[0]})
    return sorted(keep + new, key=lambda st: st["y"])


def lean_throat(mb, y, x, z, length, weights, rise=0.0, sides=8):
    """studkit.shark.throat's ridged tunnel (the same rings, parts and weights) on `sides` sides instead of 12:
    it is only ever seen down an open mouth."""
    rings = [(0.00, 1.00, 0.03, 1.00, "mouth"), (0.16, 0.86, 0.14, 0.75, "tongue"),
             (0.32, 0.86, 0.18, 0.55, "mouth"), (0.52, 0.66, 0.17, 0.35, "tongue"),
             (0.72, 0.62, 0.15, 0.18, "mouth"), (1.00, 0.36, 0.09, 0.0, None)]
    n = sides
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
            mb.face(q, part, outward=geo.sub(axis, mid))
    mb.face(rows[-1], "bag", outward=(0.0, -1.0, 0.0))


def lean_mouth(sh, mb, throat_sides=8, upper=(0.13, 0.18), lower=(0.13, 0.20), bite="overbite", count=None,
               lower_count=None, shrink=0.35, upper_style=None, lower_style=None, seed=1, lower_rows=1):
    """Shark.build_mouth (both rows of teeth, then the throat) on a Shark or Serpent `sh`, with the throat on
    throat_sides sides (lean_throat). Returns the index of the first tooth face, for drop_tooth_roots."""
    top, jaw = sh.lips()

    def floor(y):
        p = sh.body.params_at(max(y, sh.front))
        return p["zc"] - p["h"] + 0.04

    first = len(mb.faces)
    SH.teeth(mb, top, jaw, sh.body.surface_x, sh.jaw_x, upper=upper, lower=lower, bite=bite, count=count,
             lower_count=lower_count, shrink=shrink, upper_style=upper_style, lower_style=lower_style,
             floor=floor, seed=seed, weight_fn=sh.mouth_mix, lower_rows=lower_rows)
    yb = sh.corner - 0.03
    x, z = sh.cut(yb)[1] * 0.95 * sh.jaw_taper(yb), sh.mouth_z(yb)
    st = sh.body.params_at(sh.corner)

    def weights(p, share, floor):
        w = W.chain(p[1], SH.SPINE, sh.joints, blend=0.22)
        roof = sh.jaw_mix(w, p, split=False)
        return sh.corner_mix(W.mix((roof, 1.0 - floor), (w, floor * (1.0 - share)), ({"Jaw": 1.0}, floor * share)), p)

    lean_throat(mb, yb, x, z, 0.5 * (sh.corner - sh.front), weights, rise=0.25 * (st["zc"] - z), sides=throat_sides)
    return first
