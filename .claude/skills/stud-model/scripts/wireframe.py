"""Wireframes of recipes' rest meshes, no Blender: flat-shaded faces in palette colours with their edges drawn,
back faces culled as Roblox culls them, from the side and from three-quarters above. For judging topology:
where the triangles go, and whether a retopo kept the shape.

    python .claude/skills/stud-model/scripts/wireframe.py out.png <name> <name> ... [--px 700]

Made for the retopo of 2026-10-31 (the user: "Try to 'retopo' the models", "the higher tris models i mean").
"""
import contextlib
import io
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from studkit import geo  # noqa: E402
from estimate import load  # noqa: E402

LIGHT = np.array([0.4, -0.5, 0.75])
LIGHT /= np.linalg.norm(LIGHT)


def view(yaw, pitch):
    """Rows: screen right, screen up and toward the viewer, for a camera turned `yaw` degrees about Z from the
    side (+X) toward the front, looking `pitch` degrees down."""
    y, p = math.radians(yaw), math.radians(pitch)
    back = np.array([-math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)])
    right = np.cross(np.array([0.0, 0.0, 1.0]), back)
    right /= np.linalg.norm(right)
    return np.stack([right, np.cross(back, right), back])


def panel(mb, palette, R, size):
    """One view of a built mesh: an RGB image `size` px square."""
    V = np.array(mb.verts, float)
    P = V @ R.T
    lo, hi = P[:, :2].min(0), P[:, :2].max(0)
    s = 0.9 * size / max(hi - lo)
    off = np.array([size / 2, size / 2]) - s * (lo + hi) / 2
    img = Image.new("RGB", (size, size), (28, 52, 82))
    d = ImageDraw.Draw(img)
    faces = []
    for fi, f in enumerate(mb.faces):
        n = np.array(geo.newell([tuple(V[k]) for k in f]))
        ln = np.linalg.norm(n)
        if ln < 1e-12 or (n / ln) @ R[2] <= 0:
            continue  # degenerate, or a back face: Roblox culls it
        pts = P[list(f)]
        faces.append((pts[:, 2].mean(), fi, pts, n / ln))
    faces.sort(key=lambda t: t[0])  # far to near
    for _, fi, pts, n in faces:
        rgb = np.array(palette.get(mb.parts[fi], (160, 160, 160)), float)
        shade = 0.45 + 0.55 * max(0.0, float(n @ LIGHT))
        xy = [(off[0] + s * p[0], size - (off[1] + s * p[1])) for p in pts]
        d.polygon(xy, fill=tuple(int(c * shade) for c in rgb), outline=(12, 16, 22))
    return img


def main():
    args = sys.argv[1:]
    px = 700
    if "--px" in args:
        i = args.index("--px")
        px = int(args[i + 1])
        del args[i:i + 2]
    out, names = args[0], args[1:]
    font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
    small = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 20)
    rows = []
    for n in names:
        with contextlib.redirect_stdout(io.StringIO()):
            mod = load(n)
            mb = geo.MeshBuilder()
            mod.build(mb)
        tris = sum(len(f) - 2 for f in mb.faces)
        rows.append((n, tris, len(mb.faces), [panel(mb, mod.PALETTE, view(90, 0), px),
                                              panel(mb, mod.PALETTE, view(35, 28), px)]))
    sheet = Image.new("RGB", (260 + 2 * px + 30, len(rows) * (px + 10) + 10), (9, 20, 36))
    d = ImageDraw.Draw(sheet)
    for r, (n, tris, nf, pan) in enumerate(rows):
        y = 10 + r * (px + 10)
        d.text((14, y + 20), n, fill=(255, 255, 255), font=font)
        d.text((14, y + 58), "{:,} tris".format(tris), fill=(170, 196, 222), font=small)
        d.text((14, y + 84), "{:,} faces".format(nf), fill=(170, 196, 222), font=small)
        for k, p in enumerate(pan):
            sheet.paste(p, (260 + k * (px + 10), y))
    sheet.save(out)
    print(out, sheet.size)


if __name__ == "__main__":
    main()
