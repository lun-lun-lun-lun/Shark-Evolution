"""Generates the test tank: a small, plain map for testing the game quickly, built in place of Brickwater Bay.

    python tools/testmap.py            writes build/*.json, src/shared/Map/MapData.luau, shots/testmap_top.png

These are the files tools/mapgen.py writes, so `python tools/build.py all` builds the tank in the open place,
and `python tools/mapgen.py` then `python tools/build.py all` bring the bay back. Spec: wiki/systems/map.md,
"The test tank".

Layout (north is -Z, sea level y = 0), 800 studs across:
  - A flat sand floor 60 studs down: the open shelf.
  - The lagoon in the middle, 20 down, where sharks start.
  - An island along the south: a flat beach 6 studs up, then grass at 12.
  - A reef patch north-east of the lagoon, its crest 12 down.
  - The pit north-west: terraced walls down to an abyss floor 600 down.
  - The edge: a band round the border where the floor falls to 400.
Only these biomes exist, so only the species that live in them are placed.
"""
from __future__ import annotations

import json
import os
import random

import numpy as np
from PIL import Image, ImageDraw

import coastlines

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BUILD = os.path.join(ROOT, "build")
SHOTS = os.path.join(ROOT, "shots")
LUAU = os.path.join(ROOT, "src", "shared", "Map", "MapData.luau")

HALF = 400  # the tank spans -HALF..HALF on X and Z
CELL = 8  # terrain cell, studs
N = 2 * HALF // CELL
SEED = 20261103

# The same biome ids as the bay (tools/mapgen.py), so the looks and the game read them the same way.
BIOMES = [
    "edge", "shelf", "lagoon", "reef", "flats", "sunken", "kelp", "wrecks", "drop", "abyss",
    "volcano", "land", "south",
]
B = {name: i for i, name in enumerate(BIOMES)}

FLOOR = -60.0  # the open shelf
LAGOON = (0.0, 70.0, 170.0, 110.0)  # cx, cz, rx, rz
LAGOON_FLOOR = -20.0
ISLAND = (0.0, 270.0, 320.0, 80.0)  # cx, cz, rx, rz
BEACH_Y = 6.0  # the beach's flat top: dry, clear of most of the swell
GRASS_Y = 12.0
BEACH_DEPTH = 32.0  # studs of beach from the waterline before the grass
REEF = (210.0, -120.0, 95.0)  # cx, cz, radius
REEF_CREST = -12.0
PIT = (-200.0, -170.0, 125.0, 50.0)  # cx, cz, rim radius, floor radius
PIT_FLOOR = -600.0
EDGE_BAND = 40.0  # studs from the border that are the edge
EDGE_FLOOR = -400.0

cs = -HALF + (np.arange(N) + 0.5) * CELL
X, Z = np.meshgrid(cs, cs)  # [row = z, col = x]


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def ellipse_d(cx, cz, rx, rz):
    return np.sqrt(((X - cx) / rx) ** 2 + ((Z - cz) / rz) ** 2)


def radial(cx, cz):
    return np.sqrt((X - cx) ** 2 + (Z - cz) ** 2)


# Heights ----------------------------------------------------------------------------------------

bumps = np.random.default_rng(SEED).integers(-1, 2, (N, N)) * 2.0  # the reef crest's lumps

H = np.full((N, N), FLOOR)

# The lagoon: a shallow bowl that slopes back down to the floor.
dl = ellipse_d(*LAGOON)
H = np.maximum(H, lerp(LAGOON_FLOOR, FLOOR, smooth((dl - 1) / 0.6)))

# The island: its depth inside the shore in studs (about, measured across its short axis).
di = ellipse_d(*ISLAND)
inside = (1 - di) * ISLAND[3]
beach = lerp(1.0, BEACH_Y, smooth(inside / 6))
land_h = np.where(inside < BEACH_DEPTH, beach, lerp(BEACH_Y, GRASS_Y, smooth((inside - BEACH_DEPTH) / 8)))
apron = lerp(-2.0, FLOOR, smooth(-inside / 50))
H = np.where(inside > 0, land_h, np.maximum(H, apron))

# The reef patch: a flat-topped crest with lumps, sloping to the floor.
rr = radial(REEF[0], REEF[1])
reef_t = smooth((REEF[2] - rr) / (REEF[2] * 0.4))
H = np.maximum(H, lerp(FLOOR, REEF_CREST + bumps, reef_t))

# The pit: a funnel from the floor at its rim to the abyss floor.
pr = radial(PIT[0], PIT[1])
pit_h = lerp(PIT_FLOOR, FLOOR, smooth((pr - PIT[3]) / (PIT[2] - PIT[3])))
H = np.where(pr < PIT[2], np.minimum(H, pit_h), H)

