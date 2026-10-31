"""Generate the water surface's animated ripple frames (wiki/systems/water.md, Look).

Terrain water's ripples are a loop of normal-map frames. These are our own frames with
the same character: an ocean height field (a Phillips spectrum, the usual FFT-ocean
model) made choppy by sideways displacement, so crests come out sharp. Every wave has a
whole number of cycles across the tile and over the loop, so the frames tile and loop
with no seam.

Writes two files for Studio's 3D Importer, which uploads every texture in them:

  assets/WaterFlipbook.glb        one small square per frame (WaterFrame01, ...) with that
                                  frame as its normal map, plus squares that carry the
                                  roughness maps (WaterRough02, WaterRough05, WaterRough12)
                                  and a white glow mask (WaterGlow)
  assets/WaterFlipbookColour.glb  one square per frame (WaterColour01, ...) with the frame's
                                  ripples baked into a colour map, because the lowest
                                  graphics level drops normal maps

tools/flipbook_variants.py then turns the uploaded ids into MaterialVariants. Also writes
a preview sheet and prints the frames' statistics next to the targets measured from
Terrain water. The frames come from a fixed seed, so rerunning writes the same files.

Usage: python tools/make_flipbook.py
"""

import json
import math
import struct
from pathlib import Path

import numpy as np
from PIL import Image

from make_tile import ARRAY_BUFFER, ELEMENT_ARRAY_BUFFER, FLOAT, UNSIGNED_SHORT, GlbBuilder, flat

SIZE = 256  # pixels per frame, as Terrain water's frames
FRAMES = 32  # one loop; WaterConfig.FLIPBOOK_HZ plays it in 2 seconds like Terrain water
WIND = math.radians(100)  # dominant direction of travel, in texture space
PEAK_CYCLES = 3.0  # wave count across the tile where the slope spectrum peaks
FALLOFF = 1.25  # past the peak, slope energy per wave falls as k^(-2 * FALLOFF): broad waves dominate
CUTOFF_CYCLES = 48.0  # finest waves kept
CROSSWIND = 0.05  # energy of waves crossing the wind, relative to waves along it
AGAINST_WIND = 0.5  # how much energy waves travelling against the wind keep
CHOP_MAX_CYCLES = 24  # waves up to this count are displaced sideways, to sharpen their crests
MIN_STRETCH = 0.05  # sideways displacement squeezes the tightest crest to this; lower is sharper, 0 folds
PATCHINESS = 0.6  # how strongly the finer ripples gather on the broad crests
SPEED = 40.0  # sets how many cycles over the loop a wave makes: max(1, round(sqrt(k / SPEED)))
MEDIAN_SLOPE = 0.32  # matched to Terrain water's frames
COLOUR_BASE = 0.8  # the baked colour frames' multiplier away from crests
CREST_PERCENTILES = (55, 98)  # crest strength mapped onto COLOUR_BASE to 1
CREST_BLUR = 1.6  # pixels; softens the crest streaks
ROUGHNESS = {"WaterRough02": 0.02, "WaterRough05": 0.05, "WaterRough12": 0.12}

OUT_DIR = Path(__file__).resolve().parent.parent / "assets"


def slope_spectrum(length: np.ndarray) -> np.ndarray:
    """Slope energy per wave as a function of its wave count across the tile: it peaks near
    PEAK_CYCLES and falls off past it, so broad waves carry the look. Terrain water's frames
    also measure strong fine detail, but that comes from thin, sharp crest lines (and texture
    compression), not from fine noise, which looks like gravel. The crest lines come from the
    sideways displacement instead."""
    safe = np.where(length == 0, 1, length)
    return (
        (1 + (safe / PEAK_CYCLES) ** 2) ** -FALLOFF
        * np.exp(-((PEAK_CYCLES / 2 / safe) ** 2))
        * np.exp(-((length / CUTOFF_CYCLES) ** 4))
    )


