"""Models in one line at their true relative size: each one's HERO pose, rendered through an orthographic
camera at one scale, laid out in groups with names, lengths and a 10-stud scale bar.

    python .claude/skills/stud-model/scripts/true_size.py --out art/hero-lineup.png --px 8 \
        T=lemon-shark,dwarf-lanternshark XS=epaulette-shark,horn-shark ...

Each LABEL=name,name group is laid out in the order given (the label goes on a band under it), and each
group runs from its shortest model to its longest. A bare name list makes one unlabelled group.

The usual hero renders can't be compared: each uses its own perspective camera at its own distance. So each
recipe is copied to art/models/<name>/build/true-size/ (git-ignored) with every other render switched off and
an orthographic camera, 20 px per stud in a frame sized to its SCALE, from its hero's own elevation. Then it
is built with headless Blender, three at a time. --skip-render reuses the last renders. The user asked for
this twice on 2026-10-31 ("put all the new hero poses in a line, size accurate"). Keep the line under 8,000 px
wide (--px), the most an image can be when sent to the user.
"""
import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
MODELS = os.path.join(ROOT, "art", "models")
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe")
SRC_PX = 20.0  # px per stud in every render
EXTRA = '''

# ---------------------------------------------------------------- true size (scripts/true_size.py)
NAME = "true-size-%s"
POSE_TESTS = []
DETAILS = []
EXPRESSIONS = None
FOLLOW = None
TINTS = None
VIEWS = []
import math as _m
from studkit import render as _render
_ORTHO = max(16.0, 13.0 * globals().get("SCALE", 1.0))  # studs across the frame
_hc = dict(HERO.get("camera", {}))
_ratio = _hc.get("height", 0.6) / _hc.get("distance", 9.0)
_d = (60.0 + 2.0 * _ORTHO) / _m.sqrt(1.0 + _ratio * _ratio)
CAMERA = dict(CAMERA, size=(int(round(_ORTHO * %r)), int(round(_ORTHO * %r * 0.7))), samples=32)
HERO = dict(HERO, camera=dict(distance=_d, height=_d * _ratio), phone_px=())
_setup = _render.setup


def _ortho_setup(camera):
    scene = _setup(camera)
    data = scene.camera.data
    data.type = "ORTHO"
    data.ortho_scale = _ORTHO
    data.clip_start = 0.1
    data.clip_end = 1000.0
    return scene


_render.setup = _ortho_setup
'''
TOP, BOTTOM = (76, 163, 204), (13, 82, 148)
INK, SOFT, BAND, LEAD = (255, 255, 255), (214, 232, 246), (8, 44, 84), (150, 190, 220)


def work_dir(name):
    return os.path.join(MODELS, name, "build", "true-size")


def render(name):
    d = work_dir(name)
    os.makedirs(d, exist_ok=True)
    src = open(os.path.join(MODELS, name, "recipe.py"), encoding="utf-8").read()
    open(os.path.join(d, "recipe.py"), "w", encoding="utf-8").write(src + EXTRA % (name, SRC_PX, SRC_PX))
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", os.path.join(HERE, "build.py"), "--",
                        os.path.join(d, "recipe.py")], capture_output=True, text=True)
    ok = os.path.exists(os.path.join(d, "build", "renders", "hero.png")) and r.returncode == 0
    return name, ok