# The edge: the floor falls away near the border.
edge_d = HALF - np.maximum(np.abs(X), np.abs(Z))
H = lerp(H, EDGE_FLOOR, smooth((EDGE_BAND - edge_d) / (EDGE_BAND * 0.6)))


def terrace(h):
    """Rounds heights to the bay's terraces: 1 stud on land under 10, 4 above, 2 just under the surface,
    4 to -40, then 8, 16 and 32 going down."""
    def q(v, step):
        return np.round(v / step) * step
    out = np.where(h >= 10, q(h, 4), q(h, 1))
    out = np.where((h < 0) & (h >= -12), q(h, 2), out)
    out = np.where((h < -12) & (h >= -40), q(h, 4), out)
    out = np.where((h < -40) & (h >= -120), q(h, 8), out)
    out = np.where((h < -120) & (h >= -300), q(h, 16), out)
    out = np.where(h < -300, q(h, 32), out)
    return out


T = terrace(H)

# Biomes ------------------------------------------------------------------------------------------

biome = np.full((N, N), B["shelf"], dtype=np.int16)
biome[(pr < PIT[2]) & (T < -100)] = B["drop"]
biome[T < -560] = B["abyss"]
biome[rr < REEF[2]] = B["reef"]
biome[dl < 1.0] = B["lagoon"]
biome[T >= 0] = B["land"]
biome[edge_d < EDGE_BAND] = B["edge"]

# Materials: the bay's ground kinds that the tank uses -------------------------------------------

GROUND = {
    "sand_lagoon": ("SE_Sand", (200, 186, 146)),
    "sand_beach": ("SE_Sand", (226, 200, 144)),
    "sand_shelf": ("SE_Sand", (178, 164, 128)),
    "reef_rock": ("SE_Rock", (190, 160, 142)),
    "reef_crest": ("SE_Coral", (232, 150, 140)),
    "cliff": ("SE_Rock", (128, 128, 132)),
    "deep_rock": ("SE_Rock", (70, 76, 96)),
    "abyss_rock": ("SE_Rock", (48, 52, 72)),
    "grass": ("SE_Studs", (122, 186, 92)),
    "edge_rock": ("SE_Rock", (28, 30, 40)),
}
GKEYS = list(GROUND)
G = {k: i for i, k in enumerate(GKEYS)}

ground = np.full((N, N), G["sand_shelf"], dtype=np.int16)
ground[biome == B["lagoon"]] = G["sand_lagoon"]
ground[biome == B["reef"]] = G["reef_rock"]
ground[(biome == B["reef"]) & (T > -18)] = G["reef_crest"]
ground[biome == B["drop"]] = G["deep_rock"]
ground[biome == B["abyss"]] = G["abyss_rock"]
ground[biome == B["land"]] = G["grass"]
ground[(biome == B["land"]) & (T < 10)] = G["sand_beach"]
ground[biome == B["edge"]] = G["edge_rock"]


# Greedy meshing, as in tools/mapgen.py -----------------------------------------------------------

def neighbour_min(top):
    """The lowest of each cell's four neighbours' tops (the border counts as very deep)."""
    p = np.pad(top, 1, constant_values=-2400)
    return np.minimum.reduce([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:], top])


def greedy(top, bottom, kind):
    """Merges cells with equal (top, bottom, kind) into rectangles: [x0, z0, x1, z1, y0, y1, kind] in studs."""
    done = np.zeros_like(top, dtype=bool)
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
            while i + w < cols and not done[j, i + w] and top[j, i + w] == t and bottom[j, i + w] == b and kind[j, i + w] == k:
                w += 1
            h = 1
            while j + h < rows:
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
    q = np.where(T > -120, 8.0, 32.0)
    bottom = np.floor((neighbour_min(T) - 2) / q) * q
    bottom = np.minimum(bottom, np.where(T > 0, -6, bottom))  # land reaches under the waterline
    tall = (T - neighbour_min(T)) > 20
    cliff = np.select([biome == B["drop"], biome == B["abyss"], biome == B["edge"]],
                      [G["deep_rock"], G["abyss_rock"], G["edge_rock"]], default=G["cliff"])
    kind = np.where(tall & (ground != G["reef_rock"]) & (ground != G["reef_crest"]), cliff, ground)
    return greedy(T, bottom, kind)


# Placements --------------------------------------------------------------------------------------

