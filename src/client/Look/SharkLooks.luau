--!strict
--!native
-- Spec: wiki/systems/animation.md ("Swimming body", In the game)
-- Draws every player shark in workspace.Sharks on this client and swims it with the swimming body each frame, from
-- its physics root (your own shark's speed, boost and leaps from the movement's state, the others' from the root).
-- A shark is drawn as the imported stud-model mesh when ReplicatedStorage.SharkMeshes holds one for its species, and
-- as a stand-in of parts until then. An imported shark's face comes alive too (SharkFace). As a shark grows or shrinks
-- its look eases to its Length and is scaled in place, keeping its swing and any move it's playing (growth.md). Cosmetic
-- only: nothing here feeds back into movement or bites.
--
-- What isn't seen isn't swum (rendering.md): a shark that can't be on screen keeps where it was last drawn, bones and
-- all, until it could be seen again or the camera turns to where it was left. One that is seen swims every frame when
-- it's big on screen and every second or third frame when it's small (Quality's sharkFull, sharkMid and their
-- intervals), and on weak devices only the biggest few on screen swim at all. Your own shark always swims every frame,
-- with every fin; on weak devices its frame is taken in fewer substeps (Quality's ownSteps), and a small shark there
-- poses only its tail's lobes (finsFull). Every shark's mesh is moved in one BulkMoveTo a frame.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EatConfig = require(Shared:WaitForChild("Eating"):WaitForChild("EatConfig"))
local Growth = require(Shared:WaitForChild("Eating"):WaitForChild("Growth"))
local Swim = Shared:WaitForChild("Swim")
local SharkRigs = require(Swim:WaitForChild("SharkRigs"))
local SwimBody = require(Swim:WaitForChild("SwimBody"))
local SwimConfig = require(Swim:WaitForChild("SwimConfig"))
local MovementConfig = require(Shared:WaitForChild("Movement"):WaitForChild("MovementConfig"))
local SwimStep = require(Shared:WaitForChild("Movement"):WaitForChild("SwimStep"))
local Movement = script.Parent.Parent:WaitForChild("Movement")
local SharkController = require(Movement:WaitForChild("SharkController"))
local SharkRagdoll = require(Movement:WaitForChild("SharkRagdoll"))
local RagdollConfig = require(Shared:WaitForChild("Movement"):WaitForChild("RagdollConfig"))
local FishLooks = require(script.Parent.Parent:WaitForChild("Fish"):WaitForChild("FishLooks"))
local Sfx = require(script.Parent.Parent:WaitForChild("Sfx"):WaitForChild("Sfx"))
local FaceConfig = require(script.Parent:WaitForChild("FaceConfig"))
local SharkFace = require(script.Parent:WaitForChild("SharkFace"))
local SharkRig = require(script.Parent:WaitForChild("SharkRig"))
local Sight = require(script.Parent:WaitForChild("Sight"))
local StandIn = require(script.Parent:WaitForChild("StandIn"))
local Quality = require(script.Parent.Parent:WaitForChild("Quality"))

local SharkLooks = {}

-- Called at the end of each frame's drawing, once every shark is posed (the riders sit on them: RiderLooks).
SharkLooks.afterUpdate = nil :: ((dt: number) -> ())?
-- And after that, once the riders are posed too (what the sharks and riders leave in the water: SwimFx).
SharkLooks.afterRiders = nil :: ((dt: number) -> ())?

local DEFAULT_SPECIES = "lemon-shark" -- the starter, until sharks have species
-- the drawn snout sits this many lengths ahead of the physics root, so the root is mid-body (the ragdoll on land is laid
-- out under the root so too)
local SNOUT_AHEAD = RagdollConfig.SNOUT_AHEAD
local MIN_APPARENT = 0.015 -- a shark shorter than this share of its distance from the camera is drawn at rest
local VELOCITY_EASE = 12 -- per second: the velocity the body reads is eased, so a jittery root doesn't twitch it
local BOOST_EASE = 6 -- per second
-- Your own shark surging through a speed ring this much over its top speed looks boosted.
local RING_LOOK = 1.05
local MAX_BANK_ACCEL = 8 -- body lengths per second squared: a harder sideways jolt (a teleport) banks no further
local BANK_HANDOVER = 12 -- per second: leaving the water, the bank it was in fades as the root's own roll takes over
-- Physics can step a shark slower than the screen draws (Roblox's adaptive timestepping stepped it at about 60 Hz under
-- a 180 fps screen), so its root stands still for a frame or two and then jumps, and a body following that whips its
-- tail. The root is drawn running on at its velocity instead, closing on where physics has it at LEAD_CATCH_UP a
-- second; its turn is taken as it is, so turns don't lag. A jump of more than LEAD_SNAP lengths (a teleport) is taken
-- at once, and the body straightened there.
local LEAD_CATCH_UP = 12
local LEAD_SNAP = 1.5
-- Starting a boost under water plays this move, over anything else playing, at most once every BOOST_ROLL_COOLDOWN
-- seconds, so spamming Boost
-- can't spam the roll. Another shark's boost is read off its eased boost passing BOOST_ROLL_START.
local BOOST_ROLL = "roll"
local BOOST_ROLL_COOLDOWN = 3
local BOOST_ROLL_START = 0.5
-- A spin held in the air winds up (MovementConfig SPIN_BUILD), and the body curls toward its belly into a wheel as it
-- does: not at all up to WHEEL_START times the shark's own base spin rate, all the way (WHEEL_MAX_DEG at each end) by
-- WHEEL_FULL times it, easing at WHEEL_EASE a second. It uncurls as the spin slows or the shark lands.
local WHEEL_START = 1.3
local WHEEL_FULL = 3.5
local WHEEL_MAX_DEG = 150
local WHEEL_EASE = 6
-- On land your own shark is drawn as its ragdoll lies (SharkRagdoll), and another shark still on its root. Only your own
-- on the box, before its ragdoll is built or where one can't be made, wiggles on its belly while the movement hops it
-- (MovementConfig LAND_*): its tail beats as if it swam LAND_WIGGLE_IDLE lengths a second lying still, up to
-- LAND_WIGGLE_HOP while it hops, by its speed over the ground against LAND_WIGGLE_SPEED lengths a second, with up to
-- LAND_WIGGLE_BOOST of a boost's wider sweep. Another shark is on land when it's out of the water with the ground
-- within MovementConfig.LAND_REACH under it (a ray every LAND_CHECK seconds).
local LAND_WIGGLE_IDLE = 0.8
local LAND_WIGGLE_HOP = 3.5
local LAND_WIGGLE_SPEED = 0.8
local LAND_WIGGLE_BOOST = 0.8
local LAND_CHECK = 0.1
-- Thrashing (Eating, CarcassLooks): it stays on for THRASH_HOLD seconds after it's last asked for, and eases in at
-- THRASH_IN and out at THRASH_OUT a second.
local THRASH_HOLD = 0.12
local THRASH_IN = 14
local THRASH_OUT = 7
-- What's in its jaws hangs this many lengths behind the drawn snout, as the physics' mouth is behind the physics' snout.
local JAWS_BEHIND = 0.08
-- A shark counts as on screen while any of a ball SEEN_REACH lengths plus SEEN_MARGIN studs round its drawn root could
-- be: room for its whole body, its rider, what's in its jaws and its shadow.
local SEEN_REACH = 1.2
local SEEN_MARGIN = 12
-- A shark smaller on screen than Quality's sharkFull swims at most once every sharkMidEvery seconds, and smaller than
-- its sharkMid once every sharkFarEvery, each time for all the time since, in one substep.
--
-- One swimming every frame takes its frame in substeps of SwimConfig.MAX_STEP (1/60 s). The reference asks for a
-- second substep the moment a frame is a hair over that, which at 60 frames a second is every other frame and at 30 a
-- third substep every other frame: half as much work again for the same look. So the game counts them with a little
-- slack (SwimBody.stepsFor), and below the top quality level a body takes no more than the level's sharkSteps, or
-- for your own shark its ownSteps: at the levels that cap it a device can't hold 60 frames a second, and at 30 two
-- substeps were your own shark's body worked out twice a frame. SwimBody itself steps as the reference does when it
-- isn't told how many.
-- Which sharks are biggest on screen is worked out this often, for Quality's caps on how many swim and have faces.
-- A small shark's swim is for all the time since its last, and SwimBody cuts a step longer than SwimConfig.MAX_DT
-- (1/15 s) short, which would swim it slow. So it swims a frame early rather than run more than LOD_OVER times that:
-- at 30 frames a second and up the gaps fit, and below about 26 a small shark swims every frame.
local LOD_OVER = 1.15
local RANK_EVERY = 0.25
-- A shark already swimming (or with its face moving, or its rider drawn) keeps on until it's this many places past
-- the quality level's cap: two sharks trading places at the edge of the cap don't start and stop by turns, which shows
-- (a body snapping straight and back) and costs (an avatar parented and unparented).
local RANK_KEEP = 2
SharkLooks.RANK_KEEP = RANK_KEEP
-- A shark that couldn't be seen last frame, and still can't, is only looked at properly this often (for its boost's
-- sound, and so its speed and lean aren't stale when it swims into view): the frames between cost one read of where
-- its root is.
local UNSEEN_EVERY = 0.1
-- Whether another shark is out of the water takes the sea's height over it, which is the waves worked out there. It's
-- kept for SURFACE_EVERY seconds (as SwimFx keeps it for its effects), not worked out every frame for every shark
-- within the swell's reach of the surface; so another shark's leap can read as one up to that long late. Sharks take
-- their turns SURFACE_TURNS to a gap, so the ones near the surface don't all work it out on the same frame.
local SURFACE_EVERY = 0.1
local SURFACE_TURNS = 6
-- A small shark on a weak device poses only its tail's lobes (Quality's finsFull). It goes back to every fin only once
-- it's LOBES_BACK times the size on screen it went rigid at: decided afresh each swim, a shark whose size sat on the
-- line had its fins jump between rest and their pose several times a second (found by review, 2026-11-21).
local LOBES_BACK = 1.15
-- A growing shark's mesh is scaled again each time its drawn length has moved this share from the size it was last
-- scaled to (EatConfig.GROW_SCALE_STEP, 0.25%, for your own at every quality level, and for every shark at the top
-- two): sixteen Model:ScaleTo calls for one growth step of 4%. At the two lowest levels another shark's is scaled in
-- steps of 1%, four a growth step. Arriving, it's scaled to its length exactly, at every level.
local GROW_STEP_OTHERS: { [number]: number } = {
	[0] = 0.01,
	[1] = 0.01,
	[2] = EatConfig.GROW_SCALE_STEP,
	[3] = EatConfig.GROW_SCALE_STEP,
}

export type Look = {
	model: Model,
	root: BasePart,
	species: string,
	length: number, -- as drawn: easing to goal
	goal: number, -- the shark's Length
	lengthRate: number, -- how fast length is moving, studs a second
	scaled: number, -- the length its mesh or parts were last scaled to
	stats: SwimStep.Stats, -- its movement numbers, for reading boost off its speed
	body: SwimBody.SwimBody,
	standIn: StandIn.StandIn?,
	rig: SharkRig.SharkRig?,
	mesh: Model?,
	face: SharkFace.SharkFace?,
	faceLive: boolean, -- its face moving, rather than at rest
	wheel: number, -- how far it's curled into a wheel now, radians at each end
	onLand: boolean, -- another shark's, from the last LAND_CHECK
	landAt: number, -- os.clock() of that check
	surfaceY: number, -- the sea's height over another shark, as last worked out
	surfaceAt: number, -- os.clock() it's next worked out (SURFACE_EVERY)
	lobesOnly: boolean, -- only its tail's lobes were posed at its last swim (LOBES_BACK)
	lookTimer: number, -- seconds to its eyes' next look round
	lookTarget: Vector3?, -- what its eyes are on
	pivotOffset: CFrame,
	drawnRoot: Vector3, -- where its root is drawn, smoothed (lead)
	ownDrawn: CFrame?, -- your own shark's drawn turn (ownFrame)
	up: Vector3,
	onRoot: boolean, -- its up is on the root's (in the air, on land) rather than banked
	bankLeft: number, -- radians of the bank it left the water in, fading
	velocity: Vector3,
	boost: number,
	boosting: boolean, -- boosting at the last frame, to catch a boost starting
	rolledAt: number, -- os.clock() of its last boost roll
	thrash: number, -- how hard it's thrashing now, 0 to 1
	thrashUntil: number, -- os.clock() it stops being asked for
	thrashAmount: number, -- how hard it's asked to, 0 to 1: less the harder what it holds is to throw about
	live: boolean, -- swimming, rather than drawn at rest
	airborne: boolean, -- out of the water and off the ground, as drawn this frame
	grounded: boolean, -- on land, as drawn this frame
	mine: boolean, -- your own shark
	owner: number, -- its OwnerUserId
	connections: { RBXScriptConnection },
	parts: { BasePart }, -- what draws it, for fading your own shark out as the camera closes in
	offsets: { CFrame }, -- a mesh's parts, each from the rig's part: they're moved together
	fade: number, -- the LocalTransparencyModifier its parts have now
	-- What it's drawn with this frame (the header's last paragraph):
	near: boolean, -- big enough on screen to swim, were it seen
	seen: boolean, -- it could be on screen
	placing: boolean, -- its mesh was put where it's drawn this frame: it, or where it was left, could be on screen
	fresh: boolean, -- just built: its mesh is still where its template was, so its first frame places it whatever's seen
	-- A move asked for since its last frame (SharkLooks.play): played again if that frame straightens the body, which
	-- would otherwise drop it (a shark moved by the server that eats where it lands lost its bite).
	asked: string?,
	askedDir: number?,
	apparent: number, -- its length over its distance from the camera
	rank: number, -- its place among the sharks by how big they are on screen, 1 the biggest (your own first)
	posed: boolean, -- its bones, or its stand-in's parts, are off their rest
	pending: number, -- seconds since its body last swam
	swam: number, -- seconds its body swam for this frame: none on a frame it sits out
	idle: number, -- seconds since it was last looked at properly (UNSEEN_EVERY)
	placedAt: Vector3, -- where its drawn root was when its mesh was last moved
}

local looks: { [Model]: Look } = {}
local folder: Folder
-- This frame's moves: every mesh's parts, in one BulkMoveTo.
local moveParts: { BasePart } = {}
local moveFrames: { CFrame } = {}
local ranked: { Look } = {}
local rankAt = 0
local surfaceTurn = 0 -- whose turn the last new shark's first look at the sea's height took (SURFACE_TURNS)
-- How faded your own shark is drawn, from the camera (SharkLooks.setOwnFade).
local ownFade = 0

-- The rig's layout scaled to `length` studs, snout to tail tip, and its total length as built.
local function scaledLayout(species: string, length: number): ({ [string]: StandIn.Bone }, number)
	local rig = SharkRigs[species] or SharkRigs[DEFAULT_SPECIES]
	local bones = rig.bones
	local tipZ = bones.Tail.tail[3]
	for _, name in { "TailUpper", "TailLower", "TailWhip" } do
		if bones[name] then
			tipZ = math.min(tipZ, bones[name].tail[3])
		end
	end
	local built = bones.Head.tail[3] - tipZ
	local k = length / built
	local layout: { [string]: StandIn.Bone } = {}
	for name, b in bones do
		layout[name] = {
			parent = b.parent,
			head = { b.head[1] * k, b.head[2] * k, b.head[3] * k },
			tail = { b.tail[1] * k, b.tail[2] * k, b.tail[3] * k },
		}
	end
	return layout, built
end

local function drop(look: Look)
	for _, c in look.connections do
		c:Disconnect()
	end
	if look.standIn then
		look.standIn:destroy()
	end
	if look.mesh then
		look.mesh:Destroy()
	end
	looks[look.model] = nil
end

local function build(model: Model)
	local old = looks[model]
	if old then
		drop(old)
	end
	local root = model:FindFirstChild("Root")
	if not root or not root:IsA("BasePart") then
		return
	end
	local lengthAttribute = model:GetAttribute("Length")
	local length: number = if type(lengthAttribute) == "number" and lengthAttribute > 0 then lengthAttribute else 7.9
	local speciesAttribute = model:GetAttribute("Species")
	local species: string = if type(speciesAttribute) == "string" and SharkRigs[speciesAttribute]
		then speciesAttribute
		else DEFAULT_SPECIES
	local base = model:GetAttribute("BaseLength")
	local look = {
		model = model,
		root = root,
		species = species,
		length = length,
		goal = length,
		lengthRate = 0,
		scaled = length,
		stats = SwimStep.stats(length, if type(base) == "number" then base else length),
		pivotOffset = CFrame.identity,
		drawnRoot = root.Position,
		ownDrawn = nil,
		up = root.CFrame.UpVector,
		onRoot = false,
		bankLeft = 0,
		velocity = Vector3.zero,
		boost = 0,
		boosting = false,
		rolledAt = -math.huge,
		thrash = 0,
		thrashUntil = 0,
		thrashAmount = 1,
		faceLive = false,
		wheel = 0,
		onLand = false,
		landAt = 0,
		surfaceY = math.huge,
		surfaceAt = 0,
		lobesOnly = false,
		lookTimer = 0,
		live = false,
		airborne = false,
		grounded = false,
		mine = false,
		owner = 0,
		connections = {},
		parts = {},
		offsets = {},
		fade = 0,
		near = false,
		seen = false,
		placing = false,
		fresh = true,
		asked = nil,
		askedDir = nil,
		apparent = 0,
		rank = math.huge, -- until it's ranked (at once: build asks for it), it counts against every cap
		posed = false,
		pending = 0,
		swam = 0,
		idle = 0,
		placedAt = Vector3.new(0, 1e9, 0),
	} :: Look
	local ownerAttribute = model:GetAttribute("OwnerUserId")
	look.owner = if type(ownerAttribute) == "number" then ownerAttribute else 0
	rankAt = 0
	-- The imported mesh if there is one, else the stand-in.
	local meshes = ReplicatedStorage:FindFirstChild("SharkMeshes")
	local template = meshes and meshes:FindFirstChild(species)
	if template and template:IsA("Model") then
		local mesh = template:Clone()
		for _, d in mesh:GetDescendants() do
			if d:IsA("BasePart") then
				d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch = true, false, false, false
			elseif d:IsA("SurfaceAppearance") and d:GetAttribute("Tint") then
				-- Made for tinting enemies (FishLooks.tint, tools/tint_ready.py): a player's shark draws as it was imported.
				d:Destroy()
			end
		end
		mesh.Parent = folder
		-- The importer may not keep the export's studs, so measure the import against the rig before sizing it.
		local _, built = scaledLayout(species, length)
		local grow = length / (built * SharkRig.scaleOf(mesh, species))
		if math.abs(grow - 1) > 0.01 then
			mesh:ScaleTo(mesh:GetScale() * grow)
		end
		local rig = SharkRig.new(mesh, species, length)
		look.mesh, look.rig, look.body = mesh, rig, rig.body
		look.pivotOffset = rig.part.CFrame:Inverse() * mesh:GetPivot()
		look.face = SharkFace.new(rig, species, look.owner)
	else
		local layout = scaledLayout(species, length)
		local body = SwimBody.new(layout :: any, SwimConfig.profileFor(species), { length = length })
		look.body = body
		look.standIn = StandIn.new(species, layout, body.index, folder)
	end
	if look.mesh and look.rig then
		local from = look.rig.part.CFrame
		for _, d in (look.mesh :: Model):GetDescendants() do
			if d:IsA("BasePart") then
				table.insert(look.parts, d)
				table.insert(look.offsets, (from:ToObjectSpace(d.CFrame)))
			end
		end
	elseif look.standIn then
		look.parts = (look.standIn :: StandIn.StandIn).parts
	end
	table.insert(
		look.connections,
		model:GetAttributeChangedSignal("Length"):Connect(function()
			local grown = model:GetAttribute("Length")
			if type(grown) == "number" and grown > 0 then
				look.goal = grown
			end
		end)
	)
	table.insert(
		look.connections,
		model:GetAttributeChangedSignal("Species"):Connect(function()
			build(model)
		end)
	)
	table.insert(
		look.connections,
		model.AncestryChanged:Connect(function(_, parent)
			if not parent and looks[model] then
				drop(looks[model])
			end
		end)
	)
	looks[model] = look
end

-- Eases the drawn length to the shark's Length and scales the look in place when it's moved far enough to matter, which
-- is too little to see: `step` of its last scaled size (EatConfig.GROW_SCALE_STEP, or GROW_STEP_OTHERS for another
-- player's shark). `atOnce` skips the easing: it's too far off to see, or it's just been moved.
local function grow(look: Look, dt: number, atOnce: boolean, step: number)
	if look.length == look.goal then
		return
	end
	local length, rate = look.goal, 0
	if not atOnce then
		length, rate = Growth.easeLength(look.length, look.lengthRate, look.goal, dt)
	end
	look.length, look.lengthRate = length, rate
	SwimStep.resize(look.stats, length)
	if length ~= look.goal and math.abs(length - look.scaled) < step * look.scaled then
		return
	end
	local ratio = length / look.scaled
	look.scaled = length
	local rig = look.rig
	if rig then
		local mesh = look.mesh :: Model
		mesh:ScaleTo(mesh:GetScale() * ratio)
		rig:rescale(ratio, length)
		look.pivotOffset = rig.part.CFrame:Inverse() * mesh:GetPivot()
		local from = rig.part.CFrame
		for i, part in look.parts do
			look.offsets[i] = (from:ToObjectSpace(part.CFrame))
		end
		if look.face then
			look.face:rescale(ratio)
		end
	elseif look.standIn then
		look.body:rescale(ratio, length)
		look.standIn:rescale(ratio)
	end
end

-- Your own shark's drawn frame (its forward and up): turned by the movement's turning rate over the frame's time, then
-- a share (OWN_CATCH_UP a second) of the way onto the movement's own frame, so it never drifts from it; a frame further
-- off than OWN_SNAP radians (a teleport, a reset) is taken as it is.
local OWN_CATCH_UP = 25
local OWN_SNAP = 1.2
local function ownFrame(look: Look, state: SwimStep.State, dt: number): (Vector3, Vector3)
	local goal = CFrame.fromMatrix(Vector3.zero, state.forward:Cross(state.up), state.up, -state.forward)
	local drawn = look.ownDrawn
	if not drawn then
		look.ownDrawn = goal
		return state.forward, state.up
	end
	local turning = SharkController.turning
	local rate = turning.Magnitude
	if rate > 1e-6 then
		drawn = CFrame.fromAxisAngle(turning / rate, rate * dt) * drawn
	end
	local axis, angle = (goal * drawn:Inverse()):ToAxisAngle()
	if angle > OWN_SNAP then
		drawn = goal
	elseif angle > 1e-6 then
		drawn = CFrame.fromAxisAngle(axis, angle * (1 - math.exp(-OWN_CATCH_UP * dt))) * drawn
	end
	drawn = drawn:Orthonormalize()
	look.ownDrawn = drawn
	return drawn.LookVector, drawn.UpVector
end

-- Where the movement has the shark this frame: its snout, ahead of the smoothed root (LEAD_CATCH_UP), the drawn frame
-- (forward, up), and whether the root snapped to a teleport. `forward` is where its nose points: the movement's own
-- for your shark, the root's for another's.
local function lead(look: Look, dt: number, forward: Vector3): (Vector3, Vector3, Vector3, boolean)
	local root = look.root
	local cf = root.CFrame
	local predicted = look.drawnRoot + root.AssemblyLinearVelocity * dt
	local miss = cf.Position - predicted
	local snapped = miss.Magnitude > LEAD_SNAP * look.length
	look.drawnRoot = if snapped then cf.Position else predicted + miss * (1 - math.exp(-LEAD_CATCH_UP * dt))
	return look.drawnRoot + forward * (SNOUT_AHEAD * look.length), forward, look.up, snapped
end

local BITE_MOVES: { string } = FaceConfig.BITE_MOVES

-- What a shark's eyes should be on: the nearest other shark or drawn fish ahead of it (FaceConfig.LOOK_RANGE).
local function findTarget(look: Look, from: Vector3, forward: Vector3): Vector3?
	local C = FaceConfig
	local range = math.max(C.LOOK_RANGE * look.length, C.LOOK_RANGE_MIN)
	local best = FishLooks.nearest(from, range, forward, C.LOOK_FIELD)
	local bestDistance = if best then (best - from).Magnitude else range
	for _, other in looks do
		if other ~= look then
			local offset = other.drawnRoot - from
			local distance = offset.Magnitude
			if distance < bestDistance and offset:Dot(forward) >= C.LOOK_FIELD * distance then
				best, bestDistance = other.drawnRoot, distance
			end
		end
	end
	return best
end

-- Whether another shark is on land: out of the water (above the swell) with the ground within LAND_REACH under it,
-- rechecked every LAND_CHECK seconds.
local landParams = RaycastParams.new()
landParams.FilterType = Enum.RaycastFilterType.Include
local landWorld: Instance? = nil
local function landed(look: Look, outOfWater: boolean): boolean
	if not outOfWater then
		look.onLand = false
		return false
	end
	local clock = os.clock()
	if clock - look.landAt >= LAND_CHECK then
		look.landAt = clock
		local world = workspace:FindFirstChild("Map") or workspace:FindFirstChild("DevWorld")
		local hit = nil
		if world then
			if world ~= landWorld then
				landWorld = world
				landParams.FilterDescendantsInstances = { world }
			end
			local reach = (0.5 * MovementConfig.BODY_WIDTH + MovementConfig.LAND_REACH) * look.length
			hit = workspace:Raycast(look.root.Position, Vector3.new(0, -reach, 0), landParams)
		end
		look.onLand = hit ~= nil
	end
	return look.onLand
end

local studio = RunService:IsStudio()
-- In Studio, for reviewing animation (the animation-review skill): Workspace's DevFreezeLooks holds every drawn shark
-- and rider still where it is, DevLookTimeScale (0.25, say) slows them down, and DevLookCulling false swims every
-- shark every frame, seen or not. Read when they change, not every frame.
local frozen = false
local timeScale = 1
local culling = true

-- What a shark's face is told each frame: one table, filled again for each shark.
local faceContext: SharkFace.Context = {
	boosting = false,
	biting = false,
	airborne = false,
	forward = Vector3.zAxis,
	target = nil,
}

-- Your own first, then those on screen, biggest first.
local function bigger(a: Look, b: Look): boolean
	if a.mine ~= b.mine then
		return a.mine
	elseif a.seen ~= b.seen then
		return a.seen
	end
	return a.apparent > b.apparent
end

local function rank()
	table.clear(ranked)
	for _, look in looks do
		table.insert(ranked, look)
	end
	table.sort(ranked, bigger)
	for i, look in ranked do
		look.rank = i
	end
end

local function update(elapsed: number)
	if frozen then
		return
	end
	local frameDt = elapsed * timeScale
	if frameDt <= 0 then
		return
	end
	Sight.refresh()
	local eye = Sight.eye()
	local quality = Quality.now
	local now = workspace:GetServerTimeNow()
	local nowClock = os.clock()
	-- Under the lowest the surface can be, nothing's in the air, and the waves needn't be worked out to know it.
	local surfaceFloor = SwimStep.surfaceFloor()
	local growStepOthers = GROW_STEP_OTHERS[quality.pace] or EatConfig.GROW_SCALE_STEP
	if nowClock >= rankAt then
		rankAt = nowClock + RANK_EVERY
		rank()
	end
	local moves = 0
	for _, look in looks do
		local root, body = look.root, look.body
		-- Speed, boost and leaps: exact for your own shark, read off the root for the others.
		local mine = SharkController.root == root
		-- Out of sight last frame and still: nothing to do, most frames (UNSEEN_EVERY).
		local dt = frameDt
		if culling and not mine and not look.placing and not look.fresh then
			look.idle += frameDt
			local reach = SEEN_REACH * look.length + SEEN_MARGIN
			if
				look.idle < UNSEEN_EVERY
				and not Sight.sees(root.Position, reach)
				and not Sight.sees(look.placedAt, reach)
			then
				continue
			end
			dt = look.idle
		end
		look.idle = 0
		if look.thrash > 0 or nowClock < look.thrashUntil then
			local wanted = nowClock < look.thrashUntil
			look.thrash += ((if wanted then look.thrashAmount else 0) - look.thrash) * (1 - math.exp(
				-(if wanted then THRASH_IN else THRASH_OUT) * dt
			))
			if not wanted and look.thrash < 0.01 then
				look.thrash = 0
			end
			body.thrash = look.thrash
		end
		local cf = root.CFrame
		local position = cf.Position
		local forward, rootUp = cf.LookVector, cf.UpVector
		local state = if mine then SharkController.state else nil
		if state then
			-- Your own shark is drawn turning at the movement's own rate, by each rendered frame's time, and eased onto the
			-- movement's frame. Read off the root the engine turns, a held spin or flip in the air went 3.5, 1.2, 1.5,
			-- 3.5 degrees a frame, now and then none for three or four frames and then 8 at once; read off the movement's
			-- frame it went one step or two a frame, as its steps come at 240 a second (Studio, 2026-11-13; the user:
			-- "There's a weird pause and stutter in the rotation").
			if state.onLand then
				-- on land the engine turns the body (it tips and flops): it's drawn as it is
				look.ownDrawn = nil
			else
				forward, rootUp = ownFrame(look, state, dt)
			end
		end
		local fade = if mine then ownFade else 0
		if fade ~= look.fade then
			look.fade = fade
			for _, part in look.parts do
				part.LocalTransparencyModifier = fade
			end
		end
		local previous = look.velocity
		local velocity = if state then state.velocity else root.AssemblyLinearVelocity
		look.velocity = previous:Lerp(velocity, 1 - math.exp(-VELOCITY_EASE * dt))
		local speed = look.velocity.Magnitude
		local airborne: boolean
		if state then
			airborne = state.airborne
		elseif position.Y <= surfaceFloor then
			airborne = false
		else
			if nowClock >= look.surfaceAt then
				-- Its next turn is counted from when this one was due, not from now, and its first from a share of
				-- the gap that goes round the sharks: those whose turns come on different frames stay on different
				-- frames, and sharks that arrive together don't all take theirs on one.
				if look.surfaceAt == 0 then
					-- (its first is kept a share of the gap, never longer than the gap: none is older than
					-- SURFACE_EVERY and a frame)
					surfaceTurn = (surfaceTurn + 1) % SURFACE_TURNS
					look.surfaceAt = nowClock + SURFACE_EVERY * (surfaceTurn + 1) / SURFACE_TURNS
				elseif nowClock - look.surfaceAt < SURFACE_EVERY then
					look.surfaceAt += SURFACE_EVERY
				else
					look.surfaceAt = nowClock + SURFACE_EVERY
				end
				look.surfaceY = SwimStep.surfaceY(position.X, position.Z, now)
			end
			airborne = position.Y > look.surfaceY
		end
		local onLand = if state then state.onLand else landed(look, airborne)
		if onLand then
			airborne = false
		end
		look.airborne, look.grounded, look.mine = airborne, onLand, mine
		local boostGoal
		if state then
			-- a speed ring's surge looks like a boost: ribbons brighter, and a burst as it starts (SwimFx)
			boostGoal = if state.boosting or state.surge > RING_LOOK then 1 else 0
		else
			local stats = look.stats
			boostGoal = math.clamp((speed - stats.swimSpeed) / (stats.boostSpeed - stats.swimSpeed), 0, 1)
		end
		look.boost += (boostGoal - look.boost) * (1 - math.exp(-BOOST_EASE * dt))
		-- A boost starting rolls the shark, unless it rolled less than the cooldown ago. It mixes with whatever's playing.
		-- Heard whether or not it's seen: only the roll itself is the look's.
		local boosting = if state then state.boosting else look.boost > BOOST_ROLL_START
		if boosting and not look.boosting and not airborne and not onLand and look.near then
			if nowClock - look.rolledAt >= BOOST_ROLL_COOLDOWN then
				look.rolledAt = nowClock
				body:play(BOOST_ROLL)
				-- your own plays as yours; another's where it is, with its dash (your dash sounds in SharkSounds)
				local length = look.stats.length
				Sfx.play("body.roll", if state then nil else position, length)
				if not state then
					Sfx.play("body.boost", position, length, 0.8)
				end
			end
		end
		look.boosting = boosting
		-- A fast spin in the air curls it into a wheel: your own shark's spin from the movement, the others' off the root.
		local wheelGoal = 0
		if airborne then
			local roll = if state then state.spinRoll else root.AssemblyAngularVelocity:Dot(forward)
			local spun = math.abs(roll) / math.max(look.stats.airRollRate, 1e-3)
			wheelGoal = math.rad(WHEEL_MAX_DEG) * math.clamp((spun - WHEEL_START) / (WHEEL_FULL - WHEEL_START), 0, 1)
		end
		if wheelGoal ~= 0 or look.wheel ~= 0 then
			look.wheel += (wheelGoal - look.wheel) * (1 - math.exp(-WHEEL_EASE * dt))
			if wheelGoal == 0 and look.wheel < 1e-4 then
				look.wheel = 0
			end
			body.wheel = look.wheel
		end
		-- Banked into turns under water, like a plane; in the air the root's own flips and spins, and on land its belly.
		if airborne or onLand then
			-- The root's roll takes over from the bank over a moment, not in one frame.
			if not look.onRoot then
				look.onRoot = true
				look.bankLeft = math.atan2(rootUp:Cross(look.up):Dot(forward), rootUp:Dot(look.up))
			end
			look.bankLeft *= math.exp(-BANK_HANDOVER * dt)
			look.up = rootUp * math.cos(look.bankLeft) + forward:Cross(rootUp) * math.sin(look.bankLeft)
		else
			look.onRoot = false
			local accel = (look.velocity - previous) / dt
			accel -= forward * accel:Dot(forward)
			local limit = MAX_BANK_ACCEL * look.length
			if accel.Magnitude > limit then
				accel = accel.Unit * limit
			end
			local goal: Vector3 = SwimBody.bankUp(forward :: any, accel :: any, body.length, body.style.bankDeg) :: any
			local up = look.up:Lerp(goal, 1 - math.exp(-SwimConfig.BANK.RATE * body.clock * dt))
			up -= forward * up:Dot(forward)
			look.up = if up.Magnitude > 1e-4 then up.Unit else rootUp
		end
		-- Far away it's drawn at rest; near, it swims (straightened first when it comes into range).
		local apparent = look.length / math.max((position - eye).Magnitude, 1e-3)
		local near = apparent >= MIN_APPARENT
		grow(
			look,
			dt,
			not near or (position - look.drawnRoot).Magnitude > LEAD_SNAP * look.length,
			if mine then EatConfig.GROW_SCALE_STEP else growStepOthers
		)
		local snout, fwd, up, snapped = lead(look, dt, forward)
		if snapped then
			look.live = false -- straighten it where it landed, rather than whip it across the jump
		end
		-- Seen or not, and how often it swims (the header's last paragraph).
		local reach = SEEN_REACH * look.length + SEEN_MARGIN
		local seen = mine or not culling or Sight.sees(look.drawnRoot, reach)
		-- Another shark on land isn't swum: its owner sees it as its ragdoll lies, which isn't sent, so here it's drawn
		-- still on its root, which hops and tips as that ragdoll's chest does, rather than swimming in the air (the user,
		-- 2026-11-14: "instead of a ragdoll it looks like theyre still trying to swim").
		local swims = near
			and seen
			and (mine or (not onLand and look.rank <= quality.sharksSwum + (if look.live then RANK_KEEP else 0)))
		look.near, look.seen, look.apparent = near, seen, apparent
		local coast = if airborne then 1 else 0
		-- On land the tail thrashes: harder while it hops.
		local beat, beatBoost = speed, look.boost
		if onLand then
			local overGround = Vector3.new(look.velocity.X, 0, look.velocity.Z).Magnitude / look.length
			local hopping = math.clamp(overGround / LAND_WIGGLE_SPEED, 0, 1)
			beat = (LAND_WIGGLE_IDLE + (LAND_WIGGLE_HOP - LAND_WIGGLE_IDLE) * hopping) * look.length
			beatBoost = LAND_WIGGLE_BOOST * hopping
		end
		local rig = look.rig
		local standIn = look.standIn
		-- Your own shark on land is drawn as the ragdoll that carries it lies (SharkRagdoll): placed by its head, every
		-- bone turned as its body is, after the swimming body has had its frame (its jaw's moves are kept).
		local ragdoll = mine and onLand and SharkRagdoll.active()
		if ragdoll then
			snout, fwd, up = SharkRagdoll.lead()
		end
		-- It's put where it's drawn if that could be on screen, or if where it was left could be.
		local placing = seen or look.fresh or Sight.sees(look.placedAt, reach)
		look.placing = placing
		look.fresh = false
		look.swam = 0
		if rig and placing then
			local frame = rig:place(snout, fwd, up)
			look.placedAt = look.drawnRoot
			local rigPart = rig.part
			for i, part in look.parts do
				moves += 1
				moveParts[moves] = part
				moveFrames[moves] = if part == rigPart then frame else frame * look.offsets[i]
			end
			-- How long its body swam for this frame: none on a frame it sits out.
			local swam = 0
			if swims then
				look.pending += dt
				if not look.live then
					rig:resetPlaced()
					if look.asked then
						body:play(look.asked, look.askedDir)
					end
				end
				local interval = if mine or apparent >= quality.sharkFull
					then 0
					elseif apparent >= quality.sharkMid then quality.sharkMidEvery
					else quality.sharkFarEvery
				if
					not look.live
					or look.pending >= interval
					or look.pending + frameDt > LOD_OVER * SwimConfig.MAX_DT
				then
					swam = look.pending
					look.pending = 0
					local steps = 1
					if interval == 0 then
						steps = math.min(SwimBody.stepsFor(swam), if mine then quality.ownSteps else quality.sharkSteps)
					end
					-- One that's small on screen (under sharkFull, where it stops being swum every frame): on weak
					-- devices only its tail's lobes are posed, and its other fins ride rigid, until it's LOBES_BACK
					-- times that size again. Never your own shark.
					local lobesOnly = false
					if not mine and not quality.finsFull then
						lobesOnly = apparent < quality.sharkFull * (if look.lobesOnly then LOBES_BACK else 1)
					end
					look.lobesOnly = lobesOnly
					rig:swimPlaced(swam, beat, beatBoost, coast, steps, lobesOnly)
					if ragdoll then
						SharkRagdoll.pose(body)
						rig:writePlaced()
					elseif mine and SharkRagdoll.blend(body, swam) then
						rig:writePlaced()
					end
					look.swam = swam
				end
				look.posed = true
			elseif look.posed and seen then
				-- on screen, and too small or too many to swim: at rest
				rig:clear()
				look.posed = false
			end
			-- The face, on sharks big enough on screen to show it.
			local face = look.face
			if face then
				local close = swims
					and apparent >= FaceConfig.MIN_APPARENT
					and look.rank <= quality.faces + (if look.faceLive then RANK_KEEP else 0)
				if close and swam > 0 then
					look.lookTimer -= swam
					if look.lookTimer <= 0 then
						look.lookTimer = FaceConfig.LOOK_REFRESH
						look.lookTarget = findTarget(look, snout, fwd)
					end
					local biting = look.thrash > 0.3 or nowClock < look.thrashUntil
					if not biting and body.move then
						for _, name in BITE_MOVES do
							biting = biting or body:isPlaying(name)
						end
					end
					local context = faceContext
					context.boosting = boosting
					context.biting = biting
					context.airborne = airborne or onLand
					context.forward = fwd
					context.target = look.lookTarget
					face:update(swam, context)
					look.faceLive = true
				elseif not close and look.faceLive then
					face:clear()
					look.faceLive = false
				end
			end
		elseif standIn and placing then
			look.placedAt = look.drawnRoot
			if swims then
				local qx, qy, qz, qw = SwimBody.frameQuat(fwd :: any, up :: any)
				if not look.live then
					body:reset(snout :: any, qx, qy, qz, qw)
					if look.asked then
						body:play(look.asked, look.askedDir)
					end
				end
				-- (as the reference steps it at the top level, and no more than the level's substeps below it)
				local most = if mine then quality.ownSteps else quality.sharkSteps
				body:step(dt, snout :: any, qx, qy, qz, qw, beat / body.length, beatBoost, coast, most)
				if ragdoll then
					SharkRagdoll.pose(body)
				elseif mine then
					SharkRagdoll.blend(body, dt)
				end
				standIn:pose(body.outQ, body.headPos :: any)
				look.swam = dt
			else
				standIn:rigid(CFrame.fromMatrix(snout, up:Cross(fwd), up, fwd))
			end
		end
		look.live = swims
		look.asked = nil
	end
	for i = #moveParts, moves + 1, -1 do
		moveParts[i] = nil
		moveFrames[i] = nil
	end
	if moves > 0 then
		workspace:BulkMoveTo(moveParts, moveFrames, Enum.BulkMoveMode.FireCFrameChanged)
	end
	local after = SharkLooks.afterUpdate
	if after then
		after(frameDt)
	end
	local last = SharkLooks.afterRiders
	if last then
		last(frameDt)
	end
end

-- Play a one-shot move (SwimConfig.MOVES) on the shark `model`, if it's drawn: bites and other events call this.
function SharkLooks.play(model: Model, name: string, dir: number?)
	local look = looks[model]
	if look then
		look.body:play(name, dir)
		look.asked, look.askedDir = name, dir
	end
end

-- Thrash the shark `model`, its jaws in something: call it every frame it should go on (SwimConfig.THRASH). `amount`, 0 to
-- 1 (1 if not given), is how hard: what it holds moves with its jaws, so the harder that is to throw about, the less its head
-- whips (Tug.throwShare).
function SharkLooks.thrash(model: Model, amount: number?)
	local look = looks[model]
	if look then
		look.thrashUntil = os.clock() + THRASH_HOLD
		look.thrashAmount = math.clamp(amount or 1, 0, 1)
	end
end

-- Where a shark's drawn jaws are and which way its drawn head points and its top faces, as it whips about: nil if it isn't
-- swimming here (too far off), when what it holds goes by its physics instead.
function SharkLooks.jaws(model: Model): (Vector3?, Vector3?, Vector3?)
	local look = looks[model]
	if not look or not look.live then
		return nil, nil, nil
	end
	local body = look.body
	local o = 4 * (body.headIndex - 1)
	local Q = body.outQ
	local qx, qy, qz, qw = Q[o + 1], Q[o + 2], Q[o + 3], Q[o + 4]
	local rotate = SwimBody.rotate
	local forward: Vector3 = rotate(qx, qy, qz, qw, vector.create(0, 0, 1)) :: any
	local up: Vector3 = rotate(qx, qy, qz, qw, vector.create(0, 1, 0)) :: any
	local snout: Vector3 = (body.headPos[body.headIndex] + rotate(qx, qy, qz, qw, body.R[1] - body.R[2])) :: any
	-- The body's numbers are from its last swim. A small shark's body sits frames out while its mesh is moved on, so
	-- they're carried to where the mesh is now: what hangs from its jaws goes with it, not a step behind.
	local rig = look.rig
	if rig and rig.swumAt ~= rig.placed then
		local moved = rig.placed * rig.swumAt:Inverse()
		snout = moved * snout
		forward = moved:VectorToWorldSpace(forward)
		up = moved:VectorToWorldSpace(up)
	end
	return snout - forward * (JAWS_BEHIND * look.length), forward, up
end

-- The moves a shark can play, its signature first.
function SharkLooks.moves(model: Model): { string }
	local look = looks[model]
	local profile = SwimConfig.profileFor(if look then look.species else DEFAULT_SPECIES)
	local list = table.clone(SwimConfig.BASIC_MOVES)
	if not table.find(list, profile.special) then
		table.insert(list, 1, profile.special)
	end
	return list
end

-- In Studio, Ctrl+1 to Ctrl+7 play your own shark's moves, its signature first, until bites and other events play them.
-- (Ctrl, since 1 to 8 are the hotbar's.)
local function devKeys()
	local keys = {
		Enum.KeyCode.One,
		Enum.KeyCode.Two,
		Enum.KeyCode.Three,
		Enum.KeyCode.Four,
		Enum.KeyCode.Five,
		Enum.KeyCode.Six,
		Enum.KeyCode.Seven,
	}
	UserInputService.InputBegan:Connect(function(input: InputObject, processed: boolean)
		local root = SharkController.root
		local slot = table.find(keys, input.KeyCode)
		if processed or not slot or not root or not UserInputService:IsKeyDown(Enum.KeyCode.LeftControl) then
			return
		end
		local model = root.Parent :: Model
		local name = SharkLooks.moves(model)[slot]
		if name then
			SharkLooks.play(model, name)
		end
	end)
end

function SharkLooks.start()
	folder = Instance.new("Folder")
	folder.Name = "SharkLooks"
	folder.Parent = workspace
	Sight.start()
	if studio then
		local function review()
			frozen = workspace:GetAttribute("DevFreezeLooks") == true
			local scale = workspace:GetAttribute("DevLookTimeScale")
			timeScale = if type(scale) == "number" and scale > 0 then scale else 1
			culling = workspace:GetAttribute("DevLookCulling") ~= false
		end
		for _, name in { "DevFreezeLooks", "DevLookTimeScale", "DevLookCulling" } do
			workspace:GetAttributeChangedSignal(name):Connect(review)
		end
		review()
	end
	local sharks = workspace:WaitForChild("Sharks")
	local function consider(child: Instance)
		if child:IsA("Model") and child:GetAttribute("OwnerUserId") ~= nil then
			-- The root streams in with the model, but wait for it in case it's still on its way.
			task.spawn(function()
				if child:WaitForChild("Root", 10) and child.Parent then
					build(child)
				end
			end)
		end
	end
	sharks.ChildAdded:Connect(consider)
	for _, child in sharks:GetChildren() do
		consider(child)
	end
	Probe.connect(RunService.PreRender, "SharkLooks", update)
	-- Bite's move is played by Eating (src/client/Eating), which also decides what the bite takes. The moves' keys and
	-- DevPlayMove are for admins: anyone in Studio, the experience's owner in a live server.
	local localPlayer = game:GetService("Players").LocalPlayer
	local Admin =
		require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Dev"):WaitForChild("Admin"))
	if RunService:IsStudio() or (localPlayer and Admin.allowed(localPlayer)) then
		devKeys()
		-- A player's DevPlayMove ("roll", or "roll#2" to play it again) plays that move on their shark, as Ctrl+1-7 do.
		-- (No player in edit mode, where the Studio check starts the looks: tests/studio/SharkLooksCheck.luau.)
		local player = game:GetService("Players").LocalPlayer
		if player then
			player:GetAttributeChangedSignal("DevPlayMove"):Connect(function()
				local value = player:GetAttribute("DevPlayMove")
				local root = SharkController.root
				if type(value) == "string" and root then
					SharkLooks.play(root.Parent :: Model, string.match(value, "^[^#]+") :: string)
				end
			end)
		end
	end
end

-- How see-through your own shark is drawn, 0 to 1: the camera fades it out as it closes in, and hides it in first
-- person.
function SharkLooks.setOwnFade(value: number)
	ownFade = math.clamp(value, 0, 1)
end

-- For tests: step every drawn shark by dt now, and read a shark's look.
SharkLooks.update = update
-- For tests: false swims every shark every frame, whether or not the camera could see it.
function SharkLooks.setCulling(on: boolean)
	culling = on
end
function SharkLooks.lookOf(model: Model): any
	return looks[model]
end

-- Every drawn shark's look, by its model: read it, don't change it.
function SharkLooks.all(): { [Model]: Look }
	return looks
end

return SharkLooks
