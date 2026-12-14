--!strict
--!native
-- Spec: wiki/systems/riders.md
-- Draws every player riding their shark, on this client: a clone of the player's own avatar (ReplicatedStorage.
-- RiderAvatars, built by the server's RiderService, R6 or R15 as they wear it) sits astride the back of their drawn
-- shark, and RiderBody poses it every frame from how that shark moves. The seat, the grips and their frame come from
-- the swimming body's bones, so the rider rides the bending, banking, rolling body players see, not the physics box.
-- Nothing is sent over the network: every client poses every rider from the shark it already draws. Cosmetic only.
--
-- The avatar keeps its Humanoid (its clothing and accessories need it; its state machine is off), its root part is
-- anchored and moved each frame, and its joints (Motor6Ds, or AnimationConstraints on upgraded rigs) take RiderBody's
-- Transforms. A rider too small on screen isn't drawn; one further off is posed less often; one whose shark can't be
-- on screen isn't posed or moved at all until it can (SharkLooks, rendering.md); and on weak devices only the riders
-- of the sharks biggest on screen are drawn (Quality).
--
-- Seating a rider (wrapping its legs round its shark's back) is the dear part, a millisecond or more, so it's done
-- seldom: an avatar is measured when it's built and when it's rescaled, not each time it's seated; as its shark grows
-- its seat and grips are scaled with the body and its legs wrapped again only past RiderConfig.RESEAT_STEP; and one
-- rider is built or seated again in a frame, at most.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Ride = Shared:WaitForChild("Ride")
local RiderBody = require(Ride:WaitForChild("RiderBody"))
local RiderConfig = require(Ride:WaitForChild("RiderConfig"))
local RiderSeat = require(Ride:WaitForChild("RiderSeat"))
local Swim = Shared:WaitForChild("Swim")
local SharkSeats = require(Swim:WaitForChild("SharkSeats"))
local SwimBody = require(Swim:WaitForChild("SwimBody"))
local SharkLooks = require(script.Parent:WaitForChild("SharkLooks"))
local Quality = require(script.Parent.Parent:WaitForChild("Quality"))
local Probe = require(Shared:WaitForChild("Perf"):WaitForChild("Probe"))

local C = RiderConfig
local studio = game:GetService("RunService"):IsStudio()

local RiderLooks = {}

-- Moves that make a rider hold on tight, and moves it lunges into, by how much.
local HOLD_MOVES: { [string]: number } = {
	roll = 1,
	corkscrew = 1,
	spin = 1,
	slap = 0.8,
	whip = 0.8,
	breach = 0.6,
	dodge = 0.5,
}
local LUNGE_MOVES: { [string]: number } = { bite = 1, strike = 1, slingshot = 1, shake = 0.6 }
local WHEEL_FULL = math.rad(150) -- SharkLooks' WHEEL_MAX_DEG: a shark curled this far holds its rider tight
-- A shark hitting the water or the ground from the air jolts its rider: by its downward speed over this many studs a
-- second times the square root of its length over the starter's.
local SPLASH_SPEED = 45
-- A bite that hurts your shark jolts your rider by this much (in g), sideways.
local HURT_JOLT = 0.9
local DEFAULT_SPECIES = "lemon-shark"
-- A template that can't be measured yet (it's still arriving, or it's no rig a rider can be made of) is looked at
-- again after this many seconds, not every frame.
local MEASURE_RETRY = 0.5
-- What a rider's motion keeps when its avatar is rescaled and it gets a new body (RiderBody's fields).
local KEPT_MOTION = {
	"pitch",
	"pitchV",
	"roll",
	"rollV",
	"headYaw",
	"headPitch",
	"headRoll",
	"hold",
	"crouch",
	"time",
	"cheerLeft",
}

type Rider = {
	model: Model, -- the shark
	userId: number,
	template: Model,
	build: number,
	avatar: Model,
	root: BasePart,
	parts: { BasePart },
	decals: { Decal },
	head: { Instance }, -- the head, its face and what's worn on it: hidden in first person
	headSize: Vector3, -- the head part's size as drawn
	headless: boolean, -- your own, in first person: its head and what's on it aren't drawn
	found: { Instance }, -- every joint in the avatar (Motor6Ds, or AnimationConstraints), as its build met them
	joints: { Instance }, -- those the rig is made of, in the rig's joint order
	rig: RiderBody.Rig?, -- as last measured: when it was built, and each time the avatar was rescaled
	height: number, -- standing, as drawn
	scale: number, -- the avatar's scale as drawn (1: as built)
	want: number, -- the scale its shark's drawn length asks for, as of sizedFor
	sizedFor: number, -- the drawn length `want` was worked out for
	body: RiderBody.RiderBody?,
	seatedOn: any, -- the swimming body it's seated on
	seats: number, -- times it's been seated (in Studio its avatar's Seats attribute, for the playtest)
	k: number, -- the swimming body's size against its build that its legs are wrapped for
	drawnK: number, -- and the size its seat, grips and back are scaled to: the body's, as it was last drawn
	place: RiderSeat.Placement?,
	-- where the seat and the grips are on the swimming body: the point in its frame and its bone blend
	seatRig: Vector3,
	gripLRig: Vector3,
	gripRRig: Vector3,
	input: RiderBody.Input,
	shown: boolean,
	hiddenAt: number, -- os.clock() it was last hidden (or built): hidden for RiderConfig.HIDDEN_KEEP, its avatar goes
	pending: number, -- seconds since it was last posed
	rootLocal: CFrame, -- its root part in its seat's frame, as last posed
	partLocal: CFrame, -- and in the frame of its shark's mesh, as last placed from the seat
	carried: boolean, -- it's been placed from the seat since it was last shown
	away: boolean, -- left where it was while its shark couldn't be on screen: it starts afresh when it's back
	fade: number,
	wasAirborne: boolean,
	fallSpeed: number, -- how fast it was falling, studs a second, while in the air
}

