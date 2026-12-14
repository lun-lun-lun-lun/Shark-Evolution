--!strict
-- Spec: wiki/systems/map.md (Studport and the Drowned District)
-- Studport, the colourful stud town on the island, after mint's builds: brick buildings a
-- slightly different shade per storey, cream quoins and ledges, brown-framed windows with light
-- blue glass and two glints, ivy of studded plates with four-petal flowers, awnings, streets with
-- sidewalks and crossings, power lines, lamps. The Drowned District reuses the buildings, faded,
-- grown over and broken.
--
-- Scale is set by the default avatar, about 5 studs tall: storeys 12 studs, doors 4.4 x 8,
-- windows 4.6 x 6.2, streets 32 wide with 8-stud sidewalks, rails 3.5 high. A building's front is
-- its local -Z face.

local Kit = need("Kit")
local Props = need("Props")

local Town = {}
local make: { [string]: (Instance, { [string]: any }, Random) -> () } = {}
Town.make = make

local rgb = Kit.rgb
local DECOR = Kit.DECOR
local FLOOR = 12
local TRIM = rgb(240, 230, 204)
local FRAME = rgb(112, 72, 48)
local GLASS = rgb(152, 192, 230)
local DARK_GLASS = rgb(28, 40, 60)
local DOORS = { rgb(150, 54, 50), rgb(52, 110, 76), rgb(52, 82, 150), rgb(96, 64, 44), rgb(70, 70, 86) }
local SHUTTERS = { rgb(70, 140, 110), rgb(60, 110, 170), rgb(196, 90, 70) }
local FLOWERS = { rgb(255, 210, 80), rgb(110, 168, 255), rgb(255, 150, 190), rgb(255, 120, 90) }
local IVY = { rgb(70, 160, 70), rgb(88, 178, 76), rgb(60, 140, 64) }

local glassId: string? = nil
local function glassTexture(): string?
	if glassId == nil then
		glassId = need("MapTextures").ids.glass
	end
	return glassId
end

-- One window on the face z = -d/2 of `cf`: a frame, a pane, mullions and a sill.
local function window(parent: Instance, cf: CFrame, x: number, y: number, faceZ: number, opts: { [string]: any })
	local w, h = opts.w or 4.6, opts.h or 6.2
	local at = cf * CFrame.new(x, y, faceZ)
	Kit.block(parent, Vector3.new(w + 1, h + 1, 0.6), at * CFrame.new(0, 0, -0.1), opts.frame or FRAME, "Plain", DECOR)
	local pane = Kit.block(parent, Vector3.new(w, h, 0.6), at * CFrame.new(0, 0, -0.25), opts.glass or GLASS, nil, DECOR)
	if opts.glints ~= false then
		local tex = glassTexture()
		if tex then
			Kit.decal(pane, Enum.NormalId.Front, tex)
		end
	end
	if opts.mullions ~= false then
		Kit.block(parent, Vector3.new(0.4, h, 0.3), at * CFrame.new(0, 0, -0.6), opts.frame or FRAME, nil, DECOR)
		Kit.block(parent, Vector3.new(w, 0.4, 0.3), at * CFrame.new(0, h * 0.18, -0.6), opts.frame or FRAME, nil, DECOR)
	end
	Kit.block(parent, Vector3.new(w + 1.6, 0.5, 1.2), at * CFrame.new(0, -h / 2 - 0.6, -0.5), opts.trim or TRIM, "Plain", DECOR)
	if opts.shutters then
		for _, s in { -1, 1 } do
			Kit.block(parent, Vector3.new(1.4, h + 0.6, 0.3), at * CFrame.new(s * (w / 2 + 1.3), 0, -0.3), opts.shutters, "Planks", DECOR)
		end
	end
end

-- A climbing vine of studded plates with flowers, from the ground up the face z = -d/2.
local function ivy(parent: Instance, cf: CFrame, rng: Random, x0: number, top: number, faceZ: number, halfW: number)
	local x = x0
	local y = 1
	local colour = Kit.pick(rng, IVY)
	local onWall = CFrame.Angles(math.pi / 2, 0, 0)
	local n = 0
	while y < top do
		local w = Kit.pick(rng, { 1.2, 1.2, 2.2 })
		local h = Kit.pick(rng, { 2.2, 3.2, 2.2 })
		Kit.plate(parent, w, h, cf * CFrame.new(x, y + h / 2, faceZ - 0.35) * onWall, Kit.vary(colour, rng, 0.06))
		n += 1
		if n % 4 == 0 then
			local fc = Kit.pick(rng, FLOWERS)
			local at = cf * CFrame.new(x + rng:NextNumber(-1, 1), y + h, faceZ - 0.7)
			for k = 0, 3 do
				local a = k * math.pi / 2
				Kit.ball(parent, 1.5, at * CFrame.new(math.cos(a) * 0.8, math.sin(a) * 0.8, 0), fc, nil, DECOR)
			end
			Kit.block(parent, Vector3.new(0.9, 0.9, 0.5), at * CFrame.new(0, 0, -0.45), rgb(250, 236, 170), "StudsFull", DECOR)
		end
		if rng:NextNumber() < 0.3 then
			Kit.plate(parent, 2.2, 1.2, cf * CFrame.new(x + Kit.pick(rng, { -1.7, 1.7 }), y + h * 0.6, faceZ - 0.35) * onWall, Kit.vary(colour, rng, 0.06))
		end
		y += h * 0.8
		x = math.clamp(x + Kit.pick(rng, { -1.2, 0, 1.2 }), -halfW + 1.5, halfW - 1.5)
	end
