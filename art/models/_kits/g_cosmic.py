"""Group G (cosmic): code shared by the ??? tier's models, the goldfish, the planets and the stars.

- `cube_plates` / `sphere`: a faceted ball of plates on an equal-angle cube (cube-sphere plates read better
  than a UV sphere's slivers at the poles), each plate raised or sunk by the recipe, with walls wherever
  neighbouring plates stand at different heights: Earth's continents stand up as thick plates, Mars's canyon
  sinks into a trench, Jupiter's belts step down from its zones.
- Features laid on a ball: `disc` and `ring_wall` (a crater's floor and raised rim), `stack` (stepped discs: a
  volcano, a storm, a hexagon), `arch` (a loop of bricks: a prominence), `spike` (a corona ray), `brick` (a
  cloud), `ring_band` (a flat annulus: Saturn's rings), `inside_poly` (a continent's outline in latitude and
  longitude).
- Macro studs (brief, "Macro studs for giants past XXL"): `stud_rules` gives each part stamps whose studs come
  out a chosen size K once uvpack shrinks the shared tile onto plates bigger than it (uvpack scales a tile
  down onto a plate by the plate's longest side). So one tile size serves a recipe whose parts have plates
  of very different sizes, and each planet carries studs of its own size.
- `solo`: a pose that shows one body of a set built round one origin, sending the rest far below.

Axes as in every recipe: the front faces -Y, +Z is up, +X is the model's left. 1 unit = 1 stud.
"""
import math

from studkit import geo, paint

# ---------------------------------------------------------------- macro studs

FIELD = dict(size=0.12, gap=0.05, fill=(0.45, 1.0), drop=0.14, chance=1.0)
SOLID = (0.55, 0.85)
FAINT = (0.30, 0.55)


def stud_rules(parts, tile, k_vis, plate, field=None, alpha=SOLID):
    """STAMPS for `parts` (a list, or a dict part -> (k_vis, plate) to override per part) whose studs show
    k_vis times the usual size on faces whose longest side is about `plate` studs. uvpack shrinks the whole
    shared tile (`tile` studs) onto a face bigger than it, magnifying its studs by plate / tile, so the tile
    is painted with studs that much smaller (paint.scale_stamps)."""
    out = {}
    items = parts.items() if isinstance(parts, dict) else ((p, (k_vis, plate)) for p in parts)
    for part, (k, size) in items:
        mag = max(1.0, size / tile)
        rule = dict(field=dict(field or FIELD), alpha=alpha)
        out.update(paint.scale_stamps({part: rule}, k / mag))
    return out


# ---------------------------------------------------------------- cube sphere

# (normal, u, v) per cube face; v is up (+Z) on the four sides, so their plate rows run round the equator.
CUBE = (
    ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)),
    ((0.0, 1.0, 0.0), (-1.0, 0.0, 0.0), (0.0, 0.0, 1.0)),
    ((-1.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, 1.0)),
    ((0.0, -1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)),
    ((0.0, 0.0, 1.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)),
    ((0.0, 0.0, -1.0), (1.0, 0.0, 0.0), (0.0, -1.0, 0.0)),
)


def cube_dir(face, a, b):
    """The unit direction at angles (a, b), each -45..45 degrees in radians, on cube face `face`."""
    n, u, v = CUBE[face]
    ta, tb = math.tan(a), math.tan(b)
    return geo.norm(tuple(n[k] + ta * u[k] + tb * v[k] for k in range(3)))


def cube_plates(n):
    """The plates of an equal-angle cube sphere, n by n per face: dicts with face, i, j, corners (4 unit
    directions, in order round the plate) and centre (a unit direction)."""
    def ang(t):
        return (-0.25 + 0.5 * t / n) * math.pi

    out = []
    for f in range(6):
        for i in range(n):
            for j in range(n):
                corners = [cube_dir(f, ang(i + di), ang(j + dj)) for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1))]
                out.append(dict(face=f, i=i, j=j, corners=corners, centre=cube_dir(f, ang(i + 0.5), ang(j + 0.5))))
    return out