def font(bold, size):
    for path in (r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def compose(groups, out, px):
    k = px / SRC_PX
    f_title, f_sub = font(True, 40), font(False, 22)
    f_name, f_len, f_band = font(True, 19), font(False, 16), font(True, 22)
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    laid = []
    for label, names in groups:
        items = []
        for n in names:
            im = Image.open(os.path.join(work_dir(n), "build", "renders", "hero.png")).convert("RGBA")
            box = im.getchannel("A").getbbox()
            if box[0] == 0 or box[1] == 0 or box[2] == im.width or box[3] == im.height:
                print("warning: %s touches its frame's edge" % n)
            im = im.crop(box)
            im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
            report = json.load(open(os.path.join(work_dir(n), "build", "report.json")))
            text = n.replace("-", " ").capitalize()
            # Labels alternate between two rows, so a slot need only be about half a label wide.
            slot = max(im.width, int(0.55 * probe.textlength(text, font=f_name)) + 14)
            items.append(dict(text=text, length=report["stats"]["size_studs"]["y"], im=im, slot=slot))
        items.sort(key=lambda g: g["length"])
        laid.append((label, items))
    gap, group_gap, margin, studs = max(14, round(px)), max(40, round(3 * px)), max(28, round(2 * px)), 10
    bar = round(studs * px)
    tallest = max(g["im"].height for _, items in laid for g in items)
    mid = 120 + tallest // 2 + 30
    label_y = 120 + tallest + 60
    height = label_y + 180
    width = margin + bar + group_gap + sum(sum(g["slot"] for g in items) + gap * (len(items) - 1)
                                           for _, items in laid) + group_gap * (len(laid) - 1) + margin + 120
    canvas = Image.new("RGB", (width, height))
    d = ImageDraw.Draw(canvas)
    for y in range(height):
        t = y / (height - 1)
        d.line((0, y, width, y), fill=tuple(round(a + (b - a) * t) for a, b in zip(TOP, BOTTOM)))
    d.text((margin, 24), "At true size", fill=INK, font=f_title)
    d.text((margin + 2, 76), "Hero poses rendered orthographic at one scale (%g px per stud)" % px, fill=SOFT,
           font=f_sub)
    x = margin
    d.rectangle((x, mid - 4, x + bar, mid + 4), fill=INK)
    for i in range(studs + 1):
        tx = x + round(i * px)
        d.line((tx, mid - (14 if i % 5 == 0 else 9), tx, mid + (14 if i % 5 == 0 else 9)), fill=INK, width=2)
    d.text((x + bar // 2, mid + 32), "%d studs" % studs, fill=INK, font=f_name, anchor="mm")
    x += bar + group_gap
    count = 0
    for label, items in laid:
        start = x
        for g in items:
            im = g["im"]
            canvas.paste(im, (x + (g["slot"] - im.width) // 2, mid - im.height // 2), im)
            cx = x + g["slot"] // 2
            ly = label_y + (50 if count % 2 else 0)
            count += 1
            d.line((cx, mid + im.height // 2 + 6, cx, ly - 14), fill=LEAD, width=1)
            d.text((cx, ly), g["text"], fill=INK, font=f_name, anchor="mm")
            d.text((cx, ly + 22), "%.1f studs" % g["length"], fill=SOFT, font=f_len, anchor="mm")
            x += g["slot"] + gap
        end = x - gap
        if label:
            d.rounded_rectangle((start, label_y + 104, end, label_y + 144), 12, fill=BAND)
            d.text(((start + end) // 2, label_y + 124), label, fill=INK, font=f_band, anchor="mm")
        x = end + group_gap
    canvas.save(out)
    return canvas.size


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("groups", nargs="+", help="LABEL=name,name,... or name,name,...")
    ap.add_argument("--out", required=True)
    ap.add_argument("--px", type=float, default=8.0, help="px per stud in the line")
    ap.add_argument("--skip-render", action="store_true")
    a = ap.parse_args()
    groups = []
    for g in a.groups:
        label, _, names = g.rpartition("=")
        groups.append((label, [n for n in names.split(",") if n]))
    if not a.skip_render:
        names = [n for _, ns in groups for n in ns]
        with ThreadPoolExecutor(3) as ex:
            for name, ok in ex.map(render, names):
                print("%-22s %s" % (name, "rendered" if ok else "FAILED (see its true-size build)"), flush=True)
    print(a.out, compose(groups, a.out, a.px))


if __name__ == "__main__":
    main()
