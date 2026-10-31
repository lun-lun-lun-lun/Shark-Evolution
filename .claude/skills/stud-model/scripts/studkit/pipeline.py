"""Run a recipe end to end: geometry, UVs, paint, rig, checks, export, renders."""
import hashlib
import json
import os
import time

import bpy
import numpy as np

from . import blender_io, geo, paint, render, uvpack


def _digest(data):
    return hashlib.sha256(json.dumps(data, separators=(",", ":")).encode()).hexdigest()[:16]


def fingerprint(mb, lay, img, bones):
    """Short hashes of what gets exported: mesh, weights, UVs, rig and colour map.
    scripts/check_models.py compares them with each model's approved.json, so a
    toolkit change can't silently alter a model the user has approved."""
    return dict(
        mesh=_digest([[[round(c, 4) for c in v] for v in mb.verts], [list(f) for f in mb.faces], mb.parts]),
        weights=_digest([sorted((b, round(w, 4)) for b, w in d.items()) for d in mb.weights]),
        uvs=_digest([[[round(c, 5) for c in uv] for uv in face] for face in lay["uvs"]]),
        rig=_digest([[b["name"], [round(c, 4) for c in b["head"]], [round(c, 4) for c in b["tail"]],
                      b.get("parent"), round(b.get("roll", 0.0), 3)] for b in bones]),
        texture=hashlib.sha256(np.round(np.clip(img, 0.0, 1.0) * 255.0).astype(np.uint8).tobytes()).hexdigest()[:16],
    )


def _keep_faces(mb, drop_parts):
    drop = set(drop_parts)
    return [fi for fi, part in enumerate(mb.parts) if part not in drop]


def run(recipe, recipe_path, out_dir, do_render=True, only_views=None):
    t0 = time.time()
    model_dir = os.path.dirname(os.path.abspath(recipe_path))
    os.makedirs(out_dir, exist_ok=True)
    blender_io.clear_scene()

    mb = geo.MeshBuilder()
    recipe.build(mb)

    lay = uvpack.layout(mb, recipe.TEXTURE_SIZE, recipe.PALETTE_PARTS, tiles=getattr(recipe, "STUD_TILES", None))
    tint_parts = getattr(recipe, "TINT_PARTS", None)
    tint, tint_path = None, None
    if tint_parts:
        # Colour variants are tints of one map (D9): a second, tint-ready map.
        img, misses, tint = paint.paint_tinted(mb, lay, recipe.PALETTE, getattr(recipe, "STAMPS", {}), tint_parts,
                                               getattr(recipe, "SHADE", None), getattr(recipe, "SEED", 1))
        tint_path = os.path.join(out_dir, recipe.NAME + "_tint.png")
        blender_io.save_png_straight(tint, tint_path)
    else:
        img, misses = paint.paint(mb, lay, recipe.PALETTE, getattr(recipe, "STAMPS", {}),
                                  getattr(recipe, "SHADE", None), getattr(recipe, "SEED", 1))
    tex_path = os.path.join(out_dir, recipe.NAME + "_color.png")
    blender_io.save_png(img, tex_path)

    glow_parts = getattr(recipe, "GLOW_PARTS", None)
    glow_path = None
    if glow_parts:
        # Glowing parts (bioluminescence): an emissive mask for the SurfaceAppearance.
        glow_path = os.path.join(out_dir, recipe.NAME + "_glow.png")
        blender_io.save_png_straight(paint.glow_mask(lay, glow_parts), glow_path)

    object_name = getattr(recipe, "OBJECT_NAME", recipe.NAME)
    arm = blender_io.make_armature(object_name + "Rig", recipe.BONES)
    mat = blender_io.make_material(object_name + "Material", tex_path, glow_path=glow_path,
                                   glow_strength=getattr(recipe, "GLOW_STRENGTH", 2.0))
    obj = blender_io.make_mesh(object_name, mb, lay, arm, mat)

    stats, checks = blender_io.check(obj, arm, recipe, lay)
    if misses:
        checks.append(dict(name="explicit stamps landed on a face", ok=False,
                           value=[m["kind"] + " at " + str(tuple(round(c, 2) for c in m["at"])) for m in misses]))
    else:
        checks.append(dict(name="explicit stamps landed on a face", ok=True, value=len(mb.stamps)))

    fbx_path = os.path.join(out_dir, recipe.NAME + ".fbx")
    blender_io.export_fbx(fbx_path, obj, arm)
    outputs = dict(fbx=fbx_path, texture=tex_path)
    if glow_path:
        outputs["glow"] = glow_path

    # Extra FBX variants from the same faces and colour map, such as the rigid
    # mesh that NPCs need for the anchored pool (toolkit.md, "EXPORTS").
    _, budget, _ = blender_io.budgets(recipe)
    for ex in getattr(recipe, "EXPORTS", ()):
        suffix = ex["suffix"]
        keep = _keep_faces(mb, ex.get("drop_parts", ()))
        rigged = ex.get("rig", False)
        var = blender_io.make_mesh(object_name + ex.get("object_suffix", suffix), mb, lay,
                                   arm if rigged else None, mat, keep=keep)
        path = os.path.join(out_dir, recipe.NAME + suffix + ".fbx")
        if rigged:
            blender_io.export_fbx(path, var, arm)
        else:
            blender_io.export_rigid_fbx(path, var)
        tris = len(var.data.polygons)
        stats.setdefault("exports", {})[suffix] = dict(triangles=tris, rig=rigged)
        checks.append(dict(name="%s export within budget (%d)" % (suffix, budget), ok=tris <= budget, value=tris))
        outputs["fbx" + suffix] = path
        blender_io.remove_object(var)

    stats["fingerprint"] = fingerprint(mb, lay, img, recipe.BONES)
    if tint is not None:
        stats["fingerprint"]["tint"] = hashlib.sha256(
            np.round(np.clip(tint, 0.0, 1.0) * 255.0).astype(np.uint8).tobytes()).hexdigest()[:16]
        outputs["tint"] = tint_path
        # A metallic variant (golden prey) also needs metalness and roughness maps.
        metallic = [t[2] for t in getattr(recipe, "TINTS", ()) if len(t) > 2 and t[2].get("metal")]
        if metallic:
            metal_map, rough_map = paint.metal_maps(tint, metallic[0]["metal"], metallic[0].get("rough", 0.25))
            for key, arr in (("metal", metal_map), ("rough", rough_map)):
                path = os.path.join(out_dir, "%s_%s.png" % (recipe.NAME, key))
                blender_io.save_png_straight(arr, path)
                outputs[key] = path
    if do_render:
        outputs.update(_render(recipe, model_dir, out_dir, arm, only_views, obj, tint_path))

    blend_path = os.path.join(out_dir, recipe.NAME + ".blend")
    blender_io.save_blend(blend_path, arm)
    outputs["blend"] = blend_path

    report = dict(model=recipe.NAME, stats=stats, checks=checks,
                  failed=[c["name"] for c in checks if not c["ok"]],
                  outputs=outputs, seconds=round(time.time() - t0, 1))
    with open(os.path.join(out_dir, "report.json"), "w") as fh:
        json.dump(report, fh, indent=2, default=str)
    return report


