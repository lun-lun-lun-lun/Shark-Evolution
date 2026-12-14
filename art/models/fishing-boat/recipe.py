"""Fishing-boat: "The Old Tub", a stubby, rusty little trawler. XL sharks smash it; its crew are prey.

Built from what small shrimp and net trawlers are (a high bow, a wheelhouse forward, a mast with outrigger
booms, a net drum and an open working deck aft), not from any real boat, company or livery. No text.

- **One idea:** a tired old workhorse that's been fishing these waters for fifty years and looks it.
- **Signature:** the oversized wheelhouse's weary face: three front windows whose outer two droop at the
  sides, half hidden under a sagging red visor like heavy eyelids, a brass bell for a nose, and the captain
  showing through the glass at the wheel (GLASS_PARTS). A crooked radar mast leans off the roof like a
  knocked hat.
- **Shape:** stubby and chunky (32 studs by 11): a high, flared bow and a strong sheer, a deep round-bilge
  hull, a red bulwark at a stand-in's hip height, outrigger booms half raised on the main mast, a derrick
  with a winch and hook, a big net drum at the stern and a heap of green net, car tyres hung as fenders.
- **Colours:** chipped white topsides over a black boot-top and red-brown antifouling, a red bulwark, roof
  and visor, rust streaks bleeding from every scupper and the hawse pipes, a planked wooden deck, green net,
  orange buoys, black tyres, a brass bell.
- **Surfaces** (MATERIALS): paint (white, red, the visor), rust (streaks, booms, the derrick, chips), wood
  (deck planks, the gunwale cap, the wheel), glass (the wheelhouse front, see-through), rubber (tyres), fabric
  (net, ropes), plastic (buoys), brass (the bell, the wheel's hub), steel (hook, mast, radar), matte
  antifouling.
- **Personality** (PERSONALITY): weary, grumbly but dependable: droopy window eyes under a heavy brow, a
  crooked mast, wrinkles of rust.

Rig: Root (no weights); Boat (everything and the crew stand-ins); Radar, the scanner on the crooked mast,
which spins; BoomL and BoomR, the outriggers, hinged at the mast so they lower to fish; Hook, swinging from
the derrick; NetDrum, which turns.

Size (brief): 32 studs long and 11 wide, the wheelhouse 8.5 by 7.4 and 7.4 high inside, for 5.2-stud stand-ins.
CLASS vehicle: 5,000 triangles (model and glass) and a 512² map; the hull, bulwark, roof and deck planks share
stud tiles (TILE). Axes: the bow faces -Y, +Z is up, the waterline is z = 0, port (left) is +X. 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import b_surface as kit  # noqa: E402

from studkit import geo, standin  # noqa: E402

NAME = "fishing-boat"
OBJECT_NAME = "OldTub"
CLASS = "vehicle"
TEXTURE_SIZE = 512
SEED = 47

PERSONALITY = ("The Old Tub: a weary, grumbly but dependable old trawler: drooping window eyes under a heavy "
               "red visor, a brass-bell nose, a crooked mast like a knocked hat, and wrinkles of rust")

TILE = 1.8
STUD_TILES = dict(size=TILE, parts=["white", "red", "bottom", "deck_a", "deck_b", "net"], variants=3, seed=47)

PALETTE = {
    "white": (232, 226, 208),        # old white paint, yellowed
    "red": (186, 48, 40),
    "bottom": (128, 52, 40),         # red-brown antifouling
    "boot": (36, 34, 36),
    "deck_a": (170, 122, 76),        # weathered planks
    "deck_b": (154, 108, 66),
    "cap": (120, 84, 56),            # the gunwale's wooden cap
    "transom": (226, 220, 202),
    "hull_end": (226, 220, 202),
    "rust": (156, 84, 40),
    "rust_dark": (112, 58, 34),
    "chip": (150, 146, 136),         # primer showing through
    "scupper": (40, 36, 34),
    "glass": (180, 214, 222),        # see-through, GLASS_PARTS
    "glint": (240, 248, 250),
    "interior": (54, 50, 48),
    "console": (92, 64, 44),
    "wheel": (150, 98, 52),
    "brass": (214, 168, 64),
    "door": (150, 40, 34),
    "porthole": (40, 60, 70),
    "mast": (196, 192, 182),
    "radar": (236, 234, 226),
    "antenna": (40, 40, 44),
    "lamp": (255, 238, 180),
    "nav_red": (230, 50, 40),
    "nav_green": (60, 200, 90),
    "boom": (150, 92, 52),           # rusty steel
    "rope": (196, 178, 132),
    "winch": (150, 44, 36),
    "drum": (74, 70, 68),
    "hook": (170, 174, 180),
    "net": (64, 150, 84),
    "buoy": (250, 118, 30),
    "tyre": (32, 32, 34),
}
PALETTE_PARTS = sorted(set(PALETTE) - set(STUD_TILES["parts"]))
GLASS_PARTS = {"glass": dict(rgb=(190, 220, 228), opacity=0.25)}
GLOW_PARTS = ["lamp", "nav_red", "nav_green"]
GLOW_STRENGTH = 0.45

MATERIALS = {
    "white": "paint", "red": "paint", "bottom": (0.0, 0.85), "boot": "paint", "deck_a": "wood", "deck_b": "wood",
    "cap": "wood", "transom": "paint", "hull_end": "paint", "rust": "rust", "rust_dark": "rust", "chip": "rust",
    "scupper": "iron", "glass": "glass", "glint": "gloss", "interior": "matte", "console": "wood", "wheel": "wood",
    "brass": "brass", "door": "paint", "porthole": "glass", "mast": "steel", "radar": "paint", "antenna": "steel",
    "lamp": "glass", "nav_red": "glass", "nav_green": "glass", "boom": "rust", "rope": "fabric", "winch": "paint",
    "drum": "iron", "hook": "steel", "net": "fabric", "buoy": "plastic", "tyre": "rubber",
}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.4, 0.9), drop=0.2)
STAMPS = {
    "white": dict(field=dict(_FIELD, chance=0.7), alpha=(0.45, 0.75), chance=0.6, max=2,
                  kinds=dict(slash=2, x=1, zigzag=1), params=dict(slash=dict(depth=0.3), x=dict(depth=0.28))),
    "red": dict(field=dict(_FIELD, chance=0.8), alpha=(0.55, 0.85), chance=0.4, kinds=dict(slash=1),
                params=dict(slash=dict(depth=0.3))),
    "deck_a": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.6), alpha=(0.5, 0.8), chance=0.5,
                   kinds=dict(slash=2, inlet=1), params=dict(slash=dict(depth=0.3))),
    "deck_b": dict(field=dict(_FIELD, fill=(0.3, 0.7), chance=0.6), alpha=(0.5, 0.8), chance=0.5,
                   kinds=dict(slash=2, inlet=1), params=dict(slash=dict(depth=0.3))),
    "bottom": dict(chance=0.9, max=2, kinds=dict(inlet=2, x=1), alpha=(0.55, 0.85), params=dict(x=dict(depth=0.25))),
    # The net's mesh: a full field of dark squares on the green (a stud field painted in its own colour).
    "net": dict(field=dict(size=0.14, gap=0.09, chance=1.0, color=(28, 76, 44))),
}

BOAT = {"Boat": 1.0}

# ---------------------------------------------------------------- the hull

BOW_Y, STERN_Y = -16.0, 16.0
BEAM = 5.5          # half beam
BULWARK = 1.5       # the gunwale above the deck: a stand-in's hip is 2 up


def half_beam(y):
    if y < -4.0:
        f = (y + 4.0) / (BOW_Y + 4.0)
        return max(0.15, BEAM * math.sqrt(max(0.0, 1.0 - f ** 2.4)))
    if y > 8.0:
        return BEAM - 0.5 * (y - 8.0) / (STERN_Y - 8.0)
    return BEAM


def deck_z(y):
    """The deck's height: level aft, sweeping up into the high bow."""
    return 2.0 + 1.7 * max(0.0, (-2.0 - y) / 14.0) ** 1.7


