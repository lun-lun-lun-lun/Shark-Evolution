"""Paints the FFT tile water's foam lace into ../assets (see ../README.md).

    python make_textures.py            ocean_lace.png and preview.png
    python make_textures.py local      also copy the lace into the running Studio's content folder (nothing is uploaded)
    python make_textures.py clean      take that copy out again
    python make_textures.py upload     upload assets/ocean_lace.png as it is, through the open WaterFft Studio window,
                                       and write its id into assets/lace_id.txt. Only with the developer's yes to that
                                       upload (AGENTS.md, Uploading to Roblox). It doesn't repaint: what was shown is
                                       what goes up
    python make_textures.py foam       ocean_foam.png and foam_preview.png, and nothing else: the lace for the sunlit
                                       sea's foam layer
    python make_textures.py foam-local also copy ocean_foam.png into Studio's content folder, and print the address
                                       OceanConfig.FOAM_TEXTURE takes to try it there (nothing is uploaded)
    python make_textures.py upload-foam   upload assets/ocean_foam.png as it is and write its id into
                                       assets/foam_id.txt. Only with the developer's yes to that upload

ocean_lace.png is 512 x 512 and tiles: soft foam between dark pools of many sizes, drawn out along the wind, on aqua. It goes in the
tiles' material as its colour map, where it multiplies each vertex's colour. The web is drawn mostly in the red
channel (cells keep 0.2 of the red, 0.74 of the green and 0.83 of the blue), and the sea's own colour has almost no
red in it. So over dark water the web all but vanishes, and where a vertex is pale (a tall crest, foam) the web shows
white round teal cells, as the foam in the reference video does. One opaque texture gives foam that comes and goes
vertex by vertex, with no shader.

Flat, it is white webbing on aqua, like the light on the bottom of a pool: no shapes, text or symbols. The lace as
painted on 2026-11-11 is uploaded (its id is in assets/lace_id.txt). Painting it again makes a new image, and uploading
that needs the developer's yes to that upload (AGENTS.md, Uploading to Roblox).

ocean_foam.png is the same web for the sunlit sea's foam layer (OceanTiles): white, with nothing in its pools, which
are clear. The layer is a decal over the water, so the water and its glints show through the pools, where the opaque
lace's aqua pools tinted everything under them. Flat, it is white webbing on nothing. As painted on 2026-11-11 it was
uploaded on 2026-11-12 (its id is in assets/foam_id.txt and in OceanConfig.FOAM_TEXTURE); painting it again makes a
new image, and uploading that needs the developer's yes to that upload.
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
ASSETS = os.path.join(os.path.dirname(HERE), "assets")
LOCAL_DIR = "se_water_fft"
SIZE = 512
# How much of each channel a cell's middle keeps; the web keeps all of it.
CELL_RED, CELL_GREEN, CELL_BLUE = 0.2, 0.74, 0.83


def sample(field: np.ndarray, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Bilinear, wrapping."""
    size = field.shape[0]
    x0 = np.floor(x).astype(int)
    y0 = np.floor(y).astype(int)
    fx = x - x0
    fy = y - y0
    x0 %= size
    y0 %= size
    x1 = (x0 + 1) % size
    y1 = (y0 + 1) % size
    top = field[y0, x0] * (1 - fx) + field[y0, x1] * fx
    bottom = field[y1, x0] * (1 - fx) + field[y1, x1] * fx
    return top * (1 - fy) + bottom * fy


