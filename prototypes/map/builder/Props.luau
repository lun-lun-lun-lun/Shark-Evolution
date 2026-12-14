--!strict
-- Spec: wiki/systems/map.md (Props)
-- Small props, one constructor per kind in tools/mapgen.py's placements: coral, seagrass, rocks,
-- debris, the deep's glowing life, beach things and street furniture. Each takes the prop's
-- folder, its record {k, p = {x, y, z}, r = yaw, ...} with y at the ground's top, and a Random.
--
-- Sizes follow the map's scale: a default avatar is about 5 studs tall, the smallest shark about
-- 8 studs long and an XXL one about 78. Props under about 4 studs don't collide, so sharks don't
-- snag on them.

local Kit = need("Kit")
local MapData = need("MapData")

local Props = {}
local make: { [string]: (Instance, { [string]: any }, Random) -> () } = {}
Props.make = make

local rgb = Kit.rgb
local DECOR = Kit.DECOR

local CORAL = {
	rgb(255, 120, 160), rgb(255, 146, 92), rgb(255, 214, 92), rgb(176, 116, 236), rgb(76, 206, 196),
	rgb(176, 224, 96), rgb(238, 86, 86), rgb(206, 166, 255), rgb(244, 238, 226), rgb(255, 170, 200),
}
local GREENS = { rgb(88, 172, 82), rgb(118, 192, 92), rgb(70, 152, 96), rgb(142, 196, 84) }
local KELP = { rgb(156, 150, 62), rgb(178, 160, 72), rgb(124, 138, 56), rgb(146, 128, 52) }
local GLOW = { rgb(96, 236, 255), rgb(255, 108, 220), rgb(160, 255, 120), rgb(150, 140, 255) }
local WOOD = rgb(132, 92, 60)
local DARK_WOOD = rgb(96, 66, 46)
local IRON = rgb(64, 66, 72)

local ROCK_BY_BIOME: { [string]: Color3 } = {
	lagoon = rgb(206, 196, 176), reef = rgb(186, 168, 152), flats = rgb(176, 172, 150), kelp = rgb(112, 106, 84),
	wrecks = rgb(118, 124, 130), sunken = rgb(140, 146, 152), shelf = rgb(156, 150, 138), south = rgb(150, 146, 136),
	drop = rgb(80, 86, 100), abyss = rgb(58, 62, 82), volcano = rgb(54, 48, 50), land = rgb(156, 152, 144),
	edge = rgb(30, 32, 40),
}

-- The biome under (x, z), from MapData's grid.
function Props.biomeAt(x: number, z: number): string
	local cell = MapData.BIOME_CELL
	local rows = MapData.biomeRows
	local n = #rows
	local i = math.clamp(math.floor((x + MapData.HALF) / cell), 0, n - 1) + 1
	local j = math.clamp(math.floor((z + MapData.HALF) / cell), 0, n - 1) + 1
	local code = string.byte(rows[j], i) - 96
	return MapData.BIOMES[code] or "shelf"
end

local function tilt(rng: Random, max: number): CFrame
	return CFrame.Angles(math.rad(rng:NextNumber(-max, max)), 0, math.rad(rng:NextNumber(-max, max)))
end

local function spin(rng: Random): CFrame
	return CFrame.Angles(rng:NextNumber(0, math.pi * 2), rng:NextNumber(0, math.pi * 2), rng:NextNumber(0, math.pi * 2))
end

-- Rocks ------------------------------------------------------------------------------------------

local function rockCluster(parent: Instance, base: CFrame, rng: Random, colour: Color3, n: number, minS: number, maxS: number, solid: boolean)
	for i = 1, n do
		local s = rng:NextNumber(minS, maxS)
		local size = Vector3.new(s * rng:NextNumber(0.8, 1.3), s * rng:NextNumber(0.5, 0.9), s * rng:NextNumber(0.8, 1.2))
		local off = if i == 1 then Vector3.zero else Vector3.new(rng:NextNumber(-1, 1) * maxS * 0.7, 0, rng:NextNumber(-1, 1) * maxS * 0.7)
		local cf = base * CFrame.new(off + Vector3.new(0, size.Y * 0.3, 0)) * tilt(rng, 18) * Kit.yaw(rng:NextNumber(0, 360))
		Kit.block(parent, size, cf, Kit.vary(colour, rng, 0.06), "Rock", if solid then nil else DECOR)
	end
end

make.rock_small = function(parent, rec, rng)
	local colour = ROCK_BY_BIOME[Props.biomeAt(rec.p[1], rec.p[3])] or ROCK_BY_BIOME.shelf
	rockCluster(parent, Kit.at(rec), rng, colour, rng:NextInteger(1, 2), 2.5, 7, false)
end

make.rock_big = function(parent, rec, rng)
	local colour = ROCK_BY_BIOME[Props.biomeAt(rec.p[1], rec.p[3])] or ROCK_BY_BIOME.shelf
	rockCluster(parent, Kit.at(rec), rng, colour, rng:NextInteger(3, 5), 9, 26, true)
end

make.rock_land = function(parent, rec, rng)
	rockCluster(parent, Kit.at(rec), rng, ROCK_BY_BIOME.land, rng:NextInteger(2, 3), 3, 9, true)
