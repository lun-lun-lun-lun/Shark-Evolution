"""Shark-cage: "Shark Tours", a cheerful cage-diving catamaran and its chewed shark cage. L sharks crush the
cage; XL sharks smash the boat.

Built from what cage-diving tour boats are (a twin-hulled day boat with a cabin, a shaded rear deck and a stern
A-frame that lowers a surface cage), not from any real boat, company or livery. No text: the hull's logo is a
plain fin shape.

- **One idea:** a sunny tour boat whose shark cage has clearly been bitten, hard, and they still lower it.
- **Signature:** the galvanised cage hanging from the stern A-frame on two cables, its back face caved in by a
  bite: a crescent of bars bent inward, one bar snapped, a dented rail, bright tooth gouges on the frame and a
  shark's tooth left wedged in the bars. Yellow floats on top, a viewing slot round three sides at the
  watchers' eye level.
- **Shape:** chunky like a toy: two stubby white hulls with a teal stripe, an oversized cabin with a raked
  windscreen of two big rounded windows under a visor (its face: wide-eyed and cheerful), a striped awning
  with a scalloped valance over the rear deck, life rings on the cabin, rails at a stand-in's hip height, a
  trampoline net between the bows, the A-frame and winch at the stern.
- **Colours:** white hulls and cabin, a teal stripe and trim, light grey non-skid deck, navy antifouling
  below the waterline, coral-and-white awning, orange-and-white life rings, galvanised grey cage with yellow
  floats.
- **Surfaces** (MATERIALS): gloss fibreglass hulls, cabin and trim; matte non-skid deck and antifouling;
  glass windows with painted-on cartoon glints (strips laid on them, since a painted glint would repeat on
  every pane); chrome rails and A-frame rams; painted steel A-frame and winch; iron drum; steel cables;
  galvanised cage (part metal, rough); plastic floats and life rings; fabric awning and trampoline.
- **Personality** (PERSONALITY): sunny and a little reckless: round friendly windows, a party-hat awning, and
  a cage that's been chewed.

Rig: Root (no weights); Boat (everything on the boat, and the crew and tourist stand-ins); Davit, the A-frame,
hinged at the deck so it can tilt the cage in and out; Cage, a child of Davit with its head at the A-frame's
sheaves, so rotating it swings the cage like a pendulum and moving it down lowers it (the cables stretch:
their top ends ride Davit, their bottom ends Cage); Winch, the drum, which spins. The watchers in the cage
ride Cage.

Exports: shark-cage.fbx is everything; shark-cage_boat.fbx the boat and cables, and shark-cage_cage.fbx the
cage alone, both with the rig, so the game can hang, swing, crush or drop the cage on its own.

Size (brief): the boat is 30 studs long and 13 wide, the cage 7 tall, 6 wide and 3.6 deep, for 5.2-stud
stand-ins. CLASS vehicle: 5,000 triangles and a 512² map; the big white, grey, navy and teal plates share stud
tiles (TILE). Axes: the bow faces -Y, +Z is up, the waterline is z = 0, port (left) is +X. 1 unit = 1 stud.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import b_surface as kit  # noqa: E402

from studkit import geo, standin  # noqa: E402

NAME = "shark-cage"
OBJECT_NAME = "SharkTours"
CLASS = "vehicle"
TEXTURE_SIZE = 512
SEED = 43

PERSONALITY = ("Shark Tours: a sunny, slightly reckless tour boat: two big round windows under a visor, a "
               "striped party-hat awning, and a shark cage that has clearly been chewed")

TILE = 1.8
STUD_TILES = dict(size=TILE, parts=["hull", "hull_bottom", "deck", "stripe"], variants=4, seed=43)

PALETTE = {
    "hull": (244, 244, 238),         # white gloss fibreglass
    "hull_end": (236, 236, 230),
    "hull_bottom": (36, 54, 84),     # navy antifouling
    "stripe": (28, 160, 160),        # teal
    "logo": (28, 160, 160),
    "deck": (206, 212, 214),         # light grey non-skid
    "under": (226, 228, 224),
    "trim": (28, 150, 150),
    "window": (40, 82, 104),         # dark sea-green glass
    "glint": (240, 250, 255),
    "door": (28, 140, 140),
    "rail": (210, 216, 222),
    "ring_orange": (250, 116, 40),
    "ring_white": (246, 244, 236),
    "awning_a": (238, 92, 78),       # coral
    "awning_b": (250, 246, 236),
    "valance": (238, 92, 78),
    "valance_tip": (250, 246, 236),
    "net": (24, 96, 104),
    "davit": (28, 150, 150),
    "ram": (210, 216, 222),
    "sheave": (60, 64, 72),
    "winch": (28, 150, 150),
    "drum": (70, 74, 82),
    "cable": (170, 176, 184),
    "cage": (176, 182, 186),         # galvanised steel
    "cage_bar": (168, 174, 178),
    "cage_floor": (96, 102, 108),
    "float": (250, 204, 40),
    "scratch": (236, 240, 244),      # bright gouges through the zinc
    "tooth": (248, 246, 236),
    "light": (255, 236, 170),
}
PALETTE_PARTS = sorted(set(PALETTE) - set(STUD_TILES["parts"]))
GLOW_PARTS = ["light"]
GLOW_STRENGTH = 0.5

GALVANISED = (0.8, 0.55)
MATERIALS = {
    "hull": "gloss", "hull_end": "gloss", "hull_bottom": (0.0, 0.8), "stripe": "gloss", "logo": "gloss",
    "deck": "matte", "under": "gloss", "trim": "gloss", "window": "glass", "glint": "gloss", "door": "paint",
    "rail": "chrome", "ring_orange": "plastic", "ring_white": "plastic", "awning_a": "fabric",
    "awning_b": "fabric", "valance": "fabric", "valance_tip": "fabric", "net": "fabric",
    "davit": "paint", "ram": "chrome", "sheave": "steel", "winch": "paint", "drum": "iron", "cable": "steel",
    "cage": GALVANISED, "cage_bar": GALVANISED, "cage_floor": "iron", "float": "plastic", "scratch": "chrome",
    "tooth": "shell", "light": "glass",
}

_FIELD = dict(size=0.12, gap=0.05, fill=(0.4, 0.9), drop=0.15)
STAMPS = {
    "hull": dict(field=dict(_FIELD, chance=0.8), alpha=(0.45, 0.75), chance=0.4, kinds=dict(x=1, inlet=1),
                 params=dict(x=dict(depth=0.28))),
    "deck": dict(field=dict(_FIELD, fill=(0.5, 1.0), chance=1.0), alpha=(0.55, 0.85)),
    "stripe": dict(field=dict(_FIELD, chance=0.7), alpha=(0.55, 0.85)),
    "hull_bottom": dict(chance=0.9, max=2, kinds=dict(inlet=1), alpha=(0.6, 0.9)),
}

BOAT, DAVIT, CAGE, WINCH = {"Boat": 1.0}, {"Davit": 1.0}, {"Cage": 1.0}, {"Winch": 1.0}

# ---------------------------------------------------------------- the hulls

HULL_X, HULL_HW = 4.6, 1.7         # each hull's centre line and half width
BOW_Y, STERN_Y = -15.0, 14.5
DECK_Z = 2.2                        # the deck's top, amidships
BRIDGE_Y0 = -11.0                   # where the bridge deck between the hulls starts


def sheer(y):
    """The deck edge's height: level aft, rising toward the bows."""
    f = max(0.0, (-4.0 - y) / (-4.0 - BOW_Y))
    return DECK_Z + 0.9 * f * f


