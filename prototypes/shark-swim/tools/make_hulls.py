"""Write the game's src/shared/Swim/SharkHulls.luau: each player shark's body cut into the pieces its ragdoll is made of
on land, each piece's shape as a convex hull (wiki/systems/shark-movement.md, "On land").

    python prototypes/shark-swim/tools/make_hulls.py              # exports every shark's build with Blender first
    python prototypes/shark-swim/tools/make_hulls.py --no-export  # reuses .cache/hulls/ from the last run

It exports each player shark's build (art/models/<name>/build/<name>.blend) with the swim viewer's exporter into
.cache/hulls/ (git-ignored; the swim viewer's own models/ isn't touched) and reads the skinned mesh back out of each
GLB. The pieces:

- the fins: a pectoral fin (both its bones), and the fins welded to the body they hang off (Dorsal, Dorsal2,
  TailUpper, TailLower, TailWhip). A triangle is a fin's when at least two of its corners are held mostly by that
  fin's bones.
- the body's chain, from what's left: sliced across its length at its joints, so Head (with the jaw and face) is
  everything ahead of the neck, Chest from the centre joint to the neck, Spine1 to Spine4 from one joint to the next,
  and Tail from its joint to the end of the body. Each slice reaches OVERLAP of the shark's length past its joints, so
  neighbours overlap there and a bend opens no gap. The triangles are clipped at the slice's ends, not just sorted:
  the mesh has rings of corners with long faces between them, and a slice between two rings would otherwise be
  missed, or flat.

A slice too concave for one hull (a hammerhead's head, a flared pelvic fin) is cut in two across its length where
that saves the most volume, and again, up to SPLIT_MOST hulls of one body, named Head, Head_2, Head_3.

Each piece's hull is cut down to at most MAX_POINTS (or MAX_FIN_POINTS) of its corners, adding the corner farthest
outside the hull so far until none is more than TOLERANCE of the piece's size outside it, so a few points keep its
shape.

Points are in the export's space (+Y up, the snout towards +Z, studs as built: the space SharkRigs is in), each axis
an int16 in 1/16384ths of the shark's built length (snout to its farthest tail tip), little-endian x y z, base64. The
game builds each hull as a mesh at runtime, collisions and all, and uploads nothing.

Also prints, per shark, how many points each piece kept and the body's hulls' volume next to the rig's.
"""
import base64
import glob
import json
import os
import shutil
import struct
import subprocess
import sys

import numpy as np
from scipy.spatial import ConvexHull

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CACHE = os.path.join(ROOT, ".cache", "hulls")
EXPORTER = os.path.join(ROOT, "prototypes", "shark-viewer", "tools", "export_glb_blender.py")
MANIFEST = os.path.join(ROOT, "prototypes", "shark-viewer", "models", "manifest.json")
OUT = os.path.join(ROOT, "src", "shared", "Swim", "SharkHulls.luau")
BLENDER = os.environ.get("BLENDER", "C:/Program Files/Blender Foundation/Blender 5.1/blender.exe")

# The ragdoll's bodies, and the fins welded to one of them.
BODIES = ["Head", "Chest", "Spine1", "Spine2", "Spine3", "Spine4", "Tail", "PectoralL", "PectoralR"]
WELDED = ["Dorsal", "Dorsal2", "TailUpper", "TailLower", "TailWhip"]
PIECES = BODIES + WELDED
# A bone outside the list belongs to the piece its nearest listed ancestor is, except these.
ALSO = {"Root": "Chest"}
FINS = ["PectoralL", "PectoralR"] + WELDED
CHAIN = ["Head", "Chest", "Spine1", "Spine2", "Spine3", "Spine4", "Tail"]
OVERLAP = 0.015  # of the built length, past each joint
# A slice whose hull is too full of nothing (a hammerhead's head: the hull fills in behind the hammer's wings) is cut
# in two across its length where that saves the most hull, and each half again, up to SPLIT_MOST hulls, while a cut
# saves at least SPLIT_SAVES of the hull's volume. Its hulls are all one body's.
SPLIT_MOST = 3
SPLIT_SAVES = 0.15
SPLIT_TRIES = 15
MAX_POINTS = 24
MAX_FIN_POINTS = 14
TOLERANCE = 0.02  # of the piece's bounding box diagonal
SCALE = 16384  # int16 units in one built length


