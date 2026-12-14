--!strict
-- Spec: wiki/systems/map.md (Landmarks)
-- The one-off landmarks players steer by. Every bearing from spawn has one that breaks the
-- surface: the lighthouse (north-east), the big galleon's masts (north-east, farther), Mount
-- Brimstud's smoke (west), the drowned clock tower (west), the Rusty Rig (south-east) and the town
-- (south). Under water each biome has its own: the whale fall, the sub wreck, the grotto head.
-- Each landmark is a Model; the ones that break the surface keep a LevelOfDetail stand-in.

local Kit = need("Kit")
local Props = need("Props")

local Landmarks = {}
local make: { [string]: (Instance, { [string]: any }, Random) -> () } = {}
Landmarks.make = make

local rgb = Kit.rgb
local DECOR = Kit.DECOR

local function farModel(parent: Instance, name: string): Model
	local m = Kit.model(parent, name)
	m.LevelOfDetail = Enum.ModelLevelOfDetail.StreamingMesh
	return m
end

local function particles(parent: BasePart, colour: Color3, props: { [string]: any })
	local e = Instance.new("ParticleEmitter")
	e.Color = ColorSequence.new(colour)
	for k, v in props do
		(e :: any)[k] = v
	end
	e.Parent = parent
	return e
end

-- Studpoint Light: a red and white banded tower on the reef's north-east islet, about 130 studs
-- above the sea, with a lit lantern for night.
make.lighthouse = function(parent, rec, rng)
	local m = farModel(parent, "StudpointLight")
	local cf = Kit.at(rec)
	local red, white = rgb(222, 66, 58), rgb(246, 244, 238)
	Kit.cyl(m, 36, 4, cf * CFrame.new(0, 2, 0), rgb(172, 170, 162), "Stone")
	local y = 4
	local d = 18
	for band = 1, 8 do
		local colour = if band % 2 == 1 then red else white
		Kit.cyl(m, d, 10, cf * CFrame.new(0, y + 5, 0), colour, "Plain")
		Kit.cyl(m, d + 0.8, 0.6, cf * CFrame.new(0, y + 10, 0), Kit.mul(colour, 0.8), nil, DECOR)
		if band == 3 or band == 6 then
			for _, a in { 0, 180 } do
				Kit.block(m, Vector3.new(2, 3.4, 0.6), cf * Kit.yaw(a + band * 25) * CFrame.new(0, y + 5, -d / 2 + 0.1), rgb(40, 54, 74), nil, DECOR)
			end
		end
		y += 10
		d -= 0.7
	end
	Kit.block(m, Vector3.new(4.4, 8, 0.8), cf * CFrame.new(0, 8, -9), rgb(96, 64, 44), "Planks", DECOR)
	-- gallery and railing
	Kit.cyl(m, d + 6, 1.2, cf * CFrame.new(0, y + 0.6, 0), rgb(70, 74, 84), "Metal")
	for k = 0, 15 do
		Kit.stand(m, Vector3.new(0.4, 3.4, 0.4), cf * Kit.yaw(k * 22.5) * CFrame.new(0, y + 1.2, -(d + 5) / 2), rgb(70, 74, 84), "Metal", DECOR)
	end
	for k = 0, 7 do
		Kit.block(m, Vector3.new(0.4, 0.4, (d + 5) * 0.41), cf * Kit.yaw(k * 45 + 22.5) * CFrame.new(-(d + 5) / 2 * 0.924, y + 4.4, 0), rgb(70, 74, 84), "Metal", DECOR)
	end
	-- lantern room
	local lantern = Kit.cyl(m, 10, 8, cf * CFrame.new(0, y + 5.2, 0), rgb(220, 240, 255), Enum.Material.Glass, { transparency = 0.4, shadow = false })
	local lamp = Kit.glow(m, Vector3.new(4, 4, 4), cf * CFrame.new(0, y + 5.2, 0), rgb(255, 240, 170), "Ball")
	local light = Instance.new("PointLight")
	light.Range = 50
	light.Brightness = 2
	light.Color = rgb(255, 236, 180)
	light.Parent = lamp
	local _ = lantern
	for k = 0, 5 do
		Kit.block(m, Vector3.new(0.4, 8, 0.4), cf * Kit.yaw(k * 60) * CFrame.new(0, y + 5.2, -5), rgb(60, 62, 70), "Metal", DECOR)
	end
	Kit.cyl(m, 11.5, 1, cf * CFrame.new(0, y + 9.7, 0), rgb(60, 62, 70), "Metal")
	Kit.ball(m, 10, cf * CFrame.new(0, y + 10.2, 0), red, "Plain")
	Kit.cyl(m, 0.5, 6, cf * CFrame.new(0, y + 17, 0), rgb(60, 62, 70), "Metal", DECOR)
	Kit.ball(m, 1.2, cf * CFrame.new(0, y + 20, 0), rgb(236, 196, 90), nil, DECOR)
	-- keeper's cottage
	local house = cf * CFrame.new(16, 0, 10) * Kit.yaw(20)
	Kit.stand(m, Vector3.new(14, 9, 11), house * CFrame.new(0, 4, 0), white, "Bricks")
	Kit.wedge(m, Vector3.new(15, 5, 6.5), house * CFrame.new(0, 15.5, 2.75) * Kit.yaw(180), red, "Shingles")
	Kit.wedge(m, Vector3.new(15, 5, 6.5), house * CFrame.new(0, 15.5, -2.75), red, "Shingles")
	Kit.block(m, Vector3.new(3.6, 6.6, 0.4), house * CFrame.new(-3, 7.3, -5.6), rgb(52, 110, 76), "Planks", DECOR)
	Kit.block(m, Vector3.new(3.6, 3.6, 0.4), house * CFrame.new(3, 9, -5.6), rgb(152, 192, 230), nil, DECOR)
