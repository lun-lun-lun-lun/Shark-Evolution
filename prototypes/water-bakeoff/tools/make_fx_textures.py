"""Generate the water effects' particle, trail and beam textures (wiki/systems/water.md, Splashes).

Writes assets/WaterFx.glb for Studio's 3D Importer: one small square per texture, each with
the texture as its colour map, alpha included. The importer puts a colour-only material in
MeshPart.TextureID; tools/fx_textures.py then reads the uploaded ids from Studio's log.
Also writes assets/WaterFx_preview.png, every texture over a dark background.

The shapes follow real footage and photos (2026-10-30): sea foam is a marbled web with dense
patches, not round bubbles; a fin cutting the surface leaves a crisp V of light-catching
ridges; a breach throws up a skirt of streaky spray with droplets at the tips.

  FxBubble     a bubble: thin bright rim, faint body and a highlight
  FxFoam       a patch of marbled foam with a ragged edge
  FxFoamRing   a ring of marbled foam, for the ring a splash leaves
  FxFoamStrip  white water across a strip, densest in the middle, for a fast wake
  FxWakeV      the V of ridges behind a fin: bright lines along both edges
  FxSheet      a fan of spray streaks rising from a white base, for the skirt of a breach
  FxSpray      a cluster of droplets with a little mist
  FxDroplet    one droplet, long and soft, for particles stretched along their flight
  FxRay        a soft shaft of light with faint streaks, for Beams; length along x

Every texture is white; the effects colour them. A Trail's or Beam's texture runs along its
length in x, so the strip, V and ray textures have their length along x and tile along it.
A fixed seed means rerunning writes the same images.

Usage: python tools/make_fx_textures.py
"""

from pathlib import Path

import numpy as np
from PIL import Image

from make_flipbook import pack, sample
from make_tile import GlbBuilder

OUT_DIR = Path(__file__).resolve().parent.parent / "assets"
RNG = np.random.default_rng(2027)


def grid(width: int, height: int) -> tuple[np.ndarray, np.ndarray]:
    """Pixel centres in -1..1 across each axis."""
    xs = (np.arange(width) + 0.5) / width * 2 - 1
    ys = (np.arange(height) + 0.5) / height * 2 - 1
    return np.meshgrid(xs, ys, indexing="xy")


def smoothstep(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / (edge1 - edge0), 0, 1)
    return t * t * (3 - 2 * t)


def white(alpha: np.ndarray, shade: np.ndarray | None = None) -> Image.Image:
    """A white image with the given alpha; shade, if given, greys the colour a little."""
    alpha = np.clip(alpha, 0, 1)
    level = np.ones_like(alpha) if shade is None else np.clip(shade, 0, 1)
    rgb = (level * 255).round().astype(np.uint8)
    a = (alpha * 255).round().astype(np.uint8)
    return Image.fromarray(np.stack([rgb, rgb, rgb, a], axis=-1), "RGBA")


def noise(size: int, cycles: float) -> np.ndarray:
    """Smooth noise 0..1 that tiles: random values low-passed to about `cycles` across."""
    spectrum = np.fft.fft2(RNG.normal(size=(size, size)))
    k = np.fft.fftfreq(size, d=1 / size)
    kx, ky = np.meshgrid(k, k, indexing="xy")
    spectrum *= np.exp(-((np.hypot(kx, ky) / cycles) ** 2))
    field = np.real(np.fft.ifft2(spectrum))
    field -= field.min()
    return field / field.max()


def marble(size: int) -> np.ndarray:
    """Sea foam: a web of thin veins from warped noise, plus dense patches with small holes.
    Tiles in both directions."""
    base = 0.6 * noise(size, 10) + 0.4 * noise(size, 22)
    warp_x = (noise(size, 5) - 0.5) * size * 0.18
    warp_y = (noise(size, 5) - 0.5) * size * 0.18
    gx, gy = np.meshgrid(np.arange(size, dtype=float), np.arange(size, dtype=float), indexing="xy")
    warped = sample(base, gx + warp_x, gy + warp_y)
    veins = (1 - np.abs(2 * warped - 1)) ** 7
    patches = smoothstep(0.55, 0.8, noise(size, 4))
    holes = smoothstep(0.62, 0.75, noise(size, 40))
    dense = patches * (1 - 0.85 * holes)
    return np.clip(np.maximum(0.95 * veins, 0.9 * dense), 0, 1)