end

local function roofGable(parent: Instance, cf: CFrame, w: number, d: number, y: number, colour: Color3)
	local h = math.min(d * 0.32, 12)
	-- A wedge is tallest at its +Z end, so each half turns its tall end to the ridge.
	Kit.wedge(parent, Vector3.new(w + 2, h, d / 2 + 1), cf * CFrame.new(0, y + h / 2, d / 4 + 0.5) * Kit.yaw(180), colour, "Shingles")
	Kit.wedge(parent, Vector3.new(w + 2, h, d / 2 + 1), cf * CFrame.new(0, y + h / 2, -d / 4 - 0.5), Kit.mul(colour, 0.94), "Shingles")
end

type BuildingSpec = {
	w: number,
	d: number,
	floors: number,
	colour: Color3,
	style: number,
	ivy: boolean,
	awning: boolean,
	roof: string,
	drowned: boolean,
	collapsed: boolean,
}

local function building(parent: Instance, cf: CFrame, s: BuildingSpec, rng: Random)
	local model = Kit.model(parent, "Building")
	local w, d, n = s.w, s.d, s.floors
	local H = n * FLOOR
	local front = -d / 2
	local wallMat = if s.style == 2 then "Plain" elseif s.style == 3 then "Stone" else "Bricks"
	-- mint's walls: ledges a lighter band of the wall colour, the cornice a deeper one, quoins cream.
	local trim = if s.drowned then Kit.mul(TRIM, 0.82) else TRIM
	local ledge = Kit.mix(s.colour, trim, 0.5)
	local cornice = Kit.mul(s.colour, 0.84)
	local vary = if s.drowned then 0.07 else 0.035
	local glass = if s.drowned then DARK_GLASS else GLASS
	local solid = if s.drowned then nil else Kit.SOLID_NOSHADOW

	Kit.stand(model, Vector3.new(w + 0.6, 1.2, d + 0.6), cf, Kit.mul(s.colour, 0.62), "Stone")
	local floorsBuilt = if s.collapsed then math.max(1, n - 1) else n
	for i = 0, floorsBuilt - 1 do
		Kit.block(model, Vector3.new(w, FLOOR, d), cf * CFrame.new(0, i * FLOOR + FLOOR / 2 + 0.6, 0), Kit.vary(s.colour, rng, vary), wallMat)
		if i > 0 then
			Kit.block(model, Vector3.new(w + 1, 0.8, d + 1), cf * CFrame.new(0, i * FLOOR + 0.6, 0), ledge, "Plain", solid)
		end
	end
	local topY = floorsBuilt * FLOOR + 0.6
	if s.collapsed then
		-- the top storey slid off and lies broken against the front
		Kit.block(model, Vector3.new(w * 0.9, FLOOR, d * 0.7), cf * CFrame.new(w * 0.15, topY - 2, front - 5) * CFrame.Angles(math.rad(-28), math.rad(8), math.rad(12)), Kit.vary(s.colour, rng, vary), wallMat)
		for _ = 1, 6 do
			Kit.block(model, Vector3.new(rng:NextNumber(2, 5), rng:NextNumber(1.5, 3), rng:NextNumber(2, 5)), cf * CFrame.new(rng:NextNumber(-w / 2, w / 2), 1, front - rng:NextNumber(4, 12)) * Kit.yaw(rng:NextNumber(0, 90)), Kit.vary(s.colour, rng, 0.1), wallMat)
		end
	end
	-- Cornice and roof.
	if not s.collapsed then
		Kit.block(model, Vector3.new(w + 2.4, 1.6, d + 2.4), cf * CFrame.new(0, topY + 0.8, 0), cornice, "Plain", solid)
		if s.roof == "pitched" and not s.drowned then
			roofGable(model, cf, w, d, topY + 1.6, Kit.pick(rng, { rgb(196, 96, 72), rgb(96, 102, 120), rgb(160, 84, 70) }))
			Kit.stand(model, Vector3.new(2.6, 6, 2.6), cf * CFrame.new(w * 0.3, topY + 1.6, d * 0.15), Kit.mul(s.colour, 0.75), "Bricks", Kit.SOLID_NOSHADOW)
		else
			Kit.block(model, Vector3.new(w + 0.8, 1.6, d + 0.8), cf * CFrame.new(0, topY + 2.4, 0), Kit.mul(s.colour, 0.9), wallMat, solid)
			Kit.block(model, Vector3.new(w - 1.6, 0.4, d - 1.6), cf * CFrame.new(0, topY + 1.8, 0), rgb(110, 112, 120), "Plain", DECOR)
			if not s.drowned and rng:NextNumber() < 0.6 then
				Kit.stand(model, Vector3.new(4, 3, 3), cf * CFrame.new(rng:NextNumber(-w / 4, w / 4), topY + 1.8, rng:NextNumber(-d / 4, d / 4)), rgb(176, 180, 186), "Metal", Kit.SOLID_NOSHADOW)
			end
		end
	end
	-- Quoins up both front corners: alternating long and short cream blocks that wrap the corner.
	if s.style == 0 or s.style == 3 then
		local y = 1.2
		local long = true
		while y < topY - 1 do
			local q = if long then 2.8 else 1.8
			for _, side in { -1, 1 } do
				Kit.block(model, Vector3.new(q, 2.8, q), cf * CFrame.new(side * (w / 2 - q / 2 + 0.3), y + 1.4, front + q / 2 - 0.3), Kit.vary(trim, rng, 0.03), "Plain", DECOR)
			end
			long = not long
			y += 3.2
		end
	end
	-- Windows, front and back.
	local count = math.max(1, math.floor((w - 4) / 8))
	local spacing = w / count
	local shutters = if s.style == 2 then Kit.pick(rng, SHUTTERS) else nil
	for i = 1, floorsBuilt - 1 do
		for k = 1, count do
			local x = -w / 2 + spacing * (k - 0.5)
			window(model, cf, x, i * FLOOR + 6.8, front, { glass = glass, shutters = shutters, glints = not s.drowned })
			window(model, cf * Kit.yaw(180), -x, i * FLOOR + 6.8, front, { glass = if s.drowned then DARK_GLASS else Kit.mul(GLASS, 0.85), mullions = false, glints = false })
		end
	end
	-- Ground floor: a door with steps, and a shop window or two windows.
	local doorX = if count >= 2 then -w / 2 + spacing * (rng:NextInteger(1, count) - 0.5) else 0
	local door = if s.drowned then DARK_GLASS else Kit.pick(rng, DOORS)
	Kit.block(model, Vector3.new(5.6, 9.2, 0.6), cf * CFrame.new(doorX, 5.2, front - 0.1), FRAME, "Plain", DECOR)
	Kit.block(model, Vector3.new(4.4, 8.2, 0.5), cf * CFrame.new(doorX, 4.8, front - 0.3), door, "Planks", DECOR)
	if not s.drowned then
		Kit.block(model, Vector3.new(2.4, 2.4, 0.3), cf * CFrame.new(doorX, 6.6, front - 0.6), GLASS, nil, DECOR)
		Kit.stand(model, Vector3.new(6.4, 0.6, 2), cf * CFrame.new(doorX, 0, front - 1), Kit.mul(s.colour, 0.62), "Stone")
	end
	for k = 1, count do
		local x = -w / 2 + spacing * (k - 0.5)
		if math.abs(x - doorX) > 4 then
			local shop = s.awning and not s.drowned
			window(model, cf, x, 6, front, { w = if shop then math.min(spacing - 2, 9) else 4.6, h = if shop then 6.4 else 6.2, glass = glass, glints = not s.drowned, mullions = not shop })
			if shop then
				local awn = Kit.pick(rng, { rgb(226, 70, 70), rgb(60, 140, 210), rgb(70, 170, 110), rgb(240, 180, 60) })
				local aw = math.min(spacing - 1.4, 10)
				Kit.wedge(model, Vector3.new(aw, 1.8, 3.4), cf * CFrame.new(x, 10.6, front - 1.7), awn, "Plain", DECOR)
				Kit.block(model, Vector3.new(aw, 0.8, 0.3), cf * CFrame.new(x, 9.3, front - 3.35), rgb(250, 248, 240), nil, DECOR)
			end
		end
	end
	if s.ivy and not s.drowned then
		ivy(model, cf, rng, Kit.pick(rng, { -w / 2 + 2.5, w / 2 - 2.5 }), math.min(topY - 2, rng:NextNumber(0.55, 0.9) * topY), front, w / 2)
	end
	if s.drowned then
		-- Algae plates and coral have grown over it, and seagrass at its foot.
		local onWall = CFrame.Angles(math.pi / 2, 0, 0)
		for _ = 1, rng:NextInteger(3, 7) do
			Kit.plate(model, rng:NextNumber(2, 5), rng:NextNumber(2, 4), cf * CFrame.new(rng:NextNumber(-w / 2 + 2, w / 2 - 2), rng:NextNumber(1, topY - 2), front - 0.35) * onWall, Kit.vary(rgb(84, 140, 70), rng, 0.1))
		end
		-- Coral on the roof, seagrass at the foot of the front wall.
		local roofY = if s.collapsed then topY else topY + 1.6
		for _ = 1, rng:NextInteger(2, 4) do
			local kind = Kit.pick(rng, { "coral_brain", "coral_branch", "coral_tube", "anemone", "sponge" })
			local at = (cf * CFrame.new(rng:NextNumber(-w / 3, w / 3), roofY, rng:NextNumber(-d / 3, d / 3))).Position
			Props.make[kind](model, { p = { at.X, at.Y, at.Z }, r = rng:NextNumber(0, 360) }, rng)
		end
		for _, x in { -w / 3, w / 3 } do
			local at = (cf * CFrame.new(x, 0, front - 2.5)).Position
			Props.make.seagrass(model, { p = { at.X, at.Y, at.Z }, r = 0 }, rng)
		end
	end
