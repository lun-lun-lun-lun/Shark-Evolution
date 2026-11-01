"""Stars: the ??? tier's last prey, three stars in one recipe for the goldfish to finish its meal with.

The ??? tier's goldfish eats planets, then stars (the user: "The Goldfish (Tasty Blue, its so big it could
eat earth)"). Each star is a glowing faceted ball of studded plates (a cube sphere), built from what stars
look like, with no reference images saved. They're food, so no faces. Everything glows (GLOW_PARTS).

- The Sun: a blazing, majestic last course. A ball of yellow, gold and orange plates (the granules of its
  surface) with dark sunspots sunk into it, arcs of glowing bricks looping off it as prominences, and a
  corona of glowing spikes all round it, long and short.
- A red dwarf: deep red-orange and calmer, a smoother ball with a few starspots and three small flares.
- A blue star: blue-white and intense, small and hot, in a sharp corona of long, thin spikes.

Sizes (brief): the Sun 1,800 across its corona's middle (a 1,560-stud ball whose flames reach out to 1,950,
inside the 2,000-stud limit), the red dwarf 500 across the ball, the blue star 316 (its spikes reach to
about 600).

Each star is its own mesh (`EXPORTS`: a rigid stars_<name>.fbx each, centred on the origin) and all three
share one 1,024 colour map and one glow mask; the main stars.fbx holds all three round one origin on Root
plus one bone per star, and the review renders move each star's bone to lay them out.

Macro studs (brief): about 24 times the usual size, like the rest of the ??? tier (kit.stud_rules).

Retopo (2026-10-31): 6,912 triangles became 3,984, each star at least 40% lighter, for 2-3 GB phones: fewer,
bigger plates on each ball (the Sun 40 round, the red dwarf 28, the blue star 24; one stud tile per part instead
of two, so the bigger plates keep 5 px studs). The corona, the prominences and the flares, which draw the
stars' outlines, are as they were (the arches a few studs lower, so their feet stay in the plates' sunken
middles); the blue star's thin spikes have three sides instead of four.

Axes: +Z is up, the front faces -Y. 1 unit = 1 stud.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_kits"))
import g_cosmic as kit  # noqa: E402
from studkit import geo  # noqa: E402


NAME = "stars"
OBJECT_NAME = "Star"
CLASS = "boss"  # 10,000 triangles and a 1,024 map for all three
TEXTURE_SIZE = 1024
SEED = 11

STARS = ("Sun", "RedDwarf", "BlueStar")

PALETTE = {
    # the Sun
    "sun_yellow": (255, 216, 80),
    "sun_gold": (255, 194, 62),
    "sun_yellow2": (245, 207, 77),   # second shades, a twentieth darker: the mosaic v1 got from two tiles a part
    "sun_gold2": (245, 184, 58),
    "sun_orange": (252, 136, 38),
    "sun_spot": (132, 46, 18),       # sunspots' dark centres
    "prom": (255, 104, 44),          # prominences, red-orange
    "prom_hot": (255, 176, 70),      # their hot tops
    "corona": (255, 214, 112),       # the corona's flames, gold so they melt into the face and blaze at the rim
    # the red dwarf
    "dwarf": (222, 72, 40),
    "dwarf2": (211, 68, 38),
    "dwarf_deep": (176, 42, 30),
    "dwarf_spot": (112, 26, 20),
    "flare": (255, 140, 70),
    # the blue star
    "blue": (214, 230, 255),
    "blue_hot": (246, 250, 255),
    "blue_deep": (128, 172, 255),
    "blue_spike": (190, 220, 255),
}
PALETTE_PARTS = ["corona", "blue_spike"]
GLOW_PARTS = sorted(PALETTE)  # everything glows
GLOW_STRENGTH = 0.6

PARTS = {
    "Sun": ["sun_yellow", "sun_yellow2", "sun_gold", "sun_gold2", "sun_orange", "sun_spot", "prom", "prom_hot",
            "corona"],
    "RedDwarf": ["dwarf", "dwarf2", "dwarf_deep", "dwarf_spot", "flare"],
    "BlueStar": ["blue", "blue_hot", "blue_deep", "blue_spike"],
}
FILES = {"Sun": "sun", "RedDwarf": "red_dwarf", "BlueStar": "blue_star"}
EXPORTS = [dict(suffix="_" + FILES[s], object_suffix=s,
                drop_parts=[q for o in STARS if o != s for q in PARTS[o]]) for s in STARS]

# Cube-sphere plates per cube face (retopo, 2026-10-31: 16, 10 and 8 before). Each ball still reads round at the
# size it's seen, and the corona's flames and the spikes draw the stars' outlines anyway.
R_SUN, N_SUN = 780.0, 10
R_DWARF, N_DWARF = 250.0, 7
R_BLUE, N_BLUE = 158.0, 6


def plate(r, n):
    return 2.0 * math.pi * r / (4 * n)


TILE = 8.0
K = 24.0
_SPECS = {
    "sun_yellow": (K, plate(R_SUN, N_SUN)), "sun_gold": (K, plate(R_SUN, N_SUN)),
    "sun_yellow2": (K, plate(R_SUN, N_SUN)), "sun_gold2": (K, plate(R_SUN, N_SUN)),
    "sun_orange": (K, plate(R_SUN, N_SUN)), "sun_spot": (K, plate(R_SUN, N_SUN)),
    "prom": (K, 52.0), "prom_hot": (K, 52.0),
    "dwarf": (K, plate(R_DWARF, N_DWARF)), "dwarf2": (K, plate(R_DWARF, N_DWARF)),
    "dwarf_deep": (K, plate(R_DWARF, N_DWARF)),
    "dwarf_spot": (K, plate(R_DWARF, N_DWARF)), "flare": (K, 26.0),
    "blue": (K, plate(R_BLUE, N_BLUE)), "blue_hot": (K, plate(R_BLUE, N_BLUE)),
    "blue_deep": (K, plate(R_BLUE, N_BLUE)),
}
STAMPS = kit.stud_rules(_SPECS, TILE, None, None)
for _rule in STAMPS.values():
    _rule["variation"] = 0.0  # a part's one tile takes no random shade (up to 5%): each part keeps its palette colour
# One tile per part (two before the retopo): bigger plates hold more studs, so each tile needs more pixels.
STUD_TILES = dict(size=TILE, parts=sorted(_SPECS), variants=1, seed=SEED, ngons=True)
SHADE = dict(margin=0.12)


def W(bone):
    return {bone: 1.0}


def fib(n, seed=0):
    """n directions spread evenly over a ball (a Fibonacci spiral), turned by a seed."""
    rng = random.Random(seed)
    turn = rng.uniform(0, 2 * math.pi)
    out = []
    for k in range(n):
        z = 1.0 - 2.0 * (k + 0.5) / n
        r = math.sqrt(max(0.0, 1.0 - z * z))
        a = turn + k * math.pi * (3.0 - math.sqrt(5.0))
        out.append((r * math.cos(a), r * math.sin(a), z))
    return out


def scatter(d, salt):
    """A fixed random number in [0, 1) for a direction."""
    return random.Random(hash((round(d[0], 4), round(d[1], 4), round(d[2], 4), salt))).random()


# ---------------------------------------------------------------- the Sun

# (lat, lon, radius in degrees): small groups spread unevenly, never two side by side on the front, where a
# pair read as eyes (food has no face).
SUNSPOTS = [(24, 38, 6.0), (-18, -34, 5.0), (-26, 72, 4.5), (12, 130, 6.0), (-14, -150, 5.5), (28, -95, 4.5)]
PROMINENCES = [  # (lat, lon, span, rise, bearing in degrees, lean in degrees, bricks)
    (10, 86, 420, 170, 75, 14, 12), (-38, -82, 360, 150, 25, -16, 11), (66, 6, 340, 160, 0, 10, 11),
    (-62, 38, 360, 140, 110, -8, 11), (32, -96, 280, 130, 120, 0, 10), (-8, 178, 400, 170, 35, 0, 12),
    (42, 140, 300, 130, 80, 12, 10),
]


def mark_spots(plates, spots):
    """Mark the plates a table of (lat, lon, radius in degrees) spots covers: those whose middles lie within a
    spot's radius, and always the plate under its centre, so a spot smaller than a plate still shows."""
    for a, b, r in spots:
        d = kit.from_lat_lon(a, b)
        max(plates, key=lambda q: geo.dot(q["centre"], d))["spot"] = True
        for p in plates:
            if math.degrees(math.acos(max(-1.0, min(1.0, geo.dot(p["centre"], d))))) < r:
                p["spot"] = True
    return plates


