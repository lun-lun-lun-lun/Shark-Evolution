"""Backpack icon: the HUD's Backpack button and window (2026-11-07). A chunky orange pack with a lid flap,
a yellow buckle, a front pocket, side pockets and a carry handle. Render-only (j_icons).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import j_icons as K  # noqa: E402

NAME = "icon-backpack"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 11
BONES = K.BONES
CAMERA = K.CAMERA
HERO = K.hero(focus=(0.0, 0.0, 1.05))

PALETTE = {
    "pack": (255, 140, 46),
    "flap": (255, 182, 96),
    "pocket": (236, 112, 32),
    "buckle": (255, 216, 64),
    "strap": (150, 78, 30),
}
PALETTE_PARTS = ["buckle", "strap"]
STAMPS = {"pack": K.studs(), "flap": K.studs(0.8), "pocket": K.studs(0.7, fill=(0.4, 0.9))}


def build(mb):
    K.rbox(mb, (0.0, 0.0, 0.95), (0.8, 0.45, 0.95), "pack", chamfer=0.26)
    # the lid: over the top and down the front
    K.rbox(mb, (0.0, -0.04, 1.93), (0.84, 0.52, 0.07), "flap", chamfer=0.28)
    K.rbox(mb, (0.0, -0.5, 1.62), (0.84, 0.33, 0.07), "flap", chamfer=0.2,
           axes=((1, 0, 0), (0, 0, 1), (0, -1, 0)))
    K.rbox(mb, (0.0, -0.6, 1.36), (0.15, 0.13, 0.05), "buckle", chamfer=0.04,
           axes=((1, 0, 0), (0, 0, 1), (0, -1, 0)))
    # front pocket and side pockets
    K.rbox(mb, (0.0, -0.52, 0.62), (0.56, 0.42, 0.1), "pocket", chamfer=0.16,
           axes=((1, 0, 0), (0, 0, 1), (0, -1, 0)))
    K.rbox(mb, (0.0, -0.63, 0.8), (0.4, 0.04, 0.03), "strap", chamfer=0.02,
           axes=((1, 0, 0), (0, 0, 1), (0, -1, 0)))
    for s in (-1, 1):
        K.rbox(mb, (s * 0.84, 0.0, 0.62), (0.08, 0.32, 0.36), "pocket", chamfer=0.1)
    # carry handle
    K.tube(mb, K.arc((0.0, 0.0, 1.98), 0.3, 180, 0, 6), 0.065, "strap")
    K.done(mb)