end

make.building = function(parent, rec, rng)
	building(parent, Kit.at(rec), {
		w = rec.w, d = rec.d, floors = rec.floors, colour = Kit.c(rec.c), style = rec.style or 0, ivy = rec.ivy == true,
		awning = rec.awning == true, roof = rec.roof or "flat", drowned = false, collapsed = false,
	}, rng)
end

make.drowned_building = function(parent, rec, rng)
	building(parent, Kit.at(rec), {
		w = rec.w, d = rec.d, floors = rec.floors, colour = Kit.c(rec.c), style = rec.style or 0, ivy = false,
		awning = false, roof = "flat", drowned = true, collapsed = rec.collapsed == true,
	}, rng)
end

-- Streets ------------------------------------------------------------------------------------------

local ASPHALT = rgb(64, 66, 76)
local KERB = rgb(186, 186, 190)

local function roadStrip(parent: Instance, cf: CFrame, length: number, width: number, y: number, drowned: boolean, rng: Random, crossings: boolean)
	local asphalt = if drowned then rgb(96, 104, 112) else ASPHALT
	Kit.block(parent, Vector3.new(length, 0.4, width), cf * CFrame.new(0, y, 0), asphalt, if drowned then "Stone" else "Asphalt")
	for _, side in { -1, 1 } do
		Kit.block(parent, Vector3.new(length, 0.9, 8), cf * CFrame.new(0, y + 0.25, side * (width / 2 + 4)), if drowned then rgb(150, 156, 162) else KERB, "Stone")
	end
	if not drowned then
		local x = -length / 2 + 6
		while x < length / 2 - 6 do
			Kit.block(parent, Vector3.new(6, 0.06, 0.6), cf * CFrame.new(x, y + 0.23, 0), rgb(244, 244, 236), nil, DECOR)
			x += 14
		end
		if crossings then
			for _, end_ in { -1, 1 } do
				for k = -3, 3 do
					Kit.block(parent, Vector3.new(4, 0.06, 1.6), cf * CFrame.new(end_ * (length / 2 - 4), y + 0.23, k * 3.4), rgb(244, 244, 236), nil, DECOR)
				end
			end
		end
	else
		for _ = 1, math.floor(length / 30) do
			Kit.block(parent, Vector3.new(rng:NextNumber(8, 20), 0.6, rng:NextNumber(6, 14)), cf * CFrame.new(rng:NextNumber(-length / 2, length / 2), y + 0.2, rng:NextNumber(-width / 2, width / 2)) * Kit.yaw(rng:NextNumber(0, 90)), rgb(196, 188, 160), "Sand", DECOR)
			if rng:NextNumber() < 0.4 then
				Kit.block(parent, Vector3.new(rng:NextNumber(5, 9), 0.5, rng:NextNumber(4, 7)), cf * CFrame.new(rng:NextNumber(-length / 2, length / 2), y + 0.8, rng:NextNumber(-width / 2, width / 2)) * CFrame.Angles(math.rad(rng:NextNumber(-14, 14)), math.rad(rng:NextNumber(0, 90)), 0), rgb(110, 116, 124), "Stone")
			end
		end
	end
