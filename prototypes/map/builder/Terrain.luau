--!strict
-- Spec: wiki/systems/map.md (Terrain)
-- Builds the seabed and islands from tools/mapgen.py's merged boxes: one Part per box, its
-- ground kind giving the material and colour, each a few percent off its neighbours' shade.
-- Boxes above sea level that belong to an island go into that island's model, whose
-- LevelOfDetail keeps a coarse stand-in visible past the streaming radius; the rest go into
-- 1,024-stud cell folders.

local Kit = need("Kit")
local MapData = need("MapData")

local Terrain = {}

local CELL = 1024

-- The seabed's colour by depth, as water takes the warmth out of what's under it: a hue ladder from warm sand through
-- turquoise to deep blue, so the sea changes colour from above with no shader and no cost per frame. Each stop is
-- { depth in studs, colour, share of the ground's own colour replaced }, and the shares keep patches of ground
-- apart at shallow depths (reports/Ocean look film and game rendering.md, 1 stud = 0.28 m).
local LADDER = {
	{ 4, Color3.fromRGB(226, 214, 170), 0 },
	{ 12, Color3.fromRGB(150, 214, 196), 0.16 },
	{ 24, Color3.fromRGB(64, 190, 198), 0.38 },
	{ 40, Color3.fromRGB(38, 142, 176), 0.68 },
	{ 64, Color3.fromRGB(30, 104, 152), 0.8 },
	{ 110, Color3.fromRGB(24, 74, 130), 0.9 },
	{ 170, Color3.fromRGB(18, 56, 108), 1 },
	{ 300, Color3.fromRGB(14, 40, 84), 1 },
}

local function byDepth(colour: Color3, top: number): Color3
	local depth = MapData.SEA_LEVEL_Y - top
	if depth <= LADDER[1][1] then
		return colour
	end
	for index = 2, #LADDER do
		local stop = LADDER[index]
		if depth <= stop[1] then
			local before = LADDER[index - 1]
			local t = (depth - before[1]) / (stop[1] - before[1])
			local tint = (before[2] :: Color3):Lerp(stop[2] :: Color3, t)
			return colour:Lerp(tint, before[3] + (stop[3] - before[3]) * t)
		end
	end
	return LADDER[#LADDER][2] :: Color3
end

local ISLANDS = {
	-- name, centre x, centre z, radius: above-water boxes within it join this island's model
	{ "MtBrimstud", -2330, -470, 760 },
	{ "StudpointIslet", 700, -265, 180 },
	{ "StudportIsland", 0, 1120, 1100 },
}

local function islandModel(map: Instance, x: number, z: number): Instance?
	for _, island in ISLANDS do
		local dx, dz = x - island[2], z - island[3]
		if dx * dx + dz * dz < island[4] * island[4] then
			local name = island[1]
			local model = map:FindFirstChild(name)
			if not model then
				local m = Kit.model(map, name)
				m.LevelOfDetail = Enum.ModelLevelOfDetail.StreamingMesh
				model = m
			end
			return model
		end
	end
	return nil
end

function Terrain.build(map: Instance, ground: { any }, boxes: { number }, seed: number): number
	local folder = Kit.folder(map, "Terrain")
	local rng = Random.new(seed)
	local defs = {}
	for i, g in ground do
		defs[i - 1] = { mv = string.sub(g[2], 4), colour = Kit.c(g[3]) }
	end
	local made = 0
	for o = 0, #boxes - 7, 7 do
		local x0, z0, x1, z1 = boxes[o + 1], boxes[o + 2], boxes[o + 3], boxes[o + 4]
		local y0, y1, k = boxes[o + 5], boxes[o + 6], boxes[o + 7]
		local cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
		local parent: Instance? = nil
		if y1 > MapData.SEA_LEVEL_Y then
			parent = islandModel(map, cx, cz)
		end
		if not parent then
			local name = string.format("C%d_%d", math.floor(cx / CELL), math.floor(cz / CELL))
			parent = Kit.folder(folder, name)
		end
		local def = defs[k]
		Kit.block(
			parent :: Instance,
			Vector3.new(x1 - x0, y1 - y0, z1 - z0),
			CFrame.new(cx, (y0 + y1) / 2, cz),
			Kit.vary(byDepth(def.colour, y1), rng, if y1 < -100 or def.mv == "Rock" then 0.018 else 0.035),
			def.mv,
			{ shadow = y1 > -90 }
		)
		made += 1
		Kit.breathe(800)
	end
	return made
end

return Terrain
