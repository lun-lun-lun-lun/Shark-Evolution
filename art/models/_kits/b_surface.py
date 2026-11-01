"""Shared parts for helper B's group: surface people's gear and small craft.

Used by art/models/surfer, diver, spear-diver, shark-cage and fishing-boat. Plain Python on studkit's geo
(no bpy), like a recipe, so estimate.py, stretch.py and lineup.py run it too. A recipe imports it with

    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
    import b_surface as kit

What's here (2026-10-31, overnight build; candidates for studkit):
    basis, ring          axes round a direction, and an n-gon in a plane
    lathe                a body of revolution along any axis (tanks, floats, drums, masts, lens ports)
    torus                a ring of n segments with an m-sided section (life rings, tyres, a mask's rim)
    tube, helix          an m-sided tube along a polyline, framed so it doesn't twist (hoses, cables, a
                         coiled leash); helix gives a coil's points
    panel, cut_box       flat panels and boxes cut into pieces no longer than `tile`, so a tiled part's
                         plates don't stretch its studs and a long face still fits the map
    figure               studkit.standin.figure's stand-in avatar with each body part on a bone of its own
    figure_frames        (Torso, Head, arms, legs), so gear worn on a limb moves with it, plus the world
    figure_bones         frame of every body part to place that gear on, and the matching BONES
    limb_point, limb_dir a point or a direction given in a body part's own frame, in the world
    box_in, annulus      a box in a body part's frame; a flat ring between two rings of points
    streak               a thin flat strip along a surface: a cartoon glint across many plates

Axes as in every recipe: the front faces -Y, +Z is up, the left side is +X, 1 unit = 1 stud.
"""
import math

from studkit import geo, standin


def _w(weights):
    """weights as fn(point, index): a dict is the same for every point."""
    return weights if callable(weights) else (lambda p, *_: weights)


# ---------------------------------------------------------------- frames and rings

def basis(w, hint=(0.0, 0.0, 1.0)):
    """Right-handed unit axes (u, v, w), w along the given direction and v as near `hint` as it can be."""
    w = geo.norm(w)
    h = hint if abs(geo.dot(geo.norm(hint), w)) < 0.97 else ((1.0, 0.0, 0.0) if abs(w[0]) < 0.9 else (0.0, 1.0, 0.0))
    u = geo.norm(geo.cross(h, w))
    v = geo.cross(w, u)
    return u, v, w


def ring(c, u, v, rx, ry=None, n=8, phase=None):
    """n points round c in the plane of u and v. The default phase (half a step) gives an 8-gon flat sides
    along u and v, so a tank or a float sits on a flat facet."""
    ry = rx if ry is None else ry
    ph = math.pi / n if phase is None else phase
    return [geo.add(c, geo.add(geo.mul(u, rx * math.cos(ph + 2.0 * math.pi * k / n)),
                               geo.mul(v, ry * math.sin(ph + 2.0 * math.pi * k / n)))) for k in range(n)]


# ---------------------------------------------------------------- solids

def lathe(mb, a, b, profile, weights, part_fn, n=8, hint=(0.0, 0.0, 1.0), phase=None, caps=(True, True),
          name="lathe"):
    """A body of revolution along a -> b. profile: [(t, r)], a ring at a + t (b - a) of radius r, or of
    radii (rx, ry) for an oval (rx along u, ry along v of basis(b - a, hint)). part_fn(i, j) names the face
    between rings i and i + 1 at edge j, and each cap with j = -1 (i = 0 front, last ring back); None skips
    it. weights: a dict, or fn(point, ring index). Returns the rings' vertex indices."""
    axis = geo.sub(b, a)
    u, v, _w_axis = basis(axis, hint)
    rings = []
    for t, r in profile:
        rx, ry = r if isinstance(r, tuple) else (r, r)
        rings.append(ring(geo.add(a, geo.mul(axis, t)), u, v, rx, ry, n, phase))
    return geo.loft(mb, rings, _w(weights), lambda i, j, pts: part_fn(i, j), caps=caps, name=name)


