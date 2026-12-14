"""Field Guide icon: a purple book standing up, a white shark fin on its cover and a red ribbon
(2026-11-07). Render-only (j_icons)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import j_icons as K  # noqa: E402

NAME = "icon-book"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 14
BONES = K.BONES
CAMERA = K.CAMERA
HERO = K.hero(turn=-26, focus=(0.0, 0.0, 1.05))

PALETTE = {
    "cover": (150, 92, 255),
    "spine": (112, 62, 214),
    "pages": (255, 246, 222),
    "fin": (255, 255, 255),
    "wave": (120, 230, 255),
    "ribbon": (255, 78, 100),
}
PALETTE_PARTS = ["pages", "fin", "wave", "ribbon"]
STAMPS = {"cover": K.studs(), "spine": K.studs(0.7)}


def build(mb):
    K.rbox(mb, (0.04, 0.0, 1.0), (0.72, 0.2, 0.94), "pages", chamfer=0.02)
    K.rbox(mb, (0.0, -0.25, 1.0), (0.8, 1.02, 0.05), "cover", chamfer=0.1, axes=K.FRONT)
    K.rbox(mb, (0.0, 0.25, 1.0), (0.8, 1.02, 0.05), "cover", chamfer=0.1, axes=K.FRONT)
    K.rbox(mb, (-0.78, 0.0, 1.0), (0.08, 0.3, 1.02), "spine", chamfer=0.05)
    # the fin on the cover, over a wave
    fin = [(-0.46, -0.1), (0.46, -0.1), (0.24, 0.02), (0.14, 0.2), (0.12, 0.42), (0.2, 0.7),
           (0.0, 0.6), (-0.18, 0.42), (-0.32, 0.18)]
    K.cplate(mb, fin, (0.0, -0.31, 1.0), *K.FRONT, 0.04, "fin")
    K.rbox(mb, (0.0, -0.31, 0.82), (0.5, 0.06, 0.02), "wave", chamfer=0.03, axes=K.FRONT)
    # a ribbon out of the top
    K.rbox(mb, (0.35, -0.12, 2.0), (0.06, 0.03, 0.2), "ribbon", chamfer=0.01)
    K.done(mb)
