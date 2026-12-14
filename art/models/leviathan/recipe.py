"""Leviathan: "The Armoured Wrath", a mythic boss for the Colossal and Unbound tiers, in the advanced stud style.

Designed from the Book of Job, chapter 41 (public domain), with no references downloaded and no artist's
picture copied: "his scales are his pride, shut up together as with a close seal"; "who can open the doors
of his face? his teeth are terrible round about"; "out of his mouth go burning lamps, and sparks of fire
leap out"; "out of his nostrils goeth smoke"; "his eyes are like the eyelids of the morning"; "he is a king
over all the children of pride". It's a colossal armoured sea dragon, built on studkit.shark's head, jaw,
mouth and face machinery (the shark rig's bone names) through f_mythic.Serpent, whose spine runs through
eight bones, so the long body bends in an S.

- Archetype: The Armoured Wrath (a wrathful king of pride). Proud, not sneaky: the chin held up, a heavy
  bony brow ridge in a V over glaring eyes, a crocodile's festooned jaw line set in a grim downturn, and
  crooked teeth that always show.
- Signature: a fortress of armour. Rows of keeled bronze shield plates run from the crown of its skull to
  its tail, shingled like a castle's roof, over a deep teal hide, and fire glows behind its teeth even with
  its mouth shut. Open, its whole throat is a furnace.
- Silhouette (pushed): bulky, a serpent as thick as a whale for its whole length, lying in a long S with
  the head proud and level; a long, flat, crocodilian head with raised eye bosses and a nostril knob that
  glows; many fins (a frill of fan fins behind the jaw, three pairs of ribbed flippers down the flanks);
  and a strong paddle tail, flattened and tall, finned above and below. Toned down: no horns (that's
  Jormungandr's, the slender, horned world serpent), no legs.
- Face: no whites; menacing is its job. Its eyes glow like dawn ("the eyelids of the morning"): amber
  round a red-orange iris and a black slit, under heavy lids slanting hard down to the snout.
- Colours: deep teal hide, darker on the back; bronze shields with verdigris walls; a pale bronze belly
  in transverse scutes like a crocodile's; ivory teeth; fire orange to white-hot in the throat.
- Surfaces (MATERIALS): the hide is wet; the shields are bronze-sheened plate (part metal), their walls
  dull verdigris; belly scutes, teeth and the bony brows are shell; fire and eyes glow (GLOW_PARTS).

Size (proposed): 800 studs long (drawn 8 units, built at 100 times). Boss class, macro studs K = 7.3 (brief).
Role: boss for the C and U tiers. Axes: faces -Y, +Z up, its left side is +X.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

from studkit import geo, paint  # noqa: E402
from studkit import weights as W  # noqa: E402
from studkit.shark import curve, curved_fin, fin_bone, lift, mirror, pose, sculpt, bend, station  # noqa: E402

import f_mythic as F  # noqa: E402

F.far_camera()  # the review camera must see past 1,000 studs

NAME = "leviathan"
OBJECT_NAME = "Leviathan"
CLASS = "boss"
TEXTURE_SIZE = 1024
PERSONALITY = ("The Armoured Wrath (a wrathful king of pride): chin up and proud, a heavy bony brow ridge in a V "
               "over eyes that glow like dawn, a crocodile's grim, crooked grin with fire behind the teeth")
SEED = 803
SCALE = 100.0  # drawn 8 units long, built 800 studs
K = 7.3  # macro studs (brief: about length / 110 for a 10,000-triangle boss)
TILE = (3.4 * K / 1.4) * 2  # retopo (2026-10-31): one shared tile 2 times as wide, not 2 variants, so plates are cut 2 times less often; studs keep their size
CUT = TILE * 1.25  # plates cut up to this: studs stretch at most 1.25 times

PALETTE = {
    "back": (26, 72, 78),          # deep teal hide, darker on the back
    "body": (34, 88, 94),
    "head": (38, 94, 98),
    "ledge": (24, 62, 68),
    "belly": (176, 132, 72),       # pale bronze belly scutes, in transverse rows
    "belly2": (156, 112, 58),
    "jaw": (168, 128, 74),
    "fin": (36, 96, 100),
    "fin_tip": (22, 62, 68),
    "scute": (186, 130, 58),       # the signature: bronze shields
    "scute_side": (70, 126, 112),  # their walls in verdigris
    "mouth": (128, 30, 14),        # the furnace: dark embers on the palate and the jaw's floor
    "tongue": (246, 120, 30),      # the throat's ridges burning orange
    "bag": (255, 226, 120),        # white-hot down the gullet
    "gum": (240, 104, 28),         # fire glowing between the teeth with the mouth shut
    "fire": (255, 150, 44),        # the nostrils
    "tooth": (240, 232, 208),
    "tooth_side": (198, 188, 164),
    "eye_white": (255, 186, 64),   # no whites: eyes that glow like dawn
    "eye_rim": (64, 34, 18),       # a dark socket round them
    "eye_iris": (232, 70, 22),
    "eye_ring": (255, 228, 130),
    "eye_pupil": (20, 8, 4),
    "eye_hi": (255, 250, 236),
    "brow": (150, 106, 52),        # a bony ridge, lighter than the hide
    "lid": (30, 78, 84),
    "lash": (12, 30, 34),
}
PALETTE_PARTS = ["mouth", "tongue", "bag", "gum", "fire", "tooth", "tooth_side", "eye_white", "eye_rim", "eye_iris",
                 "eye_ring", "eye_pupil", "eye_hi", "brow", "lid", "lash"]
TILED = ["back", "body", "head", "ledge", "belly", "belly2", "jaw", "fin", "fin_tip", "scute", "scute_side"]
STUD_TILES = dict(size=TILE, parts=TILED, variants=1, seed=SEED, ngons=True)
GLOW_PARTS = ["tongue", "bag", "gum", "fire", "eye_white", "eye_iris", "eye_ring"]  # the throat burns; the jaw's floor is embers
GLOW_STRENGTH = 0.55
MATERIALS = {
    "back": "wet", "body": "wet", "head": "wet", "ledge": "wet", "jaw": "wet", "fin": "wet", "fin_tip": "wet",
    "belly": "shell", "belly2": "shell", "scute": (0.35, 0.40), "scute_side": (0.15, 0.7),
    "tooth": "shell", "tooth_side": "shell", "brow": "shell", "lid": "wet",
    "eye_white": "gloss", "eye_iris": "gloss", "eye_ring": "gloss", "eye_pupil": "gloss", "eye_hi": "gloss",
}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_FIN_FIELD = dict(_FIELD, size=0.11)
_SMALL = dict(_FIELD, fill=(0.2, 0.6))
_SOLID = (0.70, 0.95)  # a dark hide: strong studs
_FAINT = (0.40, 0.65)
STAMPS = paint.scale_stamps({
    "back": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "body": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "head": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "ledge": dict(field=dict(_FIELD, chance=1.0), alpha=_SOLID),
    "belly": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "belly2": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "jaw": dict(field=dict(_SMALL, chance=1.0), alpha=_FAINT),
    "fin": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "fin_tip": dict(field=dict(_FIN_FIELD, chance=1.0), alpha=_SOLID),
    "scute": dict(field=dict(_FIELD, chance=0.85), alpha=(0.55, 0.85)),
    "scute_side": dict(field=dict(_SMALL, chance=0.6), alpha=_FAINT),
}, K)
SHADE = paint.scale_shade(K)

# ---------------------------------------------------------------- shape

# (y, half width, top, bottom), drawn: a long, flat crocodile's head, a neck as thick as the head, then a
# body as thick as a whale's for most of its length, flattening into a tall paddle tail.
_REAL = [
    station(-4.00, 0.15, 0.07, -0.06),   # the snout's broad, flat tip
    station(-3.90, 0.23, 0.12, -0.10),
    station(-3.78, 0.25, 0.12, -0.12),   # a pinch behind the nostril knob, like a crocodile's
    station(-3.60, 0.28, 0.14, -0.15),
    station(-3.40, 0.32, 0.17, -0.18),
    station(-3.20, 0.37, 0.20, -0.22),
    station(-3.00, 0.42, 0.24, -0.26),
    station(-2.85, 0.46, 0.29, -0.30),   # eye bosses
    station(-2.70, 0.48, 0.31, -0.33),   # mouth corner, far back
    station(-2.50, 0.46, 0.31, -0.34),
    station(-2.25, 0.44, 0.31, -0.34),   # a neck as thick as the head
    station(-1.95, 0.50, 0.38, -0.40),
    station(-1.55, 0.58, 0.47, -0.47),   # shoulders: as broad as a whale's
    station(-0.95, 0.63, 0.52, -0.51),
    station(-0.25, 0.64, 0.53, -0.52),
    station(0.45, 0.61, 0.51, -0.49),
    station(1.15, 0.54, 0.47, -0.44),
    station(1.80, 0.44, 0.41, -0.37),
    station(2.35, 0.31, 0.34, -0.29),    # the tail flattens: narrower, as tall
    station(2.85, 0.22, 0.32, -0.26),
    station(3.25, 0.15, 0.30, -0.23),
    station(3.55, 0.10, 0.27, -0.20),    # a tall, thin paddle
    station(3.80, 0.06, 0.22, -0.15),
    station(3.98, 0.03, 0.14, -0.08),
]
# The proud king's S: the head level and held high on a neck that rises off the shoulders, the body
# dipping, rising again, the paddle sweeping up.
RISE = curve([(-4.0, 0.06), (-2.6, 0.06), (-1.9, 0.10), (-0.7, -0.08), (0.9, 0.08), (2.4, -0.06), (4.0, 0.10)])
STATIONS = bend(sculpt(_REAL, [("top", -2.88, 0.22, 0.05),     # raised eye bosses and a heavy brow
                               ("top", -3.92, 0.10, 0.025),    # the nostril knob's rise
                               ("bottom", -2.95, 0.45, 0.05),  # a heavy jaw
                               ("top", -1.55, 0.7, 0.05)]),    # a hunch of armour over the shoulders
                RISE)
# The festooned crocodile's jaw line: up over the fourth tooth, down, then a grim drop to the corner.
MOUTH = lift([(-3.92, -0.03), (-3.78, -0.045), (-3.62, -0.02), (-3.40, -0.06), (-3.15, -0.07), (-2.95, -0.09),
              (-2.78, -0.13), (-2.70, -0.15), (-2.62, -0.16)], RISE)
CHAIN = ["Head", "Chest", "Spine1", "Spine2", "Spine3", "Spine4", "Spine5", "Spine6", "Tail", "Tail2"]
CHAIN_JOINTS = [-2.50, -1.70, -0.90, -0.10, 0.70, 1.50, 2.20, 2.85, 3.40]
SHARK = F.Serpent(STATIONS, MOUTH, corner=-2.70, eye=(-2.97, 0.135 + RISE(-2.97), 0.085),
                  joints=CHAIN_JOINTS[:6], tail_end=3.95, chain=CHAIN, chain_joints=CHAIN_JOINTS,
                  eye_turn=(-0.12, 0.20), brow_half=(0.15, 0.035, 0.045), brow_lift=-0.005, brow_tilt=-16.0,
                  brow_sink=0.03, brow_taper=0.8, lid_park=0.16, scale=SCALE, tile=CUT, arch=0.25, chin=0.92,
                  nose=0.5, front_round=0.35, pupil=0.16, pupil_aspect=0.42, gaze=(0.25, -0.15),
                  lid_rest=(0.32, 0.14), lid_tilt=(20.0, 6.0), gape=70, iris=0.62, eye_aspect=1.35,
                  eye_round=0.30, eye_slant=8.0, sparkle=1, eye_rim=0.22, iris_ring=0.45, rest_smile=(-0.3, -0.3),
                  palate_lip="gum", hinge=(0.25, 0.5, 0.5))
BODY = SHARK.body
HEAD_END = -2.55
GAPE = SHARK.gape


def part(kind, k, y, i, j):
    if kind == "cap":
        return "head" if i == 0 else "body"
    if kind == "bottom" or k >= 5:
        if y < -2.6:
            return "jaw"
        return "belly" if (i // 2) % 2 == 0 else "belly2"  # transverse belly scutes
    if k == 4:
        return "ledge"
    if kind == "top" or k <= 1:
        return "head" if y < HEAD_END else "back"
    return "head" if y < HEAD_END else "body"


def _side(y, z, inset=0.03):
    return (BODY.surface_x(y, z) - inset, y, z)


def _mid(y):
    return BODY.params_at(y)["zc"]


def _top(y, inset=0.03):
    return (0, y, BODY.top_z(y) - inset)


def _under(y, inset=0.03):
    return (0, y, BODY.bottom_z(y) + inset)


# ---------------------------------------------------------------- fins: many, ribbed like a dragon's

def _flipper(y0, y1, zf, tip, ribs, thick, bow=0.08, hollow=0.10, arc=(0.0, 0.0, -0.10)):
    root_le = _side(y0, _mid(y0) + zf * BODY.params_at(y0)["h"])
    root_te = _side(y1, _mid(y1) + zf * BODY.params_at(y1)["h"])
    return F.ribs(curved_fin(root_le, root_te, tip, n=7, bow=bow, hollow=hollow, tip_chord=0.06, thick=thick,
                             arc=arc), ribs, depth=0.32)


FIN1 = _flipper(-2.05, -1.40, -0.25, (1.95, -0.85, _mid(-1.6) - 0.36), 5, (0.09, 0.03))  # big front flippers, spread like wings
FIN2 = _flipper(-0.45, 0.00, -0.30, (1.40, 0.35, _mid(-0.2) - 0.38), 4, (0.07, 0.025))
FIN3 = _flipper(1.05, 1.40, -0.28, (1.05, 1.75, _mid(1.2) - 0.30), 3, (0.06, 0.02))
# A frill of fan fins behind the jaw: a dragon's, not horns.
FRILL = F.serrate(curved_fin(_side(-2.62, _mid(-2.62) + 0.10), _side(-2.40, _mid(-2.40) - 0.06),
                             (0.80, -2.18, _mid(-2.3) + 0.24), n=7, bow=0.10, hollow=0.18, tip_chord=0.05,
                             thick=(0.05, 0.02)), notches=((0.25, 0.40), (0.55, 0.70), (0.82, None)), depth=0.35)
# The paddle: tall fins above and below the flattened tail, ribbed.
PADDLE_UP = F.ribs(curved_fin(_top(2.25, 0.04), _top(3.95, 0.02), (0, 3.15, BODY.top_z(3.1) + 0.62), n=7, bow=0.10,
                              hollow=-0.30, tip_chord=0.40, thick=(0.06, 0.03)), 4, depth=0.18)
PADDLE_DOWN = F.ribs(curved_fin(_under(2.55, 0.04), _under(3.95, 0.02), (0, 3.30, BODY.bottom_z(3.25) - 0.50), n=7,
                                bow=0.10, hollow=-0.25, tip_chord=0.36, thick=(0.06, 0.03)), 3, depth=0.18)


def _fins(mb):
    t = SHARK.fin_tile
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        for k, fin in enumerate((FIN1, FIN2, FIN3), start=1):
            a, b = "Fin%s%d" % (L, k), "Fin%s%db" % (L, k)

            def w(p, sp, a=a, b=b):
                if sp < 0.12:
                    return SHARK.weights(p)
                r = W.ramp(sp, 0.45, 0.8)
                return W.mix(({a: 1.0}, 1.0 - r), ({b: 1.0}, r))

            geo.fin(mb, mirror(fin, s), w, hint=(0.3 * s, 0, 1), tip_s=0.72, name="fin%d" % k, tile=t, cut_edges=True)
        geo.fin(mb, mirror(FRILL, s), lambda p, sp: SHARK.weights(p), hint=(0.6 * s, 0, 0.4), tip_s=0.6,
                name="frill", tile=t, cut_edges=True)

    def lobe(p, sp):
        return SHARK.weights(p)

    geo.fin(mb, PADDLE_UP, lobe, hint=(1, 0, 0), tip_s=0.7, root_cap=False, name="paddle", tile=t, cut_edges=True)
    geo.fin(mb, PADDLE_DOWN, lobe, hint=(1, 0, 0), tip_s=0.7, root_cap=False, name="paddle", tile=t, cut_edges=True)


# ---------------------------------------------------------------- the fortress

# Rows of shields: (angle round the section from the top, first y, last y, length, width, keel, pitch).
ROWS = [
    (0.0, -2.66, 3.70, 0.26, 0.28, 0.07, 0.21),    # the crest: big keeled shields from the crown to the tail
    (40.0, -2.35, 2.90, 0.22, 0.22, 0.045, 0.20),  # flanking rows, staggered
    (72.0, -1.95, 1.75, 0.19, 0.18, 0.03, 0.20),   # down the flanks over the shoulders and body
]


def _scutes(mb):
    k = 0
    for theta, y0, y1, length, width, keel, pitch in ROWS:
        y = y0 + (0.5 * pitch if theta > 50 else 0.0) + (0.5 * pitch if 30 < theta < 50 else 0.0)
        while y <= y1:
            st = BODY.params_at(y)
            f = min(1.0, st["w"] / 0.50)  # smaller as the body narrows
            sides = (1,) if theta == 0 else (1, -1)
            for s in sides:
                p, n = F.ring_point(BODY, y, theta, side=s, inset=0.004)
                back = (0.0, 1.0, 0.0)
                L, Wd = length * (0.55 + 0.45 * f), width * (0.55 + 0.45 * f)
                pieces = max(1, math.ceil(L * SCALE / CUT - 1e-6))
                F.shield(mb, p, n, back, L, Wd, 0.045 * (0.6 + 0.4 * f), keel * (0.5 + 0.5 * f), SHARK.weights(p),
                         pieces=pieces)
                k += 1
            y += pitch
    return k


def _nostrils(mb):
    """'Out of his nostrils goeth smoke': a knob on the snout's tip with two glowing slits."""
    y = -3.86
    top = BODY.top_z(y)
    c = (0.0, y, top - 0.012)
    w = SHARK.jaw_mix({"Head": 1.0}, c)
    geo.box(mb, c, ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.12, 0.07, 0.035), w, "head", name="knob")
    for s in (1, -1):
        q = (0.055 * s, y - 0.012, top + 0.022)
        n = geo.norm((0.25 * s, -0.35, 1.0))
        geo.box(mb, q, (geo.norm((1, 0, -0.25 * s)), geo.norm((0, 1, 0.35)), n), (0.028, 0.040, 0.012), w, "fire",
                name="nostril")