def build_sun(mb):
    def info(p):
        lat, lon = kit.lat_lon(p["centre"])
        if p.get("spot"):
            return "sun_spot", -10.0
        x = scatter(p["centre"], 1)
        # granules: a mosaic of yellow and gold plates, a few orange ones, more toward the poles
        if x < (0.30 if abs(lat) > 55 else 0.10):  # 0.07 on v1's 1,536 plates; 0.10 keeps the orange share
            return "sun_orange", 0.0
        alt = "2" if scatter(p["centre"], 7) < 0.5 else ""  # half in the second shade
        if x < 0.48:
            return "sun_gold" + alt, 0.0
        return "sun_yellow" + alt, 0.0

    def wall(hi, lo, hp, lp):
        return "sun_orange" if lp == "sun_spot" else hp

    kit.sphere(mb, R_SUN, mark_spots(kit.cube_plates(N_SUN), SUNSPOTS), info, W("Sun"), wall=wall, name="sun")
    for lat, lon, span, rise, bearing, lean, bricks in PROMINENCES:
        parts = ["prom_hot" if 0.3 < k / (bricks - 1) < 0.7 else "prom" for k in range(bricks)]
        # Built 6 studs down so the end bricks' tilted feet stay in the coarser ball's sunken plates.
        kit.arch(mb, R_SUN - 6.0, kit.from_lat_lon(lat, lon), span, rise, bricks, (52.0, 34.0), W("Sun"), "prom",
                 spin=math.radians(bearing), lean=math.radians(lean), gap=0.14, parts=parts)
    # The corona: broad flames all round, long and short in turn, so its outline blazes from any side.
    for k, d in enumerate(fib(84, seed=3)):
        x = scatter(d, 2)
        length = (190.0 if k % 2 else 115.0) * (0.86 + 0.14 * x)
        kit.spike(mb, R_SUN, d, length, 130.0 + 40.0 * x, W("Sun"), "corona", sides=4, spin=6.0 * x, sink=0.45)


