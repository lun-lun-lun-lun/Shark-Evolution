--!strict
-- Spec: wiki/systems/hunters.md
-- The hunters the game sends after sharks that grow: tier-C predators, data on the server, never Instances. Once a
-- shark's growth passes HEAT_START, hunters appear for it out of sight behind it, more often and more of them the
-- bigger it grows, and stronger kinds for bigger sharks. Each stalks its shark, charges, bites (taking growth, the
-- shark's health) and backs off, until the shark shrinks back to its base, gets away or kills it. Stepped HZ times
-- a second; every step's state is encoded once and sent to every player over an UnreliableRemoteEvent. Each hunter
-- steers every step but thinks (sizes up its shark, decides to give up, checks it's out of sight once leaving)
-- THINK_HZ times a second, and its wall and seabed rays run on timers started at random phases, so hunters sent
-- together don't all think or raycast on the same step.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Probe = require(game:GetService("ReplicatedStorage").Shared.Perf.Probe)

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EatConfig = require(Shared.Eating.EatConfig)
local EatProtocol = require(Shared.Eating.EatProtocol)
local Tug = require(Shared.Eating.Tug)
local HunterCodec = require(Shared.Hunters.HunterCodec)
local HunterConfig = require(Shared.Hunters.HunterConfig)
local MovementConfig = require(Shared.Movement.MovementConfig)
local SwimStep = require(Shared.Movement.SwimStep)
local FishService = require(script.Parent.Parent.Fish.FishService)
local GrowthService = require(script.Parent.Parent.Eating.GrowthService)
local WoundService = require(script.Parent.Parent.Eating.WoundService)
local SharkService = require(script.Parent.Parent.Movement.SharkService)
local Net = require(script.Parent.Parent.Net.Blink)

local C = HunterConfig
local P = EatProtocol

type Hunter = {
	record: HunterCodec.Hunter, -- id, kind, position, forward: what the stream sends
	config: HunterConfig.Kind,
	target: Player,
	speed: number,
	state: string, -- "stalk", "charge", "grip", "retreat" or "leave"
	since: number, -- server time the state began
	-- Gripping its shark, as a shark grips what it bites (eating-and-bites, Bitten back): until when, where on the shark
	-- and facing which way (in its frame), its share of the tug and the seed its head whips by.
	gripUntil: number,
	gripPoint: Vector3,
	gripDir: Vector3,
	gripShare: number,
	seed: number,
	born: number,
	floorY: number,
	floorAt: number,
	wallAt: number,
	thinkAt: number,
	swim: number, -- the target's swim speed, as last thought
	turn: number, -- the most it turns, radians a second: its kind's, and no more than ENEMY_TURN of the target's
	length: number, -- the target's length, as last thought
	baseLength: number, -- and its length at its base, which its speeds go mostly by however big it's grown
	gone: boolean, -- leaving, and no shark is near enough to see it go
	stays: boolean, -- asked for by name (the Studio spawner): hunts a shark at its base, until that shark is killed
	avoid: Vector3, -- a push away from a wall ahead, decaying
	historyPos: { Vector3 },
	historyTime: { number },
	head: number,
}

local HunterService = {}

local hunters: { Hunter } = {}
local byId: { [number]: Hunter } = {}
local records: { HunterCodec.Hunter } = {}
local nextSpawn: { [Player]: number } = {}
local rng = Random.new()
local rayParams = RaycastParams.new()
local stream: UnreliableRemoteEvent
local sequence = 0
local sentCount = 0

-- A free id for a hunter of kind `name`: the kind in its top bits, the next free slot below (HunterCodec).
local lastSlot = 0
local function newId(name: string): number
	for _ = 1, HunterCodec.SLOTS - 1 do
		lastSlot = lastSlot % (HunterCodec.SLOTS - 1) + 1
		local id = HunterCodec.id(name, lastSlot)
		if not byId[id] then
			return id
		end
	end
	return HunterCodec.id(name, 0)
end

local function rootOf(player: Player): BasePart?
	local model = SharkService.sharkOf(player)
	local root = model and model.PrimaryPart
	return if root and root.Parent then root else nil
end

-- The seabed under (x, z), below `from`: the first thing a ray down from there meets.
local function floorBelow(x: number, from: number, z: number): number
	local hit = workspace:Raycast(Vector3.new(x, from, z), Vector3.new(0, -2000, 0), rayParams)
	return if hit then hit.Position.Y else from - 2000
end

local function nearestShark(position: Vector3): number
	local best = math.huge
	for _, player in Players:GetPlayers() do
		local root = rootOf(player)
		if root then
			best = math.min(best, (root.Position - position).Magnitude)
		end
	end
	return best
end

-- Picks a kind that hunts eat class `class`, by weight, or nil.
local function pickKind(class: number): string?
	local total = 0
	for _, name in C.ORDER do
		local kind = C.KINDS[name]
		if class >= kind.power[1] and class <= kind.power[2] then
			total += kind.weight
		end
	end
	if total <= 0 then
		return nil
	end
	local pick = rng:NextNumber() * total
	for _, name in C.ORDER do
		local kind = C.KINDS[name]
		if class >= kind.power[1] and class <= kind.power[2] then
			pick -= kind.weight
			if pick <= 0 then
				return name
			end
		end
	end
	return nil
end

local function spawnFor(player: Player, root: BasePart, now: number, kind: string?): boolean
	local body, _, length, class = GrowthService.get(player)
	local name = if kind and C.KINDS[kind] then kind else pickKind(class)
	if not name or #hunters >= C.MAX_TOTAL then
		return false
	end
	local config = C.KINDS[name]
	local look = root.CFrame.LookVector
	local back = Vector3.new(-look.X, 0, -look.Z)
	back = if back.Magnitude > 1e-3 then back.Unit else Vector3.new(0, 0, 1)
	-- Where it appears: the first spot out of every shark's sight with a clear way to its shark, or failing that the
	-- farthest of the spots that had to be pulled in.
	local found: Vector3? = nil
	local foundFloor = 0
	local nearer: Vector3? = nil
	local nearerFloor, nearerGap = 0, 0
	for try = 1, C.SPAWN_TRIES do
		-- Behind it first; then anywhere round it, for a shark with land or shallows behind.
		local spread = if try <= C.SPAWN_TRIES / 2 then 60 else 180
		local angle = math.rad(rng:NextNumber(-spread, spread))
		local dir = CFrame.fromAxisAngle(Vector3.yAxis, angle):VectorToWorldSpace(back)
		local distance = rng:NextNumber(C.SPAWN_DISTANCE[1], C.SPAWN_DISTANCE[2])
		local spot = root.Position + dir * distance
		local top = SwimStep.surfaceY(spot.X, spot.Z, now) - C.SURFACE_CLEARANCE - config.length * 0.3
		local y = math.min(spot.Y + rng:NextNumber(-15, 15), top)
		local floor = floorBelow(spot.X, top, spot.Z)
		if y < floor + C.FLOOR_CLEARANCE + config.length * 0.3 then
			y = floor + C.FLOOR_CLEARANCE + config.length * 0.3
		end
		if y > top then
			continue
		end
		local at = Vector3.new(spot.X, y, spot.Z)
		-- It never swims through the world, so it starts with nothing of the world between it and its shark: a spot
		-- behind something is pulled in to this side of it, half its length and FLOOR_CLEARANCE clear.
		local toward = at - root.Position
		local wall = workspace:Raycast(root.Position, toward, rayParams)
		if wall then
			at = root.Position + toward.Unit * math.max(wall.Distance - 0.5 * config.length - C.FLOOR_CLEARANCE, 0)
			floor = floorBelow(at.X, at.Y + config.length, at.Z)
		end
		local gap = nearestShark(at)
		if gap >= C.SPAWN_HIDE then
			found, foundFloor = at, floor
			break
		elseif wall and gap >= C.SPAWN_NEAR and gap > nearerGap then
			-- (in a place too closed in for SPAWN_HIDE, it's seen coming: the farthest such spot, SPAWN_NEAR off at
			-- least)
			nearer, nearerFloor, nearerGap = at, floor, gap
		end
	end
	if not found then
		found, foundFloor = nearer, nearerFloor
	end
	if found then
		local position: Vector3 = found
		local floor = foundFloor
		local forward = (root.Position - position).Unit
		local targetLength = if length > 0 then length else config.length
		local h: Hunter = {
			record = {
				id = newId(name),
				kind = name,
				position = position,
				forward = forward,
			},
			config = config,
			target = player,
			speed = 0,
			state = "stalk",
			since = now,
			gripUntil = 0,
			gripPoint = Vector3.zero,
			gripDir = Vector3.zAxis,
			gripShare = 0,
			seed = rng:NextInteger(0, 0xFFFFFFFF),
			born = now,
			floorY = floor,
			floorAt = now - rng:NextNumber(0, 1 / C.FLOOR_CHECK),
			wallAt = now - rng:NextNumber(0, 1 / C.WALL_CHECK),
			thinkAt = now + rng:NextNumber(0, 1 / C.THINK_HZ),
			swim = SwimStep.stats(targetLength, if body then body.baseLength else nil).swimSpeed,
			turn = config.turn,
			length = targetLength,
			baseLength = if body then body.baseLength else targetLength,
			gone = false,
			stays = kind ~= nil,
			avoid = Vector3.zero,
			historyPos = table.create(C.HISTORY, position),
			historyTime = table.create(C.HISTORY, now),
			head = 1,
		}
		table.insert(hunters, h)
		byId[h.record.id] = h
		return true
	end
	return false
end

-- Turns unit vector `from` toward unit vector `to` by at most `angle` radians, in the plane the two span (the same
-- turn as about their cross product, 3.5 times quicker than building a CFrame for it, testing-and-performance).
local function turnToward(from: Vector3, to: Vector3, angle: number): Vector3
	local cosine = from:Dot(to)
	local perp = to - from * cosine
	local sine = perp.Magnitude
	if math.atan2(sine, cosine) <= angle then
		return to
	end
	if sine < 1e-6 then
		-- Straight behind: turn by way of any direction square to it.
		perp = if math.abs(from.Y) < 0.9 then from:Cross(Vector3.yAxis) else from:Cross(Vector3.xAxis)
		sine = perp.Magnitude
	end
	return (from * math.cos(angle) + perp * (math.sin(angle) / sine)).Unit
end

local function setState(h: Hunter, state: string, now: number)
	if h.state == "grip" and state ~= "grip" then
		-- It lets go: everyone's told.
		WoundService.fireGrip(P.GRIP_HUNTER, h.record.id, h.target, Vector3.zero, Vector3.zero, 0, h.seed, 0)
	end
	h.state = state
	h.since = now
end

-- It takes hold of its shark, as a shark takes hold of what it bites: its mouth on the nearest point of the shark's body,
-- for the tear time of the gap as it sees the shark, the two dragging each other meanwhile. False if it can't (the shark's
-- safe just now, or gone).
local function startGrip(h: Hunter, now: number): boolean
	local player = h.target
	local prey = EatConfig.PREY[h.record.kind]
	if GrowthService.safe(player) or not prey then
		return false
	end
	local record = h.record
	local point, heading = WoundService.gripOn(
		player,
		record.position + record.forward * (EatConfig.MOUTH_AHEAD * h.config.length),
		record.position
	)
	if not point or not heading then
		return false
	end
	local seconds = WoundService.gripTime(player, h.config.length, prey)
	h.gripPoint, h.gripDir = point, heading
	h.gripUntil = now + seconds
	h.gripShare = WoundService.gripShare(player, prey.mass, record.kind)
	h.speed = 0
	setState(h, "grip", now)
	-- Bitten, the shark lets go of whatever it holds.
	WoundService.letGoOf(player)
	WoundService.fireGrip(P.GRIP_HUNTER, record.id, player, point, heading, h.gripShare, h.seed, seconds)
	return true
end

local function stepHunter(h: Hunter, dt: number, now: number): boolean
	local config = h.config
	local record = h.record
	local root = rootOf(h.target)
	local position = record.position

	-- Thinking, THINK_HZ times a second: how big and fast its shark is now, whether to give up on a shark that's
	-- gone, back at its base, far away, or after a long hunt, and once leaving whether any shark can still see it.
	if now >= h.thinkAt then
		h.thinkAt = now + 1 / C.THINK_HZ
		local body, mass, sharkLength = GrowthService.get(h.target)
		h.length = if sharkLength > 0 then sharkLength else config.length
		-- Its speed goes by its size and its base (growth.md), and its hunters' with it.
		h.baseLength = if body then body.baseLength else h.length
		local stats = SwimStep.stats(h.length, h.baseLength)
		h.swim = stats.swimSpeed
		-- It handles worse than the shark it hunts: it turns no faster than ENEMY_TURN of it (the user, 2026-11-07: "Make it
		-- somewhat worse handling than players so it feels fair").
		h.turn = math.min(config.turn, stats.turnRate * EatConfig.ENEMY_TURN)
		-- With hold of its shark it finishes the bite first (the grip lets go if the shark's gone).
		if h.state ~= "leave" and h.state ~= "grip" then
			if
				not root
				or (mass <= 1 + 1e-6 and not h.stays)
				or (root.Position - position).Magnitude > C.GIVE_UP_DISTANCE
				or now - h.born > C.LIFETIME
			then
				setState(h, "leave", now)
			end
		end
		if h.state == "leave" then
			h.gone = nearestShark(position) > C.SPAWN_HIDE * 1.5
		end
	end
	local length = h.length
	local swim = h.swim

	-- Gripping its shark: it's on the shark's body, which drags it about, until a piece comes away and the shark's thrown
	-- off, as a shark's bite does. Then it backs off.
	if h.state == "grip" then
		if root and now < h.gripUntil then
			local frame = Tug.gripFrame(root.CFrame, h.gripPoint, h.gripDir, config.length, 0)
			record.position, record.forward = frame.Position, frame.LookVector
			h.head = h.head % C.HISTORY + 1
			h.historyPos[h.head] = frame.Position
			h.historyTime[h.head] = now
			return true
		end
		local tore = root ~= nil
		setState(h, "retreat", now)
		if tore then
			Net.EatResult.Fire(h.target, P.GRIP_TORE, P.GRIP_HUNTER, record.id, config.damage)
			GrowthService.hurt(h.target, config.damage, record.kind)
		end
	end

	local goal: Vector3
	local speed: number
	if h.state == "leave" or not root then
		if now - h.since > C.LEAVE_TIME or h.gone then
			return false
		end
		goal = position + record.forward * 50
		speed = config.stalk * swim
	else
		local target = root.Position
		local offset = target - position
		local distance = offset.Magnitude
		if h.state == "stalk" then
			goal = target
			speed = config.stalk * swim
			if distance < C.CHARGE_RANGE * h.baseLength + config.length and now - h.since > 1 then
				setState(h, "charge", now)
			end
		elseif h.state == "charge" then
			goal = target + root.AssemblyLinearVelocity * 0.3
			speed = config.charge * swim
			local nose = position + record.forward * (0.5 * config.length)
			if (target - nose).Magnitude < C.BITE_REACH * (length + 0.5 * config.length) then
				if not config.grips then
					-- A vehicle rams: its hit lands as it touches (none on a shark that's safe just now), and it backs
					-- off. Nothing with an engine takes hold and shakes (the user, 2026-11-13: "Vehicles dont BITE you").
					setState(h, "retreat", now)
					GrowthService.hurt(h.target, config.damage, record.kind)
				elseif not startGrip(h, now) then
					-- It bites: it takes hold (above), or backs off if it can't.
					setState(h, "retreat", now)
				end
			elseif now - h.since > C.CHARGE_TIME then
				setState(h, "retreat", now)
			end
		else -- retreat
			goal = position - offset.Unit * 50
			speed = config.stalk * swim
			if now - h.since > C.RETREAT_TIME then
				setState(h, "stalk", now)
			end
		end
	end

	-- Steer: toward the goal, away from a wall ahead, at the kind's turn rate.
	if now - h.wallAt > 1 / C.WALL_CHECK then
		h.wallAt = now
		local ahead = record.forward * (math.max(h.speed, 1) * 0.6 + config.length)
		local hit = workspace:Raycast(position, ahead, rayParams)
		h.avoid = if hit then hit.Normal * 2 else h.avoid * 0.5
	end
	local want = goal - position
	want = (if want.Magnitude > 1e-3 then want.Unit else record.forward) + h.avoid
	want = if want.Magnitude > 1e-3 then want.Unit else record.forward
	local forward = turnToward(record.forward, want, h.turn * dt)
	-- And speeds up and slows at ENEMY_ACCEL of a player's ACCEL.
	h.speed += (speed - h.speed) * (1 - math.exp(-MovementConfig.ACCEL * EatConfig.ENEMY_ACCEL * dt))
	-- Never through the world: a ball as wide as its body, swept from its middle along its way as far as this step
	-- and its nose reach, stops it going nearer what it meets, and it slides along that if that way is open.
	local move = forward * (h.speed * dt)
	local girth = 0.5 * config.length * math.max(config.standIn.X, config.standIn.Y)
	local nose = math.max(0.5 * config.length - girth, 0)
	if move.Magnitude > 1e-4 then
		local wall = workspace:Spherecast(position, girth, forward * (move.Magnitude + nose), rayParams)
		if wall then
			h.avoid = wall.Normal * 2
			local slide = move - wall.Normal * move:Dot(wall.Normal)
			local open = slide.Magnitude > 1e-4
				and not workspace:Spherecast(position, girth, slide.Unit * (slide.Magnitude + nose), rayParams)
			move = if open then slide else Vector3.zero
		end
	end
	position += move

	-- Stay in the water: under the swell, over the seabed.
	if now - h.floorAt > 1 / C.FLOOR_CHECK then
		h.floorAt = now
		h.floorY = floorBelow(position.X, position.Y + config.length, position.Z)
	end
	local half = config.length * 0.3
	local top = SwimStep.surfaceY(position.X, position.Z, now) - C.SURFACE_CLEARANCE - half
	local bottom = h.floorY + C.FLOOR_CLEARANCE + half
	position = Vector3.new(position.X, math.clamp(position.Y, math.min(bottom, top), top), position.Z)

	record.position = position
	record.forward = forward
	h.head = h.head % C.HISTORY + 1
	h.historyPos[h.head] = position
	h.historyTime[h.head] = now
	return true
end

-- Where hunter h was at server time t, from its history (the oldest it has, if t is older).
local function positionAt(h: Hunter, t: number): Vector3
	local newer = h.head
	for _ = 1, C.HISTORY - 1 do
		local older = (newer - 2) % C.HISTORY + 1
		local tNew, tOld = h.historyTime[newer], h.historyTime[older]
		if t >= tOld then
			if tNew - tOld < 1e-6 then
				return h.historyPos[newer]
			end
			local u = math.clamp((t - tOld) / (tNew - tOld), 0, 1)
			return h.historyPos[older]:Lerp(h.historyPos[newer], u)
		end
		newer = older
	end
	return h.historyPos[newer]
end

-- Hunter `id`'s kind, where it was at server time t (from its history), which way it's headed and its length, or nil.
-- A bite on it goes through EatService like a bite on any prey.
function HunterService.peek(id: number, t: number): (string?, Vector3?, Vector3?, number?)
	local h = byId[id]
	if not h then
		return nil, nil, nil, nil
	end
	return h.record.kind, positionAt(h, t), h.record.forward, h.config.length
end

-- Takes hunter `id` out of the hunt: eaten, or fighting for its life.
function HunterService.remove(id: number)
	local h = byId[id]
	if h then
		setState(h, "leave", workspace:GetServerTimeNow()) -- lets go of its shark, if it had hold
		table.remove(hunters, table.find(hunters, h) :: number)
		byId[id] = nil
	end
end

-- Whether hunter `id` had hold of player's shark at server time t: it can't be bitten back meanwhile, as what a shark holds
-- can't bite it. A bite from before it took hold, or just after (GRIP_GRACE, for a client the news hadn't reached), counts.
function HunterService.isGripping(id: number, player: Player, t: number): boolean
	local h = byId[id]
	return h ~= nil and h.state == "grip" and h.target == player and t >= h.since + EatConfig.GRIP_GRACE
end

-- Sends a hunter after player now (Studio tools), of a kind that hunts its size, or of the kind given, which stays on a
-- shark at its base until that shark is killed.
function HunterService.spawnNow(player: Player, kind: string?): boolean
	local root = rootOf(player)
	return if root then spawnFor(player, root, workspace:GetServerTimeNow(), kind) else false
end

-- Removes every hunter (the spawner's Clear).
function HunterService.clear()
	local now = workspace:GetServerTimeNow()
	for _, h in hunters do
		setState(h, "leave", now) -- lets go of its shark, if it had hold
	end
	table.clear(hunters)
	table.clear(byId)
end

-- How many hunters are after player, and how many in all (for tests).
function HunterService.count(player: Player?): number
	local n = 0
	for _, h in hunters do
		if not player or h.target == player then
			n += 1
		end
	end
	return n
end

function HunterService.start()
	local world = workspace:FindFirstChild("Map") or workspace:FindFirstChild("DevWorld")
	rayParams.FilterType = Enum.RaycastFilterType.Include
	rayParams.FilterDescendantsInstances = if world then { world } else {}

	local remotes = ReplicatedStorage:WaitForChild("Remotes")
	stream = Instance.new("UnreliableRemoteEvent")
	stream.Name = "Hunters"
	stream.Parent = remotes

	local interval = 1 / C.HZ
	local elapsed = 0
	Probe.connect(RunService.Heartbeat, "HunterService", function(dt)
		elapsed += dt
		if elapsed < interval then
			return
		end
		local step = math.min(elapsed, 0.25)
		elapsed = 0
		local now = workspace:GetServerTimeNow()

		-- Heat: send hunters after sharks that have grown.
		for _, player in Players:GetPlayers() do
			local root = rootOf(player)
			local g = GrowthService.fraction(player)
			if not root or g < C.HEAT_START or not FishService.autoSpawn then
				nextSpawn[player] = now + C.SPAWN_INTERVAL[1] * 0.5
				continue
			end
			local heat = (g - C.HEAT_START) / (1 - C.HEAT_START)
			local most = math.floor(C.MAX_PER_SHARK[1] + (C.MAX_PER_SHARK[2] - C.MAX_PER_SHARK[1]) * heat + 0.5)
			local due = nextSpawn[player] or now
			if now >= due and HunterService.count(player) < most then
				spawnFor(player, root, now)
				local wait = C.SPAWN_INTERVAL[1] + (C.SPAWN_INTERVAL[2] - C.SPAWN_INTERVAL[1]) * heat
				nextSpawn[player] = now + wait * rng:NextNumber(0.75, 1.25)
			end
		end

		-- Step every hunter, dropping those that are done.
		local k = 1
		while k <= #hunters do
			if stepHunter(hunters[k], step, now) then
				k += 1
			else
				byId[hunters[k].record.id] = nil
				table.remove(hunters, k)
			end
		end

		-- One buffer for everyone.
		local count = #hunters
		if count > 0 or sentCount > 0 then
			for i = 1, count do
				records[i] = hunters[i].record
			end
			sequence += 1
			stream:FireAllClients(HunterCodec.encode(sequence, now, records, count))
			sentCount = count
		end
	end)

	-- A shark that's killed starts over at its base: the hunters that stayed on it give up, or they'd kill it again and
	-- again, the whole of a small map being inside GIVE_UP_DISTANCE.
	GrowthService.onHurt(function(player: Player, killed: boolean)
		if killed then
			for _, h in hunters do
				if h.target == player then
					h.stays = false
				end
			end
		end
	end)

	Players.PlayerRemoving:Connect(function(player)
		nextSpawn[player] = nil
		for _, h in hunters do
			if h.target == player then
				setState(h, "leave", workspace:GetServerTimeNow())
			end
		end
	end)

	-- Moved by the server (a reset, a pull-back), a shark's let go of: its hunter would be dragged across the map with it.
	SharkService.onTeleport(function(player: Player)
		local now = workspace:GetServerTimeNow()
		for _, h in hunters do
			if h.target == player and h.state == "grip" then
				setState(h, "retreat", now)
			end
		end
	end)
end

return HunterService
