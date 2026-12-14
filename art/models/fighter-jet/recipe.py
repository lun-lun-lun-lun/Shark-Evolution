"""Fighter jet, "The Hotshot": a cocky, aggressive little fighter that hunts the giant sharks from the sky.

PERSONALITY = "The Hotshot (ace)": a show-off ace in mirrored aviator shades. It struts: chin up, wings
banked, afterburners lit, grinning a painted shark's grin with an angry painted eye above it.

Design (original, 2026-10-31; no real aircraft, air force, squadron or marking):
- **Signature:** shark-mouth nose art, the one place a painted face belongs: a red mouth outlined in black
  with a zip of white teeth, curling up at the corner into a grin, and an angry eye under a hard brow,
  painted on both sides of the nose (`kit.decal`: flat plates laid on the nose's facets, no map space).
- **Face:** the big gold-tinted bubble canopy reads as mirrored aviator shades, with the pilot behind it.
- **Shape:** an exaggerated toy fighter: a long pointed nose with a pitot spike, sharp chines down its sides,
  boxy intakes, short chunky swept wings, twin tails canted out in a V, tailplanes, and two fat engine nozzles
  glowing inside. Missiles on pylons under each wing and on the wingtip rails.
- **Colours:** two-tone grey, a darker blue-grey above the chines and light grey below, a dark radome and
  anti-glare panel, red tail tips. Red stays in the tail tips and the nose art.
- **Surfaces:** satin military paint, gloss red tips, burnt-metal nozzles, white painted missiles with dark
  seekers, a gold glass canopy (`GLASS_PARTS`), glowing burners.

Role (brief, 2026-10-31): a hazard to SP-SPL sharks (fires missiles), prey from SPL when a shark breaches.
The missile it fires is the separate `missile` model; these are its load. Class `vehicle` (5,000 triangles,
512² map), the usual 0.12-stud studs (K = 1) on shared stud tiles.

Size: 46 studs nose to nozzles (the pitot spike adds 1.5), a 33-stud span with the wingtip missiles, 13 tall.
The cockpit seats one R6 avatar (5.2 studs standing) with its head under the bubble.

Rig: Root (origin, no weights), Body, Canopy (slides back to open; it carries the glass mesh and its frames),
Burner (both afterburner flames: parked inside the nozzles, slid out 6 studs to light them).

Axes: the nose faces -Y, +Z is up, the left side is +X. 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import d_air_ships as kit  # noqa: E402

from studkit import geo, standin  # noqa: E402

NAME = "fighter-jet"
OBJECT_NAME = "FighterJet"
CLASS = "vehicle"
TEXTURE_SIZE = 512
SEED = 73
PERSONALITY = "The Hotshot (ace)"

TILE = 2.2
STUD_TILES = dict(size=TILE, parts=["top", "belly", "dark", "red"], variants=3, seed=SEED, ngons=True)

PALETTE = {
    "top": (84, 96, 114),         # darker blue-grey above the chines
    "belly": (188, 196, 206),     # light grey below
    "dark": (54, 60, 72),         # radome, anti-glare panel
    "red": (214, 48, 44),         # tail tips
    "red_flat": (206, 46, 42),
    "edge": (110, 122, 138),
    "intake": (22, 24, 30),
    "canopy": (236, 190, 90),
    "frame": (48, 52, 60),
    "nozzle": (86, 82, 84),
    "nozzle_in": (40, 36, 40),
    "burner": (255, 150, 60),
    "flame": (255, 196, 90),
    "missile": (232, 234, 236),
    "missile_tip": (58, 62, 70),
    "missile_band": (226, 170, 40),
    "pylon": (92, 100, 112),
    "nose_line": (26, 24, 30),
    "nose_mouth": (176, 30, 40),
    "nose_tooth": (250, 250, 244),
    "nose_eye": (250, 250, 244),
    "nose_pupil": (22, 20, 26),
    "seat": (60, 60, 66),
}
PALETTE_PARTS = ["red_flat", "edge", "intake", "canopy", "frame", "nozzle", "nozzle_in", "burner", "flame", "missile", "missile_tip",
                 "missile_band", "pylon", "nose_line", "nose_mouth", "nose_tooth", "nose_eye", "nose_pupil", "seat"]
GLASS_PARTS = {"canopy": dict(rgb=(240, 196, 96), opacity=0.42)}
GLOW_PARTS = ["burner", "flame"]
GLOW_STRENGTH = 1.4

MATERIALS = {
    "top": (0.0, 0.55), "belly": (0.0, 0.55), "dark": (0.0, 0.6), "red": "gloss", "red_flat": "gloss",
    "edge": (0.0, 0.55), "intake": "matte",
    "frame": "paint", "nozzle": (0.85, 0.45), "nozzle_in": (0.7, 0.6), "burner": "glass", "flame": "glass",
    "missile": "paint", "missile_tip": "glass", "missile_band": "paint", "pylon": "paint",
    "nose_line": "paint", "nose_mouth": "gloss", "nose_tooth": "gloss", "nose_eye": "gloss", "nose_pupil": "gloss",
    "seat": "fabric",
}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.45, 1.0), drop=0.12)
_SINGLES = dict(chance=1.0, max=2, kinds={"x": 3, "studs": 2, "inlet": 2, "slash": 1})
STAMPS = {
    "top": dict(field=dict(_FIELD, chance=0.8), alpha=(0.6, 0.9), **_SINGLES),
    "belly": dict(field=dict(_FIELD, chance=0.8), alpha=(0.4, 0.65), **_SINGLES),
    "dark": dict(field=dict(_FIELD, chance=0.8), alpha=(0.75, 0.95), **_SINGLES),
    "red": dict(field=dict(_FIELD, chance=0.9), alpha=(0.6, 0.85), **_SINGLES),
}

BODY = {"Body": 1.0}
CANOPY_C = (0.0, -8.4, 1.3)
CANOPY_R = (2.65, 6.3, 3.05)
NOZZLES = [(s * 1.95, 0.05) for s in (1, -1)]  # x, z of each engine
NOZZLE_END = 22.8
BURN = 6.0  # how far the flames slide out when lit

# ---------------------------------------------------------------- fuselage


def _jet_half(st):
    """A chined section: a rounded spine, a sharp chine at zc, a flatter belly."""
    w, t, b, zc = st["w"], st["top"], st["bot"], st["zc"]
    ht, hb = t - zc, zc - b
    return [(0.30 * w, t), (0.64 * w, t - 0.10 * ht), (0.90 * w, zc + 0.38 * ht), (w, zc),
            (0.90 * w, zc - 0.32 * hb), (0.68 * w, b + 0.14 * hb), (0.32 * w, b)]


FUSE = [  # nose to tail; the top drops to the canopy's sill under the bubble, then rises into the spine
    dict(y=-23.0, w=0.42, top=0.42, bot=-0.40, zc=0.0),
    dict(y=-21.4, w=1.15, top=0.95, bot=-0.95, zc=-0.05),
    dict(y=-19.0, w=1.85, top=1.42, bot=-1.42, zc=-0.1),
    dict(y=-16.2, w=2.4, top=1.78, bot=-1.75, zc=-0.1),
    dict(y=-14.2, w=2.65, top=1.62, bot=-1.85, zc=-0.1),
    dict(y=-10.0, w=3.15, top=1.42, bot=-2.0, zc=0.0),
    dict(y=-6.0, w=3.6, top=1.42, bot=-2.1, zc=0.0),
    dict(y=-3.0, w=4.3, top=2.05, bot=-2.1, zc=0.0),
    dict(y=0.5, w=4.8, top=2.4, bot=-2.0, zc=0.0),
    dict(y=6.0, w=5.0, top=2.3, bot=-1.9, zc=0.0),
    dict(y=12.0, w=4.8, top=2.05, bot=-1.8, zc=0.0),
    dict(y=17.0, w=4.3, top=1.8, bot=-1.7, zc=0.0),
    dict(y=20.0, w=3.9, top=1.6, bot=-1.6, zc=0.0),
]


def _fuselage(mb):
    def part(kind, seg, st, pts):
        y = sum(p[1] for p in pts) / len(pts)
        if kind == "cap":
            return "dark" if y < 0 else "belly"
        if y < -21.3:
            return "dark"  # the radome
        upper = kind == "top" or (kind == "side" and seg <= 2)
        if upper and -17.4 < y < -14.0:
            return "dark"  # the anti-glare panel in front of the canopy
        return "top" if upper else "belly"

    start = len(mb.faces)
    _, rings = kit.tiled_loft(mb, FUSE, _jet_half, TILE, BODY, part, caps=(True, False), name="fuselage")
    kit.cap_grid(mb, rings[-1], TILE, BODY, "belly", (0, 1, 0), name="tail_cap")
    return list(range(start, len(mb.faces)))


def _nose_art(mb, faces):
    """The shark's grin and angry eye, painted on both sides of the nose."""
    up = [(-21.6, 0.25), (-20.2, 0.22), (-18.4, 0.18), (-16.4, 0.12), (-14.8, 0.1), (-14.2, 0.16)]
    lo = [(-21.6, -0.45), (-20.2, -1.0), (-18.4, -1.22), (-16.4, -1.02), (-14.8, -0.55), (-14.2, -0.28)]
    corner = (-13.35, 0.55)

    def band(grow):
        pieces = []
        for (y0, u0), (y1, u1), (_, l0), (_, l1) in zip(up, up[1:], lo, lo[1:]):
            pieces.append([(y0 - grow, u0 + grow), (y1, u1 + grow), (y1, l1 - grow), (y0 - grow, l0 - grow)])
        y, u = up[-1]
        pieces.append([(y, u + grow), (corner[0] + grow * 1.5, corner[1] + grow * 0.8), (y, lo[-1][1] - grow)])
        return pieces

    def zu(y):
        for (y0, a), (y1, b) in zip(up, up[1:]):
            if y0 <= y <= y1:
                return a + (b - a) * (y - y0) / (y1 - y0)
        return up[-1][1]

    def zl(y):
        for (y0, a), (y1, b) in zip(lo, lo[1:]):
            if y0 <= y <= y1:
                return a + (b - a) * (y - y0) / (y1 - y0)
        return lo[-1][1]

    teeth = []
    for k, yc in enumerate((-21.05, -19.95, -18.85, -17.75, -16.65, -15.6, -14.65)):
        w, h = 0.96 - 0.055 * k, 0.66 - 0.04 * k
        teeth.append([(yc - w / 2, zu(yc - w / 2) + 0.02), (yc + w / 2, zu(yc + w / 2) + 0.02), (yc, zu(yc) - h)])
    for k, yc in enumerate((-20.5, -19.4, -18.3, -17.2, -16.1, -15.1)):
        w, h = 0.92 - 0.06 * k, 0.62 - 0.045 * k
        teeth.append([(yc + w / 2, zl(yc + w / 2) - 0.02), (yc - w / 2, zl(yc - w / 2) - 0.02), (yc, zl(yc) + h)])
    eye = [(-17.45, 0.78), (-16.95, 0.57), (-16.1, 0.62), (-15.7, 0.9), (-16.15, 1.16), (-17.05, 1.1)]
    pupil = [(-17.15, 0.7), (-16.62, 0.66), (-16.58, 1.04), (-17.1, 1.08)]
    brow = [(-17.95, 1.02), (-15.45, 1.38), (-15.5, 1.62), (-17.95, 1.26)]
    kit.decal(mb, faces, [("nose_line", p) for p in band(0.13)], 0.03, BODY)
    kit.decal(mb, faces, [("nose_mouth", p) for p in band(0.0)], 0.055, BODY)
    kit.decal(mb, faces, [("nose_tooth", t) for t in teeth], 0.08, BODY)
    ec = (sum(p[0] for p in eye) / len(eye), sum(p[1] for p in eye) / len(eye))
    kit.decal(mb, faces, [("nose_line", [(ec[0] + (y - ec[0]) * 1.22, ec[1] + (z - ec[1]) * 1.35) for y, z in eye])],
              0.03, BODY)
    kit.decal(mb, faces, [("nose_eye", eye), ("nose_line", brow)], 0.055, BODY)
    kit.decal(mb, faces, [("nose_pupil", pupil)], 0.08, BODY)


