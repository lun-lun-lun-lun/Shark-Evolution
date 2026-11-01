"""Planets: the ??? tier's prey, five planets in one recipe for the goldfish to eat.

The ??? tier's player is a goldfish so big it eats planets (the user: "The Goldfish (Tasty Blue, its so big
it could eat earth)"). These are its food: the Moon, Mars, Earth, Saturn and Jupiter, each a faceted ball of
studded plates (a cube sphere: plates read better than a UV sphere's slivers at the poles; the gas giants are
rows of latitude instead, so their stripes follow the rows), built from what each planet looks like, with no
reference images saved. They're food, so no faces.

Retopo (2026-10-31): 9,970 triangles became 5,764, each planet at least 40% lighter, for 2-3 GB phones.
The rocky planets have fewer, bigger plates (the Moon and Mars 20 round, Earth 28), with every feature standing
on the plates themselves (kit.Facets) instead of the ideal ball they sag inside; craters are single bowls; the
gas giants' bands are latitude rows, one ring of walls per step instead of a cube sphere's staircase; Saturn's
rings have as few segments as keep their studs at 5 px.

Each planet is its own mesh (`EXPORTS`: a rigid planets_<name>.fbx each, centred on the origin) and all
five share one 1,024 colour map; the main planets.fbx holds all five round one origin on Root plus one bone
per planet, and the review renders move each planet's bone to lay them out.

Sizes (brief; studs, diameter): the Moon 140, Mars 280, Earth 520 (land; clouds float to about 560),
Saturn 900 with rings 1,900 across, Jupiter 1,100. Real ratios hold for the Moon, Mars and Earth; the gas
giants are squeezed (Jupiter is really 11 Earths across) so one tier can eat them all.

Signatures, one idea per planet:
- The Moon: grey with dark seas (maria) where the real near side has them, and craters with raised rims,
  Tycho and Copernicus among them; the smallest and chunkiest studs.
- Mars: rust red with the giant canyon (Valles Marineris) sunk across its middle, Olympus Mons and the
  three Tharsis volcanoes as stepped cones, the Hellas basin, and a white north polar cap.
- Earth: the continents as thick studded plates standing on blue ocean plates (deserts in sand, the
  Himalayas, Andes and Rockies raised again with snow-capped peaks), ice caps, and white cloud bricks
  floating above.
- Jupiter: cream zones standing a step above brown and orange belts, so its stripes are literally layers,
  and the Great Red Spot as a stepped oval storm, with a few white ovals.
- Saturn: pale gold bands, the hexagon storm round its north pole (a true fact a child can say out loud),
  and flat studded ring bands with the Cassini and Encke gaps.

Macro studs (brief): the ??? tier shares studs about 20 times the usual size (the goldfish's are 22), 27
on the gas giants to fit the map, so the small planets read as chunky toys and the big ones carry more
studs: about 41 across the Moon, 150 across Earth, 240 across Jupiter. One shared 8-stud tile serves every
part (kit.stud_rules): uvpack shrinks it onto each plate, so each part's studs are painted that much smaller.
Since the retopo each part has one tile, not two: its bigger plates need 197 px tiles to keep 5 px studs.

Surfaces (MATERIALS): the ocean is glossy water, the ice caps and rings glossy ice, the rocky planets dry
stone and dust, the clouds and gas giants matte.

Axes: north is +Z, longitude 0 faces -Y (the camera at rest) and east is +X. 1 unit = 1 stud.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import g_cosmic as kit  # noqa: E402
from studkit import geo, paint  # noqa: E402


NAME = "planets"
OBJECT_NAME = "Planet"
CLASS = "boss"  # 10,000 triangles and a 1,024 map for all five; the goldfish meets one or two at a time
TEXTURE_SIZE = 1024
SEED = 7

PLANETS = ("Moon", "Mars", "Earth", "Jupiter", "Saturn")

# ---------------------------------------------------------------- colours and surfaces

PALETTE = {
    # the Moon
    "moon": (170, 170, 174),
    "moon_dark": (104, 106, 116),     # the seas (maria)
    "moon_rim": (196, 196, 200),      # crater rims catch the light
    "moon_floor": (92, 94, 102),
    # Mars
    "mars": (198, 94, 54),
    "mars_dark": (128, 56, 38),       # the canyon and the dark plains
    "mars_dust": (218, 150, 100),     # volcano flanks and the basin's rim
    "mars_cap": (244, 240, 234),
    "mars_pit": (84, 36, 26),         # calderas
    # Earth
    "ocean": (36, 108, 196),
    "ocean2": (34, 103, 186),        # a twentieth darker: the mosaic v1 got from two tiles a part
    "land": (82, 168, 72),
    "sand": (226, 194, 118),
    "rock": (132, 108, 84),
    "snow": (244, 248, 252),
    "cloud": (255, 255, 255),
    # Jupiter
    "jup_cream": (238, 224, 192),
    "jup_tan": (210, 174, 128),
    "jup_brown": (150, 98, 66),
    "jup_rust": (212, 124, 70),
    "jup_red": (198, 70, 50),        # the Great Red Spot: smooth cloud, no studs
    "jup_storm": (226, 120, 76),
    "jup_pole": (156, 160, 170),
    # Saturn
    "sat_cream": (240, 224, 180),
    "sat_gold": (222, 188, 118),
    "sat_tan": (192, 156, 104),
    "sat_hex": (120, 146, 170),
    "ring_light": (234, 220, 188),
    "ring_mid": (204, 182, 142),
    "ring_dark": (152, 134, 106),
}
PALETTE_PARTS = ["moon_floor", "mars_pit", "jup_red", "jup_storm", "sat_hex"]

PARTS = {
    "Moon": ["moon", "moon_dark", "moon_rim", "moon_floor"],
    "Mars": ["mars", "mars_dark", "mars_dust", "mars_cap", "mars_pit"],
    "Earth": ["ocean", "ocean2", "land", "sand", "rock", "snow", "cloud"],
    "Jupiter": ["jup_cream", "jup_tan", "jup_brown", "jup_rust", "jup_red", "jup_storm", "jup_pole"],
    "Saturn": ["sat_cream", "sat_gold", "sat_tan", "sat_hex", "ring_light", "ring_mid", "ring_dark"],
}
EXPORTS = [dict(suffix="_" + p.lower(), object_suffix=p,
                drop_parts=[q for o in PLANETS if o != p for q in PARTS[o]]) for p in PLANETS]

MATERIALS = {
    "moon": "stone", "moon_dark": "stone", "moon_rim": "stone", "moon_floor": "stone",
    "mars": "matte", "mars_dark": "stone", "mars_dust": "matte", "mars_cap": "gloss", "mars_pit": "stone",
    "ocean": "gloss", "ocean2": "gloss", "land": "matte", "sand": "matte", "rock": "stone", "snow": (0.0, 0.3),
    "cloud": "matte",
    "jup_cream": "matte", "jup_tan": "matte", "jup_brown": "matte", "jup_rust": "matte", "jup_red": "skin", "jup_storm": "skin",
    "jup_pole": "matte",
    "sat_cream": "matte", "sat_gold": "matte", "sat_tan": "matte", "sat_hex": "skin",
    "ring_light": (0.0, 0.3), "ring_mid": (0.0, 0.3), "ring_dark": (0.0, 0.4),
}

# ---------------------------------------------------------------- sizes

# Cube-sphere plates per cube face (retopo, 2026-10-31: 7, 8 and 10 before). A planet must still read round at the
# size it's seen: 20 sides round the Moon and Mars, 28 round Earth (the goldfish meets them at a few hundred px).
R_MOON, N_MOON = 70.0, 5
R_MARS, N_MARS = 140.0, 5
R_EARTH, N_EARTH = 252.0, 7    # sea level; land stands 8 studs up, so it's 520 across the land
R_JUP = 550.0                  # the gas giants are rows of latitude: JUP_ROWS and SAT_ROWS below
R_SAT = 450.0
RINGS = [  # Saturn's ring bands: (inner, outer, segments, rows, part); the gaps between are Cassini's and Encke's.
    # Segments: as few as keep each plate's outer edge under 126 studs, the macro studs' 5 px limit.
    (560.0, 640.0, 32, 1, "ring_dark"),     # C ring, dim
    (655.0, 810.0, 41, 2, "ring_light"),    # B ring, the brightest and widest
    (838.0, 912.0, 46, 1, "ring_mid"),      # A ring, inside the Encke gap
    (922.0, 950.0, 48, 1, "ring_mid"),      # A ring's outer edge
]


def plate(r, n):
    """The longest side of a cube sphere's middle plates."""
    return 2.0 * math.pi * r / (4 * n)


