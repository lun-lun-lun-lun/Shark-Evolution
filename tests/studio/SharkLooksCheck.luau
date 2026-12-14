--!nocheck
-- Checks the game's shark looks in real Roblox (src/client/Look): a shark in workspace.Sharks is drawn as its
-- species' stand-in and swims with the swimming body; changing its species rebuilds it; far away it's drawn at rest;
-- with a mesh in ReplicatedStorage.SharkMeshes it drives that mesh's bones; deleting the shark deletes its look. Then
-- it times 20 stand-in sharks. Run by tools/studio_check.py in Studio's RunScript task, in edit mode, where nothing
-- renders: it steps the looks itself through SharkLooks.update. Prints [CHECK] lines and a TOTAL FAILURES line.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterPlayer = game:GetService("StarterPlayer")

local SharkRigs = require(ReplicatedStorage.Shared.Swim.SharkRigs)
local SharkLooks = require(StarterPlayer.StarterPlayerScripts.Client.Look.SharkLooks)
local Sight = require(StarterPlayer.StarterPlayerScripts.Client.Look.Sight)

local failures = 0
local function check(ok: boolean, what: string)
	print(string.format("[CHECK] %s %s", if ok then "ok  " else "FAIL", what))
	if not ok then
		failures += 1
	end
end

local function finite(cf: CFrame): boolean
	for _, x in { cf:GetComponents() } do
		if x ~= x or x == math.huge or x == -math.huge then
			return false
		end
	end
	return true
end

local sharks = workspace:FindFirstChild("Sharks") or Instance.new("Folder")
sharks.Name = "Sharks"
sharks.Parent = workspace
local camera = workspace.CurrentCamera
-- Looks from `cframe`. The looks read the camera once a frame (Sight), and no frame passes between this script's steps,
-- so the view is handed to Sight as well, as its setView is for.
local function lookFrom(cframe: CFrame)
	camera.CFrame = cframe
	Sight.setView(cframe)
end
lookFrom(CFrame.lookAt(Vector3.new(0, -30, 40), Vector3.new(0, -40, 0)))

local function newShark(id: number, length: number, species: string, at: CFrame): (Model, Part)
	local model = Instance.new("Model")
	model.Name = "Shark_" .. id
	model:SetAttribute("OwnerUserId", id)
	model:SetAttribute("Length", length)
	model:SetAttribute("Species", species)
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Anchored = false -- unanchored, so its velocity reads back (edit mode runs no physics)
	root.Transparency = 1
	root.Size = Vector3.new(0.3, 0.3, 0.9) * length
	root.CFrame = at
	root.Parent = model
	model.PrimaryPart = root
	model.Parent = sharks
	return model, root
end

SharkLooks.start()
local looks = workspace:WaitForChild("SharkLooks")

-- A lemon shark swimming a curve.
local L = 7.9
local model, root = newShark(1, L, "lemon-shark", CFrame.new(0, -40, 0))
for _ = 1, 50 do
	if SharkLooks.lookOf(model) then
		break
	end
	task.wait(0.02)