end

-- Mount Brimstud's crater: a lava lake, floating crust and a smoke plume seen from across the map.
make.volcano_crater = function(parent, rec, rng)
	local m = farModel(parent, "BrimstudCrater")
	local cf = Kit.at(rec)
	local lava = Kit.glow(m, Vector3.new(124, 1, 124), cf * CFrame.new(0, 0.7, 0), rgb(255, 110, 30), "Cylinder")
	for _ = 1, 14 do
		local a = rng:NextNumber(0, math.pi * 2)
		local r = rng:NextNumber(5, 52)
		Kit.block(m, Vector3.new(rng:NextNumber(6, 16), 1.6, rng:NextNumber(6, 14)), cf * CFrame.new(math.cos(a) * r, 1.3, math.sin(a) * r) * Kit.yaw(rng:NextNumber(0, 90)), rgb(46, 38, 36), "Rock")
	end
	particles(lava, rgb(150, 146, 146), {
		Rate = 3, Lifetime = NumberRange.new(22, 30), Speed = NumberRange.new(10, 16), SpreadAngle = Vector2.new(10, 10),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 24), NumberSequenceKeypoint.new(1, 90) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(0.7, 0.6), NumberSequenceKeypoint.new(1, 1) }),
		Acceleration = Vector3.new(4, 2, 0), LightInfluence = 1, EmissionDirection = Enum.NormalId.Top,
		RotSpeed = NumberRange.new(-10, 10), Rotation = NumberRange.new(0, 360),
	})
	particles(lava, rgb(255, 170, 60), {
		Rate = 6, Lifetime = NumberRange.new(1.5, 2.5), Speed = NumberRange.new(20, 34), SpreadAngle = Vector2.new(30, 30),
		Size = NumberSequence.new(1.6), Acceleration = Vector3.new(0, -30, 0), LightEmission = 1, EmissionDirection = Enum.NormalId.Top,
	})
	-- Lava falls: a glowing run along each terrace top and a fall down each cliff, to the sea.
	for _, stream in rec.streams or {} do
		for i = 1, #stream - 1 do
			local a, b = stream[i], stream[i + 1]
			local pa = Vector3.new(a[1], a[2], a[3])
			local pb = Vector3.new(b[1], b[2], b[3])
			local flatB = Vector3.new(pb.X, pa.Y, pb.Z)
			local dir = (flatB - pa).Unit
			local colour = Kit.vary(rgb(255, 112, 32), rng, 0.06)
			if math.abs(a[2] - b[2]) < 0.5 then
				local len = (flatB - pa).Magnitude + 2
				Kit.glow(m, Vector3.new(10, 0.6, len), CFrame.lookAt((pa + flatB) / 2 + Vector3.new(0, 0.3, 0), flatB + Vector3.new(0, 0.3, 0)), colour)
			else
				local edge = flatB - dir * 5
				local len = (edge - pa).Magnitude + 2
				if len > 1 then
					Kit.glow(m, Vector3.new(10, 0.6, len), CFrame.lookAt((pa + edge) / 2 + Vector3.new(0, 0.3, 0), edge + Vector3.new(0, 0.3, 0)), colour)
				end
				local top, bottom = a[2], b[2]
				local mid = Vector3.new(edge.X, (top + bottom) / 2, edge.Z)
				Kit.glow(m, Vector3.new(10, math.abs(top - bottom) + 0.6, 1.4), CFrame.lookAt(mid, mid + dir), colour)
			end
		end
		local last = stream[#stream]
		if last then
			local steam = Kit.block(m, Vector3.new(4, 1, 4), CFrame.new(last[1], 1, last[3]), rgb(255, 255, 255), nil, { collide = false, shadow = false, query = false, transparency = 1 })
			particles(steam, rgb(236, 240, 244), {
				Rate = 8, Lifetime = NumberRange.new(4, 6), Speed = NumberRange.new(6, 10), SpreadAngle = Vector2.new(20, 20),
				Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 6), NumberSequenceKeypoint.new(1, 24) }),
				Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.4), NumberSequenceKeypoint.new(1, 1) }),
				EmissionDirection = Enum.NormalId.Top, LightInfluence = 1,
			})
		end
	end
