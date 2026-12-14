"""Blender side: armature, skinned mesh, material, checks and export."""
import math
import os

import bmesh
import bpy
import numpy as np

from . import paint


def clear_scene():
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.armatures, bpy.data.materials,
                 bpy.data.cameras, bpy.data.lights, bpy.data.actions, bpy.data.worlds):
        for item in list(coll):
            coll.remove(item)
    for img in list(bpy.data.images):
        if img.type == "IMAGE":
            bpy.data.images.remove(img)


def save_png(arr, path):
    """Save an RGBA float array (rows bottom-up) as an sRGB PNG."""
    h, w = arr.shape[:2]
    img = bpy.data.images.new("_tmp_save", w, h, alpha=True)
    img.pixels.foreach_set(np.ascontiguousarray(arr, dtype=np.float32).ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def save_png_straight(arr, path):
    """Save an RGBA float array (rows bottom-up) as an 8-bit PNG with straight
    alpha, keeping the colour under alpha 0. A tint map needs that: its alpha is
    a tint mask, not transparency, so its untinted parts must keep their colour."""
    import struct
    import zlib

    h, w = arr.shape[:2]
    data = np.round(np.clip(arr[::-1], 0.0, 1.0) * 255.0).astype(np.uint8)
    raw = b"".join(b"\x00" + data[y].tobytes() for y in range(h))

    def chunk(tag, payload):
        return (struct.pack(">I", len(payload)) + tag + payload
                + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF))

    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                 + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def load_png(path):
    """Load a PNG as an RGBA float array with rows bottom-up."""
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    arr = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(arr)
    bpy.data.images.remove(img)
    return arr.reshape(h, w, 4)


def make_armature(name, bones):
    arm = bpy.data.armatures.new(name)
    obj = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for b in bones:
        eb = arm.edit_bones.new(b["name"])
        eb.head = b["head"]
        eb.tail = b["tail"]
        eb.roll = math.radians(b.get("roll", 0.0))
        eb.use_deform = b.get("deform", True)
    for b in bones:
        if b.get("parent"):
            eb = arm.edit_bones[b["name"]]
            eb.parent = arm.edit_bones[b["parent"]]
            eb.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.show_in_front = True
    return obj


def make_material(name, image_path, glow_path=None, glow_strength=2.0, metal_path=None, rough_path=None):
    """The model's material. With glow_path, an emissive mask makes those parts
    glow in their own colour in the review renders, as a SurfaceAppearance with
    an emissive mask would in the game. With metal_path and rough_path (a
    recipe's MATERIALS), those maps set each part's metalness and roughness, as
    a SurfaceAppearance's MetalnessMap and RoughnessMap would."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    img = bpy.data.images.load(image_path, check_existing=True)
    img.colorspace_settings.name = "sRGB"
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"
    tex.location = (-400, 200)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.7
    bsdf.inputs["Specular IOR Level"].default_value = 0.2
    for path, socket in ((metal_path, "Metallic"), (rough_path, "Roughness")):
        if path:
            mimg = bpy.data.images.load(path, check_existing=True)
            mimg.colorspace_settings.name = "Non-Color"
            mtex = nt.nodes.new("ShaderNodeTexImage")
            mtex.image = mimg
            mtex.interpolation = "Linear"
            nt.links.new(mtex.outputs["Color"], bsdf.inputs[socket])
    if metal_path or rough_path:
        # Roblox's PBR gives every non-metal the usual 4% reflection, which glass and gloss need to read.
        bsdf.inputs["Specular IOR Level"].default_value = 0.5
    if glow_path:
        gimg = bpy.data.images.load(glow_path, check_existing=True)
        gimg.colorspace_settings.name = "Non-Color"
        gtex = nt.nodes.new("ShaderNodeTexImage")
        gtex.image = gimg
        scale = nt.nodes.new("ShaderNodeMath")
        scale.operation = "MULTIPLY"
        scale.inputs[1].default_value = glow_strength
        nt.links.new(gtex.outputs["Color"], scale.inputs[0])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        nt.links.new(scale.outputs[0], bsdf.inputs["Emission Strength"])
    return mat


def make_tint_material(name, tint_path, metal=None):
    """A preview of Roblox's SurfaceAppearance in AlphaMode TintMask: the tint
    map's colour, multiplied by a tint where its alpha is 1. With metal =
    (metalness, roughness), the tinted parts are also metal, as a variant with a
    MetalnessMap and RoughnessMap renders. Returns the material and the socket
    that takes the tint, a linear RGBA colour."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    img = bpy.data.images.load(tint_path, check_existing=True)
    img.colorspace_settings.name = "sRGB"
    img.alpha_mode = "CHANNEL_PACKED"  # alpha is a mask: colour must not be premultiplied by it
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    a = next(s for s in mix.inputs if s.name == "A" and s.type == "RGBA")
    b = next(s for s in mix.inputs if s.name == "B" and s.type == "RGBA")
    result = next(s for s in mix.outputs if s.name == "Result" and s.type == "RGBA")
    nt.links.new(tex.outputs["Alpha"], mix.inputs["Factor"])
    nt.links.new(tex.outputs["Color"], a)
    nt.links.new(result, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.7
    bsdf.inputs["Specular IOR Level"].default_value = 0.2
    if metal:
        metalness, roughness = metal
        scale = nt.nodes.new("ShaderNodeMath")
        scale.operation = "MULTIPLY"
        scale.inputs[1].default_value = metalness
        nt.links.new(tex.outputs["Alpha"], scale.inputs[0])
        nt.links.new(scale.outputs[0], bsdf.inputs["Metallic"])
        rough = nt.nodes.new("ShaderNodeMapRange")
        rough.inputs["To Min"].default_value = 0.7
        rough.inputs["To Max"].default_value = roughness
        nt.links.new(tex.outputs["Alpha"], rough.inputs["Value"])
        nt.links.new(rough.outputs["Result"], bsdf.inputs["Roughness"])
    return mat, b


def shine_world(name="ShineWorld"):
    """A neutral world with a vertical gradient, near-white above and dark below,
    so a metal surface has something to reflect. The review renders' flat grey
    world makes metal look like dull paint, and a blue gradient turned gold
    olive-green, so it stays neutral like the rest of the review renders."""
    world = bpy.data.worlds.new(name)
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    span = nt.nodes.new("ShaderNodeMapRange")
    span.inputs["From Min"].default_value = -1.0
    span.inputs["From Max"].default_value = 1.0
    nt.links.new(coord.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], span.inputs["Value"])
    nt.links.new(span.outputs["Result"], ramp.inputs["Fac"])
    stops = ramp.color_ramp.elements
    stops[0].position, stops[0].color = 0.25, (0.03, 0.03, 0.035, 1.0)
    stops[1].position, stops[1].color = 0.95, (1.0, 0.98, 0.94, 1.0)
    mid = stops.new(0.58)
    mid.color = (0.55, 0.55, 0.57, 1.0)
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.6
    return world


