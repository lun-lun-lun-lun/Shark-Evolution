--!nocheck
-- Spec: wiki/systems/offline-tools.md
-- The server's eating, growth, bites and hunters run whole, with no Studio, in the ree engine emulator:
--
--   python tools/ree_check.py
--
-- It runs the game's own server modules, joins fake players and sends the claims a client would, on a virtual clock, so
-- a minute of hunger takes moments. Three stand-ins for what ree doesn't have, all kept out of the game's code:
-- - No client: Blink's tables aren't frozen below the top level, so EatClaim.On hands us the listener Blink would call
--   once a packet is decoded, and EatResult.Fire tells us what the server answered. Blink and NetGuard themselves stay
--   covered by tests/NetGuard.spec.luau and tools/eat_playtest.py.
-- - No physics beyond free fall: a shark's root would fall, so it's anchored and moved as its client would move it.
-- - Script startup: ree only starts scripts under Actors, so this starts the services in init.server.luau's order.
-- - BasePart:GetMass isn't emulated (it returns nil), so SharkBody's one call to it becomes the same sum: its volume at
--   Roblox's default density of 0.7. Nothing else in SharkBody changes.

return function(Context)
	local Players = game:GetService("Players")
	local ReplicatedStorage = game:GetService("ReplicatedStorage")
	local RunService = game:GetService("RunService")
	local Shared = ReplicatedStorage:WaitForChild("Shared")
	local Server = game:GetService("ServerScriptService"):WaitForChild("Server")

	local sharkBody = Server.Movement.SharkBody
	local source, swaps =
		string.gsub(sharkBody.Source, "root:GetMass%(%)", "(root.Size.X * root.Size.Y * root.Size.Z * 0.7)")
	assert(swaps == 1, "SharkBody no longer calls GetMass once: update this stand-in")
	Context.StandIn(sharkBody, source)

	local Net = require(Server.Net.Blink)
	local listeners = {}
	for _, name in { "EatClaim", "RequestReset", "BreakClaim" } do
		local on = Net[name].On
		Net[name].On = function(listener)
			listeners[name] = listener
			return on(listener)
		end
	end
	local results = {}
	local fire = Net.EatResult.Fire
	Net.EatResult.Fire = function(player, code, a, b, value)
		table.insert(results, { player = player, code = code, a = a, b = b, value = value })
		return fire(player, code, a, b, value)
	end
	local breakResults = {}
	local fireBreak = Net.BreakResult.Fire
	Net.BreakResult.Fire = function(player, code, thing, piece, value)
		table.insert(breakResults, { player = player, code = code, thing = thing, piece = piece, value = value })
		return fireBreak(player, code, thing, piece, value)
	end
	-- Every Broke, to everyone or to one joiner: { to = a player or nil, thing, standing, off, by }.
	local brokes = {}
	local fireBrokeAll = Net.Broke.FireAll
	Net.Broke.FireAll = function(thing, standing, off, ...)
		table.insert(brokes, { thing = thing, standing = standing, off = off, by = select(8, ...) })
		return fireBrokeAll(thing, standing, off, ...)
	end
	local fireBroke = Net.Broke.Fire
	Net.Broke.Fire = function(player, thing, standing, off, ...)
		table.insert(brokes, { to = player, thing = thing, standing = standing, off = off, by = select(8, ...) })
		return fireBroke(player, thing, standing, off, ...)
	end
	local piecesGone = {}
	local fireGone = Net.PiecesGone.FireAll
	Net.PiecesGone.FireAll = function(thing, loose, eater)
		table.insert(piecesGone, { thing = thing, loose = loose, eater = eater })
		return fireGone(thing, loose, eater)
	end
	-- Every Wrecked, to everyone or to one joiner, every WreckGone, and every FishAlive.
	local wrecks = {}
	local fireWreckedAll = Net.Wrecked.FireAll
	Net.Wrecked.FireAll = function(thing, species, school, index, t, x, y, z, ...)
		table.insert(
			wrecks,
			{ thing = thing, species = species, school = school, index = index, position = Vector3.new(x, y, z) }
		)
		return fireWreckedAll(thing, species, school, index, t, x, y, z, ...)
	end
	local fireWrecked = Net.Wrecked.Fire
	Net.Wrecked.Fire = function(player, thing, species, school, index, t, x, y, z, ...)
		table.insert(wrecks, {
			to = player,
			thing = thing,
			species = species,
			school = school,
			index = index,
			position = Vector3.new(x, y, z),
		})
		return fireWrecked(player, thing, species, school, index, t, x, y, z, ...)
	end
	local wreckGones = {}
	local fireWreckGone = Net.WreckGone.FireAll
	Net.WreckGone.FireAll = function(thing)
		table.insert(wreckGones, thing)
		return fireWreckGone(thing)
	end
	local alives = {}
	local fireAlive = Net.FishAlive.FireAll
	Net.FishAlive.FireAll = function(school, mask, eater)
		table.insert(alives, { school = school, mask = mask, eater = eater })
		return fireAlive(school, mask, eater)
	end
	local woundSends = {}
	local fireWounded = Net.Wounded.FireAll
	Net.Wounded.FireAll = function(id, ...)
		woundSends[id] = (woundSends[id] or 0) + 1
		return fireWounded(id, ...)
	end
	local grips = {}
	local fireGrip = Net.EnemyGrip.FireAll
	Net.EnemyGrip.FireAll = function(kind, id, victim, px, py, pz, hx, hy, hz, share, seed, seconds)
		table.insert(grips, {
			kind = kind,
			id = id,
			victim = victim,
			point = Vector3.new(px, py, pz),
			share = share,
			seconds = seconds,
			at = workspace:GetServerTimeNow(),
		})
		return fireGrip(kind, id, victim, px, py, pz, hx, hy, hz, share, seed, seconds)
	end
	-- Every FishPush, to everyone or to one joiner.
	local pushesSent = {}
	local firePushAll = Net.FishPush.FireAll
	Net.FishPush.FireAll = function(id, index, at, fx, fy, fz, vx, vy, vz)
		table.insert(
			pushesSent,
			{ id = id, index = index, at = at, from = Vector3.new(fx, fy, fz), velocity = Vector3.new(vx, vy, vz) }
		)
		return firePushAll(id, index, at, fx, fy, fz, vx, vy, vz)
	end
	local firePush = Net.FishPush.Fire
	Net.FishPush.Fire = function(player, id, index, at, fx, fy, fz, vx, vy, vz)
		table.insert(pushesSent, {
			to = player,
			id = id,
			index = index,
			at = at,
			from = Vector3.new(fx, fy, fz),
			velocity = Vector3.new(vx, vy, vz),
		})
		return firePush(player, id, index, at, fx, fy, fz, vx, vy, vz)
	end
	local scatters = {}
	local fireScatter = Net.FishScatter.FireAll
	Net.FishScatter.FireAll = function(id, at, x, y, z, seed, distance)
		table.insert(scatters, { id = id, at = at, origin = Vector3.new(x, y, z), distance = distance })
		return fireScatter(id, at, x, y, z, seed, distance)
	end

	local CalmSchool = require(Shared.Fish.CalmSchool)
	local SchoolCodec = require(Shared.Fish.SchoolCodec)
	local FishConfig = require(Shared.Fish.FishConfig)
	local HunterConfig = require(Shared.Hunters.HunterConfig)
	local HunterCodec = require(Shared.Hunters.HunterCodec)
	local Tug = require(Shared.Eating.Tug)
	local EatConfig = require(Shared.Eating.EatConfig)
	local EatProtocol = require(Shared.Eating.EatProtocol)
	local Growth = require(Shared.Eating.Growth)
	local MovementConfig = require(Shared.Movement.MovementConfig)
	local DevWorld = require(Server.Dev.DevWorld)
	local EatService = require(Server.Eating.EatService)
	local FishService = require(Server.Fish.FishService)
	local GrowthService = require(Server.Eating.GrowthService)
	local HunterService = require(Server.Hunters.HunterService)
	local PeopleService = require(Server.People.PeopleService)
	local SharkService = require(Server.Movement.SharkService)
	local WoundService = require(Server.Eating.WoundService)
	local Break = require(Shared.Break.Break)
	local BreakConfig = require(Shared.Break.BreakConfig)
	local BreakProtocol = require(Shared.Break.BreakProtocol)
	local BreakService = require(Server.Break.BreakService)
	local BreakPrefab = require(Server.Break.BreakPrefab)
	local SwimStep = require(Shared.Movement.SwimStep)

	local C = EatConfig
	local P = EatProtocol
	local FAR = CFrame.new(4000, -25, 4000)

	local passed, failed = 0, 0
	local function check(name: string, ok: any, detail: any?)
		if ok then
			passed += 1
			print("PASS|" .. name)
		else
			failed += 1
			print("FAIL|" .. name .. "|" .. tostring(detail))
		end
	end
	local function section(name: string, fn: () -> ())
		local ok, err = xpcall(fn, debug.traceback)
		check(name .. " ran to its end", ok, err)
	end
	local function now(): number
		return workspace:GetServerTimeNow()
	end
	local function waitFor(condition: () -> any, seconds: number): any
		local from = now()
		while now() - from < seconds do
			local value = condition()
			if value then
				return value
			end
			task.wait(0.1)
		end
		return condition()
	end
	local function root(player: Player): BasePart
		return SharkService.sharkOf(player).PrimaryPart
	end
	local function join(name: string, id: number): Player
		local player = Instance.new("Player")
		player.Name = name
		player.UserId = id
		player.Parent = Players
		waitFor(function()
			return SharkService.sharkOf(player)
		end, 2)
		root(player).Anchored = true
		return player
	end
	-- Puts player's mouth on a point, the way its client would have swum there.
	local function mouthOn(player: Player, position: Vector3)
		local _, _, length = GrowthService.get(player)
		local look = Vector3.new(0, 0, -1)
		SharkService.teleport(player, CFrame.lookAlong(position - look * C.MOUTH_AHEAD * length, look))
	end
	-- A claim's position and look, as Eating.luau sends them.
	local function frameArgs(frame: CFrame)
		local look = frame.LookVector * P.LOOK_STEPS
		return frame.X, frame.Y, frame.Z, math.round(look.X), math.round(look.Y), math.round(look.Z)
	end
	-- Sends a claim, from `frame` or else where the server has the shark now, and returns what the server answered this
	-- player with, or nil if it didn't answer.
	local function claim(player: Player, kind: number, a: number, b: number, t: number, frame: CFrame?)
		table.clear(results)
		listeners.EatClaim(player, kind, a, b, t, frameArgs(frame or root(player).CFrame))
		for _, result in results do
			if result.player == player then
				return result
			end
		end
		return nil
	end
	local function codeOf(result): number?
		return result and result.code
	end
	-- A live fish, of a species player eats in a way `wanted` likes. Returns its school, index, id and mode.
	local function findPrey(player: Player, wanted: (string) -> boolean, skip: number?)
		local body, _, length, class = GrowthService.get(player)
		local volume = body.baseMass * (length / body.baseLength) ^ 3
		local left = skip or 0
		for id = 1, #FishService.records do
			local school = FishService.byId[id]
			local prey = school and C.PREY[school.record.species]
			if prey then
				local mode = Growth.eatMode(length, volume, class, school.species.length, prey)
				if wanted(mode) then
					for index = 1, school.count do
						if CalmSchool.alive(school, index) then
							if left == 0 then
								return school, index, id, mode
							end
							left -= 1
						end
					end
				end
			end
		end
		return nil
	end
	local function bucketFull()
		task.wait((C.EAT_BURST + 1) / C.EATS_PER_SECOND)
	end

	-- Started as init.server.luau starts them.
	section("boot", function()
		DevWorld.build()
		GrowthService.start(SharkService.setLength, SharkService.respawn)
		SharkService.onSpawn(GrowthService.attach)
		SharkService.start()
		FishService.start()
		PeopleService.start()
		HunterService.start()
		EatService.start()
		BreakService.start(EatService.respawnLater)
		check("life is laid out", #FishService.records > 0, #FishService.records)
		check("claims are listened for", listeners.EatClaim ~= nil)
	end)
	print(string.format("INFO|schools=%d", #FishService.records))

	local a, b
	section("joining", function()
		a = join("Ann", 101)
		b = join("Bo", 102)
		local model = SharkService.sharkOf(a)
		check("a joining player gets a shark", model ~= nil)
		check("it starts at no growth", model:GetAttribute("Growth") == 0, model:GetAttribute("Growth"))
		check("it isn't hungry", model:GetAttribute("Hungry") == false, model:GetAttribute("Hungry"))
		check("it has a class", (model:GetAttribute("BaseClass") or 0) >= 1, model:GetAttribute("BaseClass"))
		check("it's the player's streaming focus", a.ReplicationFocus == root(a))
	end)

	section("eating whole", function()
		task.wait(0.5)
		local school, index, id, mode = findPrey(a, Growth.isWhole)
		check("there's prey to swallow", school ~= nil)
		print("INFO|whole prey=" .. school.record.species .. " mode=" .. mode)
		local before = GrowthService.fraction(a)
		local t = now()
		mouthOn(a, (CalmSchool.fish(school, index, t)))
		local answer = claim(a, P.BITE, id, index, t)
		check("a claim in reach is eaten", codeOf(answer) == P.EATEN, codeOf(answer))
		check("the answer says how much it grew", answer and answer.value > 0, answer and answer.value)
		check(
			"growth rises by that much",
			answer and math.abs(GrowthService.fraction(a) - before - answer.value) < 1e-9,
			GrowthService.fraction(a)
		)
		check("the fish is dead", not CalmSchool.alive(school, index))

		-- The first valid claim wins, from another shark or the same one.
		mouthOn(b, (CalmSchool.fish(school, index, t)))
		check("a second shark's claim is too late", codeOf(claim(b, P.BITE, id, index, t)) == P.REJECTED)
		check("so is the same shark's", codeOf(claim(a, P.BITE, id, index, t)) == P.REJECTED)
	end)

	section("claims that fail", function()
		bucketFull()
		local school, index, id = findPrey(a, Growth.isWhole)
		local before = GrowthService.fraction(a)
		SharkService.teleport(a, FAR)
		check("out of reach is rejected", codeOf(claim(a, P.BITE, id, index, now())) == P.REJECTED)
		check("and the fish lives", CalmSchool.alive(school, index))

		mouthOn(a, (CalmSchool.fish(school, index, now())))
		check("an infinite time gets no answer", claim(a, P.BITE, id, index, math.huge) == nil)
		check("nor does NaN", claim(a, P.BITE, id, index, 0 / 0) == nil)
		check("nor a school that doesn't exist", claim(a, P.BITE, 60000, 1, now()) == nil)
		check("nor a fish that doesn't exist", claim(a, P.BITE, id, 60000, now()) == nil)
		check("nothing grew from any of that", GrowthService.fraction(a) == before)

		local big = findPrey(a, function(mode)
			return mode == "needs"
		end)
		if big then
			local _, bigIndex, bigId = findPrey(a, function(mode)
				return mode == "needs"
			end)
			local answer = claim(a, P.BITE, bigId, bigIndex, now())
			check("prey far above its class is too big", codeOf(answer) == P.TOO_BIG, codeOf(answer))
			check("the answer names the class it needs", answer and answer.value > 0, answer and answer.value)
		else
			print("INFO|nothing in this layout is too big for a shark at its base")
		end
	end)

	-- D7: a claim is judged from where it says the shark was, since by the time a stall lets it through the server has the
	-- shark somewhere else. It has to be somewhere the shark could have been.
	section("claims from a stall", function()
		bucketFull()
		GrowthService.setFraction(a, 0)
		local _, _, length = GrowthService.get(a)
		local maxSpeed = SharkService.maxSpeed(a)
		local look = Vector3.new(0, 0, -1)
		local function mouthAt(position: Vector3): CFrame
			return CFrame.lookAlong(position - look * C.MOUTH_AHEAD * length, look)
		end

		local school, index, id = findPrey(a, Growth.isWhole)
		local t = now() - 3
		local there = mouthAt((CalmSchool.fish(school, index, t)))
		local since = there.Position + Vector3.new(150, 0, 0)

		SharkService.teleport(a, CFrame.new(since))
		check(
			"from where the server has it now, it's out of reach",
			codeOf(claim(a, P.BITE, id, index, t)) == P.REJECTED
		)
		local answer = claim(a, P.BITE, id, index, t, there)
		check("from where the shark was when it bit, 3 s ago, it's eaten", codeOf(answer) == P.EATEN, codeOf(answer))

		bucketFull()
		GrowthService.setFraction(a, 0)
		local _, nextIndex, nextId = findPrey(a, Growth.isWhole)
		local nextSchool = FishService.byId[nextId]
		t = now()
		there = mouthAt((CalmSchool.fish(nextSchool, nextIndex, t)))
		local limit = maxSpeed * C.CLAIM_MAX_AGE
		SharkService.teleport(a, CFrame.new(there.Position + Vector3.new(limit + 5, 0, 0)))
		check(
			"further than its top speed could have taken it is rejected",
			codeOf(claim(a, P.BITE, nextId, nextIndex, t, there)) == P.REJECTED
		)
		SharkService.teleport(a, CFrame.new(there.Position))
		local nan, inf = 0 / 0, math.huge
		local function shaped(x, y, z, lx, ly, lz)
			table.clear(results)
			listeners.EatClaim(a, P.BITE, nextId, nextIndex, t, x, y, z, lx, ly, lz)
			return results[1] and results[1].code
		end
		local x, y, z, lx, ly, lz = frameArgs(there)
		check("a NaN position is rejected", shaped(nan, y, z, lx, ly, lz) == P.REJECTED)
		check("an infinite one is rejected", shaped(x, inf, z, lx, ly, lz) == P.REJECTED)
		check("a look of nothing is rejected", shaped(x, y, z, 0, 0, 0) == P.REJECTED)
		check("and the fish lives", CalmSchool.alive(nextSchool, nextIndex))

		-- Older than a claim can be, even from the right place.
		local old = now() - C.CLAIM_MAX_AGE - 0.5
		there = mouthAt((CalmSchool.fish(nextSchool, nextIndex, old)))
		SharkService.teleport(a, there)
		check(
			"a claim older than that is rejected",
			codeOf(claim(a, P.BITE, nextId, nextIndex, old, there)) == P.REJECTED
		)
		check("and the fish lives", CalmSchool.alive(nextSchool, nextIndex))

		-- Everything saved up through a stall lands at once: it costs what it did when it was made. The client can make
		-- 15 a second, so more than the bucket's burst, all arriving together.
		bucketFull()
		local first = FishService.byId[nextId]
		local middle = CalmSchool.fish(first, nextIndex, now())
		SharkService.teleport(a, CFrame.new(middle))
		local wanted = C.EAT_BURST + 25
		local start = now() - wanted / C.EATS_PER_SECOND
		local eaten, tried = 0, 0
		for skip = 0, 3000 do
			if tried == wanted then
				break
			end
			GrowthService.setFraction(a, 0)
			local fish, fishIndex, fishId = findPrey(a, Growth.isWhole, eaten + skip)
			if fish then
				local at = start + tried / C.EATS_PER_SECOND
				local spot = CalmSchool.fish(fish, fishIndex, at)
				if (spot - middle).Magnitude < 0.9 * limit then
					tried += 1
					if codeOf(claim(a, P.BITE, fishId, fishIndex, at, mouthAt(spot))) == P.EATEN then
						eaten += 1
					end
				end
			end
		end
		print(string.format("INFO|a stall's claims: %d eaten of %d", eaten, tried))
		check("there's enough prey within reach to try it", tried == wanted, tried)
		check("all of a stall's claims landing at once are eaten", eaten == tried, eaten)
		GrowthService.setFraction(a, 0)
	end)

	-- D7: a client can't reach back further than a claim can be.
	section("the rewind limit", function()
		bucketFull()
		local t = now()
		local chosen, chosenIndex, chosenId, then_
		for skip = 0, 200 do
			local school, index, id = findPrey(a, Growth.isWhole, skip)
			if not school then
				break
			end
			local past = CalmSchool.fish(school, index, t - 30)
			if (past - CalmSchool.fish(school, index, t)).Magnitude > 40 then
				chosen, chosenIndex, chosenId, then_ = school, index, id, past
				break
			end
		end
		check("a fish has swum well away in 30 s", chosen ~= nil)
		mouthOn(a, then_)
		check("a claim 30 s old is rejected", codeOf(claim(a, P.BITE, chosenId, chosenIndex, t - 30)) == P.REJECTED)
		check("and the fish lives", CalmSchool.alive(chosen, chosenIndex))

		-- A claim from the future is taken as now, so a fish can't be eaten where it's going to be.
		local ahead
		for seconds = 5, 60, 5 do
			local there = CalmSchool.fish(chosen, chosenIndex, t + seconds)
			if (there - CalmSchool.fish(chosen, chosenIndex, t)).Magnitude > 40 then
				ahead = t + seconds
				break
			end
		end
		check("a fish will have swum well away", ahead ~= nil)
		mouthOn(a, (CalmSchool.fish(chosen, chosenIndex, ahead)))
		check(
			"a claim from the future is rejected",
			codeOf(claim(a, P.BITE, chosenId, chosenIndex, ahead)) == P.REJECTED
		)
		check("and the fish lives", CalmSchool.alive(chosen, chosenIndex))
	end)

	section("the claim bucket", function()
		bucketFull()
		SharkService.teleport(a, FAR)
		local far, farIndex, farId = findPrey(a, Growth.isWhole)
		assert(far, "no prey")
		for _ = 1, C.EAT_BURST do
			claim(a, P.BITE, farId, farIndex, now())
		end
		local school, index, id = findPrey(a, Growth.isWhole, 1)
		mouthOn(a, (CalmSchool.fish(school, index, now())))
		local answer = claim(a, P.BITE, id, index, now())
		check("past the burst even a good claim is dropped", codeOf(answer) == P.REJECTED, codeOf(answer))
		check("and the fish lives", CalmSchool.alive(school, index))
		task.wait(0.2)
		mouthOn(a, (CalmSchool.fish(school, index, now())))
		answer = claim(a, P.BITE, id, index, now())
		check("0.2 s later the bucket has refilled enough", codeOf(answer) == P.EATEN, codeOf(answer))

		-- It goes by the claims' times, so lying about them must not refill it: going back and forward again gains nothing.
		bucketFull()
		SharkService.teleport(a, FAR)
		for _ = 1, C.EAT_BURST do
			claim(a, P.BITE, farId, farIndex, now())
		end
		local liar, liarIndex, liarId = findPrey(a, Growth.isWhole, 1)
		mouthOn(a, (CalmSchool.fish(liar, liarIndex, now())))
		claim(a, P.BITE, farId, farIndex, now() - 5)
		answer = claim(a, P.BITE, liarId, liarIndex, now())
		check("an old time doesn't refill the bucket", codeOf(answer) == P.REJECTED, codeOf(answer))
		check("and the fish lives", CalmSchool.alive(liar, liarIndex))
	end)

	-- Eaten fish come back, once no shark is near.
	section("fish coming back", function()
		bucketFull()
		local school, index, id = findPrey(a, Growth.isWhole)
		mouthOn(a, (CalmSchool.fish(school, index, now())))
		check("it's eaten", codeOf(claim(a, P.BITE, id, index, now())) == P.EATEN)
		local eaten = now()
		while now() - eaten < C.RESPAWN_TIME + C.RESPAWN_JITTER + 1 do
			mouthOn(a, (CalmSchool.fish(school, index, now())))
			task.wait(1)
		end
		check("it stays gone while a shark is near", not CalmSchool.alive(school, index))
		SharkService.teleport(a, FAR)
		SharkService.teleport(b, FAR)
		check(
			"it's back once none is",
			waitFor(function()
				return CalmSchool.alive(school, index)
			end, 7)
		)
	end)

	section("hunger", function()
		GrowthService.setFraction(a, 0.5)
		local model = SharkService.sharkOf(a)
		local grown = model:GetAttribute("Length")
		check("growing makes it longer", grown > MovementConfig.REFERENCE_LENGTH, grown)
		task.wait(C.HUNGER_DELAY - 1)
		check("it isn't hungry straight away", model:GetAttribute("Hungry") == false)
		check(
			"it's hungry after the delay",
			waitFor(function()
				return model:GetAttribute("Hungry") == true
			end, 2)
		)
		local before = GrowthService.fraction(a)
		task.wait(5)
		check("hunger burns growth", GrowthService.fraction(a) < before, GrowthService.fraction(a))
		check(
			"it burns all the way back",
			waitFor(function()
				return GrowthService.fraction(a) == 0
			end, C.HUNGER_TIME),
			GrowthService.fraction(a)
		)
		check(
			"then it's no longer hungry",
			waitFor(function()
				return model:GetAttribute("Hungry") == false
			end, 1)
		)
		check(
			"and back at its base length",
			math.abs(model:GetAttribute("Length") - MovementConfig.REFERENCE_LENGTH) < 1e-6
		)
	end)

	section("a fight", function()
		bucketFull()
		local school, index, id, mode = findPrey(a, function(mode)
			return mode == "tussle"
		end)
		check("there's something to fight", school ~= nil)
		print("INFO|fight prey=" .. school.record.species .. " mode=" .. mode)
		local before = GrowthService.fraction(a)
		mouthOn(a, (CalmSchool.fish(school, index, now())))
		local answer = claim(a, P.BITE, id, index, now())
		check("biting it grabs it", codeOf(answer) == P.GRABBED, codeOf(answer))
		local wound = answer and answer.value
		check("it's out of its school", not CalmSchool.alive(school, index))
		check("the shark is holding it", WoundService.isHolding(a))

		table.clear(results)
		local finished = false
		local tears = 0
		local started = now()
		while now() - started < 150 and not finished do
			for _, result in results do
				if result.player == a then
					if result.code == P.TORE then
						tears += 1
					elseif result.code == P.FINISHED then
						finished = true
					end
				end
			end
			table.clear(results)
			if not finished and not WoundService.isHolding(a) then
				local here
				for _, w in WoundService.summary() do
					if w.id == wound then
						here = w
					end
				end
				if not here then
					break
				end
				-- On what's left of it, as a player steers to it: a fight goes by its real body.
				mouthOn(a, Vector3.new(here.bx, here.by, here.bz))
				listeners.EatClaim(a, P.BITE_WOUNDED, wound, 0, now(), frameArgs(root(a).CFrame))
			end
			task.wait(0.25)
		end
		print(string.format("INFO|fight took %.1f s, %d tears", now() - started, tears))
		check("a hold ends in a tear", tears >= 1, tears)
		check("the fight ends with it eaten", finished)
		check("feeding on it grew the shark", GrowthService.fraction(a) > before, GrowthService.fraction(a))
		check("nothing's held at the end", not WoundService.isHolding(a))
	end)

	-- A school of a kind that flees, which a shark could eat, not scattered lately: its id and a live fish of it.
	local function fleeing(player: Player, skip: number?)
		local body, _, length, class = GrowthService.get(player)
		local volume = body.baseMass * (length / body.baseLength) ^ 3
		local left = skip or 0
		for id = 1, #FishService.records do
			local school = FishService.byId[id]
			local prey = school and C.PREY[school.record.species]
			if
				prey
				and FishConfig.temper(school.record.species) == "flee"
				and now() - school.scatterAt > FishConfig.SCATTER_COOLDOWN
			then
				local mode, gap = Growth.eatMode(length, volume, class, school.species.length, prey)
				if mode ~= "ignore" and mode ~= "needs" and gap < C.UNFAZED_GAP then
					for index = 1, school.count do
						if CalmSchool.alive(school, index) then
							if left == 0 then
								return school, index, id, mode
							end
							left -= 1
							break
						end
					end
				end
			end
		end
		return nil
	end
	local function scatterOf(id: number)
		for _, s in scatters do
			if s.id == id then
				return s
			end
		end
		return nil
	end

	section("a school that flees", function()
		bucketFull()
		SharkService.teleport(b, FAR)
		GrowthService.setFraction(a, 0)
		local school, index, id = fleeing(a)
		check("there's a school that flees", school ~= nil)
		print("INFO|fleeing school=" .. school.record.species)
		local _, _, length = GrowthService.get(a)
		local sense = FishConfig.SCATTER_SENSE * length + FishConfig.SCATTER_SENSE_MIN
		local t = now()
		local later = t + 1.6
		local unscattered = CalmSchool.fish(school, index, later)
		table.clear(scatters)
		-- The mouth a little way off its fish: near enough to be seen coming, too far to bite.
		local mouth = CalmSchool.fish(school, index, t) + Vector3.new(0.4 * sense, 0, 0)
		mouthOn(a, mouth)
		local fired = waitFor(function()
			return scatterOf(id)
		end, 1)
		check("a shark coming near scatters it", fired ~= nil)
		check("from a moment on, so the news gets there first", fired and fired.at > t, fired and fired.at - t)
		task.wait(math.max(later - now(), 0))
		local scattered = CalmSchool.fish(school, index, later)
		check("its fish dart away from the shark", (scattered - mouth).Magnitude > (unscattered - mouth).Magnitude)
		check("sideways", math.abs(scattered.Y - unscattered.Y) < 1e-6, scattered.Y - unscattered.Y)
		table.clear(scatters)
		task.wait(1)
		check("not again straight away", scatterOf(id) == nil)
		SharkService.teleport(a, FAR)

		-- Eating one scatters the rest at once.
		bucketFull()
		local other, otherIndex, otherId, mode = fleeing(a)
		if other and Growth.isWhole(mode) then
			table.clear(scatters)
			mouthOn(a, (CalmSchool.fish(other, otherIndex, now())))
			check("one of it is eaten", codeOf(claim(a, P.BITE, otherId, otherIndex, now())) == P.EATEN)
			check("and the rest scatter", scatterOf(otherId) ~= nil)
		else
			print("INFO|no school that flees here goes down whole")
		end
		SharkService.teleport(a, FAR)
	end)

	section("what fights back", function()
		bucketFull()
		task.wait(C.SPAWN_SAFE)
		GrowthService.setFraction(a, 0.3)
		-- An NPC shark if there's one to fight, else anything that fights back.
		local school, index, id
		for skip = 0, 600 do
			local s, i, sid = findPrey(a, function(mode)
				return mode == "tussle"
			end, skip)
			if not s then
				break
			end
			if FishConfig.temper(s.record.species) == "fight" then
				if not school or s.species.meshFrom == "SharkMeshes" then
					school, index, id = s, i, sid
				end
				if s.species.meshFrom == "SharkMeshes" then
					break
				end
			end
		end
		check("there's something to fight that fights back", school ~= nil)
		if not school then
			return
		end
		local species = school.record.species
		local body, _, length, class = GrowthService.get(a)
		local _, gap = Growth.eatMode(
			length,
			body.baseMass * (length / body.baseLength) ^ 3,
			class,
			school.species.length,
			C.PREY[species]
		)
		print("INFO|fighter=" .. species .. " gap=" .. gap)
		mouthOn(a, (CalmSchool.fish(school, index, now())))
		local answer = claim(a, P.BITE, id, index, now())
		check("biting it grabs it", codeOf(answer) == P.GRABBED, codeOf(answer))
		local wound = answer and answer.value
		local fightFrom = now()
		woundSends[wound or 0] = 0
		local function hit(): any
			for _, result in results do
				if result.player == a and (result.code == P.HURT or result.code == P.KILLED) then
					return result
				end
			end
			return nil
		end
		table.clear(results)
		table.clear(grips)
		-- The shark holds still. Torn and thrown off, it swims off, comes back and takes hold of the shark, as a shark takes
		-- hold of what it bites. (The tear fed the shark first.)
		local function gripOf(seconds: boolean): any
			for _, g in grips do
				if
					g.victim == a.UserId
					and g.kind == P.GRIP_CREATURE
					and g.id == wound
					and (g.seconds > 0) == seconds
				then
					return g
				end
			end
			return nil
		end
		local peak = 0
		-- Charging, it turns no faster than its handling (Tug.handling: a player's shark its length's, less): its heading
		-- every frame, while it's charging and free.
		local turnMost, charged = 0, 0
		local lastDir: Vector3? = nil
		local lastAt = 0
		local sampling = RunService.Heartbeat:Connect(function()
			for _, w in WoundService.summary() do
				if w.id == wound then
					local d = Vector3.new(w.dx, w.dy, w.dz)
					local t = now()
					if w.mood == "charge" and w.grip == 0 and w.holder == 0 then
						if lastDir and t > lastAt then
							local angle = math.acos(math.clamp(lastDir:Dot(d), -1, 1))
							turnMost = math.max(turnMost, angle / (t - lastAt))
							charged += 1
						end
						lastDir, lastAt = d, t
					else
						lastDir = nil
					end
				end
			end
		end)
		local took = waitFor(function()
			peak = math.max(peak, GrowthService.fraction(a))
			return gripOf(true)
		end, 20)
		sampling:Disconnect()
		local handlingTurn = Tug.handling(school.species.length)
		print(
			string.format(
				"INFO|charging: turned at most %.2f rad/s over %d frames (its handling %.2f)",
				turnMost,
				charged,
				handlingTurn
			)
		)
		check(
			"charging, it turns no faster than its handling",
			charged > 10 and turnMost <= handlingTurn * 1.05,
			string.format("%.2f rad/s over %d frames, handling %.2f", turnMost, charged, handlingTurn)
		)
		check("it comes back and takes hold of the shark", took ~= nil)
		if took then
			check("on the shark's body", took.point.Magnitude < length, took.point)
			check("for as long as a bite holds on", took.seconds >= 0.5 and took.seconds <= 2, took.seconds)
			-- In its jaws, the shark can't bite it back, as what a shark holds can't bite it (no teleport: that lets go), once
			-- the grace for a client the news hadn't reached is past.
			task.wait(math.max(took.at + C.GRIP_GRACE + 0.05 - now(), 0))
			local here
			for _, w in WoundService.summary() do
				if w.id == wound then
					here = w
				end
			end
			check("the server has it on the shark", here and here.grip == a.UserId, here and here.grip)
			if here then
				local look = Vector3.new(0, 0, -1)
				local at = Vector3.new(here.x, here.y, here.z)
				local answer =
					claim(a, P.BITE_WOUNDED, wound, 0, now(), CFrame.lookAlong(at - look * 0.4 * length, look))
				check("held, the shark can't bite it back", codeOf(answer) == P.REJECTED, codeOf(answer))
			end
		end
		local first = waitFor(function()
			local found = hit()
			if not found then
				peak = math.max(peak, GrowthService.fraction(a))
			end
			return found
		end, 20)
		check("then a piece comes away: it bites", first ~= nil)
		local tore = false
		for _, result in results do
			if result.player == a and result.code == P.GRIP_TORE then
				tore = true
			end
		end
		check("and the shark's thrown off", tore)
		local letGo = gripOf(false)
		check(
			"it held on as long as it said",
			took and letGo and letGo.at - took.at >= took.seconds - 0.15,
			took and letGo and string.format("%.2f s of %.2f", letGo.at - took.at, took.seconds)
		)
		-- By its hunter kind if it's one (an attack sub), else by its species.
		local named = HunterConfig.INDEX[species] or (P.NAME_SPECIES + FishConfig.INDEX[species])
		check("the shark's told what bit it", first and first.b == named, first and first.b)
		check(
			"it took growth",
			GrowthService.fraction(a) < peak - 0.5 * C.FIGHT_DAMAGE[1],
			string.format("%.3f after, %.3f before", GrowthService.fraction(a), peak)
		)
		-- At its base, an equal's bite can't kill it; a bigger one's can.
		GrowthService.setFraction(a, 0)
		table.clear(results)
		local second = waitFor(hit, 15)
		check("it bites again", second ~= nil)
		if gap < C.FIGHT_LETHAL_GAP then
			check("an equal can't kill a shark at its base", second and second.code == P.HURT, second and second.code)
		else
			check("something bigger can", second and second.code == P.KILLED, second and second.code)
		end
		local calmed = waitFor(function()
			for _, w in WoundService.summary() do
				if w.id == wound then
					return w.angry == 0
				end
			end
			return true -- gone: healed or eaten
		end, C.FIGHT_TIME + 5)
		check("it gives up in time", calmed)
		local seconds = now() - fightFrom
		print(
			string.format(
				"INFO|fighting back: %d Wounded records in %.1f s, %.1f a second",
				woundSends[wound or 0] or 0,
				seconds,
				(woundSends[wound or 0] or 0) / seconds
			)
		)
		SharkService.teleport(a, FAR)
	end)

	section("hits and death", function()
		SharkService.teleport(a, FAR)
		GrowthService.setFraction(a, 0)
		task.wait(C.SPAWN_SAFE + 0.5)
		GrowthService.setFraction(a, 0.5)
		local before = GrowthService.fraction(a)
		table.clear(results)
		check("a hit lands", GrowthService.hurt(a, 0.1, "barracuda") == "hurt")
		check("it takes growth", GrowthService.fraction(a) < before, GrowthService.fraction(a))
		check("the shark's told", results[#results] and results[#results].code == P.HURT)
		table.clear(results)
		check("a hit bigger than what's left kills", GrowthService.hurt(a, 2, "barracuda") == "killed")
		check("the shark's told", results[1] and results[1].code == P.KILLED)
		check("it's back at no growth", GrowthService.fraction(a) == 0, GrowthService.fraction(a))
		check(
			"and back at the start",
			(root(a).Position - MovementConfig.SPAWN_CFRAME.Position).Magnitude < 1,
			root(a).Position
		)
		check("and safe for a moment", GrowthService.hurt(a, 0.1, "barracuda") == "safe")
	end)

	section("hunters", function()
		task.wait(C.SPAWN_SAFE + 0.5)
		SharkService.teleport(a, FAR)
		GrowthService.setFraction(a, 0.9)
		check(
			"heat sends hunters after a grown shark",
			waitFor(function()
				return HunterService.count(a) > 0
			end, 15),
			HunterService.count(a)
		)
		table.clear(results)
		table.clear(grips)
		local started = now()
		local hurt = waitFor(function()
			GrowthService.setFraction(a, 0.9)
			for _, result in results do
				if result.player == a and result.code == P.HURT then
					return result
				end
			end
			return nil
		end, 120)
		print(string.format("INFO|first hunter's bite after %.1f s", now() - started))
		check("a hunter reaches a shark that holds still and bites", hurt ~= nil)
		-- What hit it: a barracuda bites as a shark bites, and a sub rams (the section after this one).
		local hitBy = if hurt then HunterConfig.ORDER[hurt.b] else nil
		print("INFO|hit by " .. tostring(hitBy))
		if hitBy and HunterConfig.KINDS[hitBy].grips then
			-- As a shark bites: it took hold first, held on, then a piece came away and the shark was thrown off.
			local took, letGo
			for _, g in grips do
				if g.victim == a.UserId and g.kind == P.GRIP_HUNTER then
					if g.seconds > 0 and not took then
						took = g
					elseif g.seconds == 0 and took and not letGo then
						letGo = g
					end
				end
			end
			check("it took hold of the shark first", took ~= nil)
			check(
				"and held on as long as it said",
				took and letGo and letGo.at - took.at >= took.seconds - 0.1,
				took and letGo and string.format("%.2f s of %.2f", letGo.at - took.at, took.seconds)
			)
			local torn = false
			for _, result in results do
				if result.player == a and result.code == P.GRIP_TORE and result.a == P.GRIP_HUNTER then
					torn = true
				end
			end
			check("then threw it off", torn)
		end

		bucketFull()
		local kind, position, id
		for candidate = 1, 65535 do -- a hunter's id packs its kind and slot (HunterCodec.id)
			kind, position = HunterService.peek(candidate, now())
			if kind then
				id = candidate
				break
			end
		end
		check("a hunter can be looked up", id ~= nil)
		if id then
			mouthOn(a, position)
			local answer = claim(a, P.BITE_HUNTER, id, 0, now())
			local code = codeOf(answer)
			print("INFO|bit hunter kind=" .. kind .. " code=" .. tostring(code))
			if C.PREY[kind].vehicle then
				-- a sub is a vehicle: never bitten, only rammed (since 2026-11-13; below)
				check("biting a hunting sub is refused: it's rammed, not bitten", code == P.REJECTED, code)
			else
				check(
					"biting a hunter in reach is answered by its size",
					code == P.HUNTER_KILLED or code == P.GRABBED or code == P.TOO_BIG,
					code
				)
			end
		end
	end)

	-- Ramming a hunting sub (wiki/systems/destruction.md, Vehicles; the user, 2026-11-13: "Sharks wouldnt be biting
	-- vehicles, they'd need speed and heaviness to ram and destroy them"): a crash hard enough breaks it, its hunt is
	-- over, and it's a wreck where it was, which no school takes back.
	section("ramming a hunting sub", function()
		local BP = BreakProtocol
		HunterService.clear()
		SharkService.teleport(a, FAR)
		GrowthService.setFraction(a, 1)
		task.wait(0.3)
		check("a mini-sub is sent by name", HunterService.spawnNow(a, "mini-sub"))
		local id, position
		waitFor(function()
			for candidate = 1, 65535 do
				local kind, at = HunterService.peek(candidate, now())
				if kind == "mini-sub" then
					id, position = candidate, at
					return true
				end
			end
			return nil
		end, 5)
		check("it can be looked up", id ~= nil)
		if not id then
			return
		end
		local function send(kind, thing, t, point, way, speed)
			table.clear(breakResults)
			local wx, wy, wz = Break.way(way)
			listeners.BreakClaim(a, kind, thing, 0, t, point.X, point.Y, point.Z, wx, wy, wz, speed)
			for _, result in breakResults do
				if result.player == a then
					return result
				end
			end
			return nil
		end
		local north = Vector3.new(0, 0, -1)
		local t = now()
		local _, at = HunterService.peek(id, t)
		SharkService.teleport(a, CFrame.lookAlong(at + Vector3.new(0, 0, 4), north))
		local slow = send(BP.RAM_HUNTER, id, t, at, north, 1)
		check("a crash too slow is refused", codeOf(slow) == BP.HUNTER_REFUSED and HunterService.peek(id, now()) ~= nil)
		local off = send(BP.RAM_HUNTER, id, t, at + Vector3.new(0, 80, 0), north, 1e6)
		check("so is one from off it", codeOf(off) == BP.HUNTER_REFUSED)
		local none = send(BP.RAM_HUNTER, 60000, t, at, north, 1e6)
		check("and one on a hunter that isn't there", codeOf(none) == BP.HUNTER_REFUSED)
		table.clear(wrecks)
		t = now()
		_, at = HunterService.peek(id, t)
		local hit = send(BP.RAM_HUNTER, id, t, at, north, 1e6)
		local wreck = nil
		for _, object in BreakService.objects do
			if object.wreck and object.wreck.school == 0 and object.kind == "mini-sub" then
				wreck = object
			end
		end
		check(
			"a grown shark's dash wrecks a hunting mini-sub",
			codeOf(hit) == BP.BROKE and wreck ~= nil,
			hit and hit.code
		)
		check("its hunt is over", HunterService.peek(id, now()) == nil)
		check(
			"everyone hears of its wreck, from no school",
			#wrecks == 1
				and wrecks[1].school == 0
				and wrecks[1].index == 0
				and wrecks[1].species == FishConfig.INDEX["mini-sub"],
			#wrecks
		)
		if wreck then
			-- With nothing a shark near, it goes in time like any wreck, and nothing comes back.
			check("it comes back to no school", wreck.wreck.school == 0)
		end
		HunterService.clear()
	end)

	-- Gathering the map's loose prop parts into things (wiki/systems/destruction.md, Prefabricating).
	section("gathering props", function()
		local world = Instance.new("Folder")
		local props = Instance.new("Folder")
		props.Name = "Props"
		props.Parent = world
		local function folder(kind: string): Folder
			local f = Instance.new("Folder")
			f.Name = kind
			f.Parent = props
			return f
		end
		local function part(parent: Instance, x: number, z: number, prop: number?)
			local p = Instance.new("Part")
			p.Anchored = true
			p.Size = Vector3.new(1, 1, 1)
			p.Position = Vector3.new(x, 0, z)
			if prop then
				p:SetAttribute("Prop", prop)
			end
			p.Parent = parent
		end
		-- Three clams of three parts each, 200 studs apart, handed over one part of each in turn, as a place opened
		-- from Roblox hands them: tagged, each still comes out whole.
		local clams = folder("clam")
		for i = 1, 3 do
			for prop = 1, 3 do
				part(clams, prop * 200 + i, 0, prop)
			end
		end
		-- Two sponges with no tags, each one's parts together, as a place opened from a file hands them: told by
		-- the order, the second starting with the first part further than the kind's link from the first's.
		local sponges = folder("sponge")
		for prop = 1, 2 do
			for i = 1, 4 do
				part(sponges, prop * 100 + i, 0, nil)
			end
		end
		-- The same clams handed over in turn with no tags: three wrong things, each 400 studs wide.
		local mixed = Instance.new("Folder")
		local mixedProps = Instance.new("Folder")
		mixedProps.Name = "Props"
		mixedProps.Parent = mixed
		local loose = Instance.new("Folder")
		loose.Name = "clam"
		loose.Parent = mixedProps
		for i = 1, 3 do
			for prop = 1, 3 do
				part(loose, prop * 200 + i, 0, nil)
			end
		end

		-- A kind that doesn't break and a part of the town, both tagged as the builder tags them: nothing reads those
		-- tags, and they're taken off too.
		part(folder("kelp"), 900, 0, 1)
		local town = Instance.new("Folder")
		town.Name = "Town"
		town.Parent = world
		part(town, 950, 0, 1)
		local made, byOrder = BreakPrefab.adopt(world)
		local stillTagged = 0
		for _, d in world:GetDescendants() do
			if d:IsA("BasePart") and d:GetAttribute("Prop") ~= nil then
				stillTagged += 1
			end
		end
		check("no part keeps its Prop tag once its prop is gathered", stillTagged == 0, stillTagged)
		local function widths(f: Instance): { number }
			local out = {}
			for _, model in f:GetChildren() do
				if model:IsA("Model") and model:GetAttribute("Break") == f.Name then
					local low, high, n = math.huge, -math.huge, 0
					for _, p in model:GetChildren() do
						if p:IsA("BasePart") then
							low, high, n = math.min(low, p.Position.X), math.max(high, p.Position.X), n + 1
						end
					end
					table.insert(out, if n == 0 then -1 else high - low)
				end
			end
			return out
		end
		local clamWidths, spongeWidths = widths(clams), widths(sponges)
		check(
			"five props are gathered, two of them by the order of their parts",
			made == 5 and byOrder == 2,
			`made {made}, by order {byOrder}`
		)
		check(
			"tagged parts handed over in any order make whole props",
			#clamWidths == 3 and math.max(table.unpack(clamWidths)) <= 2,
			table.concat(clamWidths, " ")
		)
		check(
			"untagged parts in build order make whole props",
			#spongeWidths == 2 and math.max(table.unpack(spongeWidths)) <= 3,
			table.concat(spongeWidths, " ")
		)
		local mixedMade, mixedByOrder = BreakPrefab.adopt(mixed)
		local mixedWidths = widths(loose)
		check(
			"untagged parts out of build order come out as parts of several props, which is why a map is tagged",
			mixedMade == 3 and mixedByOrder == 3 and math.min(table.unpack(mixedWidths)) >= 399,
			table.concat(mixedWidths, " ")
		)
		world:Destroy()
		mixed:Destroy()
	end)

	-- Breaking things (wiki/systems/destruction.md): crashes and loose pieces, as Breaking.luau claims them.
	section("breaking things", function()
		local B, BP = BreakConfig, BreakProtocol
		local c = join("Cy", 103)
		local body, _, length = GrowthService.get(c)
		local swim = SwimStep.stats(length, body.baseLength).swimSpeed
		local north = Vector3.new(0, 0, -1)
		local hoops, crate = {}, nil
		for _, object in BreakService.objects do
			if object.kind == "hoop" then
				table.insert(hoops, object)
			elseif object.kind == "crate" and not crate then
				crate = object
			end
		end
		table.sort(hoops, function(x, y)
			return x.id < y.id
		end)
		check("the dev world's hoops and crates have records", #hoops == 9 and crate ~= nil, #hoops)
		local hoop = hoops[1]
		local share = 0
		for _, piece in hoop.pieces do
			share += piece.share
		end
		check(
			"a hoop is 14 pieces, a crate stack 8, their shares adding up to 1",
			hoop.count == 14 and crate.count == 8 and math.abs(share - 1) < 1e-6,
			hoop.count .. " " .. crate.count .. " " .. share
		)
		check(
			"each thing's Model says which it is",
			(function()
				for _, model in game:GetService("CollectionService"):GetTagged("Breakable") do
					if model:GetAttribute("BreakId") == hoop.id then
						return model:GetAttribute("Break") == "hoop" and model:GetAttribute("BreakFloor") == hoop.floorY
					end
				end
				return false
			end)()
		)

		-- Sends a break claim and returns what the server answered this player with.
		local function send(player, kind, thing, piece, t, point, way, speed)
			table.clear(breakResults)
			local wx, wy, wz = Break.way(way)
			listeners.BreakClaim(player, kind, thing, piece, t, point.X, point.Y, point.Z, wx, wy, wz, speed)
			for _, result in breakResults do
				if result.player == player then
					return result
				end
			end
			return nil
		end
		-- The shark's nose on the south side of a thing's first piece, as it would be swimming north into it.
		local function noseOn(player, object)
			local point = object.pieces[1].centre + Vector3.new(0, 0, 1.2)
			SharkService.teleport(player, CFrame.lookAlong(point + Vector3.new(0, 0, B.NOSE_AHEAD * length), north))
			return point
		end
		local point = noseOn(c, hoop)

		check(
			"a crash too slow to break anything is refused",
			codeOf(send(c, BP.RAM, hoop.id, 0, now(), point, north, 0.3 * swim)) == BP.REJECTED
		)
		check(
			"so is one too soft for the thing",
			codeOf(send(c, BP.RAM, hoop.id, 0, now(), point, north, 0.6 * swim)) == BP.REJECTED
		)
		check(
			"and one from off the thing",
			codeOf(send(c, BP.RAM, hoop.id, 0, now(), point + Vector3.new(0, 40, 0), north, swim)) == BP.REJECTED
		)
		check(
			"and one on a thing that isn't there",
			codeOf(send(c, BP.RAM, 60000, 0, now(), point, north, swim)) == BP.REJECTED
		)
		check(
			"and one from where the shark couldn't be",
			codeOf(
				send(c, BP.RAM, hoops[9].id, 0, now(), hoops[9].pieces[1].centre + Vector3.new(4000, 0, 0), north, swim)
			) == BP.REJECTED
		)
		check(
			"and one too old",
			codeOf(send(c, BP.RAM, hoop.id, 0, now() - C.CLAIM_MAX_AGE - 1, point, north, swim)) == BP.REJECTED
		)
		check(
			"a claim that isn't a number is dropped",
			send(c, BP.RAM, hoop.id, 0, 0 / 0, point, north, swim) == nil
				and send(c, BP.RAM, hoop.id, 0, now(), point, north, math.huge) == nil
		)
		check("none of that broke it", hoop.standing == hoop.full and hoop.loose == 0)

		-- Most of a swim: a little under a quarter of what a hoop takes, so 4 of its 14 blocks, those in the shark's way
		-- first (since 2026-11-13): with every block in its way off it goes through the gap it made, keeping some speed,
		-- and the rest of the ring, afloat, stays as its biggest joined part.
		table.clear(brokes)
		local t0 = now()
		local hit = send(c, BP.RAM, hoop.id, 0, t0, point, north, 0.8 * swim)
		check(
			"a swim knocks the hoop's blocks in its way off and goes through the gap",
			codeOf(hit) == BP.BROKE and hit.piece == 4 and hit.value > B.THROUGH_KEEP_MIN - 1e-6 and hit.value < 1,
			hit and (hit.code .. " " .. hit.piece .. " " .. hit.value)
		)
		check(
			"the rest stand, and the pieces lie loose",
			Break.count(hoop.standing) == 10
				and Break.count(hoop.loose) == 4
				and bit32.band(hoop.standing, hoop.loose) == 0
		)
		check("the piece the nose met is one of them", Break.has(hoop.loose, 1))
		check(
			"everyone's told once",
			#brokes == 1
				and brokes[1].to == nil
				and brokes[1].thing == hoop.id
				and brokes[1].standing == hoop.standing
				and brokes[1].off == hoop.loose
				and brokes[1].by == 103,
			#brokes
		)

		-- A fresh piece can't be eaten at once; then it goes down from where it has flown to, and not twice.
		local function mouthOnPiece(player, object, i)
			local where = Break.pieceAt(object.batchOf[i], i, object.pieces[i], object.def.float, object.floorY, now())
			local frame = CFrame.lookAlong(where - north * (C.MOUTH_AHEAD * length), north)
			SharkService.teleport(player, frame)
			return frame.Position
		end
		local at = mouthOnPiece(c, hoop, 1)
		check(
			"a piece just knocked off isn't eaten yet",
			codeOf(send(c, BP.EAT, hoop.id, 1, t0 + 0.5 * B.PIECE_GRACE, at, north, 0)) == BP.PIECE_REFUSED
		)
		task.wait(1)
		check(
			"nor from out of reach",
			codeOf(send(c, BP.EAT, hoop.id, 1, now(), mouthOnPiece(c, hoop, 1) + Vector3.new(0, 0, 30), north, 0))
				== BP.PIECE_REFUSED
		)
		check(
			"nor is a piece still standing",
			(function()
				for i = 1, hoop.count do
					if Break.has(hoop.standing, i) then
						return codeOf(send(c, BP.EAT, hoop.id, i, now(), root(c).Position, north, 0))
							== BP.PIECE_REFUSED
					end
				end
				return false
			end)()
		)
		table.clear(piecesGone)
		local before = GrowthService.fraction(c)
		local ate = send(c, BP.EAT, hoop.id, 1, now(), mouthOnPiece(c, hoop, 1), north, 0)
		check(
			"a loose piece in the mouth is eaten",
			codeOf(ate) == BP.PIECE_EATEN and ate.piece == 1 and ate.value > 0,
			ate and (ate.code .. " " .. ate.value)
		)
		check(
			"it feeds the shark its share of the hoop",
			GrowthService.fraction(c) > before and math.abs(GrowthService.fraction(c) - before - ate.value) < 1e-6
		)
		check(
			"everyone's told it's gone",
			#piecesGone == 1
				and piecesGone[1].thing == hoop.id
				and piecesGone[1].loose == hoop.loose
				and piecesGone[1].eater == 103
				and not Break.has(hoop.loose, 1)
		)
		check(
			"it can't be eaten twice",
			codeOf(send(c, BP.EAT, hoop.id, 1, now(), root(c).Position, north, 0)) == BP.PIECE_REFUSED
		)

		-- A dash goes through a whole hoop. A claimed speed past the shark's top speed counts as its top speed.
		body, _, length = GrowthService.get(c)
		local volume = body.baseMass * (length / body.baseLength) ^ 3
		point = noseOn(c, hoops[2])
		hit = send(c, BP.RAM, hoops[2].id, 0, now(), point, north, 1e6)
		local top = SharkService.maxSpeed(c)
		local _, _, _, keep = Break.hit(hoops[2].def, hoops[2].pieces, hoops[2].full, Break.impact(volume, top), point)
		check(
			"a dash goes through a whole hoop, keeping some of its speed",
			codeOf(hit) == BP.BROKE
				and hit.piece == 14
				and hoops[2].standing == 0
				and math.abs(hit.value - keep) < 1e-4
				and keep > B.THROUGH_KEEP_MIN
				and keep < 1,
			hit and (hit.code .. " " .. hit.piece .. " " .. hit.value .. " " .. keep)
		)

		-- Every piece of it eaten by one shark is a whole one.
		task.wait(B.PIECE_GRACE + 0.2)
		local whole, gained = nil, 0
		for i = 1, hoops[2].count do
			table.clear(breakResults)
			local wx, wy, wz = Break.way(north)
			local from = mouthOnPiece(c, hoops[2], i)
			listeners.BreakClaim(c, BP.EAT, hoops[2].id, i, now(), from.X, from.Y, from.Z, wx, wy, wz, 0)
			for _, result in breakResults do
				if result.code == BP.PIECE_EATEN then
					gained += result.value
				elseif result.code == BP.WHOLE then
					whole = result
				end
			end
			task.wait(0.1)
		end
		check(
			"eating every piece of a thing is a whole one",
			whole ~= nil
				and whole.piece == B.INDEX.hoop
				and math.abs(whole.value - gained) < 1e-5
				and hoops[2].loose == 0,
			whole and whole.value
		)

		-- Pieces shared between two sharks are nobody's whole one.
		point = noseOn(c, hoops[3])
		send(c, BP.RAM, hoops[3].id, 0, now(), point, north, 1e6)
		task.wait(B.PIECE_GRACE + 0.2)
		local wholes = 0
		for i = 1, hoops[3].count do
			local eater = if i == 1 then a else c
			local _, _, eaterLength = GrowthService.get(eater)
			local where =
				Break.pieceAt(hoops[3].batchOf[i], i, hoops[3].pieces[i], hoops[3].def.float, hoops[3].floorY, now())
			local frame = CFrame.lookAlong(where - north * (C.MOUTH_AHEAD * eaterLength), north)
			SharkService.teleport(eater, frame)
			table.clear(breakResults)
			local wx, wy, wz = Break.way(north)
			listeners.BreakClaim(eater, BP.EAT, hoops[3].id, i, now(), frame.X, frame.Y, frame.Z, wx, wy, wz, 0)
			for _, result in breakResults do
				if result.code == BP.WHOLE then
					wholes += 1
				end
			end
			task.wait(0.1)
		end
		check(
			"pieces shared between two sharks are nobody's whole one",
			hoops[3].loose == 0 and wholes == 0,
			hoops[3].loose .. " " .. wholes
		)

		-- A joiner is told what's broken: each broken thing's standing pieces, and its loose ones as they were knocked off.
		table.clear(brokes)
		local d = join("Di", 104)
		local told = {}
		for _, sent in brokes do
			if sent.to == d then
				told[sent.thing] = sent
			end
		end
		check(
			"a joiner is told what's broken",
			told[hoop.id] ~= nil
				and told[hoop.id].standing == hoop.standing
				and told[hoop.id].off == hoop.loose
				and told[hoops[2].id] ~= nil
				and told[hoops[2].id].standing == 0
				and told[hoops[2].id].off == 0
				and told[hoops[4].id] == nil
		)
		d:Kick("done")

		-- Whole again: not while a shark is near, and once none is.
		SharkService.teleport(c, CFrame.new(hoop.centre + Vector3.new(0, 0, 20)))
		task.wait(B.REPAIR_TIME + B.REPAIR_JITTER + 3)
		check("a broken thing isn't put back while a shark is near", hoop.standing ~= hoop.full)
		check("its loose pieces are gone by then", hoop.loose == 0)
		for _, player in { a, b, c } do
			SharkService.teleport(player, FAR)
		end
		table.clear(brokes)
		task.wait(B.REPAIR_RETRY + 2)
		check("with no shark near it's whole again", hoop.standing == hoop.full and hoops[2].standing == hoops[2].full)
		check(
			"and everyone's told",
			(function()
				for _, sent in brokes do
					if sent.thing == hoop.id and sent.standing == hoop.full and sent.off == 0 and sent.to == nil then
						return true
					end
				end
				return false
			end)(),
			#brokes
		)
		c:Kick("done")
	end)

	-- Breaking vehicles (wiki/systems/destruction.md, Vehicles): a crash into one in a school makes it a wreck.
	-- Nothing swims through the world (wiki/systems/fish-simulation.md, Out of the world; wiki/systems/hunters.md).
	section("nothing through the world", function()
		local world = workspace:FindFirstChild("DevWorld")
		check("the dev world is the world", world ~= nil)
		local function wallAt(centre: Vector3, size: Vector3): Part
			local wall = Instance.new("Part")
			wall.Name = "TestWall"
			wall.Anchored = true
			wall.Size = size
			wall.CFrame = CFrame.new(centre)
			wall.Parent = world
			return wall
		end

		-- Every school the world was laid out with, looked at all the way round its lap.
		local inside, looked = 0, 0
		for _, school in FishService.schools do
			local a, b = FishService.clipping(school, 16)
			inside += a
			looked += b
			if a > 0 then
				local r = school.record
				print(
					string.format(
						"INFO|in the world: school %d, %s, %d of %d looks, middle %s, radii %.0f %.0f, spawned %.0f s ago",
						r.id,
						r.species,
						a,
						b,
						tostring(r.center),
						r.radiusX,
						r.radiusZ,
						now() - r.spawnTime
					)
				)
			end
		end
		print(
			string.format(
				"INFO|%d looks at %d schools round their laps: %d in the world",
				looked,
				#FishService.schools,
				inside
			)
		)
		check("no school laid out passes through the world", looked > 0 and inside == 0, inside .. " of " .. looked)

		-- A wall put across a school's lap is seen: so that look would have caught one.
		local some
		for _, school in FishService.schools do
			if not school.flat and school.count >= 2 then
				some = school
				break
			end
		end
		local where = CalmSchool.fish(some, 1, some.record.spawnTime)
		local across = wallAt(where, Vector3.new(60, 60, 4))
		check("a wall put across a school's lap is seen", (FishService.clipping(some, 16)) > 0)
		across:Destroy()
		check("and not once it's gone", (FishService.clipping(some, 16)) == 0)

		-- Spawned at a wall: what's placed is clear of it, pinned or not, and what can't be is refused.
		local w = join("Wa", 106)
		local spot = Vector3.new(2400, -60, 2400)
		local north = Vector3.new(0, 0, -1)
		local wall = wallAt(spot + Vector3.new(0, -40, -70), Vector3.new(1200, 400, 30))
		SharkService.teleport(w, CFrame.lookAlong(spot, north))
		task.wait(0.2)
		local placed, refused, clipped = 0, 0, 0
		for _, name in { "sardine", "barracuda", "mini-sub", "attack-sub", "fishing-boat", "orca", "gull", "manta-ray" } do
			if not FishConfig.SPECIES[name] then
				continue
			end
			for _ = 1, 4 do
				local before = #FishService.records
				if FishService.spawn(name, root(w), 1) == 1 then
					placed += 1
					local school = FishService.byId[#FishService.records]
					local a = FishService.clipping(school, 32)
					if a > 0 or #FishService.records ~= before + 1 then
						clipped += 1
						print("INFO|spawned in the wall: " .. name .. " " .. a)
					end
				else
					refused += 1
				end
			end
		end
		print(string.format("INFO|spawned at a wall: %d placed, %d refused", placed, refused))
		check(
			"what the spawner places at a wall is clear of it",
			placed >= 8 and clipped == 0,
			placed .. " " .. clipped
		)

		-- Scattering from a shark, none of them goes into the wall.
		local shy
		for id = #FishService.records, 1, -1 do
			local school = FishService.byId[id]
			if school and school.record.species == "sardine" then
				shy = school
				break
			end
		end
		if shy then
			local middle = shy.record.center
			-- from the side away from the wall, so they scatter at it
			FishService.scatter(shy.record.id, middle + Vector3.new(0, 0, 12))
			local worst = 0
			for k = 1, 30 do
				local pos, dir = {}, {}
				CalmSchool.evaluate(shy, now() + k * 0.1, pos, dir)
				for i = 1, shy.count do
					local p = pos[i]
					-- (the wall's near face is at z = spot.Z - 55)
					if math.abs(p.X - spot.X) < 600 and p.Z < spot.Z - 55 and p.Z > spot.Z - 85 then
						worst += 1
					end
				end
			end
			check("a school scattering at a wall stays out of it", worst == 0, worst)
		end

		-- A hunter doesn't come through it either. It appears with a clear way to its shark; the shark then goes to
		-- the wall's other side, and the hunter comes up to the wall and no further.
		HunterService.clear()
		GrowthService.setFraction(w, 0)
		SharkService.teleport(w, CFrame.lookAlong(spot + Vector3.new(0, 0, 60), -north))
		task.wait(0.3)
		check("a hunter sent by name comes", HunterService.spawnNow(w, "attack-sub"))
		local id
		for candidate = 1, 65535 do
			if HunterService.peek(candidate, now()) then
				id = candidate
				break
			end
		end
		local _, born = HunterService.peek(id, now())
		check(
			"it appears on its shark's side of the wall, with nothing between them",
			born ~= nil and born.Z > spot.Z - 55 and workspace:Raycast(root(w).Position, born - root(w).Position) == nil,
			born
		)
		SharkService.teleport(w, CFrame.lookAlong(spot + Vector3.new(0, 0, -140), north))
		local girth = 0.5 * 40.9 * 0.32
		local nearest, through = math.huge, 0
		for _ = 1, 200 do
			task.wait(0.1)
			GrowthService.setFraction(w, 0)
			local _, at = HunterService.peek(id, now())
			if not at then
				break
			end
			if math.abs(at.X - spot.X) < 590 and at.Y > -230 then
				-- how far its middle is from the wall's near face
				local gap = at.Z - (spot.Z - 55)
				nearest = math.min(nearest, gap)
				if gap < girth - 0.5 then
					through += 1
				end
			end
		end
		print(
			string.format(
				"INFO|the hunter came within %.1f studs of the wall (its body is %.1f wide)",
				nearest,
				2 * girth
			)
		)
		check("it comes up to the wall", nearest < 60, nearest)
		check("and never into it, by its body's width", through == 0, through .. " looks, nearest " .. nearest)
		HunterService.clear()
		wall:Destroy()
		w:Kick("done")
	end)

	-- Pushing a vehicle (wiki/systems/destruction.md, Pushing): the claims Breaking.luau sends, and the shove everyone
	-- is told of.
	section("pushing vehicles", function()
		local B, BP = BreakConfig, BreakProtocol
		local world = workspace:FindFirstChild("DevWorld")
		local p = join("Pu", 107)
		SharkService.teleport(p, CFrame.new(-600, -60, -600))
		GrowthService.setFraction(p, 1)
		task.wait(0.3)
		local body, _, length = GrowthService.get(p)
		local volume = body.baseMass * (length / body.baseLength) ^ 3
		local swim = SwimStep.stats(length, body.baseLength).swimSpeed
		local north = Vector3.new(0, 0, -1)
		local w = FishConfig.PUSH_RETURN
		local function send(player, thing, piece, t, point, way, speed)
			table.clear(breakResults)
			local wx, wy, wz = Break.way(way)
			listeners.BreakClaim(player, BP.PUSH, thing, piece, t, point.X, point.Y, point.Z, wx, wy, wz, speed)
			return #breakResults
		end
		local function spawned(name: string)
			local before = #FishService.records
			check(
				"a " .. name .. " spawns",
				FishService.spawn(name, root(p), 1) == 1 and #FishService.records == before + 1
			)
			return FishService.byId[#FishService.records]
		end
		-- The shark against fish 1 of a school, south of it, as it would be swimming north into it.
		local function against(school): Vector3
			local at = CalmSchool.fish(school, 1, now())
			SharkService.teleport(p, CFrame.lookAlong(at + Vector3.new(0, 0, 0.5 * length + 4), north))
			return at
		end

		local sub = spawned("mini-sub")
		local id = sub.record.id
		local at = against(sub)
		table.clear(pushesSent)
		send(p, id, 1, now(), at, north, 0.5 * B.PUSH_MIN)
		check("a push too slow to count shoves nothing", #pushesSent == 0)
		send(p, id, 1, now(), at + Vector3.new(0, 60, 0), north, swim)
		check("nor one from off the vehicle", #pushesSent == 0)
		send(p, id, 30, now(), at, north, swim)
		check("nor one on a place in the school with no fish", #pushesSent == 0)
		send(p, 60000, 1, now(), at, north, swim)
		check("nor one on a school that isn't there", #pushesSent == 0)
		local fish
		for _, other in FishService.schools do
			if not B.WRECKS[other.record.species] and CalmSchool.alive(other, 1) then
				fish = other
				break
			end
		end
		if fish then
			send(p, fish.record.id, 1, now(), (CalmSchool.fish(fish, 1, now())), north, swim)
			check("nor one on something that isn't a vehicle", #pushesSent == 0)
		end
		check("none of that moved it", (CalmSchool.pushed(sub, 1, now())) == Vector3.zero)

		-- A push: the sub is shoved north, by the shark's share of the two's weight, and everyone's told.
		local t = now()
		at = against(sub)
		local answers = send(p, id, 1, t, at, north, swim)
		local expected =
			math.min(swim * math.max(volume / (volume + C.PREY["mini-sub"].mass), B.PUSH_SHARE_MIN), B.PUSH_MAX)
		local sent = pushesSent[1]
		check(
			"a push shoves a mini-sub by the shark's share of their weight",
			#pushesSent == 1
				and sent.id == id
				and sent.index == 1
				and sent.to == nil
				and sent.from.Magnitude < 1e-3
				and (sent.velocity - north * expected).Magnitude < 1e-2,
			sent and tostring(sent.velocity) .. " expected " .. expected
		)
		check("nothing's answered: the shove is the answer", answers == 0)
		local off = CalmSchool.pushed(sub, 1, sent.at + 2)
		check(
			"the server has it where the formula puts it",
			(off - north * (expected * 2 * math.exp(-2 * w))).Magnitude < 1e-2,
			off
		)
		local unshoved = CalmSchool.fish(CalmSchool.new(sub.record), 1, sent.at + 2)
		local shoved = CalmSchool.fish(sub, 1, sent.at + 2)
		check("and it's that far off its place", ((shoved - unshoved) - off).Magnitude < 1e-2, shoved - unshoved)

		-- Pushed again while it's moving: never faster than the faster of the two, from where it is.
		task.wait(1)
		local from, moving = CalmSchool.pushed(sub, 1, now())
		table.clear(pushesSent)
		against(sub)
		send(p, id, 1, now(), (CalmSchool.fish(sub, 1, now())), north, swim)
		sent = pushesSent[1]
		check(
			"a second push starts from where the first has it, no faster than the faster of the two",
			sent ~= nil
				and (sent.from - from).Magnitude < 0.5
				and sent.velocity.Magnitude <= math.max(expected, moving.Magnitude) + 1e-2
				and sent.velocity.Z < 0,
			sent and (tostring(sent.from) .. " " .. tostring(sent.velocity))
		)

		-- The bucket: PUSH_BURST pushes, then no more until it refills.
		task.wait((B.PUSH_BURST + 1) / B.PUSHES_PER_SECOND)
		table.clear(pushesSent)
		for _ = 1, B.PUSH_BURST + 4 do
			send(p, id, 1, now(), (CalmSchool.fish(sub, 1, now())), north, swim)
		end
		check("pushes are metered", #pushesSent == B.PUSH_BURST, #pushesSent)

		-- Someone joining hears of the shoves there are.
		table.clear(pushesSent)
		local late = join("La", 108)
		task.wait(0.3)
		local told = false
		for _, push in pushesSent do
			if push.to == late and push.id == id and push.index == 1 then
				told = true
			end
		end
		check("someone joining is told of it", told)
		late:Kick("done")

		-- A boat rides the surface: pushed down at, it goes nowhere; pushed at a slant, it goes level.
		task.wait((B.PUSH_BURST + 1) / B.PUSHES_PER_SECOND)
		local boat = spawned("fishing-boat")
		local boatAt = CalmSchool.fish(boat, 1, now())
		SharkService.teleport(p, CFrame.lookAlong(boatAt + Vector3.new(0, 0, 0.5 * length + 12), north))
		table.clear(pushesSent)
		send(p, boat.record.id, 1, now(), boatAt, Vector3.new(0, -1, 0), swim)
		check("a boat pushed straight down goes nowhere", #pushesSent == 0)
		send(p, boat.record.id, 1, now(), boatAt, Vector3.new(0, -0.6, -0.8), swim)
		sent = pushesSent[1]
		local boatShare = math.max(volume / (volume + C.PREY["fishing-boat"].mass), B.PUSH_SHARE_MIN)
		check(
			"pushed at a slant it's shoved level, and less than a sub is: it's heavier",
			sent ~= nil
				and math.abs(sent.velocity.Y) < 1e-3
				and sent.velocity.Z < 0
				and sent.velocity.Magnitude < expected
				and math.abs(sent.velocity.Magnitude - 0.8 * math.min(swim * boatShare, B.PUSH_MAX)) < 0.2,
			sent and tostring(sent.velocity)
		)

		-- Never into the world: with a wall just north of where its course ever takes it, a sub pushed north at it
		-- again and again comes up to the wall and never goes into it, all the way out and back.
		local other = spawned("mini-sub")
		local r = other.record
		local reach = other.bodyRadius * other.scale[1]
		-- (the northmost its middle goes on its own course, and the front of its body's box then)
		local northmost = r.center.Z - math.max(r.radiusX, r.radiusZ) - other.wander
		local nose = 0.5 * FishConfig.CLEAR_BODY * CalmSchool.drawnLength(other.species) * other.scale[1]
		local face = northmost - reach - 6
		local wall = Instance.new("Part")
		wall.Name = "TestWall"
		wall.Anchored = true
		wall.Size = Vector3.new(400, 400, 10)
		wall.CFrame = CFrame.new(r.center.X, r.center.Y, face - 5)
		wall.Parent = world
		check("its course is clear of the wall", (FishService.clipping(other, 64)) == 0)
		table.clear(pushesSent)
		local least = math.huge
		local function watch(seconds: number)
			for _ = 1, math.ceil(seconds / 0.1) do
				task.wait(0.1)
				least = math.min(least, (CalmSchool.fish(other, 1, now())).Z)
			end
		end
		for _ = 1, 12 do
			local at = CalmSchool.fish(other, 1, now())
			SharkService.teleport(p, CFrame.lookAlong(at + Vector3.new(0, 0, 0.5 * length + 4), north))
			send(p, other.record.id, 1, now(), at, north, swim)
			watch(0.5)
		end
		watch(16)
		local north1 = 0
		for _, push in pushesSent do
			if push.velocity.Z < -0.5 then
				north1 += 1
			end
		end
		print(
			string.format(
				"INFO|pushed at a wall %d times: its middle came within %.1f studs of the wall (its nose reaches %.1f)",
				north1,
				least - face,
				nose
			)
		)
		check("pushed at a wall it's shoved toward it", north1 >= 1 and least < northmost - 2, least - northmost)
		check("and never into it, out or back", least - nose >= face - 0.05, least - nose - face)
		check("the look round its lap agrees", (FishService.clipping(other, 96)) == 0)
		wall:Destroy()
		p:Kick("done")
	end)

	section("breaking vehicles", function()
		local B, BP = BreakConfig, BreakProtocol
		local Sections = require(Shared.Eating.Sections)
		local v = join("Vi", 105)
		SharkService.teleport(v, CFrame.new(-600, -60, 600))
		-- Grown three times as long, a starter's dash is 2.7 times what a mini-sub takes, and its swim 0.4. Hunger
		-- shrinks it again as time passes, so it's grown again before each crash.
		local body, length, volume, swim
		local function grow()
			GrowthService.setFraction(v, 1)
			task.wait(0.3)
			local _
			body, _, length = GrowthService.get(v)
			volume = body.baseMass * (length / body.baseLength) ^ 3
			swim = SwimStep.stats(length, body.baseLength).swimSpeed
		end
		grow()
		local north = Vector3.new(0, 0, -1)
		local def = B.WRECKS["mini-sub"]
		local data = Sections.of("mini-sub")
		local count = #data.chunks

		local function send(player, kind, thing, piece, t, point, way, speed)
			table.clear(breakResults)
			local wx, wy, wz = Break.way(way)
			listeners.BreakClaim(player, kind, thing, piece, t, point.X, point.Y, point.Z, wx, wy, wz, speed)
			for _, result in breakResults do
				if result.player == player then
					return result
				end
			end
			return nil
		end
		-- A mini-sub spawned ahead of the shark: its school.
		local function newSub()
			local before = #FishService.records
			check(
				"a mini-sub spawns",
				FishService.spawn("mini-sub", root(v), 1) == 1 and #FishService.records == before + 1
			)
			return FishService.byId[#FishService.records]
		end
		-- Where fish 1 of a school is at time t, as a message carries it, and its pieces there.
		local function subAt(school, t)
			local at, dir = CalmSchool.fish(school, 1, t)
			local position = Vector3.new(Break.f32(at.X), Break.f32(at.Y), Break.f32(at.Z))
			local heading = Vector3.new(Break.f32(dir.X), Break.f32(dir.Y), Break.f32(dir.Z))
			local scale = school.species.length / data.length
			local pieces = Break.wreckPieces(data, Break.wreckFrame(position, heading), scale, C.PREY["mini-sub"].mass)
			return position, heading, pieces
		end
		local function wreckOf(school)
			for _, object in BreakService.objects do
				if object.wreck and object.wreck.school == school.record.id then
					return object
				end
			end
			return nil
		end

		local school = newSub()
		local id = school.record.id
		local t = now()
		local position, _, pieces = subAt(school, t)
		SharkService.teleport(v, CFrame.lookAlong(position + Vector3.new(0, 0, 0.5 * length), north))

		check(
			"a crash too slow is refused",
			codeOf(send(v, BP.RAM_FISH, id, 1, t, position, north, 0.3 * swim)) == BP.RAM_REFUSED
		)
		check(
			"so is one too soft for a sub",
			codeOf(send(v, BP.RAM_FISH, id, 1, t, position, north, 0.5 * swim)) == BP.RAM_REFUSED
		)
		check(
			"and one from off it",
			codeOf(send(v, BP.RAM_FISH, id, 1, t, position + Vector3.new(0, 60, 0), north, 1e6)) == BP.RAM_REFUSED
		)
		check(
			"and one on a place in the school with no fish",
			codeOf(send(v, BP.RAM_FISH, id, 30, t, position, north, 1e6)) == BP.RAM_REFUSED
		)
		check(
			"and one on a school that isn't there",
			codeOf(send(v, BP.RAM_FISH, 60000, 1, t, position, north, 1e6)) == BP.RAM_REFUSED
		)
		local fish = nil
		for _, other in FishService.schools do
			if not B.WRECKS[other.record.species] and CalmSchool.alive(other, 1) then
				fish = other
				break
			end
		end
		check(
			"and one on something that isn't a vehicle",
			fish ~= nil
				and codeOf(
					send(v, BP.RAM_FISH, fish.record.id, 1, now(), (CalmSchool.fish(fish, 1, now())), north, 1e6)
				) == BP.RAM_REFUSED
				and CalmSchool.alive(fish, 1)
		)
		check("none of that took it out of its school", CalmSchool.alive(school, 1) and wreckOf(school) == nil)

		-- A dash: through it. It leaves its school with no eater, and everyone hears of the wreck, then of the hit.
		table.clear(brokes)
		table.clear(wrecks)
		table.clear(alives)
		grow()
		t = now()
		position, _, pieces = subAt(school, t)
		local top = SharkService.maxSpeed(v)
		local _, expectOff, expectThrough, keep =
			Break.hit(def, pieces, Break.full(count), Break.impact(volume, top), position)
		local hit = send(v, BP.RAM_FISH, id, 1, t, position, north, 1e6)
		local wreck = wreckOf(school)
		check(
			"a dash wrecks a mini-sub and goes through it",
			expectThrough
				and codeOf(hit) == BP.BROKE
				and wreck ~= nil
				and hit.thing == wreck.id
				and hit.piece == count
				and math.abs(hit.value - keep) < 1e-4,
			hit and (hit.code .. " " .. hit.piece .. " " .. hit.value)
		)
		check(
			"the sub is out of its school, with no eater",
			not CalmSchool.alive(school, 1) and #alives == 1 and alives[1].school == id and alives[1].eater == 0
		)
		check(
			"everyone hears of the wreck, as a message carries it, then of the hit",
			#wrecks == 1
				and wrecks[1].to == nil
				and wrecks[1].thing == wreck.id
				and wrecks[1].species == FishConfig.INDEX["mini-sub"]
				and wrecks[1].school == id
				and wrecks[1].index == 1
				and (wrecks[1].position - position).Magnitude < 1e-3
				and #brokes == 1
				and brokes[1].thing == wreck.id
				and brokes[1].standing == 0
				and brokes[1].off == expectOff
				and brokes[1].by == 105,
			#wrecks .. " " .. #brokes
		)
		check(
			"a wreck's id is past any thing's, and its pieces are its chunks",
			wreck.id > 40000 and wreck.count == count and wreck.kind == "mini-sub" and wreck.model == nil
		)
		check(
			"it can't be crashed into in its school again",
			codeOf(send(v, BP.RAM_FISH, id, 1, now(), position, north, 1e6)) == BP.RAM_REFUSED
		)

		-- Its chunks are eaten like any pieces, for what a mini-sub is worth; all of them, and it's a whole one.
		task.wait(B.PIECE_GRACE + 0.2)
		local whole, eaten = nil, 0
		for i = 1, wreck.count do
			local where = Break.pieceAt(wreck.batchOf[i], i, wreck.pieces[i], wreck.def.float, wreck.floorY, now())
			local frame = CFrame.lookAlong(where - north * (C.MOUTH_AHEAD * length), north)
			SharkService.teleport(v, frame)
			table.clear(breakResults)
			local wx, wy, wz = Break.way(north)
			listeners.BreakClaim(v, BP.EAT, wreck.id, i, now(), frame.X, frame.Y, frame.Z, wx, wy, wz, 0)
			for _, result in breakResults do
				if result.code == BP.PIECE_EATEN then
					eaten += 1
				elseif result.code == BP.WHOLE then
					whole = result
				end
			end
			task.wait(0.1)
		end
		check(
			"every chunk of it eaten is a whole mini-sub",
			eaten == count and whole ~= nil and whole.piece == B.INDEX["mini-sub"],
			eaten .. " of " .. count
		)
		check("a vehicle is worth in pieces what it's worth as prey", def.food == C.PREY["mini-sub"].mass)

		-- With nothing left of it the wreck is gone at once, and the sub comes back to its school later.
		table.clear(wreckGones)
		task.wait(2.5)
		check(
			"with nothing left of it the wreck is gone",
			wreckOf(school) == nil
				and BreakService.objects[wreck.id] == nil
				and #wreckGones == 1
				and wreckGones[1] == wreck.id
		)
		SharkService.teleport(v, FAR)
		for _, player in { a, b } do
			SharkService.teleport(player, FAR)
		end
		task.wait(C.RESPAWN_TIME + C.RESPAWN_JITTER + 8)
		check("and the sub comes back to its school", CalmSchool.alive(school, 1))

		-- A swim only dents one: it's a wreck with chunks still on, lying where it was; a dash at the wreck finishes it.
		SharkService.teleport(v, CFrame.new(-600, -60, 600))
		local second = newSub()
		grow()
		t = now()
		position, _, pieces = subAt(second, t)
		SharkService.teleport(v, CFrame.lookAlong(position + Vector3.new(0, 0, 0.5 * length), north))
		-- (as the server takes it: the way it came, its tunnel, and the chunks' joins)
		local standing, off, through, kept = Break.hit(
			def,
			pieces,
			Break.full(count),
			Break.impact(volume, swim),
			position,
			Break.unway(Break.way(north)),
			B.TUNNEL_RADIUS * length,
			Break.wreckLinks(pieces),
			0
		)
		hit = send(v, BP.RAM_FISH, second.record.id, 1, t, position, north, swim)
		local hulk = wreckOf(second)
		check(
			"a swim knocks chunks off a mini-sub and leaves a wreck",
			standing ~= 0
				and off ~= 0
				and codeOf(hit) == BP.BROKE
				and math.abs(hit.value - (if through then kept else 0)) < 1e-4
				and hulk ~= nil
				and hulk.standing == standing
				and hulk.loose == off
				and not CalmSchool.alive(second, 1),
			hit and (hit.code .. " " .. hit.piece .. " " .. hit.value)
		)
		-- A joiner hears of the wreck first, then of what's broken on it.
		table.clear(brokes)
		table.clear(wrecks)
		local d = join("Jo", 106)
		check(
			"a joiner hears of the wreck, then of its state",
			#wrecks == 1
				and wrecks[1].to == d
				and wrecks[1].thing == hulk.id
				and (function()
					for _, sent in brokes do
						if
							sent.to == d
							and sent.thing == hulk.id
							and sent.standing == hulk.standing
							and sent.off == hulk.loose
						then
							return true
						end
					end
					return false
				end)(),
			#wrecks .. " " .. #brokes
		)
		d:Kick("done")
		-- Left alone, a wreck is gone after its time, once no shark is near, and its vehicle comes back.
		-- (back at its base, so no hunter comes for it and sends it to the start meanwhile; and kept beside the wreck)
		table.clear(wreckGones)
		GrowthService.setFraction(v, 0)
		local beside = CFrame.new(hulk.centre + Vector3.new(0, 0, 20))
		for _ = 1, math.ceil(B.WRECK_TIME + B.REPAIR_JITTER + 3) do
			SharkService.teleport(v, beside)
			task.wait(1)
		end
		check(
			"a wreck isn't gone while a shark is near",
			BreakService.objects[hulk.id] == hulk and hulk.standing ~= 0,
			string.format(
				"there %s, standing %d, loose %d, the shark %.0f studs off, gone %d",
				tostring(BreakService.objects[hulk.id] == hulk),
				hulk.standing,
				hulk.loose,
				(root(v).Position - hulk.centre).Magnitude,
				#wreckGones
			)
		)
		SharkService.teleport(v, FAR)
		task.wait(B.REPAIR_RETRY + 2)
		check("with no shark near it's gone", BreakService.objects[hulk.id] == nil and #wreckGones == 1)
		task.wait(C.RESPAWN_TIME + C.RESPAWN_JITTER + 8)
		check("and its vehicle comes back", CalmSchool.alive(second, 1))

		-- A dash at a wreck brings the rest of it down, as with any thing.
		SharkService.teleport(v, CFrame.new(-600, -60, 600))
		local third = newSub()
		grow()
		t = now()
		position = subAt(third, t)
		SharkService.teleport(v, CFrame.lookAlong(position + Vector3.new(0, 0, 0.5 * length), north))
		send(v, BP.RAM_FISH, third.record.id, 1, t, position, north, swim)
		local last = wreckOf(third)
		local on = 1
		for i = 1, (if last then last.count else 0) do
			if Break.has(last.standing, i) then
				on = i
				break
			end
		end
		grow()
		hit = if last then send(v, BP.RAM, last.id, 0, now(), last.pieces[on].centre, north, 1e6) else nil
		check(
			"a dash at the wreck brings the rest down",
			last ~= nil and codeOf(hit) == BP.BROKE and last.standing == 0 and hit.value > 0
		)

		-- The spawner clearing every school takes their wrecks with them.
		table.clear(wreckGones)
		FishService.clear()
		check(
			"clearing every school takes their wrecks",
			last ~= nil and BreakService.objects[last.id] == nil and #wreckGones == 1 and wreckGones[1] == last.id
		)
		v:Kick("done")
	end)

	section("the movement check", function()
		GrowthService.setFraction(a, 0)
		HunterService.clear()
		task.wait(MovementConfig.TELEPORT_GRACE + 0.5) -- past the grace after the server last moved it
		local good = root(a).Position
		local id = SharkService.sharkOf(a):GetAttribute("TeleportId") or 0
		-- A client that claims to have jumped this far in a frame.
		root(a).CFrame += Vector3.new(5000, 0, 0)
		check(
			"a shark that jumps is pulled back",
			waitFor(function()
				return (root(a).Position - good).Magnitude < 5
			end, 2),
			root(a).Position
		)
		check("through a teleport", (SharkService.sharkOf(a):GetAttribute("TeleportId") or 0) > id)

		-- The grace after that pull-back forgives where it was seen last, in case those are old positions still arriving
		-- on a slow connection, but somewhere new is a violation, and neither ever becomes its good position.
		local violations = a:GetAttribute("MovementViolations") or 0
		task.wait(0.1)
		root(a).CFrame = CFrame.new(good + Vector3.new(50000, 0, 0))
		check(
			"so does one that jumps somewhere new straight after",
			waitFor(function()
				return (root(a).Position - good).Magnitude < 5
			end, 2),
			root(a).Position
		)
		check("that counts as a violation", (a:GetAttribute("MovementViolations") or 0) > violations)
		task.wait(0.1)
		root(a).CFrame = CFrame.new(good + Vector3.new(50000, 0, 0))
		task.wait(1)
		check(
			"where it was seen last is forgiven for now",
			(root(a).Position - good).Magnitude > 1000,
			root(a).Position
		)
		check(
			"until the grace ends: the jump never became its good position",
			waitFor(function()
				return (root(a).Position - good).Magnitude < 5
			end, MovementConfig.TELEPORT_GRACE + 1),
			root(a).Position
		)
	end)

	-- The spawner adds schools to what every client draws, and leaves those already there as they are (the user,
	-- 2026-11-13: "Fix entities seemingly despawning or delayed spawning"): no one is sent a whole new set, only the
	-- new records, and a school already there keeps its state, a scatter under way included.
	section("spawning more adds to what's there", function()
		SharkService.teleport(a, FAR)
		task.wait(0.2)
		local sets, more = 0, {}
		local fireSet, fireMore = Net.FishSchools.Fire, Net.FishSchoolsMore.FireAll
		Net.FishSchools.Fire = function(player, value)
			sets += 1
			return fireSet(player, value)
		end
		Net.FishSchoolsMore.FireAll = function(value)
			table.insert(more, value)
			return fireMore(value)
		end
		local ok, err = pcall(function()
			check("a school of sardines is spawned", FishService.spawn("sardine", root(a), 1) == 1)
			local id = #FishService.records
			local school = FishService.byId[id]
			local record = FishService.records[id]
			CalmSchool.scatter(school, now(), root(a).Position, 7, 20)
			local scatteredAt = school.scatterAt
			local before = #FishService.records
			sets = 0
			table.clear(more)
			check("two schools of tuna more", FishService.spawn("tuna", root(a), 2) == 2)
			check(
				"the sardines are the same school, record and scatter",
				FishService.byId[id] == school
					and FishService.records[id] == record
					and FishService.schools[id] == school
					and school.scatterAt == scatteredAt
			)
			check(
				"the new ones follow on, filed where they swim",
				#FishService.records == before + 2
					and FishService.byId[before + 1].record.id == before + 1
					and FishService.byId[before + 2].record.id == before + 2
					and FishService.byId[before + 2].record.species == "tuna"
			)
			check(
				"nobody gets a whole new set, everyone the two new records",
				sets == 0 and #more == 1 and buffer.len(more[1]) == 2 * SchoolCodec.RECORD_SIZE,
				string.format("%d sets, %d more, %d bytes", sets, #more, if more[1] then buffer.len(more[1]) else -1)
			)
			local sent = SchoolCodec.decode(more[1] or buffer.create(0))
			check(
				"as the server has them",
				#sent == 2 and sent[1].id == before + 1 and sent[2].seed == FishService.records[before + 2].seed
			)
		end)
		Net.FishSchools.Fire, Net.FishSchoolsMore.FireAll = fireSet, fireMore
		check("the spawn checks ran", ok, err)
	end)

	-- Last of the hunters' checks, so the sections before it keep the clock they were written on (the vehicles' push
	-- against a wall depends on where its school's course is then).
	section("a barracuda bites and a sub rams", function()
		-- Which hunter a grip or a throw is from: a hunter's id packs its kind (HunterCodec.id).
		local function ofKind(kind: string, id: number): boolean
			local first = HunterCodec.id(kind, 0)
			return id >= first and id < first + HunterCodec.SLOTS
		end
		-- Sends one hunter of `kind` after the shark and waits for its hit. Returns the hit, and whether it took hold
		-- first and threw the shark off after; heat may send others meanwhile, so only this kind's count.
		local function hitBy(kind: string): (any, boolean, boolean)
			HunterService.clear()
			SharkService.teleport(a, FAR)
			GrowthService.setFraction(a, 0.9)
			task.wait(0.5)
			table.clear(results)
			table.clear(grips)
			check("a " .. kind .. " is sent after the shark", HunterService.spawnNow(a, kind))
			local index = HunterConfig.INDEX[kind]
			local started = now()
			local hit = waitFor(function()
				GrowthService.setFraction(a, 0.9)
				for _, result in results do
					if result.player == a and result.code == P.HURT and result.b == index then
						return result
					end
				end
				return nil
			end, 90)
			print(string.format("INFO|the %s's hit after %.1f s", kind, now() - started))
			local held, thrown = false, false
			for _, g in grips do
				if g.victim == a.UserId and g.kind == P.GRIP_HUNTER and g.seconds > 0 and ofKind(kind, g.id) then
					held = true
				end
			end
			for _, result in results do
				local fromIt = result.a == P.GRIP_HUNTER and ofKind(kind, result.b)
				if result.player == a and result.code == P.GRIP_TORE and fromIt then
					thrown = true
				end
			end
			HunterService.clear()
			return hit, held, thrown
		end
		local hit, held, thrown = hitBy("barracuda")
		check("a barracuda reaches a shark that holds still and bites", hit ~= nil)
		check("taking hold of it first, then throwing it off", held and thrown)
		-- Nothing with an engine bites (the user, 2026-11-13: "Vehicles dont BITE you"): a sub rams, its hit landing as it
		-- touches.
		hit, held, thrown = hitBy("mini-sub")
		check("a sub reaches a shark that holds still and its hit lands", hit ~= nil)
		check("without taking hold of it or throwing it off", not held and not thrown)
	end)

	section("reset", function()
		SharkService.teleport(a, FAR)
		listeners.RequestReset(a)
		check("a reset goes back to the start", (root(a).Position - MovementConfig.SPAWN_CFRAME.Position).Magnitude < 1)
	end)

	section("leaving", function()
		local model = SharkService.sharkOf(b)
		b:Kick("done")
		check(
			"a shark goes with its player",
			waitFor(function()
				return SharkService.sharkOf(b) == nil
			end, 2)
		)
		check("and leaves the world", model.Parent == nil)
		local beats = 0
		local connection = RunService.Heartbeat:Connect(function()
			beats += 1
		end)
		task.wait(1)
		connection:Disconnect()
		check("the server keeps stepping", beats > 30, beats)
	end)

	print(string.format("SUMMARY|passed=%d|failed=%d|work=%.3f", passed, failed, Context.WorkSeconds()))
	print("@done")
end