end

-- The Blue Hole's rim: a ring of rocks and coral round the shaft, and lights far down it that hint
-- at the Sunless Grotto.
make.blue_hole_ring = function(parent, rec, rng)
	local m = Kit.model(parent, "BlueHoleRim")
	local cf = Kit.at(rec)
	local r = rec.r or 86
	for k = 0, 17 do
		local a = k / 18 * math.pi * 2
		local at = cf * CFrame.new(math.cos(a) * (r + 6), 0, math.sin(a) * (r + 6))
		Kit.stand(m, Vector3.new(rng:NextNumber(10, 18), rng:NextNumber(3, 8), rng:NextNumber(8, 12)), at * Kit.yaw(-math.deg(a)) * CFrame.Angles(0, 0, math.rad(rng:NextNumber(-10, 10))), Kit.vary(rgb(186, 176, 160), rng, 0.06), "Rock")
		if k % 2 == 0 then
			local kind = Kit.pick(rng, { "coral_brain", "coral_branch", "coral_table", "anemone", "coral_fan" })
			local p = (at * CFrame.new(0, 4, 0)).Position
			Props.make[kind](m, { p = { p.X, p.Y, p.Z }, r = rng:NextNumber(0, 360) }, rng)
		end
	end
	for _, depth in { -120, -200, -280, -350 } do
		for k = 0, 3 do
			local a = k * math.pi / 2 + depth * 0.01
			local at = CFrame.new(cf.Position.X + math.cos(a) * (r - 4), depth, cf.Position.Z + math.sin(a) * (r - 4))
			Props.make.crystal(m, { p = { at.Position.X, at.Position.Y, at.Position.Z }, r = 0 }, rng)
		end
	end
end

