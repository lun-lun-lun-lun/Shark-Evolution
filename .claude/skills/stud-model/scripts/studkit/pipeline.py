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

    materials = getattr(recipe, "MATERIALS", None)
    metal_path = rough_path = None
    if materials:
        # Surfaces per part (painted steel, glass, rubber, wet skin): metalness and
        # roughness maps for the SurfaceAppearance (toolkit.md, "MATERIALS").
        metal_map, rough_map = paint.material_maps(lay, materials)
        metal_path = os.path.join(out_dir, recipe.NAME + "_metalness.png")
        rough_path = os.path.join(out_dir, recipe.NAME + "_roughness.png")
        blender_io.save_png_straight(metal_map, metal_path)
        blender_io.save_png_straight(rough_map, rough_path)

    object_name = getattr(recipe, "OBJECT_NAME", recipe.NAME)
    arm = blender_io.make_armature(object_name + "Rig", recipe.BONES)
    mat = blender_io.make_material(object_name + "Material", tex_path, glow_path=glow_path,
                                   glow_strength=getattr(recipe, "GLOW_STRENGTH", 2.0),
                                   metal_path=metal_path, rough_path=rough_path)
    glass = getattr(recipe, "GLASS_PARTS", None)
    # See-through parts (a cockpit canopy, a sub's dome) leave the model's mesh for
    # a mesh of their own, a transparent Glass MeshPart in the game (toolkit.md,
    # "GLASS_PARTS"), so whoever sits behind them shows.
    obj = blender_io.make_mesh(object_name, mb, lay, arm, mat, keep=_keep_faces(mb, glass) if glass else None)

    stats, checks = blender_io.check(obj, arm, recipe, lay)
    if misses:
        checks.append(dict(name="explicit stamps landed on a face", ok=False,
                           value=[m["kind"] + " at " + str(tuple(round(c, 2) for c in m["at"])) for m in misses]))
    else:
        checks.append(dict(name="explicit stamps landed on a face", ok=True, value=len(mb.stamps)))
    # Roblox draws only a face's front, so a face wound against its neighbours is a
    # hole in the game, though every review render here draws both sides.
    flipped = geo.flipped_edges(mb)
    checks.append(dict(name="no face wound against its neighbours", ok=not flipped, value=len(flipped)))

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
        posed = ex.get("pose")
        if posed is not None and not rigged:
            # A rigid mesh in a pose: skinned, posed, and baked where the bones put it (toolkit.md, "EXPORTS").
            skin = blender_io.make_mesh(object_name + ex.get("object_suffix", suffix) + "Skin", mb, lay, arm, mat,
                                        keep=keep)
            render.apply_pose(arm, posed)
            var = blender_io.bake_pose(object_name + ex.get("object_suffix", suffix), skin)
            blender_io.reset_pose(arm)
            bpy.context.view_layer.update()
            blender_io.remove_object(skin)
        else:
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

    if glass:
        gkeep = [fi for fi, part in enumerate(mb.parts) if part in glass]
        tone = [glass[p] for p in glass if isinstance(glass, dict) and glass[p]]
        gmat = blender_io.make_glass_material(object_name + "Glass", **(tone[0] if tone else {}))
        gobj = blender_io.make_mesh(object_name + "Glass", mb, lay, arm, gmat, keep=gkeep)
        path = os.path.join(out_dir, recipe.NAME + "_glass.fbx")
        blender_io.export_fbx(path, gobj, arm)
        outputs["fbx_glass"] = path
        gtris = len(gobj.data.polygons)
        stats["glass_triangles"] = gtris
        checks.append(dict(name="model and glass within budget (%d)" % budget, ok=stats["triangles"] + gtris <= budget,
                           value=stats["triangles"] + gtris))

    stats["fingerprint"] = fingerprint(mb, lay, img, recipe.BONES)
    if materials:
        outputs["metalness"], outputs["roughness"] = metal_path, rough_path
        stats["materials"] = {part: list(paint.surface(spec)) for part, spec in sorted(materials.items())}
        stats["fingerprint"]["materials"] = hashlib.sha256(
            np.round(np.concatenate([metal_map, rough_map]) * 255.0).astype(np.uint8).tobytes()).hexdigest()[:16]
    if tint is not None:
        stats["fingerprint"]["tint"] = hashlib.sha256(
            np.round(np.clip(tint, 0.0, 1.0) * 255.0).astype(np.uint8).tobytes()).hexdigest()[:16]
        outputs["tint"] = tint_path
        # A metallic variant (golden prey) also needs metalness and roughness maps.
        metallic = [t[2] for t in getattr(recipe, "TINTS", None) or () if len(t) > 2 and t[2].get("metal")]
        if metallic:
            metal_map, rough_map = paint.metal_maps(tint, metallic[0]["metal"], metallic[0].get("rough", 0.25))
            for key, arr in (("metal", metal_map), ("rough", rough_map)):
                path = os.path.join(out_dir, "%s_%s.png" % (recipe.NAME, key))
                blender_io.save_png_straight(arr, path)
                outputs[key] = path
    preview = getattr(recipe, "preview", None)
    if preview:
        # Stand-ins for the renders only, such as the avatars who ride or crew the
        # model (studkit.standin). Made after every export, so no FBX holds them.
        pmb = geo.MeshBuilder()
        preview(pmb)
        from . import standin
        blender_io.make_preview_mesh(object_name + "_STANDIN_not_exported", pmb, arm,
                                     dict(standin.PALETTE, **getattr(recipe, "PREVIEW_PALETTE", {})))
        stats["preview_triangles"] = sum(len(f) - 2 for f in pmb.faces)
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
    # Its sections and skeleton: a second export of its own, last, since it starts a fresh scene (studkit.parts).
    if getattr(recipe, "INSIDES", None) and not os.environ.get("STUDKIT_NO_PARTS"):
        from . import parts
        parts.run(recipe, mb, lay, img, out_dir, do_render=do_render)
    return report


