"""Paints the HUD's bubble buttons (wiki/systems/ui.md, Bubble buttons; the user, 2026-11-14, of Settings and the Guide,
Shop, Aquarium and Sell, cash and the Backpack: "should be modelled after bubbles in a pretty close shape, with a unique
looping flipbook for each"), in colour with alpha:

    art/ui/hud_bubbles.png          1024 x 1024: seven loops of FRAMES frames, one a button. Shop, Aquarium, Sell and the
                                    Backpack are round air bubbles (ROUND px), Settings, the Guide and cash capsules (PILL
                                    px, twice as wide as tall), which the HUD stretches in their straight middle to each
                                    pill's width (a 9-slice), so their round ends keep their shape. Each loop is its own:
                                    its outline wobbles by its own lobes, a glint runs round its rim, its window of light
                                    sways and the light focused in its bottom glows in its button's colour and pulses.
                                    Every motion goes round a whole number of times a loop, so it never jumps.
    art/ui/hud_bubbles_preview.png  the sheet flat over grey and over dark water, each loop's frames in a row, and each
                                    bubble at 48 px, as a reviewer sees it
    src/client/Hud/BubbleSheet.luau the frames' places in the sheet (generated; never edit it)
    art/ui/hud_bubbles_small.png    512 x 512: the same sheet at half its size, a quarter of its pixels in a device's
                                    memory (wiki/systems/ui.md, Small sheets; the user, 2026-11-21: "lemme turn on the
                                    smaller sheets on mobile as a setting"), made from the sheet above as it is on disk,
                                    every frame at half its place. Its places are BubbleSheet.luau's SMALL
    art/ui/hud_bubbles_small_preview.png  the small sheet flat over grey and over dark water at its full size and at
                                    half that, and each bubble as a phone draws it, sharp and then small

Each is an air bubble under water: a clear middle, never darker than its edge (AGENTS.md, Uploading to Roblox: a round
shape with a darker centre could be taken for a body), a bright rim lit from the top left, a dark line just inside it and
the words' own navy just outside it, a window of light inside its upper left in two panes and the light it focuses
glowing inside its bottom. Its lights are arcs, never dots. The colours are the water's and the button's own, never a
skin tone: a button's colour is only in the light at its bottom.

    python tools/hud_bubbles.py           paint it, and make the small sheet from it
    python tools/hud_bubbles.py local     also copy it into Studio's content folder, where the HUD finds it in Studio with
                                          Workspace's DevBubbleButtons set before play (nothing is uploaded)
    python tools/hud_bubbles.py upload    upload it as it is through the open Studio window (SE_STUDIO_NAME) and write its
                                          id into BubbleSheet.luau. Only with the developer's yes to that upload
                                          (AGENTS.md, Uploading to Roblox): what was shown is what goes up
    python tools/hud_bubbles.py small     only the small sheet and its preview, from the sheet as it is: nothing is
                                          painted again, so the sheet that was uploaded and its preview stay as they are
    python tools/hud_bubbles.py small local    also copy the small sheet into Studio's content folder, where the HUD
                                          finds it in Studio with Workspace's DevSmallSheets set before play
    python tools/hud_bubbles.py small upload   upload the small sheet as it is and write its id into BubbleSheet.luau's
                                          SMALL. Only with the developer's yes to that upload, after they've seen it flat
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
SHEET = os.path.join(ROOT, "art", "ui", "hud_bubbles.png")
PREVIEW = os.path.join(ROOT, "art", "ui", "hud_bubbles_preview.png")
LUAU = os.path.join(ROOT, "src", "client", "Hud", "BubbleSheet.luau")
SMALL_SHEET = os.path.join(ROOT, "art", "ui", "hud_bubbles_small.png")
SMALL_PREVIEW = os.path.join(ROOT, "art", "ui", "hud_bubbles_small_preview.png")
LOCAL_DIR = "SharkEvolution"
SIZE = 1024
FRAMES = 16
SUPER = 4  # drawn this many times finer, then shrunk
GUTTER = 2  # clear pixels round each frame in the sheet, so a neighbour never bleeds in
ROUND = (92, 92)
PILL = (120, 60)
# The bubble's surface sits this share of its radius inside its frame, room for its wobble and the navy line outside it.
MARGIN = 0.1

NAVY = np.array([10, 47, 92]) / 255  # the HUD's words' outline (Theme.C.stroke)
WATER = np.array([150, 215, 255]) / 255
RIM = np.array([228, 248, 255]) / 255
WHITE = np.ones(3)

# Each button's loop: its shape, the colour its bottom glows, how fast it plays, the lobes its outline wobbles by
# (lobes round the whole outline, share of the radius, whole times round a loop (minus: the other way), phase), the
# glints running round its rim (where on the outline it starts, a share of the way round; whole times round a loop;
# width), and the phases of its window's sway and its glow's pulse.
BUTTONS = [
    dict(key="shop", shape="round", tint=(255, 128, 18), fps=8,
         modes=[(0, 0.006, 1, 0.9), (2, 0.014, 1, 0.3), (3, 0.01, -1, 1.9), (5, 0.005, 2, 4.0)],
         glints=[(0.1, 1, 0.045)], sway=0.4, pulse=0.2),
    dict(key="aquarium", shape="round", tint=(40, 225, 215), fps=7,
         modes=[(0, 0.005, 1, 2.6), (2, 0.012, -1, 2.1), (4, 0.009, 2, 0.7), (3, 0.006, 1, 5.2)],
         glints=[(0.6, -1, 0.04), (0.1, -1, 0.03)], sway=2.2, pulse=1.7),
    dict(key="sell", shape="round", tint=(255, 205, 40), fps=9,
         modes=[(0, 0.004, 2, 0.1), (3, 0.013, 1, 1.1), (2, 0.01, 2, 3.3), (6, 0.004, -2, 0.4)],
         glints=[(0.35, 2, 0.035)], sway=4.1, pulse=3.0),
    dict(key="bag", shape="round", tint=(70, 215, 105), fps=7.5,
         modes=[(0, 0.006, 1, 4.7), (2, 0.015, -1, 4.4), (5, 0.007, 1, 2.2), (4, 0.005, -2, 1.0)],
         glints=[(0.8, 1, 0.05)], sway=5.5, pulse=4.4),
    dict(key="settings", shape="pill", tint=(150, 195, 245), fps=8.5,
         modes=[(0, 0.005, 1, 3.3), (4, 0.012, 1, 0.5), (7, 0.006, -2, 2.8), (3, 0.008, -1, 4.1)],
         glints=[(0.15, -1, 0.03)], sway=1.2, pulse=0.9),
    dict(key="guide", shape="pill", tint=(175, 125, 255), fps=7,
         modes=[(0, 0.004, 1, 1.0), (5, 0.011, -1, 1.4), (3, 0.009, 1, 3.9), (8, 0.004, 2, 0.2)],
         glints=[(0.55, 1, 0.03)], sway=3.4, pulse=5.1),
    dict(key="cash", shape="pill", tint=(90, 225, 125), fps=9.5,
         modes=[(0, 0.005, 2, 2.0), (4, 0.01, -1, 2.6), (6, 0.008, 2, 5.0), (2, 0.007, 1, 1.2)],
         glints=[(0.3, 1, 0.025), (0.8, 1, 0.025)], sway=0.1, pulse=2.4),
]


def places() -> dict[str, list[tuple[int, int]]]:
    """Each loop's frames' top left corners in the sheet: the round ones two rows of eight 96 px cells each in the
    sheet's top left, Settings and the Guide a column each of 124 x 64 cells down its right, and cash rows of them
    along its bottom."""
    out: dict[str, list[tuple[int, int]]] = {}
    rw, rh = ROUND[0] + 2 * GUTTER, ROUND[1] + 2 * GUTTER
    pw, ph = PILL[0] + 2 * GUTTER, PILL[1] + 2 * GUTTER
    rounds = [b["key"] for b in BUTTONS if b["shape"] == "round"]
    for i, key in enumerate(rounds):
        out[key] = [((k % 8) * rw + GUTTER, (2 * i + k // 8) * rh + GUTTER) for k in range(FRAMES)]
    left = 8 * rw
    out["settings"] = [(left + GUTTER, k * ph + GUTTER) for k in range(FRAMES)]
    out["guide"] = [(left + pw + GUTTER, k * ph + GUTTER) for k in range(FRAMES)]
    top = 8 * rh
    out["cash"] = [((k % 6) * pw + GUTTER, top + (k // 6) * ph + GUTTER) for k in range(FRAMES)]
    for key, spots in out.items():
        w, h = ROUND if key in rounds else PILL
        for x, y in spots:
            assert x + w + GUTTER <= SIZE and y + h + GUTTER <= SIZE, (key, x, y)
    return out


def band(d: np.ndarray, centre: float, width: float) -> np.ndarray:
    return np.exp(-(((d - centre) / width) ** 2))


def along(theta: np.ndarray, centre: float, span: float, sharp: int = 4) -> np.ndarray:
    """Strongest at angle `centre` (radians, 0 to the right, up positive), fading to nothing `span` either way; the
    higher `sharp`, the flatter its middle and the crisper its ends."""
    turn = np.angle(np.exp(1j * (theta - centre)))
    return np.exp(-((turn / span) ** sharp))


def smooth(a: float, b: float, v: np.ndarray) -> np.ndarray:
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def blur(a: np.ndarray, sigma: float) -> np.ndarray:
    radius = int(3 * sigma + 1)
    x = np.arange(-radius, radius + 1)
    kernel = np.exp(-((x / sigma) ** 2) / 2)
    kernel /= kernel.sum()
    padded = np.pad(a, ((radius, radius), (radius, radius)), mode="constant")
    rows = np.apply_along_axis(lambda r: np.convolve(r, kernel, mode="valid"), 1, padded)
    return np.apply_along_axis(lambda c: np.convolve(c, kernel, mode="valid"), 0, rows)


def frame(button: dict, k: int) -> np.ndarray:
    """Frame k of a button's loop: premultiplied colour and alpha, (h, w, 4), 0 to 1."""
    w, h = ROUND if button["shape"] == "round" else PILL
    t = k / FRAMES
    W, H = w * SUPER, h * SUPER
    yy, xx = np.mgrid[0:H, 0:W] + 0.5
    x = xx / SUPER - w / 2  # frame pixels from the middle
    y = h / 2 - yy / SUPER  # up positive
    r = h / 2  # the round one's radius, or the capsule's ends'
    length = w - h  # the capsule's straight part (none on a round one)
    nearest = np.clip(x, -length / 2, length / 2)
    dx, dy = x - nearest, y
    dist = np.hypot(dx, dy)
    theta = np.arctan2(dy, dx)  # the outline's outward direction here
    # how far round the outline, 0 to 1, anticlockwise from its right end: the same rule for a circle and a capsule
    quarter = np.pi / 2 * r
    perimeter = 2 * np.pi * r + 2 * length
    right, left = x > length / 2, x < -length / 2
    turn = np.mod(theta - np.pi / 2, 2 * np.pi)
    s = np.select(
        [right, left, y >= 0],
        [np.where(theta >= 0, theta * r, perimeter + theta * r), quarter + length + turn * r,
         quarter + (length / 2 - x)],
        3 * quarter + length + (x + length / 2),
    ) / perimeter
    # The outline wobbles: lobes running round it, each a whole number of times a loop.
    wobble = np.zeros_like(x)
    for lobes, amount, turns, phase in button["modes"]:
        wobble += amount * np.cos(2 * np.pi * (lobes * s - turns * t) + phase)
    d = (dist - r * (1 - MARGIN) - r * wobble) / r  # under 0 inside, in radii
    inside = smooth(0.0, -0.03, d)

    rgb = np.zeros(x.shape + (3,))
    alpha = np.zeros(x.shape)

    def over(colour, a):
        nonlocal rgb, alpha
        a = np.clip(a, 0, 1)
        col = np.asarray(colour, dtype=float)
        rgb = col * a[..., None] + rgb * (1 - a[..., None])
        alpha = a + alpha * (1 - a)

    tint = np.array(button["tint"]) / 255
    # how far along a capsule's straight part, 0 at its left end to 1 at its right (a round one is all 0.5)
    run = np.clip((x + length / 2) / max(length, 1e-6), 0, 1) if length > 0 else np.full_like(x, 0.5)

    # the words' own navy just outside the surface, about as wide on the screen as their outline, so it reads over
    # bright sand and the sky (at 0.55 and half as wide, a bubble all but vanished on the sand in Studio)
    over(NAVY, 0.85 * band(d, 0.036, 0.03))
    # the water in it, clear in the middle, denser towards its edge
    over(WATER, inside * (0.07 + 0.26 * smooth(-0.5, -0.02, d)))
    # the dark line just inside the rim, where the bubble bends the deep water into view
    over(NAVY, 0.15 * inside * band(d, -0.08, 0.028))
    # the light it focuses, glowing inside its bottom in its button's colour, pulsing
    pulse = 0.6 + 0.14 * np.sin(2 * np.pi * t + button["pulse"])
    focus = along(theta, -np.pi / 2 + 0.25, 0.95) * band(d, -0.16, 0.08) * inside
    if length > 0:
        focus *= 0.55 + 0.45 * run  # brighter towards the far end of a capsule, across from its window
    over(WHITE * 0.3 + tint * 0.7, pulse * focus)
    # a faint arc inside its lower left, the far side of the bubble catching the light
    over(WHITE, 0.14 * inside * band(d, -0.3, 0.035) * along(theta, np.radians(205), 0.5))
    # the rim, bright, lit from the top left and again a little at the bottom right
    side = 0.5 + 0.42 * np.clip(np.cos(theta - np.radians(122)), 0, 1) + 0.22 * np.clip(np.cos(theta + np.radians(55)),
                                                                                         0, 1)
    rim = np.where(d < 0, band(d, -0.02, 0.04), band(d, -0.02, 0.016))
    over(RIM, 0.95 * side * rim)
    # glints running round the rim, a little inside it, so they show against its own light
    for start, turns, width in button["glints"]:
        gap = np.angle(np.exp(2j * np.pi * (s - start - turns * t))) / (2 * np.pi)
        over(WHITE, 0.95 * np.exp(-((gap / (1.3 * width)) ** 2)) * band(d, -0.04, 0.04))
    # the window of light in its upper left, two panes with crisp ends, swaying a little
    sway = np.radians(6) * np.sin(2 * np.pi * t + button["sway"])
    if length > 0:
        fade = np.clip(1.05 - 0.85 * run, 0.25, 1)  # along the top, fading towards the far end
        big = along(theta, np.radians(103) + sway, np.radians(26), 6) * fade
        small = along(theta, np.radians(152) + sway, np.radians(9), 6)
    else:
        big = along(theta, np.radians(110) + sway, np.radians(23), 6)
        small = along(theta, np.radians(150) + sway, np.radians(8), 6)
    over(WHITE, 0.96 * inside * band(d, -0.14, 0.048) * big)
    over(WHITE, 0.88 * inside * band(d, -0.14, 0.04) * small)

    # nothing reaches the frame's edge
    edge = np.clip(np.minimum(w / 2 - np.abs(x), h / 2 - np.abs(y)) / 0.6, 0, 1)
    rgb *= edge[..., None]
    alpha *= edge
    # shrink, then soften by half a pixel
    out = np.concatenate([rgb, alpha[..., None]], axis=2)
    small_out = out.reshape(h, SUPER, w, SUPER, 4).mean(axis=(1, 3))
    for c in range(4):
        small_out[..., c] = blur(small_out[..., c], 0.45)
    return np.clip(small_out, 0, 1)


