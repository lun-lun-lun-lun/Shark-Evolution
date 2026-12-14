"""Takes texture maps that do nothing out of the mesh templates in the open place (wiki/systems/rendering.md, Textures).

A SurfaceAppearance's metalness, roughness, normal and glow maps each cost as much memory as its colour map, and a
client holds them for as long as it holds the model. Some of the imported ones change nothing on screen:

- a metalness map that is black all over: no metal anywhere, which is what no map means;
- a normal map that is flat all over;
- with --near, a metalness map black but for a few pixels (--near-share of them at most, 0.5% by default);
- with --glow, a glow mask that is only the colour map's own brightness. The model pipeline wires the colour map into
  Blender's emission colour so its review renders glow, and Studio's importer turned that into a mask over the whole
  model: the model then lights itself all over, which no recipe asked for (a recipe's GLOW_PARTS are a few small
  parts). Clearing it changes how those models look in dark water, so it is asked for by name.

It reads every map's pixels in Studio (edit mode opens the creator's own images), so it judges what the place really
holds, not the files on disk. Nothing is uploaded and no image is changed: a cleared map's id is kept in an attribute
on its SurfaceAppearance (SlimMetalnessMap and so on), and --undo puts every one back. A game script can't set these
maps (that needs the Plugin capability), which is why this is a tool for Studio's edit mode and not something the
game does as it starts. Save the place afterwards to keep it; run it again after importing models.

    SE_STUDIO_NAME=Test1 python tools/slim_maps.py                    report only: what could go, and what it holds
    SE_STUDIO_NAME=Test1 python tools/slim_maps.py apply [--near] [--glow]
    SE_STUDIO_NAME=Test1 python tools/slim_maps.py --undo

Memory is counted as RGBA8 with mips (width x height x 4 x 4/3): what a PC holds. A phone holds a compressed form,
smaller, of the same maps.
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import Studio  # noqa: E402

FOLDERS = ["FishMeshes", "SharkMeshes", "PartMeshes", "HunterMeshes"]

# A level under this (of 255) is black: what a PNG's rounding and Roblox's own processing leave of a black map.
BLACK = 8
# A normal map this close to (128, 128, 255) everywhere is flat.
FLAT = 4
# A glow mask that follows the colour map's brightness this closely (a correlation) is that brightness and no mask: a
# real mask is white over a few parts and black elsewhere, whatever their colour.
GLOW_SAME = 0.9

# Every SurfaceAppearance under the template folders, with its maps' ids.
LIST = r"""
local H = game:GetService("HttpService")
local RS = game:GetService("ReplicatedStorage")
local out = {}
local function uri(sa, content)
	local ok, value = pcall(function()
		return sa[content].Uri
	end)
	return if ok and value then value else ""
end
for _, name in { %s } do
	local folder = RS:FindFirstChild(name)
	if folder then
		for _, d in folder:GetDescendants() do
			if d:IsA("SurfaceAppearance") then
				local top = d
				while top.Parent and top.Parent ~= folder do
					top = top.Parent
				end
				table.insert(out, {
					folder = name,
					model = top.Name,
					part = d.Parent and d.Parent.Name or "",
					colour = d.ColorMap,
					metalness = d.MetalnessMap,
					roughness = d.RoughnessMap,
					normal = d.NormalMap,
					glow = uri(d, "EmissiveMaskContent"),
					strength = d.EmissiveStrength,
					kept = {
						metalness = d:GetAttribute("SlimMetalnessMap"),
						normal = d:GetAttribute("SlimNormalMap"),
						glow = d:GetAttribute("SlimEmissiveMask"),
					},
				})
			end
		end
	end
end
return H:JSONEncode(out)
"""

# One image's numbers: its size, the least, most and mean of its red channel, the most any channel reaches, the share
# of pixels over BLACK, how far it is from a flat normal map, and (with a second id) how closely its red channel
# follows that image's brightness. Yields between images: a long run without a yield slows Studio's scripts down.
STATS = r"""
local AssetService = game:GetService("AssetService")
local H = game:GetService("HttpService")
local BLACK = %d
local asks = H:JSONDecode([==[%s]==])
local function open(id)
	local ok, image = pcall(function()
		return AssetService:CreateEditableImageAsync(Content.fromUri(id))
	end)
	if not ok or not image then
		return nil, tostring(image)
	end
	local size = image.Size
	local pixels = image:ReadPixelsBuffer(Vector2.zero, size)
	image:Destroy()
	return pixels, size