def build(mb):
    # 'His teeth are terrible round about': crooked crocodile's teeth in both rows, showing at rest,
    # with fire glowing in the slot behind them.
    SHARK.build_head(mb, part, tongue="mouth", upper=(0.075, 0.105), lower=(0.07, 0.095), bite="grin",
                     upper_style=dict(crooked=10, fangs=4, fang_scale=1.55, rake=6),
                     lower_style=dict(crooked=8, fangs=2, fang_scale=1.5))
    SHARK.build_eyes(mb)
    _nostrils(mb)
    _fins(mb)
    _scutes(mb)
    SHARK.finish(mb)


# ---------------------------------------------------------------- rig

def _fin_bones():
    out = []
    for s in (1, -1):
        L = "L" if s > 0 else "R"
        for k, (fin, parent) in enumerate(((FIN1, "Chest"), (FIN2, "Spine2"), (FIN3, "Spine4")), start=1):
            f = mirror(fin, s)
            out.append(fin_bone("Fin%s%d" % (L, k), f, parent, (0.0, 0.5)))
            out.append(fin_bone("Fin%s%db" % (L, k), f, "Fin%s%d" % (L, k), (0.5, 1.0)))
    return out


BONES = SHARK.bones(_fin_bones())

# ---------------------------------------------------------------- sheets

