"""Paints the swim effects' bubble flipbook (wiki/systems/swim-effects.md), white with alpha so the effects colour it:

    art/fx/bubble_flip.png          1024 x 1024, sixty-four frames in an 8 x 8 sheet of an air bubble rising through
                                    water and changing shape all the while, after the bubbles in the video the user sent
                                    on 2026-11-14 ("Look at the ambient bubbles in this video and their differences"):
                                    lumpy and uneven, now round, now capped with a flatter bottom, now stretched, now
                                    bulging on one shoulder; soft edges that glow brighter up and to the left and below,
                                    an arc of light inside the upper left, a short one lower right, faint streaks of
                                    light inside following its shape, and a clear middle. Each change of shape goes round
                                    a whole number of times over the sixty-four frames, so played as a flipbook it never
                                    jumps, and each bubble starting at a frame of its own is a different shape. Its
                                    middle is clear, never darker than its edge, and its lights are arcs, not dots
                                    (AGENTS.md, Uploading to Roblox: round shapes with a darker centre, and a pale blob
                                    with a spot in it, could be taken for a body)
    art/fx/bubble_flip_preview.png  the sheet flat over dark water and over grey, a row of frames, and one frame at 48
                                    and 24 px, as a reviewer sees it

    python tools/bubble_flipbook.py           paint it
    python tools/bubble_flipbook.py local     also copy it into the running Studio's content folder and print the
                                              address to try it there: Workspace's DevBubbleFlip takes it (nothing is
                                              uploaded)
    python tools/bubble_flipbook.py clean     take that copy out again
    python tools/bubble_flipbook.py upload    upload it as it is through the open Studio window (SE_STUDIO_NAME) and
                                              write its id into art/fx/ids.txt. Only with the developer's yes to that
                                              upload (AGENTS.md, Uploading to Roblox): what was shown is what goes up
"""
from __future__ import annotations

import hashlib
import os
import shutil
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "art", "fx")
NAME = "bubble_flip"
LOCAL_DIR = "se_bubble_flip"
FRAMES = 64
GRID = 8
FRAME = 128  # each frame's side in the sheet
SUPER = 3  # drawn this many times finer, then shrunk
RADIUS = 0.34  # the bubble's radius, a share of the frame's side, before its lumps and lobes


def arc(theta: np.ndarray, d: np.ndarray, centre: float, span: float, inset: float, width: float) -> np.ndarray:
    """A soft arc of light lying along the rim, `inset` inside it, centred on angle `centre` (radians, 0 to the right,
    up positive) and `span` wide either way: strongest in its middle, fading to its ends."""
    turn = np.angle(np.exp(1j * (theta - centre)))
    along = np.exp(-(turn / span) ** 4)
    across = np.exp(-((d + inset) / width) ** 2)
    return along * across


def blur(a: np.ndarray, sigma: float) -> np.ndarray:
    """A Gaussian blur, sigma in pixels, by two passes of a short kernel."""
    radius = int(3 * sigma + 1)
    x = np.arange(-radius, radius + 1)
    kernel = np.exp(-(x / sigma) ** 2 / 2)
    kernel /= kernel.sum()
    padded = np.pad(a, radius, mode="edge")
    rows = np.apply_along_axis(lambda r: np.convolve(r, kernel, mode="valid"), 1, padded)
    return np.apply_along_axis(lambda c: np.convolve(c, kernel, mode="valid"), 0, rows)


