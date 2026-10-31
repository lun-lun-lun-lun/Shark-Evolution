"""Re-import an exported FBX into an empty scene and print what survived.

    blender -b --factory-startup --python .claude/skills/stud-model/scripts/verify_fbx.py -- <model.fbx>

Checks that the bones, weight groups, UVs and embedded colour map made it
through the export, and prints the model's size in studs. A rigid export
(an FBX with no armature, such as <name>_rigid.fbx) needs no bones or weights.
"""
import sys

import bpy


def main():
    path = sys.argv[sys.argv.index("--") + 1]
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    bpy.ops.import_scene.fbx(filepath=path)
    ok = True
    rigid = not any(o.type == "ARMATURE" for o in bpy.data.objects)
    if rigid:
        print("RIGID: no armature")
    for o in bpy.data.objects:
        if o.type == "ARMATURE":
            root = o.data.bones[0]
            print("ARMATURE %s: %d bones %s" % (o.name, len(o.data.bones), [b.name for b in o.data.bones]))
            print("ROOT %s at %s" % (root.name, tuple(round(c, 4) for c in root.head_local)))
            ok &= root.head_local.length < 1e-4
        elif o.type == "MESH":
            me = o.data
            imgs = [n.image for m in me.materials if m and m.node_tree
                    for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
            xs = [v.co.x for v in me.vertices]
            ys = [v.co.y for v in me.vertices]
            zs = [v.co.z for v in me.vertices]
            print("MESH %s: %d triangles, %d weight groups, %d UV layers, modifiers %s"
                  % (o.name, len(me.polygons), len(o.vertex_groups), len(me.uv_layers),
                     [m.type for m in o.modifiers]))
            print("TEXTURE embedded: %s" % any(i.packed_file is not None for i in imgs))
            print("SIZE (studs): %.2f x %.2f x %.2f" % (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)))
            ok &= (rigid or len(o.vertex_groups) > 0) and len(me.uv_layers) > 0 and bool(imgs)
    print("VERIFY " + ("OK" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


main()
