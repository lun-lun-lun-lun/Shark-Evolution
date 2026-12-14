"""What's left when a creature's flesh comes away: a skeleton, or the nearest thing it has (wiki: sections-and-skeletons).

Plain Python, no Blender. A recipe's `INSIDES = dict(kind=..., ...)` says what's inside; the shapes come from the model
itself, so one kind fits every species of it: the body's outline is sliced from the mesh (sections.Profile), each fin's
rays fan out to its own edge, and each hoop follows the hull it holds up. Everything is chunky blocks and rods, to
read at phone size and to suit the stud style. The anatomy behind each kind is in the research report (reports/Shark
bites flesh and skeletons.md).

Kinds: shark, fish, ray, whale, turtle, bird, crab, squid, jelly, serpent, brute, void, boat, sub, plane, ship.

Each piece rides one ring's bone, so the skeleton bends with the rings; `Sk.weights(point)` picks it. What hangs from nothing
once the flesh round it has gone (a fin's rays, a limb's rod, an engine) gets a bone of its own instead (`Sk.free`), so the
game can let it fall on its own when that flesh is bitten off.
"""
import contextlib
import math

from . import geo, sections


# Colours for what's inside, by kind: sRGB, from the research report's notes on each.
BONE = (232, 224, 200)
BONE_DARK = (178, 166, 138)
CARTILAGE = (206, 218, 214)
CARTILAGE_DARK = (150, 168, 168)
SOCKET = (30, 24, 26)
BEAK = (44, 34, 30)
STEEL = (138, 146, 152)
STEEL_DARK = (84, 92, 98)
PRIMER = (150, 62, 48)
RIB_RUST = (118, 72, 52)
ALUMINIUM = (186, 192, 196)
ENGINE = (66, 70, 76)
ORGAN = (196, 92, 104)
GLOW = (120, 220, 255)
JELLY_GONAD = (236, 136, 186)
SHELL = (214, 196, 160)
WOOD = (140, 104, 66)

PALETTES = {
    "bone": dict(bone=BONE, bone_dark=BONE_DARK, socket=SOCKET, beak=BEAK, organ=ORGAN),
    "cartilage": dict(bone=CARTILAGE, bone_dark=CARTILAGE_DARK, socket=SOCKET, beak=BEAK, organ=ORGAN),
    "steel": dict(bone=STEEL, bone_dark=STEEL_DARK, socket=ENGINE, beak=PRIMER, organ=RIB_RUST),
    "alloy": dict(bone=ALUMINIUM, bone_dark=STEEL, socket=ENGINE, beak=PRIMER, organ=STEEL_DARK),
    "wood": dict(bone=WOOD, bone_dark=(96, 72, 48), socket=ENGINE, beak=RIB_RUST, organ=STEEL_DARK),
}
FLAT_PARTS = ("socket", "beak", "organ")  # flat swatches in the map: no bevel, no stamps
SKULL_BONE = "Skull"
FREE_BONE = "L%02d"  # a bone for what hangs from nothing (Sk.free)
MAX_FREE = 12  # at most this many on a model: past it, pieces ride their rings as the rest do


class Sk:
    """Builds skeleton pieces into a MeshBuilder, each on the bone of the ring it sits in."""

    def __init__(self, mb, the_plan, bone_of_ring, sides=4):
        self.mb = mb
        self.plan = the_plan
        self.axis = the_plan["axis"]
        self.rings = the_plan["rings"]
        self.bone_of_ring = bone_of_ring
        self.prof = the_plan["profile"]
        self.sides = sides
        self.start, self.end = self.prof.start, self.prof.end
        self.span = self.end - self.start
        self.free_groups = []  # what hangs from nothing: each dict(bone, root, at, key, ring)
        self._free = None

    @contextlib.contextmanager
    def free(self, root, at=None, key=None):
        """What's built inside this hangs from nothing once the flesh round it has gone, so it gets a bone of its own, and the
        game lets it fall on its own then, instead of leaving it hanging in the water until its whole ring goes. `root`: where
        the bone goes. `at`: a point on the flesh that holds it (`root` if not given). `key`: pieces with the same key share a
        bone, as a fin's spine and rays do."""
        group = None
        if key is not None:
            group = next((g for g in self.free_groups if g["key"] == key), None)
        if group is None and len(self.free_groups) < MAX_FREE:
            group = dict(bone=FREE_BONE % (len(self.free_groups) + 1), root=tuple(root), at=tuple(at or root), key=key,
                         ring=self.ring_of(root))
            self.free_groups.append(group)
        before = self._free
        self._free = group["bone"] if group else None
        try:
            yield group
        finally:
            self._free = before

    def ring_of(self, point):
        c = point[self.axis]
        k = 0
        for i, (a, _) in enumerate(self.rings):
            if c >= a:
                k = i
        return k

    def weights(self, point):
        if self._free:
            return {self._free: 1.0}
        # The skull and all that's in the head wait on a bone of their own, out of sight, until the head comes off:
        # they'd show through an open mouth.
        head = self.plan["head"]
        if head is not None and point[self.axis] < head:
            return {SKULL_BONE: 1.0}
        return {self.bone_of_ring[self.ring_of(point)]: 1.0}

    def at(self, f):
        """The axis position a share `f` of the way down the body."""
        return self.start + self.span * f

    def box(self, center, axes, half, part="bone", anchor=None):
        w = self.weights(anchor or center)
        return geo.box(self.mb, center, axes, half, w, part)

    def rod(self, points, radii, part="bone", anchor=None, twist=(0.0, 0.0, 1.0), overlap=0.0, sides=4):
        """A beam through `points`, tapering by `radii`, all on one ring's bone (the first point's unless `anchor` says
        otherwise): one square tube, its corners shared along it, closed at both ends."""
        w = self.weights(anchor or points[0])
        if not isinstance(radii, (list, tuple)):
            radii = [radii] * len(points)
        mb = self.mb
        rows = []
        count = len(points)
        for k, p in enumerate(points):
            a = points[max(k - 1, 0)]
            b = points[min(k + 1, count - 1)]
            d = geo.norm(geo.sub(b, a))
            if geo.length(d) < 1e-9:
                d = (0.0, 1.0, 0.0)
            t = twist if abs(geo.dot(twist, d)) < 0.95 else (1.0, 0.0, 0.0)
            u = geo.norm(geo.sub(t, geo.mul(d, geo.dot(t, d))))
            v = geo.cross(d, u)
            r = radii[k]
            row = []
            for j in range(sides):
                ang = 2 * math.pi * (j + 0.5) / sides
                row.append(mb.vert(geo.add(p, geo.add(geo.mul(u, r * math.cos(ang) * 1.3), geo.mul(v, r * math.sin(ang) * 1.3))), w))
            rows.append(row)
        for k in range(count - 1):
            inside = geo.lerp(points[k], points[k + 1], 0.5)
            for j in range(sides):
                m = (j + 1) % sides
                mb.face([rows[k][j], rows[k][m], rows[k + 1][m], rows[k + 1][j]], part, inside=inside)
        mb.face(rows[0], part, inside=points[min(1, count - 1)])
        mb.face(rows[-1], part, inside=points[max(count - 2, 0)])

    def hoop(self, pts, radius, part="bone", anchor=None, closed=False, twist=(0.0, 0.0, 1.0)):
        path = list(pts) + ([pts[0]] if closed else [])
        return self.rod(path, radius, part, anchor=anchor, twist=twist, overlap=radius * 0.4)

    def loft(self, stations, part="bone", sides=6, anchor=None):
        """A faceted tube through stations (centre, half width u, half height v), along the body. A cap on each end."""
        rings = []
        for c, hu, hv in stations:
            ring = []
            for k in range(sides):
                a = 2 * math.pi * (k + 0.5) / sides
                # Across the body: x and z when the body runs along y.
                p = list(c)
                others = self.prof.other
                p[others[0]] = c[others[0]] + hu * math.cos(a)
                p[others[1]] = c[others[1]] + hv * math.sin(a)
                ring.append(tuple(p))
            rings.append(ring)
        w = self.weights(anchor or stations[0][0])
        return geo.loft(self.mb, rings, lambda p, i: w, lambda i, j, q: part, name="bone")