def ground_y(x, z):
    i = min(max(int((x + HALF) // CELL), 0), N - 1)
    j = min(max(int((z + HALF) // CELL), 0), N - 1)
    return float(T[j, i]), int(biome[j, i])


def placements():
    """A few of the bay's props in each part of the tank, spaced so they don't overlap."""
    rng = random.Random(SEED)
    props = []
    taken: list[tuple[float, float, float]] = []

    def free(x, z, r):
        return all((px - x) ** 2 + (pz - z) ** 2 >= (r + pr) ** 2 for px, pz, pr in taken)

    def scatter(kind, count, where, r, test):
        placed, tries = 0, 0
        while placed < count and tries < count * 200:
            tries += 1
            cx, cz, radius = where
            x, z = cx + rng.uniform(-radius, radius), cz + rng.uniform(-radius, radius)
            y, b = ground_y(x, z)
            if not test(y, b) or not free(x, z, r):
                continue
            taken.append((x, z, r))
            props.append({"k": kind, "p": [round(x, 2), y, round(z, 2)], "r": round(rng.uniform(0, 360), 1)})
            placed += 1

    island = (ISLAND[0], ISLAND[1], ISLAND[2])
    on_beach = lambda y, b: b == B["land"] and 4 <= y <= 9  # noqa: E731
    on_grass = lambda y, b: b == B["land"] and y >= 10  # noqa: E731
    scatter("beach_hut", 2, island, 10, on_beach)
    scatter("lifeguard", 1, island, 6, on_beach)
    scatter("umbrella", 8, island, 5, on_beach)
    scatter("towel", 8, island, 3, on_beach)
    scatter("sandcastle", 3, island, 3, on_beach)
    scatter("palm", 14, island, 6, lambda y, b: on_beach(y, b) or on_grass(y, b))
    scatter("bush", 10, island, 4, on_grass)

    lagoon = (LAGOON[0], LAGOON[1], LAGOON[2])
    in_lagoon = lambda y, b: b == B["lagoon"]  # noqa: E731
    scatter("seagrass", 40, lagoon, 3, in_lagoon)
    scatter("starfish", 12, lagoon, 2, in_lagoon)
    scatter("clam", 6, lagoon, 2, in_lagoon)
    scatter("rock_small", 8, lagoon, 4, in_lagoon)

    reef = (REEF[0], REEF[1], REEF[2])
    on_reef = lambda y, b: b == B["reef"] and y > -40  # noqa: E731
    for kind, count in (("coral_brain", 14), ("coral_branch", 14), ("coral_fan", 10), ("coral_table", 8),
                        ("coral_head", 4), ("anemone", 10), ("sponge", 8)):
        scatter(kind, count, reef, 5, on_reef)

    shelf = (0.0, -100.0, HALF - EDGE_BAND)
    on_shelf = lambda y, b: b == B["shelf"] and y <= -56  # noqa: E731
    scatter("rock_big", 10, shelf, 14, on_shelf)
    scatter("rock_small", 24, shelf, 5, on_shelf)
    scatter("seagrass_patch", 12, shelf, 8, on_shelf)

    pit = (PIT[0], PIT[1], PIT[3])
    on_floor = lambda y, b: b == B["abyss"]  # noqa: E731
    scatter("crystal", 10, pit, 5, on_floor)
    scatter("glow_coral", 10, pit, 4, on_floor)
    scatter("glow_plant", 6, pit, 4, on_floor)
    return props


# Output ------------------------------------------------------------------------------------------

def biome_grid_string(size=32):
    """The biome of each size x size block, one character per block, rows north to south."""
    k = size // CELL
    m = N // k
    rows = []
    for j in range(m):
        row = []
        for i in range(m):
            block = biome[j * k:(j + 1) * k, i * k:(i + 1) * k]
            vals, counts = np.unique(block, return_counts=True)
            row.append(chr(ord("a") + int(vals[np.argmax(counts)])))
        rows.append("".join(row))
    return rows


def v3(p):
    return "Vector3.new(%.1f, %.1f, %.1f)" % p


def coasts():
    """The waterline, and the line round the reef where the swell breaks on it."""
    shores = coastlines.lines(H, cs, 0.0, "shore")
    reefs = coastlines.lines(H, cs, REEF_CREST - 4.0, "reef", mask=rr < REEF[2], spacing=24.0)
    return shores + reefs


def write_luau(spawn, avatar_spawn):
    beach_y, _ = ground_y(0, ISLAND[1] - ISLAND[3] + 16)
    places = [
        ("The Lagoon (spawn)", spawn, (spawn[0], spawn[1], spawn[2] - 120)),
        ("The Reef", (REEF[0] - 120, -16.0, REEF[1] + 60), (REEF[0], -14.0, REEF[1])),
        ("The Pit", (PIT[0] + 60, -40.0, PIT[1] + 90), (PIT[0], -200.0, PIT[1])),
        ("The Pit floor", (PIT[0] + 30, PIT_FLOOR + 30, PIT[1] + 30), (PIT[0], PIT_FLOOR + 5, PIT[1])),
        ("The Edge", (0.0, -50.0, -HALF + 80), (0.0, -150.0, -HALF)),
        ("The beach", (-60.0, beach_y + 10, ISLAND[1] - ISLAND[3] - 30), (0.0, beach_y + 4, ISLAND[1] - ISLAND[3] + 20)),
    ]
    lines = [
        "--!strict",
        "-- Generated by prototypes/map/tools/testmap.py (the test tank). Do not edit by hand.",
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
    lines += ['\t"%s",' % r for r in biome_grid_string()]
    lines += [
        "}",
        "",
        "-- The game lays out no life here and sends no hunters: Studio's spawner adds them.",
        "MapData.SPAWNS = false",
        "MapData.SPAWN = %s" % v3(spawn),
        "-- Where avatars start (the explorer, with the game off).",
        "MapData.AVATAR_SPAWN = %s" % v3(avatar_spawn),
        "MapData.LANDMARKS = {",
        "\tReef = Vector3.new(%.1f, 0, %.1f)," % (REEF[0], REEF[1]),
        "\tPit = Vector3.new(%.1f, 0, %.1f)," % (PIT[0], PIT[1]),
        "\tBeach = Vector3.new(%.1f, %.1f, %.1f)," % (0.0, BEACH_Y, ISLAND[1] - ISLAND[3] + 16),
        "}",
        "-- Where G jumps to, in order.",
        "MapData.PLACES = {",
    ]
    lines += ["\t{ name = %s, at = %s, face = %s }," % (json.dumps(name), v3(at), v3(face)) for name, at, face in places]
    lines += [
        "}",
        "-- The tank has no grotto: this one is never entered.",
        "MapData.GROTTO = { x = 0, z = 0, rx = 1, rz = 1, ceiling = -100000 }",
        *coastlines.luau(coasts()),
        "",
        "return MapData",
        "",
    ]
    with open(LUAU, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))


COLOURS = {
    "edge": (10, 12, 20), "shelf": (70, 140, 190), "lagoon": (90, 220, 220), "reef": (240, 130, 150),
    "drop": (40, 70, 120), "abyss": (25, 30, 70), "land": (130, 200, 90),
}


def preview(props):
    os.makedirs(SHOTS, exist_ok=True)
    img = np.zeros((N, N, 3))
    for name, col in COLOURS.items():
        img[biome == B[name]] = np.array(col) / 255
    shade = np.clip(0.55 + 0.45 * (np.tanh(T / 150) + 1) / 2, 0, 1)
    img = np.clip(img * shade[..., None], 0, 1)
    pic = Image.fromarray((img * 255).astype(np.uint8)).resize((800, 800), Image.NEAREST)
    d = ImageDraw.Draw(pic)
    sc = 800 / (2 * HALF)
    for p in props:
        x, _, z = p["p"]
        d.point(((x + HALF) * sc, (z + HALF) * sc), fill=(255, 230, 140))
    pic.save(os.path.join(SHOTS, "testmap_top.png"))


def main():
    os.makedirs(BUILD, exist_ok=True)
    boxes = build_terrain()
    props = placements()
    spawn_x, spawn_z = 0.0, 40.0
    spawn = (spawn_x, ground_y(spawn_x, spawn_z)[0] + 14, spawn_z)
    avatar_z = ISLAND[1] - ISLAND[3] + 20
    avatar_spawn = (0.0, ground_y(0.0, avatar_z)[0] + 0.6, avatar_z)
    with open(os.path.join(BUILD, "terrain.json"), "w") as f:
        json.dump({"ground": [[k, GROUND[k][0], list(GROUND[k][1])] for k in GKEYS], "boxes": boxes}, f)
    with open(os.path.join(BUILD, "props.json"), "w") as f:
        json.dump(props, f)
    write_luau(spawn, avatar_spawn)
    preview(props)
    kinds: dict[str, int] = {}
    for p in props:
        kinds[p["k"]] = kinds.get(p["k"], 0) + 1
    counts = {name: int((biome == B[name]).sum()) for name in BIOMES if (biome == B[name]).any()}
    print("terrain boxes:", len(boxes))
    print("props:", len(props), kinds)
    print("biome cells:", counts)
    print("height range: %.0f .. %.0f" % (T.min(), T.max()))
    print("spawn:", spawn, "avatar spawn:", avatar_spawn)


if __name__ == "__main__":
    main()