def lat_lon(d):
    """Latitude and longitude in degrees of a unit direction: +Z is north, longitude 0 faces -Y (the camera at
    rest) and +X is east (screen right when the model faces the camera)."""
    return math.degrees(math.asin(max(-1.0, min(1.0, d[2])))), math.degrees(math.atan2(d[0], -d[1]))


def from_lat_lon(lat, lon):
    a, b = math.radians(lat), math.radians(lon)
    return (math.cos(a) * math.sin(b), -math.cos(a) * math.cos(b), math.sin(a))


def _key(d):
    return tuple(round(c, 6) for c in d)


def sphere(mb, radius, plates, info, weights, centre=(0.0, 0.0, 0.0), wall=None, name="sphere"):
    """Plates on a ball. info(plate) -> (part, height): each plate stands `height` studs off `radius` (negative
    sinks it). Where two neighbours differ in height a wall joins them, facing the lower one, in part
    wall(high_plate, low_plate, high_part, low_part) (default: the higher plate's part). Returns the plates,
    each with its "part" and "height" filled in."""
    w = geo._const(weights)
    for p in plates:
        p["part"], p["height"] = info(p)
        r = radius + p["height"]
        pts = [geo.add(centre, geo.mul(d, r)) for d in p["corners"]]
        mb.face([mb.vert(q, w(q)) for q in pts], p["part"], outward=p["centre"], prism=name)
    edges = {}
    for k, p in enumerate(plates):
        for c in range(4):
            a, b = p["corners"][c], p["corners"][(c + 1) % 4]
            edges.setdefault(tuple(sorted((_key(a), _key(b)))), []).append((k, a, b))
    for uses in edges.values():
        if len(uses) != 2:
            continue
        (k1, a, b), (k2, _a, _b) = uses
        p1, p2 = plates[k1], plates[k2]
        if abs(p1["height"] - p2["height"]) < 1e-6:
            continue
        hi, lo = (p1, p2) if p1["height"] > p2["height"] else (p2, p1)
        r0, r1 = radius + lo["height"], radius + hi["height"]
        quad = [geo.add(centre, geo.mul(a, r0)), geo.add(centre, geo.mul(b, r0)),
                geo.add(centre, geo.mul(b, r1)), geo.add(centre, geo.mul(a, r1))]
        part = wall(hi, lo, hi["part"], lo["part"]) if wall else hi["part"]
        mb.face([mb.vert(q, w(q)) for q in quad], part, outward=geo.sub(lo["centre"], hi["centre"]), prism=name)
    return plates


# ---------------------------------------------------------------- features on a ball


def tangent_frame(d):
    """Two unit tangents (east, north) at unit direction d; at a pole, any pair."""
    east = geo.cross((0.0, 0.0, 1.0), d)
    if geo.length(east) < 1e-6:
        east = (1.0, 0.0, 0.0)
    east = geo.norm(east)
    return east, geo.cross(d, east)


def cap_dir(d, rho, theta, frame=None):
    """The direction at angular distance rho (radians) from unit direction d, bearing theta (radians, from
    east toward north)."""
    e, n = frame or tangent_frame(d)
    t = geo.add(geo.mul(e, math.cos(theta)), geo.mul(n, math.sin(theta)))
    return geo.norm(geo.add(geo.mul(d, math.cos(rho)), geo.mul(t, math.sin(rho))))


def disc(mb, radius, d, r, lift, part, weights, sides=8, spin=0.0, centre=(0.0, 0.0, 0.0), squash=1.0):
    """A flat-topped disc lying on the ball: an n-gon `lift` studs off the surface (a crater's floor, a storm's
    eye). squash < 1 shrinks it north-south (an oval)."""
    w = geo._const(weights)
    frame = tangent_frame(d)
    rho = r / radius
    pts = []
    for k in range(sides):
        th = spin + 2.0 * math.pi * k / sides
        q = cap_dir(d, rho * math.hypot(math.cos(th), squash * math.sin(th)),
                    math.atan2(squash * math.sin(th), math.cos(th)), frame)
        pts.append(geo.add(centre, geo.mul(q, radius + lift)))
    mb.face([mb.vert(q, w(q)) for q in pts], part, outward=d, prism="disc")


