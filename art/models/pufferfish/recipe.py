"""Pufferfish: a hazard that puffs up when chased and hurts sharks below L.

A stud-style pufferfish, built from what the fish looks like rather than a
photo: a round, boxy body with a blunt face, big eyes, a small pursed mouth,
little fins and a fan tail. It's an NPC (wiki/systems/food-chain.md).

Calm and puffed are poses of one mesh (creatures.md, "Pufferfish", option 1).
Roblox bones move but can't scale, so six puff bones sit around the centre:
up, down, left, right, front and back. The skin is weighted 75% to them by
direction (the rest stays on Body), and the spines 100%, so moving the puff
bones outward balloons the body and pushes the spines out further than the
skin: they lie nearly flush when calm and stand out when puffed. The tail
stays on its own bone, as a puffer's does when it inflates.

Size (proposed, 2026-10-31): 1.4 studs long calm, about 1.3 studs across when
puffed. Axes: it faces -Y, +Z is up, and its left side is +X. 1 unit = 1 stud.
"""
from studkit import body, geo
from studkit import weights as W

NAME = "pufferfish"
OBJECT_NAME = "Pufferfish"
CLASS = "npc"
TEXTURE_SIZE = 256
TRI_BUDGET = 700  # a hazard, a few per area, and its spines cost triangles
SEED = 31
EXPORTS = [dict(suffix="_rigid")]

PALETTE = {
    "back": (0, 200, 40),  # warning green over yellow
    "body": (255, 215, 0),
    "head": (255, 215, 0),
    "ledge": (0, 130, 30),
    "belly": (255, 240, 0),
    "fin": (255, 120, 0),
    "fin_tip": (255, 120, 0),
    "spine": (12, 12, 16),  # black spines: the warning
    "eye_white": (250, 248, 240),
    "eye_iris": (76, 150, 120),
    "eye_pupil": (20, 18, 26),
    "eye_hi": (246, 244, 236),
    "lip": (255, 120, 0),
    "mouth": (96, 54, 60),
}
PALETTE_PARTS = ["spine", "eye_white", "eye_iris", "eye_pupil", "eye_hi", "lip", "mouth"]

TINT_PARTS = ["back", "body", "head", "ledge", "fin", "fin_tip"]
TINTS = [
    ("BLUE", (110, 170, 255)),
    ("GREEN", (130, 220, 140)),
    ("PINK", (255, 150, 200)),
    ("PURPLE", (180, 140, 255)),
    ("GOLDEN PREY", (255, 210, 80), dict(metal=1.0, rough=0.18)),
]

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = {
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=(0.55, 0.85)),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=(0.55, 0.85)),
    "head": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.4), alpha=(0.30, 0.55)),
    "belly": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.5), alpha=(0.30, 0.55)),
}

# ---------------------------------------------------------------- weights

CENTRE = (0.0, -0.08, 0.02)
PUFF_AXES = {
    "PuffUp": (0.0, 0.0, 1.0), "PuffDown": (0.0, 0.0, -1.0),
    "PuffLeft": (1.0, 0.0, 0.0), "PuffRight": (-1.0, 0.0, 0.0),
    "PuffFront": (0.0, -1.0, 0.0), "PuffBack": (0.0, 1.0, 0.0),
}
SKIN = 0.75  # how much of the puff the skin follows; spines follow all of it
TAIL_Y = 0.30


def puff_weights(p, share=SKIN):
    """Weights by direction from the centre: at most three puff bones plus Body."""
    d = geo.norm(geo.sub(p, CENTRE))
    dots = {b: max(0.0, geo.dot(d, a)) for b, a in PUFF_AXES.items()}
    total = sum(dots.values()) or 1.0
    w = {b: share * v / total for b, v in dots.items() if v > 1e-4}
    if share < 1.0:
        w["Body"] = 1.0 - share
    return W.normalize(w)


def skin_weights(p, *_):
    if p[1] > TAIL_Y:
        return {"Tail": 1.0}
    return puff_weights(p)


# ---------------------------------------------------------------- body

