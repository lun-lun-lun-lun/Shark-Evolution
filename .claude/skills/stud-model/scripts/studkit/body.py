"""Lofted bodies: stations along Y, each with a cross-section profile.

A profile function takes one station dict and returns the +X half of the cross
section as (x, z) points from the top centre line to the bottom centre line.
`ring_from_half` mirrors it into a closed ring. The ring order is:
+X side top to bottom, bottom face, -X side bottom to top, top face.
"""
import math

from . import geo


def ledge_profile(w, h, zc, ledge=0.06):
    """Chamfered body section with a small countershading ledge.

    Points: top edge, upper chamfer, side top, side bottom (the colour line),
    ledge, lower flank, bottom edge. The ledge is a short step inward at the
    colour line, so the belly reads as a separate plate.
    """
    ledge = min(ledge, 0.12 * w)
    return [
        (0.42 * w, zc + h),
        (0.86 * w, zc + 0.60 * h),
        (w, zc + 0.22 * h),
        (w, zc - 0.22 * h),
        (w - ledge, zc - 0.22 * h - ledge * 0.6),
        (0.80 * w, zc - 0.62 * h),
        (0.40 * w, zc - h),
    ]


# Part names for each segment of a 7-point ledge_profile half, top to bottom.
LEDGE_SEGMENT_PARTS = ("body", "body", "body", "ledge", "belly", "belly")


def round_profile(w, h, zc, ledge=0.06, line=-0.20):
    """A rounder version of ledge_profile (9 points per half): still faceted,
    but with two chamfers above and below the widest line, so the body reads as
    soft and friendly while fins and teeth carry the sharp shapes. line is the
    height of the ledge, the colour line, as a share of h from the middle:
    varied along a body, it waves rather than running straight (-0.45 to
    0.06)."""
    ledge = min(ledge, 0.12 * w)
    line = max(-0.45, -0.56 + 0.6 * ledge / max(h, 1e-6), min(0.06, line))  # the ledge stays above the belly
    return [
        (0.34 * w, zc + h),
        (0.68 * w, zc + 0.86 * h),
        (0.92 * w, zc + 0.56 * h),
        (w, zc + 0.18 * h),
        (w, zc + line * h),
        (w - ledge, zc + line * h - ledge * 0.6),
        (0.86 * w, zc - 0.58 * h),
        (0.62 * w, zc - 0.86 * h),
        (0.30 * w, zc - h),
    ]


# Part names for each segment of a 9-point round_profile half, top to bottom.
ROUND_SEGMENT_PARTS = ("body", "body", "body", "body", "ledge", "belly", "belly", "belly")


def fish_profile(w, h, zc):
    """A laterally flattened section for fish (5 points per half): a narrow back,
    one tall flat flank plate and a chamfered belly. Studs keep one size on every
    model (user, 2026-10-30), so a small fish needs big plates to carry any: the
    flank is a single face about 1.1 * h tall. Cheap, too: 20 triangles per gap."""
    return [
        (0.35 * w, zc + h),
        (0.90 * w, zc + 0.62 * h),
        (0.90 * w, zc - 0.50 * h),
        (0.60 * w, zc - 0.88 * h),
        (0.25 * w, zc - h),
    ]


# Part names for each segment of a 5-point fish_profile half, top to bottom.
FISH_SEGMENT_PARTS = ("back", "body", "belly", "belly")


def refine(stations, half_fn, tile):
    """Finer stations and profile segments for a big model whose plates use
    shared stud tiles (toolkit.md, `STUD_TILES`). Each tiled quad shows one whole
    tile, so its sides should be about `tile` studs long.

    Returns (stations, counts, seg_map): the stations with extra ones
    interpolated wherever a gap along Y is longer than `tile`; how many pieces
    each segment of the half profile is cut into (the same at every station, so
    every ring has the same number of points); and, for each refined segment,
    the original segment it came from. Pass counts to refine_half."""
    out = [stations[0]]
    for a, b in zip(stations, stations[1:]):
        # abs: stations listed tail first (descending y) were silently left uncut (2026-10-31)
        n = max(1, math.ceil(abs(b["y"] - a["y"]) / tile - 1e-6))
        for k in range(1, n + 1):
            t = k / n
            out.append({key: a[key] + (b[key] - a[key]) * t if isinstance(a.get(key), (int, float))
                        and isinstance(b.get(key), (int, float)) else b.get(key, a.get(key))
                        for key in b})
    segs = len(half_fn(out[0])) - 1
    counts = [1] * segs
    for st in out:
        half = half_fn(st)
        for k in range(segs):
            length = math.hypot(half[k + 1][0] - half[k][0], half[k + 1][1] - half[k][1])
            counts[k] = max(counts[k], math.ceil(length / tile - 1e-6))
    seg_map = [k for k in range(segs) for _ in range(counts[k])]
    return out, counts, seg_map


def centre_pieces(x, tile):
    """Extra points per side to cut a face 2x wide across the centre line into
    an odd number of pieces no wider than `tile` (odd, so none ends on the
    centre line, where the two halves would meet in a zero-width face)."""
    m = max(1, math.ceil(2.0 * x / tile - 1e-6))
    if m % 2 == 0:
        m += 1
    return (m - 1) // 2