def hull_half(y):
    """Half width and keel depth at y: full aft, narrowing to the bow's point."""
    f = max(0.0, (-6.0 - y) / (-6.0 - BOW_Y))
    hw = HULL_HW * math.sqrt(max(0.0, 1.0 - f ** 2.2)) if f > 0 else HULL_HW
    keel = -1.5 + 1.3 * f ** 1.6   # the forefoot rises toward the stem
    return max(hw, 0.12), keel


def hull_ring(y, xc):
    hw, keel = hull_half(y)
    zd = sheer(y)
    side = [(hw, zd), (hw, zd - 0.45), (0.99 * hw, zd - 1.05), (0.95 * hw, 0.0), (0.6 * hw, (keel - 0.0) * 0.62),
            (0.0, keel)]
    pts = [(xc + x, y, z) for x, z in side] + [(xc - x, y, z) for x, z in reversed(side[:-1])]
    return pts + [(xc, y, zd)]   # a point on the top's middle, so the foredeck's plates fit the tiles


def _hulls(mb):
    ys = [BOW_Y, -14.6, -14.0, -13.2, -12.2]
    y = -10.4
    while y < STERN_Y - 1e-6:
        ys.append(y)
        y += TILE * 0.95
    ys.append(STERN_Y)
    ys = sorted(set(round(v, 3) for v in ys))
    for xc in (HULL_X, -HULL_X):
        rings = [hull_ring(y, xc) for y in ys]

        def part(i, j, pts, ys=ys):
            if j == -1:
                return "hull_end"
            k = j if j < 5 else 9 - j          # the same band on both sides of the hull
            if j >= 10:
                # the hull's top: under the bridge deck aft, the foredeck in front of it
                return "deck" if ys[i] < BRIDGE_Y0 else None
            return ("hull", "stripe", "hull", "hull_bottom", "hull_bottom")[k]

        geo.loft(mb, rings, lambda p, i: BOAT, part, caps=(True, True), name="hull")
        # The logo: a plain teal fin shape on each hull's outer bow, above the stripe.
        s = 1 if xc > 0 else -1
        y0 = -11.4
        x = xc + s * (hull_half(y0)[0] + 0.02)
        fin = [(x, y0 + 0.8, sheer(y0) - 0.48), (x, y0 - 0.9, sheer(y0) - 0.48), (x, y0 + 0.35, sheer(y0) + 0.75)]
        if s < 0:
            fin.reverse()
        mb.face([mb.vert(p, BOAT) for p in fin], "logo", outward=(s, 0, 0), prism="logo")