end

-- Seagrass and kelp -------------------------------------------------------------------------------

local function blades(parent: Instance, base: CFrame, rng: Random, n: number, radius: number, hMin: number, hMax: number)
	for _ = 1, n do
		local h = rng:NextNumber(hMin, hMax)
		local off = Vector3.new(rng:NextNumber(-radius, radius), 0, rng:NextNumber(-radius, radius))
		local cf = base * CFrame.new(off) * Kit.yaw(rng:NextNumber(0, 180)) * tilt(rng, 12) * CFrame.new(0, h / 2, 0)
		Kit.block(parent, Vector3.new(0.35, h, rng:NextNumber(0.9, 1.4)), cf, Kit.vary(Kit.pick(rng, GREENS), rng, 0.08), nil, DECOR)
	end
end

make.seagrass = function(parent, rec, rng)
	blades(parent, Kit.at(rec), rng, rng:NextInteger(5, 9), 2.2, 3.5, 9)
end

make.seagrass_patch = function(parent, rec, rng)
	blades(parent, Kit.at(rec), rng, rng:NextInteger(12, 18), 7, 3, 7.5)
end

-- Giant kelp: a stalk of short segments that zigzags up to near the surface, with a studded blade
-- and sometimes a gas bladder every few studs, and a crown of blades on top.
make.kelp = function(parent, rec, rng)
	local base = Kit.at(rec)
	local height = rec.height or 80
	local colour = Kit.pick(rng, KELP)
	local seg = 9
	local pos = base.Position
	local lean = Vector3.new(rng:NextNumber(-0.12, 0.12), 1, rng:NextNumber(-0.12, 0.12)).Unit
	local y = 0
	local side = 1
	Kit.cyl(parent, 2.2, 2, base * CFrame.new(0, 1, 0), Kit.mul(colour, 0.7), "Rock", Kit.SOLID_NOSHADOW)
	while y < height do
		local wob = Vector3.new(math.sin(y * 0.07 + rec.seed % 7) * 0.25, 0, math.cos(y * 0.05 + rec.seed % 5) * 0.25)
		local dir = (lean + wob).Unit
		local a = pos
		local b = pos + dir * seg
		local mid = (a + b) / 2
		Kit.block(parent, Vector3.new(1.2, seg + 0.6, 1.2), CFrame.lookAt(mid, b) * CFrame.Angles(math.pi / 2, 0, 0), Kit.vary(colour, rng, 0.05), nil, DECOR)
		-- a blade out to one side
		local bladeLen = rng:NextNumber(6, 10)
		local out = CFrame.lookAt(b, b + Vector3.new(side, 0.9, rng:NextNumber(-0.4, 0.4)))
		Kit.plate(parent, rng:NextNumber(2.4, 3.4), bladeLen, out * CFrame.new(0, 0, -bladeLen / 2) * CFrame.Angles(0, 0, math.rad(80)), Kit.vary(Kit.mul(colour, 1.12), rng, 0.06))
		if rng:NextNumber() < 0.45 then
			Kit.ball(parent, 1.1, CFrame.new(b + Vector3.new(side * 0.8, 0, 0)), Kit.mul(colour, 1.25), nil, DECOR)
		end
		side = -side
		pos = b
		y += seg
		Kit.breathe(600)
	end
	for k = 1, 4 do
		local a = math.rad(k * 90 + rng:NextNumber(-20, 20))
		local len = rng:NextNumber(6, 9)
		local out = CFrame.lookAt(pos, pos + Vector3.new(math.cos(a), 0.5, math.sin(a)))
		Kit.plate(parent, 2.4, len, out * CFrame.new(0, 0, -len / 2) * CFrame.Angles(0, 0, math.rad(80)), Kit.vary(Kit.mul(colour, 1.15), rng, 0.06))
	end
end

-- Coral -------------------------------------------------------------------------------------------

make.coral_head = function(parent, rec, rng)
	local base = Kit.at(rec)
	local d = rng:NextNumber(3.5, 6.5)
	local colour = Kit.pick(rng, CORAL)
	Kit.ball(parent, d, base * CFrame.new(0, d * 0.18, 0), colour, "Coral", if d > 5 then nil else DECOR)
	for k = 1, 3 do
		local a = math.rad(k * 120 + rng:NextNumber(-30, 30))
		Kit.plate(parent, 1.6, 2.4, base * CFrame.new(math.cos(a) * d * 0.55, 0.3, math.sin(a) * d * 0.55) * Kit.yaw(math.deg(a)), Kit.vary(Kit.pick(rng, CORAL), rng))
	end
end

make.coral_brain = function(parent, rec, rng)
	local base = Kit.at(rec)
	local d = rng:NextNumber(6, 11)
	local colour = Kit.pick(rng, { rgb(236, 210, 110), rgb(150, 206, 120), rgb(206, 166, 120), rgb(186, 136, 220), rgb(240, 160, 120) })
	Kit.ball(parent, d, base * CFrame.new(0, d * 0.15, 0), colour, "Coral")
	for k = 1, 5 do
		local a = math.rad(k * 72 + rng:NextNumber(-20, 20))
		Kit.plate(parent, 2, 2, base * CFrame.new(math.cos(a) * d * 0.52, 0.25, math.sin(a) * d * 0.52) * Kit.yaw(math.deg(a)), Kit.vary(Kit.mul(colour, 0.85), rng))
	end