def _pitot(mb):
    kit.lathe(mb, (0.0, -22.9, 0.0), (0, -1, 0), [(0.0, 0.16), (2.1, 0.07)], 4, BODY, "dark", name="pitot")


# ---------------------------------------------------------------- canopy (the aviator shades)

def _canopy(mb):
    w = {"Canopy": 1.0}
    kit.ellipsoid(mb, CANOPY_C, CANOPY_R, w, "canopy", sides=12, rings=7, name="canopy")
    cx, cy, cz = CANOPY_C
    rx, ry, rz = CANOPY_R
    for y in (-13.2, -4.4):  # the windscreen hoop and the rear hoop, on the bubble
        k = math.sqrt(max(0.0, 1.0 - ((y - cy) / ry) ** 2))
        path = [(rx * k * 1.03 * math.cos(math.radians(a)), y, cz + rz * k * 1.03 * math.sin(math.radians(a)))
                for a in range(-8, 189, 39)]
        kit.sweep(mb, path, 0.17, 4, w, "frame", name="hoop")
    # The sills either side, and the pilot's seat and headrest under the bubble.
    for s in (1, -1):
        geo.box(mb, (s * 2.35, -8.4, 1.38), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.3, 5.0, 0.16), BODY, "frame",
                name="sill")
    geo.box(mb, (0.0, -7.25, 1.9), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (1.1, 0.35, 1.7), BODY, "seat", name="seat")


