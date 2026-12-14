--!nocheck
-- Spec: wiki/systems/offline-tools.md
-- How many of an honest player's bites the server rejects on a bad connection, through the game's own EatService:
--
--   python tools/ree_check.py --network
--
-- An honest client swims with the real SwimStep and claims as Eating.luau does, from what it sees at its own moment:
-- the fish where CalmSchool puts them, a hunter a little in the past. Its claims and its shark's position reach the server
-- on separate channels, as they do in Roblox. Claims are reliable and in order, so a lost packet holds up what's behind it;
-- positions are unreliable, so the newest simply wins. An outage stops both ways until it ends. The connections are
-- assumptions; PHYS_BUFFER is measured in Studio (testing-and-performance.md).

local PHYS_BUFFER = 0.15 -- how far the server's part sits behind the client's with no lag at all, s (Studio, 2026-11-06)
local TRIALS = 200
local CHAINS = 40
local CONNECTIONS = {
	{ name = "good 60 ms", trip = 0.06, jitter = 0.01, loss = 0, stallMin = 0, stallMax = 0 },
	{ name = "ok 150 ms", trip = 0.15, jitter = 0.03, loss = 0.002, stallMin = 0, stallMax = 0 },
	{ name = "target 300 ms", trip = 0.3, jitter = 0.09, loss = 0.01, stallMin = 0, stallMax = 0 },
	{ name = "3G preset 330 ms", trip = 0.33, jitter = 0.16, loss = 0.005, stallMin = 0, stallMax = 0 },
	{
		name = "60 ms, 1 s stall each 10 s",
		trip = 0.06,
		jitter = 0.01,
		loss = 0,
		stallMin = 1,
		stallMax = 1,
		stallEvery = 9,
	},
	{
		name = "60 ms, 3 s stall each 15 s",
		trip = 0.06,
		jitter = 0.01,
		loss = 0,
		stallMin = 3,
		stallMax = 3,
		stallEvery = 12,
	},
	{ name = "bad 300 ms, 3% loss", trip = 0.3, jitter = 0.15, loss = 0.03, stallMin = 0.5, stallMax = 2 },
	{ name = "worse 600 ms, 5% loss", trip = 0.6, jitter = 0.25, loss = 0.05, stallMin = 1, stallMax = 4 },
	{ name = "awful 1 s, 10% loss", trip = 1, jitter = 0.4, loss = 0.1, stallMin = 2, stallMax = 8 },
}
local SCENARIOS = {
	{ name = "suck, swimming", mode = "snap", boost = false, weave = false, growth = 0 },
	{ name = "suck, boost", mode = "snap", boost = true, weave = false, growth = 0 },
	{ name = "suck, weaving", mode = "snap", boost = false, weave = true, growth = 0 },
	{ name = "swallow, swimming", mode = "swallow", boost = false, weave = false, growth = 0 },
	{ name = "swallow, grown", mode = "swallow", boost = false, weave = false, growth = 0.75 },
	{ name = "fight, swimming", mode = "tussle", boost = false, weave = false, growth = 0 },
	{ name = "hunter, swimming", mode = "hunter", boost = false, weave = false, growth = 0.5 },
}

