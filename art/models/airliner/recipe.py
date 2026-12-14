"""Airliner, "The Happy Jumbo": a chubby, cheerful passenger jet that the biggest sharks leap out of the sea for.

PERSONALITY = "The Big Cheerful Bus (sunny)": a jolly, round, toy-like plane that's happy to see everyone. Its
cockpit windows are two big friendly eyes with the pilots behind them, sparkling with glints, over a round nose
and a painted smile; it flies nose a little up with its wings spread and tipped up, like open arms.

Design (original, 2026-10-31; no real aircraft or airline, livery, registration or lettering):
- **Signature:** the face. Two tall, round-cornered windscreen panes are the eyes (see-through glass,
  `GLASS_PARTS`, so the two pilots show), each with a white glint, over a round nose with a curved blue
  smile painted under them (`kit.decal`).
- **Shape:** a fat, round fuselage about a sixth as wide as it's long, twice a real airliner's girth, a blunt
  whale's nose, a tail cone sweeping up to a tall tail. Swept wings with a kink, upturned winglets and a
  little dihedral. Two huge engines, nearly as tall as the fuselage is round, each with a spinning fan.
- **Livery:** white above and sky blue below, the blue rising on the nose; sky-blue tail, nacelles and
  winglets; an original logo on the tail: a sunny yellow fish with a dark eye. No letters or numbers.
- **Windows:** a row of rounded cabin windows down each side, each with a painted glint (decals, so they
  cost no map space), a red and a green nav light on the wingtips, a white tail light and red beacons.
- **Surfaces:** gloss paint on the body, painted wings, bright aluminium intake lips, titanium fan blades,
  dark exhausts, glass windows. The cockpit's inside is a shell that faces in, so Roblox's one-sided faces
  never show the sky through the windscreen.

Role (brief, 2026-10-31): prey from H (240-stud sharks) when they breach. Class `vehicle` (5,000 triangles,
512² map) with macro studs: K = 1.9, studs 1.9 times the usual size, on shared stud tiles 4.6 studs across.

Size: 150 studs long (the longest side), a 130-stud span with winglets, 54 tall from the engines' bottoms to
the fin tip. Its cockpit seats two R6 avatars (5.2 studs standing) behind the eye windows.

Rig: Root (origin, no weights), Body, FanL and FanR (each engine's fan and spinner turn about Y).

Axes: the nose faces -Y, +Z is up, the left side is +X. 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import d_air_ships as kit  # noqa: E402

from studkit import geo, paint, standin  # noqa: E402

NAME = "airliner"
OBJECT_NAME = "Airliner"
CLASS = "vehicle"
TEXTURE_SIZE = 512
SEED = 83
PERSONALITY = "The Big Cheerful Bus (sunny)"

K = 1.9                   # macro studs (brief): 1.9 times the usual stud
TILE = 3.4 * K / 1.4      # 4.6-stud shared tiles
STUD_TILES = dict(size=TILE, parts=["white", "blue", "wing"], variants=3, seed=SEED, ngons=True)

PALETTE = {
    "white": (244, 246, 248),
    "blue": (104, 184, 238),      # sky blue
    "wing": (206, 214, 224),
    "edge": (178, 188, 200),
    "smile": (38, 108, 186),
    "window": (36, 64, 104),
    "glint": (255, 255, 255),
    "glass": (150, 200, 235),
    "cockpit": (64, 74, 92),
    "floor": (84, 92, 108),
    "panel": (40, 44, 54),
    "seat": (66, 112, 176),
    "lip": (214, 220, 228),
    "nacelle_in": (52, 56, 66),
    "fan": (176, 182, 190),
    "spinner": (244, 246, 248),
    "exhaust": (70, 72, 80),
    "logo": (255, 200, 52),
    "logo_eye": (32, 48, 80),
    "light_red": (240, 52, 48),
    "light_green": (60, 224, 96),
    "light_white": (255, 250, 230),
}
PALETTE_PARTS = ["edge", "smile", "window", "glint", "glass", "cockpit", "floor", "panel", "seat", "lip", "nacelle_in",
                 "fan", "spinner", "exhaust", "logo", "logo_eye", "light_red", "light_green", "light_white"]
GLASS_PARTS = {"glass": dict(rgb=(160, 205, 240), opacity=0.34)}
GLOW_PARTS = ["light_red", "light_green", "light_white"]
GLOW_STRENGTH = 1.2

MATERIALS = {
    "white": "gloss", "blue": "gloss", "wing": "paint", "edge": "paint", "smile": "gloss", "window": "glass",
    "glint": "gloss", "cockpit": "matte", "floor": "fabric", "panel": "matte", "seat": "fabric", "lip": "aluminium",
    "nacelle_in": (0.6, 0.55), "fan": (0.9, 0.35), "spinner": "gloss", "exhaust": (0.75, 0.6), "logo": "gloss",
    "logo_eye": "gloss", "light_red": "glass", "light_green": "glass", "light_white": "glass",
}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.45, 1.0), drop=0.12)
_SINGLES = dict(chance=1.0, max=2, kinds={"x": 2, "studs": 3, "inlet": 2})
STAMPS = paint.scale_stamps({
    "white": dict(field=dict(_FIELD, chance=0.85), alpha=(0.35, 0.6), **_SINGLES),
    "blue": dict(field=dict(_FIELD, chance=0.85), alpha=(0.5, 0.8), **_SINGLES),
    "wing": dict(field=dict(_FIELD, chance=0.85), alpha=(0.5, 0.8), **_SINGLES),
}, K)
SHADE = paint.scale_shade(K)

BODY = {"Body": 1.0}
ENGINES = [(s * 25.0, -11.8) for s in (1, -1)]   # x, z of each engine's axis
FAN_Y = -19.4
INTAKE_Y = -21.2

# ---------------------------------------------------------------- fuselage

ANGLES = (81, 61, 41, 21, 7, -6, -24, -43, -62, -81)   # the half section, top to bottom; -6 is the colour line
NOSE_ANGLES = (81, 63, 45, 27, 10, -6, -24, -43, -62, -81)


def _half(st, angles=ANGLES):
    r, zc = st["r"], st["zc"]
    return [(r * math.cos(math.radians(a)), zc + r * math.sin(math.radians(a))) for a in angles]


MAIN = [  # the cabin and the tail cone, which sweeps up to the tail
    dict(y=-60.0, r=12.05, zc=0.0),
    dict(y=-55.0, r=12.5, zc=0.0),
    dict(y=38.0, r=12.5, zc=0.0),
    dict(y=46.0, r=11.9, zc=0.7),
    dict(y=54.0, r=10.2, zc=2.0),
    dict(y=62.0, r=7.6, zc=3.6),
    dict(y=69.0, r=4.9, zc=5.1),
    dict(y=74.0, r=2.6, zc=6.2),
    dict(y=76.0, r=1.2, zc=6.6),
]
NOSE = [  # a blunt, round, slightly droopy whale's nose
    dict(y=-75.0, r=2.4, zc=-2.6),
    dict(y=-74.2, r=5.2, zc=-2.3),
    dict(y=-72.6, r=7.6, zc=-1.8),
    dict(y=-70.4, r=9.4, zc=-1.2),
    dict(y=-67.6, r=10.7, zc=-0.6),
    dict(y=-64.2, r=11.6, zc=-0.2),
    dict(y=-60.8, r=12.1, zc=0.0),
    dict(y=-58.0, r=12.25, zc=0.0),
]


def _belly_line(y):
    """The colour line: level down the cabin, dropping down the nose so the smile sits on white."""
    if y > -56.0:
        return -1.3
    return -1.3 - 4.4 * min(1.0, (-56.0 - y) / 17.0)


def _paint_by_height(kind, seg, st, pts):
    c = geo.centroid(pts)
    if kind == "cap":
        return "white"
    return "blue" if c[2] < _belly_line(c[1]) else "white"


def _fuselage(mb):
    sts, _ = kit.tiled_loft(mb, MAIN, _half, TILE, BODY, _paint_by_height, caps=(False, True), name="fuselage")
    return sts


EYE_C = (3.9, 4.6)        # the left eye's centre in the front view (x, z)
EYE_L = kit.rounded(EYE_C, 2.6, 2.9, cut=0.42)
EYE_R = kit.rounded((-EYE_C[0], EYE_C[1]), 2.6, 2.9, cut=0.42)
SCREEN = (-9.6, -0.3, 9.6, 9.8)  # the windscreen's area in the front view: x0, z0, x1, z1


def _glint(c, length, width, angle=55.0):
    a = math.radians(angle)
    u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    hl, hw = 0.5 * length, 0.5 * width
    return [(c[0] + u[0] * sx * hl + v[0] * sy * hw, c[1] + u[1] * sx * hl + v[1] * sy * hw)
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def _nose(mb):
    """The nose, with the windscreen cut out of it as two eye-shaped glass panes in a white frame."""
    start = len(mb.faces)

    def part(kind, seg, st, pts):
        # Every front-facing face wholly inside the windscreen's area, seen from the front, is cut out and
        # rebuilt as eye glass and white frame, so the eyes land on whatever face is in front there.
        inside = all(SCREEN[0] <= p[0] <= SCREEN[2] and SCREEN[1] <= p[2] <= SCREEN[3] for p in pts)
        if kind != "cap" and inside and geo.newell(pts)[1] < -0.05:
            return "HOLE"
        return _paint_by_height(kind, seg, st, pts)

    kit.tiled_loft(mb, NOSE, lambda st: _half(st, NOSE_ANGLES), None, BODY, part, caps=(True, False), name="nose")
    nose = list(range(start, len(mb.faces)))
    hole = [fi for fi in nose if mb.parts[fi] == "HOLE"]
    x0, z0, x1, z1 = SCREEN
    frame = kit.frame_pieces([(0.0, z0), (x1, z0), (x1, z1), (0.0, z1)], EYE_L)
    frame += kit.frame_pieces([(x0, z0), (0.0, z0), (0.0, z1), (x0, z1)], EYE_R)
    kit.decal(mb, hole, [("glass", EYE_L), ("glass", EYE_R)], 0.0, BODY, axis=1, facing=0.05)
    kit.decal(mb, hole, [("white", p) for p in frame], 0.0, BODY, axis=1, facing=0.05)
    glints = []
    for s in (1, -1):
        ex, ez = s * EYE_C[0], EYE_C[1]
        glints += [("glint", _glint((ex - 1.0, ez + 1.25), 2.3, 0.66)), ("glint", _glint((ex - 0.05, ez + 1.9), 1.0, 0.28))]
    kit.decal(mb, hole, glints, 0.07, BODY, axis=1, facing=0.05)
    kit.delete_faces(mb, hole)
    # The smile, painted under the eyes on the nose's front.
    xs = [-7.2, -5.4, -3.4, -1.2, 1.2, 3.4, 5.4, 7.2]

    def mid(x):
        return -1.0 - 2.6 * (1.0 - (x / 7.2) ** 2)

    def half(x):
        return 0.16 + 0.34 * (1.0 - (x / 7.2) ** 2)

    smile = [[(x0, mid(x0) + half(x0)), (x1, mid(x1) + half(x1)), (x1, mid(x1) - half(x1)), (x0, mid(x0) - half(x0))]
             for x0, x1 in zip(xs, xs[1:])]
    kit.decal(mb, [fi for fi in range(start, len(mb.faces)) if mb.parts[fi] in ("white", "blue")],
              [("smile", p) for p in smile], 0.08, BODY, axis=1, facing=0.3)


def _cockpit(mb):
    """The inside, seen through the eye windows: an open tube facing in round the pilots and a back wall
    (nothing in front of them, so no wall crosses the view through the glass), a floor, a panel, two seats."""
    rings = []
    for st in NOSE[4:]:
        r = st["r"] * 0.94
        rings.append(kit.ring_pts((0.0, st["y"], st["zc"]), (1, 0, 0), (0, 0, 1), r, r, 10))
    kit.loft_in(mb, rings, BODY, "cockpit", caps=(False, True))
    geo.box(mb, (0.0, -64.5, -1.15), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (8.0, 6.0, 0.15), BODY, "floor", name="floor")
    geo.box(mb, (0.0, -69.4, 0.4), ((1, 0, 0), (0, 0.5, 0.866), (0, -0.866, 0.5)), (6.4, 0.9, 0.5), BODY, "panel",
            name="panel")
    for s in (1, -1):
        geo.box(mb, (s * 3.5, -64.0, -0.5), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (1.3, 1.2, 0.6), BODY, "seat",
                name="seat")
        geo.box(mb, (s * 3.5, -63.55, 1.6), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (1.3, 0.3, 2.0), BODY, "seat",
                name="seat")


def _cabin_windows(mb, faces, sts):
    ys = [st["y"] for st in sts if -55.5 < st["y"] < 38.5]
    shapes = []
    for y0, y1 in zip(ys, ys[1:]):
        y = 0.5 * (y0 + y1)
        if y < -50.0:
            continue  # the first plate behind the cockpit: no window (the door goes there)
        shapes.append(("window", kit.rounded((y, 2.95), 1.05, 1.25, cut=0.45)))
    kit.decal(mb, faces, shapes, 0.07, BODY, axis=0, facing=0.6)
    glints = [("glint", _glint((c[0] - 0.3, c[1] + 0.45), 1.15, 0.34, angle=62.0))
              for _, shape in shapes for c in [(sum(p[0] for p in shape) / 8, sum(p[1] for p in shape) / 8)]]
    kit.decal(mb, faces, glints, 0.12, BODY, axis=0, facing=0.6)


# ---------------------------------------------------------------- wings, tail and engines

def _flat_tip(part, n, c, corners):
    return "edge" if corners > 4 else part


def _wings(mb):
    w = lambda p, s: BODY  # noqa: E731
    for s in (1, -1):
        start = len(mb.faces)
        geo.fin(mb, [dict(le=(s * 9.0, -14.0, -6.2), te=(s * 9.0, 13.0, -6.2), t=2.6, s=0.0),
                     dict(le=(s * 25.0, -3.5, -4.6), te=(s * 25.0, 17.5, -4.6), t=1.8, s=0.3),
                     dict(le=(s * 63.0, 17.6, -0.9), te=(s * 63.0, 25.4, -0.9), t=0.9, s=1.0)],
                w, parts=("wing", "wing"), hint=(0, 0, 1), tile=TILE, cut_edges=True, name="wing")
        kit.repaint(mb, start, _flat_tip)
        start = len(mb.faces)
        geo.fin(mb, [dict(le=(s * 62.6, 18.2, -1.0), te=(s * 62.6, 25.4, -1.0), t=0.9, s=0.0),
                     dict(le=(s * 65.4, 23.6, 8.2), te=(s * 65.4, 27.4, 8.2), t=0.6, s=1.0)],
                w, parts=("blue", "blue"), hint=(s, 0, 0), tile=TILE, cut_edges=True, name="winglet")
        kit.repaint(mb, start, _flat_tip)
        start = len(mb.faces)
        geo.fin(mb, [dict(le=(s * 3.0, 51.5, 4.0), te=(s * 3.0, 66.0, 4.0), t=1.6, s=0.0),
                     dict(le=(s * 25.0, 63.6, 6.2), te=(s * 25.0, 71.0, 6.2), t=0.7, s=1.0)],
                w, parts=("wing", "wing"), hint=(0, 0, 1), tile=TILE, cut_edges=True, name="tailplane")
        kit.repaint(mb, start, _flat_tip)
        geo.box(mb, (s * 63.3, 22.0, -0.9), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.45, 1.2, 0.55), BODY,
                "light_red" if s > 0 else "light_green", name="nav")
    start = len(mb.faces)
    geo.fin(mb, [dict(le=(0.0, 44.0, 11.0), te=(0.0, 72.0, 8.0), t=2.2, s=0.0),
                 dict(le=(0.0, 58.5, 26.0), te=(0.0, 75.0, 26.0), t=1.5, s=0.55),
                 dict(le=(0.0, 66.5, 40.0), te=(0.0, 77.0, 40.0), t=1.0, s=1.0)],
            w, parts=("blue", "blue"), hint=(1, 0, 0), tile=TILE * 0.9, cut_edges=True, name="fin")
    kit.repaint(mb, start, _flat_tip)
    fin = list(range(start, len(mb.faces)))
    body = kit.rounded((63.5, 25.0), 5.0, 3.3, cut=0.55)  # the logo: a sunny fish with a forked tail
    kit.decal(mb, fin, [("logo", [(67.6, 25.0), (71.8, 29.4), (71.2, 25.0)]),
                        ("logo", [(67.6, 25.0), (71.2, 25.0), (71.8, 20.6)])], 0.06, BODY, axis=0, facing=0.5)
    kit.decal(mb, fin, [("logo", body)], 0.09, BODY, axis=0, facing=0.5)
    kit.decal(mb, fin, [("logo_eye", kit.rounded((60.6, 25.9), 0.8, 0.8, cut=0.4)),
                        ("logo_eye", [(64.6, 22.6), (66.4, 24.4), (66.0, 24.8), (64.2, 23.0)])], 0.12, BODY, axis=0,
              facing=0.5)


def _engine(mb, x, z, bone):
    axis = (0, 1, 0)
    prof = [(0.0, 6.2), (3.6, 6.55), (8.0, 6.45), (12.4, 6.15), (16.4, 5.6), (20.0, 4.7)]
    kit.lathe(mb, (x, INTAKE_Y, z), axis, prof, 12, BODY, "blue", caps=(False, False), name="nacelle")
    kit.annulus(mb, (x, INTAKE_Y, z), (0, -1, 0), 6.2, 5.2, 12, BODY, "lip", name="lip")
    kit.tube_in(mb, (x, INTAKE_Y, z), axis, 5.2, 2.6, 12, BODY, "nacelle_in", name="intake")
    back = kit.ring_pts((x, INTAKE_Y + 2.6, z), (1, 0, 0), (0, 0, 1), 5.2, 5.2, 12)
    kit.face(mb, back, BODY, "nacelle_in", (0, -1, 0), name="fan_back")
    end = INTAKE_Y + prof[-1][0]
    kit.annulus(mb, (x, end, z), axis, 4.7, 3.7, 12, BODY, "exhaust", name="exhaust_rim")
    kit.lathe(mb, (x, end, z), axis, [(0.0, 3.7), (5.8, 1.1)], 10, BODY, "exhaust", caps=(False, True), name="exhaust")
    w = {bone: 1.0}
    kit.lathe(mb, (x, FAN_Y - 1.9, z), axis, [(0.0, 0.25), (1.1, 1.5), (1.9, 2.1)], 6, w, "spinner",
              caps=(True, False), name="spinner")
    for k in range(6):
        a = math.radians(60.0 * k)
        d = (math.cos(a), 0.0, math.sin(a))
        t = (-math.sin(a), 0.0, math.cos(a))
        tw = math.radians(34.0)
        chord = geo.add(geo.mul(t, math.cos(tw)), (0.0, math.sin(tw), 0.0))
        n = geo.cross(d, chord)
        geo.box(mb, geo.add((x, FAN_Y, z), geo.mul(d, 3.55)), (d, chord, n), (1.6, 0.95, 0.16), w, "fan",
                name="fan")
    # The pylon up into the wing.
    kit.tbox(mb, (x, -3.6, -5.3), (0.9, 6.6, 1.2), BODY, "wing", tile=TILE, name="pylon")


def _lights(mb):
    for c, part in (((0.0, 2.0, 12.6), "light_red"), ((0.0, 6.0, -12.6), "light_red"),
                    ((0.0, 76.3, 6.6), "light_white")):
        geo.box(mb, c, ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.6, 0.6, 0.45), BODY, part, name="beacon")


def build(mb):
    start = len(mb.faces)
    sts = _fuselage(mb)
    main = list(range(start, len(mb.faces)))
    _nose(mb)
    _cockpit(mb)
    _cabin_windows(mb, main, sts)
    _wings(mb)
    for (x, z), bone in zip(ENGINES, ("FanL", "FanR")):
        _engine(mb, x, z, bone)
    _lights(mb)


# ---------------------------------------------------------------- stand-ins (never exported)

def preview(mb):
    for s in (1, -1):
        standin.figure(mb, (s * 3.5, -64.4, 0.1), pose="pilot", bone="Body", limbs=dict(head=(s * 6, -4)))


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -8.0, 0)),
    dict(name="Body", head=(0, 0, 0.0), tail=(0, -20.0, 0.0), parent="Root"),
    dict(name="FanL", head=(ENGINES[0][0], FAN_Y, ENGINES[0][1]), tail=(ENGINES[0][0], FAN_Y - 4.0, ENGINES[0][1]),
         parent="Body"),
    dict(name="FanR", head=(ENGINES[1][0], FAN_Y, ENGINES[1][1]), tail=(ENGINES[1][0], FAN_Y - 4.0, ENGINES[1][1]),
         parent="Body"),
]


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


def fans(deg):
    return {"FanL": (0, deg, 0), "FanR": (0, -deg, 0)}


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=300.0, height=50.0, target=(0, 0.0, 4.0), lens=50, size=(800, 560), sun=3.4, ambient=0.95)
POSE_CAMERA = dict(distance=225.0, height=45.0, target=(0, 0.0, 4.0))
POSE_TESTS = [
    ("CRUISE", pose({"Root": (-4, 0, 35)}, fans(10))),
    ("HAPPY CLIMB", pose({"Root": (-16, 0, 30)}, fans(25))),
    ("BANKING", pose({"Root": (-5, -26, 40)}, fans(25))),
    ("FRONT", pose({"Root": (0, 0, 0)}, fans(10))),
    ("SIDE", pose({"Root": (0, 0, -90)}, fans(10))),
    ("BACK", pose({"Root": (0, 0, 150)}, fans(10))),
    ("FROM BELOW", pose({"Root": (-60, 0, 25)}, fans(10))),
    ("TOP", pose({"Root": (90, 0, 0)}, fans(10))),
]
DETAILS = [
    dict(label="THE FACE", pose=fans(10), focus=(0, -70.0, 1.5), camera=dict(distance=40.0, height=4.0)),
    dict(label="PILOTS BEHIND THE EYES", pose={"Root": (0, 0, 25)}, focus=(0, -68.0, 3.5),
         camera=dict(distance=24.0, height=5.0)),
    dict(label="FACE 3/4", pose=pose({"Root": (-5, 0, 40)}, fans(10)), focus=(0, -62.0, 1.0),
         camera=dict(distance=70.0, height=12.0)),
    dict(label="CABIN WINDOWS", pose={"Root": (0, 0, -75)}, focus=(0, -30.0, 2.0), camera=dict(distance=40.0, height=3.0)),
    dict(label="ENGINE AND FAN", pose=pose({"Root": (0, 0, -28)}, fans(10)), focus=(25.0, -18.0, -11.8),
         camera=dict(distance=44.0, height=4.0)),
    dict(label="TAIL LOGO", pose={"Root": (0, 0, -90)}, focus=(0, 64.0, 24.0), camera=dict(distance=50.0, height=3.0)),
    dict(label="WINGLET AND NAV LIGHT", pose={"Root": (0, 0, 50)}, focus=(63.0, 22.0, 2.0),
         camera=dict(distance=34.0, height=6.0)),
    dict(label="MACRO STUDS", pose={"Root": (0, 0, -60)}, focus=(12.0, -10.0, 4.0), camera=dict(distance=18.0, height=6.0)),
    dict(label="BELLY", pose={"Root": (-50, 0, 30)}, focus=(0, 0.0, -8.0), camera=dict(distance=160.0, height=10.0)),
]
HERO = dict(pose=pose({"Root": (-6, -22, 38)}, fans(20)), focus=(0, -4.0, 2.0), camera=dict(distance=200.0, height=40.0),
            phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'plane', 'frames': 15, 'wings': 4}
