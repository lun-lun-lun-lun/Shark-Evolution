--!strict
-- Spec: wiki/systems/eating-and-bites.md
-- Decides every eat. A client claims "I sucked in / bit this, seen at server time T, with my shark here"; the server checks
-- that the shark could have been there, the claim's shape, the eats-per-second bucket, how prey that big next to the shark
-- is eaten, and where the target was at T against that mouth, not against the shark's later place (D7). The first valid
-- claim on a fish wins. Prey in a lower size category goes down whole; prey the same or higher starts a fight
-- (WoundService). Eaten fish come back later, out of sight. Schools that flee scatter as a shark that could eat them
-- comes near, and when it eats or bites one of them (FishService.scatter).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Probe = require(game:GetService("ReplicatedStorage").Shared.Perf.Probe)

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CalmSchool = require(Shared.Fish.CalmSchool)
local FishConfig = require(Shared.Fish.FishConfig)
local EatConfig = require(Shared.Eating.EatConfig)
local EatProtocol = require(Shared.Eating.EatProtocol)
local Growth = require(Shared.Eating.Growth)
local Sections = require(Shared.Eating.Sections)
local HunterConfig = require(Shared.Hunters.HunterConfig)
local Admin = require(Shared.Dev.Admin)
local FishService = require(script.Parent.Parent.Fish.FishService)
local HunterService = require(script.Parent.Parent.Hunters.HunterService)
local SharkService = require(script.Parent.Parent.Movement.SharkService)
local Net = require(script.Parent.Parent.Net.Blink)
local GrowthService = require(script.Parent.GrowthService)
local WoundService = require(script.Parent.WoundService)

local C = EatConfig
local P = EatProtocol

type Respawn = { school: number, index: number, at: number }

local EatService = {}

local tokens: { [Player]: number } = {}
local tokensAt: { [Player]: number } = {}
local respawns: { Respawn } = {}
local rng = Random.new()

local function tell(player: Player, code: number, a: number, b: number, value: number)
	Net.EatResult.Fire(player, code, a, b, value)
end

-- Takes one eat from player's bucket; false if it's empty. It goes by the claims' own times, as the client's copy does, so
-- claims a stall held up and delivered at once cost what they did when they were made. Its clock never goes back and t
-- is never past now, so however a client lies it can't refill faster than time passes.
local function take(player: Player, t: number): boolean
	local last = tokensAt[player] or t
	local have = math.min(C.EAT_BURST, (tokens[player] or C.EAT_BURST) + math.max(t - last, 0) * C.EATS_PER_SECOND)
	tokensAt[player] = math.max(last, t)
	if have < 1 then
		tokens[player] = have
		return false
	end
	tokens[player] = have - 1
	return true
end

local function rootOf(player: Player): BasePart?
	local model = SharkService.sharkOf(player)
	local root = model and model.PrimaryPart
	return if root and root.Parent then root else nil
end

-- Where a claim made at time t says the shark was, as a frame, or nil if it couldn't have been (D7): the claim's older than
-- CLAIM_MAX_AGE, or further from where the server has the shark than its top speed covers in that time. A NaN or
-- infinite position fails the distance check. A stall hides where the shark really was, so past this it's the client's word.
local function claimedFrame(
	player: Player,
	t: number,
	now: number,
	x: number,
	y: number,
	z: number,
	lookX: number,
	lookY: number,
	lookZ: number
): CFrame?
	local root = rootOf(player)
	local maxSpeed = SharkService.maxSpeed(player)
	if not root or not maxSpeed or now - t > C.CLAIM_MAX_AGE then
		return nil
	end
	local position = Vector3.new(x, y, z)
	local look = Vector3.new(lookX, lookY, lookZ)
	local away = (position - root.Position).Magnitude
	if look.Magnitude < 1 or not (away <= maxSpeed * C.CLAIM_MAX_AGE) then
		return nil
	end
	return CFrame.lookAlong(position, look.Unit)
end