def torus(mb, c, axis, R, r, weights, part_fn, n=12, m=4, hint=(0.0, 0.0, 1.0), phase=0.0, r_phase=None,
          rz=None, name="torus"):
    """A ring round `axis` through c: n segments at radius R, each an m-sided section of radius r (rz: the
    section's half-depth along the axis, for a flat life ring or a fat tyre). part_fn(i, j): segment i,
    section edge j."""
    u, v, w = basis(axis, hint)
    rings = []
    for k in range(n + 1):
        a = phase + 2.0 * math.pi * k / n
        d = geo.add(geo.mul(u, math.cos(a)), geo.mul(v, math.sin(a)))
        rings.append(ring(geo.add(c, geo.mul(d, R)), d, w, r, r if rz is None else rz, m, r_phase))
    return geo.loft(mb, rings, _w(weights), lambda i, j, pts: part_fn(i % n, j), caps=(False, False), name=name)


def tube(mb, pts, r, weights, part, m=4, caps=(True, True), hint=(0.0, 0.0, 1.0), radii=None, phase=None,
         name="tube"):
    """An m-sided tube along the polyline pts, its section carried along by parallel transport so it never
    twists (a hose, a cable, a coiled leash). part: a name, or fn(i, j) for the face after point i. weights:
    a dict, or fn(point, point index). radii: one per point instead of r."""
    rings = []
    prev = None
    for i, p in enumerate(pts):
        if i == 0:
            t = geo.norm(geo.sub(pts[1], pts[0]))
        elif i == len(pts) - 1:
            t = geo.norm(geo.sub(pts[-1], pts[-2]))
        else:
            t = geo.norm(geo.add(geo.norm(geo.sub(pts[i + 1], p)), geo.norm(geo.sub(p, pts[i - 1]))))
        if prev is None:
            u, v, _ = basis(t, hint)
        else:
            u = geo.norm(geo.sub(prev, geo.mul(t, geo.dot(prev, t))))
            v = geo.cross(t, u)
        prev = u
        rr = radii[i] if radii else r
        rings.append(ring(p, u, v, rr, rr, m, phase))
    pf = part if callable(part) else (lambda i, j: part)
    return geo.loft(mb, rings, _w(weights), lambda i, j, q: pf(i, j), caps=caps, name=name)


def helix(a, b, r, turns, per_turn=8, hint=(0.0, 0.0, 1.0), lead=0.0, tail=0.0):
    """Points of a coil from a to b: `turns` turns of radius r, `per_turn` points a turn, with straight
    leads `lead` and `tail` long at the ends (shares of the length) so a coiled cord ends in a plug."""
    axis = geo.sub(b, a)
    u, v, _ = basis(axis, hint)
    n = max(2, int(round(turns * per_turn)))
    pts = [a]
    for k in range(n + 1):
        f = k / n
        s = lead + (1.0 - lead - tail) * f
        ang = 2.0 * math.pi * turns * f
        rr = r * math.sin(math.pi * min(1.0, f * 6.0, (1.0 - f) * 6.0) * 0.5)  # ease in and out of the coil
        pts.append(geo.add(geo.add(a, geo.mul(axis, s)),
                           geo.add(geo.mul(u, rr * math.cos(ang)), geo.mul(v, rr * math.sin(ang)))))
    pts.append(b)
    return pts


def panel(mb, o, eu, ev, nu, nv, weights, part_fn, outward, name="panel"):
    """A flat panel from corner o along the full edges eu and ev, cut into nu x nv quads. part_fn(i, j) names
    each piece (None skips it); `outward` is the side it faces."""
    w = _w(weights)
    grid = [[None] * (nv + 1) for _ in range(nu + 1)]
    for i in range(nu + 1):
        for j in range(nv + 1):
            p = geo.add(o, geo.add(geo.mul(eu, i / nu), geo.mul(ev, j / nv)))
            grid[i][j] = mb.vert(p, w(p, 0))
    for i in range(nu):
        for j in range(nv):
            part = part_fn(i, j)
            if part:
                mb.face([grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]], part, outward=outward,
                        prism=name)


