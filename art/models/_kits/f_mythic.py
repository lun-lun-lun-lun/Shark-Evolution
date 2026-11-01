"""Shared code for build helper F's group (2026-10-31): leviathan, cthulhu, mermaid and siren.

Primitives studkit doesn't have yet, kept here until the coordinator folds the good ones in (the
lessons file describes each):

- Serpent: studkit.shark.Shark with a spine chain as long as you like (the leviathan's), so a long
  body bends in an S instead of across 5 bones.
- shield(): a keeled, shingled shield plate laid on the skin: the leviathan's fortress of scutes.
- ring_point(): a point and normal on a lofted body at an angle round its cross-section.
- frames(), tube(): a loft along a 3D path (rotation-minimising frames), with tile refinement, for
  tails, limbs, tentacles and hair.
- FaceRig: eyes with whites, blink lids, resting lids and brows on bones for a head that isn't a
  shark's (studkit.shark builds those from a Body), with the same pose helpers (look, lids, brows,
  wide) and an EXPRESSIONS sheet.
- serrate(): the megalodon's serrated trailing edge, for spined fins.

Axes as in every recipe: the front faces -Y, +Z is up, the model's left side is +X.
"""
import math

from studkit import body, geo
from studkit import shark as SK
from studkit import weights as W

UP = (0.0, 0.0, 1.0)
FWD = (0.0, -1.0, 0.0)


def far_camera(clip_end=40000.0, clip_start=0.5):
    """Let the review renders see a giant. studkit.render's camera keeps Blender's default clip distance
    of 1,000 units, so any camera further than that from part of an 800-stud model (the pose sheet's, a
    top view) rendered nothing. This wraps studkit.render.place_camera, for this build only, to push the
    clip out; outside Blender (estimate.py) it does nothing. A studkit gap: render.setup should set
    clip_end from the model's size."""
    try:
        import bpy
        from studkit import render
    except ImportError:
        return
    if getattr(render.place_camera, "_far", False):
        return
    orig = render.place_camera

    def place(distance, height, target=(0.0, 0.0, 0.0)):
        orig(distance, height, target)
        cam = bpy.context.scene.camera
        cam.data.clip_end = clip_end
        cam.data.clip_start = clip_start

    place._far = True
    render.place_camera = place


# ---------------------------------------------------------------- serpents

class Serpent(SK.Shark):
    """A Shark whose spine runs on through more bones: chain is the bone names front to back, starting
    with "Head" and "Chest" (the jaws take their share of those two), and chain_joints the y of each
    boundary between them (one fewer). The base class keeps its own 6 joints for the head's machinery
    (the jaw, the throat and the colour line), so give `joints` the first 6 of the same boundaries."""

    def __init__(self, *args, chain=None, chain_joints=None, chain_blend=0.22, **kw):
        super().__init__(*args, **kw)
        self.chain = chain
        self.chain_joints = chain_joints
        self.chain_blend = chain_blend

    def spine_weights(self, p):
        return W.chain(p[1], self.chain, self.chain_joints, blend=self.chain_blend)

    def weights(self, p, *_):
        return self.corner_mix(self.jaw_mix(self.spine_weights(p), p), p)

    def bones(self, extra):
        base = super().bones([])
        k = self.scale
        old = {"Spine1", "Spine2", "Spine3", "Spine4", "Tail"}
        out = [b for b in base if b["name"] not in old]
        tail_end = self.tail_end
        ends = list(self.chain_joints) + [tail_end]
        for i, name in enumerate(self.chain):
            if name in ("Head", "Chest"):
                continue
            a, b = ends[i - 1], ends[i]
            parent = "Root" if i == 2 else self.chain[i - 1]
            out.append(dict(name=name, head=(0, a * k, self._z(a) * k), tail=(0, b * k, self._z(b) * k),
                            parent=parent))
        return out + [dict(e, head=geo.mul(e["head"], k), tail=geo.mul(e["tail"], k)) for e in extra]

    def swing_chain(self, total, toward_left=True, names=None, shares=None):
        """A side-to-side swing spread along the chain behind the chest, more toward the tail."""
        names = names or [n for n in self.chain if n not in ("Head", "Chest")]
        shares = shares or [0.4 + 0.6 * i / max(1, len(names) - 1) for i in range(len(names))]
        tot = sum(shares)
        sign = -1.0 if toward_left else 1.0
        return {n: (0.0, 0.0, sign * total * s / tot) for n, s in zip(names, shares)}

    def s_wave(self, amp, phase=0.0, axis=2, names=None):
        """A serpent's S: each bone behind the chest turns by amp * sin(phase + i * 90 degrees) about the
        armature's Z (axis=2, a swim from side to side) or X (axis=0, humps up and down)."""
        names = names or [n for n in self.chain if n not in ("Head", "Chest")]
        out = {}
        for i, n in enumerate(names):
            a = amp * math.sin(math.radians(phase) + i * math.pi / 2.0)
            r = [0.0, 0.0, 0.0]
            r[axis] = a
            out[n] = tuple(r)
        return out


