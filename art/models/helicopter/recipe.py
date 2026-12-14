"""Helicopter, "The Hornet": a nosy, buzzing, pesky little chopper that pesters the big sharks.

PERSONALITY = "The Pest (trickster)": a hornet that won't leave you alone. It hangs nose-down over the water,
staring with two huge bug eyes, its antennae twitching forward, and darts in to sting with its searchlight.

Design (original, 2026-10-31; no real helicopter, operator or livery):
- **Signature:** a big bubble canopy split into two bulging eye-like domes of glass, with the pilot and the
  spotter sitting behind them like pupils. A black stripe runs between them like a hornet's face, two black
  sunshades rake down over them in a mischievous V, and two elbowed antennae poke forward over them.
- **Shape:** a hornet laid out as a chopper: the cabin is the yellow head, the engine housing and the cabin's
  back are the black thorax, the fat, tapering tail boom is the striped abdomen, and the boom ends in a black
  stinger fin pointing back and down, under the tail fin and the tail rotor. A chunky, toy-like four-blade
  main rotor on top, skids underneath.
- **Gear:** a glowing searchlight under the chin on its own bone (it aims), and a winch arm on the right side
  with a cable in three telescoping lengths (two bones lower it) and a striped hook ball.
- **Colours:** an original hornet livery: warm yellow and soft black, yellow rotor tips, a red sting light.
- **Surfaces:** gloss enamel on the body and fins, painted black rotor blades and skids, chrome on the
  searchlight, mast and hook, glass lenses, fabric seats. The canopy is a separate glass mesh
  (`GLASS_PARTS`), so the pilots show through it in the game.

Role (brief, 2026-10-31): a hazard to XXL-SP sharks, prey from SP when a shark breaches. Class `vehicle`
(5,000 triangles, 512² map); studs are the usual 0.12-stud size (K = 1) on shared stud tiles.

Size: 36 studs, nose to stinger 35, with the rotor 37.5 overall; the rotor is 28 across. It's sized to its
avatars: each eye dome holds a seated R6 figure (5.2 studs standing) with room above its head.

Rig: Root (origin, near the centre of mass under the mast, no weights), Body, Rotor (spins about Z), TailRotor
(spins about X), Searchlight (aims), WinchA and WinchB (each lowers one length of cable; WinchB carries the
hook). The game spins the rotors by turning their bones every frame.

Axes: the nose faces -Y, +Z is up, the left side is +X. 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import d_air_ships as kit  # noqa: E402

from studkit import geo, standin  # noqa: E402

NAME = "helicopter"
OBJECT_NAME = "Helicopter"
CLASS = "vehicle"
TEXTURE_SIZE = 512
SEED = 61
PERSONALITY = "The Pest (trickster)"

TILE = 1.7  # studs: plates about this size, each showing a patch of a shared studded tile
STUD_TILES = dict(size=TILE, parts=["yellow", "black"], variants=4, seed=SEED, ngons=True)

PALETTE = {
    "yellow": (250, 192, 38),     # warm hornet yellow
    "black": (46, 42, 48),        # soft black: lighter than the pupils and tyres so studs still show
    "trim": (40, 37, 43),         # the same black, flat, on parts too thin for studs
    "glass": (150, 190, 220),
    "glint": (255, 255, 255),
    "rotor": (40, 38, 44),
    "rotor_tip": (250, 192, 38),
    "skid": (34, 32, 38),
    "chrome": (200, 206, 214),
    "exhaust": (70, 66, 70),
    "light_search": (255, 236, 170),
    "light_red": (235, 50, 46),
    "light_green": (60, 220, 90),
    "seat": (214, 84, 52),
    "dash": (58, 60, 68),
    "hook": (226, 186, 40),
}
PALETTE_PARTS = ["trim", "glass", "glint", "rotor", "rotor_tip", "skid", "chrome", "exhaust", "light_search",
                 "light_red", "light_green", "seat", "dash", "hook"]
GLASS_PARTS = {"glass": dict(rgb=(150, 190, 225), opacity=0.32)}
GLOW_PARTS = ["light_search", "light_red", "light_green"]
GLOW_STRENGTH = 1.2

MATERIALS = {
    "yellow": "gloss", "black": "gloss", "trim": "gloss", "glint": "gloss",
    "rotor": "paint", "rotor_tip": "paint", "skid": "paint", "chrome": "chrome", "exhaust": "iron",
    "light_search": "glass", "light_red": "glass", "light_green": "glass", "seat": "fabric", "dash": "matte",
    "hook": "paint",
}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.45, 1.0), drop=0.12)
STAMPS = {
    "yellow": dict(field=dict(_FIELD, chance=0.85), alpha=(0.55, 0.85), chance=1.0, max=2,
                   kinds={"x": 2, "studs": 2, "inlet": 1}),
    "black": dict(field=dict(_FIELD, chance=0.85), alpha=(0.75, 0.95), chance=1.0, max=2,
                  kinds={"x": 2, "studs": 2, "inlet": 1}),
}

BODY = {"Body": 1.0}
MAST = (0.0, -1.0)            # the rotor mast's x, y
HUB_Z = 8.7
ROTOR_R = 14.0
TAIL_HUB = (1.35, 19.5, 6.1)
SEARCH = (0.0, -10.7, -4.75)  # the searchlight's pivot
WINCH = (-8.4, -1.6, 3.0)     # the cable leaves the pulley here

# ---------------------------------------------------------------- cabin (the hornet's head and thorax)


def _superellipse(w, top, bot, p=2.6, n=9):
    zc, hh = 0.5 * (top + bot), 0.5 * (top - bot)
    out = []
    for k in range(n):
        a = math.radians(90.0 - (k + 0.5) * 180.0 / n)
        c, s = math.cos(a), math.sin(a)
        out.append((w * abs(c) ** (2.0 / p), zc + hh * math.copysign(abs(s) ** (2.0 / p), s)))
    return out


def _cab_half(st):
    """The cabin's half section: a rounded box at the back, a tub with a wide flat floor under the canopy."""
    w, t, b, f = st["w"], st["top"], st["bot"], st["flat"]
    h = t - b
    rnd = _superellipse(w, t, b)
    flat = [(0.30 * w, t), (0.62 * w, t), (0.86 * w, t - 0.03 * h), (w, t - 0.22 * h), (w, b + 0.45 * h),
            (0.95 * w, b + 0.28 * h), (0.80 * w, b + 0.11 * h), (0.55 * w, b + 0.02 * h), (0.28 * w, b)]
    return [(r[0] * (1 - f) + q[0] * f, r[1] * (1 - f) + q[1] * f) for r, q in zip(rnd, flat)]


