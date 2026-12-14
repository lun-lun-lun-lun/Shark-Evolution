"""Headless Blender, run by tools/parts_local.py: turns each model's <name>_parts.fbx into plain data in the game's frame, for building it
inside Studio with nothing uploaded. Bone heads are fitted against the build's own numbers (the fit is printed), so the mesh lands where
the game expects it. Writes art/models/<name>/build/<name>_parts_local.json. Bones come out unrotated, unlike an import's."""
import itertools
import json
import os
import sys

import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.join(ROOT, "art", "models")


def fit(pairs):
    """The signed axis swap, scale and shift that take imported points to the build's, and how far off it lands at worst."""
    best = None
    n = len(pairs)
    mean_a = [sum(a[i] for a, _ in pairs) / n for i in range(3)]
    mean_b = [sum(b[i] for _, b in pairs) / n for i in range(3)]
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product((1, -1), repeat=3):
            num = den = 0.0
            for a, b in pairs:
                pa = [signs[i] * (a[perm[i]] - mean_a[perm[i]]) for i in range(3)]
                pb = [b[i] - mean_b[i] for i in range(3)]
                num += sum(x * y for x, y in zip(pa, pb))
                den += sum(x * x for x in pa)
            if den <= 0 or num <= 0:
                continue
            s = num / den
            err = 0.0
            for a, b in pairs:
                pa = [s * signs[i] * (a[perm[i]] - mean_a[perm[i]]) for i in range(3)]
                pb = [b[i] - mean_b[i] for i in range(3)]
                err = max(err, sum((x - y) ** 2 for x, y in zip(pa, pb)) ** 0.5)
            if best is None or err < best[0]:
                best = (err, perm, signs, s, [mean_b[i] - s * signs[i] * mean_a[perm[i]] for i in range(3)])
    return best


def export(name):
    build = os.path.join(MODELS, name, "build")
    with open(os.path.join(build, name + "_parts.json"), encoding="utf-8") as f:
        info = json.load(f)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(build, name + "_parts.fbx"))
    arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    obj = next(o for o in bpy.context.scene.objects if o.type == "MESH")
    bones = list(arm.data.bones)

    def world(co):
        return list(arm.matrix_world @ co)

    err, perm, signs, s, t = fit([(world(arm.data.bones[r["bone"]].head_local), r["head"]) for r in info["rings"]])
    mid = info["box_middle"]

    def to_game(p):
        # Fitted back to the build's (x left, y back, z up), then the drawn frame's (x right, y up, z back), as tools/make_sections.py does.
        m = [s * signs[i] * p[perm[i]] + t[i] for i in range(3)]
        return (-(m[0] - mid[0]), m[2] - mid[2], m[1] - mid[1])

    me = obj.data
    me.calc_loop_triangles()
    verts_game = [to_game(list(obj.matrix_world @ v.co)) for v in me.vertices]
    lo = [min(v[i] for v in verts_game) for i in range(3)]
    hi = [max(v[i] for v in verts_game) for i in range(3)]
    centre = [(lo[i] + hi[i]) / 2 for i in range(3)]

    bone_index = {b.name: k for k, b in enumerate(bones)}
    groups = {g.index: g.name for g in obj.vertex_groups}
    vert_bones = []
    for v in me.vertices:
        ws = sorted(((g.weight, groups[g.group]) for g in v.groups if g.weight > 1e-4 and groups[g.group] in bone_index), reverse=True)
        if len(ws) != 1:
            raise SystemExit("%s: vertex %d has %d bones, and every vertex of a parts mesh should have one" % (name, v.index, len(ws)))
        vert_bones.append(bone_index[ws[0][1]])

    uv_layer = me.uv_layers.active.data
    uvs, uv_ids, normals, normal_ids, tris = [], {}, [], {}, []
    for tri in me.loop_triangles:
        a, b, c = tri.vertices
        pa, pb, pc = verts_game[a], verts_game[b], verts_game[c]
        e1 = [pb[i] - pa[i] for i in range(3)]
        e2 = [pc[i] - pa[i] for i in range(3)]
        n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]]
        length = sum(x * x for x in n) ** 0.5
        if length < 1e-9:
            continue
        key_n = tuple(round(x / length, 3) for x in n)
        if key_n not in normal_ids:
            normal_ids[key_n] = len(normals)
            normals.append(key_n)
        row = [a, b, c]
        for loop in tri.loops:
            uv = uv_layer[loop].uv
            key = (round(uv[0], 5), round(1.0 - uv[1], 5))
            if key not in uv_ids:
                uv_ids[key] = len(uvs)
                uvs.append(key)
            row.append(uv_ids[key])
        row.append(normal_ids[key_n])
        tris.extend(row)

    bone_rows = []
    for b in bones:
        head = to_game(world(b.head_local))
        bone_rows.append({"n": b.name, "p": bone_index[b.parent.name] if b.parent else -1, "h": [round(head[i] - centre[i], 3) for i in range(3)]})
    data = {
        "name": name,
        "verts": [round(v[i] - centre[i], 3) for v in verts_game for i in range(3)],
        "vb": vert_bones,
        "bones": bone_rows,
        "uvs": [x for uv in uvs for x in uv],
        "normals": [x for n in normals for x in n],
        "tris": tris,
        "skull": info.get("skull"),
        "chunks": [{"b": c["bone"], "head": bool(c.get("head")), "share": c["share"]} for c in info["sections"]],
        "rings": [r["bone"] for r in info["rings"]],
        "loose": [{"b": l["bone"], "holder": info["sections"][l["chunk"] - 1]["bone"]} for l in info.get("loose", [])],
    }
    path = os.path.join(build, name + "_parts_local.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"))
    print("EXPORT %s fit %.4f | %d verts, %d triangles, %d bones | %d KB" % (name, err, len(me.vertices), len(tris) // 7, len(bones), os.path.getsize(path) // 1024), flush=True)


for model in sys.argv[sys.argv.index("--") + 1 :]:
    export(model)
