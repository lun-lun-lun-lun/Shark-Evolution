"""Cash icon: a stack of green bills with a paper band, the HUD's currency for now (2026-11-07; the user:
"make the currency cash for now. Later, there will be a second currency, starfish"). No letters or numbers
on the bills, only shapes (AGENTS.md: no written text in art). Render-only (j_icons)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import j_icons as K  # noqa: E402

NAME = "icon-cash"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 13
BONES = K.BONES
CAMERA = K.CAMERA
HERO = K.hero(turn=-24, focus=(0.0, 0.0, 0.35), distance=6.4, height=4.6)

PALETTE = {
    "bill": (96, 204, 96),
    "paper": (226, 248, 214),
    "mark": (44, 140, 64),
    "mark_in": (170, 236, 160),
    "band": (255, 214, 64),
    "band_edge": (232, 170, 30),
}
PALETTE_PARTS = ["paper", "mark", "mark_in", "band_edge"]
STAMPS = {"bill": K.studs(0.9, fill=(0.6, 1.0)), "band": K.studs(0.5)}

TURNS = [-7.0, 4.0, -3.0, 6.0, 0.0]


def build(mb):
    z = 0.06
    for k, a in enumerate(TURNS):
        axes = K.turned(a)
        K.rbox(mb, (0.03 * (k % 2), 0.0, z), (1.1, 0.55, 0.055), "paper", chamfer=0.04, top="bill", axes=axes)
        z += 0.12
    top = z - 0.06
    axes = K.turned(TURNS[-1])
    # the top bill's marks: a ring in the middle and a square in each corner
    K.cyl(mb, (0.0, 0.0, top + 0.01), (0, 0, 1), 0.3, 0.02, "mark", sides=12)
    K.cyl(mb, (0.0, 0.0, top + 0.02), (0, 0, 1), 0.2, 0.02, "mark_in", sides=12)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.rbox(mb, (sx * 0.86, sy * 0.33, top + 0.01), (0.1, 0.1, 0.012), "mark", chamfer=0.03, axes=axes)
    # the paper band round the stack
    K.rbox(mb, (-0.55, 0.0, (top + 0.0) * 0.5), (0.17, 0.6, top * 0.5 + 0.05), "band", chamfer=0.02,
           top="band_edge")
    K.done(mb)
