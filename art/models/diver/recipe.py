"""Diver: "The Curious Tourist", a scuba kit for one avatar. M sharks eat the diver.

People are Roblox avatars (wiki/systems/people.md), so this is the gear, worn by a stand-in in the swim pose
(preview), never exported. It's a set of accessories sharing one colour map (EXPORTS): the tank (with its
jacket, valve, hose and harness), the mask (with its snorkel and mouthpiece; the lens is the glass mesh), one
fin that goes on both feet, and the camera rig. Built from what rental scuba gear is, not from any photo or
brand:

- **One idea:** a holiday diver who came to see sharks and can't stop taking pictures of them.
- **Signature:** a chunky underwater camera on a tray with two handles, held out in front, its big round
  lens port and a strobe on an arm whose flash glows (GLOW_PARTS; the game pulses it when a photo is taken).
- **The read** (v2, 2026-10-31): the iconic scuba diver seen from the side and above, the way a shark sees
  people: swimming level, a fat yellow tank on a cobalt jacket, a big goggle-box mask that sticks out of the
  face in profile, long lime fins trailing in a flutter kick, and the camera held out under the chin. v1's
  hero looked at the head end from close up, so the swimmer foreshortened into a pile of grey boxes.
- **Shape:** round and chunky like a toy: a fat tank, a deep retro mask whose oval glass shows the avatar's
  face (GLASS_PARTS), a J snorkel, wide 2.5-stud fins with dark rails, a jacket (BCD) round the torso.
- **Colours:** rental-shop bright: safety yellow tank, lime fins, cobalt rubber and jacket, a coral-orange
  camera housing (the accent, on the signature), chrome fittings, black webbing.
- **Surfaces** (MATERIALS): gloss paint on the tank (with cartoon glints on its top facets), chrome valve,
  first stage, mask band and fittings, rubber skirt, hose, mouthpiece and fins, nylon fabric on the jacket and
  webbing, a painted housing, black anodised aluminium tray, dark glass on the lens port and screen, a matte
  diffuser.
- **Personality** (PERSONALITY): wide-eyed wonder: the round mask is a big surprised eye, the camera is
  always up, everything is bright and round, nothing is sharp.

Rig: the gear rides bones named after the R6 body parts it's worn on (Torso, Head, RightArm, LeftArm,
RightLeg, LeftLeg), placed on the stand-in's joints, so a pose kicks the fins with the legs. The camera rides
LeftArm, the hand that holds it. The stand-in rides Standin* bones, children of those, never weighted
in the exports, so a pose can send the diver away and leave the kit as worn (AWAY), or spread the pieces out
(LAID_OUT).

The kit is built where it sits on the swimming stand-in (face down, head toward -Y), so each accessory's
attachment needs setting once in Studio. Size: gear for a 5.2-stud R6 avatar; the camera rig is 3.4 studs
wide, the fins 2.5 long, the kit 8.9 studs from lens port to fin tips. CLASS prop: 1,500 triangles (model and
glass) and a 256² map. Axes: the diver swims toward -Y, +Z is up, its left is +X. 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import b_surface as kit  # noqa: E402

from studkit import geo  # noqa: E402

NAME = "diver"
OBJECT_NAME = "DiverKit"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 37

PERSONALITY = ("The Curious Tourist: wide-eyed wonder in rental-shop colours, a big round mask like a surprised "
               "eye, a fat yellow tank, lime fins, and a chunky camera always held up to snap the sharks")

PALETTE = {
    "tank": (250, 200, 36),          # safety yellow, glossy
    "tank_gloss": (250, 200, 36),    # the top facets, where the glint shows
    "tank_flat": (250, 200, 36),     # the shoulders and the facet against the back: flat colour
    "tank_boot": (36, 40, 48),
    "bcd": (34, 82, 168),            # the jacket: cobalt nylon
    "bcd_trim": (24, 54, 116),
    "strap": (34, 36, 42),           # black webbing
    "buckle": (196, 204, 212),
    "valve": (200, 208, 216),        # chrome
    "purge": (200, 208, 216),
    "knob": (36, 40, 48),
    "hose": (32, 34, 40),
    "regulator": (40, 44, 52),
    "mask_skirt": (46, 106, 206),    # cobalt silicone, brighter than the jacket so it reads on the face
    "mask_strap": (40, 92, 176),
    "mask_band": (206, 212, 220),
    "lens": (196, 230, 250),         # glass, see GLASS_PARTS
    "glint": (252, 252, 255),
    "snorkel": (40, 92, 176),
    "snorkel_top": (156, 214, 56),
    "fin_blade": (156, 214, 56),     # lime: the blade's top carries the studs
    "fin_under": (150, 206, 54),     # the blade's underside, flat colour (it took half the map)
    "fin_rail": (70, 142, 40),
    "fin_pocket": (40, 44, 52),
    "fin_blade_l": (156, 214, 56),   # the same fin on the left foot, its own parts so the fin export drops it
    "fin_under_l": (150, 206, 54),
    "fin_rail_l": (70, 142, 40),
    "fin_pocket_l": (40, 44, 52),
    "housing": (242, 112, 62),       # coral-orange camera housing: the accent
    "port_body": (236, 106, 58),
    "trim": (206, 212, 220),
    "port_glass": (36, 58, 84),      # the lens port's dark glass
    "screen": (30, 44, 60),
    "tray": (46, 50, 58),            # black anodised aluminium
    "grip": (30, 32, 38),
    "strobe_arm": (46, 50, 58),
    "strobe": (52, 56, 64),
    "flash": (250, 248, 236),        # the strobe's diffuser; it glows
}
PALETTE_PARTS = ["tank_flat", "port_body", "tank_boot", "bcd", "bcd_trim", "strap", "buckle", "valve", "purge",
                 "knob", "hose", "regulator", "mask_skirt", "mask_strap", "mask_band", "lens", "glint", "snorkel",
                 "snorkel_top", "fin_under", "fin_rail", "fin_pocket", "fin_under_l", "fin_rail_l", "fin_pocket_l",
                 "trim", "tray", "grip",
                 "strobe_arm", "strobe", "flash"]
GLASS_PARTS = {"lens": dict(rgb=(200, 232, 250), opacity=0.22)}
GLOW_PARTS = ["flash"]
GLOW_STRENGTH = 0.5

MATERIALS = {
    "tank": "gloss", "tank_gloss": "gloss", "tank_flat": "gloss", "tank_boot": "rubber", "bcd": "fabric",
    "bcd_trim": "fabric", "strap": "fabric", "buckle": "chrome",
    "valve": "chrome", "purge": "chrome", "knob": "rubber", "hose": "rubber", "regulator": "plastic",
    "mask_skirt": "rubber", "mask_strap": "rubber", "mask_band": "chrome", "lens": "glass", "glint": "gloss",
    "snorkel": "plastic", "snorkel_top": "plastic",
    "fin_blade": "rubber", "fin_under": "rubber", "fin_rail": "rubber", "fin_pocket": "rubber",
    "fin_blade_l": "rubber", "fin_under_l": "rubber", "fin_rail_l": "rubber", "fin_pocket_l": "rubber",
    "housing": "paint", "port_body": "paint", "trim": "chrome", "port_glass": "glass", "screen": "glass",
    "tray": (0.7, 0.45), "grip": "rubber", "strobe_arm": (0.7, 0.45), "strobe": "plastic", "flash": "matte",
}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
_GLINT = dict(angle=55, width=0.2, thin=0.07, gap=0.08, at=0.3, alpha=0.6, facing=-1.0)
STAMPS = {
    "tank": dict(field=dict(_FIELD, fill=(0.4, 0.9), chance=0.8), alpha=(0.5, 0.8),
                 chance=0.4, kinds=dict(x=1)),
    "tank_gloss": dict(glint=_GLINT),
    "fin_blade": dict(field=dict(_FIELD, fill=(0.4, 0.9), chance=0.7), alpha=(0.5, 0.8)),
    "fin_blade_l": dict(field=dict(_FIELD, fill=(0.4, 0.9), chance=0.7), alpha=(0.5, 0.8)),
    "housing": dict(field=dict(_FIELD, fill=(0.5, 1.0), chance=0.7), alpha=(0.5, 0.8),
                    chance=0.5, kinds=dict(x=1, inlet=1)),
    "port_glass": dict(glint=dict(_GLINT, angle=45, at=0.22)),
    "screen": dict(glint=dict(_GLINT, angle=40, at=0.2)),
}

# ---------------------------------------------------------------- the stand-in's frames

# Face down, swimming level: the head lifted to look ahead (v1's -60 left the face looking at the seabed).
# The left hand holds the camera rig out under the chin; the right arm sweeps back and down mid-stroke, so
# seen from the right (the hero) no arm hides the mask, the jacket or the camera.
AT = (0.0, 0.0, -0.5)   # the chest's front, face down: the torso's centre sits at the origin
POSE = dict(pose="swim", yaw=0.0, limbs=dict(right_arm=(35, 14), left_arm=(150, -6), head=(0, -66)))
F = kit.figure_frames(AT, **POSE)
TORSO, HEAD, RARM, LARM, RLEG, LLEG = (F[k] for k in ("torso", "head", "right_arm", "left_arm", "right_leg",
                                                      "left_leg"))
W_TORSO, W_HEAD, W_ARM = {"Torso": 1.0}, {"Head": 1.0}, {"LeftArm": 1.0}


def T(x, y, z):
    return kit.limb_point(TORSO, (x, y, z))


def H(x, y, z):
    return kit.limb_point(HEAD, (x, y, z))


def _box(mb, frame, c, half, weights, part):
    """A box in a body part's own frame (c and half along its u, v and w)."""
    kit.cut_box(mb, kit.limb_point(frame, c), (frame["u"], frame["v"], frame["w"]), half, weights, part)


