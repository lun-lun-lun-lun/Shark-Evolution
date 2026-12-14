"""Generate the water effects' particle, trail and beam textures (wiki/systems/water.md, Splashes).

Writes assets/WaterFx.glb for Studio's 3D Importer: one small square per texture, each with
the texture as its colour map, alpha included. The importer puts a colour-only material in
MeshPart.TextureID; tools/fx_textures.py then reads the uploaded ids from Studio's log.
Also writes assets/WaterFx_preview.png, every texture over a dark background.

The shapes follow real footage and photos (2026-10-30): sea foam is a marbled web with dense
patches, not round bubbles; a fin cutting the surface leaves a crisp V of light-catching
ridges; a breach throws up a skirt of streaky spray with droplets at the tips.

  FxBubble     a bubble: thin bright rim, faint body and a highlight
  FxFoamAge    a 4 × 4 flipbook of a foam patch ageing from dense churn to lace to islands
  FxWhitecap   a 4 × 4 flipbook of a breaking crest: a thin bright line spilling back into lace
  FxFoamRing   a ring of lacy foam, for the ring a splash leaves
  FxFoamStrip  white water across a strip, dense in the middle and lacy at the edges
  FxWakeV      the V of ridges behind a fin: bright lines along both edges
  FxSheet      a fan of spray streaks rising from a white base, for the skirt of a breach
  FxSpray      a cluster of droplets with a little mist
  FxDroplet    one droplet, long and soft, for particles stretched along their flight
  FxRay        a curtain of thin shafts of light, for Beams
  FxWindow     Snell's window: a bright disc with a wavy edge, for a Beam laid flat
  FxGlow       the sun from under water: a bright core in a soft halo
  FxSoft       a soft round blob, for the turquoise glow under fresh foam
  FxShore      the swash on a beach: a bubbly front edge, dense foam, then lace

Every texture is white; the effects colour them. A Trail's or Beam's texture runs along its
length down the image (y) and across its width along x (Studio, 2026-10-31), so the strip, V
and ray textures have their length down the image and tile along it. They were drawn with their
length along x until then, which turned them sideways: the rays showed as hard-edged planks.
Each texture draws from its own seed, taken from its name, so rerunning writes the same images
and changing one texture leaves the others alone.

Usage: python tools/make_fx_textures.py
"""

import zlib
from pathlib import Path

import numpy as np
from PIL import Image

from make_flipbook import pack, sample
from make_tile import GlbBuilder

OUT_DIR = Path(__file__).resolve().parent.parent / "assets"
# Reseeded for each texture by make_all().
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


def foam_ring(size: int = 256) -> Image.Image:
    """The ring of foam a splash leaves: a band of lace, densest where the crown fell, with a
    wandering edge."""
    layers = foam_layers(size, 22, 22)
    x, y = grid(size, size)
    r = np.hypot(x, y) * (1 + (layers["patches"] - 0.5) * 0.25)
    band = np.exp(-(((r - 0.68) / 0.15) ** 2))
    alpha, shade = foam_at(layers, 0.35, np.clip(band * (0.5 + 0.6 * layers["patches"]), 0, 1))
    return white(alpha * smoothstep(0.08, 0.3, band), shade)


def foam_strip(size: int = 256) -> Image.Image:
    """White water behind a fast shark, for a Trail: across the strip (x) a dense churn in the
    middle that opens to lace and islands towards the edges, as in a ship's wake, with holes drawn
    out along it. Tiles along it (y)."""
    layers = foam_layers(size, 26, 14)
    x, _ = grid(size, size)
    density = np.clip(smoothstep(1.0, 0.1, np.abs(x)) * (0.5 + 0.6 * layers["patches"]), 0, 1)
    alpha, shade = foam_at(layers, 0.2, density)
    return white(alpha * smoothstep(1.0, 0.8, np.abs(x)), shade)


def wake_v(width: int = 128, length: int = 256) -> Image.Image:
    """Seen from above, a fin leaves two bright ridges that spread into a V, with short feathered
    ridges between them. A Trail widening with age draws the V; this texture draws the ridges:
    bright lines along both edges, a fainter pair inside, and faint cross ripples. Length down
    the image (y), where it tiles."""
    x, y = grid(width, length)
    across = np.abs(x)
    arms = 0.95 * np.exp(-(((across - 0.82) / 0.05) ** 2)) + 0.4 * np.exp(-(((across - 0.66) / 0.04) ** 2))
    phase = (y + 1) / 2 * 6 * np.pi + across * 2.5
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


