--!strict
-- Spec: wiki/systems/sound-effects.md
-- Your shark's own sounds, read off the movement each frame rather than sent by it: the water rush by speed, a swish on
-- each tail beat, turns and turning round, boosts and the boost running out, leaving the water and coming back in (a
-- clean dive or a belly flop, by how flat it lands), the beach, the wake at the surface and the bubble trail deep down.
-- Also the camera crossing the surface, the sea's bed under or above it with its sprinkles, hunger starting, health at
-- nothing, and arriving back in the lagoon.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))

local Shared = ReplicatedStorage:WaitForChild("Shared")
local SwimStep = require(Shared:WaitForChild("Movement"):WaitForChild("SwimStep"))
local Client = script.Parent.Parent
local SharkController = require(Client:WaitForChild("Movement"):WaitForChild("SharkController"))
local SharkLooks = require(Client:WaitForChild("Look"):WaitForChild("SharkLooks"))
local Sfx = require(script.Parent.Sfx)

local SharkSounds = {}

-- A landing steeper than this (the share of the speed going down) is a clean dive; flatter, with the body near level,
-- a belly flop. Faster than STRONG times swim speed, it also whumps.
local DIVE_STEEP = 0.55
local FLOP_LEVEL = 0.35
local STRONG = 1.2
-- A turn at more than this share of the shark's turn rate swishes.
local HARD_TURN = 0.8
-- The camera crossing the surface, with this much give either way so a bob doesn't chatter.
local CROSSING_GIVE = 0.5
-- Sprinkles over the underwater bed: seconds between each kind, at random within the range.
local SPRINKLES = {
	{ key = "world.bubble", every = { 1.5, 4 } },
	{ key = "world.crackle", every = { 4, 9 } },
	{ key = "world.far", every = { 10, 25 } },
}
-- A teleport this far is an arrival (a respawn or reset), not the server pulling you back a little.
local ARRIVAL = 100

local rushSlow: Sfx.Loop? = nil
local rushFast: Sfx.Loop? = nil
local wake: Sfx.Loop? = nil
local fizz: Sfx.Loop? = nil
local air: Sfx.Loop? = nil
local bedUnder: Sfx.Loop? = nil
local bedAir: Sfx.Loop? = nil

-- growth starts at 0, as a new shark's is, so arriving at its base size isn't taken for health running out
local was =
	{ airborne = false, onLand = false, boosting = false, flip = 0, hop = 0, hungry = false, growth = 0, surge = 1 }
-- A speed ring's surge rising this much in a step is a ring gone through.
local RING_JUMP = 0.2
local lastForward = Vector3.new(0, 0, -1)
local lastPhase = 0
local nextSlap = 0
local cameraUnder = true
local sprinkleAt = { 0, 0, 0 }
local rng = Random.new()

local function clamp01(x: number): number
	return math.clamp(x, 0, 1)
end

local function surfaceAt(p: Vector3): number
	return SwimStep.surfaceY(p.X, p.Z, workspace:GetServerTimeNow())
end

-- The sea's height is worked out (every wave, at one point) only where the answer could turn on it. `floor` is the
-- lowest the surface can be anywhere, whatever the waves are doing (SwimStep.surfaceFloor, as the movement uses it):
-- a camera deeper than that by the crossing's give is under the water for certain, and a shark deeper than its wake
-- and its bubble trail reach is too deep for one and deep enough for the other. So down in the sea, which is most of
-- the time, a frame works out no waves at all, where it was the camera's and the shark's, every frame; near the top
-- each is still worked out where it is, since the two are in different places.
local function camera(floor: number)
	local cam = workspace.CurrentCamera
	if not cam then
		return
	end
	local eye = cam.CFrame.Position
	local under = true
	if eye.Y >= floor - CROSSING_GIVE then
		local depth = surfaceAt(eye) - eye.Y
		under = if cameraUnder then depth > -CROSSING_GIVE else depth > CROSSING_GIVE
	end
	if under ~= cameraUnder then
		cameraUnder = under
		Sfx.play(if under then "body.under" else "body.surface")
	end
	Sfx.setUnder(under)
	Sfx.setLoop(bedUnder, if under then 1 else 0)
	Sfx.setLoop(bedAir, if under then 0 else 1)
	if under then
		local clock = os.clock()
		for k, s in SPRINKLES do
			if clock >= sprinkleAt[k] then
				if sprinkleAt[k] > 0 then
					Sfx.play(s.key, nil, nil, rng:NextNumber(0.6, 1), rng:NextNumber(-2, 2))
				end
				sprinkleAt[k] = clock + rng:NextNumber(s.every[1], s.every[2])
			end
		end
	end
