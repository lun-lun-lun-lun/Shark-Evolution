"""Paints the map's skies, one set of six faces per time of day, each pixel worked out from where it looks, so the
gradient and clouds carry on across the faces. The sky is half of how the sea looks (reports/Ocean look film and game
rendering.md). Its lower half matches the deep sheet as seen from above, on purpose: a low view through the see-through
surface passes beyond the sheets' edge, 1,344 studs out and 168 down, which from 26 studs up falls only 180 studs away on
the surface, and there it meets this part of the sky. Painted any other colour, the sheets' edges show as hard bands on
the sea (Studio, 2026-11-05). Each `sea` colour below was set by measuring the step and is worth checking if the sheet,
the top's colour or the lighting changes.

    python tools/make_sky.py          paints them into assets/sky/
    python tools/make_sky.py test     and points MapLooks at copies in Studio's own textures folder, uploading nothing
    python tools/make_sky.py upload   and uploads any that changed and writes their ids into MapLooks
    python tools/make_sky.py clean    removes those test copies

Which way each face looks was read from Studio (2026-11-05), each face seen from inside with its image's right and top:
Ft -Z (+X, up), Bk +Z (-X, up), Rt -X (-Z, up), Lf +X (+Z, up), Up +Y (-X, +Z). Dn is one flat colour.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import time

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "assets", "sky")
LOOKS = os.path.join(ROOT, "src", "shared", "Map", "MapLooks.luau")
SIZE = 512


def rgb(h: str) -> np.ndarray:
    return np.array([int(h[i : i + 2], 16) for i in (1, 3, 5)], dtype=float) / 255


# Elevation in degrees to colour, then the far sea's colour for below the horizon, and the clouds: lit colour, shaded
# colour, how much they cover (lower is more), and how opaque. White is rationed: the clouds stay softer than foam.
SKIES = {
    "Day": {
        "stops": [(0, "#CDEBF7"), (6, "#ACDCF5"), (20, "#6DBAEE"), (50, "#3F93E2"), (90, "#2F7DD6")],
        "sea": "#3A94DC",
        "lit": "#F7FBFD",
        "shade": "#BFD6E8",
        "cover": 0.56,
        "opacity": 0.9,
        "stars": 0,
    },
    "Golden hour": {
        "stops": [(0, "#FFD9A0"), (6, "#FFC79C"), (20, "#CDB2BE"), (50, "#7595C9"), (90, "#4C78BA")],
        "sea": "#7194B7",
        "lit": "#FFE3C0",
        "shade": "#B98FA4",
        "cover": 0.56,
        "opacity": 0.9,
        "stars": 0,
    },
    "Night": {
        "stops": [(0, "#3F5A82"), (8, "#2A3F68"), (25, "#16264A"), (90, "#0B1530")],
        "sea": "#2F77B6",
        "lit": "#3A4D74",
        "shade": "#1C2A4C",
        "cover": 0.6,
        "opacity": 0.8,
        "stars": 500,
    },
    "Dawn": {
        "stops": [(0, "#FFDCD0"), (6, "#F2C8D2"), (22, "#AEB2DE"), (55, "#6F90D2"), (90, "#5A7DC6")],
        "sea": "#7999C6",
        "lit": "#FFE4DC",
        "shade": "#AE9CC4",
        "cover": 0.58,
        "opacity": 0.9,
        "stars": 0,
    },
}


def tiled_noise(rng: np.random.Generator, size: int, cycles: float) -> np.ndarray:
    spectrum = np.fft.fft2(rng.normal(size=(size, size)))
    k = np.fft.fftfreq(size, d=1 / size)
    kx, ky = np.meshgrid(k, k)
    r = np.hypot(kx, ky)
    spectrum *= np.exp(-((r / cycles) ** 2)) * (r > 0)
    field = np.real(np.fft.ifft2(spectrum))
    field -= field.min()
    return field / field.max()


def smoothstep(a: float, b: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def face_dirs(face: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    edge = (np.arange(SIZE) + 0.5) / SIZE * 2 - 1
    u, v = np.meshgrid(edge, -edge)  # v is up the image
    one = np.ones_like(u)
    return {
        "Ft": (u, v, -one),
        "Bk": (-u, v, one),
        "Rt": (-one, v, -u),
        "Lf": (one, v, u),
        "Up": (-u, one, v),
    }[face]


def paint(sky: dict, face: str, field: np.ndarray, detail: np.ndarray, rng: np.random.Generator) -> Image.Image:
    x, y, z = face_dirs(face)
    length = np.sqrt(x * x + y * y + z * z)
    elevation = np.degrees(np.arcsin(y / length))
    stops = sky["stops"]
    colours = np.array([rgb(c) for _, c in stops])
    angles = [a for a, _ in stops]
    image = np.stack([np.interp(elevation, angles, colours[:, i]) for i in range(3)], axis=2)

    # Clouds on a flat ceiling, so they shrink into the horizon as real ones do.
    up = np.maximum(y / length, 0.02)
    px = (x / length) / up
    pz = (z / length) / up
    scale = field.shape[0] * 0.13
    coords = np.stack([(pz * scale) % field.shape[0], (px * scale) % field.shape[1]])
    density = ndimage.map_coordinates(field, coords, order=1, mode="wrap")
    small = ndimage.map_coordinates(detail, coords * 2.3, order=1, mode="wrap")
    shape = 0.84 * density + 0.16 * small
    cover = smoothstep(sky["cover"], sky["cover"] + 0.2, shape) * smoothstep(2.5, 20, elevation)
    # The middle of a cloud is lit and its thin edge takes the shade; low ones sink into the horizon's colour. The other
    # way round, thick middles read as dark holes, doughnuts (Studio, 2026-11-05).
    lit = smoothstep(sky["cover"] + 0.03, sky["cover"] + 0.17, shape)[..., None]
    cloud = rgb(sky["shade"]) * (1 - lit) + rgb(sky["lit"]) * lit
    haze = smoothstep(4, 28, elevation)[..., None]
    cloud = rgb(stops[0][1]) * (1 - haze) + cloud * haze
    alpha = (cover * sky["opacity"])[..., None]
    image = image * (1 - alpha) + cloud * alpha

    if sky["stars"]:
        count = sky["stars"] // 5
        for _ in range(count):
            i, j = rng.integers(0, SIZE, 2)
            if elevation[i, j] > 8:
                image[i, j] = np.maximum(image[i, j], rng.uniform(0.5, 1.0))

    # Below the horizon, the far sea's colour, with a soft edge.
    below = smoothstep(0.6, -0.6, elevation)[..., None]
    image = image * (1 - below) + rgb(sky["sea"]) * below
    return Image.fromarray((np.clip(image, 0, 1) * 255).round().astype(np.uint8), "RGB")


def names() -> list[str]:
    return ["%s_%s.png" % (key.replace(" ", ""), face) for key in SKIES for face in ("Bk", "Ft", "Lf", "Rt", "Up", "Dn")]


def paint_all():
    os.makedirs(OUT, exist_ok=True)
    for index, (key, sky) in enumerate(SKIES.items()):
        rng = np.random.default_rng(7 + index)
        field = tiled_noise(rng, 512, 7)
        detail = tiled_noise(rng, 512, 22)
        for face in ("Bk", "Ft", "Lf", "Rt", "Up"):
            paint(sky, face, field, detail, rng).save(os.path.join(OUT, "%s_%s.png" % (key.replace(" ", ""), face)))
        flat = np.tile((rgb(sky["sea"]) * 255).round().astype(np.uint8), (16, 16, 1))
        Image.fromarray(flat, "RGB").save(os.path.join(OUT, "%s_Dn.png" % key.replace(" ", "")))


def write_block(url_of):
    lines = ["-- SKIES BEGIN", "MapLooks.SKIES = {"]
    for key in SKIES:
        stem = key.replace(" ", "")
        faces = ", ".join('%s = "%s"' % (f, url_of("%s_%s.png" % (stem, f))) for f in ("Bk", "Ft", "Lf", "Rt", "Up", "Dn"))
        lines.append('\t["%s"] = { %s },' % (key, faces))
    lines += ["}", "-- SKIES END"]
    with open(LOOKS, encoding="utf-8") as f:
        text = f.read()
    new, count = re.subn(r"-- SKIES BEGIN.*?-- SKIES END", "\n".join(lines).replace("\\", "\\\\"), text, flags=re.S)
    assert count == 1, "no SKIES block in MapLooks"
    with open(LOOKS, "w", encoding="utf-8", newline="\n") as f:
        f.write(new)


def running_textures() -> str:
    """The textures folder of the Studio that's running, which can be older than the newest one installed."""
    out = subprocess.run(
        ["powershell", "-NoProfile", "-Command", "(Get-Process RobloxStudioBeta | Select-Object -First 1).Path"],
        capture_output=True,
        text=True,
    ).stdout.strip()
    return os.path.join(os.path.dirname(out), "content", "textures")