CAB = [  # front to back: the chin, the tub under the eyes, the step up to the roof, the thorax
    dict(y=-12.9, w=2.4, top=-2.4, bot=-3.9, flat=1.0),
    dict(y=-11.6, w=4.3, top=-1.5, bot=-4.6, flat=1.0),
    dict(y=-9.0, w=5.5, top=-1.3, bot=-5.0, flat=1.0),
    dict(y=-6.0, w=6.0, top=-1.3, bot=-5.1, flat=1.0),
    dict(y=-4.3, w=6.1, top=-1.3, bot=-5.1, flat=1.0),
    dict(y=-3.5, w=6.1, top=4.6, bot=-5.1, flat=0.0),
    dict(y=-1.0, w=5.7, top=5.0, bot=-4.7, flat=0.0),
    dict(y=1.6, w=4.9, top=4.6, bot=-3.9, flat=0.0),
    dict(y=3.6, w=3.7, top=3.8, bot=-2.7, flat=0.0),
]


def _cabin(mb):
    def part(kind, seg, st, pts):
        y = sum(p[1] for p in pts) / len(pts)
        return "yellow" if y < -3.7 else "black"

    _, rings = kit.tiled_loft(mb, CAB, _cab_half, TILE, BODY, part, caps=(False, False), name="cabin")
    kit.cap_grid(mb, rings[0], TILE, BODY, "yellow", (0, -1, 0), name="chin")  # the back end is inside the boom


