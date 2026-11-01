"""Shared code for build helper A's group (2026-10-31): sea life and whales.

Used by art/models/seagull, sea-turtle, ancient-turtle, cachalot and moby. Recipes import it with

    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
    import sea_life as SL

Plain Python (no bpy), like studkit's geo and body, so estimate.py, stretch.py and lineup.py can run the
recipes. Axes as in every recipe: the model faces -Y, +Z is up, its left side is +X, 1 unit = 1 stud.

What's here:
- rotations as 3x3 matrices (rows), built from target frames, and turned into the pose system's
  {"axes": [(axis, degrees)]}: for parts built in one state and posed into another (the gull's folded
  wings open into flight);
- moved(): transform the vertices built since a mark, so a part can be designed in one place and laid in
  another;
- resting_lid(): a cheaper resting lid than studkit.shark's (one closed prism: plate and walls in one),
  for faces without blink bones; glints(): catchlights kept clear of resting lids, as Shark._glints does;
- profiles for lofts that studkit.body doesn't have.
"""
import math

from studkit import geo
from studkit.shark import _clip

# ---------------------------------------------------------------- rotations


def mmul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def mvec(m, v):
    return tuple(sum(m[i][k] * v[k] for k in range(3)) for i in range(3))


def mT(m):
    return tuple(tuple(m[j][i] for j in range(3)) for i in range(3))


IDENTITY = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))


def rot(axis, deg):
    """Rotation by deg about axis, right-handed (Blender's Matrix.Rotation)."""
    x, y, z = geo.norm(axis)
    a = math.radians(deg)
    c, s, t = math.cos(a), math.sin(a), 1.0 - math.cos(a)
    return ((t * x * x + c, t * x * y - s * z, t * x * z + s * y),
            (t * x * y + s * z, t * y * y + c, t * y * z - s * x),
            (t * x * z - s * y, t * y * z + s * x, t * z * z + c))


def frame(span, normal_hint):
    """A right-handed frame as a matrix whose columns are (span, chord, normal): span as given, normal as
    near normal_hint as it can be while square to span, chord = normal x span. frame(s2, n2) @ mT(frame(s1, n1))
    turns a part lying along s1 with its face toward n1 into one along s2 facing n2."""
    s = geo.norm(span)
    c = geo.norm(geo.cross(normal_hint, s))
    n = geo.cross(s, c)
    return tuple(tuple((s, c, n)[j][i] for j in range(3)) for i in range(3))


def turn(span_from, normal_from, span_to, normal_to):
    return mmul(frame(span_to, normal_to), mT(frame(span_from, normal_from)))


def axis_angle(m):
    """(axis, degrees) of a rotation matrix, for a pose's {"axes": [(axis, degrees)]}."""
    tr = m[0][0] + m[1][1] + m[2][2]
    c = max(-1.0, min(1.0, (tr - 1.0) * 0.5))
    a = math.acos(c)
    if a < 1e-6:
        return (0.0, 0.0, 1.0), 0.0
    if math.pi - a < 1e-4:  # half a turn: the axis from the diagonal
        xx, yy, zz = [math.sqrt(max(0.0, (m[i][i] + 1.0) * 0.5)) for i in range(3)]
        if xx >= yy and xx >= zz:
            ax = (xx, m[0][1] / (2 * xx), m[0][2] / (2 * xx))
        elif yy >= zz:
            ax = (m[0][1] / (2 * yy), yy, m[1][2] / (2 * yy))
        else:
            ax = (m[0][2] / (2 * zz), m[1][2] / (2 * zz), zz)
        return geo.norm(ax), 180.0
    s = 2.0 * math.sin(a)
    ax = ((m[2][1] - m[1][2]) / s, (m[0][2] - m[2][0]) / s, (m[1][0] - m[0][1]) / s)
    return geo.norm(ax), math.degrees(a)


