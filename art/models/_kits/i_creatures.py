"""Shared geometry for build helper I's creatures (2026-10-31): the volt-jelly, electric eel, stingray,
lionfish and shark-brute. Plain Python on studkit's geo, so estimate.py runs it without Blender.

A recipe imports it with:

    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
    import i_creatures as K

What's here, and why it isn't in studkit yet (each is a candidate to fold in):
- tube():   a continuous tube along a polyline with mitred joints. geo.limb caps every segment (4 extra
            triangles a joint) and pinches or gaps at sharp turns; a zig-zag lightning tentacle, a coiled
            wire, a whip tail or a spine needs neither.
- sheet():  a two-sided strip between two rows of points (membranes, ribbon fins, kelp), with the back
            side on its own vertices so no two faces share all their vertices.
- plate():  a flat plate from any outline, concave too (a zig-zag mouth, a lightning bolt), with walls
            whose winding comes from the outline, not from a centre point that a concave outline can
            put outside itself; no back face, since it sits in the skin.
- plate_eye(): geo.eye's stack of plates without back faces or caps nobody sees: about 30% cheaper,
            for NPC budgets.
- rest_lid(): a resting lid that covers the top of an eye down to a tilted line (heavy, smug or
            frowning), as a thin plate with walls, like geo.eyelid but static, at any height and slant.
- octa():   an octahedron: a bead, a crystal or a barnacle's cap in 8 triangles.
"""
import inspect
import math

from studkit import geo


def _w(weights):
    """A weight function that takes (point, index), from a dict, fn(point) or fn(point, index)."""
    if not callable(weights):
        return lambda p, i=0: weights
    try:
        n = len([q for q in inspect.signature(weights).parameters.values()
                 if q.kind in (q.POSITIONAL_ONLY, q.POSITIONAL_OR_KEYWORD) and q.default is q.empty])
    except (TypeError, ValueError):
        n = 2
    return weights if n >= 2 else (lambda p, i=0: weights(p))


def axes(n, ref):
    """Two unit axes square to n, the first as close to ref as it can be."""
    a = geo.sub(ref, geo.mul(n, geo.dot(ref, n)))
    if geo.length(a) < 1e-4:
        alt = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)
        a = geo.sub(alt, geo.mul(n, geo.dot(alt, n)))
    a = geo.norm(a)
    return a, geo.cross(n, a)


# ---------------------------------------------------------------- tubes

def tube_rings(pts, radii, sides=4, ref=(0.0, 0.0, 1.0), phase=45.0, flat=1.0, refs=None):
    """The rings of tube(): one per point, square to the path at the ends and on the bisector of each
    joint, stretched across the turn by 1 / cos(half the turn) so the tube keeps its thickness."""
    n = len(pts)
    rings = []
    for i in range(n):
        stretch = None
        if i == 0:
            nrm = geo.norm(geo.sub(pts[1], pts[0]))
        elif i == n - 1:
            nrm = geo.norm(geo.sub(pts[-1], pts[-2]))
        else:
            d0 = geo.norm(geo.sub(pts[i], pts[i - 1]))
            d1 = geo.norm(geo.sub(pts[i + 1], pts[i]))
            nrm = geo.norm(geo.add(d0, d1))
            if geo.length(nrm) < 1e-6:
                nrm = d1
            b = geo.sub(d1, d0)
            if geo.length(b) > 1e-6:
                c = max(0.4, geo.dot(nrm, d1))  # cos(half the turn): a turn past ~130 degrees is clamped
                stretch = (geo.norm(b), 1.0 / c)
        a, c2 = axes(nrm, refs[i] if refs else ref)
        r = radii[i]
        ring = []
        for s in range(sides):
            ang = math.radians(phase + 360.0 * s / sides)
            q = geo.add(geo.mul(a, math.cos(ang) * r), geo.mul(c2, math.sin(ang) * r * flat))
            if stretch:
                b, k = stretch
                q = geo.add(q, geo.mul(b, (k - 1.0) * geo.dot(q, b)))
            ring.append(geo.add(pts[i], q))
        rings.append(ring)
    return rings