end

-- Hunger starting, and health at nothing (the next hit kills), from the shark's Hungry and Growth attributes. They're
-- read when the server changes one (a few times a second at the most) and when the shark is first seen, not every
-- frame.
local watched: Model? = nil
local watching: { RBXScriptConnection } = {}

local function vitals(model: Model)
	local hungry = model:GetAttribute("Hungry") == true
	if hungry and not was.hungry then
		Sfx.play("hunted.hungry")
	end
	was.hungry = hungry
	local growth = model:GetAttribute("Growth")
	if type(growth) == "number" then
		if growth <= 0 and was.growth > 0 then
			Sfx.play("hunted.lowhp")
		end
		was.growth = growth
	end
end

-- Listens to `model` (your shark) and no longer to the one before it; nil with no shark.
local function watch(model: Model?)
	for _, connection in watching do
		connection:Disconnect()
	end
	table.clear(watching)
	watched = model
	if model then
		local function changed()
			vitals(model)
		end
		table.insert(watching, model:GetAttributeChangedSignal("Hungry"):Connect(changed))
		table.insert(watching, model:GetAttributeChangedSignal("Growth"):Connect(changed))
		vitals(model)
	end
end

-- Your shark's model, asked of the engine when its root changes, not every frame.
local lastRoot: BasePart? = nil
local lastModel: Model? = nil

