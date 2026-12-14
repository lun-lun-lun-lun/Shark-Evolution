"""Quests icon: a paper scroll on two wooden rolls with a red seal (2026-11-07). The lines on it are bars,
not writing. Render-only (j_icons)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import j_icons as K  # noqa: E402

NAME = "icon-scroll"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 16
BONES = K.BONES
CAMERA = K.CAMERA
HERO = K.hero(turn=-22, focus=(0.0, 0.0, 1.0))

PALETTE = {
    "paper": (255, 240, 198),
    "roll": (232, 186, 116),
    "knob": (186, 116, 56),
    "ink": (196, 150, 104),
    "seal": (232, 52, 64),
}
PALETTE_PARTS = ["ink", "knob", "seal"]
STAMPS = {"paper": K.studs(0.6, fill=(0.3, 0.7), alpha=(0.4, 0.6)), "roll": K.studs()}


def build(mb):
    K.rbox(mb, (0.0, 0.0, 1.0), (0.74, 0.86, 0.03), "paper", chamfer=0.02, axes=K.FRONT)
    for z in (0.12, 1.88):
        K.cyl(mb, (0.0, 0.0, z), (1, 0, 0), 0.17, 1.72, "roll", sides=10)
        for x in (-0.92, 0.92):
            K.cyl(mb, (x, 0.0, z), (1, 0, 0), 0.22, 0.14, "knob", sides=8)
    for k, w in enumerate((0.5, 0.5, 0.42, 0.5, 0.3)):
        K.rbox(mb, (-0.5 + w, -0.04, 1.5 - k * 0.22), (w, 0.03, 0.015), "ink", chamfer=0.01, axes=K.FRONT)
    K.cyl(mb, (0.38, -0.06, 0.45), (0, -1, 0), 0.2, 0.06, "seal", sides=10)
    K.done(mb)
