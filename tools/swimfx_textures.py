"""Paints two textures for the swim effects (wiki/systems/swim-effects.md), white with alpha so the effects colour them:

    art/fx/swim_bubbles.png    512 x 512, four wobbling bubbles in a 2 x 2 sheet: an uneven bright rim, a faint
                               middle and two arcs of light each. Played as a flipbook, a large bubble changes shape as it
                               rises
    art/fx/swim_streaks.png    256 x 512, a ribbon of fine streaks of many widths and strengths over a faint glow,
                               its length down the image as a Trail wants it
    art/fx/preview.png         both, flat, over dark water and over grey

    python tools/swimfx_textures.py            paint them
    python tools/swimfx_textures.py local      also copy them into the running Studio's content folder and print the
                                               addresses SwimFxConfig takes to try them there (nothing is uploaded)
    python tools/swimfx_textures.py clean      take those copies out again
    python tools/swimfx_textures.py upload     upload both as they are through the open Studio window (SE_STUDIO_NAME)
                                               and write their ids into art/fx/ids.txt. Only with the developer's yes
                                               to that upload (AGENTS.md, Uploading to Roblox): what was shown is what
                                               goes up

Both were uploaded on 2026-11-12, at the developer's "upload all as much at once", as painted that day (art/fx/ids.txt
has their ids, which SwimFxConfig names). Painting either again makes a new image, and uploading that needs the
developer's yes to that upload.
"""
from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "art", "fx")
LOCAL_DIR = "se_swim_fx"
FRAME = 256


def bubble(seed: int) -> np.ndarray:
    """One bubble's alpha, FRAME x FRAME: a wobbly outline, brighter on one side, a faint middle and two glints."""
    rng = np.random.default_rng(seed)
    y, x = (np.mgrid[0:FRAME, 0:FRAME] + 0.5) / FRAME - 0.5
    rho = np.hypot(x, y)
    theta = np.arctan2(y, x)
    radius = np.full_like(rho, 0.34)
    for n, amount in ((2, 0.1), (3, 0.065), (4, 0.04), (5, 0.025)):
        radius += 0.34 * amount * np.sin(n * theta + rng.uniform(0, 2 * np.pi))
    d = rho - radius  # under 0 inside
    # The rim: sharp outside, soft inside, and uneven round the bubble.
    rim = np.where(d > 0, np.exp(-(d / 0.011) ** 2), np.exp(-(d / 0.034) ** 2))
    uneven = 0.68 + 0.32 * np.sin(theta + rng.uniform(0, 2 * np.pi)) * np.sin(2 * theta + rng.uniform(0, 2 * np.pi))
    rim *= np.clip(uneven + 0.25, 0.45, 1)
    inside = np.clip(-d / 0.02, 0, 1)
    middle = inside * (0.07 + 0.2 * np.exp(d / 0.08))
    # Glints: two short arcs of light lying along the rim, inside it, as on a soap bubble: a long one up and to the
    # left and a short one opposite. Arcs, not dots: flat, a pale blob with a spot in it could be taken for a body.
    glints = np.zeros_like(rho)
    for angle, span, inset, width, strength in ((rng.uniform(2.1, 2.6), 0.42, 0.055, 0.014, 0.95),
                                                (rng.uniform(-1.1, -0.6), 0.2, 0.05, 0.01, 0.6)):
        turn = np.angle(np.exp(1j * (-theta - angle)))
        glints = np.maximum(glints, strength * np.exp(-(turn / span) ** 4) * np.exp(-((d + inset) / width) ** 2))
    alpha = np.maximum(np.maximum(rim, middle), glints * inside)
    # Nothing reaches the frame's edge, so a neighbour never bleeds in.
    edge = np.clip((0.49 - np.maximum(np.abs(x), np.abs(y))) / 0.03, 0, 1)
    return np.clip(alpha * edge, 0, 1)