at, cam = SHARK.at, SHARK.cam
ANGRY = SHARK.brows(14)


def swim(amp, phase=0.0):
    return SHARK.s_wave(amp, phase, axis=2)


def fins(deg):
    out = {}
    for k in (1, 2, 3):
        out["FinL%d" % k] = (0, deg, 0)
        out["FinR%d" % k] = (0, -deg, 0)
    return out


ROAR = pose(SHARK.chomp(95, 0.35), ANGRY, SHARK.wide())
CAMERA = dict(distance=20.0 * SCALE, height=1.5 * SCALE, target=at(0, 0, 0.0), lens=50, size=(800, 560), sun=3.6,
              ambient=1.0)
POSE_CAMERA = dict(distance=17.0 * SCALE, height=3.0 * SCALE, target=at(0, 0, 0.0))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 90)}),
    ("SERPENT SWIM", pose({"Root": (90, 0, 0)}, swim(16))),
    ("SWIM, NEXT BEAT", pose({"Root": (90, 0, 0)}, swim(16, 90))),
    ("REAR UP", pose({"Root": (0, 0, 90), "Chest": (-28, 0, 0), "Spine1": (-14, 0, 0), "Spine2": (10, 0, 0),
                      "Spine3": (12, 0, 0), "Head": (14, 0, 0)}, SHARK.chomp(80, 0.35))),
    ("ROAR", pose({"Root": (-12, 0, 32)}, ROAR, {"Chest": (-8, 0, 0)})),
    ("COIL", pose({"Root": (90, 0, 0)}, {n: (0, 0, -38) for n in CHAIN[2:]})),
    ("HUMPS", pose({"Root": (0, 0, 90)}, SHARK.s_wave(12, axis=0))),
    ("FINS FORWARD", pose({"Root": (-8, 0, 20)}, fins(-30))),
]
HERO = dict(pose=pose(swim(22, 160), {"Root": (-8, -6, 42), "Chest": (-16, 0, 14), "Head": (8, 0, -10)},
                      SHARK.chomp(34, 0.35), ANGRY),
            focus=at(0, -0.6, 0.3), camera=cam(11.0, 3.2), phone_px=(96, 48))
