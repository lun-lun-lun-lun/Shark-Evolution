--!nocheck
-- Specs for the client's eating pass (wiki/systems/eating-and-bites.md, Suction and Bites): the game's own
-- src/client/Eating/Eating.luau, loaded with the real shared modules and stand-ins for everything else it touches (the
-- schools gathered, the looks, the sounds, the network), and played through a few thousand frames of schools round a
-- shark that's put by a fish, swims on, grows and shrinks. Each frame's claims are held to the rules written out
-- plainly below, with nothing kept from frame to frame but the bucket and the bite's cooldown: suction takes every
-- small fish in its cone, school by school; then one bite, of the nearest thing in reach that's too big to suck in.
-- The module makes one pass and keeps what a species' mode fixes while the shark's size holds; this is what holds
-- that to the same claims, in the same order.

local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Harness = require("./Harness")
local Loader = require("./Loader")

local Vector3, CFrame = roblox.Vector3, roblox.CFrame
local test, check = Harness.test, Harness.check

local CalmSchool = Loader.require("src/shared/Fish/CalmSchool.luau")
local FishConfig = Loader.require("src/shared/Fish/FishConfig.luau")
local EatConfig = Loader.require("src/shared/Eating/EatConfig.luau")
local EatProtocol = Loader.require("src/shared/Eating/EatProtocol.luau")
local Growth = Loader.require("src/shared/Eating/Growth.luau")
local Sections = Loader.require("src/shared/Eating/Sections.luau")

local C, P = EatConfig, EatProtocol

local function node(path)
	return setmetatable({ __path = path }, {
		__index = function(_, key)
			if key == "Parent" then
				return node(string.match(path, "^(.*)/[^/]*$") or ".")
			elseif key == "WaitForChild" or key == "FindFirstChild" then
				return function(_, name)
					return node(path .. "/" .. name)
				end
			end
			return node(path .. "/" .. key)
		end,
	})
end

