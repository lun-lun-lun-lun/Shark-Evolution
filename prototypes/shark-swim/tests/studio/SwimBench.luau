--!nocheck
-- Times the swimming body for 20 sharks in real Roblox: 20 great-white rigs of bones alone (no mesh, so no skinning
-- cost), each swum along its own path for 600 frames at 60 Hz, first with every bone's Transform written, then the
-- swimming body alone. Prints the time per frame for all 20 (mean, p95, p99). Run by tools/studio_check.py, in edit
-- mode on whatever machine runs it: a PC figure compares versions, it isn't a phone measurement.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterPlayer = game:GetService("StarterPlayer")

local SharkRigs = require(ReplicatedStorage.Shared.Swim.SharkRigs)
local SharkRig = require(StarterPlayer.StarterPlayerScripts.Client.Look.SharkRig)

local SHARKS, FRAMES, DT = 20, 600, 1 / 60
local rig = SharkRigs["great-white"]

local function build(k)
	local model = Instance.new("Model")
	model.Name = "Bench" .. k
	local part = Instance.new("Part")
	part.Anchored = true
	part.Parent = model
	local names = {}
	for name in rig.bones do
		table.insert(names, name)
	end
	local function depth(name)
		local d, b = 0, rig.bones[name]
		while b and b.parent do
			d, b = d + 1, rig.bones[b.parent]
		end
		return d
	end
	table.sort(names, function(a, b)
		return depth(a) < depth(b) or (depth(a) == depth(b) and a < b)
	end)
	local rest, bones = {}, {}
	for _, name in names do
		local b = rig.bones[name]
		local world = CFrame.new(b.head[1], b.head[2], b.head[3])
		local bone = Instance.new("Bone")
		bone.Name = name
		bone.CFrame = (if b.parent then rest[b.parent] else CFrame.identity):Inverse() * world
		bone.Parent = if b.parent then bones[b.parent] else part
		rest[name], bones[name] = world, bone
	end
	model.Parent = workspace
	return SharkRig.new(model, "great-white"), part
end

local sharks = {}
for k = 1, SHARKS do
	local shark, part = build(k)
	table.insert(sharks, { shark = shark, part = part, phase = k * 1.7, home = Vector3.new(k * 60, 0, 0) })
end

local function run(write)
	local times = table.create(FRAMES, 0)
	for _, s in sharks do
		s.shark:reset()
	end
	for i = 1, FRAMES do
		local t0 = os.clock()
		for _, s in sharks do
			local L = s.shark.length
			local t = i * DT + s.phase
			local p = s.home
				+ Vector3.new(0.6 * L * math.sin(1.3 * t), 0.25 * L * math.sin(2.1 * t), 0.6 * L * math.cos(0.9 * t))
			local f =
				Vector3.new(0.78 * L * math.cos(1.3 * t), 0.525 * L * math.cos(2.1 * t), -0.54 * L * math.sin(0.9 * t))
			local speed = f.Magnitude
			f = f.Unit
			s.part.CFrame = s.shark:frameFor(p, f, (Vector3.yAxis - f * f.Y).Unit)
			if write then
				s.shark:update(DT, speed, 0)
			else
				s.shark.body:step(DT, (s.part.CFrame * s.shark.snout) :: any, 0, 0, 0, 1, speed / L, 0)
			end
		end
		times[i] = os.clock() - t0
	end
	table.sort(times)
	local sum = 0
	for _, x in times do
		sum += x
	end
	return sum / FRAMES * 1000, times[math.ceil(0.95 * FRAMES)] * 1000, times[math.ceil(0.99 * FRAMES)] * 1000
end

run(true) -- warm up
local m1, p95a, p99a = run(true)
local m2, p95b, p99b = run(false)
print(
	string.format(
		"[CHECK] ok   %d sharks, swimming body and bone Transforms: %.3f ms a frame (p95 %.3f, p99 %.3f)",
		SHARKS,
		m1,
		p95a,
		p99a
	)
)
print(
	string.format(
		"[CHECK] ok   %d sharks, swimming body alone: %.3f ms a frame (p95 %.3f, p99 %.3f)",
		SHARKS,
		m2,
		p95b,
		p99b
	)
)
for _, s in sharks do
	s.part.Parent:Destroy()
end
print("[RUNNER] TOTAL FAILURES: 0")