def keel_z(y):
    return -2.6 + 2.3 * max(0.0, (-8.0 - y) / 8.0) ** 1.5


N_DECK = 8          # planks across the deck


def hull_ring(y):
    hw, zd, zk = half_beam(y), deck_z(y), keel_z(y)
    zg = zd + BULWARK + 0.5 * max(0.0, (-8.0 - y) / 8.0)
    inner = max(hw - 0.3, 0.3 * hw)
    port = [(0.0, zk), (0.32 * hw, 0.92 * zk), (0.62 * hw, 0.62 * zk), (0.82 * hw, 0.30 * zk), (0.97 * hw, 0.0),
            (hw, 0.5), (hw, 0.5 + 0.5 * (zd - 0.5)), (hw, zd), (1.03 * hw, zg), (inner, zg), (inner, zd)]
    deck = [(inner * (1.0 - 2.0 * k / N_DECK), zd) for k in range(1, N_DECK)]
    star = [(-x, z) for x, z in reversed(port[1:])]
    return [(x, y, z) for x, z in port + deck + star]


# Edge j of a ring (from the keel up the port side, across the deck, down the starboard side):
_PORT = ["bottom", "bottom", "bottom", "bottom", "boot", "white", "white", "red", "cap", "red"]
EDGE_PARTS = _PORT + ["deck_a" if k % 2 == 0 else "deck_b" for k in range(N_DECK)] + list(reversed(_PORT))


