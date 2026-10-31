"""Shrimp swarm: the first food a Tiny shark finds, eaten in bites.

A loose cloud of a dozen tiny stud-style shrimp, built as one mesh, so the game
draws a whole swarm for the cost of one fish (creatures.md, "Other release
creatures"). Each shrimp is a little curved body, a tail fan and a dark eye.
They're too small to carry fixed-size studs, so they're flat colour and the
swarm reads by its count and shimmer. It's an NPC (wiki/systems/food-chain.md).

Size (proposed, 2026-10-31): a cloud about 1.3 studs across; each shrimp is
about 0.3 studs long. Axes: the swarm drifts toward -Y, +Z is up. 1 unit = 1 stud.
"""
import math
import random

from studkit import geo

NAME = "shrimp-swarm"
OBJECT_NAME = "ShrimpSwarm"
CLASS = "npc"
TEXTURE_SIZE = 256
SEED = 37
EXPORTS = [dict(suffix="_rigid")]

PALETTE = {
    "shrimp": (250, 152, 128),    # pink-orange krill
    "shrimp_tail": (255, 186, 160),
    "eye_pupil": (20, 18, 26),
}
PALETTE_PARTS = ["shrimp", "shrimp_tail", "eye_pupil"]

TINT_PARTS = ["shrimp", "shrimp_tail"]
TINTS = [
    ("BLUE KRILL", (120, 180, 255)),
    ("GREEN", (140, 225, 150)),
    ("PURPLE", (190, 150, 255)),
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

SHRIMP = 12
CLOUD = (0.62, 0.45, 0.38)  # half extents of the swarm, studs


def _shrimp(mb, centre, yaw, bone):
    """One shrimp: a curved body of three segments, a tail fan and an eye."""
    c, s = math.cos(yaw), math.sin(yaw)

    def place(x, y, z):
        return (centre[0] + x * c - y * s, centre[1] + x * s + y * c, centre[2] + z)

    w = {bone: 1.0}
    # Two segments and one eye bar a shrimp keep a dozen of them under 600 triangles.
    joints = [place(0, -0.13, 0.03), place(0, 0.02, 0.05), place(0, 0.13, -0.02)]
    geo.limb(mb, joints, (0.04, 0.042, 0.016), w, "shrimp", overlap=0.01, name="shrimp")
    fan = place(0, 0.155, -0.035)
    geo.box(mb, fan, ((c, s, 0.0), (0.0, 0.0, 1.0), (-s, c, 0.0)), (0.045, 0.012, 0.03), w, "shrimp_tail",
            name="tail")
    # One dark bar across the head reads as an eye from either side.
    geo.box(mb, place(0, -0.135, 0.06), ((c, s, 0.0), (-s, c, 0.0), (0.0, 0.0, 1.0)), (0.048, 0.014, 0.014), w,
            "eye_pupil", name="eye")


def build(mb):
    rng = random.Random(SEED)
    placed = []
    while len(placed) < SHRIMP:
        p = tuple(rng.uniform(-1.0, 1.0) * h for h in CLOUD)
        if sum((v / h) ** 2 for v, h in zip(p, CLOUD)) > 1.0:
            continue  # keep the cloud an ellipsoid
        if any(geo.length(geo.sub(p, q)) < 0.24 for q in placed):
            continue  # no shrimp inside another
        placed.append(p)
    for i, p in enumerate(placed):
        # A swarm swims one way, each shrimp a little off line.
        _shrimp(mb, p, math.radians(rng.uniform(-25.0, 25.0)), "SwarmA" if i % 2 else "SwarmB")


# ---------------------------------------------------------------- rig

# The game drifts the whole swarm by CFrame; two bones shimmer half the shrimp
# each against the other on near swarms.
BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -0.3, 0)),
    dict(name="SwarmA", head=(0, 0, 0), tail=(0, -0.3, 0.1), parent="Root"),
    dict(name="SwarmB", head=(0, 0, 0), tail=(0, -0.3, -0.1), parent="Root"),
]


def shimmer(deg):
    return {"SwarmA": (0, 0, deg), "SwarmB": (0, 0, -deg)}


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=3.6, height=1.0, target=(0, 0, 0), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=3.4, height=1.2, target=(0, 0, 0))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 30)}),
    ("SHIMMER A", {"Root": (0, 0, 30), **shimmer(10)}),
    ("SHIMMER B", {"Root": (0, 0, 30), **shimmer(-10)}),
    ("FROM ABOVE", {"Root": (-60, 0, 30)}),
]
DETAILS = [
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 0, 0), camera=dict(distance=3.4, height=0.3)),
    dict(label="3/4", pose={"Root": (-6, 0, 36)}, focus=(0, 0, 0), camera=dict(distance=3.0, height=0.6)),
    dict(label="ONE SHRIMP", pose={"Root": (0, 0, -70)}, focus=(0, 0, 0), camera=dict(distance=1.2, height=0.3)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0, 0), camera=dict(distance=13.5, height=0.3)),
]
HERO = dict(pose={"Root": (-6, 0, 36)}, focus=(0, 0, 0), camera=dict(distance=3.0, height=0.6), phone_px=(96, 48))
