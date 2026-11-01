"""Shared parts for helper C's group: the submarines (with their drivers as stand-ins) and the ordnance.

Used by art/models/mini-sub, attack-sub, big-sub, torpedo, missile and sea-mine. Plain Python on studkit's
geo (no bpy), like a recipe, so estimate.py, stretch.py and lineup.py run it too. A recipe imports it with

    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
    import c_subs as kit

What's here (2026-10-31, overnight build; candidates for studkit):
    section, revolve       bodies of revolution round a Y-parallel axis: hulls, pods, torpedoes, nose cones.
                           Stations are dict(y, w, h, zc[, x0]); `power` squares the ellipse off into a
                           rounded box. With `tile`, extra stations and sides keep every plate tile-sized.
    cone_tip               closes a revolved body in a point (a nose, a tail cone) instead of a flat cap
    decal                  flat paint laid on a revolved body's facets: nose art, brows, bands, hatches.
                           Polygons are given in (y, angle) and clipped to each facet, so they wrap round.
    propeller, duct        blades with pitch, skew and rake on a hub, and the shroud round them (or a
                           flange round any axis)
    spike                  a horn, a rivet or a barnacle: rings along a direction, closed in a point or cap
    lamp                   a round light: housing, glowing lens and an optional hood
    sphere                 lat-long rings for a ball or a dome (glass bubble, mine)
    chain                  links of square bar alternating between two planes, like a real chain
    frame_box              a box made of tile-sized plates, for big blocks that carry stud tiles
    mirror_x               left/right copies of fin stations

Axes as in every recipe: the front faces -Y, +Z is up, the left side is +X, 1 unit = 1 stud. Angles round
a body are measured from +X towards +Z (0 = the left flank, 90 = the top, 180 = the right flank, 270 = the
underside), seen from the front.
"""
import math

from studkit import geo


def _w(weights):
    return weights if callable(weights) else (lambda p, *_: weights)


# ---------------------------------------------------------------- bodies of revolution

def section(st, sides, phase=0.5, power=2.0):
    """A ring of `sides` points round the Y axis at station st = dict(y, w, h, zc[, x0]): an ellipse w wide
    and h tall (half sizes) centred at (x0, zc), squared off by `power` (2 = ellipse, 3-4 = a rounded box).
    phase 0.5 puts a flat facet on top and underneath; 0 puts a ridge there."""
    pts = []
    e = 2.0 / power
    for k in range(sides):
        a = 2.0 * math.pi * (k + phase) / sides
        c, s = math.cos(a), math.sin(a)
        x = st["w"] * math.copysign(abs(c) ** e, c)
        z = st["h"] * math.copysign(abs(s) ** e, s)
        pts.append((st.get("x0", 0.0) + x, st["y"], st["zc"] + z))
    return pts


def facet_angle(j, sides, phase=0.5):
    """The middle of facet j (between ring points j and j + 1), in degrees from +X towards +Z."""
    return (360.0 * (j + 0.5 + phase) / sides) % 360.0


def _lerp_station(a, b, t):
    return {k: (a[k] + (b[k] - a[k]) * t) if isinstance(a.get(k), (int, float)) and isinstance(b.get(k), (int, float))
            else b.get(k, a.get(k)) for k in b}


def refine(stations, sides, tile, phase=0.5, power=2.0):
    """Extra stations, interpolated, so that no plate edge along the body is longer than `tile`: measured on
    the surface, so a steep nose gets as many as a long flank."""
    out = [stations[0]]
    for a, b in zip(stations, stations[1:]):
        ra, rb = section(a, sides, phase, power), section(b, sides, phase, power)
        gap = max(geo.length(geo.sub(p, q)) for p, q in zip(ra, rb))
        n = max(1, math.ceil(gap / tile - 1e-6))
        for k in range(1, n + 1):
            out.append(_lerp_station(a, b, k / n))
    return out


def sides_for(stations, tile, phase=0.5, power=2.0, minimum=8, step=2):
    """The fewest sides (from `minimum`, in steps of `step`) whose facets are no wider than `tile` at every
    station."""
    n = minimum
    while True:
        worst = 0.0
        for st in stations:
            r = section(st, n, phase, power)
            worst = max(worst, max(geo.length(geo.sub(r[k], r[(k + 1) % n])) for k in range(n)))
        if worst <= tile + 1e-6 or n > 96:
            return n
        n += step