end

local function branchy(parent: Instance, base: CFrame, rng: Random, stem: Color3, tip: Color3, n: number, len: number, thick: number, glowTips: boolean)
	Kit.stand(parent, Vector3.new(thick * 2.4, thick * 1.2, thick * 2.4), base, Kit.mul(stem, 0.85), "Coral", DECOR)
	for _ = 1, n do
		local dir = Vector3.new(rng:NextNumber(-0.7, 0.7), 1, rng:NextNumber(-0.7, 0.7)).Unit
		local pos = base.Position + Vector3.new(0, thick, 0)
		local segs = rng:NextInteger(2, 3)
		for s = 1, segs do
			local l = len * rng:NextNumber(0.5, 0.8)
			local b = pos + dir * l
			local last = s == segs
			local colour = if last then tip else Kit.mix(stem, tip, s / segs * 0.6)
			local cf = CFrame.lookAt((pos + b) / 2, b) * CFrame.Angles(math.pi / 2, 0, 0)
			if last and glowTips then
				Kit.glow(parent, Vector3.new(thick, l, thick), cf, tip)
			else
				Kit.block(parent, Vector3.new(thick, l + thick * 0.5, thick), cf, Kit.vary(colour, rng, 0.05), nil, DECOR)
			end
			pos = b
			dir = (dir + Vector3.new(rng:NextNumber(-0.5, 0.5), 0.25, rng:NextNumber(-0.5, 0.5))).Unit
		end
	end
end

make.coral_branch = function(parent, rec, rng)
	local c = Kit.pick(rng, CORAL)
	branchy(parent, Kit.at(rec), rng, Kit.mul(c, 0.8), Kit.mul(c, 1.18), rng:NextInteger(5, 8), rng:NextNumber(3, 5), rng:NextNumber(0.8, 1.1), false)
end

make.glow_coral = function(parent, rec, rng)
	branchy(parent, Kit.at(rec), rng, rgb(44, 42, 64), Kit.pick(rng, GLOW), rng:NextInteger(5, 9), rng:NextNumber(4, 7), rng:NextNumber(0.9, 1.3), true)
end

make.coral_table = function(parent, rec, rng)
	local base = Kit.at(rec)
	local colour = Kit.pick(rng, { rgb(96, 186, 170), rgb(170, 176, 96), rgb(196, 150, 110), rgb(150, 120, 200), rgb(246, 170, 120) })
	local stem = rng:NextNumber(2.5, 5)
	local d = rng:NextNumber(9, 16)
	Kit.cyl(parent, 1.8, stem, base * CFrame.new(0, stem / 2, 0), Kit.mul(colour, 0.75), "Coral", DECOR)
	local top = Kit.cyl(parent, d, 1.2, base * CFrame.new(0, stem + 0.6, 0) * tilt(rng, 6), Kit.vary(colour, rng), "StudsFull")
	top.CanCollide = d > 12
	if rng:NextNumber() < 0.4 then
		Kit.cyl(parent, d * 0.55, 1, base * CFrame.new(d * 0.2, stem + 3, 0), Kit.vary(colour, rng), "StudsFull", DECOR)
	end
end

make.coral_tube = function(parent, rec, rng)
	local base = Kit.at(rec)
	local colour = Kit.pick(rng, { rgb(176, 116, 236), rgb(255, 146, 92), rgb(255, 214, 92), rgb(238, 86, 86), rgb(76, 206, 196) })
	for _ = 1, rng:NextInteger(3, 6) do
		local d = rng:NextNumber(1.4, 2.4)
		local h = rng:NextNumber(3, 8)
		local off = CFrame.new(rng:NextNumber(-2, 2), 0, rng:NextNumber(-2, 2))
		local cf = base * off * tilt(rng, 8)
		Kit.cyl(parent, d, h, cf * CFrame.new(0, h / 2, 0), Kit.vary(colour, rng), "Coral", DECOR)
		Kit.cyl(parent, d * 0.62, 0.2, cf * CFrame.new(0, h + 0.02, 0), Kit.mul(colour, 0.45), nil, DECOR)
	end
end

make.coral_fan = function(parent, rec, rng)
	local base = Kit.at(rec)
	local colour = Kit.pick(rng, { rgb(238, 86, 86), rgb(176, 116, 236), rgb(255, 146, 92), rgb(255, 170, 200) })
	local r = rng:NextNumber(3.5, 6)
	Kit.cyl(parent, 0.8, 2, base * CFrame.new(0, 1, 0), Kit.mul(colour, 0.7), nil, DECOR)
	local n = 7
	for k = 0, n - 1 do
		local a = math.rad(-75 + 150 * k / (n - 1))
		local len = r * rng:NextNumber(0.75, 1)
		local cf = base * CFrame.new(0, 1.6, 0) * CFrame.Angles(0, 0, a) * CFrame.new(0, len / 2, 0)
		Kit.block(parent, Vector3.new(r * 0.38, len, 0.3), cf, Kit.vary(colour, rng, 0.07), nil, DECOR)
	end
