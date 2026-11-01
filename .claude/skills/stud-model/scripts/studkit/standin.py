"""Stand-in avatars for the review renders: who rides the surfboard, sits in the cockpit or crews the deck.

People in the game are Roblox avatars, not stud models (wiki/systems/people.md), so a stand-in never ships.
Build them in a recipe's preview(mb): the pipeline renders them with the model, posed by its rig, but doesn't
export, bake or count them (toolkit.md, "preview"). They're blocky R6-proportioned figures, 5.2 studs tall
at scale 1 (legs 2, torso 2, head 1.2), in plain mannequin colours so nobody mistakes one for a design:

    from studkit import standin

    def preview(mb):
        standin.figure(mb, (0.0, -6.0, 2.1), pose="pilot", bone="Root")       # in the cockpit seat
        standin.figure(mb, (0.0, 0.0, 0.4), pose="paddle", yaw=0, bone="Board")  # lying on a surfboard

Axes as in every recipe: +Z up, a figure at yaw 0 faces -Y, and yaw turns it anticlockwise seen from above
(90 faces +X). `at` is a different point of the body for each kind of pose, so a figure lands on what holds it:

    feet   stand, wave, cheer, point, aim, surf: the ground under the feet
    seat   sit, drive, pilot: the seat's top under the hips
    belly  swim, swim-aim, paddle: the front of the chest, where it rests on a board or faces the seabed
    back   lie: the back of the chest, where it rests on a deck
    hips   float, tread: the middle of the hips

`limbs` overrides a preset's angles: dict(right_arm=(pitch, roll), left_arm=..., right_leg=..., left_leg=...,
head=(yaw, nod), body=(pitch, roll)). A limb's pitch swings it forward from hanging straight down (90 points it
ahead, 180 overhead) and its roll swings it out sideways (90 is straight out); a negative roll crosses inward.
The body's pitch leans it forward (90 is face-down, -90 on its back). The head's nod tips the chin down; a
negative nod lifts it, as a swimmer looks ahead.
"""
import math

from . import geo

PALETTE = {
    "standin": (150, 156, 166),       # plain blue-grey mannequin: clearly not a design
    "standin_head": (200, 204, 210),
    "standin_face": (44, 48, 58),
}

# (body, right arm, left arm, right leg, left leg, head, anchor): angles in degrees as in the docstring.
POSES = {
    "stand": ((0, 0), (0, 4), (0, 4), (0, 0), (0, 0), (0, 0), "feet"),
    "wave": ((0, 0), (0, 150), (0, 6), (0, 0), (0, 0), (10, 0), "feet"),
    "cheer": ((0, 0), (0, 155), (0, 155), (0, 6), (0, 6), (0, -10), "feet"),
    "point": ((0, 0), (90, 0), (0, 6), (0, 0), (0, 0), (0, 0), "feet"),
    "aim": ((0, 0), (90, -12), (90, -12), (12, 0), (-12, 0), (0, 0), "feet"),
    "surf": ((12, 0), (0, 70), (0, 70), (0, 22), (0, 22), (-35, 0), "feet"),
    "sit": ((0, 0), (25, 0), (25, 0), (90, 4), (90, 4), (0, 0), "seat"),
    "drive": ((-5, 0), (70, -10), (70, -10), (90, 6), (90, 6), (0, 0), "seat"),
    "pilot": ((-5, 0), (55, -6), (45, 4), (85, 6), (85, 6), (0, 0), "seat"),
    "swim": ((90, 0), (8, 8), (8, 8), (14, 4), (-14, 4), (0, -60), "belly"),
    "swim-aim": ((90, 0), (172, -8), (172, -8), (12, 4), (-12, 4), (0, -70), "belly"),
    "paddle": ((90, 0), (60, 6), (125, 6), (-6, 4), (-6, 4), (0, -55), "belly"),
    "lie": ((-90, 0), (0, 22), (0, 22), (0, 6), (0, 6), (0, 0), "back"),
    "float": ((0, 0), (20, 62), (20, 62), (16, 6), (-16, 6), (0, 0), "hips"),
    "tread": ((10, 0), (60, 40), (60, 40), (30, 8), (-25, 8), (0, -10), "hips"),
}