def revolve(mb, stations, sides, weights, part_fn, phase=0.5, power=2.0, caps=(True, True), name="hull"):
    """A lofted body through `stations` (front to back). part_fn(i, j, pts) names each face; j is the
    facet (facet_angle gives its angle), -1 for the end caps. Returns (rings, rows): the points and the
    vertex indices of each ring, for cone_tip and decal."""
    rings = [section(st, sides, phase, power) for st in stations]
    w = _w(weights)
    rows = geo.loft(mb, rings, lambda p, i: w(p, i), part_fn, caps=caps, name=name)
    return rings, rows


def cone_tip(mb, ring, apex, weights, part, name="tip"):
    """Close a ring in a point: a fan of triangles from the ring to `apex` (a nose or a tail cone)."""
    w = _w(weights)
    n = len(ring)
    idx = [mb.vert(p, w(p)) for p in ring]
    ai = mb.vert(apex, w(apex))
    inside = geo.lerp(geo.centroid(ring), apex, 0.25)
    for k in range(n):
        mb.face([idx[k], idx[(k + 1) % n], ai], part if isinstance(part, str) else part(k), inside=inside,
                prism=name)


# ---------------------------------------------------------------- decals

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


def decal(mb, rings, ys, poly, part, weights, lift=0.01, phase=0.5, name="decal"):
    """Paint laid on a revolved body: the convex polygon `poly`, given as (y, angle in degrees) points, is
    clipped to every facet it crosses and laid flat on each, `lift` studs proud, as faces of `part` (a
    palette part, so it costs no map space). `rings` are the body's rings (revolve returns them) and `ys`
    their y values, front to back. Nose art, brows, bands and hatch outlines; split concave shapes into
    convex pieces. Returns the number of faces."""
    sides = len(rings[0])
    w = _w(weights)

    def ring_param(y):
        if y <= ys[0]:
            return 0.0
        for i in range(len(ys) - 1):
            if ys[i] <= y <= ys[i + 1]:
                return i + (y - ys[i]) / max(ys[i + 1] - ys[i], 1e-9)
        return float(len(ys) - 1)

    pts = [(ring_param(y), (math.radians(a) * sides / (2.0 * math.pi) - phase)) for y, a in poly]
    count = 0
    bmin, bmax = min(p[1] for p in pts), max(p[1] for p in pts)
    amin, amax = min(p[0] for p in pts), max(p[0] for p in pts)
    for i in range(max(0, int(math.floor(amin))), min(len(rings) - 1, int(math.ceil(amax)))):
        for jj in range(int(math.floor(bmin)), int(math.ceil(bmax))):
            piece = pts
            for axis, lo, hi in ((0, i, i + 1), (1, jj, jj + 1)):
                piece = _clip(piece, axis, lo, True)
                if len(piece) < 3:
                    break
                piece = _clip(piece, axis, hi, False)
                if len(piece) < 3:
                    break
            if len(piece) < 3 or _area2(piece) < 1e-6:
                continue
            j = jj % sides
            p00, p01 = rings[i][j], rings[i][(j + 1) % sides]
            p10, p11 = rings[i + 1][j], rings[i + 1][(j + 1) % sides]
            n = geo.norm(geo.cross(geo.sub(p01, p00), geo.sub(p10, p00)))
            mid = geo.centroid((p00, p01, p10, p11))
            axis_pt = geo.centroid(rings[i])
            if geo.dot(n, geo.sub(mid, axis_pt)) < 0:
                n = geo.mul(n, -1.0)
            out = []
            for a, b in piece:
                u, v = a - i, b - jj
                p = geo.add(geo.add(geo.mul(p00, (1 - u) * (1 - v)), geo.mul(p01, (1 - u) * v)),
                            geo.add(geo.mul(p10, u * (1 - v)), geo.mul(p11, u * v)))
                out.append(geo.add(p, geo.mul(n, lift)))
            idx = [mb.vert(p, w(p)) for p in out]
            mb.face(idx, part, outward=n, decal=name)
            count += 1
    return count


def strip(points, width):
    """Convex quads along a polyline of (y, angle) points, `width` degrees wide: a curved stroke for decal
    (a mouth, a brow, a band of paint)."""
    quads = []
    for (y0, a0), (y1, a1) in zip(points, points[1:]):
        quads.append([(y0, a0 - width * 0.5), (y1, a1 - width * 0.5), (y1, a1 + width * 0.5),
                      (y0, a0 + width * 0.5)])
    return quads