-- A galleon of planks, lying on the seabed. `tilt` rolls it, `broken` snaps it and its masts.
make.galleon = function(parent, rec, rng)
	local L = rec.length or 120
	local B = L * 0.27
	local Hh = L * 0.2
	local masts = rec.masts or 3
	local mastH = rec.mast_h or 90
	local broken = rec.broken == true
	local m = if mastH > 120 then farModel(parent, "Galleon") else Kit.model(parent, "Galleon")
	local cf = Kit.at(rec) * CFrame.Angles(0, 0, math.rad(rec.tilt or 0)) * CFrame.new(0, -Hh * 0.12, 0)
	local wood = rgb(104, 72, 50)
	local light = rgb(150, 110, 74)
	local tiers = { { 0.5, 0.0, 0.34, 0.8 }, { 0.78, 0.34, 0.33, 0.9 }, { 1.0, 0.67, 0.33, 1.0 } } -- width, base, height, length (fractions)
	local gapZ = if broken then rng:NextNumber(-0.15, 0.15) * L else nil
	local function hullBlock(size: Vector3, at: CFrame, colour: Color3)
		if gapZ then
			-- split the block around the break, leaving a gap
			local local0 = (cf:PointToObjectSpace(at.Position)).Z
			local back = size.Z / 2 + local0 - (gapZ + 6)
			local front = (gapZ - 6) - (local0 - size.Z / 2)
			if front > 1 then
				Kit.block(m, Vector3.new(size.X, size.Y, front), at * CFrame.new(0, 0, -size.Z / 2 + front / 2), colour, "Planks")
			end
			if back > 1 then
				Kit.block(m, Vector3.new(size.X, size.Y, back), at * CFrame.new(0, 0, size.Z / 2 - back / 2) * CFrame.Angles(math.rad(4), 0, math.rad(6)), colour, "Planks")
			end
		else
			Kit.block(m, size, at, colour, "Planks")
		end
	end
	Kit.block(m, Vector3.new(B * 0.22, 2, L * 0.86), cf * CFrame.new(0, 1, 0), Kit.mul(wood, 0.8), "Planks")
	for _, t in tiers do
		local w, base, h, len = B * t[1], Hh * t[2], Hh * t[3], L * t[4]
		hullBlock(Vector3.new(w, h, len * 0.82), cf * CFrame.new(0, base + h / 2 + 1, len * 0.05), Kit.vary(wood, rng, 0.05))
		-- the bow: two wedges meeting in a point at local -Z
		for _, side in { -1, 1 } do
			Kit.wedge(m, Vector3.new(h, w / 2, len * 0.22), cf * CFrame.new(side * w / 4, base + h / 2 + 1, -len * 0.36) * CFrame.Angles(0, 0, math.rad(-side * 90)), Kit.vary(wood, rng, 0.05), "Planks")
		end
	end
	-- deck, rails, stern castle
	local deckY = Hh + 1
	hullBlock(Vector3.new(B * 0.94, 0.8, L * 0.86), cf * CFrame.new(0, deckY + 0.4, L * 0.04), light)
	for _, side in { -1, 1 } do
		Kit.block(m, Vector3.new(0.8, 3, L * 0.8), cf * CFrame.new(side * B * 0.46, deckY + 2, L * 0.05), Kit.mul(wood, 0.9), "Planks", DECOR)
		for k = -2, 2 do
			Kit.cylX(m, 1.6, 5, cf * CFrame.new(side * (B / 2 + 1), Hh * 0.75, k * L * 0.12) * Kit.yaw(0), rgb(56, 58, 64), "Metal", DECOR)
		end
	end
	local stern = cf * CFrame.new(0, deckY + 0.8, L * 0.38)
	Kit.stand(m, Vector3.new(B * 0.92, Hh * 0.45, L * 0.2), stern, Kit.vary(wood, rng, 0.05), "Planks")
	Kit.stand(m, Vector3.new(B * 0.96, 0.8, L * 0.21), stern * CFrame.new(0, Hh * 0.45, 0), light, "Planks")
	for k = -1, 1 do
		Kit.block(m, Vector3.new(2.6, 2.6, 0.5), stern * CFrame.new(k * B * 0.25, Hh * 0.25, L * 0.1 + 0.2), rgb(255, 200, 90), Enum.Material.Neon, DECOR)
	end
	-- masts, yards and tattered sails
	local sailTex = need("MapTextures").ids.sail
	for i = 1, masts do
		local z = (if masts == 1 then 0 else -0.3 + 0.6 * (i - 1) / (masts - 1)) * L
		local h = mastH * (if i == math.ceil(masts / 2) then 1 else 0.82)
		local snapped = broken and rng:NextNumber() < 0.6
		local hh = if snapped then h * rng:NextNumber(0.25, 0.5) else h
		local base = cf * CFrame.new(0, deckY, z)
		Kit.cyl(m, 2.4, hh, base * CFrame.new(0, hh / 2, 0), Kit.vary(wood, rng, 0.04), "Planks")
		if snapped then
			-- the rest of the mast lies on the seabed beside the hull
			Kit.cylX(m, 2.2, h - hh, base * CFrame.new(B * 0.6 + (h - hh) / 2, -deckY + 1.5, rng:NextNumber(-6, 6)) * Kit.yaw(rng:NextNumber(-30, 30)), Kit.vary(wood, rng, 0.04), "Planks")
		else
			for _, f in { 0.5, 0.8 } do
				local yardW = B * (if f < 0.6 then 1.5 else 1.1)
				Kit.cylX(m, 1.3, yardW, base * CFrame.new(0, h * f, 0), wood, "Planks", DECOR)
				local sailH = h * 0.24 * rng:NextNumber(0.5, 1)
				local sail = Kit.block(m, Vector3.new(yardW * 0.9, sailH, 0.4), base * CFrame.new(0, h * f - sailH / 2 - 0.8, 0.6), rgb(232, 222, 192), "Plain", DECOR)
				if sailTex then
					Kit.decal(sail, Enum.NormalId.Front, sailTex, 0.1)
					Kit.decal(sail, Enum.NormalId.Back, sailTex, 0.1)
				end
			end
			if i == math.ceil(masts / 2) then
				Kit.cyl(m, 6, 2.4, base * CFrame.new(0, h * 0.9, 0), wood, "Planks", DECOR)
			end
		end
	end
	-- the sea has started to claim it
	for _ = 1, 6 do
		local kind = Kit.pick(rng, { "coral_brain", "anemone", "sponge", "coral_fan", "seagrass" })
		local p = (cf * CFrame.new(rng:NextNumber(-B * 0.4, B * 0.4), deckY + 0.8, rng:NextNumber(-L * 0.35, L * 0.3))).Position
		Props.make[kind](m, { p = { p.X, p.Y, p.Z }, r = rng:NextNumber(0, 360) }, rng)
	end
