"""Shared geometry for helper D's group (2026-10-31): the helicopter, fighter jet, airliner, aircraft carrier and
cruise ship. Plain Python on studkit's geo and body (no bpy), so estimate.py and lineup.py run it too.

A recipe imports it with:

    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
    import d_air_ships as kit

Weights are a dict or fn(point). A part is a name or, where noted, a function that picks one per face.
Studs keep one size, so big flat faces are cut into plates no bigger than the stud tile (`tile`): a plate
bigger than its tile stretches the tile's studs (style.md, "Scale").

    basis(d)                        two unit vectors square to d
    face(mb, pts, w, part, outward) one flat polygon
    grid_quad(...)                  a flat quad cut into nu x nv plates
    tbox(...)                       a box with each face cut into tile-sized plates, any face left out
    lathe(...)                      a solid of revolution along any axis: fuselages, engines, funnels, missiles
    ellipsoid(...)                  a faceted egg, or part of one: domes, canopies, lifeboats
    sweep(...)                      a tube along a polyline: skids, cables, a waterslide
    tiled_loft(...)                 a body.refine loft along Y, its parts picked by (kind, segment, station, points)
    slab_loft(...)                  a lopsided deck slab along Y (an angled flight deck), its top cut into plates
    cap_grid(...)                   a mirrored half profile's end cap cut into strips of plates
    streak(...)                     a glint as geometry: a thin parallelogram just off a face
    blade(...)                      a tapered flat blade (rotors, fan blades)
"""
import math

from studkit import body, geo


def _w(weights):
    return weights if callable(weights) else (lambda p, *_: weights)


def _p(part):
    return part if callable(part) else (lambda *_: part)


def basis(d, up=(0.0, 0.0, 1.0)):
    """Unit vectors (u, v) square to d: u as close to `up` as it can be, v = d x u."""
    d = geo.norm(d)
    t = up if abs(geo.dot(geo.norm(up), d)) < 0.95 else (1.0, 0.0, 0.0)
    u = geo.norm(geo.sub(t, geo.mul(d, geo.dot(t, d))))
    return u, geo.cross(d, u)


def face(mb, pts, weights, part, outward, name="face"):
    w = _w(weights)
    return mb.face([mb.vert(p, w(p)) for p in pts], part, outward=outward, prism=name)


def grid_quad(mb, p00, p10, p11, p01, nu, nv, weights, part, outward, name="plate"):
    """A flat quad from p00 (u=0, v=0) round to p01, cut into nu x nv plates. part(i, j) or a name."""
    w, pf = _w(weights), _p(part)
    nu, nv = max(1, int(nu)), max(1, int(nv))
    grid = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            a = geo.lerp(p00, p10, i / nu)
            b = geo.lerp(p01, p11, i / nu)
            p = geo.lerp(a, b, j / nv)
            row.append(mb.vert(p, w(p)))
        grid.append(row)
    for j in range(nv):
        for i in range(nu):
            part_ij = pf(i, j)
            if part_ij:
                mb.face([grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]], part_ij, outward=outward,
                        prism=name)


def pieces(length, tile):
    return max(1, int(math.ceil(length / tile - 1e-6))) if tile else 1


FACES = ("+x", "-x", "+y", "-y", "+z", "-z")


def tbox(mb, c, half, weights, part, tile=None, axes=((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)),
         skip=(), name="box"):
    """A box (centre c, half sizes along `axes`) whose six faces are each cut into plates no bigger than
    `tile`. part(face, i, j) or a name; face is one of FACES, in the box's own axes. `skip` leaves faces out
    (a block standing on a deck needs no bottom)."""
    pf = _p(part)
    u, v, n = (geo.norm(a) for a in axes)
    hu, hv, hn = half
    sides = {
        "+x": (u, v, n, hu, hv, hn), "-x": (geo.mul(u, -1), v, geo.mul(n, -1), hu, hv, hn),
        "+y": (v, n, u, hv, hn, hu), "-y": (geo.mul(v, -1), n, geo.mul(u, -1), hv, hn, hu),
        "+z": (n, u, v, hn, hu, hv), "-z": (geo.mul(n, -1), u, geo.mul(v, -1), hn, hu, hv),
    }
    for key in FACES:
        if key in skip:
            continue
        d, a, b, hd, ha, hb = sides[key]
        o = geo.add(c, geo.mul(d, hd))
        p00 = geo.add(o, geo.add(geo.mul(a, -ha), geo.mul(b, -hb)))
        p10 = geo.add(o, geo.add(geo.mul(a, ha), geo.mul(b, -hb)))
        p11 = geo.add(o, geo.add(geo.mul(a, ha), geo.mul(b, hb)))
        p01 = geo.add(o, geo.add(geo.mul(a, -ha), geo.mul(b, hb)))
        grid_quad(mb, p00, p10, p11, p01, pieces(2 * ha, tile), pieces(2 * hb, tile), weights,
                  (lambda i, j, key=key: pf(key, i, j)), d, name=name)


