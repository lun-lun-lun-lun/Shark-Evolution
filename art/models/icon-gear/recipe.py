"""Settings icon: a chunky cog with a hub and bolts (2026-11-07). Render-only (j_icons)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import j_icons as K  # noqa: E402

NAME = "icon-gear"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 15
BONES = K.BONES
CAMERA = K.CAMERA
HERO = K.hero(turn=-24, focus=(0.0, 0.0, 1.05))

PALETTE = {
    "metal": (170, 192, 214),
    "face": (204, 220, 236),
    "hub": (112, 134, 160),
    "hole": (40, 50, 66),
    "bolt": (236, 244, 252),
}
PALETTE_PARTS = ["hole", "bolt"]
STAMPS = {"face": K.studs(), "hub": K.studs(0.6)}

TEETH, R_OUT, R_IN = 9, 1.0, 0.8


def build(mb):
    pts = []
    for k in range(TEETH):
        a0 = 2 * math.pi * k / TEETH
        step = 2 * math.pi / TEETH
        for f, r in ((0.0, R_IN), (0.12, R_OUT), (0.42, R_OUT), (0.54, R_IN)):
            a = a0 + f * step
            pts.append((r * math.cos(a), r * math.sin(a)))
    c = (0.0, 0.0, 1.05)
    K.plate(mb, pts, c, *K.FRONT, 0.36, "metal", top="face")
    K.cyl(mb, (0.0, -0.12, 1.05), (0, -1, 0), 0.42, 0.24, "hub", sides=12)
    K.cyl(mb, (0.0, -0.15, 1.05), (0, -1, 0), 0.2, 0.26, "hole", sides=10)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        K.cyl(mb, (0.6 * math.cos(a), -0.2, 1.05 + 0.6 * math.sin(a)), (0, -1, 0), 0.07, 0.06, "bolt", sides=6)
    K.done(mb)
