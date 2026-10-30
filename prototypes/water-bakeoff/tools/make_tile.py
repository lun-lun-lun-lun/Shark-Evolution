"""Generate the water tile mesh for the water bake-off (wiki/systems/water.md).

Writes assets/WaterTile.glb: a 128 x 128 stud plane with a 9 x 9 grid of bones
16 studs apart, as two skinned meshes that share one skeleton:

  WaterTop     up-facing faces: the look from above
  WaterBottom  down-facing faces: the look from below

Each mesh has its own PBR material with embedded textures. The ripple normal map
repeats every 32 studs (TILE_STUDS). Import the file with Studio's 3D Importer.

Usage: python tools/make_tile.py
"""

import io
import json
import math
import struct
from pathlib import Path

import numpy as np
from PIL import Image

TILE = 128.0
BONES = 9
SPACING = TILE / (BONES - 1)  # 16 studs
VERTS = 17
TILE_STUDS = 32.0
TEXTURE_SIZE = 512

OUT_DIR = Path(__file__).resolve().parent.parent / "assets"


def ripple_height(size: int, seed: int = 7, k_min: int = 3, k_max: int = 16, count: int = 56) -> np.ndarray:
    """A height field that tiles seamlessly: a sum of sines with integer wave vectors."""
    rng = np.random.default_rng(seed)
    coords = np.arange(size) / size
    u, v = np.meshgrid(coords, coords, indexing="xy")
    height = np.zeros((size, size))
    waves = 0
    while waves < count:
        kx, ky = (int(k) for k in rng.integers(-k_max, k_max + 1, size=2))
        radius = math.hypot(kx, ky)
        if radius < k_min or radius > k_max:
            continue
        amplitude = 1.0 / radius**1.25
        phase = rng.uniform(0, 2 * math.pi)
        height += amplitude * np.sin(2 * math.pi * (kx * u + ky * v) + phase)
        waves += 1
    return height / np.abs(height).max()


def normal_map(height: np.ndarray, max_slope: float = 0.5) -> Image.Image:
    size = height.shape[0]
    dx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * 0.5 * size
    dy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * 0.5 * size
    strength = max_slope / np.percentile(np.hypot(dx, dy), 95)
    normals = np.stack([-dx * strength, dy * strength, np.ones_like(height)], axis=-1)
    normals /= np.linalg.norm(normals, axis=-1, keepdims=True)
    return Image.fromarray(((normals * 0.5 + 0.5) * 255).round().astype(np.uint8), "RGB")


def tinted(height: np.ndarray, base: tuple[int, int, int], variation: float) -> Image.Image:
    rgb = np.array(base, dtype=float)[None, None, :] + variation * height[..., None]
    return Image.fromarray(np.clip(rgb, 0, 255).round().astype(np.uint8), "RGB")


def light_web(height: np.ndarray) -> np.ndarray:
    """Thin bright lines where the ripple height crosses zero: a cheap caustic-like web, 0 to 1."""
    return np.clip(1 - np.abs(height), 0, 1) ** 6


def underside(height: np.ndarray, base: tuple[int, int, int]) -> Image.Image:
    web = light_web(height)
    rgb = np.array(base, dtype=float)[None, None, :] * (0.55 + 0.75 * web[..., None])
    return Image.fromarray(np.clip(rgb, 0, 255).round().astype(np.uint8), "RGB")


def streak_lines(field: np.ndarray, levels: tuple[float, ...] = (0.42, -0.38), width: float = 0.05) -> np.ndarray:
    """Crisp contour lines of a smooth field: swirling streaks that need no lighting, 0 to 1."""
    lines = np.zeros_like(field)
    for level in levels:
        lines = np.maximum(lines, np.clip(1 - np.abs(field - level) / width, 0, 1))
    return np.clip((lines - 0.35) / 0.3, 0, 1)  # sharpen to near-hard edges