def ragged_disc(size: int, radius: float, softness: float) -> np.ndarray:
    """A soft round mask whose edge wanders, as a foam patch's does."""
    x, y = grid(size, size)
    wobble = (noise(size, 3) - 0.5) * 0.5
    r = np.hypot(x, y) / (radius * (1 + wobble))
    return smoothstep(1.0, 1.0 - softness, r)


def bubble(size: int = 128) -> Image.Image:
    x, y = grid(size, size)
    r = np.hypot(x, y) / 0.9
    rim = np.exp(-(((r - 0.92) / 0.07) ** 2))
    body = 0.14 * smoothstep(1.0, 0.6, r) + 0.12 * smoothstep(0.2, 1.0, r) * (r < 1)
    highlight = np.exp(-(((x + 0.32) / 0.13) ** 2 + ((y + 0.34) / 0.09) ** 2))
    glint = 0.55 * np.exp(-(((x - 0.36) / 0.07) ** 2 + ((y - 0.4) / 0.05) ** 2))
    alpha = np.maximum(np.maximum(0.9 * rim, body), np.maximum(highlight, glint)) * (r < 1.05)
    shade = 0.85 + 0.15 * np.maximum(rim, highlight)
    return white(alpha, shade)


def foam(size: int = 256) -> Image.Image:
    return white(marble(size) * ragged_disc(size, 0.8, 0.45))


def foam_ring(size: int = 256) -> Image.Image:
    x, y = grid(size, size)
    r = np.hypot(x, y) * (1 + (noise(size, 4) - 0.5) * 0.25)
    band = np.exp(-(((r - 0.7) / 0.14) ** 2))
    return white(marble(size) * band)


def foam_strip(size: int = 256) -> Image.Image:
    """Across the strip (y) the white water is densest in the middle, where the wake churns,
    and thins to lace towards the edges. Along it (x) it tiles."""
    _, y = grid(size, size)
    across = np.exp(-((y / 0.5) ** 2)) * smoothstep(1.0, 0.8, np.abs(y))
    density = marble(size)
    return white(np.clip(density * (0.35 + 0.9 * across), 0, 1) * smoothstep(1.0, 0.85, np.abs(y)))


def wake_v(length: int = 256, width: int = 128) -> Image.Image:
    """Seen from above, a fin leaves two bright ridges that spread into a V, with short feathered
    ridges between them. A Trail widening with age draws the V; this texture draws the ridges:
    bright lines along both edges, a fainter pair inside, and faint cross ripples. Length along
    x, where it tiles."""
    x, y = grid(length, width)
    across = np.abs(y)
    arms = 0.95 * np.exp(-(((across - 0.82) / 0.05) ** 2)) + 0.4 * np.exp(-(((across - 0.66) / 0.04) ** 2))
    phase = (x + 1) / 2 * 6 * np.pi + across * 2.5
    feathers = 0.18 * (0.5 + 0.5 * np.sin(phase)) ** 3 * smoothstep(0.8, 0.2, across)
    fade_edges = smoothstep(1.0, 0.9, across)
    return white(np.clip(arms + feathers, 0, 1) * fade_edges)


def sheet(size: int = 256) -> Image.Image:
    """A fan of soft streaks rising from a dense white base at the bottom middle, as the skirt of
    spray around a breach looks: many overlapping streaks, wide and dense low down, thinning and
    breaking into a few droplets at the top."""
    ys, xs = np.mgrid[0:size, 0:size].astype(float)
    clear = np.ones((size, size))  # how much light passes every streak so far
    for _ in range(160):
        angle = RNG.normal(0, 0.4)  # radians from straight up
        start_x = size / 2 + RNG.normal(0, size * 0.13)
        start_y = size * 0.97
        length = RNG.uniform(0.3, 0.9) * size
        dx, dy = np.sin(angle), -np.cos(angle)
        # Distance along and across the streak for every pixel.
        along = (xs - start_x) * dx + (ys - start_y) * dy
        across = (xs - start_x) * -dy + (ys - start_y) * dx
        t = along / length
        width = 1.2 + 5.0 * (1 - t) ** 2
        streak = np.exp(-((across / width) ** 2)) * smoothstep(0, 0.05, t) * smoothstep(1, 0.6, t)
        alpha = 0.22 * streak
        if RNG.random() < 0.3:
            alpha = np.maximum(alpha, 0.8 * np.exp(-(((along - length) ** 2 + across**2) / (1.8**2))))
        clear *= 1 - alpha
    x, y = grid(size, size)
    base = np.exp(-((x / 0.5) ** 2 + ((y - 1.0) / 0.3) ** 2))
    return white(np.maximum(1 - clear, base * (0.55 + 0.45 * marble(size))))


