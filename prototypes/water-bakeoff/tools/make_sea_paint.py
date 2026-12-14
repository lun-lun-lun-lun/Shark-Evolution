"""Paint the sea's top layer (wiki/systems/water.md, Sea paint): one big soft image that lies over the ripples, so the sea
isn't the same everywhere. The ripple tile repeats every 32 studs at one size and MaterialPattern.Organic can't hide it,
because its random offsets hang off each part and would re-roll the ripples at every step of the patch (Studio,
2026-11-05). A Texture has offsets a script can set, so this stays put in the world.

It holds, darkest and lightest around nothing at all:

  pale bands      on the crests of the swell's first wave: the Texture travels with that wave, and its bands bend with the
                  surface, so the sea is whiter where it's higher
  troughs         a little deeper blue between them
  broad patches   hundreds of studs across, lighter and darker
  mottling        tens of studs across, only in the rougher parts, for the sizes the ripples and swell leave out
  streaks         long and thin along the wind, faintly

Every number is in studs; the image tiles at TILE, which must be a whole number of WAVE_LENGTH (WaterConfig.WAVE_LENGTH[1]).
Fixed seed, so rerunning writes the same file. Pixel u grows towards -X and v towards -Z.

    python tools/make_sea_paint.py [out.png]    paints it into assets/SeaPaint.png, or out.png
    python tools/make_sea_paint.py upload       and uploads it through the open Studio and writes its id into WaterConfig
"""
from __future__ import annotations

import math
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SIZE = 512
TILE = 2048.0  # WaterConfig.PAINT_STUDS
WAVE_LENGTH = 256.0

BEND = 30.0  # how far crest lines stray from straight
BEND_SCALE = 380.0
CREST_SHARP = 11  # higher is a thinner band
TROUGH_SHARP = 3
CREST_FLOOR = 0.0  # how faint a crest gets in the calmest stretch
CREST_PATCH_SCALE = 170.0
CREST_PATCH_ALONG = 1.5
CREST_CLUMP_SCALE = 44.0  # breaks a band into clumps, so it reads as water and not as a beam of light  # how much longer these stretches run along the crest than across it

# How much each part of the rest adds at its strongest, before LIGHT_ALPHA and DEEP_ALPHA turn it into paint.
TROUGH = 0.34
BROAD = 0.42
BROAD_SCALE = 640.0
MOTTLE = 0.42
MOTTLE_SCALE = 58.0
MOTTLE_ALONG = 1.8
ROUGH_SCALE = 420.0
STREAK = 0.26
STREAK_ACROSS = 34.0
STREAK_ALONG = 14.0

PALE = (236, 248, 252)
CREST_ALPHA = 0.15
LIGHT = (92, 186, 246)
LIGHT_ALPHA = 0.12
DEEP = (14, 62, 138)
DEEP_ALPHA = 0.15

OUT = Path(__file__).resolve().parent.parent / "assets" / "SeaPaint.png"


def noise(rng: np.random.Generator, scale: float, stretch_u: float = 1.0, stretch_v: float = 1.0, width: float = 0.5) -> np.ndarray:
    """Tiling noise of unit spread with features about `scale` studs across, `stretch` times longer along an axis."""
    k = np.fft.fftfreq(SIZE, d=1 / SIZE)
    ku, kv = np.meshgrid(k, k, indexing="xy")
    length = np.hypot(ku * stretch_u, kv * stretch_v)
    safe = np.where(length == 0, 1, length)
    amplitude = np.exp(-(np.log(safe / (TILE / scale)) ** 2) / (2 * width * width))
    amplitude[length == 0] = 0
    field = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(SIZE, SIZE))) * amplitude))
    return (field - field.mean()) / field.std()


