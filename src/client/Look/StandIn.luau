--!strict
-- Spec: wiki/systems/animation.md ("Swimming body", In the game)
-- A stand-in shark built of parts from a rig's bone layout (SharkRigs): a body piece on each spine bone, a plate on
-- each fin bone, a jaw and eyes, each posed every frame from the swimming body's output. It's what the game draws
-- until the stud-model sharks are imported as skinned meshes, so the swimming body can be seen and tuned in the game
-- now. Client only: the parts are anchored, touch nothing, cast no shadow and aren't replicated.

local StandIn = {}
StandIn.__index = StandIn

export type Bone = { parent: string?, head: { number }, tail: { number } }

export type StandIn = typeof(setmetatable(
	{} :: {
		model: Model,
		parts: { BasePart },
		boneOf: { number }, -- each part's driven bone, numbered as the swimming body numbers them
		rest: { CFrame }, -- each part relative to its bone's rest head, in the rig's space
		atRest: { CFrame }, -- each part relative to the snout, at rest
		frames: { CFrame }, -- reused for BulkMoveTo
	},
	StandIn
))

-- Colours by species (back, fins); the rest are grey-blue.
local COLOURS: { [string]: { Color3 } } = {
	["lemon-shark"] = { Color3.fromRGB(205, 174, 96), Color3.fromRGB(178, 146, 72) },
	["great-white"] = { Color3.fromRGB(118, 128, 140), Color3.fromRGB(92, 100, 112) },
	["tiger-shark"] = { Color3.fromRGB(150, 138, 104), Color3.fromRGB(118, 106, 80) },
	["megalodon"] = { Color3.fromRGB(84, 92, 104), Color3.fromRGB(62, 68, 78) },
}
local DEFAULT_COLOURS = { Color3.fromRGB(96, 122, 140), Color3.fromRGB(74, 96, 112) }
local EYE = Color3.fromRGB(16, 18, 22)
local SPINE = { "Head", "Chest", "Spine1", "Spine2", "Spine3", "Spine4", "Tail" }
local FIN_CHORD: { [string]: number } = {
	PectoralL = 0.55,
	PectoralR = 0.55,
	PectoralL2 = 0.4,
	PectoralR2 = 0.4,
	Dorsal = 0.75,
	Dorsal2 = 0.6,
	TailUpper = 0.3,
	TailLower = 0.35,
	TailWhip = 0.12,
}

local function v3(a: { number }): Vector3
	return Vector3.new(a[1], a[2], a[3])
end

-- How wide the body is along its length, as a share of its widest: x from the snout (0) to the tail tip (1).
local function girth(x: number): number
	if x < 0.3 then
		return 0.35 + 0.65 * math.sin(x / 0.3 * math.pi / 2)
	end
	return math.max(0.16, 1 - 0.95 * ((x - 0.3) / 0.55) ^ 1.4)
end

local function newPart(model: Model, size: Vector3, colour: Color3, ball: boolean?): BasePart
	local part = Instance.new("Part")
	part.Shape = if ball then Enum.PartType.Ball else Enum.PartType.Block
	part.Size = size
	part.Color = colour
	part.Material = Enum.Material.SmoothPlastic
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Parent = model
	return part
end

local function ellipsoid(part: BasePart)
	local mesh = Instance.new("SpecialMesh")
	mesh.MeshType = Enum.MeshType.Sphere
	mesh.Parent = part
end