def _ray_hit(half, zc, dx, dz):
    """Where a ray from (0, zc) along (dx, dz) leaves a half profile: (x, z, segment) or None. The half is
    closed onto the centre line at both ends first: its faces across the top and bottom centre lines start
    at x = 0, not at the half's first point."""
    half = [(0.0, half[0][1])] + list(half) + [(0.0, half[-1][1])]
    for (x1, z1), (x2, z2) in zip(half, half[1:]):
        ex, ez = x2 - x1, z2 - z1
        det = -ex * dz + dx * ez
        if abs(det) < 1e-12:
            continue
        qx, qz = 0.0 - x1, zc - z1
        t = (-qx * dz + dx * qz) / det
        r = (ex * qz - ez * qx) / det
        if -1e-9 <= t <= 1.0 + 1e-9 and r > 0:
            return x1 + t * ex, z1 + t * ez, (x1, z1, x2, z2)
    return None


def ring_point(bd, y, theta, side=1, inset=0.0):
    """The point on a lofted body (studkit.body.Body) at y where a ray from the section's middle, theta
    degrees from straight up toward the given side, meets the skin, and its outward normal there (taking
    the body's taper along y into account, as surface_frame does), set `inset` into the skin."""
    a = math.radians(theta)
    dx, dz = math.sin(a), math.cos(a)

    def hit(yy):
        st = bd.params_at(yy)
        h = _ray_hit(bd.half_fn(st), st["zc"], dx, dz)
        if h is None:
            half = bd.half_fn(st)
            return half[0][0], half[0][1], (half[0][0], half[0][1], half[1][0], half[1][1]), st["zc"]
        return h[0], h[1], h[2], st["zc"]

    px, pz, (x1, z1, x2, z2), zc = hit(y)
    e = 0.02
    fx, fz, _s, _z = hit(y + e)
    bx, bz, _s, _z = hit(y - e)
    along = geo.norm((fx - bx, 2 * e, fz - bz))
    around = (x2 - x1, 0.0, z2 - z1)
    n = geo.norm(geo.cross(around, along))
    if geo.dot(n, (px, 0.0, pz - zc)) < 0:
        n = geo.mul(n, -1.0)
    p = (px * side, y, pz)
    n = (n[0] * side, n[1], n[2])
    return geo.sub(p, geo.mul(n, inset)), n


# ---------------------------------------------------------------- shields

def shield(mb, c, n, back, length, width, thick, keel, weights, part="scute", side_part="scute_side",
           pieces=1, sink=0.35):
    """A keeled shield plate on the skin, shingled like a roof tile. c is the skin point under its
    middle, n the skin's outward normal there, `back` the direction toward the tail. Its outline is a
    shield pointing back: a flat front edge, widest a little ahead of the middle, a point at the back.
    Its top rises from the front edge, sunk `sink` of `thick` into the skin, to the back point standing
    `thick` proud, so it overlaps the next plate's front; a keel runs down its middle `keel` above its
    rim. Walls run from the top's edge down into the skin all round. `pieces` cuts each half of the top
    across its length, so a long plate shows stud tiles without stretching them."""
    n = geo.norm(n)
    b = geo.norm(geo.sub(back, geo.mul(n, geo.dot(back, n))))
    s = geo.cross(n, b)
    L, Wd = length * 0.5, width * 0.5
    rim = [(-L, 0.70 * Wd), (-0.15 * L, Wd), (0.45 * L, 0.62 * Wd), (L, 0.0)]  # (along, across), front to back

    def rim_x(a):
        for (a1, x1), (a2, x2) in zip(rim, rim[1:]):
            if a <= a2 + 1e-12:
                t = (a - a1) / max(1e-12, a2 - a1)
                return x1 + (x2 - x1) * t
        return 0.0

    def height(a, on_keel):
        t = (a + L) / (2.0 * L)
        return thick * (-sink + (1.0 + sink) * t) + (keel * (1.0 - 0.35 * t) if on_keel else 0.0)

    def pt(a, x, h):
        return geo.add(c, geo.add(geo.add(geo.mul(b, a), geo.mul(s, x)), geo.mul(n, h)))

    cuts = [-L + 2.0 * L * k / pieces for k in range(pieces + 1)]
    for sg in (1, -1):
        for a0, a1 in zip(cuts, cuts[1:]):
            poly = [pt(a0, 0.0, height(a0, True)), pt(a0, sg * rim_x(a0), height(a0, False))]
            poly += [pt(a, sg * x, height(a, False)) for a, x in rim if a0 + 1e-9 < a < a1 - 1e-9]
            if rim_x(a1) > 1e-9:
                poly.append(pt(a1, sg * rim_x(a1), height(a1, False)))
            poly.append(pt(a1, 0.0, height(a1, True)))
            mb.face([mb.vert(p, weights) for p in poly], part, outward=n)
    outline = [(-L, 0.0)] + rim + [(a, -x) for a, x in reversed(rim[:-1])]
    mid = geo.add(c, geo.mul(n, -0.2 * thick))
    deep = -(sink + 0.4) * thick
    for (a1, x1), (a2, x2) in zip(outline, outline[1:] + outline[:1]):
        k1, k2 = abs(x1) < 1e-9, abs(x2) < 1e-9
        quad = [pt(a1, x1, height(a1, k1)), pt(a2, x2, height(a2, k2)), pt(a2, x2, deep), pt(a1, x1, deep)]
        mb.face([mb.vert(p, weights) for p in quad], side_part, inside=mid)


# ---------------------------------------------------------------- tubes