# ---------------------------------------------------------------- tank, jacket, valve, hose and harness

# The tank sits low on the back, so its valve clears the back of the lifted head (0.1 studs at rest).
TANK_W0, TANK_W1, TANK_V = -0.70, 1.28, 0.94   # along the torso, and how far behind the spine its axis runs
TANK_PROFILE = [(0.00, 0.32), (0.03, 0.47), (0.13, 0.47), (0.135, 0.46), (0.80, 0.46), (0.88, 0.41),
                (0.94, 0.28), (0.975, 0.14), (1.00, 0.14)]
VALVE_C = T(0.0, TANK_V, TANK_W1 + 0.12)


def _tank(mb):
    a, b = T(0.0, TANK_V, TANK_W0), T(0.0, TANK_V, TANK_W1)

    def part(i, j):
        if i <= 2:
            return "tank_boot"
        if i >= 7:
            return "valve"
        if i == 3 and j in (0, 1):
            return "tank_gloss"   # the facets facing up and up-left, where the light catches
        return "tank" if (i == 3 and j != 5) else "tank_flat"

    kit.lathe(mb, a, b, TANK_PROFILE, W_TORSO, part, n=8, name="tank")
    for t in (0.34, 0.62):  # cam bands holding the tank to the jacket
        c0 = T(0.0, TANK_V, TANK_W0 + (TANK_W1 - TANK_W0) * t)
        c1 = T(0.0, TANK_V, TANK_W0 + (TANK_W1 - TANK_W0) * t + 0.13)
        kit.lathe(mb, c0, c1, [(0.0, 0.475), (1.0, 0.475)], W_TORSO, lambda i, j: "strap", n=8,
                  caps=(False, False), name="band")
    # The valve, its knob (on the left) and the first stage (on the right), where the hose starts.
    kit.lathe(mb, T(0.0, TANK_V, TANK_W1 - 0.03), T(0.0, TANK_V, TANK_W1 + 0.30), [(0.0, 0.12), (1.0, 0.12)],
              W_TORSO, lambda i, j: "valve", n=6, name="valve")
    kit.lathe(mb, geo.add(VALVE_C, (0.10, 0.0, 0.0)), geo.add(VALVE_C, (0.22, 0.0, 0.0)),
              [(0.0, 0.16), (1.0, 0.16)], W_TORSO, lambda i, j: "knob", n=8, name="knob")
    kit.lathe(mb, geo.add(VALVE_C, (-0.08, 0.0, 0.0)), geo.add(VALVE_C, (-0.36, 0.0, 0.0)),
              [(0.0, 0.13), (0.7, 0.16), (1.0, 0.16)], W_TORSO, lambda i, j: "valve", n=8, name="stage")
    # The hose: out of the first stage, round the right side of the head to the mouthpiece, blending from
    # the torso onto the head.
    pts = [geo.add(VALVE_C, (-0.36, 0.0, 0.0)), T(-0.72, 0.98, 1.72), T(-1.0, 0.74, 2.0), T(-1.08, 0.24, 2.32),
           T(-0.92, -0.16, 2.6), H(-0.5, -0.66, 0.1), H(-0.2, -0.8, 0.12)]
    n = len(pts)
    kit.tube(mb, pts, 0.06, lambda p, i: ({"Torso": 1.0} if i < n - 3 else
                                           {"Torso": 0.5, "Head": 0.5} if i == n - 3 else W_HEAD),
             "hose", m=4, name="hose")