EYE_C = 2.9
EYES = [((s * EYE_C, -8.9, 1.2), s * 16.0) for s in (1, -1)]
EYE_R = (3.55, 5.3, 4.05)


def _eye_axes(yaw):
    a = math.radians(yaw)
    return ((math.cos(a), math.sin(a), 0.0), (-math.sin(a), math.cos(a), 0.0), (0.0, 0.0, 1.0))


def _eye_point(c, yaw, theta, phi, lift=0.0):
    ex, ey, ez = _eye_axes(yaw)
    rx, ry, rz = EYE_R
    t, f = math.radians(theta), math.radians(phi)
    p = geo.add(c, geo.add(geo.mul(ez, rz * math.cos(t)), geo.add(geo.mul(ex, rx * math.sin(t) * math.cos(f)),
                                                                 geo.mul(ey, ry * math.sin(t) * math.sin(f)))))
    n = geo.norm(geo.add(geo.mul(ez, math.cos(t) / rz), geo.add(geo.mul(ex, math.sin(t) * math.cos(f) / rx),
                                                                geo.mul(ey, math.sin(t) * math.sin(f) / ry))))
    return geo.add(p, geo.mul(n, lift)), n


def _canopy(mb):
    """Two bulging glass eye domes over the tub, the black face stripe between them, glints, the roof."""
    for c, yaw in EYES:
        kit.ellipsoid(mb, c, EYE_R, BODY, "glass", sides=10, rings=6, axes=_eye_axes(yaw), name="eye")
        # Cartoon glints on the glass, high on the side away from the light: a wide streak and a thin one.
        for theta, phi, length, width in ((42.0, 236.0, 2.2, 0.55), (56.0, 222.0, 1.0, 0.24)):
            p, n = _eye_point(c, yaw, theta, phi, lift=0.04)
            q, _ = _eye_point(c, yaw, theta - 6.0, phi + 6.0, lift=0.04)
            u = geo.norm(geo.sub(q, p))
            u = geo.norm(geo.sub(u, geo.mul(n, geo.dot(u, n))))
            v = geo.cross(n, u)
            kit.streak(mb, p, u, v, length, width, BODY, "glint", lean=0.0, lift=0.0)
    # The face stripe: from the chin up over the brow line to the roof, between the eyes.
    path = [(0.0, -12.5, -2.3), (0.0, -11.7, -0.6), (0.0, -11.2, 1.2), (0.0, -10.4, 2.7), (0.0, -8.6, 3.7),
            (0.0, -6.3, 4.4), (0.0, -3.9, 4.9)]
    kit.sweep(mb, path, [0.55, 0.62, 0.7, 0.85, 1.05, 1.15, 1.1], 4, BODY, "trim", name="stripe")
    # The cockpit roof over the pilots' heads, between the domes' backs and the thorax.
    kit.tbox(mb, (0.0, -4.9, 4.62), (4.6, 1.5, 0.22), BODY, "black", tile=TILE, skip=("-z",), name="roof")


def _cockpit(mb):
    """What shows through the glass: a dashboard, two seats (the stand-ins sit on them)."""
    geo.box(mb, (0.0, -11.3, -1.0), ((1, 0, 0), (0, 0.6, 0.8), (0, -0.8, 0.6)), (3.4, 0.45, 0.35), BODY, "dash",
            name="dash")
    for s in (1, -1):
        geo.box(mb, (s * EYE_C, -5.6, -0.75), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (1.15, 1.0, 0.5), BODY, "seat",
                name="seat")
        geo.box(mb, (s * EYE_C, -4.5, 1.3), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (1.15, 0.28, 1.6), BODY, "seat",
                name="seat")


