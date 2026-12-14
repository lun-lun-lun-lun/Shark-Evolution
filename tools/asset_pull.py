"""Keeps the game's own uploaded meshes and images on this PC for ror, read out of an open Studio.

    SE_STUDIO_NAME=Test1 python tools/asset_pull.py              what the saved place's pieces need (.cache/place/Test1)
    SE_STUDIO_NAME=Test1 python tools/asset_pull.py scene.rbxm   what these files need (a recording's scene, say)
    python tools/asset_pull.py --list                            what's kept, with no Studio

ror draws a mesh or an image by its asset id, and Roblox gives neither to a download with no login (HTTP 401). No
login is ever used here (wiki/systems/offline-tools.md, Rules). Studio is already signed in as the developer, and in
edit mode it will open what the place's creator owns as an EditableMesh or an EditableImage and say what's in it. So
for each id ror reports missing, this asks Studio (through its MCP server, as the other tools do), and writes what
comes back where ror looks for a download: .cache/ror/assets, in ror's own cache layout, marked as read from Studio.

- A mesh comes back as its vertices (place, normal, uv, colour), its faces and its bones with each vertex's weights,
  and is written as a FileMesh 4.00. It's the uploaded mesh's geometry and skinning; it isn't the uploaded file byte
  for byte (no levels of detail, tangents left flat).
- An image comes back as its pixels and is written as a PNG, losslessly.
- Nothing is uploaded, nothing in the place changes, and nothing leaves this PC. Only the creator's own assets open.

It needs a Studio window on the place (edit mode) and Python 3.14 (its zstd). Run it again after importing models:
it only asks for what isn't kept yet. --again asks for everything again.
"""
from __future__ import annotations

import base64
import glob
import json
import os
import re
import struct
import subprocess
import sys
import tempfile
import time
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ror_path  # noqa: E402

ROOT = os.path.dirname(HERE)
PLACE = os.path.join(ROOT, ".cache", "place", os.environ.get("SE_OFFLINE_PLACE", "Test1"))
ASSETS = os.path.join(ror_path.STATE, "assets")