def ring_pts(c, u, v, ru, rv, sides, phase=0.5):
    return [geo.add(c, geo.add(geo.mul(u, ru * math.cos(2 * math.pi * (k + phase) / sides)),
                               geo.mul(v, rv * math.sin(2 * math.pi * (k + phase) / sides)))) for k in range(sides)]


def lathe(mb, start, axis, profile, sides, weights, part, up=(0.0, 0.0, 1.0), phase=0.5, squash=1.0,
          caps=(True, True), name="lathe"):
    """Rings round `axis` from `start`: profile = [(s, r), ...] (s along the axis, r the radius; squash
    scales the radius along `up`, for an oval). part(i, j, pts) or a name; caps use j = -1, and a cap given
    as a string in `caps` takes that part. Returns the rings."""
    ax = geo.norm(axis)
    u, v = basis(ax, up)
    rings = [ring_pts(geo.add(start, geo.mul(ax, s)), v, u, r, r * squash, sides, phase) for s, r in profile]
    pf = _p(part)
    cap_parts = [c if isinstance(c, str) else None for c in caps]

    def part_fn(i, j, pts):
        if j == -1:
            return cap_parts[0 if i == 0 else 1] or pf(i, j, pts)
        return pf(i, j, pts)

    geo.loft(mb, rings, lambda p, i: _w(weights)(p), part_fn, caps=tuple(bool(c) for c in caps), name=name)
    return rings


def ellipsoid(mb, c, radii, weights, part, sides=8, rings=5, axes=((1.0, 0.0, 0.0), (0.0, 1.0, 0.0),
              (0.0, 0.0, 1.0)), top=0.0, bottom=180.0, caps=(True, True), name="egg"):
    """A faceted egg round c with radii (rx, ry, rz) along `axes`, its rings at latitudes from `top` to
    `bottom` degrees from the +axes[2] pole (top=0, bottom=90 is a dome on its base). part(i, j, pts) or a
    name; ring 0 is the topmost."""
    ex, ey, ez = (geo.norm(a) for a in axes)
    rx, ry, rz = radii
    # A pole gets a small cap half a step from it; any other end ring sits exactly on its latitude.
    lead, tail = (0.5 if top <= 0.0 else 0.0), (0.5 if bottom >= 180.0 else 0.0)
    step = (bottom - top) / (rings - 1 + lead + tail)
    lats = [top + (lead + k) * step for k in range(rings)]
    pts = []
    for lat in lats:
        a = math.radians(lat)
        zc = rz * math.cos(a)
        s = math.sin(a)
        pts.append([geo.add(c, geo.add(geo.mul(ez, zc), geo.add(geo.mul(ex, rx * s * math.cos(2 * math.pi * (k + 0.5) / sides)),
                                                                geo.mul(ey, ry * s * math.sin(2 * math.pi * (k + 0.5) / sides)))))
                    for k in range(sides)])
    geo.loft(mb, pts, lambda p, i: _w(weights)(p), _p(part), caps=caps, name=name)
    return pts