def _antennae(mb):
    """Two elbowed antennae from between the eyes, feeling forward like a hornet's (they're whip aerials)."""
    for s in (1, -1):
        joints = [(s * 0.55, -10.3, 3.2), (s * 0.95, -11.9, 6.3), (s * 2.5, -15.0, 5.7)]
        geo.limb(mb, joints, (0.24, 0.18, 0.13), BODY, "trim", overlap=0.12, name="antenna")
        kit.ellipsoid(mb, joints[-1], (0.45, 0.45, 0.45), BODY, "trim", sides=6, rings=3, name="antenna_tip")


def _chin(mb):
    """The searchlight under the chin, on its own bone, and two little mandible spikes either side."""
    w = {"Searchlight": 1.0}
    axis = geo.norm((0.0, -0.8, -0.6))
    kit.lathe(mb, geo.add(SEARCH, geo.mul(axis, -0.6)), axis, [(0.0, 0.55), (0.6, 0.95), (1.55, 1.05)], 8, w,
              "chrome", caps=(True, "light_search"), name="searchlight")
    geo.box(mb, geo.add(SEARCH, (0.0, 0.4, 0.45)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.5, 0.5, 0.55), w, "chrome",
            name="searchlight")
    for s in (1, -1):  # little pincers curling in under the chin
        geo.limb(mb, [(s * 1.5, -12.0, -3.7), (s * 1.45, -13.5, -3.95), (s * 0.5, -14.1, -3.6)], (0.27, 0.17, 0.05),
                 BODY, "trim", overlap=0.1, name="mandible")


HOUSING = [  # the thorax: a rounded hump on the cabin's back, under the mast
    dict(y=-3.7, w=2.5, top=6.0, bot=3.3, flat=0.0),
    dict(y=-2.3, w=3.0, top=7.0, bot=3.3, flat=0.0),
    dict(y=1.4, w=3.0, top=7.1, bot=3.3, flat=0.0),
    dict(y=3.2, w=2.3, top=6.3, bot=3.1, flat=0.0),
]


def _housing(mb):
    """The engine housing on the thorax, the mast, two exhausts and the red beacon."""
    def part(kind, seg, st, pts):
        return "exhaust" if kind == "cap" else "black"  # the front cap is the intake's dark grille

    _, rings = kit.tiled_loft(mb, HOUSING, _cab_half, TILE, BODY, part, caps=(True, False), name="housing")
    kit.cap_grid(mb, rings[-1], TILE, BODY, "black", (0, 1, 0), name="housing_back")
    kit.lathe(mb, (MAST[0], MAST[1], 6.9), (0, 0, 1), [(0.0, 0.75), (1.5, 0.55)], 6, BODY, "chrome", name="mast")
    for s in (1, -1):
        kit.lathe(mb, (s * 1.8, 2.4, 6.0), geo.norm((s * 0.5, 1.0, 0.25)), [(0.0, 0.62), (1.9, 0.62)], 6, BODY,
                  "exhaust", caps=(False, True), name="exhaust")
    geo.box(mb, (0.0, 1.4, 7.15), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.4, 0.4, 0.25), BODY, "light_red",
            name="beacon")


# ---------------------------------------------------------------- tail (the abdomen and the sting)

BOOM = [  # front to back: fat where it leaves the cabin, tapering to the tail
    dict(y=1.8, r=4.0, zc=0.4),
    dict(y=5.0, r=3.35, zc=0.95),
    dict(y=8.6, r=2.55, zc=1.55),
    dict(y=12.6, r=1.75, zc=2.15),
    dict(y=16.6, r=1.2, zc=2.6),
    dict(y=19.6, r=0.95, zc=2.75),
]
STRIPE = 2.5  # studs per band of the abdomen's stripes


def _boom_half(st):
    return _superellipse(st["r"], st["zc"] + st["r"], st["zc"] - st["r"], p=2.2, n=8)


