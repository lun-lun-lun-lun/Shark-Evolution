"""Kelp Saddle icon: a brown leather saddle with a kelp-green strap and metal stirrups (2026-11-07).
Render-only (j_icons)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import j_icons as K  # noqa: E402
import c_subs  # noqa: E402

NAME = "icon-saddle"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 23
BONES = K.BONES
CAMERA = K.CAMERA
HERO = K.hero(turn=-34, focus=(0.0, 0.0, 0.75), height=4.2)

PALETTE = {
    "leather": (186, 116, 58),
    "dark": (140, 82, 40),
    "seat": (222, 152, 86),
    "strap": (63, 196, 99),
    "metal": (206, 216, 228),
}
PALETTE_PARTS = ["metal"]
STAMPS = {"leather": K.studs(), "dark": K.studs(0.8), "seat": K.studs(0.8), "strap": K.studs(0.6)}


def build(mb):
    K.rbox(mb, (0.0, 0.0, 0.6), (0.9, 0.58, 0.16), "leather", chamfer=0.3)
    K.rbox(mb, (0.0, 0.0, 0.8), (0.66, 0.46, 0.06), "seat", chamfer=0.22)
    K.rbox(mb, (-0.82, 0.0, 0.98), (0.16, 0.36, 0.3), "dark", chamfer=0.12)
    K.rbox(mb, (0.86, 0.0, 1.02), (0.14, 0.52, 0.34), "dark", chamfer=0.14)
    for s in (-1, 1):
        K.rbox(mb, (0.0, s * 0.62, 0.22), (0.56, 0.36, 0.04), "leather", chamfer=0.14, axes=K.FRONT)
        K.tube(mb, [(0.0, s * 0.68, 0.0), (0.0, s * 0.72, -0.35)], 0.05, "strap", ref=(1, 0, 0))
        c_subs.duct(mb, (0.0, s * 0.74, -0.52), 0.12, 0.2, 0.09, 8, K.BODY, "metal", axis=(0, 1, 0))
    K.rbox(mb, (0.0, 0.0, 0.56), (0.14, 0.66, 0.2), "strap", chamfer=0.04)
    K.done(mb)
