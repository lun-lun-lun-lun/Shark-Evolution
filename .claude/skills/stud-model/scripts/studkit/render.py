"""Poses, renders and review sheets.

The camera stays fixed and the model turns, the way a game's preview screen
works, so each reference screenshot is matched by posing the Root bone.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

from . import blender_io, font

BG_TOP = (0.30, 0.64, 0.80)
BG_BOTTOM = (0.05, 0.32, 0.58)


def setup(camera):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = camera.get("samples", 32)
    try:
        scene.eevee.use_shadows = True
    except AttributeError:
        pass
    w, h = camera.get("size", (800, 560))
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.use_file_extension = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"

    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.42, 0.50, 0.58, 1.0)
    bg.inputs["Strength"].default_value = camera.get("ambient", 0.9)

    sun_data = bpy.data.lights.new("Sun", "SUN")
    sun_data.energy = camera.get("sun", 3.2)
    sun_data.angle = math.radians(12)
    sun = bpy.data.objects.new("Sun", sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = Euler((math.radians(38), math.radians(-12), math.radians(-24)), "XYZ")

    cam_data = bpy.data.cameras.new("Camera")
    cam_data.lens = camera.get("lens", 50)
    cam = bpy.data.objects.new("Camera", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    place_camera(camera.get("distance", 20.0), camera.get("height", 1.0), camera.get("target", (0, 0, 0)))
    return scene


def place_camera(distance, height, target=(0.0, 0.0, 0.0)):
    cam = bpy.context.scene.camera
    cam.location = Vector((target[0], target[1] - distance, target[2] + height))
    direction = Vector(target) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    # A giant's camera stands far off: past Blender's default 1,000-unit clip it
    # rendered nothing (2026-10-31). 2,500 also reaches the far end of a
    # 2,000-stud model from a close-up.
    reach = abs(distance) + abs(height)
    cam.data.clip_end = max(2500.0, 10.0 * reach)
    cam.data.clip_start = max(0.1, reach / 2000.0)


def apply_pose(arm_obj, pose):
    """Pose bones relative to their parents, through each bone's head.

    pose maps a bone name to either (rx, ry, rz), degrees about the armature's
    X, Y, Z axes, or a dict with any of:
        "rot":   (rx, ry, rz) as above
        "axes":  [((x, y, z), degrees), ...] rotations about armature-space axes, in order
        "loc":   (x, y, z) offset in armature space, studs (eyelids slide this way;
                 Roblox bones can move and rotate but not scale)
    """
    blender_io.reset_pose(arm_obj)
    for name, val in (pose or {}).items():
        spec = val if isinstance(val, dict) else {"rot": val}
        b = arm_obj.data.bones[name].matrix_local.to_3x3()
        r = Matrix.Identity(3)
        if "rot" in spec:
            r = Euler([math.radians(a) for a in spec["rot"]], "XYZ").to_matrix()
        for axis, deg in spec.get("axes", ()):
            r = Matrix.Rotation(math.radians(deg), 3, Vector(axis).normalized()) @ r
        pb = arm_obj.pose.bones[name]
        pb.rotation_quaternion = (b.inverted() @ r @ b).to_quaternion()
        if "loc" in spec:
            pb.location = b.inverted() @ Vector(spec["loc"])
    bpy.context.view_layer.update()


def focus_point(arm_obj, local, bone="Root"):
    """Where a rest-pose point that moves with `bone` ends up in the current pose."""
    pb = arm_obj.pose.bones[bone]
    p = pb.matrix @ arm_obj.data.bones[bone].matrix_local.inverted() @ Vector(local)
    return tuple(arm_obj.matrix_world @ p)


def render_to(path):
    scene = bpy.context.scene
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def background(h, w):
    t = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    top = np.array(BG_TOP + (1.0,), np.float32)
    bot = np.array(BG_BOTTOM + (1.0,), np.float32)
    return np.broadcast_to(bot * (1 - t) + top * t, (h, w, 4)).copy()


def over_background(rgba):
    h, w = rgba.shape[:2]
    bg = background(h, w)
    a = rgba[..., 3:4]
    out = bg.copy()
    out[..., :3] = rgba[..., :3] * a + bg[..., :3] * (1 - a)
    return out


WATER = (0.06, 0.30, 0.44)


def greyscale(rgba):
    """Luminance only: the eye should be the highest-contrast spot and the
    back and belly should separate by value, not hue."""
    out = rgba.copy()
    lum = rgba[..., 0] * 0.2126 + rgba[..., 1] * 0.7152 + rgba[..., 2] * 0.0722
    out[..., 0] = out[..., 1] = out[..., 2] = lum
    return out


def underwater(rgba, fog=0.35, tint=(0.80, 0.95, 1.05)):
    """A rough stand-in for the depth-zone fog and colour grade (rendering.md):
    tint toward blue-green, then blend toward the water colour."""
    out = rgba.copy()
    rgb = rgba[..., :3] * np.array(tint, np.float32)
    out[..., :3] = np.clip(rgb * (1.0 - fog) + np.array(WATER, np.float32) * fog, 0.0, 1.0)
    return out


def silhouette(rgba):
    """Black shape on white: the squint test for a readable outline."""
    out = np.ones_like(rgba)
    out[rgba[..., 3] > 0.5, :3] = 0.0
    return out


def pixelated(rgba, width, panel):
    """The image at `width` px wide, blown up with hard pixels to fit `panel`."""
    pw, ph = panel
    h = max(1, int(round(rgba.shape[0] * width / rgba.shape[1])))
    small = resize(rgba, width, h)
    k = max(1, min(pw // width, ph // h))
    big = np.repeat(np.repeat(small, k, axis=0), k, axis=1)
    out = np.empty((ph, pw, 4), np.float32)
    out[...] = (0.09, 0.10, 0.12, 1.0)
    y0 = (ph - big.shape[0]) // 2
    x0 = (pw - big.shape[1]) // 2
    out[y0:y0 + big.shape[0], x0:x0 + big.shape[1]] = big
    return out


def resize(arr, w, h):
    H, W = arr.shape[:2]
    ys = (np.arange(h) + 0.5) * H / h - 0.5
    xs = (np.arange(w) + 0.5) * W / w - 0.5
    y0 = np.clip(np.floor(ys).astype(int), 0, H - 1)
    x0 = np.clip(np.floor(xs).astype(int), 0, W - 1)
    y1 = np.clip(y0 + 1, 0, H - 1)
    x1 = np.clip(x0 + 1, 0, W - 1)
    fy = np.clip(ys - y0, 0, 1)[:, None, None]
    fx = np.clip(xs - x0, 0, 1)[None, :, None]
    top = arr[y0][:, x0] * (1 - fx) + arr[y0][:, x1] * fx
    bot = arr[y1][:, x0] * (1 - fx) + arr[y1][:, x1] * fx
    return (top * (1 - fy) + bot * fy).astype(np.float32)


def fit(arr, w, h, fill=(0.09, 0.10, 0.12, 1.0)):
    """Scale to fit inside w x h without changing the aspect ratio, centred on
    `fill`, so reference photos of any shape aren't stretched."""
    H, W = arr.shape[:2]
    s = min(w / W, h / H)
    nw, nh = max(1, int(round(W * s))), max(1, int(round(H * s)))
    out = np.empty((h, w, 4), np.float32)
    out[...] = fill
    x0, y0 = (w - nw) // 2, (h - nh) // 2
    out[y0:y0 + nh, x0:x0 + nw] = resize(arr, nw, nh)
    return out