def quad_grid(mb, p00, p10, p11, p01, nu, nv, weights, part_fn, outward, name="panel"):
    """A flat four-cornered panel (a trapezoid, a raked wall) cut bilinearly into nu x nv quads, corner p00 to
    p10 along u and p00 to p01 along v. part_fn(i, j) names each piece (None skips it)."""
    w = _w(weights)
    grid = [[None] * (nv + 1) for _ in range(nu + 1)]
    for i in range(nu + 1):
        a, b = geo.lerp(p00, p10, i / nu), geo.lerp(p01, p11, i / nu)
        for j in range(nv + 1):
            p = geo.lerp(a, b, j / nv)
            grid[i][j] = mb.vert(p, w(p, 0))
    for i in range(nu):
        for j in range(nv):
            part = part_fn(i, j)
            if part:
                mb.face([grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]], part, outward=outward,
                        prism=name)


def tiled_quad(mb, p00, p10, p11, p01, tile, weights, part, outward, name="panel"):
    """quad_grid cut so no piece is longer than `tile` along either edge pair."""
    nu = pieces(max(geo.length(geo.sub(p10, p00)), geo.length(geo.sub(p11, p01))), tile)
    nv = pieces(max(geo.length(geo.sub(p01, p00)), geo.length(geo.sub(p11, p10))), tile)
    pf = part if callable(part) else (lambda i, j: part)
    quad_grid(mb, p00, p10, p11, p01, nu, nv, weights, pf, outward, name=name)


def streak(mb, pts, width, weights, part, up, name="glint"):
    """A flat strip `width` wide (or one width per point, to taper it) along the polyline pts, facing `up` (a
    vector, or fn(point)): a cartoon highlight laid on a curved or many-plated surface, where a part's painted
    glint would draw a streak on every plate (chevrons on the surfboard's nose, 2026-10-31), or a rust streak
    down a tiled hull. Lift pts a little off the surface first."""
    upf = up if callable(up) else (lambda p: up)
    widths = width if isinstance(width, (list, tuple)) else [width] * len(pts)
    w = _w(weights)
    rows = []
    for i, p in enumerate(pts):
        t = geo.norm(geo.sub(pts[min(i + 1, len(pts) - 1)], pts[max(i - 1, 0)]))
        side = geo.mul(geo.norm(geo.cross(t, upf(p))), 0.5 * widths[i])
        rows.append((mb.vert(geo.add(p, side), w(p, i)), mb.vert(geo.sub(p, side), w(p, i))))
    for i in range(len(pts) - 1):
        (a, b), (c, d) = rows[i], rows[i + 1]
        mb.face([a, b, d, c], part, outward=upf(pts[i]), prism=name)


def pieces(length, tile):
    """How many pieces cut `length` into pieces no longer than `tile` (1 without a tile)."""
    return max(1, int(math.ceil(length / tile - 1e-6))) if tile else 1


FACES = ("+u", "-u", "+v", "-v", "+w", "-w")


def cut_box(mb, center, axes, half, weights, part, tile=None, faces=FACES, name="box"):
    """A box (unit axes u, v, w and half sizes) whose faces are cut into pieces no longer than `tile`.
    part: a name, or fn(face, i, j) with face one of FACES ("+w" is the top for axes x, y, z), so a box's top
    can carry studs and its sides a different part. `faces` leaves out faces nobody sees."""
    u, v, w = axes
    hu, hv, hw = half
    pf = part if callable(part) else (lambda f, i, j: part)
    spec = {
        "+u": (u, v, w, hu, hv, hw), "-u": (geo.mul(u, -1), w, v, hu, hw, hv),
        "+v": (v, w, u, hv, hw, hu), "-v": (geo.mul(v, -1), u, w, hv, hu, hw),
        "+w": (w, u, v, hw, hu, hv), "-w": (geo.mul(w, -1), v, u, hw, hv, hu),
    }
    for f in faces:
        n, a, b, hn, ha, hb = spec[f]
        o = geo.add(center, geo.add(geo.mul(n, hn), geo.add(geo.mul(a, -ha), geo.mul(b, -hb))))
        panel(mb, o, geo.mul(a, 2 * ha), geo.mul(b, 2 * hb), pieces(2 * ha, tile), pieces(2 * hb, tile),
              weights, (lambda i, j, f=f: pf(f, i, j)), n, name=name)