def spectrum(rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    k = np.fft.fftfreq(SIZE, d=1 / SIZE)  # whole cycles across the tile
    kx, ky = np.meshgrid(k, k, indexing="xy")
    length = np.hypot(kx, ky)
    safe = np.where(length == 0, 1, length)
    wind = np.array([math.cos(WIND), math.sin(WIND)])
    along = (kx * wind[0] + ky * wind[1]) / safe
    # Height energy is slope energy over k squared. Terrain water's ripples favour one direction
    # about 5 to 1 over the crosswise one.
    spread = CROSSWIND + along**4
    power = slope_spectrum(length) / safe**2 * spread
    power = np.where(along < 0, power * AGAINST_WIND, power)
    power[length == 0] = 0
    noise = rng.normal(size=(2, SIZE, SIZE))
    h0 = (noise[0] + 1j * noise[1]) * np.sqrt(power / 2)
    cycles = np.maximum(1, np.round(np.sqrt(length / SPEED))).astype(int)
    return kx, ky, h0, cycles


def sample(field: np.ndarray, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Bilinear lookup with wrap-around, x and y in pixels."""
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    x0 %= SIZE
    y0 %= SIZE
    x1, y1 = (x0 + 1) % SIZE, (y0 + 1) % SIZE
    top = field[y0, x0] * (1 - fx) + field[y0, x1] * fx
    bottom = field[y1, x0] * (1 - fx) + field[y1, x1] * fx
    return top * (1 - fy) + bottom * fy


def surface(kx, ky, h0, cycles, t: float) -> dict[str, np.ndarray]:
    """Slopes, sideways displacement and its derivatives at loop time t (0-1), all in tile units.
    Rows of every array run along y, columns along x."""
    minus = np.conj(np.roll(np.flip(h0, axis=(0, 1)), 1, axis=(0, 1)))  # h0(-k)
    phase = np.exp(2j * math.pi * cycles * t)
    h = h0 * phase + minus * np.conj(phase)
    safe = np.where(np.hypot(kx, ky) == 0, 1, np.hypot(kx, ky))
    two_pi = 2 * math.pi

    def spatial(values: np.ndarray) -> np.ndarray:
        return np.real(np.fft.ifft2(values)) * SIZE * SIZE

    broad = np.where(np.hypot(kx, ky) <= CHOP_MAX_CYCLES, h, 0)
    fine = h - broad
    return {
        "hb": spatial(broad),
        "hxb": spatial(1j * two_pi * kx * broad),
        "hyb": spatial(1j * two_pi * ky * broad),
        "hxf": spatial(1j * two_pi * kx * fine),
        "hyf": spatial(1j * two_pi * ky * fine),
        "dx": spatial(-1j * kx / safe * broad),
        "dy": spatial(-1j * ky / safe * broad),
        "dxx": spatial(two_pi * kx * kx / safe * broad),
        "dyy": spatial(two_pi * ky * ky / safe * broad),
        "dxy": spatial(two_pi * kx * ky / safe * broad),
    }


def chop_scale(fields: dict[str, np.ndarray]) -> float:
    """The displacement scale at which the surface's tightest crest squeezes to MIN_STRETCH."""
    low, high = 0.0, 1.0
    while np.min(stretch(fields, high)) > MIN_STRETCH:
        high *= 2
    for _ in range(40):
        middle = (low + high) / 2
        if np.min(stretch(fields, middle)) > MIN_STRETCH:
            low = middle
        else:
            high = middle
    return low


def stretch(fields: dict[str, np.ndarray], scale: float) -> np.ndarray:
    """How much the displacement stretches the surface (the Jacobian's determinant); 0 is a fold."""
    return (1 + scale * fields["dxx"]) * (1 + scale * fields["dyy"]) - (scale * fields["dxy"]) ** 2


def frame_slopes(fields: dict[str, np.ndarray], scale: float, height_spread: float) -> tuple[np.ndarray, np.ndarray]:
    """Slopes of the displaced surface on the regular pixel grid."""
    # The displaced surface puts point p at p + scale * d(p). Find, for each output pixel, the p
    # that lands there, then turn the slope at p into a slope over the displaced surface.
    gx, gy = np.meshgrid(np.arange(SIZE, dtype=float), np.arange(SIZE, dtype=float), indexing="xy")
    px, py = gx.copy(), gy.copy()
    for _ in range(8):
        px = gx - scale * sample(fields["dx"], px, py) * SIZE
        py = gy - scale * sample(fields["dy"], px, py) * SIZE
    # Fine ripples crowd onto the broad crests and thin out in the troughs, which gives the
    # rough and calm patches of real water and Terrain water's long tail of steep slopes.
    crowding = np.clip(1 + PATCHINESS * sample(fields["hb"], px, py) / height_spread, 0.15, 3)
    sx = sample(fields["hxb"], px, py) + crowding * sample(fields["hxf"], px, py)
    sy = sample(fields["hyb"], px, py) + crowding * sample(fields["hyf"], px, py)
    a = 1 + scale * sample(fields["dxx"], px, py)
    c = 1 + scale * sample(fields["dyy"], px, py)
    b = scale * sample(fields["dxy"], px, py)
    det = np.maximum(a * c - b * b, MIN_STRETCH)
    return (c * sx - b * sy) / det, (a * sy - b * sx) / det


def normal_image(slope_x: np.ndarray, slope_y: np.ndarray, strength: float) -> Image.Image:
    # Same convention as make_tile.normal_map: x right, y up the image, z out of the surface.
    # Rows run down the image, so the up slope is minus the row slope.
    normals = np.stack([-slope_x * strength, slope_y * strength, np.ones_like(slope_x)], axis=-1)
    normals /= np.linalg.norm(normals, axis=-1, keepdims=True)
    return Image.fromarray(((normals * 0.5 + 0.5) * 255).round().astype(np.uint8), "RGB")


def wrap_blur(field: np.ndarray, radius: float) -> np.ndarray:
    """Gaussian blur that wraps around the edges, so the frame still tiles."""
    offsets = np.arange(-int(3 * radius), int(3 * radius) + 1)
    weights = np.exp(-0.5 * (offsets / radius) ** 2)
    weights /= weights.sum()
    out = sum(w * np.roll(field, int(o), axis=0) for o, w in zip(offsets, weights))
    return sum(w * np.roll(out, int(o), axis=1) for o, w in zip(offsets, weights))


def colour_image(slope_x: np.ndarray, slope_y: np.ndarray) -> Image.Image:
    """The frame's ripples as a grey multiplier on the part colour: COLOUR_BASE with light
    streaks up to 1 along the crests, where the slopes meet. That is how Terrain water reads at
    the lowest graphics level, which drops normal maps, so this is all of the ripples that level
    shows. On other levels the real lighting comes on top, and the streaks line up with it."""
    meeting = (np.roll(slope_x, -1, axis=1) - np.roll(slope_x, 1, axis=1)) * 0.5 - (
        np.roll(slope_y, -1, axis=0) - np.roll(slope_y, 1, axis=0)
    ) * 0.5
    crest = wrap_blur(-meeting, CREST_BLUR)
    low, high = np.percentile(crest, CREST_PERCENTILES)
    x = np.clip((crest - low) / (high - low), 0, 1)
    value = COLOUR_BASE + (1 - COLOUR_BASE) * x * x * (3 - 2 * x)
    grey = (value * 255).round().astype(np.uint8)
    return Image.fromarray(np.stack([grey, grey, grey], axis=-1), "RGB")


def correlation(a: np.ndarray, b: np.ndarray) -> float:
    a = a - a.mean()
    b = b - b.mean()
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))