def _unit(axis):
    n = [0.0, 0.0, 0.0]
    n[axis] = 1.0
    return tuple(n)


def _frame(sk):
    """The body's unit axes: along it, across it, up it."""
    along = _unit(sk.axis)
    across = _unit(sk.prof.other[0])
    up = _unit(sk.prof.other[1])
    return along, across, up


# ----------------------------------------------------------------- parts every kind uses


def spine(sk, a, b, count, size=0.28, spines=0.42, haemal=0.3, tail_from=0.62, path=None, part="bone", path_info=None):
    """A column of `count` blocks from share a to share b down the body, each with a neural spine above and, behind
    `tail_from`, a haemal spine below, sized to the body's height there. Returns the block centres. `path`, a list of
    points, replaces the body's midline where it's given (a tail's upper lobe, `path_info` the fin it runs into: it pokes
    through so thin a fin, so it waits with that fin's rays)."""
    along, across, up = _frame(sk)
    pts = []
    for k in range(count):
        f = a + (b - a) * (k + 0.5) / count
        c = sk.at(f)
        pts.append((f, sk.prof.centre(c)))
    if path:
        last = pts[-1][1]
        chain = [last] + list(path)
        hu0, hv0 = sk.prof.half(last[sk.axis])
        r0 = max(size * min(hu0, hv0), 0.18 * (sk.span * (b - a)) / max(count, 1))
        radii = [r0 * (1.0 - 0.8 * k / max(len(chain) - 1, 1)) for k in range(len(chain))]
        if path_info:
            with sk.free(last, at=path_info["center"], key=_fin_key(path_info)):
                sk.rod(chain, radii, part, anchor=last)
        else:
            sk.rod(chain, radii, part, anchor=last)
    centres = []
    gap = (sk.span * (b - a)) / max(count, 1)
    for f, p in pts:
        hu, hv = sk.prof.half(p[sk.axis]) if f <= b else (0.3 * gap, 0.3 * gap)
        r = max(size * min(hu, hv), 0.18 * gap)
        half_len = 0.42 * gap
        sk.box(p, (across, up, along), (r, r, half_len), part)
        if spines > 0:
            h = spines * hv
            sk.box(geo.add(p, geo.mul(up, r + 0.5 * h)), (across, up, along), (0.35 * r, 0.5 * h, 0.5 * half_len), part)
        if haemal > 0 and f >= tail_from:
            h = haemal * hv
            sk.box(geo.sub(p, geo.mul(up, r + 0.5 * h)), (across, up, along), (0.3 * r, 0.5 * h, 0.5 * half_len), part)
        centres.append(p)
    return centres


def ribs(sk, a, b, count, reach=0.9, drop=0.9, radius=0.05, segments=3, part="bone"):
    """Pairs of curved ribs from share a to share b, from the spine out and down the body's own outline: `reach` of its
    half width out, `drop` of its half height down."""
    along, across, up = _frame(sk)
    for k in range(count):
        c = sk.at(a + (b - a) * (k + 0.5) / count)
        p = sk.prof.centre(c)
        hu, hv = sk.prof.half(c)
        r = max(radius * min(hu, hv), 0.02 * sk.span / max(count, 8))
        for s in (1, -1):
            pts = []
            for j in range(segments + 1):
                t = j / segments
                ang = t * math.pi * 0.5 * drop
                q = geo.add(p, geo.mul(across, s * reach * hu * math.sin(ang + 0.15)))
                q = geo.add(q, geo.mul(up, -hv * (1 - math.cos(ang)) * 0.95))
                pts.append(q)
            sk.rod(pts, [r, r, 0.8 * r, 0.6 * r][: len(pts)], part, anchor=p, twist=along)


def _fin_key(info):
    """What says which fin a piece belongs to, however it's reached."""
    return tuple(round(c, 3) for c in info["center"])


def fin_rays(sk, info, verts, count=5, radius=0.03, part="bone", spine_part=None, reach=0.86):
    """Rays fanning from a fin's root to its edge, inside its own outline. `info` is sections.island_info of the fin."""
    pts = list({i for fi in info["faces"] for i in verts["faces"][fi]})
    coords = [verts["verts"][i] for i in pts]
    axis = sk.axis
    root = min(coords, key=lambda p: geo.length(geo.sub(p, sk.prof.centre(p[axis]))))
    centre = info["center"]
    root = geo.lerp(root, centre, 0.12)
    # Directions round the root, from the fin's own farthest points.
    far = sorted(coords, key=lambda p: -geo.length(geo.sub(p, root)))
    mean = geo.norm(geo.sub(centre, root))
    if geo.length(mean) < 1e-6:
        return
    # Spread: the two farthest points on either side of the fin's middle direction.
    n = None
    for a in far[:12]:
        c = geo.cross(geo.sub(a, root), mean)
        if geo.length(c) > 1e-6:
            n = geo.norm(c)
            break
    if n is None:
        return
    side = geo.norm(geo.cross(n, mean))
    best = {}
    buckets = max(count, 3)
    for p in coords:
        off = geo.sub(p, root)
        d = geo.length(off)
        if d < 1e-6:
            continue
        ang = math.atan2(geo.dot(off, side), geo.dot(off, mean))
        best.setdefault(round(ang * buckets / 1.4), (d, p))
        if d > best[round(ang * buckets / 1.4)][0]:
            best[round(ang * buckets / 1.4)] = (d, p)
    tips = [v[1] for k, v in sorted(best.items())]
    if len(tips) > count:
        tips = [tips[int(i * (len(tips) - 1) / (count - 1))] for i in range(count)]
    size = max(info["size"])
    r = max(radius * size, 0.004 * sk.span)
    # Rooted in the fin and not the spine: with the fin gone there's nothing holding them.
    with sk.free(root, at=centre, key=_fin_key(info)):
        for j, tip in enumerate(tips):
            end = geo.lerp(root, tip, reach)
            sk.rod([root, end], [r, 0.5 * r], part if not (spine_part and j == 0) else spine_part, anchor=root,
                   twist=n, sides=3)