local function queueRespawn(school: number, index: number, now: number)
	table.insert(
		respawns,
		{ school = school, index = index, at = now + C.RESPAWN_TIME + rng:NextNumber() * C.RESPAWN_JITTER }
	)
end

-- Brings fish `index` of school `school` back later, as an eaten fish comes back: once RESPAWN_TIME has passed and no
-- shark is near (a vehicle whose wreck is gone, BreakService).
function EatService.respawnLater(school: number, index: number, now: number)
	queueRespawn(school, index, now)
end

-- A shark's body volume at the length it's drawn.
local function volumeOf(body: Growth.Body, length: number): number
	return body.baseMass * (length / body.baseLength) ^ 3
end

-- Schools that flee scatter from a shark that could eat them as its mouth comes within SCATTER_SENSE of its length plus
-- SCATTER_SENSE_MIN studs of their nearest fish (fish-simulation, Scatter): not from one too big to notice them, too
-- small to bite them, or so small they don't care (UNFAZED_GAP). A fish that puffs up (FishConfig's `puff`: the
-- pufferfish) scatters, and so puffs, from one too small to bite it as well: that's who its puffing warns off.
local nearby: { number } = {}
local scares: { [string]: boolean } = {}
local function sense(player: Player, now: number)
	local root = rootOf(player)
	local body, _, length, class = GrowthService.get(player)
	if not root or not body then
		return
	end
	local volume = volumeOf(body, length)
	local mouth = Growth.mouth(root.CFrame, length)
	local reach = FishConfig.SCATTER_SENSE * length + FishConfig.SCATTER_SENSE_MIN
	table.clear(scares)
	local schools = FishService.schools
	for j = 1, FishService.nearby(mouth.X, mouth.Z, reach, nearby) do
		local school = schools[nearby[j]]
		local species = school.record.species
		if school.record.alive == 0 or FishConfig.temper(species) ~= "flee" then
			continue
		end
		local scared = scares[species]
		if scared == nil then
			local prey = C.PREY[species]
			local mode, gap = "ignore", 0
			if prey then
				mode, gap = Growth.eatMode(length, volume, class, school.species.length, prey)
			end
			local puffs = school.species.puff ~= nil
			scared = mode ~= "ignore" and (mode ~= "needs" or puffs) and gap < C.UNFAZED_GAP
			scares[species] = scared
		end
		if scared then
			local anchor = CalmSchool.anchor(school, now)
			if (anchor - mouth).Magnitude - school.spread - school.wander - school.bodyRadius <= reach then
				FishService.scatter(school.record.id, mouth)
			end
		end
	end
end