def worley(size: int, cells: int, seed: int, stretch: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """Distances to the nearest and second nearest of `cells`² jittered points on a torus, in cell widths. `stretch`
    draws the cells out along x."""
    rng = np.random.default_rng(seed)
    px = (np.arange(cells)[None, :] + rng.uniform(0.1, 0.9, (cells, cells))) / cells
    py = (np.arange(cells)[:, None] + rng.uniform(0.1, 0.9, (cells, cells))) / cells
    pts = np.stack([px.ravel(), py.ravel()], axis=1)
    y, x = np.mgrid[0:size, 0:size] / size
    first = np.full((size, size), 9.0)
    second = np.full((size, size), 9.0)
    for qx, qy in pts:
        ddx = np.abs(x - qx)
        ddx = np.minimum(ddx, 1 - ddx) / stretch
        ddy = np.abs(y - qy)
        ddy = np.minimum(ddy, 1 - ddy)
        dist = np.hypot(ddx, ddy) * cells
        closer = dist < first
        second = np.where(closer, first, np.minimum(second, dist))
        first = np.where(closer, dist, first)
    return first, second


def smooth_noise(size: int, seed: int, cycles: float) -> np.ndarray:
    """Soft tiling noise between 0 and 1 with features about 1/cycles of the tile across."""
    rng = np.random.default_rng(seed)
    freq = np.fft.fftfreq(size) * size
    kx, ky = np.meshgrid(freq, freq)
    k = np.hypot(kx, ky)
    amp = np.exp(-(k / cycles) ** 2)
    amp[0, 0] = 0
    field = np.fft.ifft2(amp * np.exp(1j * rng.uniform(0, 2 * np.pi, (size, size)))).real
    return (field - field.min()) / (field.max() - field.min())


def web() -> np.ndarray:
    """The lace, 0 in a cell's middle to 1 on the foam between cells. The cells are soft dark pools of many sizes,
    drawn out along the wind and crowded together unevenly, so the foam between them is a web with no straight line
    or even mesh in it: thick where pools stand apart, a thread where they nearly touch. The first lace was the
    borders of a regular scatter of points, which made polygons of one size and read as a grid."""
    rng = np.random.default_rng(41)
    y, x = np.mgrid[0:SIZE, 0:SIZE].astype(np.float64)
    # Bend the whole picture twice over, broadly and finely, before anything is drawn in it.
    wx = (smooth_noise(SIZE, 11, 3) - 0.5) * 70 + (smooth_noise(SIZE, 13, 9) - 0.5) * 22
    wy = (smooth_noise(SIZE, 12, 3) - 0.5) * 70 + (smooth_noise(SIZE, 14, 9) - 0.5) * 22
    px = (x + wx) % SIZE
    py = (y + wy) % SIZE

    # Pools: scattered points kept apart by their own sizes, more of them small than large.
    pools: list[tuple[float, float, float, float, float]] = []
    tries = 0
    while len(pools) < 150 and tries < 20000:
        tries += 1
        cx, cy = rng.uniform(0, SIZE, 2)
        radius = float(np.clip(rng.lognormal(np.log(21), 0.5), 9, 60))
        stretch = rng.uniform(1.1, 1.9)
        turn = rng.normal(0, 0.35)
        clear = True
        for qx, qy, qr, _, _ in pools:
            dx = min(abs(cx - qx), SIZE - abs(cx - qx))
            dy = min(abs(cy - qy), SIZE - abs(cy - qy))
            if np.hypot(dx, dy) < (radius + qr) * 1.0:
                clear = False
                break
        if clear:
            pools.append((cx, cy, radius, stretch, turn))
    # Then small pools wherever room is left, so no broad white patch stands out and gives the repeat away.
    tries = 0
    while tries < 30000:
        tries += 1
        cx, cy = rng.uniform(0, SIZE, 2)
        radius = rng.uniform(7, 13)
        clear = True
        for qx, qy, qr, _, _ in pools:
            dx = min(abs(cx - qx), SIZE - abs(cx - qx))
            dy = min(abs(cy - qy), SIZE - abs(cy - qy))
            if np.hypot(dx, dy) < (radius + qr) * 1.04:
                clear = False
                break
        if clear:
            pools.append((cx, cy, radius, rng.uniform(1.1, 1.7), rng.normal(0, 0.35)))
    nearest = np.full((SIZE, SIZE), 9.0)
    for cx, cy, radius, stretch, turn in pools:
        dx = px - cx
        dx = np.where(dx > SIZE / 2, dx - SIZE, np.where(dx < -SIZE / 2, dx + SIZE, dx))
        dy = py - cy
        dy = np.where(dy > SIZE / 2, dy - SIZE, np.where(dy < -SIZE / 2, dy + SIZE, dy))
        along = dx * np.cos(turn) + dy * np.sin(turn)
        across = -dx * np.sin(turn) + dy * np.cos(turn)
        d = np.hypot(along / stretch, across) / radius
        nearest = np.minimum(nearest, d)
    # Clear water inside a pool, foam from its soft edge outwards.
    foam = np.clip((nearest - 0.8) / 0.38, 0, 1)
    water = 1 - foam
    # Threads of foam across the larger pools.
    threads = 1 - np.abs(2 * smooth_noise(SIZE, 22, 14) - 1)
    threads = np.clip((threads - 0.86) / 0.14, 0, 1) * 0.5 * np.clip(water * 1.4, 0, 1)
    value = np.maximum(foam, threads)
    # Soften everything a little: foam seen through moving water has no hard edge.
    spectrum = np.fft.fft2(value)
    freq = np.fft.fftfreq(SIZE) * SIZE
    kx, ky = np.meshgrid(freq, freq)
    value = np.fft.ifft2(spectrum * np.exp(-(kx * kx + ky * ky) / (2 * 70.0 ** 2))).real
    value = (value - value.min()) / (value.max() - value.min())
    return np.clip(value * 1.08, 0, 1) ** 1.15


# The foam layer's lace: the web's value at which foam starts, how much more makes it solid, and the curve between.
FOAM_LOW, FOAM_SPAN, FOAM_POWER = 0.18, 0.5, 1.2


def foam_image(value: np.ndarray) -> Image.Image:
    """The web as white foam on nothing: white everywhere, so no edge is darkened, and the web as its alpha, a
    little uneven so the thick foam isn't one flat white."""
    alpha = np.clip((value - FOAM_LOW) / FOAM_SPAN, 0, 1) ** FOAM_POWER
    alpha *= 0.82 + 0.18 * smooth_noise(SIZE, 31, 40)
    rgba = np.ones((SIZE, SIZE, 4))
    rgba[..., 3] = alpha
    return Image.fromarray(np.clip(rgba * 255 + 0.5, 0, 255).astype(np.uint8), "RGBA")


def build_foam() -> str:
    """ocean_foam.png, and a sheet to judge it by: flat at full size over dark water and over grey, and small and
    tiled 3 x 3 as it repeats."""
    os.makedirs(ASSETS, exist_ok=True)
    foam = foam_image(web())
    path = os.path.join(ASSETS, "ocean_foam.png")
    foam.save(path)
    sheet = Image.new("RGB", (SIZE * 3 + 40, SIZE + 20), (24, 24, 28))
    for index, back in enumerate(((10, 70, 78), (128, 128, 128))):
        flat = Image.alpha_composite(Image.new("RGBA", (SIZE, SIZE), back + (255,)), foam).convert("RGB")
        sheet.paste(flat, (10 + index * (SIZE + 10), 10))
        if index == 0:
            small = flat.resize((SIZE // 3, SIZE // 3), Image.LANCZOS)
            for j in range(3):
                for i in range(3):
                    sheet.paste(small, (SIZE * 2 + 30 + i * (SIZE // 3), 10 + j * (SIZE // 3)))
    sheet.save(os.path.join(ASSETS, "foam_preview.png"))
    return path


def lace_image(value: np.ndarray) -> Image.Image:
    rgb = np.stack([
        CELL_RED + (1 - CELL_RED) * value,
        CELL_GREEN + (1 - CELL_GREEN) * value,
        CELL_BLUE + (1 - CELL_BLUE) * value,
    ], axis=-1)
    return Image.fromarray(np.clip(rgb * 255 + 0.5, 0, 255).astype(np.uint8), "RGB")


def in_use(lace: Image.Image) -> Image.Image:
    """What the lace does to the sea's colours: a strip from deep water (left) through a crest to foam (right), each
    column the lace times that vertex colour, roughly as the engine multiplies them."""
    stops = [(2, 44, 52), (5, 80, 86), (24, 132, 126), (92, 196, 168), (172, 232, 206), (228, 244, 236)]
    width = SIZE * 2
    texture = np.asarray(lace, dtype=np.float64) / 255
    tiled = np.concatenate([texture, texture], axis=1)
    out = np.zeros((SIZE, width, 3))
    for x in range(width):
        t = x / (width - 1) * (len(stops) - 1)
        i = min(int(t), len(stops) - 2)
        f = t - i
        colour = (np.array(stops[i]) * (1 - f) + np.array(stops[i + 1]) * f) / 255
        # Multiply in linear light, as a renderer does.
        out[:, x, :] = ((colour ** 2.2) * (tiled[:, x, :] ** 2.2)) ** (1 / 2.2)
    return Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8), "RGB")


def build() -> str:
    os.makedirs(ASSETS, exist_ok=True)
    lace = lace_image(web())
    path = os.path.join(ASSETS, "ocean_lace.png")
    lace.save(path)
    # A sheet to judge it by: flat at full size, small and tiled 3 x 3 as it repeats, and in use.
    used = in_use(lace)
    sheet = Image.new("RGB", (SIZE * 2 + 30, SIZE * 2 + 30), (24, 24, 28))
    sheet.paste(lace, (10, 10))
    small = lace.resize((SIZE // 3, SIZE // 3), Image.LANCZOS)
    for j in range(3):
        for i in range(3):
            sheet.paste(small, (SIZE + 20 + i * (SIZE // 3), 10 + j * (SIZE // 3)))
    sheet.paste(used.resize((SIZE * 2 + 10, SIZE)), (10, SIZE + 20))
    sheet.save(os.path.join(ASSETS, "preview.png"))
    return path


def content_textures() -> str:
    path = subprocess.run(
        ["powershell", "-NoProfile", "-Command", "(Get-Process RobloxStudioBeta | Select-Object -First 1).Path"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    if not path:
        raise SystemExit("Studio isn't running")
    return os.path.join(os.path.dirname(path), "content", "textures")


def local_name(image: str = "ocean_lace") -> str:
    """The lace's name in Studio's content folder. Studio keeps a texture it has drawn until it restarts, so a
    changed texture gets a new name, from its contents."""
    digest = hashlib.sha1(open(os.path.join(ASSETS, image + ".png"), "rb").read()).hexdigest()[:10]
    return "%s/%s_%s.png" % (LOCAL_DIR, image, digest)


def local(image: str = "ocean_lace") -> str:
    folder = os.path.join(content_textures(), LOCAL_DIR)
    os.makedirs(folder, exist_ok=True)
    rel = local_name(image)
    shutil.copyfile(os.path.join(ASSETS, image + ".png"), os.path.join(content_textures(), rel.replace("/", os.sep)))
    return "rbxasset://textures/" + rel


def clean() -> None:
    folder = os.path.join(content_textures(), LOCAL_DIR)
    if os.path.isdir(folder):
        shutil.rmtree(folder)
        print("removed", folder)


def upload(image: str = "ocean_lace.png", record: str = "lace_id.txt") -> None:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), "tools"))
    from studio import Studio  # noqa: E402

    path = os.path.join(ASSETS, image)
    print("uploading", path, "sha1", hashlib.sha1(open(path, "rb").read()).hexdigest())
    with Studio(os.environ.get("SE_STUDIO_NAME", "WaterFft")) as studio:
        ids = studio.upload_images(ASSETS, [image])
    asset = ids.get(image, "")
    if not asset:
        raise SystemExit("upload failed: " + repr(ids))
    with open(os.path.join(ASSETS, record), "w", encoding="utf-8") as f:
        f.write(str(asset).replace("rbxassetid://", "") + "\n")
    print("uploaded:", asset)


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "clean":
        clean()
    elif command == "upload":
        upload()
    elif command == "upload-foam":
        upload("ocean_foam.png", "foam_id.txt")
    elif command in ("foam", "foam-local"):
        print("wrote", build_foam())
        if command == "foam-local":
            print("copied to", local("ocean_foam"))
    else:
        print("wrote", build())
        if command == "local":
            print("copied to", local())