def _bridge_deck(mb):
    x0, x1, y0, y1, z = -6.3, 6.3, BRIDGE_Y0, STERN_Y, DECK_Z + 0.02
    kit.tiled_quad(mb, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), TILE, BOAT, "deck", (0, 0, 1))
    zb = DECK_Z - 0.62
    mb.face([mb.vert(p, BOAT) for p in ((x0, y0, zb), (x1, y0, zb), (x1, y1, zb), (x0, y1, zb))], "under",
            outward=(0, 0, -1), prism="under")
    for a, b, n in (((x0, y0), (x1, y0), (0, -1, 0)), ((x1, y1), (x0, y1), (0, 1, 0)),
                    ((x0, y1), (x0, y0), (-1, 0, 0)), ((x1, y0), (x1, y1), (1, 0, 0))):
        kit.tiled_quad(mb, (a[0], a[1], zb), (b[0], b[1], zb), (b[0], b[1], z), (a[0], a[1], z), TILE, BOAT,
                       "hull", n)
    # The trampoline between the bows, and the beam across their tips.
    yt0, yt1, zt = -14.0, BRIDGE_Y0, DECK_Z - 0.05
    xi = HULL_X - 1.4
    kit.quad_grid(mb, (-xi, yt0, zt), (xi, yt0, zt), (xi, yt1, zt), (-xi, yt1, zt), 4, 2, BOAT,
                  lambda i, j: "net", (0, 0, 1))
    kit.tube(mb, [(-HULL_X, yt0, sheer(yt0) - 0.1), (HULL_X, yt0, sheer(yt0) - 0.1)], 0.22, BOAT, "trim", m=4)


# ---------------------------------------------------------------- the cabin

CAB_X, CAB_Y0, CAB_Y1 = 4.8, -9.0, 1.0       # half width, windscreen foot, back wall
CAB_Z0, CAB_ZW, CAB_Z1 = DECK_Z, 4.6, 8.6     # deck, window sill, roof
RAKE = 1.0                                   # how far the windscreen leans back


