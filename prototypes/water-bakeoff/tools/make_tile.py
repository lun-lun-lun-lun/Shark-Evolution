"""Generate the swell patch mesh for the water bake-off (wiki/systems/water.md, Surface).

Writes assets/WaterPatch.glb: a PATCH x PATCH stud plane with a BONES x BONES grid of bones
SPACING studs apart, as two skinned meshes that share one skeleton:

  WaterTop     up-facing faces: the look from above
  WaterBottom  down-facing faces: the look from below

The meshes carry no textures; the client gives them the ripple frames' materials, which map by
StudsPerTile from the part's corner rather than by UV. Import the file with Studio's 3D Importer.

Usage: python tools/make_tile.py
"""

import io
import math
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image

PATCH = 384.0  # WaterConfig.PATCH_SIZE
SPACING = 32.0  # WaterConfig.BONE_SPACING
BONES = int(PATCH / SPACING) + 1  # 13
VERTS = 4 * (BONES - 1) + 1  # four quads per bone cell along each side, 8 studs each
UV_STUDS = 32.0  # unused by the client's materials; kept so the meshes have UVs

OUT_DIR = Path(__file__).resolve().parent.parent / "assets"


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
    coords = np.linspace(-PATCH / 2, PATCH / 2, VERTS)
    positions, uvs, joints, weights = [], [], [], []
    for iz in range(VERTS):
        for ix in range(VERTS):
            x, z = float(coords[ix]), float(coords[iz])
            positions.append((x, 0.0, z))
            uvs.append(((x + PATCH / 2) / UV_STUDS, (z + PATCH / 2) / UV_STUDS))
            bx, bz = (x + PATCH / 2) / SPACING, (z + PATCH / 2) / SPACING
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
    """The .glb file."""
    glb = GlbBuilder()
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

    # Root (joint 0) at the patch centre, then one bone per grid point.
    bone_positions = [(0.0, 0.0, 0.0)]
    bone_names = ["Root"]
    for j in range(BONES):
        for i in range(BONES):
            bone_positions.append((-PATCH / 2 + i * SPACING, 0.0, -PATCH / 2 + j * SPACING))
            bone_names.append(f"B_{i}_{j}")
    inverse_bind = np.zeros((len(bone_positions), 16), dtype=np.float32)
    for k, (x, y, z) in enumerate(bone_positions):
        inverse_bind[k] = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -x, -y, -z, 1]  # column-major
    inverse_bind_accessor = glb.accessor(inverse_bind, FLOAT, "MAT4", None)

    first_bone_node = 2
    nodes = [
        {"name": "WaterPatch", "children": [1, first_bone_node + len(bone_names) - 1, first_bone_node + len(bone_names)]},
        {"name": "Root", "children": list(range(first_bone_node, first_bone_node + len(bone_names) - 1))},
    ]
    for name, position in zip(bone_names[1:], bone_positions[1:]):
        nodes.append({"name": name, "translation": list(position)})
    nodes.append({"name": "WaterTop", "mesh": 0, "skin": 0})
    nodes.append({"name": "WaterBottom", "mesh": 1, "skin": 0})
    joint_nodes = [1] + list(range(first_bone_node, first_bone_node + len(bone_names) - 1))

    document = {
        "asset": {"version": "2.0", "generator": "Shark Evolution water bake-off make_tile.py"},
        "scene": 0,
        "scenes": [{"name": "WaterPatch", "nodes": [0]}],
        "nodes": nodes,
        "meshes": meshes,
        "skins": [{"name": "WaterPatchSkeleton", "joints": joint_nodes, "skeleton": 1, "inverseBindMatrices": inverse_bind_accessor}],
        # Plain colours only, so the importer uploads no textures.
        "materials": [
            {"name": "WaterTop", "pbrMetallicRoughness": {"baseColorFactor": [0.26, 0.6, 0.97, 1], "metallicFactor": 0, "roughnessFactor": 0.1}},
            {"name": "WaterBottom", "pbrMetallicRoughness": {"baseColorFactor": [0.24, 0.47, 0.7, 1], "metallicFactor": 0, "roughnessFactor": 0.3}},
        ],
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
    data = b"".join(
        [
            struct.pack("<4sII", b"glTF", 2, total),
            struct.pack("<I4s", len(json_chunk), b"JSON"),
            json_chunk,
            struct.pack("<I4s", len(binary_chunk), b"BIN\x00"),
            binary_chunk,
        ]
    )
    return data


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
    (OUT_DIR / "WaterPatch.glb").write_bytes(data)
    print(f"Wrote {OUT_DIR / 'WaterPatch.glb'}: {summary}")
