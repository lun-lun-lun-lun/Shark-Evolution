"""The HUD's icon sheet: every HUD icon in one image (wiki/systems/ui.md, Icons).

    python tools/hud_atlas.py            build art/ui/hud_icons.png and src/client/Hud/IconAtlas.luau
    python tools/hud_atlas.py local      also copy the sheet into the open Studio's content folder, so Studio
                                         playtests show the icons with nothing uploaded
    python tools/hud_atlas.py clean      take that copy out of Studio's content folder again
    python tools/hud_atlas.py upload     upload the sheet through the open Studio (SE_STUDIO_NAME) and write its
                                         asset id into IconAtlas.luau. Only with the developer's yes to that upload
                                         (AGENTS.md, Uploading to Roblox).

    python tools/hud_atlas.py outlined   build the sheet with blue outlines, art/ui/hud_icons_outlined.png, and
                                         src/client/Hud/IconOutlined.luau, and its small sheet from it; with `local`
                                         or `upload` after it, as above, for that sheet
    python tools/hud_atlas.py outlined small   only the outlined sheet at half its size, art/ui/hud_icons_outlined_small.png
                                         (wiki/systems/ui.md, Small sheets), and its preview, from the outlined sheet as
                                         it is on disk: no model's render is read and the big sheet, its rectangles and
                                         its id stay as they are. `local` after it copies the small sheet into Studio's
                                         content folder (the HUD draws it there with Workspace's DevSmallSheets set
                                         before play); `upload` after it uploads the small sheet as it is and writes its
                                         id into IconOutlined.luau's SMALL, only with the developer's yes to that upload.

The icons are renders of stud models: the HUD's props (art/models/icon-*) and the creatures that are catches or
Field Guide entries; build them first. Two cells are drawn here: a soft glow and the boost chevrons. IconAtlas.luau is generated; never edit it by hand.
"""

import os
import shutil
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.join(ROOT, "art", "models")
SHEET = os.path.join(ROOT, "art", "ui", "hud_icons.png")
LUAU = os.path.join(ROOT, "src", "client", "Hud", "IconAtlas.luau")
LOCAL_DIR = "SharkEvolution"

CELL, PAD, COLS, ROWS = 128, 5, 8, 4
PROPS = ["backpack", "shop", "cash", "book", "gear", "scroll", "whistle", "bucket", "sonar", "flare", "tooth",
         "bubbles", "saddle", "lantern"]
CREATURES = ["tuna", "reef-fish", "squid", "sardine", "barracuda", "lionfish", "stingray", "volt-jelly", "hermit-crab",
             "pufferfish", "jellyfish", "sea-turtle", "giant-crab", "ocean-sunfish", "orca", "giant-squid"]
# Drawn here rather than rendered: a soft white glow (the glass's drifting colour, tinted in the game) and the
# boost button's two chevrons, as the mockup's i-boost icon with its sticker outline.
DRAWN = ["glow", "boost"]


def glow() -> Image.Image:
    im = Image.new("RGBA", (CELL, CELL), (255, 255, 255, 0))
    px = im.load()
    c = (CELL - 1) / 2
    for y in range(CELL):
        for x in range(CELL):
            r = ((x - c) ** 2 + (y - c) ** 2) ** 0.5 / c
            a = max(0.0, 1.0 - r)
            px[x, y] = (255, 255, 255, int(round(255 * a)))
    return im


