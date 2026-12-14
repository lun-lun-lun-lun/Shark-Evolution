"""Shop icon: a market stall with a striped awning, a wooden counter and goods on it (2026-11-07).
Render-only (j_icons)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import j_icons as K  # noqa: E402
from studkit import geo  # noqa: E402

NAME = "icon-shop"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 12
BONES = K.BONES
CAMERA = K.CAMERA
HERO = K.hero(focus=(0.0, 0.0, 1.15), distance=8.0)

PALETTE = {
    "wood": (198, 128, 72),
    "counter": (236, 180, 112),
    "post": (150, 90, 48),
    "red": (255, 82, 104),
    "white": (255, 248, 236),
    "crate": (84, 196, 92),
    "crate2": (70, 160, 240),
    "fish": (255, 150, 60),
    "fish_eye": (30, 30, 40),
}
PALETTE_PARTS = ["post", "white", "fish_eye"]
STAMPS = {"wood": K.studs(), "counter": K.studs(0.6), "red": K.studs(0.6, fill=(0.4, 0.9)),
          "crate": K.studs(), "crate2": K.studs()}


def build(mb):
    K.rbox(mb, (0.0, 0.0, 0.52), (1.1, 0.55, 0.52), "wood", chamfer=0.1)
    K.rbox(mb, (0.0, -0.06, 1.1), (1.22, 0.66, 0.06), "counter", chamfer=0.12)
    for x in (-1.05, 1.05):
        K.rbox(mb, (x, -0.52, 1.66), (0.07, 0.07, 0.56), "post", chamfer=0.02)
        K.rbox(mb, (x, 0.48, 1.8), (0.07, 0.07, 0.7), "post", chamfer=0.02)
    # the awning: six stripes on a slope from the back down to the front
    back, front = (0.0, 0.62, 2.5), (0.0, -0.9, 2.12)
    s = geo.sub(front, back)
    L = geo.length(s)
    v = geo.norm(s)
    u = (1.0, 0.0, 0.0)
    w = geo.cross(u, v)
    if w[2] < 0:
        w = geo.mul(w, -1.0)
    n = 6
    for k in range(n):
        x0 = -1.3 + 2.6 * k / n
        x1 = -1.3 + 2.6 * (k + 1) / n
        part = "red" if k % 2 == 0 else "white"
        pts = [(x0, 0.0), (x1, 0.0), (x1, L), (x0, L)]
        K.plate(mb, pts, back, u, v, w, 0.08, part, name="stripe")
        # a scalloped tab hanging off the front edge
        tip = geo.add(front, (0.5 * (x0 + x1), 0.0, -0.22))
        a = geo.add(front, (x0 + 0.02, 0.0, 0.0))
        b = geo.add(front, (x1 - 0.02, 0.0, 0.0))
        geo.prism(mb, [a, b, geo.add(b, (0.0, 0.0, -0.12)), tip, geo.add(a, (0.0, 0.0, -0.12))],
                  (0.0, 0.06, 0.0), K.BODY, part, name="tab")
    # goods on the counter
    K.rbox(mb, (-0.62, -0.1, 1.38), (0.28, 0.24, 0.22), "crate", chamfer=0.05)
    K.rbox(mb, (0.66, 0.05, 1.33), (0.22, 0.22, 0.17), "crate2", chamfer=0.05,
           axes=K.turned(18))
    fish_axes = K.turned(-12)
    K.cyl(mb, (0.05, -0.32, 1.27), fish_axes[0], 0.13, 0.62, "fish", sides=8, rx=0.13)
    tail = [(0.0, 0.0), (0.0, 0.0)]
    del tail
    c = (0.05 + 0.36 * math.cos(math.radians(-12)), -0.32 + 0.36 * math.sin(math.radians(-12)), 1.27)
    K.plate(mb, [(0.0, 0.0), (0.18, 0.15), (0.18, -0.15)], c, fish_axes[0], (0.0, 0.0, 1.0),
            geo.cross(fish_axes[0], (0.0, 0.0, 1.0)), 0.05, "fish", name="tail")
    K.rbox(mb, (-0.18, -0.42, 1.31), (0.03, 0.03, 0.03), "fish_eye", chamfer=0.01)
    K.done(mb)
