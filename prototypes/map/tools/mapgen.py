"""Generates Brickwater Bay, the first map: the seabed and islands as terraced stud blocks, the
biome grid the client reads to pick its underwater look, and where every prop goes.

    python tools/mapgen.py            writes build/*.json, src/shared/Map/MapData.luau, shots/map_*.png

Spec: wiki/systems/map.md. Everything is seeded, so the same code always writes the same map.

Layout (north is -Z, sea level y = 0, one stud ~ 0.28 m):
  - Spawn is the Lagoon, bright, shallow and safe, ringed by the Rainbow Reef. Studport Island and
    its town close the lagoon to the south.
  - Biomes ring outward with depth and danger: reef, then the Turtle Flats (east), the Drowned
    District (west), Kelpwood (north-west), the Galleon Graveyard (north-east), the open shelf, the
    North Drop, and the Abyss with its trench. Mount Brimstud, the volcano, rises far to the west.
  - The deepest place is right under spawn: the Blue Hole drops from the lagoon into the Sunless
    Grotto.
  - The map's border is the Edge: the floor falls away into the dark.
"""
from __future__ import annotations

import json
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import coastlines

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BUILD = os.path.join(ROOT, "build")
SHOTS = os.path.join(ROOT, "shots")
LUAU = os.path.join(ROOT, "src", "shared", "Map", "MapData.luau")

HALF = 3072  # the map spans -HALF..HALF on X and Z
CELL = 8  # terrain cell, studs
N = 2 * HALF // CELL
SEED = 20261101

# Biome ids. The client's look and the wiki use these names.
BIOMES = [
    "edge", "shelf", "lagoon", "reef", "flats", "sunken", "kelp", "wrecks", "drop", "abyss",
    "volcano", "land", "south",
]
B = {name: i for i, name in enumerate(BIOMES)}

# Where things are, studs. Everything else is placed relative to these.
LAGOON = (0.0, 300.0, 640.0, 470.0)  # cx, cz, rx, rz
ISLAND = (0.0, 1120.0, 940.0, 400.0)
BLUE_HOLE = (330.0, 160.0, 86.0)  # cx, cz, radius
GROTTO = (330.0, 170.0, 330.0, 270.0, -540.0, -395.0)  # cx, cz, rx, rz, floor, ceiling
LIGHTHOUSE = (700.0, -265.0)
VOLCANO = (-2330.0, -470.0)
TOWN = (-620.0, 860.0, 330.0, 1180.0)  # x0, z0, x1, z1 of the street grid
SUNKEN = (-1700.0, 420.0, -780.0, 1360.0)
KELP = (-1120.0, -900.0, 600.0)
WRECKS = (1620.0, -860.0, 640.0)
FLATS = (1380.0, 640.0, 520.0)
SEAMOUNTS = [(-330.0, -1060.0, 70.0), (560.0, -1150.0, 60.0), (2350.0, -250.0, 60.0), (-1950.0, 1650.0, 55.0)]
RIG = (1450.0, 1880.0)  # the Rusty Rig, an abandoned platform south-east of the island
AVATAR_SPAWN = (-60.0, 13.6, 905.0)  # on the promenade
# Where G jumps to, in order: name, where, what it faces.
PLACES = [
    ("The Lagoon (spawn)", (0, -12, 420), (0, -12, 300)),
    ("Rainbow Reef", (-430, -18, 40), (-560, -30, -90)),
    ("The Blue Hole", (330, -10, 280), (330, -120, 160)),
    ("Sunless Grotto", (420, -470, 190), (200, -500, 230)),
    ("Turtle Flats", (1180, -30, 560), (1380, -40, 650)),
    ("Drowned District", (-1340, -34, 680), (-1200, -30, 830)),
    ("Kelpwood", (-980, -60, -740), (-1120, -80, -900)),
    ("Galleon Graveyard", (1380, -100, -700), (1500, -120, -820)),
    ("Brimstud's vents", (-1800, -100, -100), (-2000, -150, -300)),
    ("The Abyss", (-480, -580, -1780), (-620, -680, -2000)),
    ("The Rusty Rig", (1300, -20, 1700), (1450, -40, 1880)),
    ("Studport beach", (-140, 20, 700), (-200, 16, 900)),
]
SOUTH_EDGE = 2350.0
TOWN_Y = 13  # the town plateau's height, clear of the swell's 9-stud crests
KERB_Y = TOWN_Y + 0.9  # the top of the sidewalks, where lamps and benches stand  # the south border is closer than the others: the island is south of centre

rng_np = np.random.default_rng(SEED)

cs = -HALF + (np.arange(N) + 0.5) * CELL
X, Z = np.meshgrid(cs, cs)  # [row = z, col = x]


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def noise(scale: float, seed: int, octaves: int = 4, persistence: float = 0.5) -> np.ndarray:
    """Fractal value noise over the grid, roughly in -1..1, features about `scale` studs wide."""
    total = np.zeros((N, N))
    amp = 1.0
    norm = 0.0
    s = scale
    r = np.random.default_rng(seed)
    for _ in range(octaves):
        size = int(2 * HALF / s) + 4
        grid = r.uniform(-1, 1, (size, size))
        coords = np.array([(Z + HALF) / s + 1, (X + HALF) / s + 1])
        total += amp * ndimage.map_coordinates(grid, coords, order=3, mode="wrap")
        norm += amp
        amp *= persistence
        s /= 2
    return total / norm


def ellipse_d(cx, cz, rx, rz):
    return np.sqrt(((X - cx) / rx) ** 2 + ((Z - cz) / rz) ** 2)


def radial(cx, cz):
    return np.sqrt((X - cx) ** 2 + (Z - cz) ** 2)


# Heights ----------------------------------------------------------------------------------------

n_coast = noise(420, SEED + 1, 4)
n_floor = noise(260, SEED + 2, 4)
n_fine = noise(90, SEED + 3, 3)
n_ridge = noise(600, SEED + 4, 3)
n_broad = noise(1400, SEED + 5, 2)  # gentle swells of the open sea floor

H = np.full((N, N), -112.0) + 14 * n_broad

# The North Drop and the Abyss: the shelf falls from about -140 to the abyss plain at -720.
drop_z = -1300 + 90 * n_ridge
t = smooth((drop_z - Z) / 240)
H = lerp(H, -720 + 30 * n_floor, t)
# The trench winds along the abyss and bottoms out near -1100.
trench_z = -2140 + 160 * np.sin(X / 640) + 60 * n_ridge
trench = np.exp(-(((Z - trench_z) / 230) ** 2)) * smooth((-Z - 1500) / 300)
H = H - 380 * trench