def _jacket(mb):
    """The buoyancy jacket (BCD): a cobalt vest round the torso under the tank, black webbing over it."""
    kit.cut_box(mb, T(0.0, 0.0, 0.98), (TORSO["u"], TORSO["v"], TORSO["w"]), (1.05, 0.56, 0.66), W_TORSO, "bcd",
                faces=("+u", "-u", "+v", "-v"))   # a shell, open at the neck and the waist
    for sx in (-0.62, 0.62):  # the shoulder pads, from the vest's top over each shoulder
        _box(mb, TORSO, (sx, 0.0, 1.8), (0.3, 0.58, 0.2), W_TORSO, "bcd_trim")
    for sx in (-0.62, 0.62):
        _box(mb, TORSO, (sx, -0.58, 1.3), (0.15, 0.02, 0.62), W_TORSO, "strap")    # down the chest
    _box(mb, TORSO, (0.0, -0.6, 0.48), (1.07, 0.02, 0.12), W_TORSO, "strap")       # waist belt, all round
    _box(mb, TORSO, (0.0, 0.6, 0.48), (1.07, 0.02, 0.12), W_TORSO, "strap")
    for sx in (-1.07, 1.07):
        _box(mb, TORSO, (sx, 0.0, 0.48), (0.02, 0.6, 0.12), W_TORSO, "strap")
    _box(mb, TORSO, (0.0, -0.63, 0.48), (0.2, 0.02, 0.11), W_TORSO, "buckle")