def flat_fins(sk, the_plan, mb):
    """Every piece that's a thin plate: the fins, with their islands."""
    out = []
    for g in the_plan["groups"]:
        if any(g is m for m in the_plan["main"]):
            continue
        info = sections.island_info(mb, g)
        parts = {mb.parts[fi] for fi in g}
        if all(sections.is_tooth(p) for p in parts):
            continue
        if sections._is_flat(info) and max(info["size"]) > 0.05 * the_plan["length"]:
            out.append(info)
    return out


def all_fin_rays(sk, the_plan, mb, count=5, radius=0.03, part="bone", most=10):
    source = dict(faces=mb.faces, verts=mb.verts)
    fins = sorted(flat_fins(sk, the_plan, mb), key=lambda f: -f["area"])[:most]
    for info in fins:
        fin_rays(sk, info, source, count=count, radius=radius, part=part)


def skull(sk, a, b, part="bone", scale=0.72, sides=6, stations=4, sockets=None, top_bias=0.1, roof=None):
    """A faceted skull following the head's own outline from share a to share b, with dark sockets. `sockets`, a share
    down the body, puts the eyes there. roof(c), the height of the roof of the mouth at axis position c (None where
    there is no mouth), keeps the skull above it: scaled from the head's outline alone it filled the mouth, and showed
    in a parted grin or a filter feeder's gape as a pale cage (the basking shark's; the tiger shark's, 2026-11-24)."""
    along, across, up = _frame(sk)
    v = sk.prof.other[1]

    def section(f):
        c = sk.prof.centre(sk.at(f))
        hu, hv = sk.prof.half(sk.at(f))
        c = geo.add(c, geo.mul(up, top_bias * hv))
        su, sv = max(scale * hu, 0.01 * sk.span), max(scale * hv, 0.01 * sk.span)
        floor = roof(sk.at(f)) if roof else None
        if floor is not None:
            floor += 0.06 * hv
            top = c[v] + sv
            if c[v] - sv < floor:
                low = min(floor, top - 0.02 * sk.span)
                c = tuple(0.5 * (top + low) if k == v else c[k] for k in range(3))
                sv = 0.5 * (top - low)
        return c, su, sv

    st = [section(a + (b - a) * k / (stations - 1)) for k in range(stations)]
    sk.loft(st, part, sides=sides, anchor=st[-1][0])
    if sockets is not None and roof:
        c, su, sv = section(sockets)
        c = geo.add(c, geo.mul(up, 0.2 * sv))
        r = 0.17 * min(su, sv) + 0.002 * sk.span
        for s_ in (1, -1):
            q = geo.add(c, geo.mul(across, s_ * su * 0.86))
            sk.box(q, (along, up, across), (r, r, 0.1 * su + 0.06 * r), "socket", anchor=st[-1][0])
    elif sockets is not None:
        c = sk.prof.centre(sk.at(sockets))
        hu, hv = sk.prof.half(sk.at(sockets))
        c = geo.add(c, geo.mul(up, top_bias * hv + 0.15 * hv))
        r = 0.17 * min(hu, hv) * scale + 0.002 * sk.span
        for s in (1, -1):
            p = geo.add(c, geo.mul(across, s * scale * hu * 0.86))
            sk.box(p, (along, up, across), (r, r, 0.1 * scale * hu + 0.06 * r), "socket", anchor=st[-1][0])


def jaw_arc(sk, f0, f1, width=0.8, drop=0.6, radius=0.09, segments=4, part="bone"):
    """A U of jaw from its hinge at share f1, round the front at share f0: both halves, from the head's own outline."""
    along, across, up = _frame(sk)
    for s in (1, -1):
        pts = []
        for j in range(segments + 1):
            t = j / segments
            f = f1 + (f0 - f1) * t
            c = sk.at(f)
            p = sk.prof.centre(c)
            hu, hv = sk.prof.half(c)
            bend = math.cos(t * math.pi * 0.5)
            q = geo.add(p, geo.mul(across, s * width * hu * bend))
            q = geo.add(q, geo.mul(up, -drop * hv))
            pts.append(q)
        hu, hv = sk.prof.half(sk.at(f1))
        r = max(radius * min(hu, hv), 0.006 * sk.span)
        sk.rod(pts, r, part, anchor=pts[0], twist=along)


def jaws_on_lips(sk, top, jaw, radius, part="bone"):
    """Both jaws along a shark's own lips (studkit.shark's Shark.lips(), at the built size): each a U in two halves
    from the mouth's corner round to its front, set in from its lip and a little past it (the lower jaw under its lip,
    the upper one over its own), so it lies in the flesh that carries the teeth. jaw_arc lays its jaws by the head's
    outline alone; once the grins ran back under the eye over deep chins (2026-11-24), that left the lower jaw standing
    in the parted lips of the whole shark as a pale bar."""
    along, _across, _up = _frame(sk)
    for path, way in ((jaw, -1.0), (top, 1.0)):
        n = len(path)
        mid = n // 2
        for half in (range(0, mid + 1), range(n - 1, mid - 1, -1)):
            idx = list(half)
            pts, radii = [], []
            for j, i in enumerate(idx):
                t = j / max(1, len(idx) - 1)  # 0 at the corner, 1 at the front
                a, b = path[max(0, i - 1)], path[min(n - 1, i + 1)]
                tan = geo.norm((b[0] - a[0], b[1] - a[1], 0.0))
                out = geo.norm(geo.cross(tan, (0.0, 0.0, 1.0)))
                r = radius * (1.0 - 0.45 * t)
                q = geo.sub(path[i], geo.mul(out, 1.5 * r))
                pts.append((q[0], q[1], q[2] + way * 1.25 * r))
                radii.append(r)
            sk.rod(pts, radii, part, anchor=pts[0], twist=along)


def hoops(sk, fs, width=0.82, height=0.82, radius=0.05, segments=6, part="bone", open_top=False):
    """Rings across the body at shares `fs` down it (gill arches, frames): most of the way round, following the body's
    half width and height there."""
    along, across, up = _frame(sk)
    for f in fs:
        c = sk.at(f)
        p = sk.prof.centre(c)
        hu, hv = sk.prof.half(c)
        r = max(radius * min(hu, hv), 0.004 * sk.span)
        for s in (1, -1):
            pts = []
            for j in range(segments + 1):
                a = -math.pi * 0.5 + math.pi * j / segments
                if open_top and a > math.pi * 0.28:
                    break
                q = geo.add(p, geo.mul(across, s * width * hu * math.cos(a)))
                q = geo.add(q, geo.mul(up, height * hv * math.sin(a)))
                pts.append(q)
            sk.rod(pts, r, part, anchor=p, twist=along)


def _block_axes():
    return (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)


# ----------------------------------------------------------------- one per kind


