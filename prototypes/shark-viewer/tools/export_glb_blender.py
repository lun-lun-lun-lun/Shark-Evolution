"""Runs inside Blender: export each shark's build to GLB for the swim viewer, with its bones' rest layout.

    blender -b --factory-startup --python export_glb_blender.py -- <out_dir> <name> [<name> ...]

Opens art/models/<name>/build/<name>.blend (the build saves it at the rest pose), exports the skinned mesh and its
armature exactly as the FBX export picks them, and writes <out_dir>/<name>.glb and <out_dir>/<name>.bones.json: each
bone's parent, head and tail in glTF space (Y up, the snout towards +Z), which glTF itself doesn't keep.
"""
import json
import os
import sys

import bpy

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))


def gl(v):
    """Blender's Z-up axes to glTF's Y-up ones, as the exporter converts them."""
    return [round(v[0], 6), round(v[2], 6), round(-v[1], 6)]


def find_rig():
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and any(
        m.type == "ARMATURE" and m.object in arms for m in o.modifiers)]
    if len(arms) != 1 or len(meshes) != 1:
        raise RuntimeError("expected one armature and one skinned mesh, found %s and %s"
                           % ([o.name for o in arms], [o.name for o in meshes]))
    return meshes[0], arms[0]


def export(name, out_dir):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "art", "models", name, "build", name + ".blend"))
    mesh, arm = find_rig()
    for pb in arm.pose.bones:  # the build saves the rest pose; make sure
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        pb.location = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)
    for o in bpy.data.objects:
        o.hide_set(False)
        o.hide_viewport = False
        o.select_set(o in (mesh, arm))
    bpy.context.view_layer.objects.active = arm
    path = os.path.join(out_dir, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=False, export_skins=True, export_animations=False, export_morph=False,
                              export_cameras=False, export_lights=False, export_materials="EXPORT",
                              export_texcoords=True, export_normals=True)
    mw = arm.matrix_world
    bones = {}
    for b in arm.data.bones:
        bones[b.name] = dict(parent=b.parent.name if b.parent else None,
                             head=gl(mw @ b.head_local), tail=gl(mw @ b.tail_local),
                             deform=b.use_deform)
    xs = [mw @ v.co for v in mesh.data.vertices]
    lo = gl([min(p[i] for p in xs) for i in range(3)])
    hi = gl([max(p[i] for p in xs) for i in range(3)])
    box = dict(min=[min(a, b) for a, b in zip(lo, hi)], max=[max(a, b) for a, b in zip(lo, hi)])
    json.dump(dict(name=name, bones=bones, box=box, triangles=sum(len(p.vertices) - 2 for p in mesh.data.polygons)),
              open(os.path.join(out_dir, name + ".bones.json"), "w"), indent=1)
    print("EXPORTED %s %d bytes, %d bones" % (name, os.path.getsize(path), len(bones)))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    out_dir, names = os.path.abspath(argv[0]), argv[1:]
    os.makedirs(out_dir, exist_ok=True)
    for name in names:
        try:
            export(name, out_dir)
        except Exception as e:  # keep going: one broken build shouldn't stop the rest
            print("EXPORT_FAILED %s %r" % (name, e))


main()
