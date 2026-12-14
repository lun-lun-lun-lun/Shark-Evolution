--!nocheck
-- Runs every entity benchmark in Studio's RunScript task (edit mode), printing one [BENCH] JSON line per result.
-- run.py runs it twice: once in a place built as the game is (--!native where the code has it, and on every bench
-- module), once with every --!native line removed, which is how iPhones run all client code.

local ServerStorage = game:GetService("ServerStorage")
local Bench = ServerStorage:WaitForChild("EntityBench")
local Util = require(Bench.Util)

local sections, sectionOrder = {}, {}
local function section(name, fn)
	sections[name] = fn
	table.insert(sectionOrder, name)
end
local function runSection(name, fn)
	task.wait()
	local t0 = os.clock()
	local ok, err = pcall(fn)
	if not ok then
		print("[BENCH-ERROR] " .. name .. ": " .. tostring(err))
	end
	print(string.format("[BENCH-SECTION] %s %.1f s", name, os.clock() - t0))
end

section("micro", function()
	require(Bench.Micro).run()
end)

section("client", function()
	local Layout = require(Bench.Layout)
	local ClientScan = require(Bench.ClientScan)
	local schools, landmarks, info = Layout.build()
	-- About a tenth of the fish eaten and not back yet.
	local rng = Random.new(4)
	for _, school in schools do
		local mask = school.record.alive
		for i = 1, school.count do
			if rng:NextNumber() < 0.1 then
				mask = bit32.replace(mask, 0, i - 1)
			end
		end
		school.record.alive = mask
	end
	Util.emit("client", "layout", info)
	local folder = Instance.new("Folder")
	folder.Parent = workspace
	local pool = table.create(450)
	for i = 1, 450 do
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Size = Vector3.new(0.4, 0.6, 2)
		p.Parent = folder
		pool[i] = p
	end
	local moveParts = {}
	local legs = {
		{ name = "start", from = Layout.SPAWN, heading = Vector3.new(1, 0, 0.3).Unit },
		{ name = "landmark", from = landmarks[1] + Vector3.new(-150, 0, 0), heading = Vector3.new(1, 0, 0) },
		{ name = "open sea", from = Vector3.new(2900, -60, -2900), heading = Vector3.new(-1, 0, 0) },
	}
	local sharks = {
		{ name = "M shark (6 studs, class 3)", length = 6, class = 3 },
		{ name = "XL shark (25 studs, class 6)", length = 25, class = 6 },
	}
	for _, leg in legs do
		for _, shark in sharks do
			for _, variant in { "current", "optimized", "optimized+lod" } do
				for _, parts in { false, true } do
					local s = ClientScan.new(schools)
					local drawn, moved = 0, 0
					local frame = {
						eye = leg.from,
						mouth = leg.from,
						forward = leg.heading,
						length = shark.length,
						class = shark.class,
						t = 0,
						look = false,
					}
					local summary = Util.frames(600, 30, function(k)
						local step = math.abs(k)
						local eye = leg.from + leg.heading * (step / 60 * 30)
						local shark0 = eye + leg.heading * (3 * shark.length + 10)
						frame.eye = eye
						frame.mouth = shark0 + leg.heading * (0.5 * shark.length)
						frame.t = 1000 + step / 60
						frame.look = step % 8 == 0
						if variant == "current" then
							ClientScan.current(s, frame, pool)
						else
							ClientScan.optimized(s, frame, variant == "optimized+lod", pool)
						end
						if parts then
							local cf = s.moveCFrames
							table.clear(moveParts)
							table.move(pool, 1, #cf, 1, moveParts)
							if #cf > 0 then
								workspace:BulkMoveTo(moveParts, cf, Enum.BulkMoveMode.FireCFrameChanged)
							end
						end
						if k > 0 then
							drawn += #s.moveCFrames
							moved += s.movedSchools
						end
					end)
					summary.leg = leg.name
					summary.shark = shark.name
					summary.variant = variant
					summary.withBulkMoveTo = parts
					summary.fishMovedPerFrame = drawn / 600
					summary.schoolsMovedPerFrame = moved / 600
					summary.evaluationsPerFrame = s.evaluations / 630
					Util.emit("client", "frame", summary)
				end
			end
		end
	end
	folder:Destroy()
end)

section("tierb", function()
	local TierB = require(Bench.TierB)
	-- Two rounds, the layouts in opposite orders, so a slow spell on the PC shows up as a disagreement.
	for round = 1, 2 do
		for _, calm in { false, true } do
			for _, n in { 300, 1000, 2000, 4000 } do
				local w = TierB.world(n, nil, calm)
				local layouts = if round == 1 then { "soa", "vec", "aos", "buf" } else { "buf", "aos", "vec", "soa" }
				for _, layout in layouts do
					local s = TierB[layout](w)
					local stepFn = TierB["step" .. layout:sub(1, 1):upper() .. layout:sub(2)]
					local step = 0
					local summary = Util.frames(if n >= 2000 then 20 else 40, 3, function()
						step += 1
						-- The tight case steps with dt 0, so its schools keep every fish's full neighbours.
						stepFn(s, if calm then 0 else 0.1, step)
					end)
					summary.fish = n
					summary.layout = layout
					summary.calm = calm
					summary.round = round
					summary.usPerFish = summary.p50 / n
					summary.perServerFrameAt10HzMs = summary.p50 / 6 / 1000
					if layout == "soa" then
						summary.meanNeighbours = TierB.meanNeighbours(s)
					end
					Util.emit("tierb", "step", summary)
				end
			end
		end
	end
end)

local field
section("engine", function()
	local Engine = require(Bench.Engine)
	Engine.pooling()
	Engine.moves()
	field = Engine.seabed()
	Engine.queries(field)
end)

section("predators", function()
	local Engine = require(Bench.Engine)
	local Predators = require(Bench.Predators)
	field = field or Engine.seabed()
	local sample = Engine.sampler(field)
	local envs = { rays = Predators.rays(field), field = Predators.fields(field, sample) }
	for _, n in { 20, 100, 400, 1000 } do
		for _, variant in { "rays", "rays, staggered", "field", "decide" } do
			local w = Predators.world(n, field.half, nil, variant ~= "rays")
			local env = if variant:sub(1, 4) == "rays" then envs.rays else envs.field
			local now = 0
			local summary = Util.frames(90, 10, function()
				now += 1 / 15
				Predators.step(w, 1 / 15, now, env, variant == "decide")
			end)
			summary.predators = n
			summary.variant = variant
			summary.usPerPredator = summary.mean / n
			Util.emit("predators", "step", summary)
		end
	end
end)

section("interest", function()
	local Interest = require(Bench.Interest)
	for _, m in { 500, 2000, 5000 } do
		local w = Interest.world(m)
		local s = Interest.state(w)
		for _, way in { "naive", "cells" } do
			local sent, deferred = 0, 0
			local tick = 0
			local summary = Util.frames(60, 5, function(k)
				tick += 1
				Interest.move(w, tick)
				local a, b = Interest[way](w, s)
				if k > 0 then
					sent += a
					deferred += b
				end
			end)
			summary.entities = m
			summary.way = way
			summary.recordsPerPlayerPerTick = sent / 60 / 20
			summary.deferredPerPlayerPerTick = deferred / 60 / 20
			summary.bytesPerPlayerPerSecondAt10Hz = sent / 60 / 20 * 10 * 10
			Util.emit("interest", "tick", summary)
		end
	end
end)

section("experiments", function()
	local Experiments = require(Bench.Experiments)
	for _, name in { "client", "cframes", "parts", "tierB", "interest", "small" } do
		local ok, err = pcall(Experiments[name])
		if not ok then
			print("[BENCH-ERROR] experiments." .. name .. ": " .. tostring(err))
		end
	end
end)

local order = ServerStorage:FindFirstChild("BenchOrder")
if order and order.Value ~= "" then
	sectionOrder = string.split(order.Value, ",")
end
print("[BENCH-ORDER] " .. table.concat(sectionOrder, ","))
for _, name in sectionOrder do
	if sections[name] then
		runSection(name, sections[name])
	end
end
print("[BENCH-DONE]")