FOLLOW = dict(pose=pose({"Root": (0, 0, 180)}, swim(10)), focus=at(0, 0.0, 0.6), camera=cam(10.0, 3.6))
EXPRESSIONS = SHARK.expressions(focus=at(0, -3.15, 0.15 + RISE(-3.15)), camera=cam(2.6, 0.5),
                                base_pose={"Root": (-4, 0, 28)})
DETAILS = [
    dict(label="FACE", pose={"Root": (-4, 0, 18)}, focus=at(0, -3.25, 0.12 + RISE(-3.2)), camera=cam(2.9, 0.5)),
    dict(label="HEAD 3/4", pose={"Root": (-6, 0, 42)}, focus=at(0, -3.1, 0.1 + RISE(-3.1)), camera=cam(3.2, 0.7)),
    dict(label="FURNACE", pose=pose({"Root": (-8, 0, 0)}, ROAR), focus=at(0, -3.2, 0.0 + RISE(-3.2)),
         camera=cam(3.0, 0.4)),
    dict(label="SHIELDS", pose={"Root": (-20, 0, 60)}, focus=at(0, -1.2, 0.5 + RISE(-1.2)), camera=cam(3.4, 1.6)),
    dict(label="PADDLE TAIL", pose={"Root": (6, 0, 140)}, focus=at(0, 3.2, 0.1 + RISE(3.2)), camera=cam(3.6, 0.6)),
    dict(label="FROM ABOVE", pose=pose({"Root": (0, 0, 0)}, swim(12)), focus=at(0, 0.0, 0.0), camera=cam(0.2, 11.0)),
]

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'serpent',
 'vertebrae': 28,
 'flesh': 'ember',
 'palette': {'bone': (200, 168, 106), 'bone_dark': (142, 110, 66)}}