end
local out = {}
for _, ask in asks do
	local pixels, size = open(ask.id)
	if not pixels then
		table.insert(out, { id = ask.id, error = size })
	else
		local n = size.X * size.Y
		local least, most, sum, over, any, bend = 255, 0, 0, 0, 0, 0
		for i = 0, n - 1 do
			local r = buffer.readu8(pixels, i * 4)
			local g = buffer.readu8(pixels, i * 4 + 1)
			local b = buffer.readu8(pixels, i * 4 + 2)
			if r < least then
				least = r
			end
			if r > most then
				most = r
			end
			local top = math.max(r, g, b)
			if top > any then
				any = top
			end
			if top > BLACK then
				over += 1
			end
			sum += r
			local off = math.max(math.abs(r - 128), math.abs(g - 128), math.abs(b - 255))
			if off > bend then
				bend = off
			end
		end
		local row = { id = ask.id, width = size.X, height = size.Y, least = least, most = most, mean = sum / n, any = any, over = over / n, bend = bend }
		if ask.against and ask.against ~= "" then
			local other, otherSize = open(ask.against)
			if other and otherSize.X == size.X and otherSize.Y == size.Y then
				-- how closely the mask follows the colour map's brightness, as a correlation: the importer's mask is
				-- that brightness through a curve, so the two rise and fall together without being equal
				local sx, sy, sxx, syy, sxy, count = 0, 0, 0, 0, 0, 0
				for i = 0, n - 1, 3 do
					local x = 0.299 * buffer.readu8(other, i * 4) + 0.587 * buffer.readu8(other, i * 4 + 1) + 0.114 * buffer.readu8(other, i * 4 + 2)
					local y = buffer.readu8(pixels, i * 4)
					sx += x
					sy += y
					sxx += x * x
					syy += y * y
					sxy += x * y
					count += 1
				end
				local vx = sxx - sx * sx / count
				local vy = syy - sy * sy / count
				row.withColour = if vx > 0 and vy > 0 then (sxy - sx * sy / count) / math.sqrt(vx * vy) else 0
			elseif other then
				row.withColour = -2
			end
		end
		table.insert(out, row)
	end
	task.wait()
end
return H:JSONEncode(out)
"""

# Clears (or, undoing, restores) maps by id. `plan` is { property = { id = true } }; glow is cleared where both the
# mask's and the colour map's ids are in the plan together.
APPLY = r"""
local H = game:GetService("HttpService")
local RS = game:GetService("ReplicatedStorage")
local UNDO = %s
local plan = H:JSONDecode([==[%s]==])
local changed = { metalness = 0, normal = 0, glow = 0, back = 0 }
for _, name in { %s } do
	local folder = RS:FindFirstChild(name)
	if folder then
		for _, d in folder:GetDescendants() do
			if d:IsA("SurfaceAppearance") then
				if UNDO then
					local metalness = d:GetAttribute("SlimMetalnessMap")
					if metalness then
						d.MetalnessMap = metalness
						d:SetAttribute("SlimMetalnessMap", nil)
						changed.back += 1
					end
					local normal = d:GetAttribute("SlimNormalMap")
					if normal then
						d.NormalMap = normal
						d:SetAttribute("SlimNormalMap", nil)
						changed.back += 1
					end
					local glow = d:GetAttribute("SlimEmissiveMask")
					if glow then
						d.EmissiveMaskContent = Content.fromUri(glow)
						d:SetAttribute("SlimEmissiveMask", nil)
						changed.back += 1
					end
				else
					if d.MetalnessMap ~= "" and plan.metalness[d.MetalnessMap] then
						d:SetAttribute("SlimMetalnessMap", d.MetalnessMap)
						d.MetalnessMap = ""
						changed.metalness += 1
					end
					if d.NormalMap ~= "" and plan.normal[d.NormalMap] then
						d:SetAttribute("SlimNormalMap", d.NormalMap)
						d.NormalMap = ""
						changed.normal += 1
					end
					local ok, glow = pcall(function()
						return d.EmissiveMaskContent.Uri
					end)
					if ok and glow and glow ~= "" and plan.glow[glow .. "|" .. d.ColorMap] then
						d:SetAttribute("SlimEmissiveMask", glow)
						d.EmissiveMaskContent = Content.none
						changed.glow += 1
					end
				end
			end
		end
	end
end
return H:JSONEncode(changed)
"""


def megabytes(width: int, height: int) -> float:
    return width * height * 4 * 4 / 3 / 1048576


def payload(text: str):
    """The JSON in a reply from Studio's MCP server, which may put other lines round it."""
    for opener, closer in (("[", "]"), ("{", "}")):
        a, b = text.find(opener), text.rfind(closer)
        if a >= 0 and b > a:
            try:
                return json.loads(text[a:b + 1])
            except json.JSONDecodeError:
                continue
    raise SystemExit("no answer from Studio: " + text[:400])


def gather(s) -> tuple[list[dict], dict[str, dict]]:
    """Every SurfaceAppearance's maps, and every map's numbers by id (a glow mask's under its id and its colour map's)."""
    quoted = ", ".join('"%s"' % name for name in FOLDERS)
    looks = payload(s.run(LIST % quoted, "Edit"))
    asks: dict[str, dict] = {}
    for look in looks:
        for kind in ("metalness", "roughness", "normal"):
            if look[kind]:
                asks.setdefault(look[kind], {"id": look[kind]})
        if look["glow"]:
            key = look["glow"] + "|" + look["colour"]
            asks.setdefault(key, {"id": look["glow"], "against": look["colour"]})
    stats: dict[str, dict] = {}
    keys = list(asks)
    # A few at a time: a reply is cut off at about 100,000 characters, and each image takes a moment to open.
    for start in range(0, len(keys), 12):
        chunk = keys[start:start + 12]
        rows = payload(s.run(STATS % (BLACK, json.dumps([asks[k] for k in chunk])), "Edit", timeout=600))
        for key, row in zip(chunk, rows):
            stats[key] = row
        print("  read %d of %d maps" % (min(start + 12, len(keys)), len(keys)), flush=True)
    return looks, stats