# The south: a shelf that deepens away from the island's cliffs.
south_t = smooth((Z - 1650) / 500)
H = lerp(H, -150 + 10 * n_broad, south_t)

# The turtle flats, the drowned district's shelf, kelpwood and the graveyard basin.
fl = smooth(1.15 - radial(FLATS[0], FLATS[1]) / FLATS[2])
H = lerp(H, -50 + 5 * n_fine, fl)
sx0, sz0, sx1, sz1 = SUNKEN
sk = smooth(np.minimum.reduce([(X - sx0) / 260, (sx1 - X) / 260, (Z - sz0) / 260, (sz1 - Z) / 260]))
H = lerp(H, -60.0, sk)
kp = smooth(1.1 - radial(KELP[0], KELP[1]) / KELP[2])
H = lerp(H, -100 + 16 * n_floor + 8 * n_fine, kp)
wr = smooth(1.1 - radial(WRECKS[0], WRECKS[1]) / WRECKS[2])
H = lerp(H, -152 + 14 * n_floor, wr)

# The lagoon, the reef ring around it, and the reef's outer slope.
dl = ellipse_d(*LAGOON) + 0.05 * n_coast
ang = np.arctan2(Z - LAGOON[1], X - LAGOON[0])  # 0 = east, -pi/2 = north
lagoon_floor = -24 + 10 * smooth((Z - (LAGOON[1] + 120)) / 300) + 1.2 * n_fine  # shallower towards the beach
reef_crest = -12 + 1.5 * n_fine
outer = lerp(reef_crest, -82, smooth((dl - 1.28) / 0.5))
reef_h = np.where(dl < 1.0, lagoon_floor, np.where(dl < 1.28, reef_crest, outer))
reef_w = smooth((1.85 - dl) / 0.35)
H = lerp(H, reef_h, reef_w)

# Channels through the reef. Small ones fit sharks up to M (about 25 studs long); the passes fit
# XL sharks (about 55) side by side.
CHANNELS = [  # angle (degrees, 0 = east, -90 = north), width in studs
    (-90, 210),   # North Pass
    (12, 160),    # East Pass
    (-150, 46), (-122, 40), (-62, 44), (-30, 38), (172, 50), (-8, 36),
]
in_ring = (dl > 0.92) & (dl < 1.45)
for deg, width in CHANNELS:
    a = math.radians(deg)
    # distance from the ray out of the lagoon centre at this angle
    px, pz = X - LAGOON[0], Z - LAGOON[1]
    along = px * math.cos(a) + pz * math.sin(a)
    across = np.abs(-px * math.sin(a) + pz * math.cos(a))
    cut = smooth((width / 2 + 10 - across) / 20) * (along > 0) * in_ring
    H = lerp(H, np.minimum(H, -28 + 3 * n_fine), cut)

# Studport Island: beach, town plateau, a park hill and cliffs on the south side.
di = ellipse_d(*ISLAND) + 0.08 * n_coast
land = 1.0 - di  # > 0 on land
# The beach climbs to 9 (the swell's crests wash up it); the town's plateau stays clear of them at 12-14.
beach = 1 + 8 * smooth(land / 0.12)
plateau = 12.0 + 2 * smooth((land - 0.12) / 0.1)
hill = 92 * np.exp(-(((X - 430) / 250) ** 2 + ((Z - 1180) / 210) ** 2))
cliffs = 40 * smooth((Z - (ISLAND[1] + 120)) / 220) * smooth(land / 0.08)
land_h = np.where(land < 0.12, beach, plateau) + hill + cliffs
under = lerp(-2, -34, smooth(-land / 0.28))
island_h = np.where(land > 0, land_h, under)
iw = smooth((0.45 - (di - 1)) / 0.45)
H = np.where(di < 1.45, np.maximum(H, lerp(H, island_h, iw)) if False else lerp(H, island_h, iw), H)
H = np.where(land > 0, land_h, H)

# The lighthouse islet: a rock pinnacle on the reef's north-east corner.
lr = radial(*LIGHTHOUSE)
H = np.where(lr < 150, np.maximum(H, 34 - 46 * smooth((lr - 52) / 90)), H)

# Seamounts: rock spires on the open shelf, crowned with coral just under the surface. Each only
# raises the floor within a few radii of itself.
for cx, cz, r in SEAMOUNTS:
    rr = radial(cx, cz)
    spire = -26 - 110 * smooth((rr - r * 0.6) / (r * 1.6)) + 4 * n_fine
    H = np.where(rr < r * 2.6, np.maximum(H, spire), H)

# Mount Brimstud: a volcano island 360 studs high with a crater, about 840 studs across at the
# waterline, on black flanks that fall to -270.
vr = radial(*VOLCANO) * (1 + 0.06 * n_coast)
cone = 470 * np.clip(1 - vr / 480, 0, 1) ** 1.15
flank = lerp(-20, -270, smooth((vr - 420) / 330))
vh = np.where(vr < 420, np.maximum(cone, 2.0), flank)
crater = vr < 70
# A continuous rim round a lava bowl: the summit is capped, the rim is one ring at 395.
vh = np.where(vr < 420, np.minimum(vh, 395.0), vh)
vh = np.where((vr >= 70) & (vr < 125), np.maximum(vh, 395.0), vh)
vh = np.where(crater, 350.0, vh)  # a lava bowl below the rim
vw = smooth((880 - vr) / 200)
H = lerp(H, vh, vw)

# The Rusty Rig stands on a low rise of the southern shelf.
rg = radial(*RIG)
H = np.where(rg < 260, lerp(H, -96.0, smooth((260 - rg) / 160)), H)

# The Edge: the floor falls away into the dark near the border. The south border is closer.
edge_d = np.minimum(HALF - np.maximum(np.abs(X), -Z), SOUTH_EDGE + 330 - Z)
edge_t = smooth((330 - edge_d) / 170)
H = lerp(H, -2000.0, edge_t)

# Terraces: heights are rounded to steps that grow away from the sea surface.
VOLCANO_ABOVE = np.array([2, 36, 84, 140, 200, 262, 326, 388, 430])
VOLCANO_BELOW = np.array([-270, -200, -140, -90, -50, -20])