def ray(width: int = 128, length: int = 256) -> Image.Image:
    """A curtain of thin shafts of light, like the sheets that waves focus sunlight into
    (Subnautica's shallows and underwater photos, 2026-10-31): six shafts of different widths and
    strengths over a faint glow, running down the image and fading out towards both sides with no
    hard edge. Each brightens and dims along its length. The Beam's own transparency fades the
    curtain with depth; the texture only fades in over the first 4% of its length, the first few
    studs under the surface, which a Beam's transparency, sampled once a segment, is too coarse
    for, and out over the last 4%. Both ends match, so either may be the Beam's top."""
    x, y = grid(width, length)
    v = (y + 1) / 2
    envelope = smoothstep(1.0, 0.55, np.abs(x)) * smoothstep(0.0, 0.04, v) * smoothstep(1.0, 0.96, v)
    # Shafts at uneven spacing, at least 0.1 apart: evenly spaced ones read as the teeth of a comb.
    while True:
        centres = np.sort(RNG.uniform(-0.75, 0.75, 6))
        if np.diff(centres).min() > 0.1:
            break
    alpha = 0.14 * np.ones_like(v)
    for centre in centres:
        thickness = RNG.uniform(0.02, 0.11)
        strength = RNG.uniform(0.35, 1.0) * (0.06 / thickness) ** 0.3
        along = 0.65 + 0.35 * np.sin(2 * np.pi * (RNG.uniform(0.6, 1.6) * v + RNG.uniform(0, 1)))
        alpha = alpha + strength * np.exp(-(((x - centre) / thickness) ** 2)) * along
    return white(alpha * envelope)


def window(size: int = 256) -> Image.Image:
    """Snell's window seen from below: the whole sky squeezed into a bright disc overhead. Even in
    the middle and brightest towards the rim, where the sky near the horizon is squeezed thinnest,
    then a quick fall-off along a wavy edge, as the waves bend it. Only the disc, so a Beam laid
    flat can add it as light over the surface's underside."""
    x, y = grid(size, size)
    r = np.hypot(x, y)
    angle = np.arctan2(y, x)
    edge = 0.9 + 0.03 * np.sin(5 * angle + 1.3) + 0.02 * np.sin(9 * angle + 0.4) + 0.012 * np.sin(14 * angle + 2.1)
    inside = smoothstep(edge, edge - 0.1, r)
    return white(inside * (0.45 + 0.4 * smoothstep(0.2, 0.85, r / edge)))


def glow(size: int = 128) -> Image.Image:
    """The sun seen from under water: a small bright core in a wide soft halo, for a Beam facing
    the camera."""
    x, y = grid(size, size)
    r = np.hypot(x, y)
    core = np.exp(-((r / 0.12) ** 2))
    halo = 0.4 * np.exp(-((r / 0.45) ** 2))
    return white(np.clip(core + halo, 0, 1) * smoothstep(1.0, 0.8, r))


def cells(size: int, across: int, down: int, warp_u: np.ndarray, warp_v: np.ndarray, warp: float) -> tuple:
    """For each pixel, the distance (in cells) to the nearest of one jittered point per cell, and a
    random 0..1 value belonging to that point. The grid is bent by the warp fields, so cells come out
    irregular rather than round. Tiles in both directions, as long as the warp fields do."""
    jitter_x = RNG.uniform(0.1, 0.9, (down, across))
    jitter_y = RNG.uniform(0.1, 0.9, (down, across))
    value = RNG.random((down, across))
    u, v = np.meshgrid((np.arange(size) + 0.5) / size * across, (np.arange(size) + 0.5) / size * down)
    u = u + warp * (warp_u - 0.5) * across / 6
    v = v + warp * (warp_v - 0.5) * down / 6
    cu = np.floor(u).astype(int)
    cv = np.floor(v).astype(int)
    nearest = np.full(u.shape, np.inf)
    owner = np.zeros(u.shape)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            nx, ny = cu + dx, cv + dy
            wx, wy = nx % across, ny % down
            d = np.hypot(u - (nx + jitter_x[wy, wx]), v - (ny + jitter_y[wy, wx]))
            closer = d < nearest
            nearest = np.where(closer, d, nearest)
            owner = np.where(closer, value[wy, wx], owner)
    return nearest, owner


def foam_layers(size: int, across: int = 12, down: int = 22) -> dict:
    """What a foam texture is built from, all tiling: irregular holes (`across` × `down` of them,
    so fewer across draws them out along x, as wind draws foam into streaks), fine specks, a little
    grain for bubbly edges, cloudy shading and broad patchiness."""
    warp_u = noise(size, 5)
    warp_v = noise(size, 5)
    return {
        "holes": cells(size, across, down, warp_u, warp_v, 1.8),
        "specks": cells(size, 40, 40, warp_v, warp_u, 0.5)[0],
        "grain": noise(size, 48),
        "cloud": 0.5 * noise(size, 6) + 0.3 * noise(size, 14) + 0.2 * noise(size, 30),
        "patches": 0.6 * noise(size, 5) + 0.4 * noise(size, 11),
    }