end

make.road = function(parent, rec, rng)
	local cf = CFrame.new(rec.p[1], 0, rec.p[3]) * Kit.yaw(rec.r or 0)
	roadStrip(parent, cf, rec.length or 60, rec.width or 32, rec.p[2] + 0.2 + (if (rec.r or 0) ~= 0 then -0.05 else 0), false, rng, (rec.r or 0) ~= 0)
end

make.old_road = function(parent, rec, rng)
	local cf = CFrame.new(rec.p[1], 0, rec.p[3]) * Kit.yaw(rec.r or 0)
	roadStrip(parent, cf, rec.length or 60, rec.width or 56, rec.p[2] + 0.2 + (if (rec.r or 0) ~= 0 then -0.05 else 0), true, rng, false)
end

make.promenade = function(parent, rec, rng)
	local cf = CFrame.new(rec.p[1], rec.p[2], rec.p[3]) * Kit.yaw(rec.r or 0)
	local L, W = rec.length or 80, rec.width or 30
	Kit.block(parent, Vector3.new(L, 0.8, W), cf * CFrame.new(0, 0.4, 0), rgb(186, 140, 92), "Planks")
	-- rail along the sea side (local -Z)
	local x = -L / 2
	while x <= L / 2 do
		Kit.stand(parent, Vector3.new(0.6, 3.5, 0.6), cf * CFrame.new(x, 0.8, -W / 2 + 0.5), rgb(244, 240, 230), "Plain", DECOR)
		x += 8
	end
	Kit.block(parent, Vector3.new(L, 0.5, 0.7), cf * CFrame.new(0, 4.3, -W / 2 + 0.5), rgb(244, 240, 230), "Plain")
	x = -L / 2 + 25
	while x < L / 2 - 10 do
		make.lamp(parent, { p = { (cf * CFrame.new(x, 0.8, -W / 2 + 2)).Position.X, rec.p[2] + 0.8, (cf * CFrame.new(x, 0.8, -W / 2 + 2)).Position.Z }, r = (rec.r or 0) + 180 }, rng)
		Props.make.bench(parent, { p = { (cf * CFrame.new(x + 12, 0.8, -W / 2 + 3)).Position.X, rec.p[2] + 0.8, (cf * CFrame.new(x + 12, 0.8, -W / 2 + 3)).Position.Z }, r = (rec.r or 0) + 180 }, rng)
		x += 60
	end
