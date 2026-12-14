"""Paints the HUD's glass bubbles (wiki/systems/ui.md, Bubble glass): the item slots, the player board, the quest list,
and cards and the confirm, each a loop of its own that warps as a bubble does (the user, 2026-11-14, of the glass made
from the buttons' loops: "for the new bubbles I dont see them warping like a bubble as much. Maybe a new sheet is needed
for each of them after all?"). Those were the buttons' capsules 9-sliced, whose long edges were a 2 px strip of the
frame stretched, so they couldn't move. Here:

    art/ui/hud_bubble_panels.png          1024 x 1024. A slot is a rounded square drawn whole (SQUARE px), stretched
                                          only to a slot's own square, so its whole outline warps by its lobes as a
                                          round button's does. A panel's frame (PANEL px) is a rounded rectangle for a
                                          9-slice whose corners are its round corners and whose sides are its straight
                                          sides: each side bows in and out by itself and a ripple runs along it, so
                                          stretched along a long panel the bow stretches with it and the side still
                                          breathes. Each kind's colours are its own, painted in.
    art/ui/hud_bubble_panels_preview.png  the sheet flat over grey and over dark water, each loop's frames in a row, a
                                          panel's frames 9-sliced to a big panel's size, and each at 48 px
    src/client/Hud/BubblePanels.luau      the frames' places, slices and rest outlines (generated; never edit it)
    art/ui/hud_bubble_panels_small.png    512 x 512: the same sheet at half its size, a quarter of its pixels in a
                                          device's memory (wiki/systems/ui.md, Small sheets), made from the sheet above
                                          as it is on disk, every frame at half its place. Its places are
                                          BubblePanels.luau's SMALL
    art/ui/hud_bubble_panels_small_preview.png  the small sheet flat over grey and over dark water at its full size
                                          and at half that, and each kind as a phone draws it, sharp and then small

As the buttons' sheet (tools/hud_bubbles.py): a clear middle never darker than its edge, its lights arcs and bands, never
dots, the words' own navy outside its rim, and its kind's colour only in its light, never a skin tone.

    python tools/hud_bubble_panels.py           paint it, and make the small sheet from it
    python tools/hud_bubble_panels.py local     also copy it into Studio's content folder: the HUD draws it in Studio
                                                with Workspace's DevBubblePanels set before play (nothing is uploaded)
    python tools/hud_bubble_panels.py upload    upload it as it is through the open Studio window (SE_STUDIO_NAME) and
                                                write its id into BubblePanels.luau. Only with the developer's yes to
                                                that upload (AGENTS.md, Uploading to Roblox)
    python tools/hud_bubble_panels.py small     only the small sheet and its preview, from the sheet as it is: nothing
                                                is painted again, so the uploaded sheet and its preview stay as they are
    python tools/hud_bubble_panels.py small local    also copy the small sheet into Studio's content folder: the HUD
                                                draws it in Studio with Workspace's DevSmallSheets set before play
    python tools/hud_bubble_panels.py small upload   upload the small sheet as it is and write its id into
                                                BubblePanels.luau's SMALL. Only with the developer's yes to that upload
"""
from __future__ import annotations

import hashlib
import os
import shutil
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from hud_bubbles import (  # noqa: E402
    LOCAL_DIR, NAVY, RIM, SMALL_LOCAL_NOTE, WATER, WHITE, along, band, blur, command_line, content_textures, copy_local,
    flat, half_sheet, held, sha1, small_preview, smooth, to_image, write_asset,
)