def _boom(mb):
    def part(kind, seg, st, pts):
        if kind == "cap":
            return "black"
        y = sum(p[1] for p in pts) / len(pts)
        if y < 3.4:
            return "black"
        return "yellow" if int((y - 3.4) // STRIPE) % 2 == 0 else "black"

    kit.tiled_loft(mb, BOOM, _boom_half, TILE, BODY, part, caps=(False, True), name="boom")


def _fins(mb):
    w = lambda p, s: BODY  # noqa: E731
    # The tail fin, swept back, black with a yellow tip.
    geo.fin(mb, [dict(le=(0.0, 15.6, 2.9), te=(0.0, 20.2, 3.0), t=0.5, s=0.0),
                 dict(le=(0.0, 18.0, 6.4), te=(0.0, 20.9, 6.6), t=0.38, s=0.72),
                 dict(le=(0.0, 19.2, 8.2), te=(0.0, 21.2, 8.3), t=0.3, s=1.0)],
            w, parts=("black", "yellow"), tip_s=0.72, hint=(1, 0, 0), tile=TILE, cut_edges=True, name="tailfin")
    # The sting: a sharp black spike pointing back and down, with the red tail light at its point.
    geo.fin(mb, [dict(le=(0.0, 16.6, 2.2), te=(0.0, 20.0, 2.4), t=0.9, s=0.0),
                 dict(le=(0.0, 19.4, 0.6), te=(0.0, 21.2, 1.2), t=0.6, s=0.55),
                 dict(le=(0.0, 22.6, -1.3), te=(0.0, 22.7, -1.2), t=0.12, s=1.0)],
            w, parts=("trim", "trim"), section="diamond", hint=(1, 0, 0), name="sting")
    geo.box(mb, (0.0, 22.45, -1.15), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.22, 0.3, 0.3), BODY, "light_red",
            name="sting_light")
    # Little stabilisers either side of the boom, with the nav lights on their tips.
    for s in (1, -1):
        geo.fin(mb, [dict(le=(s * 0.6, 12.0, 2.15), te=(s * 0.6, 14.4, 2.15), t=0.35, s=0.0),
                     dict(le=(s * 3.7, 12.9, 2.3), te=(s * 3.7, 14.6, 2.3), t=0.28, s=1.0)],
                w, parts=("yellow", "yellow"), hint=(0, 0, 1), tile=TILE, cut_edges=True, name="stabiliser")
        geo.box(mb, (s * 3.85, 13.75, 2.3), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.2, 0.45, 0.22), BODY,
                "light_red" if s > 0 else "light_green", name="nav")


# ---------------------------------------------------------------- rotors

def _rotor(mb):
    w = {"Rotor": 1.0}
    hub = (MAST[0], MAST[1], HUB_Z)
    geo.box(mb, hub, ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (1.15, 1.15, 0.45), w, "chrome", name="hub")
    kit.ellipsoid(mb, geo.add(hub, (0, 0, 0.45)), (0.8, 0.8, 0.55), w, "black", sides=6, rings=3, top=0.0,
                  bottom=90.0, caps=(True, False), name="hub_cap")
    for k in range(4):
        a = math.radians(45.0 + 90.0 * k)
        d = (math.cos(a), math.sin(a), 0.0)
        root = geo.add(hub, geo.mul(d, 0.9))
        tip = geo.add(geo.add(hub, geo.mul(d, ROTOR_R)), (0.0, 0.0, -0.45))
        kit.blade(mb, root, tip, (0, 0, 1), 2.4, 2.0, 0.3, w, "rotor", tip_part="rotor_tip", tip_s=0.8,
                  twist=-6.0, name="blade")


def _tail_rotor(mb):
    w = {"TailRotor": 1.0}
    geo.box(mb, geo.add(TAIL_HUB, (-0.55, 0, 0)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.8, 0.42, 0.42), w, "chrome",
            name="tail_hub")
    for k in range(2):
        a = math.radians(30.0 + 180.0 * k)
        d = (0.0, math.cos(a), math.sin(a))
        root = geo.add(TAIL_HUB, geo.mul(d, 0.4))
        tip = geo.add(TAIL_HUB, geo.mul(d, 3.0))
        kit.blade(mb, root, tip, (1, 0, 0), 1.0, 0.8, 0.18, w, "rotor", tip_part="rotor_tip", tip_s=0.72,
                  name="tail_blade")