def studio_world(ambient=0.9, name="StudioWorld"):
    """The review world for a model with MATERIALS: the usual flat blue-grey,
    a little darker below the horizon, plus a bright band just above it like a
    photo studio's softbox. Glass, chrome and gloss pick up the band as a crisp
    reflection, so they read as what they are, while matte parts are lit about
    as in every other model's renders (the world averages out the same)."""
    world = bpy.data.worlds.new(name)
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    out = nt.nodes.get("World Output")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    span = nt.nodes.new("ShaderNodeMapRange")
    span.inputs["From Min"].default_value = -1.0
    span.inputs["From Max"].default_value = 1.0
    nt.links.new(coord.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], span.inputs["Value"])
    sky = nt.nodes.new("ShaderNodeValToRGB")
    stops = sky.color_ramp.elements
    stops[0].position, stops[0].color = 0.0, (0.30, 0.34, 0.38, 1.0)
    stops[1].position, stops[1].color = 1.0, (0.56, 0.63, 0.70, 1.0)
    horizon = stops.new(0.5)
    horizon.color = (0.40, 0.47, 0.54, 1.0)
    nt.links.new(span.outputs["Result"], sky.inputs["Fac"])
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = ambient
    band = nt.nodes.new("ShaderNodeValToRGB")
    b = band.color_ramp.elements
    b[0].position, b[0].color = 0.505, (0.0, 0.0, 0.0, 1.0)
    b[1].position, b[1].color = 0.585, (0.0, 0.0, 0.0, 1.0)
    for pos in (0.52, 0.57):
        e = b.new(pos)
        e.color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(span.outputs["Result"], band.inputs["Fac"])
    strength = nt.nodes.new("ShaderNodeMath")
    strength.operation = "MULTIPLY"
    strength.inputs[1].default_value = 2.4 * ambient
    nt.links.new(band.outputs["Color"], strength.inputs[0])
    light = nt.nodes.new("ShaderNodeBackground")
    light.inputs["Color"].default_value = (1.0, 0.98, 0.94, 1.0)
    nt.links.new(strength.outputs[0], light.inputs["Strength"])
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(bg.outputs["Background"], add.inputs[0])
    nt.links.new(light.outputs["Background"], add.inputs[1])
    nt.links.new(add.outputs["Shader"], out.inputs["Surface"])
    return world