def _hull(mb):
    ys = [BOW_Y, -15.7, -15.2, -14.5, -13.6, -12.5]
    y = -11.0
    while y < STERN_Y - 0.5:
        ys.append(y)
        y += 1.7
    ys.append(STERN_Y)
    rings = [hull_ring(y) for y in ys]
    geo.loft(mb, rings, lambda p, i: BOAT,
             lambda i, j, q: ("hull_end" if i == 0 else "transom") if j == -1 else EDGE_PARTS[j],
             caps=(True, True), name="hull")


def side_x(y, z, side):
    """The topsides' x at (y, z), between the boot-top and the deck line (they're upright there)."""
    return side * (half_beam(y) + 0.02)


def _weathering(mb):
    """Rust streaks bleeding from the scuppers and hawse pipes, and chips of primer on the paint."""
    for side in (1, -1):
        out = (side, 0.0, 0.0)
        for y, length, w0 in ((-12.0, 2.6, 0.42), (-6.0, 1.6, 0.3), (-1.5, 1.4, 0.26), (3.0, 1.7, 0.34),
                              (7.5, 1.2, 0.24), (11.5, 1.6, 0.3)):
            top = deck_z(y) + 0.02
            pts, widths = [], []
            for k in range(5):
                f = k / 4.0
                z = top - f * min(length, top - 0.55)
                wob = 0.08 * math.sin(3.1 * y + 4.0 * f)
                pts.append((side_x(y + wob, z, side) + side * 0.01, y + wob, z))
                widths.append(w0 * (1.0 - 0.75 * f))
            kit.streak(mb, pts, widths, BOAT, "rust" if y % 2 else "rust_dark", out)
            # the scupper (or the hawse pipe at the bow) the rust bleeds from
            c = (side_x(y, top, side) + side * 0.02, y, top + 0.28)
            if y < -10:
                kit.torus(mb, c, out, 0.3, 0.09, BOAT, lambda i, j: "scupper", n=6, m=4)
            else:
                kit.cut_box(mb, c, ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.04, 0.32, 0.14), BOAT, "scupper")
        for y, z, s in ((-9.0, 1.3, 0.36), (-4.5, 0.9, 0.28), (5.5, 1.5, 0.3), (9.5, 1.0, 0.24), (-13.2, 2.4, 0.3)):
            c = (side_x(y, z, side) + side * 0.015, y, z)
            pts = [geo.add(c, (0.0, dy * s, dz * s)) for dy, dz in ((-1.0, -0.3), (0.2, -0.8), (1.0, 0.1),
                                                                     (0.3, 0.7), (-0.6, 0.6))]
            mb.face([mb.vert(p, BOAT) for p in pts], "chip", outward=out, prism="chip")


# ---------------------------------------------------------------- the wheelhouse

WH_X, WH_Y0, WH_Y1 = 3.7, -9.5, -1.0
WH_FLOOR, WH_ROOF = 2.6, 10.0
WIN_Z0 = 5.5
# x0, x1, the top at x0 and at x1: the outer eyes droop toward the sides, the middle one is narrow
WINDOWS = [(-3.35, -1.05, 7.5, 9.0), (-0.8, 0.8, 8.7, 8.7), (1.05, 3.35, 9.0, 7.5)]


def _wall(mb, a, b, c, d, part, n):
    kit.tiled_quad(mb, a, b, c, d, TILE, BOAT, part, n)