end

make.lamp = function(parent, rec, rng)
	Props.make.lamp(parent, rec, rng)
end

make.plaza = function(parent, rec, rng)
	local cf = Kit.at(rec)
	local s = rec.size or 96
	Kit.block(parent, Vector3.new(s, 0.8, s), cf * CFrame.new(0, 0.4, 0), rgb(226, 212, 186), "Stone")
	Kit.block(parent, Vector3.new(s + 2, 0.6, s + 2), cf * CFrame.new(0, 0.3, 0), rgb(176, 160, 140), "Stone", DECOR)
	for _, c in { { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } } do
		local bed = cf * CFrame.new(c[1] * s * 0.32, 0.8, c[2] * s * 0.32)
		Kit.stand(parent, Vector3.new(14, 1.4, 14), bed, rgb(176, 160, 140), "Stone")
		Kit.stand(parent, Vector3.new(12, 1.6, 12), bed, rgb(96, 170, 80), "StudsFull")
		for _ = 1, 6 do
			Kit.ball(parent, 1.4, bed * CFrame.new(rng:NextNumber(-5, 5), 2.2, rng:NextNumber(-5, 5)), Kit.pick(rng, FLOWERS), nil, DECOR)
		end
		Props.make.palm(parent, { p = { bed.Position.X, bed.Position.Y + 1.6, bed.Position.Z }, r = 0 }, rng)
		Props.make.bench(parent, { p = { (bed * CFrame.new(-c[1] * 10, 0, 0)).Position.X, bed.Position.Y, (bed * CFrame.new(-c[1] * 10, 0, 0)).Position.Z }, r = if c[1] > 0 then 90 else -90 }, rng)
	end
end

make.fountain = function(parent, rec, rng)
	local cf = Kit.at(rec) * CFrame.new(0, 0.8, 0)
	local stone = rgb(214, 206, 190)
	Kit.cyl(parent, 26, 2.4, cf * CFrame.new(0, 1.2, 0), stone, "Stone")
	local water = Kit.cyl(parent, 22.6, 0.4, cf * CFrame.new(0, 2.25, 0), rgb(110, 196, 236), Enum.Material.Glass, { collide = false, transparency = 0.25 })
	water.CastShadow = false
	Kit.cyl(parent, 3, 7, cf * CFrame.new(0, 3.5, 0), stone, "Stone")
	Kit.cyl(parent, 9, 1, cf * CFrame.new(0, 7, 0), stone, "Stone")
	Kit.cyl(parent, 7.4, 0.3, cf * CFrame.new(0, 7.55, 0), rgb(110, 196, 236), nil, DECOR)
	Kit.cyl(parent, 1.6, 3, cf * CFrame.new(0, 9, 0), stone, "Stone", DECOR)
	local top = Kit.ball(parent, 2, cf * CFrame.new(0, 11, 0), rgb(236, 196, 90), nil, DECOR)
	local e = Instance.new("ParticleEmitter")
	e.Color = ColorSequence.new(rgb(220, 240, 255))
	e.Rate = 30
	e.Lifetime = NumberRange.new(0.8, 1.2)
	e.Speed = NumberRange.new(10, 14)
	e.SpreadAngle = Vector2.new(25, 25)
	e.Acceleration = Vector3.new(0, -40, 0)
	e.Size = NumberSequence.new(0.4)
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 1) })
	e.Parent = top