# Runs in Studio's edit mode. Returns JSON: { kind = "mesh" | "image", length } or { kind = "error", data = why }.
# The answer itself, base64 of zstd of the bytes below, stays in Studio's _G.__sharkPull, which lasts between calls:
# Studio's MCP server cuts a reply off at 100,000 characters, so PIECE hands it over a slice at a time and the last
# call clears it. Little-endian throughout.
#   mesh:  u32 vertices, u32 faces, u32 bones; per vertex 12 f32 bytes place, 12 normal, 8 uv, 4 u8 colour, 4 u8 bone
#          numbers, 4 u8 weights; per face 3 u32; per bone u16 parent (0xFFFF: none), 12 f32 CFrame components, u8
#          name length, the name.
#   image: u32 width, u32 height, then RGBA8 rows.
PULL = """
local AssetService = game:GetService("AssetService")
local EncodingService = game:GetService("EncodingService")
local HttpService = game:GetService("HttpService")
local uri = "rbxassetid://%s"

local function packed(b)
	local z = EncodingService:CompressBuffer(b, Enum.CompressionAlgorithm.Zstd, 3)
	return buffer.tostring(EncodingService:Base64Encode(z))
end

local function mesh(m)
	local verts, faces, bones = m:GetVertices(), m:GetFaces(), m:GetBones()
	local nV, nF, nB = #verts, #faces, #bones
	local index, boneIndex = {}, {}
	for i, v in verts do index[v] = i - 1 end
	for i, b in bones do boneIndex[b] = i - 1 end
	local names, namesLength = {}, 0
	for i, b in bones do
		names[i] = string.sub(m:GetBoneName(b), 1, 255)
		namesLength += 1 + #names[i]
	end
	local normalOf, uvOf, colorOf = table.create(nV), table.create(nV), table.create(nV)
	local out = buffer.create(12 + nV * 44 + nF * 12 + nB * 50 + namesLength)
	buffer.writeu32(out, 0, nV)
	buffer.writeu32(out, 4, nF)
	buffer.writeu32(out, 8, nB)
	local at = 12 + nV * 44
	for _, f in faces do
		local fv, fn, fu, fc = m:GetFaceVertices(f), m:GetFaceNormals(f), m:GetFaceUVs(f), m:GetFaceColors(f)
		for k = 1, 3 do
			local i = index[fv[k]]
			normalOf[i + 1], uvOf[i + 1], colorOf[i + 1] = fn[k], fu[k], fc[k]
			buffer.writeu32(out, at, i)
			at += 4
		end
	end
	local o = 12
	for i, v in verts do
		local p = m:GetPosition(v)
		local n = if normalOf[i] then m:GetNormal(normalOf[i]) else Vector3.yAxis
		local uv = if uvOf[i] then m:GetUV(uvOf[i]) else Vector2.zero
		local c = if colorOf[i] then m:GetColor(colorOf[i]) else Color3.new(1, 1, 1)
		local a = if colorOf[i] then m:GetColorAlpha(colorOf[i]) else 1
		buffer.writef32(out, o, p.X) buffer.writef32(out, o + 4, p.Y) buffer.writef32(out, o + 8, p.Z)
		buffer.writef32(out, o + 12, n.X) buffer.writef32(out, o + 16, n.Y) buffer.writef32(out, o + 20, n.Z)
		buffer.writef32(out, o + 24, uv.X) buffer.writef32(out, o + 28, uv.Y)
		buffer.writeu8(out, o + 32, math.round(c.R * 255)) buffer.writeu8(out, o + 33, math.round(c.G * 255))
		buffer.writeu8(out, o + 34, math.round(c.B * 255)) buffer.writeu8(out, o + 35, math.round(a * 255))
		if nB > 0 then
			local vb, vw = m:GetVertexBones(v), m:GetVertexBoneWeights(v)
			-- the four heaviest, as bytes that add up to 255
			local order = {}
			for k = 1, #vb do order[k] = k end
			table.sort(order, function(x, y) return vw[x] > vw[y] end)
			local total = 0
			for k = 1, math.min(4, #order) do total += vw[order[k]] end
			local left = 255
			for k = 1, math.min(4, #order) do
				local w = vw[order[k]]
				if total > 0 and w > 0 then
					local share = if k == math.min(4, #order) then left else math.clamp(math.round(w / total * 255), 0, left)
					left -= share
					buffer.writeu8(out, o + 36 + k - 1, boneIndex[vb[order[k]]] or 0)
					buffer.writeu8(out, o + 40 + k - 1, share)
				end
			end
		end
		o += 44
	end
	for i, b in bones do
		local parent = m:GetBoneParent(b)
		buffer.writeu16(out, at, if parent and boneIndex[parent] then boneIndex[parent] else 0xFFFF)
		local parts = { m:GetBoneCFrame(b):GetComponents() }
		for k = 1, 12 do buffer.writef32(out, at + 2 + (k - 1) * 4, parts[k]) end
		buffer.writeu8(out, at + 50, #names[i])
		buffer.writestring(out, at + 51, names[i])
		at += 51 + #names[i]
	end
	return out
end

local ok, made = pcall(function() return AssetService:CreateEditableMeshAsync(Content.fromUri(uri)) end)
if ok and made then
	local okPack, data = pcall(mesh, made)
	made:Destroy()
	if okPack then
		_G.__sharkPull = packed(data)
		return HttpService:JSONEncode({ kind = "mesh", length = #_G.__sharkPull })
	end
	return HttpService:JSONEncode({ kind = "error", data = "mesh: " .. tostring(data) })
end
local meshWhy = tostring(made)
ok, made = pcall(function() return AssetService:CreateEditableImageAsync(Content.fromUri(uri)) end)
if ok and made then
	local size = made.Size
	local pixels = made:ReadPixelsBuffer(Vector2.zero, size)
	local out = buffer.create(8 + buffer.len(pixels))
	buffer.writeu32(out, 0, size.X)
	buffer.writeu32(out, 4, size.Y)
	buffer.copy(out, 8, pixels)
	made:Destroy()
	_G.__sharkPull = packed(out)
	return HttpService:JSONEncode({ kind = "image", length = #_G.__sharkPull })
end
return HttpService:JSONEncode({ kind = "error", data = "not a mesh (" .. meshWhy .. ") nor an image (" .. tostring(made) .. ")" })
"""


PIECE = 90000  # characters of the answer a call, under the MCP server's 100,000
SLICE = 'return string.sub(_G.__sharkPull or "", %d, %d)'
CLEAR = '_G.__sharkPull = nil return "cleared"'


def pull(studio, asset_id: str) -> tuple[str, bytes | str]:
    """One asset out of Studio: ("mesh" | "image", its packed bytes) or ("error", why)."""
    from compression import zstd  # Python 3.14

    try:
        reply = studio.run(PULL % asset_id, "Edit", timeout=300)
        result = json.loads(reply[reply.index("{"):reply.rindex("}") + 1])
    except Exception as error:  # noqa: BLE001
        return "error", "no answer from Studio: %s" % str(error)[:200]
    if result["kind"] == "error":
        return "error", str(result["data"])
    text = ""
    while len(text) < result["length"]:
        piece = studio.run(SLICE % (len(text) + 1, len(text) + PIECE), "Edit", timeout=300)
        if not piece:
            return "error", "Studio's answer stopped at %d of %d characters" % (len(text), result["length"])
        text += piece
    studio.run(CLEAR, "Edit")
    try:
        return result["kind"], zstd.decompress(base64.b64decode(text))
    except Exception as error:  # noqa: BLE001
        return "error", "the answer didn't unpack: %s" % str(error)[:200]