def _wheelhouse(mb):
    X, y0, y1, z0, z1 = WH_X, WH_Y0, WH_Y1, 1.8, WH_ROOF
    # Sides and back.
    for s in (1, -1):
        _wall(mb, (s * X, y0, z0), (s * X, y1, z0), (s * X, y1, z1), (s * X, y0, z1), "white", (s, 0, 0))
    _wall(mb, (-X, y1, z0), (X, y1, z0), (X, y1, z1), (-X, y1, z1), "white", (0, 1, 0))
    # The front: a band under the windows, posts between them, and lids over them that droop at the sides.
    _wall(mb, (X, y0, z0), (-X, y0, z0), (-X, y0, WIN_Z0), (X, y0, WIN_Z0), "white", (0, -1, 0))
    posts = [(-X, -3.35), (-1.05, -0.8), (0.8, 1.05), (3.35, X)]
    for xa, xb in posts:
        _wall(mb, (xb, y0, WIN_Z0), (xa, y0, WIN_Z0), (xa, y0, z1), (xb, y0, z1), "white", (0, -1, 0))
    for xa, xb, ta, tb in WINDOWS:
        _wall(mb, (xb, y0, tb), (xa, y0, ta), (xa, y0, z1), (xb, y0, z1), "white", (0, -1, 0))
        pane = [(xb, y0 + 0.05, WIN_Z0), (xa, y0 + 0.05, WIN_Z0), (xa, y0 + 0.05, ta), (xb, y0 + 0.05, tb)]
        mb.face([mb.vert(p, BOAT) for p in pane], "glass", outward=(0, -1, 0), prism="glass")
        # a glint across each pane, kept off the captain's face
        gx0, gx1 = xa + 0.15 * (xb - xa), xa + 0.42 * (xb - xa)
        pts = [(gx0, y0 - 0.01, WIN_Z0 + 0.35), (gx1, y0 - 0.01, WIN_Z0 + 1.25)]
        kit.streak(mb, pts, 0.18, BOAT, "glint", (0, -1, 0))
    # The roof slab, and the sagging visor over the windows: the heavy lids.
    kit.cut_box(mb, (0.0, 0.5 * (y0 + y1), z1 + 0.18), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (X + 0.3, 0.5 * (y1 - y0) + 0.3, 0.18),
                BOAT, lambda f, i, j: "red", tile=TILE)
    rings = []
    for k in range(7):
        x = -X - 0.25 + (2 * X + 0.5) * k / 6
        droop = 1.05 * (abs(x) / X) ** 2
        zt = 9.45 - droop
        rings.append([(x, y0 + 0.05, zt + 0.16), (x, y0 - 1.2, zt - 0.42), (x, y0 - 1.2, zt - 0.58),
                      (x, y0 + 0.05, zt)])
    geo.loft(mb, rings, lambda p, i: BOAT, lambda i, j, q: "red", caps=(True, True), name="visor")
    # Inside: dark walls, ceiling and floor behind the glass; the console and the ship's wheel.
    zi = WH_FLOOR
    for a, b, c, d, n in (((-X + 0.15, y1 - 0.15, zi), (X - 0.15, y1 - 0.15, zi), (X - 0.15, y1 - 0.15, z1 - 0.1),
                           (-X + 0.15, y1 - 0.15, z1 - 0.1), (0, -1, 0)),
                          ((X - 0.15, y0, zi), (X - 0.15, y1, zi), (X - 0.15, y1, z1 - 0.1), (X - 0.15, y0, z1 - 0.1),
                           (-1, 0, 0)),
                          ((-X + 0.15, y1, zi), (-X + 0.15, y0, zi), (-X + 0.15, y0, z1 - 0.1),
                           (-X + 0.15, y1, z1 - 0.1), (1, 0, 0)),
                          ((-X, y0, z1 - 0.1), (X, y0, z1 - 0.1), (X, y1, z1 - 0.1), (-X, y1, z1 - 0.1), (0, 0, -1)),
                          ((-X, y0, zi), (X, y0, zi), (X, y1, zi), (-X, y1, zi), (0, 0, 1))):
        mb.face([mb.vert(p, BOAT) for p in (a, b, c, d)], "interior", outward=n, prism="interior")
    kit.cut_box(mb, (0.0, y0 + 0.75, zi + 1.15), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (1.7, 0.4, 1.15), BOAT,
                "console")
    wc = WHEEL_C
    kit.torus(mb, wc, (0, 1, 0), 1.12, 0.09, BOAT, lambda i, j: "wheel", n=10, m=4)
    for k in range(4):
        a = math.pi * k / 4.0
        d = (math.cos(a), 0.0, math.sin(a))
        kit.tube(mb, [geo.add(wc, geo.mul(d, -1.5)), geo.add(wc, geo.mul(d, 1.5))], 0.06, BOAT, "wheel", m=4)
    kit.lathe(mb, geo.add(wc, (0, -0.12, 0)), geo.add(wc, (0, 0.2, 0)), [(0.0, 0.22), (1.0, 0.22)], BOAT,
              lambda i, j: "brass", n=6, hint=(0, 0, 1))
    # Doors in the sides and the back, each a stand-in's size, with portholes.
    for s in (1, -1):
        door = [(s * (X + 0.03), y, z) for y, z in ((-4.9, 2.1), (-3.1, 2.1), (-3.1, 7.4), (-4.9, 7.4))]
        mb.face([mb.vert(p, BOAT) for p in door], "door", outward=(s, 0, 0), prism="door")
        port = kit.ring((s * (X + 0.05), -4.0, 6.3), (0, 1, 0), (0, 0, 1), 0.45, n=8)
        mb.face([mb.vert(p, BOAT) for p in port], "porthole", outward=(s, 0, 0), prism="door")
        nav = (s * (X + 0.12), -8.6, 8.9)
        kit.cut_box(mb, nav, ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.1, 0.3, 0.22), BOAT,
                    "nav_red" if s > 0 else "nav_green")
    door = [(x, WH_Y1 + 0.03, z) for x, z in ((1.0, 2.0), (-1.0, 2.0), (-1.0, 7.3), (1.0, 7.3))]
    mb.face([mb.vert(p, BOAT) for p in door], "door", outward=(0, 1, 0), prism="door")
    # The brass bell under the middle window: the face's nose.
    kit.cut_box(mb, (0.0, y0 - 0.25, 5.25), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.12, 0.25, 0.08), BOAT, "brass")
    kit.lathe(mb, (0.0, y0 - 0.45, 5.2), (0.0, y0 - 0.45, 4.35),
              [(0.0, 0.12), (0.25, 0.25), (0.75, 0.33), (1.0, 0.44)], BOAT, lambda i, j: "brass", n=8,
              hint=(0, 1, 0))
    # A searchlight on the roof's front corner.
    kit.lathe(mb, (-2.6, y0 + 0.6, z1 + 0.75), (-2.6, y0 - 0.1, z1 + 0.75), [(0.0, 0.3), (0.8, 0.36), (1.0, 0.36)],
              BOAT, lambda i, j: "lamp" if (j == -1 and i > 0) else "mast", n=8)
    kit.cut_box(mb, (-2.6, y0 + 0.35, z1 + 0.5), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.12, 0.12, 0.2), BOAT, "mast")


