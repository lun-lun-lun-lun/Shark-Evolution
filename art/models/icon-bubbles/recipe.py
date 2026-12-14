"""Bubble Trail icon: three light-blue bubbles with white shines (2026-11-07). Render-only (j_icons)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import j_icons as K  # noqa: E402

NAME = "icon-bubbles"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 22
BONES = K.BONES
CAMERA = K.CAMERA
HERO = K.hero(turn=-10, focus=(0.1, 0.0, 1.05))

PALETTE = {"bubble": (150, 232, 255), "shine": (255, 255, 255)}
PALETTE_PARTS = ["shine"]
STAMPS = {"bubble": dict(glint=dict(alpha=0.35))}

BUBBLES = [((-0.35, 0.0, 0.72), 0.72), ((0.62, 0.0, 1.5), 0.46), ((0.78, -0.1, 0.42), 0.3)]


def build(mb):
    lats = (67.5, 45, 22.5, 0, -22.5, -45, -67.5)
    for c, r in BUBBLES:
        K.ball(mb, c, r, "bubble", lats=lats, sides=14)
        hx, hz = c[0] - r * 0.38, c[2] + r * 0.4
        K.rbox(mb, (hx, c[1] - r * 0.8, hz), (r * 0.16, r * 0.1, r * 0.06), "shine", chamfer=r * 0.05,
               axes=K.FRONT)
        K.rbox(mb, (hx + r * 0.25, c[1] - r * 0.86, hz + r * 0.12), (r * 0.06, r * 0.06, r * 0.05), "shine",
               chamfer=r * 0.02, axes=K.FRONT)
    K.done(mb)