def terrace(h, volcano_mask):
    """Rounds heights to terraces. Steps grow with height above and depth below the sea:
    1 stud on beaches and the town (avatars walk up 1-stud steps), 4 on hills, 2 just under the
    surface, 4 to -40, then 8, 16, 32 and 64 going down. Mount Brimstud is a stack of a few broad
    terraces with cliffs between them, like a brick-built mountain."""
    def q(v, step):
        return np.round(v / step) * step
    out = np.where(h >= 10, q(h, 4), q(h, 1))
    out = np.where((h < 0) & (h >= -12), q(h, 2), out)
    out = np.where((h < -12) & (h >= -40), q(h, 4), out)
    out = np.where((h < -40) & (h >= -120), q(h, 8), out)
    out = np.where((h < -120) & (h >= -300), q(h, 16), out)
    out = np.where((h < -300) & (h >= -760), q(h, 32), out)
    out = np.where(h < -760, q(h, 64), out)
    up = VOLCANO_ABOVE[np.clip(np.searchsorted(VOLCANO_ABOVE, h, side="right") - 1, 0, len(VOLCANO_ABOVE) - 1)]
    down = VOLCANO_BELOW[np.clip(np.searchsorted(VOLCANO_BELOW, h, side="right") - 1, 0, len(VOLCANO_BELOW) - 1)]
    out = np.where(volcano_mask & (h >= 2), up, out)
    out = np.where(volcano_mask & (h < 2) & (h >= -280), down, out)
    return out