def ring_wall(mb, radius, d, r_in, r_out, base, top, part, weights, sides=8, spin=0.0, slope=0.0,
              centre=(0.0, 0.0, 0.0), squash=1.0, inner=True, part_in=None):
    """A raised ring on the ball, like a crater's rim: `sides` blocks joined round a circle from r_in to r_out
    (studs along the surface), from `base` to `top` studs off it, its outside sloping out by `slope` of r_out
    at the foot. part_in names the inner wall (default `part`)."""
    w = geo._const(weights)
    frame = tangent_frame(d)

    def at(r, th, h):
        q = cap_dir(d, (r / radius) * math.hypot(math.cos(th), squash * math.sin(th)),
                    math.atan2(squash * math.sin(th), math.cos(th)), frame)
        return geo.add(centre, geo.mul(q, radius + h))

    ths = [spin + 2.0 * math.pi * k / sides for k in range(sides)]
    for k in range(sides):
        t0, t1 = ths[k], ths[(k + 1) % sides]
        it0, it1 = at(r_in, t0, top), at(r_in, t1, top)
        ot0, ot1 = at(r_out, t0, top), at(r_out, t1, top)
        ob0, ob1 = at(r_out * (1.0 + slope), t0, base), at(r_out * (1.0 + slope), t1, base)
        out_dir = geo.sub(geo.lerp(ot0, ot1, 0.5), geo.add(centre, geo.mul(d, radius + top)))
        mb.face([mb.vert(q, w(q)) for q in (it0, ot0, ot1, it1)], part, outward=d, prism="ring")
        mb.face([mb.vert(q, w(q)) for q in (ob0, ob1, ot1, ot0)], part, outward=out_dir, prism="ring")
        if inner:
            ib0, ib1 = at(r_in, t0, base), at(r_in, t1, base)
            mb.face([mb.vert(q, w(q)) for q in (ib0, it0, it1, ib1)], part_in or part, outward=geo.mul(out_dir, -1.0),
                    prism="ring")


def stack(mb, radius, d, tiers, weights, sides=8, spin=0.0, centre=(0.0, 0.0, 0.0), squash=1.0):
    """Stepped discs on the ball, each tier (r, height, part[, side_part]) standing on the one below: a
    stepped volcano, a storm, a polar hexagon. Each tier is a prism with a flat top and walls."""
    w = geo._const(weights)
    frame = tangent_frame(d)
    h0 = -0.02 * radius  # the first tier's foot is sunk into the ball
    for tier in tiers:
        r, h, part = tier[0], tier[1], tier[2]
        side = tier[3] if len(tier) > 3 else part
        top, bot = [], []
        for k in range(sides):
            th = spin + 2.0 * math.pi * k / sides
            q = cap_dir(d, (r / radius) * math.hypot(math.cos(th), squash * math.sin(th)),
                        math.atan2(squash * math.sin(th), math.cos(th)), frame)
            top.append(geo.add(centre, geo.mul(q, radius + h)))
            bot.append(geo.add(centre, geo.mul(q, radius + h0)))
        mb.face([mb.vert(q, w(q)) for q in top], part, outward=d, prism="stack")
        mid = geo.add(centre, geo.mul(d, radius + 0.5 * (h + h0)))
        for k in range(sides):
            j = (k + 1) % sides
            mb.face([mb.vert(q, w(q)) for q in (bot[k], bot[j], top[j], top[k])], side, inside=mid, prism="stack")
        h0 = h - 0.2 * (h - h0)  # the next tier's foot sits just inside this one's top


