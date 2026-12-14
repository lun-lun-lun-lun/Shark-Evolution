"""Cuts a finished model into chunks that a shark can rip off (wiki: sections-and-skeletons).

Plain Python, no Blender: it works on what a recipe built (a geo.MeshBuilder and its UVs) and gives back each section's
faces, closed where the cuts went, so ripping one off shows meat and what's under it instead of a hole (Roblox draws
only a face's front). The model's own mesh and colour map aren't touched: the sections are a second export, used only
while a creature is being eaten.

Sections look torn, not sliced (the user: "make the sections feel like actual parts ripped off randomly"):
- **Random chunks.** The body is split again and again, each time across the piece's longest way, by a plane at a
  random tilt and a little off its middle, so no two chunks match and nothing is left in tidy rings or mirrored halves.
  Each model's pattern comes from its SEED. Only the head comes off in one piece on all but the biggest models.
- **Wandering seams.** The vertices along a cut move a little to and fro across it, as far as the faces beside them let
  them, so a seam doesn't run straight. Neighbours share those vertices, so nothing shows until a chunk comes away.
- **Rags of skin.** Every edge where skin meets a cut grows a row of jagged triangles of that skin, pointing over the
  cut and tucked just under the neighbour's skin, so they only show once the neighbour has gone.
- **Lumpy meat.** Each cut is closed with a lumpy fan whose rim lies along one edge of a rectangular "flesh patch" in the
  map and whose middle lies along the opposite edge, so the bands painted across the patch (skin, fat, muscle) follow any
  outline without extra triangles.

Humanoids (`limbs=True`: the shark brute, Cthulhu) lose limbs and parts of limbs: each limb is cut across itself into two
or three pieces at a slant, and a piece takes whatever hangs from it along when it goes.

Thin plates (fins) and small pieces (eyes, brows, gill plates) aren't cut: each goes whole with the chunk it's rooted
in. Teeth stay behind on the skeleton, so a bare skull keeps its grin. The rings of the skeleton's chain of bones are
separate from the chunks: each chunk rides the ring it mostly sits in.
"""
import math
import random

from . import geo

ON_PLANE = 1e-5  # a share of the model's size: a vertex this close to a cut is on it

# How many sections a model gets by its length in studs: fewer on small things, far more on giants (the user, "around
# 12 sections, potentially much less or much more depending on size"). A section is one bit in a u32 mask: 32 at most.
SECTIONS_BY_LENGTH = ((4.0, 3), (7.0, 6), (40.0, 12), (80.0, 16), (150.0, 20), (400.0, 24), (math.inf, 30))
MAX_SECTIONS = 32
MAX_LIMB_PIECES = 16
LIMBED = ("brute", "crab", "squid")  # kinds whose limbs come off in pieces

TILT = 0.55  # how far a cut leans off square to the piece: a tangent, so about 29 degrees at the most
OFF_MIDDLE = 0.14  # how far a cut lands from where it would split the piece's share evenly, a share of the piece
WANDER = 0.035  # how far a seam's vertices move across it, a share of the model's length, at the most
RAG_HEIGHT = 0.03  # how far a rag of skin reaches past its seam, a share of the model's length
RAG_WIDTH = 0.028  # how wide each rag is at its base, a share of the model's length
LUMP = 0.2  # how lumpy a cut's meat is, a share of the cut's size


def target_count(length):
    for most, count in SECTIONS_BY_LENGTH:
        if length < most:
            return count
    return SECTIONS_BY_LENGTH[-1][1]


class Face:
    """One polygon: vertex indices, a UV per corner, its part name, and the way a closing face looks out (None on
    skin)."""
    __slots__ = ("idx", "uv", "part", "cap")

    def __init__(self, idx, uv, part, cap=None):
        self.idx, self.uv, self.part, self.cap = idx, uv, part, cap