# ---------------------------------------------------------------- mask, snorkel and mouthpiece

LENS_W = 0.70           # height of the lens's centre up the head, just over the eyes (0.68)
LENS_R = (0.45, 0.32)   # the oval glass: wide, round, retro
MASK_OUT = -0.9         # how far the glass stands in front of the face (the face is at -0.6): a goggle box


def _oval(v, scale_r, w=LENS_W):
    """An oval ring round the lens's axis, `v` along the head's back axis (negative is in front of the face)."""
    return kit.ring(H(0.0, v, w), HEAD["u"], HEAD["w"], scale_r[0], scale_r[1], n=12)


def _annulus(mb, outer, inner, weights, part, outward):
    for k in range(len(outer)):
        q = [outer[k], outer[(k + 1) % len(outer)], inner[(k + 1) % len(inner)], inner[k]]
        mb.face([mb.vert(p, weights) for p in q], part, outward=outward, prism="mask")


def _mask(mb):
    out = geo.mul(HEAD["v"], -1.0)
    m = MASK_OUT
    # The skirt: soft cobalt rubber from the face out to the glass, deep enough to read in profile.
    geo.loft(mb, [_oval(-0.56, (0.52, 0.39)), _oval(m + 0.04, (0.49, 0.36)), _oval(m + 0.01, (0.48, 0.35))],
             lambda p, i: W_HEAD, lambda i, j, q: "mask_skirt", caps=(False, False), name="skirt")
    # The chrome band clamping the glass in, and the glass itself.
    geo.loft(mb, [_oval(m + 0.02, (0.50, 0.37)), _oval(m - 0.015, (0.50, 0.37))], lambda p, i: W_HEAD,
             lambda i, j, q: "mask_band", caps=(False, False), name="band")
    _annulus(mb, _oval(m - 0.015, (0.50, 0.37)), _oval(m - 0.015, (0.43, 0.30)), W_HEAD, "mask_band", out)
    lens = _oval(m, LENS_R)
    mb.face([mb.vert(p, W_HEAD) for p in lens], "lens", outward=out, prism="lens")
    # Two cartoon glints on the glass, top left as you look at it, kept off the eyes.
    for du, dw, width in ((-0.27, 0.84, 0.065), (-0.17, 0.90, 0.03)):
        pts = [H(du - 0.07, m - 0.008, dw - 0.05), H(du, m - 0.008, dw), H(du + 0.06, m - 0.008, dw + 0.05)]
        kit.streak(mb, pts, width, W_HEAD, "glint", out)
    # The strap round the head.
    for sx in (-0.615, 0.615):
        _box(mb, HEAD, (sx, 0.0, LENS_W), (0.02, 0.6, 0.09), W_HEAD, "mask_strap")
    _box(mb, HEAD, (0.0, 0.615, LENS_W), (0.635, 0.02, 0.09), W_HEAD, "mask_strap")
    # The snorkel up the left side of the head, its bright splash guard above the head.
    pts = [H(0.50, -0.62, 0.16), H(0.66, -0.48, 0.28), H(0.70, -0.25, 0.55), H(0.71, -0.06, 0.95),
           H(0.70, 0.04, 1.38)]
    kit.tube(mb, pts, 0.065, W_HEAD, "snorkel", m=6, name="snorkel")
    kit.lathe(mb, H(0.70, 0.04, 1.34), H(0.69, 0.09, 1.66), [(0.0, 0.10), (1.0, 0.11)], W_HEAD,
              lambda i, j: "snorkel_top", n=6, name="snorkel_top")
    # The regulator's second stage in the mouth, under the mask: a black puck, a chrome purge button, the
    # exhaust tee.
    kit.lathe(mb, H(0.0, -0.58, 0.13), H(0.0, -0.86, 0.13), [(0.0, 0.15), (1.0, 0.15)], W_HEAD,
              lambda i, j: "regulator", n=8, name="reg")
    kit.lathe(mb, H(0.0, -0.86, 0.13), H(0.0, -0.90, 0.13), [(0.0, 0.085), (1.0, 0.085)], W_HEAD,
              lambda i, j: "purge", n=8, name="purge")
    _box(mb, HEAD, (0.0, -0.76, -0.02), (0.22, 0.06, 0.04), W_HEAD, "regulator")