def _intakes(mb):
    """Boxy intakes on the sides under the wing roots, their mouths dark, raked back at the top."""
    for s in (1, -1):
        x0, x1 = s * 2.9, s * 5.05  # the inner wall is inside the fuselage
        top, bot = 0.75, -1.95
        yf, yt, yb = -9.0, -7.9, 1.0  # the mouth is raked back at the top
        a, b, c, d = (x1, yf, bot), (x1, yt, top), (x1, yb, top), (x1, yb, bot)
        a0, b0, c0, d0 = (x0, yf, bot), (x0, yt, top), (x0, yb, top), (x0, yb, bot)
        nu, nv, nw = kit.pieces(yb - yf, TILE), kit.pieces(top - bot, TILE), kit.pieces(abs(x1 - x0), TILE)
        kit.grid_quad(mb, a, d, c, b, nu, nv, BODY, "belly", (s, 0, 0), name="intake")
        kit.grid_quad(mb, b0, c0, c, b, nu, nw, BODY, "top", (0, 0, 1), name="intake")
        kit.grid_quad(mb, a0, d0, d, a, nu, nw, BODY, "belly", (0, 0, -1), name="intake")
        kit.face(mb, [a, b, b0, a0], BODY, "intake", (0, -1, 0.3), name="intake_mouth")