def preview(slopes: list[tuple[np.ndarray, np.ndarray]], strength: float) -> Image.Image:
    light = np.array([-0.5, 0.5, 0.7])
    light /= np.linalg.norm(light)
    tiles = []
    for slope_x, slope_y in slopes[:: FRAMES // 4][:4]:
        n = np.stack([-slope_x * strength, slope_y * strength, np.ones_like(slope_x)], axis=-1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        shade = np.clip(n @ light, 0, 1)
        tiles.append(np.tile((shade * 255).astype(np.uint8), (2, 2)))
    return Image.fromarray(np.concatenate(tiles, axis=1))


def quad(glb: GlbBuilder, offset: float) -> dict:
    positions = np.array(
        [[offset, 0, 0], [offset + 1, 0, 0], [offset, 0, 1], [offset + 1, 0, 1]], dtype=np.float32
    )
    normals = np.tile(np.array([0, 1, 0], dtype=np.float32), (4, 1))
    uvs = np.array([[0, 1], [1, 1], [0, 0], [1, 0]], dtype=np.float32)
    index = np.array([0, 2, 1, 1, 2, 3], dtype=np.uint16)
    return {
        "attributes": {
            "POSITION": glb.accessor(positions, FLOAT, "VEC3", ARRAY_BUFFER, bounds=True),
            "NORMAL": glb.accessor(normals, FLOAT, "VEC3", ARRAY_BUFFER),
            "TEXCOORD_0": glb.accessor(uvs, FLOAT, "VEC2", ARRAY_BUFFER),
        },
        "indices": glb.accessor(index, UNSIGNED_SHORT, "SCALAR", ELEMENT_ARRAY_BUFFER),
    }


def pack(entries: list[tuple[str, dict]], glb: GlbBuilder, scene: str) -> bytes:
    """A .glb with one small square per (name, material) entry."""
    nodes, meshes, materials = [], [], []
    for name, material in entries:
        materials.append({"name": name, **material})
        meshes.append({"name": name, "primitives": [{**quad(glb, 1.25 * len(meshes)), "material": len(materials) - 1}]})
        nodes.append({"name": name, "mesh": len(meshes) - 1})
    document = {
        "asset": {"version": "2.0", "generator": "Shark Evolution water bake-off make_flipbook.py"},
        "scene": 0,
        "scenes": [{"name": scene, "nodes": [len(nodes)]}],
        "nodes": nodes + [{"name": scene, "children": list(range(len(nodes)))}],
        "meshes": meshes,
        "materials": materials,
        "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}],
        "textures": [{"sampler": 0, "source": index} for index in range(len(glb.images))],
        "images": glb.images,
        "accessors": glb.accessors,
        "bufferViews": glb.buffer_views,
        "buffers": [{"byteLength": 0}],
    }
    while len(glb.binary) % 4:
        glb.binary.append(0)
    document["buffers"][0]["byteLength"] = len(glb.binary)
    json_chunk = json.dumps(document, separators=(",", ":")).encode("utf-8")
    json_chunk += b" " * (-len(json_chunk) % 4)
    binary_chunk = bytes(glb.binary)
    total = 12 + 8 + len(json_chunk) + 8 + len(binary_chunk)
    return b"".join(
        [
            struct.pack("<4sII", b"glTF", 2, total),
            struct.pack("<I4s", len(json_chunk), b"JSON"),
            json_chunk,
            struct.pack("<I4s", len(binary_chunk), b"BIN\x00"),
            binary_chunk,
        ]
    )


def build() -> tuple[bytes, bytes, Image.Image, str]:
    rng = np.random.default_rng(2026)
    kx, ky, h0, cycles = spectrum(rng)
    fields = [surface(kx, ky, h0, cycles, f / FRAMES) for f in range(FRAMES)]
    scale = min(chop_scale(f) for f in fields)
    height_spread = float(np.std(fields[0]["hb"]))
    slopes = [frame_slopes(f, scale, height_spread) for f in fields]
    magnitude = np.hypot(*slopes[0])
    strength = MEDIAN_SLOPE / float(np.median(magnitude))
    p50, p90, p99 = (float(v) for v in np.percentile(magnitude * strength, [50, 90, 99]))
    # Terrain water's 24 frames take 2 seconds, so compare at Terrain's frame steps (1/24 of the loop).
    lags = []
    for terrain_steps in (1, 3, 6, 12):
        ours = terrain_steps * FRAMES / 24
        lo = int(math.floor(ours))
        frac = ours - lo
        c_lo = correlation(slopes[0][0], slopes[lo % FRAMES][0])
        c_hi = correlation(slopes[0][0], slopes[(lo + 1) % FRAMES][0])
        lags.append(c_lo * (1 - frac) + c_hi * frac)
    stats = (
        f"slope p50 {p50:.2f} p90 {p90:.2f} p99 {p99:.2f} (Terrain 0.32 0.77 2.12); "
        f"correlation after 1/24, 3/24, 6/24, 12/24 of the loop: "
        + " ".join(f"{v:.2f}" for v in lags)
        + " (Terrain 0.87 0.43 0.04 -0.42)"
    )

    glb = GlbBuilder()
    entries: list[tuple[str, dict]] = []
    for f, (slope_x, slope_y) in enumerate(slopes):
        normal = glb.image(normal_image(slope_x, slope_y, strength), f"WaterFrame{f + 1:02d}")
        entries.append(
            (
                f"WaterFrame{f + 1:02d}",
                {"pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1]}, "normalTexture": {"index": normal}},
            )
        )
    for name, roughness in ROUGHNESS.items():
        texture = glb.image(flat((255, round(roughness * 255), 0), size=16), name)
        entries.append(
            (
                name,
                {
                    "pbrMetallicRoughness": {
                        "baseColorFactor": [1, 1, 1, 1],
                        "metallicRoughnessTexture": {"index": texture},
                        "metallicFactor": 1.0,
                        "roughnessFactor": 1.0,
                    }
                },
            )
        )
    glow = glb.image(flat((255, 255, 255), size=16), "WaterGlow")
    entries.append(
        (
            "WaterGlow",
            {
                "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1]},
                "emissiveTexture": {"index": glow},
                "emissiveFactor": [1, 1, 1],
            },
        )
    )
    data = pack(entries, glb, "WaterFlipbook")

    colours = GlbBuilder()
    colour_entries: list[tuple[str, dict]] = []
    for f, (slope_x, slope_y) in enumerate(slopes):
        colour = colours.image(colour_image(slope_x, slope_y), f"WaterColour{f + 1:02d}")
        colour_entries.append(
            (f"WaterColour{f + 1:02d}", {"pbrMetallicRoughness": {"baseColorTexture": {"index": colour}}})
        )
    colour_data = pack(colour_entries, colours, "WaterFlipbookColour")
    return data, colour_data, preview(slopes, strength), stats


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data, colour_data, sheet, stats = build()
    (OUT_DIR / "WaterFlipbook.glb").write_bytes(data)
    (OUT_DIR / "WaterFlipbookColour.glb").write_bytes(colour_data)
    sheet.save(OUT_DIR / "WaterFlipbook_preview.png")
    print(f"Wrote {OUT_DIR / 'WaterFlipbook.glb'}: {FRAMES} frames, {len(data) / 1024:.0f} KB")
    print(f"Wrote {OUT_DIR / 'WaterFlipbookColour.glb'}: {FRAMES} colour frames, {len(colour_data) / 1024:.0f} KB")
    print(stats)