def shark(sk, the_plan, mb, o):
    """Cartilage, not bone: a chondrocranium with a rostrum, jaws holding the model's own teeth, a basket of gill
    arches, a column of block vertebrae with neural arches, a girdle under each pair of fins, and radials in every fin.
    Sharks have next to no ribs, so the middle of the body is the column alone, and the upper tail lobe carries the
    column on into it."""
    gills = o.get("gills", 5)
    rig = o.get("_bones") or {}

    def share_of(name, end="head", fallback=None):
        b = rig.get(name)
        if not b:
            return fallback
        return max(0.0, min(1.0, (b[end][sk.axis] - sk.start) / sk.span))

    eye = o.get("eye") or share_of("EyeL", fallback=0.09)
    jaw_front = o.get("jaw_front") or share_of("Jaw", "tail", 0.05)
    hinge = o.get("jaw_hinge") or min(0.36, (share_of("MouthLowerL") or share_of("MouthCornerL") or eye + 0.08) + 0.01)
    head_end = o.get("skull_end", max(eye + 0.08, hinge + 0.01))
    mouth_back = hinge
    skull(sk, o.get("skull_start", 0.01), head_end, sockets=eye, scale=o.get("skull_scale", 0.68),
          top_bias=0.14, sides=6, stations=o.get("skull_stations", 5), roof=o.get("_roof"))
    if o.get("_lips"):
        hu, hv = sk.prof.half(sk.at(mouth_back))
        jaws_on_lips(sk, o["_lips"][0], o["_lips"][1], max(0.065 * min(hu, hv), 0.004 * sk.span))
    else:
        jaw_arc(sk, jaw_front, mouth_back, width=0.82, drop=0.52, radius=0.12)  # lower: Meckel's cartilage
        jaw_arc(sk, jaw_front + 0.01, mouth_back, width=0.74, drop=0.12, radius=0.09)  # upper: palatoquadrate
    start = o.get("gill_start", head_end + 0.01)
    end = o.get("gill_end", start + 0.015 * (gills + 4) + 0.03)
    hoops(sk, [start + (end - start) * k / max(gills - 1, 1) for k in range(gills)], width=0.8, height=0.72,
          radius=0.045, segments=o.get("gill_segments", 4), open_top=False)
    if o.get("rakers"):
        # Filter feeders: combs of rakers on each arch.
        along, across, up = _frame(sk)
        for k in range(gills):
            c = sk.at(start + (end - start) * k / max(gills - 1, 1))
            p = sk.prof.centre(c)
            hu, hv = sk.prof.half(c)
            for s in (1, -1):
                for j in range(o.get("rakers")):
                    a = -1.1 + 2.2 * (j + 0.5) / o.get("rakers")
                    q0 = geo.add(geo.add(p, geo.mul(across, s * 0.78 * hu * math.cos(a))), geo.mul(up, 0.7 * hv * math.sin(a)))
                    q1 = geo.lerp(q0, p, 0.28)
                    sk.rod([q0, q1], [0.018 * hu, 0.006 * hu], "bone_dark", anchor=p)
    # The column, running out into the upper tail lobe.
    count = max(6, int(o.get("vertebrae", 14) * o.get("detail", 1.0)))
    a, b = end + 0.005, o.get("column_end", 0.98)
    path = []
    fins = flat_fins(sk, the_plan, mb)
    along, across, up = _frame(sk)
    last = sk.prof.centre(sk.at(b))
    tail = [f for f in fins if f["center"][sk.axis] > sk.at(0.86) and f["center"][sk.prof.other[1]] >= last[sk.prof.other[1]]]
    lobe = None
    if tail:
        lobe = max(tail, key=lambda f: f["size"][sk.axis] + f["size"][sk.prof.other[1]])
        tip = max((mb.verts[i] for fi in lobe["faces"] for i in mb.faces[fi]), key=lambda p: geo.length(geo.sub(p, last)))
        steps = o.get("lobe_vertebrae", 4)
        path = [geo.lerp(last, tip, 0.88 * (k + 1) / steps) for k in range(steps)]
    spine(sk, a, b, count, size=o.get("column", 0.2), spines=o.get("neural", 0.46), haemal=0.34, path=path, part="bone",
          path_info=lobe)
    # Stub ribs: real sharks' are tiny, but they say "skeleton" at a glance.
    ribs(sk, end + 0.02, o.get("rib_end", 0.56), o.get("ribs", 5), reach=0.42, drop=0.5, radius=0.025, segments=2, part="bone_dark")
    # A dorsal spine (the horn shark's, the spiny dogfish's): a thick rod up each top fin's front edge.
    if o.get("fin_spines"):
        for info in flat_fins(sk, the_plan, mb):
            c = info["center"]
            if c[sk.prof.other[1]] > sk.prof.centre(c[sk.axis])[sk.prof.other[1]] and info["size"][sk.prof.other[1]] > 0.04 * sk.span:
                pts = [mb.verts[i] for fi in info["faces"] for i in mb.faces[fi]]
                root = min(pts, key=lambda p: geo.length(geo.sub(p, sk.prof.centre(p[sk.axis]))))
                tip = max(pts, key=lambda p: p[sk.prof.other[1]])
                with sk.free(root, at=c, key=_fin_key(info)):
                    sk.rod([root, tip], [0.012 * sk.span, 0.004 * sk.span], "bone", anchor=root)
    # Girdles: a hoop under the chest where the pectorals root, one by the pelvic fins.
    hoops(sk, [end + 0.01], width=0.74, height=0.68, radius=0.06, segments=3, open_top=True, part="bone_dark")
    all_fin_rays(sk, the_plan, mb, count=max(3, int(o.get("rays", 5) * o.get("detail", 1.0))), radius=0.02, part="bone",
                 most=int(10 * max(o.get("detail", 1.0), 0.6)))


def fish(sk, the_plan, mb, o):
    """A bony fish: skull with a gill cover, a column with long ribs and spines, and rays in every fin."""
    head_end = o.get("skull_end", 0.25)
    skull(sk, 0.02, head_end, sockets=o.get("eye", 0.13), scale=0.74, top_bias=0.1, stations=4)
    jaw_arc(sk, 0.03, head_end * 0.62, width=0.7, drop=0.55, radius=0.09, segments=3)
    # Gill cover: a plate on each side behind the skull.
    along, across, up = _frame(sk)
    c = sk.at(head_end - 0.015)
    p = sk.prof.centre(c)
    hu, hv = sk.prof.half(c)
    for s in (1, -1):
        plate = geo.add(p, geo.mul(across, s * 0.82 * hu))
        with sk.free(plate):
            sk.box(plate, (along, up, across), (0.05 * sk.span, 0.55 * hv, 0.05 * hu + 0.003 * sk.span), "bone_dark", anchor=p)
    a, b = head_end, o.get("column_end", 0.98)
    detail = o.get("detail", 1.0)
    spine(sk, a, b, max(5, int(o.get("vertebrae", 12) * detail)), size=0.2, spines=o.get("neural", 0.74),
          haemal=o.get("haemal", 0.7), tail_from=o.get("tail_from", 0.56))
    if o.get("ribs", 7):
        ribs(sk, a + 0.02, o.get("rib_end", 0.6), max(2, int(o.get("ribs", 7) * detail)), reach=0.82, drop=0.96,
             radius=0.05, segments=2 if detail < 1 else 3)
    all_fin_rays(sk, the_plan, mb, count=max(3, int(o.get("rays", 5) * detail)), radius=0.025, part="bone",
                 most=int(10 * max(detail, 0.6)))