def axes(m):
    """A pose value that turns a bone by matrix m (about its head, in armature space)."""
    ax, deg = axis_angle(m)
    return {"axes": [(tuple(round(c, 6) for c in ax), round(deg, 4))]}


def about(p, pivot, m, to=None):
    """p turned by m about pivot, then carried so the pivot lands on `to` (default: stays put)."""
    q = geo.add(to or pivot, mvec(m, geo.sub(p, pivot)))
    return q


def mark(mb):
    return len(mb.verts)


def moved(mb, start, pivot, m, to=None):
    """Turn every vertex built since mark() by m about pivot (and carry the pivot to `to`)."""
    for i in range(start, len(mb.verts)):
        mb.verts[i] = about(mb.verts[i], pivot, m, to)


# ---------------------------------------------------------------- faces


def resting_lid(mb, base, fr, size, cover, tilt, upper, fsign, weights, part="lid", chamfer=0.42, aspect=1.0,
                depth=0.06, plate=0.006, lash=None, lash_w=0.06):
    """A resting lid over the top (upper) or bottom of an eye built with geo.eye (fr is the frame it
    returned): `cover` of the eye's height, its edge sloping `tilt` degrees (down toward the face's front
    when positive, with fsign +1 when the eye's u axis points forward). One closed prism from just in front
    of the eye back into the head, so its sides are the walls the style asks for (style.md: "Resting lids
    get those walls too") at 20 triangles instead of studkit.shark's 42. lash: a palette part for a thin
    dark line along its edge (12 more)."""
    if cover <= 0:
        return
    u, v, o, front = fr["u"], fr["v"], fr["o"], fr["front"]
    h = 1.02 * size
    w = h * aspect
    c = min(chamfer * h, 0.9 * w)
    outline = [(w - c, h), (w, h - c), (w, -(h - c)), (w - c, -h), (-(w - c), -h), (-w, -(h - c)),
               (-w, h - c), (-(w - c), h)]
    m = math.tan(math.radians(tilt)) * fsign
    e = h - cover * 2.0 * h if upper else -h + cover * 2.0 * h
    sign = 1.0 if upper else -1.0
    poly, cut = _clip(outline, lambda q: sign * (q[1] - (e - m * q[0])))
    if len(poly) < 3:
        return
    plane = geo.add(base, geo.mul(o, front + 0.001 + plate))

    def at(q):
        return geo.add(plane, geo.add(geo.mul(u, q[0]), geo.mul(v, q[1])))

    geo.prism(mb, [at(q) for q in poly], geo.mul(o, -(front + plate + depth)), weights, part, name="lid")
    if lash and cut:
        a, b = at(cut[0]), at(cut[1])
        d = geo.norm(geo.sub(b, a))
        n = geo.cross(o, d)
        if geo.dot(n, v) * sign < 0:
            n = geo.mul(n, -1.0)
        mid = geo.add(geo.mul(geo.add(a, b), 0.5), geo.add(geo.mul(o, 0.002), geo.mul(n, 0.25 * lash_w * size)))
        geo.box(mb, mid, (d, n, o), (math.dist(a, b) * 0.5, lash_w * 0.5 * size, 0.003), weights, lash, name="lid")


def glints(spots, look, lids, iris, fsign=1.0, margin=0.03):
    """Catchlights (x toward the front, y up, half size, as shares of the eye's size) moved clear of resting
    lids [(cover, tilt, upper)], as studkit.shark.Shark._glints does: a heavy lid over the glint leaves a
    dull, dead eye (style.md, "Glints stay clear of the lids")."""
    out = []
    for x, y, hs in spots:
        x *= fsign
        gx = look[0] + x
        for cover, tilt, upper in lids:
            if cover <= 0:
                continue
            m = math.tan(math.radians(tilt)) * fsign
            edge = (1.02 * (1.0 - 2.0 * cover) if upper else -1.02 * (1.0 - 2.0 * cover)) - m * gx
            if upper and look[1] + y + hs + margin > edge:
                y = max(edge - hs - margin - look[1], -iris + hs)
            elif not upper and look[1] + y - hs - margin < edge:
                y = min(edge + hs + margin - look[1], iris - hs)
        out.append((x, y, hs))
    return tuple(out)