end

-- A whale fall: the bones of a 420-stud whale on the abyss floor, for scale next to the giants.
make.whale_fall = function(parent, rec, rng)
	local m = Kit.model(parent, "WhaleFall")
	local cf = Kit.at(rec)
	local L = rec.length or 420
	local bone = rgb(232, 226, 206)
	local skull = cf * CFrame.new(0, 10, -L / 2 + 40)
	Kit.block(m, Vector3.new(50, 22, 80), skull, bone, "Plain")
	Kit.block(m, Vector3.new(36, 14, 40), skull * CFrame.new(0, 4, -50) * CFrame.Angles(math.rad(-8), 0, 0), Kit.mul(bone, 0.96), "Plain")
	for _, side in { -1, 1 } do
		Kit.block(m, Vector3.new(6, 6, 110), skull * CFrame.new(side * 20, -10, -40) * Kit.yaw(side * 8), Kit.mul(bone, 0.94), "Plain")
	end
	local n = 36
	for i = 0, n - 1 do
		local t = i / (n - 1)
		local z = -L / 2 + 100 + t * (L - 110)
		local x = math.sin(t * 2.4) * 22
		local s = 10 * (1 - t * 0.7)
		local v = cf * CFrame.new(x, s / 2, z) * CFrame.Angles(0, math.cos(t * 2.4) * 0.3, 0)
		Kit.block(m, Vector3.new(s, s, s * 0.7), v, Kit.vary(bone, rng, 0.04), "Plain")
		Kit.block(m, Vector3.new(s * 0.25, s * 1.3, s * 0.3), v * CFrame.new(0, s * 1.1, 0), bone, "Plain", DECOR)
		if i < 14 then
			for _, side in { -1, 1 } do
				local rib = v * CFrame.new(side * s * 0.5, s * 0.3, 0)
				Kit.block(m, Vector3.new(2.6, 2.6, 2.6 + 22), rib * CFrame.new(side * 11, 2, 0) * Kit.yaw(90) * CFrame.Angles(math.rad(side * 20), 0, 0), Kit.mul(bone, 0.95), "Plain", DECOR)
				Kit.block(m, Vector3.new(2.4, 18, 2.4), rib * CFrame.new(side * 23, -6, 0) * CFrame.Angles(0, 0, math.rad(side * -20)), Kit.mul(bone, 0.93), "Plain", DECOR)
			end
		end
		Kit.breathe(400)
	end
	for _ = 1, 10 do
		Kit.glow(m, Vector3.new(rng:NextNumber(4, 10), 0.4, rng:NextNumber(4, 10)), cf * CFrame.new(rng:NextNumber(-40, 40), 0.3, rng:NextNumber(-L / 2, L / 2)) * Kit.yaw(rng:NextNumber(0, 90)), rgb(170, 240, 220))
	end
end

