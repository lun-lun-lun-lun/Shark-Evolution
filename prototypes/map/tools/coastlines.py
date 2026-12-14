"""Finds where the water meets the map, for the foam strips along shores and reefs (wiki/systems/water.md, Foam):
contour lines of a height field, cut to a mask, resampled to even lengths, each point with which way is out to sea,
how steep the bottom is there, and how much it faces the incoming waves. tools/mapgen.py and tools/testmap.py write
the result into MapData.COASTS.
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage

# Strips this long by default: whole numbers of the foam texture's 24-stud repeats, so its pattern meets itself at joins.
SPACING = 48.0
SHORTEST = 96.0
# The first swell wave's direction (WaterConfig.WAVE_DIR_X, WAVE_DIR_Z): what the coast faces.
WAVE = (1.0, 0.0)


def contour_chains(field: np.ndarray, xs: np.ndarray, level: float) -> list[tuple[list[tuple[float, float]], bool]]:
    """Marching squares over a grid of cell centres: chains of (x, z), and whether each closes on itself."""
    above = field > level
    cells = above[:-1, :-1].astype(int) + above[:-1, 1:] + above[1:, :-1] + above[1:, 1:]
    rows, cols = np.nonzero((cells > 0) & (cells < 4))
    # Each edge between grid neighbours that the level crosses is a point; cells link their edges in pairs.
    links: dict[tuple, list[tuple]] = {}
    for j, i in zip(rows.tolist(), cols.tolist()):
        edges = []
        if above[j, i] != above[j, i + 1]:
            edges.append((j, i, 0))
        if above[j + 1, i] != above[j + 1, i + 1]:
            edges.append((j + 1, i, 0))
        if above[j, i] != above[j + 1, i]:
            edges.append((j, i, 1))
        if above[j, i + 1] != above[j + 1, i + 1]:
            edges.append((j, i + 1, 1))
        for a, b in zip(edges[0::2], edges[1::2]):
            links.setdefault(a, []).append(b)
            links.setdefault(b, []).append(a)

    def where(edge: tuple) -> tuple[float, float]:
        j, i, down = edge
        if down:
            t = (level - field[j, i]) / (field[j + 1, i] - field[j, i])
            return float(xs[i]), float(xs[j] + t * (xs[j + 1] - xs[j]))
        t = (level - field[j, i]) / (field[j, i + 1] - field[j, i])
        return float(xs[i] + t * (xs[i + 1] - xs[i])), float(xs[j])

    chains = []
    seen: set[tuple] = set()
    # Open chains start at an edge with one link; what's left afterwards is loops.
    starts = [e for e, l in links.items() if len(l) == 1] + list(links)
    for start in starts:
        if start in seen:
            continue
        chain = [start]
        seen.add(start)
        current = start
        while True:
            following = [e for e in links[current] if e not in seen]
            if not following:
                break
            current = following[0]
            seen.add(current)
            chain.append(current)
        closed = len(chain) > 2 and start in links[chain[-1]]
        chains.append(([where(e) for e in chain], closed))
    return chains


def cut_to_mask(chain, closed, mask, xs):
    """Splits a chain where it leaves the mask. A closed chain stays closed only if it's all inside."""
    cell = xs[1] - xs[0]

    def inside(p):
        i = int(np.clip(round((p[0] - xs[0]) / cell), 0, len(xs) - 1))
        j = int(np.clip(round((p[1] - xs[0]) / cell), 0, len(xs) - 1))
        return bool(mask[j, i])

    flags = [inside(p) for p in chain]
    if all(flags):
        return [(chain, closed)]
    if closed:
        # Start at a point outside, so a stretch doesn't get split at the seam.
        at = flags.index(False)
        chain = chain[at:] + chain[:at]
        flags = flags[at:] + flags[:at]
    parts, run = [], []
    for p, ok in zip(chain, flags):
        if ok:
            run.append(p)
        elif run:
            parts.append((run, False))
            run = []
    if run:
        parts.append((run, False))
    return parts


def resample(chain, closed, spacing=SPACING):
    points = np.array(chain + chain[:1] if closed else chain)
    steps = np.hypot(*np.diff(points, axis=0).T)
    length = steps.sum()
    if length < SHORTEST:
        return None
    count = max(int(round(length / spacing)), 2)
    along = np.concatenate([[0], np.cumsum(steps)])
    wanted = np.linspace(0, length, count, endpoint=not closed) if closed else np.linspace(0, length, count + 1)
    return np.stack([np.interp(wanted, along, points[:, 0]), np.interp(wanted, along, points[:, 1])], axis=1)


def lines(height: np.ndarray, xs: np.ndarray, level: float, kind: str, mask: np.ndarray | None = None, soften: float = 1.2, spacing: float = SPACING) -> list[dict]:
    """Every contour of `height` at `level` inside `mask`, as MapData.COASTS entries."""
    field = ndimage.gaussian_filter(height, soften)
    grad_z, grad_x = np.gradient(field, xs[1] - xs[0])
    out = []
    for chain, closed in contour_chains(field, xs, level):
        parts = cut_to_mask(chain, closed, mask, xs) if mask is not None else [(chain, closed)]
        for part, part_closed in parts:
            points = resample(part, part_closed, spacing)
            if points is None:
                continue
            cell = xs[1] - xs[0]
            i = np.clip(np.round((points[:, 0] - xs[0]) / cell).astype(int), 0, len(xs) - 1)
            j = np.clip(np.round((points[:, 1] - xs[0]) / cell).astype(int), 0, len(xs) - 1)
            gx, gz = grad_x[j, i], grad_z[j, i]
            slope = np.maximum(np.hypot(gx, gz), 1e-3)
            # Downhill: out to sea.
            nx, nz = -gx / slope, -gz / slope
            # Run the line so its tangent (-nz, nx) goes the way it travels: the foam's bright edge then faces the land.
            tangent = points[1:] - points[:-1]
            if (tangent[:, 0] * -nz[:-1] + tangent[:, 1] * nx[:-1]).sum() < 0:
                points, nx, nz, slope = points[::-1], nx[::-1], nz[::-1], slope[::-1]
                nx, nz = nx.copy(), nz.copy()
            # 1 where the coast faces the oncoming waves head on, 0 in its lee.
            facing = np.clip(-(nx * WAVE[0] + nz * WAVE[1]), 0, 1)
            flat = np.stack([points[:, 0], points[:, 1], nx, nz, np.clip(slope, 0.03, 2), facing], axis=1)
            out.append({"kind": kind, "closed": part_closed, "points": flat})
    return out


def luau(coasts: list[dict]) -> list[str]:
    """The lines of a MapData.COASTS table."""
    rows = [
        "-- Where the water meets the map, from tools/coastlines.py. Each line's points are x, z, the way out to sea (x, z),",
        "-- how steep the bottom is, and how much it faces the oncoming waves, in sixes.",
        "MapData.COASTS = {",
    ]
    for coast in coasts:
        numbers = ", ".join(
            "%.1f, %.1f, %.2f, %.2f, %.2f, %.2f" % tuple(p) for p in coast["points"]
        )
        rows.append('\t{ kind = "%s", closed = %s, points = { %s } },' % (coast["kind"], str(coast["closed"]).lower(), numbers))
    rows.append("}")
    return rows
