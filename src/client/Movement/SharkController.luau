--!strict
-- Spec: wiki/systems/shark-movement.md
-- The adapter between the swim step and the engine. Every physics step it reads where physics put the shark, runs
-- SwimStep with this frame's input, and writes the result into the movers: the velocity into Thrust, the orientation
-- into Heading. The client owns the shark's physics, so this is all it takes to swim. It also eases the physics body and
-- the speeds to the shark's Length as it grows or shrinks, a sliver at a time (growth.md), and takes shoves: a bite coming
-- away yanks the shark off on its own for a moment (eating-and-bites), and a crash through something takes some of its
-- speed (destruction). Going through a speed ring surges it (shark-movement.md, Speed rings). On land it lets a ragdoll
-- of the shark's own body carry it (SharkRagdoll), which flops where the step hops and jumps.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))
local StarterGui = game:GetService("StarterGui")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EatConfig = require(Shared:WaitForChild("Eating"):WaitForChild("EatConfig"))
local Growth = require(Shared:WaitForChild("Eating"):WaitForChild("Growth"))
local MovementConfig = require(Shared:WaitForChild("Movement"):WaitForChild("MovementConfig"))
local SwimStep = require(Shared:WaitForChild("Movement"):WaitForChild("SwimStep"))
local SpeedRings = require(Shared:WaitForChild("Movement"):WaitForChild("SpeedRings"))
local Input = require(script.Parent.Input)
local Rings = require(script.Parent.Rings)
local SharkRagdoll = require(script.Parent.SharkRagdoll)
local Net = require(script.Parent.Parent:WaitForChild("Net"):WaitForChild("Blink"))

local player = Players.LocalPlayer
local studio = RunService:IsStudio()
local admin = require(
	game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Dev"):WaitForChild("Admin")
).allowed(Players.LocalPlayer)

local SharkController = {}

-- The latest state and the shark's numbers, for the camera and the HUD. nil until the shark arrives.
SharkController.state = nil :: SwimStep.State?
-- How fast the shark's frame turned over its last step, radians a second about this axis (its length): what the look
-- turns your shark by each rendered frame, as the steps come one or two to a frame at 240 a second (SharkLooks).
SharkController.turning = Vector3.zero
SharkController.stats = nil :: SwimStep.Stats?
SharkController.root = nil :: BasePart?
-- Fires with the shark's new CFrame when the server moves it (reset, pull-back), so the camera can jump with it.
SharkController.teleported = Instance.new("BindableEvent")
-- What the shark can stand on besides the world (VehicleBodies sets it: vehicles' bodies, whose decks carry a shark
-- by the engine's friction).
SharkController.alsoGround = {} :: { Instance }
-- Called at the start of every step the shark takes, before physics moves it, with the step's seconds (Breaking sets
-- it: what the shark is about to crash into is dealt with before the engine stops it there).
SharkController.beforeStep = nil :: ((dt: number) -> ())?
-- What a creature in the shark's jaws wants, studs a second, and its share of the tug (Eating sets them; nil: nothing).
SharkController.pull = nil :: Vector3?
SharkController.pullShare = 0

-- A shove going on: its velocity, how long it lasts, how long is left (SharkController.shove).
local shoveVelocity = Vector3.zero
local shoveTime, shoveLeft, shoveShare = 1, 0, 0
-- The share of its swim velocity the next step keeps (SharkController.slow); 1: all of it.
local slowBy = 1
-- Where the shark was at its last step, to see it go through a speed ring on its way to this one (nil: just moved
-- there by the server), and the os.clock() it last went through one.
local ringFrom: Vector3? = nil
local surgeAt = -math.huge
local ringsPassed = 0