end

make.church = function(parent, rec, rng)
	local cf = Kit.at(rec)
	local white = rgb(244, 238, 226)
	local roof = rgb(186, 88, 66)
	local m = Kit.model(parent, "Church")
	Kit.stand(m, Vector3.new(32, 1.4, 48), cf, rgb(176, 160, 140), "Stone")
	Kit.stand(m, Vector3.new(30, 24, 44), cf * CFrame.new(0, 1.4, 4), white, "Plain")
	roofGable(m, cf * Kit.yaw(90) * CFrame.new(-4, 0, 0), 44, 30, 25.4, roof)
	-- tower at the front (local -Z)
	local tower = cf * CFrame.new(0, 1.4, -20)
	Kit.stand(m, Vector3.new(13, 44, 13), tower, white, "Stone")
	Kit.stand(m, Vector3.new(14.6, 1.4, 14.6), tower * CFrame.new(0, 30, 0), TRIM, "Plain")
	Kit.stand(m, Vector3.new(14.6, 1.6, 14.6), tower * CFrame.new(0, 44, 0), TRIM, "Plain")
	for k = 0, 3 do
		Kit.wedge(m, Vector3.new(13, 14, 6.5), tower * CFrame.new(0, 52.6, 0) * Kit.yaw(k * 90) * CFrame.new(0, 0, -3.25), roof, "Shingles")
	end
	Kit.cyl(m, 0.6, 6, tower * CFrame.new(0, 62, 0), rgb(236, 196, 90), "Metal", DECOR)
	Kit.ball(m, 1.6, tower * CFrame.new(0, 65, 0), rgb(236, 196, 90), nil, DECOR)
	for _, face in { 0, 90, 180, 270 } do
		local f = tower * Kit.yaw(face)
		Kit.cylX(m, 7, 0.6, f * CFrame.new(0, 37, -6.8) * Kit.yaw(90), rgb(250, 250, 246), nil, DECOR)
		Kit.block(m, Vector3.new(0.5, 3, 0.3), f * CFrame.new(0, 38, -7.2), rgb(40, 40, 50), nil, DECOR)
		Kit.block(m, Vector3.new(2.2, 0.5, 0.3), f * CFrame.new(0.9, 37, -7.2), rgb(40, 40, 50), nil, DECOR)
		Kit.block(m, Vector3.new(3, 8, 0.6), f * CFrame.new(0, 22, -6.6), FRAME, nil, DECOR)
	end
	Kit.block(m, Vector3.new(6, 10, 0.6), tower * CFrame.new(0, 5, -6.6), FRAME, "Plain", DECOR)
	Kit.block(m, Vector3.new(5, 9, 0.6), tower * CFrame.new(0, 4.6, -6.8), rgb(120, 60, 46), "Planks", DECOR)
	for _, side in { -1, 1 } do
		for z = -10, 18, 9.5 do
			window(m, cf * Kit.yaw(side * 90), z * -side, 13, -15, { w = 4, h = 9, glass = rgb(150, 190, 236) })
		end
	end
end

make.power_line = function(parent, rec, rng)
	local start = CFrame.new(rec.p[1], rec.p[2], rec.p[3]) * Kit.yaw(rec.r or 0)
	local span = rec.span or 90
	local n = math.floor((rec.length or 180) / span)
	local tops: { CFrame } = {}
	local wood = rgb(116, 84, 60)
	for i = 0, n do
		local at = start * CFrame.new(i * span, 0, 0)
		Kit.stand(parent, Vector3.new(1.2, 20, 1.2), at, Kit.vary(wood, rng), "Planks", Kit.SOLID_NOSHADOW)
		Kit.block(parent, Vector3.new(1, 0.8, 8), at * CFrame.new(0, 18.6, 0), wood, "Planks", DECOR)
		for _, z in { -3.4, 0, 3.4 } do
			Kit.cyl(parent, 0.5, 0.8, at * CFrame.new(0, 19.4, z), rgb(150, 150, 160), nil, DECOR)
		end
		table.insert(tops, at)
	end
	for i = 1, #tops - 1 do
		local anchor = Kit.block(parent, Vector3.new(0.2, 0.2, 0.2), tops[i] * CFrame.new(0, 19.6, 0), wood, nil, { collide = false, shadow = false, query = false, transparency = 1 })
		for _, z in { -3.4, 0, 3.4 } do
			Kit.wire(anchor, (tops[i] * CFrame.new(0, 19.8, z)).Position, (tops[i + 1] * CFrame.new(0, 19.8, z)).Position, rgb(30, 30, 36), 0.22, 4)
		end
	end