WHEEL_C = (0.0, WH_Y0 + 0.95, WH_FLOOR + 2.7)


# ---------------------------------------------------------------- masts, booms, derrick, winch and drum

RADAR_BASE = (0.9, -4.3, WH_ROOF + 0.36)
RADAR_TOP = (2.05, -4.05, WH_ROOF + 4.7)        # the mast leans to port: crooked
MAST = (0.0, 1.2)                               # the main mast's foot (x, y)
MAST_TOP = 15.5
HINGE_Z = 4.3
BOOM_LEN, BOOM_RISE = 13.0, 52.0                 # the outriggers, half raised


def boom_tip(s):
    a = math.radians(BOOM_RISE)
    return (s * (0.35 + BOOM_LEN * math.cos(a)), MAST[1], HINGE_Z + BOOM_LEN * math.sin(a))


DERRICK_TIP = (0.0, 7.6, 9.6)
HOOK_TOP = (0.0, 7.6, 9.3)
HOOK_C = (0.0, 7.6, 4.4)
DRUM_C = (0.0, 12.6, 2.0 + 1.75)


def _rigging(mb):
    # The crooked radar mast, its scanner on a pedestal, and a bent whip aerial.
    kit.tube(mb, [RADAR_BASE, RADAR_TOP], 0.15, BOAT, "mast", m=4)
    radar = {"Radar": 1.0}
    kit.cut_box(mb, geo.add(RADAR_TOP, (0, 0, 0.18)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.25, 0.25, 0.2), radar, "antenna")
    kit.cut_box(mb, geo.add(RADAR_TOP, (0, 0, 0.5)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (1.7, 0.16, 0.16), radar, "radar")
    kit.tube(mb, [geo.add(RADAR_TOP, (0, 0, -1.2)), geo.add(RADAR_TOP, (-0.2, 0.0, 1.0)),
                  geo.add(RADAR_TOP, (-0.75, 0.0, 1.9)), geo.add(RADAR_TOP, (-1.6, -0.1, 2.25))], 0.05, BOAT,
             "antenna", m=3)
    # The main mast, a crosstree, the outrigger booms with their stays, and a buoy hanging off each tip.
    foot = (MAST[0], MAST[1], 1.9)
    top = (MAST[0], MAST[1], MAST_TOP)
    kit.tube(mb, [foot, top], 0.26, BOAT, "mast", m=4)
    kit.tube(mb, [(-1.4, MAST[1], MAST_TOP - 1.6), (1.4, MAST[1], MAST_TOP - 1.6)], 0.12, BOAT, "mast", m=4)
    for s, bone in ((1, "BoomL"), (-1, "BoomR")):
        w = {bone: 1.0}
        hinge = (s * 0.35, MAST[1], HINGE_Z)
        tip = boom_tip(s)
        kit.tube(mb, [hinge, tip], 0.17, w, "boom", m=4)
        kit.cut_box(mb, hinge, ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.3, 0.3, 0.3), BOAT, "winch")
        kit.tube(mb, [top, tip], 0.035, lambda p, i: BOAT if i == 0 else w, "rope", m=3)
        line_end = geo.add(tip, (0, 0, -3.2))
        kit.tube(mb, [tip, line_end], 0.03, w, "rope", m=3)
        kit.lathe(mb, geo.add(line_end, (0, 0, -0.95)), line_end, [(0.0, 0.14), (0.2, 0.42), (0.8, 0.42), (1.0, 0.14)],
                  w, lambda i, j: "buoy", n=6)
    # The derrick off the mast's back, its cable and the hook.
    kit.tube(mb, [(0.0, MAST[1] + 0.2, 4.6), DERRICK_TIP], 0.16, BOAT, "boom", m=4)
    kit.tube(mb, [(0.0, MAST[1] + 0.2, MAST_TOP - 2.2), DERRICK_TIP], 0.035, BOAT, "rope", m=3)
    hw = {"Hook": 1.0}
    kit.tube(mb, [HOOK_TOP, geo.add(HOOK_C, (0, 0, 0.5))], 0.04, lambda p, i: BOAT if i == 0 else hw, "hook", m=3)
    kit.cut_box(mb, geo.add(HOOK_C, (0, 0, 0.45)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.18, 0.12, 0.2), hw, "hook")
    kit.tube(mb, [geo.add(HOOK_C, (0, 0, 0.3)), geo.add(HOOK_C, (0, 0, -0.35)), geo.add(HOOK_C, (0, 0.28, -0.6)),
                  geo.add(HOOK_C, (0, 0.55, -0.3)), geo.add(HOOK_C, (0, 0.5, -0.05))], 0.09, hw, "hook", m=4)
    # The winch at the mast's foot, its drum wound with cable.
    wc = (0.0, MAST[1] + 1.7, 2.75)
    kit.lathe(mb, geo.add(wc, (-0.9, 0, 0)), geo.add(wc, (0.9, 0, 0)),
              [(0.0, 0.55), (0.1, 0.55), (0.12, 0.42), (0.88, 0.42), (0.9, 0.55), (1.0, 0.55)], BOAT,
              lambda i, j: "drum" if i == 2 else "winch", n=8, hint=(0, 1, 0))
    for s in (1, -1):
        kit.cut_box(mb, geo.add(wc, (s * 1.05, 0, -0.2)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.12, 0.6, 0.6), BOAT,
                    "winch")