STATIONS = [  # round and boxy, with a blunt face and a short tail stock
    dict(y=-0.58, w=0.20, h=0.20, zc=0.00),
    dict(y=-0.46, w=0.32, h=0.32, zc=0.01),
    dict(y=-0.20, w=0.38, h=0.36, zc=0.02),
    dict(y=0.12, w=0.34, h=0.32, zc=0.02),
    dict(y=0.36, w=0.18, h=0.17, zc=0.02),
    dict(y=0.50, w=0.08, h=0.08, zc=0.02),
]
BODY = body.Body(STATIONS, lambda st: body.round_profile(st["w"], st["h"], st["zc"]))
HEAD_END = -0.40

EYE_Y, EYE_Z, EYE_SIZE = -0.36, 0.13, 0.105
UP = (0.0, 0.0, 1.0)


def _body(mb):
    rings = [body.ring_from_half(body.round_profile(s["w"], s["h"], s["zc"]), s["y"]) for s in STATIONS]
    n_half = len(rings[0]) // 2

    def part(i, j, pts):
        if j == -1:
            return "head" if i == 0 else "body"
        kind, k = body.ring_edge(j, n_half)
        if kind == "bottom":
            return "belly"
        if kind == "top":
            return "back"
        p = body.ROUND_SEGMENT_PARTS[k]
        y = geo.centroid(pts)[1]
        if p == "body" and y < HEAD_END:
            p = "head"
        elif p == "body" and k <= 1:
            p = "back"
        return p

    geo.loft(mb, rings, skin_weights, part, name="body")


def _spines(mb):
    """Short spikes over the body, nearly flush when calm. Two rings of seven:
    three rings of nine came to 836 triangles, over the budget."""
    for y in (-0.24, 0.10):
        for z_frac in (0.65, -0.05, -0.70):
            p0 = BODY.params_at(y)
            z = p0["zc"] + z_frac * p0["h"]
            for s in (1, -1):
                p, n = BODY.surface_frame(y, z, side=s)
                base = geo.sub(p, geo.mul(n, 0.07))
                geo.limb(mb, [base, geo.add(p, geo.mul(n, 0.05))], (0.035, 0.008), puff_weights(p, 1.0),
                         "spine", name="spine")
        top = (0.0, y, BODY.top_z(y))
        geo.limb(mb, [geo.sub(top, (0, 0, 0.07)), geo.add(top, (0, 0, 0.05))], (0.035, 0.008),
                 puff_weights(top, 1.0), "spine", name="spine")


def eye_frame(side):
    p, n = BODY.surface_frame(EYE_Y, EYE_Z, side=side)
    out = geo.norm(geo.add(n, (0.0, -0.22, 0.10)))
    return geo.sub(p, geo.mul(out, 0.03)), out


def _face(mb):
    for s in (1, -1):
        base, out = eye_frame(s)
        geo.eye(mb, base, out, UP, EYE_SIZE, puff_weights(base), iris=0.70, pupil=0.46,
                base_depth=0.04, layer=0.006)
    mouth = (0.0, -0.585, -0.03)
    geo.box(mb, mouth, ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.05, 0.04, 0.02), puff_weights(mouth), "lip",
            name="lip")
    geo.box(mb, geo.add(mouth, (0, -0.02, 0)), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0.026, 0.016, 0.008),
            puff_weights(mouth), "mouth", name="mouth")


def _mirror(stations, side):
    return [dict(st, le=(st["le"][0] * side, st["le"][1], st["le"][2]),
                 te=(st["te"][0] * side, st["te"][1], st["te"][2])) for st in stations]


TAIL = [  # a rounded fan, rooted inside the tail stock
    dict(s=0.00, le=(0, 0.44, 0.09), te=(0, 0.44, -0.06), t=0.04),
    dict(s=1.00, le=(0, 0.80, 0.20), te=(0, 0.80, -0.17), t=0.03),
]
DORSAL = [
    dict(s=0.00, le=(0, 0.16, 0.26), te=(0, 0.33, 0.15), t=0.04),
    dict(s=1.00, le=(0, 0.26, 0.42), te=(0, 0.38, 0.31), t=0.03),
]
ANAL = [
    dict(s=0.00, le=(0, 0.16, -0.22), te=(0, 0.33, -0.11), t=0.04),
    dict(s=1.00, le=(0, 0.26, -0.38), te=(0, 0.38, -0.27), t=0.03),
]
PECTORAL = [  # small fluttering fans behind the eyes; left side, mirrored for the right
    dict(s=0.00, le=(0.30, -0.22, 0.06), te=(0.30, -0.12, -0.04), t=0.03),
    dict(s=1.00, le=(0.45, -0.17, 0.10), te=(0.43, -0.05, -0.08), t=0.02),
]


