"""Tags each loose prop part in the open place with the prop it belongs to: a `Prop` number attribute, counting from 1
within its kind in build/props.json's order. The game gathers a prop's parts into one breakable thing by that tag
(src/server/Break/BreakPrefab.luau), whatever order the place hands its parts over in.

    python tools/tag_props.py          tag the open place (edit mode)
    python tools/tag_props.py check    change nothing: say how the tags would fall
    python tools/tag_props.py undo     take the tags off again

Why: the builder leaves every prop's parts loose in one folder per kind, and the game used to tell props apart by the
order of a folder's children, which is the order they were built in for a place opened from a file. A place opened
from Roblox with Team Create on (Test1, 2026-11-12) hands them over in another order, and every prop came out as
parts of several. A map built from now on is tagged as it's built (builder/Build.luau); this tags one built before.

How: a part belongs to the prop of its kind whose spot in props.json is nearest across the ground; where a kind is
always built from the same number of parts (BreakConfig's `parts`), nearest first, and no prop takes more than that
many. Nothing here reads the order of a folder's children: parts are sorted by where they are first.

`check` and a tagging both print, per kind: its props and parts, the farthest any part is from its prop's spot, how
many parts the old walk in child order would group otherwise (0 in a place opened from a file means the tags are the
build's own grouping there), and two sums, of the tags' grouping and of the child-order grouping, that depend only on
where the parts are. The tags' sum in one place equal to the child-order sum of the same map opened from a file says
the tags there are the build's grouping.
"""
from __future__ import annotations

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.path.normpath(os.path.join(ROOT, "..", ".."))
sys.path.insert(0, HERE)

from studio import Studio  # noqa: E402

KIND = re.compile(r'^\s*([a-z_]+) = kind\(([^)]*)\)', re.M)


def rules() -> dict[str, tuple[int, float]]:
    """Each breakable kind's (parts, link) from BreakConfig: 0 where it has none."""
    with open(os.path.join(REPO, "src", "shared", "Break", "BreakConfig.luau"), encoding="utf-8") as f:
        text = f.read()
    out = {}
    for name, args in KIND.findall(text):
        fields = [a.strip() for a in args.split(",")]
        parts = fields[5] if len(fields) > 5 else "nil"
        link = fields[6] if len(fields) > 6 else "nil"
        out[name] = (0 if parts == "nil" else int(parts), 0.0 if link == "nil" else float(link))
    return out


def code(mode: str) -> str:
    with open(os.path.join(ROOT, "build", "props.json"), encoding="utf-8") as f:
        props = json.load(f)
    origins: dict[str, list[str]] = {}
    for prop in props:
        origins.setdefault(prop["k"], []).append("{%r,%r}" % (prop["p"][0], prop["p"][2]))
    kinds = rules()
    lines = ["local ORIGINS = {"]
    for kind, spots in sorted(origins.items()):
        lines.append("\t[%r] = {%s}," % (kind, ",".join(spots)))
    lines.append("}")
    lines.append("local RULES = {")
    for kind, (parts, link) in sorted(kinds.items()):
        lines.append("\t[%r] = {%d, %r}," % (kind, parts, link))
    lines.append("}")
    lines.append("local MODE = %r" % mode)
    lines.append(BODY)
    return "\n".join(lines)