# ---------------------------------------------------------------- macro studs

TILE = 8.0     # the shared tile, in studs: smaller than every plate, so every plate shows it whole
K_SMALL = 20.0  # the goldfish's macro studs: the Moon, Mars and Earth
K_GIANT = 27.0  # Jupiter and Saturn, a little bigger to fit the map
GIANT_PLATE = 125.0  # the giants' rows and ring plates: the most that keeps their studs at 5 px in a 197 px tile
_SPECS = {
    "moon": (K_SMALL, plate(R_MOON, N_MOON)), "moon_dark": (K_SMALL, plate(R_MOON, N_MOON)),
    "moon_rim": (K_SMALL, 12.0),
    "mars": (K_SMALL, plate(R_MARS, N_MARS)), "mars_dark": (K_SMALL, plate(R_MARS, N_MARS)),
    "mars_cap": (K_SMALL, plate(R_MARS, N_MARS)), "mars_dust": (K_SMALL, 40.0),
    "ocean": (K_SMALL, plate(R_EARTH, N_EARTH)), "ocean2": (K_SMALL, plate(R_EARTH, N_EARTH)),
    "land": (K_SMALL, plate(R_EARTH, N_EARTH)),
    "sand": (K_SMALL, plate(R_EARTH, N_EARTH)), "rock": (K_SMALL, plate(R_EARTH, N_EARTH)),
    "snow": (K_SMALL, plate(R_EARTH, N_EARTH)), "cloud": (K_SMALL, 46.0),
    "jup_cream": (K_GIANT, GIANT_PLATE), "jup_tan": (K_GIANT, GIANT_PLATE), "jup_brown": (K_GIANT, GIANT_PLATE),
    "jup_rust": (K_GIANT, GIANT_PLATE), "jup_pole": (K_GIANT, GIANT_PLATE),
    "sat_cream": (K_GIANT, GIANT_PLATE), "sat_gold": (K_GIANT, GIANT_PLATE), "sat_tan": (K_GIANT, GIANT_PLATE),
    "ring_light": (K_GIANT, GIANT_PLATE), "ring_mid": (K_GIANT, GIANT_PLATE), "ring_dark": (K_GIANT, GIANT_PLATE),
}
STAMPS = kit.stud_rules(_SPECS, TILE, None, None)
for _rule in STAMPS.values():
    _rule["variation"] = 0.0  # a part's one tile takes no random shade (up to 5%): each part keeps its palette colour