local nextState: SwimStep.State? = nil
local thrust: LinearVelocity? = nil
local heading: AlignOrientation? = nil
local lift: VectorForce? = nil
local liftMass = 0
-- On land the engine moves the body (setLand), and a hop flops it a little about its length, by chance.
local landMode = false
local flop = Random.new()
-- The length the body is easing to (the model's Length), where it's got to, how fast, and the length of the box now.
local goalLength, bodyLength, bodyRate, boxLength = 0, 0, 0, 0
local input: SwimStep.Input = {
	move = Vector2.zero,
	aimLook = Vector3.new(0, 0, -1),
	aimRight = Vector3.new(1, 0, 0),
	boost = false,
	time = 0,
	ground = nil,
}
-- The ground under the shark: only the world (the map, or the dev world), never sharks, fish or effects.
local groundParams = RaycastParams.new()
groundParams.FilterType = Enum.RaycastFilterType.Include
local touchParams = OverlapParams.new()
touchParams.FilterType = Enum.RaycastFilterType.Include
touchParams.MaxParts = 1
local groundWorld: Instance? = nil
local groundAlso: { Instance }? = nil
local groundWorldAt = -math.huge -- os.clock() the world was last looked up
-- The last look, reused by the physics steps of the same frame (they come in a burst at its start).
local groundAt = -math.huge
local groundTop: number? = nil
local groundWhat: Instance? = nil
local groundTouching = false
-- The body's box grown by LAND_CONTACT, unseen and found by nothing, for the look round its sides: GetPartsInPart goes
-- by the world's real shapes, where GetPartBoundsInBox went by their bounding boxes, which reach far past a wedge's
-- slope, a turned block or a boat's masts, so a shark dropped over a boat counted as on land in the air (2026-11-13).
local touchProbe: Part? = nil

local function probeAt(cf: CFrame, size: Vector3): Part
	local probe = touchProbe
	if not probe or probe.Parent ~= workspace then
		local made = Instance.new("Part")
		made.Name = "SharkTouchProbe"
		made.Anchored = true
		made.CanCollide = false
		made.CanQuery = false
		made.CanTouch = false
		made.CastShadow = false
		made.Transparency = 1
		made.Parent = workspace
		touchProbe = made
		probe = made
	end
	local made = probe :: Part
	if made.Size ~= size then
		made.Size = size
	end
	made.CFrame = cf
	return made
end

-- The ground under the shark's belly: the top of what's under it within MovementConfig.LAND_REACH lengths, what that
-- is, and whether the body touches the ground. A thin box the body's footprint, turned to its heading, is cast down
-- from its top: a single ray from its middle had missed what a long body lies on across a terrace's edge, so it
-- counted as in the air there and couldn't hop (the user, 2026-11-13: "Can get stuck randomly on edges"). It touches
-- where that's within LAND_CONTACT lengths of its lowest point, or where its box grown by that much meets the world's
-- real shapes anywhere (an edge under its side). Nothing under the water's surface level or over open water.
local function groundUnder(root: BasePart, stats: SwimStep.Stats): (number?, Instance?, boolean)
	local position = root.Position
	-- Well under the lowest the sea's surface can be, the shark can't be on land whatever's under it (SwimStep puts it
	-- on land only above the surface, less LAND_WET of its length while it's already there): no look needed.
	if position.Y < SwimStep.surfaceFloor() - MovementConfig.LAND_WET * stats.length then
		return nil, nil, false
	end
	local clock = os.clock()
	if clock - groundAt < 0.004 then
		return groundTop, groundWhat, groundTouching
	end
	groundAt = clock
	local also = SharkController.alsoGround
	if clock - groundWorldAt >= 2 or (groundWorld and not groundWorld.Parent) or also ~= groundAlso then
		groundWorldAt = clock
		local world = workspace:FindFirstChild("Map") or workspace:FindFirstChild("DevWorld")
		if world ~= groundWorld or also ~= groundAlso then
			groundWorld, groundAlso = world, also
			local list = table.clone(also)
			if world then
				table.insert(list, world)
			end
			groundParams.FilterDescendantsInstances = list
			touchParams.FilterDescendantsInstances = list
		end
	end
	groundTop, groundWhat, groundTouching = nil, nil, false
	if not groundWorld and #also == 0 then
		return nil, nil, false
	end
	local cf = root.CFrame
	local size = root.Size
	local right, up, look = cf.RightVector, cf.UpVector, cf.LookVector
	-- how far the box reaches up and down from its middle, however it's turned
	local halfY = (math.abs(right.Y) * size.X + math.abs(up.Y) * size.Y + math.abs(look.Y) * size.Z) / 2
	-- its footprint, along its heading and across it
	local flat = Vector3.new(look.X, 0, look.Z)
	if flat.Magnitude < 1e-3 then
		flat = Vector3.new(up.X, 0, up.Z)
	end
	flat = if flat.Magnitude > 1e-3 then flat.Unit else Vector3.new(0, 0, -1)
	local side = flat:Cross(Vector3.yAxis)
	local along = math.abs(right:Dot(flat)) * size.X
		+ math.abs(up:Dot(flat)) * size.Y
		+ math.abs(look:Dot(flat)) * size.Z
	local across = math.abs(right:Dot(side)) * size.X
		+ math.abs(up:Dot(side)) * size.Y
		+ math.abs(look:Dot(side)) * size.Z
	local from = CFrame.lookAt(position, position + flat) + Vector3.new(0, halfY - 0.05, 0)
	local reach = 2 * halfY + MovementConfig.LAND_REACH * stats.length
	local hit =
		workspace:Blockcast(from, Vector3.new(across * 0.9, 0.1, along * 0.9), Vector3.new(0, -reach, 0), groundParams)
	local contact = MovementConfig.LAND_CONTACT * stats.length
	local touching = false
	if hit then
		groundTop, groundWhat = hit.Position.Y, hit.Instance
		touching = position.Y - halfY - hit.Position.Y <= contact
	end
	if not touching then
		touching = #workspace:GetPartsInPart(probeAt(cf, size + Vector3.one * (2 * contact)), touchParams) > 0
	end
	groundTouching = touching
	return groundTop, groundWhat, touching
end

-- The hold upright on land: LAND_HOLD_TORQUE times what it holds up (the ragdoll's whole mass, or the box's) times the
-- shark's length squared. Carried by the ragdoll and off the ground, only LAND_HOLD_AIR of it: a hop twists and
-- throws the body about in the air, and it rights itself once it's down (the user, 2026-11-14: "tries to stay
-- upright", and flopping "ragdoll-like").
local holdAirborne = false
local function holdTorque(root: BasePart): number
	local mass = if SharkRagdoll.active() then SharkRagdoll.mass() else root.AssemblyMass
	local share = if SharkRagdoll.active() and holdAirborne then MovementConfig.LAND_HOLD_AIR else 1
	return mass * bodyLength * bodyLength * MovementConfig.LAND_HOLD_TORQUE * share
end

-- Lets go of the body on land, or takes it back (wiki/systems/shark-movement.md, On land): on land the thrust and the
-- lift that cancels the engine's gravity are off, so the engine's gravity, collisions and friction move it, and the
-- step's heading holds it belly down softly (LAND_HOLD_TORQUE, LAND_HOLD_RESPONSE), so it can tip, slide and flop.
-- Since 2026-11-14 the ragdoll of its own body carries it there, the Root welded to its chest (SharkRagdoll: the user,
-- "It should be like controlling a shark ragdoll, instead of a weird hitbox on land"); until the ragdoll is built, or
-- where it can't be, the box alone does, with LAND_GRIP of friction. In the water and the air the step drives the box
-- again, rigidly, with no friction.
local function setLand(root: BasePart, on: boolean)
	landMode = on
	local push, hold, float = thrust, heading, lift
	if not push or not hold or not float then
		return
	end
	push.Enabled = not on
	float.Enabled = not on
	hold.RigidityEnabled = not on
	if on then
		hold.Responsiveness = MovementConfig.LAND_HOLD_RESPONSE
		if SharkRagdoll.ready() then
			SharkRagdoll.enter(root, bodyLength)
		else
			root.CustomPhysicalProperties = PhysicalProperties.new(1, MovementConfig.LAND_GRIP, 0, 100, 100)
		end
		hold.MaxTorque = holdTorque(root)
	else
		SharkRagdoll.leave()
		root.CustomPhysicalProperties = PhysicalProperties.new(1, 0, 0, 100, 100)
	end
end

-- Gives the physics box its size for a shark `length` long. Only this client simulates the box, so only this client
-- needs it: the server built it at the shark's base and never resizes it.
local function setBox(root: BasePart, length: number)
	boxLength = length
	root.Size = Vector3.new(MovementConfig.BODY_WIDTH, MovementConfig.BODY_WIDTH, MovementConfig.BODY_LENGTH) * length
end

local function bind(model: Model)
	local root = model:WaitForChild("Root") :: BasePart
	thrust = root:WaitForChild("Thrust") :: LinearVelocity
	heading = root:WaitForChild("Heading") :: AlignOrientation
	lift = root:WaitForChild("Lift") :: VectorForce
	liftMass = 0
	local lengthNow = model:GetAttribute("Length")
	local length: number = if type(lengthNow) == "number" then lengthNow else 7.9
	local base = model:GetAttribute("BaseLength")
	SharkController.stats = SwimStep.stats(length, if type(base) == "number" then base else length)
	goalLength, bodyLength, bodyRate = length, length, 0
	setBox(root, length)
	SharkController.state = SwimStep.newState(root.CFrame)
	nextState = SwimStep.newState(root.CFrame)
	SharkController.root = root
	-- a ragdoll built for the last shark of this species is kept (prepare resizes it); another species' is rebuilt
	SharkRagdoll.leave()
	setLand(root, false)
	local speciesNow = model:GetAttribute("Species")
	if type(speciesNow) == "string" then
		SharkRagdoll.prepare(speciesNow, length)
	end
	ringFrom = nil
	SharkController.teleported:Fire(root.CFrame)

	-- Growing or shrinking (wiki/systems/growth.md): the body and its speeds ease to the new length.
	model:GetAttributeChangedSignal("Length"):Connect(function()
		local grown = model:GetAttribute("Length")
		if type(grown) == "number" and grown > 0 and SharkController.root == root then
			goalLength = grown
		end
	end)

	model:GetAttributeChangedSignal("TeleportId"):Connect(function()
		local cframe = model:GetAttribute("TeleportCFrame")
		local state = SharkController.state
		local stats = SharkController.stats
		if typeof(cframe) ~= "CFrame" or not state or not stats then
			return
		end
		-- off the ragdoll first: moved with the Root, the chest would drag the rest of it across the jump
		if landMode then
			setLand(root, false)
		end
		root.CFrame = cframe
		root.AssemblyLinearVelocity = Vector3.zero
		local fresh = SwimStep.newState(cframe)
		fresh.meter = state.meter
		SharkController.state = fresh
		-- A shark moved by the server (killed and back at the start, say) is its new size at once.
		bodyLength, bodyRate = goalLength, 0
		SwimStep.resize(stats, goalLength)
		setBox(root, goalLength)
		shoveLeft = 0
		ringFrom = nil
		surgeAt = -math.huge
		SharkController.teleported:Fire(cframe)
	end)
	model.Destroying:Connect(function()
		if SharkController.root == root then
			SharkController.root = nil
			SharkController.state = nil
			landMode = false
			SharkRagdoll.leave()
		end
	end)
end

local function step(dt: number)
	local root = SharkController.root
	local state = SharkController.state
	local stats = SharkController.stats
	local spare, thrust, heading, lift = nextState, thrust, heading, lift
	if not root or not state or not stats or not spare or not thrust or not heading or not lift then
		return
	end
	if bodyLength ~= goalLength then
		bodyLength, bodyRate = Growth.easeLength(bodyLength, bodyRate, goalLength, dt)
		SwimStep.resize(stats, bodyLength)
		if bodyLength == goalLength or math.abs(bodyLength - boxLength) >= EatConfig.GROW_SCALE_STEP * boxLength then
			setBox(root, bodyLength)
			SharkRagdoll.resize(bodyLength)
		end
	end
	local before = SharkController.beforeStep
	if before then
		before(dt)
	end
	-- Feed the step where physics put the shark: collisions and the server's corrections show up here. Not the
	-- measured velocity, though: it lags the mover's target by a frame or two, and feeding it back threw away every
	-- frame's acceleration (a dash never got past 20 studs/s in Studio). The step keeps its own velocity, and the
	-- engine stops the body against walls and the seabed regardless.
	state.position = root.Position
	-- through a speed ring on the way here: a surge, and the ring flashes
	local here = root.Position
	if ringFrom then
		local ring = SpeedRings.through(Rings.list(), ringFrom :: Vector3, here, MovementConfig.RING_REACH)
		if ring then
			surgeAt = os.clock()
			ringsPassed += 1
			Rings.passed(ring)
		end
	end
	ringFrom = here
	if slowBy < 1 then
		state.velocity *= slowBy
		slowBy = 1
	end

	local aim = workspace.CurrentCamera.CFrame
	input.move = Input.move()
	input.aimLook = aim.LookVector
	input.aimRight = aim.RightVector
	input.boost = Input.boost()
	input.time = workspace:GetServerTimeNow()
	local ground, _, touching = groundUnder(root, stats)
	input.ground = ground
	input.touching = touching
	input.gravity = workspace.Gravity
	-- on land the engine moves the body: the step goes by how it really moves
	input.velocity = if state.onLand then root.AssemblyLinearVelocity else nil
	input.pull = SharkController.pull
	input.pullShare = SharkController.pullShare
	input.surge = SpeedRings.surge(os.clock() - surgeAt)
	if shoveLeft > 0 then
		-- The shove takes `share` of the motion at first and none at the end, quickly at first; it steers the nose its way
		-- like a tug, and never takes the shark past its top speed (SwimStep).
		shoveLeft = math.max(shoveLeft - dt, 0)
		input.pull = shoveVelocity
		input.pullShare = shoveShare * math.sqrt(shoveLeft / shoveTime)
	end

	local out = SwimStep.step(state, input, stats, dt, spare)
	-- For testing: the boost meter stays full, in Studio unless the player's DevInfiniteBoost attribute is false, and
	-- for an admin in a live server only while it's true (the admin panel's boost button, or its I key)
	local infinite = player:GetAttribute("DevInfiniteBoost")
	if if studio then infinite ~= false else (infinite == true and admin) then
		out.meter = 1
	end
	nextState = state
	SharkController.state = out
	local switched = out.onLand ~= landMode
	if switched then
		setLand(root, out.onLand)
		if not out.onLand then
			-- back in the water or off into the air: the step goes on from where the engine left the body, turned and
			-- moving as it is
			local cf = root.CFrame
			out.forward, out.up = cf.LookVector, cf.UpVector
			out.velocity = root.AssemblyLinearVelocity
			out.drive = out.velocity
		end
	elseif landMode and not SharkRagdoll.active() and SharkRagdoll.ready() then
		-- the ragdoll was built while the shark lay on land as the box: it takes over now
		setLand(root, true)
	end
	-- the turn this step made, as a rate: from the frame before to the one after, about the axis that takes one to
	-- the other (none on the step it went ashore or back, which turns it all at once)
	if dt > 0 and not switched then
		local turned = SwimStep.frame(out, Vector3.zero) * SwimStep.frame(state, Vector3.zero):Inverse()
		local axis, angle = turned:ToAxisAngle()
		SharkController.turning = if angle > 1e-6 and angle < math.pi * 0.9 then axis * (angle / dt) else Vector3.zero
	elseif switched then
		SharkController.turning = Vector3.zero
	end

	if out.onLand then
		-- A hop or a jump. Carried by the ragdoll, it's thrown limp: every body of it gets the hop, its middle rising
		-- more than its ends, its chest twisting and its head, tail and fins each spinning by chance (SharkRagdoll,
		-- LandFlop). On the box alone, the kick is added to how it moves at once, with a flop about its length. A
		-- vehicle's deck carries it by the engine's friction: its body moves as the vehicle does (VehicleBodies).
		local kick = out.kick
		if SharkRagdoll.active() then
			-- its way along the ground, and how fast it rises: the ragdoll throws its whole body so (LandFlop)
			local flop = if kick ~= Vector3.zero then Vector3.new(kick.X, out.rise, kick.Z) else Vector3.zero
			SharkRagdoll.drive(flop, out.jumped)
			-- off the ground (or just thrown off it), the hold upright gives way
			local airborne = not out.touching or kick ~= Vector3.zero
			if airborne ~= holdAirborne then
				holdAirborne = airborne
				heading.MaxTorque = holdTorque(root)
			end
		elseif kick ~= Vector3.zero then
			root.AssemblyLinearVelocity += kick
			root.AssemblyAngularVelocity += root.CFrame.LookVector * (flop:NextNumber(-1, 1) * MovementConfig.LAND_FLOP_ROLL)
		end
	else
		thrust.VectorVelocity = out.drive
	end
	heading.CFrame = SwimStep.frame(out, Vector3.zero)
	-- The box's mass goes with its size, so the forces follow it: the same acceleration at any size.
	local mass = root.AssemblyMass
	if mass ~= liftMass then
		liftMass = mass
		lift.Force = Vector3.new(0, mass * workspace.Gravity, 0)
		thrust.MaxForce = mass * MovementConfig.THRUST_MAX_ACCEL
		if landMode then
			heading.MaxTorque = holdTorque(root)
		end
	end
