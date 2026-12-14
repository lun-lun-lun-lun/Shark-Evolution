--!nocheck
-- Checks SharkRig in real Roblox without an imported mesh: builds a great white's bones alone (turned, shifted and
-- with every bone's rest frame spun at random, as an importer might leave them), swims them along a path, playing the
-- goblin shark's slingshot on the way so the jaw also moves, and checks each driven bone's TransformedWorldCFrame
-- against the swimming body's output. Run by tools/studio_check.py in
-- Studio's RunScript task, in edit mode; it prints [CHECK] lines and a TOTAL FAILURES line.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterPlayer = game:GetService("StarterPlayer")

local Swim = ReplicatedStorage.Shared.Swim
local SharkRigs = require(Swim.SharkRigs)
local SharkRig = require(StarterPlayer.StarterPlayerScripts.Client.Look.SharkRig)

local failures = 0
local function check(ok: boolean, what: string)
	print(string.format("[CHECK] %s %s", if ok then "ok  " else "FAIL", what))
	if not ok then
		failures += 1
	end
end

local NAME = "great-white"
local rig = SharkRigs[NAME]
local TURN = CFrame.Angles(0, math.pi, 0) -- an importer facing the model the other way
local SHIFT = Vector3.new(0.5, 2, -1.25)
local function imported(h)
	return TURN:VectorToWorldSpace(Vector3.new(h[1], h[2], h[3])) + SHIFT
end

-- The bones, parents first, each with a random rest spin.
local model = Instance.new("Model")
model.Name = "SharkRigCheck"
local part = Instance.new("Part")
part.Name = "Body"
part.Anchored = true
part.Size = Vector3.new(4, 4, 4)
part.Parent = model
local names = {}
for name in rig.bones do
	table.insert(names, name)
end
local function depth(name)
	local d = 0
	local b = rig.bones[name]
	while b and b.parent do
		d += 1
		b = rig.bones[b.parent]
	end
	return d
end
table.sort(names, function(a, b)
	return depth(a) < depth(b) or (depth(a) == depth(b) and a < b)
end)
local random = Random.new(11)
local rest, bones = {}, {}
for _, name in names do
	local b = rig.bones[name]
	local axis = random:NextUnitVector()
	local world = CFrame.new(imported(b.head)) * CFrame.fromAxisAngle(axis, random:NextNumber(0, math.pi))
	local parentRest = if b.parent then rest[b.parent] else CFrame.identity
	local bone = Instance.new("Bone")
	bone.Name = name
	bone.CFrame = parentRest:Inverse() * world
	bone.Parent = if b.parent then bones[b.parent] else part
	rest[name], bones[name] = world, bone
end
model.Parent = workspace

-- Which rig is it, and how well does the layout fit?
local found, miss = SharkRig.identify(model)
check(found == NAME, string.format("identify picks %s (got %s)", NAME, tostring(found)))
check(miss < 1e-4, string.format("the layout fits the bones (miss %.2e of its size)", miss))

local shark = SharkRig.new(model, NAME)
local L = shark.length
check(math.abs(L - 30.4189) < 0.01, string.format("body length %.4f studs (the export's is 30.4189)", L))

-- frameFor puts the snout where asked, facing the way asked.
local snout, forward, up = Vector3.new(3, 4, 5), Vector3.new(1, 0.2, -0.3).Unit, Vector3.yAxis
up = (up - forward * up:Dot(forward)).Unit
local cf = shark:frameFor(snout, forward, up)
part.CFrame = cf
check((cf * shark.snout - snout).Magnitude < 1e-4, "frameFor puts the snout at the target")
local nose = (cf * shark.snout - cf * imported(rig.bones.Chest.head)).Unit
check(nose:Dot(forward) > 0.95, string.format("frameFor points the snout the way asked (cos %.3f)", nose:Dot(forward)))

-- Swim a path: speed up, turn hard, roll, shoot the jaws out, then check every bone's drawn frame against the body's
-- output.
shark:reset()
local function mul(ax, ay, az, aw, bx, by, bz, bw)
	return ax * bw + aw * bx + ay * bz - az * by,
		ay * bw + aw * by + az * bx - ax * bz,
		az * bw + aw * bz + ax * by - ay * bx,
		aw * bw - ax * bx - ay * by - az * bz
end
local worstPos, worstAng, mostShift = 0, 0, 0
local function path(t)
	return Vector3.new(0.6 * L * math.sin(1.3 * t), 0.25 * L * math.sin(2.1 * t), 0.6 * L * math.cos(0.9 * t))
end
for i = 1, 300 do
	local t = i / 60
	local p = path(t)
	local f = (path(t + 1e-3) - path(t - 1e-3)).Unit
	local u = (Vector3.yAxis - f * f.Y).Unit
	part.CFrame = shark:frameFor(p, f, u)
	if i == 60 then
		shark:play("slingshot", 1)
	end
	shark:update(1 / 60, (path(t + 1e-3) - path(t - 1e-3)).Magnitude / 2e-3, if t > 2 and t < 3 then 1 else 0)
	mostShift = math.max(mostShift, shark.body.jawShift.Magnitude / shark.body.TL)
	if i % 30 == 0 then
		local body = shark.body
		for k, bone in shark.bones do
			local o = 4 * (k - 1)
			local want = body.headPos[k]
			local drawn = bone.TransformedWorldCFrame
			worstPos = math.max(worstPos, (drawn.Position - Vector3.new(want.X, want.Y, want.Z)).Magnitude / L)
			local qx, qy, qz, qw = mul(
				body.outQ[o + 1],
				body.outQ[o + 2],
				body.outQ[o + 3],
				body.outQ[o + 4],
				shark.restQ[o + 1],
				shark.restQ[o + 2],
				shark.restQ[o + 3],
				shark.restQ[o + 4]
			)
			local expected = CFrame.new(0, 0, 0, qx, qy, qz, qw)
			local _, angle = (drawn.Rotation:Inverse() * expected):ToAxisAngle()
			worstAng = math.max(worstAng, math.deg(math.abs(angle)))
		end
	end
end
check(worstPos < 1e-4, string.format("every bone's drawn head matches the body (worst %.2e of its length)", worstPos))
check(worstAng < 0.05, string.format("every bone's drawn rotation matches the body (worst %.4f degrees)", worstAng))
check(
	mostShift > 0.05,
	string.format("the slingshot shot the jaw out by %.3f of the shark's length, its bone with it", mostShift)
)

-- The snout ends up at the lead, as the movement put it: the Head bone's tail.
local headIndex = shark.body.index.Head
local head = shark.bones[headIndex].TransformedWorldCFrame
local restHead = rest.Head
local snoutRest = imported(rig.bones.Head.tail)
local drawnSnout = head * (restHead:Inverse() * snoutRest)
local leadSnout = part.CFrame * shark.snout
check(
	(drawnSnout - leadSnout).Magnitude / L < 0.08,
	string.format(
		"the drawn snout stays near the movement's (%.3f of the body; the head sways with the beat)",
		(drawnSnout - leadSnout).Magnitude / L
	)
)

-- Clearing puts the bones back at rest.
shark:clear()
local still = true
for _, bone in shark.bones do
	still = still and bone.Transform == CFrame.identity
end
check(still, "clear() puts every driven bone back at rest")

model:Destroy()
print(string.format("[RUNNER] TOTAL FAILURES: %d", failures))
