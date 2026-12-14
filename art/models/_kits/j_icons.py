"""Icon props for the HUD (2026-11-07): small stud models rendered as the HUD's icons, the way the fish
thumbnails are renders of their models. The user: "make the icons as stud models instead, like how the fish
are". They're render-only: nothing here is exported for the game or uploaded (AGENTS.md, Uploading to Roblox).

Every icon is built +Z up with its front facing -Y, about 2 studs tall, on one Body bone, so they share one
camera and come out the same size. Plain Python on studkit, like the other kits.
"""
import math
import os
import sys

from studkit import geo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import c_subs  # noqa: E402
import i_creatures  # noqa: E402

BODY = {"Body": 1.0}
BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -1.0, 0)),
    dict(name="Body", head=(0, 0, 0), tail=(0, 0, 1.0), parent="Root"),
]
CAMERA = dict(lens=50, size=(800, 560), sun=3.4, ambient=1.0)

FIELD = dict(size=0.12, gap=0.05, fill=(0.55, 1.0), drop=0.1)

SCALE = 0.85
"""Icons are drawn about 2 studs tall and built at 0.85 of that, so a 256 map keeps studs over 4.5 px."""


def done(mb):
    """Scale the finished icon to its built size (call at the end of build)."""
    geo.scale_mesh(mb, SCALE)


def studs(chance=1.0, alpha=(0.7, 0.95), **field):
    """A stud field on a part's plates, at the one stud size every model shares."""
    return dict(field=dict(FIELD, chance=chance, **field), alpha=alpha)


def hero(turn=-30.0, focus=(0.0, 0.0, 1.0), distance=7.2, height=3.4):
    """The icon shot: three-quarters from the front and a little above, the same for every icon."""
    return dict(pose={"Root": (0, 0, turn)}, focus=geo.mul(focus, SCALE),
                camera=dict(distance=distance * SCALE, height=height * SCALE), phone_px=(96, 48))


def frame(axis):
    """Unit axes (u, v, w) with w along `axis`."""
    w = geo.norm(axis)
    ref = (0.0, 0.0, 1.0) if abs(w[2]) < 0.9 else (1.0, 0.0, 0.0)
    u = geo.norm(geo.cross(ref, w))
    v = geo.cross(w, u)
    return u, v, w


def rrect(hw, hh, c):
    """A rounded rectangle's octagon, as 2D points."""
    c = min(c, hw * 0.9, hh * 0.9)
    return [(hw - c, hh), (hw, hh - c), (hw, -(hh - c)), (hw - c, -hh),
            (-(hw - c), -hh), (-hw, -(hh - c)), (-hw, hh - c), (-(hw - c), hh)]


def ngon(r, n, phase=0.5, rx=None):
    """A regular polygon (an ellipse with rx), as 2D points."""
    return [((rx if rx is not None else r) * math.cos(2 * math.pi * (k + phase) / n),
             r * math.sin(2 * math.pi * (k + phase) / n)) for k in range(n)]


def plate(mb, pts2, origin, u, v, w, depth, part, top=None, bottom=None, weights=BODY, name="plate"):
    """The 2D outline pts2 in the (u, v) plane at origin, extruded `depth` along w, centred on origin.
    `top` paints the face on the +w side, `bottom` the -w side."""
    base = [geo.add(origin, geo.add(geo.add(geo.mul(u, x), geo.mul(v, y)), geo.mul(w, -depth * 0.5)))
            for x, y in pts2]
    return geo.prism(mb, base, geo.mul(w, depth), weights, part, part_top=top, part_bottom=bottom, name=name)


def cplate(mb, pts2, origin, u, v, w, depth, part, weights=BODY, name="cplate"):
    """plate() for a concave outline (serrations, notches): walls wound from the outline itself."""
    base = [geo.add(origin, geo.add(geo.add(geo.mul(u, x), geo.mul(v, y)), geo.mul(w, -depth * 0.5)))
            for x, y in pts2]
    return i_creatures.plate(mb, base, w, depth, weights, part, back=True, name=name)


def rbox(mb, center, half, part, chamfer=0.12, top=None, bottom=None, axes=None, name="box"):
    """A box with its four edges round w chamfered; axes (u, v, w) default to X, Y, Z."""
    u, v, w = axes or ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
    return plate(mb, rrect(half[0], half[1], chamfer), center, u, v, w, 2 * half[2], part, top=top,
                 bottom=bottom, name=name)


def cyl(mb, center, axis, r, length, part, sides=10, top=None, bottom=None, rx=None, name="cyl"):
    """A polygon cylinder along `axis`; `top` paints the end toward +axis."""
    u, v, w = frame(axis)
    return plate(mb, ngon(r, sides, rx=rx), center, u, v, w, length, part, top=top, bottom=bottom, name=name)


def ball(mb, c, r, part, lats=(60, 30, 0, -30, -60), sides=10, squash=1.0, name="ball"):
    """A faceted ball."""
    rings = c_subs.sphere(c, r, lats, sides, squash=squash)
    geo.loft(mb, rings, lambda p, i: BODY, lambda i, j, pts: part, caps=(False, False), name=name)
    c_subs.cone_tip(mb, rings[0], (c[0], c[1], c[2] + r * squash), BODY, part, name=name)
    c_subs.cone_tip(mb, rings[-1], (c[0], c[1], c[2] - r * squash), BODY, part, name=name)


def frustum(mb, base, axis, length, radii, part, top_part=None, sides=12, name="frustum"):
    """Rings of `radii` along `axis`, closed at the top in a flat cap and at the base by a disc."""
    c_subs.spike(mb, base, axis, length, radii, sides, BODY, part, tip_part=top_part or part, flat=True, name=name)
    cyl(mb, geo.add(base, geo.mul(geo.norm(axis), 0.02)), axis, radii[0] * 0.98, 0.04, part, sides=sides,
        name=name + "_floor")


def tube(mb, pts, r, part, sides=6, ref=(0.0, 1.0, 0.0), caps=(True, True), name="tube"):
    """A round-ish tube through a polyline (a handle, a cord)."""
    i_creatures.tube(mb, pts, [r] * len(pts), BODY, part, sides=sides, ref=ref, phase=0.0, caps=caps, name=name)


def arc(center, radius, a0, a1, n, u=(1.0, 0.0, 0.0), v=(0.0, 0.0, 1.0)):
    """Points on a circular arc from a0 to a1 degrees in the (u, v) plane."""
    out = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        out.append(geo.add(center, geo.add(geo.mul(u, radius * math.cos(a)), geo.mul(v, radius * math.sin(a)))))
    return out


def turned(a_deg):
    """Axes for something lying flat, turned a_deg about Z."""
    a = math.radians(a_deg)
    return (math.cos(a), math.sin(a), 0.0), (-math.sin(a), math.cos(a), 0.0), (0.0, 0.0, 1.0)


FRONT = ((1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0))
"""Axes for an outline drawn in X (across) and Z (up), extruded toward the camera (-Y)."""