# ---------------------------------------------------------------- plates


def raised_plate(mb, pts, normal, raise_, sink, weights, part, side_part=None, gap=0.0, name="plate"):
    """A plate laid on a surface: the polygon pts (on or near the surface, in order) flattened onto its own
    best-fit plane, shrunk `gap` studs toward its middle (so neighbours leave a groove between them), raised
    `raise_` along `normal` and with walls `sink` studs down into the surface. No bottom face: it's inside
    the surface (a turtle's scutes, a whale's barnacle plates). n-gon top + n wall quads."""
    c = geo.centroid(pts)
    n = geo.newell(pts)
    if geo.dot(n, normal) < 0:
        n = geo.mul(n, -1.0)
    flat = [geo.sub(p, geo.mul(n, geo.dot(geo.sub(p, c), n))) for p in pts]
    if gap:
        flat = [geo.add(c, geo.mul(geo.sub(p, c), max(0.2, 1.0 - gap / max(1e-6, geo.length(geo.sub(p, c))))))
                for p in flat]
    top = [geo.add(p, geo.mul(n, raise_)) for p in flat]
    low = [geo.sub(p, geo.mul(n, sink)) for p in flat]
    w = weights if callable(weights) else (lambda p: weights)
    ti = [mb.vert(p, w(p)) for p in top]
    li = [mb.vert(p, w(p)) for p in low]
    inside = geo.sub(c, geo.mul(n, 0.5 * sink))
    mb.face(ti, part, outward=n, prism=name)
    k = len(pts)
    for i in range(k):
        j = (i + 1) % k
        mb.face([ti[i], ti[j], li[j], li[i]], side_part or part, inside=inside, prism=name)
    return geo.add(c, geo.mul(n, raise_)), n


# ---------------------------------------------------------------- profiles


def bird_profile(w, h, zc):
    """A 7-point half section (a 14-point ring): rounder than body.fish_profile, cheaper than
    body.round_profile's 9, for a bird's small body. Segments top to bottom: back, upper side, side,
    lower side, belly side, belly."""
    return [(0.36 * w, zc + h), (0.76 * w, zc + 0.80 * h), (0.98 * w, zc + 0.36 * h), (w, zc - 0.12 * h),
            (0.90 * w, zc - 0.56 * h), (0.62 * w, zc - 0.88 * h), (0.28 * w, zc - h)]


def beak_profile(w, top, bottom):
    """A 4-point half section for a bill or beak: a rounded ridge on top, flat sides, a narrow underside."""
    d = top - bottom
    return [(0.50 * w, top), (w, top - 0.30 * d), (w, bottom + 0.18 * d), (0.55 * w, bottom)]


# ---------------------------------------------------------------- whales

_BOX = [(0.42, 1.00), (0.86, 0.95), (1.00, 0.66), (1.00, 0.18), (1.00, -0.30), (0.96, -0.66), (0.82, -0.92),
        (0.38, -1.00)]
_ROUND = [(0.34, 1.00), (0.70, 0.86), (0.94, 0.54), (1.00, 0.16), (0.99, -0.22), (0.90, -0.58), (0.66, -0.88),
          (0.30, -1.00)]
# Segment parts of whale_profile's half, top to bottom: back, upper flank, flank, mid flank, lower flank,
# belly side, belly.
WHALE_SEGMENTS = ("back", "flank", "flank", "flank", "flank", "belly", "belly")


def whale_profile(st):
    """An 8-point half section for a whale, from a chamfered box (st["sq"] = 1: a sperm whale's head) to a
    round body (0). Station keys: w (half width), h (half height), zc, sq."""
    w, h, zc, sq = st["w"], st["h"], st["zc"], st.get("sq", 0.0)
    return [(w * (a * sq + c * (1.0 - sq)), zc + h * (b * sq + d * (1.0 - sq)))
            for (a, b), (c, d) in zip(_BOX, _ROUND)]