-- A generic attack submarine, sunk and rolled on its side in the abyss.
make.sub_wreck = function(parent, rec, rng)
	local m = Kit.model(parent, "SubWreck")
	local L = rec.length or 150
	local cf = Kit.at(rec) * CFrame.new(0, 7, 0) * CFrame.Angles(0, 0, math.rad(18))
	local hull = rgb(72, 78, 88)
	Kit.cylX(m, 18, L * 0.72, cf * Kit.yaw(90), hull, "Metal")
	Kit.ball(m, 18, cf * CFrame.new(0, 0, -L * 0.36), hull, "Metal")
	Kit.block(m, Vector3.new(4, 3, L * 0.7), cf * CFrame.new(0, -8, 0), rgb(150, 50, 46), "Metal", DECOR)
	local d = 16
	for k = 1, 3 do
		Kit.cylX(m, d, 10, cf * CFrame.new(0, 0, L * 0.36 + k * 9) * Kit.yaw(90), hull, "Metal")
		d -= 4.5
	end
	for _, a in { 0, 90, 180, 270 } do
		Kit.block(m, Vector3.new(0.8, 14, 8), cf * CFrame.new(0, 0, L * 0.36 + 22) * CFrame.Angles(0, 0, math.rad(a)) * CFrame.new(0, 7, 0), hull, "Metal")
	end
	for k = 0, 4 do
		Kit.block(m, Vector3.new(0.6, 5, 2), cf * CFrame.new(0, 0, L * 0.36 + 30) * CFrame.Angles(0, 0, math.rad(k * 72)) * CFrame.new(0, 2.5, 0), rgb(150, 120, 70), "Metal", DECOR)
	end
	local sail = cf * CFrame.new(0, 14, -L * 0.12)
	Kit.block(m, Vector3.new(9, 14, 22), sail, hull, "Metal")
	Kit.cyl(m, 9, 14, sail * CFrame.new(0, 0, -11), hull, "Metal")
	Kit.block(m, Vector3.new(26, 0.8, 5), sail * CFrame.new(0, 3, -4), hull, "Metal", DECOR)
	Kit.glow(m, Vector3.new(2, 2, 0.4), sail * CFrame.new(0, 4, -15.5), rgb(255, 210, 100))
end

-- A giant stone head in the Sunless Grotto, half-buried, with glowing eyes: an old classic head
-- with a stud on top, made long ago by someone.
make.grotto_head = function(parent, rec, rng)
	local m = Kit.model(parent, "GrottoHead")
	local cf = Kit.at(rec) * CFrame.new(0, 14, 0) * CFrame.Angles(math.rad(10), 0, math.rad(-8))
	local stone = rgb(124, 122, 136)
	Kit.cyl(m, 58, 50, cf, stone, "Rock")
	Kit.cyl(m, 26, 10, cf * CFrame.new(0, 30, 0), Kit.mul(stone, 0.95), "Rock")
	for _, x in { -11, 11 } do
		Kit.glow(m, Vector3.new(8, 3.2, 1), cf * CFrame.new(x, 6, -28.6), rgb(110, 240, 255))
	end
	for _ = 1, 8 do
		local a = rng:NextNumber(0, math.pi * 2)
		Kit.plate(m, rng:NextNumber(4, 9), rng:NextNumber(4, 9), cf * CFrame.new(math.cos(a) * 20, 25.2, math.sin(a) * 20) * Kit.yaw(rng:NextNumber(0, 90)), rgb(84, 120, 96))
	end
	for k = 1, 5 do
		local a = k * 1.2
		local p = (Kit.at(rec) * CFrame.new(math.cos(a) * 45, 0, math.sin(a) * 45)).Position
		Props.make.crystal(m, { p = { p.X, p.Y, p.Z }, r = 0 }, rng)
	end
end

make.seamount_marker = function(parent, rec, rng)
	-- The spires carry their coral crowns from the scatter; nothing to add here.
end

