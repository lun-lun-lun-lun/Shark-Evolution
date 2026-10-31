--!strict
-- Scripted camera and stand-in shark paths for the water bake-off. Pure functions of the leg and
-- time, so the server's replication focus and the client's camera agree.

local BakeoffConfig = require(script.Parent.BakeoffConfig)

export type Pose = {
	camera: CFrame,
	focus: Vector3,
	hero: CFrame,
	heroVisible: boolean,
	bots: { CFrame },
	botsVisible: boolean,
}

local Route = {}

local UP = Vector3.yAxis
local HIDDEN = CFrame.new(0, -5000, 0)
-- Seconds into the rays leg when the camera starts turning away from the sun.
local RAYS_TURN_START = 6
local ACTION_CENTRE = Vector3.new(10, 0, -10)

type Circler = {
	radius: number,
	turnRate: number,
	angle0: number,
	period: number,
	phase0: number,
	peak: number,
}

local HERO_CIRCLER: Circler = { radius = 22, turnRate = 0.35, angle0 = 0, period = 4.2, phase0 = 0, peak = 12 }
local BOT_CIRCLERS: { Circler } = {
	{ radius = 30, turnRate = -0.28, angle0 = 2.0, period = 3.6, phase0 = 0.33, peak = 7 },
	{ radius = 14, turnRate = 0.5, angle0 = 4.0, period = 4.8, phase0 = 0.66, peak = 6 },
	{ radius = 36, turnRate = 0.22, angle0 = 1.0, period = 5.4, phase0 = 0.15, peak = 9 },
}

function Route.newPose(): Pose
	return {
		camera = CFrame.identity,
		focus = Vector3.zero,
		hero = HIDDEN,
		heroVisible = false,
		bots = { HIDDEN, HIDDEN, HIDDEN },
		botsVisible = false,
	}
end

local function facing(position: Vector3, ahead: Vector3): CFrame
	if (ahead - position).Magnitude < 1e-4 then
		return CFrame.new(position)
	end
	return CFrame.lookAt(position, ahead)
end

-- Height of a shark on a breach cycle: cruising near -12 studs, then a leap that peaks at `peak`.
local function breachHeight(phase: number, peak: number): number
	if phase < 0.6 then
		return -12 + 1.5 * math.sin(phase / 0.6 * math.pi)
	end
	return -12 + (12 + peak) * math.sin((phase - 0.6) / 0.4 * math.pi)
end

local function circlerPosition(c: Circler, t: number): Vector3
	local angle = c.angle0 + c.turnRate * t
	local phase = (t / c.period + c.phase0) % 1
	return Vector3.new(
		ACTION_CENTRE.X + c.radius * math.cos(angle),
		breachHeight(phase, c.peak),
		ACTION_CENTRE.Z + c.radius * math.sin(angle)
	)
end

local function circlerPose(c: Circler, t: number): CFrame
	return facing(circlerPosition(c, t), circlerPosition(c, t + 0.05))
end

local function followPath(t: number): Vector3
	return Vector3.new(-120 + 28 * t, breachHeight((t / 5) % 1, 14), 40)
end