def _fins(mb):
    geo.fin(mb, TAIL, lambda p, s: {"Tail": 1.0}, hint=(1, 0, 0), tip_s=2.0, root_cap=True, name="tail")
    geo.fin(mb, DORSAL, lambda p, s: {"Tail": 1.0}, hint=(1, 0, 0), tip_s=2.0, name="dorsal")
    geo.fin(mb, ANAL, lambda p, s: {"Tail": 1.0}, hint=(1, 0, 0), tip_s=2.0, name="anal")
    for s in (1, -1):
        root = (0.30 * s, -0.17, 0.01)
        geo.fin(mb, _mirror(PECTORAL, s), lambda p, sp, r=root: puff_weights(r), hint=(0, 1, 0), tip_s=2.0,
                name="pectoral")


def build(mb):
    _body(mb)
    _spines(mb)
    _face(mb)
    _fins(mb)


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -0.3, 0)),
    dict(name="Body", head=CENTRE, tail=(0, -0.58, 0.02), parent="Root"),
    dict(name="Tail", head=(0, TAIL_Y, 0.02), tail=(0, 0.80, 0.02), parent="Root"),
] + [dict(name=b, head=CENTRE, tail=geo.add(CENTRE, geo.mul(a, 0.3)), parent="Body")
     for b, a in PUFF_AXES.items()]

PUFF = 0.38  # studs each puff bone moves out when puffed


def puffed(amount=PUFF):
    """Each puff bone moves straight out along its axis; front and back move less."""
    return {b: {"loc": geo.mul(a, amount * (0.5 if a[1] else 1.0))} for b, a in PUFF_AXES.items()}


# The puffed pose baked into a rigid mesh of its own (2026-11-13): pooled fish are rigid, so the game swaps a puffing
# pufferfish's calm mesh for this one (wiki/systems/fish-simulation.md, Puffing up). Same faces and colour map.
EXPORTS.append(dict(suffix="_puffed_rigid", pose=puffed()))


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=4.0, height=0.6, target=(0, -0.05, 0.02), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
POSE_CAMERA = dict(distance=3.6, height=0.8, target=(0, -0.05, 0.02))
POSE_TESTS = [
    ("CALM", {"Root": (0, 0, 35)}),
    ("HALF PUFFED", pose({"Root": (0, 0, 35)}, puffed(PUFF * 0.5))),
    ("PUFFED", pose({"Root": (0, 0, 35)}, puffed())),
    ("PUFFED, SIDE", pose({"Root": (0, 0, -90)}, puffed())),
]
DETAILS = [
    dict(label="CALM SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 0.05, 0.02), camera=dict(distance=3.6, height=0.2)),
    dict(label="CALM 3/4", pose={"Root": (-4, 0, 38)}, focus=(0, -0.1, 0.04), camera=dict(distance=3.0, height=0.3)),
    dict(label="CALM FRONT", pose={}, focus=(0, -0.3, 0.03), camera=dict(distance=2.6, height=0.2)),
    dict(label="PUFFED 3/4", pose=pose({"Root": (-4, 0, 38)}, puffed()), focus=(0, -0.1, 0.04),
         camera=dict(distance=3.4, height=0.3)),
    dict(label="PUFFED FRONT", pose=puffed(), focus=(0, -0.3, 0.03), camera=dict(distance=3.0, height=0.2)),
    dict(label="FACE", pose={"Root": (0, 0, 25)}, focus=(0, -0.45, 0.06), camera=dict(distance=1.5, height=0.2)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0.05, 0.02),
         camera=dict(distance=13.5, height=0.3)),
]
# Puffed is the state players must read at a glance, so it's the hero shot.
HERO = dict(pose=pose({"Root": (-6, 0, 36)}, puffed()), focus=(0, -0.1, 0.04),
            camera=dict(distance=3.4, height=0.35), phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'fish', 'vertebrae': 6, 'ribs': 0, 'skull_end': 0.34, 'sections': 3}