def foam_at(layers: dict, age: float, density: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Foam `age` of the way through its life (0 fresh, 1 gone) where `density` (0..1) says how thick
    it was laid. Fresh foam is a cloudy white churn with a few small holes; the holes grow, so it
    opens to streaky lace and breaks into islands, thin parts first, as real foam does over
    1.5–5 s (drone footage and the motion brief, 2026-10-31)."""
    nearest, owner = layers["holes"]
    grain = layers["grain"] - 0.5
    radius = (0.24 + 0.36 * age) * (1.6 - density) * (0.6 + 0.8 * owner)
    # Fresh churn is cloudy, its holes soft veils where the water shows through; the edges sharpen
    # as it ages into crisp lace and islands (photos of wakes and breaking waves, 2026-10-31). Up
    # close in Studio, fresher foam that was nearly solid read as a flat white blanket.
    soft = 0.1 - 0.06 * age
    lace = smoothstep(radius - soft, radius + soft, nearest + 0.1 * grain)
    specks = smoothstep(0.16 + 0.12 * age, 0.24 + 0.12 * age, layers["specks"] + 0.08 * grain)
    lace = lace * (1 - (1 - specks) * smoothstep(0.75, 0.3, density))
    # Thin fresh foam is a translucent veil over the water, and all of it has a fine grain.
    veil = 1 - 0.45 * (1 - age) * smoothstep(0.7, 0.2, density)
    keep = smoothstep(0.12 + 0.5 * age, 0.2 + 0.5 * age, density + 0.12 * grain)
    alpha = lace * veil * (0.86 + 0.28 * grain) * keep
    return np.clip(alpha, 0, 1), 0.68 + 0.32 * layers["cloud"]


def foam_age(frame: int = 256, grid_size: int = 4) -> Image.Image:
    """A 4 × 4 flipbook of one foam patch ageing, for a ParticleEmitter playing it once over each
    particle's life (FlipbookMode OneShot): a dense patch with a firm leading edge (+x) and a
    ragged tail, opening to lace and islands and fading. Frames run left to right, top to bottom."""
    layers = foam_layers(frame)
    x, y = grid(frame, frame)
    angle = np.arctan2(y, x)
    wobble = 1 + 0.16 * np.sin(3 * angle + 0.7) + 0.08 * np.sin(5 * angle + 2.3) + 0.05 * np.sin(9 * angle + 1.1)
    r = np.hypot(x / 0.72, y / 0.5) / wobble
    lead = smoothstep(0.0, 0.5, x)
    envelope = smoothstep(0.95, 0.95 - (0.1 - 0.06 * lead) - 0.35 * (1 - lead), r)
    density = np.clip(envelope * (0.35 + 0.65 * layers["patches"]), 0, 1)
    count = grid_size * grid_size
    alpha = np.zeros((frame * grid_size, frame * grid_size))
    shade = np.ones_like(alpha)
    for index in range(count):
        age = index / (count - 1)
        a, s = foam_at(layers, age, density)
        row, column = divmod(index, grid_size)
        rows = slice(row * frame, (row + 1) * frame)
        columns = slice(column * frame, (column + 1) * frame)
        alpha[rows, columns] = a * smoothstep(1.0, 0.75, age)
        shade[rows, columns] = s
    return white(alpha, shade)


def whitecap(frame: int = 256, grid_size: int = 4) -> Image.Image:
    """A 4 × 4 flipbook of a stretch of breaking crest, for a ParticleEmitter playing it once over each
    particle's life, the wave running towards +x. It starts as a thin bright line along the crest (y)
    with a wavering front and ragged ends, so it forms instead of popping in. The line spills back into
    foam behind it, which opens into lace and threads drawn out along the wave's travel and fades,
    the front going first, as real whitecaps do over 1.5–5 s. The old patch was one oval whatever its
    age, and many together read as flat white stains on the sea (Studio, 2026-11-05)."""
    layers = foam_layers(frame, 12, 34)
    warp_u = noise(frame, 7)
    warp_v = noise(frame, 7)
    # Two sizes of hole, drawn out along the travel: a broad web with fine lace in it.
    broad = cells(frame, 11, 30, warp_u, warp_v, 0.9)[0]
    fine = cells(frame, 26, 64, warp_v, warp_u, 0.6)[0]
    grain = layers["grain"] - 0.5
    x, y = grid(frame, frame)
    span = smoothstep(1.0, 0.55, np.abs(y) + 0.5 * (noise(frame, 9) - 0.5))
    front = 0.72 + 0.3 * (noise(frame, 5) - 0.5) + 0.07 * (noise(frame, 20) - 0.5)
    ahead = smoothstep(-0.015, 0.015, front - x)
    behind = np.maximum(front - x, 0)
    count = grid_size * grid_size
    alpha = np.zeros((frame * grid_size, frame * grid_size))
    tone = np.ones((frame * grid_size, frame * grid_size, 3))
    # Three tones, as painters build foam: small sun tops, a body tinted by the sky, and a blue underside at the edge of
    # each hole that's still lighter than the water beside it. All white read as flat stains.
    top, body, under = np.array([1.0, 1.0, 1.0]), np.array([0.82, 0.91, 0.97]), np.array([0.6, 0.77, 0.92])
    for index in range(count):
        age = index / (count - 1)
        # How much foam each point has: all of it at the front, spilling further back with age and thinning.
        reach = 0.05 + 0.8 * age**0.7
        thinning = 1 - 0.55 * smoothstep(0.3, 0.95, age)
        amount = span * ahead * np.exp(-behind / reach) * (0.7 + 0.3 * layers["patches"]) * thinning
        # Holes grow as the foam thins, down to threads drawn out along the travel, with no hard outline.
        radius = 0.1 + 0.62 * (1 - amount)
        edge = 0.09 - 0.05 * age
        lace = smoothstep(radius - edge, radius + edge, broad + 0.1 * grain)
        lace = lace * (1 - (1 - smoothstep(0.1, 0.32, fine + 0.1 * grain)) * smoothstep(0.95, 0.35, amount))
        row, column = divmod(index, grid_size)
        rows = slice(row * frame, (row + 1) * frame)
        columns = slice(column * frame, (column + 1) * frame)
        alpha[rows, columns] = lace * smoothstep(0.03, 0.22, amount) * (0.75 + 0.25 * amount) * smoothstep(1.0, 0.82, age)
        rim = smoothstep(radius + edge, radius + edge + 0.16, broad)[..., None]
        sunlit = (smoothstep(0.45, 0.85, amount) * smoothstep(0.45, 0.7, layers["cloud"]))[..., None]
        shaded = under * (1 - rim) + body * rim
        tone[rows, columns] = shaded * (1 - sunlit) + top * sunlit
    rgb = (np.clip(tone, 0, 1) * 255).round().astype(np.uint8)
    a = (np.clip(alpha, 0, 1) * 255).round().astype(np.uint8)
    return Image.fromarray(np.dstack([rgb, a]), "RGBA")


def soft(size: int = 128) -> Image.Image:
    """A soft round blob: the turquoise glow of bubbles pushed under fresh foam."""
    x, y = grid(size, size)
    r = np.hypot(x, y)
    return white(np.exp(-((r / 0.5) ** 2)) * smoothstep(1.0, 0.85, r))


def shore(width: int = 128, length: int = 256) -> Image.Image:
    """The swash on a beach, for a Beam laid flat along the waterline: across the band (x) a bright,
    bubbly front edge where the water runs up the sand (+x), dense foam behind it, thinning to lace
    and nothing out to sea (-x). Tiles along the band (y), with its holes drawn out along it."""
    layers = foam_layers(length, 24, 12)
    x, _ = grid(length, length)
    density = np.clip(smoothstep(-0.85, 0.55, x) * (0.55 + 0.5 * layers["patches"]), 0, 1)
    alpha, shade = foam_at(layers, 0.3, density)
    rim = np.exp(-(((x - 0.8) / 0.05) ** 2)) * (0.7 + 0.3 * layers["cloud"])
    alpha = np.maximum(alpha * smoothstep(-0.95, -0.4, x), rim) * smoothstep(1.0, 0.9, x)
    return white(alpha, np.maximum(shade, rim)).resize((width, length), Image.LANCZOS)


TEXTURES = {
    "FxBubble": bubble,
    "FxFoamAge": foam_age,
    "FxWhitecap": whitecap,
    "FxFoamRing": foam_ring,
    "FxFoamStrip": foam_strip,
    "FxWakeV": wake_v,
    "FxSheet": sheet,
    "FxSpray": spray,
    "FxDroplet": droplet,
    "FxRay": ray,
    "FxWindow": window,
    "FxGlow": glow,
    "FxSoft": soft,
    "FxShore": shore,
}


def make_all() -> dict[str, Image.Image]:
    """Every texture, each from its own random numbers, so changing one leaves the rest alone."""
    global RNG
    images = {}
    for name, make in TEXTURES.items():
        RNG = np.random.default_rng(zlib.crc32(name.encode()))
        images[name] = make()
    return images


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
    images = make_all()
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
