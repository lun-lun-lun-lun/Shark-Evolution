"""Spear-diver: "The Hunter", a spearfisher's kit for one avatar. Its harpoons hurt sharks below M; M sharks
eat the spear-diver.

People are Roblox avatars (wiki/systems/people.md), so this is the gear, worn by a stand-in in the swim-aim
pose (preview), never exported. A set of accessories sharing one colour map (EXPORTS): the tank (with its
valve, hose and harness), the mask (with its mouthpiece), one fin for both feet, the calf knife, the speargun
and, as its own export, the spear it fires. Built from what spearfishing gear is, not from any photo or
brand:

- **One idea:** the tourist diver's cold counterpart: a hunter who came down to shoot something.
- **Signature:** the speargun: a long wooden stock with a black pistol grip and muzzle, two thick red rubber
  bands stretched back to their wishbones on the steel shaft, a line reel underneath, and a barbed spear
  whose arrowhead pokes out past the muzzle. The spear is its own mesh on its own bone, so the game can fire
  it, and the bands ride bones of their own, so they snap forward to the muzzle when it fires.
- **The read** (v2, 2026-10-31): side-on and a little from above, as a shark meets it: a black tank, long
  black fins trailing, and the gun held out at arm's length, level, its spear and bands reaching well past
  the head. v1's hero looked at the head end from close up, so the swimmer foreshortened into a pile of grey
  boxes and the gun into a stick across them. The gun is pushed like a toy so it reads at 96 px: a deeper
  stock, thicker bands and spear, and a cross of barbs on the tip that shows from any side.
- **Shape:** long, low and angular: a six-sided tank, a slim low mask, freediving fins nearly three studs
  long, the gun held out at arm's length. Nothing is round.
- **Face:** the mask's two mirrored lenses slant down toward the nose like a scowl and hide the eyes, so the
  hunter has no face, only a glare (an opaque mirror, not glass: nobody shows through).
- **Colours:** matte black gear with red accents: red bands round the tank, red fin tips, red rubber, a red
  knife grip and a red valve knob; a teak stock and bright steel on the shaft, the barbs and the knife.
- **Surfaces** (MATERIALS): matte black tank and webbing, gloss red paint on the bands, rubber fins, hose,
  mask frame and gun bands, wood on the stock, steel on the shaft, valve, wishbones and knife, a chrome mirror
  lens with painted glints.
- **Personality** (PERSONALITY): menacing and cold: slit mirror eyes, sharp lines, red like a warning.

Rig: the gear rides bones named after the R6 body parts it's worn on (Torso, Head, RightArm, LeftArm,
RightLeg, LeftLeg), on the stand-in's joints; the gun rides RightArm, and the spear (Spear) and the bands'
back ends (BandA, BandB) ride children of it, so a pose can fire the spear forward and let the bands snap to
the muzzle. The stand-in rides Standin* bones, never weighted in the exports. The kit is built where it sits
on the swimming stand-in, so each accessory's attachment needs setting once in Studio.

Size (brief): gear for a 5.2-stud R6 avatar, the speargun 4.2 studs long, the spear 3.15, the fins 2.9 from
the toe; the kit is 11.8 studs from fin tips to spear tip. CLASS prop: 1,500 triangles and a 256² map. Axes:
the diver swims toward -Y, +Z is up, its left is +X. 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import b_surface as kit  # noqa: E402

from studkit import geo  # noqa: E402

NAME = "spear-diver"
OBJECT_NAME = "SpearDiverKit"
CLASS = "prop"
TEXTURE_SIZE = 256
SEED = 41

PERSONALITY = ("The Hunter: the tourist's cold counterpart, all matte black and warning red, long, low and "
               "angular, a slit mirror mask that hides the eyes in a scowl, and a speargun held out to shoot")

BLACK = (40, 42, 47)
RED = (200, 36, 42)
STEEL = (168, 174, 182)
PALETTE = {
    "tank": (42, 44, 49),            # matte black
    "tank_flat": (42, 44, 49),
    "tank_band": RED,
    "strap": (30, 31, 35),
    "buckle": STEEL,
    "valve": (128, 134, 142),        # gunmetal steel
    "knob": RED,
    "hose": (30, 32, 36),
    "regulator": (36, 38, 44),
    "mask_frame": (30, 31, 36),
    "mask_strap": RED,               # a red band round the head: the mask reads side-on
    "mirror": (150, 186, 218),       # silver-blue mirror lens
    "fin_blade": (44, 46, 52),
    "fin_tip": RED,
    "fin_rail": (28, 29, 33),
    "fin_pocket": (36, 38, 43),
    "fin_blade_l": (44, 46, 52),     # the same fin on the left foot, its own parts so the fin export drops it
    "fin_tip_l": RED,
    "fin_rail_l": (28, 29, 33),
    "fin_pocket_l": (36, 38, 43),
    "sheath": (34, 36, 40),
    "knife_strap": (30, 31, 35),
    "knife_grip": RED,
    "knife_steel": STEEL,
    "stock": (168, 104, 54),         # teak
    "gun_black": (34, 36, 40),
    "gun_band": (222, 38, 42),       # red latex
    "wishbone": STEEL,
    "reel": (34, 36, 40),
    "reel_line": (232, 92, 40),
    "shaft": (204, 210, 218),        # the spear: bright steel
    "barb": (226, 230, 236),
}
PALETTE_PARTS = ["tank_flat", "tank_band", "strap", "buckle", "valve", "knob", "hose", "regulator", "mask_frame",
                 "mask_strap", "fin_tip", "fin_rail", "fin_pocket", "fin_tip_l", "fin_rail_l", "fin_pocket_l",
                 "sheath", "knife_strap", "knife_grip", "knife_steel", "gun_black", "gun_band", "wishbone", "reel",
                 "reel_line", "shaft", "barb"]

MATERIALS = {
    "tank": "matte", "tank_flat": "matte", "tank_band": "paint", "strap": "fabric", "buckle": "steel",
    "valve": "steel", "knob": "rubber", "hose": "rubber", "regulator": "plastic",
    "mask_frame": "rubber", "mask_strap": "rubber", "mirror": "chrome",
    "fin_blade": "rubber", "fin_tip": "rubber", "fin_rail": "rubber", "fin_pocket": "rubber",
    "fin_blade_l": "rubber", "fin_tip_l": "rubber", "fin_rail_l": "rubber", "fin_pocket_l": "rubber",
    "sheath": "plastic", "knife_strap": "fabric", "knife_grip": "rubber", "knife_steel": "steel",
    "stock": "wood", "gun_black": "plastic", "gun_band": "rubber", "wishbone": "steel", "reel": "plastic",
    "reel_line": "fabric", "shaft": "steel", "barb": "steel",
}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = {
    # A dark kit needs stronger stamps (creatures.md): studs up to 0.95.
    "tank": dict(field=dict(_FIELD, fill=(0.4, 0.9), chance=0.85), alpha=(0.7, 0.95)),
    "fin_blade": dict(field=dict(_FIELD, fill=(0.4, 0.9), chance=0.6), alpha=(0.7, 0.95)),
    "fin_blade_l": dict(field=dict(_FIELD, fill=(0.4, 0.9), chance=0.6), alpha=(0.7, 0.95)),
    "stock": dict(field=dict(_FIELD, fill=(0.4, 0.8), chance=0.6), alpha=(0.5, 0.8),
                  chance=0.5, kinds=dict(slash=2, x=1), params=dict(slash=dict(depth=0.3), x=dict(depth=0.3))),
    "mirror": dict(glint=dict(angle=60, width=0.2, thin=0.08, gap=0.08, at=0.25, alpha=0.7, facing=-1.0)),
}

# ---------------------------------------------------------------- the stand-in's frames

# Face down, level: the right arm held out ahead with the gun, the head up to sight along it, the left arm
# swept back out of the way. Seen from the right (the hero), the arm and the gun pass under the mask.
AT = (0.0, 0.0, -0.5)   # the chest's front, face down: the torso's centre sits at the origin
POSE = dict(pose="swim-aim", yaw=0.0, limbs=dict(right_arm=(168, -4), left_arm=(28, 12), head=(0, -64)))
F = kit.figure_frames(AT, **POSE)
TORSO, HEAD, RARM, LARM, RLEG, LLEG = (F[k] for k in ("torso", "head", "right_arm", "left_arm", "right_leg",
                                                      "left_leg"))
W_TORSO, W_HEAD, W_ARM = {"Torso": 1.0}, {"Head": 1.0}, {"RightArm": 1.0}


def T(x, y, z):
    return kit.limb_point(TORSO, (x, y, z))


def H(x, y, z):
    return kit.limb_point(HEAD, (x, y, z))


# ---------------------------------------------------------------- tank, valve, hose and harness

TANK_W0, TANK_W1, TANK_V = -0.66, 1.24, 0.90
TANK_PROFILE = [(0.00, 0.30), (0.03, 0.42), (0.80, 0.42), (0.86, 0.33), (0.93, 0.21), (0.97, 0.12), (1.00, 0.12)]
VALVE_C = T(0.0, TANK_V, TANK_W1 + 0.12)


def _tank(mb):
    a, b = T(0.0, TANK_V, TANK_W0), T(0.0, TANK_V, TANK_W1)
    # Six-sided and hard-edged; the facet against the back is flat colour.
    kit.lathe(mb, a, b, TANK_PROFILE, W_TORSO,
              lambda i, j: "valve" if i >= 5 else ("tank" if (i == 1 and j != 4) else "tank_flat"),
              n=6, phase=0.0, name="tank")
    for t in (0.16, 0.70):  # red bands
        c0 = T(0.0, TANK_V, TANK_W0 + (TANK_W1 - TANK_W0) * t)
        c1 = T(0.0, TANK_V, TANK_W0 + (TANK_W1 - TANK_W0) * t + 0.12)
        kit.lathe(mb, c0, c1, [(0.0, 0.435), (1.0, 0.435)], W_TORSO, lambda i, j: "tank_band", n=6, phase=0.0,
                  caps=(False, False), name="band")
    kit.lathe(mb, T(0.0, TANK_V, TANK_W1 - 0.03), T(0.0, TANK_V, TANK_W1 + 0.28), [(0.0, 0.11), (1.0, 0.11)],
              W_TORSO, lambda i, j: "valve", n=6, name="valve")
    kit.lathe(mb, geo.add(VALVE_C, (0.09, 0.0, 0.0)), geo.add(VALVE_C, (0.19, 0.0, 0.0)),
              [(0.0, 0.13), (1.0, 0.13)], W_TORSO, lambda i, j: "knob", n=6, name="knob")
    kit.lathe(mb, geo.add(VALVE_C, (-0.07, 0.0, 0.0)), geo.add(VALVE_C, (-0.32, 0.0, 0.0)),
              [(0.0, 0.12), (1.0, 0.13)], W_TORSO, lambda i, j: "valve", n=6, name="stage")
    pts = [geo.add(VALVE_C, (-0.32, 0.0, 0.0)), T(-0.66, 0.96, 1.64), T(-0.98, 0.72, 1.98), T(-1.04, 0.3, 2.3),
           T(-0.86, -0.02, 2.6), H(-0.46, -0.64, 0.14), H(-0.16, -0.76, 0.22)]
    n = len(pts)
    kit.tube(mb, pts, 0.055, lambda p, i: ({"Torso": 1.0} if i < n - 3 else
                                            {"Torso": 0.5, "Head": 0.5} if i == n - 3 else W_HEAD),
             "hose", m=4, name="hose")


def _harness(mb):
    for sx in (-0.55, 0.55):
        kit.box_in(mb, TORSO, (sx, 0.515, 1.25), (0.15, 0.02, 0.66), W_TORSO, "strap")
        kit.box_in(mb, TORSO, (sx, 0.0, 2.015), (0.15, 0.535, 0.02), W_TORSO, "strap")
        kit.box_in(mb, TORSO, (sx, -0.515, 1.3), (0.15, 0.02, 0.72), W_TORSO, "strap")
    kit.box_in(mb, TORSO, (0.0, -0.515, 0.3), (1.0, 0.02, 0.13), W_TORSO, "strap")
    kit.box_in(mb, TORSO, (0.0, 0.515, 0.3), (1.0, 0.02, 0.13), W_TORSO, "strap")
    for sx in (-1.015, 1.015):
        kit.box_in(mb, TORSO, (sx, 0.0, 0.3), (0.02, 0.535, 0.13), W_TORSO, "strap")
    kit.box_in(mb, TORSO, (0.0, -0.545, 0.3), (0.16, 0.02, 0.1), W_TORSO, "buckle")


# ---------------------------------------------------------------- the mask and mouthpiece

MASK_W = 0.70


def _mask(mb):
    u, v, w = HEAD["u"], HEAD["v"], HEAD["w"]
    out = geo.mul(v, -1.0)

    def rect(dv, hu, hw, ch):
        return geo.rounded_rect(H(0.0, dv, MASK_W), u, w, hu, hw, ch)

    # A slim low-volume frame hugging the face, open at the front for the lenses.
    geo.loft(mb, [rect(-0.56, 0.54, 0.26, 0.12), rect(-0.67, 0.52, 0.24, 0.11)], lambda p, i: W_HEAD,
             lambda i, j, q: "mask_frame", caps=(False, False), name="frame")
    kit.annulus(mb, rect(-0.67, 0.52, 0.24, 0.11), rect(-0.67, 0.47, 0.19, 0.08), W_HEAD, "mask_frame", out)
    # Two mirror lenses, their tops slanting down toward the nose: a scowl with no eyes in it.
    for s in (1, -1):
        quad = [H(s * 0.06, -0.664, MASK_W - 0.18), H(s * 0.46, -0.664, MASK_W - 0.18),
                H(s * 0.46, -0.664, MASK_W + 0.19), H(s * 0.06, -0.664, MASK_W + 0.05)]
        mb.face([mb.vert(p, W_HEAD) for p in quad], "mirror", outward=out, prism="lens")
        # the frame's brow over each lens, following the slant
        kit.tube(mb, [H(s * 0.05, -0.67, MASK_W + 0.07), H(s * 0.48, -0.67, MASK_W + 0.21)], 0.035, W_HEAD,
                 "mask_frame", m=4, name="brow")
    kit.box_in(mb, HEAD, (0.0, -0.645, MASK_W - 0.02), (0.07, 0.03, 0.2), W_HEAD, "mask_frame")  # nose bridge
    for sx in (-0.615, 0.615):
        kit.box_in(mb, HEAD, (sx, 0.0, MASK_W), (0.02, 0.6, 0.08), W_HEAD, "mask_strap")
    kit.box_in(mb, HEAD, (0.0, 0.615, MASK_W), (0.635, 0.02, 0.08), W_HEAD, "mask_strap")
    # The mouthpiece: a low black puck and its exhaust tee.
    kit.lathe(mb, H(0.0, -0.58, 0.24), H(0.0, -0.80, 0.24), [(0.0, 0.14), (1.0, 0.14)], W_HEAD,
              lambda i, j: "regulator", n=6, name="reg")
    kit.box_in(mb, HEAD, (0.0, -0.70, 0.08), (0.2, 0.05, 0.04), W_HEAD, "regulator")


# ---------------------------------------------------------------- long freediving fins

def _fin(mb, leg, bone, sfx):
    w = {bone: 1.0}
    u = leg["u"]
    d = kit.limb_dir(leg, (0.0, -0.10, -1.0))
    n = geo.norm(geo.cross(u, d))
    kit.box_in(mb, leg, (0.0, 0.0, -1.78), (0.56, 0.56, 0.30), w, "fin_pocket" + sfx)
    root = kit.limb_point(leg, (0.0, -0.05, -2.0))
    length = 2.9
    rings = []
    for s, hw, ht in ((0.0, 0.46, 0.05), (0.40, 0.50, 0.035), (0.76, 0.53, 0.03), (0.94, 0.52, 0.025),
                      (1.0, 0.40, 0.02)):
        c = geo.add(root, geo.mul(d, s * length))
        rings.append([geo.add(c, geo.add(geo.mul(u, x * hw), geo.mul(n, y * ht)))
                      for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))])

    def part(i, j, q):
        if j == -1 or i >= 2:
            return ("fin_tip" if (j == -1 or j in (0, 2)) else "fin_rail") + sfx   # the red tips
        return ("fin_blade" if j in (0, 2) else "fin_rail") + sfx

    geo.loft(mb, rings, lambda p, i: w, part, caps=(False, True), name="blade")
    for x in (1, -1):
        pts = [geo.add(geo.add(root, geo.mul(d, s * length)), geo.mul(u, x * hw)) for s, hw in
               ((0.0, 0.46), (0.40, 0.50), (0.74, 0.53))]
        kit.tube(mb, pts, 0.055, w, "fin_rail" + sfx, m=4, name="rail")


# ---------------------------------------------------------------- the calf knife

def _knife(mb):
    leg, w = RLEG, {"RightLeg": 1.0}
    x = -0.57   # the outer side of the right calf, which faces the hero camera
    kit.box_in(mb, leg, (x, 0.0, -1.22), (0.06, 0.17, 0.42), w, "sheath")
    kit.box_in(mb, leg, (x - 0.005, 0.0, -0.80), (0.07, 0.19, 0.03), w, "knife_steel")   # the guard
    kit.box_in(mb, leg, (x, 0.0, -0.62), (0.055, 0.11, 0.15), w, "knife_grip")
    kit.box_in(mb, leg, (x, 0.0, -0.45), (0.06, 0.08, 0.03), w, "knife_steel")           # the pommel
    for dw in (-1.45, -0.98):  # two straps round the calf
        for c, h in (((0.0, 0.53, dw), (0.53, 0.03, 0.06)), ((0.0, -0.53, dw), (0.53, 0.03, 0.06)),
                     ((0.53, 0.0, dw), (0.03, 0.53, 0.06))):
            kit.box_in(mb, leg, c, h, w, "knife_strap")


# ---------------------------------------------------------------- the speargun and spear

G = kit.limb_point(RARM, (0.0, 0.0, -1.55))                 # the grip, in the right hand
AD = geo.norm((0.0, -1.0, -0.03))                           # aimed dead ahead, a hair down: level, not along
UP = geo.norm(geo.sub((0.0, 0.0, 1.0), geo.mul(AD, AD[2])))  # the arm (which slopes down to the hand)
SIDE = geo.cross(AD, UP)
STOCK_UP = 0.5                                              # the stock's axis rides this far above the grip
STOCK_H = 0.19                                              # half its depth: deep, so it reads side-on
SHAFT_UP = STOCK_UP + STOCK_H + 0.075
HOOKS = (1.25, 1.75)                                        # where the bands' wishbones sit on the shaft
MUZZLE = 3.12


def gp(a, up=0.0, side=0.0):
    """A point on the gun: `a` along it from the grip, `up` above the grip, `side` to its left."""
    return geo.add(G, geo.add(geo.mul(AD, a), geo.add(geo.mul(UP, up), geo.mul(SIDE, side))))


def _gun(mb):
    w = W_ARM
    axes = (SIDE, AD, UP)
    # The teak stock, from the butt along the forearm to the muzzle, cut into tile-length plates.
    kit.cut_box(mb, gp(1.12, STOCK_UP), axes, (0.13, 1.96, STOCK_H), w, "stock", tile=0.7)
    kit.cut_box(mb, gp(MUZZLE, STOCK_UP + 0.03), axes, (0.24, 0.15, 0.25), w, "gun_black")    # the muzzle
    kit.cut_box(mb, gp(-0.86, STOCK_UP - 0.01), axes, (0.15, 0.05, 0.21), w, "gun_black")     # the butt cap
    # The pistol grip under the stock, raked back to the hand, and the trigger guard in front of it.
    g0, g1 = gp(0.0, STOCK_UP - 0.14), gp(-0.18, -0.4)
    kit.tube(mb, [g0, g1], 0.13, w, "gun_black", m=4, name="grip")
    kit.tube(mb, [gp(0.14, STOCK_UP - 0.18), gp(0.26, 0.04), gp(0.06, -0.06)], 0.03, w, "gun_black", m=4,
             name="guard")
    # The reel under the stock, an orange line wound on it.
    kit.lathe(mb, gp(0.95, STOCK_UP - STOCK_H - 0.22, -0.09), gp(0.95, STOCK_UP - STOCK_H - 0.22, 0.09),
              [(0.0, 0.2), (0.15, 0.26), (0.85, 0.26), (1.0, 0.2)], w,
              lambda i, j: "reel_line" if i == 1 else "reel", n=8, hint=AD, name="reel")
    # Two thick red bands from the muzzle's sides back to their wishbones on the shaft's notches; their back
    # ends ride BandA and BandB, so a shot snaps them forward.
    for k, hook in enumerate(HOOKS):
        bone = ("BandA", "BandB")[k]
        for s in (1, -1):
            pts = [gp(MUZZLE - 0.06, STOCK_UP + 0.1, s * 0.25), gp((MUZZLE + hook) * 0.5, SHAFT_UP - 0.02, s * 0.2),
                   gp(hook, SHAFT_UP + 0.04, s * 0.1)]
            kit.tube(mb, pts, 0.085, lambda p, i, bone=bone: ({"RightArm": 1.0} if i == 0 else
                                                              {"RightArm": 0.5, bone: 0.5} if i == 1 else
                                                              {bone: 1.0}),
                     "gun_band", m=4, name="band")
        kit.cut_box(mb, gp(hook, SHAFT_UP + 0.05), axes, (0.16, 0.04, 0.04), {bone: 1.0}, "wishbone")


SPEAR0, SPEAR1 = 0.5, 3.65                                  # 3.15 studs, its arrowhead out past the muzzle


def _spear(mb):
    w = {"Spear": 1.0}
    kit.lathe(mb, gp(SPEAR0, SHAFT_UP), gp(SPEAR1 - 0.36, SHAFT_UP), [(0.0, 0.065), (1.0, 0.065)], w,
              lambda i, j: "shaft", n=6, hint=UP, name="shaft")
    kit.lathe(mb, gp(SPEAR1 - 0.38, SHAFT_UP), gp(SPEAR1, SHAFT_UP), [(0.0, 0.085), (0.25, 0.1), (1.0, 0.006)],
              w, lambda i, j: "barb", n=6, hint=UP, name="tip")
    for hook in HOOKS:  # the notches the wishbones hook on
        kit.cut_box(mb, gp(hook - 0.07, SHAFT_UP + 0.07), (SIDE, AD, UP), (0.03, 0.05, 0.035), w, "shaft")
    # A cross of four flat barbs swept back from the arrowhead, so the spear reads side-on and from above.
    for ang in (0, 90, 180, 270):
        r = math.radians(ang)
        d = geo.add(geo.mul(UP, math.cos(r)), geo.mul(SIDE, math.sin(r)))
        n = geo.add(geo.mul(UP, -math.sin(r)), geo.mul(SIDE, math.cos(r)))
        base = [geo.add(gp(SPEAR1 - 0.16, SHAFT_UP), geo.mul(d, 0.04)),
                geo.add(gp(SPEAR1 - 0.52, SHAFT_UP), geo.mul(d, 0.24)),
                geo.add(gp(SPEAR1 - 0.40, SHAFT_UP), geo.mul(d, 0.05))]
        geo.prism(mb, [geo.sub(p, geo.mul(n, 0.016)) for p in base], geo.mul(n, 0.032), w, "barb", name="barb")


def build(mb):
    _tank(mb)
    _harness(mb)
    _mask(mb)
    _fin(mb, RLEG, "RightLeg", "")
    _fin(mb, LLEG, "LeftLeg", "_l")
    _knife(mb)
    _gun(mb)
    _spear(mb)


STANDIN_BONES = {k: "Standin" + v for k, v in kit.R6_BONES.items()}


def preview(mb):
    kit.figure(mb, AT, bones=STANDIN_BONES, **POSE)


# Every sheet shows the stand-in hunter (the read is the whole spearfisher); the details' gear close-ups send
# it away with AWAY, panel by panel, so the gear that ships shows on its own.
PREVIEW_VIEWS = ["poses", "details", "hero", "readability"]

# ---------------------------------------------------------------- exports: one accessory per file

TANK_PARTS = ["tank", "tank_flat", "tank_band", "strap", "buckle", "valve", "knob", "hose"]
MASK_PARTS = ["mask_frame", "mask_strap", "mirror", "regulator"]
FIN_PARTS = ["fin_blade", "fin_tip", "fin_rail", "fin_pocket"]
KNIFE_PARTS = ["sheath", "knife_strap", "knife_grip", "knife_steel"]
GUN_PARTS = ["stock", "gun_black", "gun_band", "wishbone", "reel", "reel_line"]
SPEAR_PARTS = ["shaft", "barb"]


def _only(parts):
    return sorted(set(PALETTE) - set(parts))


# Each accessory is its own bone-free mesh, cut from the kit by part; the spear is the one the gun fires.
EXPORTS = [
    dict(suffix="_tank", drop_parts=_only(TANK_PARTS)),
    dict(suffix="_mask", drop_parts=_only(MASK_PARTS)),
    dict(suffix="_fin", drop_parts=_only(FIN_PARTS)),
    dict(suffix="_knife", drop_parts=_only(KNIFE_PARTS)),
    dict(suffix="_gun", drop_parts=_only(GUN_PARTS)),
    dict(suffix="_spear", drop_parts=_only(SPEAR_PARTS)),
]

# ---------------------------------------------------------------- rig

BONES = [dict(name="Root", head=(0, 0, 0), tail=(0, -1.0, 0))] + kit.figure_bones(F)
BONES += [dict(name=STANDIN_BONES[k], head=b["head"], tail=b["tail"], parent=b["name"])
          for k, b in zip(("torso", "head", "right_arm", "left_arm", "right_leg", "left_leg"), BONES[1:])]
BONES += [dict(name="Spear", head=gp(SPEAR0, SHAFT_UP), tail=gp(SPEAR1, SHAFT_UP), parent="RightArm")]
BONES += [dict(name=b, head=gp(h, SHAFT_UP + 0.05), tail=gp(h + 0.5, SHAFT_UP + 0.05), parent="RightArm")
          for b, h in zip(("BandA", "BandB"), HOOKS)]

AWAY = {b: {"loc": (0.0, 0.0, -80.0)} for b in STANDIN_BONES.values()}

# The kit laid out: the hunter away and each piece moved clear of the others, seen from its right (Root
# turned 90°, as in the hero). Moves are in the kit's frame.
_LAY = {"Head": ((-60, 0, -90), (0.0, -1.7, 1.2)), "RightArm": ((0, 0, 0), (-0.8, 1.9, -1.9)),
        "RightLeg": ((0, 0, 0), (-0.9, 0.5, -0.5)), "LeftLeg": ((0, 0, 0), (0.9, 0.5, 0.4))}
LAID_OUT = dict(AWAY, **{b: {"rot": r, "loc": l} for b, (r, l) in _LAY.items()})


# The gun alone where it's held: everything else sent away with the torso, the gun's arm brought back.
GUN_ONLY = dict(AWAY, Torso={"loc": (0.0, 0.0, -80.0)}, RightArm={"loc": (0.0, 0.0, 80.0)})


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
    pivot = {"Head": HEAD, "RightArm": RARM, "RightLeg": RLEG, "LeftLeg": LLEG}[bone]["pivot"]
    return geo.add(geo.add(pivot, _euler(geo.sub(p, pivot), rot)), loc)


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


def kick(deg):
    return {"RightLeg": (deg, 0, 0), "LeftLeg": (-deg, 0, 0)}


# The shot: the spear flies, and the bands snap forward to hang from the muzzle.
FIRED = {"Spear": {"loc": geo.mul(AD, 3.4)}, "BandA": {"loc": geo.mul(AD, MUZZLE - HOOKS[0] - 0.1)},
         "BandB": {"loc": geo.mul(AD, MUZZLE - HOOKS[1] - 0.1)}}
SIDE_ON = {"Root": (0, 0, 90)}   # side-on, head to the right

# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=14.0, height=6.0, target=(0, 0, 0), lens=50, size=(800, 560), sun=3.4, ambient=0.95)
POSE_CAMERA = dict(distance=19.0, height=7.6, target=(0.1, 0.0, -0.2))   # the hero's camera
POSE_TESTS = [
    ("AIMING", SIDE_ON),
    ("FLUTTER KICK A", pose(SIDE_ON, kick(16))),
    ("FLUTTER KICK B", pose(SIDE_ON, kick(-16))),
    ("FIRED: THE SPEAR FLIES", pose(SIDE_ON, FIRED), {"camera": dict(distance=22.0, height=8.4),
                                                       "focus": (0.0, -1.6, -0.2)}),
]
LAID = pose({"Root": (0, 0, 90)}, LAID_OUT)
DETAILS = [
    dict(label="THE KIT LAID OUT", pose=LAID, focus=(0.0, 0.2, -0.6), camera=dict(distance=14.5, height=10.5)),
    dict(label="THE SPEARGUN", pose=pose({"Root": (0, 0, 90)}, GUN_ONLY), focus=gp(1.4, 0.45),
         camera=dict(distance=7.4, height=2.2)),
    dict(label="BARBED TIP AND BANDS", pose=pose({"Root": (0, 0, 122)}, GUN_ONLY), focus=gp(2.9, SHAFT_UP),
         camera=dict(distance=3.0, height=1.4)),
    dict(label="THE MIRROR MASK", pose=LAID, focus=laid("Head", H(0.0, -0.66, 0.6)),
         camera=dict(distance=3.0, height=1.4)),
    dict(label="TANK AND HARNESS", pose=pose({"Root": (0, 0, 128)}, LAID_OUT), focus=T(0.0, 0.5, 0.7),
         camera=dict(distance=6.0, height=3.8)),
    dict(label="CALF KNIFE", pose={"Root": (0, 0, 75)}, focus=kit.limb_point(RLEG, (-0.6, 0.0, -0.95)),
         camera=dict(distance=4.2, height=1.6)),
    dict(label="FROM ABOVE", pose={"Root": (0, 0, 90)}, focus=(0.0, -0.4, 0.0),
         camera=dict(distance=0.4, height=17.0)),
    dict(label="FROM BELOW", pose={"Root": (0, 0, 90)}, focus=(0.0, -0.4, 0.0),
         camera=dict(distance=0.4, height=-17.0)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0.0, -0.4, 0.1),
         camera=dict(distance=13.5, height=0.3)),
]
# The hero is how a shark meets a spearfisher: side-on and a little from above, the whole hunter, the gun
# held out level with its spear and bands reaching past the head.
HERO = dict(pose=SIDE_ON, focus=(0.0, -0.1, -0.2), camera=dict(distance=19.0, height=7.6), phone_px=(96, 48))