# ---------------------------------------------------------------- fins

FIN_LEN = 2.5


def _fin(mb, leg, bone, sfx):
    w = {bone: 1.0}
    u = leg["u"]
    d = kit.limb_dir(leg, (0.0, -0.10, -1.0))          # down the leg, a touch toward the shin
    n = geo.norm(geo.cross(u, d))
    _box(mb, leg, (0.0, 0.0, -1.76), (0.57, 0.57, 0.30), w, "fin_pocket" + sfx)
    root = kit.limb_point(leg, (0.0, -0.05, -2.0))
    rings = []
    for s, hw, ht in ((0.0, 0.50, 0.07), (0.40, 0.62, 0.05), (0.86, 0.74, 0.04), (1.0, 0.64, 0.035)):
        c = geo.add(root, geo.mul(d, s * FIN_LEN))
        rings.append([geo.add(c, geo.add(geo.mul(u, x * hw), geo.mul(n, y * ht)))
                      for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))])

    def part(i, j, q):
        if j == -1:
            return "fin_rail" + sfx
        # the top (the sole's side, facing up as the diver swims) carries the studs
        return {0: "fin_blade", 2: "fin_under"}.get(j, "fin_rail") + sfx

    geo.loft(mb, rings, lambda p, i: w, part, caps=(False, True), name="blade")
    for x in (1, -1):  # the rails along both edges
        pts = [geo.add(geo.add(root, geo.mul(d, s * FIN_LEN)), geo.mul(u, x * hw)) for s, hw in
               ((0.0, 0.50), (0.40, 0.62), (0.84, 0.73))]
        kit.tube(mb, pts, 0.08, w, "fin_rail" + sfx, m=4, name="rail")