end

-- The pier into the lagoon: a plank deck on posts, rails, lamps and a hut at the end. The deck
-- sits 14 studs up, clear of the biggest swell crests (9).
make.pier = function(parent, rec, rng)
	local cf = Kit.at(rec)
	local L, W = rec.length or 300, rec.width or 20
	local top = rec.p[2] -- the deck's top: 14, clear of the swell's 9-stud crests
	local deckY = top - cf.Position.Y
	local m = Kit.model(parent, "Pier")
	Kit.block(m, Vector3.new(W, 1.2, L), cf * CFrame.new(0, deckY - 0.6, 0), rgb(176, 130, 86), "Planks")
	local z = -L / 2
	while z <= L / 2 do
		for _, x in { -W / 2 + 1, W / 2 - 1 } do
			Kit.cyl(m, 1.8, top + 40, cf * CFrame.new(x, deckY - 1.2 - (top + 40) / 2, z), rgb(110, 80, 56), "Planks")
			Kit.stand(m, Vector3.new(0.6, 3.5, 0.6), cf * CFrame.new(x, deckY, z), rgb(244, 240, 230), "Plain", DECOR)
		end
		z += 12
	end
	for _, x in { -W / 2 + 1, W / 2 - 1 } do
		Kit.block(m, Vector3.new(0.7, 0.5, L), cf * CFrame.new(x, deckY + 3.5, 0), rgb(244, 240, 230), "Plain")
	end
	z = -L / 2 + 30
	while z < L / 2 do
		Props.make.lamp(m, { p = { (cf * CFrame.new(W / 2 - 2, deckY, z)).Position.X, top, (cf * CFrame.new(W / 2 - 2, deckY, z)).Position.Z }, r = (rec.r or 0) - 90 }, rng)
		z += 50
	end
	-- the hut at the lagoon end (local -Z)
	local hut = cf * CFrame.new(0, deckY, -L / 2 + 12)
	Kit.stand(m, Vector3.new(14, 10, 12), hut, rgb(80, 160, 210), "Planks")
	roofGable(m, hut, 14, 12, 10, rgb(240, 236, 226))
	Kit.block(m, Vector3.new(4.4, 8, 0.4), hut * CFrame.new(0, 4, 6.1), rgb(250, 246, 236), "Planks", DECOR)
	-- steps down to the beach at the shore end
	for k = 1, 5 do
		Kit.block(m, Vector3.new(W - 2, 1.2, 3), cf * CFrame.new(0, deckY - k * 1.4, L / 2 + k * 2.6), rgb(176, 130, 86), "Planks")
	end
	-- a ladder down to the water
	for y = 0, 12, 1.5 do
		Kit.block(m, Vector3.new(3, 0.4, 0.4), cf * CFrame.new(-W / 2 - 0.6, deckY - y, -L / 2 + 30), rgb(170, 170, 176), "Metal", DECOR)
	end
end