end

make.anemone = function(parent, rec, rng)
	local base = Kit.at(rec)
	local tip = Kit.pick(rng, { rgb(255, 150, 206), rgb(150, 236, 146), rgb(196, 128, 246), rgb(255, 196, 120) })
	local body = Kit.mul(tip, 0.7)
	Kit.cyl(parent, 3.2, 1.6, base * CFrame.new(0, 0.8, 0), body, nil, DECOR)
	for k = 1, 10 do
		local a = math.rad(k * 36)
		local h = rng:NextNumber(1.4, 2.6)
		Kit.cyl(parent, 0.55, h, base * CFrame.new(math.cos(a) * 1.2, 1.6 + h / 2, math.sin(a) * 1.2) * tilt(rng, 14), Kit.vary(tip, rng), nil, DECOR)
	end
end

make.sponge = function(parent, rec, rng)
	local base = Kit.at(rec)
	local colour = Kit.pick(rng, { rgb(240, 150, 60), rgb(240, 210, 80), rgb(150, 90, 200), rgb(220, 110, 90) })
	for _ = 1, rng:NextInteger(1, 3) do
		local d = rng:NextNumber(3, 5)
		local h = rng:NextNumber(4, 8)
		local cf = base * CFrame.new(rng:NextNumber(-2.5, 2.5), 0, rng:NextNumber(-2.5, 2.5)) * tilt(rng, 6)
		Kit.cyl(parent, d, h, cf * CFrame.new(0, h / 2, 0), Kit.vary(colour, rng), "Coral", if d > 4 then nil else DECOR)
		Kit.cyl(parent, d * 0.68, 0.2, cf * CFrame.new(0, h + 0.02, 0), Kit.mul(colour, 0.4), nil, DECOR)
	end
end

make.starfish = function(parent, rec, rng)
	local base = Kit.at(rec) * CFrame.new(0, 0.2, 0)
	local colour = Kit.pick(rng, { rgb(255, 120, 70), rgb(236, 70, 80), rgb(176, 100, 220), rgb(255, 196, 80) })
	Kit.cyl(parent, 1.2, 0.4, base, colour, nil, DECOR)
	for k = 0, 4 do
		Kit.block(parent, Vector3.new(0.7, 0.35, 2.2), base * Kit.yaw(k * 72) * CFrame.new(0, 0, -1.2), Kit.vary(colour, rng), nil, DECOR)
	end
end

make.clam = function(parent, rec, rng)
	local base = Kit.at(rec)
	local shell = Kit.pick(rng, { rgb(206, 186, 230), rgb(236, 210, 190), rgb(170, 200, 220) })
	Kit.wedge(parent, Vector3.new(3, 0.8, 2), base * CFrame.new(0, 0.4, 0), shell, nil, DECOR)
	Kit.wedge(parent, Vector3.new(3, 0.8, 2), base * CFrame.new(0, 1.3, -0.5) * CFrame.Angles(math.rad(150), 0, 0), Kit.mul(shell, 0.9), nil, DECOR)
	Kit.ball(parent, 0.7, base * CFrame.new(0, 1, 0.2), rgb(250, 250, 255), nil, { collide = false, shadow = false, query = false, reflect = 0.3 })
end

-- Debris ------------------------------------------------------------------------------------------

make.barrel = function(parent, rec, rng)
	local base = Kit.at(rec)
	local cf = if rng:NextNumber() < 0.5 then base * CFrame.new(0, 1.6, 0) * CFrame.Angles(math.pi / 2, 0, 0) else base * CFrame.new(0, 2.2, 0)
	Kit.cyl(parent, 3.2, 4.4, cf, Kit.vary(WOOD, rng), "Planks")
	for _, y in { -1.4, 1.4 } do
		Kit.cyl(parent, 3.4, 0.35, cf * CFrame.new(0, y, 0), IRON, "Metal", DECOR)
	end
end

make.crate = function(parent, rec, rng)
	local base = Kit.at(rec)
	local s = rng:NextNumber(4, 6)
	Kit.stand(parent, Vector3.new(s, s, s), base * tilt(rng, 8), Kit.vary(rgb(176, 132, 86), rng), "Planks")
	if rng:NextNumber() < 0.3 then
		Kit.stand(parent, Vector3.new(s * 0.8, s * 0.8, s * 0.8), base * CFrame.new(0.5, s, 0.3) * Kit.yaw(25), Kit.vary(rgb(176, 132, 86), rng), "Planks")
	end
end

make.chest = function(parent, rec, rng)
	local base = Kit.at(rec) * tilt(rng, 10)
	local gold = rgb(255, 204, 64)
	Kit.stand(parent, Vector3.new(4.4, 2.4, 2.8), base, Kit.vary(DARK_WOOD, rng), "Planks")
	Kit.stand(parent, Vector3.new(4.6, 0.4, 3), base * CFrame.new(0, 1.2, 0), gold, "Metal", DECOR)
	Kit.glow(parent, Vector3.new(4, 0.5, 2.4), base * CFrame.new(0, 2.5, 0), rgb(255, 220, 110))
	Kit.cylX(parent, 2.8, 4.4, base * CFrame.new(0, 3.6, 1.2) * CFrame.Angles(math.rad(-50), 0, 0), Kit.vary(DARK_WOOD, rng), "Planks", DECOR)
	for _ = 1, 6 do
		Kit.cyl(parent, 0.9, 0.2, base * CFrame.new(rng:NextNumber(-3, 3), 0.1, rng:NextNumber(1.6, 3.4)), gold, nil, { collide = false, shadow = false, query = false, reflect = 0.25 })
	end