function Route.evaluate(leg: string, t: number, duration: number, sunDirection: Vector3, out: Pose)
	out.heroVisible = false
	out.botsVisible = false

	if leg == "deep" then
		local cameraPosition = Vector3.new(-40 + 6 * t, -110, 0)
		out.camera = CFrame.lookAt(cameraPosition, cameraPosition + Vector3.new(1, 0.22, 0))
		local hero = cameraPosition + Vector3.new(22, 4, 5)
		out.hero = facing(hero, hero + Vector3.xAxis)
		out.heroVisible = true
	elseif leg == "skim" then
		local angle = 0.12 * t
		local cameraPosition = Vector3.new(30 * math.cos(angle), -5, 30 * math.sin(angle))
		local tangent = Vector3.new(-math.sin(angle), 0, math.cos(angle))
		out.camera = CFrame.lookAt(cameraPosition, cameraPosition + tangent * 0.85 + UP * 0.55)
		local heroAngle = angle + 0.6
		local hero = Vector3.new(30 * math.cos(heroAngle), -2.5, 30 * math.sin(heroAngle))
		local ahead = Vector3.new(30 * math.cos(heroAngle + 0.01), -2.5, 30 * math.sin(heroAngle + 0.01))
		out.hero = facing(hero, ahead)
		out.heroVisible = true
	elseif leg == "rays" then
		-- 16 studs down, drifting slowly: looking up towards the sun, where the sun rays meet, then
		-- turning round to look down and away from it, where they meet again.
		local flat = Vector3.new(sunDirection.X, 0, sunDirection.Z)
		flat = if flat.Magnitude > 1e-3 then flat.Unit else Vector3.new(0, 0, -1)
		local along = Vector3.new(-flat.Z, 0, flat.X)
		local cameraPosition = Vector3.new(-60, -16, 40) + flat * (2 * t)
		local turn = math.clamp((t - RAYS_TURN_START) / (duration - RAYS_TURN_START), 0, 1)
		turn = turn * turn * (3 - 2 * turn)
		local heading = flat * math.cos(math.pi * turn) + along * math.sin(math.pi * turn)
		out.camera = CFrame.lookAt(cameraPosition, cameraPosition + heading + UP * (0.35 - 0.65 * turn))
		local hero = cameraPosition + flat * 30 + UP * 2 + along * (-20 + 40 * t / duration)
		out.hero = facing(hero, hero + along)
		out.heroVisible = true
	elseif leg == "watch" then
		local cameraPosition = ACTION_CENTRE + Vector3.new(-55, 9, -40)
		out.camera = CFrame.lookAt(cameraPosition, ACTION_CENTRE + UP)
		out.hero = circlerPose(HERO_CIRCLER, t)
		out.heroVisible = true
		for index, circler in BOT_CIRCLERS do
			out.bots[index] = circlerPose(circler, t)
		end
		out.botsVisible = true
	elseif leg == "follow" then
		local hero = followPath(t)
		out.hero = facing(hero, followPath(t + 0.05))
		out.heroVisible = true
		local cameraPosition = followPath(math.max(t - 0.7, 0)) + Vector3.new(0, 3, 0)
		out.camera = CFrame.lookAt(cameraPosition, hero + UP)
	elseif leg == "foam" then
		-- 18 studs up near the island, looking down across its shore and the dock posts, with
		-- whitecaps breaking around; a shark at 34 studs/s passes, leaving white water behind it.
		local drift = Vector3.new(-1.2 * t, 0, 0.6 * t)
		local cameraPosition = Vector3.new(-80, 15, 62) + drift
		out.camera = CFrame.lookAt(cameraPosition, Vector3.new(-112, 0, 102) + drift)
		local hero = Vector3.new(40 - 34 * t, -0.5, 66)
		out.hero = facing(hero, hero - Vector3.xAxis)
		out.heroVisible = true
	elseif leg == "above" then
		local flat = Vector3.new(sunDirection.X, 0, sunDirection.Z)
		flat = if flat.Magnitude > 1e-3 then flat.Unit else Vector3.new(0, 0, -1)
		local theta = math.rad(25) * math.sin(2 * math.pi * t / duration)
		local lookX = flat.X * math.cos(theta) - flat.Z * math.sin(theta)
		local lookZ = flat.Z * math.cos(theta) + flat.X * math.sin(theta)
		local pitch = math.rad(-7)
		local cameraPosition = Vector3.new(-30, 9, 60)
		local direction = Vector3.new(lookX * math.cos(pitch), math.sin(pitch), lookZ * math.cos(pitch))
		out.camera = CFrame.lookAt(cameraPosition, cameraPosition + direction)
		local front = cameraPosition + flat * 35
		local along = Vector3.new(-flat.Z, 0, flat.X)
		local hero = Vector3.new(front.X, -1.5, front.Z) + along * (-50 + 100 * t / duration)
		out.hero = facing(hero, hero + along)
		out.heroVisible = true
	elseif leg == "boost" then
		local half = duration / 2
		local speed = BakeoffConfig.BOOST_SPEED
		if t < half then
			local hero = Vector3.new(-40 + speed * t, -3, -30)
			out.hero = facing(hero, hero + Vector3.xAxis)
			out.camera = CFrame.lookAt(hero + Vector3.new(-26, -4, 3), hero + Vector3.new(0, 1.5, 0))
		else
			local hero = Vector3.new(-40 + speed * half - speed * (t - half), -3, 30)
			out.hero = facing(hero, hero - Vector3.xAxis)
			out.camera = CFrame.lookAt(hero + Vector3.new(26, 9, 4), hero)
		end
		out.heroVisible = true
	else
		-- Intro, title gaps and the end: an overview of the island and dock from just above the water.
		local cameraPosition = Vector3.new(-20, 14, 20)
		out.camera = CFrame.lookAt(cameraPosition, Vector3.new(-90, 0, 110))
	end

	out.focus = out.camera.Position
end

return Route