def frames(path, up=UP):
    """Rotation-minimising frames along a polyline: (tangent, side, up) per point. side = tangent x up,
    so a path running toward +Y with up +Z has side +X, the model's left, as a body's rings do."""
    n = len(path)
    out = []
    u = None
    for i in range(n):
        a, b = path[max(0, i - 1)], path[min(n - 1, i + 1)]
        t = geo.norm(geo.sub(b, a))
        if u is None:
            u = up
        u = geo.sub(u, geo.mul(t, geo.dot(u, t)))
        if geo.length(u) < 1e-6:
            u = geo.sub((1.0, 0.0, 0.0), geo.mul(t, t[0]))
        u = geo.norm(u)
        out.append((t, geo.norm(geo.cross(t, u)), u))
    return out


def resample(path, sizes, step):
    """The path with extra points so no gap is longer than step, sizes (tuples) interpolated, and the
    arc length share (0..1) of every point."""
    pts, szs = [path[0]], [tuple(sizes[0])]
    for i in range(len(path) - 1):
        d = math.dist(path[i], path[i + 1])
        m = max(1, math.ceil(d / step - 1e-6)) if step else 1
        for k in range(1, m + 1):
            t = k / m
            pts.append(geo.lerp(path[i], path[i + 1], t))
            szs.append(tuple(a + (b - a) * t for a, b in zip(sizes[i], sizes[i + 1])))
    run = [0.0]
    for a, b in zip(pts, pts[1:]):
        run.append(run[-1] + math.dist(a, b))
    total = run[-1] or 1.0
    return pts, szs, [r / total for r in run]


def octa(w, h):
    """A chamfered square section's +X half, top to bottom (4 points, an 8-sided ring): limbs, hair."""
    return [(0.42 * w, h), (w, 0.42 * h), (w, -0.42 * h), (0.42 * w, -h)]


def square(w, h):
    """A plain square section's half (2 points, a 4-sided ring): bricks and strands."""
    return [(w, h), (w, -h)]


def round12(w, h):
    """A rounder section (6 points a half, a 12-sided ring): tails, torsos, heads."""
    return [(0.26 * w, h), (0.72 * w, 0.86 * h), (w, 0.40 * h), (w, -0.40 * h), (0.72 * w, -0.86 * h),
            (0.26 * w, -h)]


def tube(mb, path, sizes, weight_fn, part_fn, half_fn=octa, up=UP, caps=(True, True), name="tube", tile=None,
         frames_override=None):
    """A loft along a 3D path: sizes[i] = (half width along the frame's side, half height along its up)
    at path[i]; half_fn(w, h) gives the section's +X half from top to bottom (octa, round12, square, or
    body.round_profile). weight_fn(point, s) with s the arc length share (0 at the start, 1 at the end);
    part_fn(kind, k, s, i, j) names each face: kind "top", "bottom", "side" (k the half's segment) or
    "cap" (i 0 for the start's cap). With `tile`, the path gets extra rings and the section extra cuts so
    plates come out about tile-sized (stud tiles). Returns the rings' points."""
    # with frames_override the path is used as given (the frames must match it point for point)
    pts, szs, ss = resample(path, sizes, None if frames_override else tile)
    fr = frames_override or frames(pts, up)
    halves = [half_fn(w, h) for w, h in szs]
    counts, caps_cut = None, (0, 0)
    if tile:
        segs = len(halves[0]) - 1
        counts = [1] * segs
        for half in halves:
            for k in range(segs):
                counts[k] = max(counts[k], math.ceil(math.hypot(half[k + 1][0] - half[k][0],
                                                                half[k + 1][1] - half[k][1]) / tile - 1e-6))
        top = max(body.centre_pieces(h[0][0], tile) for h in halves)
        bottom = max(body.centre_pieces(h[-1][0], tile) for h in halves)
        caps_cut = (top, bottom)
        seg_map = [k for k in range(segs) for _ in range(counts[k])]
        halves = [body.refine_half(h, counts, caps_cut) for h in halves]
    rings = []
    for p, (t, sd, u), half in zip(pts, fr, halves):
        ring = body.ring_from_half(half, 0.0)
        rings.append([geo.add(p, geo.add(geo.mul(sd, x), geo.mul(u, z))) for x, _y, z in ring])
    n_half = len(halves[0])

    def part(i, j, _pts):
        if j == -1:
            return part_fn("cap", -1, ss[i], i, j)
        kd, k = body.ring_edge(j, n_half, caps_cut)
        if kd == "side" and counts:
            k = seg_map[k]
        return part_fn(kd, k, ss[i], i, j)

    geo.loft(mb, rings, lambda p, i: weight_fn(p, ss[i]), part, caps=caps, name=name)
    return rings


def chain_weights(s, bones, joints, blend=0.06):
    """Weights along a chain of bones by arc length share s (0..1), joints the shares between them."""
    return W.chain(s, bones, joints, blend=blend)


# ---------------------------------------------------------------- faces

