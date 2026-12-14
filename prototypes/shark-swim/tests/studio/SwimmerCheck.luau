--!nocheck
-- Checks the test place's stand-in movement (Tank/Swimmer) on a great white of bones alone: it wanders, steers to a
-- target, boosts, stays near home, keeps the drawn snout on the movement's, and turning the body off puts the bones at
-- rest. Run by tools/studio_check.py in Studio's RunScript task; prints [CHECK] lines and a TOTAL FAILURES line.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterPlayer = game:GetService("StarterPlayer")

local SharkRigs = require(ReplicatedStorage.Shared.Swim.SharkRigs)
local Swimmer = require(StarterPlayer.StarterPlayerScripts.Client.Tank.Swimmer)

local failures = 0
local function check(ok: boolean, what: string)
	print(string.format("[CHECK] %s %s", if ok then "ok  " else "FAIL", what))
	if not ok then
		failures += 1
	end
end

-- A great white's bones under one part, as an import would leave them (rest frames at the heads, unrotated).
local rig = SharkRigs["great-white"]
local model = Instance.new("Model")
model.Name = "SwimmerCheck"
local part = Instance.new("Part")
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

local home = Vector3.new(0, 20, 0)
local swimmer = Swimmer.new(model, "great-white", home, 0)
local L = swimmer.rig.length
check(part.Anchored and not part.CanCollide, "the shark is anchored and doesn't collide")

local swum, farthest, worstSnout = 0, 0, 0
for i = 1, 600 do
	local target = if i > 300 and i <= 420 then home + Vector3.new(0, 0, 3 * L) else nil
	local before = swimmer.snout
	swimmer:update(1 / 60, target, i > 450 and i <= 540)
	swum += (swimmer.snout - before).Magnitude
	farthest = math.max(farthest, (swimmer.snout - home).Magnitude)
	worstSnout = math.max(worstSnout, (swimmer.rig.part.CFrame * swimmer.rig.snout - swimmer.snout).Magnitude)
	if i == 300 then
		-- Cruising at the game's speed for a great white (11 studs a second × (36.25 / 7.9)^0.5, about 0.78 body lengths
		-- a second), easing up from a standstill: about 3.6 in 5 s, looping near home.
		check(swum > 3 * L, string.format("it wanders (swam %.1f body lengths in 5 s)", swum / L))
	elseif i == 420 then
		local toward = (home + Vector3.new(0, 0, 3 * L) - swimmer.snout).Unit
		check(
			swimmer.forward:Dot(toward) > 0.7,
			string.format("it steers to a target (facing cos %.2f)", swimmer.forward:Dot(toward))
		)
	elseif i == 540 then
		check(
			swimmer.speed > 1.8 * L,
			string.format("boost speeds it up (%.2f body lengths a second)", swimmer.speed / L)
		)
	end
end
check(farthest < 3.2 * L, string.format("it stays near home (at most %.2f body lengths away)", farthest / L))
check(worstSnout < 1e-3, "the model's snout stays on the movement's")
check(swimmer.cost > 0, "it times the swimming body")

swimmer:setSwim(false)
local still = true
for _, bone in swimmer.rig.bones do
	still = still and bone.Transform == CFrame.identity
end
check(still, "turning the body off puts the bones at rest")
swimmer:setSwim(true)
swimmer:update(1 / 60, nil, false)
check(swimmer.cost > 0, "turning it back on swims again")

model:Destroy()
print(string.format("[RUNNER] TOTAL FAILURES: %d", failures))