def tube(mb, pts, radii, weights, part, sides=4, ref=(0.0, 0.0, 1.0), phase=45.0, caps=(True, True),
         part_fn=None, flat=1.0, refs=None, name="tube"):
    """A continuous tube through the polyline pts with radius radii[i] at each point. ref keeps the
    section's corners facing one way along the path (refs, one per point, when the path turns about
    it); phase 45 sets a square section on its corners. flat squashes it into a ribbon. weights: a
    dict or fn(point, i). part_fn(i) names segment i (bands); caps close the ends.
    2 * sides triangles a segment, plus sides - 2 a cap."""
    w = _w(weights)
    rings = tube_rings(pts, radii, sides, ref, phase, flat, refs)
    rows = [[mb.vert(p, w(p, i)) for p in ring] for i, ring in enumerate(rings)]
    for i in range(len(pts) - 1):
        inside = geo.lerp(pts[i], pts[i + 1], 0.5)
        part_i = part_fn(i) if part_fn else part
        for s in range(sides):
            t = (s + 1) % sides
            mb.face([rows[i][s], rows[i][t], rows[i + 1][t], rows[i + 1][s]], part_i, inside=inside, prism=name)
    if caps[0]:
        mb.face(rows[0], part_fn(0) if part_fn else part, inside=pts[1], prism=name)
    if caps[1]:
        mb.face(rows[-1], part_fn(len(pts) - 2) if part_fn else part, inside=pts[-2], prism=name)
    return rings


def zigzag(top, bottom, steps, amp, side, jog=0.28, wobble=None):
    """A lightning bolt's path from top to bottom: long strokes that lean toward `side`, each followed by a
    short jog back, so it reads as a bolt, not a wave. amp is how far the strokes swing out; wobble, one
    factor per stroke, varies them. Returns the points."""
    units = steps + (steps - 1) * jog
    pts = [top]
    t = 0.0
    for k in range(steps):
        f = wobble[k] if wobble else 1.0
        t += 1.0 / units
        pts.append(geo.add(geo.lerp(top, bottom, t), geo.mul(side, amp * f)))
        if k < steps - 1:
            t += jog / units
            pts.append(geo.add(geo.lerp(top, bottom, t), geo.mul(side, -amp * 0.55 * f)))
    return pts


# ---------------------------------------------------------------- sheets and plates

def sheet(mb, a, b, weights, part, two_sided=True, part_fn=None, name="sheet"):
    """A strip between two rows of points (same count): a membrane, a ribbon fin, a strand of kelp.
    Two-sided by default: each quad twice, facing both ways, the back on its own vertices.
    part_fn(k) names quad k. 2 triangles a quad a side."""
    w = _w(weights)
    sides = (1, -1) if two_sided else (1,)
    for sgn in sides:
        va = [mb.vert(p, w(p, k)) for k, p in enumerate(a)]
        vb = [mb.vert(p, w(p, k)) for k, p in enumerate(b)]
        for k in range(len(a) - 1):
            quad = [va[k], va[k + 1], vb[k + 1], vb[k]]
            n = geo.newell([a[k], a[k + 1], b[k + 1], b[k]])
            mb.face(quad, part_fn(k) if part_fn else part, outward=geo.mul(n, sgn), prism=name)


def fan_sheet(mb, root, edge, weights, part, two_sided=True, part_fn=None, name="fan"):
    """A fan: triangles from one root point to each pair of neighbouring edge points (a membrane fanned
    between rays). part_fn(k) names triangle k."""
    w = _w(weights)
    sides = (1, -1) if two_sided else (1,)
    for sgn in sides:
        r = mb.vert(root, w(root, 0))
        ve = [mb.vert(p, w(p, k)) for k, p in enumerate(edge)]
        for k in range(len(edge) - 1):
            n = geo.newell([root, edge[k], edge[k + 1]])
            mb.face([r, ve[k], ve[k + 1]], part_fn(k) if part_fn else part, outward=geo.mul(n, sgn), prism=name)