def ray(sk, the_plan, mb, o):
    """A ray: a flat skull and jaw plates, a stiff column, and pectoral radials fanning across the whole disc."""
    along, across, up = _frame(sk)
    disc_end = o.get("disc_end", 0.5)
    skull(sk, 0.05, 0.17, sockets=0.09, scale=0.22, top_bias=0.0, stations=3)
    spine(sk, 0.15, o.get("column_end", 0.9), o.get("vertebrae", 12), size=0.1, spines=0.0, haemal=0.0)
    rays_n = o.get("radials", 8)
    y0, y1 = sk.at(0.02), sk.at(disc_end)
    # The widest the disc goes, from the body's outline.
    p0 = sk.prof.centre(sk.at(0.15))
    for k in range(rays_n):
        f = 0.04 + (disc_end - 0.06) * (k + 0.5) / rays_n
        c = sk.at(f)
        p = sk.prof.centre(sk.at(0.15 + (f - 0.04) * 0.5))
        hu, _ = sk.prof.half(c)
        for s in (1, -1):
            tip = geo.add(sk.prof.centre(c), geo.mul(across, s * 0.9 * hu))
            mid = geo.lerp(p, tip, 0.5)
            sk.rod([p, mid, tip], [0.012 * sk.span, 0.008 * sk.span, 0.004 * sk.span], "bone", anchor=p, twist=up)
    # Crossbars of the shoulder and hip girdles.
    for f in (0.2, disc_end - 0.04):
        c = sk.prof.centre(sk.at(f))
        hu, _ = sk.prof.half(sk.at(f))
        sk.box(c, (across, up, along), (0.42 * hu, 0.012 * sk.span, 0.008 * sk.span), "bone_dark", anchor=c)


def whale(sk, the_plan, mb, o):
    """A whale: an enormous skull, a jaw with its teeth, big ribs, a column to the flukes (which hold no bone beyond it),
    hand bones in the flippers, and a scrap of pelvis floating free."""
    along, across, up = _frame(sk)
    head_end = o.get("skull_end", 0.26)
    skull(sk, o.get("skull_start", 0.01), head_end, sockets=o.get("eye", head_end * 0.72), scale=o.get("skull_scale", 0.76),
          top_bias=o.get("skull_top", 0.16), stations=5, sides=6)
    jaw_arc(sk, o.get("jaw_front", 0.03), head_end * 0.92, width=o.get("jaw_width", 0.42), drop=0.72, radius=0.12, segments=4)
    a, b = head_end, o.get("column_end", 0.98)
    detail = o.get("detail", 1.0)
    spine(sk, a, b, max(7, int(o.get("vertebrae", 16) * detail)), size=0.2, spines=0.5, haemal=0.34, tail_from=0.62)
    ribs(sk, a + 0.01, o.get("rib_end", 0.56), max(4, int(o.get("ribs", 9) * detail)), reach=0.86, drop=0.96, radius=0.05,
         segments=3)
    # Pelvis: two short rods hanging free, all that's left of hind legs.
    c = sk.at(0.66)
    p = sk.prof.centre(c)
    hu, hv = sk.prof.half(c)
    for s in (1, -1):
        q = geo.add(p, geo.mul(across, s * 0.34 * hu))
        with sk.free(geo.sub(q, geo.mul(up, 0.6 * hv))):
            sk.rod([geo.sub(q, geo.mul(up, 0.55 * hv)), geo.add(geo.sub(q, geo.mul(up, 0.72 * hv)), geo.mul(along, 0.03 * sk.span))],
                   0.02 * hv + 0.002 * sk.span, "bone_dark", anchor=p)
    # Flippers: the fins with the broadest reach out from the body, with hand bones in rows.
    fins = sorted(flat_fins(sk, the_plan, mb), key=lambda f: -abs(f["center"][sk.prof.other[0]]))[:2]
    source = dict(faces=mb.faces, verts=mb.verts)
    for info in fins:
        fin_rays(sk, info, source, count=4, radius=0.04, part="bone")


def turtle(sk, the_plan, mb, o):
    """A turtle: its ribs and spine grow into the shell, so what's left is a roof of flat ribs over a backbone, the
    belly plate under it, a beaked skull on a neck and long bones in the flippers."""
    along, across, up = _frame(sk)
    skull(sk, 0.0, 0.16, sockets=0.07, scale=0.62, top_bias=0.1, stations=4, sides=5)
    a, b = o.get("shell_start", 0.2), o.get("shell_end", 0.86)
    spine(sk, a, b, o.get("vertebrae", 8), size=0.08, spines=0.0, haemal=0.0)
    count = o.get("ribs", 7)
    for k in range(count):
        c = sk.at(a + (b - a) * (k + 0.5) / count)
        p = sk.prof.centre(c)
        hu, hv = sk.prof.half(c)
        for s in (1, -1):
            pts = []
            for j in range(4):
                t = j / 3
                q = geo.add(p, geo.mul(across, s * 0.92 * hu * math.sin(t * 1.35)))
                q = geo.add(q, geo.mul(up, hv * (0.72 - 0.75 * t * t)))
                pts.append(q)
            sk.rod(pts, [0.05 * hu, 0.05 * hu, 0.04 * hu, 0.03 * hu], "bone", anchor=p, twist=along)
    # The plastron's bars.
    for f in (a + 0.14, 0.5 * (a + b), b - 0.14):
        c = sk.prof.centre(sk.at(f))
        hu, hv = sk.prof.half(sk.at(f))
        bar = geo.sub(c, geo.mul(up, 0.72 * hv))
        with sk.free(bar):
            sk.box(bar, (across, up, along), (0.7 * hu, 0.04 * hv + 0.002 * sk.span, 0.04 * sk.span), "bone_dark", anchor=c)
    source = dict(faces=mb.faces, verts=mb.verts)
    for info in sorted(flat_fins(sk, the_plan, mb), key=lambda f: -f["area"])[:4]:
        fin_rays(sk, info, source, count=4, radius=0.03, part="bone")


def bird(sk, the_plan, mb, o):
    """A gull: a beaked skull on a neck, a keel under the breast and hollow wing bones."""
    along, across, up = _frame(sk)
    # Its head is a piece of its own: the skull goes inside that.
    head_points = [mb.verts[i] for fi, part in enumerate(mb.parts) if part == "head" for i in mb.faces[fi]]
    if head_points:
        lo = [min(p[k] for p in head_points) for k in range(3)]
        hi = [max(p[k] for p in head_points) for k in range(3)]
        mid = tuple(0.5 * (lo[k] + hi[k]) for k in range(3))
        half = tuple(0.34 * (hi[k] - lo[k]) for k in range(3))
        sk.box(mid, _block_axes(), half, "bone", anchor=sk.prof.centre(sk.at(0.3)))
    spine(sk, 0.06, 0.9, 8, size=0.14, spines=0.3, haemal=0.0)
    c = sk.prof.centre(sk.at(0.48))
    hu, hv = sk.prof.half(sk.at(0.48))
    sk.box(geo.sub(c, geo.mul(up, 0.58 * hv)), (across, up, along), (0.05 * hu, 0.42 * hv, 0.18 * sk.span), "bone", anchor=c)
    ribs(sk, 0.34, 0.66, 4, reach=0.8, drop=0.9, radius=0.05, segments=2)
    all_fin_rays(sk, the_plan, mb, count=3, radius=0.03, part="bone", most=2)