# ---------------------------------------------------------------- wings and tails

def _two_tone(part, n, c, corners):
    if corners > 4:
        return "edge"  # the tip cap: a long thin strip, flat grey rather than a stretched stud tile
    if part in ("top", "belly"):
        return "top" if n[2] > 0.05 else "belly"
    return part


def _red_tip(part, n, c, corners):
    return "red_flat" if corners > 4 else part


def _wings(mb):
    w = lambda p, s: BODY  # noqa: E731
    for s in (1, -1):
        start = len(mb.faces)
        geo.fin(mb, [dict(le=(s * 3.6, -5.6, -0.25), te=(s * 3.6, 9.4, -0.25), t=1.35, s=0.0),
                     dict(le=(s * 9.6, 0.4, -0.25), te=(s * 9.6, 10.2, -0.25), t=0.95, s=0.5),
                     dict(le=(s * 15.4, 6.0, -0.25), te=(s * 15.4, 11.0, -0.25), t=0.6, s=1.0)],
                w, parts=("top", "top"), hint=(0, 0, 1), tile=TILE * 0.8, cut_edges=True, name="wing")
        kit.repaint(mb, start, _two_tone)
        # Tailplanes, swept, low at the back.
        start = len(mb.faces)
        geo.fin(mb, [dict(le=(s * 3.4, 12.6, -0.3), te=(s * 3.4, 19.6, -0.3), t=0.8, s=0.0),
                     dict(le=(s * 10.4, 17.8, -0.3), te=(s * 10.4, 21.2, -0.3), t=0.45, s=1.0)],
                w, parts=("top", "top"), hint=(0, 0, 1), tile=TILE * 0.8, cut_edges=True, name="tailplane")
        kit.repaint(mb, start, _two_tone)
        # Twin tails canted out in a V, red at the tips.
        start_tail = len(mb.faces)
        lean = math.radians(22.0)
        out = (s * math.sin(lean), 0.0, math.cos(lean))
        base = (s * 2.3, 0.0, 1.6)
        geo.fin(mb, [dict(le=geo.add(base, (0, 9.6, 0)), te=geo.add(base, (0, 18.8, 0)), t=0.75, s=0.0),
                     dict(le=geo.add(base, geo.add((0, 14.2, 0), geo.mul(out, 5.6))),
                          te=geo.add(base, geo.add((0, 19.6, 0), geo.mul(out, 5.6))), t=0.55, s=0.7),
                     dict(le=geo.add(base, geo.add((0, 16.4, 0), geo.mul(out, 8.4))),
                          te=geo.add(base, geo.add((0, 20.3, 0), geo.mul(out, 8.4))), t=0.45, s=1.0)],
                w, parts=("top", "red"), tip_s=0.7, hint=(s * math.cos(lean), 0, -math.sin(lean)),
                tile=TILE * 0.85, cut_edges=True, name="tail")
        kit.repaint(mb, start_tail, _red_tip)