def judge(looks: list[dict], stats: dict[str, dict], near_share: float):
    """What each map is: a list of (kind, verdict, look, numbers). Verdicts: black, near, flat, glow-is-colour, or keep."""
    found = []
    for look in looks:
        for kind in ("metalness", "normal", "roughness"):
            ref = look[kind]
            if not ref:
                continue
            row = stats.get(ref, {})
            if "error" in row or not row:
                found.append((kind, "unread", look, row))
            elif kind == "metalness" and row["any"] <= BLACK:
                found.append((kind, "black", look, row))
            elif kind == "metalness" and row["over"] <= near_share:
                found.append((kind, "near", look, row))
            elif kind == "normal" and row["bend"] <= FLAT:
                found.append((kind, "flat", look, row))
            else:
                found.append((kind, "keep", look, row))
        if look["glow"]:
            row = stats.get(look["glow"] + "|" + look["colour"], {})
            if "error" in row or not row:
                found.append(("glow", "unread", look, row))
            elif row.get("withColour", -2) >= GLOW_SAME:
                found.append(("glow", "glow-is-colour", look, row))
            else:
                found.append(("glow", "keep", look, row))
    return found


def report(found, taking: set[str]):
    total = {"black": 0.0, "near": 0.0, "flat": 0.0, "glow-is-colour": 0.0, "keep": 0.0}
    seen: set[str] = set()
    print("%-11s %-24s %-10s %-10s %-15s %s" % ("folder", "model", "map", "pixels", "verdict", "numbers"))
    for kind, verdict, look, row in sorted(found, key=lambda f: (f[1] == "keep", f[0], f[2]["folder"], f[2]["model"])):
        if verdict == "unread":
            print("%-11s %-24s %-10s %-10s %-15s %s" % (look["folder"], look["model"], kind, "?", "not read", row.get("error", "")))
            continue
        size = "%dx%d" % (row["width"], row["height"])
        if kind == "glow":
            numbers = "mean %.0f, follows its colour map's brightness %.2f" % (row["mean"], row.get("withColour", -2))
        elif kind == "normal":
            numbers = "at most %d from flat" % row["bend"]
        else:
            numbers = "mean %.1f, most %d, %.3f%% over black" % (row["mean"], row["any"], row["over"] * 100)
        mark = "  <- goes" if verdict in taking else ""
        print("%-11s %-24s %-10s %-10s %-15s %s%s" % (look["folder"], look["model"], kind, size, verdict, numbers, mark))
        # an image shared by several models is held once
        ref = (look["glow"] if kind == "glow" else look[kind])
        if ref not in seen:
            seen.add(ref)
            total[verdict] += megabytes(row["width"], row["height"])
    print()
    for verdict, label in (("black", "black metalness maps"), ("flat", "flat normal maps"),
                           ("near", "metalness maps black but for a few pixels (--near)"),
                           ("glow-is-colour", "glow masks that are the colour map's brightness (--glow)"),
                           ("keep", "maps that do something")):
        print("  %-58s %7.1f MB%s" % (label, total[verdict], "  <- goes" if verdict in taking else ""))
    return total


def main(argv: list[str]):
    undo = "--undo" in argv
    apply = "apply" in argv
    near = "--near" in argv
    glow = "--glow" in argv
    near_share = 0.005
    if "--near-share" in argv:
        near_share = float(argv[argv.index("--near-share") + 1])
    quoted = ", ".join('"%s"' % name for name in FOLDERS)
    with Studio(os.environ.get("SE_STUDIO_NAME", "SharkEvolution")) as s:
        state = s.state()
        if "Edit" not in state.split("Current Studio Mode:")[-1].splitlines()[0]:
            raise SystemExit("Studio isn't in edit mode: " + state)
        if undo:
            print(s.run(APPLY % ("true", "{}", quoted), "Edit"))
            print("Every cleared map is back. Save the place to keep it.")
            return
        looks, stats = gather(s)
        found = judge(looks, stats, near_share)
        taking = {"black", "flat"} | ({"near"} if near else set()) | ({"glow-is-colour"} if glow else set())
        report(found, taking if apply else set())
        if not apply:
            print("\nNothing changed. `apply` clears the black and flat ones; --near and --glow the others.")
            return
        plan: dict[str, dict] = {"metalness": {}, "normal": {}, "glow": {}}
        for kind, verdict, look, _ in found:
            if verdict not in taking:
                continue
            if kind == "glow":
                plan["glow"][look["glow"] + "|" + look["colour"]] = True
            elif kind in plan:
                plan[kind][look[kind]] = True
        print(s.run(APPLY % ("false", json.dumps(plan), quoted), "Edit"))
        print("Save the place to keep it. --undo puts every one back.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