def to_image(premultiplied: np.ndarray) -> Image.Image:
    a = premultiplied[..., 3:4]
    rgb = np.where(a > 1e-6, premultiplied[..., :3] / np.maximum(a, 1e-6), 0)
    rgba = np.concatenate([np.clip(rgb, 0, 1), a], axis=2)
    return Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), "RGBA")


def flat(image: Image.Image, back: tuple[int, int, int]) -> Image.Image:
    return Image.alpha_composite(Image.new("RGBA", image.size, back + (255,)), image).convert("RGB")


# The half-size sheets (wiki/systems/ui.md, Small sheets; the user, 2026-11-21: "lemme turn on the smaller sheets on
# mobile as a setting"). Roblox doesn't stream a HUD's images, so a device holds each sheet whole: at half its size a
# sheet is a quarter of the pixels. A small sheet is made from its big one as it is on disk (the file that was uploaded,
# never a fresh paint): each frame shrunk on its own, so no neighbour bleeds into it, on premultiplied colour, with
# Lanczos, and put at half its place. Lanczos was set against a 2 x 2 box, each drawn as a phone draws it (magnified to
# two and three device pixels a point): it keeps a bubble's thin rim and an icon's outline a little crisper and darker,
# and came nearer the sharp frame in every one of 42 comparisons (seven frames and icons, three grounds, two scales), by
# 1 to 24% (tools/shots/hud_small/filters.png, 2026-11-21). Either way a small frame is plainly softer than its sharp
# one at a phone's size. The glass's sheet (hud_bubble_panels.py) and the icons' (hud_atlas.py) are made with what's
# here.