# ---------------------------------------------------------------- engines

def _engines(mb):
    for x, z in NOZZLES:
        c = (x, 17.6, z)
        kit.lathe(mb, c, (0, 1, 0), [(0.0, 1.5), (3.6, 1.55), (NOZZLE_END - 17.6, 1.7)], 10, BODY,
                  lambda i, j, pts: "nozzle" if j % 2 == 0 else "nozzle_in", caps=(False, False), name="nozzle")
        end = (x, NOZZLE_END, z)
        kit.annulus(mb, end, (0, 1, 0), 1.7, 1.22, 10, BODY, "nozzle", name="nozzle_rim")
        kit.tube_in(mb, (x, NOZZLE_END - 1.1, z), (0, 1, 0), 1.22, 1.1, 10, BODY, "nozzle_in", name="nozzle_wall")
        disc = kit.ring_pts((x, NOZZLE_END - 1.1, z), (1, 0, 0), (0, 0, 1), 1.22, 1.22, 10)
        kit.face(mb, disc, BODY, "burner", (0, 1, 0), name="burner")
        # The afterburner flame, parked inside the engine until the Burner bone slides it out.
        kit.lathe(mb, (x, NOZZLE_END - 1.0 - BURN, z), (0, 1, 0), [(0.0, 1.05), (1.6, 0.95), (5.6, 0.12)], 8,
                  {"Burner": 1.0}, "flame", caps=(True, False), name="flame")


def _missile(mb, nose, length=8.2, r=0.46):
    kit.lathe(mb, nose, (0, 1, 0), [(0.0, 0.07), (0.7, 0.34), (1.25, r)], 6, BODY, "missile_tip",
              caps=(True, False), name="missile")
    kit.lathe(mb, geo.add(nose, (0, 1.25, 0)), (0, 1, 0), [(0.0, r), (0.55, r), (length - 1.25, r)], 6,
              BODY, lambda i, j, pts: "missile_band" if i == 0 else "missile", name="missile")
    tail = geo.add(nose, (0, length - 0.9, 0))
    for axes in (((1, 0, 0), (0, 1, 0), (0, 0, 1)), ((0, 0, 1), (0, 1, 0), (1, 0, 0))):
        geo.box(mb, tail, axes, (1.05, 0.65, 0.05), BODY, "missile_tip", name="missile_fin")


def _stores(mb):
    for s in (1, -1):
        for x, y in ((8.2, -0.6), (12.1, 2.6)):
            geo.box(mb, (s * x, y + 4.4, -1.05), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.22, 2.2, 0.55), BODY, "pylon",
                    name="pylon")
            _missile(mb, (s * x, y, -1.95))
        geo.box(mb, (s * 15.5, 8.3, -0.25), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.22, 2.6, 0.25), BODY, "pylon",
                name="rail")
        _missile(mb, (s * 15.95, 4.0, -0.25))