def plate(mb, outline, normal, depth, weights, part, back=False, wall_part=None, skip=(), name="plate"):
    """A flat plate standing `depth` along `normal` from a planar outline (its back, sunk into the skin):
    a front face, and walls whose winding comes from the outline itself, so a concave outline (a zig-zag
    mouth, a bolt) keeps every wall facing out. back=True closes the back too. skip lists walls to leave
    out (edge k runs from outline[k] to outline[k + 1]): the ends of overlapping strokes, which hide."""
    w = _w(weights)
    n = geo.norm(normal)
    ccw = geo.dot(geo.newell(outline), n) > 0
    front = [geo.add(p, geo.mul(n, depth)) for p in outline]
    bi = [mb.vert(p, w(p, 0)) for p in outline]
    fi = [mb.vert(p, w(p, 0)) for p in front]
    m = len(outline)
    for k in range(m):
        if k in skip:
            continue
        j = (k + 1) % m
        e = geo.sub(outline[j], outline[k])
        out = geo.cross(e, n) if ccw else geo.cross(n, e)
        mb.face([bi[k], bi[j], fi[j], fi[k]], wall_part or part, outward=out, prism=name)
    mb.face(fi, part, outward=n, prism=name)
    if back:
        mb.face(bi, part, outward=geo.mul(n, -1.0), prism=name)
    return front


def polygon(center, u, v, pts2):
    """2D points (along u, v) to 3D, around center."""
    return [geo.add(center, geo.add(geo.mul(u, x), geo.mul(v, y))) for x, y in pts2]


def rounded(hw, hh, chamfer, sides=8):
    """A rounded rectangle's outline in 2D: an octagon (sides=8) or a hexagon with flat top and bottom
    (sides=6), half width hw, half height hh."""
    if sides == 6:
        c = min(chamfer, hw * 0.9)
        return [(hw - c, hh), (hw, 0.0), (hw - c, -hh), (-(hw - c), -hh), (-hw, 0.0), (-(hw - c), hh)]
    c = min(chamfer, hw * 0.9, hh * 0.9)
    return [(hw - c, hh), (hw, hh - c), (hw, -(hh - c)), (hw - c, -hh),
            (-(hw - c), -hh), (-hw, -(hh - c)), (-hw, hh - c), (-(hw - c), hh)]


def eye_frame(out, up, slant=0.0):
    o = geo.norm(out)
    v = geo.norm(geo.sub(up, geo.mul(o, geo.dot(up, o))))
    u = geo.cross(v, o)
    if slant:
        a = math.radians(slant)
        u, v = geo.add(geo.mul(u, math.cos(a)), geo.mul(v, math.sin(a))), geo.sub(geo.mul(v, math.cos(a)),
                                                                                 geo.mul(u, math.sin(a)))
    return u, v, o


def plate_eye(mb, center, out, up, size, weights, parts=("eye_white", "eye_iris", "eye_pupil", "eye_hi"),
              iris=0.68, pupil=0.40, look=(0.0, 0.0), highlights=((0.24, 0.26, 0.14),), depth=0.05,
              layer=0.006, chamfer=0.42, sides=8, aspect=1.0, slant=0.0, pupil_aspect=1.0, moving_weights=None,
              ring=None, pupil_sides=None):
    """geo.eye's look (white, iris, optional ring, pupil, catchlights) from open plates: front faces and
    walls, no back faces. center sits a little inside the skin; the white's front is `depth` out along
    `out`. Returns the frame dict(u, v, o, front, aspect) like geo.eye."""
    u, v, o = eye_frame(out, up, slant)
    mw = moving_weights or weights
    d = depth
    stack = [(parts[0], 1.0, (0.0, 0.0), weights, aspect), (parts[1], iris, look, mw, 1.0)]
    if ring:
        stack.append((ring[1], iris * ring[0], look, mw, 1.0))
    stack.append((parts[2], pupil, look, mw, pupil_aspect))
    for part, frac, (lx, ly), w, asp in stack:
        if not part:
            continue
        c = geo.add(center, geo.add(geo.mul(u, lx * size), geo.mul(v, ly * size)))
        hs = size * frac
        if part == parts[2] and pupil_sides == 4:
            outline = polygon(c, u, v, [(hs * asp, hs), (-hs * asp, hs), (-hs * asp, -hs), (hs * asp, -hs)])
        else:
            outline = polygon(c, u, v, rounded(hs * asp, hs, hs * chamfer * min(1.0, asp), sides))
        plate(mb, outline, o, d, w, part, name="eye")
        d += layer
    if parts[3]:
        for hx, hy, hs in highlights:
            c = geo.add(center, geo.add(geo.mul(u, (look[0] + hx) * size), geo.mul(v, (look[1] + hy) * size)))
            sq = polygon(c, u, v, [(hs * size, hs * size), (-hs * size, hs * size), (-hs * size, -hs * size),
                                   (hs * size, -hs * size)])
            plate(mb, sq, o, d - layer * 0.5 + layer, mw, parts[3], name="eye")
        d += layer
    return dict(u=u, v=v, o=o, front=d, aspect=aspect, center=center, size=size)