end

make.cannon = function(parent, rec, rng)
	local base = Kit.at(rec) * tilt(rng, 14)
	Kit.stand(parent, Vector3.new(3, 1.4, 4), base, Kit.vary(DARK_WOOD, rng), "Planks")
	Kit.cylX(parent, 1.7, 7, base * CFrame.new(0, 2.2, 0) * Kit.yaw(90) * CFrame.Angles(0, 0, math.rad(8)), IRON, "Metal")
	for _, x in { -1.6, 1.6 } do
		Kit.cylX(parent, 2.2, 0.5, base * CFrame.new(x, 1.1, 0), DARK_WOOD, nil, DECOR)
	end
end

make.plank_debris = function(parent, rec, rng)
	local base = Kit.at(rec)
	for _ = 1, rng:NextInteger(3, 5) do
		local cf = base * CFrame.new(rng:NextNumber(-4, 4), 0.3, rng:NextNumber(-4, 4)) * Kit.yaw(rng:NextNumber(0, 180)) * tilt(rng, 10)
		Kit.block(parent, Vector3.new(1.2, 0.4, rng:NextNumber(5, 10)), cf, Kit.vary(WOOD, rng, 0.08), "Planks", DECOR)
	end
end

make.anchor = function(parent, rec, rng)
	local base = Kit.at(rec) * CFrame.new(0, 0.8, 0) * CFrame.Angles(math.rad(80), 0, 0)
	local rust = rgb(110, 78, 62)
	Kit.block(parent, Vector3.new(1.4, 14, 1.4), base, rust, "Metal")
	Kit.block(parent, Vector3.new(8, 1.2, 1.2), base * CFrame.new(0, 6, 0), rust, "Metal")
	Kit.cylX(parent, 3, 0.8, base * CFrame.new(0, 7.8, 0) * Kit.yaw(90), rust, "Metal", DECOR)
	for _, s in { -1, 1 } do
		Kit.block(parent, Vector3.new(1.3, 6, 1.3), base * CFrame.new(s * 2.2, -6.2, 0) * CFrame.Angles(0, 0, math.rad(s * 45)), rust, "Metal")
		Kit.wedge(parent, Vector3.new(1.3, 2, 2), base * CFrame.new(s * 4.4, -4.6, 0) * Kit.yaw(s * 90), rust, "Metal", DECOR)
	end
end

make.mine = function(parent, rec, rng)
	local base = Kit.at(rec)
	local h = rng:NextNumber(14, 24)
	Kit.stand(parent, Vector3.new(3, 1.6, 3), base, IRON, "Metal")
	for y = 2, h - 3, 1.6 do
		Kit.block(parent, Vector3.new(0.4, 1.2, 0.8), base * CFrame.new(0, y, 0) * Kit.yaw(y * 37), rgb(80, 80, 86), nil, DECOR)
	end
	local c = base * CFrame.new(0, h, 0)
	Kit.ball(parent, 6, c, rgb(62, 68, 74), "Metal")
	for k = 0, 5 do
		local dir = ({ Vector3.xAxis, -Vector3.xAxis, Vector3.yAxis, -Vector3.yAxis, Vector3.zAxis, -Vector3.zAxis })[k + 1]
		Kit.block(parent, Vector3.new(0.6, 1.8, 0.6), CFrame.lookAt(c.Position + dir * 3.3, c.Position + dir * 5) * CFrame.Angles(math.pi / 2, 0, 0), rgb(150, 150, 150), "Metal", DECOR)
	end
	Kit.glow(parent, Vector3.new(0.8, 0.8, 0.8), c * CFrame.new(0, 3.1, 0), rgb(255, 40, 40), "Ball")
end

-- The deep and the volcano ------------------------------------------------------------------------

make.crystal = function(parent, rec, rng)
	local base = Kit.at(rec)
	local colour = Kit.pick(rng, { rgb(120, 226, 255), rgb(196, 140, 255), rgb(140, 255, 210) })
	for _ = 1, rng:NextInteger(3, 7) do
		local w = rng:NextNumber(1.4, 3)
		local h = rng:NextNumber(5, 14)
		local cf = base * Kit.yaw(rng:NextNumber(0, 360)) * CFrame.Angles(math.rad(rng:NextNumber(5, 35)), 0, 0) * CFrame.new(0, h / 2 - 1, 0)
		local p = Kit.glow(parent, Vector3.new(w, h, w), cf, Kit.vary(colour, rng, 0.08))
		p.Transparency = 0.15
	end
end

