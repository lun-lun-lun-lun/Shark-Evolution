"""Megalodon Tooth icon: a big ivory serrated tooth with its brown root (2026-11-07). Render-only (j_icons)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import j_icons as K  # noqa: E402

NAME = "icon-tooth"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 21
BONES = K.BONES
CAMERA = K.CAMERA
HERO = K.hero(turn=-22, focus=(0.0, 0.0, 1.1))

PALETTE = {
    "enamel": (250, 240, 212),
    "shine": (255, 252, 242),
    "root": (150, 104, 66),
    "root_face": (172, 122, 78),
}
PALETTE_PARTS = ["shine"]
STAMPS = {"root": K.studs(), "root_face": K.studs(), "enamel": K.studs(0.5, fill=(0.3, 0.6), alpha=(0.3, 0.5))}


def _edge(a, b, n, bulge, serr):
    """Points from a to b, bowed out by `bulge` and serrated by `serr`."""
    out = []
    for k in range(1, n):
        t = k / n
        x = a[0] + (b[0] - a[0]) * t
        z = a[1] + (b[1] - a[1]) * t
        nx, nz = -(b[1] - a[1]), b[0] - a[0]
        ln = (nx * nx + nz * nz) ** 0.5
        nx, nz = nx / ln, nz / ln
        off = bulge * 4 * t * (1 - t) + (serr if k % 2 else 0.0)
        out.append((x + nx * off, z + nz * off))
    return out


def build(mb):
    tip, left, right = (0.0, 0.0), (-0.92, 2.0), (0.92, 2.0)
    outline = [tip] + _edge(tip, right, 12, 0.12, 0.04) + [right, left] + _edge(left, tip, 12, 0.12, 0.04)
    K.cplate(mb, outline, (0.0, 0.0, 0.0), *K.FRONT, 0.4, "enamel")
    inner = [(-0.5, 1.7), (0.5, 1.7), (0.0, 0.5)]
    K.plate(mb, inner, (-0.12, -0.21, 0.0), *K.FRONT, 0.03, "shine")
    root = [(-0.88, 1.92), (0.88, 1.92), (0.8, 2.14), (0.46, 2.3), (-0.46, 2.3), (-0.8, 2.14)]
    K.plate(mb, root, (0.0, 0.0, 0.0), *K.FRONT, 0.5, "root", top="root_face")
    K.done(mb)
