"""Chum Bucket icon: a red bucket with a white stripe, a metal handle and chum heaped on top
(2026-11-07). Render-only (j_icons)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import j_icons as K  # noqa: E402
import c_subs  # noqa: E402

NAME = "icon-bucket"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 18
BONES = K.BONES
CAMERA = K.CAMERA
HERO = K.hero(turn=-18, focus=(0.0, 0.0, 0.95), height=4.0)

PALETTE = {
    "bucket": (240, 62, 62),
    "rim": (255, 118, 118),
    "stripe": (255, 255, 255),
    "chum": (150, 54, 40),
    "chunk": (232, 112, 82),
    "chunk2": (255, 164, 124),
    "handle": (206, 216, 228),
}
PALETTE_PARTS = ["stripe", "chunk", "chunk2", "handle"]
STAMPS = {"bucket": K.studs(), "rim": K.studs(0.6), "chum": K.studs(0.5, alpha=(0.4, 0.6))}


def build(mb):
    K.frustum(mb, (0.0, 0.0, 0.0), (0, 0, 1), 1.35, (0.62, 0.72, 0.82), "bucket", top_part="chum", sides=12)
    c_subs.duct(mb, (0.0, 0.0, 1.33), 0.78, 0.9, 0.14, 12, K.BODY, "rim", axis=(0, 0, 1))
    c_subs.duct(mb, (0.0, 0.0, 0.62), 0.69, 0.75, 0.16, 12, K.BODY, "stripe", axis=(0, 0, 1))
    for (x, y, r, part) in ((-0.3, -0.2, 0.2, "chunk"), (0.22, -0.32, 0.16, "chunk2"), (0.1, 0.18, 0.18, "chunk"),
                            (-0.12, 0.05, 0.13, "chunk2")):
        K.ball(mb, (x, y, 1.38), r, part, lats=(45, 0, -45), sides=7)
    K.tube(mb, K.arc((0.0, 0.0, 1.38), 0.86, 0, 180, 10), 0.05, "handle")
    K.done(mb)