def _net_drum(mb):
    w = {"NetDrum": 1.0}
    c = DRUM_C
    kit.lathe(mb, geo.add(c, (-2.5, 0, 0)), geo.add(c, (2.5, 0, 0)),
              [(0.0, 1.6), (0.04, 1.6), (0.05, 1.25), (0.275, 1.27), (0.5, 1.25), (0.725, 1.27), (0.95, 1.25),
               (0.96, 1.6), (1.0, 1.6)], w,
              lambda i, j: "net" if 2 <= i <= 5 else "winch", n=10, hint=(0, 1, 0))
    for s in (1, -1):  # the stands
        kit.cut_box(mb, geo.add(c, (s * 2.75, 0.0, -0.9)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.18, 0.55, 0.95),
                    BOAT, "winch")
        kit.lathe(mb, geo.add(c, (s * 2.55, 0, 0)), geo.add(c, (s * 2.95, 0, 0)), [(0.0, 0.3), (1.0, 0.3)], BOAT,
                  lambda i, j: "drum", n=6, hint=(0, 1, 0))


def _net_heap(mb):
    """A lumpy heap of green net on the port side of the working deck, buoys tangled in it."""
    base = (2.6, 7.4, deck_z(7.4) - 0.05)
    rows = kit.lathe(mb, base, geo.add(base, (0, 0, 1.5)),
                     [(0.0, (2.2, 1.7)), (0.35, (2.0, 1.55)), (0.65, (1.4, 1.1)), (0.88, (0.7, 0.6)), (1.0, 0.2)],
                     BOAT, lambda i, j: "net", n=9, caps=(False, True), phase=0.3)
    for i, row in enumerate(rows[1:-1], start=1):
        for k, vi in enumerate(row):
            x, y, z = mb.verts[vi]
            h = math.sin(7.3 * k + 2.9 * i) * 0.5 + math.sin(3.7 * k * i) * 0.3
            mb.verts[vi] = (x + 0.18 * h, y + 0.15 * math.cos(5.1 * k + i), z + 0.16 * h)
    for dx, dy, dz in ((0.9, -0.7, 1.15), (-0.8, 0.5, 0.9), (0.1, 0.9, 1.35)):
        c = geo.add(base, (dx, dy, dz))
        kit.lathe(mb, geo.add(c, (0, 0, -0.4)), geo.add(c, (0, 0, 0.4)),
                  [(0.0, 0.12), (0.25, 0.36), (0.75, 0.36), (1.0, 0.12)], BOAT, lambda i, j: "buoy", n=6)