# ---------------------------------------------------------------- the red dwarf

DWARF_SPOTS = [(26, 34, 10.0), (-30, -40, 8.0), (10, 130, 12.0)]
FLARES = [(12, 84, 150, 70, 60, 8, 8), (-40, -76, 130, 62, 20, 10, 7), (58, 20, 120, 56, 100, 0, 7)]


def build_dwarf(mb):
    def info(p):
        if p.get("spot"):
            return "dwarf_spot", -5.0
        x = scatter(p["centre"], 4)
        if x < 0.35:
            return "dwarf_deep", 0.0
        return ("dwarf2" if scatter(p["centre"], 9) < 0.5 else "dwarf"), 0.0

    def wall(hi, lo, hp, lp):
        return "dwarf_deep" if lp == "dwarf_spot" else hp

    kit.sphere(mb, R_DWARF, mark_spots(kit.cube_plates(N_DWARF), DWARF_SPOTS), info, W("RedDwarf"), wall=wall,
               name="dwarf")
    for lat, lon, span, rise, bearing, lean, bricks in FLARES:
        kit.arch(mb, R_DWARF - 5.0, kit.from_lat_lon(lat, lon), span, rise, bricks, (26.0, 18.0), W("RedDwarf"),
                 "flare", spin=math.radians(bearing), lean=math.radians(lean), gap=0.14)