end
local look = SharkLooks.lookOf(model)
check(look ~= nil and look.standIn ~= nil, "a shark gets a stand-in look")
local standIn = look and look.standIn
check(
	standIn and #standIn.parts >= 15,
	string.format("the stand-in has a part per bone (%d)", standIn and #standIn.parts or 0)
)
check(standIn and standIn.model.Parent == looks, "the stand-in lives in workspace.SharkLooks")

-- A curving swim well under the surface (the sea is at y = 0, and above the swell a shark counts as airborne).
local DEEP = Vector3.new(0, -40, 0)
local function at(t: number): Vector3
	return DEEP + Vector3.new(2.5 * L * math.sin(0.8 * t), 0.4 * L * math.sin(1.3 * t), 2.5 * L * math.cos(0.5 * t))
end
local function path(t: number): (Vector3, Vector3)
	return at(t), (at(t + 1e-3) - at(t)) / 1e-3
end
local allFinite, worstFollow, spanMin, spanMax, fastest, fastestSpeed = true, 0, math.huge, 0, 0, 0
for i = 1, 360 do
	local t = i / 60
	local p, v = path(t)
	root.CFrame = CFrame.lookAt(p, p + v)
	root.AssemblyLinearVelocity = v
	if i == 200 then
		SharkLooks.play(model, "dodge")
	end
	SharkLooks.update(1 / 60)
	if look.body.hz > fastest then
		fastest, fastestSpeed = look.body.hz, look.velocity.Magnitude
	end
	if i % 20 == 0 then
		local centre = Vector3.zero
		local lo, hi = math.huge, -math.huge
		for _, part in standIn.parts do
			allFinite = allFinite and finite(part.CFrame)
			centre += part.Position
			local along = (part.Position - root.Position):Dot(root.CFrame.LookVector)
			lo, hi = math.min(lo, along), math.max(hi, along)
		end
		centre /= #standIn.parts
		worstFollow = math.max(worstFollow, (centre - root.Position).Magnitude / L)
		spanMin, spanMax = math.min(spanMin, hi - lo), math.max(spanMax, hi - lo)
	end
end
check(allFinite, "every part stays finite while it swims, turns and dodges")
check(
	worstFollow < 0.35,
	string.format("the drawn shark stays on its root (centre at most %.2f lengths off)", worstFollow)
)
check(
	spanMin > 0.45 * L and spanMax < 1.1 * L,
	string.format("its parts' centres span about its length (%.2f to %.2f lengths)", spanMin / L, spanMax / L)
)
check(
	fastest > 1,
	string.format("its tail beats with its speed (up to %.2f Hz, at %.1f studs/s)", fastest, fastestSpeed)
)

-- Changing the species rebuilds it.
model:SetAttribute("Species", "thresher-shark")
task.wait()
local thresher = SharkLooks.lookOf(model)
check(thresher and thresher ~= look and thresher.species == "thresher-shark", "a new species rebuilds the look")
check(standIn.model.Parent == nil, "and the old stand-in is gone")
look = thresher

-- Far away it's drawn at rest, moved as one; back in range it swims again.
SharkLooks.update(1 / 60)
lookFrom(CFrame.lookAt(root.Position + Vector3.new(0, 0, 4000), root.Position))
SharkLooks.update(1 / 60)
check(not look.live, "far from the camera it's drawn at rest")
local before = look.standIn.parts[1].CFrame
root.AssemblyLinearVelocity = Vector3.zero
root.CFrame += Vector3.new(5, 0, 0)
for _ = 1, 60 do -- the drawn snout eases onto a root that moved without a velocity
	SharkLooks.update(1 / 60)
end
check((look.standIn.parts[1].Position - before.Position - Vector3.new(5, 0, 0)).Magnitude < 0.05, "and moved as one")
lookFrom(CFrame.lookAt(root.Position + Vector3.new(0, 10, 40), root.Position))
SharkLooks.update(1 / 60)
check(look.live, "back in range it swims")

-- With an imported mesh (a great white of bones alone here), it drives the mesh's bones. `place` is how the importer
-- left it: turned and scaled about the part's origin.
local meshes = Instance.new("Folder")
meshes.Name = "SharkMeshes"
meshes.Parent = ReplicatedStorage
local function importedGreatWhite(place: CFrame, scale: number): Model
	local rig = SharkRigs["great-white"]
	local mesh = Instance.new("Model")
	mesh.Name = "great-white"
	local part = Instance.new("Part")
	part.Name = "Body"
	part.Parent = mesh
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
		local world = place * CFrame.new(b.head[1] * scale, b.head[2] * scale, b.head[3] * scale)
		local bone = Instance.new("Bone")
		bone.Name = name
		bone.CFrame = (if b.parent then rest[b.parent] else CFrame.identity):Inverse() * world
		bone.Parent = if b.parent then bones[b.parent] else part
		rest[name], bones[name] = world, bone
	end
	return mesh
end
importedGreatWhite(CFrame.identity, 1).Parent = meshes
model:SetAttribute("Length", 36.3)
model:SetAttribute("Species", "great-white")
task.wait()
look = SharkLooks.lookOf(model)
check(look and look.rig ~= nil and look.mesh ~= nil, "with a mesh in SharkMeshes it draws the mesh")
local moved, meshFinite = false, true
for i = 1, 120 do
	local p, v = path(i / 60)
	root.CFrame = CFrame.lookAt(p, p + v)
	root.AssemblyLinearVelocity = v
	SharkLooks.update(1 / 60)
end
for _, bone in look.rig.bones do
	moved = moved or bone.Transform ~= CFrame.identity
	meshFinite = meshFinite and finite(bone.Transform)
end
check(moved and meshFinite, "and swims its bones")

-- An import in metres (3.57 times too big) turned to face -Z: the look measures it, sizes it and fits it, and the
-- export's axes come out turned, so rigid fish can be turned the same way (src/client/Fish/FishLooks.luau).
do
	local SharkRig = require(StarterPlayer.StarterPlayerScripts.Client.Look.SharkRig)
	local metres = 1 / 0.28
	local turned = importedGreatWhite(CFrame.Angles(0, math.pi, 0), metres)
	local scale = SharkRig.scaleOf(turned, "great-white")
	check(math.abs(scale - metres) < 0.01, string.format("an import in metres measures %.3f times the rig", scale))
	local front, up = SharkRig.exportAxes(turned, "great-white")
	check(
		front ~= nil
			and up ~= nil
			and (front - Vector3.new(0, 0, -1)).Magnitude < 1e-3
			and (up - Vector3.yAxis).Magnitude < 1e-3,
		"and its snout's axis comes out turned to -Z, up still up"
	)
	meshes["great-white"]:Destroy()
	turned.Parent = meshes
	-- A new species builds it afresh, at its Length; a new Length alone keeps the look (below).
	model:SetAttribute("Length", 30)
	model:SetAttribute("Species", "thresher-shark")
	task.wait()
	model:SetAttribute("Species", "great-white")
	task.wait()
	look = SharkLooks.lookOf(model)
	local head, tail = look and look.rig.bones[1], nil
	for _, bone in (look and look.rig.bones or {}) do
		if bone.Name == "Head" then
			head = bone
		elseif bone.Name == "Tail" then
			tail = bone
		end
	end
	local rig = SharkRigs["great-white"]
	local expected = 30
		* (rig.bones.Tail.head[3] - rig.bones.Head.head[3])
		/ (
			rig.bones.Head.tail[3]
			- math.min(
				rig.bones.Tail.tail[3],
				rig.bones.TailUpper and rig.bones.TailUpper.tail[3] or math.huge,
				rig.bones.TailLower and rig.bones.TailLower.tail[3] or math.huge
			)
		)
	local span = if head and tail then (head.WorldPosition - tail.WorldPosition).Magnitude else 0
	check(
		math.abs(span - math.abs(expected)) < 0.02 * math.abs(expected),
		string.format("drawn 30 studs long, its head-to-tail bones span %.2f (rig: %.2f)", span, math.abs(expected))
	)
	for i = 1, 60 do
		local p, v = path(i / 60)
		root.CFrame = CFrame.lookAt(p, p + v)
		root.AssemblyLinearVelocity = v
		SharkLooks.update(1 / 60)
	end
	local snout = look and look.mesh and look.rig.part.CFrame * look.rig.snout
	local ahead = snout and (snout - root.Position):Dot(root.CFrame.LookVector) or 0
	check(ahead > 0.3 * 30, string.format("and swims snout first (snout %.1f studs ahead of the root)", ahead))

	-- Growing keeps the look: the same mesh, the same move playing, easing to the new length without a jump.
	local grownLook, grownMesh, grownBody = look, look.mesh, look.body
	local part = look.rig.part
	local startSize = part.Size.Z
	SharkLooks.play(model, "bite")
	model:SetAttribute("Length", 30 * 1.12)
	task.wait()
	check(
		SharkLooks.lookOf(model) == grownLook and look.mesh == grownMesh and look.body == grownBody,
		"growing keeps the look"
	)
	local lastSize, worstJump, playing = part.Size.Z, 0, false
	for i = 1, 240 do
		local p, v = path(i / 60)
		root.CFrame = CFrame.lookAt(p, p + v)
		root.AssemblyLinearVelocity = v
		SharkLooks.update(1 / 60)
		worstJump = math.max(worstJump, math.abs(part.Size.Z - lastSize))
		lastSize = part.Size.Z
		if i == 5 then
			playing = look.body.move == "bite"
		end
	end
	check(playing, "and a move plays on through it")
	check(
		worstJump < 0.01 * startSize,
		string.format("it never jumps: at most %.2f%% of its length in a frame", 100 * worstJump / startSize)
	)
	check(
		math.abs(part.Size.Z / startSize - 1.12) < 0.002 and look.length == 30 * 1.12,
		string.format("and arrives at the new length (%.3f times)", part.Size.Z / startSize)
	)
	local arrived = look.rig.part.CFrame * look.rig.snout
	local grownAhead = (arrived - root.Position):Dot(root.CFrame.LookVector)
	check(
		math.abs(grownAhead / ahead - 1.12) < 0.05,
		string.format("with its snout as far ahead for its new size (%.1f studs)", grownAhead)
	)
end
meshes:Destroy()

-- Deleting the shark deletes its look.
local mesh = look.mesh
model:Destroy()
task.wait()
check(SharkLooks.lookOf(model) == nil and mesh.Parent == nil, "deleting the shark deletes its look")

-- Physics that steps slower than the screen (60 Hz under 180 fps): the root moves every third frame, but it's drawn
-- moving every frame at its velocity, and the body's tail doesn't whip. The bug the user saw on the map (2026-11-01).
do
	local stepped, steppedRoot = newShark(2, L, "lemon-shark", CFrame.new(0, -40, 0))
	for _ = 1, 50 do
		if SharkLooks.lookOf(stepped) then
			break
		end
		task.wait(0.02)
	end
	local steppedLook = SharkLooks.lookOf(stepped)
	lookFrom(CFrame.lookAt(Vector3.new(0, -30, 40), Vector3.new(0, -40, 0)))
	local headPart, tailPart
	for i, bone in steppedLook.standIn.boneOf do
		if bone == steppedLook.body.index.Head and not headPart then
			headPart = steppedLook.standIn.parts[i]
		elseif bone == steppedLook.body.index.Tail then
			tailPart = steppedLook.standIn.parts[i]
		end
	end
	local velocity = Vector3.new(0, 0, -30)
	local start = steppedRoot.CFrame
	local worstStep, worstTurn, prevRel = 0, 0, nil
	local want = velocity.Magnitude / 180
	for i = 1, 540 do
		if i % 3 == 0 then -- a 60 Hz physics step lands
			steppedRoot.CFrame = start + velocity * (i / 180)
		end
		steppedRoot.AssemblyLinearVelocity = velocity
		lookFrom(CFrame.lookAt(steppedRoot.Position + Vector3.new(0, 10, 40), steppedRoot.Position))
		local before = steppedLook.drawnRoot
		SharkLooks.update(1 / 180)
		if i > 180 then
			worstStep = math.max(worstStep, math.abs((steppedLook.drawnRoot - before).Magnitude - want) / want)
			local rel = headPart.CFrame.Rotation:ToObjectSpace(tailPart.CFrame.Rotation)
			if prevRel then
				local _, angle = (prevRel:Inverse() * rel):ToAxisAngle()
				worstTurn = math.max(worstTurn, math.deg(angle))
			end
			prevRel = rel
		end
	end
	check(
		worstStep < 0.25,
		string.format(
			"a root stepped at 60 Hz under 180 fps is drawn moving steadily (steps off by %.0f%% at most)",
			worstStep * 100
		)
	)
	check(
		worstTurn > 0.05 and worstTurn < 4,
		string.format("and its tail beats smoothly against its head (%.2f degrees a frame at most)", worstTurn)
	)
	stepped:Destroy()
end

-- A turned import poses exactly as an unturned one: the body runs in the rig's own frame whatever way the importer
-- faced the model, so the jaw opens down. Before, on a model Studio had turned to face -Z, it shut into the head (the
-- user, 2026-11-01: "it goes in").
do
	local SharkRig = require(StarterPlayer.StarterPlayerScripts.Client.Look.SharkRig)
	local straight = importedGreatWhite(CFrame.identity, 1)
	local turned = importedGreatWhite(CFrame.Angles(0, math.pi, 0), 1)
	straight.Parent, turned.Parent = workspace, workspace
	local a, b = SharkRig.new(straight, "great-white"), SharkRig.new(turned, "great-white")
	local jawVec = Vector3.new(
		SharkRigs["great-white"].bones.Jaw.tail[1] - SharkRigs["great-white"].bones.Jaw.head[1],
		SharkRigs["great-white"].bones.Jaw.tail[2] - SharkRigs["great-white"].bones.Jaw.head[2],
		SharkRigs["great-white"].bones.Jaw.tail[3] - SharkRigs["great-white"].bones.Jaw.head[3]
	)
	local worstPos, worstAngle, chinDrop = 0, 0, 0
	for i = 1, 240 do
		local t = i / 60
		local p = Vector3.new(30 * math.sin(0.7 * t), -60 + 6 * math.sin(1.1 * t), 30 * math.cos(0.5 * t))
		local f = (
			Vector3.new(30 * 0.7 * math.cos(0.7 * t), 6 * 1.1 * math.cos(1.1 * t), -30 * 0.5 * math.sin(0.5 * t))
		).Unit
		local u = (Vector3.yAxis - f * f.Y).Unit
		a.part.CFrame = a:frameFor(p, f, u)
		b.part.CFrame = b:frameFor(p, f, u)
		if i == 1 then
			a:reset()
			b:reset()
		end
		local boost = if t > 2 then 1 else 0
		a:update(1 / 60, 25, boost)
		b:update(1 / 60, 25, boost)
		for k, bone in a.bones do
			local fa, fb = bone.TransformedWorldCFrame, b.bones[k].TransformedWorldCFrame
			worstPos = math.max(worstPos, (fa.Position - fb.Position).Magnitude)
			local _, angle = (fa.Rotation:Inverse() * fb.Rotation):ToAxisAngle()
			worstAngle = math.max(worstAngle, math.deg(math.abs(angle)))
		end
		if i == 240 then
			-- The chin against the head: where the jaw points now, next to where it would with the jaw shut.
			local head = a.bones[a.body.index.Head].TransformedWorldCFrame
			local jaw = a.bones[a.body.index.Jaw].TransformedWorldCFrame
			chinDrop = (head:VectorToWorldSpace(jawVec) - jaw:VectorToWorldSpace(jawVec)):Dot(head.UpVector)
		end
	end
	check(
		worstPos < 1e-2 and worstAngle < 0.5,
		string.format(
			"a turned import poses as an unturned one (bones off by %.1e studs, %.3f degrees)",
			worstPos,
			worstAngle
		)
	)
	check(chinDrop > 0.05, string.format("and boosting opens its jaw downwards (chin %.2f studs down)", chinDrop))
	straight:Destroy()
	turned:Destroy()
end

-- The face: blinks, a squint while biting, focused brows while boosting, and eyes that turn to another shark. A great
-- white of bones alone again, now with face bones (each spun at random at rest, as an importer might leave them).
do
	local SharkFaces = require(ReplicatedStorage.Shared.Swim.SharkFaces)
	local FaceConfig = require(StarterPlayer.StarterPlayerScripts.Client.Look.FaceConfig)
	local data = SharkFaces["great-white"]
	local faced = importedGreatWhite(CFrame.Angles(0, math.pi, 0), 1)
	local headBone = faced:FindFirstChild("Head", true) :: Bone
	local random = Random.new(11)
	local faceBones: { [string]: Bone } = {}
	local i = 0
	for _, name in
		{ "EyeL", "EyeR", "LidUpperL", "LidUpperR", "LidLowerL", "LidLowerR", "LidRestL", "LidRestR", "BrowL", "BrowR" }
	do
		i += 1
		local bone = Instance.new("Bone")
		bone.Name = name
		local axis = Vector3.new(random:NextNumber(-1, 1), random:NextNumber(-1, 1), random:NextNumber(-1, 1)).Unit
		bone.CFrame = CFrame.new(0.3 * i, 0.5, 0.2) * CFrame.fromAxisAngle(axis, random:NextNumber(0, math.pi))
		bone.Parent = headBone
		faceBones[name] = bone
	end
	local faceMeshes = Instance.new("Folder")
	faceMeshes.Name = "SharkMeshes"
	faceMeshes.Parent = ReplicatedStorage
	faced.Parent = faceMeshes
	local shark, sharkRoot = newShark(3, 36.3, "great-white", CFrame.new(0, -60, 0))
	for _ = 1, 50 do
		if SharkLooks.lookOf(shark) then
			break
		end
		task.wait(0.02)
	end
	local faceLook = SharkLooks.lookOf(shark)
	check(faceLook ~= nil and faceLook.face ~= nil, "an imported shark with face bones gets a face")
	local mine: { [string]: Bone } = {}
	for _, d in faceLook.mesh:GetDescendants() do
		if d:IsA("Bone") then
			mine[d.Name] = d
		end
	end
	local function shut(name: string): boolean
		return mine[name].Transform ~= CFrame.identity
	end
	local position = Vector3.new(0, -60, 0)
	local function swim(seconds: number, speed: number, each: ((number) -> ())?)
		for _ = 1, math.floor(seconds * 60) do
			position += Vector3.new(0, 0, -speed / 60)
			sharkRoot.CFrame = CFrame.lookAt(position, position + Vector3.new(0, 0, -1))
			sharkRoot.AssemblyLinearVelocity = Vector3.new(0, 0, -speed)
			lookFrom(CFrame.lookAt(position + Vector3.new(60, 10, 0), position))
			SharkLooks.update(1 / 60)
			if each then
				each(speed)
			end
		end
	end
	local blinks, was = 0, false
	swim(8, 10, function()
		local both = shut("LidUpperL") and shut("LidLowerL")
		if both and not was then
			blinks += 1
		end
		was = both
	end)
	check(blinks >= 1, string.format("it blinks (%d times in 8 s)", blinks))
	SharkLooks.play(shark, "bite")
	local frames, upper, lower = 0, 0, 0
	swim(0.5, 10, function()
		frames += 1
		upper += if shut("LidUpperL") then 1 else 0
		lower += if shut("LidLowerL") then 1 else 0
	end)
	check(
		upper >= 0.8 * frames and lower <= 0.4 * frames,
		string.format("biting squints: upper lids shut %d of %d frames, lower %d", upper, frames, lower)
	)
	swim(1, 10)
	local stats = faceLook.stats
	swim(1.5, stats.boostSpeed)
	local _, browAngle = mine.BrowL.Transform:ToAxisAngle()
	local want = data.angry * FaceConfig.FOCUS_BROW
	check(
		math.abs(math.deg(browAngle) - want) < 0.25 * want,
		string.format("boosting focuses the brows (%.1f degrees, wants %.1f)", math.deg(browAngle), want)
	)
	-- Another shark ahead, above and to its left: the eyes find it, and the left iris slides towards it.
	local otherAt = position + Vector3.new(-15, 25, -45)
	local other, otherRoot = newShark(4, 7.9, "lemon-shark", CFrame.new(otherAt))
	otherRoot.Anchored = true
	for _ = 1, 50 do
		if SharkLooks.lookOf(other) then
			break
		end
		task.wait(0.02)
	end
	swim(1, 10, function()
		otherAt = position + Vector3.new(-15, 25, -45)
		otherRoot.CFrame = CFrame.new(otherAt)
	end)
	local target = faceLook.lookTarget
	check(
		target ~= nil and (target - otherAt).Magnitude < 10,
		string.format("its eyes pick the other shark (%s)", if target then "found" else "none")
	)
	-- The gaze (where the iris sits, as shares of its room along the eye's side and up) against the target's
	-- direction laid on the eye's plane: the eye looks where the target is, give or take the micro-glances.
	local eyeWorld = mine.EyeL.TransformedWorldCFrame
	local toward = if target then (target - eyeWorld.Position).Unit else Vector3.zero
	local miss = math.huge
	for _, eye in faceLook.face.eyes do
		if eye.bone == mine.EyeL then
			local u, v = eyeWorld:VectorToWorldSpace(eye.uUnit), eyeWorld:VectorToWorldSpace(eye.vUnit)
			miss = math.sqrt((eye.gx - toward:Dot(u)) ^ 2 + (eye.gy - toward:Dot(v)) ^ 2)
		end
	end
	check(
		miss < FaceConfig.MICRO_SIZE + 0.08,
		string.format("and its left eye looks at it (gaze off by %.2f of the iris's room)", miss)
	)
	other:Destroy()
	shark:Destroy()
	faceMeshes:Destroy()
end

-- 20 lemon sharks, each swum along its own path for 600 frames: the look's whole cost a frame.
local crowd = {}
for k = 1, 20 do
	local m, r = newShark(100 + k, L, "lemon-shark", CFrame.new(k * 30, -40, 0))
	table.insert(crowd, { model = m, root = r, phase = k * 1.7, home = Vector3.new(k * 30, 0, 0) })
end
task.wait(0.2)
lookFrom(CFrame.lookAt(Vector3.new(300, 0, -120), Vector3.new(300, -40, 0)))
local times = table.create(600, 0)
for i = 1, 600 do
	for _, s in crowd do
		local p, v = path(i / 60 + s.phase)
		s.root.CFrame = CFrame.lookAt(s.home + p, s.home + p + v)
		s.root.AssemblyLinearVelocity = v
	end
	local t0 = os.clock()
	SharkLooks.update(1 / 60)
	times[i] = os.clock() - t0
end
local liveCount = 0
for _, s in crowd do
	local l = SharkLooks.lookOf(s.model)
	if l and l.live then
		liveCount += 1
	end
end
table.sort(times)
local sum = 0
for _, x in times do
	sum += x
end
print(
	string.format(
		"[CHECK] ok   20 stand-in sharks (%d swimming): %.3f ms a frame (p95 %.3f, p99 %.3f), swimming body and part moves",
		liveCount,
		sum / 600 * 1000,
		times[570] * 1000,
		times[594] * 1000
	)
)
for _, s in crowd do
	s.model:Destroy()
end

print(string.format("[RUNNER] TOTAL FAILURES: %d", failures))