local function claimFish(player: Player, kind: number, id: number, index: number, t: number, now: number, frame: CFrame)
	local school = FishService.byId[id]
	if not school or index < 1 or index > school.count then
		return
	end
	local body, _, length, class = GrowthService.get(player)
	if not body or not CalmSchool.alive(school, index) then
		tell(player, P.REJECTED, id, index, 0)
		return
	end
	local species = school.record.species
	local fishLength = school.species.length
	local prey = C.PREY[species]
	if not prey then
		tell(player, P.REJECTED, id, index, 0)
		return
	end
	local mode, gap = Growth.eatMode(length, volumeOf(body, length), class, fishLength, prey)
	if mode == "ram" then
		tell(player, P.REJECTED, id, index, 0) -- a vehicle: it's crashed into, never bitten
		return
	end
	if mode == "needs" then
		tell(player, P.TOO_BIG, id, index, C.needsClass(prey))
		return
	end
	local whole = Growth.isWhole(mode)
	if mode == "ignore" or (kind == P.SUCK and mode ~= "snap") or (not whole and WoundService.isHolding(player)) then
		tell(player, P.REJECTED, id, index, 0)
		return
	end
	-- The bucket before the rewind, so a flood of claims costs the server nothing but this.
	if not take(player, t) then
		tell(player, P.REJECTED, id, index, 0)
		return
	end
	local position, heading = CalmSchool.fish(school, index, t)
	local reach = (if kind == P.SUCK then C.SUCK_REACH else C.BITE_REACH) + C.TOLERANCE
	local mouth = Growth.mouth(frame, length)
	-- What goes down whole is a sphere round it; what it has to fight, its real body.
	local shape = Sections.of(species)
	local function reaches(at: Vector3, dir: Vector3): boolean
		return if whole
			then Growth.reachesSphere(
				mouth,
				frame.LookVector,
				length,
				at,
				Growth.devourRadius(school.bodyRadius * school.scale[index]),
				reach,
				C.SERVER_CONE
			)
			else Growth.bodyInReach(
				mouth,
				frame.LookVector,
				length,
				at,
				dir,
				fishLength,
				shape,
				Sections.full(shape),
				C.FIGHT_REACH + C.TOLERANCE,
				C.SERVER_CONE
			)
	end
	local reached = reaches(position, heading)
	if not reached and CalmSchool.scatterReach(school, t) > 0 then
		-- Scattering then: a client that hadn't heard yet (a stall, a slow link) saw it where it would have been.
		position, heading = CalmSchool.unscattered(school, index, t)
		reached = reaches(position, heading)
	end
	if not reached then
		tell(player, P.REJECTED, id, index, 0)
		return
	end
	if whole then
		FishService.setAlive(id, index, false, player.UserId)
		queueRespawn(id, index, now)
		tell(player, P.EATEN, id, index, GrowthService.swallow(player, prey.mass))
		FishService.scatter(id, mouth) -- the rest flee, if they're the kind to
		return
	end
	-- A fight: out of its school and into WoundService's hands.
	local wound = WoundService.begin(player, species, prey, id, index, position, heading, mode, gap, now, mouth)
	if not wound then
		tell(player, P.REJECTED, id, index, 0)
		return
	end
	FishService.setAlive(id, index, false, player.UserId)
	tell(player, P.GRABBED, id, index, wound)
	FishService.scatter(id, mouth)
end

-- A bite on a hunter: swallowed whole if it's small enough; otherwise it stops hunting and fights like any other prey.
local function claimHunter(player: Player, id: number, t: number, now: number, frame: CFrame)
	local body, _, length, class = GrowthService.get(player)
	if not body or not take(player, t) then
		return
	end
	local kind, position, forward, kindLength = HunterService.peek(id, t)
	local prey = kind and C.PREY[kind]
	-- Not one that has hold of you: in its jaws you can't bite it back, as what you hold can't bite you.
	if
		not kind
		or not prey
		or not position
		or not forward
		or not kindLength
		or HunterService.isGripping(id, player, t)
	then
		tell(player, P.REJECTED, id, 0, 0)
		return
	end
	local mode, gap = Growth.eatMode(length, volumeOf(body, length), class, kindLength, prey)
	if mode == "ram" then
		tell(player, P.REJECTED, id, 0, 0) -- a sub: it's rammed (BreakService), never bitten
		return
	end
	-- A hunter above your class can't be bitten: holding on would take it out of the hunt before it had ever bitten you.
	if mode == "needs" or C.needsClass(prey) > class then
		tell(player, P.TOO_BIG, id, 0, C.needsClass(prey))
		return
	end
	local mouth = Growth.mouth(frame, length)
	local shape = Sections.of(kind)
	local reached = if Growth.isWhole(mode)
		then Growth.reachesSphere(
			mouth,
			frame.LookVector,
			length,
			position,
			Growth.devourRadius(HunterConfig.bodyRadius(HunterConfig.KINDS[kind])),
			C.BITE_REACH + C.TOLERANCE,
			C.SERVER_CONE
		)
		else Growth.bodyInReach(
			mouth,
			frame.LookVector,
			length,
			position,
			forward,
			kindLength,
			shape,
			Sections.full(shape),
			C.FIGHT_REACH + C.TOLERANCE,
			C.SERVER_CONE
		)
	if not reached then
		tell(player, P.REJECTED, id, 0, 0)
		return
	end
	if mode ~= "tussle" and mode ~= "nick" then
		HunterService.remove(id)
		tell(player, P.HUNTER_KILLED, id, 0, GrowthService.swallow(player, prey.mass))
		return
	end
	if WoundService.isHolding(player) then
		tell(player, P.REJECTED, id, 0, 0)
		return
	end
	local wound = WoundService.begin(player, kind, prey, 0, 0, position, forward, mode, gap, now, mouth)
	if not wound then
		tell(player, P.REJECTED, id, 0, 0)
		return
	end
	HunterService.remove(id)
	tell(player, P.GRABBED, 0, id, wound)