def crab(sk, the_plan, mb, o):
    """A crab's skeleton is its shell, so under it are the plates that brace it and the tendons that work its legs: a
    lattice of pale struts over the centre, and a white rod down every limb."""
    along, across, up = _frame(sk)
    c = sk.prof.centre(sk.at(0.5))
    hu, hv = sk.prof.half(sk.at(0.5))
    centre = geo.add(c, geo.mul(up, 0.05 * hv))
    n = o.get("struts", 6)
    for k in range(n):
        a = math.pi * 2 * (k + 0.5) / n
        tip = geo.add(geo.add(centre, geo.mul(across, 0.7 * hu * math.cos(a))), geo.mul(along, 0.7 * (sk.span * 0.5) * math.sin(a)))
        sk.rod([centre, tip], [0.06 * hv + 0.004 * sk.span, 0.03 * hv + 0.002 * sk.span], "bone", anchor=centre, twist=up)
    # Rods down each limb: from the piece's end nearest the body to its far end.
    for g in the_plan["groups"]:
        if any(g is m for m in the_plan["main"]):
            continue
        info = sections.island_info(mb, g)
        if max(info["size"]) < 0.1 * the_plan["length"]:
            continue
        pts = [mb.verts[i] for fi in g for i in mb.faces[fi]]
        root = min(pts, key=lambda p: geo.length(geo.sub(p, centre)))
        tip = max(pts, key=lambda p: geo.length(geo.sub(p, root)))
        size = min(info["size"]) * 0.22 + 0.002 * sk.span
        with sk.free(root):
            sk.rod([geo.lerp(root, tip, 0.05), geo.lerp(root, tip, 0.9)], [size, 0.6 * size], "bone", anchor=root)