def hash_key(key: str) -> str:
    """ror's name for a cached asset: FNV-1a, 128 bits, of its canonical address (its ror-assets cache.rs)."""
    h = 0x6C62272E07BB014262B821756295C58D
    for b in key.encode():
        h = ((h ^ b) * 0x0000000001000000000000000000013B) & ((1 << 128) - 1)
    return "%032x" % h


def paths(asset_id: str) -> tuple[str, str, str]:
    h = hash_key("rbxassetid://" + asset_id)
    folder = os.path.join(ASSETS, h[:2])
    return os.path.join(folder, h + ".bin"), os.path.join(folder, h + ".json"), os.path.join(folder, h + ".refused")


def file_mesh(raw: bytes) -> bytes:
    """A FileMesh 4.00 from what PULL packed, in the layout ror's ror-mesh reads and ree's meshes.rs writes: no
    subsets, so each vertex's bone numbers are the file's own."""
    count, faces, bones = struct.unpack_from("<III", raw, 0)
    o = 12
    vertices, envelopes = bytearray(), bytearray()
    for _ in range(count):
        vertices += raw[o:o + 32] + bytes([127, 127, 127, 127]) + raw[o + 32:o + 36]
        envelopes += raw[o + 36:o + 44]
        o += 44
    indices = raw[o:o + faces * 12]
    o += faces * 12
    records, names = bytearray(), bytearray()
    for _ in range(bones):
        parent, = struct.unpack_from("<H", raw, o)
        cframe = struct.unpack_from("<12f", raw, o + 2)
        length = raw[o + 50]
        name = raw[o + 51:o + 51 + length]
        o += 51 + length
        records += struct.pack("<IHHf", len(names), parent, parent, 0.0)
        records += struct.pack("<9f", *cframe[3:12]) + struct.pack("<3f", *cframe[0:3])
        names += name + b"\0"
    out = bytearray(b"version 4.00\n")
    out += struct.pack("<HHIIHHIHBB", 24, 0, count, faces, 2, bones, len(names), 0, 0, 0)
    out += vertices
    if bones:
        out += envelopes
    out += indices
    out += struct.pack("<II", 0, faces)
    out += records + names
    return bytes(out)


def png(raw: bytes) -> bytes:
    width, height = struct.unpack_from("<II", raw, 0)
    pixels = raw[8:]
    stride = width * 4
    rows = b"".join(b"\0" + pixels[y * stride:(y + 1) * stride] for y in range(height))

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows, 6)) + chunk(b"IEND", b""))


def keep(asset_id: str, content: bytes, kind: str):
    """Writes an asset where ror looks for a download, saying where it came from."""
    binary, meta, refused = paths(asset_id)
    os.makedirs(os.path.dirname(binary), exist_ok=True)
    for path, data in ((binary, content), (meta, json.dumps({
        "uri": "rbxassetid://" + asset_id, "fetched_at": int(time.time()),
        "source_host": "studio (tools/asset_pull.py)", "size": len(content), "kind": kind,
    }).encode())):
        with open(path + ".tmp", "wb") as f:
            f.write(data)
        os.replace(path + ".tmp", path)
    if os.path.exists(refused):
        os.remove(refused)


def kept() -> dict[str, dict]:
    out = {}
    for meta in glob.glob(os.path.join(ASSETS, "*", "*.json")):
        try:
            with open(meta, encoding="utf-8") as f:
                record = json.load(f)
        except (OSError, ValueError):
            continue
        match = re.fullmatch(r"rbxassetid://(\d+)", record.get("uri", ""))
        if match and os.path.isfile(meta[:-5] + ".bin"):
            out[match.group(1)] = record
    return out


# An asset's id in what ror says is missing. It names an asset as the file does: rbxassetid://N, or the web
# addresses avatars use (http://www.roblox.com/asset/?id=N, https://assetdelivery.roblox.com/v1/asset/?id=N). All of
# them are the one asset to ror, kept under rbxassetid://N.
ASSET_ID = re.compile(r"(?:rbxassetid://|/asset/?[?](?:[^ :]*&)?id=)([0-9]+)", re.I)