# ---------------------------------------------------------------- the blue star

def build_blue(mb):
    def info(p):
        x = scatter(p["centre"], 5)
        if x < 0.22:
            return "blue_deep", 0.0
        if x < 0.6:
            return "blue", 0.0
        return "blue_hot", 0.0

    kit.sphere(mb, R_BLUE, kit.cube_plates(N_BLUE), info, W("BlueStar"), name="blue")
    # A sharp corona: long, thin spikes, a long one and a short one in turn; three-sided (four before the
    # retopo): as thin as they are, they draw the same outline.
    for k, d in enumerate(fib(48, seed=8)):
        x = scatter(d, 6)
        length = (150.0 if k % 2 else 80.0) * (0.85 + 0.3 * x)
        kit.spike(mb, R_BLUE, d, length, 26.0 + 6.0 * x, W("BlueStar"), "blue_spike", sides=3, spin=6.0 * x,
                  sink=0.6)


def build(mb):
    build_sun(mb)
    build_dwarf(mb)
    build_blue(mb)


# ---------------------------------------------------------------- rig

BONES = [dict(name="Root", head=(0, 0, 0), tail=(0, -60.0, 0))] + [
    dict(name=s, head=(0, 0, 0), tail=(0, 0, r), parent="Root")
    for s, r in (("Sun", R_SUN), ("RedDwarf", R_DWARF), ("BlueStar", R_BLUE))]

# ---------------------------------------------------------------- sheets


def turn(spin=0.0, tilt=0.0):
    return [((0, 0, 1), spin), ((1, 0, 0), tilt)]


def show(**placed):
    out = kit.solo(STARS, placed.keys())
    for s, (loc, axes) in placed.items():
        out[s] = {"loc": loc, "axes": axes}
    return out


LINEUP = show(BlueStar=((-1560.0, 0, 0), turn(0, 10)), RedDwarf=((-1040.0, 0, 0), turn(0, 10)),
              Sun=((380.0, 0, 0), turn(0, 8)))
CAMERA = dict(distance=4000.0, height=0.0, target=(0, 0, 0), lens=50, size=(800, 560), sun=3.6, ambient=1.0)
DETAILS = [
    dict(label="ALL THREE AT TRUE SIZE", pose=LINEUP, focus=(-300.0, 0, 0),
         camera=dict(distance=5600.0, height=200.0)),
    dict(label="THE SUN", pose=show(Sun=((0, 0, 0), turn(0, 8))), focus=(0, 0, 0),
         camera=dict(distance=3900.0, height=300.0)),
    dict(label="THE SUN FROM ABOVE", pose=show(Sun=((0, 0, 0), turn(40, 60))), focus=(0, 0, 0),
         camera=dict(distance=3900.0, height=300.0)),
    dict(label="RED DWARF", pose=show(RedDwarf=((0, 0, 0), turn(0, 12))), focus=(0, 0, 0),
         camera=dict(distance=1350.0, height=100.0)),
    dict(label="BLUE STAR", pose=show(BlueStar=((0, 0, 0), turn(0, 12))), focus=(0, 0, 0),
         camera=dict(distance=1100.0, height=80.0)),
    dict(label="PROMINENCE UP CLOSE", pose=show(Sun=((0, 0, 0), turn(0, 8))), focus=(780.0, 0.0, 120.0),
         camera=dict(distance=1000.0, height=120.0)),
    dict(label="SUNSPOTS AND STUDS UP CLOSE", pose=show(Sun=((0, 0, 0), turn(-38, 0))), focus=(0.0, -700.0, 300.0),
         camera=dict(distance=900.0, height=150.0)),
]
HERO = dict(pose=show(Sun=((0, 0, 0), turn(0, 8))), focus=(0, 0, 0), camera=dict(distance=3900.0, height=300.0),
            phone_px=(96, 48))