def export(names):
    os.makedirs(CACHE, exist_ok=True)
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", EXPORTER, "--", CACHE] + names,
                       capture_output=True, text=True, cwd=ROOT)
    for line in (r.stdout + r.stderr).splitlines():
        if line.startswith("EXPORT_FAILED"):
            print(line)
    if r.returncode:
        sys.exit("Blender failed: %d" % r.returncode)


def read_glb(path):
    data = open(path, "rb").read()
    assert data[:4] == b"glTF", path
    pos, doc, binary = 12, None, b""
    while pos < len(data):
        size, kind = struct.unpack_from("<I4s", data, pos)
        chunk = data[pos + 8:pos + 8 + size]
        if kind == b"JSON":
            doc = json.loads(chunk)
        elif kind == b"BIN\x00":
            binary = chunk
        pos += 8 + size

    def accessor(index):
        acc = doc["accessors"][index]
        view = doc["bufferViews"][acc["bufferView"]]
        kinds = {5126: np.float32, 5121: np.uint8, 5123: np.uint16, 5125: np.uint32}
        comps = {"VEC3": 3, "VEC4": 4, "VEC2": 2, "SCALAR": 1}[acc["type"]]
        dtype = kinds[acc["componentType"]]
        start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        stride = view.get("byteStride")
        count = acc["count"]
        item = np.dtype(dtype).itemsize * comps
        if stride and stride != item:
            raw = np.frombuffer(binary, np.uint8, count * stride, start).reshape(count, stride)[:, :item]
            return np.frombuffer(raw.tobytes(), dtype).reshape(count, comps)
        return np.frombuffer(binary, dtype, count * comps, start).reshape(count, comps)

    skin = doc["skins"][0]
    joint_names = [doc["nodes"][j]["name"] for j in skin["joints"]]
    positions, joints, weights, triangles = [], [], [], []
    base = 0
    for mesh in doc["meshes"]:
        for prim in mesh["primitives"]:
            a = prim["attributes"]
            if "JOINTS_0" not in a:
                continue
            p = accessor(a["POSITION"]).astype(np.float64)
            positions.append(p)
            joints.append(accessor(a["JOINTS_0"]).astype(np.int64))
            weights.append(accessor(a["WEIGHTS_0"]).astype(np.float64))
            triangles.append(accessor(prim["indices"]).astype(np.int64).reshape(-1, 3) + base)
            base += len(p)
    return (np.concatenate(positions), np.concatenate(joints), np.concatenate(weights), np.concatenate(triangles),
            joint_names)


def piece_of(bone, bones):
    """The piece a bone's vertices go to: itself if it's one, else its nearest ancestor's."""
    name = bone
    while name is not None:
        if name in ALSO:
            return ALSO[name]
        if name in PIECES:
            return name
        name = bones[name]["parent"] if name in bones else None
    return None


def simplify(points, most, tolerance):
    """At most `most` of the hull's corners, added farthest-outside first until none is `tolerance` outside."""
    hull = ConvexHull(points, qhull_options="QJ")
    corners = points[np.unique(hull.vertices)]
    if len(corners) <= most:
        return corners
    # Start from a tetrahedron: the farthest pair, the farthest from their line, the farthest from that plane.
    d = np.linalg.norm(corners[:, None, :] - corners[None, :, :], axis=2)
    a, b = np.unravel_index(np.argmax(d), d.shape)
    ab = corners[b] - corners[a]
    ab /= np.linalg.norm(ab)
    off = corners - corners[a]
    line = np.linalg.norm(off - np.outer(off @ ab, ab), axis=1)
    c = int(np.argmax(line))
    normal = np.cross(ab, corners[c] - corners[a])
    normal /= max(np.linalg.norm(normal), 1e-12)
    e = int(np.argmax(np.abs(off @ normal)))
    chosen = [int(a), int(b), c, e]
    while len(chosen) < most:
        h = ConvexHull(corners[chosen], qhull_options="QJ")
        outside = (corners @ h.equations[:, :3].T + h.equations[:, 3]).max(axis=1)
        i = int(np.argmax(outside))
        if outside[i] <= tolerance:
            break
        chosen.append(i)
    return corners[chosen]


