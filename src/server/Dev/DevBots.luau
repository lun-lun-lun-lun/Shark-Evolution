--!strict
-- Spec: wiki/systems/testing-and-performance.md (Bot sharks)
-- Studio only (and places published with the frame probe on): stand-in player sharks, so one client can be loaded the
-- way a full server would load it.
-- Workspace's DevBots attribute (a number) keeps that many bot sharks swimming circles round where the first player's
-- shark was when it was set, each a different species from the roster, with a rider (the first player's avatar under
-- a made-up UserId, below zero; none with Workspace's DevBotRiders false). A client draws a bot exactly as it draws
-- another player's shark: its root replicates as physics, its look swims and banks, its rider is posed. 0 takes them
-- away.
--
-- The server simulates a bot's body (no client owns it), the body a player's shark has. It swims a level circle by
-- physics alone: a constant speed along its own nose (its Thrust, turned to act in the body's frame) and a constant
-- turn (an AngularVelocity in place of its Heading), so nothing about it changes from frame to frame but where
-- physics has it, and all a client receives is its physics, as for another player's shark. It passes through the map,
-- which would knock it off its circle. Now and then it boosts. Two ways not to do it, both measured in Studio with 19
-- bots (2026-11-09): steering a bot by setting its movers every frame sent each change to every client, 94 KB a
-- second in all; and a motor hinge about a post sent 140 to 220.
--
-- Bots aren't players: nothing eats, grows, hunts or checks them, so they load a client's drawing and what it
-- receives, not the server's game logic.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local SwimStep = require(Shared.Movement.SwimStep)
local SharkSizes = require(Shared.Swim.SharkSizes)
local SharkBody = require(script.Parent.Parent.Movement.SharkBody)
local Probe = require(Shared.Perf.Probe)

local DevBots = {}

local MAX = 40
local LOOP_RADIUS = { 30, 110 } -- studs: each bot's circle, smallest and largest
local SPREAD = 90 -- studs from the centre a circle's middle can be
local BOOST_EVERY = { 5, 12 } -- seconds between boosts
local BOOST_TIME = 1.2

type Bot = {
	model: Model,
	root: BasePart,
	thrust: LinearVelocity,
	turn: AngularVelocity,
	stats: SwimStep.Stats,
	radius: number,
	way: number,
	boosting: boolean,
	boostAt: number,
	boostUntil: number,
}

local bots: { Bot } = {}

local function clear()
	for _, bot in bots do
		bot.model:Destroy()
	end
	table.clear(bots)
	local avatars = ReplicatedStorage:FindFirstChild("RiderAvatars")
	if avatars then
		for _, child in avatars:GetChildren() do
			local id = tonumber(child.Name)
			if id and id < 0 then
				child:Destroy()
			end
		end
	end
end

local function spawn(count: number)
	clear()
	local folder = workspace:FindFirstChild("Sharks")
	local first = Players:GetPlayers()[1]
	if not folder or not first or count <= 0 then
		return
	end
	local centre = Vector3.zero
	for _, model in folder:GetChildren() do
		local root = if model:IsA("Model") then model.PrimaryPart else nil
		if root and model:GetAttribute("OwnerUserId") == first.UserId then
			centre = root.Position
		end
	end
	local avatars = ReplicatedStorage:FindFirstChild("RiderAvatars")
	local template = if workspace:GetAttribute("DevBotRiders") ~= false
		then avatars and avatars:FindFirstChild(tostring(first.UserId))
		else nil
	-- the roster's real sharks, smallest to biggest (not the joke tier, whose size isn't a shark's)
	local order: { string } = {}
	for _, species in SharkSizes.order do
		if SharkSizes.tier(species) ~= "???" then
			table.insert(order, species)
		end
	end
	local rng = Random.new(20261109)
	for k = 1, math.min(count, MAX) do
		-- spread over the roster, so the client loads many different sharks
		local species = order[1 + math.floor((k - 1) * (#order - 1) / math.max(count - 1, 1))]
		local length = SharkSizes.length(species) or 7.9
		local radius = rng:NextNumber(LOOP_RADIUS[1], LOOP_RADIUS[2])
		local angle = rng:NextNumber(0, 2 * math.pi)
		local way = if k % 2 == 0 then 1 else -1
		local middle = centre
			+ Vector3.new(rng:NextNumber(-SPREAD, SPREAD), -rng:NextNumber(-10, 25), rng:NextNumber(-SPREAD, SPREAD))
		local at = middle + Vector3.new(radius * math.cos(angle), 0, radius * math.sin(angle))
		-- along the circle: level, a quarter turn on from the way out
		local along = Vector3.new(-math.sin(angle), 0, math.cos(angle)) * way
		local model = SharkBody.build({ UserId = -k } :: any, length, CFrame.lookAlong(at, along), species)
		model.Name = "Bot_" .. k
		model:SetAttribute("Growth", 0)
		local root = model.PrimaryPart :: BasePart
		root.CanCollide = false
		local stats = SwimStep.stats(length)
		local thrust = root:FindFirstChild("Thrust") :: LinearVelocity
		-- its own nose's way at its swim speed, and a steady turn: a circle, with nothing set again until it boosts
		thrust.RelativeTo = Enum.ActuatorRelativeTo.Attachment0
		thrust.VectorVelocity = Vector3.new(0, 0, -stats.swimSpeed)
		local heading = root:FindFirstChild("Heading")
		if heading then
			heading:Destroy()
		end
		local turn = Instance.new("AngularVelocity")
		turn.Name = "Turn"
		turn.Attachment0 = root:FindFirstChild("Center") :: Attachment
		turn.RelativeTo = Enum.ActuatorRelativeTo.World
		turn.MaxTorque = math.huge
		turn.AngularVelocity = Vector3.new(0, -way * stats.swimSpeed / radius, 0)
		turn.Parent = root
		model.Parent = folder
		root:SetNetworkOwner(nil)
		if template then
			local avatar = template:Clone()
			avatar.Name = tostring(-k)
			avatar:SetAttribute("UserId", -k)
			avatar.Parent = avatars
		end
		table.insert(bots, {
			model = model,
			root = root,
			thrust = thrust,
			turn = turn,
			stats = stats,
			radius = radius,
			way = way,
			boosting = false,
			boostAt = os.clock() + rng:NextNumber(BOOST_EVERY[1], BOOST_EVERY[2]),
			boostUntil = 0,
		})
	end
end

-- Only a boost starting or ending sets anything: the speed along its nose, and the turn that keeps its circle.
local function step()
	local now = os.clock()
	for _, bot in bots do
		if not bot.root.Parent then
			continue
		end
		if now >= bot.boostAt then
			bot.boostAt = now + BOOST_EVERY[1] + (BOOST_EVERY[2] - BOOST_EVERY[1]) * ((bot.radius * 7.3) % 1)
			bot.boostUntil = now + BOOST_TIME
		end
		local boosting = now < bot.boostUntil
		if boosting ~= bot.boosting then
			bot.boosting = boosting
			local speed = if boosting then bot.stats.boostSpeed else bot.stats.swimSpeed
			bot.thrust.VectorVelocity = Vector3.new(0, 0, -speed)
			bot.turn.AngularVelocity = Vector3.new(0, -bot.way * speed / bot.radius, 0)
		end
	end
end

function DevBots.start()
	-- In Studio, or in a place published with the frame probe on (Workspace's PerfProbe: a private test place, so a
	-- phone can be shown a full server's sharks).
	if not RunService:IsStudio() and not Probe.on then
		return
	end
	local function wanted(): number
		local count = workspace:GetAttribute("DevBots")
		return if type(count) == "number" then math.floor(count) else 0
	end
	workspace:GetAttributeChangedSignal("DevBots"):Connect(function()
		spawn(wanted())
	end)
	RunService.Heartbeat:Connect(step)
	-- Set before the server started (saved in the place): they come once the first player's shark and avatar have.
	if wanted() > 0 then
		task.spawn(function()
			local sharks = workspace:WaitForChild("Sharks")
			while #Players:GetPlayers() == 0 or #sharks:GetChildren() == 0 do
				task.wait(1)
			end
			task.wait(8)
			if #bots == 0 then
				spawn(wanted())
			end
		end)
	end
end

return DevBots