def box_in(mb, frame, c, half, weights, part, faces=FACES, tile=None):
    """A box in a body part's own frame (from figure_frames): centre c and half sizes along its u, v and w."""
    cut_box(mb, limb_point(frame, c), (frame["u"], frame["v"], frame["w"]), tuple(h * frame["scale"] for h in half),
            weights, part, tile=tile, faces=faces)


def annulus(mb, outer, inner, weights, part, outward, name="ring"):
    """A flat ring between two rings of points (the same count): a lens's rim, a port's bezel."""
    w = _w(weights)
    for k in range(len(outer)):
        q = [outer[k], outer[(k + 1) % len(outer)], inner[(k + 1) % len(inner)], inner[k]]
        mb.face([mb.vert(p, w(p, k)) for p in q], part, outward=outward, prism=name)


# ---------------------------------------------------------------- stand-ins with a bone per body part

PART_KEYS = ("torso", "head", "right_arm", "left_arm", "right_leg", "left_leg")
R6_BONES = dict(torso="Torso", head="Head", right_arm="RightArm", left_arm="LeftArm", right_leg="RightLeg",
                left_leg="LeftLeg")


def _pose(pose, limbs):
    p = dict(zip(("body",) + PART_KEYS[2:] + ("head",), standin.POSES[pose][:6]))
    p.update(limbs or {})
    return p, standin.POSES[pose][6]


def _boxes(pose, yaw, limbs):
    """standin.figure's boxes in the hips frame, with which body part each belongs to, its pivot and axes."""
    p, anchor = _pose(pose, limbs)
    R = standin
    body = R._mul(R._rz(yaw), R._mul(R._ry(p["body"][1]), R._rx(p["body"][0])))
    ident = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    boxes = [("torso", (0.0, 0.0, 0.0), ident, (0.0, 0.0, 1.0), (1.0, 0.5, 1.0), "torso")]

    def limb(key, pivot, pitch, roll, side, hang):
        r = R._mul(R._ry(side * roll), R._rx(-pitch))
        axes = tuple(R._apply(r, a) for a in ident)
        boxes.append((key, pivot, axes, geo.add(pivot, R._apply(r, (0.0, 0.0, -hang))), (0.5, 0.5, 1.0), key))

    limb("right_arm", (-1.5, 0.0, 1.75), p["right_arm"][0], p["right_arm"][1], 1, 0.75)
    limb("left_arm", (1.5, 0.0, 1.75), p["left_arm"][0], p["left_arm"][1], -1, 0.75)
    limb("right_leg", (-0.5, 0.0, 0.0), p["right_leg"][0], p["right_leg"][1], 1, 1.0)
    limb("left_leg", (0.5, 0.0, 0.0), p["left_leg"][0], p["left_leg"][1], -1, 1.0)
    head = R._mul(R._rz(p["head"][0]), R._rx(p["head"][1]))
    head_axes = tuple(R._apply(head, a) for a in ident)
    neck = (0.0, 0.0, 2.0)
    head_c = geo.add(neck, R._apply(head, (0.0, 0.0, 0.6)))
    boxes.append(("head", neck, head_axes, head_c, (0.6, 0.6, 0.6), "head"))
    for x in (-0.22, 0.22):
        boxes.append(("head", neck, head_axes, geo.add(head_c, R._apply(head, (x, -0.6, 0.08))),
                      (0.07, 0.03, 0.1), "face"))
    return body, anchor, boxes


