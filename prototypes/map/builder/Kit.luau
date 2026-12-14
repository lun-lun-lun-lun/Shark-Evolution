--!strict
-- Spec: wiki/systems/map.md
-- Part helpers for the map builder. tools/build.py bundles the builder modules and runs them in
-- Studio's edit mode; `need` is the bundle's require.
--
-- The stud style on parts: every part has one flat colour, varied a few percent from its
-- neighbours (plate variation), and a stud-style MaterialVariant (SE_*) carries the stamps:
-- studs, inlets, Weld X marks, seams. The materials multiply the part colour by light grey, so
-- parts using one are drawn brighter to make up for it.

local MapTextures = need("MapTextures")

local Kit = {}

Kit.count = 0
local BRIGHT = 1 / MapTextures.MV_BRIGHTNESS

type Opts = {
	collide: boolean?,
	shadow: boolean?,
	query: boolean?,
	transparency: number?,
	name: string?,
	reflect: number?,
}

local NO_COLLIDE: Opts = { collide = false, shadow = false, query = false }
Kit.DECOR = NO_COLLIDE -- small props: no collision, no shadow, no raycasts
Kit.SOLID_NOSHADOW = { collide = true, shadow = false } :: Opts

-- Colours ---------------------------------------------------------------------------------------

function Kit.rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

function Kit.c(t: { number }): Color3
	return Color3.fromRGB(t[1], t[2], t[3])
end

function Kit.mul(c: Color3, f: number): Color3
	return Color3.new(math.clamp(c.R * f, 0, 1), math.clamp(c.G * f, 0, 1), math.clamp(c.B * f, 0, 1))
end

function Kit.mix(a: Color3, b: Color3, t: number): Color3
	return a:Lerp(b, t)
end

-- Plate variation: each part a few percent lighter or darker than the last.
function Kit.vary(c: Color3, rng: Random, amount: number?): Color3
	return Kit.mul(c, 1 + rng:NextNumber(-1, 1) * (amount or 0.045))
end