# ---------------------------------------------------------------- the camera rig

LH = kit.limb_point(LARM, (0, 0, -1.6))      # the left hand, on the left handle
RH = (-LH[0], LH[1], LH[2])                  # the right handle, free, the rig symmetric about the face
CAM_Y = RH[1] - 0.06
TRAY_Z = RH[2] - 0.64
CAM_HALF = (0.76, 0.5, 0.52)
CAM_C = (0.0, CAM_Y - 0.26, TRAY_Z + 0.07 + CAM_HALF[2])
STROBE_C = (-1.3, CAM_Y - 0.62, RH[2] + 0.95)
STROBE_D = geo.norm((-0.6, -1.0, 0.0))       # it faces ahead and out, as strobes do (no backscatter)


def _camera(mb):
    w = W_ARM
    for x in (RH[0], LH[0]):  # the handles, through each hand, and the tray between them
        kit.lathe(mb, (x, CAM_Y, TRAY_Z), (x, CAM_Y, RH[2] + 0.62), [(0.0, 0.12), (1.0, 0.12)], w,
                  lambda i, j: "grip", n=6, name="grip")
    kit.cut_box(mb, (0.0, CAM_Y, TRAY_Z), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (abs(RH[0]) + 0.16, 0.17, 0.07), w,
                "tray")
    kit.cut_box(mb, (0.0, CAM_Y - 0.2, TRAY_Z), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.5, 0.3, 0.06), w, "tray")
    # The housing: a chunky coral box with a shutter button and a screen on the back.
    kit.cut_box(mb, CAM_C, ((1, 0, 0), (0, 1, 0), (0, 0, 1)), CAM_HALF, w, "housing",
                faces=("+u", "-u", "+v", "-v", "+w"))
    kit.lathe(mb, geo.add(CAM_C, (0.42, 0.14, CAM_HALF[2] - 0.02)), geo.add(CAM_C, (0.42, 0.14, CAM_HALF[2] + 0.11)),
              [(0.0, 0.09), (1.0, 0.09)], w, lambda i, j: "trim", n=6, name="button")
    kit.cut_box(mb, geo.add(CAM_C, (0.0, CAM_HALF[1] - 0.005, 0.05)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
                (0.54, 0.012, 0.35), w, "screen", faces=("+v",))
    # The lens port: a big round eye on the front, chrome ring, dark glass.
    a = geo.add(CAM_C, (0.0, -CAM_HALF[1], 0.0))
    kit.lathe(mb, a, geo.add(a, (0.0, -0.46, 0.0)), [(0.0, 0.46), (0.62, 0.46), (0.66, 0.51), (0.86, 0.51),
                                                      (0.90, 0.43), (1.0, 0.42)], w,
              lambda i, j: "port_glass" if j == -1 else ("trim" if i in (2, 3) else "port_body"), n=12,
              caps=(False, True), name="port")
    # The strobe on a jointed arm from the right handle, up and out to the side, its flash pointing ahead.
    top = (RH[0], CAM_Y, RH[2] + 0.62)
    elbow = (RH[0] - 0.1, CAM_Y - 0.25, RH[2] + 0.95)
    kit.tube(mb, [top, elbow, geo.add(STROBE_C, geo.mul(STROBE_D, -0.32))], 0.07, w, "strobe_arm", m=4, name="arm")
    kit.cut_box(mb, elbow, ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.1, 0.1, 0.1), w, "trim")
    kit.lathe(mb, geo.add(STROBE_C, geo.mul(STROBE_D, -0.36)), geo.add(STROBE_C, geo.mul(STROBE_D, 0.06)),
              [(0.0, 0.24), (0.8, 0.30), (1.0, 0.30)], w,
              lambda i, j: "flash" if (j == -1 and i > 0) else "strobe", n=8, name="strobe")