local function step(dt: number)
	local floor = SwimStep.surfaceFloor()
	camera(floor)
	local state = SharkController.state
	local stats = SharkController.stats
	local root = SharkController.root
	if not state or not stats or not root then
		Sfx.setLoop(rushSlow, 0)
		Sfx.setLoop(rushFast, 0)
		Sfx.setLoop(wake, 0)
		Sfx.setLoop(fizz, 0)
		Sfx.setLoop(air, 0)
		if watched then
			watch(nil)
		end
		return
	end
	local length = stats.length
	local velocity = state.velocity
	local speed = velocity.Magnitude
	local inWater = not state.airborne and not state.onLand
	local body = 2 * stats.halfHeight
	local position = state.position
	-- Too deep for the wake, and deep enough for the bubble trail, whatever the waves are doing; or its real depth.
	local shallow, deep = false, true
	if position.Y >= floor - math.max(0.6 * length, 5 * body) then
		local depth = surfaceAt(position) - position.Y
		shallow, deep = depth < 0.6 * length, depth > 5 * body
	end

	-- The rush: a dark loop at a glide, opening into a brighter one at a dash.
	local pace = clamp01(speed / math.max(stats.dashSpeed, 1))
	local cruise = clamp01(speed / math.max(stats.swimSpeed, 1))
	Sfx.setLoop(rushSlow, if inWater then (0.25 + 0.75 * cruise) * (1 - pace) else 0)
	Sfx.setLoop(rushFast, if inWater then pace ^ 1.2 else 0)
	-- At the surface, the wake; deep and fast, the bubble trail.
	Sfx.setLoop(wake, if inWater and shallow and speed > 6 then 0.3 + 0.7 * pace else 0)
	Sfx.setLoop(fizz, if inWater and deep and speed > 0.8 * stats.swimSpeed then pace else 0)
	-- In the air, the wind, by how fast it spins.
	local spin = math.abs(state.spinRoll) + math.abs(state.spinPitch)
	Sfx.setLoop(air, if state.airborne then 0.3 + 0.7 * clamp01(spin / 8) else 0)

	-- A swish on each tail beat, and on a hard turn.
	if root ~= lastRoot or not lastModel then
		local parent = root.Parent
		lastRoot = root
		lastModel = if parent and parent:IsA("Model") then parent else nil
	end
	local model = lastModel
	if model ~= watched then
		watch(model)
	end
	local look = if model then SharkLooks.lookOf(model) else nil
	local swimBody = look and look.body
	if swimBody and inWater then
		local phase: number = swimBody.phase
		if phase < lastPhase and speed > 0.3 * stats.swimSpeed then
			Sfx.play("body.stride", nil, length, 0.5 + 0.5 * cruise)
		end
		lastPhase = phase
	end
	local forward = state.forward
	if dt > 0 and inWater then
		local turning = math.acos(math.clamp(forward:Dot(lastForward), -1, 1)) / dt
		if turning > HARD_TURN * stats.turnRate and speed > 0.5 * stats.swimSpeed then
			Sfx.play("body.turn", nil, length)
		end
	end
	lastForward = forward
	if state.flip ~= 0 and was.flip == 0 then
		Sfx.play("body.uturn", nil, length)
	end

	-- Boosting, and the meter running out under a held button.
	-- a speed ring: its surge jumps up as you go through
	if state.surge > was.surge + RING_JUMP then
		Sfx.play("body.boost", nil, length)
	end
	was.surge = state.surge
	if state.boosting and not was.boosting then
		Sfx.play("body.boost", nil, length)
	elseif was.boosting and not state.boosting and state.boostHeld and state.meter <= 0.01 then
		Sfx.play("body.boost_out", nil, length)
	end

	-- Leaving the water and coming back in.
	if state.airborne and not was.airborne and not was.onLand then
		Sfx.play("body.leap", nil, length)
	elseif was.airborne and not state.airborne and not state.onLand then
		local down = if speed > 1e-3 then -velocity.Y / speed else 0
		if down > DIVE_STEEP then
			Sfx.play("body.dive", nil, length)
		elseif math.abs(forward.Y) < FLOP_LEVEL then
			Sfx.play("body.flop", nil, length)
		else
			Sfx.play("body.splash", nil, length)
		end
		if speed > STRONG * stats.swimSpeed then
			Sfx.play("body.whump", nil, length)
		end
		task.delay(0.25, function()
			Sfx.play("body.droplets", nil, length)
		end)
	end

	-- The beach: landing on it, each hop, flopping between hops, and back into the water.
	if state.onLand and not was.onLand then
		Sfx.play("body.land", nil, length)
		nextSlap = os.clock() + 0.3
	elseif was.onLand and not state.onLand and not state.airborne then
		Sfx.play("body.splash", nil, length)
	end
	if state.onLand then
		if state.hop < was.hop then
			Sfx.play("body.hop", nil, length)
		elseif os.clock() >= nextSlap and not state.airborne then
			Sfx.play("body.slap", nil, length)
			nextSlap = os.clock() + rng:NextNumber(0.15, 0.4)
		end
	end

	was.airborne, was.onLand, was.boosting = state.airborne, state.onLand, state.boosting
	was.flip, was.hop = state.flip, state.hop
end

function SharkSounds.start()
	rushSlow = Sfx.loop("body.rush_slow")
	rushFast = Sfx.loop("body.rush_fast")
	wake = Sfx.loop("body.wake")
	fizz = Sfx.loop("body.fizz")
	air = Sfx.loop("body.air")
	bedUnder = Sfx.loop("world.bed_under")
	bedAir = Sfx.loop("world.bed_air")
	-- where the shark was a moment ago, noted twice a second, so a teleport is measured from before it
	local lastAt: Vector3? = nil
	local notedAt = 0
	SharkController.teleported.Event:Connect(function(frame: CFrame)
		local at = frame.Position
		if not lastAt or (at - lastAt).Magnitude > ARRIVAL then
			Sfx.play("hunted.respawn")
		end
		lastAt = at
		notedAt = os.clock()
	end)
	Probe.connect(RunService.Heartbeat, "SharkSounds", function(dt: number)
		local root = SharkController.root
		if root and os.clock() - notedAt > 0.5 then
			lastAt = root.Position
			notedAt = os.clock()
		end
		step(dt)
	end)
end

return SharkSounds