def blockify(h, size, mask):
    """Replaces each size x size block of cells under `mask` with its mean height."""
    k = size // CELL
    hh = h.copy()
    m = h.reshape(N // k, k, N // k, k).mean(axis=(1, 3))
    mm = mask.reshape(N // k, k, N // k, k).mean(axis=(1, 3)) > 0.5
    rep = np.repeat(np.repeat(m, k, 0), k, 1)
    rmask = np.repeat(np.repeat(mm, k, 0), k, 1)
    hh[rmask] = rep[rmask]
    return hh


# Open water merges into bigger blocks the deeper it is, outside the detailed biomes.
detail = (reef_w > 0.05) | (iw > 0.05) | (kp > 0.05) | (wr > 0.05) | (fl > 0.05) | (sk > 0.05) | (vw > 0.05)
H = blockify(H, 64, (H < -400) & ~detail)
H = blockify(H, 32, (H < -130) & (H >= -400) & ~detail)
H = blockify(H, 16, (H < -40) & (H >= -130) & ~detail)
H = blockify(H, 16, (vw > 0.05) & (radial(*VOLCANO) > 120))  # the volcano in 16-stud cells, crater aside

# The volcano's town-flat crater floor, the town plateau, and the street grid stay level.
tx0, tz0, tx1, tz1 = TOWN
town_mask = (X > tx0) & (X < tx1) & (Z > tz0) & (Z < tz1) & (H > 4)
H = np.where(town_mask, float(TOWN_Y), H)

T = terrace(H, radial(*VOLCANO) < 600)

# Biomes ------------------------------------------------------------------------------------------

biome = np.full((N, N), B["shelf"], dtype=np.int16)
biome[T < -560] = B["abyss"]
biome[(T < -170) & (T >= -560) & (Z < -1100)] = B["drop"]
biome[(Z > 1500) & (T < -30)] = B["south"]
biome[fl > 0.5] = B["flats"]
biome[sk > 0.5] = B["sunken"]
biome[kp > 0.5] = B["kelp"]
biome[wr > 0.5] = B["wrecks"]
biome[(vr < 820)] = B["volcano"]
biome[(dl > 0.95) & (dl < 1.75) & (T > -100)] = B["reef"]
biome[dl < 1.0] = B["lagoon"]
biome[T >= 0] = B["land"]
biome[(vr < 600) & (T >= 0)] = B["volcano"]  # Mount Brimstud is volcano above water too
biome[(lr < 120) & (T >= 0)] = B["land"]
biome[edge_d < 240] = B["edge"]

# Caves: the Sunless Grotto and the Blue Hole --------------------------------------------------

gx, gz, grx, grz, gfloor, gceil = GROTTO
gd = ellipse_d(gx, gz, grx, grz) + 0.08 * n_fine
grotto = gd < 1.0
void_floor = np.where(grotto, gfloor + 18 * n_fine + 40 * smooth(gd - 0.6), np.nan)
void_ceil = np.where(grotto, gceil + 60 * (1 - gd ** 2) + 14 * n_fine, np.nan)
void_floor = np.round(void_floor / 8) * 8
void_ceil = np.round(void_ceil / 8) * 8
hole = radial(BLUE_HOLE[0], BLUE_HOLE[1]) < BLUE_HOLE[2]
void_ceil = np.where(hole, 9999.0, void_ceil)  # the shaft is open all the way up
grotto = grotto | hole
void_floor = np.where(hole & np.isnan(void_floor), gfloor, void_floor)

# Materials ---------------------------------------------------------------------------------------

# (MaterialVariant, colour) per kind of ground. Colours are the plain part colour; the builder
# brightens them to make up for the materials' grey.
GROUND = {
    "sand_lagoon": ("SE_Sand", (200, 186, 146)),
    "sand_beach": ("SE_Sand", (226, 200, 144)),
    "sand_shelf": ("SE_Sand", (178, 164, 128)),
    "sand_flats": ("SE_Sand", (170, 170, 128)),
    "sand_grey": ("SE_Sand", (146, 150, 148)),
    "sand_south": ("SE_Sand", (176, 166, 132)),
    "reef_rock": ("SE_Rock", (190, 160, 142)),
    "reef_crest": ("SE_Coral", (232, 150, 140)),
    "kelp_rock": ("SE_Rock", (122, 112, 84)),
    "cliff": ("SE_Rock", (128, 128, 132)),
    "deep_rock": ("SE_Rock", (70, 76, 96)),
    "abyss_rock": ("SE_Rock", (48, 52, 72)),
    "basalt": ("SE_Rock", (52, 48, 50)),
    "basalt_land": ("SE_Rock", (92, 70, 64)),
    "basalt_red": ("SE_Rock", (124, 74, 60)),
    "ash": ("SE_Sand", (128, 118, 112)),
    "grass": ("SE_Studs", (122, 186, 92)),
    "grass_dark": ("SE_Studs", (98, 160, 80)),
    "paving": ("SE_Stone", (196, 192, 182)),
    "old_paving": ("SE_Stone", (150, 156, 164)),
    "islet_rock": ("SE_Rock", (150, 146, 140)),
    "edge_rock": ("SE_Rock", (28, 30, 40)),
    "grotto_rock": ("SE_Rock", (58, 56, 80)),
}
GKEYS = list(GROUND)
G = {k: i for i, k in enumerate(GKEYS)}

ground = np.full((N, N), G["sand_shelf"], dtype=np.int16)
ground[biome == B["lagoon"]] = G["sand_lagoon"]
ground[biome == B["reef"]] = G["reef_rock"]
ground[(biome == B["reef"]) & (T > -18)] = G["reef_crest"]
ground[biome == B["flats"]] = G["sand_flats"]
ground[biome == B["sunken"]] = G["old_paving"]
ground[biome == B["kelp"]] = G["kelp_rock"]
ground[biome == B["wrecks"]] = G["sand_grey"]
ground[biome == B["drop"]] = G["deep_rock"]
ground[biome == B["abyss"]] = G["abyss_rock"]
ground[biome == B["south"]] = G["sand_south"]
ground[biome == B["volcano"]] = G["basalt"]
ground[(biome == B["volcano"]) & (T > 0)] = G["basalt_land"]
ground[(biome == B["volcano"]) & (T > 150) & (T <= 330)] = G["basalt_red"]
ground[(biome == B["volcano"]) & (T > 330)] = G["ash"]
ground[biome == B["land"]] = G["grass"]
ground[(biome == B["land"]) & (T < 10)] = G["sand_beach"]
ground[(biome == B["land"]) & (T > 40)] = G["grass_dark"]
ground[town_mask] = G["grass"]
ground[(lr < 120) & (T >= 0)] = G["islet_rock"]
ground[biome == B["edge"]] = G["edge_rock"]
for cx, cz, r in SEAMOUNTS:
    ground[(radial(cx, cz) < r * 1.2) & (T > -60)] = G["reef_rock"]

# Greedy meshing ---------------------------------------------------------------------------------

def neighbour_min(top):
    """The lowest of each cell's four neighbours' tops (the map border counts as very deep)."""
    p = np.pad(top, 1, constant_values=-2400)
    return np.minimum.reduce([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:], top])


def greedy(top, bottom, kind, valid):
    """Merges cells with equal (top, bottom, kind) into rectangles. Returns
    [x0, z0, x1, z1, y0, y1, kind] in studs."""
    done = ~valid
    boxes = []
    rows, cols = top.shape
    for j in range(rows):
        i = 0
        while i < cols:
            if done[j, i]:
                i += 1
                continue
            t, b, k = top[j, i], bottom[j, i], kind[j, i]
            w = 1
            while i + w < cols and not done[j, i + w] and top[j, i + w] == t and bottom[j, i + w] == b and kind[j, i + w] == k and w * CELL < 2000:
                w += 1
            h = 1
            while j + h < rows and h * CELL < 2000:
                seg = slice(i, i + w)
                if (done[j + h, seg].any() or (top[j + h, seg] != t).any() or (bottom[j + h, seg] != b).any() or (kind[j + h, seg] != k).any()):
                    break
                h += 1
            done[j:j + h, i:i + w] = True
            boxes.append([
                -HALF + i * CELL, -HALF + j * CELL, -HALF + (i + w) * CELL, -HALF + (j + h) * CELL,
                float(b), float(t), int(k),
            ])
            i += w
    return boxes


def build_terrain():
    # Layer A: the ground, or the grotto's floor under it.
    top_a = np.where(grotto, void_floor, T)
    # A block only has to reach below its lowest neighbour's top. Rounding that down coarsely
    # gives neighbours along a contour equal bottoms, so they merge.
    q = np.where(top_a > -120, 8.0, 32.0)
    bottom_a = np.floor((neighbour_min(top_a) - 2) / q) * q
    # Land cells reach a little below sea level so the shore never shows a gap.
    bottom_a = np.minimum(bottom_a, np.where(top_a > 0, -6, bottom_a))
    # Cells with a tall exposed side are cliff rock rather than sand or grass.
    kind_a = ground.copy()
    tall = (top_a - neighbour_min(top_a)) > 20  # an exposed side taller than 20 studs
    cliff_kind = np.select(
        [biome == B["abyss"], biome == B["volcano"], biome == B["edge"], biome == B["kelp"]],
        [G["abyss_rock"], G["basalt"], G["edge_rock"], G["kelp_rock"]],
        default=G["cliff"],
    )
    kind_a = np.where(tall & (ground != G["reef_rock"]) & (ground != G["islet_rock"]), cliff_kind, kind_a)
    kind_a = np.where(grotto, G["grotto_rock"], kind_a)
    boxes = greedy(top_a, bottom_a, kind_a, np.ones_like(top_a, dtype=bool))
    # Layer B: the grotto's roof, from its ceiling up to the lagoon floor.
    roof = grotto & ~hole & (void_ceil < T)
    top_b = np.where(roof, T, 0)
    bot_b = np.where(roof, void_ceil, 0)
    kind_b = np.where(roof, ground, 0)
    boxes += greedy(top_b, bot_b, kind_b, roof)
    return boxes


# Placements --------------------------------------------------------------------------------------

def cell_of(x, z):
    i = int((x + HALF) // CELL)
    j = int((z + HALF) // CELL)
    return min(max(i, 0), N - 1), min(max(j, 0), N - 1)


def ground_y(x, z, floor=False):
    i, j = cell_of(x, z)
    if floor and grotto[j, i]:
        return float(void_floor[j, i])
    if grotto[j, i] and hole[j, i]:
        return float(void_floor[j, i])
    return float(T[j, i])


class Scatter:
    """Dart-throwing with a minimum spacing, per layer, so props don't pile up."""

    def __init__(self, spacing):
        self.spacing = spacing
        self.grid = {}

    def ok(self, x, z, r=None):
        r = r or self.spacing
        gi, gj = int(x // self.spacing), int(z // self.spacing)
        for di in range(-2, 3):
            for dj in range(-2, 3):
                for (px, pz, pr) in self.grid.get((gi + di, gj + dj), ()):
                    if (px - x) ** 2 + (pz - z) ** 2 < (max(r, pr)) ** 2:
                        return False
        return True

    def add(self, x, z, r=None):
        r = r or self.spacing
        self.grid.setdefault((int(x // self.spacing), int(z // self.spacing)), []).append((x, z, r))


def placements():
    rng = random.Random(SEED)
    props = []

    def put(kind, x, y, z, yaw=None, **params):
        props.append({"k": kind, "p": [round(x, 2), round(y, 2), round(z, 2)],
                      "r": round(yaw if yaw is not None else rng.uniform(0, 360), 1), **params})

    occupied = Scatter(10)

    def biome_at(x, z):
        i, j = cell_of(x, z)
        return BIOMES[biome[j, i]]

    def slope_at(x, z):
        i, j = cell_of(x, z)
        i0, i1, j0, j1 = max(i - 1, 0), min(i + 1, N - 1), max(j - 1, 0), min(j + 1, N - 1)
        return max(abs(T[j, i1] - T[j, i0]), abs(T[j1, i] - T[j0, i])) / (2 * CELL)

    def scatter(kinds, mask, count, spacing, tries=30, floor=False, params=None):
        """Places up to `count` props on random cells under `mask`, at least `spacing` studs from
        each other and from everything already placed."""
        cand = np.argwhere(mask)
        if len(cand) == 0:
            return 0
        placed = 0
        attempts = 0
        while placed < count and attempts < count * tries:
            attempts += 1
            j, i = cand[rng.randrange(len(cand))]
            x = -HALF + (i + rng.random()) * CELL
            z = -HALF + (j + rng.random()) * CELL
            if not occupied.ok(x, z, spacing):
                continue
            y = ground_y(x, z, floor)
            occupied.add(x, z, spacing)
            kind = rng.choices([k for k, _ in kinds], [w for _, w in kinds])[0]
            extra = params(kind, x, y, z) if params else {}
            put(kind, x, y, z, **extra)
            placed += 1
        return placed

    def in_biome(*names):
        return np.isin(biome, [B[n] for n in names]) & ~hole

    # --- Landmarks first, so dressing keeps clear of them.
    lx, lz = LIGHTHOUSE
    put("lighthouse", lx, ground_y(lx, lz), lz, yaw=0)
    occupied.add(lx, lz, 70)
    vx, vz = VOLCANO
    put("volcano_crater", vx, ground_y(vx, vz), vz, yaw=0, streams=lava_streams())
    occupied.add(vx, vz, 120)
    put("blue_hole_ring", BLUE_HOLE[0], ground_y(BLUE_HOLE[0] + BLUE_HOLE[2] + 12, BLUE_HOLE[1]), BLUE_HOLE[1], yaw=0, r=BLUE_HOLE[2])
    occupied.add(BLUE_HOLE[0], BLUE_HOLE[1], BLUE_HOLE[2] + 20)

    # Wrecks in the Galleon Graveyard. The big one stands on a ridge with its masts through the surface.
    wx, wz = WRECKS[0] - 120, WRECKS[1] + 40
    put("galleon", wx, ground_y(wx, wz) + 6, wz, yaw=28, length=150, tilt=8, masts=3, mast_h=150, broken=False)
    occupied.add(wx, wz, 110)
    for (dx, dz, yaw, length, tilt, broken) in [(330, 260, 120, 110, 18, True), (-300, -330, 250, 120, -12, True), (200, -380, 70, 90, 30, True)]:
        x, z = WRECKS[0] + dx, WRECKS[1] + dz
        put("galleon", x, ground_y(x, z) + 3, z, yaw=yaw, length=length, tilt=tilt, masts=2, mast_h=90, broken=broken)
        occupied.add(x, z, 80)

    # The abyss: a whale fall for scale and a sunken submarine.
    put("whale_fall", -620, ground_y(-620, -2000), -2000, yaw=35, length=420)
    occupied.add(-620, -2000, 240)
    put("sub_wreck", 900, ground_y(900, -1850), -1850, yaw=-20, length=150)
    occupied.add(900, -1850, 100)

    # The Sunless Grotto: a stone guardian head and crystal clusters.
    put("grotto_head", GROTTO[0] - 140, ground_y(GROTTO[0] - 140, GROTTO[1] + 60, floor=True), GROTTO[1] + 60, yaw=100)
    occupied.add(GROTTO[0] - 140, GROTTO[1] + 60, 60)

    # Seamount tops get a ring of coral.
    for cx, cz, r in SEAMOUNTS:
        put("seamount_marker", cx, ground_y(cx, cz), cz, yaw=0, r=r)

    # --- Studport town: a grid of streets with colourful buildings facing them.
    town = town_layout(rng)
    props.extend(town)
    for p in town:
        if p["k"] in ("building", "plaza", "fountain", "church"):
            occupied.add(p["p"][0], p["p"][2], 30)

    # The pier into the lagoon, the beach and its dressing.
    pier_x = -140
    shore_z = beach_shore(pier_x)
    put("pier", pier_x, 14, shore_z - 140, yaw=0, length=300, width=20)
    occupied.add(pier_x, shore_z - 150, 40)
    for z in range(int(shore_z - 260), int(shore_z), 40):
        occupied.add(pier_x, z, 24)
    put("harbour", 760, TOWN_Y, 1010, yaw=-90)
    occupied.add(760, 1010, 160)
    put("lookout", 430, ground_y(430, 1180), 1180, yaw=20)
    occupied.add(430, 1180, 24)
    put("seawall", -930, 0, 1010, yaw=0)

    # The Rusty Rig, south-east of the island: the southern bearing's landmark.
    put("rig", RIG[0], ground_y(*RIG), RIG[1], yaw=12)
    occupied.add(RIG[0], RIG[1], 90)

    island_land = (biome == B["land"]) & (radial(*VOLCANO) > 600) & (radial(*LIGHTHOUSE) > 140)
    beach = island_land & (T >= 2) & (T <= 9) & (Z < 1000) & (np.abs(X) < 800)
    scatter([("umbrella", 5), ("towel", 4), ("beach_hut", 1.2), ("palm", 3), ("lifeguard", 0.5), ("sandcastle", 1)],
            beach, 130, 13)
    scatter([("palm", 6), ("palm_pair", 2), ("bush", 3), ("rock_land", 1)],
            island_land & ~town_mask & (T >= 6), 190, 18)
    islet = (radial(*LIGHTHOUSE) < 130) & (radial(*LIGHTHOUSE) > 42) & (T >= 2)
    scatter([("bush", 4), ("rock_land", 2), ("seagrass", 1)], islet, 16, 11)
    volcano_land = (radial(*VOLCANO) < 470) & (T > 2) & (T < 160)
    scatter([("palm", 3), ("bush", 2), ("rock_land", 3), ("basalt_pillar", 1)], volcano_land, 70, 30)

    # --- The lagoon: seagrass tufts, small coral heads, rocks and starfish.
    scatter([("seagrass", 7), ("coral_head", 3), ("rock_small", 2), ("starfish", 2), ("clam", 1)],
            in_biome("lagoon") & (T < -6), 900, 14)
    # --- The reef: dense coral, densest near the crest.
    scatter([("coral_brain", 4), ("coral_branch", 5), ("coral_table", 3), ("coral_tube", 3), ("coral_fan", 3),
             ("anemone", 3), ("sponge", 2), ("rock_small", 2)],
            in_biome("reef") & (T < -9) & (T > -40), 2600, 10)
    scatter([("coral_brain", 3), ("coral_table", 3), ("coral_fan", 3), ("sponge", 3), ("rock_small", 3)],
            in_biome("reef") & (T <= -40), 700, 16)
    # Seamount crowns: a cap of coral on each spire.
    for cx, cz, r in SEAMOUNTS:
        scatter([("coral_brain", 3), ("coral_branch", 3), ("coral_fan", 2), ("anemone", 2), ("sponge", 1)],
                (radial(cx, cz) < r * 1.1) & (T > -60), 40, 9)
    # --- The turtle flats: wide meadows of seagrass.
    scatter([("seagrass", 10), ("seagrass_patch", 4), ("rock_small", 1), ("coral_head", 1)],
            in_biome("flats"), 900, 16)
    # --- Kelpwood: kelp in clusters with lanes between them, boulders.
    kelp_clusters(rng, put, occupied)
    scatter([("rock_big", 3), ("rock_small", 2), ("seagrass", 1)], in_biome("kelp"), 160, 30)
    # --- The graveyard: debris, barrels, chests and dark rocks.
    scatter([("barrel", 4), ("crate", 3), ("chest", 1), ("cannon", 2), ("plank_debris", 4), ("rock_big", 2), ("anchor", 0.6)],
            in_biome("wrecks"), 260, 18)
    # --- The drowned district is laid out with the town.
    props.extend(sunken_layout(rng, occupied))
    # --- The open shelf: sparse rocks and the odd seagrass patch, so open water stays open.
    scatter([("rock_big", 2), ("rock_small", 3), ("seagrass_patch", 2)], in_biome("shelf", "south"), 300, 60)
    # --- The rig's debris field: barrels, crates and sea mines on chains.
    scatter([("barrel", 3), ("crate", 2), ("mine", 2), ("rock_big", 1)], (radial(*RIG) < 320) & (radial(*RIG) > 70), 40, 26)
    # --- The North Drop and the abyss: glowing coral, crystals and black smokers.
    scatter([("glow_coral", 5), ("crystal", 2), ("rock_big", 2), ("smoker", 1)], in_biome("abyss"), 520, 42)
    scatter([("rock_big", 3), ("glow_coral", 1)], in_biome("drop"), 160, 50)
    # --- The volcano's flanks: vents and basalt pillars.
    scatter([("vent", 3), ("basalt_pillar", 4), ("rock_big", 2)], (biome == B["volcano"]) & (T < -20), 260, 34)
    # --- The grotto floor: crystals and glowing plants.
    scatter([("crystal", 4), ("glow_plant", 5), ("glow_coral", 2)], grotto & ~hole, 130, 18, floor=True)
    return props


def lava_streams():
    """Two lava falls from the crater rim down the terraces toward the bay, as polylines of
    terrace-top points [x, y, z] every 8 studs."""
    out = []
    vx, vz = VOLCANO
    for deg in (35.0, 75.0):
        a = math.radians(deg)
        pts = []
        r = 80.0
        while r < 700:
            x, z = vx + math.cos(a) * r, vz + math.sin(a) * r
            y = ground_y(x, z)
            if y < 1:
                break
            if not pts or abs(pts[-1][1] - y) > 0.5 or r - pts[-1][3] >= 32:
                pts.append([round(x, 1), y, round(z, 1), r])
            r += 8
        out.append([[p[0], p[1], p[2]] for p in pts])
    return out


def beach_shore(x):
    """The z of the island's north shoreline at x (first land cell going south from the lagoon)."""
    i, _ = cell_of(x, 0)
    for j in range(N):
        z = -HALF + (j + 0.5) * CELL
        if z > LAGOON[1] and T[j, i] >= 0:
            return z
    return 800.0


def town_layout(rng):
    """Studport's street grid on the island plateau: east-west streets and north-south lanes, with
    building lots along them, a plaza with a fountain and a church, lamps, benches and poles."""
    out = []
    x0, z0, x1, z1 = TOWN
    PALETTE = [
        (232, 196, 96), (212, 118, 78), (204, 78, 74), (96, 136, 196), (226, 146, 196), (156, 196, 98),
        (156, 124, 206), (238, 224, 186), (96, 178, 176), (238, 168, 90),
    ]
    streets_z = [960.0, 1100.0]  # east-west streets
    lanes_x = [-520.0, -330.0, -140.0, 60.0, 240.0]  # north-south lanes
    STREET_W, LANE_W = 32.0, 26.0
    for z in streets_z:
        out.append({"k": "road", "p": [round((x0 + x1) / 2, 1), TOWN_Y, z], "r": 0, "length": round(x1 - x0, 1), "width": STREET_W})
    # Lanes run between the streets (and from the promenade and to the town's back edge), so no
    # two road slabs overlap.
    stops = [890.0] + [v for z in streets_z for v in (z - STREET_W / 2 - 8, z + STREET_W / 2 + 8)] + [z1 - 10]
    for x in lanes_x:
        for a, b in zip(stops[0::2], stops[1::2]):
            if b - a > 12:
                out.append({"k": "road", "p": [x, TOWN_Y, round((a + b) / 2, 1)], "r": 90, "length": round(b - a, 1), "width": LANE_W})
    # The promenade: a boardwalk along the seafront, between the beach and the first row.
    out.append({"k": "promenade", "p": [round((x0 + x1) / 2, 1), TOWN_Y, 875.0], "r": 0, "length": round(x1 - x0, 1), "width": 30})
    plaza_x, plaza_z = -235.0, 1030.0
    church_z = 1150.0
    out.append({"k": "plaza", "p": [plaza_x, TOWN_Y, plaza_z], "r": 0, "size": 90})
    out.append({"k": "fountain", "p": [plaza_x, TOWN_Y, plaza_z], "r": 0})
    out.append({"k": "church", "p": [plaza_x, TOWN_Y, church_z], "r": 0})
    # Lots: along each side of each east-west street, between lanes.
    edges = [x0 + 20] + lanes_x + [x1 - 20]
    used = []
    for z in streets_z:
        for side in (-1, 1):
            front_z = z + side * (STREET_W / 2 + 8)  # 8-stud sidewalk
            for a, b in zip(edges[:-1], edges[1:]):
                xa, xb = a + LANE_W / 2 + 4, b - LANE_W / 2 - 4
                x = xa
                while x < xb - 16:
                    w = rng.choice([24, 28, 32, 36])
                    if x + w > xb:
                        w = xb - x
                        if w < 18:
                            break
                    cx = x + w / 2
                    depth = rng.choice([22, 26, 30])
                    cz = front_z + side * depth / 2
                    if abs(cx - plaza_x) < 70 and abs(cz - plaza_z) < 80:
                        x += w
                        continue
                    if abs(cx - plaza_x) < 45 and abs(cz - church_z) < 45:
                        x += w
                        continue
                    floors = rng.choices([2, 3, 4], [3, 5, 2])[0]
                    colour = PALETTE[rng.randrange(len(PALETTE))]
                    # Fronts are local -Z. The seafront row faces the beach (north); the others face their street.
                    if z == streets_z[0] and side < 0:
                        yaw = 0
                    else:
                        yaw = 180 if side < 0 else 0
                    out.append({
                        "k": "building", "p": [round(cx, 1), TOWN_Y, round(cz, 1)], "r": yaw, "w": round(w, 1), "d": depth,
                        "floors": floors, "c": list(colour), "style": rng.randrange(4), "ivy": rng.random() < 0.45,
                        "awning": rng.random() < 0.35, "roof": rng.choice(["flat", "flat", "pitched"]), "seed": rng.randrange(1 << 30),
                    })
                    used.append((cx, cz))
                    x += w
    # Street dressing.
    for z in streets_z:
        for side in (-1, 1):
            kz = z + side * (STREET_W / 2 + 3)
            x = x0 + 40
            while x < x1 - 30:
                out.append({"k": "lamp", "p": [round(x, 1), KERB_Y, round(kz, 1)], "r": 0 if side > 0 else 180})
                if rng.random() < 0.5:
                    out.append({"k": rng.choice(["bench", "hydrant", "bin", "mailbox"]), "p": [round(x + 12, 1), KERB_Y, round(kz, 1)], "r": 0 if side > 0 else 180})
                x += 70
        out.append({"k": "power_line", "p": [round(x0 + 30, 1), KERB_Y, z - STREET_W / 2 - 2], "r": 0, "length": round(x1 - x0 - 60, 1), "span": 90})
    return out


def sunken_layout(rng, occupied):
    """The Drowned District: the old half of Studport the sea took. Wider streets (sharks up to L
    swim them), faded buildings, some collapsed, and the clock tower that breaks the surface."""
    out = []
    x0, z0, x1, z1 = SUNKEN
    x0 += 140
    x1 -= 140
    z0 += 140
    z1 -= 140
    FADED = [(196, 170, 120), (176, 120, 100), (130, 150, 176), (186, 150, 176), (150, 170, 130), (200, 190, 170)]
    streets = [z0 + 120, z0 + 420, z0 + 700]
    lanes = [x0 + 90, x0 + 360, x0 + 620]
    y = -60.0
    for z in streets:
        out.append({"k": "old_road", "p": [round((x0 + x1) / 2, 1), y, round(z, 1)], "r": 0, "length": round(x1 - x0, 1), "width": 56})
    for x in lanes:
        out.append({"k": "old_road", "p": [round(x, 1), y, round((z0 + z1) / 2, 1)], "r": 90, "length": round(z1 - z0, 1), "width": 48})
    tower_x, tower_z = x0 + 360, z0 + 270
    out.append({"k": "clock_tower", "p": [round(tower_x, 1), y, round(tower_z, 1)], "r": 15, "height": 84})
    occupied.add(tower_x, tower_z, 60)
    for z in streets:
        for side in (-1, 1):
            fz = z + side * 36
            for a, b in zip([x0] + lanes, lanes + [x1]):
                x = a + 34
                while x < b - 40:
                    w = rng.choice([28, 32, 36, 40])
                    cx = x + w / 2
                    depth = rng.choice([26, 30, 34])
                    cz = fz + side * depth / 2
                    if abs(cx - tower_x) < 60 and abs(cz - tower_z) < 60:
                        x += w + 10
                        continue
                    floors = rng.choices([1, 2, 3, 4], [2, 4, 4, 1])[0]
                    out.append({
                        "k": "drowned_building", "p": [round(cx, 1), y, round(cz, 1)], "r": 180 if side < 0 else 0,
                        "w": w, "d": depth, "floors": floors, "c": list(FADED[rng.randrange(len(FADED))]),
                        "style": rng.randrange(4), "collapsed": rng.random() < 0.3, "seed": rng.randrange(1 << 30),
                    })
                    occupied.add(cx, cz, 26)
                    x += w + rng.choice([6, 10, 16])
    return out


def kelp_clusters(rng, put, occupied):
    """Kelp grows in clusters of 6-16 stalks, with lanes of 60-150 studs between clusters so big
    sharks can pass, and clearings around the boulders."""
    cx, cz, r = KELP
    clusters = Scatter(130)
    tries = 0
    count = 0
    while count < 70 and tries < 4000:
        tries += 1
        a = rng.uniform(0, 2 * math.pi)
        d = r * math.sqrt(rng.uniform(0, 1)) * 0.95
        x, z = cx + d * math.cos(a), cz + d * math.sin(a)
        if not clusters.ok(x, z):
            continue
        clusters.add(x, z)
        count += 1
        n = rng.randint(6, 16)
        spread = rng.uniform(26, 48)
        for _ in range(n):
            ox, oz = rng.gauss(0, spread / 2), rng.gauss(0, spread / 2)
            kx, kz = x + ox, z + oz
            y = ground_y(kx, kz)
            height = min(-y - rng.uniform(4, 20), rng.uniform(70, 125))
            if height < 30:
                continue
            put("kelp", kx, y, kz, height=round(height, 1), seed=rng.randrange(1 << 30))
            occupied.add(kx, kz, 6)


# Output ------------------------------------------------------------------------------------------

def biome_grid_string(size=32):
    """The biome of each size x size block, one character per block, rows north to south."""
    k = size // CELL
    m = N // k
    chars = []
    for j in range(m):
        row = []
        for i in range(m):
            block = biome[j * k:(j + 1) * k, i * k:(i + 1) * k]
            vals, counts = np.unique(block, return_counts=True)
            row.append(chr(ord("a") + int(vals[np.argmax(counts)])))
        chars.append("".join(row))
    return chars


def coasts():
    """The waterline, and the line round Rainbow Reef where the swell breaks on it (its crest is -10 to -14)."""
    shores = coastlines.lines(H, cs, 0.0, "shore")
    reefs = coastlines.lines(H, cs, -16.0, "reef", mask=biome == B["reef"], spacing=24.0)
    return shores + reefs


def write_luau(spawn):
    rows = biome_grid_string()
    lines = [
        "--!strict",
        "-- Generated by prototypes/map/tools/mapgen.py. Do not edit by hand.",
        "-- Spec: wiki/systems/map.md",
        "",
        "local MapData = {}",
        "",
        "MapData.HALF = %d -- the map spans -HALF..HALF studs on X and Z" % HALF,
        "MapData.SEA_LEVEL_Y = 0",
        "MapData.BIOME_CELL = 32 -- studs per biome grid cell",
        "MapData.BIOMES = { %s }" % ", ".join('"%s"' % b for b in BIOMES),
        "-- One character per cell (a = BIOMES[1]), rows from north (-Z) to south (+Z).",
        "MapData.biomeRows = {",
    ]
    for r in rows:
        lines.append('\t"%s",' % r)
    lines += [
        "}",
        "",
        "MapData.SPAWN = Vector3.new(%.1f, %.1f, %.1f)" % spawn,
        "-- Where avatars start (the explorer, with the game off).",
        "MapData.AVATAR_SPAWN = Vector3.new(%.1f, %.1f, %.1f)" % AVATAR_SPAWN,
        "MapData.LANDMARKS = {",
        "\tLighthouse = Vector3.new(%.1f, 0, %.1f)," % LIGHTHOUSE,
        "\tVolcano = Vector3.new(%.1f, 0, %.1f)," % VOLCANO,
        "\tBlueHole = Vector3.new(%.1f, 0, %.1f)," % BLUE_HOLE[:2],
        "\tTown = Vector3.new(%.1f, %d, %.1f)," % (-235.0, TOWN_Y, 1030.0),
        "}",
        "-- Where G jumps to, in order.",
        "MapData.PLACES = {",
    ]
    lines += [
        "\t{ name = %s, at = Vector3.new(%.1f, %.1f, %.1f), face = Vector3.new(%.1f, %.1f, %.1f) }," % (json.dumps(name), *at, *face)
        for name, at, face in PLACES
    ]
    lines += [
        "}",
        "-- The Sunless Grotto under the lagoon: deeper than this inside its circle uses the grotto look.",
        "MapData.GROTTO = { x = %.1f, z = %.1f, rx = %.1f, rz = %.1f, ceiling = %.1f }" % (GROTTO[0], GROTTO[1], GROTTO[2], GROTTO[3], GROTTO[5] + 40),
        *coastlines.luau(coasts()),
        "",
        "return MapData",
        "",
    ]
    with open(LUAU, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))


BIOME_COLOURS = {
    "edge": (10, 12, 20), "shelf": (70, 140, 190), "lagoon": (90, 220, 220), "reef": (240, 130, 150),
    "flats": (120, 190, 150), "sunken": (150, 140, 210), "kelp": (120, 150, 60), "wrecks": (110, 130, 140),
    "drop": (40, 70, 120), "abyss": (25, 30, 70), "volcano": (180, 80, 40), "land": (130, 200, 90), "south": (80, 120, 160),
}
LABELS = [
    ("Studport", -235, 1010), ("Lagoon (spawn)", 0, 280), ("Rainbow Reef", -560, -40), ("Blue Hole", 330, 160),
    ("Lighthouse", 700, -265), ("Turtle Flats", 1380, 640), ("Drowned District", -1240, 880), ("Kelpwood", -1120, -900),
    ("Galleon Graveyard", 1620, -860), ("Rusty Rig", 1450, 1880), ("North Drop", 0, -1420), ("Abyss", 0, -2100), ("Mt Brimstud", -2330, -470),
    ("The Edge", 0, -2950), ("Open shelf", 300, -900),
]


def previews(boxes, props):
    os.makedirs(SHOTS, exist_ok=True)
    # Biome colours shaded by height.
    img = np.zeros((N, N, 3))
    for name, col in BIOME_COLOURS.items():
        img[biome == B[name]] = np.array(col) / 255
    shade = np.clip(0.55 + 0.45 * (np.tanh(T / 300) + 1) / 2, 0, 1)
    gy, gx = np.gradient(T)
    hill = np.clip(0.85 + (gx - gy) * 0.02, 0.55, 1.15)
    img = np.clip(img * shade[..., None] * hill[..., None], 0, 1)
    img[grotto & ~hole] = img[grotto & ~hole] * 0.75 + np.array([0.6, 0.3, 0.9]) * 0.25
    pic = Image.fromarray((img * 255).astype(np.uint8)).resize((1536, 1536), Image.NEAREST)
    d = ImageDraw.Draw(pic)
    sc = 1536 / (2 * HALF)
    for p in props:
        x, _, z = p["p"]
        px, pz = (x + HALF) * sc, (z + HALF) * sc
        if p["k"] in ("building", "drowned_building"):
            d.rectangle([px - 2, pz - 2, px + 2, pz + 2], fill=tuple(p["c"]))
        elif p["k"] == "kelp":
            d.point((px, pz), fill=(60, 90, 20))
        elif p["k"].startswith("coral") or p["k"] in ("anemone", "sponge"):
            d.point((px, pz), fill=(255, 210, 120))
        elif p["k"] in ("lighthouse", "galleon", "clock_tower", "whale_fall", "sub_wreck", "grotto_head", "volcano_crater", "pier", "harbour"):
            d.ellipse([px - 6, pz - 6, px + 6, pz + 6], outline=(255, 255, 255), width=2)
    try:
        font = ImageFont.truetype("arial.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    for text, x, z in LABELS:
        px, pz = (x + HALF) * sc, (z + HALF) * sc
        d.text((px + 1, pz + 1), text, fill=(0, 0, 0), font=font, anchor="mm")
        d.text((px, pz), text, fill=(255, 255, 255), font=font, anchor="mm")
    # A 500-stud scale bar.
    d.rectangle([40, 1490, 40 + 500 * sc, 1500], fill=(255, 255, 255))
    d.text((40, 1468), "500 studs", fill=(255, 255, 255), font=font)
    pic.save(os.path.join(SHOTS, "map_top.png"))
    # Depth map.
    dep = np.clip((T + 1100) / 1500, 0, 1)
    Image.fromarray((dep * 255).astype(np.uint8)).resize((768, 768)).save(os.path.join(SHOTS, "map_depth.png"))


def main():
    os.makedirs(BUILD, exist_ok=True)
    boxes = build_terrain()
    props = placements()
    spawn_x, spawn_z = 0.0, 420.0
    spawn = (spawn_x, ground_y(spawn_x, spawn_z) + 14, spawn_z)
    with open(os.path.join(BUILD, "terrain.json"), "w") as f:
        json.dump({"ground": [[k, GROUND[k][0], list(GROUND[k][1])] for k in GKEYS], "boxes": boxes}, f)
    with open(os.path.join(BUILD, "props.json"), "w") as f:
        json.dump(props, f)
    write_luau(spawn)
    previews(boxes, props)
    kinds = {}
    for p in props:
        kinds[p["k"]] = kinds.get(p["k"], 0) + 1
    print("terrain boxes:", len(boxes))
    print("props:", len(props), dict(sorted(kinds.items(), key=lambda kv: -kv[1])))
    print("height range: %.0f .. %.0f" % (T.min(), T.max()))
    print("spawn:", spawn)


if __name__ == "__main__":
    main()