-- What's kept of each template until it's removed: its Build (so it isn't read off the instance every frame) with
-- the listener for it, and how tall its avatar stands as built, measured once (0 until it has been, and not tried
-- again before retryAt). The height says whether a rider would be big enough on screen to draw before an avatar is
-- cloned for it: without it every shark a little too far off had one cloned, scaled, seated, kept hidden and dropped,
-- once, to find that out.
type Kept = { build: number, watch: RBXScriptConnection?, height: number, retryAt: number }

local riders: { [Model]: Rider } = {}
local templates: { [number]: Model } = {}
local kept: { [Model]: Kept } = {}
local ownRider: Rider? = nil -- your own shark's, as of the last frame (own)
local folder: Folder
local avatars: Folder
local moveParts: { BasePart } = {}
local moveFrames: { CFrame } = {}

local function q4(body: any, i: number): (number, number, number, number)
	local o = 4 * (i - 1)
	local Q = body.outQ
	return Q[o + 1], Q[o + 2], Q[o + 3], Q[o + 4]
end

-- Where a point of the swimming body's rest frame (rig) is drawn now, and its frame's rotation (x, y, z, w): skinned
-- to the bones under it as the mesh is, Spine1 and Chest blended across the centre joint and Chest and Head across the
-- neck (a quarter of the shorter bone either side of the centre, a twentieth at the neck).
-- Where bone i carries the point p from its rest head: Head's is the neck, Chest's and Spine1's the centre.
local function carried(body: any, i: number, p: Vector3): (Vector3, number, number, number, number)
	local qx, qy, qz, qw = q4(body, i)
	local R = body.R
	local restHead = if i == body.index.Head then R[2] else R[3]
	local offset: Vector3 = SwimBody.rotate(qx, qy, qz, qw, (p - restHead) :: any) :: any
	return (body.headPos[i] :: Vector3) + offset, qx, qy, qz, qw
end

local function skin(body: any, p: Vector3): (Vector3, number, number, number, number)
	local R = body.R
	local neckZ, centreZ = R[2].Z, R[3].Z
	local chestLen = (R[2] - R[3]).Magnitude
	local wc = 0.225 * math.min(chestLen, (R[4] - R[3]).Magnitude)
	local wn = 0.05 * chestLen
	local index = body.index
	local a, b, t
	local z = p.Z
	if z < centreZ - wc then
		a, b, t = index.Spine1, index.Spine1, 0
	elseif z < centreZ + wc then
		a, b, t = index.Spine1, index.Chest, (z - (centreZ - wc)) / (2 * wc)
	elseif z < neckZ - wn then
		a, b, t = index.Chest, index.Chest, 0
	elseif z < neckZ + wn then
		a, b, t = index.Chest, index.Head, (z - (neckZ - wn)) / (2 * wn)
	else
		a, b, t = index.Head, index.Head, 0
	end
	local pa, ax, ay, az, aw = carried(body, a, p)
	if a == b or t <= 0 then
		return pa, ax, ay, az, aw
	end
	local pb, bx, by, bz, bw = carried(body, b, p)
	if ax * bx + ay * by + az * bz + aw * bw < 0 then
		bx, by, bz, bw = -bx, -by, -bz, -bw
	end
	local x, y, zq, w = ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t, aw + (bw - aw) * t
	local l = math.sqrt(x * x + y * y + zq * zq + w * w)
	return pa:Lerp(pb, t), x / l, y / l, zq / l, w / l
end

-- Every joint under an avatar (Motor6Ds, or the Avatar Joint Upgrade's AnimationConstraints), as its descendants come.
local function jointsIn(avatar: Model): { Instance }
	local found: { Instance } = {}
	for _, d in avatar:GetDescendants() do
		if d:IsA("Motor6D") or d:IsA("AnimationConstraint") then
			table.insert(found, d)
		end
	end
	return found
end

-- The avatar's joints and sizes, as RiderBody reads a rig, with the joint instances in the same order. `found`: its
-- joints (jointsIn, or as its build met them), so reading it again after a rescale doesn't walk the whole avatar.
local function readRig(avatar: Model, found: { Instance }): (RiderBody.RigSpec, { Instance })
	local specJoints: { RiderBody.JointSpec } = {}
	local instances: { Instance } = {}
	local seen: { [string]: boolean } = {}
	for _, d in found do
		local name, p0, p1, c0, c1
		if d:IsA("Motor6D") then
			local m = d :: Motor6D
			if m.Part0 and m.Part1 then
				name, p0, p1, c0, c1 = m.Name, (m.Part0 :: BasePart).Name, (m.Part1 :: BasePart).Name, m.C0, m.C1
			end
		elseif d:IsA("AnimationConstraint") then
			-- the Avatar Joint Upgrade's joints: C0 and C1 are their attachments' frames
			local a = d :: AnimationConstraint
			local at0, at1 = a.Attachment0, a.Attachment1
			if at0 and at1 and at0.Parent and at1.Parent then
				name, p0, p1, c0, c1 =
					a.Name, (at0.Parent :: Instance).Name, (at1.Parent :: Instance).Name, at0.CFrame, at1.CFrame
			end
		end
		if name and not seen[name] then
			seen[name] = true
			table.insert(specJoints, {
				name = name,
				part0 = p0 :: string,
				part1 = p1 :: string,
				c0 = { (c0 :: CFrame):GetComponents() },
				c1 = { (c1 :: CFrame):GetComponents() },
			})
			table.insert(instances, d)
		end
	end
	local sizes: { [string]: Vector3 } = {}
	for _, child in avatar:GetChildren() do
		if child:IsA("BasePart") then
			sizes[child.Name] = child.Size
		end
	end
	return {
		rig = if avatar:GetAttribute("Rig") == "R6" then "R6" else "R15",
		joints = specJoints,
		sizes = sizes :: any,
	},
		instances
end

-- The head and what's worn on it: the head part, its decals (the face), and each accessory whose handle is fixed at
-- one of the head's attachments (hats, hair, glasses), with that accessory's parts and decals. In first person the
-- camera looks out from inside them (SharkCamera), so they're hidden on your own rider.
local function headItems(avatar: Model, headName: string): { Instance }
	local items: { Instance } = {}
	local head = avatar:FindFirstChild(headName)
	if not head or not head:IsA("BasePart") then
		return items
	end
	table.insert(items, head)
	local fixings: { [string]: boolean } = {}
	for _, d in head:GetChildren() do
		if d:IsA("Attachment") then
			fixings[d.Name] = true
		elseif d:IsA("Decal") then
			table.insert(items, d)
		end
	end
	for _, accessory in avatar:GetChildren() do
		local handle = if accessory:IsA("Accessory") then accessory:FindFirstChild("Handle") else nil
		if not handle then
			continue
		end
		local worn = false
		for _, d in handle:GetChildren() do
			if d:IsA("Attachment") and fixings[d.Name] then
				worn = true
				break
			end
		end
		if worn then
			for _, d in accessory:GetDescendants() do
				if d:IsA("BasePart") or d:IsA("Decal") then
					table.insert(items, d)
				end
			end
		end
	end
	return items
end

local function lengthOf(look: SharkLooks.Look): number
	return look.length
end

-- Reads the avatar's rig as it's drawn now: when it's built, and each time it's rescaled. Between those its joints
-- and sizes don't change, so seating it again doesn't measure it again. False if it's no rig a rider can be made of.
local function measure(rider: Rider): boolean
	local spec, instances = readRig(rider.avatar, rider.found)
	local rig = RiderBody.measure(spec)
	rider.rig, rider.joints = rig, instances
	if not rig then
		return false
	end
	rider.height = rig.height
	local headName = rig.parts[rig.head]
	local headPart = rider.avatar:FindFirstChild(headName)
	rider.headSize = if headPart and headPart:IsA("BasePart") then headPart.Size else Vector3.one
	if #rider.head == 0 then
		rider.head = headItems(rider.avatar, headName)
	end
	return true
end

-- The swimming body's size against its build, as it's drawn now, and the size it's growing or shrinking to.
local function sizesOf(look: SharkLooks.Look, data: SharkSeats.Seat): (number, number)
	local R = (look.body :: any).R
	local k = (R[1].Z - R[3].Z) / (data.snout - data.centre)
	return k, k * look.goal / look.scaled
end

-- Seats the rider (as last measured) on its shark's swimming body, its legs wrapped for that body at `k` times its
-- build: the size it's drawn at or one near it (RiderSeat.wrapFor), from which the caller carries it to the size drawn
-- (carry). A rider that already has a body for this rig keeps it, and with it everything it was doing; a rescaled
-- avatar gets a new one.
local function seat(rider: Rider, look: SharkLooks.Look, data: SharkSeats.Seat, k: number)
	local rig = rider.rig :: RiderBody.Rig
	local species = look.species
	local place = RiderSeat.place(data, k, rig)
	-- how it rides this shark: as its legs and the back choose, or as RiderConfig.SPECIES says for this species
	local override = RiderConfig.SPECIES[species]
	local pose: any = if override then override.pose else nil
	-- in Studio, Workspace's DevRiderPose ("astride", "forward", "kneel" or "prone") puts every rider in that pose, for review
	local forced = if studio then workspace:GetAttribute("DevRiderPose") else nil
	if type(forced) == "string" and forced ~= "" then
		pose = forced
	end
	local old = rider.body
	local body: RiderBody.RiderBody
	if old and old.rig == rig then
		old:reseat(place.shape, pose)
		body = old
	else
		body = RiderBody.new(rig, place.shape, rider.scale, rider.userId, pose)
		if old then
			-- keep its motion going through a rescale
			for _, key in KEPT_MOTION do
				(body :: any)[key] = (old :: any)[key]
			end
		end
	end
	RiderSeat.grips(data, k, place, rig, body.pose)
	rider.body, rider.place, rider.seatedOn = body, place, look.body
	rider.k, rider.drawnK = k, k
	rider.seats += 1
	if studio then
		rider.avatar:SetAttribute("Seats", rider.seats)
	end
	rider.seatRig = Vector3.new(0, place.top, place.z)
	rider.gripLRig = Vector3.new(place.gripX, place.gripY, place.gripZ) -- the rig's +X is the shark's left
	rider.gripRRig = Vector3.new(-place.gripX, place.gripY, place.gripZ)
end

-- The swimming body is `k` times its build now: the rider's seat, its grips and the shape of the back under it, all
-- points of that body, go with it, exactly. Its legs keep the wrap they have (seat).
local function carry(rider: Rider, k: number)
	local ratio = k / rider.drawnK
	rider.drawnK = k
	rider.seatRig *= ratio
	rider.gripLRig *= ratio
	rider.gripRRig *= ratio
	local body = rider.body
	if body then
		body:resize(ratio)
	end
end

-- The avatar's scale for its shark's length now.
local function wantedScale(rider: Rider, look: SharkLooks.Look): number
	local builtHeight = rider.height / rider.scale
	return RiderBody.scaleFor(lengthOf(look), builtHeight)
end

-- A copy of a template, readied to be posed: its root part, its parts, its decals and its joints (as jointsIn gives
-- them), from one walk of it.
local function makeAvatar(template: Model): (Model?, BasePart?, { BasePart }, { Decal }, { Instance })
	local avatar = template:Clone()
	local root = avatar:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		avatar:Destroy()
		return nil, nil, {}, {}, {}
	end
	local parts: { BasePart } = {}
	local decals: { Decal } = {}
	local found: { Instance } = {}
	for _, d in avatar:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = d == root
			d.CanCollide, d.CanQuery, d.CanTouch, d.Massless = false, false, false, true
			table.insert(parts, d)
		elseif d:IsA("Decal") then
			table.insert(decals, d)
		elseif d:IsA("Motor6D") or d:IsA("AnimationConstraint") then
			table.insert(found, d)
		elseif d:IsA("BallSocketConstraint") then
			-- the joint upgrade's limits: the pose is ours. (A rider's template comes without them since 2026-11-21,
			-- RiderService; this is for one that doesn't.)
			d.Enabled = false
		elseif d:IsA("Animator") or d:IsA("LuaSourceContainer") then
			-- nothing plays on a rider: an Animator could write its joints over ours (the template has none either)
			d:Destroy()
		end
	end
	local humanoid = avatar:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.EvaluateStateMachine = false
		humanoid.RequiresNeck = false
		humanoid.BreakJointsOnDeath = false
		humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	end
	return avatar, root :: BasePart, parts, decals, found
end

local function drop(rider: Rider)
	rider.avatar:Destroy()
	riders[rider.model] = nil
	if ownRider == rider then
		ownRider = nil
	end
end

-- How tall a template's avatar stands as built: measured the first time it's asked for, 0 while it can't be.
local function standing(template: Model, info: Kept, clock: number): number
	if info.height <= 0 and clock >= info.retryAt then
		local rig = RiderBody.measure((readRig(template, jointsIn(template))))
		if rig then
			info.height = rig.height
		else
			info.retryAt = clock + MEASURE_RETRY
		end
	end
	return info.height
end

-- Builds the rider of `look`'s shark from its owner's template, whose avatar stands `built` studs tall as built: a
-- copy, sized for the shark before it's measured, and seated once.
local function build(
	model: Model,
	look: SharkLooks.Look,
	userId: number,
	template: Model,
	info: Kept,
	built: number,
	clock: number
): Rider?
	local avatar, root, parts, decals, found = makeAvatar(template)
	if not avatar or not root then
		return nil
	end
	avatar:SetAttribute("OwnerUserId", userId)
	local scale = RiderBody.scaleFor(lengthOf(look), built)
	if math.abs(scale - 1) > 1e-3 then
		avatar:ScaleTo(scale)
	else
		scale = 1
	end
	local rider: Rider = {
		model = model,
		userId = userId,
		template = template,
		build = info.build,
		avatar = avatar,
		root = root,
		parts = parts,
		decals = decals,
		head = {},
		headSize = Vector3.one,
		headless = false,
		found = found,
		joints = {},
		rig = nil,
		height = built * scale,
		scale = scale,
		want = scale,
		sizedFor = lengthOf(look),
		body = nil,
		seatedOn = nil,
		seats = 0,
		k = 1,
		drawnK = 1,
		place = nil,
		seatRig = Vector3.zero,
		gripLRig = Vector3.zero,
		gripRRig = Vector3.zero,
		input = RiderBody.newInput(),
		shown = false,
		hiddenAt = clock,
		pending = 0,
		rootLocal = CFrame.identity,
		partLocal = CFrame.identity,
		carried = false,
		away = false,
		fade = 0,
		wasAirborne = false,
		fallSpeed = 0,
	}
	if not measure(rider) then
		avatar:Destroy()
		return nil
	end
	-- (the copy is the truth about how tall it stands: a template measured before all of it had arrived is put right)
	info.height = rider.height / scale
	local data = SharkSeats[look.species] or SharkSeats[DEFAULT_SPECIES]
	local k, goal = sizesOf(look, data)
	seat(rider, look, data, RiderSeat.wrapFor(k, goal))
	carry(rider, k)
	riders[model] = rider
	-- (yours from the frame it's built: the camera asks before the next frame's loop would say so, and for that
	-- frame took you for riderless, fading your shark out in first person)
	if look.mine then
		ownRider = rider
	end
	return rider
end

-- The seat's frame in the world now: carried by the swimming body, the seat tilted with the back.
local function seatFrame(rider: Rider): (Vector3, Vector3, Vector3, Vector3)
	local body = rider.seatedOn
	local p, qx, qy, qz, qw = skin(body, rider.seatRig)
	local rotate = SwimBody.rotate
	local right: Vector3 = rotate(qx, qy, qz, qw, vector.create(-1, 0, 0)) :: any
	local up: Vector3 = rotate(qx, qy, qz, qw, vector.create(0, 1, 0)) :: any
	local back: Vector3 = rotate(qx, qy, qz, qw, vector.create(0, 0, -1)) :: any
	local place = rider.place :: RiderSeat.Placement
	local tilt = place.slope * C.SEAT_SLOPE
	if tilt ~= 0 then
		local c, s = math.cos(tilt), math.sin(tilt)
		up, back = up * c + back * s, back * c - up * s
	end
	return p, right, up, back
end

-- What the moves playing on the shark ask of its rider: how tight to hold on, how far to lunge.
local function moveIntent(look: SharkLooks.Look): (number, number)
	local hold, lunge = 0, 0
	for _, slot in (look.body :: any).moves do
		local name = slot.name
		if name then
			hold = math.max(hold, HOLD_MOVES[name] or 0)
			lunge = math.max(lunge, LUNGE_MOVES[name] or 0)
		end
	end
	hold = math.max(hold, look.thrash, math.clamp(look.wheel / WHEEL_FULL, 0, 1))
	return hold, lunge
end

local function setShown(rider: Rider, shown: boolean)
	if rider.shown == shown then
		return
	end
	rider.shown = shown
	rider.hiddenAt = os.clock()
	rider.avatar.Parent = if shown then folder else nil
	rider.carried = false
	if shown and rider.body then
		(rider.body :: RiderBody.RiderBody):reset()
	end
end

-- Every part and decal at the rider's fade, and in first person your own rider's head gone.
local function writeFade(rider: Rider)
	local stepped = rider.fade
	for _, part in rider.parts do
		part.LocalTransparencyModifier = stepped
	end
	for _, decal in rider.decals do
		decal.LocalTransparencyModifier = stepped
	end
	if rider.headless then
		for _, item in rider.head do
			(item :: any).LocalTransparencyModifier = 1
		end
	end
end

local function setFade(rider: Rider, fade: number)
	-- in quarters, so a fading camera doesn't touch every part every frame
	local stepped = math.floor(fade * 4 + 0.5) / 4
	if stepped == rider.fade then
		return
	end
	rider.fade = stepped
	writeFade(rider)
end

local function writePose(rider: Rider)
	local body = rider.body :: RiderBody.RiderBody
	local tX, tY, tZ, tP = body.tX, body.tY, body.tZ, body.tP
	for j, joint in rider.joints do
		local x, y, z, p = tX[j], tY[j], tZ[j], tP[j]
		local transform = CFrame.new(p.x, p.y, p.z, x.x, y.x, z.x, x.y, y.y, z.y, x.z, y.z, z.z);
		(joint :: any).Transform = transform
	end
end

local function update(dt: number)
	local camera = workspace.CurrentCamera
	local eye = if camera then camera.CFrame.Position else Vector3.zero
	local lookAlong = if camera then camera.CFrame.LookVector else nil
	local count = 0
	local looks = SharkLooks.all()
	local quality = Quality.now
	local most = quality.riders
	-- riders whose shark is gone
	for model, rider in riders do
		if not looks[model] then
			drop(rider)
		end
	end
	local clock = os.clock()
	local keep = if Quality.tight then C.HIDDEN_KEEP_TIGHT else C.HIDDEN_KEEP
	-- One rider is seated again for its shark's new size in a frame, and one built: the others wait their turn, a
	-- frame or a few, on the wrap they have. A seat is a millisecond or more on a PC and a build several: twenty
	-- sharks' riders arriving at once were one long frame, and are now one build in each of twenty.
	local seated = false
	-- The rider to build this frame: of those wanting one, the one whose shark is biggest on screen (your own first).
	local nextRank = math.huge
	local nextModel: Model? = nil
	for model, look in looks do
		local userId = look.owner
		local template = templates[userId]
		local info = if template then kept[template] else nil
		local existing: Rider? = riders[model]
		if existing and (not template or not info or existing.template ~= template or existing.build ~= info.build) then
			drop(existing)
			existing = nil
		end
		if not template or not info then
			continue
		end
		-- No avatar is built for a shark that wouldn't show one: far off, one too many, faded out, drawn at rest, or
		-- too small on screen for a rider as tall as its would stand on it. The one chosen is built once every rider
		-- there is has been posed (below), and is shown and posed from the next frame.
		if not existing then
			-- (your own shark's rider is built whatever its fade: in first person the camera fades the shark out
			-- for as long as it has no rider, so a rider lost or not yet made there was never built at all)
			if
				look.near
				and look.rank <= most
				and look.rank < nextRank
				and (look.mine or look.fade < 0.99)
				and look.live
			then
				local built = standing(template, info, clock)
				if built > 0 then
					local tall = built * RiderBody.scaleFor(lengthOf(look), built)
					if tall / math.max((look.drawnRoot - eye).Magnitude, 1e-3) >= C.HIDE_APPARENT then
						nextRank, nextModel = look.rank, model
					end
				end
			end
			continue
		end
		local r: Rider = existing
		if look.mine then
			ownRider = r
		end
		-- its shark drawn at rest far off, too small to see, faded out with the camera, or one too many: not drawn
		-- (and one's first shown while its shark swims: only then does the seat say where it goes)
		local apparent = r.height / math.max((look.drawnRoot - eye).Magnitude, 1e-3)
		local shown = look.near
			and apparent >= C.HIDE_APPARENT
			and look.fade < 0.99
			and look.rank <= most + (if r.shown then SharkLooks.RANK_KEEP else 0)
			and (look.live or (r.carried and look.rig ~= nil))
		setShown(r, shown)
		if not shown and not look.mine and clock - r.hiddenAt >= keep then
			-- hidden long enough: its avatar goes (a whole character, with its clothing), until it would be drawn again
			drop(r)
			continue
		end
		-- nor posed or moved while neither its shark nor where it was left could be on screen
		if not shown or not look.placing then
			r.away = shown
			continue
		end
		if r.away then
			-- Back in view, wherever its shark has got to since: seated afresh, as one just shown is, or its body would
			-- take the way from where it was left for a jolt.
			r.away = false
			r.carried = false
			r.pending = 0
			if r.body then
				(r.body :: RiderBody.RiderBody):reset()
			end
		end
		setFade(r, look.fade)
		-- Seated on this body, at this size? The swimming body's size against its build now, and where it's going.
		local body: any = look.body
		local data = SharkSeats[look.species] or SharkSeats[DEFAULT_SPECIES]
		local k, goal = sizesOf(look, data)
		if body ~= r.seatedOn then
			-- a new body (a new species): seated afresh, its motion forgotten, since its seat isn't where it was
			seat(r, look, data, RiderSeat.wrapFor(k, goal))
			if r.body then
				(r.body :: RiderBody.RiderBody):reset()
			end
			seated = true
		elseif not seated or not r.carried then
			-- (one just shown, or back in view, doesn't wait its turn: its shark may have grown a long way meanwhile)
			if look.length ~= r.sizedFor then
				r.sizedFor = look.length
				r.want = wantedScale(r, look)
			end
			if math.abs(r.want / r.scale - 1) > C.RESCALE_STEP then
				-- the avatar itself follows its shark's size: rescaled, so measured again, and seated on a new body
				r.avatar:ScaleTo(r.want)
				r.scale = r.want
				if not measure(r) then
					drop(r)
					continue
				end
				seat(r, look, data, RiderSeat.wrapFor(k, goal))
				seated = true
			elseif RiderSeat.outgrown(k, r.k) then
				-- its shark has outgrown the wrap its legs have, or shrunk out of it
				seat(r, look, data, RiderSeat.wrapFor(k, goal))
				seated = true
			end
		end
		if k ~= r.drawnK then
			carry(r, k)
		end
		if not r.body then
			continue
		end
		local riderBody = r.body :: RiderBody.RiderBody
		-- jolts from landing in the water or on the ground
		local velocity: Vector3 = look.velocity
		if look.airborne then
			r.fallSpeed = math.max(0, -velocity.Y)
		elseif r.wasAirborne then
			local g = r.fallSpeed / (SPLASH_SPEED * math.sqrt(math.max(lengthOf(look), 1) / C.REF_LENGTH))
			riderBody:impact(Vector3.yAxis :: any, g)
			r.fallSpeed = 0
		end
		r.wasAirborne = look.airborne
		r.pending += dt
		local rig = look.rig
		if rig and r.carried and look.swam <= 0 then
			-- A frame its shark's body sat out (small on screen, it swims 20 or 30 times a second): the body's seat is
			-- where it was then, so the rider goes with the shark's mesh, as it sat.
			count += 1
			moveParts[count] = r.root
			moveFrames[count] = rig.placed * r.partLocal
			continue
		end
		local P, X, Y, Z = seatFrame(r)
		local seatCF = CFrame.fromMatrix(P, X, Y, Z)
		-- level of detail: posed whenever its shark's body swims while it's big on screen, less often when it's small;
		-- your own every frame, as your own shark swims every frame (SharkLooks). Small on screen, zoomed out or on a big
		-- grown shark, yours had been posed every second to fourth frame while its shark moved every frame (the user,
		-- 2026-11-13: "Fix animation choppiness ... on character commonly too").
		local interval = if look.mine or apparent >= C.FULL_APPARENT
			then 0
			elseif apparent >= C.FAR_APPARENT then quality.riderMidEvery
			else quality.riderFarEvery
		-- (and a frame early rather than leave a step RiderBody would cut short: SharkLooks' LOD_OVER)
		if look.live and (r.pending >= interval or not r.carried or r.pending + dt > 1.15 * C.MAX_DT) then
			local input = r.input
			input.seatP, input.seatX, input.seatY, input.seatZ = P :: any, X :: any, Y :: any, Z :: any
			input.gripL, input.gripR = skin(body, r.gripLRig) :: any, skin(body, r.gripRRig) :: any
			local stats = look.stats
			input.speed = velocity.Magnitude / math.max(stats.boostSpeed, 1e-3)
			input.boost = look.boost
			input.airborne = look.airborne
			input.hold, input.lunge = moveIntent(look)
			if look.mine then
				input.look = lookAlong :: any
			elseif look.lookTarget then
				local head = P + Y * (0.8 * r.height)
				local toward = (look.lookTarget :: Vector3) - head
				input.look = if toward.Magnitude > 1e-3 then toward.Unit :: any else nil
			else
				input.look = nil
			end
			riderBody:step(r.pending, input)
			r.pending = 0
			writePose(r)
			local rootCF = CFrame.fromMatrix(
				riderBody.rootP :: any,
				riderBody.rootX :: any,
				riderBody.rootY :: any,
				riderBody.rootZ :: any
			)
			r.rootLocal = seatCF:ToObjectSpace(rootCF)
		end
		local rootCF = seatCF * r.rootLocal
		if rig then
			r.partLocal = rig.placed:ToObjectSpace(rootCF)
		end
		r.carried = true
		count += 1
		moveParts[count] = r.root
		moveFrames[count] = rootCF
	end
	for i = #moveParts, count + 1, -1 do
		moveParts[i] = nil
		moveFrames[i] = nil
	end
	if count > 0 then
		workspace:BulkMoveTo(moveParts, moveFrames, Enum.BulkMoveMode.FireCFrameChanged)
	end
	-- This frame's build, if a shark wants a rider.
	if nextModel then
		local look = looks[nextModel]
		local template = templates[look.owner]
		local info = if template then kept[template] else nil
		if template and info and not build(nextModel, look, look.owner, template, info, info.height, clock) then
			-- its copy was no rider: the template is measured again before another copy is made
			info.height, info.retryAt = 0, clock + MEASURE_RETRY
		end
	end
end

-- Your shark ate: your rider cheers.
function RiderLooks.cheer()
	for _, rider in riders do
		local look = SharkLooks.lookOf(rider.model)
		if look and look.mine and rider.body then
			(rider.body :: RiderBody.RiderBody):cheer()
		end
	end
end

-- Your shark was bitten: your rider is jolted to one side.
function RiderLooks.hurt()
	for _, rider in riders do
		local look = SharkLooks.lookOf(rider.model)
		if look and look.mine and rider.body then
			local body = rider.body :: RiderBody.RiderBody
			local side = if math.random() < 0.5 then -1 else 1
			body:impact((body.lastX * side) :: any, HURT_JOLT)
		end
	end
end

-- A knock on the shark `model`: pushed along world `direction` by `g` (1 a solid bump). For whatever hits sharks next.
function RiderLooks.impact(model: Model, direction: Vector3, g: number)
	local rider = riders[model]
	if rider and rider.body then
		(rider.body :: RiderBody.RiderBody):impact(direction.Unit :: any, g)
	end
end

function RiderLooks.start()
	folder = Instance.new("Folder")
	folder.Name = "Riders"
	folder.Parent = workspace
	avatars = ReplicatedStorage:WaitForChild("RiderAvatars") :: Folder
	local function add(child: Instance)
		local id = tonumber(child.Name)
		if id and child:IsA("Model") then
			templates[id] = child
			local old = kept[child]
			if old and old.watch then
				old.watch:Disconnect()
			end
			local info: Kept = { build = 0, watch = nil, height = 0, retryAt = 0 }
			kept[child] = info
			local function readBuild()
				local value = child:GetAttribute("Build")
				info.build = if type(value) == "number" then value else 0
			end
			readBuild()
			info.watch = child:GetAttributeChangedSignal("Build"):Connect(readBuild)
		end
	end
	avatars.ChildAdded:Connect(add)
	avatars.ChildRemoved:Connect(function(child)
		local id = tonumber(child.Name)
		if id and templates[id] == child then
			templates[id] = nil
		end
		if child:IsA("Model") then
			-- (its listener holds the template: left connected, a player who left kept their whole avatar here
			-- wherever the server's Destroy doesn't reach this client as one)
			local info = kept[child]
			if info and info.watch then
				info.watch:Disconnect()
			end
			kept[child] = nil
		end
	end)
	for _, child in avatars:GetChildren() do
		add(child)
	end
	SharkLooks.afterUpdate = Probe.part("RiderLooks", "SharkLooks", update)
	if studio then
		workspace:GetAttributeChangedSignal("DevRiderPose"):Connect(function()
			for _, rider in riders do
				rider.seatedOn = nil -- seated again next frame, in the pose asked for
			end
		end)
	end
	-- In Studio, a player's DevRiderEvent ("cheer", "hurt" or "impact", or "cheer#2" to do it again) does that to their
	-- rider, for reviewing its reactions (the animation-review skill).
	if game:GetService("RunService"):IsStudio() then
		local player = game:GetService("Players").LocalPlayer
		player:GetAttributeChangedSignal("DevRiderEvent"):Connect(function()
			local value = player:GetAttribute("DevRiderEvent")
			local name = if type(value) == "string" then string.match(value, "^[^#]+") else nil
			if name == "cheer" then
				RiderLooks.cheer()
			elseif name == "hurt" then
				RiderLooks.hurt()
			elseif name == "impact" then
				for model, rider in riders do
					local look = SharkLooks.lookOf(model)
					if look and look.mine and rider.body then
						-- a wall ahead: pushed back, hard
						RiderLooks.impact(model, (rider.body :: RiderBody.RiderBody).lastZ :: any, 1.6)
					end
				end
			end
		end)
	end
end

-- Your own shark's rider, if one's been built for it: the one the frame's loop last found on your shark, if that's
-- still yours (the camera asks three times a frame, which was a walk of every rider each time).
local function own(): Rider?
	local rider = ownRider
	if rider then
		local look = SharkLooks.lookOf(rider.model)
		if look and look.mine and rider.rig then
			return rider
		end
	end
	return nil
end

-- Whether your own shark has a rider: in first person the camera looks out of its head (SharkCamera), with your shark
-- and the rider's arms and legs drawn round it.
function RiderLooks.hasOwn(): boolean
	return own() ~= nil
end

-- Your own rider's head where it's drawn this frame (posed in SharkLooks' frame step, before the camera's), and the
-- head's size; nil while the rider isn't drawn. From the pose's own frames carried onto where its root part is drawn,
-- not the head part's CFrame, which the engine may not have moved to its joints' new Transforms yet.
function RiderLooks.ownHead(): (CFrame?, Vector3)
	local rider = own()
	if not rider or not rider.shown or not rider.carried or not rider.body or not rider.rig then
		return nil, Vector3.one
	end
	local body = rider.body :: RiderBody.RiderBody
	local i = (rider.rig :: RiderBody.Rig).head
	local head = CFrame.fromMatrix(body.wP[i] :: any, body.wX[i] :: any, body.wY[i] :: any, body.wZ[i] :: any)
	local root = CFrame.fromMatrix(body.rootP :: any, body.rootX :: any, body.rootY :: any, body.rootZ :: any)
	return rider.root.CFrame * root:ToObjectSpace(head), rider.headSize
end

-- In first person (true) your own rider's head and what's worn on it aren't drawn; out of it (false) they are again.
function RiderLooks.setFirstPerson(on: boolean)
	local rider = own()
	if rider and rider.headless ~= on then
		rider.headless = on
		writeFade(rider)
	end
end

-- For tests: a shark's rider, if it has one.
function RiderLooks.riderOf(model: Model): any
	return riders[model]
end

return RiderLooks