def boost() -> Image.Image:
    from PIL import ImageDraw, ImageFilter

    k = (CELL - 2 * PAD - 12) / 24  # the icon's 24-unit box, with room for its outline
    ox, oy = (CELL - 24 * k) / 2, (CELL - 24 * k) / 2 - 3

    def poly(points):
        return [(ox + x * k, oy + y * k) for x, y in points]

    white = poly([(2.6, 5), (7.2, 5), (13.8, 12), (7.2, 19), (2.6, 19), (9.2, 12)])
    yellow = poly([(10.6, 5), (15.2, 5), (21.8, 12), (15.2, 19), (10.6, 19), (17.2, 12)])
    shape = Image.new("L", (CELL, CELL), 0)
    ImageDraw.Draw(shape).polygon(white, fill=255)
    ImageDraw.Draw(shape).polygon(yellow, fill=255)
    grow = shape.filter(ImageFilter.MaxFilter(2 * round(1.25 * k) + 1))
    outline = Image.new("RGBA", (CELL, CELL), (11, 42, 79, 0))
    under = Image.new("L", (CELL, CELL), 0)
    under.paste(grow, (0, round(k)))
    both = Image.composite(Image.new("L", (CELL, CELL), 255), Image.new("L", (CELL, CELL), 0), grow)
    both = Image.composite(Image.new("L", (CELL, CELL), 255), both, under)
    outline.putalpha(both)
    im = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
    im.alpha_composite(outline)
    face = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
    d = ImageDraw.Draw(face)
    d.polygon(white, fill=(255, 255, 255, 255))
    d.polygon(yellow, fill=(255, 225, 77, 255))
    im.alpha_composite(face)
    return im


def source(name: str) -> str:
    folder = ("icon-" + name) if name in PROPS else name
    return os.path.join(MODELS, folder, "build", "renders", "hero.png")