-- The harbour on the island's east end: a stone quay, a warehouse, a crane, crates and two
-- fishing boats up on cradles for repair (boats afloat would clip through the swell).
make.harbour = function(parent, rec, rng)
	local cf = Kit.at(rec)
	local m = Kit.model(parent, "Harbour")
	local quayTop = 0 -- the quay's top is the record's height, the town's
	Kit.block(m, Vector3.new(60, 48, 240), cf * CFrame.new(0, quayTop - 24, 0), rgb(176, 172, 164), "Stone")
	Kit.block(m, Vector3.new(61, 1.2, 241), cf * CFrame.new(0, quayTop + 0.6, 0), rgb(150, 146, 140), "Stone")
	for z = -110, 110, 22 do
		Kit.cyl(m, 2, 2.6, cf * CFrame.new(-28, quayTop + 2.5, z), rgb(60, 62, 70), "Metal")
	end
	local wh = cf * CFrame.new(8, quayTop + 1.2, 50)
	Kit.stand(m, Vector3.new(38, 22, 60), wh, rgb(196, 110, 80), "Bricks")
	roofGable(m, wh * Kit.yaw(90), 60, 38, 22, rgb(150, 160, 170))
	Kit.block(m, Vector3.new(0.6, 16, 18), wh * CFrame.new(-19.2, 8, 0), rgb(110, 116, 126), "Metal", DECOR)
	-- crane
	local crane = cf * CFrame.new(-18, quayTop + 1.2, -40)
	Kit.stand(m, Vector3.new(6, 2, 6), crane, rgb(70, 72, 80), "Metal")
	Kit.stand(m, Vector3.new(2.4, 34, 2.4), crane * CFrame.new(0, 2, 0), rgb(236, 190, 50), "Metal")
	Kit.block(m, Vector3.new(30, 2, 2.4), crane * CFrame.new(-10, 35, 0) * CFrame.Angles(0, 0, math.rad(12)), rgb(236, 190, 50), "Metal")
	Kit.block(m, Vector3.new(4, 4, 3), crane * CFrame.new(2, 33, 0), rgb(210, 70, 60), "Metal", DECOR)
	-- crates
	for _ = 1, 10 do
		Props.make.crate(m, { p = { (cf * CFrame.new(rng:NextNumber(5, 25), 0, rng:NextNumber(-100, 10))).Position.X, cf.Position.Y + quayTop + 1.2, (cf * CFrame.new(rng:NextNumber(5, 25), 0, rng:NextNumber(-100, 10))).Position.Z }, r = rng:NextNumber(0, 90) }, rng)
	end
	-- two boats on cradles
	for i, z in { -70, -15 } do
		local boat = cf * CFrame.new(-6, quayTop + 1.2, z) * Kit.yaw(90)
		for _, x in { -6, 6 } do
			Kit.stand(m, Vector3.new(2, 3, 9), boat * CFrame.new(x, 0, 0), rgb(110, 80, 56), "Planks")
		end
		local hull = if i == 1 then rgb(220, 70, 60) else rgb(60, 120, 200)
		Kit.block(m, Vector3.new(26, 4, 9), boat * CFrame.new(0, 5, 0), hull, "Planks")
		Kit.block(m, Vector3.new(24, 2, 6), boat * CFrame.new(0, 2.6, 0), Kit.mul(hull, 0.8), "Planks")
		Kit.wedge(m, Vector3.new(9, 6, 6), boat * CFrame.new(-16, 4, 0) * Kit.yaw(-90), hull, "Planks")
		Kit.block(m, Vector3.new(26.4, 0.6, 9.4), boat * CFrame.new(0, 7.2, 0), rgb(244, 240, 230), "Plain", DECOR)
		Kit.stand(m, Vector3.new(8, 6, 7), boat * CFrame.new(5, 7.2, 0), rgb(244, 240, 230), "Planks")
		Kit.block(m, Vector3.new(0.3, 2, 5), boat * CFrame.new(1, 11, 0), GLASS, nil, DECOR)
		Kit.stand(m, Vector3.new(0.8, 12, 0.8), boat * CFrame.new(-4, 7.2, 0), rgb(150, 150, 156), "Metal", DECOR)
	end
end

make.lookout = function(parent, rec, rng)
	local cf = Kit.at(rec)
	local wood = rgb(150, 108, 70)
	local m = Kit.model(parent, "Lookout")
	for _, x in { -4.5, 4.5 } do
		for _, z in { -4.5, 4.5 } do
			Kit.stand(m, Vector3.new(1.2, 16, 1.2), cf * CFrame.new(x, 0, z), wood, "Planks")
		end
	end
	Kit.stand(m, Vector3.new(12, 1, 12), cf * CFrame.new(0, 16, 0), wood, "Planks")
	for k = 0, 3 do
		local f = cf * Kit.yaw(k * 90)
		Kit.stand(m, Vector3.new(12, 0.5, 0.6), f * CFrame.new(0, 20, -5.7), wood, "Planks", DECOR)
		Kit.stand(m, Vector3.new(0.6, 8, 0.6), f * CFrame.new(-5.7, 17, -5.7), wood, "Planks", DECOR)
		Kit.wedge(m, Vector3.new(14, 4, 7), cf * CFrame.new(0, 27, 0) * Kit.yaw(k * 90) * CFrame.new(0, 0, -3.5), rgb(196, 96, 72), "Shingles")
	end
	for k = 1, 10 do
		Kit.block(m, Vector3.new(4, 0.6, 2), cf * CFrame.new(7, k * 1.5, -6 + k * 1.2), wood, "Planks")
	end
end

-- The broken sea wall that once kept the sea out of the old town.
make.seawall = function(parent, rec, rng)
	local cf = Kit.at(rec)
	local x = 0
	while x < 330 do
		if rng:NextNumber() > 0.18 then
			local h = 14 - x * 0.025 + rng:NextNumber(-2, 2)
			local tiltIt = if rng:NextNumber() < 0.25 then CFrame.Angles(math.rad(rng:NextNumber(-25, 25)), 0, math.rad(rng:NextNumber(-15, 15))) else CFrame.new()
			Kit.block(parent, Vector3.new(18, h + 30, 9), cf * CFrame.new(-x, h / 2 - 15 - x * 0.12, rng:NextNumber(-1.5, 1.5)) * tiltIt, Kit.vary(rgb(170, 166, 160), rng, 0.06), "Stone")
		end
		x += 19
	end
end

return Town
