"""Mini-sub, "The Curious Bubble": a little research submersible, prey from L.

PERSONALITY = "The Curious Bubble: wide-eyed, nosy and friendly"

Built overnight (2026-10-31) from the user's list, as an original design of the generic acrylic-sphere
research sub: no real model, no markings, no lettering. Its face is made of its real parts:

- **Signature:** a huge acrylic bubble dome, wider than the sub behind it, with the driver (a stand-in in
  the drive pose, head tipped up to look around) on an orange seat inside. A bobblehead on a toy.
- **Eyes:** twin headlights on the body's front shoulders, beside the dome like a frog's eyes, big round
  chrome lamps glowing warm white under raised visors (raised brows: curious).
- **Hand:** a two-segment manipulator claw held up at the dome's lower left, its orange pincer open, as
  if about to poke at something.
- **Body:** stubby and round (a rounded box section, power 2.4), glossy sunny yellow, sitting on a light
  grey chin that holds the cockpit floor. Round and chunky reads friendly.
- **Thrusters:** two yellow pods on the rear flanks, each with a brass three-blade propeller in a black
  rubber duct; they swivel to steer (ThrusterL/R) and their props spin (PropL/R).
- **Skids and bumpers:** aluminium sled skids with upturned toes, black rubber fender rails along the
  flanks, rubber nose caps on the pods, rubber pads on the chin and a rubber ring round the stern.
- **Top:** a round hatch with a handle, and a short yellow fin carrying an orange beacon.

Surfaces (MATERIALS): gloss yellow body and pods (with a painted glint on the shoulders), painted grey
chin, aluminium skids and collar, chrome lamp housings, rubber fenders and ducts, brass props, steel
claw, glass dome (GLASS_PARTS, a second see-through mesh) and fabric seat. Glow: the lamp lenses, the
beacon and the dashboard screen.

Size: 11 studs long (dome front to duct backs), 7.2 wide across the pods, 6.2 tall from skids to dome
top: the dome fits a 5.2-stud avatar seated (head 0.15 under the glass). Vehicle class. Axes: it faces
-Y, +Z is up, its left side is +X, 1 unit = 1 stud.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))

import c_subs as kit  # noqa: E402
from studkit import geo, standin  # noqa: E402

NAME = "mini-sub"
OBJECT_NAME = "MiniSub"
CLASS = "vehicle"
TEXTURE_SIZE = 512
SEED = 61

TILE = 1.2
STUD_TILES = dict(size=TILE, parts=["hull", "chin", "collar"], variants=3, seed=61, ngons=True)

PALETTE = {
    "hull": (250, 196, 42),        # sunny research-sub yellow
    "hull_glint": (250, 196, 42),
    "chin": (146, 154, 170),       # mid grey painted chin under the dome
    "bulkhead": (92, 100, 114),
    "collar": (176, 184, 196),
    "frame": (158, 166, 178),      # aluminium skids and struts
    "rubber": (40, 42, 48),
    "chrome": (214, 220, 228),
    "lens": (255, 238, 178),       # warm white lamp glow
    "bulb": (255, 255, 240),
    "dome": (190, 225, 245),
    "prop": (214, 164, 72),        # brass
    "duct": (48, 52, 60),
    "claw": (150, 158, 172),
    "claw_tip": (244, 124, 42),    # the accent: orange pincer, seat and beacon
    "seat": (232, 96, 50),
    "panel": (58, 64, 78),
    "screen": (120, 232, 214),
    "beacon": (255, 126, 40),
    "stern": (92, 100, 114),
}
PALETTE_PARTS = ["rubber", "lens", "bulb", "dome", "prop", "duct", "claw_tip", "seat", "panel", "screen",
                 "beacon", "bulkhead", "frame"]
GLASS_PARTS = {"dome": dict(rgb=(150, 200, 232), opacity=0.16)}
GLOW_PARTS = ["lens", "bulb", "beacon", "screen"]
GLOW_STRENGTH = 0.6

MATERIALS = {
    "hull": "gloss", "hull_glint": "gloss", "chin": "paint", "bulkhead": "paint",
    "collar": "aluminium", "frame": "aluminium", "rubber": "rubber", "chrome": "chrome", "lens": "glass",
    "bulb": "glass", "dome": "glass", "prop": "brass", "duct": "rubber", "claw": "steel",
    "claw_tip": "paint", "seat": "fabric", "panel": "plastic", "screen": "glass", "beacon": "glass",
    "stern": "paint",
}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.5, 1.0), drop=0.12)
STAMPS = {
    "hull": dict(field=dict(_FIELD, chance=0.95), alpha=(0.40, 0.70),
                 chance=0.3, max=1, kinds={"x": 1, "inlet": 1}),
    "hull_glint": dict(field=dict(_FIELD, chance=0.6), alpha=(0.40, 0.70),
                       glint=dict(angle=60, alpha=0.5, width=0.16)),
    "chin": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.7), alpha=(0.35, 0.6),
                 chance=0.4, max=1, kinds={"x": 2, "slash": 1}),
    "collar": dict(chance=1.0, max=2, kinds={"studs": 1}, alpha=(0.6, 0.9)),
    "chrome": dict(glint=dict(angle=70, alpha=0.6)),
    "stern": dict(field=dict(_FIELD, chance=0.5), alpha=(0.4, 0.6)),
}

BODY = {"Body": 1.0}

# ---------------------------------------------------------------- shape

DOME_C, DOME_R = (0.0, -2.25, 0.55), 3.1  # the bubble: centre and radius
SEAT = (0.0, -2.25, -0.55)                # the seat's top under the driver's hips
FLOOR = -1.0

BODY_ST = [  # the stubby yellow body behind the dome, a rounded box
    dict(y=-0.80, w=2.80, h=2.72, zc=0.55),
    dict(y=0.30, w=2.90, h=2.78, zc=0.55),
    dict(y=1.90, w=2.78, h=2.62, zc=0.58),
    dict(y=3.10, w=2.36, h=2.16, zc=0.62),
    dict(y=3.95, w=1.70, h=1.58, zc=0.66),
    dict(y=4.45, w=1.10, h=1.04, zc=0.70),
]
BODY_SIDES, BODY_POWER = 12, 2.4

CHIN_ST = [  # the light grey chin under the dome: its top is the cockpit floor
    dict(y=-5.30, w=1.40, h=0.56, zc=FLOOR - 0.76),
    dict(y=-4.75, w=2.05, h=0.76, zc=FLOOR - 0.80),
    dict(y=-2.40, w=2.35, h=0.82, zc=FLOOR - 0.82),
    dict(y=-0.40, w=2.45, h=0.82, zc=FLOOR - 0.82),
]

LAMP_X, LAMP_Y, LAMP_Z = 1.22, -1.22, 3.90  # frog eyes, close together, peeking over the bubble
POD_X, POD_Z = 3.30, -0.20
CLAW = [(1.10, -4.85, -1.75), (1.30, -5.70, -2.15), (1.42, -6.00, -1.15)]  # shoulder, elbow, wrist


def _body(mb):
    sides = kit.sides_for(BODY_ST, TILE, power=BODY_POWER, minimum=BODY_SIDES)
    st = kit.refine(BODY_ST, sides, TILE, power=BODY_POWER)
    front = st[2]["y"]

    def part(i, j, pts):
        if j == -1:
            return "bulkhead" if i == 0 else "stern"
        a = kit.facet_angle(j, sides)
        if geo.centroid(pts)[1] < front and (38.0 < a < 70.0 or 110.0 < a < 142.0):
            return "hull_glint"  # the shoulders catch a painted glint
        return "hull"

    kit.revolve(mb, st, sides, BODY, part, power=BODY_POWER, name="body")
    cs = kit.sides_for(CHIN_ST, TILE, power=3.0, minimum=10)
    kit.revolve(mb, kit.refine(CHIN_ST, cs, TILE, power=3.0), cs, BODY, lambda i, j, pts: "chin", power=3.0,
                name="chin")


def _dome(mb):
    """The bubble: a sphere cut off at its back, where a grey collar holds it to the body."""
    yc = DOME_C[1]
    ys = [-0.80, -1.35, -2.25, -3.25, -4.25, -4.92, -5.25]
    st = [dict(y=y, w=(DOME_R ** 2 - (y - yc) ** 2) ** 0.5, h=(DOME_R ** 2 - (y - yc) ** 2) ** 0.5,
               zc=DOME_C[2]) for y in ys]
    rings, _ = kit.revolve(mb, st, 12, BODY, lambda i, j, pts: "dome", caps=(False, False), name="dome")
    kit.cone_tip(mb, rings[-1], (0.0, yc - DOME_R, DOME_C[2]), BODY, "dome", name="dome")
    # the collar ring round the dome's back
    kit.duct(mb, (0.0, -0.98, DOME_C[2]), 2.70, 3.06, 0.40, 16, BODY, "collar", name="collar")


def _cockpit(mb):
    """Seat, backrest, dashboard and stick inside the bubble."""
    X, Y, Z = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)
    sx, sy, sz = SEAT
    geo.box(mb, (sx, sy, (sz + FLOOR) * 0.5), (X, Y, Z), (0.85, 0.75, (sz - FLOOR) * 0.5), BODY, "seat", name="seat")
    geo.box(mb, (sx, sy + 0.82, sz + 1.05), (X, Y, Z), (0.85, 0.16, 1.05), BODY, "seat", name="seat")
    dash = (0.0, -4.40, -0.42)
    geo.box(mb, dash, (X, Y, Z), (0.80, 0.10, 0.28), BODY, "panel", name="dash")
    geo.box(mb, geo.add(dash, (0.0, 0.10, 0.02)), (X, Y, Z), (0.55, 0.02, 0.2), BODY, "screen", name="screen")
    geo.limb(mb, [(0.0, -4.42, FLOOR), (0.0, -4.42, -0.6)], (0.12, 0.1), BODY, "panel", name="post")


def _lamps(mb):
    for s in (1, -1):
        c = (LAMP_X * s, LAMP_Y, LAMP_Z)
        n = geo.norm((0.10 * s, -1.0, 0.05))
        # a stubby post from the collar's crown up into the lamp
        geo.limb(mb, [(LAMP_X * 0.95 * s, LAMP_Y + 0.35, LAMP_Z - 1.05), (LAMP_X * s, LAMP_Y + 0.40, LAMP_Z - 0.2)],
                 (0.28, 0.24), BODY, "frame", name="bracket")
        lens = kit.lamp(mb, c, n, (0.0, 0.0, 1.0), 0.64, 0.80, BODY, "chrome", "lens", sides=10,
                        hood=(-22.0, 0.36), hood_part="hull", name="lamp")
        bu = geo.norm(geo.cross((0, 0, 1), n))
        geo.box(mb, geo.add(lens, geo.mul(n, -0.005)), (bu, geo.cross(n, bu), n), (0.13, 0.13, 0.02),
                BODY, "bulb", name="bulb")


def _claw(mb):
    sh, el, wr = CLAW
    geo.limb(mb, [geo.add(sh, (0.0, 0.35, 0.25)), sh], (0.24, 0.22), BODY, "frame", name="claw_mount")
    geo.limb(mb, [sh, el], (0.24, 0.21), {"ClawArm": 1.0}, "claw", overlap=0.12, name="claw")
    geo.limb(mb, [el, wr], (0.21, 0.18), {"ClawFore": 1.0}, "claw", overlap=0.12, name="claw")
    for p, b in ((sh, "ClawArm"), (el, "ClawFore")):  # joint drums
        kit.lamp(mb, geo.add(p, (0.27, 0, 0)), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), 0.28, 0.54, {b: 1.0}, "frame",
                 "frame", sides=8, lens_scale=0.6, name="joint")
    geo.box(mb, geo.add(wr, (0.0, -0.08, 0.16)), ((1, 0, 0), (0, 0.2, 0.98), (0, -0.98, 0.2)), (0.32, 0.22, 0.24),
            {"ClawFore": 1.0}, "claw", name="wrist")
    tip_fixed = geo.add(wr, (-0.20, -0.52, 0.86))
    tip_move = geo.add(wr, (0.28, -0.58, 0.80))
    geo.limb(mb, [geo.add(wr, (-0.14, -0.07, 0.30)), geo.add(wr, (-0.28, -0.44, 0.58)), tip_fixed],
             (0.11, 0.10, 0.04), {"ClawFore": 1.0}, "claw_tip", overlap=0.04, name="finger")
    geo.limb(mb, [geo.add(wr, (0.16, -0.07, 0.30)), geo.add(wr, (0.37, -0.44, 0.55)), tip_move],
             (0.11, 0.10, 0.04), {"ClawGrip": 1.0}, "claw_tip", overlap=0.04, name="finger")


def _pods(mb):
    for s in (1, -1):
        side = "L" if s > 0 else "R"
        tw = {"Thruster" + side: 1.0}
        st = [dict(y=y, w=r, h=r, zc=POD_Z, x0=POD_X * s) for y, r in
              ((1.55, 0.40), (1.95, 0.66), (2.60, 0.74), (4.10, 0.72), (4.40, 0.62))]
        st = kit.refine(st, 8, TILE)
        rings, _ = kit.revolve(mb, st, 8, tw, lambda i, j, pts: "hull", caps=(False, True), name="pod")
        kit.cone_tip(mb, rings[0], (POD_X * s, 1.30, POD_Z), tw, "rubber", name="pod_nose")
        kit.duct(mb, (POD_X * s, 4.72, POD_Z), 0.84, 1.04, 0.86, 10, tw, "duct", flare=-0.18, name="duct")
        hub = [dict(y=4.30, w=0.24, h=0.24, zc=POD_Z, x0=POD_X * s), dict(y=4.95, w=0.20, h=0.20, zc=POD_Z,
                                                                            x0=POD_X * s)]
        pw = {"Prop" + side: 1.0}
        rings, _ = kit.revolve(mb, hub, 6, pw, lambda i, j, pts: "prop", caps=(False, False), name="hub")
        kit.cone_tip(mb, rings[-1], (POD_X * s, 5.12, POD_Z), pw, "prop", name="hub")
        kit.propeller(mb, (POD_X * s, 4.70, POD_Z), 3, 0.80, pw, "prop", hub=0.22, root_chord=0.30,
                      tip_chord=0.30, pitch=38.0, skew=0.10, thick=0.06, phase=30.0 if s > 0 else 0.0,
                      turn=s, name="blade")
        # a strut from the flank to the pod
        geo.box(mb, (2.72 * s, 2.95, POD_Z), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.50, 0.55, 0.22), tw, "frame",
                name="strut")


def _skids(mb):
    for s in (1, -1):
        x = 1.90 * s
        rail = [(x, -5.05, -2.75), (x, -4.45, -3.35), (x, 3.50, -3.35), (x, 4.10, -2.95)]
        geo.limb(mb, rail, (0.17, 0.17, 0.17, 0.17), BODY, "frame", overlap=0.06, name="skid")
        for y in (-3.3, -0.3, 2.6):
            geo.limb(mb, [(x, y, -3.30), (x * 0.92, y, -2.10)], (0.13, 0.13), BODY, "frame", name="strut")
        for p in (rail[0], rail[-1]):
            geo.box(mb, p, ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.24, 0.24, 0.24), BODY, "rubber", name="toe")
        # rubber fender rail along the flank, and a pad on the chin's front corner
        fender = [(2.86 * s, -0.45, 0.55), (2.96 * s, 0.9, 0.56), (2.86 * s, 2.2, 0.58), (2.40 * s, 3.3, 0.62)]
        geo.limb(mb, fender, (0.15, 0.16, 0.16, 0.14), BODY, "rubber", overlap=0.05, name="fender")
        geo.box(mb, (1.55 * s, -4.98, FLOOR - 0.62), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.28, 0.28, 0.34), BODY,
                "rubber", name="pad")
    kit.duct(mb, (0.0, 4.10, 0.68), 1.38, 1.64, 0.36, 12, BODY, "rubber", name="stern_ring")


def _top(mb):
    top = BODY_ST[1]["zc"] + BODY_ST[1]["h"]
    kit.lamp(mb, (0.0, 0.7, top + 0.18), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0), 0.62, 0.4, BODY, "collar", "collar",
             sides=10, lens_scale=0.82, proud=0.05, name="hatch")
    geo.limb(mb, [(-0.3, 0.7, top + 0.22), (-0.3, 0.7, top + 0.42), (0.3, 0.7, top + 0.42), (0.3, 0.7, top + 0.22)],
             (0.05, 0.05, 0.05, 0.05), BODY, "frame", name="handle")
    fin = [dict(s=0.0, le=(0.0, 2.35, 2.55), te=(0.0, 3.95, 1.95), t=0.30),
           dict(s=1.0, le=(0.0, 3.15, 3.95), te=(0.0, 3.95, 3.80), t=0.24)]
    geo.fin(mb, fin, lambda p, s: BODY, parts=("hull", "hull"), hint=(1, 0, 0), tip_s=2.0, name="fin", tile=TILE,
            cut_edges=True)
    kit.lamp(mb, (0.0, 3.20, 4.10), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0), 0.22, 0.24, BODY, "frame", "beacon",
             sides=8, lens_scale=0.9, proud=0.16, name="beacon")


def build(mb):
    _body(mb)
    _dome(mb)
    _cockpit(mb)
    _lamps(mb)
    _claw(mb)
    _pods(mb)
    _skids(mb)
    _top(mb)


def preview(mb):
    # the driver, head tipped up and turned a little: looking around, curious
    standin.figure(mb, SEAT, pose="drive", bone="Body", limbs=dict(head=(16, -10)),
                   torso_part="driver_shirt", legs_part="driver_legs")


PREVIEW_PALETTE = {"driver_shirt": (66, 132, 204), "driver_legs": (52, 58, 84)}


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -1.0, 0)),
    dict(name="Body", head=(0, 1.0, 0.4), tail=(0, -2.0, 0.4), parent="Root"),
    dict(name="ClawArm", head=CLAW[0], tail=CLAW[1], parent="Body"),
    dict(name="ClawFore", head=CLAW[1], tail=CLAW[2], parent="ClawArm"),
    dict(name="ClawGrip", head=geo.add(CLAW[2], (0.16, -0.07, 0.30)), tail=geo.add(CLAW[2], (0.28, -0.58, 0.80)),
         parent="ClawFore"),
    dict(name="ThrusterL", head=(POD_X, 2.95, POD_Z), tail=(POD_X, 4.4, POD_Z), parent="Body"),
    dict(name="ThrusterR", head=(-POD_X, 2.95, POD_Z), tail=(-POD_X, 4.4, POD_Z), parent="Body"),
    dict(name="PropL", head=(POD_X, 4.7, POD_Z), tail=(POD_X, 5.2, POD_Z), parent="ThrusterL"),
    dict(name="PropR", head=(-POD_X, 4.7, POD_Z), tail=(-POD_X, 5.2, POD_Z), parent="ThrusterR"),
]


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


def reach(k=1.0):
    """The claw stretches forward and up to poke at something."""
    return {"ClawArm": (-24 * k, 0, 0), "ClawFore": (52 * k, 0, 0)}


def grab():
    """The orange pincer snaps shut on whatever it found."""
    return {"ClawGrip": (0, -24, 0)}


def steer(deg):
    return {"ThrusterL": (0, 0, deg), "ThrusterR": (0, 0, deg)}


def spin(deg):
    return {"PropL": (0, deg, 0), "PropR": (0, -deg, 0)}


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=26.0, height=3.0, target=(0, 0, 0.2), lens=50, size=(800, 560), sun=3.4, ambient=0.9)
POSE_CAMERA = dict(distance=24.0, height=6.0, target=(0, -0.3, 0.2))
POSE_TESTS = [
    ("REST", {"Root": (0, 0, 32)}),
    ("CURIOUS TILT", {"Root": (-6, 10, 28)}),
    ("CLAW REACH", pose({"Root": (0, 0, 32)}, reach())),
    ("CLAW GRAB", pose({"Root": (0, 0, 32)}, reach(), grab())),
    ("STEER", pose({"Root": (0, 0, 150)}, steer(24), spin(60))),
    ("DIVE", {"Root": (22, 0, 40)}),
]
DETAILS = [
    dict(label="DOME AND DRIVER", pose={"Root": (0, 0, 28)}, focus=(0, -2.6, 0.6), camera=dict(distance=11.0, height=1.6)),
    dict(label="HEADLIGHT EYES", pose={}, focus=(0, -1.6, 1.7), camera=dict(distance=14.0, height=1.2)),
    dict(label="CLAW", pose={"Root": (0, 0, 60)}, focus=(1.1, -5.0, -1.6), camera=dict(distance=6.5, height=0.6)),
    dict(label="THRUSTER AND PROP", pose={"Root": (0, 0, 145)}, focus=(2.9, 4.5, -0.3), camera=dict(distance=7.0, height=1.5)),
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 0.2, 0.2), camera=dict(distance=21.0, height=0.6)),
    dict(label="TOP", pose={}, focus=(0, 0.2, 0.0), camera=dict(distance=0.5, height=22.0)),
    dict(label="BELOW", pose={"Root": (0, 0, 30)}, focus=(0, 0.0, -1.0), camera=dict(distance=16.0, height=-8.0)),
    dict(label="STUDS", pose={"Root": (0, 0, -60)}, focus=(1.8, 1.5, 1.2), camera=dict(distance=6.0, height=2.0)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 0.2, 0.2), camera=dict(distance=24.0, height=0.3)),
]
HERO = dict(pose=pose({"Root": (-5, 7, 50)}, spin(20)), focus=(0, -0.5, 0.6), camera=dict(distance=20.0, height=3.6),
            phone_px=(96, 48))
FOLLOW = dict(pose={"Root": (0, 0, 180)}, focus=(0, 0, 0.3), camera=dict(distance=20.0, height=7.0))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'sub', 'frames': 4, 'hull': (0.1, 0.9), 'bulkheads': ()}