def _tyres(mb):
    for s in (1, -1):
        for y in (-6.5, 0.5, 7.0):
            c = (s * (half_beam(y) + 0.33), y, deck_z(y) - 0.55)
            kit.torus(mb, c, (s, 0, 0), 0.55, 0.26, BOAT, lambda i, j: "tyre", n=8, m=4, rz=0.3)
            kit.tube(mb, [geo.add(c, (0, 0, 0.75)), (s * (half_beam(y) + 0.05), y, deck_z(y) + BULWARK + 0.05)],
                     0.04, BOAT, "rope", m=3)


# ---------------------------------------------------------------- the crew

CAPTAIN = dict(pose="stand", yaw=0.0, limbs=dict(right_arm=(66, -6), left_arm=(66, -6), head=(0, -6)))
HAND_POSE = dict(pose="stand", yaw=180.0, limbs=dict(body=(-14, 0), right_arm=(58, -8), left_arm=(58, -8),
                                                    right_leg=(14, 0), left_leg=(-10, 0)))
DECKHAND_AT = (-1.2, 9.6, 2.0)


def _hauled_net(mb):
    """The net running from the drum into the deckhand's hands."""
    fr = kit.figure_frames(DECKHAND_AT, **HAND_POSE)
    hands = [kit.limb_point(fr[k], (0, 0, -1.7)) for k in ("right_arm", "left_arm")]
    grip = geo.lerp(hands[0], hands[1], 0.5)
    under = geo.add(DRUM_C, (-1.2, -1.1, -1.0))
    kit.tube(mb, [geo.lerp(under, grip, t / 4.0) for t in range(5)], 0.24, BOAT, "net", m=4)
    drop = geo.add(grip, (0.9, -0.8, -1.3))
    kit.tube(mb, [grip, geo.lerp(grip, drop, 0.5), drop, geo.lerp(drop, (0.2, 8.2, 2.1), 0.5), (0.2, 8.2, 2.1)], 0.2,
             BOAT, "net", m=4)


