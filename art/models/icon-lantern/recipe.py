"""Abyss Lantern icon: a brass lantern with a glowing yellow core and a flame (2026-11-07).
Render-only (j_icons)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import j_icons as K  # noqa: E402
import c_subs  # noqa: E402

NAME = "icon-lantern"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 24
BONES = K.BONES
CAMERA = K.CAMERA
HERO = K.hero(turn=-28, focus=(0.0, 0.0, 1.1))

PALETTE = {
    "brass": (216, 162, 60),
    "dark": (158, 108, 40),
    "glow": (255, 226, 92),
    "flame": (255, 138, 36),
}
PALETTE_PARTS = ["glow", "flame"]
GLOW_PARTS = ["glow", "flame"]
GLOW_STRENGTH = 0.5
STAMPS = {"brass": K.studs(), "dark": K.studs(0.7)}


def build(mb):
    K.rbox(mb, (0.0, 0.0, 0.12), (0.58, 0.58, 0.12), "brass", chamfer=0.12)
    K.rbox(mb, (0.0, 0.0, 0.88), (0.44, 0.44, 0.64), "glow", chamfer=0.1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.rbox(mb, (sx * 0.46, sy * 0.46, 0.88), (0.08, 0.08, 0.66), "brass", chamfer=0.02)
    K.rbox(mb, (0.0, 0.0, 1.56), (0.58, 0.58, 0.1), "brass", chamfer=0.12)
    c_subs.spike(mb, (0.0, 0.0, 1.66), (0, 0, 1), 0.36, (0.48, 0.18), 8, K.BODY, "dark", flat=True)
    K.tube(mb, K.arc((0.0, 0.0, 2.04), 0.22, -20, 200, 8), 0.05, "dark")
    flame = [(0.0, -0.22), (0.16, -0.06), (0.12, 0.12), (0.0, 0.3), (-0.12, 0.12), (-0.16, -0.06)]
    K.plate(mb, flame, (0.0, -0.46, 0.86), *K.FRONT, 0.03, "flame")
    K.done(mb)
