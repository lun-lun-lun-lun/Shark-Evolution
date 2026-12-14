"""Keeps real avatars on this PC for offline sessions to ride the sharks, built by an open Studio.

    SE_STUDIO_NAME=Test1 python tools/avatar_pull.py          the developer's own avatar and a dummy, each as R6 and R15
    SE_STUDIO_NAME=Test1 python tools/avatar_pull.py dummy    only the dummy (or: mine)
    python tools/avatar_pull.py --list                        what's kept, with no Studio

Offline there's no Roblox to ask for an avatar, so ree hands the game a rig of plain blocks. That shows a pose, but
not how it sits on real proportions, clothes and accessories. Studio is already signed in as the developer, and in
edit mode it will build any avatar the way a server does (the same two calls RiderService makes) and serialise it. So
this asks Studio (through its MCP server, as the other tools do) for:

- mine: the signed-in developer's avatar as it is on the website, forced into each rig as Studio's DevRiderRig does;
- dummy: Roblox's default avatar (an empty HumanoidDescription) in the classic yellow, blue and green, so limbs read
  apart. It's the same for everybody, so a review that shouldn't depend on one person's avatar uses it.

Each is written to .cache/avatars/<who>-<rig>.rbxm, exactly as Studio serialised it. tools/offline.py hands them to
the session, where Players:CreateHumanoidModelFromDescriptionAsync gives the game a copy (our ree's
Context.SetAvatar; SE_OFFLINE_AVATAR or --avatar picks mine, dummy or block). Then tools/asset_pull.py reads the
meshes and images they wear out of Studio for ror to draw them with.

The models are never parented into the place: nothing in it changes, nothing is uploaded and nothing leaves this PC.
It needs a Studio window in edit mode and Python 3.14 (its zstd).
"""
from __future__ import annotations

import base64
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

ROOT = os.path.dirname(HERE)
AVATARS = os.path.join(ROOT, ".cache", "avatars")
WHO = ("mine", "dummy")
RIGS = ("R6", "R15")

# Runs in Studio's edit mode. The answer, base64 of zstd of the serialised model, stays in _G.__sharkPull and is
# handed over a slice at a time (tools/asset_pull.py says why).
BUILD = """
local Players = game:GetService("Players")
local EncodingService = game:GetService("EncodingService")
local HttpService = game:GetService("HttpService")
local who, rig = "%s", "%s"
local ok, why = pcall(function()
	local description
	if who == "mine" then
		local id = game:GetService("StudioService"):GetUserId()
		if id <= 0 then
			error("Studio isn't signed in")
		end
		description = Players:GetHumanoidDescriptionFromUserIdAsync(id)
	else
		description = Instance.new("HumanoidDescription")
		local yellow, blue, green = Color3.fromRGB(245, 205, 48), Color3.fromRGB(13, 105, 172), Color3.fromRGB(164, 189, 71)
		description.HeadColor, description.LeftArmColor, description.RightArmColor = yellow, yellow, yellow
		description.TorsoColor = blue
		description.LeftLegColor, description.RightLegColor = green, green
	end
	local model = Players:CreateHumanoidModelFromDescriptionAsync(description, Enum.HumanoidRigType[rig])
	model.Name = who .. "-" .. rig
	-- An R15 head is a mesh on Roblox. If Studio won't open it for reading (it only opens the place's creator's own
	-- assets, and Roblox's default head isn't one), nothing offline could draw it, so Roblox's classic head from
	-- Studio's own files stands in, with the classic face: the same outline, and it says so below.
	local standIn = false
	local head = model:FindFirstChild("Head")
	if head and head:IsA("MeshPart") then
		local AssetService = game:GetService("AssetService")
		local readable, mesh = pcall(function() return AssetService:CreateEditableMeshAsync(Content.fromUri(head.MeshId)) end)
		if readable and mesh then
			mesh:Destroy()
		else
			local made, classic = pcall(function()
				return AssetService:CreateMeshPartAsync(Content.fromUri("rbxasset://avatar/heads/head.mesh"))
			end)
			if made and classic then
				local size = head.Size
				head:ApplyMesh(classic)
				head.Size = size
				head.TextureID = ""
				local face = Instance.new("Decal")
				face.Name = "face"
				face.Texture = "rbxasset://textures/face.png"
				face.Parent = head
				classic:Destroy()
				standIn = true
			end
		end
	end
	-- Classic clothing is an image. One Studio won't open (a marketplace item somebody else made) can't be read for
	-- ror, and ror dresses an R6 body only when every template it wears loads. So what can't be read comes off here,
	-- and is named below: the rest is still worn.
	local off = {}
	for _, c in model:GetChildren() do
		local template = if c:IsA("Shirt") then c.ShirtTemplate elseif c:IsA("Pants") then c.PantsTemplate
			elseif c:IsA("ShirtGraphic") then c.Graphic else nil
		if template and template ~= "" then
			local readable, image = pcall(function()
				return game:GetService("AssetService"):CreateEditableImageAsync(Content.fromUri(template))
			end)
			if readable and image then
				image:Destroy()
			else
				table.insert(off, c.ClassName .. " " .. (string.match(template, "%%d+$") or template))
				c:Destroy()
			end
		end
	end
	local data = game:GetService("SerializationService"):SerializeInstancesAsync({ model })
	local parts, worn = 0, {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			parts += 1
		elseif d:IsA("Accessory") or d:IsA("Shirt") or d:IsA("Pants") or d:IsA("ShirtGraphic") then
			table.insert(worn, d.ClassName)
		end
	end
	local size = model:GetExtentsSize()
	model:Destroy()
	local z = EncodingService:CompressBuffer(data, Enum.CompressionAlgorithm.Zstd, 3)
	_G.__sharkPull = buffer.tostring(EncodingService:Base64Encode(z))
	return { length = #_G.__sharkPull, bytes = buffer.len(data), parts = parts, worn = worn, height = size.Y, standIn = standIn, off = off }
end)
return HttpService:JSONEncode(if ok then why else { error = tostring(why) })
"""