def _cabin(mb):
    X, y0, y1 = CAB_X, CAB_Y0, CAB_Y1
    yt = y0 + RAKE
    # Lower walls, deck to sill.
    kit.cut_box(mb, (0.0, 0.5 * (y0 + y1), 0.5 * (CAB_Z0 + CAB_ZW)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
                (X, 0.5 * (y1 - y0), 0.5 * (CAB_ZW - CAB_Z0)), BOAT, "hull", tile=TILE,
                faces=("+u", "-u", "+v", "-v"))
    # Upper walls, sill to roof, the front raked back.
    for s in (1, -1):
        corners = [(s * X, y0, CAB_ZW), (s * X, y1, CAB_ZW), (s * X, y1, CAB_Z1), (s * X, yt, CAB_Z1)]
        kit.tiled_quad(mb, *corners, TILE, BOAT, "hull", (s, 0, 0))
    kit.tiled_quad(mb, (X, y0, CAB_ZW), (-X, y0, CAB_ZW), (-X, yt, CAB_Z1), (X, yt, CAB_Z1), TILE, BOAT, "hull",
                   (0, -1, 0.25))
    kit.tiled_quad(mb, (-X, y1, CAB_ZW), (X, y1, CAB_ZW), (X, y1, CAB_Z1), (-X, y1, CAB_Z1), TILE, BOAT, "hull",
                   (0, 1, 0))
    # The roof: a slab overhanging the walls, and a deep visor over the windscreen (the cabin's brow).
    kit.cut_box(mb, (0.0, 0.5 * (yt - 1.0 + y1 + 0.3), CAB_Z1 + 0.18), ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
                (X + 0.3, 0.5 * (y1 + 0.3 - yt + 1.0), 0.18), BOAT, lambda f, i, j: "deck" if f == "+w" else "trim",
                tile=TILE)
    # A teal band at the sill, all the way round.
    for s in (1, -1):
        kit.cut_box(mb, (s * (X + 0.03), 0.5 * (y0 + y1), CAB_ZW - 0.1), ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
                    (0.04, 0.5 * (y1 - y0), 0.16), BOAT, "trim", faces=("+u", "-u", "+w", "-w"))
    kit.cut_box(mb, (0.0, y0 - 0.03, CAB_ZW - 0.1), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (X, 0.04, 0.16), BOAT,
                "trim", faces=("-v", "+w", "-w"))
    _windows(mb)
    # A mast light on the roof, and the door at the back.
    kit.lathe(mb, (0.0, -2.0, CAB_Z1 + 0.36), (0.0, -2.0, CAB_Z1 + 1.6), [(0.0, 0.08), (1.0, 0.08)], BOAT,
              lambda i, j: "rail", n=4)
    kit.lathe(mb, (0.0, -2.0, CAB_Z1 + 1.6), (0.0, -2.0, CAB_Z1 + 1.95), [(0.0, 0.16), (1.0, 0.16)], BOAT,
              lambda i, j: "light", n=6)
    door = geo.rounded_rect((0.0, y1 + 0.03, CAB_Z0 + 2.95), (-1, 0, 0), (0, 0, 1), 1.2, 2.75, 0.35)
    mb.face([mb.vert(p, BOAT) for p in door], "door", outward=(0, 1, 0), prism="door")
    win = geo.rounded_rect((0.0, y1 + 0.05, CAB_Z0 + 4.1), (-1, 0, 0), (0, 0, 1), 0.7, 0.8, 0.3)
    mb.face([mb.vert(p, BOAT) for p in win], "window", outward=(0, 1, 0), prism="door")


def _pane(mb, c, u, v, hw, hh, ch, n, glints=True):
    """A rounded window laid on a wall (centre c, along u and v, facing n), with two cartoon glints."""
    pts = geo.rounded_rect(geo.add(c, geo.mul(n, 0.03)), u, v, hw, hh, ch)
    mb.face([mb.vert(p, BOAT) for p in pts], "window", outward=n, prism="window")
    if glints:
        for off, width in ((-0.25, 0.32), (0.18, 0.12)):
            a = geo.add(c, geo.add(geo.mul(u, -0.55 * hw + off * hw), geo.mul(v, -0.5 * hh)))
            b = geo.add(c, geo.add(geo.mul(u, 0.05 * hw + off * hw), geo.mul(v, 0.55 * hh)))
            pts = [geo.add(geo.lerp(a, b, t), geo.mul(n, 0.05)) for t in (0.0, 0.5, 1.0)]
            kit.streak(mb, pts, width, BOAT, "glint", n)


def _windows(mb):
    X = CAB_X
    # The face: two big rounded windows in the raked windscreen.
    n = geo.norm((0.0, -(CAB_Z1 - CAB_ZW), RAKE))
    up = geo.norm((0.0, RAKE, CAB_Z1 - CAB_ZW))
    mid = (0.0, CAB_Y0 + 0.5 * RAKE, 0.5 * (CAB_ZW + CAB_Z1) + 0.15)
    for s in (1, -1):
        _pane(mb, geo.add(mid, (s * 2.15, 0.0, 0.0)), (-1, 0, 0), up, 1.85, 1.55, 0.7, n)
    # Three windows down each side.
    for s in (1, -1):
        for y in (-6.4, -3.3, -0.2):
            _pane(mb, (s * X, y, 6.2), (0, -s, 0), (0, 0, 1), 1.25, 1.2, 0.45, (s, 0, 0), glints=(y != -0.2))


# ---------------------------------------------------------------- deck fittings

RAIL_H = 2.8   # a stand-in's hips are 2 studs up, so the rail comes to its waist


def _rails(mb):
    top = DECK_Z + RAIL_H
    for s in (1, -1):
        x = s * 6.1
        line = [(x, y, top) for y in (BRIDGE_Y0 + 0.3, -4.0, 4.0, 13.8)]
        kit.tube(mb, line, 0.08, BOAT, "rail", m=4, caps=(False, False))
        kit.tube(mb, [(x, y, top - 1.2) for y in (BRIDGE_Y0 + 0.3, 13.8)], 0.05, BOAT, "rail", m=4,
                 caps=(False, False))
        for y in (BRIDGE_Y0 + 0.3, -7.0, -3.0, 1.0, 5.0, 9.0, 13.8):
            kit.tube(mb, [(x, y, DECK_Z), (x, y, top)], 0.07, BOAT, "rail", m=4, caps=(False, False))
        # The bow pulpit, along the hull's top to its point.
        xb = s * HULL_X
        bow = [(xb + s * 1.1, BRIDGE_Y0 + 0.3, top), (xb + s * 0.6, -13.4, sheer(-13.4) + RAIL_H - 0.3),
               (xb, -14.6, sheer(-14.6) + RAIL_H - 0.5)]
        kit.tube(mb, bow, 0.08, BOAT, "rail", m=4, caps=(False, False))
        for p in bow[1:]:
            kit.tube(mb, [(p[0], p[1], sheer(p[1])), p], 0.07, BOAT, "rail", m=4, caps=(False, False))
        # Stern rails beside the A-frame's opening.
        kit.tube(mb, [(x, 13.8, top), (s * 4.0, 14.3, top)], 0.08, BOAT, "rail", m=4, caps=(False, False))
        kit.tube(mb, [(s * 4.0, 14.3, DECK_Z), (s * 4.0, 14.3, top)], 0.07, BOAT, "rail", m=4, caps=(False, False))


def _life_rings(mb):
    def ring_at(c, axis):
        kit.torus(mb, c, axis, 0.72, 0.2, BOAT, lambda i, j: "ring_orange" if i % 2 == 0 else "ring_white",
                  n=8, m=4, phase=math.pi / 8)

    for s in (1, -1):
        for y in (-6.6, -2.6):
            ring_at((s * (CAB_X + 0.22), y, 3.45), (s, 0, 0))
    ring_at((-4.0, 14.36, DECK_Z + RAIL_H - 0.75), (0, 1, 0))


def _awning(mb):
    """A striped canvas over the rear deck, peaked along the middle, with a scalloped valance."""
    y0, y1 = CAB_Y1, 10.2
    xe, z_edge, z_ridge = 5.9, 8.2, 8.85
    stripes = 8
    for s in (1, -1):
        for k in range(stripes // 2):
            xa, xb = s * xe * k / (stripes // 2), s * xe * (k + 1) / (stripes // 2)
            za = z_ridge + (z_edge - z_ridge) * abs(xa) / xe
            zb = z_ridge + (z_edge - z_ridge) * abs(xb) / xe
            quad = [(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)]
            part = "awning_a" if k % 2 == 0 else "awning_b"
            for up in (1, -1):  # both sides of the canvas
                mb.face([mb.vert(p, BOAT) for p in quad], part, outward=(s * 0.2 * up, 0, up), prism="awning")
    # The valance: a coral band down the sides and the back, with white scallops below it.
    def valance(a, b, n_out):
        L = geo.length(geo.sub(b, a))
        count = max(2, int(round(L / 0.75)))
        band = [a, b, geo.add(b, (0, 0, -0.45)), geo.add(a, (0, 0, -0.45))]
        for out in (1, -1):
            mb.face([mb.vert(p, BOAT) for p in band], "valance", outward=geo.mul(n_out, out), prism="valance")
        for k in range(count):
            p0, p1 = geo.lerp(a, b, k / count), geo.lerp(a, b, (k + 1) / count)
            tri = [geo.add(p0, (0, 0, -0.45)), geo.add(p1, (0, 0, -0.45)),
                   geo.add(geo.lerp(p0, p1, 0.5), (0, 0, -0.85))]
            for out in (1, -1):
                mb.face([mb.vert(p, BOAT) for p in tri], "valance_tip", outward=geo.mul(n_out, out), prism="valance")

    for s in (1, -1):
        valance((s * xe, y0, z_edge), (s * xe, y1, z_edge), (s, 0, 0))
    valance((xe, y1, z_edge), (0.0, y1, z_ridge), (0, 1, 0))
    valance((0.0, y1, z_ridge), (-xe, y1, z_edge), (0, 1, 0))
    for s in (1, -1):  # two poles at the back corners
        kit.tube(mb, [(s * 5.6, y1 - 0.2, DECK_Z), (s * 5.6, y1 - 0.2, z_edge + 0.05)], 0.09, BOAT, "rail", m=4,
                 caps=(False, False))


# ---------------------------------------------------------------- the A-frame, the winch and the cables

FRAME_BASE = (3.3, 13.7, DECK_Z)
FRAME_TOP_Y, FRAME_TOP_Z = 17.7, 11.2
SHEAVE_X, SHEAVE_Z = 1.5, 10.75
WINCH_C = (0.0, 11.4, DECK_Z + 0.8)


def _davit(mb):
    for s in (1, -1):
        base = (s * FRAME_BASE[0], FRAME_BASE[1], FRAME_BASE[2])
        top = (s * FRAME_BASE[0], FRAME_TOP_Y, FRAME_TOP_Z)
        kit.tube(mb, [base, top], 0.3, DAVIT, "davit", m=4)
        # the hinge block on the deck, and a ram pushing the frame out
        kit.cut_box(mb, (base[0], base[1], DECK_Z + 0.25), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.45, 0.45, 0.25),
                    BOAT, "winch")
        ram_base = (s * (FRAME_BASE[0] - 0.55), 11.2, DECK_Z + 0.2)
        ram_top = geo.lerp(base, top, 0.42)
        ram_top = (ram_top[0] - s * 0.55, ram_top[1], ram_top[2])
        mid = geo.lerp(ram_base, ram_top, 0.55)
        kit.tube(mb, [ram_base, mid], 0.16, BOAT, "davit", m=4)
        kit.tube(mb, [geo.lerp(ram_base, ram_top, 0.45), ram_top], 0.09, DAVIT, "ram", m=4)
    # the top beam and a cross bar
    kit.tube(mb, [(-FRAME_BASE[0] - 0.3, FRAME_TOP_Y, FRAME_TOP_Z), (FRAME_BASE[0] + 0.3, FRAME_TOP_Y, FRAME_TOP_Z)],
             0.32, DAVIT, "davit", m=4)
    mid_y = FRAME_BASE[1] + 0.55 * (FRAME_TOP_Y - FRAME_BASE[1])
    mid_z = DECK_Z + 0.55 * (FRAME_TOP_Z - DECK_Z)
    kit.tube(mb, [(-FRAME_BASE[0], mid_y, mid_z), (FRAME_BASE[0], mid_y, mid_z)], 0.2, DAVIT, "davit", m=4)
    for s in (1, -1):  # the sheaves the cables run over
        x = s * SHEAVE_X
        kit.lathe(mb, (x - 0.14, FRAME_TOP_Y, SHEAVE_Z), (x + 0.14, FRAME_TOP_Y, SHEAVE_Z), [(0.0, 0.42), (1.0, 0.42)],
                  DAVIT, lambda i, j: "sheave", n=8, hint=(0, 1, 0))
        kit.cut_box(mb, (x, FRAME_TOP_Y, FRAME_TOP_Z - 0.25), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.2, 0.14, 0.3),
                    DAVIT, "davit")


def _winch(mb):
    c = WINCH_C
    kit.lathe(mb, geo.add(c, (-1.3, 0, 0)), geo.add(c, (1.3, 0, 0)),
              [(0.0, 0.62), (0.06, 0.62), (0.07, 0.5), (0.93, 0.5), (0.94, 0.62), (1.0, 0.62)], WINCH,
              lambda i, j: "drum" if i == 3 else "winch", n=8, hint=(0, 1, 0))
    for s in (1, -1):
        kit.cut_box(mb, geo.add(c, (s * 1.45, 0.0, -0.1)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.12, 0.75, 0.75),
                    BOAT, "winch")
    kit.cut_box(mb, geo.add(c, (2.05, 0.0, -0.2)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.5, 0.55, 0.55), BOAT,
                "drum")


CAGE_W, CAGE_D, CAGE_H = 3.0, 1.8, 7.0       # half width, half depth, height
CAGE_C = (0.0, FRAME_TOP_Y, -5.0)            # the middle of its floor


def cage_pt(x, y, h):
    return (CAGE_C[0] + x, CAGE_C[1] + y, CAGE_C[2] + h)


def _cables(mb):
    for s in (1, -1):
        x = s * SHEAVE_X
        drum = geo.add(WINCH_C, (s * 0.8, 0.0, 0.5))
        over = (x, FRAME_TOP_Y - 0.3, SHEAVE_Z + 0.4)
        kit.tube(mb, [drum, over], 0.05, lambda p, i: BOAT if i == 0 else DAVIT, "cable", m=4)
        eye = cage_pt(x, 0.0, CAGE_H + 0.35)
        kit.tube(mb, [(x, FRAME_TOP_Y + 0.42, SHEAVE_Z), eye], 0.05, lambda p, i: DAVIT if i == 0 else CAGE,
                 "cable", m=4)


# ---------------------------------------------------------------- the cage

SLOT = (4.2, 5.2)          # the viewing slot's bottom and top, at the watchers' eye level
BAR_R, FRAME_R = 0.07, 0.15
# The bite: centred on the back left corner (away from the boat), so the caved-in bars bend the cage's outline
# seen from the back and from the side. Depth at the corner, reach along each face, height and half height.
BITE_DEPTH, BITE_REACH, BITE_H, BITE_HH = 1.35, 3.0, 2.7, 2.5


def _bar(mb, pts, part="cage_bar", r=BAR_R):
    kit.tube(mb, pts, r, CAGE, part, m=4, caps=(False, False))


def _frame(mb, pts, part="cage"):
    kit.tube(mb, pts, FRAME_R, CAGE, part, m=4, caps=(False, False))


def bite_depth(x, y, h):
    """How far the bite pushed a point of the back (+Y) or left (-X) wall in, and which way (0 elsewhere)."""
    W, D = CAGE_W, CAGE_D
    if abs(y - D) < 1e-6:
        s_, n = x + W, (0.0, -1.0)
    elif abs(x + W) < 1e-6:
        s_, n = D - y, (1.0, 0.0)
    else:
        return 0.0, (0.0, 0.0)
    if s_ < 1e-6:
        n = (0.7071, -0.7071)   # the corner post goes in diagonally
    f = max(0.0, 1.0 - (s_ / BITE_REACH) ** 2) * max(0.0, 1.0 - ((h - BITE_H) / BITE_HH) ** 2)
    return BITE_DEPTH * f, n


def dented(x, y, h):
    d, n = bite_depth(x, y, h)
    return cage_pt(x + n[0] * d, y + n[1] * d, h)


def _column(x, y, h0, h1, step=0.7):
    """A vertical member from h0 to h1, sampled closely where the bite bent it."""
    hs = [h0, h1]
    if bite_depth(x, y, BITE_H)[0] > 0.0:
        n = max(2, int(math.ceil((h1 - h0) / step)))
        hs = [h0 + (h1 - h0) * k / n for k in range(n + 1)]
    return [dented(x, y, h) for h in hs]


def _row(a, b, h, n=8):
    """A horizontal member along a wall from a to b (xy), sampled closely where the bite bent it."""
    pts = [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]
    if all(bite_depth(x, y, h)[0] == 0.0 for x, y in pts):
        pts = [pts[0], pts[-1]]
    return [dented(x, y, h) for x, y in pts]


def _cage(mb):
    W, D, Hh = CAGE_W, CAGE_D, CAGE_H
    corners = [(-W, -D), (W, -D), (W, D), (-W, D)]
    for x, y in corners:
        _frame(mb, _column(x, y, 0.0, Hh, step=0.5))
    for h in (0.0, Hh):
        for a, b in zip(corners, corners[1:] + corners[:1]):
            _frame(mb, _row(a, b, h))
    # Rails round the slot on three sides (the boat side is barred all the way up), and one lower down.
    for h in SLOT + (2.0,):
        for a, b in ((corners[1], corners[2]), (corners[2], corners[3]), (corners[3], corners[0])):
            _frame(mb, _row(a, b, h))

    def along(a, b, n):
        return [(a[0] + (b[0] - a[0]) * (i + 1) / (n + 1), a[1] + (b[1] - a[1]) * (i + 1) / (n + 1))
                for i in range(n)]

    # Bars every 0.6, broken by the slot on the back and the sides; the bite caves in the back left ones.
    for x, y in along((-W, -D), (W, -D), 9):          # the boat side: full height
        _bar(mb, [cage_pt(x, y, 0.0), cage_pt(x, y, Hh)])
    snapped = along((W, D), (-W, D), 9)[6]            # the bar the teeth went through
    walls = [along((W, -D), (W, D), 5), along((W, D), (-W, D), 9), along((-W, D), (-W, -D), 5)]
    for wall in walls:
        for x, y in wall:
            if (x, y) == snapped:
                # snapped: the lower stump bent in, the upper one bent back out where the teeth tore it
                low = _column(x, y, 0.0, SLOT[0])
                cut = int(len(low) * 0.5)
                _bar(mb, low[:cut] + [geo.add(low[cut], (0.15, -0.35, -0.2))])
                _bar(mb, [geo.add(low[cut + 1], (-0.1, 0.55, 0.25))] + low[cut + 1:])
            else:
                _bar(mb, _column(x, y, 0.0, SLOT[0]))
            _bar(mb, _column(x, y, SLOT[1], Hh))
    # The top: bars across, and the lifting eyes where the cables hook on.
    for x, y in along((-W, 0.0), (W, 0.0), 4):
        _bar(mb, [cage_pt(x, -D, Hh), cage_pt(x, D, Hh)])
    for sx in (1, -1):
        kit.torus(mb, cage_pt(sx * SHEAVE_X, 0.0, Hh + 0.22), (1, 0, 0), 0.2, 0.05, CAGE, lambda i, j: "cage",
                  n=6, m=4)
    # Yellow floats along the long top edges; the back one knocked askew and squashed at the bitten corner.
    prof = [(0.0, 0.3), (0.04, 0.42), (0.96, 0.42), (1.0, 0.3)]
    kit.lathe(mb, cage_pt(-W + 0.2, -D, Hh + 0.36), cage_pt(W - 0.2, -D, Hh + 0.36), prof, CAGE,
              lambda i, j: "float", n=8, hint=(0, 0, 1))
    kit.lathe(mb, cage_pt(-W + 0.55, D - 0.55, Hh + 0.02), cage_pt(W - 0.2, D + 0.1, Hh + 0.42),
              [(0.0, (0.3, 0.22)), (0.05, (0.42, 0.3)), (0.35, 0.42), (0.96, 0.42), (1.0, 0.3)], CAGE,
              lambda i, j: "float", n=8, hint=(0, 0, 1))
    # The floor: a steel deck the watchers stand on.
    kit.cut_box(mb, cage_pt(0.0, 0.0, 0.05), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (W, D, 0.05), CAGE, "cage_floor")
    # Bright gouges where the teeth raked the frame, and a tooth left wedged in the bars.
    for x0, y0, h0, n in ((-W + 1.3, D, 0.0, (0, 1, 0)), (-W + 2.4, D, 2.0, (0, 1, 0)), (-W, D - 1.6, 2.0, (-1, 0, 0)),
                          (-W, D - 2.2, 0.0, (-1, 0, 0)), (W - 1.2, D, Hh, (0, 1, 0))):
        for k in range(3):
            off = 0.17 * (k - 1)
            x, y = (x0 + off, y0) if n[1] else (x0, y0 + off)
            c = geo.add(dented(x, y, h0), geo.mul(n, FRAME_R + 0.015))
            ax, ay = (0.1, 0.0) if n[1] else (0.0, 0.1)
            kit.streak(mb, [geo.add(c, (-ax, -ay, -0.11)), geo.add(c, (ax, ay, 0.11))], 0.045, CAGE, "scratch", n)
    t0 = dented(-W + 0.85, D, BITE_H + 0.35)
    geo.tooth(mb, geo.add(t0, (0.0, 0.45, 0.25)), (1, 0, 0), (0.0, -0.6, -0.8), (0, 1, 0), 0.46, 0.62, 0.13, CAGE,
              parts=("tooth", "tooth"))


def build(mb):
    _hulls(mb)
    _bridge_deck(mb)
    _cabin(mb)
    _rails(mb)
    _life_rings(mb)
    _awning(mb)
    _davit(mb)
    _winch(mb)
    _cables(mb)
    _cage(mb)


PREVIEW_PALETTE = {"crew_shirt": (240, 112, 76), "crew_legs": (40, 60, 90), "tourist_shirt": (250, 206, 64),
                   "wetsuit": (36, 44, 60)}


def preview(mb):
    # Two watchers at the front of the cage, one pointing at the bitten corner, one throwing up their arms.
    standin.figure(mb, cage_pt(1.5, -0.75, 0.1), pose="point", yaw=210, bone="Cage", torso_part="wetsuit",
                   legs_part="wetsuit")
    standin.figure(mb, cage_pt(-0.9, -0.85, 0.1), pose="cheer", yaw=160, bone="Cage", torso_part="wetsuit",
                   legs_part="wetsuit")
    # A crew member at the winch, pointing the cage down; a tourist waving from the rail.
    standin.figure(mb, (3.0, 11.0, DECK_Z + 0.02), pose="point", yaw=165, bone="Boat", torso_part="crew_shirt",
                   legs_part="crew_legs")
    standin.figure(mb, (4.9, 5.5, DECK_Z + 0.02), pose="wave", yaw=90, bone="Boat", torso_part="tourist_shirt")


# ---------------------------------------------------------------- exports and rig

CAGE_PARTS = ["cage", "cage_bar", "cage_floor", "float", "scratch", "tooth"]
EXPORTS = [
    dict(suffix="_boat", drop_parts=CAGE_PARTS, rig=True),
    dict(suffix="_cage", drop_parts=sorted(set(PALETTE) - set(CAGE_PARTS)), rig=True),
]

BONES = [
    dict(name="Root", head=(0, 0, 0), tail=(0, -4.0, 0)),
    dict(name="Boat", head=(0, 0, 0), tail=(0, -6.0, 0), parent="Root"),
    dict(name="Davit", head=(0, FRAME_BASE[1], DECK_Z), tail=(0, FRAME_TOP_Y, FRAME_TOP_Z), parent="Boat"),
    dict(name="Cage", head=(0, FRAME_TOP_Y, SHEAVE_Z), tail=(0, FRAME_TOP_Y, CAGE_C[2] + CAGE_H), parent="Davit"),
    dict(name="Winch", head=WINCH_C, tail=geo.add(WINCH_C, (1.5, 0, 0)), parent="Boat"),
]


def pose(*parts):
    out = {}
    for p in parts:
        out.update(p)
    return out


# ---------------------------------------------------------------- sheets

HERO_ROOT = {"Root": (0, 0, 211)}   # a rear three-quarter: the cage nearest, its bitten corner in profile
CAMERA = dict(distance=62.0, height=22.0, target=(0, 2.0, 1.0), lens=50, size=(800, 560), sun=3.4, ambient=0.95)
POSE_CAMERA = dict(distance=60.0, height=18.0, target=(0, 3.0, 0.0))
POSE_TESTS = [
    ("CAGE DOWN", HERO_ROOT),
    ("CAGE SWINGING", pose(HERO_ROOT, {"Cage": (0, 14, 0)})),
    ("CAGE LOWERED DEEPER", pose(HERO_ROOT, {"Cage": {"loc": (0, 0, -4.0)}, "Winch": (120, 0, 0)})),
    # the frame tilts inboard and the cage, still hanging plumb, is winched up over the stern
    ("A-FRAME IN, CAGE UP", pose(HERO_ROOT, {"Davit": (30, 0, 0), "Cage": {"rot": (-30, 0, 0), "loc": (0, 0, 5.0)},
                                             "Winch": (-150, 0, 0)})),
]
DETAILS = [
    dict(label="THE CHEWED CAGE", pose={"Root": (0, 0, 222)}, focus=cage_pt(0.0, 0.0, 3.2),
         camera=dict(distance=17.0, height=3.0)),
    dict(label="THE BITE UP CLOSE", pose={"Root": (0, 0, 132)}, focus=cage_pt(-CAGE_W + 0.4, CAGE_D - 0.4, BITE_H),
         camera=dict(distance=11.0, height=2.0)),
    dict(label="THE FACE: CABIN FRONT", pose={"Root": (0, 0, 18)}, focus=(0, -9.0, 5.6),
         camera=dict(distance=26.0, height=6.0)),
    dict(label="SIDE", pose={"Root": (0, 0, -90)}, focus=(0, 1.5, 1.5), camera=dict(distance=58.0, height=3.0)),
    dict(label="STERN: A-FRAME AND WINCH", pose={"Root": (0, 0, 205)}, focus=(0, 13.5, 6.0),
         camera=dict(distance=20.0, height=9.0)),
    dict(label="FROM ABOVE", pose={"Root": (0, 0, 90)}, focus=(0, 1.5, 0.0), camera=dict(distance=1.0, height=62.0)),
    dict(label="FROM BELOW (THE SHARK'S VIEW)", pose={"Root": (0, 0, 90)}, focus=(0, 1.5, 0.0),
         camera=dict(distance=1.0, height=-62.0)),
    dict(label="AWNING AND DECK", pose={"Root": (0, 0, 125)}, focus=(0, 5.0, 4.5),
         camera=dict(distance=24.0, height=12.0)),
    dict(label="AT SHARK SCALE", pose={"Root": (0, 0, -90)}, focus=(0, 1.5, 1.5),
         camera=dict(distance=58.0, height=0.3)),
]
HERO = dict(pose=HERO_ROOT, focus=(0, 4.0, 1.0), camera=dict(distance=54.0, height=17.0), phone_px=(96, 48))

# ---------------------------------------------------------------- insides

# What's under its skin when it's bitten apart (studkit.parts, wiki: sections-and-skeletons).
INSIDES = {'kind': 'boat', 'frames': 8}