def _place(at, body, anchor, boxes, scale):
    R = standin
    placed = [(R._apply(body, c), tuple(R._apply(body, a) for a in axes), half) for _k, _p, axes, c, half, _t in boxes]
    if anchor == "feet":
        lowest = min(c[2] - sum(abs(axes[k][2]) * half[k] for k in range(3)) for c, axes, half in placed)
        offset = (0.0, 0.0, lowest)
    else:
        offset = R._apply(body, R.ANCHORS[anchor])
    return lambda q: geo.add(at, geo.mul(geo.sub(R._apply(body, q), offset), scale))


def figure_frames(at, pose="stand", yaw=0.0, limbs=None, scale=1.0):
    """Where each body part of a stand-in posed like standin.figure(mb, at, pose, yaw, limbs=limbs) sits:
    {part: dict(pivot, u, v, w, centre, half)} in world space, for the parts in PART_KEYS. The pivot is the
    joint it turns about (hips for the torso, neck, shoulders, hips for the legs); u, v, w are its own axes
    (w runs up a standing body part, so an arm or leg hangs along -w; -v is the way its front faces)."""
    body, anchor, boxes = _boxes(pose, yaw, limbs)
    world = _place(at, body, anchor, boxes, scale)
    R = standin
    out = {}
    for key, pivot, axes, c, half, tag in boxes:
        if tag == "face":
            continue
        wa = [R._apply(body, a) for a in axes]
        out[key] = dict(pivot=world(pivot), u=wa[0], v=wa[1], w=wa[2], centre=world(c),
                        half=tuple(h * scale for h in half), scale=scale)
    return out


def limb_point(frame, local):
    """A point given in a body part's own frame (from its pivot, along its u, v and w) in the world."""
    s = frame["scale"]
    return geo.add(frame["pivot"], geo.add(geo.mul(frame["u"], local[0] * s),
                                           geo.add(geo.mul(frame["v"], local[1] * s), geo.mul(frame["w"], local[2] * s))))


def limb_dir(frame, local):
    """A direction given in a body part's own axes, in the world."""
    return geo.norm(geo.add(geo.mul(frame["u"], local[0]), geo.add(geo.mul(frame["v"], local[1]),
                                                                    geo.mul(frame["w"], local[2]))))


def figure(mb, at, pose="stand", yaw=0.0, limbs=None, scale=1.0, bones=None, part="standin",
           head_part="standin_head", face_part="standin_face", torso_part=None, legs_part=None):
    """standin.figure, with each body part riding its own bone: bones maps PART_KEYS to bone names (missing
    ones ride bones["torso"]), so a pose can kick the legs or lift the arms and the gear on them follows."""
    bones = dict(R6_BONES if bones is None else bones)
    body, anchor, boxes = _boxes(pose, yaw, limbs)
    world = _place(at, body, anchor, boxes, scale)
    R = standin
    parts = dict(torso=torso_part or part, head=head_part, right_arm=part, left_arm=part,
                 right_leg=legs_part or part, left_leg=legs_part or part, face=face_part)
    for key, _pivot, axes, c, half, tag in boxes:
        bone = bones.get(key, bones.get("torso", "Root"))
        geo.box(mb, world(c), tuple(R._apply(body, a) for a in axes), tuple(h * scale for h in half),
                {bone: 1.0}, parts[tag], name="standin")


def figure_bones(frames, bones=None, parent="Root"):
    """BONES entries for a figure's body parts: Torso from the hips up, Head from the neck up, and each arm
    and leg from its joint down the limb; the limbs and head are children of Torso, Torso of `parent`."""
    bones = dict(R6_BONES if bones is None else bones)
    out = []
    for key in PART_KEYS:
        if key not in bones or key not in frames:
            continue
        f = frames[key]
        length = {"torso": 2.0, "head": 1.2}.get(key, -2.0) * f["scale"]
        out.append(dict(name=bones[key], head=f["pivot"], tail=geo.add(f["pivot"], geo.mul(f["w"], length)),
                        parent=parent if key == "torso" else bones["torso"]))
    return out