def make_glass_material(name, rgb=(190, 225, 245), opacity=0.35):
    """See-through glass for a recipe's GLASS_PARTS in the review renders, the
    way a transparent Glass MeshPart shows a cockpit's pilot in the game."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = tuple((v / 255.0) ** 2.2 for v in rgb) + (1.0,)
    bsdf.inputs["Roughness"].default_value = 0.05
    bsdf.inputs["Specular IOR Level"].default_value = 0.5
    bsdf.inputs["Alpha"].default_value = opacity
    try:
        mat.surface_render_method = "BLENDED"
    except (AttributeError, TypeError):
        mat.blend_method = "BLEND"
    return mat


def make_preview_mesh(name, mb, arm_obj, colours):
    """Stand-in geometry for the review renders only, such as the avatars that
    ride, drive or crew a model (studkit.standin): flat colours per part, posed
    by the rig like the model, and never exported, baked or counted."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(mb.verts, [], [list(f) for f in mb.faces])
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    slots = {}
    for part in sorted(set(mb.parts)):
        m = bpy.data.materials.new(name + "_" + part)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        rgb = colours.get(part, (160, 160, 160))
        b.inputs["Base Color"].default_value = tuple((v / 255.0) ** 2.2 for v in rgb) + (1.0,)
        b.inputs["Roughness"].default_value = 0.7
        b.inputs["Specular IOR Level"].default_value = 0.2
        slots[part] = len(me.materials)
        me.materials.append(m)
    for poly in me.polygons:
        poly.material_index = slots[mb.parts[poly.index]]
        poly.use_smooth = False
    if arm_obj is not None:
        groups = {}
        for vi, w in enumerate(mb.weights):
            for bone, val in w.items():
                if bone not in groups:
                    groups[bone] = obj.vertex_groups.new(name=bone)
                groups[bone].add([vi], val, "REPLACE")
        mod = obj.modifiers.new("Armature", "ARMATURE")
        mod.object = arm_obj
        obj.parent = arm_obj
    me.update()
    return obj


def make_mesh(name, mb, lay, arm_obj, mat, keep=None):
    """The model's mesh. `keep` (face indices) builds a variant from some of the
    faces with the same UVs, so it shares the colour map. With no armature the
    mesh is rigid: no bones, weights or parent."""
    faces = list(range(len(mb.faces))) if keep is None else list(keep)
    me = bpy.data.meshes.new(name)
    me.from_pydata(mb.verts, [], [list(mb.faces[fi]) for fi in faces])
    me.update()
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        face_uv = lay["uvs"][faces[poly.index]]
        for k, li in enumerate(poly.loop_indices):
            uv.data[li].uv = face_uv[k]
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    if arm_obj is not None:
        groups = {}
        for vi, w in enumerate(mb.weights):
            for bone, val in w.items():
                if bone not in groups:
                    groups[bone] = obj.vertex_groups.new(name=bone)
                groups[bone].add([vi], val, "REPLACE")
    me.materials.append(mat)
    bm = bmesh.new()
    bm.from_mesh(me)
    if keep is not None:
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="EAR_CLIP")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    me.update()
    if arm_obj is not None:
        mod = obj.modifiers.new("Armature", "ARMATURE")
        mod.object = arm_obj
        obj.parent = arm_obj
    return obj


def bake_pose(name, skinned_obj):
    """A rigid copy of a skinned mesh as its armature poses it now: the same faces,
    UVs and material, baked where the bones put them, with no bones, weights or
    parent. For a pooled NPC that needs a second shape it can't get by moving
    bones (the pufferfish puffed, 2026-11-13)."""
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(skinned_obj.evaluated_get(depsgraph))
    me.name = name
    bm = bmesh.new()
    bm.from_mesh(me)
    deform = bm.verts.layers.deform.active
    if deform is not None:
        bm.verts.layers.deform.remove(deform)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def remove_object(obj):
    me = obj.data
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(me)


# Budgets per creature class (SKILL.md, "Limits"). A recipe picks one with CLASS
# and can override either number with TRI_BUDGET or TEXTURE_BUDGET.
CLASS_BUDGETS = {
    "player": dict(tris=5000, texture=512),  # player sharks: about 20 per server, 100k triangles in all
    "npc": dict(tris=600, texture=256),      # fish, crabs, pufferfish: hundreds share a phone
    # Added 2026-10-31 for the vehicles, gear and giants (user: "you can also edit the budgets if you want"):
    "projectile": dict(tris=400, texture=256),  # torpedoes, missiles, spears: dozens in flight at once
    "prop": dict(tris=1500, texture=256),       # gear avatars wear or hold, mines, creatures seen by the dozen
    "vehicle": dict(tris=5000, texture=512),    # boats, subs, aircraft, mythic folk: a few per server, like a shark
    "boss": dict(tris=10000, texture=1024),     # giants past XXL, big ships, planets: one or two in view at a time
}