function Kit.pick<T>(rng: Random, list: { T }): T
	return list[rng:NextInteger(1, #list)]
end

-- Parts -----------------------------------------------------------------------------------------

local function finish(p: BasePart, colour: Color3, mat: (string | Enum.Material)?, opts: Opts?)
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if typeof(mat) == "string" then
		p.Material = Enum.Material.Plastic
		p.MaterialVariant = "SE_" .. mat
		p.Color = Kit.mul(colour, BRIGHT)
	elseif mat then
		p.Material = mat :: Enum.Material
		p.Color = colour
	else
		p.Material = Enum.Material.SmoothPlastic
		p.Color = colour
	end
	p.CanTouch = false
	if opts then
		p.CanCollide = opts.collide ~= false
		p.CastShadow = opts.shadow ~= false
		p.CanQuery = opts.query ~= false
		if opts.transparency then
			p.Transparency = opts.transparency
		end
		if opts.name then
			p.Name = opts.name
		end
		if opts.reflect then
			p.Reflectance = opts.reflect
		end
	end
	Kit.count += 1
end

-- A block `size` centred on `cf`.
function Kit.block(parent: Instance, size: Vector3, cf: CFrame, colour: Color3, mat: (string | Enum.Material)?, opts: Opts?): Part
	local p = Instance.new("Part")
	p.Size = size
	p.CFrame = cf
	finish(p, colour, mat, opts)
	p.Parent = parent
	return p
end

-- A block standing on `cf` (its bottom face at cf's position).
function Kit.stand(parent: Instance, size: Vector3, cf: CFrame, colour: Color3, mat: (string | Enum.Material)?, opts: Opts?): Part
	return Kit.block(parent, size, cf * CFrame.new(0, size.Y / 2, 0), colour, mat, opts)
end

-- A wedge `size` centred on `cf`; its slope rises towards -Z (Roblox's wedge).
function Kit.wedge(parent: Instance, size: Vector3, cf: CFrame, colour: Color3, mat: (string | Enum.Material)?, opts: Opts?): WedgePart
	local p = Instance.new("WedgePart")
	p.Size = size
	p.CFrame = cf
	finish(p, colour, mat, opts)
	p.Parent = parent
	return p
end

-- A vertical cylinder `height` tall and `diameter` wide, centred on `cf`.
local UPRIGHT = CFrame.Angles(0, 0, math.pi / 2)
function Kit.cyl(parent: Instance, diameter: number, height: number, cf: CFrame, colour: Color3, mat: (string | Enum.Material)?, opts: Opts?): Part
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Cylinder
	p.Size = Vector3.new(height, diameter, diameter)
	p.CFrame = cf * UPRIGHT
	finish(p, colour, mat, opts)
	p.Parent = parent
	return p
end

-- A cylinder lying along cf's X axis.
function Kit.cylX(parent: Instance, diameter: number, length: number, cf: CFrame, colour: Color3, mat: (string | Enum.Material)?, opts: Opts?): Part
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Cylinder
	p.Size = Vector3.new(length, diameter, diameter)
	p.CFrame = cf
	finish(p, colour, mat, opts)
	p.Parent = parent
	return p
end

function Kit.ball(parent: Instance, diameter: number, cf: CFrame, colour: Color3, mat: (string | Enum.Material)?, opts: Opts?): Part
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Ball
	p.Size = Vector3.new(diameter, diameter, diameter)
	p.CFrame = cf
	finish(p, colour, mat, opts)
	p.Parent = parent
	return p
end

-- Something that glows: Neon, no shadow, no collision.
function Kit.glow(parent: Instance, size: Vector3, cf: CFrame, colour: Color3, shape: string?): BasePart
	local p: Part
	p = Instance.new("Part")
	if shape == "Ball" then
		p.Shape = Enum.PartType.Ball
	elseif shape == "Cylinder" then
		p.Shape = Enum.PartType.Cylinder
		cf = cf * UPRIGHT
		size = Vector3.new(size.Y, size.X, size.Z)
	end
	p.Size = size
	p.CFrame = cf
	finish(p, colour, Enum.Material.Neon, NO_COLLIDE)
	p.Parent = parent
	return p
end

-- A beam between two points, for wires and rigging. Thin, dark, no texture.
function Kit.wire(parent: BasePart, a: Vector3, b: Vector3, colour: Color3, width: number?, sag: number?)
	local a0 = Instance.new("Attachment")
	a0.WorldPosition = a
	a0.Parent = parent
	local a1 = Instance.new("Attachment")
	a1.WorldPosition = b
	a1.Parent = parent
	local beam = Instance.new("Beam")
	beam.Attachment0 = a0
	beam.Attachment1 = a1
	beam.Color = ColorSequence.new(colour)
	beam.Width0 = width or 0.25
	beam.Width1 = width or 0.25
	beam.Segments = 8
	beam.FaceCamera = true
	beam.LightInfluence = 1
	beam.Transparency = NumberSequence.new(0)
	if sag then
		-- Bend both ends downward so the wire hangs in a curve.
		beam.CurveSize0 = -sag
		beam.CurveSize1 = sag
		a0.WorldCFrame = CFrame.lookAt(a, b) * CFrame.Angles(0, -math.pi / 2, 0)
		a1.WorldCFrame = CFrame.lookAt(b, a) * CFrame.Angles(0, -math.pi / 2, 0)
	end
	beam.Parent = parent
end

function Kit.decal(part: BasePart, face: Enum.NormalId, texture: string, transparency: number?)
	local d = Instance.new("Decal")
	d.Texture = texture
	d.Face = face
	d.Transparency = transparency or 0
	d.Parent = part
	return d
end

function Kit.model(parent: Instance, name: string): Model
	local m = Instance.new("Model")
	m.Name = name
	m.Parent = parent
	return m
end

function Kit.folder(parent: Instance, name: string): Folder
	local f = parent:FindFirstChild(name)
	if f and f:IsA("Folder") then
		return f
	end
	local nf = Instance.new("Folder")
	nf.Name = name
	nf.Parent = parent
	return nf
end

-- A thin plate with classic studs on it, like a LEGO plate: ivy, leaves, kelp blades.
function Kit.plate(parent: Instance, w: number, d: number, cf: CFrame, colour: Color3, opts: Opts?): Part
	return Kit.block(parent, Vector3.new(w, 0.4, d), cf, colour, "StudsFull", opts or NO_COLLIDE)
end

-- Yaw in degrees about Y.
function Kit.yaw(deg: number): CFrame
	return CFrame.Angles(0, math.rad(deg), 0)
end

-- The CFrame of a prop record {p = {x, y, z}, r = yaw}.
function Kit.at(rec: { [string]: any }): CFrame
	local p = rec.p
	return CFrame.new(p[1], p[2], p[3]) * Kit.yaw(rec.r or 0)
end

-- Yields every so often, so long builds don't freeze Studio.
local sinceYield = 0
function Kit.breathe(every: number?)
	sinceYield += 1
	if sinceYield >= (every or 400) then
		sinceYield = 0
		task.wait()
	end
end

return Kit