def frame(k: int) -> np.ndarray:
    """Frame k's alpha, FRAME x FRAME."""
    size = FRAME * SUPER
    y, x = (np.mgrid[0:size, 0:size] + 0.5) / size - 0.5
    y = -y  # up positive
    rho = np.hypot(x, y)
    theta = np.arctan2(y, x)
    phase = 2 * np.pi * k / FRAMES
    # The outline: lumps of modes 2 to 6, each swelling and shrinking a whole number of times over the loop, so it is
    # never the same shape twice in a row and comes back round to the first.
    radius = np.full_like(rho, RADIUS)
    for n, amount, turns, offset in ((2, 0.12, 1, 0.3), (3, 0.055, 2, 1.7), (4, 0.03, 3, 4.1), (5, 0.018, 4, 2.6),
                                     (6, 0.01, 5, 5.3)):
        swell = np.sin(phase * turns + offset)
        spin = 0.6 * n + 0.8 * np.sin(phase * (turns + 1) + offset * 2)
        radius += RADIUS * amount * swell * np.cos(n * theta + spin)
    # A flatter bottom and a domed top, more at some times than others: a rising cap.
    cap = 0.5 + 0.5 * np.sin(phase * 2 + 0.9)
    radius *= 1 - 0.16 * cap * np.clip(-np.sin(theta), 0, 1) ** 2
    # Now and then a second bubble runs into it: a lobe that grows out of an upper side and goes back, broad, so the
    # two never leave a cleft between them.
    lobe_angle = 0.7 * np.sin(phase) + 2.2
    lobe_size = 0.16 * np.clip(np.sin(phase * 3 + 0.4), 0, 1) ** 2
    turn = np.angle(np.exp(1j * (theta - lobe_angle)))
    radius += RADIUS * lobe_size * np.exp(-(turn / 0.8) ** 2)
    # Wider than tall, as a rising bubble flattens, more at some times than others, and briefly a little taller.
    stretch = 0.05 + 0.06 * np.sin(phase * 2 + 2.2)
    radius *= 1 + stretch * np.cos(2 * theta)
    d = (rho - radius) / RADIUS  # under 0 inside, in radii
    inside = np.clip(-d / 0.03, 0, 1)
    r = np.clip(rho / np.maximum(radius, 1e-6), 0, 1)
    # Light round the edge: brighter up and to the left and below, dimmer on the right.
    upper_left = np.clip(np.cos(theta - np.radians(135)), 0, 1)
    below = np.clip(-np.sin(theta), 0, 1)
    # Patches of brighter light along it, moving round as it wobbles.
    patches = 0.75 + 0.25 * np.sin(5 * theta + phase * 3) * np.sin(3 * theta - phase * 2 + 0.7)
    side = (0.5 + 0.45 * upper_left + 0.3 * below) * patches
    rim = np.where(d > 0, np.exp(-(d / 0.04) ** 2), np.exp(-(d / 0.13) ** 2)) * side
    # The inside: clear in the middle, glowing towards the edge.
    body = inside * (0.04 + 0.26 * r ** 5)
    # Lights: an arc inside the upper left, a short one lower right.
    lights = np.maximum(
        0.85 * arc(theta, d, np.radians(132) + 0.1 * np.sin(phase * 2), 0.6, 0.15, 0.06),
        0.45 * arc(theta, d, np.radians(-48), 0.35, 0.12, 0.045),
    ) * inside
    # Faint streaks of light inside, following its shape, coming and going.
    streaks = inside * 0.14 * (0.5 + 0.5 * np.sin(phase * 4 + 1.3)) * np.exp(-((r - 0.62) / 0.04) ** 2) * (
        0.5 + 0.5 * np.cos(3 * theta + phase))
    alpha = np.maximum.reduce([rim, body, lights, streaks])
    # Nothing reaches the frame's edge, so a neighbour never bleeds in.
    edge = np.clip((0.49 - np.maximum(np.abs(x), np.abs(y))) / 0.03, 0, 1)
    alpha = np.clip(alpha * edge, 0, 1)
    # Shrink, then soften a little, as the bubbles in the video are.
    small = alpha.reshape(FRAME, SUPER, FRAME, SUPER).mean(axis=(1, 3))
    return np.clip(blur(small, 0.9), 0, 1)


def white(alpha: np.ndarray) -> Image.Image:
    rgba = np.ones(alpha.shape + (4,))
    rgba[..., 3] = alpha
    return Image.fromarray(np.clip(rgba * 255 + 0.5, 0, 255).astype(np.uint8), "RGBA")