-- The module, in a world of the spec's making. `world` holds what the spec moves each frame (the time, the shark, the
-- schools gathered) and what the module does (its claims, the fish it hides, how often it asks for a school's fish).
local function load(world)
	local function quiet() end
	local handler, onResult
	local model = {
		IsA = function(_, class)
			return class == "Model"
		end,
		GetAttribute = function(_, name)
			return world.size[name]
		end,
	}
	world.root = { CFrame = CFrame.new(0, -40, 0), Parent = model }
	local none = {}
	local stubs = {
		["src/shared/Perf/Probe"] = {
			connect = function(_, _, fn)
				handler = fn
			end,
		},
		["src/client/Movement/SharkCamera"] = { kick = quiet },
		["src/client/Movement/SharkController"] = { root = world.root, shove = quiet, pullShare = 0 },
		["src/client/Fish/FishLooks"] = {
			setViewerLength = quiet,
			isHidden = function(school, i)
				return bit32.extract(world.hidden[school] or 0, i - 1) == 1
			end,
			hide = function(school, i, on)
				world.hidden[school] = bit32.replace(world.hidden[school] or 0, if on then 1 else 0, i - 1)
			end,
			borrow = function()
				return { Size = Vector3.new(1, 1, 2), CFrame = CFrame.identity }
			end,
			giveBack = quiet,
			cframeFor = function()
				return CFrame.identity
			end,
			byId = function(id)
				return world.byId[id]
			end,
		},
		["src/client/Fish/SchoolView"] = {
			time = function()
				return world.now
			end,
			near = function()
				return world.near, world.nearCount
			end,
			setMouth = quiet,
			fish = function(school)
				world.asked[school] = (world.asked[school] or 0) + 1
				if school.record.alive == 0 then
					world.askedDead += 1
				end
				return world.positions(school)
			end,
		},
		["src/client/Hunters/HunterLooks"] = {
			drawn = function()
				return none
			end,
			gripOn = quiet,
			seenAt = function()
				return world.now
			end,
		},
		["src/client/Look/SharkLooks"] = { play = quiet, lookOf = quiet },
		["src/client/Eating/EatEffects"] = { blood = quiet, gore = quiet, spurt = quiet, hurt = quiet, toast = quiet },
		["src/client/Eating/CarcassLooks"] = {
			all = function()
				return none
			end,
			get = quiet,
			predict = quiet,
			unclaim = quiet,
			cancel = quiet,
		},
		["src/client/Sfx/EatSounds"] = {
			snap = quiet,
			slurp = quiet,
			swallowed = quiet,
			hold = quiet,
			needs = function()
				world.needs += 1
			end,
			fight = quiet,
			calm = quiet,
		},
		["src/client/Music/Music"] = { died = quiet },
		["src/client/Net/Blink"] = {
			EatClaim = {
				Fire = function(kind, a, b, t, x, y, z)
					table.insert(world.claims, { kind = kind, a = a, b = b, t = t, at = Vector3.new(x, y, z) })
				end,
			},
			EatResult = {
				On = function(fn)
					onResult = fn
				end,
			},
		},
	}
	local file = "src/client/Eating/Eating.luau"
	local chunk = luau.load(fs.readFile(file), {
		debugName = file,
		environment = {
			script = node("src/client/Eating/Eating"),
			game = {
				GetService = function(_, name)
					if name == "Players" then
						return { LocalPlayer = { UserId = 1, SetAttribute = quiet, GetAttribute = quiet } }
					elseif name == "RunService" then
						return {
							IsStudio = function()
								return false
							end,
							PreRender = {},
						}
					end
					return {
						WaitForChild = function()
							return node("src/shared")
						end,
					}
				end,
			},
			workspace = {
				GetServerTimeNow = function()
					return world.now
				end,
			},
			os = {
				clock = function()
					return world.clock
				end,
			},
			Random = {
				new = function()
					return {
						NextNumber = function()
							return 0.5
						end,
					}
				end,
			},
			require = function(target)
				local path = target.__path
				return stubs[path] or Loader.require(path)
			end,
			Vector3 = roblox.Vector3,
			Vector2 = roblox.Vector2,
			CFrame = roblox.CFrame,
			Color3 = roblox.Color3,
		},
	})
	chunk().start()
	return handler, onResult
end

-- The rules, plainly: what a frame claims, given the schools gathered, the shark and what's alive and hidden. `plain`
-- keeps the eat bucket and the bite's cooldown, as the client does, and nothing else.
local function plainRules()
	local tokens, tokensAt, nextBite = C.EAT_BURST, -math.huge, -math.huge
	local function take(t)
		tokens = math.min(C.EAT_BURST, tokens + math.max(t - tokensAt, 0) * C.EATS_PER_SECOND)
		tokensAt = math.max(tokensAt, t)
		if tokens < 1 then
			return false
		end
		tokens -= 1
		return true
	end
	local function bounds(school, mouth)
		local record = school.record
		local bound = math.max(record.radiusX, record.radiusZ) + record.rise + school.spread + school.wander
		return (record.center - mouth).Magnitude - bound
	end
	return function(world)
		local claims = {}
		local length, volume, class = world.size.Length, world.size.Volume, world.size.EatClass
		local frame = world.root.CFrame
		local forward = frame.LookVector
		local mouth = Growth.mouth(frame, length)
		local t = world.now
		local taken = {} -- hidden by this frame's suction: the bite doesn't see them either
		local function free(school, i)
			return CalmSchool.alive(school, i)
				and bit32.extract(world.hidden[school] or 0, i - 1) == 0
				and not taken[school.record.id * 64 + i]
		end
		-- Suction: every small fish whose sphere reaches the cone, school by school.
		for k = 1, world.nearCount do
			local school = world.near[k]
			local species = school.record.species
			local prey = C.PREY[species]
			local fishLength = school.species.length
			local mode = if prey then Growth.eatMode(length, volume, class, fishLength, prey) else "ignore"
			local widest = Growth.devourRadius(school.bodyRadius * (1 + FishConfig.SIZE_JITTER))
			if mode == "snap" and bounds(school, mouth) < C.SUCK_REACH * length + widest then
				local pos = world.positions(school)
				for i = 1, school.count do
					local sphere = Growth.devourRadius(school.bodyRadius * school.scale[i])
					if
						free(school, i)
						and Growth.reachesSphere(mouth, forward, length, pos[i], sphere, C.SUCK_REACH, C.SUCK_CONE)
						and take(t)
					then
						taken[school.record.id * 64 + i] = true
						table.insert(claims, { kind = P.SUCK, a = school.record.id, b = i })
					end
				end
			end
		end
		-- The bite, when one's due: the nearest thing in reach that's too big to suck in.
		if world.clock < nextBite then
			return claims
		end
		local best, bestIndex, bestDistance = nil, 0, math.huge
		for k = 1, world.nearCount do
			local school = world.near[k]
			local species = school.record.species
			local prey = C.PREY[species]
			local fishLength = school.species.length
			local mode, gap = "ignore", 0
			if prey then
				mode, gap = Growth.eatMode(length, volume, class, fishLength, prey)
			end
			local widest = Growth.devourRadius(school.bodyRadius * (1 + FishConfig.SIZE_JITTER))
			if
				mode ~= "ignore"
				and mode ~= "snap"
				and mode ~= "ram"
				and bounds(school, mouth) < C.BITE_REACH * length + math.max(fishLength, widest)
			then
				local pos, dir = world.positions(school)
				local body = Sections.of(species)
				local full = Sections.full(body)
				for i = 1, school.count do
					if free(school, i) then
						local reached
						if mode == "swallow" then
							local sphere = Growth.devourRadius(school.bodyRadius * school.scale[i])
							reached =
								Growth.reachesSphere(mouth, forward, length, pos[i], sphere, C.BITE_REACH, C.BITE_CONE)
						else
							reached = Growth.bodyInReach(
								mouth,
								forward,
								length,
								pos[i],
								dir[i],
								fishLength,
								body,
								full,
								C.FIGHT_REACH,
								C.BITE_CONE
							)
						end
						if reached and mode ~= "needs" then
							local on = gap <= 0
								or Growth.bodyInReach(
									mouth,
									forward,
									length,
									pos[i],
									dir[i],
									fishLength,
									body,
									full,
									C.LATCH_REACH,
									C.BITE_CONE
								)
							local distance = (pos[i] - mouth).Magnitude
							if on and distance < bestDistance then
								best, bestIndex, bestDistance = school, i, distance
							end
						end
					end
				end
			end
		end
		if best and take(t) then
			nextBite = world.clock + C.BITE_COOLDOWN
			table.insert(claims, { kind = P.BITE, a = best.record.id, b = bestIndex })
		end
		return claims
	end
end

-- A sea of every species on paths round the origin, and a shark put by a fish of one every third of a second.
local function play(frames, seed)
	local state = seed
	local function rand()
		state = (state * 1103515245 + 12345) % 2147483648
		return state / 2147483648
	end
	local function unit()
		local v = Vector3.new(2 * rand() - 1, 2 * rand() - 1, 2 * rand() - 1)
		return if v.Magnitude > 1e-3 then v.Unit else Vector3.new(0, 0, -1)
	end
	local world = {
		now = 1794510000,
		clock = 5000,
		size = { Length = 7.9, EatClass = 1, Volume = 11.5 },
		near = {},
		nearCount = 0,
		hidden = {},
		byId = {},
		claims = {},
		asked = {},
		askedDead = 0,
		needs = 0,
	}
	local schools = {}
	for k = 1, 70 do
		local name = FishConfig.ORDER[1 + math.floor(rand() * #FishConfig.ORDER)]
		local species = FishConfig.SPECIES[name]
		local count = 1 + math.floor(rand() * FishConfig.MAX_COUNT)
		local school = CalmSchool.new({
			id = k,
			species = name,
			count = count,
			seed = math.floor(rand() * 4294967295),
			spawnTime = world.now - rand() * 500,
			center = Vector3.new(rand() * 240 - 120, -60 + rand() * 40, rand() * 240 - 120),
			radiusX = 4 + rand() * 40,
			radiusZ = 4 + rand() * 40,
			rise = rand() * 5,
			yaw = rand() * 2 * math.pi,
			speed = (species.speed or 0.5) * species.length,
			alive = CalmSchool.fullMask(count),
		})
		schools[k] = school
		world.byId[k] = school
	end
	-- a school's fish this frame, worked out once however many ask
	local slots, frame = {}, 0
	function world.positions(school)
		local slot = slots[school]
		if not slot then
			slot = { pos = {}, dir = {}, frame = -1 }
			slots[school] = slot
		end
		if slot.frame ~= frame then
			CalmSchool.evaluate(school, world.now, slot.pos, slot.dir)
			slot.frame = frame
		end
		return slot.pos, slot.dir, true
	end
	local handler, onResult = load(world)
	local plain = plainRules()
	local sizes = { 7.9, 9.5, 12, 15.5, 18, 24, 31, 42, 58, 79 }
	local tally = { frames = 0, suck = 0, bite = 0, bad = nil, sizes = 0 }
	for f = 1, frames do
		frame = f
		world.now += 1 / 60
		world.clock += 1 / 60
		if f % 150 == 1 then
			local length = sizes[1 + math.floor(rand() * #sizes)]
			world.size.Length = length
			world.size.Volume = 11.5 * (length / 7.9) ^ 3
			world.size.EatClass = 1 + math.floor(rand() * 8)
			tally.sizes += 1
		end
		local length = world.size.Length
		if f % 20 == 1 then
			local school = schools[1 + math.floor(rand() * #schools)]
			local pos = world.positions(school)
			local at = pos[1 + math.floor(rand() * school.count)]
			world.root.CFrame = CFrame.lookAt(at + unit() * (length * (0.2 + rand() * 0.9)), at)
		else
			world.root.CFrame = world.root.CFrame
				* CFrame.new(0, 0, -0.25 * rand())
				* CFrame.Angles(0, (rand() - 0.5) * 0.05, 0)
		end
		local here = world.root.CFrame.Position
		world.nearCount = 0
		local first = math.floor(rand() * #schools)
		for j = 1, #schools do
			local school = schools[(first + j) % #schools + 1]
			if (school.record.center - here).Magnitude < 160 then
				world.nearCount += 1
				world.near[world.nearCount] = school
			end
		end
		for j = #world.near, world.nearCount + 1, -1 do
			world.near[j] = nil
		end
		if f % 45 == 0 then
			local school = schools[1 + math.floor(rand() * #schools)]
			school.record.alive = CalmSchool.fullMask(school.count)
		end

		local want = plain(world)
		table.clear(world.claims)
		handler(1 / 60)
		local got = world.claims
		tally.frames += 1
		if not tally.bad then
			if #got ~= #want then
				tally.bad = string.format("frame %d: %d claims where the rules make %d", f, #got, #want)
			end
			for i = 1, math.min(#got, #want) do
				local g, w = got[i], want[i]
				if g.kind ~= w.kind or g.a ~= w.a or g.b ~= w.b then
					tally.bad = string.format(
						"frame %d, claim %d: kind %d on %d/%d where the rules claim kind %d on %d/%d",
						f,
						i,
						g.kind,
						g.a,
						g.b,
						w.kind,
						w.a,
						w.b
					)
					break
				end
				if g.t ~= world.now or (g.at - here).Magnitude > 1e-3 then
					tally.bad =
						string.format("frame %d, claim %d: not at this frame's time from the shark's place", f, i)
					break
				end
			end
		end
		-- The server's answers, before the next frame: what goes down whole is eaten, a fight is refused (so no
		-- frame is spent holding on, and every frame's jaws are free).
		for _, claim in got do
			local school = world.byId[claim.a]
			local prey = C.PREY[school.record.species]
			local mode =
				Growth.eatMode(world.size.Length, world.size.Volume, world.size.EatClass, school.species.length, prey)
			if claim.kind == P.SUCK then
				tally.suck += 1
			else
				tally.bite += 1
			end
			if mode == "snap" or mode == "swallow" then
				school.record.alive = bit32.replace(school.record.alive, 0, claim.b - 1)
				world.hidden[school] = bit32.band(world.hidden[school] or 0, school.record.alive)
				onResult(P.EATEN, claim.a, claim.b, 0.01)
			else
				onResult(P.REJECTED, claim.a, claim.b, 0)
			end
		end
	end
	return tally, world
end

test("the pass claims what the plain rules do, in the same order: suction school by school, then one bite", function()
	local sucked, bitten = 0, 0
	for _, seed in { 20261121, 7 } do
		local tally = play(2500, seed)
		check(tally.bad == nil, "seed " .. seed .. ": " .. tostring(tally.bad))
		sucked += tally.suck
		bitten += tally.bite
		check(tally.sizes >= 10, "the shark changed size " .. tally.sizes .. " times")
	end
	check(sucked >= 60 and bitten >= 60, string.format("%d sucked and %d bitten: both are tested", sucked, bitten))
end)

test("a school with none of its fish alive is never asked for them", function()
	local tally, world = play(1500, 99)
	check(tally.bad == nil, tostring(tally.bad))
	check(world.askedDead == 0, world.askedDead .. " askings of a school with nothing alive in it")
	local asked = 0
	for _, n in world.asked do
		asked += n
	end
	check(asked > 0, "no school was asked for its fish at all")
end)