def surface_axes(n):
    """Two unit axes square to n: one level (along the surface, roughly along y), one up the surface."""
    a = geo.norm(geo.cross(n, (0.0, 0.0, 1.0))) if abs(n[2]) < 0.95 else (1.0, 0.0, 0.0)
    b = geo.cross(n, a)
    return a, b


def annulus(mb, c, n, r_out, r_in, weights, part, segments=8, lift=0.04, name="scar"):
    """A flat ring laid on a surface at c (normal n): a sucker scar from a giant squid's arm. One face per
    segment, facing out; `lift` above the skin."""
    a, b = surface_axes(n)
    c = geo.add(c, geo.mul(n, lift))
    outer, inner = [], []
    for k in range(segments):
        t = 2.0 * math.pi * (k + 0.5) / segments
        d = geo.add(geo.mul(a, math.cos(t)), geo.mul(b, math.sin(t)))
        outer.append(mb.vert(geo.add(c, geo.mul(d, r_out)), weights))
        inner.append(mb.vert(geo.add(c, geo.mul(d, r_in)), weights))
    for k in range(segments):
        j = (k + 1) % segments
        mb.face([outer[k], outer[j], inner[j], inner[k]], part, outward=n, prism=name)


def ridge(mb, path, width, height, weights, part, sink=0.1, name="ridge"):
    """A raised ridge laid along a path on a surface: path is [(point, normal)]; one box per stretch, each
    `width` wide and standing `height` proud (sunk `sink` into the skin): wrinkles, scars, a jagged spine."""
    w = weights if callable(weights) else (lambda p: weights)
    for (a, na), (b, nb) in zip(path, path[1:]):
        c = geo.lerp(a, b, 0.5)
        n = geo.norm(geo.add(na, nb))
        d = geo.norm(geo.sub(b, a))
        across = geo.norm(geo.cross(n, d))
        n = geo.cross(d, across)
        if geo.dot(n, na) < 0:
            n = geo.mul(n, -1.0)
        half = (0.5 * math.dist(a, b) + 0.35 * width, 0.5 * width, 0.5 * (height + sink))
        geo.box(mb, geo.add(c, geo.mul(n, 0.5 * (height - sink))), (d, across, n), half, w(c), part, name=name)


def tiled_box(mb, center, axes, half, weights, part, tile, skip=(), name="box"):
    """geo.box with every face cut into a grid of pieces no bigger than `tile`, so a big block on shared stud
    tiles doesn't stretch its tile's studs (a temple's plinth, a roof slab). skip: faces to leave out, as
    "-w" (the bottom), "+u" and so on."""
    u, v, w = axes
    hs = dict(zip("uvw", half))
    ax = dict(u=u, v=v, w=w)
    wt = weights if callable(weights) else (lambda p: weights)
    for a in "uvw":
        b, c = [k for k in "uvw" if k != a]
        for sgn in (1, -1):
            if ("+" if sgn > 0 else "-") + a in skip:
                continue
            nb = max(1, math.ceil(2 * hs[b] / tile - 1e-6))
            nc = max(1, math.ceil(2 * hs[c] / tile - 1e-6))
            out = geo.mul(ax[a], sgn)
            base = geo.add(center, geo.mul(ax[a], sgn * hs[a]))
            grid = [[mb.vert(p, wt(p)) for p in [
                geo.add(base, geo.add(geo.mul(ax[b], hs[b] * (2 * i / nb - 1)), geo.mul(ax[c], hs[c] * (2 * j / nc - 1))))
                for j in range(nc + 1)]] for i in range(nb + 1)]
            for i in range(nb):
                for j in range(nc):
                    mb.face([grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]], part, outward=out,
                            prism=name)
