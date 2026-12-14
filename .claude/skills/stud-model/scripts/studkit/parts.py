"""The second export every biteable model gets: `<name>_parts.fbx` (wiki: sections-and-skeletons).

One skinned mesh, one material, one colour map, as the skill's limits ask: the model's skin cut into sections
(sections.py), each closed where it was cut and riding a bone of its own, plus the skeleton under them (insides.py), on
a chain of ring bones. To bite a section off, the game moves its bone far out of sight, since Roblox bones can move and
turn but not scale. So a whole carcass is one draw call and one mesh asset, however many sections it has.

The colour map is the model's own with a band added below it: on the left a map painted for the skeleton (bevels and
studs, as any plate), on the right the flesh patch the cuts' faces map onto. Below, not above, since 2026-11-06: above was
the layout of the maps Roblox flagged that day (AGENTS.md, Uploading to Roblox).

Also writes `<name>_parts.json`, what the game needs to know about the sections (tools/make_sections.py gathers them
into src/shared/Eating/SectionData.luau), and `parts.png`, a sheet of the model intact, exploded, bitten and bare.
"""
import json
import math
import os
import random

import numpy as np

from . import geo, insides, sections, surfaces

try:
    import bpy  # noqa: F401
    from . import blender_io, render
except ImportError:
    bpy = None
    blender_io = render = None


# Flesh by kind: bands from the rim of a cut inward, as (where it ends, a share of the way to the centre, colour). The
# first band's colour is the model's own skin unless given. From the research report's notes, kept stylised to stay in
# Roblox's Mild label: flat blocks, no wet shine, no veins, no organs (wiki: sections-and-skeletons, Content). Keep them off
# skin tones, and leave nothing small or dark for the last band, which is a cut's middle (see paint_flesh).
FLESH = {
    "shark": [(0.06, None), (0.13, (112, 56, 80)), (0.62, (240, 231, 196)), (1.0, (228, 218, 180))],
    "fish": [(0.06, None), (0.12, (126, 64, 84)), (1.0, (242, 234, 202))],
    "tuna": [(0.05, None), (0.5, (170, 62, 78)), (1.0, (142, 46, 66))],
    "sunfish": [(0.1, None), (0.7, (232, 232, 214)), (1.0, (222, 222, 204))],
    "ray": [(0.08, None), (0.5, (240, 232, 200)), (1.0, (228, 220, 184))],
    "whale": [(0.05, None), (0.34, (240, 232, 198)), (0.44, (132, 70, 88)), (1.0, (88, 36, 62))],
    "whale_dark": [(0.05, None), (0.36, (237, 228, 192)), (0.46, (116, 60, 78)), (1.0, (66, 28, 52))],
    "turtle": [(0.12, None), (0.3, (111, 143, 63)), (1.0, (160, 150, 100))],
    "turtle_old": [(0.12, None), (0.3, (138, 108, 54)), (1.0, (150, 130, 88))],
    "bird": [(0.1, None), (0.3, (235, 213, 142)), (1.0, (184, 87, 78))],
    "crab": [(0.14, None), (0.3, (236, 124, 66)), (1.0, (250, 246, 238))],
    "squid": [(0.08, None), (0.14, (58, 20, 24)), (0.7, (238, 232, 206)), (1.0, (226, 220, 194))],
    "jelly": [(0.1, None), (0.7, (206, 232, 246)), (1.0, (226, 206, 246))],
    "volt": [(0.1, None), (0.6, (150, 220, 250)), (1.0, (230, 250, 255))],
    "serpent": [(0.06, None), (0.12, (120, 60, 80)), (1.0, (238, 228, 192))],
    "venom": [(0.06, None), (0.16, (124, 255, 90)), (0.8, (142, 63, 50)), (1.0, (112, 50, 40))],
    "ember": [(0.06, None), (0.6, (122, 59, 42)), (0.86, (255, 122, 31)), (1.0, (255, 233, 176))],
    "pale": [(0.06, None), (0.2, (200, 185, 138)), (1.0, (228, 222, 190))],
    "lilac": [(0.06, None), (0.2, (169, 131, 78)), (1.0, (178, 146, 196))],
    "pearl": [(0.08, None), (0.26, (191, 163, 106)), (1.0, (228, 220, 188))],
    "night": [(0.04, None), (0.3, (76, 15, 27)), (0.7, (20, 16, 26)), (1.0, (58, 46, 85))],
    "dark_hide": [(0.06, None), (0.2, (201, 206, 208)), (1.0, (128, 112, 122))],
    "cthulhu": [(0.06, None), (0.5, (78, 127, 58)), (0.8, (166, 200, 78)), (1.0, (30, 59, 34))],
    "ink": [(0.05, None), (0.3, (27, 35, 68)), (1.0, (5, 7, 13))],
    "brute": [(0.06, None), (0.13, (112, 56, 80)), (1.0, (234, 226, 192))],
    "void": [(0.05, None), (0.3, (34, 34, 56)), (1.0, (8, 8, 18))],
    "boat": [(0.06, None), (0.16, (150, 62, 48)), (0.3, (84, 92, 98)), (1.0, (28, 30, 34))],
    "sub": [(0.05, None), (0.14, (40, 44, 48)), (0.3, (138, 146, 152)), (1.0, (22, 24, 28))],
    "plane": [(0.05, None), (0.14, (186, 192, 196)), (0.3, (226, 196, 96)), (1.0, (30, 32, 36))],
    "ship": [(0.04, None), (0.1, (150, 62, 48)), (0.2, (84, 92, 98)), (1.0, (26, 28, 32))],
}
SKIN_PARTS = ("body", "back", "skin", "hull", "mantle", "bell", "shell", "black", "scute", "white")