# One tile per part (two before the retopo): bigger plates hold more studs, so each tile needs more pixels.
STUD_TILES = dict(size=TILE, parts=sorted(_SPECS), variants=1, seed=SEED, ngons=True)
SHADE = dict(margin=0.12)


def W(bone):
    return {bone: 1.0}


# ---------------------------------------------------------------- the Moon

MARIA = [(33, -16, 20), (28, 17, 11), (8, 31, 13), (10, -55, 24), (17, 59, 8), (-21, -17, 11), (-8, 51, 10),
         (-15, -40, 9)]
CRATERS = [  # (lat, lon, rim radius in studs, central peak)
    (-43, -11, 9.0, True),    # Tycho
    (10, -20, 8.0, True),     # Copernicus
    (51, -9, 6.5, False),     # Plato, dark-floored
    (-58, -14, 11.0, False),  # Clavius
    (8, -38, 5.0, False),     # Kepler
    (-25, 40, 7.0, False),
    (40, 60, 8.5, False),
    (-5, 120, 12.0, True),    # the far side
    (35, -120, 10.0, False),
    (-40, 170, 9.0, False),
]


def _ang(lat1, lon1, lat2, lon2):
    a = kit.from_lat_lon(lat1, lon1)
    b = kit.from_lat_lon(lat2, lon2)
    return math.degrees(math.acos(max(-1.0, min(1.0, geo.dot(a, b)))))


CRATER = dict(floor=0.95, crest=0.95, foot=1.9)  # radii as shares of a crater's rim radius


def crater_sides(r):
    return 8 if r > 7.5 else 6  # the three smallest are hexagons: at 10-14 studs across nobody can count sides


def build_moon(mb):
    def info(p):
        lat, lon = kit.lat_lon(p["centre"])
        if any(_ang(lat, lon, a, b) < r for a, b, r in MARIA):
            return "moon_dark", -0.8
        return "moon", 0.0

    plates = kit.sphere(mb, R_MOON, kit.cube_plates(N_MOON), info, W("Moon"), name="moon")
    facets = kit.Facets(kit.sphere_polys(plates, R_MOON))
    for lat, lon, r, peak in CRATERS:
        d = kit.from_lat_lon(lat, lon)
        # A crater is one bowl: a dark floor, the rim's inner face up to a crest, and its outer slope down to a
        # foot sunk under the lowest plate the crater covers (a coarse ball's plates sag in their middles).
        low = facets.low(d, CRATER["foot"] * r / R_MOON) - R_MOON
        kit.bowl(mb, R_MOON, d, CRATER["floor"] * r, CRATER["crest"] * r, CRATER["foot"] * r, 0.25, 0.20 * r,
                 low - 0.6, "moon_rim", W("Moon"), sides=crater_sides(r), spin=0.2, part_floor="moon_floor")
        if peak:
            kit.spike(mb, R_MOON, d, 0.32 * r, 0.42 * r, W("Moon"), "moon_rim", sides=4, spin=0.6, sink=0.4)


# ---------------------------------------------------------------- Mars

def _in_box(lat, lon, box):
    return box[0] <= lat <= box[1] and box[2] <= lon <= box[3]


CANYON = (-24.0, -3.0, -102.0, -38.0)   # Valles Marineris, lat and lon bounds (one row of 18-degree plates)
DARK_MARS = [(10, 70, 18), (45, -30, 14), (-20, 15, 16)]  # Syrtis Major, Acidalia, Sinus Meridiani
CAPS_MARS = (70.0, -80.0)  # the polar caps: plates past these latitudes (five plates north, one south)


