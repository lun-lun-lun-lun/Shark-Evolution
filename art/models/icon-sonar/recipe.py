"""Sonar Shell icon: a pink scallop with a glowing teal pearl and sonar ripples (2026-11-07).
Render-only (j_icons)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import j_icons as K  # noqa: E402

NAME = "icon-sonar"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 19
BONES = K.BONES
CAMERA = K.CAMERA
HERO = K.hero(turn=-18, focus=(0.0, 0.0, 1.0))

PALETTE = {
    "shell": (255, 140, 182),
    "face": (255, 178, 206),
    "rib": (232, 96, 150),
    "gem": (80, 240, 255),
    "wave": (110, 244, 255),
}
PALETTE_PARTS = ["rib", "gem", "wave"]
GLOW_PARTS = ["gem", "wave"]
GLOW_STRENGTH = 0.6
STAMPS = {"face": K.studs(0.7, fill=(0.4, 0.8)), "shell": K.studs()}

HINGE = (0.0, 0.15)
RIBS = 7


def build(mb):
    pts = [(-0.28, 0.0), (0.28, 0.0)]
    n = RIBS * 2
    for k in range(n + 1):
        a = math.radians(18 + 144 * k / n)
        r = 1.22 if k % 2 == 0 else 1.1
        pts.append((HINGE[0] + r * math.cos(a), HINGE[1] + r * math.sin(a)))
    pts = pts[:2] + list(reversed(pts[2:]))[::-1]
    # keep the outline turning one way: hinge base, then the scalloped edge from right to left
    edge = pts[2:]
    outline = [(-0.28, 0.0), (0.28, 0.0)] + edge
    K.plate(mb, outline, (0.0, 0.0, 0.0), *K.FRONT, 0.34, "shell", top="face")
    for k in range(RIBS):
        a = math.radians(18 + 144 * (2 * k + 1) / n)
        tip = (HINGE[0] + 1.0 * math.cos(a), HINGE[1] + 1.0 * math.sin(a))
        side = (-math.sin(a) * 0.07, math.cos(a) * 0.07)
        rib = [(HINGE[0] + side[0] * 0.3, HINGE[1] + 0.2 + side[1] * 0.3), (tip[0] + side[0], tip[1] + side[1]),
               (tip[0] - side[0], tip[1] - side[1]), (HINGE[0] - side[0] * 0.3, HINGE[1] + 0.2 - side[1] * 0.3)]
        K.plate(mb, rib, (0.0, -0.18, 0.0), *K.FRONT, 0.04, "rib")
    K.rbox(mb, (0.0, 0.0, 0.05), (0.42, 0.22, 0.12), "shell", chamfer=0.06)
    K.ball(mb, (0.0, -0.28, 0.72), 0.22, "gem", sides=8)
    # sonar ripples off the top right
    for k, r in enumerate((0.45, 0.72)):
        K.tube(mb, K.arc((0.72, -0.1, 1.15), r, 10, 80, 5), 0.045 + 0.01 * k, "wave")
    K.done(mb)