def disc(centre, radius_y, radius_a, n=8, turn=0.0):
    """A convex n-gon in (y, angle) coordinates, for decal: an eye, a porthole, a rivet head."""
    out = []
    for k in range(n):
        t = 2.0 * math.pi * (k + 0.5) / n + math.radians(turn)
        out.append((centre[0] + radius_y * math.cos(t), centre[1] + radius_a * math.sin(t)))
    return out


# ---------------------------------------------------------------- props and shrouds

def propeller(mb, centre, blades, radius, weights, part, axis=(0.0, 1.0, 0.0), hub=0.25, root_chord=0.3,
              mid_chord=None, tip_chord=0.18, pitch=35.0, skew=0.0, rake=0.0, phase=0.0, thick=0.06,
              stations=3, section="slab", turn=1.0, name="blade"):
    """`blades` blades round `centre`, spinning about `axis`, from radius `hub` to `radius`. Each blade's
    chord turns `pitch` degrees out of the disc (the sign of `turn` sets which way: contra-rotating props
    get opposite turns), its mid-chord sweeps `skew` studs sideways at the tip (a scimitar blade) and
    `rake` studs along the axis. Blades only; build the hub as a revolved body."""
    a = geo.norm(axis)
    ref = (0.0, 0.0, 1.0) if abs(a[2]) < 0.9 else (1.0, 0.0, 0.0)
    e1 = geo.norm(geo.sub(ref, geo.mul(a, geo.dot(ref, a))))
    e2 = geo.cross(a, e1)
    w = _w(weights)
    mid_chord = mid_chord if mid_chord is not None else (root_chord + tip_chord) * 0.5 * 1.25
    p = math.radians(pitch) * (1.0 if turn >= 0 else -1.0)
    for k in range(blades):
        ang = math.radians(phase) + 2.0 * math.pi * k / blades
        r_dir = geo.add(geo.mul(e1, math.cos(ang)), geo.mul(e2, math.sin(ang)))
        t_dir = geo.cross(a, r_dir)
        c_dir = geo.add(geo.mul(t_dir, math.cos(p)), geo.mul(a, math.sin(p)))
        sts = []
        for i in range(stations):
            s = i / (stations - 1)
            rho = hub * 0.85 + (radius - hub * 0.85) * s
            if s <= 0.5:
                ch = root_chord + (mid_chord - root_chord) * (s / 0.5)
            else:
                ch = mid_chord + (tip_chord - mid_chord) * ((s - 0.5) / 0.5)
            mid = geo.add(centre, geo.add(geo.mul(r_dir, rho), geo.add(geo.mul(t_dir, skew * s * s),
                                                                         geo.mul(a, rake * s))))
            sts.append(dict(le=geo.add(mid, geo.mul(c_dir, ch * 0.5)), te=geo.sub(mid, geo.mul(c_dir, ch * 0.5)),
                            t=thick * (1.0 - 0.45 * s), s=s))
        geo.fin(mb, sts, lambda q, s: w(q), parts=(part, part), tip_s=2.0, hint=a, section=section, name=name)


def axes(axis):
    """(a, e1, e2): the unit axis and two unit directions across it."""
    a = geo.norm(axis)
    ref = (0.0, 0.0, 1.0) if abs(a[2]) < 0.9 else (1.0, 0.0, 0.0)
    e1 = geo.norm(geo.sub(ref, geo.mul(a, geo.dot(ref, a))))
    return a, e1, geo.cross(a, e1)


def duct(mb, centre, r_in, r_out, length, sides, weights, part, inner_part=None, phase=0.5, flare=0.0,
         axis=None, name="duct"):
    """A shroud round a propeller: a ring `length` long along Y (or `axis`), centred at `centre`, its
    section a quad from r_in to r_out (the front lip flares `flare` studs wider inside, like an intake).
    Round any other axis it's a flange or a collar."""
    if axis is None:
        a, e1, e2 = (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)
    else:
        a, e1, e2 = axes(axis)
    prof = [(r_in + flare, -length * 0.5), (r_out, -length * 0.5), (r_out, length * 0.5), (r_in, length * 0.5)]
    secs = []
    for k in range(sides + 1):
        t = 2.0 * math.pi * (k + phase) / sides
        d = geo.add(geo.mul(e1, math.cos(t)), geo.mul(e2, math.sin(t)))
        secs.append([geo.add(centre, geo.add(geo.mul(d, r), geo.mul(a, y))) for r, y in prof])
    w = _w(weights)

    def part_fn(i, j, pts):
        return (inner_part or part) if j == 3 else part

    geo.loft(mb, secs, lambda q, i: w(q), part_fn, caps=(False, False), name=name)


