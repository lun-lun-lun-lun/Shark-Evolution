"""Vector helpers, MeshBuilder and mesh primitives.

Units are studs (1 Blender unit = 1 stud). Models face -Y with +Z up, so the
model's left side is +X. Every face carries a part name, which the UV packer and
the painter use to pick its colour and stamps.
"""
import math


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def mul(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def length(a):
    return math.sqrt(dot(a, a))


def norm(a):
    n = length(a)
    return mul(a, 1.0 / n) if n > 1e-12 else (0.0, 0.0, 0.0)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def mirror_x(p):
    return (-p[0], p[1], p[2])


def centroid(pts):
    n = float(len(pts))
    return (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n, sum(p[2] for p in pts) / n)


def newell(pts):
    """Unit normal of a (possibly non-planar) polygon, following its winding."""
    nx = ny = nz = 0.0
    for i in range(len(pts)):
        a = pts[i]
        b = pts[(i + 1) % len(pts)]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    return norm((nx, ny, nz))


def polygon_area(pts):
    n = newell(pts)
    total = (0.0, 0.0, 0.0)
    for i in range(len(pts)):
        total = add(total, cross(pts[i], pts[(i + 1) % len(pts)]))
    return abs(dot(total, n)) * 0.5


class MeshBuilder:
    """Collects vertices (with bone weights), faces (with parts) and explicit stamps."""

    def __init__(self):
        self.verts = []
        self.weights = []
        self.faces = []
        self.parts = []
        self.meta = []
        self.stamps = []

    def vert(self, co, weights):
        self.verts.append((float(co[0]), float(co[1]), float(co[2])))
        self.weights.append(dict(weights))
        return len(self.verts) - 1

    def face(self, idx, part, inside=None, outward=None, **meta):
        """Add a face. Give `inside` (a point inside the closed piece) or
        `outward` (a direction) and the winding is flipped to face outward."""
        idx = list(idx)
        pts = [self.verts[i] for i in idx]
        n = newell(pts)
        if inside is not None:
            if dot(n, sub(centroid(pts), inside)) < 0:
                idx.reverse()
        elif outward is not None:
            if dot(n, outward) < 0:
                idx.reverse()
        self.faces.append(tuple(idx))
        self.parts.append(part)
        self.meta.append(meta)
        return len(self.faces) - 1

    def stamp(self, kind, at, normal, **params):
        """Place a stamp at a surface point. `normal` picks the face it lands on."""
        self.stamps.append(dict(kind=kind, at=tuple(at), normal=norm(normal), **params))


def _const(weights):
    return weights if callable(weights) else (lambda p, *_: weights)


def flipped_edges(mb):
    """Edges where faces are wound against their neighbours: run two more times one
    way than the other. Two faces that share an edge run it opposite ways, and a
    two-sided sheet runs it twice each way; an edge both faces run the same way
    marks one face turned inside out. Roblox draws only a face's front, so that
    face is a hole in the game, though every review render draws both sides."""
    runs = {}
    for f in mb.faces:
        for a, b in zip(f, f[1:] + f[:1]):
            runs[(a, b)] = runs.get((a, b), 0) + 1
    return sorted((a, b) for (a, b), n in runs.items() if (a, b) < (b, a) or (b, a) not in runs
                  if abs(n - runs.get((b, a), 0)) >= 2)


def unify_winding(mb, faces, outward_fn):
    """Wind a connected set of faces (indices into mb.faces) all one way, as a
    closed surface needs: a breadth-first walk turns each face to run its shared
    edges against its neighbour's. The whole set then faces the way most of its
    faces' outward_fn(face_index, points) -> direction says. For pieces built face
    by face whose own outward guesses fail at a fold (a lip rolling into a mouth)."""
    faces = list(faces)
    owner = {}
    for fi in faces:
        f = mb.faces[fi]
        for a, b in zip(f, f[1:] + f[:1]):
            owner.setdefault(frozenset((a, b)), []).append(fi)
    done = set()
    for seed in faces:
        if seed in done:
            continue
        done.add(seed)
        queue = [seed]
        piece = [seed]
        while queue:
            fi = queue.pop()
            f = mb.faces[fi]
            for a, b in zip(f, f[1:] + f[:1]):
                for gi in owner[frozenset((a, b))]:
                    if gi in done:
                        continue
                    g = mb.faces[gi]
                    if any((x, y) == (a, b) for x, y in zip(g, g[1:] + g[:1])):
                        mb.faces[gi] = tuple(reversed(g))  # runs the edge the same way: turn it
                    done.add(gi)
                    queue.append(gi)
                    piece.append(gi)
        votes = 0.0
        for fi in piece:
            pts = [mb.verts[k] for k in mb.faces[fi]]
            votes += 1.0 if dot(newell(pts), outward_fn(fi, pts)) > 0 else -1.0
        if votes < 0:
            for fi in piece:
                mb.faces[fi] = tuple(reversed(mb.faces[fi]))


def loft(mb, rings, weight_fn, part_fn, caps=(True, True), name="loft", consistent=True):
    """Join rings (lists of points, same count, consistent order) with quads.

    weight_fn(point, ring_index) -> {bone: weight}
    part_fn(ring_index, edge_index, quad_points) -> part name, or None to skip.
    Caps call part_fn with edge_index -1 (ring_index 0 for the front cap,
    len(rings) - 1 for the back cap).

    Every face and cap is wound one way, the way most bands face away from a
    point on the axis between their two rings. Until 2026-10-31 each face was
    wound by its own test, so where rings fold back (a jellyfish's bell, a
    hooked fin's tip, a hull's flare) those faces turned inside out: holes in
    Roblox, which draws one side. A loft whose faces all passed that test is
    built exactly as before. consistent=False brings the old test back.
    """
    rows = [[mb.vert(p, weight_fn(p, i)) for p in ring] for i, ring in enumerate(rings)]
    cents = [centroid(r) for r in rings]
    count = len(rings[0])
    flip = None
    if consistent:
        # Vote: does each band's own winding face away from its axis point?
        votes = 0
        for i in range(len(rings) - 1):
            inside = lerp(cents[i], cents[i + 1], 0.5)
            for j in range(count):
                q = [rings[i][j], rings[i][(j + 1) % count], rings[i + 1][(j + 1) % count], rings[i + 1][j]]
                d = dot(newell(q), sub(centroid(q), inside))
                votes += 1 if d > 1e-12 else -1 if d < -1e-12 else 0
        flip = votes < 0
    for i in range(len(rings) - 1):
        inside = lerp(cents[i], cents[i + 1], 0.5)
        for j in range(count):
            q = [rows[i][j], rows[i][(j + 1) % count], rows[i + 1][(j + 1) % count], rows[i + 1][j]]
            part = part_fn(i, j, [mb.verts[k] for k in q])
            if part:
                if flip is None:
                    mb.face(q, part, inside=inside, loft=name, ring=i, edge=j)
                else:
                    mb.face(q[::-1] if flip else q, part, loft=name, ring=i, edge=j)
    # A cap runs round its ring against the band beside it, so the two agree.
    if caps[0] and len(rings) > 1:
        part = part_fn(0, -1, rings[0])
        if part:
            if flip is None:
                mb.face(rows[0], part, inside=cents[1], loft=name, ring=0, edge=-1)
            else:
                mb.face(rows[0] if flip else rows[0][::-1], part, loft=name, ring=0, edge=-1)
    if caps[1] and len(rings) > 1:
        part = part_fn(len(rings) - 1, -1, rings[-1])
        if part:
            if flip is None:
                mb.face(rows[-1], part, inside=cents[-2], loft=name, ring=len(rings) - 1, edge=-1)
            else:
                mb.face(rows[-1][::-1] if flip else rows[-1], part, loft=name, ring=len(rings) - 1, edge=-1)
    return rows


def _refine_fin(stations, tile, edges=False):
    """Extra chord stations along the span, so no span gap is longer than `tile`
    (along the leading and trailing edges too when `edges`: on a swept or
    hooked fin they run longer than its middle)."""
    out = [stations[0]]
    for a, b in zip(stations, stations[1:]):
        gap = length(sub(lerp(b["le"], b["te"], 0.5), lerp(a["le"], a["te"], 0.5)))
        if edges:
            gap = max(gap, length(sub(b["le"], a["le"])), length(sub(b["te"], a["te"])))
        n = max(1, math.ceil(gap / tile - 1e-6))
        for k in range(1, n + 1):
            t = k / n
            out.append(dict(le=lerp(a["le"], b["le"], t), te=lerp(a["te"], b["te"], t),
                            t=a["t"] + (b["t"] - a["t"]) * t, s=a["s"] + (b["s"] - a["s"]) * t))
    return out


def fin(mb, stations, weight_fn, parts=("fin", "fin_tip"), tip_s=0.7, hint=(0.0, 0.0, 1.0),
        section="slab", root_cap=False, tip_cap=True, name="fin", tile=None, cut_edges=False, root_part=None):
    """A fin lofted through chord stations from root to tip.

    stations: [{"le": point, "te": point, "t": thickness, "s": span 0..1}, ...]
    weight_fn(point, s) -> {bone: weight}
    Segments starting at s >= tip_s use parts[1] (the darker tip).
    hint: rough direction of the fin's upper side, used to orient its thickness.
    section: "slab" (flat plate with bevelled edges) or "diamond" (sharp shard).
    tile:   for a big model with shared stud tiles, the tile size in studs: the
            fin gets extra stations along its span and its broad faces are cut
            along the chord, so its plates come out about tile-sized.
    cut_edges: with tile, cut the slab's bevelled leading and trailing strips
            along the chord too, and space the span stations by the longest
            edge. On the scaled-up sharks (2026-10-31) those strips ran several
            tiles long and stretched one tile's studs up to 1.9 times.
    root_part: the part for the root cap, when it shouldn't be the fin's own. A
            cap is an island of its own in the colour map; list this part in
            PALETTE_PARTS and it's a flat swatch instead (style.md, "What looks
            wrong": an oval with one stud in its middle, 2026-11-06).
    """
    if tile:
        stations = _refine_fin(stations, tile, edges=cut_edges)
    rings = []
    k = len(stations)
    for i, st in enumerate(stations):
        le, te, t = st["le"], st["te"], st["t"]
        mid = lerp(le, te, 0.5)
        if i < k - 1:
            span = sub(lerp(stations[i + 1]["le"], stations[i + 1]["te"], 0.5), mid)
        else:
            span = sub(mid, lerp(stations[i - 1]["le"], stations[i - 1]["te"], 0.5))
        nrm = norm(cross(sub(te, le), span))
        if dot(nrm, hint) < 0:
            nrm = mul(nrm, -1.0)
        if section == "slab":
            a = lerp(le, te, 0.22)
            b = lerp(le, te, 0.70)
            ring = [le, add(a, mul(nrm, t * 0.5)), add(b, mul(nrm, t * 0.42)), te,
                    sub(b, mul(nrm, t * 0.42)), sub(a, mul(nrm, t * 0.5))]
        else:
            m = lerp(le, te, 0.38)
            ring = [le, add(m, mul(nrm, t * 0.5)), te, sub(m, mul(nrm, t * 0.5))]
        rings.append(ring)
    if tile and section == "slab":
        # Cut both broad faces along the chord into tile-sized strips.
        m = max(1, max(math.ceil(length(sub(r[2], r[1])) / tile - 1e-6) for r in rings))
        lead = trail = 1
        if cut_edges:  # and the bevelled strips at the leading and trailing edges
            lead = max(1, max(math.ceil(length(sub(r[1], r[0])) / tile - 1e-6) for r in rings))
            trail = max(1, max(math.ceil(length(sub(r[3], r[2])) / tile - 1e-6) for r in rings))
        if m > 1 or lead > 1 or trail > 1:
            def cut(p, q, n):
                return [lerp(p, q, i / n) for i in range(1, n)]
            rings = [[r[0]] + cut(r[0], r[1], lead) + [r[1]] + cut(r[1], r[2], m) + [r[2]] + cut(r[2], r[3], trail)
                     + [r[3]] + cut(r[3], r[4], trail) + [r[4]] + cut(r[4], r[5], m) + [r[5]] + cut(r[5], r[0], lead)
                     for r in rings]

    def part_fn(i, j, _pts):
        if root_part and j == -1 and i == 0:
            return root_part
        s = stations[i]["s"]
        return parts[1] if s >= tip_s - 1e-6 else parts[0]

    return loft(mb, rings, lambda p, i: weight_fn(p, stations[i]["s"]), part_fn,
                caps=(root_cap, tip_cap), name=name)


def limb(mb, joints, radii, weights, part, twist=(0.0, 0.0, 1.0), overlap=0.0, name="limb"):
    """A jointed limb, such as a crab's leg or a claw's arm: one square-section
    segment between each pair of joints, tapering by `radii` (one per joint,
    half the square's side). `weights` is a dict or fn(point, segment). The
    square's sides line up with `twist` where they can. Each segment runs
    `overlap` studs past both of its joints, so a bend shows no gap (pieces may
    intersect: players see silhouette, not topology). Returns the segments as
    (start, end) points."""
    w = weights if callable(weights) else (lambda p, i: weights)
    segs = []
    for i in range(len(joints) - 1):
        d = norm(sub(joints[i + 1], joints[i]))
        a, b = sub(joints[i], mul(d, overlap)), add(joints[i + 1], mul(d, overlap))
        t = twist if abs(dot(twist, d)) < 0.95 else (1.0, 0.0, 0.0)
        u = norm(sub(t, mul(d, dot(t, d))))
        v = cross(d, u)
        ends = []
        for c, r in ((a, radii[i]), (b, radii[i + 1])):
            ends.append([add(c, add(mul(u, x * r), mul(v, y * r))) for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))])
        inside = lerp(a, b, 0.5)
        idx = [[mb.vert(p, w(p, i)) for p in ring] for ring in ends]
        for k in range(4):
            mb.face([idx[0][k], idx[0][(k + 1) % 4], idx[1][(k + 1) % 4], idx[1][k]], part, inside=inside,
                    prism=name)
        mb.face(idx[0], part, inside=inside, prism=name)
        mb.face(idx[1], part, inside=inside, prism=name)
        segs.append((a, b))
    return segs