make.glow_plant = function(parent, rec, rng)
	local base = Kit.at(rec)
	local colour = Kit.pick(rng, GLOW)
	for _ = 1, rng:NextInteger(3, 5) do
		local h = rng:NextNumber(3, 9)
		local cf = base * CFrame.new(rng:NextNumber(-3, 3), 0, rng:NextNumber(-3, 3)) * tilt(rng, 10)
		Kit.cyl(parent, 0.6, h, cf * CFrame.new(0, h / 2, 0), rgb(60, 70, 96), nil, DECOR)
		Kit.glow(parent, Vector3.new(rng:NextNumber(2.4, 4), 0.6, rng:NextNumber(2.4, 4)), cf * CFrame.new(0, h, 0), colour, "Cylinder")
	end
end

local function particles(parent: BasePart, colour: Color3, rate: number, speed: number, size: number, life: number)
	local e = Instance.new("ParticleEmitter")
	e.Color = ColorSequence.new(colour)
	e.Rate = rate
	e.Speed = NumberRange.new(speed * 0.7, speed)
	e.Lifetime = NumberRange.new(life * 0.7, life)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, size * 0.4), NumberSequenceKeypoint.new(1, size) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, 1) })
	e.SpreadAngle = Vector2.new(12, 12)
	e.EmissionDirection = Enum.NormalId.Top
	e.LightInfluence = 1
	e.Parent = parent
end

make.smoker = function(parent, rec, rng)
	local base = Kit.at(rec)
	local y = 0
	local d = rng:NextNumber(6, 8)
	local h = rng:NextNumber(12, 28)
	local seg = h / 4
	local top: BasePart = Kit.cyl(parent, d, seg, base * CFrame.new(0, seg / 2, 0), rgb(46, 40, 42), "Rock")
	for _ = 2, 4 do
		y += seg
		d *= 0.8
		top = Kit.cyl(parent, d, seg, base * CFrame.new(rng:NextNumber(-0.4, 0.4), y + seg / 2, rng:NextNumber(-0.4, 0.4)), rgb(54, 46, 46), "Rock")
	end
	local glowRing = Kit.glow(parent, Vector3.new(d * 0.8, 0.6, d * 0.8), base * CFrame.new(0, h + 0.2, 0), rgb(255, 120, 40), "Cylinder")
	particles(glowRing, rgb(40, 36, 36), 3, 6, 6, 5)
end

make.vent = function(parent, rec, rng)
	local base = Kit.at(rec)
	rockCluster(parent, base, rng, rgb(46, 40, 42), 3, 4, 9, true)
	local crack = Kit.glow(parent, Vector3.new(1.2, 0.8, rng:NextNumber(6, 12)), base * CFrame.new(0, 0.5, 0) * Kit.yaw(rng:NextNumber(0, 180)), rgb(255, 128, 36))
	particles(crack, rgb(220, 230, 240), 4, 8, 1.2, 4)
end

make.basalt_pillar = function(parent, rec, rng)
	local base = Kit.at(rec)
	for _ = 1, rng:NextInteger(3, 7) do
		local d = rng:NextNumber(4, 7)
		local h = rng:NextNumber(8, 30)
		Kit.cyl(parent, d, h, base * CFrame.new(rng:NextNumber(-5, 5), h / 2 - 1, rng:NextNumber(-5, 5)), Kit.vary(rgb(58, 54, 58), rng, 0.06), "Rock")
	end
end

-- Beach -------------------------------------------------------------------------------------------

local BRIGHT_COLOURS = { rgb(236, 72, 72), rgb(255, 196, 60), rgb(70, 140, 236), rgb(96, 196, 110), rgb(246, 140, 196), rgb(150, 110, 230) }

make.umbrella = function(parent, rec, rng)
	local base = Kit.at(rec)
	local colour = Kit.pick(rng, BRIGHT_COLOURS)
	local lean = tilt(rng, 8)
	Kit.cyl(parent, 0.45, 8.5, base * lean * CFrame.new(0, 4.25, 0), rgb(244, 244, 240), nil, Kit.SOLID_NOSHADOW)
	Kit.cyl(parent, 10, 0.5, base * lean * CFrame.new(0, 8.4, 0), colour, "Plain")
	Kit.cyl(parent, 6, 0.5, base * lean * CFrame.new(0, 8.8, 0), rgb(250, 250, 246), "Plain", DECOR)
	Kit.ball(parent, 0.8, base * lean * CFrame.new(0, 9.2, 0), colour, nil, DECOR)
	make.towel(parent, { p = { rec.p[1] + 2, rec.p[2], rec.p[3] + 1 }, r = (rec.r or 0) + 15 }, rng)
end

make.towel = function(parent, rec, rng)
	local base = Kit.at(rec) * CFrame.new(0, 0.08, 0)
	local colour = Kit.pick(rng, BRIGHT_COLOURS)
	Kit.block(parent, Vector3.new(3, 0.15, 6), base, colour, "Plain", DECOR)
	Kit.block(parent, Vector3.new(3.02, 0.17, 1), base * CFrame.new(0, 0, 1.6), rgb(250, 250, 246), nil, DECOR)
end