# Studs keep one size on every model (user, 2026-10-30), so a big model needs
# more pixels to draw them. The lemon shark's smallest studs are about 5 px wide
# and read cleanly; much below that they blur, so the build fails under this.
MIN_STUD_PX = 4.5


def budgets(recipe):
    cls = getattr(recipe, "CLASS", "player")
    if cls not in CLASS_BUDGETS:
        raise ValueError("CLASS must be one of %s, not %r" % (sorted(CLASS_BUDGETS), cls))
    b = CLASS_BUDGETS[cls]
    return cls, getattr(recipe, "TRI_BUDGET", b["tris"]), getattr(recipe, "TEXTURE_BUDGET", b["texture"])


def check(obj, arm_obj, recipe, lay):
    """Roblox mesh rules and project budgets. Returns (stats, checks)."""
    cls, budget, tex_budget = budgets(recipe)
    me = obj.data
    tris = len(me.polygons)
    max_infl = 0
    unweighted = 0
    bad_sum = 0
    for v in me.vertices:
        ws = [g.weight for g in v.groups if g.weight > 1e-5]
        max_infl = max(max_infl, len(ws))
        if not ws:
            unweighted += 1
        elif abs(sum(ws) - 1.0) > 1e-3:
            bad_sum += 1
    root = arm_obj.data.bones[0]
    root_weights = obj.vertex_groups.get(root.name) is not None
    ident = all(abs(a - b) < 1e-6 for o in (obj, arm_obj)
                for a, b in zip(list(o.matrix_world.col[0]) + list(o.matrix_world.col[1]) +
                                list(o.matrix_world.col[2]) + list(o.matrix_world.col[3]),
                                (1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)))
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    zs = [v.co.z for v in me.vertices]
    stats = dict(
        creature_class=cls,
        triangles=tris, vertices=len(me.vertices), bones=len(arm_obj.data.bones),
        max_influences=max_infl, texture_size=lay["size"],
        texel_density_px_per_stud=round(lay["density"], 1),
        size_studs=dict(x=round(max(xs) - min(xs), 2), y=round(max(ys) - min(ys), 2), z=round(max(zs) - min(zs), 2)),
    )
    checks = [
        ("triangles within budget (%d)" % budget, tris <= budget, tris),
        ("under Roblox's 20,000 triangle cap", tris <= 20000, tris),
        ("max 4 influences per vertex", max_infl <= 4, max_infl),
        ("every vertex weighted", unweighted == 0, unweighted),
        ("weights sum to 1", bad_sum == 0, bad_sum),
        ("root bone '%s' at origin" % root.name, root.head_local.length < 1e-6, list(root.head_local)),
        ("root bone has no weights", not root_weights, root_weights),
        ("objects have identity transforms", ident, ident),
        ("one material", len(me.materials) == 1, len(me.materials)),
        ("texture at most %d" % tex_budget, lay["size"] <= tex_budget, lay["size"]),
    ]
    stud = paint.smallest_studs(getattr(recipe, "STAMPS", {}))
    if stud is not None:
        px = stud * lay["density"]
        checks.append(("smallest stud at least %.1f px wide (%.2f studs)" % (MIN_STUD_PX, stud),
                       px >= MIN_STUD_PX, round(px, 2)))
    return stats, [dict(name=n, ok=bool(ok), value=val) for n, ok, val in checks]


def reset_pose(arm_obj):
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        pb.location = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)


def export_fbx(path, mesh_obj, arm_obj):
    reset_pose(arm_obj)
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.export_scene.fbx(
        filepath=path,
        use_selection=True,
        object_types={"ARMATURE", "MESH"},
        apply_scale_options="FBX_SCALE_UNITS",
        axis_forward="-Z",
        axis_up="Y",
        mesh_smooth_type="FACE",
        use_triangles=True,
        add_leaf_bones=False,
        use_armature_deform_only=False,
        bake_anim=False,
        path_mode="COPY",
        embed_textures=True,
    )


def export_rigid_fbx(path, mesh_obj):
    """A mesh with no bones, for the anchored fish pool: skinned meshes don't
    instance (D9). Same settings as export_fbx otherwise."""
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.export_scene.fbx(
        filepath=path,
        use_selection=True,
        object_types={"MESH"},
        apply_scale_options="FBX_SCALE_UNITS",
        axis_forward="-Z",
        axis_up="Y",
        mesh_smooth_type="FACE",
        use_triangles=True,
        bake_anim=False,
        path_mode="COPY",
        embed_textures=True,
    )


def save_blend(path, arm_obj):
    reset_pose(arm_obj)
    bpy.context.preferences.filepaths.save_version = 0  # no .blend1 backups
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path), compress=True)