def build_mars(mb):
    def info(p):
        lat, lon = kit.lat_lon(p["centre"])
        if lat > CAPS_MARS[0] or lat < CAPS_MARS[1]:
            return "mars_cap", 3.0
        if _in_box(lat, lon, CANYON):
            return "mars_dark", -8.0
        if any(_ang(lat, lon, a, b) < r for a, b, r in DARK_MARS):
            return "mars_dark", 0.0
        return "mars", 0.0

    def wall(hi, lo, hp, lp):
        return "mars_dark" if lp == "mars_dark" and lo["height"] < 0 else hp

    plates = kit.sphere(mb, R_MARS, kit.cube_plates(N_MARS), info, W("Mars"), wall=wall, name="mars")
    facets = kit.Facets(kit.sphere_polys(plates, R_MARS))

    def foot(d, r):  # studs off the ball that a feature r studs wide must reach down to
        return facets.low(d, r / R_MARS) - R_MARS - 1.0

    # Olympus Mons, the biggest volcano in the solar system, and the three Tharsis volcanoes in a row.
    d = kit.from_lat_lon(18, -134)
    kit.stack_on(mb, R_MARS, d, [(36, 6, "mars_dust"), (24, 14, "mars_dust"), (13, 21, "mars")], W("Mars"),
                 foot=foot(d, 36.0))
    kit.disc(mb, R_MARS, d, 7.5, 21.3, "mars_pit", W("Mars"))
    for lat, lon in ((-9, -121), (1, -113), (11, -104)):
        d = kit.from_lat_lon(lat, lon)
        kit.stack_on(mb, R_MARS, d, [(15, 5, "mars_dust"), (8, 11, "mars")], W("Mars"), spin=0.3,
                     foot=foot(d, 15.0))
        kit.disc(mb, R_MARS, d, 3.8, 11.2, "mars_pit", W("Mars"), spin=0.3)
    # The Hellas basin: a wide, pale-rimmed crater in the south, one bowl: dark floor, rim, outer slope.
    d = kit.from_lat_lon(-42, 70)
    kit.bowl(mb, R_MARS, d, 25.5, 25.5, 38.0, 1.6, 5.0, foot(d, 38.0), "mars_dust", W("Mars"), sides=10,
             part_floor="mars_pit")  # the floor's middle sags 2.3 studs under its edge: 1.6 keeps it over the plates


# ---------------------------------------------------------------- Earth