def flat_eye(mb, center, out, up, size, weights, parts=geo.EYE_PARTS, iris=0.68, pupil=0.40, look=(0.0, 0.0),
             highlights=((0.24, 0.26, 0.14),), base_depth=0.08, layer=0.006, chamfer=0.42, moving_weights=None,
             pupil_aspect=1.0, aspect=1.0, slant=0.0, rim=None, ring=None):
    """geo.eye for a small model on a tight budget: the white is a prism (its sides show where the eye
    stands out of the head), but the iris, ring, pupil and glints are single faces stacked `layer` apart,
    with no hidden walls or backs: about 50 triangles an eye instead of 150. Same arguments and the same
    frame returned, so geo.eyelid and the lids close in front of it as on geo.eye."""
    o = geo.norm(out)
    v = geo.norm(geo.sub(up, geo.mul(o, geo.dot(up, o))))
    u = geo.cross(v, o)
    if slant:
        a = math.radians(slant)
        u, v = geo.add(geo.mul(u, math.cos(a)), geo.mul(v, math.sin(a))), geo.sub(geo.mul(v, math.cos(a)),
                                                                                  geo.mul(u, math.sin(a)))
    mw = moving_weights or weights
    if rim:
        frac, part = rim
        back = geo.add(center, geo.mul(o, base_depth - 1.5 * layer))
        poly = geo.rounded_rect(back, u, v, size * (aspect + frac), size * (1.0 + frac), size * (1.0 + frac) * chamfer)
        mb.face([mb.vert(p, weights) for p in poly], part, outward=o)
    white = geo.rounded_rect(center, u, v, size * aspect, size, size * chamfer)
    geo.prism(mb, white, geo.mul(o, base_depth), weights, parts[0], name="eye")
    depth = base_depth + layer
    stack = [(parts[1], iris)]
    if ring:
        stack.append((ring[1], iris * ring[0]))
    stack.append((parts[2], pupil))
    for part, frac in stack:
        if not part:
            continue
        c = geo.add(center, geo.add(geo.mul(u, look[0] * size), geo.mul(v, look[1] * size)))
        c = geo.add(c, geo.mul(o, depth))
        if part == parts[2] and pupil_aspect != 1.0:
            poly = geo.rounded_rect(c, u, v, size * frac * pupil_aspect, size * frac, size * frac * pupil_aspect * chamfer)
        else:
            poly = geo.rounded_square(c, u, v, size * frac, size * frac * chamfer)
        mb.face([mb.vert(p, mw) for p in poly], part, outward=o)
        depth += layer
    if parts[3]:
        for hx, hy, hs in highlights:
            c = geo.add(center, geo.add(geo.mul(u, (look[0] + hx) * size), geo.mul(v, (look[1] + hy) * size)))
            c = geo.add(c, geo.mul(o, depth))
            quad = [geo.add(c, geo.add(geo.mul(u, x * hs * size), geo.mul(v, y * hs * size)))
                    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            mb.face([mb.vert(p, mw) for p in quad], parts[3], outward=o)
        depth += layer
    return dict(u=u, v=v, o=o, front=depth - layer, aspect=aspect)


def flat_lid(mb, center, frame, size, weights, upper=True, park=0.42, back=0.06, overlap=0.04, chamfer=0.42,
             parts=("lid", "lash"), lift_extra=0.0):
    """geo.eyelid on a budget: the half outline as one face just in front of the eye, walls down the
    eye's sides into the head (no wall on the closing edge, so it stays thin) and the lash as a strip
    on the face: about 16 triangles. Parked `park` behind its closed spot; close it with a move of
    `park` along the eye's facing direction."""
    u, v, o, front = frame["u"], frame["v"], frame["o"], frame["front"]
    aspect = frame.get("aspect", 1.0)
    grow = 1.0 if upper else 1.015
    h = 1.04 * size * grow
    hw = h * aspect if aspect != 1.0 else None
    lift = (0.002 if upper else 0.005) * size / 0.1 + lift_extra
    base = geo.add(center, geo.mul(o, -park))
    plate = geo.add(base, geo.mul(o, front + lift))
    outline = geo.rounded_half(plate, u, v, h, h * chamfer, upper=upper, overlap=overlap * size, half_w=hw)
    mb.face([mb.vert(p, weights) for p in outline], parts[0], outward=o)
    deep = geo.add(base, geo.mul(o, -back))
    outline_deep = geo.rounded_half(deep, u, v, h, h * chamfer, upper=upper, overlap=overlap * size, half_w=hw)
    mid = geo.add(plate, geo.mul(o, -0.5 * (front + lift + back)))
    n = len(outline)
    closing = 0 if upper else n - 2
    for i in range(n):
        if i == closing:
            continue
        j = (i + 1) % n
        quad = [outline_deep[i], outline_deep[j], outline[j], outline[i]]
        mb.face([mb.vert(p, weights) for p in quad], parts[0], inside=mid, prism="lid")
    sg = 1.0 if upper else -1.0
    w = (hw or h) * 0.95
    c = geo.add(plate, geo.add(geo.mul(o, 0.004 * size / 0.1), geo.mul(v, sg * 0.05 * size)))
    strip = [geo.add(c, geo.add(geo.mul(u, x * w), geo.mul(v, y * 0.06 * size))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    mb.face([mb.vert(p, weights) for p in strip], parts[1], outward=o)
    return geo.add(center, geo.mul(o, front - park))



class FaceRig:
    """Eyes with whites, a moving iris, blink lids, optional resting lids and a brow on bones, for a head
    that isn't built by studkit.shark. Each side's eye sits at `centre` (the +X eye; the right is
    mirrored), facing `out`, with half size `size`. The bones are the shark's names: EyeL/R, LidUpperL/R,
    LidLowerL/R, LidRestL/R, BrowL/R, all on `parent`.

    brow: dict(c=(x, y, z) of the +X brow's middle, n=skin normal there, d=direction toward the face's
    middle along it, half=(length, height, thickness), curve, end, taper, tufts) or None."""

    def __init__(self, centre, out, size, head_weights, parent="Head", up=UP, iris=0.62, pupil=0.40,
                 pupil_aspect=1.0, look=(0.0, 0.0), sparkle=1, aspect=1.0, round_=0.42, slant=0.0, rim=None,
                 ring=None, lid_park=None, lid_rest=(0.0, 0.0), lid_tilt=(0.0, 0.0), brow=None, depth=0.08,
                 layer=0.006, parts=geo.EYE_PARTS, glints=None, gaze_room=None, lid_back=0.06, cheap=False,
                 brow_segments=4, brow_cock=None):
        self.centre, self.out, self.size = centre, geo.norm(out), size
        self.head_weights = head_weights
        self.parent, self.up = parent, up
        self.iris, self.pupil, self.pupil_aspect = iris, pupil, pupil_aspect
        self.look0, self.sparkle = look, sparkle
        self.aspect, self.round, self.slant = aspect, round_, slant
        self.rim, self.ring = rim, ring
        self.lid_park = lid_park if lid_park is not None else 3.5 * size
        self.lid_rest, self.lid_tilt = lid_rest, lid_tilt
        self.brow = brow
        self.depth, self.layer, self.parts = depth, layer, parts
        self.front = geo.eye_front(depth, layer, parts)
        self.glints = glints
        self.lid_back = lid_back
        self.cheap = cheap
        self.brow_segments = brow_segments
        self.brow_cock = brow_cock  # (side 1 or -1, degrees, lift): one brow cocked higher, a trickster's
        self.gaze_max = gaze_room if gaze_room is not None else size * (min(1.0, aspect) - iris - 0.02) - 0.002

    def frame(self, s):
        c = (self.centre[0] * s, self.centre[1], self.centre[2])
        o = (self.out[0] * s, self.out[1], self.out[2])
        v = geo.norm(geo.sub(self.up, geo.mul(o, geo.dot(self.up, o))))
        u = geo.cross(v, o)
        return c, u, v, o

    def _glint_list(self, fsign):
        pts = self.glints if self.glints is not None else SK.SPARKLE[self.sparkle]
        out = []
        for x, y, hs in pts:
            gx = self.look0[0] * fsign + x * fsign
            for cover, tilt, upper in ((self.lid_rest[0], self.lid_tilt[0], True),
                                       (self.lid_rest[1], self.lid_tilt[1], False)):
                if cover <= 0:
                    continue
                m = math.tan(math.radians(tilt)) * fsign
                edge = (1.02 * (1.0 - 2.0 * cover) if upper else -1.02 * (1.0 - 2.0 * cover)) - m * gx
                if upper and self.look0[1] + y + hs + 0.03 > edge:
                    y = max(edge - hs - 0.03 - self.look0[1], -self.iris + hs)
                elif not upper and self.look0[1] + y - hs - 0.03 < edge:
                    y = min(edge + hs + 0.03 - self.look0[1], self.iris - hs)
            out.append((x * fsign, y, hs))
        return tuple(out)

    def build(self, mb, brows=True):
        rest = self.lid_rest[0] > 0 or self.lid_rest[1] > 0
        for s in (1, -1):
            L = "L" if s > 0 else "R"
            c, u, v, o = self.frame(s)
            fsign = 1.0 if geo.dot(FWD, u) >= 0 else -1.0  # +u toward the face's front
            look = (self.look0[0] * fsign, self.look0[1])
            make_eye = flat_eye if self.cheap else geo.eye
            frame = make_eye(mb, c, o, self.up, self.size, self.head_weights(c), parts=self.parts,
                            moving_weights={"Eye" + L: 1.0}, iris=self.iris, pupil=self.pupil, look=look,
                            highlights=self._glint_list(fsign), base_depth=self.depth, layer=self.layer,
                            chamfer=self.round, pupil_aspect=self.pupil_aspect, aspect=self.aspect,
                            slant=-self.slant * fsign,
                            rim=self.rim, ring=self.ring)
            for upper in (True, False):
                name = ("LidUpper" if upper else "LidLower") + L
                make_lid = flat_lid if self.cheap else geo.eyelid
                make_lid(mb, c, frame, self.size, {name: 1.0}, upper=upper, park=self.lid_park,
                         back=self.lid_back, lift_extra=0.010 * self.size / 0.1 if rest else 0.0,
                         chamfer=self.round)
            if rest:
                self._resting_lids(mb, c, frame, fsign, {"LidRest" + L: 1.0})
            if brows and self.brow:
                bc, bn, bd = self.brow_frame(s)
                br = self.brow
                SK.brow(mb, bc, bn, bd, br["half"], {"Brow" + L: 1.0}, curve=br.get("curve", 0.0),
                        end=br.get("end", 0.0), taper=br.get("taper", 1.0), tufts=br.get("tufts", 0),
                        part=br.get("part", "brow"), sink=0.0, segments=self.brow_segments)

    def _resting_lids(self, mb, base, frame, fsign, weights):
        u, v, o, front = frame["u"], frame["v"], frame["o"], frame["front"]
        h = 1.02 * self.size
        c = self.round * h
        w = h * self.aspect
        c = min(c, 0.9 * w)
        outline = [(w - c, h), (w, h - c), (w, -(h - c)), (w - c, -h), (-(w - c), -h), (-w, -(h - c)),
                   (-w, h - c), (-(w - c), h)]
        plane = geo.add(base, geo.mul(o, front + 0.001 * self.size / 0.1))

        def at(q):
            return geo.add(plane, geo.add(geo.mul(u, q[0]), geo.mul(v, q[1])))

        for cover, tilt, upper in ((self.lid_rest[0], self.lid_tilt[0], True),
                                   (self.lid_rest[1], self.lid_tilt[1], False)):
            if cover <= 0:
                continue
            m = math.tan(math.radians(tilt)) * fsign
            e = h - cover * 2.0 * h if upper else -h + cover * 2.0 * h
            sign = 1.0 if upper else -1.0
            poly, cut = SK._clip(outline, lambda q, e=e, m=m, sign=sign: sign * (q[1] - (e - m * q[0])))
            if len(poly) < 3:
                continue
            geo.prism(mb, [at(q) for q in poly], geo.mul(o, 0.06 * self.size), weights, "lid", name="lid")
            back = geo.mul(o, -(front + self.lid_back))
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
                nn = geo.cross(o, d)
                if geo.dot(nn, v) * sign < 0:
                    nn = geo.mul(nn, -1.0)
                mid = geo.add(geo.mul(geo.add(a, b), 0.5), geo.add(geo.mul(o, 0.07 * self.size),
                                                                  geo.mul(nn, 0.03 * self.size)))
                geo.box(mb, mid, (d, nn, o), (math.dist(a, b) * 0.48, 0.06 * self.size, 0.025 * self.size),
                        weights, "lash", name="lid")

    def brow_frame(self, s):
        br = self.brow
        c = (br["c"][0] * s, br["c"][1], br["c"][2])
        n = geo.norm((br["n"][0] * s, br["n"][1], br["n"][2]))
        d = geo.norm((br["d"][0] * s, br["d"][1], br["d"][2]))
        d = geo.norm(geo.sub(d, geo.mul(n, geo.dot(d, n))))
        if self.brow_cock and self.brow_cock[0] == s:
            _side, deg, lift = self.brow_cock
            c = geo.add(c, (0.0, 0.0, lift))
            up = geo.norm(geo.cross(n, d))
            if up[2] < 0:
                up = geo.mul(up, -1.0)
            a = math.radians(deg)
            d = geo.norm(geo.add(geo.mul(d, math.cos(a)), geo.mul(up, math.sin(a))))
        return c, n, d

    def bones(self):
        out = []
        for s in (1, -1):
            L = "L" if s > 0 else "R"
            c, _u, v, o = self.frame(s)
            pivot = geo.add(c, geo.mul(o, self.front - 3.5 * self.size))
            out.append(dict(name="Eye" + L, head=pivot, tail=geo.add(pivot, geo.mul(o, 2.5 * self.size)),
                            parent=self.parent))
            for upper in (True, False):
                cc = geo.add(c, geo.mul(o, self.front - self.lid_park))
                out.append(dict(name=("LidUpper" if upper else "LidLower") + L, head=cc,
                                tail=geo.add(cc, geo.mul(v, 1.5 * self.size if upper else -1.5 * self.size)),
                                parent=self.parent))
            cc = geo.add(c, geo.mul(o, self.front))
            out.append(dict(name="LidRest" + L, head=cc, tail=geo.add(cc, geo.mul(v, 1.2 * self.size)),
                            parent=self.parent))
            if self.brow:
                bc, _n, bd = self.brow_frame(s)
                out.append(dict(name="Brow" + L, head=bc, tail=geo.add(bc, geo.mul(bd, 2.0 * self.size)),
                                parent=self.parent))
        return out

    # ------------------------------------------------------------ poses

    def look(self, ahead=0.0, up=0.0):
        """Gaze as a share of the iris's room: ahead > 0 toward the face's front (or inward on a face
        that looks straight ahead: toward the nose), up > 0 up."""
        pose = {}
        ln = math.hypot(ahead, up)
        if ln > 1.0:
            ahead, up = ahead / ln, up / ln
        ahead, up = ahead - self.look0[0], up - self.look0[1]
        for s in (1, -1):
            _c, u, v, _o = self.frame(s)
            toward = 1.0 if geo.dot(FWD, u) > 0 else -1.0
            if abs(geo.dot(FWD, u)) < 0.3:  # a forward-facing face: "ahead" turns both eyes inward
                toward = 1.0 if geo.dot((-s, 0.0, 0.0), u) > 0 else -1.0
            off = geo.add(geo.mul(u, ahead * toward * self.gaze_max), geo.mul(v, up * self.gaze_max))
            pose["Eye" + ("L" if s > 0 else "R")] = {"loc": off}
        return pose

    def side_look(self, k=1.0):
        """Both eyes glance toward the model's +X side (k > 0) or -X (k < 0): a sly, sideways look."""
        pose = {}
        for s in (1, -1):
            _c, u, v, _o = self.frame(s)
            sgn = 1.0 if u[0] > 0 else -1.0
            pose["Eye" + ("L" if s > 0 else "R")] = {"loc": geo.mul(u, sgn * k * self.gaze_max)}
        return pose

    def lids(self, upper=False, lower=False, sides="LR"):
        pose = {}
        for L in sides:
            _c, _u, _v, o = self.frame(1 if L == "L" else -1)
            for closed, name in ((upper, "LidUpper"), (lower, "LidLower")):
                if closed:
                    pose[name + L] = {"loc": geo.mul(o, self.lid_park)}
        return pose

    def wide(self, sides="LR"):
        pose = {}
        for L in sides:
            _c, _u, _v, o = self.frame(1 if L == "L" else -1)
            pose["LidRest" + L] = {"loc": geo.mul(o, -(self.front + self.lid_back))}
        return pose

    def brows(self, deg, sides="LR"):
        """deg > 0 drops the inner ends into an angry V, < 0 raises them (worried, eager)."""
        pose = {}
        if not self.brow:
            return pose
        for s in (1, -1):
            L = "L" if s > 0 else "R"
            if L not in sides:
                continue
            _c, n, d = self.brow_frame(s)
            sign = -1.0 if geo.cross(n, d)[2] > 0 else 1.0
            pose["Brow" + L] = {"axes": [(n, sign * deg)]}
        return pose

    def brow_raise(self, amount, sides="LR"):
        """Brows lifted (amount > 0) or lowered along the face's up."""
        return {"Brow" + L: {"loc": (0.0, 0.0, amount)} for L in sides if self.brow}


def merge(*poses):
    """Merge pose dicts; a bone in several gets the later one's keys over the earlier's."""
    out = {}
    for p in poses:
        for k, v in p.items():
            if k in out and isinstance(out[k], dict) and isinstance(v, dict):
                out[k] = dict(out[k], **v)
            else:
                out[k] = v
    return out


# ---------------------------------------------------------------- fins

def serrate(fin, notches=((0.22, 0.34), (0.48, 0.60), (0.74, None)), depth=0.28):
    """A curved fin's trailing edge cut into backward-pointing teeth (the megalodon's _serrate): at each
    notch's first share of the span the edge runs in toward the leading edge by `depth` of the chord,
    then steps straight back out at its second."""
    def at(s):
        for a, b in zip(fin, fin[1:]):
            if s <= b["s"] + 1e-9:
                t = (s - a["s"]) / (b["s"] - a["s"])
                return dict(s=s, le=geo.lerp(a["le"], b["le"], t), te=geo.lerp(a["te"], b["te"], t),
                            t=a["t"] + (b["t"] - a["t"]) * t)
        return dict(fin[-1])

    out = [at(0.0)]
    for s_in, s_out in notches:
        st = at(s_in)
        out.append(dict(st, te=geo.lerp(st["te"], st["le"], depth)))
        if s_out is not None:
            out.append(at(s_out))
    out.append(at(1.0))
    return out


def ribs(fin, n, depth=0.3):
    """A fin's trailing edge scalloped between n rays: the edge dips in between each pair, like a
    dragon's or a lionfish's webbed fin."""
    out = []
    for k in range(n + 1):
        s = k / n
        out.append(_fin_at(fin, s))
        if k < n:
            st = _fin_at(fin, s + 0.5 / n)
            out.append(dict(st, te=geo.lerp(st["te"], st["le"], depth)))
    return out


def _fin_at(fin, s):
    for a, b in zip(fin, fin[1:]):
        if s <= b["s"] + 1e-9:
            t = (s - a["s"]) / max(1e-9, b["s"] - a["s"])
            return dict(s=s, le=geo.lerp(a["le"], b["le"], t), te=geo.lerp(a["te"], b["te"], t),
                        t=a["t"] + (b["t"] - a["t"]) * t)
    return dict(fin[-1])


# ---------------------------------------------------------------- small props

def star(mb, c, n, up, r_out, r_in, thick, weights, part, points=5, part_side=None):
    """A flat star prism (a starfish), its face toward n."""
    n = geo.norm(n)
    v = geo.norm(geo.sub(up, geo.mul(n, geo.dot(up, n))))
    u = geo.cross(v, n)
    pts = []
    for k in range(2 * points):
        a = math.pi / 2 + math.pi * k / points
        r = r_out if k % 2 == 0 else r_in
        pts.append(geo.add(c, geo.add(geo.mul(u, r * math.cos(a)), geo.mul(v, r * math.sin(a)))))
    w = weights
    bottom = [mb.vert(p, w) for p in pts]
    top = [mb.vert(geo.add(p, geo.mul(n, thick)), w) for p in pts]
    mid = geo.add(c, geo.mul(n, thick * 0.5))
    centre_t = mb.vert(geo.add(c, geo.mul(n, thick * 1.35)), w)  # a domed middle
    m = len(pts)
    for i in range(m):
        j = (i + 1) % m
        mb.face([bottom[i], bottom[j], top[j], top[i]], part_side or part, inside=mid)
        mb.face([top[i], top[j], centre_t], part, outward=n)


def gem(mb, c, r, weights, part, squash=1.0):
    """An octahedron: a pearl or a gem, 8 triangles."""
    ax = [(r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r * squash), (0, 0, -r * squash)]
    ids = [mb.vert(geo.add(c, a), weights) for a in ax]
    for a in (0, 1):
        for b in (2, 3):
            for z in (4, 5):
                mb.face([ids[a], ids[b], ids[z]], part, inside=c)


def ico(mb, c, r, weights, part):
    """A low-poly ball (an icosahedron, 20 triangles): a rounder pearl."""
    t = (1.0 + 5 ** 0.5) / 2.0
    raw = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
           (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    ids = [mb.vert(geo.add(c, geo.mul(geo.norm(p), r)), weights) for p in raw]
    tris = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
            (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10),
            (8, 6, 7), (9, 8, 1)]
    for a, b, d in tris:
        mb.face([ids[a], ids[b], ids[d]], part, inside=c)


# ---------------------------------------------------------------- heads

class HeadLoft:
    """A head as a stack of round12 rings: stations [(z, half width, half depth, centre y)] from the chin
    up, facing -Y. Queries for placing a face on it, and a builder that can split it at a mouth line into
    a cranium and a hinged jaw (the siren's)."""

    def __init__(self, stations):
        self.st = sorted(stations)

    def at(self, z):
        st = self.st
        if z <= st[0][0]:
            return st[0][1:]
        for a, b in zip(st, st[1:]):
            if a[0] <= z <= b[0]:
                t = (z - a[0]) / (b[0] - a[0])
                return tuple(a[k] + (b[k] - a[k]) * t for k in range(1, 4))
        return st[-1][1:]

    def ring(self, z, dz=None):
        """The ring at height z, 12 points from the front's +X corner round the +X side to the back and
        back round the -X side (the order body.ring_from_half gives for round12). dz(angle) lifts each
        point: angle 0 at the front, 180 at the back."""
        w, d, yc = self.at(z)
        half = round12(w, d)
        pts = [(x, yc - f, z) for x, f in half] + [(-x, yc - f, z) for x, f in reversed(half)]
        if dz:
            out = []
            for x, y, zz in pts:
                ang = math.degrees(math.atan2(abs(x), -(y - yc)))
                out.append((x, y, zz + dz(ang)))
            pts = out
        return pts

    def front(self, x, z):
        w, d, yc = self.at(z)
        pts = [(0.0, d), (0.26 * w, d), (0.72 * w, 0.86 * d), (w, 0.40 * d)]
        ax = min(abs(x), w)
        for (x1, f1), (x2, f2) in zip(pts, pts[1:]):
            if ax <= x2 + 1e-9:
                t = (ax - x1) / max(1e-9, x2 - x1)
                return yc - (f1 + (f2 - f1) * t)
        return yc - 0.40 * d

    def point(self, x, z, out=0.0):
        e = 0.01
        p = (x, self.front(x, z), z)
        dx = geo.sub((x + e, self.front(x + e, z), z), (x - e, self.front(x - e, z), z))
        dzv = geo.sub((x, self.front(x, z + e), z + e), (x, self.front(x, z - e), z - e))
        n = geo.norm(geo.cross(dx, dzv))
        if n[1] > 0:
            n = geo.mul(n, -1.0)
        return geo.add(p, geo.mul(n, out)), n


def ring_loft(mb, rings, weight_fn, part_fn, caps=(True, True), name="loft", cap_parts=(None, None)):
    """geo.loft over prepared rings, part_fn(i, j) per side face; caps named by cap_parts (or skipped)."""
    def part(i, j, _pts):
        if j == -1:
            return cap_parts[0] if i == 0 else cap_parts[1]
        return part_fn(i, j)

    return geo.loft(mb, rings, weight_fn, part, caps=caps, name=name)


def flat_tooth(mb, root, down, out, width, height, weights, part="tooth"):
    """A needle tooth as a two-sided triangle: 2 triangles. `down` points to its tip, `out` is the way
    its front faces."""
    o = geo.norm(out)
    d = geo.norm(down)
    a = geo.norm(geo.cross(d, o))
    p = [geo.sub(root, geo.mul(a, width * 0.5)), geo.add(root, geo.mul(a, width * 0.5)), geo.add(root, geo.mul(d, height))]
    ids = [mb.vert(q, weights) for q in p]
    mb.face(ids, part, outward=o)
    ids2 = [mb.vert(q, weights) for q in p]
    mb.face(ids2, part, outward=geo.mul(o, -1.0))


def sheet(mb, pts, normal, weights, part):
    """A thin two-sided polygon (webbing, a membrane, seaweed): the same face both ways."""
    a = [mb.vert(p, weights if isinstance(weights, dict) else weights(p)) for p in pts]
    mb.face(a, part, outward=normal)
    b = [mb.vert(p, weights if isinstance(weights, dict) else weights(p)) for p in pts]
    mb.face(b, part, outward=geo.mul(normal, -1.0))


def tube_point(path, sizes, half_fn, f, theta, side=1, up=UP):
    """A point on the skin of a tube() (no tile cuts needed: the same section) at arc length share f, theta
    degrees round its section from its top (the frame's up) toward its +side, and the outward normal there.
    For placing barnacles, studs and marks on limbs and torsos."""
    pts, szs, ss = resample(path, sizes, None)
    fr = frames(pts, up)
    for i in range(len(ss) - 1):
        if ss[i] <= f <= ss[i + 1] + 1e-9:
            t = (f - ss[i]) / max(1e-9, ss[i + 1] - ss[i])
            break
    else:
        i, t = len(ss) - 2, 1.0
    c = geo.lerp(pts[i], pts[i + 1], t)
    w = szs[i][0] + (szs[i + 1][0] - szs[i][0]) * t
    h = szs[i][1] + (szs[i + 1][1] - szs[i][1]) * t
    tg, sd, u = fr[i] if t < 0.5 else fr[i + 1]
    half = half_fn(w, h)
    a = math.radians(theta)
    hit = _ray_hit(half, 0.0, math.sin(a), math.cos(a))
    if hit is None:
        x, z = half[0]
        seg = (half[0][0], half[0][1], half[1][0], half[1][1])
    else:
        x, z, seg = hit
    x1, z1, x2, z2 = seg
    nx, nz = (z2 - z1), -(x2 - x1)
    if nx * x + nz * z < 0:
        nx, nz = -nx, -nz
    p = geo.add(c, geo.add(geo.mul(sd, x * side), geo.mul(u, z)))
    n = geo.norm(geo.add(geo.mul(sd, nx * side), geo.mul(u, nz)))
    return p, n