def sweep(mb, path, radius, sides, weights, part, caps=(True, True), up=(0.0, 0.0, 1.0), phase=0.5, name="tube"):
    """A tube along a polyline, its rings square to the path and carried along it without twisting.
    radius: a number or one per point. part(i, j, pts) or a name. Returns the rings."""
    rs = radius if isinstance(radius, (list, tuple)) else [radius] * len(path)
    rings = []
    u = None
    for k, p in enumerate(path):
        if k == 0:
            d = geo.sub(path[1], path[0])
        elif k == len(path) - 1:
            d = geo.sub(path[-1], path[-2])
        else:
            d = geo.add(geo.norm(geo.sub(path[k + 1], path[k])), geo.norm(geo.sub(path[k], path[k - 1])))
        d = geo.norm(d)
        if u is None:
            u, _ = basis(d, up)
        else:
            u = geo.norm(geo.sub(u, geo.mul(d, geo.dot(u, d))))
        v = geo.cross(d, u)
        rings.append(ring_pts(p, u, v, rs[k], rs[k], sides, phase))
    geo.loft(mb, rings, lambda q, i: _w(weights)(q), _p(part), caps=caps, name=name)
    return rings


def _interp(a, b, t):
    return {key: a[key] + (b[key] - a[key]) * t if isinstance(a.get(key), (int, float))
            and isinstance(b.get(key), (int, float)) else b.get(key, a.get(key)) for key in b}