def premultiplied(image: Image.Image) -> np.ndarray:
    """An image as (h, w, 4) floats, 0 to 1, its colour times its alpha."""
    a = np.asarray(image.convert("RGBA"), dtype=np.float64) / 255
    a[..., :3] *= a[..., 3:4]
    return a


def resized(a: np.ndarray, size: tuple[int, int], how: int,
            box: tuple[float, float, float, float] | None = None) -> np.ndarray:
    """A premultiplied picture resampled to `size` (w, h), each channel on its own. `box` is the part of it to take
    (left, top, right, bottom), which needn't lie on whole pixels."""
    planes = []
    for c in range(4):
        plane = Image.fromarray(np.ascontiguousarray(a[..., c], dtype=np.float32))
        planes.append(np.asarray(plane.resize(size, how, box=box), dtype=np.float64))
    out = np.stack(planes, axis=2)
    # Lanczos overshoots beside a hard edge: no alpha outside 0 to 1, and no colour its alpha couldn't hold
    out[..., 3] = np.clip(out[..., 3], 0, 1)
    out[..., :3] = np.clip(out[..., :3], 0, out[..., 3:4])
    return out


def half_sheet(image: Image.Image, frames: list[tuple[int, int, int, int]]) -> Image.Image:
    """`image` at half its size: each of `frames` (x, y, w, h, every one even, so each lands on whole pixels) shrunk on
    its own and put at half its place. What lies between the frames stays clear."""
    assert image.width % 2 == 0 and image.height % 2 == 0, image.size
    whole = premultiplied(image)
    out = np.zeros((image.height // 2, image.width // 2, 4))
    for x, y, w, h in frames:
        assert x % 2 == 0 and y % 2 == 0 and w % 2 == 0 and h % 2 == 0, (x, y, w, h)
        out[y // 2:(y + h) // 2, x // 2:(x + w) // 2] = resized(whole[y:y + h, x:x + w], (w // 2, h // 2), Image.LANCZOS)
    return to_image(out)


def sha1(path: str) -> str:
    return hashlib.sha1(open(path, "rb").read()).hexdigest()


def held(path: str, field: str) -> tuple[str, str]:
    """What a generated module holds for `field` ("ASSET" or "LOCAL"): the sheet's own, and its small sheet's (the one
    in its SMALL table); "" for one it doesn't have. A rebuild reads both uploaded ids here and keeps them."""
    found: list[str | None] = [None, None]
    inside = 0
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            text = line.strip()
            if text.startswith("SMALL = {"):
                inside = 1
            elif text.startswith(field + ' = "') and found[inside] is None:
                found[inside] = text.split('"')[1]
    return found[0] or "", found[1] or ""


def write_asset(path: str, asset: str, small: bool = False) -> None:
    """Writes an uploaded sheet's id into its generated module: the sheet's own ASSET, or (`small`) its SMALL table's."""
    text = open(path, encoding="utf-8").read()
    head, mark, tail = text.partition("\tSMALL = {")
    if small and not mark:
        raise SystemExit("%s has no SMALL table: build the small sheet first" % os.path.basename(path))
    part = tail if small else head
    was = part.split('ASSET = "', 1)[1].split('"', 1)[0]
    part = part.replace('ASSET = "%s"' % was, 'ASSET = "%s"' % asset, 1)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(head + mark + part if small else part + mark + tail)


def drawn(image: Image.Image, size: tuple[int, int], back: tuple[int, int, int]) -> Image.Image:
    """A frame as a phone draws it at `size` device pixels, over `back`: magnified as a GPU does it, bilinearly."""
    a = resized(premultiplied(image), size, Image.BILINEAR)
    ground = np.array(back, dtype=np.float64) / 255
    rgb = a[..., :3] + ground * (1 - a[..., 3:4])
    return Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8))


def small_preview(path: str, half: Image.Image,
                  shown: list[tuple[Image.Image, Image.Image, tuple[float, float]]]) -> None:
    """A small sheet's preview, for looking at before any upload: the sheet flat over grey and over dark water at its
    full size, at half that over grey, dark water and white, and each of `shown` (its sharp frame, its small one, and
    how many points across and down a phone draws it) as a phone draws it at three and at two device pixels a point,
    the sharp one and then the small one."""
    from PIL import ImageDraw

    water, grey, white = (8, 66, 110), (128, 128, 128), (250, 250, 250)
    dark, ink, pad = (24, 24, 28), (235, 235, 235), 10
    w, h = half.size
    width = 2 * w + 3 * pad
    rows: list[Image.Image] = []

    def row(caption: str, pictures: list[Image.Image]) -> None:
        # the pictures left to right, onto a new line where the next wouldn't fit
        lines: list[list[Image.Image]] = [[]]
        x = pad
        for p in pictures:
            if lines[-1] and x + p.width + pad > width:
                lines.append([])
                x = pad
            lines[-1].append(p)
            x += p.width + pad
        tall = sum(max(p.height for p in line) + pad for line in lines)
        strip = Image.new("RGB", (width, 18 + tall), dark)
        ImageDraw.Draw(strip).text((pad, 3), caption, fill=ink)
        y = 18
        for line in lines:
            x = pad
            for p in line:
                strip.paste(p, (x, y))
                x += p.width + pad
            y += max(p.height for p in line) + pad
        rows.append(strip)

    row("the small sheet flat, at its full size (%d x %d), over grey and over dark water" % (w, h),
        [flat(half, grey), flat(half, water)])
    less = half.resize((w // 2, h // 2), Image.LANCZOS)
    row("and at half that, over grey, dark water and white", [flat(less, grey), flat(less, water), flat(less, white)])
    for scale in (3, 2):
        tiles = []
        for sharp, small, points in shown:
            size = (round(points[0] * scale), round(points[1] * scale))
            pair = Image.new("RGB", (2 * size[0] + 4, size[1]), dark)
            pair.paste(drawn(sharp, size, water), (0, 0))
            pair.paste(drawn(small, size, water), (size[0] + 4, 0))
            tiles.append(pair)
        row("as a phone draws them at %d device pixels a point, magnified as a GPU does it: each sharp, then small"
            % scale, tiles)
    out = Image.new("RGB", (width, pad + sum(r.height for r in rows)), dark)
    y = pad
    for r in rows:
        out.paste(r, (0, y))
        y += r.height
    out.save(path)


def frames_of(spots: dict[str, list[tuple[int, int]]]) -> list[tuple[int, int, int, int]]:
    """Every frame's box in the sheet: x, y, w, h."""
    out = []
    for b in BUTTONS:
        w, h = ROUND if b["shape"] == "round" else PILL
        out += [(x, y, w, h) for x, y in spots[b["key"]]]
    return out


def build() -> str:
    spots = places()
    sheet = np.zeros((SIZE, SIZE, 4))
    loops: dict[str, list[np.ndarray]] = {}
    for b in BUTTONS:
        loops[b["key"]] = []
        for k in range(FRAMES):
            f = frame(b, k)
            loops[b["key"]].append(f)
            x, y = spots[b["key"]][k]
            sheet[y:y + f.shape[0], x:x + f.shape[1]] = f
    image = to_image(sheet)
    os.makedirs(os.path.dirname(SHEET), exist_ok=True)
    image.save(SHEET, optimize=True)
    digest = sha1(SHEET)
    # the small sheet follows a repainted one, and the frames' places for both are written with it
    small(image)
    preview(image, loops)
    print("wrote", SHEET, "(%d KiB) sha1 %s" % (os.path.getsize(SHEET) // 1024, digest))
    return SHEET


def small(image: Image.Image | None = None) -> str:
    """The small sheet and its preview from the big sheet as it is on disk (or `image`, just painted), and both
    sheets' frames' places in BubbleSheet.luau. Nothing is painted here, and the big sheet isn't written."""
    spots = places()
    if image is None:
        image = Image.open(SHEET).convert("RGBA")
    assert image.size == (SIZE, SIZE), image.size
    half = half_sheet(image, frames_of(spots))
    half.save(SMALL_SHEET, optimize=True)
    write_luau(spots, sha1(SHEET)[:10], sha1(SMALL_SHEET)[:10])
    shown = []
    for b in BUTTONS:
        w, h = ROUND if b["shape"] == "round" else PILL
        x, y = spots[b["key"]][0]
        # a round button about 56 points across on a phone, a pill in the top row 44 tall
        shown.append((image.crop((x, y, x + w, y + h)), half.crop((x // 2, y // 2, (x + w) // 2, (y + h) // 2)),
                      (56, 56) if b["shape"] == "round" else (88, 44)))
    small_preview(SMALL_PREVIEW, half, shown)
    print("wrote", SMALL_SHEET, "(%d KiB) sha1 %s" % (os.path.getsize(SMALL_SHEET) // 1024, sha1(SMALL_SHEET)))
    return SMALL_SHEET


def loops_luau(spots: dict[str, list[tuple[int, int]]], div: int, tabs: str) -> list[str]:
    """A set's LOOPS table, indented by `tabs`: the big sheet's (`div` 1) or the small one's (2), every place and size
    divided by it. All of them are even, so the small sheet's land on whole pixels; a pill's slice is worked out from
    its own frame, a middle row 2 of its own pixels tall, which is the big one's (29 to 31) halved and rounded outward."""
    lines = [tabs + "LOOPS = {"]
    for b in BUTTONS:
        w, h = ROUND if b["shape"] == "round" else PILL
        assert w % div == 0 and h % div == 0 and all(x % div == 0 and y % div == 0 for x, y in spots[b["key"]])
        w, h = w // div, h // div
        lines.append(tabs + "\t%s = {" % b["key"])
        lines.append(tabs + "\t\tround = %s," % ("true" if b["shape"] == "round" else "false"))
        lines.append(tabs + "\t\tsize = Vector2.new(%d, %d)," % (w, h))
        lines.append(tabs + "\t\tfps = %s," % b["fps"])
        if b["shape"] != "round":
            # the ends as corners, above and below a middle row 2 px tall: with no corners (a slice the frame's whole
            # height) Roblox doesn't squash a frame into a shorter pill, it cuts it off (Studio, 2026-11-14)
            lines.append(tabs + "\t\tslice = Rect.new(%d, %d, %d, %d)," % (h // 2, h // 2 - 1, w - h // 2, h // 2 + 1))
        # one a line, as StyLua writes them
        lines.append(tabs + "\t\tframes = {")
        lines += [tabs + "\t\t\tVector2.new(%d, %d)," % (x // div, y // div) for x, y in spots[b["key"]]]
        lines.append(tabs + "\t\t},")
        lines.append(tabs + "\t},")
    lines.append(tabs + "} :: { [string]: Loop },")
    return lines


def write_luau(spots: dict[str, list[tuple[int, int]]], digest: str, small_digest: str) -> None:
    asset, small_asset = held(LUAU, "ASSET")
    lines = [
        "--!strict",
        "-- Generated by tools/hud_bubbles.py: never edit by hand. The HUD's bubble buttons (art/ui/hud_bubbles.png),",
        "-- each a loop of %d frames: `size` is a frame's size in the sheet, `frames` their top left corners, `fps` how" % FRAMES,
        "-- fast it plays; a pill's `slice` is the straight middle stretched to its width. ASSET is the sheet's uploaded",
        "-- id, empty until the developer says yes to the upload (the buttons stay as they were until then).",
        "-- SMALL is the same loops in the sheet at half its size (art/ui/hud_bubbles_small.png: ui.md, Small sheets),",
        "-- every size and corner half the big one's; a pill's slice, whose middle row would be half pixels, is rounded",
        "-- outward to whole ones. Its ASSET is empty until that sheet goes up, at the developer's yes to it.",
        "",
        "export type Loop = { round: boolean, size: Vector2, fps: number, frames: { Vector2 }, slice: Rect? }",
        "",
        "return {",
        '\tASSET = "%s",' % asset,
        '\tLOCAL = "rbxasset://textures/%s/hud_bubbles_%s.png",' % (LOCAL_DIR, digest),
        "\tMARGIN = %s," % MARGIN,
    ]
    lines += loops_luau(spots, 1, "\t")
    lines += [
        "\tSMALL = {",
        '\t\tASSET = "%s",' % small_asset,
        '\t\tLOCAL = "rbxasset://textures/%s/hud_bubbles_small_%s.png",' % (LOCAL_DIR, small_digest),
    ]
    lines += loops_luau(spots, 2, "\t\t")
    lines += ["\t},", "}", ""]
    with open(LUAU, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))


def preview(image: Image.Image, loops: dict[str, list[np.ndarray]]) -> None:
    water, grey = (8, 66, 110), (128, 128, 128)
    rows = []
    for b in BUTTONS:
        frames = [flat(to_image(f), water) for f in loops[b["key"]]]
        w, h = frames[0].size
        scale = 72 / h
        cells = [f.resize((int(w * scale), 72), Image.LANCZOS) for f in frames]
        strip = Image.new("RGB", (sum(c.width for c in cells) + 4 * len(cells), 76), (24, 24, 28))
        x = 0
        for c in cells:
            strip.paste(c, (x, 2))
            x += c.width + 4
        rows.append(strip)
    width = 512 * 2 + 30
    height = 10 + 512 + 10 + sum(min(r.height, int(r.height * (width - 20) / r.width)) + 6 for r in rows) + 70
    out = Image.new("RGB", (width, height), (24, 24, 28))
    out.paste(flat(image, grey).resize((512, 512), Image.LANCZOS), (10, 10))
    out.paste(flat(image, water).resize((512, 512), Image.LANCZOS), (532, 10))
    y = 532
    for r in rows:
        if r.width > width - 20:
            r = r.resize((width - 20, int(r.height * (width - 20) / r.width)), Image.LANCZOS)
        out.paste(r, (10, y))
        y += r.height + 6
    x = 10
    for b in BUTTONS:
        f = flat(to_image(loops[b["key"]][0]), water)
        w, h = f.size
        small = f.resize((int(w * 48 / h), 48), Image.LANCZOS)
        out.paste(small, (x, y + 8))
        x += small.width + 10
    out.save(PREVIEW)


def content_textures() -> str:
    sys.path.insert(0, HERE)
    from hud_atlas import content_textures as find  # noqa: E402

    return find()


def copy_local(sheet: str, luau: str, small: bool = False) -> str:
    """Copies a sheet (or, `small`, its small one) into Studio's content folder under the name its module's LOCAL gives
    it, in place of older copies of that sheet, and says where it went. Nothing is uploaded."""
    folder = os.path.join(content_textures(), LOCAL_DIR)
    os.makedirs(folder, exist_ok=True)
    name = held(luau, "LOCAL")[1 if small else 0].rsplit("/", 1)[1]
    stem = name.rsplit("_", 1)[0] + "_"  # what comes before its digest: "hud_bubbles_", or "hud_bubbles_small_"
    for old in os.listdir(folder):
        # (a small sheet's name starts with its big one's: neither takes the other's copy out)
        if old.startswith(stem) and (small or not old.startswith(stem + "small_")):
            os.remove(os.path.join(folder, old))
    target = os.path.join(folder, name)
    shutil.copyfile(sheet, target)
    return target


def local(small: bool = False) -> str:
    return copy_local(SMALL_SHEET if small else SHEET, LUAU, small)


def upload(small: bool = False) -> None:
    sys.path.insert(0, HERE)
    from studio import Studio  # noqa: E402

    sheet = SMALL_SHEET if small else SHEET
    print("uploading", sheet, "sha1", sha1(sheet))
    with Studio() as studio:
        ids = studio.upload_images(os.path.dirname(sheet), [os.path.basename(sheet)])
    asset = ids.get(os.path.basename(sheet), "")
    if not asset:
        raise SystemExit("upload failed: " + repr(ids))
    write_asset(LUAU, asset, small)
    print("uploaded:", asset)


def command_line(argv: list[str]) -> tuple[bool, str]:
    """`small` first, if it's there, and then what to do with the sheet: "", "local" or "upload"."""
    args = argv[1:]
    half = bool(args) and args[0] == "small"
    rest = args[1:] if half else args
    return half, rest[0] if rest else ""


# What to do in Studio after `small local`, as each tool says it.
SMALL_LOCAL_NOTE = ("in Studio, with each small sheet copied (hud_bubbles.py, hud_bubble_panels.py and hud_atlas.py "
                    "outlined, each with `small local`), set Workspace's DevSmallSheets before play")


if __name__ == "__main__":
    half, command = command_line(sys.argv)
    if command == "upload":
        # what goes up is the sheet as it is, never a fresh build: what the developer was shown
        upload(half)
    else:
        if half:
            small()
        else:
            build()
        if command == "local":
            print("copied to", local(half))
            if half:
                print(SMALL_LOCAL_NOTE)