def _standins(show):
    """Show or hide the preview's stand-ins (avatars) in the renders that follow."""
    for o in bpy.data.objects:
        if o.name.endswith("_STANDIN_not_exported"):
            o.hide_render = not show


def _render(recipe, model_dir, out_dir, arm, only_views, obj=None, tint_path=None):
    # PREVIEW_VIEWS names the sheets whose renders show the stand-ins: any of "views",
    # "poses", "details", "expressions", "hero", "readability", "follow" and
    # "variants". Without it they show in all of them.
    pv = getattr(recipe, "PREVIEW_VIEWS", None)

    def shown(sheet):
        return pv is None or sheet in pv

    cam = dict(getattr(recipe, "CAMERA", {}))
    scene = render.setup(cam)
    if getattr(recipe, "MATERIALS", None):
        scene.world = blender_io.studio_world(cam.get("ambient", 0.9))  # glass and metal need something to reflect
    shots = os.path.join(out_dir, "renders")
    os.makedirs(shots, exist_ok=True)
    out = {}

    views = getattr(recipe, "VIEWS", [])
    crop = getattr(recipe, "REF_CROP", None)
    items = []
    _standins(shown("views"))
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
        _standins(shown("poses"))
        pc = getattr(recipe, "POSE_CAMERA", None)
        if pc:
            render.place_camera(pc.get("distance", 15.0), pc.get("height", 1.0), pc.get("target", (0, 0, 0)))
        cam_obj = scene.camera
        shared = (cam_obj.location.copy(), cam_obj.rotation_euler.copy(), cam_obj.data.clip_start,
                  cam_obj.data.clip_end)
        cells = []
        for i, entry in enumerate(tests, start=1):
            # (label, pose), or (label, pose, {"camera": {...}, "focus": point}) for a pose
            # that needs its own framing, such as one moved off the origin.
            label, pose = entry[0], entry[1]
            own = entry[2] if len(entry) > 2 else None
            path = os.path.join(shots, "pose-%02d.png" % i)
            render.apply_pose(arm, pose)
            if own:
                c = dict(pc or {}, **own.get("camera", {}))
                target = render.focus_point(arm, own["focus"]) if "focus" in own else c.get("target", (0, 0, 0))
                render.place_camera(c.get("distance", 15.0), c.get("height", 1.0), target)
            render.render_to(path)
            if own:
                cam_obj.location, cam_obj.rotation_euler = shared[0], shared[1]
                cam_obj.data.clip_start, cam_obj.data.clip_end = shared[2], shared[3]
            cells.append((label, render.over_background(blender_io.load_png(path))))
        out["poses"] = render.grid_sheet(cells, os.path.join(out_dir, "poses.png"))

    details = getattr(recipe, "DETAILS", [])
    if details:
        _standins(shown("details"))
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
        _standins(shown("expressions"))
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
        _standins(shown("hero"))
        render.render_to(path)
        shot = blender_io.load_png(path)
        lit = render.over_background(shot)
        if shown("readability") != shown("hero"):
            # The silhouettes and phone-size cells, with or without the stand-ins.
            _standins(shown("readability"))
            rpath = os.path.join(shots, "hero-readability.png")
            render.render_to(rpath)
            rshot = blender_io.load_png(rpath)
            rlit = render.over_background(rshot)
        else:
            rshot, rlit = shot, lit
        cells = [("HERO", lit), ("SILHOUETTE", render.silhouette(rshot))]
        side = getattr(recipe, "SIDE_VIEW", None)
        side_path = os.path.join(shots, "view-%02d.png" % side) if side else None
        if side_path and os.path.exists(side_path):
            cells.append(("SIDE SILHOUETTE", render.silhouette(blender_io.load_png(side_path))))
        cells += [("GREYSCALE", render.greyscale(rlit)), ("UNDERWATER", render.underwater(rlit))]
        for px in hero.get("phone_px", (96,)):
            cells.append(("AT %d PX" % px, render.pixelated(rlit, px, (480, 336))))
        follow = getattr(recipe, "FOLLOW", None)
        if follow:
            # The gameplay camera sits behind the player's own shark.
            _standins(shown("follow"))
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
            # The hero shot once per colour variant, through a TintMask preview material,
            # or VARIANTS_POSE's shot (pose, camera and focus, as HERO has) when the
            # hero hides the tinted parts, such as a ray's hero from below.
            vp = getattr(recipe, "VARIANTS_POSE", None) or hero
            c = vp.get("camera", {})
            render.apply_pose(arm, vp.get("pose"))
            render.place_camera(c.get("distance", 9.0), c.get("height", 0.6),
                                render.focus_point(arm, vp.get("focus", (0, 0, 0))))
            _standins(shown("variants"))
            if vp is hero and shown("variants") == shown("hero"):
                default = lit
            else:
                dpath = os.path.join(shots, "tint-00.png")
                render.render_to(dpath)
                default = render.over_background(blender_io.load_png(dpath))
            cells = [("DEFAULT MAP", default)]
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