def streaks() -> np.ndarray:
    """The ribbon's alpha, 512 down by 256 across: fine lines of many widths and strengths that waver a little and
    come and go along their length, over a faint glow, fading out towards both edges."""
    rng = np.random.default_rng(73)
    height, width = 512, 256
    y, x = np.mgrid[0:height, 0:width].astype(np.float64)
    alpha = np.zeros((height, width))
    for _ in range(26):
        centre = rng.uniform(0.07, 0.93) * width
        sigma = rng.uniform(0.7, 2.4)
        strength = rng.uniform(0.3, 1.0)
        waver = rng.uniform(0.5, 3.0) * np.sin(2 * np.pi * y / rng.uniform(260, 700) + rng.uniform(0, 6.28))
        along = 0.55 + 0.45 * np.sin(2 * np.pi * y / rng.uniform(150, 520) + rng.uniform(0, 6.28))
        alpha = np.maximum(alpha, strength * along * np.exp(-((x - centre - waver) / sigma) ** 2))
    across = np.sin(np.pi * (x + 0.5) / width)
    alpha = np.maximum(alpha, 0.1 * across ** 0.7)
    return np.clip(alpha * np.clip(across * 6, 0, 1), 0, 1)


def white(alpha: np.ndarray) -> Image.Image:
    rgba = np.ones(alpha.shape + (4,))
    rgba[..., 3] = alpha
    return Image.fromarray(np.clip(rgba * 255 + 0.5, 0, 255).astype(np.uint8), "RGBA")


def build() -> None:
    os.makedirs(OUT, exist_ok=True)
    sheet = np.zeros((FRAME * 2, FRAME * 2))
    for index, seed in enumerate((11, 23, 37, 51)):
        row, col = divmod(index, 2)
        sheet[row * FRAME:(row + 1) * FRAME, col * FRAME:(col + 1) * FRAME] = bubble(seed)
    bubbles = white(sheet)
    bubbles.save(os.path.join(OUT, "swim_bubbles.png"))
    ribbon = white(streaks())
    ribbon.save(os.path.join(OUT, "swim_streaks.png"))
    # Flat, as a reviewer sees them: over dark water and over grey, at full size, and the bubbles small.
    preview = Image.new("RGB", (512 * 2 + 256 * 2 + 50, 512 + 20), (24, 24, 28))
    at = 10
    for back in ((8, 66, 110), (128, 128, 128)):
        for image in (bubbles, ribbon):
            flat = Image.alpha_composite(Image.new("RGBA", image.size, back + (255,)), image).convert("RGB")
            preview.paste(flat, (at, 10))
            at += image.width + 10
            if image is bubbles and back[0] == 8:
                small = flat.resize((128, 128), Image.LANCZOS)
                preview.paste(small, (at - image.width - 10 + 6, 10 + 6))
    preview.save(os.path.join(OUT, "preview.png"))
    print("wrote", OUT)


def content_textures() -> str:
    path = subprocess.run(
        ["powershell", "-NoProfile", "-Command", "(Get-Process RobloxStudioBeta | Select-Object -First 1).Path"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    if not path:
        raise SystemExit("Studio isn't running")
    return os.path.join(os.path.dirname(path), "content", "textures")


def local() -> dict[str, str]:
    """Copies both into Studio's own content folder under names from their contents (Studio keeps a texture it has
    drawn until it restarts) and returns the addresses."""
    folder = os.path.join(content_textures(), LOCAL_DIR)
    os.makedirs(folder, exist_ok=True)
    out = {}
    for name in ("swim_bubbles", "swim_streaks"):
        source = os.path.join(OUT, name + ".png")
        digest = hashlib.sha1(open(source, "rb").read()).hexdigest()[:10]
        shutil.copyfile(source, os.path.join(folder, "%s_%s.png" % (name, digest)))
        out[name] = "rbxasset://textures/%s/%s_%s.png" % (LOCAL_DIR, name, digest)
    return out


def clean() -> None:
    folder = os.path.join(content_textures(), LOCAL_DIR)
    if os.path.isdir(folder):
        shutil.rmtree(folder)
        print("removed", folder)


def upload() -> None:
    sys.path.insert(0, HERE)
    from studio import Studio  # noqa: E402

    names = ["swim_bubbles.png", "swim_streaks.png"]
    for name in names:
        print("uploading", name, "sha1", hashlib.sha1(open(os.path.join(OUT, name), "rb").read()).hexdigest())
    with Studio(os.environ.get("SE_STUDIO_NAME", "Test1")) as studio:
        ids = studio.upload_images(OUT, names)
    if any(not ids.get(name) for name in names):
        raise SystemExit("upload failed: " + repr(ids))
    with open(os.path.join(OUT, "ids.txt"), "w", encoding="utf-8") as f:
        for name in names:
            f.write("%s %s\n" % (name, str(ids[name]).replace("rbxassetid://", "")))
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
            for name, address in local().items():
                print(name, address)