# Rough outlines, (lat, lon) round each landmass: at about 9 degrees a plate, a continent's shape is all
# that shows, so these only need to be right to a few degrees.
LAND = [
    [(71, -156), (70, -140), (69, -128), (71, -110), (72, -95), (68, -82), (62, -80), (60, -64), (52, -56),
     (47, -53), (45, -62), (41, -70), (35, -76), (30, -81), (25, -80), (30, -84), (29, -90), (29, -95),
     (26, -97), (21, -97), (18, -95), (21, -87), (16, -88), (15, -83), (9, -79), (8, -82), (13, -88),
     (16, -95), (20, -105), (23, -110), (31, -113), (32, -117), (38, -123), (43, -124), (48, -124),
     (55, -131), (59, -139), (60, -147), (58, -153), (55, -162), (60, -165), (65, -168), (68, -165)],
    [(12, -72), (11, -63), (8, -60), (5, -52), (0, -50), (-3, -40), (-8, -35), (-13, -38), (-23, -42),
     (-28, -48), (-34, -53), (-39, -57), (-42, -63), (-47, -66), (-52, -69), (-55, -67), (-54, -72),
     (-46, -75), (-38, -73), (-30, -71), (-18, -70), (-14, -76), (-6, -81), (-1, -80), (2, -78), (7, -77),
     (9, -76)],
    [(36, -9), (43, -9), (48, -4), (51, 2), (55, 8), (58, 8), (63, 5), (70, 20), (71, 30), (68, 42), (69, 60),
     (73, 72), (77, 100), (73, 128), (71, 155), (69, 179.9), (62, 179.9), (60, 165), (52, 157), (59, 152),
     (54, 136), (46, 138), (40, 130), (37, 127), (38, 121), (31, 122), (23, 117), (21, 108), (23, 100),
     (26, 92), (26, 85), (28, 75), (30, 66), (26, 62), (26, 57), (30, 49), (36, 36), (37, 28), (40, 26),
     (38, 22), (40, 19), (42, 15), (45, 13), (42, 11), (44, 8), (43, 4), (41, 1), (37, -1), (36, -6)],
    [(66, -179.9), (71, -179.9), (69, -170), (66, -172)],   # Chukotka, across the date line
    [(23, 68), (20, 72), (15, 74), (8, 77), (10, 80), (16, 82), (21, 87), (22, 89), (26, 89), (28, 85),
     (30, 78), (28, 72), (24, 70)],                         # India
    [(22, 106), (20, 106), (16, 108), (11, 109), (9, 105), (10, 104), (13, 100), (7, 100), (1, 104),
     (4, 101), (8, 98), (16, 97), (17, 94), (21, 93), (26, 92), (25, 98), (22, 101)],  # Indochina
    [(30, 35), (28, 34), (22, 39), (16, 42), (13, 44), (12, 45), (15, 52), (18, 56), (22, 60), (24, 57),
     (26, 56), (25, 52), (28, 49), (30, 48), (32, 46), (33, 40), (33, 36)],  # Arabia
    [(36, -6), (35, -1), (37, 10), (33, 11), (32, 20), (31, 30), (31, 32), (28, 34), (22, 37), (15, 40),
     (12, 43), (11, 51), (4, 48), (-2, 42), (-10, 40), (-15, 41), (-20, 35), (-25, 35), (-30, 31), (-34, 26),
     (-35, 20), (-32, 18), (-27, 15), (-17, 12), (-11, 14), (-6, 12), (0, 9), (4, 9), (6, 4), (5, -2), (5, -7),
     (7, -13), (10, -15), (15, -17), (21, -17), (26, -15), (30, -10), (34, -7)],  # Africa
    [(-12, 49), (-16, 50), (-25, 47), (-25, 44), (-17, 44)],  # Madagascar
    [(-11, 131), (-12, 136), (-15, 135), (-12, 142), (-17, 146), (-23, 151), (-28, 154), (-33, 152),
     (-38, 148), (-39, 146), (-38, 140), (-35, 137), (-32, 133), (-35, 118), (-33, 115), (-26, 113),
     (-22, 114), (-20, 119), (-17, 122), (-14, 126), (-14, 130)],  # Australia
    [(7, 117), (2, 118), (-4, 116), (-3, 110), (1, 109), (4, 114)],  # Borneo
    [(5, 95), (-6, 105), (-4, 102), (2, 98)],  # Sumatra
    [(-1, 131), (-2, 141), (-8, 147), (-10, 150), (-8, 143), (-9, 138), (-5, 134)],  # New Guinea
    [(31, 130), (35, 135), (36, 140), (41, 141), (45, 142), (43, 145), (39, 142), (35, 140), (34, 133)],  # Japan
    [(50, -5), (51, 1), (53, 1), (56, -2), (58, -3), (58, -6), (55, -6), (53, -4), (52, -5)],  # Britain
    [(-35, 173), (-41, 176), (-46, 170), (-44, 168), (-40, 172)],  # New Zealand
    [(64, -22), (66, -14), (66, -23)],  # Iceland
]
WATER = [[(63, -92), (60, -95), (56, -92), (53, -82), (58, -77), (62, -78), (64, -86)]]  # Hudson Bay
ICE = [[(60, -44), (65, -40), (70, -22), (77, -18), (83, -30), (83, -50), (78, -72), (76, -68), (70, -54),
        (65, -52)]]  # Greenland
DESERT = [(15, 32, -15, 33), (16, 31, 36, 58), (-28, -19, 15, 25), (-32, -19, 118, 142), (38, 48, 90, 112),
          (25, 44, 50, 72), (30, 38, -118, -104)]  # (lat lo, lat hi, lon lo, lon hi)
MOUNTAINS = [
    [(28, 74), (36, 74), (39, 82), (37, 98), (29, 100), (27, 90)],  # the Himalayas and Tibet
    [(10, -76), (5, -78), (-5, -81), (-15, -77), (-25, -72), (-35, -73), (-45, -75), (-50, -75), (-50, -70),
     (-40, -69), (-30, -67), (-20, -65), (-12, -71), (-2, -75), (5, -72), (10, -71)],  # the Andes
    [(62, -142), (55, -128), (45, -119), (37, -113), (31, -108), (32, -103), (40, -104), (48, -111),
     (55, -119), (63, -133)],  # the Rockies
    [(44, 4), (48, 6), (48, 16), (44, 15)],  # the Alps
]
CLOUDS = [  # (lat, lon, long, wide, spin in degrees): bricks floating above, in the storm belts and the tropics
    (52, -32, 62, 26, 15), (44, -18, 40, 20, 40), (58, -5, 46, 22, -20), (-48, -20, 70, 26, 5),
    (-52, 25, 56, 24, -10), (-46, 60, 64, 24, 12), (6, -28, 34, 18, 0), (4, 6, 28, 16, 30), (-6, 52, 36, 18, -20),
    (30, -55, 50, 22, -35), (-30, -10, 40, 20, 25), (62, 40, 54, 22, 0), (20, 150, 60, 24, 10),
    (-40, -120, 60, 26, -15), (45, -160, 58, 24, 20), (10, -100, 36, 18, 0), (-20, 90, 52, 22, 30),
]
PEAKS = [(33, 86), (30, 80), (34, 94), (-15, -72), (-30, -69), (-42, -72), (-3, -78), (52, -122), (42, -112),
         (46, 10)]