def build(mb):
    _hull(mb)
    _weathering(mb)
    _wheelhouse(mb)
    _rigging(mb)
    _net_drum(mb)
    _net_heap(mb)
    _tyres(mb)
    _hauled_net(mb)


PREVIEW_PALETTE = {"captain": (44, 58, 92), "oilskin": (250, 200, 40), "bib": (40, 92, 60)}


def preview(mb):
    standin.figure(mb, (0.0, WH_Y0 + 2.6, WH_FLOOR), bone="Boat", torso_part="captain", **CAPTAIN)
    standin.figure(mb, DECKHAND_AT, bone="Boat", torso_part="oilskin", legs_part="bib", **HAND_POSE)


# ---------------------------------------------------------------- rig

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -4.0, 0)),
    dict(name="Boat", head=(0, 0, 0), tail=(0, -6.0, 0), parent="Root"),
    dict(name="Radar", head=RADAR_TOP, tail=geo.add(RADAR_TOP, (0, 0, 1.0)), parent="Boat"),
    dict(name="BoomL", head=(0.35, MAST[1], HINGE_Z), tail=boom_tip(1), parent="Boat"),
    dict(name="BoomR", head=(-0.35, MAST[1], HINGE_Z), tail=boom_tip(-1), parent="Boat"),
    dict(name="Hook", head=HOOK_TOP, tail=HOOK_C, parent="Boat"),
    dict(name="NetDrum", head=DRUM_C, tail=geo.add(DRUM_C, (1.5, 0, 0)), parent="Boat"),
]


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

HERO_ROOT = {"Root": (0, 0, 35)}
CAMERA = dict(distance=62.0, height=20.0, target=(0, 0.0, 4.0), lens=50, size=(800, 560), sun=3.4, ambient=0.95)
POSE_CAMERA = dict(distance=62.0, height=18.0, target=(0, 0.0, 5.0))
POSE_TESTS = [
    ("STEAMING HOME", HERO_ROOT),
    ("BOOMS DOWN, FISHING", pose(HERO_ROOT, {"BoomL": (0, 48, 0), "BoomR": (0, -48, 0)})),
    ("ROLLING IN A SWELL", pose(HERO_ROOT, {"Boat": (-5, 9, 0)})),
    ("RADAR AND HOOK SWINGING", pose(HERO_ROOT, {"Radar": (0, 0, 70), "Hook": (0, 18, 0), "NetDrum": (60, 0, 0)})),
]
DETAILS = [
    dict(label="THE WEARY FACE", pose={"Root": (0, 0, 12)}, focus=(0.0, WH_Y0, 7.2),
         camera=dict(distance=26.0, height=2.5)),
    dict(label="THE CAPTAIN AT THE WHEEL", pose={"Root": (0, 0, 0)}, focus=(0.0, WH_Y0, 7.0),
         camera=dict(distance=9.0, height=0.6)),
    dict(label="STERN: NET DRUM AND DECKHAND", pose={"Root": (0, 0, 215)}, focus=(0.0, 10.0, 4.0),
         camera=dict(distance=24.0, height=11.0)),
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0.0, 0.0, 5.0), camera=dict(distance=60.0, height=2.0)),
    dict(label="RUST, TYRES AND BOW", pose={"Root": (0, 0, 62)}, focus=(-4.5, -9.0, 1.8),
         camera=dict(distance=18.0, height=3.0)),
    dict(label="CROOKED MAST AND RADAR", pose={"Root": (0, 0, 25)}, focus=geo.lerp(RADAR_BASE, RADAR_TOP, 0.6),
         camera=dict(distance=16.0, height=3.0)),
    dict(label="FROM ABOVE", pose={"Root": (0, 0, 90)}, focus=(0.0, 0.0, 2.0), camera=dict(distance=1.0, height=62.0)),
    dict(label="FROM BELOW (THE SHARK'S VIEW)", pose={"Root": (0, 0, 90)}, focus=(0.0, 0.0, 0.0),
         camera=dict(distance=1.0, height=-62.0)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0.0, 0.0, 4.0),
         camera=dict(distance=60.0, height=0.3)),
]
HERO = dict(pose=HERO_ROOT, focus=(0.0, 0.0, 5.0), camera=dict(distance=58.0, height=19.0), phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'boat'}