def prism(mb, base, offset, weights, part, part_top=None, part_bottom=None, name="prism"):
    """Extrude the planar polygon `base` by vector `offset` into a closed prism."""
    w = _const(weights)
    n = len(base)
    bottom = [mb.vert(p, w(p)) for p in base]
    top = [mb.vert(add(p, offset), w(add(p, offset))) for p in base]
    inside = add(centroid(base), mul(offset, 0.5))
    for i in range(n):
        mb.face([bottom[i], bottom[(i + 1) % n], top[(i + 1) % n], top[i]], part, inside=inside, prism=name)
    mb.face(bottom, part_bottom or part, inside=inside, prism=name)
    mb.face(top, part_top or part, inside=inside, prism=name)
    return bottom, top


def rounded_rect(center, u, v, half_w, half_h, chamfer):
    """An octagon that reads as a rounded rectangle: rounded_square, stretched."""
    w, h = half_w, half_h
    c = min(chamfer, w * 0.9, h * 0.9)
    pts2 = [(w - c, h), (w, h - c), (w, -(h - c)), (w - c, -h),
            (-(w - c), -h), (-w, -(h - c)), (-w, h - c), (-(w - c), h)]
    return [add(center, add(mul(u, x), mul(v, y))) for x, y in pts2]


def rounded_square(center, u, v, half, chamfer):
    """An octagon that reads as a rounded square, in the plane spanned by u and v."""
    h, c = half, min(chamfer, half * 0.9)
    pts2 = [(h - c, h), (h, h - c), (h, -(h - c)), (h - c, -h),
            (-(h - c), -h), (-h, -(h - c)), (-h, h - c), (-(h - c), h)]
    return [add(center, add(mul(u, x), mul(v, y))) for x, y in pts2]


