"""Glow Flare icon: a red flare stick with a white band and a big flame (2026-11-07). Render-only (j_icons)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import j_icons as K  # noqa: E402
import c_subs  # noqa: E402

NAME = "icon-flare"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 20
BONES = K.BONES
CAMERA = K.CAMERA
HERO = K.hero(turn=-20, focus=(0.0, 0.0, 1.15), distance=7.6)

PALETTE = {
    "stick": (240, 52, 72),
    "band": (255, 255, 255),
    "cap": (70, 44, 56),
    "flame": (255, 134, 30),
    "core": (255, 236, 92),
    "spark": (255, 214, 110),
}
PALETTE_PARTS = ["band", "cap", "flame", "core", "spark"]
GLOW_PARTS = ["flame", "core", "spark"]
GLOW_STRENGTH = 0.55
STAMPS = {"stick": K.studs()}


def build(mb):
    K.cyl(mb, (0.0, 0.0, 0.66), (0, 0, 1), 0.24, 1.32, "stick", sides=10)
    K.cyl(mb, (0.0, 0.0, 0.92), (0, 0, 1), 0.255, 0.2, "band", sides=10)
    K.cyl(mb, (0.0, 0.0, 0.06), (0, 0, 1), 0.27, 0.12, "cap", sides=10)
    K.cyl(mb, (0.0, 0.0, 1.36), (0, 0, 1), 0.2, 0.1, "cap", sides=10)
    c_subs.spike(mb, (0.0, 0.0, 1.38), (0.0, 0.0, 1.0), 1.15, (0.3, 0.44, 0.36, 0.18), 9, K.BODY, "flame")
    c_subs.spike(mb, (0.0, -0.2, 1.45), (0.0, -0.1, 1.0), 0.8, (0.18, 0.26, 0.16), 8, K.BODY, "core")
    for (x, z, s) in ((0.55, 2.2, 0.06), (-0.5, 2.0, 0.05), (0.35, 2.65, 0.05), (-0.25, 2.55, 0.04)):
        K.rbox(mb, (x, -0.1, z), (s, s, s), "spark", chamfer=0.01, axes=K.turned(45))
    K.done(mb)