def built_length(bones):
    snout = bones["Head"]["tail"][2]
    tip = bones["Tail"]["tail"][2]
    for name in ("TailUpper", "TailLower", "TailWhip"):
        if name in bones:
            tip = min(tip, bones[name]["tail"][2])
    return snout - tip


def prepare(triangles):
    """The corners and the edges of a list of triangles, for clip."""
    tris = np.array(triangles, dtype=np.int64).reshape(-1, 3)
    edges = np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]])
    edges = np.unique(np.sort(edges, axis=1), axis=0)
    return np.unique(tris.reshape(-1)), edges


def clip(prepared, positions, lo, hi):
    """Every point of the triangles' surface with z between lo and hi that a hull of it needs: their corners in the
    slice, and where their edges cross its ends. (Clipping each triangle gives the same hull, much more slowly.)"""
    corners, edges = prepared
    p = positions[corners]
    z = p[:, 2]
    out = [p[(z >= lo) & (z <= hi)]]
    a, b = positions[edges[:, 0]], positions[edges[:, 1]]
    for plane in (lo, hi):
        if not np.isfinite(plane):
            continue
        za, zb = a[:, 2] - plane, b[:, 2] - plane
        cross = za * zb < 0
        if cross.any():
            t = (za[cross] / (za[cross] - zb[cross]))[:, None]
            hit = a[cross] + (b[cross] - a[cross]) * t
            out.append(hit[(hit[:, 2] >= lo - 1e-9) & (hit[:, 2] <= hi + 1e-9)])
    return np.concatenate(out) if out else np.zeros((0, 3))


def hull_volume(pts):
    if len(pts) < 4:
        return 0.0
    try:
        return ConvexHull(pts, qhull_options="QJ").volume
    except Exception:  # flat
        return 0.0


def split(triangles, positions, lo, hi, over):
    """The slice from lo to hi as one point cloud, or cut across its length into up to SPLIT_MOST, each cut where it
    saves the most hull volume, while a cut saves at least SPLIT_SAVES of what it cuts. Neighbours overlap by over."""
    spans = [(lo, hi)]
    while len(spans) < SPLIT_MOST:
        best = None
        for k, (a, b) in enumerate(spans):
            whole = hull_volume(clip(triangles, positions, a, b))
            if whole <= 0:
                continue
            for t in np.linspace(0.15, 0.85, SPLIT_TRIES):
                c = a + (b - a) * t
                parts = hull_volume(clip(triangles, positions, a, c + over)) + hull_volume(
                    clip(triangles, positions, c - over, b))
                saved = (whole - parts) / whole
                if saved >= SPLIT_SAVES and (best is None or saved > best[0]):
                    best = (saved, k, c)
        if best is None:
            break
        _, k, c = best
        a, b = spans[k]
        spans[k:k + 1] = [(a, c), (c, b)]
    groups = []
    for i, (a, b) in enumerate(spans):
        groups.append(clip(triangles, positions, a - (over if i > 0 else 0), b + (over if i < len(spans) - 1 else 0)))
    # the front first: the piece's own name goes to the part nearest its joint for the chain behind the centre, but
    # any order serves (they're one body's)
    return groups