def flat(image: Image.Image, back: tuple[int, int, int]) -> Image.Image:
    return Image.alpha_composite(Image.new("RGBA", image.size, back + (255,)), image).convert("RGB")


def build() -> str:
    os.makedirs(OUT, exist_ok=True)
    sheet = np.zeros((FRAME * GRID, FRAME * GRID))
    frames = []
    for k in range(FRAMES):
        row, col = divmod(k, GRID)
        a = frame(k)
        frames.append(a)
        sheet[row * FRAME:(row + 1) * FRAME, col * FRAME:(col + 1) * FRAME] = a
    image = white(sheet)
    path = os.path.join(OUT, NAME + ".png")
    image.save(path)
    # The preview: the sheet over dark water and over grey, every fourth frame in a row, and one frame small.
    water, grey = (8, 66, 110), (128, 128, 128)
    width = 512 * 2 + 30
    preview = Image.new("RGB", (width, 512 + 10 + 64 + 10 + 64 + 20), (24, 24, 28))
    preview.paste(flat(image, water).resize((512, 512), Image.LANCZOS), (10, 10))
    preview.paste(flat(image, grey).resize((512, 512), Image.LANCZOS), (532, 10))
    picked = frames[::4]
    strip = Image.new("RGB", (64 * len(picked), 64), water)
    for k, a in enumerate(picked):
        strip.paste(flat(white(a), water).resize((64, 64), Image.LANCZOS), (64 * k, 0))
    strip = strip.resize((width - 20, int(64 * (width - 20) / (64 * len(picked)))), Image.LANCZOS)
    preview.paste(strip, (10, 532))
    one = flat(white(frames[0]), water)
    preview.paste(one.resize((48, 48), Image.LANCZOS), (10, 532 + strip.height + 10))
    preview.paste(one.resize((24, 24), Image.LANCZOS), (70, 532 + strip.height + 10))
    preview.save(os.path.join(OUT, NAME + "_preview.png"))
    print("wrote", path, "sha1", hashlib.sha1(open(path, "rb").read()).hexdigest())
    return path


def content_textures() -> str:
    sys.path.insert(0, HERE)
    from swimfx_textures import content_textures as find  # noqa: E402

    return find()


def local() -> str:
    """Copies it into Studio's own content folder under a name from its contents (Studio keeps a texture it has drawn
    until it restarts) and returns the address."""
    folder = os.path.join(content_textures(), LOCAL_DIR)
    os.makedirs(folder, exist_ok=True)
    source = os.path.join(OUT, NAME + ".png")
    digest = hashlib.sha1(open(source, "rb").read()).hexdigest()[:10]
    shutil.copyfile(source, os.path.join(folder, "%s_%s.png" % (NAME, digest)))
    return "rbxasset://textures/%s/%s_%s.png" % (LOCAL_DIR, NAME, digest)


def clean() -> None:
    folder = os.path.join(content_textures(), LOCAL_DIR)
    if os.path.isdir(folder):
        shutil.rmtree(folder)
        print("removed", folder)


def upload() -> None:
    sys.path.insert(0, HERE)
    from studio import Studio  # noqa: E402

    name = NAME + ".png"
    print("uploading", name, "sha1", hashlib.sha1(open(os.path.join(OUT, name), "rb").read()).hexdigest())
    with Studio(os.environ.get("SE_STUDIO_NAME", "Test1")) as studio:
        ids = studio.upload_images(OUT, [name])
    if not ids.get(name):
        raise SystemExit("upload failed: " + repr(ids))
    path = os.path.join(OUT, "ids.txt")
    lines = [line for line in open(path, encoding="utf-8").read().splitlines() if not line.startswith(name + " ")]
    lines.append("%s %s" % (name, str(ids[name]).replace("rbxassetid://", "")))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("uploaded:", ids)


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "clean":
        clean()
    elif command == "upload":
        upload()
    else:
        build()
        if command == "local":
            print(NAME, local())