def build(mb):
    _tank(mb)
    _jacket(mb)
    _mask(mb)
    _fin(mb, RLEG, "RightLeg", "")
    _fin(mb, LLEG, "LeftLeg", "_l")
    _camera(mb)


STANDIN_BONES = {k: "Standin" + v for k, v in kit.R6_BONES.items()}


def preview(mb):
    kit.figure(mb, AT, bones=STANDIN_BONES, **POSE)


# Every sheet shows the stand-in diver (the read is a whole diver); the details' gear close-ups send it away
# with AWAY, panel by panel, so the gear that ships shows on its own.
PREVIEW_VIEWS = ["poses", "details", "hero", "readability"]

# ---------------------------------------------------------------- exports: one accessory per file

TANK_PARTS = ["tank", "tank_gloss", "tank_flat", "tank_boot", "bcd", "bcd_trim", "strap", "buckle", "valve", "knob",
              "hose"]
MASK_PARTS = ["mask_skirt", "mask_strap", "mask_band", "glint", "snorkel", "snorkel_top", "regulator", "purge"]
FIN_PARTS = ["fin_blade", "fin_under", "fin_rail", "fin_pocket"]
CAMERA_PARTS = ["housing", "port_body", "trim", "port_glass", "screen", "tray", "grip", "strobe_arm", "strobe",
                "flash"]


def _only(parts):
    return sorted(set(PALETTE) - set(parts))


# Each accessory is its own bone-free mesh, cut from the kit by part (so no part is shared between two of them);
# the mask's lens is in diver_glass.fbx.
EXPORTS = [
    dict(suffix="_tank", drop_parts=_only(TANK_PARTS)),
    dict(suffix="_mask", drop_parts=_only(MASK_PARTS)),
    dict(suffix="_fin", drop_parts=_only(FIN_PARTS)),
    dict(suffix="_camera", drop_parts=_only(CAMERA_PARTS)),
]

# ---------------------------------------------------------------- rig

BONES = [dict(name="Root", head=(0, 0, 0), tail=(0, -1.0, 0))] + kit.figure_bones(F)
BONES += [dict(name=STANDIN_BONES[k], head=b["head"], tail=b["tail"], parent=b["name"])
          for k, b in zip(("torso", "head", "right_arm", "left_arm", "right_leg", "left_leg"), BONES[1:])]

AWAY = {b: {"loc": (0.0, 0.0, -80.0)} for b in STANDIN_BONES.values()}  # the diver out of shot, the kit as worn

# The kit laid out: the diver away and each piece moved clear of the others, the mask and the camera turned
# to face a camera on the diver's right (Root turned 90°, as in the hero). Moves are in the kit's frame.
_LAY = {"Head": ((-64, 0, -90), (0.0, -1.5, 0.9)), "LeftArm": ((0, 0, -40), (0.0, -2.8, -0.2)),
        "RightLeg": ((0, 0, 0), (-0.9, 0.4, -0.4)), "LeftLeg": ((0, 0, 0), (0.9, 0.4, 0.4))}
LAID_OUT = dict(AWAY, **{b: {"rot": r, "loc": l} for b, (r, l) in _LAY.items()})