def build() -> None:
    names = PROPS + CREATURES + DRAWN
    assert len(names) <= COLS * ROWS
    sheet = Image.new("RGBA", (COLS * CELL, ROWS * CELL), (0, 0, 0, 0))
    rects = {}
    for i, name in enumerate(names):
        cx, cy = (i % COLS) * CELL, (i // COLS) * CELL
        if name in DRAWN:
            sheet.alpha_composite(glow() if name == "glow" else boost(), (cx, cy))
            rects[name] = (cx, cy, CELL, CELL)
            continue
        im = Image.open(source(name)).convert("RGBA")
        box = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
        im = im.crop(box) if box else im
        im.thumbnail((CELL - 2 * PAD, CELL - 2 * PAD), Image.LANCZOS)
        x = cx + (CELL - im.width) // 2
        y = cy + (CELL - im.height) // 2
        sheet.alpha_composite(im, (x, y))
        # the icon is the rectangle round what's drawn, 1 px clear, so it fills its box as the mockup's images do
        rects[name] = (x - 1, y - 1, im.width + 2, im.height + 2)
    os.makedirs(os.path.dirname(SHEET), exist_ok=True)
    sheet.save(SHEET, optimize=True)
    asset = read_asset()
    local_name = LOCAL_DIR + "/" + local_file()
    lines = [
        "--!strict",
        "-- Generated by tools/hud_atlas.py: never edit by hand. The HUD's icon sheet (art/ui/hud_icons.png),",
        "-- %d x %d cells of %d px, each icon the rectangle round what's drawn in its cell; ASSET is its uploaded id," % (COLS, ROWS, CELL),
        "-- empty until the developer says yes to the upload.",
        "",
        "return {",
        '\tASSET = "%s",' % asset,
        '\tLOCAL = "rbxasset://textures/%s",' % local_name,
        "\tCELL = %d," % CELL,
        "\tICONS = {",
    ]
    for name in names:
        x, y, w, h = rects[name]
        lines.append('\t\t["%s"] = Rect.new(%d, %d, %d, %d),' % (name, x, y, x + w, y + h))
    lines += ["\t},", "}", ""]
    with open(LUAU, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    print("%d icons in %s (%d KiB)" % (len(names), SHEET, os.path.getsize(SHEET) // 1024))


# The outlined sheet (ui.md, Real things; the user, 2026-11-14: "model Icon with blue outline"): the same icons, each
# a little smaller in its cell, with a blue outline OUTLINE px wide round its shape and a darker edge EDGE px beyond
# that, rounded at the corners, as a sticker is cut round a model. Its own image and its own generated table, so the
# game keeps the uploaded sheet until this one is uploaded at the developer's yes.
OUTLINED_SHEET = os.path.join(ROOT, "art", "ui", "hud_icons_outlined.png")
OUTLINED_LUAU = os.path.join(ROOT, "src", "client", "Hud", "IconOutlined.luau")
# The HUD's words' own outline (the user, 2026-11-14: "why not make the outline colour match the text's outline colour
# and width?"): Theme.C.stroke, and 3.5 px of the sheet, which is 1.2 px of the HUD at the hotbar's size (a slot's art
# is about 40 px tall, its 118 px cut from the sheet), between the 1 px of the names beside the icons and the 1.5 px of
# most words. One line, no second edge. It was a 5 px blue outline (28, 124, 240) with a 1.5 px edge (10, 47, 92), then
# a darker blue (16, 74, 170) on (6, 28, 62) ("Also make the blue outline darker").
OUTLINE, EDGE = 3.5, 0
OUTLINE_COLOUR, EDGE_COLOUR = (10, 47, 92), (10, 47, 92)


def grow(alpha, radius: float):
    """The alpha grown by `radius` px with round corners: the most of it within a disc round each pixel, its edge
    kept soft (a pixel half inside the disc counts half)."""
    import numpy as np

    a = np.asarray(alpha, dtype=np.float32) / 255
    r = int(np.ceil(radius))
    out = np.zeros_like(a)
    h, w = a.shape
    padded = np.pad(a, r)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d = (dx * dx + dy * dy) ** 0.5
            weight = min(1.0, max(0.0, radius + 0.5 - d))
            if weight <= 0:
                continue
            shifted = padded[r + dy:r + dy + h, r + dx:r + dx + w] * weight
            np.maximum(out, shifted, out=out)
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8), "L")


def outlined(im: Image.Image) -> Image.Image:
    """`im` (RGBA) on a sticker of the blue outline with its darker edge, `OUTLINE + EDGE` px bigger all round."""
    margin = int(OUTLINE + EDGE + 2)
    base = Image.new("RGBA", (im.width + 2 * margin, im.height + 2 * margin), (0, 0, 0, 0))
    base.alpha_composite(im, (margin, margin))
    alpha = base.getchannel("A")
    edge = Image.new("RGBA", base.size, EDGE_COLOUR + (0,))
    edge.putalpha(grow(alpha, OUTLINE + EDGE))
    blue = Image.new("RGBA", base.size, OUTLINE_COLOUR + (0,))
    blue.putalpha(grow(alpha, OUTLINE))
    out = Image.new("RGBA", base.size, (0, 0, 0, 0))
    out.alpha_composite(edge)
    out.alpha_composite(blue)
    out.alpha_composite(base)
    box = out.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    return out.crop(box) if box else out


def build_outlined() -> None:
    names = PROPS + CREATURES + DRAWN
    sheet = Image.new("RGBA", (COLS * CELL, ROWS * CELL), (0, 0, 0, 0))
    rects = {}
    room = int(OUTLINE + EDGE + 1)
    for i, name in enumerate(names):
        cx, cy = (i % COLS) * CELL, (i // COLS) * CELL
        if name in DRAWN:
            # the glow stays soft and the chevrons keep their own outline
            sheet.alpha_composite(glow() if name == "glow" else boost(), (cx, cy))
            rects[name] = (cx, cy, CELL, CELL)
            continue
        im = Image.open(source(name)).convert("RGBA")
        box = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
        im = im.crop(box) if box else im
        im.thumbnail((CELL - 2 * PAD - 2 * room, CELL - 2 * PAD - 2 * room), Image.LANCZOS)
        im = outlined(im)
        x = cx + (CELL - im.width) // 2
        y = cy + (CELL - im.height) // 2
        sheet.alpha_composite(im, (x, y))
        rects[name] = (x - 1, y - 1, im.width + 2, im.height + 2)
    sheet.save(OUTLINED_SHEET, optimize=True)
    import hashlib

    # the small sheet follows a rebuilt one, and both sheets' rectangles are written with it
    build_outlined_small({name: (x, y, x + w, y + h) for name, (x, y, w, h) in rects.items()}, sheet)
    print("%d icons in %s (%d KiB), sha1 %s" % (len(names), OUTLINED_SHEET, os.path.getsize(OUTLINED_SHEET) // 1024,
                                                hashlib.sha1(open(OUTLINED_SHEET, "rb").read()).hexdigest()))


# The outlined sheet at half its size (wiki/systems/ui.md, Small sheets; the user, 2026-11-21: "lemme turn on the
# smaller sheets on mobile as a setting"): 512 x 256, cells of 64 px, a quarter of the pixels in a device's memory. It's
# made from the outlined sheet as it is on disk, the file that was uploaded, and its rectangles from that sheet's.
# The big rectangles lie where each render fell, and 30 of the 32 have an odd corner or an odd side, so the sheet can't
# simply be halved: a rectangle would end on half a pixel. Each icon is shrunk on its own instead, on the small sheet's
# own grid: its rectangle is half the big one's size, an odd side rounded up to a whole pixel, at half the big one's
# corner rounded down, and the art is drawn in its middle at exactly half size (so an odd side has half a big pixel of
# clear margin at each end, where an even one has none). Drawn to fit a box, an icon comes out the size it does from the
# big sheet, but for one whose odd side is the one that fits, which is up to 1% smaller: 0.54 px at the most on the 18
# screens tools/hud_check.py draws, and none on its phones (--sheets small, 2026-11-21).
OUTLINED_SMALL = os.path.join(ROOT, "art", "ui", "hud_icons_outlined_small.png")
OUTLINED_SMALL_PREVIEW = os.path.join(ROOT, "art", "ui", "hud_icons_outlined_small_preview.png")


def outlined_rects() -> dict[str, tuple[int, int, int, int]]:
    """The outlined sheet's rectangles as IconOutlined.luau holds them (left, top, right, bottom), in its order: the
    big sheet's, which come before its SMALL table."""
    import re

    text = open(OUTLINED_LUAU, encoding="utf-8").read().partition("\tSMALL = {")[0]
    found = re.findall(r'\["([^"]+)"\] = Rect\.new\((\d+), (\d+), (\d+), (\d+)\)', text)
    return {name: (int(a), int(b), int(c), int(d)) for name, a, b, c, d in found}


def small_rect(rect: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    """A big rectangle's place in the small sheet: half its size, an odd side rounded up, at half its corner rounded
    down."""
    x0, y0, x1, y1 = rect
    w, h = (x1 - x0 + 1) // 2, (y1 - y0 + 1) // 2
    return x0 // 2, y0 // 2, x0 // 2 + w, y0 // 2 + h


def build_outlined_small(rects: dict[str, tuple[int, int, int, int]], sheet: Image.Image | None = None) -> None:
    """The small sheet and its preview from the outlined sheet as it is on disk (or `sheet`, just built) and its
    rectangles `rects`, and both sheets' rectangles in IconOutlined.luau. The outlined sheet isn't written."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from hud_bubbles import premultiplied, resized, sha1, small_preview, to_image  # noqa: E402

    import numpy as np

    if sheet is None:
        sheet = Image.open(OUTLINED_SHEET).convert("RGBA")
    assert sheet.size == (COLS * CELL, ROWS * CELL), sheet.size
    names = list(rects)
    whole = premultiplied(sheet)
    out = np.zeros((sheet.height // 2, sheet.width // 2, 4))
    small: dict[str, tuple[int, int, int, int]] = {}
    half = CELL // 2
    for name in names:
        x0, y0, x1, y1 = rects[name]
        # the icon's own cell
        cx, cy = x0 // CELL * CELL, y0 // CELL * CELL
        assert x0 < x1 <= cx + CELL and y0 < y1 <= cy + CELL, (name, rects[name])
        sx0, sy0, sx1, sy1 = small_rect(rects[name])
        w, h = sx1 - sx0, sy1 - sy0
        # what the small rectangle holds: twice its size of the big sheet, about the big rectangle's middle. Taken from
        # the icon's own cell alone, so nothing of a neighbour is read
        mx, my = (x0 + x1) / 2 - cx, (y0 + y1) / 2 - cy
        box = (mx - w, my - h, mx + w, my + h)
        assert box[0] >= 0 and box[1] >= 0 and box[2] <= CELL and box[3] <= CELL, (name, box)
        assert cx // 2 <= sx0 and sx1 <= cx // 2 + half and cy // 2 <= sy0 and sy1 <= cy // 2 + half, (name, sx0, sy0)
        out[sy0:sy1, sx0:sx1] = resized(whole[cy:cy + CELL, cx:cx + CELL], (w, h), Image.LANCZOS, box)
        small[name] = (sx0, sy0, sx1, sy1)
    image = to_image(out)
    image.save(OUTLINED_SMALL, optimize=True)
    write_outlined_luau(rects, small, sha1(OUTLINED_SHEET)[:10], sha1(OUTLINED_SMALL)[:10])
    # for the preview: icons as a phone draws them, a hotbar slot's art about 40 points tall and a big button's 56
    shown = []
    for name, points in (("shop", 56), ("reef-fish", 56), ("cash", 56), ("backpack", 50), ("tooth", 40), ("flare", 40),
                         ("tuna", 40), ("hermit-crab", 40), ("gear", 26), ("scroll", 22)):
        if name in rects:
            x0, y0, x1, y1 = rects[name]
            k = points / max(x1 - x0, y1 - y0)
            shown.append((sheet.crop(rects[name]), image.crop(small[name]), ((x1 - x0) * k, (y1 - y0) * k)))
    small_preview(OUTLINED_SMALL_PREVIEW, image, shown)
    odd = sum(1 for r in rects.values() if any(n % 2 for n in r))
    print("%d icons in %s (%d KiB), sha1 %s; %d of the big rectangles have an odd corner or side" % (
        len(names), OUTLINED_SMALL, os.path.getsize(OUTLINED_SMALL) // 1024, sha1(OUTLINED_SMALL), odd))


def write_outlined_luau(rects: dict[str, tuple[int, int, int, int]], small: dict[str, tuple[int, int, int, int]],
                        digest: str, small_digest: str) -> None:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from hud_bubbles import held  # noqa: E402

    asset, small_asset = held(OUTLINED_LUAU, "ASSET")
    lines = [
        "--!strict",
        "-- Generated by tools/hud_atlas.py outlined: never edit by hand. The HUD's icons with blue outlines",
        "-- (art/ui/hud_icons_outlined.png), %d x %d cells of %d px, each icon the rectangle round what's drawn; ASSET is" % (COLS, ROWS, CELL),
        "-- its uploaded id, empty until the developer says yes to the upload (Theme uses the plain sheet until then).",
        "-- SMALL is the same icons in the sheet at half its size (art/ui/hud_icons_outlined_small.png, cells of %d px:" % (CELL // 2),
        "-- ui.md, Small sheets): each rectangle half the big one's size, an odd side rounded up to a whole pixel, at",
        "-- half its corner rounded down, the icon in its middle at exactly half size. Its ASSET is empty until that",
        "-- sheet goes up, at the developer's yes to it.",
        "",
        "return {",
        '\tASSET = "%s",' % asset,
        '\tLOCAL = "rbxasset://textures/%s/hud_icons_outlined_%s.png",' % (LOCAL_DIR, digest),
        "\tICONS = {",
    ]
    lines += ['\t\t["%s"] = Rect.new(%d, %d, %d, %d),' % ((name,) + rects[name]) for name in rects]
    lines += [
        "\t},",
        "\tSMALL = {",
        '\t\tASSET = "%s",' % small_asset,
        '\t\tLOCAL = "rbxasset://textures/%s/hud_icons_outlined_small_%s.png",' % (LOCAL_DIR, small_digest),
        "\t\tICONS = {",
    ]
    lines += ['\t\t\t["%s"] = Rect.new(%d, %d, %d, %d),' % ((name,) + small[name]) for name in rects]
    lines += ["\t\t},", "\t},", "}", ""]
    with open(OUTLINED_LUAU, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))


def local_file() -> str:
    """The sheet's name in Studio's content folder: Studio keeps a texture it has drawn until it restarts, so each new
    sheet gets a new name, from its contents."""
    import hashlib

    digest = hashlib.sha1(open(SHEET, "rb").read()).hexdigest()[:10]
    return "hud_icons_%s.png" % digest


def read_asset() -> str:
    if not os.path.exists(LUAU):
        return ""
    for line in open(LUAU, encoding="utf-8"):
        if line.strip().startswith("ASSET"):
            return line.split('"')[1]
    return ""


def content_textures() -> str:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from parts_local import content_textures as find  # noqa: E402

    return find()


def main(argv: list[str]) -> None:
    command = argv[1] if len(argv) > 1 else "build"
    if command == "outlined":
        # python tools/hud_atlas.py outlined [small] [local|upload]: the sheet with blue outlines (OUTLINED_SHEET), or
        # the same at half its size (OUTLINED_SMALL)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from hud_bubbles import SMALL_LOCAL_NOTE, command_line, copy_local, sha1, write_asset  # noqa: E402

        half, then = command_line(argv[1:])
        which = OUTLINED_SMALL if half else OUTLINED_SHEET
        # `upload` sends the sheet as it is, never a fresh build: what goes up is what the developer was shown
        if then != "upload":
            if half:
                # from the outlined sheet as it is and the rectangles it has: no render is read, nothing of it changes
                build_outlined_small(outlined_rects())
            else:
                build_outlined()
        if then == "local":
            print("copied to", copy_local(which, OUTLINED_LUAU, half))
            if half:
                print(SMALL_LOCAL_NOTE)
        elif then == "upload":
            from studio import Studio  # noqa: E402

            print("uploading", which, "sha1", sha1(which))
            with Studio() as studio:
                ids = studio.upload_images(os.path.dirname(which), [os.path.basename(which)])
            asset = ids.get(os.path.basename(which), "")
            if not asset:
                raise SystemExit("upload failed: " + repr(ids))
            # over the id it had, empty before its first upload (the outlined sheet's: 2026-11-14)
            write_asset(OUTLINED_LUAU, asset, half)
            print("uploaded:", asset)
        return
    if command in ("build", "local"):
        build()
    if command == "local":
        folder = os.path.join(content_textures(), LOCAL_DIR)
        os.makedirs(folder, exist_ok=True)
        for old in os.listdir(folder):
            # the plain sheet's older copies, not the outlined sheet's or its small one's, whose names start the same
            if old.startswith("hud_icons") and not old.startswith("hud_icons_outlined") and old != local_file():
                os.remove(os.path.join(folder, old))
        target = os.path.join(folder, local_file())
        shutil.copyfile(SHEET, target)
        print("copied to", target)
    elif command == "clean":
        folder = os.path.join(content_textures(), LOCAL_DIR)
        for old in os.listdir(folder) if os.path.isdir(folder) else []:
            if old.startswith("hud_icons"):
                os.remove(os.path.join(folder, old))
                print("removed", old)
    elif command == "upload":
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from studio import Studio  # noqa: E402

        with Studio() as studio:
            ids = studio.upload_images(os.path.dirname(SHEET), [os.path.basename(SHEET)])
        asset = ids.get(os.path.basename(SHEET), "")
        if not asset:
            raise SystemExit("upload failed: " + repr(ids))
        text = open(LUAU, encoding="utf-8").read().replace('ASSET = "%s"' % read_asset(), 'ASSET = "%s"' % asset)
        open(LUAU, "w", encoding="utf-8", newline="\n").write(text)
        print("uploaded:", asset)


if __name__ == "__main__":
    main(sys.argv)