def islands(mb):
    """Connected pieces of the mesh: a list of face-index lists, biggest first."""
    parent = list(range(len(mb.verts)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for f in mb.faces:
        ra = find(f[0])
        for v in f[1:]:
            rb = find(v)
            if ra != rb:
                parent[rb] = ra
                ra = find(ra)
    groups = {}
    for fi, f in enumerate(mb.faces):
        groups.setdefault(find(f[0]), []).append(fi)
    return sorted(groups.values(), key=lambda g: (-len(g), g[0]))


def _bounds(points):
    xs, ys, zs = zip(*points)
    return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


def _convex_hull(points):
    """The convex hull of 2D points, counter-clockwise (Andrew's monotone chain)."""
    pts = sorted(set((round(x, 5), round(y, 5)) for x, y in points))
    if len(pts) < 3:
        return pts

    def turn(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and turn(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and turn(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def face_points(mb, fi):
    return [mb.verts[i] for i in mb.faces[fi]]


def island_info(mb, group):
    idx = {i for fi in group for i in mb.faces[fi]}
    pts = [mb.verts[i] for i in idx]
    lo, hi = _bounds(pts)
    size = tuple(hi[k] - lo[k] for k in range(3))
    area = sum(geo.polygon_area(face_points(mb, fi)) for fi in group)
    return dict(faces=group, lo=lo, hi=hi, size=size, area=area, center=geo.centroid(pts), count=len(group))


class Profile:
    """The body's outline along an axis, sliced from its biggest pieces' edges: for each of `n` stations its middle,
    half width and half height across the axis. For placing cuts and skeletons on any body without its recipe."""

    def __init__(self, mb, groups, axis=1, n=64):
        self.axis = axis
        self.groups = groups
        self.other = [k for k in range(3) if k != axis]
        edges = set()
        for group in groups:
            for fi in group:
                f = mb.faces[fi]
                for a, b in zip(f, f[1:] + f[:1]):
                    edges.add((a, b) if a < b else (b, a))
        pts = [mb.verts[i] for e in edges for i in e]
        lo, hi = _bounds(pts)
        self.start, self.end = lo[axis], hi[axis]
        self.n = n
        span = max(self.end - self.start, 1e-6)
        self.step = span / (n - 1)
        low = [[math.inf, math.inf] for _ in range(n)]
        high = [[-math.inf, -math.inf] for _ in range(n)]
        u, v = self.other
        vs = mb.verts
        for a, b in edges:
            pa, pb = vs[a], vs[b]
            ta, tb = (pa[axis] - self.start) / self.step, (pb[axis] - self.start) / self.step
            if ta > tb:
                ta, tb, pa, pb = tb, ta, pb, pa
            i0, i1 = max(int(math.ceil(ta)), 0), min(int(math.floor(tb)), n - 1)
            for i in range(i0, i1 + 1):
                s = (i - ta) / (tb - ta) if tb - ta > 1e-9 else 0.0
                cu = pa[u] + (pb[u] - pa[u]) * s
                cv = pa[v] + (pb[v] - pa[v]) * s
                low[i][0], low[i][1] = min(low[i][0], cu), min(low[i][1], cv)
                high[i][0], high[i][1] = max(high[i][0], cu), max(high[i][1], cv)
        # Stations no edge crosses take the nearest that has one.
        self.low, self.high = low, high
        self._fill()
        self._calm(n)

    def _calm(self, n):
        """Behind the head, a station much wider than those around it is a fin grown onto the body, not the body: keep the
        outline to the width of its neighbours, so skeletons fit the trunk. A hammer's head stays as wide as it is."""
        low, high = self.low, self.high
        head = int(n * 0.2)
        width = [high[i][0] - low[i][0] for i in range(n)]
        mids = [0.5 * (high[i][0] + low[i][0]) for i in range(n)]
        for i in range(head, n):
            near = sorted(width[max(i - 7, 0): min(i + 8, n)])
            most = 1.25 * near[len(near) // 2]
            if width[i] > most:
                low[i] = [mids[i] - 0.5 * most, low[i][1]]
                high[i] = [mids[i] + 0.5 * most, high[i][1]]

    def _fill(self):
        low, high, n = self.low, self.high, self.n
        last = None
        for i in range(n):
            if low[i][0] < math.inf:
                last = i
            elif last is not None:
                low[i], high[i] = low[last], high[last]
        last = None
        for i in range(n - 1, -1, -1):
            if low[i][0] < math.inf:
                last = i
            elif last is not None:
                low[i], high[i] = low[last], high[last]

    def outline(self, mb, c, corners=8, groups=None):
        """The body's outline across the axis at c, as `corners` points round it in order: the convex hull of where its
        edges cross there, walked at even steps. Nil-safe: a slice with too few points gives the bounds' rectangle."""
        u, v = self.other
        axis = self.axis
        pts = []
        for group in groups or self.groups:
            for fi in group:
                f = mb.faces[fi]
                for a, b in zip(f, f[1:] + f[:1]):
                    pa, pb = mb.verts[a], mb.verts[b]
                    if (pa[axis] - c) * (pb[axis] - c) <= 0 and pa[axis] != pb[axis]:
                        t = (c - pa[axis]) / (pb[axis] - pa[axis])
                        pts.append((pa[u] + (pb[u] - pa[u]) * t, pa[v] + (pb[v] - pa[v]) * t))
        hull = _convex_hull(pts)
        if len(hull) < 3:
            lo, hi = self.bounds(c)
            hull = [(lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1])]
        # Walk it at even steps.
        lengths = [math.hypot(hull[(k + 1) % len(hull)][0] - hull[k][0], hull[(k + 1) % len(hull)][1] - hull[k][1])
                   for k in range(len(hull))]
        total = sum(lengths) or 1.0
        out = []
        k, run = 0, 0.0
        for j in range(corners):
            want = total * j / corners
            while run + lengths[k] < want and k < len(hull) - 1:
                run += lengths[k]
                k += 1
            t = (want - run) / max(lengths[k], 1e-9)
            a, b = hull[k], hull[(k + 1) % len(hull)]
            q = [0.0, 0.0, 0.0]
            q[axis] = c
            q[u] = a[0] + (b[0] - a[0]) * t
            q[v] = a[1] + (b[1] - a[1]) * t
            out.append(tuple(q))
        return out

    def _at(self, c):
        s = max(min((c - self.start) / self.step, self.n - 1.0), 0.0)
        i = min(int(s), self.n - 2)
        return i, s - i

    def bounds(self, c):
        """(low u, low v), (high u, high v) at axis position c, with u and v the other two axes in order."""
        i, t = self._at(c)
        lo = [self.low[i][k] + (self.low[i + 1][k] - self.low[i][k]) * t for k in (0, 1)]
        hi = [self.high[i][k] + (self.high[i + 1][k] - self.high[i][k]) * t for k in (0, 1)]
        return lo, hi

    def centre(self, c):
        """The point on the body's midline at axis position c."""
        lo, hi = self.bounds(c)
        p = [0.0, 0.0, 0.0]
        p[self.axis] = c
        p[self.other[0]] = 0.5 * (lo[0] + hi[0])
        p[self.other[1]] = 0.5 * (lo[1] + hi[1])
        return tuple(p)

    def half(self, c):
        """Half width and half height across the axis at c."""
        lo, hi = self.bounds(c)
        return 0.5 * (hi[0] - lo[0]), 0.5 * (hi[1] - lo[1])

    def area(self, c):
        w, h = self.half(c)
        return math.pi * w * h

    def volume(self, a, b, steps=24):
        if b <= a:
            return 0.0
        d = (b - a) / steps
        return sum(self.area(a + (k + 0.5) * d) for k in range(steps)) * d

    def at_volume(self, a, b, share):
        """The axis position between a and b with `share` of the volume between them before it."""
        total = self.volume(a, b, 64)
        wanted, got = share * total, 0.0
        d = (b - a) / 64
        for k in range(64):
            v = self.area(a + (k + 0.5) * d) * d
            if got + v >= wanted and v > 0:
                return a + (k + (wanted - got) / v) * d
            got += v
        return b


def plan(mb, insides=None, groups=None):
    """How to cut a model: `INSIDES` from its recipe says what kind of body it is, and anything it doesn't say comes
    from the model's size and shape. Returns dict(axis, count, rings, head, profile, main, length, groups, seed): `count`
    chunks; `rings`, (start, end) along the axis from the head, for the skeleton's chain of bones; `head`, where the head
    ends, or None if it's cut up like the rest."""
    insides = dict(insides or {})
    axis = insides.get("axis", 1)
    groups = groups or islands(mb)
    # The body: the bulkiest piece that isn't a flat plate (a gull's wings have more faces than its body), plus any others
    # nearly as big (a jaw, a second hull). A flat body (a ray) has far more surface than anything else on it.
    infos = [island_info(mb, g) for g in groups]

    def bulk(info):
        a, b, c = info["size"]
        return a * b * c

    solid = [i for i in infos if not _is_flat(i)]
    flat_top = max(infos, key=lambda i: i["area"])
    if solid and flat_top["area"] < 2.5 * max(i["area"] for i in solid):
        top = max(bulk(i) for i in solid)
        main = [i["faces"] for i in solid if bulk(i) >= 0.5 * top]
    else:
        # A flat body (a ray, a wobbegong): by far the most surface, whatever its shape.
        main = [flat_top["faces"]]
    prof = Profile(mb, main, axis)
    start, end = prof.start, prof.end
    span = end - start
    # The whole model's length decides how many chunks it gets, fins and all.
    lo, hi = _bounds(mb.verts)
    length = max(hi[k] - lo[k] for k in range(3))
    count = max(1, min(int(insides.get("sections", target_count(length))), MAX_SECTIONS))
    head_share = insides.get("head", 0.26)
    # The skeleton's rings: a head and equal shares of the rest by volume, about half as many as chunks.
    fractions = insides.get("rings")
    if fractions:
        marks = [start + span * f for f in fractions]
    else:
        n = max(2, min(9, int(round(count * 0.55)) + 1))
        a = start + span * head_share
        marks = [a] + [prof.at_volume(a, end, k / (n - 1)) for k in range(1, n - 1)]
    bounds = [start] + sorted(marks) + [end]
    rings = [(bounds[k], bounds[k + 1]) for k in range(len(bounds) - 1)]
    head = insides.get("head_end", start + span * head_share) if count >= 3 and not insides.get("no_head") else None
    return dict(axis=axis, count=count, rings=rings, head=head, profile=prof, main=main, length=length, groups=groups,
                seed=insides.get("seed", 1), whole_head=insides.get("whole_head", count < 24),
                limbs=insides.get("limbs", insides.get("kind") in LIMBED))


def _signed(point, normal, d):
    return point[0] * normal[0] + point[1] * normal[1] + point[2] * normal[2] - d


def split_faces(faces, verts, normal, d, eps, made_from):
    """Splits faces by the plane normal·p = d. Returns (behind, ahead, on), the faces on each side and the indices of
    the vertices on the plane. New vertices go on the end of `verts`, and `made_from` records the edge each came from."""
    side = {}
    crossed = {}
    on = set()
    behind, ahead = [], []

    def where(i):
        s = side.get(i)
        if s is None:
            v = _signed(verts[i], normal, d)
            s = 0 if abs(v) <= eps else (1 if v > 0 else -1)
            side[i] = s
            if s == 0:
                on.add(i)
        return s

    for f in faces:
        marks = [where(i) for i in f.idx]
        if all(m >= 0 for m in marks) and any(m > 0 for m in marks):
            ahead.append(f)
            continue
        if all(m <= 0 for m in marks) and any(m < 0 for m in marks):
            behind.append(f)
            continue
        if all(m == 0 for m in marks):
            # In the plane itself: it belongs to the side it's the outside of.
            n = geo.newell([verts[i] for i in f.idx])
            (behind if geo.dot(n, normal) > 0 else ahead).append(f)
            continue
        a_idx, a_uv, b_idx, b_uv = [], [], [], []
        count = len(f.idx)
        for k in range(count):
            i, j = f.idx[k], f.idx[(k + 1) % count]
            si, sj = marks[k], marks[(k + 1) % count]
            if si <= 0:
                b_idx.append(i)
                b_uv.append(f.uv[k])
            if si >= 0:
                a_idx.append(i)
                a_uv.append(f.uv[k])
            if si * sj < 0:
                key = (i, j) if i < j else (j, i)
                new = crossed.get(key)
                vi, vj = verts[i], verts[j]
                di, dj = _signed(vi, normal, d), _signed(vj, normal, d)
                t = di / (di - dj)
                if new is None:
                    new = len(verts)
                    verts.append(geo.lerp(vi, vj, t))
                    crossed[key] = new
                    made_from[new] = key
                    side[new] = 0
                    on.add(new)
                ui, uj = f.uv[k], f.uv[(k + 1) % count]
                uv = (ui[0] + (uj[0] - ui[0]) * t, ui[1] + (uj[1] - ui[1]) * t)
                b_idx.append(new)
                b_uv.append(uv)
                a_idx.append(new)
                a_uv.append(uv)
        if len(a_idx) >= 3:
            ahead.append(Face(a_idx, a_uv, f.part, f.cap))
        if len(b_idx) >= 3:
            behind.append(Face(b_idx, b_uv, f.part, f.cap))
    return behind, ahead, on


def wander(faces, verts, on, normal, d, amount, rng, frozen, made_from):
    """Moves the vertices along a seam to and fro across it, so it doesn't run straight, but never past the next vertex
    off the seam. A vertex on an earlier seam stays put: its neighbour over that seam would crack open."""
    room = {}
    for f in faces:
        idx = f.idx
        here = [i for i in idx if i in on]
        if not here:
            continue
        for w in idx:
            if w not in on:
                gap = abs(_signed(verts[w], normal, d))
                for v in here:
                    room[v] = min(room.get(v, math.inf), gap)
    p1, p2, p3 = (rng.uniform(0, 6.28) for _ in range(3))
    scale = amount * 22.0 if amount > 0 else 1.0
    for v in on:
        if v in frozen:
            continue
        edge = made_from.get(v)
        if edge and edge[0] in frozen and edge[1] in frozen:
            continue  # it lies on an earlier seam, in the middle of an edge the neighbour there doesn't split
        p = verts[v]
        # A slow wave across the cut with a quicker one on it, then a jag per vertex.
        q = (p[0] + p[1] * 0.7 + p[2] * 1.3) / scale
        wave = 0.6 * math.sin(q + p1) + 0.4 * math.sin(2.7 * q + p2) + 0.3 * math.sin(6.1 * q + p3)
        jag = rng.uniform(-0.5, 0.5)
        move = amount * (wave + jag)
        limit = 0.55 * room.get(v, 0.0)
        move = max(-limit, min(limit, move))
        verts[v] = geo.add(p, geo.mul(normal, move))


def _loops(edges):
    """Chains directed edges into closed loops. Returns (loops, how many edges were left in open chains)."""
    out = {}
    for a, b in edges:
        out.setdefault(a, []).append(b)
    loops = []
    left = 0
    while out:
        start = next(iter(out))
        path = [start]
        cur = start
        while True:
            nexts = out.get(cur)
            if not nexts:
                break
            nxt = nexts.pop()
            if not nexts:
                del out[cur]
            if nxt == start:
                loops.append(path)
                path = None
                break
            if nxt in path:
                # A knot: keep the closed part and carry on.
                k = path.index(nxt)
                loops.append(path[k:])
                path = path[:k + 1]
                cur = nxt
                continue
            path.append(nxt)
            cur = nxt
        if path is not None:
            left += len(path) - 1
    return loops, left


def close(faces, verts, on, normal, patch, rng, lump=LUMP):
    """Closes the holes a cut left in `faces`: over each closed loop of edges on the plane, a lumpy fan wound against its
    neighbours, its rim along one edge of the flesh patch and its middle along the opposite edge, through a ring of lumps
    between. Returns how many edges were left open (surfaces that aren't closed, like a lid's shell: nothing to fill)."""
    runs = set()
    for f in faces:
        idx = f.idx
        for a, b in zip(idx, idx[1:] + idx[:1]):
            runs.add((a, b))
    edges = [(b, a) for a, b in runs if a in on and b in on and (b, a) not in runs]
    loops, left = _loops(edges)
    u0, v0, du, dv = patch

    def on_patch(along, share):
        # `share` is 1 on the rim and 0 in the middle. `along` is how far round the rim, folded back and forth to stay on
        # the patch without a seam. The bands only change the other way, so the fold doesn't show.
        across = along % 2.0
        across = across if across <= 1.0 else 2.0 - across
        return (u0 + du * across, v0 + dv * (1.0 - share))

    for loop in loops:
        n = len(loop)
        if n < 3:
            continue
        rim = [verts[i] for i in loop]
        c = geo.centroid(rim)
        size = sum(geo.length(geo.sub(p, c)) for p in rim) / n
        if size <= 1e-9:
            continue
        # How far round the rim each vertex is, in the cut's size, so its blocks come out about square at the rim.
        along = [0.0]
        for k in range(1, n):
            along.append(along[-1] + geo.length(geo.sub(rim[k], rim[k - 1])) / size)
        # The ring of lumps: a third as many as the rim, at most 7, and none on a tiny loop.
        m = max(3, min(n // 3, 7)) if n >= 9 else 0
        ci = len(verts)
        bulge = lump * size * rng.uniform(-0.8, 1.0)
        verts.append(geo.add(c, geo.mul(normal, bulge)))
        centre_uv = on_patch(0.5, 0.0)
        if m == 0:
            for k in range(n):
                t = (k + 1) % n
                faces.append(Face([ci, loop[k], loop[t]], [centre_uv, on_patch(along[k], 1.0), on_patch(along[t], 1.0)],
                                  "__flesh__", normal))
            continue
        ring, ring_uv = [], []
        for j in range(m):
            at = (j * n) // m
            p = rim[at]
            q = geo.lerp(c, p, rng.uniform(0.45, 0.65))
            q = geo.add(q, geo.mul(normal, lump * size * rng.uniform(-0.8, 0.8)))
            ring.append(len(verts))
            verts.append(q)
            ring_uv.append(on_patch(along[at], rng.uniform(0.4, 0.6)))
        for j in range(m):
            t = (j + 1) % m
            faces.append(Face([ci, ring[j], ring[t]], [centre_uv, ring_uv[j], ring_uv[t]], "__flesh__", normal))
        for k in range(n):
            t = (k + 1) % n
            j = (k * m) // n
            j2 = (((k + 1) % n) * m) // n
            faces.append(Face([ring[j], loop[k], loop[t]], [ring_uv[j], on_patch(along[k], 1.0), on_patch(along[t], 1.0)],
                              "__flesh__", normal))
            if j2 != j:
                faces.append(Face([ring[j], loop[t], ring[j2]], [ring_uv[j], on_patch(along[t], 1.0), ring_uv[j2]],
                                  "__flesh__", normal))
    return left


def rags(faces, verts, prof, axis, length, rng):
    """A row of jagged triangles of skin along every edge where skin meets a cut, pointing over the cut and tucked in
    toward the body's middle, so they hide under the neighbour's skin until the neighbour has gone. Each takes the UVs
    of the skin it grows from."""
    owner = {}
    for f in faces:
        if f.cap is not None:
            idx = f.idx
            for a, b in zip(idx, idx[1:] + idx[:1]):
                owner[(a, b)] = f
    width = RAG_WIDTH * length
    height = RAG_HEIGHT * length
    added = []
    for f in faces:
        if f.cap is not None:
            continue
        idx = f.idx
        count = len(idx)
        ou = sum(uv[0] for uv in f.uv) / count
        ov = sum(uv[1] for uv in f.uv) / count
        for k in range(count):
            a, b = idx[k], idx[(k + 1) % count]
            cap = owner.get((b, a))
            if cap is None:
                continue
            pa, pb = verts[a], verts[b]
            ua, ub = f.uv[k], f.uv[(k + 1) % count]
            e = geo.length(geo.sub(pb, pa))
            if e <= 1e-9:
                continue
            pieces = max(1, int(round(e / width)))
            marks = [0.0]
            for j in range(1, pieces):
                marks.append((j + rng.uniform(-0.3, 0.3)) / pieces)
            marks.append(1.0)
            for j in range(pieces):
                s0, s1 = marks[j], marks[j + 1]
                p0, p1 = geo.lerp(pa, pb, s0), geo.lerp(pa, pb, s1)
                mid = geo.lerp(p0, p1, rng.uniform(0.25, 0.75))
                h = height * rng.uniform(0.35, 1.25)
                tip = geo.add(mid, geo.mul(cap.cap, h))
                # Under the neighbour's skin: toward the midline, and in by how far the body narrows there.
                centre = prof.centre(tip[axis])
                base_half = prof.half(mid[axis])
                tip_half = prof.half(tip[axis])
                narrow = min(1.0, (tip_half[0] + tip_half[1]) / max(base_half[0] + base_half[1], 1e-9))
                tip = geo.add(centre, geo.mul(geo.sub(tip, centre), 0.95 * narrow))
                u0 = (ua[0] + (ub[0] - ua[0]) * s0, ua[1] + (ub[1] - ua[1]) * s0)
                u1 = (ua[0] + (ub[0] - ua[0]) * s1, ua[1] + (ub[1] - ua[1]) * s1)
                um = (0.5 * (u0[0] + u1[0]), 0.5 * (u0[1] + u1[1]))
                ut = (um[0] + (ou - um[0]) * 0.4, um[1] + (ov - um[1]) * 0.4)
                i0, i1, it = len(verts), len(verts) + 1, len(verts) + 2
                verts += [p0, p1, tip]
                added.append(Face([i1, i0, it], [u1, u0, ut], f.part, None))
    faces += added


TEETH = ("tooth", "tooth_side", "fang", "saw", "molar", "crusher", "tusk")


def is_tooth(part):
    return part in TEETH


def _is_flat(info):
    a, b, c = sorted(info["size"])
    return b > 1e-6 and a / b < 0.3


def _axis_of(k):
    n = [0.0, 0.0, 0.0]
    n[k] = 1.0
    return tuple(n)


def _quantile(faces, verts, normal, share):
    """Where along `normal` a share of the faces' area lies behind: a stand-in for a share of the piece's bulk."""
    rows = []
    for f in faces:
        pts = [verts[i] for i in f.idx]
        c = geo.centroid(pts)
        rows.append((geo.dot(c, normal), geo.polygon_area(pts)))
    rows.sort()
    total = sum(r[1] for r in rows) or 1.0
    run = 0.0
    for at, area in rows:
        run += area
        if run >= share * total:
            return at
    return rows[-1][0] if rows else 0.0


def cut(mb, uvs, the_plan, patch=(0.5, 0.5, 0.5, 0.5)):
    """Cuts the model as planned. Returns dict(verts, sections, teeth, open_edges): `sections` lists each chunk's ring,
    faces, centre, reach and share of the body; `teeth` the faces that stay on the skeleton, each with the ring it sits
    in. `uvs` are the model's, a list per face; closing faces use `patch` (u and v of its corner, its width and height) in the
    same units."""
    axis = the_plan["axis"]
    rings = the_plan["rings"]
    prof = the_plan["profile"]
    groups = the_plan["groups"]
    verts = list(mb.verts)
    length = the_plan["length"]
    eps = ON_PLANE * max(length, 1.0)
    rng = random.Random(the_plan["seed"] * 7919 + 13)
    body_faces, whole, teeth, limbs = [], [], [], []
    infos = [island_info(mb, g) for g in groups]
    for info in infos:
        parts = {mb.parts[fi] for fi in info["faces"]}
        if parts and all(is_tooth(p) for p in parts):
            teeth.append(info)
            whole.append(info)  # with the flesh until the head comes off, and a copy on the skull for after
            continue
        main = any(info["faces"] is g for g in the_plan["main"])
        if the_plan.get("limbs") and not main and not _is_flat(info) and max(info["size"]) >= 0.14 * length:
            limbs.append(info)
            continue
        # Only the body's cut. Fins, small pieces and limbs on something that doesn't lose them go whole: cutting a fin
        # left its tip hanging in the water when the rest of it came away.
        if main:
            for fi in info["faces"]:
                body_faces.append(Face(list(mb.faces[fi]), list(uvs[fi]), mb.parts[fi]))
        else:
            whole.append(info)

    # The biggest limbs get pieces, as many as fit beside the body; the rest go whole, like small pieces.
    limbs.sort(key=lambda i: -i["size"][0] * i["size"][1] * i["size"][2])
    kept_limbs, room = [], min(MAX_LIMB_PIECES, max(the_plan["count"], 4))
    most = room
    for info in limbs:
        pieces = 3 if max(info["size"]) >= 0.3 * length else 2
        if pieces <= room:
            kept_limbs.append(info)
            room -= pieces
        else:
            whole.append(info)
    limbs = kept_limbs
    used = most - room

    state = dict(open=0)
    frozen = set()
    made_from = {}

    def chop(faces, normal, d):
        behind, ahead, on = split_faces(faces, verts, normal, d, eps, made_from)
        if not behind or not ahead:
            return None
        wander(behind + ahead, verts, on, normal, d, WANDER * length, rng, frozen, made_from)
        state["open"] += close(behind, verts, on, normal, patch, rng)
        state["open"] += close(ahead, verts, on, geo.mul(normal, -1.0), patch, rng)
        frozen.update(on)
        return behind, ahead

    def tilted(k):
        """The unit vector along axis k, leaned a random way."""
        n = list(_axis_of(k))
        for j in range(3):
            if j != k:
                n[j] += rng.uniform(-TILT, TILT)
        return geo.norm(tuple(n))

    leaves = []

    def carve(faces, count, spaces):
        """Splits a piece into `count` chunks, each with the half-spaces that bound it."""
        if count <= 1 or not faces:
            if faces:
                leaves.append(dict(faces=faces, spaces=spaces))
            return
        pts = [verts[i] for f in faces for i in f.idx]
        lo, hi = _bounds(pts)
        size = [hi[j] - lo[j] for j in range(3)]
        # Across the piece's longest way, with the body's long axis favoured a little.
        size[axis] *= 1.25
        k = max(range(3), key=lambda j: size[j])
        n1 = max(1, min(count - 1, int(round(count * rng.uniform(0.38, 0.62)))))
        share = n1 / count
        for _ in range(4):
            normal = tilted(k)
            d = _quantile(faces, verts, normal, max(0.1, min(0.9, share + rng.uniform(-OFF_MIDDLE, OFF_MIDDLE))))
            done = chop(faces, normal, d)
            if done:
                behind, ahead = done
                carve(behind, n1, spaces + [(normal, d, -1)])
                carve(ahead, count - n1, spaces + [(normal, d, 1)])
                return
        leaves.append(dict(faces=faces, spaces=spaces))

    count = min(the_plan["count"], MAX_SECTIONS - used)
    if limbs:
        count = min(count, 10)  # a humanoid's body comes apart in fewer chunks: its limbs are the main event
    rest = body_faces
    spaces = []
    head = the_plan["head"]
    if head is not None and the_plan["whole_head"]:
        # The head first, at a slant: on all but the giants it stays one piece, so a face stays a face.
        normal = tilted(axis)
        if normal[axis] < 0:
            normal = geo.mul(normal, -1.0)
        c = prof.centre(head)
        done = chop(rest, normal, geo.dot(c, normal))
        if done:
            leaves.append(dict(faces=done[0], spaces=[(normal, geo.dot(c, normal), -1)], head=True))
            rest = done[1]
            spaces = [(normal, geo.dot(c, normal), 1)]
            count -= 1
    carve(rest, count, spaces)

    # Limbs: each cut across itself into pieces, root first, a piece hanging from the one before it.
    centre_of_body = prof.centre(0.5 * (prof.start + prof.end))
    for info in limbs:
        pts = [mb.verts[i] for fi in info["faces"] for i in mb.faces[fi]]
        root = min(pts, key=lambda p: geo.length(geo.sub(p, centre_of_body)))
        tip = max(pts, key=lambda p: geo.length(geo.sub(p, root)))
        along = geo.norm(geo.sub(tip, root))
        reach = geo.length(geo.sub(tip, root))
        pieces = 3 if reach >= 0.3 * length else 2
        faces = [Face(list(mb.faces[fi]), list(uvs[fi]), mb.parts[fi]) for fi in info["faces"]]
        before = None
        for k in range(1, pieces):
            n = geo.norm(tuple(along[j] + rng.uniform(-0.3, 0.3) for j in range(3)))
            at = geo.lerp(root, tip, k / pieces + rng.uniform(-0.06, 0.06))
            done = chop(faces, n, geo.dot(at, n))
            if not done:
                continue
            near_side, far_side = done
            leaf = dict(faces=near_side, spaces=[(n, geo.dot(at, n), -1)], parent_leaf=before, limb=True)
            leaves.append(leaf)
            before = leaf
            faces = far_side
        leaves.append(dict(faces=faces, spaces=[], parent_leaf=before, limb=True))

    # Pieces that aren't cut join the chunk they're rooted in.
    def home(point):
        best, best_gap = leaves[0], math.inf
        for leaf in leaves:
            if leaf.get("limb"):
                continue
            gap = 0.0
            for normal, d, sign in leaf["spaces"]:
                s = _signed(point, normal, d) * sign
                if s < 0:
                    gap = max(gap, -s)
            if gap < best_gap:
                best, best_gap = leaf, gap
        return best

    # Nearest the body first, so a piece that doesn't touch it (a fin's dark tip, a fin grown off another) can go with what
    # it does touch, instead of hanging in the water when that comes away.
    def to_body(info):
        pts = [mb.verts[i] for fi in info["faces"] for i in mb.faces[fi]]
        point = min(pts, key=lambda p: geo.length(geo.sub(p, prof.centre(p[axis]))))
        return geo.length(geo.sub(point, prof.centre(point[axis]))), point, pts

    placed = []
    for distance, nearest, pts, info in sorted(((*to_body(i), i) for i in whole), key=lambda row: row[0]):
        if _is_flat(info):
            anchor = geo.lerp(nearest, info["center"], 0.3)
        else:
            anchor = info["center"]
        leaf = home(anchor)
        loose = distance > 1.4 * max(prof.half(nearest[axis]))
        sample = pts[:: max(1, len(pts) // 5)]
        if loose and placed:
            def gap(row):
                return min(geo.length(geo.sub(p, q)) for p in sample for q in row[0])

            leaf = min(placed, key=gap)[1]
        placed.append((sample, leaf))
        for fi in info["faces"]:
            leaf["faces"].append(Face(list(mb.faces[fi]), list(uvs[fi]), mb.parts[fi]))

    def ring_of(c):
        k = 0
        for i, (a, _) in enumerate(rings):
            if c >= a:
                k = i
        return k

    # What's left on the skeleton.
    kept = []
    for info in teeth:
        k = ring_of(info["center"][axis])
        for fi in info["faces"]:
            kept.append(dict(ring=k, face=Face(list(mb.faces[fi]), list(uvs[fi]), mb.parts[fi])))

    # Rags, then each chunk's centre, reach and share of the body.
    sections = []
    for leaf in leaves:
        faces = leaf["faces"]
        if not faces:
            continue
        rags(faces, verts, prof, axis, length, rng)
        area = volume = 0.0
        cx = cy = cz = 0.0
        ref = verts[faces[0].idx[0]]
        for f in faces:
            pts = [verts[i] for i in f.idx]
            a = geo.polygon_area(pts)
            c = geo.centroid(pts)
            area += a
            cx += c[0] * a
            cy += c[1] * a
            cz += c[2] * a
            n = geo.newell(pts)
            volume += geo.dot(geo.sub(c, ref), n) * a / 3.0
        if area <= 0:
            continue
        centre = (cx / area, cy / area, cz / area)
        reach = max(geo.length(geo.sub(verts[i], centre)) for f in faces for i in f.idx)
        # Bulk: the closed surface's volume where that's sensible, else what its area implies (open shells).
        bulk = max(abs(volume), 0.02 * area ** 1.5)
        in_head = leaf.get("head", False) or (head is not None and centre[axis] < head)
        made = dict(ring=ring_of(centre[axis]), faces=faces, centre=centre, reach=reach, area=area, bulk=bulk,
                    head=in_head and not leaf.get("limb"), limb=leaf.get("limb", False))
        leaf["section"] = made
        sections.append(made)
    total = sum(s["bulk"] for s in sections) or 1.0
    for s in sections:
        s["share"] = s["bulk"] / total
    # A piece of a limb hangs from the piece before it.
    for leaf in leaves:
        parent = leaf.get("parent_leaf")
        if parent is not None and "section" in leaf and "section" in parent:
            leaf["section"]["parent"] = parent["section"]
    # Head first, then down the body: the numbers read in order.
    sections.sort(key=lambda s: (not s["head"], s["centre"][axis]))
    return dict(verts=verts, sections=sections, teeth=kept, open_edges=state["open"])