def spike(mb, base, direction, length, radii, sides, weights, part, tip_part=None, flat=False, name="spike"):
    """A horn, stud or barnacle: rings of `radii` spaced evenly from `base` along `direction` for `length`
    studs, closed in a point (or, with flat, in a flat cap of `tip_part`: a barnacle's dark mouth)."""
    a, e1, e2 = axes(direction)
    w = _w(weights)
    n = len(radii)
    rings = []
    for i, r in enumerate(radii):
        c = geo.add(base, geo.mul(a, length * i / max(1, n - (1 if flat else 0))))
        rings.append([geo.add(c, geo.add(geo.mul(e1, r * math.cos(2 * math.pi * (k + 0.5) / sides)),
                                         geo.mul(e2, r * math.sin(2 * math.pi * (k + 0.5) / sides))))
                      for k in range(sides)])
    geo.loft(mb, rings, lambda q, i: w(q), lambda i, j, pts: (tip_part or part) if j == -1 else part,
             caps=(False, flat), name=name)
    if not flat:
        cone_tip(mb, rings[-1], geo.add(base, geo.mul(a, length)), weights, tip_part or part, name=name)


# ---------------------------------------------------------------- lights, balls, chains

def lamp(mb, centre, normal, up, radius, depth, weights, housing, lens, sides=8, lens_scale=0.78, proud=0.02,
         hood=None, hood_part=None, hood_weights=None, name="lamp"):
    """A round light facing `normal`, its front face at `centre`: a housing `depth` deep behind it and a lens
    disc `lens_scale` of its radius, `proud` studs in front of it, so the housing's face shows as a rim.
    hood=(tilt, length): a visor over the top half, tilted `tilt` degrees down at its front: the brow of a
    face made of real parts (a raised visor is curious, a dropped one grumpy); hood_weights puts it on a
    bone of its own, so it can scowl harder. Returns the lens centre."""
    n = geo.norm(normal)
    v = geo.norm(geo.sub(up, geo.mul(n, geo.dot(up, n))))
    u = geo.cross(v, n)
    w = _w(weights)

    def ngon(c, r):
        return [geo.add(c, geo.add(geo.mul(u, r * math.cos(2 * math.pi * (k + 0.5) / sides)),
                                   geo.mul(v, r * math.sin(2 * math.pi * (k + 0.5) / sides)))) for k in range(sides)]

    back = geo.sub(centre, geo.mul(n, depth))
    geo.prism(mb, ngon(back, radius), geo.mul(n, depth), w, housing, name=name)
    lens_c = geo.sub(centre, geo.mul(n, 0.002))
    geo.prism(mb, ngon(lens_c, radius * lens_scale), geo.mul(n, proud + 0.002), w, lens, name=name)
    if hood:
        tilt, length = hood
        hp = hood_part or housing
        # a curved visor: a half ring of plates over the lens, reaching `length` forward
        t = math.radians(tilt)
        fwd = geo.add(geo.mul(n, math.cos(t)), geo.mul(v, -math.sin(t)))
        r0, r1 = radius * 1.04, radius * 1.16
        steps = 4
        rows = []
        for k in range(steps + 1):
            ang = math.pi * k / steps
            d = geo.add(geo.mul(u, math.cos(ang)), geo.mul(v, math.sin(ang)))
            base = geo.sub(centre, geo.mul(n, depth * 0.3))
            rows.append([geo.add(base, geo.mul(d, r0)), geo.add(base, geo.mul(d, r1)),
                         geo.add(geo.add(base, geo.mul(d, r1)), geo.mul(fwd, length + depth * 0.3)),
                         geo.add(geo.add(base, geo.mul(d, r0)), geo.mul(fwd, length + depth * 0.3))])
        hw = _w(hood_weights) if hood_weights is not None else w
        geo.loft(mb, rows, lambda q, i: hw(q), lambda i, j, pts: hp, caps=(True, True), name=name + "_hood")
    return geo.add(centre, geo.mul(n, proud))


def sphere(centre, radius, lats, sides, phase=0.5, squash=1.0):
    """Rings of a ball, from the top down: one ring per latitude in `lats` (degrees, 90 = top), each of
    `sides` points; `squash` scales its height. Close the ends with cone_tip."""
    cx, cy, cz = centre
    out = []
    for lat in lats:
        r = radius * math.cos(math.radians(lat))
        z = cz + radius * math.sin(math.radians(lat)) * squash
        ring = []
        for k in range(sides):
            a = 2.0 * math.pi * (k + phase) / sides
            ring.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
        out.append(ring)
    return out