-- The Rusty Rig: an abandoned platform on four legs, its burning flare a light at night.
make.rig = function(parent, rec, rng)
	local m = farModel(parent, "RustyRig")
	local cf = Kit.at(rec)
	local deck = 30 - cf.Position.Y
	local yellow, rust, grey = rgb(222, 176, 64), rgb(176, 92, 56), rgb(112, 118, 128)
	for _, x in { -26, 26 } do
		for _, z in { -26, 26 } do
			Kit.cyl(m, 7, deck, cf * CFrame.new(x, deck / 2, z), Kit.vary(yellow, rng, 0.05), "Metal")
		end
	end
	for level = 1, 3 do
		local y = deck * level / 4
		for k = 0, 3 do
			local side = cf * Kit.yaw(k * 90) * CFrame.new(0, y, -26)
			Kit.block(m, Vector3.new(73, 2, 2), side * CFrame.Angles(0, 0, math.rad(22)), rust, "Metal", DECOR)
			Kit.block(m, Vector3.new(73, 2, 2), side * CFrame.Angles(0, 0, math.rad(-22)), rust, "Metal", DECOR)
		end
	end
	Kit.block(m, Vector3.new(72, 4, 72), cf * CFrame.new(0, deck + 2, 0), grey, "Metal")
	for k = 0, 3 do
		Kit.block(m, Vector3.new(72, 0.6, 0.6), cf * Kit.yaw(k * 90) * CFrame.new(0, deck + 7.5, -35.7), yellow, "Metal", DECOR)
		for x = -34, 34, 8.5 do
			Kit.stand(m, Vector3.new(0.5, 3.5, 0.5), cf * Kit.yaw(k * 90) * CFrame.new(x, deck + 4, -35.7), yellow, "Metal", DECOR)
		end
	end
	-- derrick
	local base = cf * CFrame.new(-14, deck + 4, -14)
	local H = 54
	for _, c in { { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } } do
		local a = (base * CFrame.new(c[1] * 8, 0, c[2] * 8)).Position
		local b = (base * CFrame.new(c[1] * 2, H, c[2] * 2)).Position
		Kit.block(m, Vector3.new(1.4, (b - a).Magnitude, 1.4), CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(math.pi / 2, 0, 0), rgb(196, 70, 54), "Metal")
	end
	for y = 8, H - 6, 9 do
		local s = 16 - 12 * y / H
		for k = 0, 3 do
			Kit.block(m, Vector3.new(s, 0.8, 0.8), base * Kit.yaw(k * 90) * CFrame.new(0, y, -s / 2), rgb(240, 236, 226), "Metal", DECOR)
		end
	end
	-- deck modules and a crane
	Kit.stand(m, Vector3.new(22, 12, 16), cf * CFrame.new(16, deck + 4, 12), rgb(240, 236, 226), "Metal")
	Kit.stand(m, Vector3.new(16, 9, 14), cf * CFrame.new(16, deck + 16, 12), rgb(236, 120, 60), "Metal")
	for x = 8, 24, 5 do
		Kit.block(m, Vector3.new(2.4, 2.4, 0.4), cf * CFrame.new(x, deck + 10, 3.8), rgb(40, 54, 74), nil, DECOR)
	end
	local crane = cf * CFrame.new(24, deck + 4, -22)
	Kit.cyl(m, 4, 10, crane * CFrame.new(0, 5, 0), yellow, "Metal")
	Kit.block(m, Vector3.new(2.4, 2.4, 40), crane * CFrame.new(0, 12, 16) * CFrame.Angles(math.rad(-20), 0, 0), yellow, "Metal")
	-- helipad on struts over the corner
	local pad = cf * CFrame.new(-30, deck + 10, 30)
	Kit.cyl(m, 30, 0.8, pad, rgb(70, 96, 84), "Metal")
	Kit.block(m, Vector3.new(1.6, 0.1, 10), pad * CFrame.new(-3, 0.45, 0), rgb(244, 244, 236), nil, DECOR)
	Kit.block(m, Vector3.new(1.6, 0.1, 10), pad * CFrame.new(3, 0.45, 0), rgb(244, 244, 236), nil, DECOR)
	Kit.block(m, Vector3.new(6, 0.1, 1.6), pad * CFrame.new(0, 0.45, 0), rgb(244, 244, 236), nil, DECOR)
	for _, s in { -1, 1 } do
		Kit.block(m, Vector3.new(1.2, 9, 1.2), pad * CFrame.new(s * 8, -4.6, -s * 8), grey, "Metal", DECOR)
	end
	-- flare boom with its flame
	local boom = cf * CFrame.new(36, deck + 8, -10) * Kit.yaw(-30)
	Kit.block(m, Vector3.new(30, 1.6, 1.6), boom * CFrame.new(15, 4, 0) * CFrame.Angles(0, 0, math.rad(15)), grey, "Metal", DECOR)
	local flame = Kit.glow(m, Vector3.new(3, 3, 3), boom * CFrame.new(30, 8.5, 0), rgb(255, 150, 50), "Ball")
	particles(flame, rgb(255, 160, 60), {
		Rate = 14, Lifetime = NumberRange.new(0.6, 1.2), Speed = NumberRange.new(6, 10), SpreadAngle = Vector2.new(12, 12),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 4), NumberSequenceKeypoint.new(1, 1) }), LightEmission = 1,
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(1, 1) }), EmissionDirection = Enum.NormalId.Top,
	})
	local light = Instance.new("PointLight")
	light.Range = 40
	light.Brightness = 2
	light.Color = rgb(255, 170, 80)
	light.Parent = flame
	-- pipes down to the seabed
	for _, x in { -6, 6 } do
		Kit.cyl(m, 2, deck, cf * CFrame.new(x, deck / 2, 30), rust, "Metal", DECOR)
	end