ROOT = os.path.dirname(HERE)
SHEET = os.path.join(ROOT, "art", "ui", "hud_bubble_panels.png")
PREVIEW = os.path.join(ROOT, "art", "ui", "hud_bubble_panels_preview.png")
LUAU = os.path.join(ROOT, "src", "client", "Hud", "BubblePanels.luau")
SMALL_SHEET = os.path.join(ROOT, "art", "ui", "hud_bubble_panels_small.png")
SMALL_PREVIEW = os.path.join(ROOT, "art", "ui", "hud_bubble_panels_small_preview.png")
SIZE = 1024
FRAMES = 16
SUPER = 4
GUTTER = 2
SQUARE = (92, 92)
PANEL = (120, 120)
# The outline at rest, in frame px: MARGIN in from the frame's edge (room for its warping and the navy line outside
# it), its corners RADIUS round.
SQUARE_MARGIN, SQUARE_RADIUS = 8, 24
PANEL_MARGIN, PANEL_RADIUS = 12, 22

# Each kind's loop. A square's `modes` are lobes round its outline (lobes, px, whole times round a loop (minus: the
# other way), phase); a panel's `bows` are its sides' (top, right, bottom, left) bow in px, whole times in and out a
# loop and phase, and `ripple` a wave along each side (px, waves along it, whole times along it a loop). `glints` run
# round its rim (start, whole times round a loop, width); `sway` and `pulse` are its window's and glow's phases.
KINDS = [
    dict(key="slot", shape="square", tint=(60, 205, 255), fps=8,
         modes=[(2, 2.0, 1, 0.4), (3, 1.3, -1, 2.0), (4, 0.8, 2, 4.4), (5, 0.45, -2, 1.1), (0, 0.6, 1, 2.9)],
         glints=[(0.12, 1, 0.05)], sway=0.6, pulse=1.3),
    dict(key="board", shape="panel", tint=(170, 135, 255), fps=7,
         bows=[(6.5, 1, 0.3), (6.0, 1, 2.4), (6.5, 1, 4.1), (6.0, 1, 5.6)], ripple=(1.6, 2, 1),
         glints=[(0.3, -1, 0.035)], sway=1.9, pulse=0.7),
    dict(key="quests", shape="panel", tint=(70, 225, 150), fps=7.5,
         bows=[(6.0, 1, 1.2), (6.5, 1, 3.0), (6.0, 1, 5.0), (6.5, 1, 0.2)], ripple=(1.6, 3, -1),
         glints=[(0.7, 1, 0.035)], sway=3.6, pulse=2.2),
    dict(key="card", shape="panel", tint=(255, 200, 60), fps=8,
         bows=[(6.0, 1, 2.6), (5.5, 1, 4.6), (6.0, 1, 0.9), (5.5, 1, 3.3)], ripple=(1.4, 2, 1),
         glints=[(0.5, 1, 0.035)], sway=5.0, pulse=4.0),
]