def spray(size: int = 128) -> Image.Image:
    ys, xs = np.mgrid[0:size, 0:size].astype(float)
    alpha = np.zeros((size, size))
    for _ in range(46):
        # Droplets cluster towards the middle.
        angle = RNG.uniform(0, 2 * np.pi)
        distance = abs(RNG.normal(0, 0.22)) * size
        cx = size / 2 + np.cos(angle) * distance
        cy = size / 2 + np.sin(angle) * distance
        radius = RNG.uniform(1.2, 4.5) * (1 - min(distance / size, 0.5))
        d = np.hypot(xs - cx, ys - cy)
        alpha = np.maximum(alpha, np.exp(-((d / radius) ** 2) * 1.6))
    x, y = grid(size, size)
    mist = 0.18 * np.exp(-((np.hypot(x, y) / 0.55) ** 2))
    return white(np.maximum(alpha, mist))


def droplet(width: int = 64, height: int = 128) -> Image.Image:
    x, y = grid(width, height)
    # Rounder at the leading end (top), tapering towards the tail.
    taper = 0.32 + 0.28 * smoothstep(1, -0.6, y)
    body = np.exp(-((x / taper) ** 2 + (y / 0.9) ** 2) * 2.2)
    core = 0.6 * np.exp(-((x / 0.12) ** 2 + ((y + 0.45) / 0.18) ** 2))
    return white(np.clip(body + core, 0, 1), 0.92 + 0.08 * core)


def ray(length: int = 256, width: int = 64) -> Image.Image:
    """Length along x (a Beam's texture runs along its length), width along y: a bright core with
    soft edges and a few brighter streaks. Nearly opaque in the middle, because added light barely
    shows on bright turquoise water; the Beam's own transparency sets the strength."""
    _, y = grid(length, width)
    across = np.exp(-((y / 0.5) ** 2))
    streaks = np.zeros_like(across)
    for _ in range(7):
        centre = RNG.uniform(-0.45, 0.45)
        strength = RNG.uniform(0.25, 0.6)
        streaks += strength * np.exp(-(((y - centre) / RNG.uniform(0.04, 0.1)) ** 2))
    xs = np.arange(length)[None, :]
    # Streaks brighten and dim along the shaft, as light through a moving surface does.
    flicker = 0.75 + 0.25 * np.sin(xs / length * 2 * np.pi * RNG.uniform(1.5, 3) + RNG.uniform(0, 6))
    alpha = np.clip(0.85 * across + 0.4 * streaks * across * flicker, 0, 1)
    return white(alpha)


TEXTURES = {
    "FxBubble": bubble,
    "FxFoam": foam,
    "FxFoamRing": foam_ring,
    "FxFoamStrip": foam_strip,
    "FxWakeV": wake_v,
    "FxSheet": sheet,
    "FxSpray": spray,
    "FxDroplet": droplet,
    "FxRay": ray,
}


def preview(images: dict[str, Image.Image]) -> Image.Image:
    cell = 160
    sheet_image = Image.new("RGBA", (cell * len(images), cell), (28, 44, 70, 255))
    for index, image in enumerate(images.values()):
        thumb = image.copy()
        thumb.thumbnail((cell - 8, cell - 8))
        sheet_image.alpha_composite(thumb, (index * cell + (cell - thumb.width) // 2, (cell - thumb.height) // 2))
    return sheet_image


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    images = {name: make() for name, make in TEXTURES.items()}
    glb = GlbBuilder()
    entries = []
    for name, image in images.items():
        texture = glb.image(image, name)
        entries.append(
            (name, {"pbrMetallicRoughness": {"baseColorTexture": {"index": texture}}, "alphaMode": "BLEND"})
        )
    data = pack(entries, glb, "WaterFx")
    (OUT_DIR / "WaterFx.glb").write_bytes(data)
    preview(images).save(OUT_DIR / "WaterFx_preview.png")
    print(f"Wrote {OUT_DIR / 'WaterFx.glb'}: {len(images)} textures, {len(data) / 1024:.0f} KB")