end

-- The drowned clock tower: the old town hall's tower, rising out of the sea west of Studport.
make.clock_tower = function(parent, rec, rng)
	local m = farModel(parent, "ClockTower")
	local cf = Kit.at(rec)
	local h = rec.height or 84
	local brick = rgb(184, 104, 86)
	local trim = rgb(226, 214, 190)
	Kit.stand(m, Vector3.new(30, 4, 30), cf, rgb(150, 150, 156), "Stone")
	Kit.stand(m, Vector3.new(24, h, 24), cf * CFrame.new(0, 4, 0), brick, "Bricks")
	local y = 6
	local long = true
	while y < h + 2 do
		local q = if long then 3.2 else 2.2
		for _, c in { { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } } do
			Kit.block(m, Vector3.new(q, 3, q), cf * CFrame.new(c[1] * (12 - q / 2 + 0.3), y + 1.5, c[2] * (12 - q / 2 + 0.3)), trim, "Plain", DECOR)
		end
		long = not long
		y += 3.4
	end
	for level = 1, 4 do
		for k = 0, 3 do
			Kit.block(m, Vector3.new(4, 8, 0.6), cf * Kit.yaw(k * 90) * CFrame.new(0, level * 16 + 2, -12.2), rgb(24, 34, 52), nil, DECOR)
		end
	end
	-- clock stage
	local top = cf * CFrame.new(0, h + 4, 0)
	Kit.stand(m, Vector3.new(27, 2, 27), top, trim, "Plain")
	Kit.stand(m, Vector3.new(25, 14, 25), top * CFrame.new(0, 2, 0), brick, "Bricks")
	for k = 0, 3 do
		local face = top * Kit.yaw(k * 90)
		Kit.cylX(m, 12, 0.8, face * CFrame.new(0, 9, -12.7) * Kit.yaw(90), rgb(250, 248, 240), nil, DECOR)
		Kit.cylX(m, 13, 0.6, face * CFrame.new(0, 9, -12.5) * Kit.yaw(90), rgb(60, 54, 50), nil, DECOR)
		Kit.block(m, Vector3.new(0.6, 4.6, 0.3), face * CFrame.new(0, 10.6, -13.2), rgb(30, 30, 36), nil, DECOR)
		Kit.block(m, Vector3.new(3.4, 0.6, 0.3), face * CFrame.new(1.4, 9, -13.2) * CFrame.Angles(0, 0, math.rad(-30)), rgb(30, 30, 36), nil, DECOR)
	end
	Kit.stand(m, Vector3.new(27, 1.6, 27), top * CFrame.new(0, 16, 0), trim, "Plain")
	for k = 0, 3 do
		Kit.wedge(m, Vector3.new(26, 16, 13), top * CFrame.new(0, 25.6, 0) * Kit.yaw(k * 90) * CFrame.new(0, 0, -6.5), rgb(70, 112, 104), "Shingles")
	end
	Kit.cyl(m, 0.8, 9, top * CFrame.new(0, 38, 0), rgb(236, 196, 90), "Metal", DECOR)
	Kit.ball(m, 2, top * CFrame.new(0, 43, 0), rgb(236, 196, 90), nil, DECOR)
	-- the lower half is grown over
	local onWall = CFrame.Angles(math.pi / 2, 0, 0)
	for _ = 1, 16 do
		local k = rng:NextInteger(0, 3)
		Kit.plate(m, rng:NextNumber(3, 6), rng:NextNumber(3, 6), cf * Kit.yaw(k * 90) * CFrame.new(rng:NextNumber(-9, 9), rng:NextNumber(6, h * 0.55), -12.4) * onWall, Kit.vary(rgb(84, 140, 70), rng, 0.1))
	end
end

return Landmarks