def named(lines: list[str], found: dict[str, str], fallback: str = ""):
    for line in lines:
        for match in ASSET_ID.finditer(line):
            found.setdefault(match.group(1), line[:match.start()].rstrip(" :")[:80] or fallback)


def wanted(files: list[str]) -> dict[str, str]:
    """Every asset id ror can't load for `files`, with the first thing that names it."""
    found: dict[str, str] = {}
    work = tempfile.mkdtemp(prefix="shark-evolution-pull-")
    for file in files:
        # A recording: what the run made or put on later only shows at its moment, so look at a few moments of it
        # through the camera the game had, as tools/ror_shots.py draws it.
        folder = os.path.dirname(file)
        if os.path.basename(file) == "scene.rbxm" and os.path.isfile(os.path.join(folder, "playback.json")):
            import ror_shots

            with open(os.path.join(folder, "camera.json"), encoding="utf-8") as f:
                track = json.load(f)
            last = track[-1]["at"] if track else 0.0
            for share in (0.2, 0.4, 0.6, 0.8, 0.97):
                out = os.path.join(work, "moment-%d" % round(share * 100))
                subprocess.run([ror_path.find(), "render", file, "--playback", os.path.join(folder, "playback.json"),
                                "--time", repr(round(last * share, 3)), "--camera",
                                json.dumps(ror_shots.camera_at(track, last * share)), "--size", "64x64", "--out", out],
                               capture_output=True, text=True, encoding="utf-8", errors="replace", env=ror_path.env())
                try:
                    with open(os.path.join(out, "summary.json"), encoding="utf-8") as f:
                        missing = (json.load(f).get("stats") or {}).get("missing") or []
                except (OSError, ValueError):
                    missing = []
                named(missing, found)
            continue
        out = os.path.join(work, os.path.basename(file))
        subprocess.run([ror_path.find(), "render", file, "--views", "front", "--size", "64x64", "--out", out],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=ror_path.env())
        try:
            with open(os.path.join(out, "summary.json"), encoding="utf-8") as f:
                missing = (json.load(f).get("stats") or {}).get("missing") or []
        except (OSError, ValueError):
            print("ror drew nothing for %s" % file)
            continue
        named(missing, found, file)
    return found


def main(argv: list[str]):
    have = kept()
    if "--list" in argv:
        kinds: dict[str, int] = {}
        for record in have.values():
            kinds[record["kind"].split()[0]] = kinds.get(record["kind"].split()[0], 0) + 1
        size = sum(r["size"] for r in have.values())
        print("%d assets kept in %s (%s), %.1f MB" % (len(have), ASSETS, ", ".join("%d %s" % (n, k) for k, n in sorted(kinds.items())), size / 1e6))
        return
    again = "--again" in argv
    files = [os.path.abspath(a) for a in argv[1:] if not a.startswith("--")]
    if not files:
        files = sorted(glob.glob(os.path.join(PLACE, "*.rbxm")))
        # the place whole as well: its materials' maps are only asked for by the parts that wear them
        files += [PLACE + ".rbxl"] if os.path.isfile(PLACE + ".rbxl") else []
        if not files:
            sys.exit("No saved place at %s: see wiki/systems/offline-tools.md (tools/place_split.luau)" % PLACE)
    from studio import MCP

    # ror names one missing thing a part: a mesh first, and its colour map only once the mesh is here. So ask again
    # until a pass names nothing new.
    done = failed = 0
    started = time.time()
    tried: set[str] = set()
    with MCP() as studio:
        for round_ in range(1, 6):
            want = wanted(files)
            todo = [i for i in want if i not in tried and (i not in have or (again and round_ == 1))]
            print("pass %d: %d assets named, %d to read from Studio" % (round_, len(want), len(todo)), flush=True)
            if not todo:
                break
            for asset_id in todo:
                tried.add(asset_id)
                kind, raw = pull(studio, asset_id)
                if kind == "error":
                    failed += 1
                    print("  %s  not read: %s  (%s)" % (asset_id, str(raw)[:200], want[asset_id][:80]), flush=True)
                    continue
                if kind == "mesh":
                    keep(asset_id, file_mesh(raw), "mesh v4.00")  # type: ignore[arg-type]
                else:
                    keep(asset_id, png(raw), "png")  # type: ignore[arg-type]
                have[asset_id] = {}
                done += 1
                if done % 40 == 0:
                    print("  %d read, %.0f s" % (done, time.time() - started), flush=True)
    print("%d read from Studio in %.0f s, %d not read; kept in %s" % (done, time.time() - started, failed, ASSETS))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv)
