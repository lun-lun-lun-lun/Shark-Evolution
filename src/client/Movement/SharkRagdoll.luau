--!strict
-- Spec: wiki/systems/shark-movement.md (On land)
-- Your own shark on land as a ragdoll (the user, 2026-11-14: "It should be like controlling a shark ragdoll, instead of
-- a weird hitbox on land ... they're flopping to move, and it tries to stay upright. Each limb should have accurate
-- collision and matter").
--
-- Its bodies are the pieces of its hull (SharkHull): the chain's bones (Head, Chest, Spine1 to Spine4, Tail) and the
-- pectoral fins, each a convex mesh made here from the hull's corners (AssetService:CreateMeshPartAsync: nothing is
-- uploaded) that the engine collides by its real shape and weighs by its volume; the dorsal fins and the tail's lobes
-- are welded to the body they hang off. Every piece's mesh is built about its body's joint (its bone's head) with the
-- rig's axes (+Y up, the snout towards +Z), and a mesh made so keeps its own origin, so a body's parts all sit at its
-- joint's frame: welded with no offset, scaled about the joint by Size. Ball sockets join the bodies at the joints,
-- within limits, and each joint's muscle (an AlignOrientation between its two bodies, the reaction on the parent)
-- pulls the body beyond it softly towards straight: limp, too weak to hold itself out, so lifted it hangs and it lies
-- as it falls; the pectoral fins are held to their rest softly too, so they give under the body's weight.
--
-- Only this client has them: nothing here is replicated. While it's on land the shark's Root (the physics body the
-- server and the other players see) is welded to the Chest, colliding with nothing and weighing next to nothing, so it
-- goes where the ragdoll's chest goes, and its Heading holds the chest upright and turned as the swim step's land hold
-- asks (SharkController). The step's hops and jumps throw it here (LandFlop): every body the hop's way along the
-- ground, the middle rising more than the ends, the chest twisting and the head, tail and fins each spinning by
-- chance, so it flails and slaps down limp, a little differently every time.
--
-- Built when the shark arrives, a piece every BUILD_GAP seconds (each mesh takes the engine a few milliseconds, more on
-- a phone, so the build doesn't hitch a frame), and parked out of the world; until it's built, and in a place where
-- meshes can't be made at runtime, land is the single box it was before (SharkController).

local AssetService = game:GetService("AssetService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Swim = Shared:WaitForChild("Swim")
local SharkHull = require(Swim:WaitForChild("SharkHull"))
local SharkRigs = require(Swim:WaitForChild("SharkRigs"))
local SwimBody = require(Swim:WaitForChild("SwimBody"))
local Movement = Shared:WaitForChild("Movement")
local LandFlop = require(Movement:WaitForChild("LandFlop"))
local C = require(Movement:WaitForChild("RagdollConfig"))

local SharkRagdoll = {}

local studio = RunService:IsStudio()

type Body = {
	name: string,
	parts: { BasePart }, -- its own piece first, then the rest of its pieces, welded to it
	centres: { Vector3 }, -- each part's hull's middle (its corners' mean) in the rig's space, studs as built
	joint: Vector3, -- its joint (its bone's head) in the rig's space, studs as built
	parent: Body?, -- the body it hangs off (the Chest: none)
	ahead: boolean, -- its far end is snout-ward of its joint (the head)
	chainIndex: number, -- its joint's place on the chain (LandFlop's joints, 1 the neck), 0 for a fin
	socket: BallSocketConstraint?,
	sockets: { Attachment }, -- the socket's two attachments, on the parent and on this body
	goal: Attachment?, -- the muscle's attachment on the parent, turned to where this body should be
	goalRest: CFrame, -- that attachment's CFrame at rest, in the parent's part
	pulls: { Attachment }, -- every muscle attachment, for resizing
	muscle: AlignOrientation?,
	reach: number, -- the weight beyond its joint times its lever there (mass × studs), at the size now
	place: number, -- its middle's place along the shark, 0 the snout and 1 the tail's tip (LandFlop)
	kind: string, -- "chest", "end" (the head, the tail), "fin" or "spine", for its kick (LandFlop)
	friction: number, -- the socket's friction torque at the weight's torque (reach × gravity)
}

local function vec(a: { number }): Vector3
	return Vector3.new(a[1], a[2], a[3])
end

-- The rotation part of a CFrame as a quaternion x, y, z, w.
local function quat(cf: CFrame): (number, number, number, number)
	local _, _, _, m11, m12, m13, m21, m22, m23, m31, m32, m33 = cf:GetComponents()
	local trace = m11 + m22 + m33
	if trace > 0 then
		local s = 0.5 / math.sqrt(trace + 1)
		return (m32 - m23) * s, (m13 - m31) * s, (m21 - m12) * s, 0.25 / s
	elseif m11 > m22 and m11 > m33 then
		local s = 2 * math.sqrt(1 + m11 - m22 - m33)
		return 0.25 * s, (m12 + m21) / s, (m13 + m31) / s, (m32 - m23) / s
	elseif m22 > m33 then
		local s = 2 * math.sqrt(1 + m22 - m11 - m33)
		return (m12 + m21) / s, 0.25 * s, (m23 + m32) / s, (m13 - m31) / s
	end
	local s = 2 * math.sqrt(1 + m33 - m11 - m22)
	return (m13 + m31) / s, (m23 + m32) / s, 0.25 * s, (m21 - m12) / s
end

local function mul(
	ax: number,
	ay: number,
	az: number,
	aw: number,
	bx: number,
	by: number,
	bz: number,
	bw: number
): (number, number, number, number)
	return ax * bw + aw * bx + ay * bz - az * by,
		ay * bw + aw * by + az * bx - ax * bz,
		az * bw + aw * bz + ax * by - ay * bx,
		aw * bw - ax * bx - ay * by - az * bz
end

-- The ragdoll being built or built: whose, at what size, and its bodies.
local species: string? = nil
local built = 0 -- the shark's length as built (SharkHull)
local scale = 1 -- studs now per stud as built: its parts are this size
local bodies: { [string]: Body } = {}
local order: { Body } = {} -- the chain front to back, then the fins: parents before what hangs off them
local chain: { Body } = {} -- by LandFlop's joint number
local model: Model? = nil
local ready = false
local building = 0 -- which build is running: a newer one stops an older one
local pending = false -- a build is running
local totalMass = 0
-- On land: the weld that carries the shark's Root on the Chest, and the Root's own properties to give back.
local active = false
local rootWeld: WeldConstraint? = nil
local carried: BasePart? = nil
local rootProperties: PhysicalProperties? = nil
local rootPriority = 0
local flop = LandFlop.new(math.floor(os.clock() * 1000) + 1)
-- Each body's part in a hop's kick (LandFlop), in `order`, and the kick's tables, reused.
local kickParts: { LandFlop.Part } = {}
local kickVelocity: { Vector3 } = {}
local kickSpin: { Vector3 } = {}
-- os.clock() of the last hop, for reviewing (DevFreezeHop).
local hopAt = -math.huge
-- The drawn pose at the last frame on land, for the blend back to swimming (SharkRagdoll.blend).
local lastQ: { number } = {}
local lastRoot = Vector3.zero
local blendLeft = 0
-- Each driven bone of the drawn swimming body (by its index) to the body that carries it, for the body last posed.
local boneBodies: { Body } = {}
local posedBody: any = nil

SharkRagdoll.flop = flop

local function folder(): Model
	local m = model
	if not m then
		local made = Instance.new("Model")
		made.Name = "SharkRagdoll"
		model = made
		m = made
	end
	return m :: Model
end

local function attachment(part: BasePart, name: string, cf: CFrame): Attachment
	local a = Instance.new("Attachment")
	a.Name = name
	a.CFrame = cf
	a.Parent = part
	return a
end

-- One piece's convex mesh, its corners about `joint` (studs as built) and scaled by k: a MeshPart the engine collides
-- by its hull. nil if the engine won't make one here.
local function piecePart(points: { Vector3 }, joint: Vector3, k: number): MeshPart?
	local ok, result = pcall(function()
		local mesh = AssetService:CreateEditableMesh({ FixedSize = false })
		local ids: { number } = {}
		for i, p in points do
			ids[i] = mesh:AddVertex((p - joint) * k)
		end
		-- The hull is made from the corners: the triangles only have to be valid, a fan does (2026-11-14, Studio).
		for i = 2, #ids - 1 do
			mesh:AddTriangle(ids[1], ids[i], ids[i + 1])
		end
		local part = AssetService:CreateMeshPartAsync(
			Content.fromObject(mesh),
			{ CollisionFidelity = Enum.CollisionFidelity.Hull }
		)
		-- The collision is made with the part and stays: the mesh needn't (2026-11-14, Studio).
		mesh:Destroy()
		return part
	end)
	if not ok then
		warn("SharkRagdoll: no runtime mesh (" .. tostring(result) .. "): land stays a single body")
		return nil
	end
	return result :: MeshPart
end

local function clear()
	if model then
		model:Destroy()
		model = nil
	end
	table.clear(bodies)
	table.clear(order)
	table.clear(chain)
	ready = false
	totalMass = 0
	posedBody = nil
end

-- The weight beyond each joint times its lever there, and the whole ragdoll's mass.
local function weigh()
	totalMass = 0
	local centre: { [Body]: Vector3 } = {}
	local mass: { [Body]: number } = {}
	for _, body in order do
		local m, sum = 0, Vector3.zero
		for i, part in body.parts do
			m += part.Mass
			sum += body.centres[i] * scale * part.Mass
		end
		mass[body], centre[body] = m, if m > 0 then sum / m else body.joint * scale
		totalMass += m
	end
	-- each body's place along the shark, by its middle, for the hop's kick
	local rig = SharkRigs[species :: string]
	local snout = rig.bones.Head.tail[3] * scale
	table.clear(kickParts)
	for i, body in order do
		local place = math.clamp((snout - centre[body].Z) / math.max(built * scale, 1e-3), 0, 1)
		body.place = place
		body.kind = if body.name == "Chest"
			then "chest"
			elseif body.name == "Head" or body.name == "Tail" then "end"
			elseif body.chainIndex == 0 then "fin"
			else "spine"
		kickParts[i] = { place = place, mass = mass[body], kind = body.kind }
	end
	for _, body in order do
		local joint = body.joint * scale
		local reach = 0
		for _, other in order do
			-- everything at or beyond this joint: the body and what hangs off it, down the chain
			local b: Body? = other
			while b and b ~= body do
				b = b.parent
			end
			if b == body then
				reach += mass[other] * (centre[other] - joint).Magnitude
			end
		end
		body.reach = math.max(reach, 1e-3)
	end
end

local function setMuscles(gravity: number)
	for _, body in order do
		local socket, muscle = body.socket, body.muscle
		if socket then
			socket.MaxFrictionTorque = C.JOINT_FRICTION * body.reach * gravity
		end
		if muscle then
			local strength = if body.chainIndex > 0 then C.MUSCLE else C.FIN_STRENGTH
			muscle.MaxTorque = strength * body.reach * gravity
		end
	end
end

-- Builds `name`'s ragdoll for a shark `length` studs long, a piece a frame, parked out of the world; a build already
-- running stops. Nothing if it's that species' already (it's resized instead: SharkRagdoll.resize).
function SharkRagdoll.prepare(name: string, length: number)
	if species == name and (ready or pending) then
		SharkRagdoll.resize(length)
		return
	end
	SharkRagdoll.leave()
	building += 1
	local this = building
	clear()
	species = name
	local hulls = SharkHull.of(name)
	local rig = SharkRigs[name]
	if not hulls or not rig then
		species = nil
		return
	end
	built = hulls.built
	scale = length / built
	pending = true
	task.spawn(function()
		local k = scale
		-- the bodies, front to back, then the fins
		local function makeBody(bodyName: string): Body?
			local bone = rig.bones[bodyName]
			if not bone then
				return nil
			end
			local body: Body = {
				name = bodyName,
				parts = {},
				centres = {},
				joint = vec(bone.head),
				parent = nil,
				ahead = bone.tail[3] > bone.head[3],
				chainIndex = 0,
				socket = nil,
				sockets = {},
				goal = nil,
				goalRest = CFrame.identity,
				pulls = {},
				muscle = nil,
				reach = 1,
				friction = 0,
				place = 0,
				kind = "spine",
			}
			bodies[bodyName] = body
			return body
		end
		for _, bodyName in SharkHull.BODIES do
			makeBody(bodyName)
		end
		for j, pair in SharkHull.JOINTS do
			local body, parent = bodies[pair[1]], bodies[pair[2]]
			if body and parent then
				body.parent, body.chainIndex = parent, j
			end
		end
		for _, pair in SharkHull.FIN_JOINTS do
			local body, parent = bodies[pair[1]], bodies[pair[2]]
			if body and parent then
				body.parent = parent
			end
		end
		for _, bodyName in { "Chest", "Head", "Spine1", "Spine2", "Spine3", "Spine4", "Tail", "PectoralL", "PectoralR" } do
			local body = bodies[bodyName]
			if body then
				table.insert(order, body)
				if body.chainIndex > 0 then
					chain[body.chainIndex] = body
				end
			end
		end
		local function done()
			if building == this then
				pending = false
			end
		end
		-- the pieces, one every BUILD_GAP seconds
		for _, piece in hulls.pieces do
			if building ~= this then
				return done()
			end
			local body = bodies[piece.body]
			if body then
				local part = piecePart(piece.points, body.joint, k)
				if building ~= this then
					if part then
						part:Destroy()
					end
					return done()
				end
				if not part then
					clear()
					return done()
				end
				part.Name = piece.name
				part.Transparency = 1
				part.CastShadow = false
				part.CanQuery = false
				part.CanTouch = false
				part.CanCollide = true
				part.Anchored = false
				part.CollisionGroup = "Sharks" -- the world, not other sharks nor the shark's own pieces
				local fin = string.sub(piece.body, 1, 8) == "Pectoral"
				part.CustomPhysicalProperties =
					PhysicalProperties.new(C.DENSITY, if fin then C.FIN_GRIP else C.GRIP, 0, 100, 100)
				part.Parent = folder()
				local sum = Vector3.zero
				for _, p in piece.points do
					sum += p
				end
				table.insert(body.parts, part)
				table.insert(body.centres, sum / #piece.points)
				task.wait(C.BUILD_GAP)
			end
		end
		if building ~= this then
			return done()
		end
		-- every body needs its own piece
		for _, body in order do
			if #body.parts == 0 or body.parts[1].Name ~= body.name then
				warn("SharkRagdoll: " .. name .. " has no " .. body.name .. " piece: land stays a single body")
				clear()
				return done()
			end
		end
		-- welds within each body (its parts share the joint's frame), sockets and muscles between bodies
		for _, body in order do
			local own = body.parts[1]
			for i = 2, #body.parts do
				local weld = Instance.new("WeldConstraint")
				weld.Part0, weld.Part1 = own, body.parts[i]
				weld.Parent = own
			end
			local parent = body.parent
			if parent then
				local at = (body.joint - parent.joint) * k
				local bone = rig.bones[body.name]
				local along = (vec(bone.tail) - vec(bone.head)).Unit
				local up = Vector3.yAxis - along * along:Dot(Vector3.yAxis)
				up = if up.Magnitude > 1e-3 then up.Unit else Vector3.zAxis
				local axes = CFrame.fromMatrix(Vector3.zero, along, up)
				local s0 = attachment(parent.parts[1], body.name .. "Socket", axes + at)
				local s1 = attachment(own, "Socket", axes)
				local socket = Instance.new("BallSocketConstraint")
				socket.Name = body.name .. "Joint"
				socket.Attachment0, socket.Attachment1 = s0, s1
				socket.LimitsEnabled = true
				socket.TwistLimitsEnabled = true
				local fin = body.chainIndex == 0
				socket.UpperAngle = if fin
					then C.FIN_CONE_DEG
					elseif body.chainIndex == 1 then C.NECK_CONE_DEG
					else C.SPINE_CONE_DEG
				local twist = if fin then C.FIN_TWIST_DEG else C.SPINE_TWIST_DEG
				socket.TwistLowerAngle, socket.TwistUpperAngle = -twist, twist
				socket.Restitution = 0
				socket.Parent = own
				local g0 = attachment(parent.parts[1], body.name .. "Goal", CFrame.new(at))
				local g1 = attachment(own, "Pull", CFrame.identity)
				local muscle = Instance.new("AlignOrientation")
				muscle.Name = body.name .. "Muscle"
				muscle.Mode = Enum.OrientationAlignmentMode.TwoAttachment
				muscle.Attachment0, muscle.Attachment1 = g1, g0
				muscle.ReactionTorqueEnabled = true
				muscle.RigidityEnabled = false
				muscle.Responsiveness = if fin then C.FIN_RESPONSE else C.MUSCLE_RESPONSE
				muscle.Parent = own
				body.socket, body.sockets = socket, { s0, s1 }
				body.goal, body.goalRest, body.pulls, body.muscle = g0, CFrame.new(at), { g0, g1 }, muscle
			end
		end
		weigh()
		setMuscles(workspace.Gravity)
		ready = true
		done()
		if studio then
			local player = Players.LocalPlayer
			if player then
				player:SetAttribute("DebugRagdoll", "ready " .. #folder():GetChildren() .. " pieces")
			end
		end
	end)
end

-- The ragdoll is built and can carry the shark on land.
function SharkRagdoll.ready(): boolean
	return ready
end

-- It's carrying the shark: on land.
function SharkRagdoll.active(): boolean
	return active
end

-- The ragdoll's whole mass, for the hold upright.
function SharkRagdoll.mass(): number
	return totalMass
end

-- Its parts, for tests.
function SharkRagdoll.parts(): { BasePart }
	local out = {}
	for _, body in order do
		for _, part in body.parts do
			table.insert(out, part)
		end
	end
	return out
end

-- Resizes the ragdoll for a shark `length` studs long, about each joint: its parts by Size, its joints' attachments
-- by where they sit. (Each part's mesh keeps its origin at the joint, so Size scales it about the joint.)
function SharkRagdoll.resize(length: number)
	if not ready or built <= 0 then
		return
	end
	local goal = length / built
	if math.abs(goal / scale - 1) < 1e-3 then
		return
	end
	local ratio = goal / scale
	scale = goal
	for _, body in order do
		for _, part in body.parts do
			part.Size *= ratio
		end
		for _, a in body.sockets do
			a.Position *= ratio
		end
		for _, a in body.pulls do
			a.Position *= ratio
		end
		body.goalRest = CFrame.new(body.goalRest.Position * ratio)
	end
	weigh()
	setMuscles(workspace.Gravity)
end

-- The rig's frame in the world for a shark whose Root is at rootCF: the rig's axes on the Root's (+Z its nose, +Y its
-- back, +X its left), its snout SNOUT_AHEAD of its length ahead of the Root's middle, as the look draws it.
local function rigFrame(rootCF: CFrame, length: number): CFrame
	local rig = SharkRigs[species :: string]
	local forward, up = rootCF.LookVector, rootCF.UpVector
	local rot = CFrame.fromMatrix(Vector3.zero, up:Cross(forward), up, forward)
	local snout = vec(rig.bones.Head.tail) * scale
	return rot + (rootCF.Position + forward * (C.SNOUT_AHEAD * length) - rot:VectorToWorldSpace(snout))
end

-- Puts the ragdoll under the shark at its Root, straight and moving as the Root is, and carries the Root on its Chest.
function SharkRagdoll.enter(root: BasePart, length: number)
	if not ready or active then
		return
	end
	SharkRagdoll.resize(length)
	local frame = rigFrame(root.CFrame, length)
	local v, w = root.AssemblyLinearVelocity, root.AssemblyAngularVelocity
	local centre = root.Position
	for _, body in order do
		local at = frame * CFrame.new(body.joint * scale)
		for _, part in body.parts do
			part.CFrame = at
		end
	end
	for _, body in order do
		local goal = body.goal
		if goal then
			goal.CFrame = body.goalRest
		end
	end
	local m = folder()
	m.Parent = workspace
	for _, body in order do
		local part = body.parts[1]
		part.AssemblyLinearVelocity = v + w:Cross(part.Position - centre)
		part.AssemblyAngularVelocity = w
	end
	-- the Root rides on the Chest, colliding with nothing and weighing next to nothing, as the root of that assembly
	rootProperties = root.CustomPhysicalProperties
	rootPriority = root.RootPriority
	root.CanCollide = false
	root.CustomPhysicalProperties = PhysicalProperties.new(0.01, 0, 0, 1, 1)
	root.RootPriority = 127
	local weld = Instance.new("WeldConstraint")
	weld.Name = "SharkRagdollCarry"
	weld.Part0, weld.Part1 = root, bodies.Chest.parts[1]
	weld.Parent = root
	rootWeld, carried = weld, root
	active = true
	blendLeft = 0
	if studio then
		local player = Players.LocalPlayer
		if player then
			player:SetAttribute("DebugRagdoll", "on")
		end
	end
end

-- Takes the ragdoll away (back in the water, off into the air, moved by the server): the Root goes on alone, as it is.
function SharkRagdoll.leave()
	if not active then
		return
	end
	active = false
	if rootWeld then
		rootWeld:Destroy()
		rootWeld = nil
	end
	local root = carried
	carried = nil
	if root then
		root.RootPriority = rootPriority
		root.CustomPhysicalProperties = rootProperties or PhysicalProperties.new(1, 0, 0, 100, 100)
		root.CanCollide = true
	end
	if model then
		model.Parent = nil
	end
	blendLeft = C.BLEND_TIME
	if studio then
		local player = Players.LocalPlayer
		if player then
			player:SetAttribute("DebugRagdoll", "off")
		end
	end
end

-- One physics step on land: a hop or jump the swim step just made (`kick`: its way along the ground in X and Z, how
-- fast it rises in Y; a jump if `jumped`) throws the ragdoll (LandFlop.kick): every body gets the way along the
-- ground and the whole body rises that fast, less what it's already rising (its middle's: every body's mass by its
-- velocity, so a body already flung up isn't thrown further), its middle more than its ends; the chest twists, and the
-- head, tail and fins each spin by chance.
function SharkRagdoll.drive(kick: Vector3, jumped: boolean)
	if not active then
		return
	end
	if kick ~= Vector3.zero then
		hopAt = os.clock()
		-- For reviewing, in Studio: Workspace's DevFlopSeed (a number) makes every hop throw the same way, so frozen
		-- moments from separate hops make one sequence; the player's DebugHops counts the hops.
		if studio then
			local seed = workspace:GetAttribute("DevFlopSeed")
			if type(seed) == "number" then
				local again = LandFlop.new(seed)
				flop.state, flop.hops = again.state, again.hops
			end
			local player = Players.LocalPlayer
			if player then
				player:SetAttribute("DebugHops", (tonumber(player:GetAttribute("DebugHops")) or 0) + 1)
			end
		end
		local momentum, mass = Vector3.zero, 0
		for _, body in order do
			local part = body.parts[1]
			local m = part.AssemblyMass
			momentum += part.AssemblyLinearVelocity * m
			mass += m
		end
		local rising = if mass > 0 then momentum.Y / mass else 0
		local chest = bodies.Chest.parts[1].CFrame
		local forward = chest:VectorToWorldSpace(Vector3.zAxis)
		LandFlop.kick(
			flop,
			kickParts,
			Vector3.new(kick.X, 0, kick.Z),
			kick.Y,
			rising,
			forward,
			chest.UpVector,
			jumped,
			kickVelocity,
			kickSpin
		)
		for i, body in order do
			local part = body.parts[1]
			part.AssemblyLinearVelocity += kickVelocity[i]
			part.AssemblyAngularVelocity += kickSpin[i]
		end
	end
	-- For reviewing the flop (the animation-review skill), in Studio: Workspace's DevFreezeHop (seconds after a hop)
	-- holds every drawn shark still (DevFreezeLooks) as this shark's last hop gets that old.
	if studio then
		local at = workspace:GetAttribute("DevFreezeHop")
		if type(at) == "number" and os.clock() - hopAt >= at and os.clock() - hopAt < at + 1 then
			workspace:SetAttribute("DevFreezeHop", nil)
			workspace:SetAttribute("DevFreezeLooks", true)
		end
	end
end

-- Where the drawn shark's snout is and which way its head faces and its back is up, from the ragdoll's Head: for
-- placing the drawn mesh while the ragdoll carries it.
function SharkRagdoll.lead(): (Vector3, Vector3, Vector3)
	local rig = SharkRigs[species :: string]
	local head = bodies.Head
	local cf = head.parts[1].CFrame
	local snout = cf * ((vec(rig.bones.Head.tail) - head.joint) * scale)
	local restForward = (vec(rig.bones.Head.tail) - vec(rig.bones.Chest.head)).Unit
	local forward = cf:VectorToWorldSpace(restForward)
	local up = cf.UpVector - forward * forward:Dot(cf.UpVector)
	return snout, forward, if up.Magnitude > 1e-3 then up.Unit else cf.UpVector
end

-- Each of the drawn body's driven bones, by index, to the ragdoll's body that carries it.
local function mapBones(body: any)
	table.clear(boneBodies)
	local rig = SharkRigs[species :: string]
	for i, name in body.names do
		local bone: string? = name
		local found: Body? = nil
		while bone and not found do
			found = bodies[bone]
			if not found then
				local b = rig.bones[bone]
				bone = if b then b.parent else nil
			end
		end
		boneBodies[i] = found or bodies.Chest
	end
	posedBody = body
end

-- Poses the drawn shark's swimming body (SharkLooks: after it swam this frame) as the ragdoll lies: each driven bone
-- turned as the body that carries it, the jaw keeping the turn its own moves gave it (a bite), Root's head from the
-- Chest's joint, and every bone placed from there.
function SharkRagdoll.pose(body: any)
	if not active then
		return
	end
	if posedBody ~= body then
		mapBones(body)
	end
	local Q = body.outQ
	local hi, ji = body.headIndex, body.jawIndex
	local rx, ry, rz, rw = 0, 0, 0, 1
	if ji > 0 then
		-- the jaw's turn from the head: head⁻¹ · jaw
		local oh, oj = 4 * (hi - 1), 4 * (ji - 1)
		rx, ry, rz, rw = mul(-Q[oh + 1], -Q[oh + 2], -Q[oh + 3], Q[oh + 4], Q[oj + 1], Q[oj + 2], Q[oj + 3], Q[oj + 4])
	end
	for i, carrier in boneBodies do
		local o = 4 * (i - 1)
		Q[o + 1], Q[o + 2], Q[o + 3], Q[o + 4] = quat(carrier.parts[1].CFrame)
	end
	if ji > 0 then
		local oh, oj = 4 * (hi - 1), 4 * (ji - 1)
		Q[oj + 1], Q[oj + 2], Q[oj + 3], Q[oj + 4] = mul(Q[oh + 1], Q[oh + 2], Q[oh + 3], Q[oh + 4], rx, ry, rz, rw)
	end
	local chest = bodies.Chest.parts[1]
	local cx, cy, cz, cw = Q[1], Q[2], Q[3], Q[4]
	body.headPos[1] = chest.Position - (SwimBody.rotate(cx, cy, cz, cw, body.rootOffset) :: any)
	SwimBody.placeAll(body)
	-- kept for the blend back to swimming
	for k = 1, #Q do
		lastQ[k] = Q[k]
	end
	lastRoot = body.headPos[1]
end

-- After leaving land, while it lasts: the drawn body (just swum and posed by its swimming body) eased from the last
-- pose the ragdoll gave it, over BLEND_TIME. Returns whether it changed the pose.
function SharkRagdoll.blend(body: any, dt: number): boolean
	if blendLeft <= 0 or active or posedBody ~= body or #lastQ ~= #body.outQ then
		blendLeft = 0
		return false
	end
	blendLeft = math.max(blendLeft - dt, 0)
	local w = blendLeft / C.BLEND_TIME -- the ragdoll's share
	w = w * w * (3 - 2 * w)
	local Q = body.outQ
	for i = 1, #Q // 4 do
		local o = 4 * (i - 1)
		local ax, ay, az, aw = Q[o + 1], Q[o + 2], Q[o + 3], Q[o + 4]
		local bx, by, bz, bw = lastQ[o + 1], lastQ[o + 2], lastQ[o + 3], lastQ[o + 4]
		if ax * bx + ay * by + az * bz + aw * bw < 0 then
			bx, by, bz, bw = -bx, -by, -bz, -bw
		end
		local x, y, z, s = ax + (bx - ax) * w, ay + (by - ay) * w, az + (bz - az) * w, aw + (bw - aw) * w
		local n = math.sqrt(x * x + y * y + z * z + s * s)
		Q[o + 1], Q[o + 2], Q[o + 3], Q[o + 4] = x / n, y / n, z / n, s / n
	end
	body.headPos[1] = body.headPos[1]:Lerp(lastRoot, w)
	SwimBody.placeAll(body)
	return true
end

-- Drops the ragdoll altogether (the shark is gone).
function SharkRagdoll.reset()
	SharkRagdoll.leave()
	building += 1
	clear()
	species = nil
	blendLeft = 0
end

return SharkRagdoll