def refine_deep(stations, half_fn, tile):
    """body.refine, plus stations wherever the section changes so fast between two stations that a plate
    there would run longer than `tile` (a cockpit's back wall rising from the floor to the roof): body.refine
    only spaces stations by their gap along Y. Returns (stations, counts, seg_map) as body.refine does."""
    sts, counts, _ = body.refine(stations, half_fn, tile)
    out = [sts[0]]
    for a, b in zip(sts, sts[1:]):
        ra, rb = body.refine_half(half_fn(a), counts), body.refine_half(half_fn(b), counts)
        gap = max(math.sqrt((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (a["y"] - b["y"]) ** 2) for p, q in zip(ra, rb))
        n = pieces(gap, tile)
        out += [_interp(a, b, k / n) for k in range(1, n + 1)]
    segs = len(half_fn(out[0])) - 1
    counts = [1] * segs
    for st in out:
        half = half_fn(st)
        for k in range(segs):
            counts[k] = max(counts[k], pieces(math.hypot(half[k + 1][0] - half[k][0], half[k + 1][1] - half[k][1]),
                                              tile))
    return out, counts, [k for k in range(segs) for _ in range(counts[k])]


def tiled_loft(mb, stations, half_fn, tile, weights, part_fn, caps=(True, True), name="hull", cut_caps=True,
               warp=None):
    """A loft along Y through stations ({y, ...} dicts) with half profiles from half_fn(station): the +X
    half from the top centre line down to the bottom one, as body.ledge_profile gives. With `tile`, stations
    and segments are refined so plates come out about tile-sized (refine_deep, body.refine_caps).

    part_fn(kind, seg, station, pts) names each face: kind is "top", "bottom", "side" or "cap" (seg 0 front,
    1 back); seg is the side face's segment in the original half profile. warp(point, station) -> point moves
    ring points after they're made (a raked bow: the keel's point pulled back from the deck's). Returns
    (stations, rings)."""
    if tile:
        sts, counts, seg_map = refine_deep(stations, half_fn, tile)
        cc = body.refine_caps(sts, half_fn, tile) if cut_caps else (0, 0)
    else:
        sts = stations
        counts = [1] * (len(half_fn(stations[0])) - 1)
        seg_map = list(range(len(counts)))
        cc = (0, 0)
    rings = [body.ring_from_half(body.refine_half(half_fn(s), counts, cc), s["y"]) for s in sts]
    if warp:
        rings = [[warp(p, s) for p in ring] for ring, s in zip(rings, sts)]
    n_half = len(rings[0]) // 2

    def pf(i, j, pts):
        if j == -1:
            return part_fn("cap", 0 if i == 0 else 1, sts[i], pts)
        kind, k = body.ring_edge(j, n_half, cc)
        return part_fn(kind, seg_map[k] if kind == "side" else -1, sts[i], pts)

    geo.loft(mb, rings, lambda p, i: _w(weights)(p), pf, caps=caps, name=name)
    return sts, rings


def cap_grid(mb, ring, tile, weights, part, outward, name="cap"):
    """The flat end cap of a tiled_loft ring (a mirrored half profile, all at one y), cut into horizontal
    strips between the half's points and each strip into plates no wider than `tile`, so a big transom keeps
    its studs at size. part(i, j) or a name: i across, j down."""
    n = len(ring) // 2
    right = ring[:n]
    pf = _p(part)
    for j in range(n - 1):
        a, b = right[j], right[j + 1]
        if abs(a[2] - b[2]) < 1e-6:
            continue  # a cut on the top or bottom line: no height
        m = pieces(2.0 * max(abs(a[0]), abs(b[0])), tile)
        for i in range(m):
            t0, t1 = -1.0 + 2.0 * i / m, -1.0 + 2.0 * (i + 1) / m
            q = [(a[0] * t0, a[1], a[2]), (a[0] * t1, a[1], a[2]), (b[0] * t1, b[1], b[2]), (b[0] * t0, b[1], b[2])]
            pi = pf(i, j)
            if pi:
                face(mb, q, weights, pi, outward, name=name)


def slab_loft(mb, stations, tile, weights, part_fn, thick=None, name="deck"):
    """A lopsided flat slab along Y, such as a flight deck with its angled landing strip: stations
    {y, x0 (the -X edge), x1 (the +X edge), z (the top), t (thickness)} front to back. The top is cut into
    plates no bigger than `tile`, the edges and underside into strips; stations are spaced by the edges' real
    length, so a rounded end's curved walls aren't stretched, and an edge taller than the tile is cut too.
    part_fn(kind, i, j, pts): kind is "top", "bottom", "edge" or "end"; i counts across from -X (for an edge,
    1 is the +X side and 0 the -X side), j along Y."""
    sts = [stations[0]]
    for a, b in zip(stations, stations[1:]):
        dy = b["y"] - a["y"]
        gap = max(dy, math.hypot(dy, b["x0"] - a["x0"]), math.hypot(dy, b["x1"] - a["x1"]))
        k = pieces(gap, tile)
        for s in range(1, k + 1):
            t = s / k
            sts.append({key: a[key] + (b[key] - a[key]) * t for key in ("y", "x0", "x1", "z", "t")})
    m = max(pieces(st["x1"] - st["x0"], tile) for st in sts)
    e = max(pieces(st["t"], tile) for st in sts)
    rings = []
    for st in sts:
        top = [(st["x0"] + (st["x1"] - st["x0"]) * i / m, st["y"], st["z"]) for i in range(m + 1)]
        down = [(st["x1"], st["y"], st["z"] - st["t"] * k / e) for k in range(1, e)]
        bot = [(p[0], p[1], st["z"] - st["t"]) for p in reversed(top)]
        up = [(st["x0"], st["y"], st["z"] - st["t"] * k / e) for k in range(e - 1, 0, -1)]
        rings.append(top + down + bot + up)

    def pf(i, j, pts):
        if j == -1:
            return part_fn("end", 0 if i == 0 else 1, i, pts)
        if j < m:
            return part_fn("top", j, i, pts)
        if j < m + e:
            return part_fn("edge", 1, i, pts)
        if j < 2 * m + e:
            return part_fn("bottom", 2 * m + e - 1 - j, i, pts)
        return part_fn("edge", 0, i, pts)

    geo.loft(mb, rings, lambda p, i: _w(weights)(p), pf, caps=(True, True), name=name)
    return sts


def streak(mb, c, u, v, length, width, weights, part, lean=0.35, lift=0.02, name="glint"):
    """A cartoon glint as geometry: a thin parallelogram centred on c in the face spanned by u (along the
    streak) and v, `lift` off it along u x v. For windows too many or too small for painted glints."""
    n = geo.norm(geo.cross(u, v))
    c = geo.add(c, geo.mul(n, lift))
    hl, hw = length * 0.5, width * 0.5
    sh = geo.mul(v, hw)
    pts = [geo.add(c, geo.add(geo.mul(u, -hl + lean * hw), geo.mul(sh, -1))),
           geo.add(c, geo.add(geo.mul(u, -hl - lean * hw), sh)),
           geo.add(c, geo.add(geo.mul(u, hl - lean * hw), sh)),
           geo.add(c, geo.add(geo.mul(u, hl + lean * hw), geo.mul(sh, -1)))]
    face(mb, pts, weights, part, n, name=name)


def _area2(poly):
    return 0.5 * sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                     for i in range(len(poly)))