def _clip(poly, a, b, c):
    """The part of a 2D polygon where a*x + b*y >= c."""
    out = []
    m = len(poly)
    for k in range(m):
        p, q = poly[k], poly[(k + 1) % m]
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp >= 0:
            out.append(p)
        if (fp >= 0) != (fq >= 0):
            t = fp / (fp - fq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def rest_lid(mb, frame, weights, cover=0.35, tilt=0.0, part="lid", lash="lash", grow=1.06, lift=0.004,
             thick=0.008, back=0.05, lower=False, chamfer=0.42, sides=8, lash_w=0.07):
    """A resting lid over the top (or, lower=True, the bottom) of an eye built by plate_eye or geo.eye:
    its outline clipped by a line `cover` of the eye's height in from the edge, tilted `tilt` degrees
    (positive drops the line toward the eye's +u side), as a thin plate just in front of the eye with
    walls back into the head, and a dark lash along its edge. Heavy is sleepy or unimpressed, tilted
    down toward the snout is a frown, a raised lower lid is smug or happy."""
    u, v, o = frame["u"], frame["v"], frame["o"]
    size, asp = frame["size"] * grow, frame.get("aspect", 1.0)
    outline = rounded(size * asp, size, size * chamfer, sides)
    s = -1.0 if lower else 1.0
    t = math.tan(math.radians(tilt))
    # Keep the side of the line toward the covered edge: s * (y + t * x) >= (1 - 2 * cover) * size.
    edge = (1.0 - 2.0 * cover) * size
    pts2 = _clip(outline, s * t, s * 1.0, edge)
    if len(pts2) < 3:
        return
    c = geo.add(frame["center"], geo.mul(o, frame["front"] + lift))
    front = polygon(geo.add(c, geo.mul(o, thick)), u, v, pts2)
    deep = polygon(geo.add(frame["center"], geo.mul(o, -back)), u, v, pts2)
    edge_pts = polygon(c, u, v, pts2)
    w = _w(weights)
    fv = [mb.vert(p, w(p, 0)) for p in front]
    dv = [mb.vert(p, w(p, 0)) for p in deep]
    ev = [mb.vert(p, w(p, 0)) for p in edge_pts]
    m = len(pts2)
    ccw = geo.dot(geo.newell(front), o) > 0
    for k in range(m):
        j = (k + 1) % m
        e = geo.sub(front[j], front[k])
        out = geo.cross(e, o) if ccw else geo.cross(o, e)
        on_line = all(abs(s * (t * pts2[q][0] + pts2[q][1]) - edge) < 1e-6 for q in (k, j))
        if on_line:
            # the closing edge: only the lid's own thickness, so it stays thin
            mb.face([ev[k], ev[j], fv[j], fv[k]], part, outward=out, prism="lid")
        else:
            # walls from inside the head up to the plate's face
            mb.face([dv[k], dv[j], fv[j], fv[k]], part, outward=out, prism="lid")
    mb.face(fv, part, outward=o, prism="lid")
    if lash:
        # the lash: a dark strip along the clipped edge (the two points the clip made), on the plate
        ends = [p for p in pts2 if abs(s * (t * p[0] + p[1]) - edge) < 1e-6]
        if len(ends) >= 2:
            (x0, y0), (x1, y1) = ends[0], ends[-1]
            half = 0.5 * math.hypot(x1 - x0, y1 - y0) * 0.97
            ang = math.atan2(y1 - y0, x1 - x0)
            hl = lash_w * size * 0.5
            xc, yc = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
            # step in toward the covered edge, so the lash lies on the lid
            nx, ny = -math.sin(ang), math.cos(ang)
            if (nx * 0.0 + ny * s) < 0:
                nx, ny = -nx, -ny
            xc, yc = xc + nx * hl, yc + ny * hl
            lu = geo.add(geo.mul(u, math.cos(ang)), geo.mul(v, math.sin(ang)))
            lv = geo.cross(o, lu)
            lc = geo.add(c, geo.add(geo.mul(u, xc), geo.mul(v, yc)))
            sq = polygon(lc, lu, lv, [(half, hl), (-half, hl), (-half, -hl), (half, -hl)])
            plate(mb, sq, o, thick + 0.003, w, lash, name="lid")


def octa(mb, center, r, weights, part, up=(0.0, 0.0, 1.0), stretch=1.0, name="octa"):
    """An octahedron (8 triangles): a charged bead, a crystal, a barnacle's cap."""
    w = _w(weights)
    a, b = axes(geo.norm(up), (1.0, 0.0, 0.0))
    n = geo.norm(up)
    tips = [geo.add(center, geo.mul(n, r * stretch)), geo.add(center, geo.mul(n, -r * stretch))]
    eq = [geo.add(center, geo.mul(d, r)) for d in (a, b, geo.mul(a, -1.0), geo.mul(b, -1.0))]
    vt = [mb.vert(p, w(p, 0)) for p in tips]
    ve = [mb.vert(p, w(p, 0)) for p in eq]
    for k in range(4):
        j = (k + 1) % 4
        mb.face([vt[0], ve[k], ve[j]], part, inside=center, prism=name)
        mb.face([vt[1], ve[j], ve[k]], part, inside=center, prism=name)


def cone(mb, base, tip, r, weights, part, sides=5, ref=(0.0, 0.0, 1.0), tip_r=0.0, tip_part=None, cap=False,
         name="cone"):
    """A cone (or, with tip_r, a frustum) from a base centre to a tip: a spike, a claw, a barnacle.
    sides * 1 (or 2 with tip_r) triangles, plus a flat top with tip_r."""
    w = _w(weights)
    d = geo.norm(geo.sub(tip, base))
    a, b = axes(d, ref)
    ring = [geo.add(base, geo.add(geo.mul(a, r * math.cos(2 * math.pi * k / sides)),
                                  geo.mul(b, r * math.sin(2 * math.pi * k / sides)))) for k in range(sides)]
    vr = [mb.vert(p, w(p, 0)) for p in ring]
    inside = geo.lerp(base, tip, 0.3)
    if tip_r > 0:
        top = [geo.add(tip, geo.add(geo.mul(a, tip_r * math.cos(2 * math.pi * k / sides)),
                                    geo.mul(b, tip_r * math.sin(2 * math.pi * k / sides)))) for k in range(sides)]
        vt = [mb.vert(p, w(p, 0)) for p in top]
        for k in range(sides):
            j = (k + 1) % sides
            mb.face([vr[k], vr[j], vt[j], vt[k]], part, inside=inside, prism=name)
        mb.face(vt, tip_part or part, inside=inside, prism=name)
    else:
        vt = mb.vert(tip, w(tip, 0))
        for k in range(sides):
            j = (k + 1) % sides
            mb.face([vr[k], vr[j], vt], part, inside=inside, prism=name)
    if cap:
        mb.face(vr, part, inside=tip, prism=name)