def main(argv: list[str]):
    command = argv[1] if len(argv) > 1 else "paint"
    if command == "clean":
        for path in glob.glob(os.path.join(running_textures(), "sesky_*.png")):
            os.remove(path)
        print("removed the test copies")
        return
    paint_all()
    if command == "test":
        folder = running_textures()
        # A fresh name each time, as Studio keeps what it has loaded from a path for as long as it's open.
        stamp = "%x" % (int(time.time()) % 0xFFFFFF)
        for name in names():
            Image.open(os.path.join(OUT, name)).save(os.path.join(folder, "sesky_%s_%s" % (stamp, name)))
        write_block(lambda name: "rbxasset://textures/sesky_%s_%s" % (stamp, name))
        print("test copies in", folder)
    elif command == "upload":
        sys.path.insert(0, HERE)
        from studio import Studio  # noqa: PLC0415

        cache_path = os.path.join(OUT, "uploaded.json")
        cache = {}
        if os.path.exists(cache_path):
            with open(cache_path, encoding="utf-8") as f:
                cache = json.load(f)

        def digest(name):
            with open(os.path.join(OUT, name), "rb") as f:
                return hashlib.sha1(f.read()).hexdigest()

        todo = [n for n in names() if cache.get(n, {}).get("sha1") != digest(n)]
        if todo:
            with Studio() as studio:
                uploaded = studio.upload_images(OUT, todo)
            for n in todo:
                cache[n] = {"id": uploaded[n], "sha1": digest(n)}
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(cache, f, indent=1, sort_keys=True)
        write_block(lambda name: cache[name]["id"])
        print("uploaded", len(todo), "of", len(names()))
    else:
        print("painted", len(names()), "faces into", OUT)


if __name__ == "__main__":
    main(sys.argv)