def refine_caps(stations, half_fn, tile):
    """(top, bottom): the extra points per side refine_half needs to cut the
    faces across the top and bottom centre lines into tile-sized pieces. A
    ring's top and bottom faces each span both halves, so refine's segment
    cuts never reach them; on a big model they stretched one tile's studs up
    to 2.8 times (2026-10-31, when the tiers were spread out)."""
    top = bottom = 0
    for st in stations:
        half = half_fn(st)
        top = max(top, centre_pieces(half[0][0], tile))
        bottom = max(bottom, centre_pieces(half[-1][0], tile))
    return top, bottom


def refine_half(half, counts, caps=(0, 0)):
    """Cut each segment k of a half profile into counts[k] equal pieces, and,
    with caps=(top, bottom) from refine_caps, add points along the top and
    bottom centre faces so they're cut too."""
    out = [half[0]]
    for k, n in enumerate(counts):
        (x0, z0), (x1, z1) = half[k], half[k + 1]
        out += [(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n) for i in range(1, n + 1)]
    top, bottom = caps
    if top:
        (x0, z0), m = out[0], 2 * top + 1
        out = [(x0 * (2 * i - 1) / m, z0) for i in range(1, top + 1)] + out
    if bottom:
        (x1, z1), m = out[-1], 2 * bottom + 1
        out = out + [(x1 * (2 * i - 1) / m, z1) for i in range(bottom, 0, -1)]
    return out


def ring_from_half(half, y):
    right = [(x, y, z) for x, z in half]
    left = [(-x, y, z) for x, z in reversed(half)]
    return right + left


def ring_edge(j, half_count, caps=(0, 0)):
    """Classify edge j of a mirrored ring: ("top"|"bottom"|"side", segment
    index). With caps=(top, bottom) (refine_half), the extra pieces of the top
    and bottom faces are "top" and "bottom" too, and side segments count from
    the first real one."""
    n = half_count
    top, bottom = caps
    if j == n - 1:
        return "bottom", -1
    if j == 2 * n - 1:
        return "top", -1
    e = j if j < n - 1 else 2 * n - 2 - j
    if e < top:
        return "top", -1
    if e >= n - 1 - bottom:
        return "bottom", -1
    return "side", e - top


class Body:
    """Stations along Y plus a profile function, with surface queries."""

    def __init__(self, stations, half_fn):
        self.stations = sorted(stations, key=lambda s: s["y"])
        self.half_fn = half_fn

    def params_at(self, y):
        st = self.stations
        if y <= st[0]["y"]:
            return dict(st[0], y=y)
        if y >= st[-1]["y"]:
            return dict(st[-1], y=y)
        for a, b in zip(st, st[1:]):
            if a["y"] <= y <= b["y"]:
                t = (y - a["y"]) / (b["y"] - a["y"])
                out = {}
                for k in set(a) | set(b):
                    va, vb = a.get(k), b.get(k)
                    if isinstance(va, (int, float)) and isinstance(vb, (int, float)):
                        out[k] = va + (vb - va) * t
                    else:
                        out[k] = va if t < 0.5 else vb
                out["y"] = y
                return out
        return dict(st[-1], y=y)

    def half(self, y):
        return self.half_fn(self.params_at(y))

    def _segment_at(self, y, z):
        half = self.half(y)
        for (x1, z1), (x2, z2) in zip(half, half[1:]):
            if min(z1, z2) - 1e-9 <= z <= max(z1, z2) + 1e-9 and abs(z2 - z1) > 1e-9:
                t = (z - z1) / (z2 - z1)
                return x1 + (x2 - x1) * t, (x1, z1, x2, z2)
        if z >= half[0][1]:
            return half[0][0], (half[0][0], half[0][1], half[1][0], half[1][1])
        return half[-1][0], (half[-2][0], half[-2][1], half[-1][0], half[-1][1])

    def surface_x(self, y, z):
        """x of the +X surface at height z (use -x for the other side)."""
        return self._segment_at(y, z)[0]

    def surface_frame(self, y, z, side=1):
        """Surface point and outward unit normal at (y, z) on the given side.

        The normal follows the body's taper along Y as well as the slope of
        the cross-section, so a part laid on a narrowing head (a brow, a
        plate) lies flat on it. A normal from the cross-section alone tilts
        such a part into the head at one end (user, 2026-10-30: the brows)."""
        x, (x1, z1, x2, z2) = self._segment_at(y, z)
        e = 0.02
        taper = (self.surface_x(y + e, z) - self.surface_x(y - e, z)) / (2.0 * e)
        n = geo.norm(geo.cross((x2 - x1, 0.0, z2 - z1), (taper, 1.0, 0.0)))
        if n[0] < 0:
            n = geo.mul(n, -1.0)
        return (x * side, y, z), (n[0] * side, n[1], n[2])

    def top_z(self, y):
        return self.half(y)[0][1]

    def bottom_z(self, y):
        return self.half(y)[-1][1]