def squid(sk, the_plan, mb, o):
    """A squid has no bones: a long feather of a pen under its mantle's back, a dark beak in its head, and two round
    balance stones behind the eyes. Arms are all muscle, so nothing's left of them."""
    along, across, up = _frame(sk)
    a, b = o.get("pen_start", 0.32), o.get("pen_end", 0.98)
    if o.get("head_first_mantle"):
        a, b = o["head_first_mantle"]
    n = 6
    st = []
    for k in range(n):
        f = a + (b - a) * k / (n - 1)
        c = sk.prof.centre(sk.at(f))
        hu, hv = sk.prof.half(sk.at(f))
        w = 0.42 * hu * math.sin(math.pi * (0.12 + 0.76 * (k / (n - 1)))) + 0.01 * sk.span
        st.append((geo.add(c, geo.mul(up, 0.62 * hv)), w, 0.04 * hv + 0.002 * sk.span))
    with sk.free(st[0][0], at=st[n // 2][0]):
        sk.loft(st, "bone", sides=4, anchor=st[0][0])
    # The beak, down in the arms' middle: two dark wedges.
    f = o.get("beak", 0.27)
    c = sk.prof.centre(sk.at(f))
    hu, hv = sk.prof.half(sk.at(f))
    r = 0.42 * min(hu, hv) + 0.004 * sk.span
    with sk.free(c):
        sk.box(geo.add(c, geo.mul(up, 0.35 * r)), (across, up, along), (0.8 * r, 0.6 * r, 1.0 * r), "beak", anchor=c)
        sk.box(geo.sub(c, geo.mul(up, 0.45 * r)), (across, up, along), (0.7 * r, 0.5 * r, 0.8 * r), "beak", anchor=c)


def jelly(sk, the_plan, mb, o):
    """A jellyfish has nothing hard at all: under the bell, a cross of four horseshoe gonads and the stomach they ring,
    glowing on the volt jelly."""
    along, across, up = _frame(sk)
    # Models run from the tentacles' ends up: the bell's near the top.
    c = sk.prof.centre(sk.at(o.get("centre", 0.8)))
    hu, hv = sk.prof.half(sk.at(o.get("centre", 0.8)))
    span = sk.span
    r = 0.42 * max(hu, hv)
    for k in range(4):
        a = math.pi * 0.5 * k + math.pi * 0.25
        cen = geo.add(geo.add(c, geo.mul(across, r * math.cos(a))), geo.mul(up, r * math.sin(a)))
        pts = []
        for j in range(5):
            t = -1.2 + 2.4 * j / 4
            pts.append(geo.add(geo.add(cen, geo.mul(across, 0.45 * r * math.cos(a + t))), geo.mul(up, 0.45 * r * math.sin(a + t))))
        sk.rod(pts, 0.14 * r, "organ", anchor=c, twist=along)
    sk.box(c, (across, up, along), (0.4 * r, 0.4 * r, 0.03 * span + 0.2 * r), "bone", anchor=c)


def serpent(sk, the_plan, mb, o):
    """A long body, eel or sea serpent: a skull, then a very long column with a rib pair on every block."""
    along, across, up = _frame(sk)
    head_end = o.get("skull_end", 0.1)
    skull(sk, 0.0, head_end, sockets=head_end * 0.5, scale=0.72, top_bias=0.1, stations=4)
    jaw_arc(sk, 0.01, head_end * 0.8, width=0.7, drop=0.55, radius=0.1, segments=3)
    count = o.get("vertebrae", 24)
    spine(sk, head_end, 0.98, count, size=0.22, spines=0.4, haemal=0.0, tail_from=2.0)
    if o.get("ribs", True):
        ribs(sk, head_end, o.get("rib_end", 0.92), o.get("rib_pairs", count), reach=0.82, drop=0.9, radius=0.05, segments=2)
    all_fin_rays(sk, the_plan, mb, count=3, radius=0.02, part="bone", most=o.get("fins", 4))


def brute(sk, the_plan, mb, o):
    """Something that stands: skull on top, spine down its back, ribs, and a rod down every limb. The body runs along
    Z here, head up, so the rings run down it."""
    along, across, up = _frame(sk)
    prof = sk.prof
    top = prof.end
    bottom = prof.start
    f_skull = o.get("skull", (0.78, 1.0))
    skull(sk, f_skull[0], f_skull[1], scale=o.get("skull_scale", 0.62), top_bias=0.0, stations=4)
    a, b = o.get("spine", (0.32, 0.8))
    spine(sk, a, b, o.get("vertebrae", 9), size=0.14, spines=0.36, haemal=0.0, tail_from=2.0)
    ribs(sk, o.get("rib_from", 0.55), b - 0.02, o.get("ribs", 5), reach=0.82, drop=0.9, radius=0.05, segments=3)
    centre = prof.centre(top * 0.5 + bottom * 0.5)
    for g in the_plan["groups"]:
        if any(g is m for m in the_plan["main"]):
            continue
        info = sections.island_info(mb, g)
        if max(info["size"]) < 0.14 * the_plan["length"]:
            continue
        pts = [mb.verts[i] for fi in g for i in mb.faces[fi]]
        root = min(pts, key=lambda p: geo.length(geo.sub(p, centre)))
        tip = max(pts, key=lambda p: geo.length(geo.sub(p, root)))
        size = min(info["size"]) * 0.11 + 0.002 * sk.span
        mid = geo.lerp(root, tip, 0.5)
        with sk.free(root):
            sk.rod([geo.lerp(root, tip, 0.04), mid], [size, 0.8 * size], "bone", anchor=root)
            sk.rod([mid, geo.lerp(root, tip, 0.94)], [0.8 * size, 0.5 * size], "bone", anchor=root)


def void(sk, the_plan, mb, o):
    """Nothing solid at all: a dark, smoky core with a few pale knots hanging in it (the umibozu)."""
    along, across, up = _frame(sk)
    c = sk.prof.centre(sk.at(o.get("centre", 0.55)))
    hu, hv = sk.prof.half(sk.at(o.get("centre", 0.55)))
    r = 0.45 * min(hu, hv)
    sk.box(c, (across, up, along), (r, r, r), "socket", anchor=c)
    for k in range(o.get("knots", 8)):
        a = 2.4 * k
        q = geo.add(geo.add(c, geo.mul(across, 1.3 * r * math.cos(a))), geo.mul(along, 1.3 * r * math.sin(a)))
        q = geo.add(q, geo.mul(up, 0.9 * r * math.sin(1.7 * a)))
        s = 0.12 * r
        sk.box(q, (across, up, along), (s, s, s), "organ", anchor=c)


def _hull_hoops(sk, mb, fs, radius, part="bone", corners=10, inset=0.95):
    """Frames at shares `fs` down the body, each following the hull's real outline there, just inside it."""
    along, _, _ = _frame(sk)
    for f in fs:
        c = sk.at(f)
        p = sk.prof.centre(c)
        pts = [geo.lerp(p, q, inset) for q in sk.prof.outline(mb, c, corners)]
        sk.hoop(pts, radius, part, anchor=p, closed=True, twist=along)


def _keel(sk, a, b, radius, offsets, part="bone_dark", stations=6):
    along, across, up = _frame(sk)
    for ox, oz in offsets:
        pts = []
        for k in range(stations + 1):
            c = sk.at(a + (b - a) * k / stations)
            p = sk.prof.centre(c)
            hu, hv = sk.prof.half(c)
            pts.append(geo.add(geo.add(p, geo.mul(across, ox * hu)), geo.mul(up, oz * hv)))
        # One rod per stretch, each on its own ring's bone, so it bends with the rings.
        for k in range(stations):
            sk.rod([pts[k], pts[k + 1]], radius, part, anchor=geo.lerp(pts[k], pts[k + 1], 0.5), twist=up)


def boat(sk, the_plan, mb, o):
    """A boat with its plating gone: a keel, ribs up each side, deck beams, an engine and shaft."""
    along, across, up = _frame(sk)
    frames = o.get("frames", 9)
    r = o.get("frame_r", 0.0045) * sk.span
    fs = [0.08 + 0.84 * (k + 0.5) / frames for k in range(frames)]
    _hull_hoops(sk, mb, fs, r, "bone")
    _keel(sk, 0.04, 0.96, 1.4 * r, [(0, -0.96), (0.7, 0.2), (-0.7, 0.2)], "bone_dark")
    c = sk.prof.centre(sk.at(0.66))
    hu, hv = sk.prof.half(sk.at(0.66))
    with sk.free(geo.sub(c, geo.mul(up, 0.35 * hv))):
        sk.box(geo.sub(c, geo.mul(up, 0.35 * hv)), (across, up, along), (0.32 * hu, 0.3 * hv, 0.09 * sk.span), "socket", anchor=c)
        sk.rod([geo.sub(c, geo.mul(up, 0.45 * hv)), geo.sub(sk.prof.centre(sk.at(0.97)), geo.mul(up, 0.6 * hv))], 0.6 * r, "bone_dark", anchor=c, twist=up)


def sub(sk, the_plan, mb, o):
    """A submarine: a pressure hull of ring frames, stringers, bulkheads across it and a reactor and engine block."""
    along, across, up = _frame(sk)
    frames = o.get("frames", 11)
    r = o.get("frame_r", 0.004) * sk.span
    a, b = o.get("hull", (0.04, 0.92))
    fs = [a + (b - a) * (k + 0.5) / frames for k in range(frames)]
    _hull_hoops(sk, mb, fs, r, "bone", inset=0.9)
    _keel(sk, a, b, 0.8 * r, [(0.9, 0), (-0.9, 0), (0, 0.9), (0, -0.9)], "bone_dark")
    for f in o.get("bulkheads", (0.25, 0.5, 0.75)):
        c = sk.prof.centre(sk.at(f))
        hu, hv = sk.prof.half(sk.at(f))
        sk.box(c, (across, up, along), (0.8 * hu, 0.8 * hv, 0.6 * r), "organ", anchor=c)
    c = sk.prof.centre(sk.at(o.get("engine", 0.68)))
    hu, hv = sk.prof.half(sk.at(o.get("engine", 0.68)))
    with sk.free(c):
        sk.box(c, (across, up, along), (0.5 * hu, 0.5 * hv, 0.09 * sk.span), "socket", anchor=c)


def plane(sk, the_plan, mb, o):
    """An aircraft: fuselage frames and stringers; and in each wing a spar with ribs along it."""
    along, across, up = _frame(sk)
    frames = o.get("frames", 12)
    r = o.get("frame_r", 0.0035) * sk.span
    fs = [0.06 + 0.88 * (k + 0.5) / frames for k in range(frames)]
    _hull_hoops(sk, mb, fs, r, "bone", inset=0.92)
    _keel(sk, 0.05, 0.95, 0.8 * r, [(0.92, 0), (-0.92, 0), (0, 0.92), (0, -0.92)], "bone_dark")
    # Wings and tail: any wide flat piece: a spar along its span, with ribs across.
    for info in sorted(flat_fins(sk, the_plan, mb), key=lambda f: -f["area"])[:o.get("wings", 6)]:
        pts = [mb.verts[i] for fi in info["faces"] for i in mb.faces[fi]]
        root = min(pts, key=lambda p: geo.length(geo.sub(p, sk.prof.centre(p[sk.axis]))))
        tip = max(pts, key=lambda p: geo.length(geo.sub(p, root)))
        span_len = geo.length(geo.sub(tip, root))
        chord = 0.5 * min(info["size"][sk.axis] if info["size"][sk.axis] > 1e-3 else span_len, span_len)
        n = max(3, int(span_len / max(chord, 1e-3)) + 2)
        with sk.free(root, at=info["center"], key=_fin_key(info)):
            sk.rod([root, geo.lerp(root, tip, 0.96)], [1.2 * r, 0.7 * r], "bone_dark", anchor=root)
            for k in range(1, n):
                p = geo.lerp(root, tip, k / n)
                sk.rod([geo.add(p, geo.mul(along, -0.45 * chord * (1 - 0.6 * k / n))),
                        geo.add(p, geo.mul(along, 0.45 * chord * (1 - 0.6 * k / n)))], 0.5 * r, "bone", anchor=root)
    c = sk.prof.centre(sk.at(o.get("engine", 0.6)))
    hu, hv = sk.prof.half(sk.at(o.get("engine", 0.6)))
    with sk.free(c):
        sk.box(c, (across, up, along), (0.45 * hu, 0.45 * hv, 0.1 * sk.span), "socket", anchor=c)


def ship(sk, the_plan, mb, o):
    """A big ship: closely set frames, keel and stringers, deck after deck across them, and an engine room."""
    along, across, up = _frame(sk)
    frames = o.get("frames", 16)
    r = o.get("frame_r", 0.0028) * sk.span
    fs = [0.04 + 0.92 * (k + 0.5) / frames for k in range(frames)]
    _hull_hoops(sk, mb, fs, r, "bone")
    _keel(sk, 0.02, 0.98, 1.3 * r, [(0, -0.96), (0.9, -0.3), (-0.9, -0.3), (0.9, 0.4), (-0.9, 0.4)], "bone_dark", stations=10)
    for level in o.get("decks", (-0.25, 0.2, 0.6)):
        for k in range(o.get("deck_panels", 8)):
            f0 = 0.1 + 0.8 * k / o.get("deck_panels", 8)
            f1 = 0.1 + 0.8 * (k + 1) / o.get("deck_panels", 8)
            c = sk.prof.centre(sk.at(0.5 * (f0 + f1)))
            hu, hv = sk.prof.half(sk.at(0.5 * (f0 + f1)))
            p = geo.add(c, geo.mul(up, level * hv))
            sk.box(p, (across, up, along), (0.86 * hu, 0.5 * r, 0.45 * sk.span * (f1 - f0)), "organ", anchor=p)
    c = sk.prof.centre(sk.at(o.get("engine", 0.72)))
    hu, hv = sk.prof.half(sk.at(o.get("engine", 0.72)))
    with sk.free(geo.sub(c, geo.mul(up, 0.45 * hv))):
        sk.box(geo.sub(c, geo.mul(up, 0.45 * hv)), (across, up, along), (0.5 * hu, 0.28 * hv, 0.06 * sk.span), "socket", anchor=c)


# How much skeleton a model's budget class gets: an NPC's triangles are few, a boss has room.
DETAIL = dict(player=1.0, vehicle=1.0, boss=1.2, npc=0.6, prop=0.8, projectile=0.5)

KINDS = dict(shark=shark, fish=fish, ray=ray, whale=whale, turtle=turtle, bird=bird, crab=crab, squid=squid,
             jelly=jelly, serpent=serpent, brute=brute, void=void, boat=boat, sub=sub, plane=plane, ship=ship)
# What each kind's skeleton is made of (PALETTES).
MATERIAL = dict(shark="cartilage", fish="bone", ray="cartilage", whale="bone", turtle="bone", bird="bone",
                crab="bone", squid="cartilage", jelly="cartilage", serpent="bone", brute="bone", void="bone",
                boat="steel", sub="steel", plane="alloy", ship="steel")


class BodyProfile:
    """A studkit.shark body's own outline for its skeleton: the middle and half sizes from the Shark's stations where
    the body runs, and the sliced Profile's everywhere else (the tail fin) and for all it has besides. Sliced from the
    mesh, the outline took in the fins: the blue shark's scythes made its girdle and gill arches stand outside its
    slim body (2026-11-24)."""

    def __init__(self, prof, shark):
        self._prof, self._sh, self._k = prof, shark, getattr(shark, "scale", 1.0)
        ys = [st["y"] for st in shark.stations]
        self._lo, self._hi = ys[0] * self._k, ys[-1] * self._k

    def __getattr__(self, name):
        return getattr(self._prof, name)

    def _inside(self, c):
        return self._prof.axis == 1 and self._lo <= c <= self._hi

    def centre(self, c):
        if not self._inside(c):
            return self._prof.centre(c)
        return (0.0, c, self._sh.body.params_at(c / self._k)["zc"] * self._k)

    def half(self, c):
        if not self._inside(c):
            return self._prof.half(c)
        q = self._sh.body.params_at(c / self._k)
        return q["w"] * self._k, q["h"] * self._k


def _shark_roof(sh, c):
    """The height of the roof of a Shark's mouth at built axis position c: the palate's top between the front of the
    mouth and its corner, the throat's rising behind it for a mouth's length, and None elsewhere."""
    k = getattr(sh, "scale", 1.0)
    y = c / k
    length = sh.corner - sh.front
    if y < sh.front - 0.15 * length or y > sh.corner + length:
        return None
    yy = max(sh.front, min(sh.corner, y))
    z = sh.mouth_z(yy) + sh.slot_at(yy)[0]
    if y > sh.corner:
        q = sh.body.params_at(sh.corner)
        z += 0.3 * (q["zc"] - sh.mouth_z(sh.corner)) * min(1.0, (y - sh.corner) / max(1e-9, 0.5 * length))
    return z * k


def _shark_lips(recipe):
    """A studkit.shark recipe's lips at the built size, (upper, lower), as its mesh has them: the lower one turned
    about the jaw's pivot by the resting gape (Shark.finish). None for a recipe with no SHARK or no mouth cut."""
    sh = getattr(recipe, "SHARK", None)
    if sh is None or not hasattr(sh, "lips") or not hasattr(sh, "hinges"):
        return None
    try:
        top, jaw = sh.lips()
    except Exception:  # noqa: BLE001  (a head built another way)
        return None
    if getattr(sh, "rest_gape", 0.0):
        hy, hz = sh.hinges[1]
        a = math.radians(sh.rest_gape)
        c, sn = math.cos(a), math.sin(a)
        jaw = [(q[0], hy + (q[1] - hy) * c - (q[2] - hz) * sn, hz + (q[1] - hy) * sn + (q[2] - hz) * c) for q in jaw]
    k = getattr(sh, "scale", 1.0)
    return [tuple(v * k for v in q) for q in top], [tuple(v * k for v in q) for q in jaw]


def build(mb, the_plan, source, insides, bone_of_ring, recipe=None):
    """Builds `insides`'s kind of skeleton into mb (a fresh MeshBuilder), each piece on its ring's bone or a bone of its own.
    Returns its palette and what got a bone of its own (Sk.free)."""
    kind = insides.get("kind", "fish")
    sk = Sk(mb, the_plan, bone_of_ring)
    o = dict(insides)
    if recipe is not None:
        o.setdefault("_bones", {b["name"]: b for b in getattr(recipe, "BONES", [])})
        o.setdefault("detail", DETAIL.get(getattr(recipe, "CLASS", "player"), 1.0))
        lips = _shark_lips(recipe)
        if lips and kind == "shark":
            o.setdefault("_lips", lips)
            sh = recipe.SHARK
            sk.prof = BodyProfile(sk.prof, sh)
            o.setdefault("_roof", lambda c, sh=sh: _shark_roof(sh, c))
    KINDS[kind](sk, the_plan, source, o)
    material = insides.get("material", MATERIAL.get(kind, "bone"))
    palette = dict(PALETTES[material])
    palette.update(insides.get("palette", {}))
    return palette, sk.free_groups