# ---------------------------------------------------------------- skids and winch

def _skids(mb):
    for s in (1, -1):
        x = s * 5.5
        path = [(x, -11.6, -5.9), (x, -10.7, -7.25), (x, -8.6, -7.6), (x, 4.6, -7.6), (x, 5.7, -7.25)]
        kit.sweep(mb, path, 0.4, 6, BODY, "skid", name="skid")
        for y0, top in ((-6.6, (s * 3.6, -6.6, -4.4)), (1.4, (s * 3.1, 1.4, -3.4))):
            geo.limb(mb, [top, (x, y0 + 0.2, -7.5)], (0.32, 0.3), BODY, "skid", overlap=0.15, name="strut")


def _winch(mb):
    """An arm off the right side, its pulley, and a cable in three lengths that telescope down."""
    root = (-4.5, -1.6, 3.3)
    geo.limb(mb, [root, (WINCH[0] + 0.3, WINCH[1], 3.55)], (0.35, 0.3), BODY, "trim", overlap=0.1, name="winch_arm")
    geo.box(mb, (WINCH[0], WINCH[1], 3.55), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.55, 0.65, 0.6), BODY, "yellow",
            name="pulley")
    # Three 6-stud lengths, nested at rest; letting them out 5.6 studs each leaves them overlapping.
    for k, bone in enumerate(("Body", "WinchA", "WinchB")):
        top = WINCH[2] - 0.2 - 0.1 * k
        geo.box(mb, (WINCH[0], WINCH[1], top - 3.0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
                (0.09 + 0.025 * k, 0.09 + 0.025 * k, 3.0), {bone: 1.0}, "chrome", name="cable")
    w = {"WinchB": 1.0}
    ball = (WINCH[0], WINCH[1], WINCH[2] - 6.6)
    kit.ellipsoid(mb, ball, (0.75, 0.75, 0.7), w, lambda i, j, pts: "black" if i % 2 else "hook", sides=8, rings=4,
                  name="hook_ball")
    geo.limb(mb, [geo.add(ball, (0, 0, -0.6)), geo.add(ball, (0, 0, -1.7)), geo.add(ball, (0, -0.55, -2.25)),
                  geo.add(ball, (0, -1.05, -1.8)), geo.add(ball, (0, -1.0, -1.35))], (0.2, 0.2, 0.18, 0.15, 0.1), w,
             "chrome", overlap=0.08, name="hook")


def build(mb):
    _cabin(mb)
    _canopy(mb)
    _cockpit(mb)
    _antennae(mb)
    _chin(mb)
    _housing(mb)
    _boom(mb)
    _fins(mb)
    _rotor(mb)
    _tail_rotor(mb)
    _skids(mb)
    _winch(mb)


# ---------------------------------------------------------------- stand-ins (never exported)

def preview(mb):
    # The pilot behind the left eye and the spotter behind the right: they read as the eyes' pupils.
    for s in (1, -1):
        standin.figure(mb, (s * EYE_C, -5.35, -0.25), pose="pilot", bone="Body", limbs=dict(head=(s * 8, 14)))


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -2.0, 0)),
    dict(name="Body", head=(0, 0, 0.5), tail=(0, -6.0, 0.5), parent="Root"),
    dict(name="Rotor", head=(MAST[0], MAST[1], HUB_Z), tail=(MAST[0], MAST[1], HUB_Z + 2.0), parent="Body"),
    dict(name="TailRotor", head=TAIL_HUB, tail=geo.add(TAIL_HUB, (1.5, 0, 0)), parent="Body"),
    dict(name="Searchlight", head=SEARCH, tail=geo.add(SEARCH, (0, -1.6, -1.2)), parent="Body"),
    dict(name="WinchA", head=geo.add(WINCH, (0, 0, -3.0)), tail=geo.add(WINCH, (0, 0, -5.0)), parent="Body"),
    dict(name="WinchB", head=geo.add(WINCH, (0, 0, -6.0)), tail=geo.add(WINCH, (0, 0, -8.0)), parent="Body"),
]


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


