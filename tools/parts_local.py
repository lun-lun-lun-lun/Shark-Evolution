"""Tries parts meshes in Roblox with NOTHING uploaded (wiki/systems/sections-and-skeletons.md, AGENTS.md "Uploading to Roblox").

It plays the open place, builds each mesh in the client with an EditableMesh from local data, gives it its real colour map from a file put
for the moment in Studio's own content folder (removed afterwards), and puts it in ReplicatedStorage.PartMeshes, where the game's own
CarcassLooks draws from. None of it is saved or leaves this machine, and it lasts only as long as the play session.

    python tools/parts_local.py shots lemon-shark great-white ...    specimens at each stage of being torn, shot to tools/shots/local/
    python tools/parts_local.py bite lemon-shark ...                 spawns and bites each, reading what the game draws
    python tools/parts_local.py play lemon-shark ...                 builds them, then stays connected so you can play and bite them yourself

SE_STUDIO_NAME picks the Studio window, whose scripts have to be current (prototypes/map/tools/game.py). Differences from a real import:
it runs one client's copy only, bones aren't rotated, and an EditableMesh may not cost what an imported mesh does, so it says nothing about
draw calls or phones. Roblox caps the EditableMeshes one client can hold, so give it about eight big models at a time.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from eat_playtest import Driver, payload, wait_until  # noqa: E402
from studio import Studio, script_errors  # noqa: E402

MODELS = os.path.join(ROOT, "art", "models")
SHOTS = os.path.join(HERE, "shots", "local")
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
ME = 'game:GetService("Players").LocalPlayer'

BUILD = r"""
local AS = game:GetService("AssetService")
local H = game:GetService("HttpService")
local RS = game:GetService("ReplicatedStorage")
local d = H:JSONDecode([==[%s]==])
local texture = %s
local mesh = AS:CreateEditableMesh({ SkinningEnabled = true })
local vid = table.create(#d.verts // 3)
for i = 1, #d.verts, 3 do
	vid[#vid + 1] = mesh:AddVertex(Vector3.new(d.verts[i], d.verts[i + 1], d.verts[i + 2]))
end
local bid = {}
for k, b in d.bones do
	bid[k] = mesh:AddBone({ Name = b.n, CFrame = CFrame.new(b.h[1], b.h[2], b.h[3]), Virtual = false })
end
for k, b in d.bones do
	if b.p >= 0 then mesh:SetBoneParent(bid[k], bid[b.p + 1]) end
end
for i, v in vid do
	mesh:SetVertexBones(v, { bid[d.vb[i] + 1] })
	mesh:SetVertexBoneWeights(v, { 1 })
end
local uid = table.create(#d.uvs // 2)
for i = 1, #d.uvs, 2 do uid[#uid + 1] = mesh:AddUV(Vector2.new(d.uvs[i], d.uvs[i + 1])) end
local nid = table.create(#d.normals // 3)
for i = 1, #d.normals, 3 do nid[#nid + 1] = mesh:AddNormal(Vector3.new(d.normals[i], d.normals[i + 1], d.normals[i + 2])) end
local t = d.tris
for i = 1, #t, 7 do
	local f = mesh:AddTriangle(vid[t[i] + 1], vid[t[i + 1] + 1], vid[t[i + 2] + 1])
	mesh:SetFaceUVs(f, { uid[t[i + 3] + 1], uid[t[i + 4] + 1], uid[t[i + 5] + 1] })
	local n = nid[t[i + 6] + 1]
	mesh:SetFaceNormals(f, { n, n, n })
end
local part = AS:CreateMeshPartAsync(Content.fromObject(mesh))
part.Name = d.name .. "_parts"
part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
part.Material = Enum.Material.SmoothPlastic
part.Color = Color3.new(1, 1, 1)
part.TextureContent = Content.fromUri("rbxasset://textures/" .. texture)
-- Bones as an import leaves them: under the part, nested, named for the mesh's.
local inst = {}
for k, b in d.bones do
	local bone = Instance.new("Bone")
	bone.Name = b.n
	local at = Vector3.new(b.h[1], b.h[2], b.h[3])
	if b.p >= 0 then
		local up = d.bones[b.p + 1].h
		at -= Vector3.new(up[1], up[2], up[3])
	end
	bone.CFrame = CFrame.new(at)
	inst[k] = bone
end
for k, b in d.bones do
	inst[k].Parent = if b.p >= 0 then inst[b.p + 1] else part
end
local model = Instance.new("Model")
model.Name = d.name
part.Parent = model
local folder = RS:FindFirstChild("PartMeshes")
if not folder then
	folder = Instance.new("Folder")
	folder.Name = "PartMeshes"
	folder.Parent = RS
end
-- In place of any imported one, on this client, for this play session.
local imported = folder:FindFirstChild(d.name)
if imported then
	imported:Destroy()
end
model.Parent = folder
return H:JSONEncode({ name = d.name, triangles = #t // 7, size = tostring(part.Size) })
"""

STAGE = r"""
-- One specimen, at one stage: the named chunks' bones far away, the skull with them until the head has gone, and the rings bent.
local RS = game:GetService("ReplicatedStorage")
local folder = workspace:FindFirstChild("LocalSpecimens")
if folder then folder:ClearAllChildren() else
	folder = Instance.new("Folder"); folder.Name = "LocalSpecimens"; folder.Parent = workspace
end
local m = RS.PartMeshes:FindFirstChild(%s):Clone()
local part = m:FindFirstChildWhichIsA("BasePart", true)
-- In the air above the water, where the light's plain and nothing hides it.
local at = Vector3.new(%f, part.Size.Y / 2 + %f, %f)
part.CFrame = CFrame.new(at)
m.Parent = folder
local bones = {}
for _, x in m:GetDescendants() do if x:IsA("Bone") then bones[x.Name] = x end end
local far = CFrame.new(0, -100000, 0)
for _, name in { %s } do bones[name].Transform = far end
local skull = %s
if skull and bones[skull] and not %s then bones[skull].Transform = far end
local rings = { %s }
for k, name in rings do
	local a = math.rad(%f) * (k / #rings) * math.sin(1.1 * k)
	if bones[name] then bones[name].Transform = CFrame.fromAxisAngle(Vector3.yAxis, a) end
end
local L = part.Size.Magnitude
game:GetService("RunService"):BindToRenderStep("LocalShot", Enum.RenderPriority.Last.Value + 1, function()
	local dir = Vector3.new(%f, %f, %f).Unit
	workspace.CurrentCamera.CFrame = CFrame.lookAt(at + dir * L * %f, at)
end)
return tostring(part.Size)
"""

HIDE = r"""
local p = %s
for _, g in p:WaitForChild("PlayerGui"):GetChildren() do
	if g:IsA("ScreenGui") then g.Enabled = false end
end
for _, m in workspace.Sharks:GetChildren() do
	if m:GetAttribute("OwnerUserId") == p.UserId then
		for _, x in m:GetDescendants() do
			if x:IsA("BasePart") then x.LocalTransparencyModifier = 1 end
		end
	end
end
return "hidden"
""" % ME

READ = r"""
local H = game:GetService("HttpService")
local f = workspace:FindFirstChild("FishLooks")
local out = {}
if f then
	for _, m in f:GetChildren() do
		if m:IsA("Model") and m:FindFirstChild("R01", true) then
			local parked, total = 0, 0
			for _, x in m:GetDescendants() do
				if x:IsA("Bone") then
					total += 1
					if x.Transform.Position.Magnitude > 1e4 then parked += 1 end
				end
			end
			local p = m:FindFirstChildWhichIsA("BasePart", true)
			table.insert(out, { name = m.Name, class = p and p.ClassName, parked = parked, bones = total })
		end
	end
end
return H:JSONEncode({ list = out })
"""


def content_textures() -> str:
    path = subprocess.run(
        ["powershell", "-NoProfile", "-Command", "(Get-Process RobloxStudioBeta | Select-Object -First 1).Path"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return os.path.join(os.path.dirname(path), "content", "textures")


def ensure_exports(names: list[str]):
    stale = []
    for name in names:
        build = os.path.join(MODELS, name, "build")
        data = os.path.join(build, name + "_parts_local.json")
        if not os.path.exists(data) or os.path.getmtime(data) < os.path.getmtime(os.path.join(build, name + "_parts.fbx")):
            stale.append(name)
    if stale:
        done = subprocess.run(
            [BLENDER, "-b", "--factory-startup", "--python", os.path.join(HERE, "parts_local_export.py"), "--"] + stale,
            capture_output=True, text=True,
        )
        for line in done.stdout.splitlines():
            if line.startswith("EXPORT") or "Error" in line:
                print(line, flush=True)
        for name in stale:
            if not os.path.exists(os.path.join(MODELS, name, "build", name + "_parts_local.json")):
                raise SystemExit("couldn't export " + name)


def data_text(name: str) -> str:
    with open(os.path.join(MODELS, name, "build", name + "_parts_local.json"), encoding="utf-8") as f:
        return f.read()


def luau_list(items) -> str:
    return ", ".join(json.dumps(i) for i in items)


def stages(info: dict) -> list[tuple[str, list[str], float, tuple[float, float, float]]]:
    """(label, chunks gone, bend degrees, camera direction), tearing from a random start as bites do."""
    chunks = list(info["chunks"])
    random.Random(3).shuffle(chunks)
    gone, share, marks = [], 0.0, {}
    for c in chunks:
        gone.append(c["b"])
        share += c["share"]
        for mark in (0.25, 0.6):
            if share >= mark and mark not in marks:
                marks[mark] = list(gone)
    every = [c["b"] for c in info["chunks"]]
    side, other, front = (1.0, 0.2, 0.05), (-1.0, 0.25, -0.15), (0.6, 0.25, -1.0)
    return [
        ("whole", [], 0.0, side),
        ("a quarter gone", marks.get(0.25, every[:1]), 0.0, side),
        ("a quarter gone, bent", marks.get(0.25, every[:1]), 14.0, other),
        ("over half gone", marks.get(0.6, every), 0.0, side),
        ("over half gone, other side", marks.get(0.6, every), 0.0, other),
        ("from the front", marks.get(0.6, every), 0.0, front),
        ("bones only", every, 0.0, side),
    ]


def run_shots(s: Studio, d: Driver, names: list[str]):
    os.makedirs(SHOTS, exist_ok=True)
    print(d.client(HIDE), flush=True)
    at = (0.0, 8.0, 0.0)
    for name in names:
        info = json.loads(data_text(name))
        print("=== " + name, flush=True)
        for k, (label, gone, bend, cam) in enumerate(stages(info)):
            head_gone = any(c["head"] and c["b"] in gone for c in info["chunks"])
            # What has a bone of its own waits out of sight until what holds it has gone, as in the game.
            waiting = [l["b"] for l in info.get("loose", []) if l["holder"] not in gone]
            s.run(STAGE % (json.dumps(name), at[0], at[1], at[2], luau_list(gone + waiting), json.dumps(info["skull"]) if info["skull"] else "nil", "true" if head_gone else "false",
                           luau_list(info["rings"]), bend, cam[0], cam[1], cam[2], 0.68), "Client")
            time.sleep(0.5)
            path = s.shot(os.path.join(SHOTS, "%s_%d.png" % (name, k)))
            print("  %-28s %d chunks gone  %s" % (label, len(gone), os.path.basename(path)), flush=True)
    d.client('game:GetService("RunService"):UnbindFromRenderStep("LocalShot") local f = workspace:FindFirstChild("LocalSpecimens") if f then f:Destroy() end return "done"')


def run_bites(s: Studio, d: Driver, names: list[str], length: float):
    from bite_playtest import bite, clear, held_one, spawn_near, wounded

    for name in names:
        print("=== " + name, flush=True)
        clear(d)
        d.dev("growth", "0")
        time.sleep(0.4)
        spawn_near(d, name + " 1", name)
        w = bite(d, name, length * 0.45)
        print("  held:", (w or {}).get("mask"), "gap", (w or {}).get("gap"), flush=True)
        last, end = None, time.time() + 16
        while time.time() < end:
            now = held_one(d) or next(iter(wounded(d)), None)
            if not now:
                print("  gone from the records", flush=True)
                break
            if now.get("mask") != last:
                last = now.get("mask")
                print("  mask %s, %.0f%% left, drawn %s" % (last, 100 * now.get("left", 0), (payload(d.client(READ)) or {}).get("list")), flush=True)
            time.sleep(0.15)


def main(argv: list[str]):
    mode = argv[0] if argv else "shots"
    names = argv[1:] or ["lemon-shark"]
    ensure_exports(names)
    textures = content_textures()
    copied = []
    texture_of = {}
    for name in names:
        # Named for its contents: Studio keeps a texture by its path for a while, and a redrawn map under the same name
        # came back as the old one on the new mesh's UVs (2026-11-06).
        source = os.path.join(MODELS, name, "build", name + "_parts_color.png")
        with open(source, "rb") as f:
            digest = hashlib.sha1(f.read()).hexdigest()[:10]
        texture_of[name] = "se_parts_%s_%s.png" % (name, digest)
        target = os.path.join(textures, texture_of[name])
        shutil.copyfile(source, target)
        copied.append(target)
    try:
        with Studio() as s:
            d = Driver(s)
            print(s.play(True), flush=True)
            try:
                me = wait_until(lambda: (lambda m: m if m.get("Length") and m.get("EatClass") else None)(d.mine()), 40, 1)
                d.user_id = me["userId"]
                for name in names:
                    answer = s.run(BUILD % (data_text(name), json.dumps(texture_of[name])), "Client")
                    print("built", answer[:200], flush=True)
                    if '"triangles"' not in answer:
                        # Roblox caps what EditableMeshes one client can hold: eight big models, 73,000 triangles, was
                        # fine on 2026-11-06, and the ninth came back nil.
                        raise SystemExit("couldn't build %s, most likely Roblox's budget for EditableMeshes: try fewer models at once" % name)
                if mode == "shots":
                    run_shots(s, d, names)
                elif mode == "bite":
                    run_bites(s, d, names, me["Length"])
                elif mode == "play":
                    print("Ready: nothing was uploaded. Play in the Studio window, and stop play there when you're done.", flush=True)
                    while "Edit" not in s.state().split("Current Studio Mode:")[-1].splitlines()[0]:
                        time.sleep(5)
                console = s.console()
                print("script errors:", script_errors(console)[:6], flush=True)
                print("offset warnings:", [line for line in console.splitlines() if "parts mesh sits" in line][:6], flush=True)
            finally:
                print(s.play(False), flush=True)
    finally:
        for path in copied:
            if os.path.exists(path):
                os.remove(path)
        print("removed %d temporary textures from Studio's content folder" % len(copied), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