def hulls_of(name):
    bones = json.load(open(os.path.join(CACHE, name + ".bones.json")))["bones"]
    positions, joints, weights, triangles, joint_names = read_glb(os.path.join(CACHE, name + ".glb"))
    # each vertex's weight in each piece, and the piece holding most of it
    share = {p: np.zeros(len(positions)) for p in PIECES}
    for j, bone in enumerate(joint_names):
        piece = piece_of(bone, bones)
        if piece is None:
            continue
        for k in range(4):
            mask = joints[:, k] == j
            share[piece][mask] += weights[mask, k]
    order = list(share)
    most = np.array(order)[np.argmax(np.stack([share[p] for p in order]), axis=0)]
    # a fin's triangles, and the body's
    fin_tris = {f: [] for f in FINS}
    body_tris = []
    for tri in triangles:
        owners = [most[k] for k in tri]
        fin = next((f for f in FINS if owners.count(f) >= 2), None)
        if fin and fin in bones:
            fin_tris[fin].append(tri)
        else:
            body_tris.append(tri)
    built = built_length(bones)
    over = OVERLAP * built
    body = prepare(body_tris)
    # the body's slices along z: each chain bone from joint to joint (Head on to the snout, Tail to the body's end)
    z = {b: (bones[b]["head"][2], bones[b]["tail"][2]) for b in CHAIN}
    slices = {
        "Head": (z["Head"][0] - over, np.inf),
        "Chest": (z["Chest"][0] - over, z["Chest"][1] + over),
        "Tail": (-np.inf, z["Tail"][0] + over),
    }
    for b in ("Spine1", "Spine2", "Spine3", "Spine4"):
        slices[b] = (z[b][1] - over, z[b][0] + over)
    out = {}
    report = []
    volume = 0.0
    for piece in PIECES:
        if piece not in bones:
            continue
        if piece in slices:
            lo, hi = slices[piece]
            pts = clip(body, positions, lo, hi)
            if len(pts) >= 4:
                lo, hi = max(lo, pts[:, 2].min()), min(hi, pts[:, 2].max())
            groups = split(body, positions, lo, hi, over)
        else:
            tris = fin_tris.get(piece, [])
            pts = positions[np.unique(np.array(tris).reshape(-1))] if tris else np.zeros((0, 3))
            groups = [pts]
        if len(pts) < 4:
            print("  %s: %s has %d points, skipped" % (name, piece, len(pts)))
            continue
        for g, group in enumerate(groups):
            label = piece if g == 0 else "%s_%d" % (piece, g + 1)
            size = np.linalg.norm(group.max(axis=0) - group.min(axis=0))
            most_points = MAX_POINTS if piece in CHAIN else MAX_FIN_POINTS
            kept = simplify(group, most_points, TOLERANCE * size)
            if piece in CHAIN:
                volume += ConvexHull(kept, qhull_options="QJ").volume
            q = np.round(kept / built * SCALE).astype(np.int64)
            assert np.abs(q).max() < 32767, (name, label)
            out[label] = base64.b64encode(b"".join(struct.pack("<hhh", *row) for row in q)).decode("ascii")
            report.append("%s %d" % (label, len(kept)))
    return built, out, report, volume


def main():
    args = sys.argv[1:]
    names = [s["name"] for s in json.load(open(MANIFEST))["sharks"]]
    if "--no-export" not in args:
        export(names)
    rigs = open(os.path.join(ROOT, "src", "shared", "Swim", "SharkRigs.luau"), encoding="utf-8").read()
    lines = [
        "--!strict",
        "-- Generated by prototypes/shark-swim/tools/make_hulls.py from each player shark's build: don't edit, rerun it.",
        "-- Each shark's body cut into the pieces its ragdoll is made of on land (wiki/systems/shark-movement.md, On",
        "-- land): the chain's bones (Head with its jaw and face, Chest with the Root bone, Spine1 to Spine4, Tail), the",
        "-- pectoral fins, and the fins welded to the body they hang off. Each piece is a convex hull's corners in the",
        "-- export's space (+Y up, the snout towards +Z, studs as built, as SharkRigs): each axis an int16 in",
        "-- 1/%d ths of `built`, the shark's length as built (snout to its farthest tail tip), little-endian x y z," % SCALE,
        "-- base64. SharkHull decodes them.",
        "",
        "export type Hulls = { built: number, parts: { [string]: string } }",
        "",
        "local hulls: { [string]: Hulls } = {",
    ]
    for name in names:
        if '["%s"]' % name not in rigs:
            print("%s: not in SharkRigs, skipped" % name)
            continue
        built, parts, report, volume = hulls_of(name)
        print("%-22s built %.2f, hull volume %.2f: %s" % (name, built, volume, ", ".join(report)))
        lines.append('\t["%s"] = {' % name)
        lines.append("\t\tbuilt = %s," % ("%.4f" % built).rstrip("0").rstrip("."))
        lines.append("\t\tparts = {")
        for label, text in parts.items():
            lines.append('\t\t\t%s = "%s",' % (label, text))
        lines.append("\t\t},")
        lines.append("\t},")
    lines += ["}", "", "return hulls", ""]
    open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    stylua = os.environ.get("STYLUA") or shutil.which("stylua") or os.path.expanduser("~/.rokit/bin/stylua.exe")
    if os.path.exists(stylua):
        subprocess.run([stylua, OUT], check=True)
    print("wrote %s (%d bytes)" % (os.path.relpath(OUT, ROOT), os.path.getsize(OUT)))


main()