return function(Context)
	local Players = game:GetService("Players")
	local ReplicatedStorage = game:GetService("ReplicatedStorage")
	local RunService = game:GetService("RunService")
	local Shared = ReplicatedStorage:WaitForChild("Shared")
	local Server = game:GetService("ServerScriptService"):WaitForChild("Server")
	local sharkBody = Server.Movement.SharkBody
	local bodySource, bodySwaps =
		string.gsub(sharkBody.Source, "root:GetMass%(%)", "(root.Size.X * root.Size.Y * root.Size.Z * 0.7)")
	assert(bodySwaps == 1, "SharkBody no longer calls GetMass once")
	Context.StandIn(sharkBody, bodySource)

	local Net = require(Server.Net.Blink)
	local listeners = {}
	local on = Net.EatClaim.On
	Net.EatClaim.On = function(listener)
		listeners.EatClaim = listener
		return on(listener)
	end
	local results = {}
	local events = {} -- every answer, for the fight chain to hear a little later
	local fire = Net.EatResult.Fire
	Net.EatResult.Fire = function(player, code, a, b, value)
		table.insert(results, code)
		table.insert(events, { code = code, a = a, value = value, at = workspace:GetServerTimeNow() })
		return fire(player, code, a, b, value)
	end
	-- Something taking hold of this client's shark (Bitten back), heard in order with the answers: it doesn't bite while
	-- held, as Eating.luau doesn't. Codes -1 (taken hold) and -2 (let go).
	local fireGrip = Net.EnemyGrip.FireAll
	Net.EnemyGrip.FireAll = function(kind, id, victim, px, py, pz, hx, hy, hz, share, seed, seconds)
		if victim == 101 then
			table.insert(
				events,
				{ code = if seconds > 0 then -1 else -2, a = id, value = seconds, at = workspace:GetServerTimeNow() }
			)
		end
		return fireGrip(kind, id, victim, px, py, pz, hx, hy, hz, share, seed, seconds)
	end
	-- Scatters, which the client takes in only once they'd have reached it (CalmSchool.scatter on its own copy).
	local scatterEvents = {}
	local fireScatter = Net.FishScatter.FireAll
	Net.FishScatter.FireAll = function(id, at, x, y, z, seed, distance)
		table.insert(scatterEvents, {
			id = id,
			at = at,
			origin = Vector3.new(x, y, z),
			seed = seed,
			distance = distance,
			sent = workspace:GetServerTimeNow(),
		})
		return fireScatter(id, at, x, y, z, seed, distance)
	end

	local CalmSchool = require(Shared.Fish.CalmSchool)
	local FishConfig = require(Shared.Fish.FishConfig)
	local EatConfig = require(Shared.Eating.EatConfig)
	local EatProtocol = require(Shared.Eating.EatProtocol)
	local Growth = require(Shared.Eating.Growth)
	local Sections = require(Shared.Eating.Sections)
	local HunterConfig = require(Shared.Hunters.HunterConfig)
	local SwimStep = require(Shared.Movement.SwimStep)
	local DevWorld = require(Server.Dev.DevWorld)
	local EatService = require(Server.Eating.EatService)
	local FishService = require(Server.Fish.FishService)
	local GrowthService = require(Server.Eating.GrowthService)
	local HunterService = require(Server.Hunters.HunterService)
	local SharkService = require(Server.Movement.SharkService)
	local WoundService = require(Server.Eating.WoundService)

	local C = EatConfig
	local P = EatProtocol
	local rng = Random.new(1)

	DevWorld.build()
	GrowthService.start(SharkService.setLength, SharkService.respawn)
	SharkService.onSpawn(GrowthService.attach)
	SharkService.start()
	FishService.start()
	HunterService.start()
	EatService.start()

	local player = Instance.new("Player")
	player.Name = "Ann"
	player.UserId = 101
	player.Parent = Players
	while not SharkService.sharkOf(player) do
		task.wait()
	end
	local root = SharkService.sharkOf(player).PrimaryPart
	root.Anchored = true

	local function now()
		return workspace:GetServerTimeNow()
	end

	-- One connection: when what's sent now arrives.
	local function newLink(net)
		local link = { reliableLast = 0, claims = {}, positions = {}, newest = -math.huge }
		link.outages = {}
		if net.stallMax > 0 then
			local at = now() + 20
			for _ = 1, 400 do
				local length = rng:NextNumber(net.stallMin, net.stallMax)
				table.insert(link.outages, { at, at + length })
				at += length + (net.stallEvery or -math.log(1 - rng:NextNumber()) * 60)
			end
		end
		function link.through(t)
			for _, outage in link.outages do
				if t >= outage[1] and t < outage[2] then
					return outage[2] + rng:NextNumber(0, 0.1)
				end
			end
			return t
		end
		function link.oneWay()
			return net.trip / 2 + rng:NextNumber() * net.jitter
		end
		function link.sendClaim(claim, t)
			local arrives = link.through(t + link.oneWay())
			while rng:NextNumber() < net.loss do
				arrives = link.through(arrives + math.max(1.5 * net.trip, 0.2))
			end
			arrives = math.max(arrives, link.reliableLast)
			link.reliableLast = arrives
			claim.arrives = arrives
			table.insert(link.claims, claim)
		end
		function link.sendPosition(tau, frame, velocity, t)
			if rng:NextNumber() >= net.loss then
				local arrives = link.through(t + link.oneWay()) + PHYS_BUFFER
				table.insert(link.positions, { tau = tau, frame = frame, velocity = velocity, arrives = arrives })
			end
		end
		function link.deliver(t)
			for k = #link.positions, 1, -1 do
				local position = link.positions[k]
				if position.arrives <= t then
					table.remove(link.positions, k)
					if position.tau > link.newest then
						link.newest = position.tau
						root.CFrame = position.frame
						root.AssemblyLinearVelocity = position.velocity
					end
				end
			end
			local answered = nil
			while link.claims[1] and link.claims[1].arrives <= t do
				local claim = table.remove(link.claims, 1)
				table.clear(results)
				local look = claim.frame.LookVector * P.LOOK_STEPS
				listeners.EatClaim(
					player,
					claim.kind,
					claim.a,
					claim.b,
					claim.t,
					claim.frame.X,
					claim.frame.Y,
					claim.frame.Z,
					math.round(look.X),
					math.round(look.Y),
					math.round(look.Z)
				)
				answered = results[1] or 0
			end
			return answered
		end
		function link.clear()
			table.clear(link.claims)
			table.clear(link.positions)
			link.newest = -math.huge
		end
		return link
	end

	local function preyFor(mode)
		local body, _, length, class = GrowthService.get(player)
		local volume = body.baseMass * (length / body.baseLength) ^ 3
		local found = {}
		for id = 1, #FishService.records do
			local school = FishService.byId[id]
			local prey = school and C.PREY[school.record.species]
			if prey and school.record.center.Y < -40 and school.species.draw ~= "avatar" then
				local m = Growth.eatMode(length, volume, class, school.species.length, prey)
				if m == mode then
					table.insert(found, { school = school, id = id })
				end
			end
		end
		return found
	end

	-- Whether the client would claim, as Eating.luau decides: what goes down whole by its sphere, a fight by its body,
	-- with the mouth on it if it's bigger than the shark.
	local function wouldClaim(mode, gap, frame, length, position, heading, school, index)
		local mouth = Growth.mouth(frame, length)
		if mode == "snap" then
			local radius = Growth.devourRadius(school.bodyRadius * school.scale[index])
			return Growth.reachesSphere(mouth, frame.LookVector, length, position, radius, C.SUCK_REACH, C.SUCK_CONE)
		elseif mode == "swallow" then
			local radius = Growth.devourRadius(school.bodyRadius * school.scale[index])
			return Growth.reachesSphere(mouth, frame.LookVector, length, position, radius, C.BITE_REACH, C.BITE_CONE)
		end
		local shape = Sections.of(school.record.species)
		local full = Sections.full(shape)
		local fishLength = school.species.length
		local forward = frame.LookVector
		if
			not Growth.bodyInReach(
				mouth,
				forward,
				length,
				position,
				heading,
				fishLength,
				shape,
				full,
				C.FIGHT_REACH,
				C.BITE_CONE
			)
		then
			return false
		end
		return gap <= 0
			or Growth.bodyInReach(
				mouth,
				forward,
				length,
				position,
				heading,
				fishLength,
				shape,
				full,
				C.LATCH_REACH,
				C.BITE_CONE
			)
	end

	local function trial(link, net, scenario, candidates)
		GrowthService.setFraction(player, scenario.growth)
		local _, _, length = GrowthService.get(player)
		local base = SharkService.sharkOf(player):GetAttribute("BaseLength")
		local stats = SwimStep.stats(length, base)
		local cruise = if scenario.boost then stats.boostSpeed else stats.swimSpeed
		local distance = cruise * (1.3 + net.trip + net.jitter) + 0.6 * length

		local target, school, index, id, view, gap
		local hunter = scenario.mode == "hunter"
		local aimAt, side
		table.clear(scatterEvents)
		if hunter then
			SharkService.teleport(player, CFrame.new(rng:NextNumber(-300, 300), -60, rng:NextNumber(-300, 300)))
			HunterService.clear()
			if not HunterService.spawnNow(player, "barracuda") then
				return nil
			end
			for candidate = 1, 65535 do
				if HunterService.peek(candidate, now()) then
					id = candidate
					break
				end
			end
			if not id then
				return nil
			end
		else
			target = candidates[rng:NextInteger(1, #candidates)]
			school, id = target.school, target.id
			index = rng:NextInteger(1, school.count)
			if not CalmSchool.alive(school, index) then
				FishService.setAlive(id, index, true, 0)
			end
			-- The client's own copy of the school, which hears of a new scatter only when the event gets to it (it heard of
			-- any earlier one long since).
			view = CalmSchool.new(school.record)
			view.scatterAt, view.scatterReach = school.scatterAt, school.scatterReach
			for i = 1, school.count do
				view.scatterX[i], view.scatterZ[i] = school.scatterX[i], school.scatterZ[i]
			end
			local body, _, _, class = GrowthService.get(player)
			local volume = body.baseMass * (length / body.baseLength) ^ 3
			_, gap = Growth.eatMode(length, volume, class, school.species.length, C.PREY[school.record.species])
		end

		-- Start clear of it and swim at it, head on or passing to one side, so it comes into reach anywhere in the cone.
		local t0 = now()
		local goal = if hunter then select(2, HunterService.peek(id, t0)) else CalmSchool.fish(school, index, t0)
		local dir = rng:NextUnitVector()
		dir = Vector3.new(dir.X, 0.25 * dir.Y, dir.Z).Unit
		side = dir:Cross(Vector3.yAxis).Unit
		local offset = side * rng:NextNumber(-1, 1) * (0.4 * length)
		aimAt = goal + offset
		local start = aimAt - dir * distance
		local up = Vector3.yAxis
		local frame = CFrame.lookAlong(start, dir, up)
		SharkService.teleport(player, frame)
		link.clear()
		local state = SwimStep.newState(frame)
		local out = SwimStep.newState(frame)
		state.velocity = dir * stats.swimSpeed
		local sent = false
		local claimedAt = 0
		local nextPosition = 0
		local born = now()
		local clockError = rng:NextNumber(-0.5, 0.5) * net.jitter * 0.5
		local answer = nil
		while now() - born < 8 + 2 * net.stallMax do
			local dt = RunService.Heartbeat:Wait()
			local t = now()
			local seen = t + clockError
			local look = dir
			if scenario.weave then
				look = CFrame.fromAxisAngle(Vector3.yAxis, math.rad(45) * math.sin(2 * math.pi * 0.8 * (t - born)))
					:VectorToWorldSpace(dir)
			end
			if not (sent and scenario.mode == "tussle") then
				local input = {
					move = Vector2.new(0, 1),
					aimLook = look,
					aimRight = look:Cross(Vector3.yAxis).Unit,
					boost = scenario.boost,
					time = t,
				}
				state.meter = 1
				SwimStep.step(state, input, stats, dt, out)
				state, out = out, state
			end
			frame = CFrame.lookAlong(state.position, state.forward, state.up)
			if t >= nextPosition then
				nextPosition = t + 1 / 20
				link.sendPosition(t, frame, state.drive, t)
			end
			if not sent then
				local position, heading, claimTime
				if hunter then
					-- It's drawn INTERP_DELAY behind the server, or at the newest snapshot it has if that's later than that.
					local viewAt = math.min(seen - HunterConfig.INTERP_DELAY, t - net.trip / 2)
					local kind, at, forward = HunterService.peek(id, viewAt)
					if not kind then
						break
					end
					position, heading = at, forward
					claimTime = viewAt
					local config = HunterConfig.KINDS[kind]
					if
						Growth.inReachOf(
							Growth.mouth(frame, length),
							frame.LookVector,
							length,
							position,
							heading,
							config.length,
							C.BITE_REACH,
							C.BITE_CONE
						)
					then
						link.sendClaim({ kind = P.BITE_HUNTER, a = id, b = 0, t = claimTime, frame = frame }, t)
						sent, claimedAt = true, t
					end
				else
					for _, event in scatterEvents do
						if not event.heard then
							event.heard = link.through(event.sent + link.oneWay())
						end
						if not event.applied and event.heard <= t then
							event.applied = true
							if event.id == id then
								CalmSchool.scatter(view, event.at, event.origin, event.seed, event.distance)
							end
						end
					end
					position, heading = CalmSchool.fish(view, index, seen)
					if wouldClaim(scenario.mode, gap, frame, length, position, heading, school, index) then
						local kind = if scenario.mode == "snap" then P.SUCK else P.BITE
						link.sendClaim({ kind = kind, a = id, b = index, t = seen, frame = frame }, t)
						sent, claimedAt = true, t
					end
				end
			end
			if sent and scenario.mode == "tussle" then
				-- A latch holds the two together: it stops swimming away from what it's biting.
				state.velocity = state.velocity * 0.9
			end
			local got = link.deliver(t)
			if got then
				answer = got
				break
			end
		end
		local delay = now() - claimedAt
		WoundService.clear()
		HunterService.clear()
		link.clear()
		if not sent then
			return nil
		end
		if school and not CalmSchool.alive(school, index) then
			FishService.setAlive(id, index, true, 0)
		end
		return answer, delay
	end

	-- A whole fight: the first bite, then going back for the next until it's dead, hearing each answer a little late.
	local function fightChain(link, net, candidates)
		GrowthService.setFraction(player, 0)
		local _, _, length = GrowthService.get(player)
		local base = SharkService.sharkOf(player):GetAttribute("BaseLength")
		local stats = SwimStep.stats(length, base)
		local target = candidates[rng:NextInteger(1, #candidates)]
		local school, index = target.school, rng:NextInteger(1, target.school.count)
		if not CalmSchool.alive(school, index) then
			FishService.setAlive(target.id, index, true, 0)
		end
		local t0 = now()
		local goal = CalmSchool.fish(school, index, t0)
		local dir = rng:NextUnitVector()
		dir = Vector3.new(dir.X, 0.25 * dir.Y, dir.Z).Unit
		local frame = CFrame.lookAlong(goal - dir * (0.5 * length), dir, Vector3.yAxis)
		SharkService.teleport(player, frame)
		link.clear()
		table.clear(events)
		local state, out = SwimStep.newState(frame), SwimStep.newState(frame)
		local wound, holding, waiting = nil, false, true
		local claims, rejected, tears = 1, 0, 0
		local rebiteAt = 0
		local nextPosition = 0
		local downLast = 0
		local finished = false
		-- What fights back can hit the shark, and kill it if it's bigger: then the fight's over, and the shark's at the
		-- start, which this client doesn't follow, so nothing after that counts. While it has hold of the shark, no bites.
		local hits, killed = 0, false
		local held = false
		link.sendClaim({ kind = P.BITE, a = target.id, b = index, t = t0, frame = frame }, t0)
		local shape = Sections.of(school.record.species)
		local preyLength = FishConfig.SPECIES[school.record.species].length
		local stuck = 60 + 4 * net.stallMax
		while now() - t0 < stuck and not finished do
			local dt = RunService.Heartbeat:Wait()
			local t = now()
			-- What the client has heard by now.
			for _, event in events do
				if not event.heard then
					event.heard = math.max(link.through(event.at + link.oneWay()), downLast)
					downLast = event.heard
				end
			end
			while events[1] and events[1].heard <= t do
				local event = table.remove(events, 1)
				if event.code == P.GRABBED then
					wound, holding, waiting = event.value, true, false
				elseif event.code == P.LATCHED then
					holding, waiting = true, false
				elseif event.code == P.TORE or event.code == P.NICKED then
					tears += 1
					holding, waiting = false, false
					rebiteAt = t + C.REBITE
				elseif event.code == P.FINISHED then
					finished = true
				elseif event.code == P.REJECTED then
					rejected += 1
					holding, waiting = false, false
					rebiteAt = t + C.BITE_COOLDOWN
				elseif event.code == P.RELEASED then
					holding, waiting = false, false
					rebiteAt = t + C.REBITE
				elseif event.code == -1 then
					held = true
				elseif event.code == -2 then
					held = false
				elseif event.code == P.HURT then
					hits += 1
				elseif event.code == P.KILLED then
					hits += 1
					killed = true
					break
				end
			end
			if killed then
				break
			end
			-- The shark grows with each bite, and its mouth with it, as the client draws it.
			length = select(3, GrowthService.get(player))
			local here
			if wound then
				for _, w in WoundService.summary() do
					if w.id == wound then
						here = w
					end
				end
				if not here and not waiting then
					finished = true -- it's gone: the last of it was eaten
				end
			end
			local look = state.forward
			if here and not holding then
				-- At what's left of it, as a player steers to it.
				local to = Vector3.new(here.bx, here.by, here.bz) - state.position
				if to.Magnitude > 0.01 then
					look = to.Unit
				end
				local input = {
					move = Vector2.new(0, 1),
					aimLook = look,
					aimRight = (if math.abs(look.Y) < 0.99
						then look:Cross(Vector3.yAxis)
						else look:Cross(Vector3.xAxis)).Unit,
					boost = false,
					time = t,
				}
				state.meter = 1
				SwimStep.step(state, input, stats, dt, out)
				state, out = out, state
			elseif here and holding then
				-- In the jaws: held at the bite.
				local at = Vector3.new(here.x, here.y, here.z)
				state.position = at - state.forward * (C.MOUTH_AHEAD * length)
				state.velocity = Vector3.zero
				state.drive = Vector3.zero
			end
			frame = CFrame.lookAlong(state.position, state.forward, state.up)
			if t >= nextPosition then
				nextPosition = t + 1 / 20
				link.sendPosition(t, frame, state.drive, t)
			end
			if wound and here and not holding and not waiting and not held and t >= rebiteAt then
				-- A fight goes by its real body, the chunks still on, as Eating.luau has it.
				local mouth = Growth.mouth(frame, length)
				if
					Growth.bodyInReach(
						mouth,
						frame.LookVector,
						length,
						Vector3.new(here.x, here.y, here.z),
						Vector3.new(here.dx, here.dy, here.dz),
						preyLength,
						shape,
						here.mask,
						C.FIGHT_REACH,
						C.BITE_CONE
					)
				then
					link.sendClaim({ kind = P.BITE_WOUNDED, a = wound, b = 0, t = t, frame = frame }, t)
					claims += 1
					waiting = true
				end
			end
			link.deliver(t)
		end
		local took = now() - t0
		WoundService.clear()
		link.clear()
		table.clear(events)
		if not CalmSchool.alive(school, index) then
			FishService.setAlive(target.id, index, true, 0)
		end
		return claims, rejected, tears, finished, took, hits, killed
	end

	local good = {
		[P.EATEN] = true,
		[P.GRABBED] = true,
		[P.NICKED] = true,
		[P.HUNTER_KILLED] = true,
		[P.TOO_BIG] = true,
	}
	for _, net in CONNECTIONS do
		local link = newLink(net)
		for _, scenario in SCENARIOS do
			GrowthService.setFraction(player, scenario.growth)
			local candidates = if scenario.mode == "hunter" then {} else preyFor(scenario.mode)
			if scenario.mode ~= "hunter" and #candidates == 0 then
				print("NOTE|no prey for " .. scenario.name)
				continue
			end
			local claims, passed, rejected, silent = 0, 0, 0, 0
			local delays = {}
			for _ = 1, TRIALS do
				local answer, delay = trial(link, net, scenario, candidates)
				if delay then
					claims += 1
					table.insert(delays, delay)
					if answer == nil or answer == 0 then
						silent += 1
					elseif good[answer] then
						passed += 1
					else
						rejected += 1
					end
				end
			end
			table.sort(delays)
			print(
				string.format(
					"ROW|%s|%s|%d|%d|%d|%d|%.2f",
					net.name,
					scenario.name,
					claims,
					passed,
					rejected,
					silent,
					delays[math.max(1, math.floor(0.5 * #delays))] or 0
				)
			)
		end
		local candidates = preyFor("tussle")
		if #candidates > 0 then
			local claims, rejected, tears, done, hits, kills = 0, 0, 0, 0, 0, 0
			local times = {}
			for _ = 1, CHAINS do
				local c, r, torn, finished, took, hit, killed = fightChain(link, net, candidates)
				claims += c
				rejected += r
				tears += torn
				hits += hit
				kills += if killed then 1 else 0
				if finished then
					done += 1
					table.insert(times, took)
				end
			end
			table.sort(times)
			print(
				string.format(
					"CHAIN|%s|%d|%d|%d|%d|%d|%.1f|%d|%d",
					net.name,
					CHAINS,
					done,
					claims,
					rejected,
					tears,
					times[math.max(1, math.floor(0.5 * #times))] or 0,
					hits,
					kills
				)
			)
		end
	end
	print("VIOLATIONS|" .. tostring(player:GetAttribute("MovementViolations") or 0))
	print("@done")
end