def earth_kind(lat, lon):
    if lat < -66:
        return "ice"
    if any(kit.inside_poly(lon, lat, poly) for poly in ICE):
        return "ice"
    land = any(kit.inside_poly(lon, lat, poly) for poly in LAND) and not any(
        kit.inside_poly(lon, lat, poly) for poly in WATER)
    if not land:
        return "sea_ice" if lat > 79 else "ocean"
    if any(kit.inside_poly(lon, lat, poly) for poly in MOUNTAINS):
        return "mountain"
    if any(a <= lat <= b and c <= lon <= e for a, b, c, e in DESERT):
        return "sand"
    return "land"


EARTH_INFO = {"ocean": ("ocean", 0.0), "sea_ice": ("snow", 3.0), "ice": ("snow", 9.0), "land": ("land", 8.0),
              "sand": ("sand", 8.0), "mountain": ("rock", 15.0)}
SEA = ("ocean", "sea_ice")
SAMPLES = [(s, t) for s in (0.18, 0.5, 0.82) for t in (0.18, 0.5, 0.82)]  # 3 x 3 points across a plate
# Shapes a plate about 13 degrees wide would lose by coverage alone, though they make the continents read: the
# plate under each of these points is land (the v1 map at 9 degrees a plate had them all).
KEEP_LAND = [(13, -86), (28, -81.5), (-46, -69), (-20, 46.5), (-42, 173)]  # Central America, Florida, Patagonia,
#                                                                          Madagascar, New Zealand


def plate_kind(p):
    """What a plate shows, by what covers most of it (nine points across it, not only its middle), so on plates
    about 13 degrees wide the coasts follow the outlines more closely: land when four of the nine points are,
    or two and the middle (small islands under a plate's middle stay)."""
    c = p["corners"]
    kinds = []
    for s, t in SAMPLES:
        q = geo.norm(geo.lerp(geo.lerp(c[0], c[1], s), geo.lerp(c[3], c[2], s), t))
        kinds.append(earth_kind(*kit.lat_lon(q)))
    middle = kinds[4]
    land = [k for k in kinds if k not in SEA]
    if p.get("keep"):
        land.append(p["keep"])
    elif len(land) < 4 and not (middle not in SEA and len(land) >= 2):
        return "sea_ice" if kinds.count("sea_ice") > kinds.count("ocean") else "ocean"
    if land.count("mountain") >= 3:
        return "mountain"
    if land.count("ice") * 2 > len(land):
        return "ice"
    return "sand" if land.count("sand") > land.count("land") else "land"


def peak_dirs(plates):
    """One peak on each mountain plate, where PEAKS puts one on it, else in its middle: on plates about 13 degrees
    wide the ranges are seven plates, and a peak placed by PEAKS alone could land on a plain or in the sea."""
    out = []
    for p in plates:
        if p["part"] != "rock":
            continue
        mine = [kit.from_lat_lon(lat, lon) for lat, lon in PEAKS
                if max(plates, key=lambda q: geo.dot(q["centre"], kit.from_lat_lon(lat, lon))) is p]
        out.append(mine[0] if mine else p["centre"])
    return out


def build_earth(mb):
    def info(p):
        part, h = EARTH_INFO[plate_kind(p)]
        if part == "ocean" and random.Random(1000 * p["face"] + 31 * p["i"] + p["j"]).random() < 0.5:
            part = "ocean2"  # half the sea in the second shade
        return part, h

    def wall(hi, lo, hp, lp):
        return "rock" if hp in ("rock", "land") and lp in ("ocean", "ocean2") else hp

    plates = kit.cube_plates(N_EARTH)
    for lat, lon in KEEP_LAND:
        d = kit.from_lat_lon(lat, lon)
        max(plates, key=lambda q: geo.dot(q["centre"], d))["keep"] = earth_kind(lat, lon)
    plates = kit.sphere(mb, R_EARTH, plates, info, W("Earth"), wall=wall, name="earth")
    facets = kit.Facets(kit.sphere_polys(plates, R_EARTH))
    for d in peak_dirs(plates):  # a snow-capped peak on each mountain plate: a rock block, a snow pyramid on top
        spin = math.radians(kit.lat_lon(d)[1] * 0.7)
        kit.stack_on(mb, R_EARTH, d, [(13.0, 23.0, "rock")], W("Earth"), sides=4, spin=spin,
                     foot=facets.low(d, 13.0 / R_EARTH) - R_EARTH - 2.0)
        kit.spike(mb, R_EARTH + 23.0, d, 12.0, 26.0, W("Earth"), "snow", sides=4, spin=spin, sink=0.02)
    for lat, lon, length, wide, spin in CLOUDS:
        kit.brick(mb, R_EARTH, kit.from_lat_lon(lat, lon), (length, wide, 7.0), 17.0, W("Earth"), "cloud",
                  spin=math.radians(spin))
    return plates


# ---------------------------------------------------------------- Jupiter

