"""Shark Whistle icon: a yellow whistle with a ring and a red cord (2026-11-07). Render-only (j_icons)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import j_icons as K  # noqa: E402

NAME = "icon-whistle"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 17
BONES = K.BONES
CAMERA = K.CAMERA
HERO = K.hero(turn=-20, focus=(0.1, 0.0, 0.9))

PALETTE = {
    "plastic": (255, 204, 38),
    "face": (255, 226, 110),
    "hole": (70, 44, 10),
    "ring": (206, 216, 228),
    "cord": (255, 74, 96),
}
PALETTE_PARTS = ["hole", "ring", "cord"]
STAMPS = {"plastic": K.studs(), "face": K.studs(0.8)}


def build(mb):
    K.cyl(mb, (0.35, 0.0, 0.78), (0, -1, 0), 0.72, 0.8, "plastic", sides=14, top="face", bottom="face")
    K.rbox(mb, (-0.62, 0.0, 1.18), (0.64, 0.38, 0.24), "plastic", chamfer=0.1, top="face")
    K.rbox(mb, (-0.02, 0.0, 1.43), (0.14, 0.3, 0.02), "hole", chamfer=0.02)
    K.cyl(mb, (-1.27, 0.0, 1.18), (-1, 0, 0), 0.18, 0.04, "hole", sides=8, rx=0.32)
    # a ring through a lug, and the cord off it
    K.rbox(mb, (0.92, 0.0, 1.32), (0.12, 0.12, 0.12), "plastic", chamfer=0.04)
    import c_subs  # noqa: E402
    c_subs.duct(mb, (1.12, 0.0, 1.5), 0.13, 0.21, 0.07, 10, K.BODY, "ring", axis=(0, -1, 0))
    K.tube(mb, [(1.25, 0.0, 1.62), (1.5, -0.05, 1.95), (1.42, -0.1, 2.3), (1.1, -0.15, 2.45)], 0.05, "cord")
    K.done(mb)