def path(who: str, rig: str) -> str:
    return os.path.join(AVATARS, "%s-%s.rbxm" % (who, rig))


def found(choice: str = "") -> tuple[str, dict[str, str]]:
    """Which avatars an offline session rides as: (who, {rig: file}). `choice` is mine, dummy or block; with none,
    the developer's own if it's kept, else the dummy, else ree's blocks."""
    for who in ([choice] if choice else list(WHO)):
        files = {rig: path(who, rig) for rig in RIGS if os.path.isfile(path(who, rig))}
        if who in WHO and files:
            return who, files
    return "block", {}


def main(argv: list[str]):
    if "--list" in argv:
        who, files = found()
        for name in WHO:
            for rig in RIGS:
                file = path(name, rig)
                print("%-10s %s" % (name + "-" + rig, "%d bytes" % os.path.getsize(file) if os.path.isfile(file) else "not kept"))
        print("offline sessions ride as: " + who)
        return
    from compression import zstd  # Python 3.14

    import asset_pull
    from studio import MCP

    asked = [a for a in argv[1:] if a in WHO] or list(WHO)
    os.makedirs(AVATARS, exist_ok=True)
    written = []
    with MCP() as studio:
        for who in asked:
            for rig in RIGS:
                reply = studio.run(BUILD % (who, rig), "Edit", timeout=300)
                try:
                    result = json.loads(reply[reply.index("{"):reply.rindex("}") + 1])
                except ValueError:
                    result = {"error": reply[:200]}
                if "error" in result:
                    print("%s-%s  not built: %s" % (who, rig, result["error"]))
                    continue
                text = ""
                while len(text) < result["length"]:
                    piece = studio.run(asset_pull.SLICE % (len(text) + 1, len(text) + asset_pull.PIECE), "Edit", timeout=300)
                    if not piece:
                        break
                    text += piece
                studio.run(asset_pull.CLEAR, "Edit")
                data = zstd.decompress(base64.b64decode(text))
                if len(data) != result["bytes"]:
                    print("%s-%s  Studio's answer came back short (%d of %d bytes)" % (who, rig, len(data), result["bytes"]))
                    continue
                with open(path(who, rig), "wb") as f:
                    f.write(data)
                written.append(path(who, rig))
                print("%s-%s  %d parts, wearing %s; %d bytes%s%s" % (
                    who, rig, result["parts"], ", ".join(result["worn"]) or "nothing", len(data),
                    "; Roblox's classic head stands in for its head, which Studio won't open" if result.get("standIn") else "",
                    "; NOT worn, Studio won't open it for reading: " + ", ".join(result["off"]) if result.get("off") else ""))
    if written:
        # what they wear, for ror
        asset_pull.main(["asset_pull.py"] + written)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv)