def _render(recipe, model_dir, out_dir, arm, only_views, obj=None, tint_path=None):
    cam = dict(getattr(recipe, "CAMERA", {}))
    render.setup(cam)
    shots = os.path.join(out_dir, "renders")
    os.makedirs(shots, exist_ok=True)
    out = {}

    views = getattr(recipe, "VIEWS", [])
    crop = getattr(recipe, "REF_CROP", None)
    items = []
    for i, view in enumerate(views, start=1):
        path = os.path.join(shots, "view-%02d.png" % i)
        if only_views is None or i in only_views or not os.path.exists(path):
            render.apply_pose(arm, view.get("pose"))
            # A view can move the camera to match its reference's framing;
            # "focus" aims it at a rest-pose point that follows the pose.
            c = dict(cam, **view.get("camera", {}))
            target = render.focus_point(arm, view["focus"]) if "focus" in view else c.get("target", (0, 0, 0))
            render.place_camera(c.get("distance", 20.0), c.get("height", 1.0), target)
            render.render_to(path)
        model = render.over_background(blender_io.load_png(path))
        ref_path = os.path.join(model_dir, "refs", view["ref"])
        if os.path.exists(ref_path):
            ref = blender_io.load_png(ref_path)
            vcrop = view.get("crop", crop)
            if vcrop:
                ref = render.crop_top_left(ref, vcrop)
        else:
            ref = render.background(model.shape[0], model.shape[1])
        items.append((i, ref, model))
    if items:
        out["compare"] = render.compare_sheets(items, out_dir)

    tests = getattr(recipe, "POSE_TESTS", [])
    if tests:
        pc = getattr(recipe, "POSE_CAMERA", None)
        if pc:
            render.place_camera(pc.get("distance", 15.0), pc.get("height", 1.0), pc.get("target", (0, 0, 0)))
        cells = []
        for i, (label, pose) in enumerate(tests, start=1):
            path = os.path.join(shots, "pose-%02d.png" % i)
            render.apply_pose(arm, pose)
            render.render_to(path)
            cells.append((label, render.over_background(blender_io.load_png(path))))
        out["poses"] = render.grid_sheet(cells, os.path.join(out_dir, "poses.png"))

    details = getattr(recipe, "DETAILS", [])
    if details:
        cells = []
        for i, d in enumerate(details, start=1):
            c = d.get("camera", {})
            path = os.path.join(shots, "detail-%02d.png" % i)
            render.apply_pose(arm, d.get("pose"))
            target = render.focus_point(arm, d.get("focus", (0, 0, 0)))
            render.place_camera(c.get("distance", 6.0), c.get("height", 0.5), target)
            render.render_to(path)
            cells.append((d["label"], render.over_background(blender_io.load_png(path))))
        out["details"] = render.grid_sheet(cells, os.path.join(out_dir, "details.png"),
                                           panel=(640, 448), cols=min(3, len(cells)))

    expr = getattr(recipe, "EXPRESSIONS", None)
    if expr:
        # Face close-ups, one per named expression, from one fixed camera.
        c = expr.get("camera", {})
        cells = []
        for i, (label, extra) in enumerate(expr["items"], start=1):
            path = os.path.join(shots, "expr-%02d.png" % i)
            render.apply_pose(arm, dict(expr.get("base_pose", {}), **extra))
            render.place_camera(c.get("distance", 4.0), c.get("height", 0.4),
                                render.focus_point(arm, expr.get("focus", (0, 0, 0))))
            render.render_to(path)
            cells.append((label, render.over_background(blender_io.load_png(path))))
        out["expressions"] = render.grid_sheet(cells, os.path.join(out_dir, "expressions.png"),
                                               panel=(560, 392), cols=3)

    hero = getattr(recipe, "HERO", None)
    if hero:
        c = hero.get("camera", {})
        path = os.path.join(shots, "hero.png")
        render.apply_pose(arm, hero.get("pose"))
        render.place_camera(c.get("distance", 9.0), c.get("height", 0.6),
                            render.focus_point(arm, hero.get("focus", (0, 0, 0))))
        render.render_to(path)
        shot = blender_io.load_png(path)
        lit = render.over_background(shot)
        cells = [("HERO", lit), ("SILHOUETTE", render.silhouette(shot))]
        side = getattr(recipe, "SIDE_VIEW", None)
        side_path = os.path.join(shots, "view-%02d.png" % side) if side else None
        if side_path and os.path.exists(side_path):
            cells.append(("SIDE SILHOUETTE", render.silhouette(blender_io.load_png(side_path))))
        cells += [("GREYSCALE", render.greyscale(lit)), ("UNDERWATER", render.underwater(lit))]
        for px in hero.get("phone_px", (96,)):
            cells.append(("AT %d PX" % px, render.pixelated(lit, px, (480, 336))))
        follow = getattr(recipe, "FOLLOW", None)
        if follow:
            # The gameplay camera sits behind the player's own shark.
            c = follow.get("camera", {})
            fpath = os.path.join(shots, "follow.png")
            render.apply_pose(arm, follow.get("pose"))
            render.place_camera(c.get("distance", 9.0), c.get("height", 3.0),
                                render.focus_point(arm, follow.get("focus", (0, 0, 0))))
            render.render_to(fpath)
            flit = render.over_background(blender_io.load_png(fpath))
            cells.append(("FOLLOW CAM", flit))
            cells.append(("FOLLOW AT 48 PX", render.pixelated(render.underwater(flit), 48, (480, 336))))
        out["readability"] = render.grid_sheet(cells, os.path.join(out_dir, "readability.png"))

        tints = getattr(recipe, "TINTS", None)
        if tints and tint_path and obj is not None:
            # The hero shot once per colour variant, through a TintMask preview material.
            c = hero.get("camera", {})
            render.apply_pose(arm, hero.get("pose"))
            render.place_camera(c.get("distance", 9.0), c.get("height", 0.6),
                                render.focus_point(arm, hero.get("focus", (0, 0, 0))))
            cells = [("DEFAULT MAP", lit)]
            plain = obj.data.materials[0]
            scene = bpy.context.scene
            world = scene.world
            for i, entry in enumerate(tints, start=1):
                label, rgb = entry[0], entry[1]
                opts = entry[2] if len(entry) > 2 else {}
                metal = (opts["metal"], opts.get("rough", 0.25)) if opts.get("metal") else None
                tint_mat, tint_socket = blender_io.make_tint_material(
                    "%sTint%d" % (recipe.NAME, i), tint_path, metal=metal)
                tint_socket.default_value = tuple((v / 255.0) ** 2.2 for v in rgb) + (1.0,)
                obj.data.materials[0] = tint_mat
                # Metal needs surroundings to reflect; the review world is flat grey.
                scene.world = blender_io.shine_world() if metal else world
                vpath = os.path.join(shots, "tint-%02d.png" % i)
                render.render_to(vpath)
                cells.append((label, render.over_background(blender_io.load_png(vpath))))
            obj.data.materials[0] = plain
            scene.world = world
            out["variants"] = render.grid_sheet(cells, os.path.join(out_dir, "variants.png"))
    return out