end

-- A claim, decoded by Blink once NetGuard has passed its packet: the kind, target and look are whole numbers in range by
-- then, but the time and position may still not be finite.
local function onClaim(
	player: Player,
	kind: number,
	a: number,
	b: number,
	claimed: number,
	x: number,
	y: number,
	z: number,
	lookX: number,
	lookY: number,
	lookZ: number
)
	if claimed ~= claimed or claimed == math.huge or claimed == -math.huge then
		return
	end
	local now = workspace:GetServerTimeNow()
	local t = math.min(claimed, now)
	local frame = claimedFrame(player, t, now, x, y, z, lookX, lookY, lookZ)
	if not frame then
		tell(player, P.REJECTED, a, b, 0) -- so its fish comes back on the client
		return
	end
	if kind == P.SUCK or kind == P.BITE then
		claimFish(player, kind, a, b, t, now, frame)
	elseif kind == P.BITE_HUNTER then
		claimHunter(player, a, t, now, frame)
	elseif kind == P.BITE_WOUNDED then
		if take(player, t) then
			WoundService.bite(player, a, t, frame)
		end
	end
end

function EatService.start()
	Net.EatClaim.On(Probe.handler("EatClaims", onClaim))

	WoundService.start(queueRespawn)

	-- The spawner cleared every school: bitten prey and fish waiting to come back went with them.
	FishService.onCleared(function()
		table.clear(respawns)
		WoundService.clear()
	end)

	-- A hit tells the shark what hit it, a hunter or a creature fighting back (and makes it let go of what it holds,
	-- WoundService).
	GrowthService.onHurt(function(player: Player, killed: boolean, source: string)
		local species = FishConfig.INDEX[source]
		local kind = HunterConfig.INDEX[source] or (if species then P.NAME_SPECIES + species else 0)
		if killed then
			tell(player, P.KILLED, 0, kind, 0)
		else
			tell(player, P.HURT, 0, kind, 0)
		end
	end)

	-- Schools that flee look out for sharks SCATTER_CHECK_HZ times a second.
	local sensed = 0
	Probe.connect(RunService.Heartbeat, "EatService", function(dt)
		sensed += dt
		if sensed < 1 / FishConfig.SCATTER_CHECK_HZ then
			return
		end
		sensed = 0
		local now = workspace:GetServerTimeNow()
		for _, player in Players:GetPlayers() do
			sense(player, now)
		end
	end)

	-- Eaten fish come back once no shark is near.
	local elapsed = 0
	Probe.connect(RunService.Heartbeat, "EatService", function(dt)
		local now = workspace:GetServerTimeNow()
		elapsed += dt
		if elapsed < 1 then
			return
		end
		elapsed = 0
		local k = 1
		while k <= #respawns do
			local r = respawns[k]
			if now < r.at then
				k += 1
				continue
			end
			local school = FishService.byId[r.school]
			local clear = true
			if school then
				local position = CalmSchool.fish(school, r.index, now)
				for _, player in Players:GetPlayers() do
					local root = rootOf(player)
					if root and (root.Position - position).Magnitude < C.RESPAWN_CLEAR then
						clear = false
						break
					end
				end
			end
			if clear then
				FishService.setAlive(r.school, r.index, true, 0)
				table.remove(respawns, k)
			else
				r.at = now + 5
				k += 1
			end
		end
	end)

	-- For admins (Admin; NetGuard drops it from anyone else): DevEat(DEV_GROWTH, g) sets your growth fraction,
	-- DevEat(DEV_HUNTER) sends a hunter after you now.
	Net.DevEat.On(function(player: Player, action: number, value: number)
		if not Admin.allowed(player) then
			return
		end
		if action == P.DEV_GROWTH and value == value then
			GrowthService.setFraction(player, math.clamp(value, 0, 1))
		elseif action == P.DEV_HUNTER then
			HunterService.spawnNow(player)
		end
	end)
	if RunService:IsStudio() then
		-- For playtests, which run in their own script VM and can't reach this module, and since Studio's 2026-11-04 update
		-- can't invoke a Bindable either: ServerStorage.DevEatQuery, a folder that answers attributes. Set its Ask to a JSON
		-- object with an id, and its Answer becomes a JSON object with the same id.
		--   { action = "nearest", at = { x, y, z }, maxClass, minClass?, species?, ahead? } → the nearest live fish
		--     (where it will be `ahead` seconds from now, if given)
		--     { x, y, z, school, index, species }, or no fields if there's none
		--   { action = "state", userId } → { growth, length, class, hunters, held }
		--   { action = "clipping", samples? } → { inside, looked, schools, worst }: fish found in the world, lap by lap
		local HttpService = game:GetService("HttpService")
		local function answer(ask: any): { [string]: any }
			if ask.action == "nearest" then
				local at = Vector3.new(ask.at[1], ask.at[2], ask.at[3])
				local now = workspace:GetServerTimeNow() + (ask.ahead or 0)
				local best: { [string]: any } = {}
				local bestDistance = math.huge
				for _, school in FishService.schools do
					local prey = C.PREY[school.record.species]
					if
						not prey
						or prey.class > ask.maxClass
						or prey.class < (ask.minClass or 0)
						or (ask.species and school.record.species ~= ask.species)
					then
						continue
					end
					for i = 1, school.count do
						if CalmSchool.alive(school, i) then
							local position = CalmSchool.fish(school, i, now)
							local distance = (position - at).Magnitude
							if distance < bestDistance then
								bestDistance = distance
								best = {
									x = position.X,
									y = position.Y,
									z = position.Z,
									school = school.record.id,
									index = i,
									species = school.record.species,
								}
							end
						end
					end
				end
				return best
			elseif ask.action == "state" then
				local player = Players:GetPlayerByUserId(ask.userId)
				if not player then
					return {}
				end
				local _, _, length, class = GrowthService.get(player)
				return {
					growth = GrowthService.fraction(player),
					length = length,
					class = class,
					hunters = HunterService.count(player),
					held = WoundService.isHolding(player),
				}
			elseif ask.action == "wounded" then
				return { list = WoundService.summary() }
			elseif ask.action == "clipping" then
				-- Every school walked round its lap: how many looks found a fish in the world, and whose.
				local inside, looked = 0, 0
				local worst: { any } = {}
				for _, school in FishService.schools do
					local a, b = FishService.clipping(school, ask.samples or 16)
					inside += a
					looked += b
					if a > 0 and #worst < 8 then
						table.insert(worst, { school = school.record.id, species = school.record.species, inside = a })
					end
				end
				return { inside = inside, looked = looked, schools = #FishService.schools, worst = worst }
			end
			return {}
		end
		local query = Instance.new("Folder")
		query.Name = "DevEatQuery"
		query:GetAttributeChangedSignal("Ask"):Connect(function()
			local ask = HttpService:JSONDecode(query:GetAttribute("Ask") :: string)
			local reply = answer(ask)
			reply.id = ask.id
			query:SetAttribute("Answer", HttpService:JSONEncode(reply))
		end)
		query.Parent = game:GetService("ServerStorage")
	end

	Players.PlayerRemoving:Connect(function(player)
		tokens[player] = nil
		tokensAt[player] = nil
	end)
end

return EatService
