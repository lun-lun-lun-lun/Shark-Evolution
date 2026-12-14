"""Models in one line at their true relative size: each one's HERO pose, rendered through an orthographic
camera at one scale, laid out in groups with names, lengths and a 10-stud scale bar.

    python .claude/skills/stud-model/scripts/true_size.py --out art/hero-lineup.png --px 8 \
        S=lemon-shark,dwarf-lanternshark,epaulette-shark M=mako-shark,bull-shark ...

Each LABEL=name,name group is laid out in the order given (the label goes on a band under it), and each
group runs from its shortest model to its longest. A bare name list makes one unlabelled group.

The usual hero renders can't be compared: each uses its own perspective camera at its own distance. So each
recipe is copied to art/models/<name>/build/true-size/ (git-ignored) with every other render switched off and
an orthographic camera, 20 px per stud in a frame sized to its SCALE, from its hero's own elevation. Then it
is built with headless Blender, three at a time. --skip-render reuses the last renders. The user asked for
this twice on 2026-10-31 ("put all the new hero poses in a line, size accurate"). Keep the line under 8,000 px
wide (--px), the most an image can be when sent to the user.

The frame comes from the mesh's own bounds (built in plain Python first, as estimate.py does), so models of any
size line up, from a 2-stud seagull to a 2,000-stud giant: the camera aims at the middle of the model, the frame
spans its bounding box's diagonal, and big models render at fewer px per stud (at most 2,400 px across), scaled
to one px per stud when the line is composed.

When other builds share the machine, set STUDKIT_SLOTS to a folder of build slots (lock folders slot0, slot1, …,
STUDKIT_SLOT_COUNT of them, 3 by default) and each render waits for a free slot, as the builds do.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
MODELS = os.path.join(ROOT, "art", "models")
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe")
SRC_PX = 20.0  # px per stud in a render, at most
MAX_RENDER = 2400  # px across a render's frame, at most
EXTRA = '''

# ---------------------------------------------------------------- true size (scripts/true_size.py)
NAME = "true-size-%s"
POSE_TESTS = []
DETAILS = []
EXPRESSIONS = None
FOLLOW = None
TINTS = None
VIEWS = []
import math as _ts_m
from studkit import render as _ts_render
_TS_ORTHO = %r  # studs across the frame: the mesh's bounding diagonal, plus a margin
_TS_PX = %r  # px per stud in this render
_ts_hc = dict(HERO.get("camera", {}))
_ts_ratio = _ts_hc.get("height", 0.6) / _ts_hc.get("distance", 9.0)
_ts_d = (60.0 + 2.0 * _TS_ORTHO) / _ts_m.sqrt(1.0 + _ts_ratio * _ts_ratio)
CAMERA = dict(CAMERA, size=(int(round(_TS_ORTHO * _TS_PX)), int(round(_TS_ORTHO * _TS_PX))), samples=32)
HERO = dict(HERO, focus=%r, camera=dict(distance=_ts_d, height=_ts_d * _ts_ratio), phone_px=())
_ts_setup = _ts_render.setup


def _ts_ortho_setup(camera):
    scene = _ts_setup(camera)
    data = scene.camera.data
    data.type = "ORTHO"
    data.ortho_scale = _TS_ORTHO
    data.clip_start = 0.1
    data.clip_end = 4.0 * _TS_ORTHO + 1000.0
    return scene


_ts_render.setup = _ts_ortho_setup
'''
TOP, BOTTOM = (76, 163, 204), (13, 82, 148)
INK, SOFT, BAND, LEAD = (255, 255, 255), (214, 232, 246), (8, 44, 84), (150, 190, 220)


def work_dir(name):
    return os.path.join(MODELS, name, "build", "true-size")


def frame(name):
    """(studs across the frame, px per stud, the middle of the mesh) from the recipe's own mesh."""
    from estimate import load
    from studkit import geo
    mod = load(name)
    mb = geo.MeshBuilder()
    mod.build(mb)
    lo = [min(v[i] for v in mb.verts) for i in range(3)]
    hi = [max(v[i] for v in mb.verts) for i in range(3)]
    ortho = max(16.0, 1.15 * sum((b - a) ** 2 for a, b in zip(lo, hi)) ** 0.5)
    return ortho, min(SRC_PX, MAX_RENDER / ortho), tuple(round(0.5 * (a + b), 3) for a, b in zip(lo, hi))


def _slot():
    """A free build slot from STUDKIT_SLOTS (a lock folder), or None when no slots are shared."""
    root = os.environ.get("STUDKIT_SLOTS")
    if not root:
        return None
    os.makedirs(root, exist_ok=True)
    while True:
        for k in range(int(os.environ.get("STUDKIT_SLOT_COUNT", "3"))):
            d = os.path.join(root, "slot%d" % k)
            try:
                if os.path.isdir(d) and time.time() - os.path.getmtime(d) > 20 * 60:
                    os.rmdir(d)  # left by a build that died
                os.mkdir(d)
                return d
            except OSError:
                pass
        time.sleep(3)