def _euler(p, rot):
    """p turned by Euler XYZ degrees (X first), as the poses turn bones."""
    x, y, z = p
    a, b, c = (math.radians(v) for v in rot)
    y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
    x, z = x * math.cos(b) + z * math.sin(b), -x * math.sin(b) + z * math.cos(b)
    x, y = x * math.cos(c) - y * math.sin(c), x * math.sin(c) + y * math.cos(c)
    return (x, y, z)


def laid(bone, p):
    """Where a rest point riding `bone` sits in LAID_OUT, for the details' focus."""
    rot, loc = _LAY[bone]
    pivot = {"Head": HEAD, "LeftArm": LARM, "RightLeg": RLEG, "LeftLeg": LLEG}[bone]["pivot"]
    return geo.add(geo.add(pivot, _euler(geo.sub(p, pivot), rot)), loc)


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


def kick(deg):
    return {"RightLeg": (deg, 0, 0), "LeftLeg": (-deg, 0, 0)}


SNAP = {"LeftArm": (-24, 0, 0), "Head": (-4, 0, 0)}
SIDE = {"Root": (0, 0, 90)}   # side-on, head to the right

# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=14.0, height=6.0, target=(0, 0, 0), lens=50, size=(800, 560), sun=3.4, ambient=0.95)
POSE_CAMERA = dict(distance=14.0, height=7.7, target=(-0.9, 0.0, -0.3))   # the hero's camera
POSE_TESTS = [
    ("SWIMMING", SIDE),
    ("FLUTTER KICK A", pose(SIDE, kick(16))),
    ("FLUTTER KICK B", pose(SIDE, kick(-16))),
    ("SNAP! A SHARK ABOVE", pose({"Root": (-12, 0, 90)}, SNAP)),
]
LAID = pose({"Root": (0, 0, 90)}, LAID_OUT)
DETAILS = [
    dict(label="THE KIT LAID OUT", pose=LAID, focus=(0.0, 0.0, 0.0), camera=dict(distance=14.0, height=10.2)),
    dict(label="MASK AND SNORKEL", pose=LAID, focus=laid("Head", H(0.2, -0.7, 0.75)),
         camera=dict(distance=3.4, height=1.5)),
    dict(label="CAMERA RIG  FLASH LIT", pose=LAID, focus=laid("LeftArm", geo.add(CAM_C, (-0.3, -0.2, 0.35))),
         camera=dict(distance=6.0, height=2.6)),
    dict(label="TANK AND JACKET", pose=pose({"Root": (0, 0, 125)}, LAID_OUT), focus=T(0.0, 0.5, 0.9),
         camera=dict(distance=5.8, height=3.6)),
    dict(label="ONE FIN", pose=pose({"Root": (0, 0, 150)}, LAID_OUT),
         focus=laid("LeftLeg", kit.limb_point(LLEG, (0.0, -0.1, -3.1))), camera=dict(distance=4.8, height=3.4)),
    dict(label="FACE THROUGH THE MASK", pose={"Root": (-22, 0, 14), "LeftArm": (70, 0, 0)},
         focus=H(0.0, -0.8, 0.6), camera=dict(distance=3.6, height=0.3)),
    dict(label="FROM ABOVE", pose={"Root": (0, 0, 90)}, focus=(0.0, 0.6, 0.0),
         camera=dict(distance=0.4, height=15.0)),
    dict(label="FROM BELOW", pose={"Root": (0, 0, 90)}, focus=(0.0, 0.6, 0.0),
         camera=dict(distance=0.4, height=-15.0)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0.0, 0.6, 0.1),
         camera=dict(distance=13.5, height=0.3)),
]
# The hero is how a shark meets a diver: side-on and from above, the whole swimmer, tank on the back, mask
# out in front, fins trailing, the camera held out.
HERO = dict(pose=SIDE, focus=(0.0, 0.9, -0.3), camera=dict(distance=13.2, height=7.3), phone_px=(96, 48))