def chain(mb, top, bottom, links, bar, width, weights, part, start=0, name="link"):
    """`links` links from `top` to `bottom`, alternating between two planes at right angles like a real
    chain: each a rectangular frame of square bar `bar` thick, `width` wide outside, overlapping the next
    so each passes through its neighbour. weights(p, k) gets the link's index. Returns the link centres."""
    d = geo.sub(bottom, top)
    span = geo.length(d)
    a = geo.norm(d)
    ref = (1.0, 0.0, 0.0) if abs(a[0]) < 0.9 else (0.0, 1.0, 0.0)
    e1 = geo.norm(geo.sub(ref, geo.mul(a, geo.dot(ref, a))))
    e2 = geo.cross(a, e1)
    pitch = span / links
    outer = pitch + 2.0 * bar  # each link's inside is one pitch long: its neighbours' ends rest in it
    w = weights if callable(weights) else (lambda p, k: weights)
    centres = []
    for k in range(links):
        c = geo.add(top, geo.mul(a, pitch * (k + 0.5)))
        side = e1 if (k + start) % 2 == 0 else e2
        normal = geo.cross(a, side)
        hl, hw, h = (outer - bar) * 0.5, (width - bar) * 0.5, bar * 0.5
        corners = [(hl, hw), (-hl, hw), (-hl, -hw), (hl, -hw)]
        secs = []
        for ci in range(5):
            x, y = corners[ci % 4]
            p = geo.add(c, geo.add(geo.mul(a, x), geo.mul(side, y)))
            out_dir = geo.norm(geo.add(geo.mul(a, math.copysign(1.0, x)), geo.mul(side, math.copysign(1.0, y))))
            m = h * math.sqrt(2.0)  # mitred corner
            secs.append([geo.add(p, geo.add(geo.mul(out_dir, m), geo.mul(normal, h))),
                         geo.add(p, geo.add(geo.mul(out_dir, m), geo.mul(normal, -h))),
                         geo.add(p, geo.add(geo.mul(out_dir, -m), geo.mul(normal, -h))),
                         geo.add(p, geo.add(geo.mul(out_dir, -m), geo.mul(normal, h)))])
        rows = [[mb.vert(q, w(q, k)) for q in s] for s in secs]
        for ci in range(4):
            mid = geo.lerp(geo.centroid(secs[ci]), geo.centroid(secs[ci + 1]), 0.5)
            for j in range(4):
                mb.face([rows[ci][j], rows[ci][(j + 1) % 4], rows[ci + 1][(j + 1) % 4], rows[ci + 1][j]], part,
                        inside=mid, prism=name)
        centres.append(c)
    return centres


def frame_box(mb, centre, half, weights, part_fn, tile, name="block"):
    """An axis-aligned box whose six faces are cut into plates no bigger than `tile`, so a big block can
    carry shared stud tiles. part_fn(face_normal) names each plate."""
    w = _w(weights)
    hx, hy, hz = half
    cx, cy, cz = centre
    faces = [((1, 0, 0), (0, 1, 0), (0, 0, 1)), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
             ((0, 1, 0), (0, 0, 1), (1, 0, 0)), ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
             ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (0, 1, 0), (1, 0, 0))]
    hs = {0: hx, 1: hy, 2: hz}
    for n, u, v in faces:
        an = [k for k in range(3) if n[k]][0]
        au = [k for k in range(3) if u[k]][0]
        av = [k for k in range(3) if v[k]][0]
        nu = max(1, math.ceil(2 * hs[au] / tile - 1e-6))
        nv = max(1, math.ceil(2 * hs[av] / tile - 1e-6))
        for i in range(nu):
            for j in range(nv):
                quad = []
                for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    p = [0.0, 0.0, 0.0]
                    p[an] = n[an] * hs[an]
                    p[au] = -hs[au] + 2 * hs[au] * (i + di) / nu
                    p[av] = -hs[av] + 2 * hs[av] * (j + dj) / nv
                    quad.append((cx + p[0], cy + p[1], cz + p[2]))
                mb.face([mb.vert(q, w(q)) for q in quad], part_fn(n), outward=n, prism=name)


def mirror_x(stations, side):
    """Fin stations for the other side: x flipped when side is -1."""
    return [dict(st, le=(st["le"][0] * side, st["le"][1], st["le"][2]),
                 te=(st["te"][0] * side, st["te"][1], st["te"][2])) for st in stations]


def tris(mb):
    """Triangles so far (what the build counts, glass included)."""
    return sum(len(f) - 2 for f in mb.faces)