def places() -> dict[str, list[tuple[int, int]]]:
    """The three panels' frames in rows of eight 124 px cells from the sheet's top, the slots' in rows of ten 96 px
    cells under them."""
    out: dict[str, list[tuple[int, int]]] = {}
    pw = PANEL[0] + 2 * GUTTER
    sw = SQUARE[0] + 2 * GUTTER
    k = 0
    for kind in KINDS:
        if kind["shape"] == "panel":
            out[kind["key"]] = [((i % 8) * pw + GUTTER, (k * 2 + i // 8) * pw + GUTTER) for i in range(FRAMES)]
            k += 1
    top = 2 * k * pw
    out["slot"] = [((i % 10) * sw + GUTTER, top + (i // 10) * sw + GUTTER) for i in range(FRAMES)]
    for key, spots in out.items():
        w, h = SQUARE if key == "slot" else PANEL
        for x, y in spots:
            assert x + w + GUTTER <= SIZE and y + h + GUTTER <= SIZE, (key, x, y)
    return out


def geometry(w: int, h: int, margin: float, radius: float):
    """For a rounded rectangle at rest `margin` in from a w x h frame, corners `radius`: frame pixels from the middle
    (x, y up), the signed distance to the outline at rest (under 0 inside), the outline's outward direction, which side
    a point's nearest outline is on (0 top, 1 right, 2 bottom, 3 left, -1 a corner) and how far along that side."""
    W, H = w * SUPER, h * SUPER
    yy, xx = np.mgrid[0:H, 0:W] + 0.5
    x = xx / SUPER - w / 2
    y = h / 2 - yy / SUPER
    a, b = w / 2 - margin, h / 2 - margin
    qx, qy = np.abs(x) - (a - radius), np.abs(y) - (b - radius)
    d0 = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - radius
    corner = (qx > 0) & (qy > 0)
    theta = np.where(
        corner,
        np.arctan2(np.sign(y) * qy, np.sign(x) * qx),
        np.where(qx > qy, np.where(x > 0, 0.0, np.pi), np.where(y > 0, np.pi / 2, -np.pi / 2)),
    )
    side = np.where(corner, -1, np.where(qx > qy, np.where(x > 0, 1, 3), np.where(y > 0, 0, 2)))
    along_x = np.clip((x + (a - radius)) / (2 * (a - radius)), 0, 1)
    along_y = np.clip((y + (b - radius)) / (2 * (b - radius)), 0, 1)
    u = np.where((side == 0) | (side == 2), along_x, along_y)
    # how far round the whole outline, 0 to 1, for the glints: by the outline's direction, which for a convex shape
    # goes round once
    s = np.mod(theta, 2 * np.pi) / (2 * np.pi)
    return x, y, d0, theta, side, u, s


def light(kind: dict, t: float, x, y, d, theta, s, inside_scale: float) -> np.ndarray:
    """The bubble's look over its signed distance `d` in frame px (under 0 inside): the same layers as a button's, in
    px for these frames' sizes. `inside_scale` is how deep its inside reaches, in px, for the water's fall-off."""
    rgb = np.zeros(x.shape + (3,))
    alpha = np.zeros(x.shape)

    def over(colour, a):
        nonlocal rgb, alpha
        a = np.clip(a, 0, 1)
        col = np.asarray(colour, dtype=float)
        rgb = col * a[..., None] + rgb * (1 - a[..., None])
        alpha = a + alpha * (1 - a)

    tint = np.array(kind["tint"]) / 255
    inside = smooth(0.0, -1.0, d)
    # the words' own navy just outside the rim
    over(NAVY, 0.85 * band(d, 1.6, 1.5))
    # the water in it, clear in the middle, denser towards its edge
    over(WATER * 0.7 + tint * 0.3, inside * (0.06 + 0.24 * smooth(-inside_scale, -0.5, d)))
    # the dark line just inside the rim
    over(NAVY, 0.16 * inside * band(d, -3.6, 1.3))
    # the light it focuses, glowing inside its bottom in its kind's colour, pulsing
    pulse = 0.62 + 0.14 * np.sin(2 * np.pi * t + kind["pulse"])
    focus = along(theta, -np.pi / 2 + 0.3, 1.05) * band(d, -6.5, 3.4) * inside
    over(WHITE * 0.28 + tint * 0.72, pulse * focus)
    # a faint arc inside its lower left
    over(WHITE, 0.13 * inside * band(d, -12.0, 1.4) * along(theta, np.radians(205), 0.55))
    # the rim, bright, lit from the top left and a little at the bottom right, tinted a touch by its kind
    side = 0.5 + 0.42 * np.clip(np.cos(theta - np.radians(122)), 0, 1) + 0.22 * np.clip(np.cos(theta + np.radians(55)),
                                                                                         0, 1)
    rim = np.where(d < 0, band(d, -0.8, 1.7), band(d, -0.8, 0.7))
    over(RIM * 0.85 + tint * 0.15, 0.95 * side * rim)
    for start, turns, width in kind["glints"]:
        gap = np.angle(np.exp(2j * np.pi * (s - start - turns * t))) / (2 * np.pi)
        over(WHITE, 0.95 * np.exp(-((gap / (1.3 * width)) ** 2)) * band(d, -1.6, 1.6))
    # the window of light in its upper left, two panes, swaying
    sway = np.radians(6) * np.sin(2 * np.pi * t + kind["sway"])
    big = along(theta, np.radians(108) + sway, np.radians(24), 6)
    small = along(theta, np.radians(150) + sway, np.radians(8), 6)
    over(WHITE, 0.96 * inside * band(d, -5.6, 2.0) * big)
    over(WHITE, 0.88 * inside * band(d, -5.6, 1.6) * small)
    return np.concatenate([rgb, alpha[..., None]], axis=2)


def frame(kind: dict, k: int) -> np.ndarray:
    t = k / FRAMES
    if kind["shape"] == "square":
        w, h = SQUARE
        x, y, d0, theta, side, u, s = geometry(w, h, SQUARE_MARGIN, SQUARE_RADIUS)
        # lobes round the whole outline, by the direction from its middle, so it warps all over as a round one does
        centre = np.arctan2(y, x)
        push = np.zeros_like(x)
        for lobes, px, turns, phase in kind["modes"]:
            push += px * np.cos(lobes * centre - 2 * np.pi * turns * t + phase)
        d = d0 - push
        out = light(kind, t, x, y, d, theta, s, 14.0)
    else:
        w, h = PANEL
        x, y, d0, theta, side, u, s = geometry(w, h, PANEL_MARGIN, PANEL_RADIUS)
        # each straight side bows in and out by itself, nothing at its ends, so the corners stay round where a 9-slice
        # keeps them; a ripple runs along it
        envelope = np.sin(np.pi * u)
        push = np.zeros_like(x)
        amp, waves, turns = kind["ripple"]
        for i, (px, times, phase) in enumerate(kind["bows"]):
            on = side == i
            bow = px * np.cos(2 * np.pi * times * t + phase) * envelope
            wave = amp * np.sin(2 * np.pi * (waves * u - turns * t) + phase) * envelope
            push = np.where(on, bow + wave, push)
        d = d0 - push
        out = light(kind, t, x, y, d, theta, s, 16.0)
    # nothing reaches the frame's edge
    edge = np.clip(np.minimum(w / 2 - np.abs(x), h / 2 - np.abs(y)) / 0.6, 0, 1)
    out[..., :3] *= edge[..., None]
    out[..., 3] *= edge
    small = out.reshape(h, SUPER, w, SUPER, 4).mean(axis=(1, 3))
    for c in range(4):
        small[..., c] = blur(small[..., c], 0.45)
    return np.clip(small, 0, 1)


def sliced(f: np.ndarray, size: tuple[int, int]) -> np.ndarray:
    """A panel's frame 9-sliced to `size` as Roblox draws it at a slice scale of 1: corners as they are, sides and middle
    stretched (for the preview)."""
    h, w = f.shape[:2]
    c = PANEL_MARGIN + PANEL_RADIUS
    W, H = size
    img = to_image(f)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def put(box, to):
        piece = img.crop(box)
        tw, th = to[2] - to[0], to[3] - to[1]
        if tw > 0 and th > 0:
            out.paste(piece.resize((tw, th), Image.BILINEAR), (to[0], to[1]))

    xs = [(0, c, 0, c), (c, w - c, c, W - c), (w - c, w, W - c, W)]
    ys = [(0, c, 0, c), (c, h - c, c, H - c), (h - c, h, H - c, H)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            put((sx0, sy0, sx1, sy1), (dx0, dy0, dx1, dy1))
    return np.asarray(out).astype(float) / 255


def build() -> str:
    spots = places()
    sheet = np.zeros((SIZE, SIZE, 4))
    loops: dict[str, list[np.ndarray]] = {}
    for kind in KINDS:
        loops[kind["key"]] = []
        for k in range(FRAMES):
            f = frame(kind, k)
            loops[kind["key"]].append(f)
            x, y = spots[kind["key"]][k]
            sheet[y:y + f.shape[0], x:x + f.shape[1]] = f
    image = to_image(sheet)
    image.save(SHEET, optimize=True)
    digest = sha1(SHEET)
    # the small sheet follows a repainted one, and the frames' places for both are written with it
    small(image)
    preview(image, loops)
    print("wrote", SHEET, "(%d KiB) sha1 %s" % (os.path.getsize(SHEET) // 1024, digest))
    return SHEET


def nine(image: Image.Image, c: int, size: tuple[int, int]) -> Image.Image:
    """A frame 9-sliced to `size` at a slice scale of 1: its corners, `c` px each way, as they are, its sides and
    middle stretched (for the small sheet's preview)."""
    w, h = image.size
    W, H = size
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    xs = [(0, c, 0, c), (c, w - c, c, W - c), (w - c, w, W - c, W)]
    ys = [(0, c, 0, c), (c, h - c, c, H - c), (h - c, h, H - c, H)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            if dx1 > dx0 and dy1 > dy0:
                piece = image.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.BILINEAR)
                out.paste(piece, (dx0, dy0))
    return out


def small(image: Image.Image | None = None) -> str:
    """The small sheet and its preview from the big sheet as it is on disk (or `image`, just painted), and both
    sheets' frames' places in BubblePanels.luau. Nothing is painted here, and the big sheet isn't written."""
    spots = places()
    if image is None:
        image = Image.open(SHEET).convert("RGBA")
    assert image.size == (SIZE, SIZE), image.size
    frames = []
    for kind in KINDS:
        w, h = SQUARE if kind["shape"] == "square" else PANEL
        frames += [(x, y, w, h) for x, y in spots[kind["key"]]]
    half = half_sheet(image, frames)
    half.save(SMALL_SHEET, optimize=True)
    write_luau(spots, sha1(SHEET)[:10], sha1(SMALL_SHEET)[:10])
    # for the preview: a slot's bubble as a phone draws it, 58 points across, and each panel's first frame sliced to a
    # panel 200 by 140 of its frame's pixels, which a phone draws at about three quarters of that (a corner of 18 from
    # the frame's 22, at a HUD scale of 0.9)
    shown = []
    c = PANEL_MARGIN + PANEL_RADIUS
    for kind in KINDS:
        w, h = SQUARE if kind["shape"] == "square" else PANEL
        x, y = spots[kind["key"]][0]
        sharp = image.crop((x, y, x + w, y + h))
        tiny = half.crop((x // 2, y // 2, (x + w) // 2, (y + h) // 2))
        if kind["shape"] == "square":
            shown.append((sharp, tiny, (58, 58)))
        else:
            shown.append((nine(sharp, c, (200, 140)), nine(tiny, c // 2, (100, 70)), (148, 104)))
    small_preview(SMALL_PREVIEW, half, shown)
    print("wrote", SMALL_SHEET, "(%d KiB) sha1 %s" % (os.path.getsize(SMALL_SHEET) // 1024, sha1(SMALL_SHEET)))
    return SMALL_SHEET


def loops_luau(spots: dict[str, list[tuple[int, int]]], div: int, tabs: str) -> list[str]:
    """A set's LOOPS table, indented by `tabs`: the big sheet's (`div` 1) or the small one's (2), every place, size,
    slice, margin, radius and push divided by it. All but the push are even, so the small sheet's are whole pixels."""
    c = PANEL_MARGIN + PANEL_RADIUS
    lines = [tabs + "LOOPS = {"]
    for kind in KINDS:
        square = kind["shape"] == "square"
        w, h = SQUARE if square else PANEL
        margin, radius = (SQUARE_MARGIN, SQUARE_RADIUS) if square else (PANEL_MARGIN, PANEL_RADIUS)
        assert all(n % div == 0 for n in (w, h, c, margin, radius)), (kind["key"], w, h, c, margin, radius)
        assert all(x % div == 0 and y % div == 0 for x, y in spots[kind["key"]]), kind["key"]
        lines.append(tabs + "\t%s = {" % kind["key"])
        lines.append(tabs + "\t\tsize = Vector2.new(%d, %d)," % (w // div, h // div))
        lines.append(tabs + "\t\tfps = %s," % kind["fps"])
        if not square:
            lines.append(tabs + "\t\tslice = Rect.new(%d, %d, %d, %d),"
                         % (c // div, c // div, (w - c) // div, (h - c) // div))
        lines.append(tabs + "\t\tmargin = %d," % (margin // div))
        lines.append(tabs + "\t\tradius = %d," % (radius // div))
        # how far its outline moves at most either way: a square's lobes all at once, a panel's bow and ripple
        push = (sum(abs(m[1]) for m in kind["modes"]) if square
                else max(abs(b[0]) for b in kind["bows"]) + abs(kind["ripple"][0]))
        lines.append(tabs + "\t\tpush = %s," % (round(push, 2) if div == 1 else round(round(push, 2) / div, 3)))
        lines.append(tabs + "\t\tframes = {")
        lines += [tabs + "\t\t\tVector2.new(%d, %d)," % (x // div, y // div) for x, y in spots[kind["key"]]]
        lines.append(tabs + "\t\t},")
        lines.append(tabs + "\t},")
    lines.append(tabs + "} :: { [string]: Loop },")
    return lines


def write_luau(spots: dict[str, list[tuple[int, int]]], digest: str, small_digest: str) -> None:
    asset, small_asset = held(LUAU, "ASSET")
    lines = [
        "--!strict",
        "-- Generated by tools/hud_bubble_panels.py: never edit by hand. The HUD's glass bubbles",
        "-- (art/ui/hud_bubble_panels.png), each a loop of %d frames: `size` a frame's size in the sheet, `frames` their" % FRAMES,
        "-- top left corners, `fps` how fast it plays. A slot's is stretched to its square; a panel's is 9-sliced",
        "-- (`slice`), its outline at rest `margin` in from its frame's edge with corners `radius` round, moving at most",
        "-- `push` either way, in the frame's pixels. ASSET is the sheet's uploaded id, empty until the developer says yes",
        "-- to the upload.",
        "-- SMALL is the same loops in the sheet at half its size (art/ui/hud_bubble_panels_small.png: ui.md, Small",
        "-- sheets), every place, size, slice, margin, radius and push half the big one's. Its ASSET is empty until that",
        "-- sheet goes up, at the developer's yes to it.",
        "",
        "export type Loop = {",
        "\tsize: Vector2,",
        "\tfps: number,",
        "\tframes: { Vector2 },",
        "\tslice: Rect?,",
        "\tmargin: number,",
        "\tradius: number,",
        "\tpush: number,",
        "}",
        "",
        "return {",
        '\tASSET = "%s",' % asset,
        '\tLOCAL = "rbxasset://textures/%s/hud_bubble_panels_%s.png",' % (LOCAL_DIR, digest),
    ]
    lines += loops_luau(spots, 1, "\t")
    lines += [
        "\tSMALL = {",
        '\t\tASSET = "%s",' % small_asset,
        '\t\tLOCAL = "rbxasset://textures/%s/hud_bubble_panels_small_%s.png",' % (LOCAL_DIR, small_digest),
    ]
    lines += loops_luau(spots, 2, "\t\t")
    lines += ["\t},", "}", ""]
    with open(LUAU, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))


def preview(image: Image.Image, loops: dict[str, list[np.ndarray]]) -> None:
    water, grey = (8, 66, 110), (128, 128, 128)
    rows = []
    for kind in KINDS:
        frames = [flat(to_image(f), water) for f in loops[kind["key"]]]
        cells = [f.resize((64, 64), Image.LANCZOS) for f in frames]
        strip = Image.new("RGB", (68 * len(cells), 68), (24, 24, 28))
        for i, c in enumerate(cells):
            strip.paste(c, (i * 68 + 2, 2))
        rows.append(strip)
    # a panel's frames sliced to a quest list's size, four of them in a row, to see its sides bow
    big = []
    for kind in KINDS:
        if kind["key"] == "slot":
            continue
        for k in (0, 4, 8, 12):
            big.append(flat(to_image(sliced(loops[kind["key"]][k], (300, 200))), water))
    width = 1054
    height = 10 + 512 + 10 + len(rows) * 74 + 10 + 3 * 210 + 70
    out = Image.new("RGB", (width, height), (24, 24, 28))
    out.paste(flat(image, grey).resize((512, 512), Image.LANCZOS), (10, 10))
    out.paste(flat(image, water).resize((512, 512), Image.LANCZOS), (532, 10))
    y = 532
    for r in rows:
        out.paste(r, (10, y))
        y += 74
    y += 4
    for i, b in enumerate(big):
        b = b.resize((250, 167), Image.LANCZOS)
        out.paste(b, (10 + (i % 4) * 260, y + (i // 4) * 175))
    y += 3 * 175 + 6
    x = 10
    for kind in KINDS:
        f = loops[kind["key"]][0]
        img = flat(to_image(f), water).resize((48, 48), Image.LANCZOS)
        out.paste(img, (x, y))
        x += 58
    out.save(PREVIEW)


# The slot's silhouettes (the user, 2026-11-14: "also make the cooldowns match the bubble too"): its loop's outline,
# frame for frame, filled solid white, which the HUD darkens and cuts off at the cooldown's level, so the cooldown's
# shade warps as its slot does. Their own small sheet (FILLS), FILL px a frame, four by four, so the glass's uploaded
# sheet stays as it was.
FILLS = os.path.join(ROOT, "art", "ui", "hud_bubble_fills.png")
FILLS_LUAU = os.path.join(ROOT, "src", "client", "Hud", "BubbleFills.luau")
FILL = 64


def silhouette(kind: dict, k: int) -> np.ndarray:
    """Frame k of the slot's loop as a solid shape, white, its edge soft over a pixel: (FILL, FILL, 4), premultiplied."""
    t = k / FRAMES
    w, h = SQUARE
    x, y, d0, theta, side, u, s = geometry(w, h, SQUARE_MARGIN, SQUARE_RADIUS)
    centre = np.arctan2(y, x)
    push = np.zeros_like(x)
    for lobes, px, turns, phase in kind["modes"]:
        push += px * np.cos(lobes * centre - 2 * np.pi * turns * t + phase)
    d = d0 - push
    # filled to just inside the rim, so the shade sits within the bubble's bright edge
    alpha = smooth(0.0, -1.2, d + 1.5)
    out = np.zeros(x.shape + (4,))
    out[..., :3] = alpha[..., None]
    out[..., 3] = alpha
    small = out.reshape(h, SUPER, w, SUPER, 4).mean(axis=(1, 3))
    image = to_image(small).resize((FILL, FILL), Image.LANCZOS)
    return np.asarray(image).astype(float) / 255


def build_fills() -> str:
    kind = next(k for k in KINDS if k["key"] == "slot")
    cell = FILL + 2 * GUTTER
    sheet = Image.new("RGBA", (4 * cell, 4 * cell), (0, 0, 0, 0))
    spots = []
    for k in range(FRAMES):
        x, y = (k % 4) * cell + GUTTER, (k // 4) * cell + GUTTER
        f = silhouette(kind, k)
        sheet.paste(Image.fromarray((f * 255 + 0.5).astype(np.uint8), "RGBA"), (x, y))
        spots.append((x, y))
    sheet.save(FILLS, optimize=True)
    digest = hashlib.sha1(open(FILLS, "rb").read()).hexdigest()
    asset = ""
    if os.path.exists(FILLS_LUAU):
        for line in open(FILLS_LUAU, encoding="utf-8"):
            if line.strip().startswith("ASSET"):
                asset = line.split('"')[1]
    lines = [
        "--!strict",
        "-- Generated by tools/hud_bubble_panels.py fills: never edit by hand. The slot bubble's silhouettes",
        "-- (art/ui/hud_bubble_fills.png), frame for frame with its loop in BubblePanels (`slot`): `size` a frame's size",
        "-- in the sheet, `frames` their top left corners, `margin` where its outline lies at rest as a share of its frame.",
        "-- ASSET is the sheet's uploaded id, empty until the developer says yes to the upload.",
        "",
        "return {",
        '\tASSET = "%s",' % asset,
        '\tLOCAL = "rbxasset://textures/%s/hud_bubble_fills_%s.png",' % (LOCAL_DIR, digest[:10]),
        "\tsize = Vector2.new(%d, %d)," % (FILL, FILL),
        "\tfps = %s," % kind["fps"],
        "\tmargin = %s," % round(SQUARE_MARGIN / SQUARE[0], 5),
        "\tframes = {",
    ]
    lines += ["\t\tVector2.new(%d, %d)," % xy for xy in spots]
    lines += ["\t},", "}", ""]
    with open(FILLS_LUAU, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    # the preview: the sheet flat over grey and over dark water, and each frame darkened over the slot bubble's frame
    water, grey = (8, 66, 110), (128, 128, 128)
    big = sheet.resize((sheet.width * 2, sheet.height * 2), Image.LANCZOS)
    out = Image.new("RGB", (big.width * 2 + 30, big.height + 20), (24, 24, 28))
    out.paste(flat(big, grey), (10, 10))
    out.paste(flat(big, water), (big.width + 20, 10))
    out.save(os.path.join(ROOT, "art", "ui", "hud_bubble_fills_preview.png"))
    print("wrote", FILLS, "(%d KiB) sha1 %s" % (os.path.getsize(FILLS) // 1024, digest))
    return FILLS


def local_fills() -> str:
    folder = os.path.join(content_textures(), LOCAL_DIR)
    os.makedirs(folder, exist_ok=True)
    for old in os.listdir(folder):
        if old.startswith("hud_bubble_fills"):
            os.remove(os.path.join(folder, old))
    name = open(FILLS_LUAU, encoding="utf-8").read().split("/hud_bubble_fills_")[1].split('"')[0]
    target = os.path.join(folder, "hud_bubble_fills_" + name)
    shutil.copyfile(FILLS, target)
    return target


def upload_fills() -> None:
    from studio import Studio  # noqa: E402

    print("uploading", FILLS, "sha1", hashlib.sha1(open(FILLS, "rb").read()).hexdigest())
    with Studio() as studio:
        ids = studio.upload_images(os.path.dirname(FILLS), [os.path.basename(FILLS)])
    asset = ids.get(os.path.basename(FILLS), "")
    if not asset:
        raise SystemExit("upload failed: " + repr(ids))
    text = open(FILLS_LUAU, encoding="utf-8").read()
    was = text.split('ASSET = "', 1)[1].split('"', 1)[0]
    text = text.replace('ASSET = "%s"' % was, 'ASSET = "%s"' % asset, 1)
    with open(FILLS_LUAU, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("uploaded:", asset)


def local(small: bool = False) -> str:
    return copy_local(SMALL_SHEET if small else SHEET, LUAU, small)


def upload(small: bool = False) -> None:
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


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "fills":
        # python tools/hud_bubble_panels.py fills [local|upload]: the slot's silhouettes, the cooldown's shade
        then = sys.argv[2] if len(sys.argv) > 2 else ""
        if then == "upload":
            # the sheet as it is, never a fresh build: what the developer was shown
            upload_fills()
        else:
            build_fills()
            if then == "local":
                print("copied to", local_fills())
    else:
        # python tools/hud_bubble_panels.py [small] [local|upload]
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