end

-- Yanks the shark at `velocity` for `time` seconds, `share` of its motion at first, fading to none.
function SharkController.shove(velocity: Vector3, time: number, share: number)
	shoveVelocity, shoveTime, shoveLeft, shoveShare = velocity, math.max(time, 1e-3), time, share
end

-- Takes speed off the shark at its next step: it keeps `keep` of its swim velocity (a crash through something).
function SharkController.slow(keep: number)
	slowBy = math.min(slowBy, math.clamp(keep, 0, 1))
end

-- Takes over Roblox's reset button: there's no character to reset, so it asks the server to move the shark back.
local function takeOverReset()
	local pressed = Instance.new("BindableEvent")
	pressed.Event:Connect(function()
		Net.RequestReset.Fire(nil)
	end)
	-- The core scripts register ResetButtonCallback a moment after the game starts.
	for _ = 1, 50 do
		if pcall(StarterGui.SetCore, StarterGui, "ResetButtonCallback", pressed) then
			return
		end
		task.wait(0.2)
	end
	warn("Couldn't take over the reset button")
end

-- In Studio, the shark's numbers go on the player as attributes ten times a second, for playtests to read.
local function startDebugAttributes()
	local elapsed = 0
	Probe.connect(RunService.Heartbeat, "SharkController", function(dt)
		elapsed += dt
		local state = SharkController.state
		if elapsed < 0.1 or not state then
			return
		end
		elapsed = 0
		player:SetAttribute("DebugSpeed", math.floor(state.velocity.Magnitude * 10 + 0.5) / 10)
		player:SetAttribute("DebugAirborne", state.airborne)
		player:SetAttribute("DebugOnLand", state.onLand)
		player:SetAttribute("DebugBoosting", state.boosting)
		player:SetAttribute("DebugMeter", math.floor(state.meter * 100 + 0.5) / 100)
		player:SetAttribute("DebugPosition", state.position)
		player:SetAttribute("DebugForward", state.forward)
		player:SetAttribute("DebugUp", state.up)
		player:SetAttribute("DebugSpin", math.floor(state.spinRoll * 10 + 0.5) / 10)
		player:SetAttribute("DebugSurge", math.floor(state.surge * 100 + 0.5) / 100)
		player:SetAttribute("DebugRings", ringsPassed)
	end)
end

function SharkController.start()
	local sharks = workspace:WaitForChild("Sharks")
	local function consider(child: Instance)
		if child:IsA("Model") and child:GetAttribute("OwnerUserId") == player.UserId then
			bind(child)
		end
	end
	sharks.ChildAdded:Connect(consider)
	for _, child in sharks:GetChildren() do
		consider(child)
	end
	Rings.start()
	Probe.connect(RunService.PreSimulation, "SharkController", step)
	task.spawn(takeOverReset)
	if RunService:IsStudio() then
		startDebugAttributes()
	end
end

return SharkController