def sparkle_flecks(size: int, count: int = 90, seed: int = 3) -> np.ndarray:
    """Small soft dots that wrap at the edges, so the texture still tiles, 0 to 1."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size]
    flecks = np.zeros((size, size))
    for _ in range(count):
        cx, cy = rng.uniform(0, size, 2)
        radius = rng.uniform(1.0, 2.2)
        dx = np.minimum(np.abs(xx - cx), size - np.abs(xx - cx))
        dy = np.minimum(np.abs(yy - cy), size - np.abs(yy - cy))
        flecks = np.maximum(flecks, np.clip(1 - np.hypot(dx, dy) / radius, 0, 1))
    return np.clip(flecks * 1.6, 0, 1)


def surface_top(height: np.ndarray, lines: np.ndarray, flecks: np.ndarray) -> Image.Image:
    """The look from above at graphics level 1: mid blue, lighter streaks, white flecks."""
    base = np.array((22, 115, 192), dtype=float)[None, None, :] + 6 * height[..., None]
    streak = np.array((99, 185, 236), dtype=float)
    fleck = np.array((242, 251, 255), dtype=float)
    rgb = base * (1 - lines[..., None]) + streak * lines[..., None]
    rgb = rgb * (1 - flecks[..., None]) + fleck * flecks[..., None]
    return Image.fromarray(np.clip(rgb, 0, 255).round().astype(np.uint8), "RGB")


def grey(values: np.ndarray) -> Image.Image:
    level = np.clip(values * 255, 0, 255).round().astype(np.uint8)
    return Image.fromarray(np.stack([level, level, level], axis=-1), "RGB")


def flat(colour: tuple[int, int, int], size: int = 64) -> Image.Image:
    return Image.new("RGB", (size, size), colour)


def png_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()


class GlbBuilder:
    def __init__(self) -> None:
        self.binary = bytearray()
        self.buffer_views: list[dict] = []
        self.accessors: list[dict] = []
        self.images: list[dict] = []

    def _view(self, data: bytes, target: int | None = None) -> int:
        while len(self.binary) % 4:
            self.binary.append(0)
        view = {"buffer": 0, "byteOffset": len(self.binary), "byteLength": len(data)}
        if target is not None:
            view["target"] = target
        self.binary.extend(data)
        self.buffer_views.append(view)
        return len(self.buffer_views) - 1

    def accessor(self, array: np.ndarray, component: int, kind: str, target: int | None, bounds: bool = False) -> int:
        view = self._view(array.tobytes(), target)
        accessor = {"bufferView": view, "componentType": component, "count": int(array.shape[0]), "type": kind}
        if bounds:
            accessor["min"] = [float(x) for x in array.min(axis=0)]
            accessor["max"] = [float(x) for x in array.max(axis=0)]
        self.accessors.append(accessor)
        return len(self.accessors) - 1

    def image(self, image: Image.Image, name: str) -> int:
        view = self._view(png_bytes(image))
        self.images.append({"bufferView": view, "mimeType": "image/png", "name": name})
        return len(self.images) - 1


FLOAT, UNSIGNED_SHORT = 5126, 5123
ARRAY_BUFFER, ELEMENT_ARRAY_BUFFER = 34962, 34963


def joint_index(i: int, j: int) -> int:
    return 1 + j * BONES + i  # joint 0 is Root


def grid():
    coords = np.linspace(-TILE / 2, TILE / 2, VERTS)
    positions, uvs, joints, weights = [], [], [], []
    for iz in range(VERTS):
        for ix in range(VERTS):
            x, z = float(coords[ix]), float(coords[iz])
            positions.append((x, 0.0, z))
            uvs.append(((x + TILE / 2) / TILE_STUDS, (z + TILE / 2) / TILE_STUDS))
            bx, bz = (x + TILE / 2) / SPACING, (z + TILE / 2) / SPACING
            i0, j0 = min(int(math.floor(bx)), BONES - 2), min(int(math.floor(bz)), BONES - 2)
            fx, fz = bx - i0, bz - j0
            pairs = [
                (joint_index(i0, j0), (1 - fx) * (1 - fz)),
                (joint_index(i0 + 1, j0), fx * (1 - fz)),
                (joint_index(i0, j0 + 1), (1 - fx) * fz),
                (joint_index(i0 + 1, j0 + 1), fx * fz),
            ]
            pairs.sort(key=lambda pair: -pair[1])
            total = sum(w for _, w in pairs)
            joints.append([j for j, _ in pairs])
            weights.append([w / total for _, w in pairs])
    return (
        np.array(positions, dtype=np.float32),
        np.array(uvs, dtype=np.float32),
        np.array(joints, dtype=np.uint16),
        np.array(weights, dtype=np.float32),
    )


def indices(facing_up: bool) -> np.ndarray:
    def at(ix: int, iz: int) -> int:
        return iz * VERTS + ix

    out = []
    for iz in range(VERTS - 1):
        for ix in range(VERTS - 1):
            a, b, c, d = at(ix, iz), at(ix, iz + 1), at(ix + 1, iz), at(ix + 1, iz + 1)
            if facing_up:
                out += [a, b, c, c, b, d]
            else:
                out += [a, c, b, c, d, b]
    return np.array(out, dtype=np.uint16)


def build() -> bytes:
    height = ripple_height(TEXTURE_SIZE)
    glb = GlbBuilder()

    # At graphics level 1 Roblox drops the normal map and specular, so the look from above is
    # baked into colour and emissive: streaks from a broader field, plus sparkle flecks.
    lines = streak_lines(ripple_height(TEXTURE_SIZE, seed=11, k_min=2, k_max=6, count=14))
    flecks = sparkle_flecks(TEXTURE_SIZE)
    top_colour = glb.image(surface_top(height, lines, flecks), "WaterTopColor")
    top_emissive = glb.image(grey(0.22 * lines + flecks), "WaterTopEmissive")
    top_mr = glb.image(flat((255, 30, 0)), "WaterTopMetalRough")  # G = roughness 0.12, B = metalness 0
    normal = glb.image(normal_map(height), "WaterNormal")
    # From below, a uniform glow hid the ripples; the light web gives the underside visible,
    # drifting structure.
    bottom_colour = glb.image(underside(height, (120, 188, 204)), "WaterBottomColor")
    bottom_mr = glb.image(flat((255, 90, 0)), "WaterBottomMetalRough")  # roughness 0.35
    emissive = glb.image(grey(0.3 + 0.7 * light_web(height)), "WaterBottomEmissive")

    positions, uvs, joints, weights = grid()
    meshes = []
    for name, facing_up in (("WaterTop", True), ("WaterBottom", False)):
        normals = np.tile(np.array([0.0, 1.0 if facing_up else -1.0, 0.0], dtype=np.float32), (len(positions), 1))
        attributes = {
            "POSITION": glb.accessor(positions, FLOAT, "VEC3", ARRAY_BUFFER, bounds=True),
            "NORMAL": glb.accessor(normals, FLOAT, "VEC3", ARRAY_BUFFER),
            "TEXCOORD_0": glb.accessor(uvs, FLOAT, "VEC2", ARRAY_BUFFER),
            "JOINTS_0": glb.accessor(joints, UNSIGNED_SHORT, "VEC4", ARRAY_BUFFER),
            "WEIGHTS_0": glb.accessor(weights, FLOAT, "VEC4", ARRAY_BUFFER),
        }
        index_accessor = glb.accessor(indices(facing_up), UNSIGNED_SHORT, "SCALAR", ELEMENT_ARRAY_BUFFER)
        meshes.append(
            {"name": name, "primitives": [{"attributes": attributes, "indices": index_accessor, "material": len(meshes)}]}
        )

    # Root (joint 0) at the tile centre, then one bone per grid point.
    bone_positions = [(0.0, 0.0, 0.0)]
    bone_names = ["Root"]
    for j in range(BONES):
        for i in range(BONES):
            bone_positions.append((-TILE / 2 + i * SPACING, 0.0, -TILE / 2 + j * SPACING))
            bone_names.append(f"B_{i}_{j}")
    inverse_bind = np.zeros((len(bone_positions), 16), dtype=np.float32)
    for k, (x, y, z) in enumerate(bone_positions):
        inverse_bind[k] = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -x, -y, -z, 1]  # column-major
    inverse_bind_accessor = glb.accessor(inverse_bind, FLOAT, "MAT4", None)

    first_bone_node = 2
    nodes = [
        {"name": "WaterTile", "children": [1, first_bone_node + len(bone_names) - 1, first_bone_node + len(bone_names)]},
        {"name": "Root", "children": list(range(first_bone_node, first_bone_node + len(bone_names) - 1))},
    ]
    for name, position in zip(bone_names[1:], bone_positions[1:]):
        nodes.append({"name": name, "translation": list(position)})
    nodes.append({"name": "WaterTop", "mesh": 0, "skin": 0})
    nodes.append({"name": "WaterBottom", "mesh": 1, "skin": 0})
    joint_nodes = [1] + list(range(first_bone_node, first_bone_node + len(bone_names) - 1))

    textures = [{"sampler": 0, "source": index} for index in range(len(glb.images))]
    document = {
        "asset": {"version": "2.0", "generator": "Shark Evolution water bake-off make_tile.py"},
        "scene": 0,
        "scenes": [{"name": "WaterTile", "nodes": [0]}],
        "nodes": nodes,
        "meshes": meshes,
        "skins": [{"name": "WaterTileSkeleton", "joints": joint_nodes, "skeleton": 1, "inverseBindMatrices": inverse_bind_accessor}],
        "materials": [
            {
                "name": "WaterTop",
                "pbrMetallicRoughness": {
                    "baseColorTexture": {"index": top_colour},
                    "metallicRoughnessTexture": {"index": top_mr},
                    "metallicFactor": 1.0,
                    "roughnessFactor": 1.0,
                },
                "normalTexture": {"index": normal},
                "emissiveTexture": {"index": top_emissive},
                "emissiveFactor": [0.45, 0.62, 0.75],
            },
            {
                "name": "WaterBottom",
                "pbrMetallicRoughness": {
                    "baseColorTexture": {"index": bottom_colour},
                    "metallicRoughnessTexture": {"index": bottom_mr},
                    "metallicFactor": 1.0,
                    "roughnessFactor": 1.0,
                },
                "normalTexture": {"index": normal},
                "emissiveTexture": {"index": emissive},
                "emissiveFactor": [0.55, 0.78, 0.88],
            },
        ],
        "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}],
        "textures": textures,
        "images": glb.images,
        "accessors": glb.accessors,
        "bufferViews": glb.buffer_views,
        "buffers": [{"byteLength": 0}],
    }
    while len(glb.binary) % 4:
        glb.binary.append(0)
    document["buffers"][0]["byteLength"] = len(glb.binary)

    json_chunk = json.dumps(document, separators=(",", ":")).encode("utf-8")
    json_chunk += b" " * (-len(json_chunk) % 4)
    binary_chunk = bytes(glb.binary)
    total = 12 + 8 + len(json_chunk) + 8 + len(binary_chunk)
    return b"".join(
        [
            struct.pack("<4sII", b"glTF", 2, total),
            struct.pack("<I4s", len(json_chunk), b"JSON"),
            json_chunk,
            struct.pack("<I4s", len(binary_chunk), b"BIN\x00"),
            binary_chunk,
        ]
    )


def check(data: bytes) -> str:
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and version == 2 and length == len(data)
    json_length, _ = struct.unpack_from("<I4s", data, 12)
    document = json.loads(data[20 : 20 + json_length])
    binary_length, _ = struct.unpack_from("<I4s", data, 20 + json_length)
    assert document["buffers"][0]["byteLength"] == binary_length
    for view in document["bufferViews"]:
        assert view["byteOffset"] + view["byteLength"] <= binary_length
    skin = document["skins"][0]
    assert len(skin["joints"]) == 1 + BONES * BONES
    vertices = document["accessors"][document["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]["count"]
    triangles = document["accessors"][document["meshes"][0]["primitives"][0]["indices"]]["count"] // 3
    return f"{len(skin['joints'])} joints, {vertices} vertices and {triangles} triangles per mesh, {len(data) / 1024:.0f} KB"


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = build()
    summary = check(data)
    (OUT_DIR / "WaterTile.glb").write_bytes(data)
    normal_map(ripple_height(TEXTURE_SIZE)).save(OUT_DIR / "WaterNormal_preview.png")
    print(f"Wrote {OUT_DIR / 'WaterTile.glb'}: {summary}")