ANCHORS = {"seat": (0.0, 0.0, -0.5), "belly": (0.0, -0.5, 1.0), "back": (0.0, 0.5, 1.0), "hips": (0.0, 0.0, 0.0)}


def _rx(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return ((1.0, 0.0, 0.0), (0.0, c, -s), (0.0, s, c))


def _ry(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return ((c, 0.0, s), (0.0, 1.0, 0.0), (-s, 0.0, c))


def _rz(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return ((c, -s, 0.0), (s, c, 0.0), (0.0, 0.0, 1.0))


def _mul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def _apply(m, p):
    return tuple(sum(m[i][k] * p[k] for k in range(3)) for i in range(3))


def figure(mb, at, pose="stand", yaw=0.0, bone="Root", scale=1.0, limbs=None,
           part="standin", head_part="standin_head", face_part="standin_face", torso_part=None, legs_part=None):
    """Add one stand-in avatar to `mb`, riding `bone` (weight 1). Returns the world position of its head's
    centre, handy for aiming a camera. torso_part and legs_part give the shirt and trousers their own colours
    (PREVIEW_PALETTE), say for a deck crew in coloured jerseys."""
    p = dict(zip(("body", "right_arm", "left_arm", "right_leg", "left_leg", "head"), POSES[pose][:6]))
    anchor = POSES[pose][6]
    p.update(limbs or {})
    weights = {bone: 1.0}
    body = _mul(_rz(yaw), _mul(_ry(p["body"][1]), _rx(p["body"][0])))
    boxes = []  # (centre, axes, half sizes, part) in the hips frame, before the body's turn

    def limb(pivot, pitch, roll, side, half, part_name, hang=1.0):
        # hanging straight down from `pivot`; side +1 for the figure's right (-X), -1 for its left
        r = _mul(_ry(side * roll), _rx(-pitch))
        centre = geo.add(pivot, _apply(r, (0.0, 0.0, -hang)))
        boxes.append((centre, tuple(_apply(r, a) for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1))), half, part_name))

    torso = torso_part or part
    legs = legs_part or part
    boxes.append(((0.0, 0.0, 1.0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (1.0, 0.5, 1.0), torso))
    limb((-1.5, 0.0, 1.75), p["right_arm"][0], p["right_arm"][1], 1, (0.5, 0.5, 1.0), part, hang=0.75)
    limb((1.5, 0.0, 1.75), p["left_arm"][0], p["left_arm"][1], -1, (0.5, 0.5, 1.0), part, hang=0.75)
    limb((-0.5, 0.0, 0.0), p["right_leg"][0], p["right_leg"][1], 1, (0.5, 0.5, 1.0), legs)
    limb((0.5, 0.0, 0.0), p["left_leg"][0], p["left_leg"][1], -1, (0.5, 0.5, 1.0), legs)
    head = _mul(_rz(p["head"][0]), _rx(p["head"][1]))
    neck = (0.0, 0.0, 2.0)
    head_centre = geo.add(neck, _apply(head, (0.0, 0.0, 0.6)))
    head_axes = tuple(_apply(head, a) for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    boxes.append((head_centre, head_axes, (0.6, 0.6, 0.6), head_part))
    for x in (-0.22, 0.22):  # two eyes on the face, so the facing reads
        eye = geo.add(head_centre, _apply(head, (x, -0.6, 0.08)))
        boxes.append((eye, head_axes, (0.07, 0.03, 0.1), face_part))

    placed = [(_apply(body, c), tuple(_apply(body, a) for a in axes), half, part_name)
              for c, axes, half, part_name in boxes]
    if anchor == "feet":
        lowest = min(c[2] - sum(abs(axes[k][2]) * half[k] for k in range(3)) for c, axes, half, _ in placed)
        offset = (0.0, 0.0, lowest)
    else:
        offset = _apply(body, ANCHORS[anchor])
    for c, axes, half, part_name in placed:
        centre = geo.add(at, geo.mul(geo.sub(c, offset), scale))
        geo.box(mb, centre, axes, tuple(h * scale for h in half), weights, part_name, name="standin")
    return geo.add(at, geo.mul(geo.sub(_apply(body, head_centre), offset), scale))