def render(name):
    d = work_dir(name)
    os.makedirs(d, exist_ok=True)
    ortho, px, centre = frame(name)
    json.dump(dict(px=px), open(os.path.join(d, "frame.json"), "w"))
    path = os.path.join(MODELS, name, "recipe.py")
    src = open(path, encoding="utf-8").read()
    # The copy keeps the original's __file__, so paths a recipe builds from it (art/models/_kits) still resolve.
    head = "__file__ = %r\n" % path
    open(os.path.join(d, "recipe.py"), "w", encoding="utf-8").write(head + src + EXTRA % (name, ortho, px, centre))
    slot = _slot()
    try:
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", os.path.join(HERE, "build.py"), "--",
                            os.path.join(d, "recipe.py")], capture_output=True, text=True)
    finally:
        if slot:
            os.rmdir(slot)
    ok = os.path.exists(os.path.join(d, "build", "renders", "hero.png")) and r.returncode == 0
    return name, ok


def label_for(name):
    """A model's display name: "great-white" is "Great white", "scp-3700-1" is "SCP-3700-1"."""
    if name.startswith("scp-"):
        return "SCP-" + name[4:]
    return name.replace("-", " ").capitalize()


def font(bold, size):
    for path in (r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def compose(groups, out, px):
    f_title, f_sub = font(True, 40), font(False, 22)
    f_name, f_len, f_band = font(True, 19), font(False, 16), font(True, 22)
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    laid = []
    for label, names in groups:
        items = []
        for entry in names:
            n, _, override = entry.partition(":")
            im = Image.open(os.path.join(work_dir(n), "build", "renders", "hero.png")).convert("RGBA")
            box = im.getchannel("A").getbbox()
            if box[0] == 0 or box[1] == 0 or box[2] == im.width or box[3] == im.height:
                print("warning: %s touches its frame's edge" % n)
            im = im.crop(box)
            k = px / json.load(open(os.path.join(work_dir(n), "frame.json")))["px"]
            im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
            report = json.load(open(os.path.join(work_dir(n), "build", "report.json")))
            # name:Label:studs names what the hero shows when it isn't the whole model (one of the planets)
            text, _, studs_shown = override.partition(":")
            text = text or label_for(n)
            # Labels alternate between two rows, so a slot need only be about half a label wide.
            slot = max(im.width, int(0.55 * probe.textlength(text, font=f_name)) + 14)
            length = float(studs_shown) if studs_shown else max(report["stats"]["size_studs"].values())
            items.append(dict(text=text, length=length, im=im, slot=slot))
        items.sort(key=lambda g: g["length"])
        laid.append((label, items))
    gap, group_gap, margin = max(14, round(px)), max(40, round(3 * px)), max(28, round(2 * px))
    # The scale bar: the longest round length (1, 2 or 5 times a power of ten) that fits 240 px.
    studs = max(v * 10 ** e for e in range(5) for v in (1, 2, 5) if v * 10 ** e * px <= 240 or v * 10 ** e == 1)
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
    for i in range(11):
        tx = x + round(i * bar / 10)
        d.line((tx, mid - (14 if i % 5 == 0 else 9), tx, mid + (14 if i % 5 == 0 else 9)), fill=INK, width=2)
    d.text((x + bar // 2, mid + 32), "{:,} studs".format(studs), fill=INK, font=f_name, anchor="mm")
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
            size = "%.1f studs" % g["length"] if g["length"] < 100 else "{:,.0f} studs".format(g["length"])
            d.text((cx, ly + 22), size, fill=SOFT, font=f_len, anchor="mm")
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
    ap.add_argument("groups", nargs="+", help="LABEL=name,name,... or name,name,...; name:Label:studs overrides "
                                              "the label and length")
    ap.add_argument("--out", required=True)
    ap.add_argument("--px", type=float, default=8.0, help="px per stud in the line")
    ap.add_argument("--skip-render", action="store_true")
    a = ap.parse_args()
    groups = []
    for g in a.groups:
        label, _, names = g.rpartition("=")
        groups.append((label, [n for n in names.split(",") if n]))
    if not a.skip_render:
        names = [n.partition(":")[0] for _, ns in groups for n in ns]
        with ThreadPoolExecutor(3) as ex:
            for name, ok in ex.map(render, names):
                print("%-22s %s" % (name, "rendered" if ok else "FAILED (see its true-size build)"), flush=True)
    print(a.out, compose(groups, a.out, a.px))


if __name__ == "__main__":
    main()