def build(mb):
    faces = _fuselage(mb)
    _nose_art(mb, faces)
    _pitot(mb)
    _canopy(mb)
    _intakes(mb)
    _wings(mb)
    _engines(mb)
    _stores(mb)


# ---------------------------------------------------------------- stand-ins (never exported)

def preview(mb):
    standin.figure(mb, (0.0, -8.1, -0.15), pose="pilot", bone="Body", limbs=dict(head=(0, -6)))


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -3.0, 0)),
    dict(name="Body", head=(0, 0, 0.0), tail=(0, -8.0, 0.0), parent="Root"),
    dict(name="Canopy", head=(0, -4.4, 1.4), tail=(0, -12.0, 1.4), parent="Body"),
    dict(name="Burner", head=(0, NOZZLE_END, 0.0), tail=(0, NOZZLE_END + 3.0, 0.0), parent="Body"),
]


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


def burn(on=True):
    return {"Burner": {"loc": (0, BURN if on else 0.0, 0)}}


def canopy_open(k=1.0):
    return {"Canopy": {"loc": (0, 4.6 * k, 1.1 * k)}}


# ---------------------------------------------------------------- sheets

CAMERA = dict(distance=80.0, height=12.0, target=(0, 0.0, 0.5), lens=50, size=(800, 560), sun=3.4, ambient=0.95)
POSE_CAMERA = dict(distance=72.0, height=12.0, target=(0, 0.0, 0.5))
POSE_TESTS = [
    ("CRUISE", pose({"Root": (0, 0, 35)})),
    ("AFTERBURNER", pose({"Root": (0, 0, 150)}, burn())),
    ("SHOWING OFF: BANK", pose({"Root": (-8, -38, 30)}, burn())),
    ("DIVE ON A SHARK", pose({"Root": (25, 0, 30)}, burn())),
    ("CANOPY OPEN", pose({"Root": (0, 0, 35)}, canopy_open())),
    ("FROM BELOW", pose({"Root": (-60, 0, 20)})),
    ("SIDE", pose({"Root": (0, 0, -90)})),
    ("TOP", pose({"Root": (90, 0, 0)})),
]
DETAILS = [
    dict(label="NOSE ART", pose={"Root": (0, 0, -70)}, focus=(0, -17.5, 0.0), camera=dict(distance=16.0, height=1.5)),
    dict(label="THE GRIN, HEAD ON", pose={"Root": (0, 0, -22)}, focus=(0, -18.0, 0.2),
         camera=dict(distance=17.0, height=2.0)),
    dict(label="PILOT IN THE SHADES", pose={"Root": (0, 0, 35)}, focus=(0, -8.4, 2.0),
         camera=dict(distance=17.0, height=6.0)),
    dict(label="NOZZLES", pose={"Root": (0, 0, 160)}, focus=(0, 21.0, 0.3), camera=dict(distance=16.0, height=3.0)),
    dict(label="AFTERBURNERS LIT", pose=pose({"Root": (0, 0, 125)}, burn()), focus=(0, 22.0, 0.3),
         camera=dict(distance=26.0, height=5.0)),
    dict(label="MISSILES ON PYLONS", pose={"Root": (-25, 0, 40)}, focus=(10.0, 4.0, -1.5),
         camera=dict(distance=22.0, height=2.0)),
    dict(label="TWIN TAILS", pose={"Root": (0, 0, 145)}, focus=(0, 16.0, 5.0), camera=dict(distance=24.0, height=6.0)),
    dict(label="STUDS AND PLATES", pose={"Root": (0, 0, 30)}, focus=(4.5, 2.0, 1.6), camera=dict(distance=9.0, height=4.0)),
    dict(label="FRONT", pose={}, focus=(0, -4.0, 1.5), camera=dict(distance=60.0, height=6.0)),
]
HERO = dict(pose=pose({"Root": (-7, -24, 38)}, burn()), focus=(0, 1.5, 0.5), camera=dict(distance=58.0, height=11.0),
            phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'plane', 'frames': 9, 'wings': 4}