def block(mb, c, axes, half, weights, part, part_top=None):
    """A box (geo.box) with its own part on top, for bricks with studded tops."""
    u, v, n = axes
    hu, hv, hn = half
    c0 = geo.sub(c, geo.mul(n, hn))
    base = [geo.add(c0, geo.add(geo.mul(u, x * hu), geo.mul(v, y * hv))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    geo.prism(mb, base, geo.mul(n, 2 * hn), weights, part, part_top=part_top or part, name="block")


def brick(mb, radius, d, size, lift, weights, part, part_top=None, spin=0.0, centre=(0.0, 0.0, 0.0)):
    """A brick floating `lift` studs off the ball at direction d, lying flat on it: size = (long, wide, tall)
    in studs, turned `spin` radians from east. A cloud, a chunk of ice."""
    e, n = tangent_frame(d)
    u = geo.add(geo.mul(e, math.cos(spin)), geo.mul(n, math.sin(spin)))
    v = geo.cross(d, u)
    c = geo.add(centre, geo.mul(d, radius + lift + 0.5 * size[2]))
    block(mb, c, (u, v, d), (0.5 * size[0], 0.5 * size[1], 0.5 * size[2]), weights, part, part_top)


def arch(mb, radius, d, span, rise, bricks, size, weights, part, spin=0.0, centre=(0.0, 0.0, 0.0), lean=0.0,
         gap=0.0, parts=None):
    """A loop of bricks rising off the ball: a solar prominence. Its feet stand `span` studs apart either side
    of direction d, across bearing `spin`; it peaks `rise` studs up, leaning `lean` radians over sideways.
    size = (across, thick) of each brick; gap > 0 leaves that share of each brick's length open between
    bricks. parts, a list, names each brick in turn (hotter at the top, say) instead of `part`."""
    w = geo._const(weights)
    e, n = tangent_frame(d)
    u = geo.add(geo.mul(e, math.cos(spin)), geo.mul(n, math.sin(spin)))  # from one foot to the other
    side = geo.cross(d, u)
    up = geo.norm(geo.add(geo.mul(d, math.cos(lean)), geo.mul(side, math.sin(lean))))
    base = geo.add(centre, geo.mul(d, radius * math.cos(0.5 * span / radius) - 0.06 * rise))
    pts = []
    for k in range(bricks + 1):
        t = math.pi * k / bricks
        pts.append(geo.add(base, geo.add(geo.mul(u, -0.5 * span * math.cos(t)), geo.mul(up, rise * math.sin(t)))))
    for k in range(bricks):
        a, b = pts[k], pts[k + 1]
        c = geo.lerp(a, b, 0.5)
        ax = geo.norm(geo.sub(b, a))
        nn = geo.norm(geo.cross(ax, side))
        half = 0.5 * geo.length(geo.sub(b, a)) * (1.0 - gap)
        block(mb, c, (ax, side, nn), (half, 0.5 * size[0], 0.5 * size[1]), w, parts[k] if parts else part)


def spike(mb, radius, d, length, width, weights, part, sides=4, spin=0.0, centre=(0.0, 0.0, 0.0), sink=0.3,
          tip=0.0):
    """A ray standing out of the ball at direction d: a pyramid `length` studs long on a base `width` wide,
    its foot sunk `sink` of the width into the ball; tip > 0 leaves a flat end that share of the width."""
    w = geo._const(weights)
    e, n = tangent_frame(d)
    base_c = geo.add(centre, geo.mul(d, radius - sink * width))
    end = geo.add(centre, geo.mul(d, radius + length))
    ring = []
    for k in range(sides):
        th = spin + 2.0 * math.pi * k / sides
        t = geo.add(geo.mul(e, math.cos(th)), geo.mul(n, math.sin(th)))
        ring.append(geo.add(base_c, geo.mul(t, 0.5 * width)))
    mid = geo.lerp(base_c, end, 0.3)
    if tip > 0:
        top = [geo.add(end, geo.mul(geo.sub(p, base_c), tip)) for p in ring]
        for k in range(sides):
            j = (k + 1) % sides
            mb.face([mb.vert(q, w(q)) for q in (ring[k], ring[j], top[j], top[k])], part, inside=mid, prism="spike")
        mb.face([mb.vert(q, w(q)) for q in top], part, inside=mid, prism="spike")
    else:
        ti = mb.vert(end, w(end))
        for k in range(sides):
            j = (k + 1) % sides
            mb.face([mb.vert(ring[k], w(ring[k])), mb.vert(ring[j], w(ring[j])), ti], part, inside=mid, prism="spike")


def ring_band(mb, r_in, r_out, segments, thick, weights, part, rows=1, centre=(0.0, 0.0, 0.0), edges=True,
              part_edge=None):
    """A flat annulus in the XY plane round `centre`: a ring band like Saturn's, `rows` plates deep and
    `segments` round, `thick` studs thick, top and bottom faces, with its inner and outer edges when `edges`."""
    w = geo._const(weights)
    radii = [r_in + (r_out - r_in) * k / rows for k in range(rows + 1)]
    ang = [2.0 * math.pi * s / segments for s in range(segments + 1)]

    def p(r, a, z):
        return (centre[0] + r * math.cos(a), centre[1] + r * math.sin(a), centre[2] + z)

    h = 0.5 * thick
    for k in range(rows):
        for s in range(segments):
            a0, a1 = ang[s], ang[s + 1]
            r0, r1 = radii[k], radii[k + 1]
            for z, out in ((h, (0.0, 0.0, 1.0)), (-h, (0.0, 0.0, -1.0))):
                q = [p(r0, a0, z), p(r1, a0, z), p(r1, a1, z), p(r0, a1, z)]
                mb.face([mb.vert(x, w(x)) for x in q], part, outward=out, prism="ring")
    if edges:
        for r, sign in ((r_in, -1.0), (r_out, 1.0)):
            for s in range(segments):
                a0, a1 = ang[s], ang[s + 1]
                q = [p(r, a0, -h), p(r, a1, -h), p(r, a1, h), p(r, a0, h)]
                am = 0.5 * (a0 + a1)
                mb.face([mb.vert(x, w(x)) for x in q], part_edge or part,
                        outward=(sign * math.cos(am), sign * math.sin(am), 0.0), prism="ring")


def inside_poly(lon, lat, poly):
    """Whether (lon, lat) lies inside a polygon of (lat, lon) points (plain ray casting in lon-lat space)."""
    inside = False
    n = len(poly)
    for k in range(n):
        y1, x1 = poly[k]
        y2, x2 = poly[(k + 1) % n]
        if (y1 > lat) != (y2 > lat):
            x = x1 + (lat - y1) * (x2 - x1) / (y2 - y1)
            if lon < x:
                inside = not inside
    return inside


def solo(names, keep, away=(0.0, 0.0, -1.0e5)):
    """A pose that sends every bone in `names` but `keep` far away (below the scene, out of the camera's
    clip range), so one body of a set built round one origin can be shown alone."""
    return {b: {"loc": away} for b in names if b not in keep}


# ---------------------------------------------------------------- retopo (2026-10-31): lighter balls and features
#
# Added for the planets' and stars' retopo; nothing above changed. A coarser cube sphere's plates sit further
# inside the ideal ball (a plate's middle by R(1 - cos a), a its half-diagonal), so features find the real surface
# with Facets and sink their feet below it. Banded giants are rows of latitude (band_sphere): one ring of walls per
# step instead of a cube sphere's staircase of them.


def _ray_tri(o, d, a, b, c, eps=1e-9):
    """Distance along unit ray (o, d) to triangle abc, or None (Moller-Trumbore, either side)."""
    e1, e2 = geo.sub(b, a), geo.sub(c, a)
    p = geo.cross(d, e2)
    det = geo.dot(e1, p)
    if abs(det) < 1e-12:
        return None
    inv = 1.0 / det
    s = geo.sub(o, a)
    u = geo.dot(s, p) * inv
    if u < -eps or u > 1.0 + eps:
        return None
    q = geo.cross(s, e1)
    v = geo.dot(d, q) * inv
    if v < -eps or u + v > 1.0 + eps:
        return None
    t = geo.dot(e2, q) * inv
    return t if t > 0.0 else None


class Facets:
    """The faceted surface of a ball of plates. radius(d) is how far from the centre the plates lie along unit
    direction d (walls are radial, so a ray from the centre meets only plates); low(d, rho) is the lowest of it
    over a cap of angular radius rho round d: how deep a feature's foot must reach so it never floats over a
    plate's sunken middle."""

    def __init__(self, polys, centre=(0.0, 0.0, 0.0)):
        self.polys = [list(p) for p in polys]
        self.centre = centre
        self.dirs = [geo.norm(geo.sub(geo.centroid(p), centre)) for p in self.polys]

    def radius(self, d, pick=min):
        d = geo.norm(d)
        near = sorted(range(len(self.dirs)), key=lambda k: -geo.dot(self.dirs[k], d))[:8]
        hits = []
        for k in near:
            p = self.polys[k]
            for i in range(1, len(p) - 1):
                t = _ray_tri(self.centre, d, p[0], p[i], p[i + 1])
                if t is not None:
                    hits.append(t)
        return pick(hits) if hits else None

    def low(self, d, rho, rings=2, around=12):
        out = self.radius(d)
        frame = tangent_frame(d)
        for r in range(1, rings + 1):
            for k in range(around):
                h = self.radius(cap_dir(d, rho * r / rings, 2.0 * math.pi * k / around, frame))
                if h is not None and (out is None or h < out):
                    out = h
        return out


def sphere_polys(plates, radius, centre=(0.0, 0.0, 0.0)):
    """The plates kit.sphere built (after it filled in their heights), as points for Facets."""
    return [[geo.add(centre, geo.mul(c, radius + p["height"])) for c in p["corners"]] for p in plates]


def band_sphere(mb, radius, rings, rows, caps, weights, centre=(0.0, 0.0, 0.0), spin=0.0, wall=None,
                name="sphere"):
    """A ball of latitude rows: plates between rings of constant latitude, each row (part, height), so a banded
    giant's stripes, and the steps between them, follow the latitude lines with one ring of walls per step.
    rings = [(lat, segments)] from south to north; a ring may have half its neighbour's segments on the side
    toward the pole, and the row between them is pentagons (two plates' width meeting one), so plates stay about
    square up to the poles with no UV-sphere slivers. rows = [(part, height)], one per gap between rings; caps =
    ((part, height), (part, height)), the n-gons closing the southernmost and northernmost rings. Where a ring
    has different heights on its two sides, a ring of walls joins them, facing the lower side, in part
    wall(high_part, low_part) (default: the higher side's part). Returns the plates' points (for Facets)."""
    w = geo._const(weights)
    lats = [r[0] for r in rings]
    segs = [r[1] for r in rings]

    def pt(k, i, h):
        return geo.add(centre, geo.mul(from_lat_lon(lats[k], spin + 360.0 * i / segs[k]), radius + h))

    polys = []

    def plate(pts, part):
        polys.append(pts)
        mb.face([mb.vert(q, w(q)) for q in pts], part, outward=geo.sub(geo.centroid(pts), centre), prism=name)

    for k in range(len(rings) - 1):
        part, h = rows[k]
        n0, n1 = segs[k], segs[k + 1]
        if n0 == n1:
            for i in range(n0):
                plate([pt(k, i, h), pt(k, i + 1, h), pt(k + 1, i + 1, h), pt(k + 1, i, h)], part)
        elif n0 == 2 * n1:  # half the segments to the north
            for i in range(n1):
                plate([pt(k, 2 * i, h), pt(k, 2 * i + 1, h), pt(k, 2 * i + 2, h), pt(k + 1, i + 1, h),
                       pt(k + 1, i, h)], part)
        elif n1 == 2 * n0:  # half the segments to the south
            for i in range(n0):
                plate([pt(k, i, h), pt(k, i + 1, h), pt(k + 1, 2 * i + 2, h), pt(k + 1, 2 * i + 1, h),
                       pt(k + 1, 2 * i, h)], part)
        else:
            raise ValueError("rings %d and %d: %d and %d segments" % (k, k + 1, n0, n1))
    for k, (part, h) in ((0, caps[0]), (len(rings) - 1, caps[1])):
        plate([pt(k, i, h) for i in range(segs[k])], part)
    sides = [(caps[0], rows[0])] + [(rows[k - 1], rows[k]) for k in range(1, len(rings) - 1)] + [(rows[-1], caps[1])]
    for k, ((p_s, h_s), (p_n, h_n)) in enumerate(sides):
        if abs(h_s - h_n) < 1e-6:
            continue
        hi_p, lo_p = (p_n, p_s) if h_n > h_s else (p_s, p_n)
        part = wall(hi_p, lo_p) if wall else hi_p
        for i in range(segs[k]):
            q = [pt(k, i, h_s), pt(k, i + 1, h_s), pt(k, i + 1, h_n), pt(k, i, h_n)]
            m = geo.norm(geo.sub(geo.centroid(q), centre))
            north = geo.cross(m, geo.norm(geo.cross((0.0, 0.0, 1.0), m)))
            mb.face([mb.vert(x, w(x)) for x in q], part, outward=geo.mul(north, -1.0 if h_n > h_s else 1.0),
                    prism=name)
    return polys


def stack_on(mb, radius, d, tiers, weights, sides=8, spin=0.0, centre=(0.0, 0.0, 0.0), squash=1.0, foot=None):
    """kit.stack with the first tier's foot `foot` studs off `radius` (negative: sunk) instead of 2% of the
    radius down, so a stack reaches below a coarse ball's sunken plates (Facets.low)."""
    w = geo._const(weights)
    frame = tangent_frame(d)
    h0 = -0.02 * radius if foot is None else foot
    for tier in tiers:
        r, h, part = tier[0], tier[1], tier[2]
        side = tier[3] if len(tier) > 3 else part
        top, bot = [], []
        for k in range(sides):
            th = spin + 2.0 * math.pi * k / sides
            q = cap_dir(d, (r / radius) * math.hypot(math.cos(th), squash * math.sin(th)),
                        math.atan2(squash * math.sin(th), math.cos(th)), frame)
            top.append(geo.add(centre, geo.mul(q, radius + h)))
            bot.append(geo.add(centre, geo.mul(q, radius + h0)))
        mb.face([mb.vert(q, w(q)) for q in top], part, outward=d, prism="stack")
        mid = geo.add(centre, geo.mul(d, radius + 0.5 * (h + h0)))
        for k in range(sides):
            j = (k + 1) % sides
            mb.face([mb.vert(q, w(q)) for q in (bot[k], bot[j], top[j], top[k])], side, inside=mid, prism="stack")
        h0 = h - 0.2 * (h - h0)


def bowl(mb, radius, d, r_floor, r_crest, r_foot, floor, crest, foot, part, weights, sides=8, spin=0.0,
         centre=(0.0, 0.0, 0.0), squash=1.0, part_floor=None, part_in=None):
    """A crater as one bowl: a floor n-gon `floor` studs off `radius`, an inner slope up to a crest ring at
    r_crest, `crest` studs up, and an outer slope down to a foot ring at r_foot, `foot` studs off (sunk into the
    ball). Radii are studs along the surface. 5n - 2 triangles against the 7n - 2 of kit.ring_wall's flat-topped
    rim and a floor disc: the rim's top is a ridge."""
    w = geo._const(weights)
    frame = tangent_frame(d)

    def at(r, th, h):
        q = cap_dir(d, (r / radius) * math.hypot(math.cos(th), squash * math.sin(th)),
                    math.atan2(squash * math.sin(th), math.cos(th)), frame)
        return geo.add(centre, geo.mul(q, radius + h))

    ths = [spin + 2.0 * math.pi * k / sides for k in range(sides)]
    fl = [at(r_floor, t, floor) for t in ths]
    cr = [at(r_crest, t, crest) for t in ths]
    ft = [at(r_foot, t, foot) for t in ths]
    mb.face([mb.vert(q, w(q)) for q in fl], part_floor or part, outward=d, prism="bowl")
    for k in range(sides):
        j = (k + 1) % sides
        for quad, p, sign in (([fl[k], fl[j], cr[j], cr[k]], part_in or part, -1.0),
                              ([cr[k], cr[j], ft[j], ft[k]], part, 1.0)):
            c = geo.centroid(quad)
            axis = geo.add(centre, geo.mul(d, geo.dot(geo.sub(c, centre), d)))
            mb.face([mb.vert(q, w(q)) for q in quad], p, outward=geo.mul(geo.sub(c, axis), sign), prism="bowl")