def clip(poly, window):
    """The part of convex polygon `poly` inside convex polygon `window` (2D, either winding):
    Sutherland-Hodgman."""
    if _area2(window) < 0:
        window = window[::-1]
    out = list(poly)
    for i in range(len(window)):
        a, b = window[i], window[(i + 1) % len(window)]
        side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])  # noqa: E731
        inp, out = out, []
        for k in range(len(inp)):
            p, q = inp[k], inp[(k + 1) % len(inp)]
            dp, dq = side(p), side(q)
            if dq >= 0:
                if dp < 0:
                    t = dp / (dp - dq)
                    out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
                out.append(q)
            elif dp >= 0:
                t = dp / (dp - dq)
                out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        if not out:
            return []
    return out


def decal(mb, face_ids, shapes, lift, weights, axis=0, facing=0.25, name="decal"):
    """Paint as geometry: each convex shape, given in the plane square to `axis` ((y, z) for axis 0, the
    side view), is cut to every face in face_ids that faces along that axis (either way, so one shape lands
    on both sides) and laid on the face, `lift` off it. Nose art, painted eyes and deck markings stay flat
    on a faceted body this way, with no map space: give them palette parts. shapes = [(part, [(a, b), ...])]."""
    keep = [k for k in range(3) if k != axis]
    for fi in face_ids:
        pts = [mb.verts[i] for i in mb.faces[fi]]
        n = geo.newell(pts)
        if abs(n[axis]) < facing:
            continue
        flat = [(p[keep[0]], p[keep[1]]) for p in pts]
        d = geo.dot(n, pts[0])
        for part, shape in shapes:
            cut = clip(flat, shape)
            if len(cut) < 3 or abs(_area2(cut)) < 1e-5:
                continue
            out = []
            for a, b in cut:
                p = [0.0, 0.0, 0.0]
                p[keep[0]], p[keep[1]] = a, b
                p[axis] = (d - n[keep[0]] * a - n[keep[1]] * b) / n[axis]
                out.append(geo.add(tuple(p), geo.mul(n, lift)))
            face(mb, out, weights, part, n, name=name)


def frame_pieces(rect, hole):
    """Convex pieces that cover the convex polygon `rect` minus the convex polygon `hole` inside it (2D):
    the frame round a window. Each piece is a wedge from the hole's centre between two of its corners,
    cut off by the hole's edge."""
    if _area2(hole) < 0:
        hole = hole[::-1]
    cx = sum(p[0] for p in hole) / len(hole)
    cy = sum(p[1] for p in hole) / len(hole)
    far = 1e3
    out = []
    for k in range(len(hole)):
        a, b = hole[k], hole[(k + 1) % len(hole)]
        wedge = [(cx, cy), (cx + (a[0] - cx) * far, cy + (a[1] - cy) * far),
                 (cx + (b[0] - cx) * far, cy + (b[1] - cy) * far)]
        piece = clip(rect, wedge)
        if len(piece) < 3:
            continue
        # keep the side of edge a-b away from the centre: a big triangle beyond it
        d = (b[0] - a[0], b[1] - a[1])
        n = (d[1], -d[0])  # outward for a counter-clockwise hole
        beyond = [(a[0] - d[0] * far, a[1] - d[1] * far), (b[0] + d[0] * far, b[1] + d[1] * far),
                  (b[0] + d[0] * far + n[0] * far, b[1] + d[1] * far + n[1] * far),
                  (a[0] - d[0] * far + n[0] * far, a[1] - d[1] * far + n[1] * far)]
        piece = clip(piece, beyond)
        if len(piece) >= 3 and abs(_area2(piece)) > 1e-6:
            out.append(piece)
    return out


def rounded(c, hw, hh, cut=0.3, tilt=0.0):
    """An octagon that reads as a rounded rectangle, centre c, half sizes hw, hh, its corners cut by `cut`
    of the smaller half size, turned `tilt` degrees: a window's shape for decal()."""
    k = cut * min(hw, hh)
    pts = [(hw - k, hh), (hw, hh - k), (hw, -hh + k), (hw - k, -hh), (-hw + k, -hh), (-hw, -hh + k), (-hw, hh - k),
           (-hw + k, hh)]
    a = math.radians(tilt)
    ca, sa = math.cos(a), math.sin(a)
    return [(c[0] + x * ca - y * sa, c[1] + x * sa + y * ca) for x, y in pts]


