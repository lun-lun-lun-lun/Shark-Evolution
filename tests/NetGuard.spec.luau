--!nocheck
-- Specs for the guard in front of Blink's server decoder (wiki/systems/networking.md, Channel 1).

local Harness = require("./Harness")
local Loader = require("./Loader")

local test, check = Harness.test, Harness.check

local NetGuard = Loader.require("src/server/Net/NetGuard.luau")
local NetConfig = Loader.require("src/server/Net/NetConfig.luau")
local NetFrames = Loader.require("src/server/Net/NetFrames.luau")
local EatConfig = Loader.require("src/shared/Eating/EatConfig.luau")
local HunterConfig = Loader.require("src/shared/Hunters/HunterConfig.luau")

local ids = {}
for id, frame in NetFrames do
	ids[frame.name] = id
end

-- A packet of frames, as Blink's client sends them: each an id byte and its fixed-size data (zeros here).
local function packet(names)
	local size = 0
	for _, name in names do
		size += 1 + NetFrames[ids[name]].size
	end
	local b = buffer.create(size)
	local cursor = 0
	for _, name in names do
		buffer.writeu8(b, cursor, ids[name])
		cursor += 1 + NetFrames[ids[name]].size
	end
	return b
end

local function claims(n)
	local names = {}
	for i = 1, n do
		names[i] = "EatClaim"
	end
	return names
end

test("every client event in net.blink has a limit, and every limit an event", function()
	for _, frame in NetFrames do
		check(NetConfig.LIMITS[frame.name] ~= nil, "no limit for " .. frame.name)
	end
	for name in NetConfig.LIMITS do
		check(ids[name] ~= nil, "a limit for an event net.blink doesn't have: " .. name)
	end
	check(NetFrames[ids.EatClaim].size == 28, "an eat claim is 28 bytes after its id")
end)

test("lets a frame's worth of claims and a reset through", function()
	local state = NetGuard.newState()
	local names = claims(20)
	table.insert(names, "RequestReset")
	local ok, why = NetGuard.check(state, packet(names), {}, true, 0, false)
	check(ok, "refused: " .. tostring(why))
end)

test("drops what isn't a plain buffer of known events", function()
	local state = NetGuard.newState()
	check(not NetGuard.check(state, "hello", {}, true, 0, false), "a string")
	check(not NetGuard.check(state, packet({ "EatClaim" }), { 1 }, true, 0, false), "instances")
	check(not NetGuard.check(state, packet({ "EatClaim" }), {}, false, 0, false), "unreliable")
	check(not NetGuard.check(state, buffer.create(0), {}, true, 0, false), "empty")
	check(not NetGuard.check(state, buffer.create(NetConfig.MAX_PACKET + 1), {}, true, 0, false), "oversized")
	local unknown = buffer.create(1)
	buffer.writeu8(unknown, 0, 250)
	check(not NetGuard.check(state, unknown, {}, true, 0, false), "an unknown event")
	local ragged = buffer.create(1 + NetFrames[ids.EatClaim].size - 1)
	buffer.writeu8(ragged, 0, ids.EatClaim)
	check(not NetGuard.check(state, ragged, {}, true, 0, false), "a cut-off frame")
end)

test("Studio-only events pass only in Studio", function()
	check(not NetGuard.check(NetGuard.newState(), packet({ "DevEat" }), {}, true, 0, false), "live server")
	check(NetGuard.check(NetGuard.newState(), packet({ "DevEat" }), {}, true, 0, true), "Studio")
end)

test("a flood is dropped whole, and the bucket refills", function()
	local state = NetGuard.newState()
	local limit = NetConfig.LIMITS.EatClaim
	local perPacket = 30
	local left = limit.burst
	while left > perPacket do
		check(NetGuard.check(state, packet(claims(perPacket)), {}, true, 0, false), "within the burst")
		left -= perPacket
	end
	check(not NetGuard.check(state, packet(claims(left + 1)), {}, true, 0, false), "one past the burst")
	check(NetGuard.check(state, packet(claims(left)), {}, true, 0, false), "the rest, untouched by the drop")
	check(not NetGuard.check(state, packet(claims(1)), {}, true, 0, false), "nothing left")
	check(NetGuard.check(state, packet(claims(4)), {}, true, 0.1, false), "refilled at its rate")
end)