def rounded_half(center, u, v, half, chamfer, upper=True, overlap=0.0, half_w=None):
    """The top (or bottom) half of rounded_square (rounded_rect when half_w,
    the half width, is given): an eyelid that closes exactly over that half of
    an eye, crossing the middle by `overlap`."""
    h, c = half, min(chamfer, half * 0.9)
    w = h if half_w is None else half_w
    c = min(c, w * 0.9)
    s = 1.0 if upper else -1.0
    pts2 = [(-w, -overlap * s), (w, -overlap * s), (w, s * (h - c)), (w - c, s * h),
            (-(w - c), s * h), (-w, s * (h - c))]
    if not upper:
        pts2.reverse()
    return [add(center, add(mul(u, x), mul(v, y))) for x, y in pts2]


def box(mb, center, axes, half, weights, part, name="box"):
    """A box with unit axes (u, v, w) and half sizes (hu, hv, hw)."""
    u, v, w = axes
    hu, hv, hw = half
    c0 = sub(center, mul(w, hw))
    base = [add(c0, add(mul(u, x * hu), mul(v, y * hv))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return prism(mb, base, mul(w, 2 * hw), weights, part, name=name)


EYE_PARTS = ("eye_white", "eye_iris", "eye_pupil", "eye_hi")


def eye_front(base_depth=0.08, layer=0.006, parts=EYE_PARTS):
    """How far geo.eye's outermost surface stands in front of its centre: the
    same number as the `front` it returns, for placing bones before the eye
    is built."""
    plates = sum(1 for p in parts[:3] if p)
    return base_depth + (plates - 1) * layer + (layer if parts[3] else 0.0)


def eye(mb, center, out, up, size, weights, parts=EYE_PARTS,
        iris=0.68, pupil=0.40, look=(0.0, 0.0), highlights=((0.24, 0.26, 0.14),),
        base_depth=0.08, layer=0.006, chamfer=0.42, moving_weights=None, pupil_aspect=1.0,
        aspect=1.0, slant=0.0, rim=None, ring=None):
    """A stud-style eye built from stacked plates, outermost last.

    The plates are thin (`layer`) on purpose. A closed lid has to sit in
    front of the whole stack, so a deep stack makes a shut eye bulge out of
    the head and the lid's edge stand well proud of the white, which reads as
    a thick lid (user, 2026-10-30).

    center: where the eye plate starts (embed it a little in the head)
    out:    unit direction the eye faces; up: unit direction of the eye's "up"
    size:   half-size of the outer plate, studs
    parts:  (white, iris, pupil, highlight); use None to skip a layer, e.g.
            (None, None, "eye_pupil", "eye_hi") for a solid dark eye
    iris, pupil: half-sizes as fractions of `size`
    look:   (x, y) resting gaze offset of iris and pupil, as a fraction of
            `size`; x is along up x out (the eye's side), y along up
    highlights: (x, y, half-size) per catchlight, as fractions of `size`.
            One small catchlight is the default: more reads as "sparkly".
    moving_weights: weights for the iris, pupil and catchlight, so an eye bone
            can turn them to look around while the white stays on the head
    pupil_aspect: the pupil's width over its height; well under 1 is a cat's
            slit, for ambush hunters; over 1 a goat's bar
    aspect: the white's width over its height (size is its half height): wide
            and narrow, or tall and round
    slant:  degrees the whole eye turns in its own plane, counter-clockwise
            seen from the front (Shark.eye_slant turns it per side)
    rim:    (fraction, part): a plate round the white, wider by that share of
            size each way, behind it: a dark socket, or a glow
    ring:   (fraction, part): a plate on the iris, that share of the iris's
            size, under the pupil: a two-tone iris

    Returns the eye's frame: dict(u, v, o, front, aspect), where front is the
    distance from `center` along `out` to the outermost layer (lids go in front
    of it), and u and v are turned by `slant`.
    """
    o = norm(out)
    v = norm(sub(up, mul(o, dot(up, o))))
    u = cross(v, o)
    if slant:
        a = math.radians(slant)
        u, v = add(mul(u, math.cos(a)), mul(v, math.sin(a))), sub(mul(v, math.cos(a)), mul(u, math.sin(a)))
    mw = moving_weights or weights
    if rim:
        # A thin plate one layer behind the white's face: an outline from the
        # front and a thin edge from the side. As deep as the white, its walls
        # showed as a wide band wherever the eye stands out of the head.
        frac, part = rim
        back = add(center, mul(o, base_depth - 2.0 * layer))
        base = rounded_rect(back, u, v, size * (aspect + frac), size * (1.0 + frac), size * (1.0 + frac) * chamfer)
        prism(mb, base, mul(o, layer), weights, part, name="eye")
    depth = base_depth
    stack = [(parts[0], 1.0, (0.0, 0.0), weights), (parts[1], iris, look, mw)]
    if ring:
        stack.append((ring[1], iris * ring[0], look, mw))
    stack.append((parts[2], pupil, look, mw))
    for part, frac, (lx, ly), w in stack:
        if not part:
            continue
        c = add(center, add(mul(u, lx * size), mul(v, ly * size)))
        if part == parts[2] and pupil_aspect != 1.0:
            base = rounded_rect(c, u, v, size * frac * pupil_aspect, size * frac, size * frac * pupil_aspect * chamfer)
        elif part == parts[0] and aspect != 1.0:
            base = rounded_rect(c, u, v, size * aspect, size, size * chamfer)
        else:
            base = rounded_square(c, u, v, size * frac, size * frac * chamfer)
        prism(mb, base, mul(o, depth), w, part, name="eye")
        depth += layer
    if parts[3]:
        # One layer proud of the pupil, its back sunk half a layer into it.
        for hx, hy, hs in highlights:
            c = add(center, add(mul(u, (look[0] + hx) * size), mul(v, (look[1] + hy) * size)))
            c = add(c, mul(o, depth - layer * 0.75))
            box(mb, c, (u, v, o), (hs * size, hs * size, layer * 0.75), mw, parts[3], name="eye")
    return dict(u=u, v=v, o=o, front=depth if parts[3] else depth - layer, aspect=aspect)


def eyelid(mb, center, frame, size, weights, upper=True, park=0.42, back=0.06, plate=0.008, overlap=0.04,
           chamfer=0.42, parts=("lid", "lash"), lift_extra=0.0):
    """A thin eyelid that wraps its half of the eye: a thin plate on the eye's
    front plus thin walls down the eye's sides, back into the head. Closed, it
    reads as skin over that half of the eye. Its closing edge is only `plate`
    thick, because eyelids are thin (user, 2026-10-30), and the walls stop it
    looking like a plate floating in front of the eye. Keep the eye's stack
    shallow too (geo.eye `layer`): the plate sits in front of all of it.

    center, frame: the eye's base centre and the dict geo.eye returns
    park:   the lid waits this far straight behind its closed spot, hidden in
            the head; closing it is a move of `park` along the eye's facing
            direction (Roblox bones can move, not scale)
    overlap: how far a closed lid crosses the middle, as a fraction of size,
            so upper and lower meet without a gap

    The lower lid is a touch wider and further out than the upper, so closed
    lids never share a face (no z-fighting). A dark lash line marks the closing
    edge. Returns the parked midpoint of the closing edge (a good bone head).
    """
    u, v, o, front = frame["u"], frame["v"], frame["o"], frame["front"]
    aspect = frame.get("aspect", 1.0)  # a wide or narrow eye (geo.eye aspect) gets lids its width
    grow = 1.0 if upper else 1.015
    h = 1.04 * size * grow
    hw = h * aspect if aspect != 1.0 else None
    lift = (0.002 if upper else 0.005) + lift_extra  # lift_extra clears resting lids drawn in front of the eye
    base = add(center, mul(o, -park))
    # The plate: the half outline, thin, just in front of the eye.
    plate_back = add(base, mul(o, front + lift))
    outline = rounded_half(plate_back, u, v, h, h * chamfer, upper=upper, overlap=overlap * size, half_w=hw)
    prism(mb, outline, mul(o, plate), weights, parts[0], name="lid")
    # The walls: single faces along every outline edge except the closing
    # edge, from inside the head up to the plate.
    deep = add(base, mul(o, -back))
    outline_deep = rounded_half(deep, u, v, h, h * chamfer, upper=upper, overlap=overlap * size, half_w=hw)
    mid = add(plate_back, mul(o, -0.5 * (front + lift + back)))
    w = _const(weights)
    n = len(outline)
    closing = 0 if upper else n - 2  # rounded_half lists the lower lid reversed
    for i in range(n):
        if i == closing:
            continue
        j = (i + 1) % n
        quad = [outline_deep[i], outline_deep[j], outline[j], outline[i]]
        mb.face([mb.vert(p, w(p)) for p in quad], parts[0], inside=mid, prism="lid")
    s = 1.0 if upper else -1.0
    lash = add(plate_back, add(mul(o, plate + 0.002), mul(v, s * 0.03 * size)))
    box(mb, lash, (u, v, o), ((hw or h) * 0.95, 0.07 * size, 0.003), weights, parts[1], name="lid")
    return add(center, mul(o, front - park))


def tooth(mb, root, along, down, out, width, height, depth, weights, parts=("tooth", "tooth_side"), tip=0.0):
    """A wedge tooth: base centred on `root`, its end `height` along `down`.
    tip > 0 gives it a flat, square end that wide (as a fraction of width):
    a blunt tooth for friendly faces. tip = 0 is a sharp point."""
    a, d, o = norm(along), norm(down), norm(out)
    w = _const(weights)
    base_l = sub(root, mul(a, width * 0.5))
    base_r = add(root, mul(a, width * 0.5))
    end = add(root, mul(d, height))
    if tip > 0:
        outline = [base_l, base_r, add(end, mul(a, width * tip * 0.5)), sub(end, mul(a, width * tip * 0.5))]
    else:
        outline = [base_l, base_r, end]
    front = [add(p, mul(o, depth * 0.5)) for p in outline]
    back = [add(p, mul(o, -depth * 0.35)) for p in outline]
    fi = [mb.vert(p, w(p)) for p in front]
    bi = [mb.vert(p, w(p)) for p in back]
    inside = add(root, mul(d, height / 3.0))
    mb.face(fi, parts[0], inside=inside, prism="tooth")
    mb.face(bi, parts[1], inside=inside, prism="tooth")
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mb.face([fi[i], fi[j], bi[j], bi[i]], parts[1], inside=inside, prism="tooth")


def scale_mesh(mb, s, stamp_keys=("length", "width")):
    """Scale everything built so far by s about the origin: the vertices, and
    each explicit stamp's position and its `stamp_keys` sizes (a gill slit's
    length and width). For a recipe drawn at one size and built at another,
    such as a bigger tier's shark drawn on the lemon shark's template. Field
    studs keep their size, since STAMPS paints them in studs on the final mesh.
    Scale the recipe's BONES, pose moves, focus points and cameras to match."""
    mb.verts = [(x * s, y * s, z * s) for x, y, z in mb.verts]
    for st in mb.stamps:
        st["at"] = tuple(c * s for c in st["at"])
        for k in stamp_keys:
            if k in st:
                st[k] = st[k] * s