# The gas giants are rows of latitude (kit.band_sphere), not cube spheres: their stripes are rows, so each step
# between a zone and a belt is one ring of walls, where a cube sphere's plates cut across the latitude lines in
# a staircase of them (retopo, 2026-10-31). Rows stay under about 125 studs a side, so the macro studs keep
# their size and 5 px; toward the poles the rings halve their segments, so plates stay square with no slivers.
JUP_SEGS = 28
JUP_ROWS = [  # (from latitude, to latitude, part, height), south to north: zones stand a step above the belts
    (-60, -47, "jup_tan", 3.0), (-47, -36, "jup_brown", 0.0), (-36, -27.5, "jup_cream", 6.0),
    (-27.5, -19, "jup_cream", 6.0), (-19, -8, "jup_rust", 0.0), (-8, 0, "jup_cream", 7.0), (0, 8, "jup_cream", 7.0),
    (8, 19, "jup_brown", -1.0), (19, 29, "jup_cream", 6.0), (29, 37, "jup_rust", 1.0), (37, 47, "jup_cream", 5.0),
    (47, 60, "jup_tan", 3.0),
]
JUP_POLES = (("jup_pole", 3.0), ("jup_pole", 3.0), ("jup_pole", 3.0))  # rows from +-60 to +-72, +-72 to +-84, cap
GRS = (-24.0, 22.0)  # the Great Red Spot
CAP_RINGS = (72.0, 84.0)  # each polar cap: a ring of half the segments here, a ring there, then an n-gon


def giant(rows, segs, south, north):
    """band_sphere's rings, rows and caps for a giant: `rows` covers its banded middle, at `segs` segments;
    each polar cap is (row to the first cap ring, row to the second, cap), the first at half the segments."""
    half = segs // 2
    lo, hi = rows[0][0], rows[-1][1]
    rings = [(-CAP_RINGS[1], half), (-CAP_RINGS[0], half), (lo, segs)]
    specs = [south[1], south[0]]
    for a, b, part, h in rows:
        rings.append((b, segs))
        specs.append((part, h))
    rings += [(CAP_RINGS[0], half), (CAP_RINGS[1], half)]
    specs += [north[0], north[1]]
    return rings, specs, (south[2], north[2])


def build_jupiter(mb):
    rings, rows, caps = giant(JUP_ROWS, JUP_SEGS, JUP_POLES, JUP_POLES)
    kit.band_sphere(mb, R_JUP, rings, rows, caps, W("Jupiter"), name="jupiter")
    d = kit.from_lat_lon(*GRS)
    kit.stack(mb, R_JUP, d, [(118, 12, "jup_storm"), (84, 20, "jup_red", "jup_storm"), (44, 26, "jup_storm")],
              W("Jupiter"), sides=10, squash=0.6)
    for lat, lon, r in ((-38, -30, 34), (-40, 60, 26), (-41, 95, 22), (24, -60, 26)):  # white ovals
        kit.stack(mb, R_JUP, kit.from_lat_lon(lat, lon), [(r, 10, "jup_cream")], W("Jupiter"), sides=8,
                  squash=0.65)


# ---------------------------------------------------------------- Saturn

SAT_SEGS = 24
SAT_ROWS = [  # cream zones a step above gold belts; a band each, one row (two at the equator)
    (-58, -42, "sat_gold", 0.0), (-42, -26, "sat_cream", 3.0), (-26, -11, "sat_gold", 0.0),
    (-11, 0, "sat_cream", 3.0), (0, 11, "sat_cream", 3.0), (11, 26, "sat_gold", 0.0), (26, 42, "sat_cream", 3.0),
    (42, 58, "sat_gold", 0.0),
]
SAT_SOUTH = (("sat_tan", 0.0), ("sat_tan", 0.0), ("sat_tan", 0.0))
SAT_NORTH = (("sat_tan", 0.0), ("sat_hex", 0.0), ("sat_hex", 0.0))  # the hexagon's blue round the north pole


def build_saturn(mb):
    rings, rows, caps = giant(SAT_ROWS, SAT_SEGS, SAT_SOUTH, SAT_NORTH)
    plates = kit.band_sphere(mb, R_SAT, rings, rows, caps, W("Saturn"), name="saturn")
    facets = kit.Facets(plates)
    # The hexagon storm round the north pole: a six-sided ring of cloud with a vortex in its eye.
    pole = (0.0, 0.0, 1.0)
    low = facets.low(pole, 124.0 * 1.08 / R_SAT) - R_SAT
    kit.ring_wall(mb, R_SAT, pole, 92.0, 124.0, low - 1.0, 9.0, "sat_hex", W("Saturn"), sides=6, slope=0.08)
    kit.stack_on(mb, R_SAT, pole, [(34.0, 7.0, "sat_tan")], W("Saturn"), sides=6, foot=low - 1.0)
    for r0, r1, segs, rows, part in RINGS:
        kit.ring_band(mb, r0, r1, segs, 3.0, W("Saturn"), part, rows=rows, edges=False)


def build(mb):
    build_moon(mb)
    build_mars(mb)
    build_earth(mb)
    build_jupiter(mb)
    build_saturn(mb)