make.beach_hut = function(parent, rec, rng)
	local base = Kit.at(rec)
	local colour = Kit.pick(rng, BRIGHT_COLOURS)
	Kit.stand(parent, Vector3.new(9, 0.8, 9), base, rgb(176, 132, 86), "Planks")
	Kit.stand(parent, Vector3.new(8, 9, 8), base * CFrame.new(0, 0.8, 0), Kit.vary(colour, rng), "Planks")
	Kit.stand(parent, Vector3.new(3, 6.4, 0.4), base * CFrame.new(0, 0.8, -4.05), Kit.mul(colour, 0.6), "Planks")
	for _, s in { -1, 1 } do
		Kit.wedge(parent, Vector3.new(9.4, 3, 4.7), base * CFrame.new(0, 11.3, s * 2.35) * Kit.yaw(if s > 0 then 180 else 0), rgb(250, 248, 240), "Plain")
	end
end

-- A palm: a curving trunk of ringed segments and a crown of drooping studded leaves.
make.palm = function(parent, rec, rng)
	local base = Kit.at(rec)
	local n = rng:NextInteger(7, 10)
	local segH = 2.6
	local leanDir = Vector3.new(rng:NextNumber(-1, 1), 0, rng:NextNumber(-1, 1)).Unit
	local pos = base.Position
	local dir = Vector3.yAxis
	local d = 1.9
	for i = 1, n do
		dir = (dir + leanDir * 0.06 * (i / n)).Unit
		local b = pos + dir * segH
		local cf = CFrame.lookAt((pos + b) / 2, b) * CFrame.Angles(math.pi / 2, 0, 0)
		local shade = if i % 2 == 0 then rgb(146, 104, 70) else rgb(126, 88, 60)
		Kit.cyl(parent, d, segH + 0.2, cf, shade, "Plain", Kit.SOLID_NOSHADOW)
		Kit.cyl(parent, d + 0.35, 0.35, CFrame.new(b) * (cf - cf.Position), Kit.mul(shade, 0.8), nil, DECOR)
		d = math.max(1.3, d - 0.07)
		pos = b
	end
	local crown = pos
	for k = 1, 8 do
		local a = math.rad(k * 45 + rng:NextNumber(-12, 12))
		local p = crown
		local out = Vector3.new(math.cos(a), 0.35, math.sin(a))
		local colour = Kit.vary(Kit.pick(rng, { rgb(84, 176, 72), rgb(104, 194, 82), rgb(70, 156, 66) }), rng)
		for s = 1, 3 do
			local len = 3.6
			out = (out + Vector3.new(0, -0.32, 0)).Unit
			local b = p + out * len
			Kit.plate(parent, 2.4 - s * 0.35, len + 0.3, CFrame.lookAt((p + b) / 2, b), Kit.mul(colour, 1 - s * 0.05))
			p = b
		end
	end
	for k = 1, 3 do
		local a = math.rad(k * 120)
		Kit.ball(parent, 1.2, CFrame.new(crown + Vector3.new(math.cos(a) * 0.9, -0.8, math.sin(a) * 0.9)), rgb(110, 76, 46), nil, DECOR)
	end
end

make.palm_pair = function(parent, rec, rng)
	make.palm(parent, rec, rng)
	make.palm(parent, { p = { rec.p[1] + 5, rec.p[2], rec.p[3] + 3 }, r = rec.r }, rng)
end

make.bush = function(parent, rec, rng)
	local base = Kit.at(rec)
	local colour = Kit.pick(rng, GREENS)
	for _ = 1, rng:NextInteger(2, 4) do
		local s = rng:NextNumber(3, 6)
		Kit.stand(parent, Vector3.new(s, s * 0.7, s), base * CFrame.new(rng:NextNumber(-2, 2), 0, rng:NextNumber(-2, 2)) * Kit.yaw(rng:NextNumber(0, 90)), Kit.vary(colour, rng, 0.07), "StudsFull", Kit.SOLID_NOSHADOW)
	end
	if rng:NextNumber() < 0.5 then
		local petal = Kit.pick(rng, { rgb(255, 214, 80), rgb(110, 170, 255), rgb(255, 150, 190) })
		Kit.ball(parent, 1.2, base * CFrame.new(rng:NextNumber(-1, 1), 4, rng:NextNumber(-1, 1)), petal, nil, DECOR)
	end
end

make.lifeguard = function(parent, rec, rng)
	local base = Kit.at(rec)
	local wood = rgb(236, 230, 214)
	for _, x in { -3.4, 3.4 } do
		for _, z in { -3.4, 3.4 } do
			Kit.stand(parent, Vector3.new(0.8, 10, 0.8), base * CFrame.new(x, 0, z), wood, "Planks")
		end
	end
	Kit.stand(parent, Vector3.new(9, 0.6, 9), base * CFrame.new(0, 10, 0), rgb(176, 132, 86), "Planks")
	Kit.stand(parent, Vector3.new(6, 6, 6), base * CFrame.new(0, 10.6, 0.8), rgb(250, 250, 246), "Planks")
	Kit.stand(parent, Vector3.new(7, 1, 7), base * CFrame.new(0, 16.6, 0.8), rgb(230, 60, 60), "Plain")
	Kit.block(parent, Vector3.new(3, 0.8, 0.2), base * CFrame.new(0, 14, -2.25), rgb(230, 60, 60), nil, DECOR)
	Kit.block(parent, Vector3.new(0.8, 3, 0.2), base * CFrame.new(0, 14, -2.25), rgb(230, 60, 60), nil, DECOR)
	for y = 1, 9, 1.5 do
		Kit.block(parent, Vector3.new(3, 0.4, 0.4), base * CFrame.new(0, y, -5.2), wood, nil, DECOR)
	end