def delete_faces(mb, face_ids):
    """Remove faces (their vertices stay, unused): a hole cut in a loft once decals have been laid on it."""
    for fi in sorted(set(face_ids), reverse=True):
        del mb.faces[fi]
        del mb.parts[fi]
        del mb.meta[fi]


def loft_in(mb, rings, weights, part, caps=(False, False), name="shell_in"):
    """A loft whose faces look inward, toward its axis: the inside of a cockpit or a nacelle seen through a
    window. Roblox draws faces one side only, so an open shell needs its inside built facing in."""
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        mid = geo.lerp(geo.centroid(a), geo.centroid(b), 0.5)
        for k in range(len(a)):
            q = [a[k], a[(k + 1) % len(a)], b[(k + 1) % len(a)], b[k]]
            face(mb, q, weights, part, geo.sub(mid, geo.centroid(q)), name=name)
    for k, ring in ((0, rings[0]), (1, rings[-1])):
        if caps[k]:
            other = geo.centroid(rings[1] if k == 0 else rings[-2])
            face(mb, ring, weights, caps[k] if isinstance(caps[k], str) else part,
                 geo.sub(other, geo.centroid(ring)), name=name)


def tube_in(mb, c, axis, r, length, sides, weights, part, phase=0.5, name="tube_in"):
    """The inside wall of a tube (a nozzle, a funnel's mouth): faces turned in toward the axis."""
    ax = geo.norm(axis)
    u, v = basis(ax)
    a = ring_pts(c, v, u, r, r, sides, phase)
    b = ring_pts(geo.add(c, geo.mul(ax, length)), v, u, r, r, sides, phase)
    mid = geo.add(c, geo.mul(ax, 0.5 * length))
    for k in range(sides):
        q = [a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]]
        face(mb, q, weights, part, geo.sub(mid, geo.centroid(q)), name=name)


def annulus(mb, c, axis, r_out, r_in, sides, weights, part, phase=0.5, name="annulus"):
    """A flat ring facing along `axis` (a nozzle's rim)."""
    ax = geo.norm(axis)
    u, v = basis(ax)
    a = ring_pts(c, v, u, r_out, r_out, sides, phase)
    b = ring_pts(c, v, u, r_in, r_in, sides, phase)
    for k in range(sides):
        face(mb, [a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]], weights, part, ax, name=name)


def repaint(mb, start, fn):
    """Rename the parts of the faces built since face index `start`: fn(part, normal, centre, corners) -> part.
    For a two-tone slab built by geo.fin, which names faces by span only (a darker top, a light underside),
    or to put a fin's tip cap (a long, thin polygon that would stretch a stud tile) on a flat palette part."""
    for fi in range(start, len(mb.faces)):
        pts = [mb.verts[i] for i in mb.faces[fi]]
        mb.parts[fi] = fn(mb.parts[fi], geo.newell(pts), geo.centroid(pts), len(pts))


def blade(mb, root, tip, up, chord_root, chord_tip, thick, weights, part, tip_part=None, tip_s=0.8, twist=0.0,
          name="blade"):
    """A flat, tapered blade from root to tip (a rotor or fan blade), its broad faces square to `up`,
    the last share (1 - tip_s) in tip_part (painted tips)."""
    d = geo.norm(geo.sub(tip, root))
    side = geo.norm(geo.cross(up, d))
    n = geo.cross(d, side)
    stations = []
    for s in ((0.0, tip_s, 1.0) if tip_part else (0.0, 1.0)):
        c = geo.lerp(root, tip, s)
        ch = chord_root + (chord_tip - chord_root) * s
        a = math.radians(twist * s)
        sd = geo.add(geo.mul(side, math.cos(a)), geo.mul(n, math.sin(a)))
        stations.append(dict(le=geo.add(c, geo.mul(sd, -ch * 0.5)), te=geo.add(c, geo.mul(sd, ch * 0.5)),
                             t=thick, s=s))
    geo.fin(mb, stations, lambda p, s: _w(weights)(p), parts=(part, tip_part or part), tip_s=tip_s if tip_part
            else 2.0, hint=n, section="slab", root_cap=True, tip_cap=True, name=name)