# ---------------------------------------------------------------- rig

# Root plus one bone per planet, each at the origin (where its own export is centred), pointing north.
BONES = [dict(name="Root", head=(0, 0, 0), tail=(0, -60.0, 0))] + [
    dict(name=p, head=(0, 0, 0), tail=(0, 0, r), parent="Root")
    for p, r in (("Moon", R_MOON), ("Mars", R_MARS), ("Earth", R_EARTH), ("Jupiter", R_JUP), ("Saturn", R_SAT))]

# ---------------------------------------------------------------- sheets


def turn(spin=0.0, tilt=0.0, roll=0.0):
    """A planet turned to bring longitude -spin to the front, then tipped `tilt` degrees, north toward the
    camera, and rolled `roll` degrees about the view."""
    return [((0, 0, 1), spin), ((1, 0, 0), tilt), ((0, 1, 0), roll)]


def show(**placed):
    """A pose with each named planet at (x, y, z) and turned by its axes; the rest sent away."""
    out = kit.solo(PLANETS, placed.keys())
    for p, (loc, axes) in placed.items():
        out[p] = {"loc": loc, "axes": axes}
    return out


# Side by side at true size, smallest first, 120 studs apart: Saturn tipped so its rings read.
LINE = dict(Moon=-2160.0, Mars=-1850.0, Earth=-1320.0, Jupiter=-380.0, Saturn=1240.0)
LINEUP = show(Moon=((LINE["Moon"], 0, 0), turn(0, 12)), Mars=((LINE["Mars"], 0, 0), turn(95, 14)),
              Earth=((LINE["Earth"], 0, 0), turn(-10, 18)), Jupiter=((LINE["Jupiter"], 0, 0), turn(0, 6)),
              Saturn=((LINE["Saturn"], 0, 0), turn(20, 24, -8)))
SMALL = show(Moon=((-560.0, 0, 0), turn(0, 12)), Mars=((-280.0, 0, 0), turn(95, 14)),
             Earth=((230.0, 0, 0), turn(-10, 18)))

CAMERA = dict(distance=1400.0, height=0.0, target=(0, 0, 0), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
DETAILS = [
    dict(label="ALL FIVE AT TRUE SIZE", pose=LINEUP, focus=(-120.0, 0, 0),
         camera=dict(distance=7000.0, height=200.0)),
    dict(label="THE SMALL THREE AT TRUE SIZE", pose=SMALL, focus=(-120.0, 0, 0),
         camera=dict(distance=1700.0, height=60.0)),
    dict(label="THE MOON", pose=show(Moon=((0, 0, 0), turn(0, 10))), focus=(0, 0, 0),
         camera=dict(distance=330.0, height=40.0)),
    dict(label="MARS: CANYON AND VOLCANOES", pose=show(Mars=((0, 0, 0), turn(100, 22))), focus=(0, 0, 0),
         camera=dict(distance=640.0, height=60.0)),
    dict(label="EARTH: AFRICA AND EUROPE", pose=show(Earth=((0, 0, 0), turn(-12, 20))), focus=(0, 0, 0),
         camera=dict(distance=1180.0, height=120.0)),
    dict(label="EARTH: THE AMERICAS", pose=show(Earth=((0, 0, 0), turn(80, 12))), focus=(0, 0, 0),
         camera=dict(distance=1180.0, height=120.0)),
    dict(label="JUPITER: THE GREAT RED SPOT", pose=show(Jupiter=((0, 0, 0), turn(-20, -10))), focus=(0, 0, 0),
         camera=dict(distance=2500.0, height=200.0)),
    dict(label="SATURN", pose=show(Saturn=((0, 0, 0), turn(20, 26, -8))), focus=(0, 0, 0),
         camera=dict(distance=3150.0, height=260.0)),
    dict(label="EARTH UP CLOSE", pose=show(Earth=((0, 0, 0), turn(-80, 30))),
         focus=(0.0, -200.0, 140.0), camera=dict(distance=420.0, height=120.0)),
    dict(label="SATURN: HEXAGON AND RINGS", pose=show(Saturn=((0, 0, 0), turn(20, 58, -8))),
         focus=(0.0, 0.0, 200.0), camera=dict(distance=1900.0, height=200.0)),
    dict(label="MOON CRATERS UP CLOSE", pose=show(Moon=((0, 0, 0), turn(10, -35))),
         focus=(0.0, -40.0, -30.0), camera=dict(distance=130.0, height=30.0)),
    dict(label="JUPITER BANDS UP CLOSE", pose=show(Jupiter=((0, 0, 0), turn(-20, -10))),
         focus=(240.0, -440.0, -160.0), camera=dict(distance=700.0, height=80.0)),
]
HERO = dict(pose=show(Earth=((0, 0, 0), turn(-12, 20))), focus=(0, 0, 0),
            camera=dict(distance=1180.0, height=120.0), phone_px=(96, 48))