end

make.sandcastle = function(parent, rec, rng)
	local base = Kit.at(rec)
	local sand = rgb(236, 210, 150)
	Kit.stand(parent, Vector3.new(6, 2, 6), base, sand, "Sand")
	Kit.stand(parent, Vector3.new(3, 3.5, 3), base * CFrame.new(0, 2, 0), sand, "Sand")
	for _, x in { -2.4, 2.4 } do
		for _, z in { -2.4, 2.4 } do
			Kit.cyl(parent, 1.6, 3.4, base * CFrame.new(x, 3.7, z), sand, "Sand", DECOR)
		end
	end
	Kit.block(parent, Vector3.new(0.15, 1.8, 0.15), base * CFrame.new(0, 6.4, 0), rgb(240, 240, 240), nil, DECOR)
	Kit.block(parent, Vector3.new(1.2, 0.7, 0.1), base * CFrame.new(0.65, 7, 0), rgb(236, 72, 72), nil, DECOR)
end

-- Street furniture --------------------------------------------------------------------------------

make.lamp = function(parent, rec, rng)
	local base = Kit.at(rec)
	local grey = rgb(126, 130, 150)
	Kit.stand(parent, Vector3.new(1.2, 0.8, 1.2), base, rgb(70, 72, 84), "Metal")
	Kit.stand(parent, Vector3.new(0.7, 13, 0.7), base * CFrame.new(0, 0.8, 0), grey, "Metal", Kit.SOLID_NOSHADOW)
	Kit.block(parent, Vector3.new(0.6, 0.6, 3.4), base * CFrame.new(0, 13.6, -1.5), grey, "Metal", DECOR)
	Kit.block(parent, Vector3.new(2.2, 0.9, 1.6), base * CFrame.new(0, 13.4, -3.2), rgb(84, 88, 104), "Metal", DECOR)
	Kit.glow(parent, Vector3.new(1.8, 0.3, 1.2), base * CFrame.new(0, 12.85, -3.2), rgb(255, 236, 170))
end

make.bench = function(parent, rec, rng)
	local base = Kit.at(rec)
	for _, x in { -2.6, 2.6 } do
		Kit.stand(parent, Vector3.new(0.5, 1.6, 2), base * CFrame.new(x, 0, 0), rgb(70, 72, 84), "Metal")
	end
	Kit.stand(parent, Vector3.new(6.4, 0.4, 2), base * CFrame.new(0, 1.6, 0), Kit.vary(WOOD, rng), "Planks")
	Kit.stand(parent, Vector3.new(6.4, 1.4, 0.35), base * CFrame.new(0, 2.2, 0.9), Kit.vary(WOOD, rng), "Planks")
end

make.hydrant = function(parent, rec, rng)
	local base = Kit.at(rec)
	local red = rgb(222, 56, 52)
	Kit.cyl(parent, 1.4, 2.6, base * CFrame.new(0, 1.3, 0), red, "Plain")
	Kit.cyl(parent, 1.7, 0.4, base * CFrame.new(0, 2.7, 0), Kit.mul(red, 0.85), nil, DECOR)
	Kit.ball(parent, 1.2, base * CFrame.new(0, 3, 0), red, nil, DECOR)
	Kit.cylX(parent, 0.6, 2.2, base * CFrame.new(0, 1.8, 0), Kit.mul(red, 0.85), nil, DECOR)
end

make.bin = function(parent, rec, rng)
	local base = Kit.at(rec)
	Kit.stand(parent, Vector3.new(2.2, 3, 2.2), base, rgb(60, 64, 76), "Metal")
	Kit.stand(parent, Vector3.new(2.5, 0.4, 2.5), base * CFrame.new(0, 3, 0), rgb(50, 54, 64), "Metal", DECOR)
end

make.mailbox = function(parent, rec, rng)
	local base = Kit.at(rec)
	Kit.stand(parent, Vector3.new(0.5, 3, 0.5), base, rgb(70, 72, 84), "Metal")
	Kit.stand(parent, Vector3.new(1.8, 2, 2.6), base * CFrame.new(0, 3, 0), rgb(56, 92, 196), "Metal")
end

-- Dispatch ----------------------------------------------------------------------------------------

function Props.build(parent: Instance, records: { { [string]: any } }, seed: number): (number, { string })
	local rng = Random.new(seed)
	local made = 0
	local unknown: { [string]: boolean } = {}
	for _, rec in records do
		local f = make[rec.k]
		if f then
			local folder = Kit.folder(parent, rec.k)
			f(folder, rec, rng)
			made += 1
		else
			unknown[rec.k] = true
		end
		Kit.breathe(150)
	end
	local missing = {}
	for k in unknown do
		table.insert(missing, k)
	end
	return made, missing
end

return Props