def _rgb(c):
    return np.array([v / 255.0 for v in c], np.float32)


def paint_flesh(size, bands, skin, seed=1, cells=24):
    """The flesh patch: flat blocky bands straight across a rectangle, from a cut's rim along its bottom edge to its middle
    along its top, each block stamped with Roblox's own inlet texture and a little lighter or darker than the next, so a
    cut reads as a toy's insides and not as meat. RGBA, rows bottom-up.

    Flat in the colour map, it has to look like nothing else, because Roblox judges the flat image on its own. Until
    2026-11-06 this was a round pale-pink disc with rings round a darker centre, which looks like a nipple, and it got the
    developer's account banned for Sexual Content (AGENTS.md, Uploading to Roblox). So no circles and no rings."""
    rng = np.random.default_rng(seed)
    cell = max(size // cells, 2)
    y, x = np.meshgrid(np.arange(size) + 0.5, np.arange(size) + 0.5, indexing="ij")
    gx, gy = np.floor(x / cell).astype(np.int32), np.floor(y / cell).astype(np.int32)
    n = int(max(gx.max(), gy.max())) + 1
    # 0 at the rim, 1 at the middle; the edges of the bands wander by whole blocks, differently in each column.
    d = (gy + 0.5) / n + rng.integers(-1, 2, n)[gx] / n
    jitter = rng.uniform(-0.045, 0.045, (n, n))
    out = np.ones((size, size, 4), np.float32)
    colour = np.zeros((size, size, 3), np.float32)
    colour[:] = _rgb(bands[-1][1] if bands[-1][1] is not None else skin)
    for end, c in reversed(bands):
        colour[d <= end] = _rgb(c if c is not None else skin)
    shade = (1.0 + jitter[gy, gx]).astype(np.float32)
    du = (x % cell - 0.5 * cell) / cell
    dv = (y % cell - 0.5 * cell) / cell
    stamp = surfaces.sample("inlet", du, dv, surfaces.STUD_SHARE, 1.0 / cell)
    out[..., :3] = np.clip(colour * (shade * stamp)[..., None], 0.0, 1.0)
    return out


# The skeleton's map: plates of Roblox's own studs, a stud or several in a row, so a long bone shows a row of studs
# and not one stud stretched along it. Each textured part has one of each length; flat parts are swatches.
PLATE_ROWS = ((8,), (4, 2, 1, 1))
PLATE_ASPECTS = (1, 2, 4, 8)
BEVEL_LIGHT, BEVEL_DARK = 1.16, 0.74


def _plate(w_px, h_px, cell, colour, kind):
    """One plate, a row of studs (or, for cartilage, inlets: the tile-like blocks of a shark's skeleton)."""
    rgb = np.array(colour, np.float32) / 255.0
    y, x = np.meshgrid(np.arange(h_px) + 0.5, np.arange(w_px) + 0.5, indexing="ij")
    M = np.ones((h_px, w_px), np.float32)
    n = max(int(round(w_px / cell)), 1)
    px = 1.0 / cell
    for k in range(n):
        du = (x - (k + 0.5) * cell) / cell
        dv = (y - 0.5 * cell) / cell
        M *= surfaces.sample(kind, du, dv, surfaces.STUD_SHARE, px)
    band = max(1.5, cell * 0.09)
    M = np.where(y < band, M * BEVEL_DARK, M)
    M = np.where(y > h_px - band, M * BEVEL_LIGHT, M)
    M = np.where(x < band, M * BEVEL_LIGHT, M)
    M = np.where(x > w_px - band, M * BEVEL_DARK, M)
    return np.clip(rgb[None, None, :] * M[..., None], 0.0, 1.0)


def skeleton_map(size, palette, kind="studs"):
    """The left half of the band: returns (RGBA, rows bottom-up, of size x size) and each part's plates and swatches
    as {part: {aspect: [(x0, y0, w, h) in px]}}, {part: (x0, y0, w, h)}."""
    h = size // 8
    img = np.ones((size, size, 4), np.float32)
    plates = {}
    swatches = {}
    y = 0
    for part in ("bone", "bone_dark"):
        by_aspect = {}
        for row in PLATE_ROWS:
            x = 0
            for aspect in row:
                w = aspect * h
                img[y:y + h, x:x + w, :3] = _plate(w, h, h, palette[part], kind)
                by_aspect.setdefault(aspect, []).append((x, y, w, h))
                x += w
            y += h
        plates[part] = by_aspect
    x = 0
    for part in insides.FLAT_PARTS:
        img[y:y + h, x:x + h, :3] = np.array(palette[part], np.float32) / 255.0
        swatches[part] = (x, y, h, h)
        x += h
    # Whatever's unused matches the bone, so a stray pixel of filtering doesn't show.
    img[y + h:, :, :3] = np.array(palette["bone_dark"], np.float32) / 255.0
    img[y:y + h, x:, :3] = np.array(palette["bone_dark"], np.float32) / 255.0
    return img, plates, swatches


def _map_face(points, part, plates, swatches, size, rng):
    """The UVs of a skeleton face, in the skeleton map's 0-1: a plate of its part whose studs come out about square,
    its long edge along the plate's row; other polygons round a swatch of plate."""
    n = len(points)
    if part in swatches:
        x0, y0, w, h = swatches[part]
        cx, cy, r = x0 + 0.5 * w, y0 + 0.5 * h, 0.35 * w
        return [((cx + r * math.cos(2 * math.pi * k / n)) / size, (cy + r * math.sin(2 * math.pi * k / n)) / size)
                for k in range(n)]
    by_aspect = plates.get(part) or plates["bone"]
    if n == 4:
        e = [geo.length(geo.sub(points[(k + 1) % 4], points[k])) for k in range(4)]
        turn = 0 if e[0] + e[2] >= e[1] + e[3] else 1
        long_e, short_e = (e[0] + e[2]) * 0.5, (e[1] + e[3]) * 0.5
        if turn:
            long_e, short_e = short_e, long_e
        ratio = long_e / max(short_e, 1e-6)
        aspect = min(PLATE_ASPECTS, key=lambda a: abs(math.log(max(ratio, 1e-3) / a)))
        x0, y0, w, h = rng.choice(by_aspect[aspect])
        inset = 0.5
        corners = [(x0 + inset, y0 + inset), (x0 + w - inset, y0 + inset), (x0 + w - inset, y0 + h - inset),
                   (x0 + inset, y0 + h - inset)]
        if turn:
            corners = corners[1:] + corners[:1]
        return [(cx / size, cy / size) for cx, cy in corners]
    x0, y0, w, h = rng.choice(by_aspect[1])
    cx, cy, r = x0 + 0.5 * w, y0 + 0.5 * h, 0.46 * w
    return [((cx + r * math.cos(2 * math.pi * k / n)) / size, (cy + r * math.sin(2 * math.pi * k / n)) / size)
            for k in range(n)]


def _skin_colour(recipe):
    pal = recipe.PALETTE
    for name in SKIN_PARTS:
        if name in pal:
            return pal[name]
    return next(iter(pal.values()))


def assemble(recipe, mb, lay, img, ins):
    """Cuts the model and builds its skeleton. Returns a dict with the combined MeshBuilder, its UVs, the bones, the
    colour map and what the game needs to know. No Blender."""
    S = recipe.TEXTURE_SIZE
    B = S // 2
    H = S + B
    # The band below the model's map: skeleton on the left, flesh patch on the right, kept in from its edges. The atlas's
    # rows run bottom-up, so the band is its first B rows.
    flesh_patch = (0.51, 0.02 * B / H, 0.48, 0.96 * B / H)
    uvs = [[(u, (B + v * S) / H) for u, v in face] for face in lay["uvs"]]
    the_plan = sections.plan(mb, dict(ins, seed=ins.get("seed", getattr(recipe, "SEED", 1))))
    res = sections.cut(mb, uvs, the_plan, flesh_patch)
    rings = the_plan["rings"]
    prof = the_plan["profile"]
    axis = the_plan["axis"]
    ring_bones = ["R%02d" % (k + 1) for k in range(len(rings))]
    # Skeleton.
    sk = geo.MeshBuilder()
    palette, free_groups = insides.build(sk, the_plan, mb, ins, ring_bones, recipe)
    tesserae = ins.get("material", insides.MATERIAL.get(ins.get("kind", "fish"), "bone")) == "cartilage"
    sk_img, plates, swatches = skeleton_map(B, palette, "inlet" if tesserae else "studs")
    flesh = paint_flesh(B, FLESH.get(ins.get("flesh", ins.get("kind", "fish")), FLESH["fish"]), _skin_colour(recipe))
    atlas = np.ones((H, S, 4), np.float32)
    atlas[B:B + S, :S] = img[:S, :S]
    atlas[:B, :B] = sk_img[:B, :B]
    atlas[:B, B:B + B] = flesh[:B, :B]

    # One mesh: sections, each on its bone; skeleton and teeth on the rings'.
    pm = geo.MeshBuilder()
    out_uvs = []
    meta = []
    verts = res["verts"]
    for n, s in enumerate(res["sections"]):
        bone = "S%02d" % (n + 1)
        s["bone"] = bone
        remap = {}
        tris = 0
        for f in s["faces"]:
            ids = []
            for i in f.idx:
                if i not in remap:
                    remap[i] = pm.vert(verts[i], {bone: 1.0})
                ids.append(remap[i])
            pm.faces.append(tuple(ids))
            pm.parts.append(f.part)
            pm.meta.append({})
            out_uvs.append(f.uv)
            tris += len(f.idx) - 2
        meta.append(dict(bone=bone, ring=s["ring"] + 1, head=s["head"], centre=[round(c, 3) for c in s["centre"]],
                         reach=round(s["reach"], 3), share=round(s["share"], 4), triangles=tris,
                         parent=res["sections"].index(s["parent"]) + 1 if s.get("parent") else None))
    head_end = the_plan["head"]
    for t in res["teeth"]:
        f = t["face"]
        in_head = head_end is not None and verts[f.idx[0]][axis] < head_end
        ids = [pm.vert(verts[i], {insides.SKULL_BONE if in_head else ring_bones[t["ring"]]: 1.0}) for i in f.idx]
        pm.faces.append(tuple(ids))
        pm.parts.append(f.part)
        pm.meta.append({})
        out_uvs.append(f.uv)
    base = len(pm.verts)
    rng = random.Random(7)
    for co, w in zip(sk.verts, sk.weights):
        pm.vert(co, w)
    skeleton_tris = 0
    for fi, f in enumerate(sk.faces):
        pm.faces.append(tuple(i + base for i in f))
        pm.parts.append(sk.parts[fi])
        pm.meta.append({})
        uv = _map_face([sk.verts[i] for i in f], sk.parts[fi], plates, swatches, B, rng)
        out_uvs.append([(u * B / S, v * B / H) for u, v in uv])
        skeleton_tris += len(f) - 2

    # Bones: Root, then the rings in a chain from the head, each section hanging from its ring.
    span = prof.end - prof.start
    bones = [dict(name="Root", head=(0, 0, 0), tail=(0, -1.0, 0))]
    parent = "Root"
    ring_meta = []
    for k, (a, b) in enumerate(rings):
        head, tail = prof.centre(a), prof.centre(b)
        if geo.length(geo.sub(head, tail)) < 1e-4:
            tail = geo.add(head, (0, 0.01 * span, 0))
        bones.append(dict(name=ring_bones[k], head=head, tail=tail, parent=parent))
        parent = ring_bones[k]
        ring_meta.append(dict(bone=ring_bones[k], head=[round(c, 3) for c in head], start=round(a, 3), stop=round(b, 3)))
    if head_end is not None:
        c = prof.centre(head_end)
        tail = list(c)
        tail[axis] -= max(0.05 * span, 0.02)
        bones.append(dict(name=insides.SKULL_BONE, head=c, tail=tuple(tail), parent=ring_bones[0]))
    for m in meta:
        c = m["centre"]
        tail = list(c)
        tail[axis] += max(0.02 * span, 0.02)
        bones.append(dict(name=m["bone"], head=tuple(c), tail=tuple(tail), parent=ring_bones[m["ring"] - 1]))
    # What hangs from nothing but the flesh round it: a bone of its own, on its ring, and which chunk holds it: the one with
    # the skin nearest the point it gave.
    skin_points, skin_owner = [], []
    for k, s in enumerate(res["sections"]):
        for f in s["faces"]:
            for i in f.idx:
                skin_points.append(verts[i])
                skin_owner.append(k)
    skin_points = np.array(skin_points, np.float64)
    loose = []
    for g in free_groups:
        on_it = [co for co, w in zip(sk.verts, sk.weights) if g["bone"] in w]
        if not on_it:
            continue
        gaps = ((skin_points - np.array(g["at"], np.float64)) ** 2).sum(axis=1)
        tail = list(g["root"])
        tail[axis] += max(0.02 * span, 0.02)
        bones.append(dict(name=g["bone"], head=g["root"], tail=tuple(tail), parent=ring_bones[g["ring"]]))
        loose.append(dict(bone=g["bone"], ring=g["ring"] + 1, chunk=skin_owner[int(gaps.argmin())] + 1,
                          centre=[round(sum(co[k] for co in on_it) / len(on_it), 3) for k in range(3)]))

    triangles = sum(len(f) - 2 for f in pm.faces)
    flipped = geo.flipped_edges(pm)
    # Studio centres an imported mesh on its box: where each middle is, so the game can draw the parts mesh exactly
    # where it drew the intact one.
    intact_lo = [min(v[k] for v in mb.verts) for k in range(3)]
    intact_hi = [max(v[k] for v in mb.verts) for k in range(3)]
    parts_lo = [min(v[k] for v in pm.verts) for k in range(3)]
    parts_hi = [max(v[k] for v in pm.verts) for k in range(3)]
    info = dict(model=recipe.NAME, kind=ins.get("kind", "fish"), axis=axis, length=round(the_plan["length"], 3),
                sections=meta, rings=ring_meta, loose=loose, skull=insides.SKULL_BONE if head_end is not None else None,
                triangles=triangles, skeleton_triangles=skeleton_tris,
                teeth_kept=len(res["teeth"]), open_edges=res["open_edges"], flipped_edges=len(flipped),
                texture=[S, H], source_triangles=sum(len(f) - 2 for f in mb.faces),
                box_middle=[round(0.5 * (intact_lo[k] + intact_hi[k]), 4) for k in range(3)],
                parts_middle=[round(0.5 * (parts_lo[k] + parts_hi[k]), 4) for k in range(3)])
    return dict(pm=pm, uvs=out_uvs, bones=bones, atlas=atlas, info=info, plan=the_plan, view=ins.get("view", {}))


def _material(name, path):
    return blender_io.make_material(name, path)


def _render_sheet(built, arm, out_dir, name):
    """intact, exploded, one big bite, half gone, bare, from a three-quarter view each."""
    info = built["info"]
    meta = info["sections"]
    axis = info["axis"]
    # Frame it.
    pm = built["pm"]
    lo = [min(v[k] for v in pm.verts) for k in range(3)]
    hi = [max(v[k] for v in pm.verts) for k in range(3)]
    mid = tuple(0.5 * (lo[k] + hi[k]) for k in range(3))
    extent = max(hi[k] - lo[k] for k in range(3))
    view = built["view"]
    # Far enough back to fit it as it's turned: lens 50 on a 36 mm sensor, a picture 800 x 560. A long model pitched up (a
    # ray, a wobbegong) is tall in the picture, whatever its box says.
    from mathutils import Euler, Vector

    spin = Euler([math.radians(a) for a in view.get("turn", (-8, 0, 40))], "XYZ").to_matrix()
    far_back = 0.0
    for v in pm.verts:
        x, y, z = spin @ Vector(geo.sub(v, mid))
        far_back = max(far_back, abs(x) / 0.36 - y, abs(z) / 0.252 - y)
    far_back *= view.get("distance", 1.1)
    cam = dict(distance=far_back, height=extent * view.get("height", 0.14), target=mid, lens=50,
               size=(800, 560), sun=3.2, ambient=1.0)
    render.setup(cam)
    shots = os.path.join(out_dir, "renders")
    os.makedirs(shots, exist_ok=True)
    far = (0.0, 0.0, -1e6)
    turn = {"Root": {"rot": view.get("turn", (-8, 0, 40)), "loc": (0, 0, 0)}}
    # The Root turns about the origin, not the model's middle: aim at where its middle goes.
    panels = []
    n = len(meta)
    # What faces the camera: turned as the Root turns, the chunks nearest it, and around the middle of the body.
    yaw = math.radians(40)

    def facing(i):
        x, y, _ = geo.sub(tuple(meta[i]["centre"]), mid)
        return -(x * math.sin(yaw) + y * math.cos(yaw))

    near = sorted(range(n), key=lambda i: -facing(i) + 0.6 * abs(meta[i]["centre"][axis] - mid[axis]))
    one_bite = near[: max(1, n // 4)]
    half_gone = near[: n // 2]

    skull = info.get("skull")
    head_chunks = {i for i, m in enumerate(meta) if m.get("head")}

    def pose_with(hidden, explode=0.0):
        p = dict(turn)
        if skull and not (hidden & head_chunks):
            p[skull] = {"loc": far}
        # What has a bone of its own waits out of sight too, until what holds it is gone.
        for l in info.get("loose", []):
            if l["chunk"] - 1 not in hidden:
                p[l["bone"]] = {"loc": far}
        for i, m in enumerate(meta):
            if i in hidden:
                p[m["bone"]] = {"loc": far}
            elif explode:
                off = geo.mul(geo.sub(tuple(m["centre"]), mid), explode)
                p[m["bone"]] = {"loc": off}
        return p

    def shot(label, pose, tag, camera=None):
        render.apply_pose(arm, pose)
        c = camera or {}
        render.place_camera(c.get("distance", cam["distance"]), c.get("height", cam["height"]), render.focus_point(arm, mid))
        path = os.path.join(shots, "parts-%s.png" % tag)
        render.render_to(path)
        panels.append((label, render.over_background(blender_io.load_png(path))))

    everything = set(range(n))
    shot("INTACT", pose_with(set()), "1")
    shot("EXPLODED", pose_with(set(), 0.4), "2", dict(distance=cam["distance"] * 1.3))
    shot("ONE BIG BITE", pose_with(set(one_bite)), "3")
    shot("HALF GONE", pose_with(set(half_gone)), "4")
    shot("BARE", pose_with(everything), "5")
    back = dict(turn)
    back["Root"] = {"rot": view.get("back", (-8, 0, -60)), "loc": (0, 0, 0)}
    for m in meta:
        back[m["bone"]] = {"loc": far}
    shot("BARE, OTHER SIDE", back, "6")
    return render.grid_sheet(panels, os.path.join(out_dir, "parts.png"), panel=(640, 448), cols=3)


def run(recipe, mb, lay, img, out_dir, do_render=True):
    """Builds and exports the parts of a model whose recipe has INSIDES. Clears Blender's scene first."""
    ins = getattr(recipe, "INSIDES", None)
    if not ins:
        return None
    built = assemble(recipe, mb, lay, img, ins)
    name = recipe.NAME
    object_name = getattr(recipe, "OBJECT_NAME", name) + "Parts"
    blender_io.clear_scene()
    tex = os.path.join(out_dir, name + "_parts_color.png")
    blender_io.save_png(built["atlas"], tex)
    arm = blender_io.make_armature(object_name + "Rig", built["bones"])
    mat = _material(object_name + "Material", tex)
    obj = blender_io.make_mesh(object_name, built["pm"], dict(uvs=built["uvs"]), arm, mat)
    fbx = os.path.join(out_dir, name + "_parts.fbx")
    blender_io.export_fbx(fbx, obj, arm)
    info = built["info"]
    info["triangles"] = len(obj.data.polygons)
    info["bones"] = len(built["bones"])
    if do_render:
        info["sheet"] = _render_sheet(built, arm, out_dir, name)
    with open(os.path.join(out_dir, name + "_parts.json"), "w") as fh:
        json.dump(info, fh, indent=1)
    return info