BODY = r"""
local map = workspace:FindFirstChild("Map")
local props = map and map:FindFirstChild("Props")
if not props then
	return "no Map.Props in this place"
end

local function key(part)
	local p = part.Position
	return string.format("%.2f,%.2f,%.2f", p.X, p.Y, p.Z)
end

-- A sum of a grouping that depends only on where its parts are: each group's sorted places, hashed, added up.
local function sumOf(groups)
	local total = 0
	for _, group in groups do
		local names = {}
		for _, part in group do
			table.insert(names, key(part))
		end
		table.sort(names)
		local text = table.concat(names, ";")
		local hash = 7
		for i = 1, #text do
			hash = (hash * 31 + string.byte(text, i)) % 2147483629
		end
		total = (total + hash) % 2147483629
	end
	return total
end

local out = {}
local tagged, kindsDone, trouble = 0, 0, 0
local folders = props:GetChildren()
table.sort(folders, function(a, b)
	return a.Name < b.Name
end)
for _, folder in folders do
	if not folder:IsA("Folder") then
		continue
	end
	local inOrder = {}
	for _, child in folder:GetChildren() do
		if child:IsA("BasePart") then
			table.insert(inOrder, child)
		end
	end
	if MODE == "undo" then
		for _, part in inOrder do
			if part:GetAttribute("Prop") ~= nil then
				part:SetAttribute("Prop", nil)
				tagged += 1
			end
		end
		continue
	end
	local origins = ORIGINS[folder.Name]
	if not origins then
		if #inOrder > 0 then
			table.insert(out, string.format("%-15s %4d parts, and no prop of that kind in props.json: left alone", folder.Name, #inOrder))
			trouble += 1
		end
		continue
	end
	local rule = RULES[folder.Name] or { 0, 0 }
	local parts = table.clone(inOrder)
	table.sort(parts, function(a, b)
		local p, q = a.Position, b.Position
		if p.X ~= q.X then
			return p.X < q.X
		elseif p.Z ~= q.Z then
			return p.Z < q.Z
		elseif p.Y ~= q.Y then
			return p.Y < q.Y
		end
		return a.Size.Magnitude < b.Size.Magnitude
	end)

	-- Which prop each part is of.
	local owner = table.create(#parts, 0)
	local have = table.create(#origins, 0)
	local farthest = 0
	if rule[1] > 0 then
		local pairs = {}
		for i, part in parts do
			local p = part.Position
			for j, o in origins do
				table.insert(pairs, { math.sqrt((p.X - o[1]) ^ 2 + (p.Z - o[2]) ^ 2), i, j })
			end
		end
		table.sort(pairs, function(a, b)
			if a[1] ~= b[1] then
				return a[1] < b[1]
			elseif a[2] ~= b[2] then
				return a[2] < b[2]
			end
			return a[3] < b[3]
		end)
		for _, pair in pairs do
			if owner[pair[2]] == 0 and have[pair[3]] < rule[1] then
				owner[pair[2]] = pair[3]
				have[pair[3]] += 1
				farthest = math.max(farthest, pair[1])
			end
		end
	else
		for i, part in parts do
			local p = part.Position
			local best, bestGap = 0, math.huge
			for j, o in origins do
				local gap = math.sqrt((p.X - o[1]) ^ 2 + (p.Z - o[2]) ^ 2)
				if gap < bestGap then
					best, bestGap = j, gap
				end
			end
			owner[i] = best
			have[best] += 1
			farthest = math.max(farthest, bestGap)
		end
	end
	local ownerOf = {}
	local byTag = {}
	local unowned = 0
	for i, part in parts do
		ownerOf[part] = owner[i]
		if owner[i] == 0 then
			unowned += 1
		else
			byTag[owner[i]] = byTag[owner[i]] or {}
			table.insert(byTag[owner[i]], part)
		end
	end
	local empty, wrongCount = 0, 0
	for j = 1, #origins do
		if have[j] == 0 then
			empty += 1
		elseif rule[1] > 0 and have[j] ~= rule[1] then
			wrongCount += 1
		end
	end

	-- The old walk in child order (BreakPrefab's rule before the tags), to set beside it.
	local byOrder = {}
	local orderOf = {}
	local group, first = nil, Vector3.zero
	for _, part in inOrder do
		local at = part.Position
		if group then
			local across = Vector3.new(at.X - first.X, 0, at.Z - first.Z).Magnitude
			local full = if rule[1] > 0 then #group >= rule[1] else across > (if rule[2] > 0 then rule[2] else math.huge)
			if full then
				group = nil
			end
		end
		if not group then
			group = {}
			table.insert(byOrder, group)
			first = at
		end
		table.insert(group, part)
		orderOf[part] = #byOrder
	end
	-- Parts the two group otherwise: in a group of one that holds parts of more than one group of the other.
	local tagsIn, ordersIn = {}, {}
	for _, part in parts do
		local o, t = orderOf[part], ownerOf[part]
		tagsIn[o] = tagsIn[o] or {}
		tagsIn[o][t] = true
		ordersIn[t] = ordersIn[t] or {}
		ordersIn[t][o] = true
	end
	local differs = 0
	for _, part in parts do
		local a, b = 0, 0
		for _ in tagsIn[orderOf[part]] do
			a += 1
		end
		for _ in ordersIn[ownerOf[part]] do
			b += 1
		end
		if a > 1 or b > 1 then
			differs += 1
		end
	end

	local already = 0
	for _, part in parts do
		if part:GetAttribute("Prop") == ownerOf[part] then
			already += 1
		end
	end
	if MODE == "tag" and unowned == 0 then
		for _, part in parts do
			part:SetAttribute("Prop", ownerOf[part])
			tagged += 1
		end
	end
	if unowned > 0 or empty > 0 or wrongCount > 0 then
		trouble += 1
	end
	kindsDone += 1
	table.insert(out, string.format(
		"%-15s %3d props %4d parts  farthest %5.1f  tagged so already %4d  child order differs for %4d (%3d groups)  sums %10d %10d%s",
		folder.Name, #origins, #parts, farthest, already, differs, #byOrder, sumOf(byTag), sumOf(byOrder),
		(if unowned > 0 then "  UNOWNED " .. unowned else "")
			.. (if empty > 0 then "  PROPS WITH NO PART " .. empty else "")
			.. (if wrongCount > 0 then "  PROPS WITH THE WRONG COUNT " .. wrongCount else "")
	))
end
table.insert(out, string.format("%s: %d kinds, %d parts %s, %d kinds with trouble", MODE, kindsDone, tagged,
	if MODE == "undo" then "untagged" else "tagged", trouble))
return table.concat(out, "\n")
"""


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "tag"
    if mode not in ("tag", "check", "undo"):
        raise SystemExit(__doc__)
    with Studio() as s:
        state = s.state()
        if mode != "check" and "Mode: Edit" not in state:
            raise SystemExit("Nothing changed: the place isn't in edit mode.\n" + state)
        print(s.run(code(mode)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main()
