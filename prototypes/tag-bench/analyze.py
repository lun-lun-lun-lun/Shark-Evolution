"""Summarises results.json (two rounds per method and count) and builds contact sheets of the shots."""
import json
import os
import statistics
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "shots")
NAMES = {
    "none": "No tags",
    "bb_text": "BillboardGui, 2 TextLabels",
    "bb_image": "BillboardGui, 1 ImageLabel",
    "screen": "ScreenGui labels",
    "particle": "Particle, long life",
    "particle_frozen": "Particle, frozen",
    "particle_rate": "Particle, steady stream",
    "quad_decal": "Quad + decal",
    "quad_plain": "Quad, no texture",
}


def table():
    rows = json.load(open(os.path.join(HERE, "results", "results.json"), encoding="utf-8"))
    groups = {}
    for r in rows:
        groups.setdefault((r["method"], r["n"]), []).append(r)
    counts = sorted({r["n"] for r in rows})
    methods = [m for m in NAMES if any(k[0] == m for k in groups)]
    base = {}
    for n in counts:
        g = groups.get(("none", n), [])
        base[n] = (statistics.median(x["ft_p50"] for x in g), {k: statistics.median(x["memory"].get(k, 0) for x in g) for k in g[0]["memory"]}) if g else (0, {})
    print("method                       n   fps   p50 ms  p95 ms  +p50 vs none  tag script p95 ms  mem: Gui  Particles  Texture  Instances (MB over none)")
    for n in counts:
        for m in methods:
            g = groups.get((m, n))
            if not g:
                continue
            p50 = statistics.median(x["ft_p50"] for x in g)
            p95 = statistics.median(x["ft_p95"] for x in g)
            fps = statistics.median(x["fps"] for x in g)
            tag = statistics.median(x["tag_p95"] for x in g)
            mem = {k: statistics.median(x["memory"].get(k, 0) for x in g) - base[n][1].get(k, 0) for k in g[0]["memory"]}
            spread = max(x["ft_p50"] for x in g) - min(x["ft_p50"] for x in g)
            print("%-26s %5d %6.0f %7.2f %7.2f %+9.2f (±%.2f) %10.3f %10.1f %9.1f %8.1f %9.1f" % (
                NAMES[m], n, fps, p50, p95, p50 - base[n][0], spread / 2, tag,
                mem.get("Gui", 0), mem.get("GraphicsParticles", 0), mem.get("GraphicsTexture", 0), mem.get("Instances", 0)))
        print()


def sheet(files, labels, out, columns, thumb_w=560):
    images = [Image.open(f).convert("RGB") for f in files]
    thumb_h = round(thumb_w * images[0].height / images[0].width)
    font = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 22)
    rows = (len(images) + columns - 1) // columns
    canvas = Image.new("RGB", (columns * (thumb_w + 8) + 8, rows * (thumb_h + 40) + 8), (16, 20, 26))
    draw = ImageDraw.Draw(canvas)
    for i, (image, label) in enumerate(zip(images, labels)):
        x = 8 + (i % columns) * (thumb_w + 8)
        y = 8 + (i // columns) * (thumb_h + 40)
        draw.text((x + 4, y + 4), label, font=font, fill=(255, 255, 255))
        canvas.paste(image.resize((thumb_w, thumb_h), Image.LANCZOS), (x, y + 34))
    canvas.save(out)
    print("wrote", out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    what = sys.argv[1] if len(sys.argv) > 1 else "table"
    if what == "table":
        table()
    elif what == "show":
        methods = [m for m in NAMES if os.path.exists(os.path.join(SHOTS, "show_%s.png" % m))]
        sheet([os.path.join(SHOTS, "show_%s.png" % m) for m in methods], [NAMES[m] for m in methods], os.path.join(SHOTS, "sheet_show.png"), 3)
        follow = ["follow_frozen_a", "follow_frozen_b", "follow_life_a", "follow_life_b"]
        sheet([os.path.join(SHOTS, f + ".png") for f in follow], ["Frozen, 0 s", "Frozen, 0.6 s later", "Long life, 0 s", "Long life, 0.6 s later"], os.path.join(SHOTS, "sheet_follow.png"), 2)
    elif what == "vis":
        files = sorted(f for f in os.listdir(SHOTS) if f.startswith("vis_L"))
        sheet([os.path.join(SHOTS, f) for f in files], ["Editor quality level " + f[5:7].lstrip("0") for f in files], os.path.join(SHOTS, "sheet_vis.png"), 3, thumb_w=640)