def smoothstep(low: float, high: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def signed(field: np.ndarray) -> np.ndarray:
    """Unit-spread noise, softly limited to -1..1."""
    return np.tanh(field * 0.8)


def layers() -> tuple[np.ndarray, np.ndarray]:
    """The crest bands, 0 to 1, and everything else, about -1 to 1."""
    rng = np.random.default_rng(2026)
    studs = np.arange(SIZE) * TILE / SIZE
    u, _ = np.meshgrid(studs, studs, indexing="xy")
    angle = 2 * math.pi * (u + BEND * signed(noise(rng, BEND_SCALE, 1.0, 1.4))) / WAVE_LENGTH
    crest = ((np.cos(angle) + 1) / 2) ** CREST_SHARP
    trough = ((1 - np.cos(angle)) / 2) ** TROUGH_SHARP
    # Stretches along the crest (v) where the band is strong and where it's faint.
    stretches = smoothstep(-0.2, 1.5, noise(rng, CREST_PATCH_SCALE, 1.0, CREST_PATCH_ALONG))
    clumps = smoothstep(-1.0, 1.0, noise(rng, CREST_CLUMP_SCALE, width=0.6))
    crest_gain = (CREST_FLOOR + (1 - CREST_FLOOR) * stretches) * (0.35 + 0.65 * clumps)
    broad = signed(noise(rng, BROAD_SCALE))
    rough = smoothstep(-0.6, 1.0, noise(rng, ROUGH_SCALE))
    mottle = signed(noise(rng, MOTTLE_SCALE, 1.0, MOTTLE_ALONG, width=0.7))
    # Streaks run along the wind, which blows along u.
    streaks = signed(noise(rng, STREAK_ACROSS, STREAK_ALONG, 1.0, width=0.6))
    streak_gain = smoothstep(0.0, 1.2, noise(rng, ROUGH_SCALE * 1.5))
    soft = (
        BROAD * broad
        + MOTTLE * mottle * rough
        + STREAK * streaks * streak_gain
        - TROUGH * trough * (0.4 + 0.6 * crest_gain)
    )
    return crest * crest_gain, soft


def paint(crest: np.ndarray, soft: np.ndarray) -> Image.Image:
    """The bands are white over the rest, which only ever shifts the blue: white in it read as fog (Studio, 2026-11-05)."""
    band = crest[..., None] * CREST_ALPHA
    under = (np.clip(soft, 0, 1) * LIGHT_ALPHA + np.clip(-soft, 0, 1) * DEEP_ALPHA)[..., None]
    share = smoothstep(-0.12, 0.12, soft)[..., None]
    under_colour = np.array(LIGHT, dtype=float) * share + np.array(DEEP, dtype=float) * (1 - share)
    alpha = band + under * (1 - band)
    colour = (np.array(PALE, dtype=float) * band + under_colour * under * (1 - band)) / np.maximum(alpha, 1e-4)
    # Where there's next to no paint, keep the blue, so filtering at the edges doesn't pull in black.
    colour = np.where(alpha > 1e-3, colour, under_colour)
    rgba = np.concatenate([colour, alpha * 255], axis=-1)
    return Image.fromarray(rgba.round().astype(np.uint8), "RGBA")


def upload(path: Path) -> None:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "map" / "tools"))
    from studio import Studio

    with Studio() as studio:
        asset = studio.upload_images(str(path.parent), [path.name])[path.name]
    config = path.parent.parent / "src" / "shared" / "Water" / "WaterConfig.luau"
    text = config.read_bytes().decode("utf-8")
    config.write_bytes(re.sub(r'PAINT_TEXTURE = "[^"]*"', f'PAINT_TEXTURE = "{asset}"', text).encode("utf-8"))
    print(f"Uploaded as {asset}, written into {config.name}")


def main() -> None:
    uploading = sys.argv[1:] == ["upload"]
    out = Path(sys.argv[1]) if len(sys.argv) > 1 and not uploading else OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    crest, soft = layers()
    image = paint(crest, soft)
    image.save(out, optimize=True)
    alpha = np.asarray(image)[:, :, 3] / 255
    print(f"Wrote {out}: {SIZE} x {SIZE}, {out.stat().st_size / 1024:.0f} KB, alpha mean {alpha.mean():.3f}, p99 {np.percentile(alpha, 99):.3f}")
    print(f"soft share lightening {np.mean(soft > 0):.2f}, soft p1 {np.percentile(soft, 1):.2f} p99 {np.percentile(soft, 99):.2f}")
    if uploading:
        upload(out)


if __name__ == "__main__":
    main()