-- A claim dropped here gets no answer, so its fish would stay hidden on that client.
test("everything an honest client saves up through the longest stall gets through", function()
	local saved = EatConfig.CLAIM_MAX_AGE * EatConfig.EATS_PER_SECOND + EatConfig.EAT_BURST
	local limit = NetConfig.LIMITS.EatClaim
	check(limit.burst >= saved, "the burst is " .. limit.burst .. ", a stall saves " .. saved)
	local state = NetGuard.newState()
	for k = 1, saved do
		check(NetGuard.check(state, packet(claims(1)), {}, true, 0, false), "claim " .. k .. " was dropped")
	end
	local most = (1 + NetFrames[ids.EatClaim].size) * EatConfig.EAT_BURST
	check(most <= NetConfig.MAX_PACKET, "a frame of claims is " .. most .. " bytes")
end)

-- A player's NetDropped attribute replicates, so it's written at most once every TELL_EVERY seconds: what the guard
-- does about each drop, played through as NetGuard.allow plays it (a write at once, or one wait and a write after it).
local function flood(drops: number, seconds: number)
	local state = NetGuard.newState()
	local writes = {} -- { at, count }
	local waiting: number? = nil
	local function due(now: number)
		if waiting and now >= waiting then
			table.insert(writes, { at = waiting, count = NetGuard.told(state, waiting) })
			waiting = nil
		end
	end
	for k = 1, drops do
		local now = (k - 1) * seconds / drops
		due(now)
		local tell, wait = NetGuard.drop(state, now)
		if tell then
			table.insert(writes, { at = now, count = state.dropped })
		elseif wait then
			check(waiting == nil, "a second write was set waiting while one already was")
			check(wait > 0 and wait <= NetConfig.TELL_EVERY, "asked to wait " .. wait .. " s")
			waiting = now + wait
		end
	end
	due(seconds + 2 * NetConfig.TELL_EVERY)
	return state, writes
end

test("the first dropped packet is told at once", function()
	local state = NetGuard.newState()
	local tell, wait = NetGuard.drop(state, 100)
	check(tell and wait == nil and state.dropped == 1, "the first drop writes 1 straight away")
end)

test("a flood of dropped packets is told once a second, and the count is exact", function()
	-- 5,000 junk packets in 10 s: 500 a second
	local state, writes = flood(5000, 10)
	check(state.dropped == 5000, "counted " .. state.dropped .. " of 5000")
	check(#writes <= 10 / NetConfig.TELL_EVERY + 2, #writes .. " writes in 10 s")
	check(writes[#writes].count == 5000, "the last write says " .. writes[#writes].count)
	for i = 2, #writes do
		local gap = writes[i].at - writes[i - 1].at
		check(gap >= NetConfig.TELL_EVERY - 1e-9, "two writes " .. gap .. " s apart")
		check(writes[i].count > writes[i - 1].count, "a write with nothing new to say")
	end
	check(not state.telling, "nothing is left waiting once the last write has run")
end)

test("drops more than a second apart are each told at once", function()
	local state = NetGuard.newState()
	for k = 1, 5 do
		local tell, wait = NetGuard.drop(state, k * (NetConfig.TELL_EVERY + 0.5))
		check(tell and wait == nil, "drop " .. k .. " waited")
	end
	check(state.dropped == 5, "counted " .. state.dropped)
end)

test("two drops inside a second: the second is told when the second is up, not lost", function()
	local state, writes = flood(2, 0.4)
	check(#writes == 2, #writes .. " writes")
	check(writes[1].count == 1 and writes[2].count == 2, "the counts written")
	check(math.abs(writes[2].at - NetConfig.TELL_EVERY) < 1e-9, "the second write at " .. writes[2].at .. " s")
end)

test("hunters remember as far back as a claim can be", function()
	local needed = EatConfig.CLAIM_MAX_AGE * HunterConfig.HZ + 1
	check(HunterConfig.HISTORY >= needed, "HISTORY is " .. HunterConfig.HISTORY .. ", it takes " .. needed)
end)