def spin(main=0.0, tail=0.0):
    return {"Rotor": (0, 0, main), "TailRotor": (tail, 0, 0)}


def winch(k):
    """Lower the hook: k = 1 lets out both telescoping lengths (11.2 studs more cable)."""
    return {"WinchA": {"loc": (0, 0, -5.6 * k)}, "WinchB": {"loc": (0, 0, -11.2 * k)}}


def aim(down=0.0, side=0.0):
    return {"Searchlight": (-down, 0, side)}


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=70.0, height=12.0, target=(0, 2.0, 0.0), lens=50, size=(800, 560), sun=3.4, ambient=0.95)
POSE_CAMERA = dict(distance=54.0, height=10.0, target=(0, 2.0, 0.0))
POSE_TESTS = [
    ("HOVER", pose({"Root": (0, 0, 35)}, spin(10, 0))),
    ("ROTORS TURNING", pose({"Root": (0, 0, 35)}, spin(55, 120))),
    ("NOSE DOWN, PESTERING", pose({"Root": (16, 0, 35)}, spin(30, 40), aim(25))),
    ("BANKING", pose({"Root": (4, -22, 35)}, spin(30, 40))),
    ("WINCH LOWERED", pose({"Root": (0, 0, 60)}, spin(20, 0), winch(1.0))),
    ("SEARCHLIGHT SWEEP", pose({"Root": (8, 0, 20)}, spin(20, 0), aim(35, 25))),
    ("FROM BELOW", pose({"Root": (-55, 0, 25)}, spin(20, 0))),
    ("BACK", pose({"Root": (0, 0, 155)}, spin(20, 0))),
]
DETAILS = [
    dict(label="FACE", pose=spin(20, 0), focus=(0, -9.0, 1.5), camera=dict(distance=30.0, height=4.0)),
    dict(label="EYES AND PILOTS", pose=pose({"Root": (0, 0, 28)}, spin(20, 0)), focus=(0, -8.0, 1.5),
         camera=dict(distance=22.0, height=7.0)),
    dict(label="SIDE", pose=pose({"Root": (0, 0, -90)}, spin(0, 0)), focus=(0, 3.5, 0.5),
         camera=dict(distance=64.0, height=2.0)),
    dict(label="TOP", pose=spin(0, 0), focus=(0, 3.0, 0.0), camera=dict(distance=1.0, height=72.0)),
    dict(label="STING AND TAIL ROTOR", pose=pose({"Root": (0, 0, -125)}, spin(0, 30)), focus=(0, 18.5, 3.0),
         camera=dict(distance=20.0, height=5.0)),
    dict(label="SEARCHLIGHT AND MANDIBLES", pose=pose({"Root": (-25, 0, 30)}, spin(20, 0)), focus=(0, -11.5, -3.5),
         camera=dict(distance=16.0, height=-1.0)),
    dict(label="WINCH AND HOOK", pose=pose({"Root": (0, 0, 70)}, spin(20, 0)), focus=(-8.4, -1.6, -1.0),
         camera=dict(distance=22.0, height=3.0)),
    dict(label="STUDS AND STRIPES", pose=pose({"Root": (0, 0, -60)}, spin(20, 0)), focus=(0, 7.5, 1.5),
         camera=dict(distance=12.0, height=4.0)),
    dict(label="ROTOR HUB", pose=pose({"Root": (0, 0, 30)}, spin(20, 0)), focus=(0, -1.0, 8.0),
         camera=dict(distance=14.0, height=5.0)),
]
HERO = dict(pose=pose({"Root": (10, 0, 38)}, spin(22, 30), aim(10)), focus=(0, 1.0, -0.6),
            camera=dict(distance=57.0, height=10.0), phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'plane', 'frames': 7, 'wings': 3}