-- A stand-in for `species` from its layout (each driven bone's parent, head and tail in the rig's space: +Y up, the
-- snout towards +Z, in studs), drawing on the bones the swimming body drives (index: bone name -> its number there).
-- parent: where the parts go.
function StandIn.new(
	species: string,
	layout: { [string]: Bone },
	index: { [string]: number },
	parent: Instance
): StandIn
	local self = setmetatable({}, StandIn) :: any
	local model = Instance.new("Model")
	model.Name = "StandIn_" .. species
	self.model, self.parts, self.boneOf, self.rest, self.atRest, self.frames = model, {}, {}, {}, {}, {}
	local colours = COLOURS[species] or DEFAULT_COLOURS
	local snout = v3(layout.Head.tail)
	local tipZ = v3(layout.Tail.tail).Z
	for _, name in { "TailUpper", "TailLower", "TailWhip" } do
		local lobe = layout[name]
		if lobe then
			tipZ = math.min(tipZ, lobe.tail[3])
		end
	end
	local total = snout.Z - tipZ
	local pectoral = layout.PectoralL
	local widest = if pectoral then math.abs(pectoral.head[1]) else 0.08 * total
	local function along(p: Vector3): number
		return math.clamp((snout.Z - p.Z) / total, 0, 1)
	end

	-- One part on bone `name`, at `cf` in the rig's space.
	local function attach(part: BasePart, name: string, cf: CFrame)
		local head = v3(layout[name].head)
		table.insert(self.parts, part)
		table.insert(self.boneOf, index[name])
		table.insert(self.rest, CFrame.new(cf.Position - head) * cf.Rotation)
		table.insert(self.atRest, CFrame.new(cf.Position - snout) * cf.Rotation)
		table.insert(self.frames, cf)
	end

	-- The body: an ellipsoid along each spine bone, overlapping its neighbours.
	for _, name in SPINE do
		local b = layout[name]
		local head, tail = v3(b.head), v3(b.tail)
		local axis = (tail - head).Unit
		local up = (Vector3.yAxis - axis * axis.Y).Unit
		local side = up:Cross(axis)
		local centre = (head + tail) / 2
		local w = 2 * widest * girth(along(centre))
		local part = newPart(model, Vector3.new(w, 1.15 * w, (tail - head).Magnitude * 1.4), colours[1])
		ellipsoid(part)
		attach(part, name, CFrame.fromMatrix(centre, side, up, axis))
	end

	-- The jaw, a flat ellipsoid under the head.
	if layout.Jaw then
		local b = layout.Jaw
		local head, tail = v3(b.head), v3(b.tail)
		local axis = (tail - head).Unit
		local up = (Vector3.yAxis - axis * axis.Y).Unit
		local w = 1.3 * widest * girth(along((head + tail) / 2))
		local part = newPart(model, Vector3.new(w, 0.3 * w, (tail - head).Magnitude * 1.05), colours[1])
		ellipsoid(part)
		attach(part, "Jaw", CFrame.fromMatrix((head + tail) / 2, up:Cross(axis), up, axis))
	end

	-- The fins: a thin plate along each fin bone, its chord running along the body.
	for name, chord in FIN_CHORD do
		local b = layout[name]
		if b and index[name] then
			local head, tail = v3(b.head), v3(b.tail)
			local span = tail - head
			local s = span.Unit
			local c = Vector3.zAxis - s * s.Z
			c = if c.Magnitude > 1e-3 then c.Unit else (Vector3.yAxis - s * s.Y).Unit
			local thick = c:Cross(s)
			local size = Vector3.new(math.max(0.015 * total, 0.03), chord * span.Magnitude, span.Magnitude)
			attach(newPart(model, size, colours[2]), name, CFrame.fromMatrix((head + tail) / 2, thick, c, s))
		end
	end

	-- Eyes, on the head bone.
	do
		local b = layout.Head
		local head, tail = v3(b.head), v3(b.tail)
		local at = head + 0.65 * (tail - head)
		local w = widest * girth(along(at))
		for _, sideSign in { -1, 1 } do
			local eye = newPart(model, Vector3.one * math.max(0.045 * total, 0.08), EYE, true)
			attach(eye, "Head", CFrame.new(at + Vector3.new(sideSign * 0.85 * w, 0.3 * w, 0)))
		end
	end

	model.Parent = parent
	return self
end

-- Pose every part from the swimming body: a part follows its bone's head and its change from rest.
-- outQ: each driven bone's change, x y z w; headPos: each driven bone's head, both in world space.
function StandIn.pose(self: StandIn, outQ: { number }, headPos: { any })
	local frames, rest = self.frames, self.rest
	for i, b in self.boneOf do
		local o, h = 4 * (b - 1), headPos[b]
		frames[i] = CFrame.new(h.X, h.Y, h.Z, outQ[o + 1], outQ[o + 2], outQ[o + 3], outQ[o + 4]) * rest[i]
	end
	workspace:BulkMoveTo(self.parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
end

-- Pose it at rest, rigidly: `lead` puts the rig's snout and axes in the world.
function StandIn.rigid(self: StandIn, lead: CFrame)
	local frames = self.frames
	for i, cf in self.atRest do
		frames[i] = lead * cf
	end
	workspace:BulkMoveTo(self.parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
end

-- The shark grew or shrank by `ratio`: every part's size and its place on its bone follow.
function StandIn.rescale(self: StandIn, ratio: number)
	local rest, atRest = self.rest, self.atRest
	for i, part in self.parts do
		part.Size *= ratio
		rest[i] = rest[i].Rotation + rest[i].Position * ratio
		atRest[i] = atRest[i].Rotation + atRest[i].Position * ratio
	end
end

function StandIn.destroy(self: StandIn)
	self.model:Destroy()
end

return StandIn