def crop_top_left(arr, box):
    """Crop with box = (x0, y0, x1, y1) measured from the top-left corner,
    as fractions of the image size (so screenshots of any size work)."""
    h, w = arr.shape[:2]
    x0, y0, x1, y1 = int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)
    return arr[h - y1:h - y0, x0:x1]


def _paste(sheet, img, x, y_top):
    h = sheet.shape[0]
    ih, iw = img.shape[:2]
    sheet[h - y_top - ih:h - y_top, x:x + iw] = img


def compare_sheets(items, out_dir, panel=(640, 448), per_sheet=3):
    """items: [(index, ref_rgba, model_rgba)]. Refs on top, model below."""
    pw, ph = panel
    gap, label = 12, 30
    paths = []
    for s in range(0, len(items), per_sheet):
        group = items[s:s + per_sheet]
        W = per_sheet * pw + (per_sheet + 1) * gap
        H = 2 * (ph + label) + 3 * gap
        sheet = np.empty((H, W, 4), np.float32)
        sheet[...] = (0.09, 0.10, 0.12, 1.0)
        for c, (idx, ref, model) in enumerate(group):
            x = gap + c * (pw + gap)
            for r, (img, tag) in enumerate(((ref, "REF %d" % idx), (model, "MODEL %d" % idx))):
                y = gap + r * (ph + label + gap)
                font.draw(sheet, tag, x + 2, y + 4, scale=3)
                _paste(sheet, fit(img, pw, ph) if r == 0 else resize(img, pw, ph), x, y + label)
        path = os.path.join(out_dir, "compare-%d.png" % (s // per_sheet + 1))
        blender_io.save_png(sheet, path)
        paths.append(path)
    return paths


def grid_sheet(items, path, panel=(480, 336), cols=4):
    """items: [(label, rgba)] laid out in a grid with labels."""
    pw, ph = panel
    gap, label = 12, 30
    rows = (len(items) + cols - 1) // cols
    W = cols * pw + (cols + 1) * gap
    H = rows * (ph + label) + (rows + 1) * gap
    sheet = np.empty((H, W, 4), np.float32)
    sheet[...] = (0.09, 0.10, 0.12, 1.0)
    for i, (tag, img) in enumerate(items):
        x = gap + (i % cols) * (pw + gap)
        y = gap + (i // cols) * (ph + label + gap)
        font.draw(sheet, tag, x + 2, y + 4, scale=3)
        _paste(sheet, resize(img, pw, ph), x, y + label)
    blender_io.save_png(sheet, path)
    return path
