--!strict
--!native
-- Spec: wiki/systems/water.md (Thrown water)
-- Water thrown out of a splash as blobs that fly: a pool of small stretched spheres, each on a ballistic arc
-- stepped in Luau (no physics), all moved with one BulkMoveTo a frame, and gone where it falls back through the
-- drawn surface. They add to the splash's particles rather than replace them: up close they read as solid water,
-- lit and shaded like the world, where particles are flat cards. Anchored, no collisions, opaque so the engine can
-- batch them; a splash takes the next ones round the pool, so the oldest go first. Nothing is allocated per frame.
-- BulkMoveTo needs its parts and CFrames lists the same length, so both are filled and trimmed together.
-- And the splash's mass, since 2026-11-24: a crown, a bulge and a jet, solid too (see A splash's mass, below).

local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local WaterConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("WaterConfig"))
local OceanTiles = require(script.Parent.OceanTiles)
local Surface = require(script.Parent.Surface)

local POOL = WaterConfig.DROPLET_POOL
local COUNT = WaterConfig.DROPLET_COUNT
local GRAVITY = WaterConfig.DROPLET_GRAVITY
local UP_MIN, UP_MAX = WaterConfig.DROPLET_UP[1], WaterConfig.DROPLET_UP[2]
local SIZE_MIN, SIZE_MAX = WaterConfig.DROPLET_SIZE[1], WaterConfig.DROPLET_SIZE[2]
local STRETCH = WaterConfig.DROPLET_STRETCH
local LIFE = WaterConfig.DROPLET_LIFE
local NEAR2 = WaterConfig.DROPLET_NEAR ^ 2
-- Below this height a falling droplet checks the drawn surface under it; above, it can't have reached it.
local CHECK_BELOW = WaterConfig.SEA_LEVEL_Y + WaterConfig.SURFACE_MAX_OFFSET + WaterConfig.ROGUE_AMPLITUDE + 2
local AWAY = CFrame.new(0, -400, 0)

local parts: { BasePart } = {}
local alive: { boolean } = table.create(POOL, false)
local px: { number } = table.create(POOL, 0)
local py: { number } = table.create(POOL, 0)
local pz: { number } = table.create(POOL, 0)
local vx: { number } = table.create(POOL, 0)
local vy: { number } = table.create(POOL, 0)
local vz: { number } = table.create(POOL, 0)
local born: { number } = table.create(POOL, 0)
-- The droplets in flight this frame and where they go, both `listed` long.
local moving: { BasePart } = table.create(POOL)
local cframes: { CFrame } = table.create(POOL)
local listed = 0
local aliveCount = 0
local nextSlot = 1
local random = Random.new()

local Droplets = {}

-- (A splash's mass, below, fills this in.)
local stepShapes: (now: number) -> ()

function Droplets.init()
	local folder = Instance.new("Folder")
	folder.Name = "WaterDroplets"
	folder.Parent = Workspace
	for i = 1, POOL do
		local part = Instance.new("Part")
		part.Name = "Droplet"
		part.Anchored = true
		part.CanCollide = false
		part.CanTouch = false
		part.CanQuery = false
		part.CastShadow = false
		part.Material = Enum.Material.SmoothPlastic
		part.Color = WaterConfig.DROPLET_COLOUR
		part.Size = Vector3.one
		part.CFrame = AWAY
		part.LocalTransparencyModifier = 1
		local mesh = Instance.new("SpecialMesh")
		mesh.MeshType = Enum.MeshType.Sphere
		mesh.Parent = part
		part.Parent = folder
		parts[i] = part
	end
end

local function free(i: number)
	alive[i] = false
	aliveCount -= 1
	parts[i].LocalTransparencyModifier = 1
end

-- Throw a splash's water from the surface at (x, y, z): `strength` 0–1 as the splash's, `scale` its size ratio,
-- `share` its probe's share of the whole splash, and `spread` from 0 (a clean dive's narrow crown, within 15° of
-- upright) to 1 (a belly flop's wall, out to 60°). Speeds grow with √scale and sizes with scale^0.8, as the
-- splash's droplet particles do, so a big shark's water flies as high for its size.
function Droplets.throw(x: number, y: number, z: number, strength: number, scale: number, share: number, spread: number)
	if #parts == 0 then
		return
	end
	-- Drops are what give a splash's size away: they stay nearly as small on a big shark, which throws more of
	-- them (until 2026-11-24 they grew with scale ^ 0.8, and a big shark's were balls the size of a small fish).
	local more = math.clamp(scale ^ 0.7, 0.6, 4)
	local count = math.max(1, math.round(COUNT * strength * share * more))
	local pace = math.sqrt(scale) * (0.5 + 0.5 * strength)
	local size = scale ^ 0.3
	local widest = math.rad(15 + 45 * spread)
	local now = os.clock()
	for _ = 1, count do
		local i = nextSlot
		nextSlot = nextSlot % POOL + 1
		if not alive[i] then
			alive[i] = true
			aliveCount += 1
			parts[i].LocalTransparencyModifier = 0
		end
		local around = random:NextNumber(0, 2 * math.pi)
		local tilt = widest * math.sqrt(random:NextNumber())
		local speed = random:NextNumber(UP_MIN, UP_MAX) * pace
		local out = math.sin(tilt) * speed
		vx[i] = math.cos(around) * out
		vy[i] = math.cos(tilt) * speed
		vz[i] = math.sin(around) * out
		local start = random:NextNumber(0, 0.6) * math.sqrt(scale)
		px[i] = x + math.cos(around) * start
		py[i] = y + 0.2
		pz[i] = z + math.sin(around) * start
		born[i] = now
		local d = random:NextNumber(SIZE_MIN, SIZE_MAX) * size
		parts[i].Size = Vector3.new(d, d, d * STRETCH)
	end
end

-- Step every droplet in flight; each one that has fallen back through the drawn surface, or outlived DROPLET_LIFE,
-- goes back to the pool.
function Droplets.update(dt: number, now: number)
	stepShapes(now)
	if aliveCount == 0 then
		return
	end
	local clock = os.clock()
	local camera = Workspace.CurrentCamera
	local eye = if camera then camera.CFrame.Position else Vector3.new(0, 1e6, 0)
	local eyeX, eyeY, eyeZ = eye.X, eye.Y, eye.Z
	local k = 0
	for i = 1, POOL do
		if alive[i] then
			vy[i] -= GRAVITY * dt
			px[i] += vx[i] * dt
			py[i] += vy[i] * dt
			pz[i] += vz[i] * dt
			local y = py[i]
			local ex, ey, ez = px[i] - eyeX, y - eyeY, pz[i] - eyeZ
			if
				clock - born[i] > LIFE
				or ex * ex + ey * ey + ez * ez < NEAR2
				or (vy[i] < 0 and y < CHECK_BELOW and y < Surface.drawnHeight(px[i], pz[i], now))
			then
				free(i)
			else
				k += 1
				moving[k] = parts[i]
				cframes[k] = CFrame.lookAlong(Vector3.new(px[i], y, pz[i]), Vector3.new(vx[i], vy[i], vz[i]))
			end
		end
	end
	for j = listed, k + 1, -1 do
		moving[j] = nil
		cframes[j] = nil
	end
	listed = k
	if k > 0 then
		Workspace:BulkMoveTo(moving, cframes, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

-- How many droplets are in flight.
function Droplets.active(): number
	return aliveCount
end

-- A splash's mass -----------------------------------------------------------------------------------------------
-- Solid shapes for what a splash throws up (WaterConfig SHAPE_*): a crown, a bulge and a jet. Opaque parts, lit and
-- shaded like the world, so they hide what's behind them and the water hides what of them is under it, along the
-- waves' own line; a camera looking down sees a ring of water standing round a hole, where the card of spray they
-- stand in for was a flat fan with a straight base. Each is one mesh made here by code, turned round an upright
-- axis (nothing is uploaded), its parts scaled and moved each frame by how old the splash is, and let go once it
-- has sunk. The pool is made when the first splash asks, which takes a few frames (a shape's part is found when
-- there is one), and destroyed once none has asked for SHAPE_IDLE seconds.

local CROWN, DOME, COLUMN = 1, 2, 3
local SHAPE_POOLS = { WaterConfig.SHAPE_CROWNS, WaterConfig.SHAPE_DOMES, WaterConfig.SHAPE_COLUMNS }
local SHAPE_MOST = SHAPE_POOLS[1] + SHAPE_POOLS[2] + SHAPE_POOLS[3]
local SHAPE_IDLE = WaterConfig.SHAPE_IDLE
-- A crown's rim stands this far over its base in its own mesh, and its base this far under the water; how far a
-- mesh's middle is over its base, as a share of its height, is what places a part whose mesh starts under the water.
local CROWN_UNDER = 0.18
local COLUMN_UNDER = 0.1

type Shape = {
	kind: number,
	part: BasePart?,
	x: number,
	z: number,
	born: number,
	life: number,
	radius: number,
	height: number,
	yaw: number,
}

local shapes: { Shape } = {}
local shapeFree: { { BasePart } } = { {}, {}, {} }
local shapeMeshes: { EditableMesh } = {}
local shapeParts: { BasePart } = {}
local shapeFolder: Folder? = nil
-- "none", "making" (the pool is being made, in a thread of its own: the creates yield), "ready" or "failed".
local shapeState = "none"
local shapeUsed = 0
-- In Studio, Workspace's DevSplashAge, while set, is the age every shape is drawn at, for its pictures.
local STUDIO = RunService:IsStudio()
local shapeMoving: { BasePart } = table.create(SHAPE_MOST)
local shapeFrames: { CFrame } = table.create(SHAPE_MOST)
local shapeListed = 0

-- A mesh turned round the upright axis: `rings` are { radius, height, tone } from the bottom up, each of `segments`
-- points, joined ring to ring; a ring's tone, 0 to 1, is its colour between SHAPE_LOW_COLOUR, the water's own, and
-- SHAPE_COLOUR, so a shape is the sea's colour where it leaves the water and white where it's thrown highest. `rim`,
-- if given, is { first ring, last ring } and `fingers` how high each point round those rings stands, as a share
-- of the ring's height (and how far out, a quarter as much): uneven, as a real crown's rim is, which breaks into
-- fingers of no two sizes. `cap` closes the top ring to a point over it.
-- Returns a fixed-size mesh, which costs a client's mesh budget only what it holds; the blank one it is made from
-- is charged 10 MiB whatever it holds, so it goes at once.
local function turned(
	rings: { { number } },
	segments: number,
	rim: { number }?,
	fingers: { number }?,
	cap: boolean
): EditableMesh
	local blank = AssetService:CreateEditableMesh()
	if blank == nil then
		error("no room left for an EditableMesh")
	end
	local made, result = pcall(function(): EditableMesh
		local low: Color3, high: Color3 = WaterConfig.SHAPE_LOW_COLOUR, WaterConfig.SHAPE_COLOUR
		local ids: { { number } } = {}
		local tints: { number } = {}
		for index, ring in rings do
			ids[index] = {}
			tints[index] = blank:AddColor(low:Lerp(high, ring[3]), 1)
			for k = 0, segments - 1 do
				local radius, height = ring[1], ring[2]
				if rim and fingers and index >= rim[1] and index <= rim[2] then
					local share = fingers[k % #fingers + 1]
					radius *= 0.75 + 0.25 * share
					height *= share
				end
				local angle = k / segments * 2 * math.pi
				ids[index][k + 1] =
					blank:AddVertex(Vector3.new(math.cos(angle) * radius, height, math.sin(angle) * radius))
			end
		end
		for index = 1, #rings - 1 do
			local low0, high0 = ids[index], ids[index + 1]
			local a, b = tints[index], tints[index + 1]
			for k = 1, segments do
				local next = k % segments + 1
				blank:SetFaceColors(blank:AddTriangle(low0[k], high0[k], high0[next]), { a, b, b })
				blank:SetFaceColors(blank:AddTriangle(low0[k], high0[next], low0[next]), { a, b, a })
			end
		end
		if cap then
			local top = ids[#rings]
			local last = rings[#rings]
			local tip = blank:AddVertex(Vector3.new(0, last[2] + last[1] * 0.6, 0))
			local white = blank:AddColor(high, 1)
			local under = tints[#rings]
			for k = 1, segments do
				blank:SetFaceColors(blank:AddTriangle(top[k], tip, top[k % segments + 1]), { under, white, under })
			end
		end
		local fixed = AssetService:CreateEditableMeshAsync(Content.fromObject(blank), { FixedSize = true })
		if fixed == nil then
			error("no room left for an EditableMesh")
		end
		return fixed
	end)
	blank:Destroy()
	if not made then
		error(result, 0)
	end
	return result
end

local function dress(part: BasePart, name: string, colour: Color3)
	part.Name = name
	part.Anchored = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.CastShadow = false
	part.Material = Enum.Material.SmoothPlastic
	part.Color = colour
	part.CFrame = AWAY
	part.LocalTransparencyModifier = 1
end

-- Makes the pool: a mesh and its parts for the crown and for the jet, and plain balls for the bulge. Yields.
local function makeShapes()
	local folder = Instance.new("Folder")
	folder.Name = "WaterShapes"
	local fine, problem = pcall(function()
		-- The crown: an open cup with walls of some thickness, wider at its rim, which stands in uneven fingers.
		-- Its base is under the water.
		local crown = turned(
			{
				{ 0.5, -CROWN_UNDER, 0 },
				{ 0.6, 0.1, 0.12 },
				{ 0.76, 0.45, 0.42 },
				{ 0.92, 0.8, 0.8 },
				{ 1, 1, 1 },
				{ 0.9, 0.97, 0.92 },
				{ 0.78, 0.7, 0.55 },
				{ 0.62, 0.35, 0.28 },
				{ 0.46, 0.05, 0.08 },
				{ 0.36, -CROWN_UNDER, 0 },
			},
			16,
			{ 5, 6 },
			{ 1, 0.58, 0.82, 0.5, 0.95, 0.66, 0.74, 0.46, 0.9, 0.6, 1, 0.52, 0.7, 0.86, 0.48, 0.78 },
			false
		)
		shapeMeshes[#shapeMeshes + 1] = crown
		-- The jet: a spindle that thins to a point.
		local column = turned({
			{ 0.5, -COLUMN_UNDER, 0 },
			{ 0.46, 0.2, 0.25 },
			{ 0.34, 0.55, 0.6 },
			{ 0.2, 0.85, 0.9 },
		}, 8, nil, nil, true)
		shapeMeshes[#shapeMeshes + 1] = column
		for kind, mesh in { [CROWN] = crown, [COLUMN] = column } do
			local first = AssetService:CreateMeshPartAsync(Content.fromObject(mesh), {
				CollisionFidelity = Enum.CollisionFidelity.Box,
				RenderFidelity = Enum.RenderFidelity.Precise,
			})
			first.DoubleSided = true
			-- (its vertices carry its colours: the part's own is white, which leaves them as they are)
			dress(first, if kind == CROWN then "SplashCrown" else "SplashJet", Color3.new(1, 1, 1))
			for index = 1, SHAPE_POOLS[kind] do
				local part = if index == 1 then first else first:Clone()
				part.Parent = folder
				shapeParts[#shapeParts + 1] = part
				table.insert(shapeFree[kind], part)
			end
		end
		for _ = 1, SHAPE_POOLS[DOME] do
			local part = Instance.new("Part")
			part.Size = Vector3.one
			dress(part, "SplashBulge", WaterConfig.SHAPE_DOME_COLOUR)
			local mesh = Instance.new("SpecialMesh")
			mesh.MeshType = Enum.MeshType.Sphere
			mesh.Parent = part
			part.Parent = folder
			shapeParts[#shapeParts + 1] = part
			table.insert(shapeFree[DOME], part)
		end
	end)
	if not fine then
		-- A client that can't make meshes has its splashes without them.
		for _, mesh in shapeMeshes do
			mesh:Destroy()
		end
		table.clear(shapeMeshes)
		table.clear(shapeParts)
		for _, free in shapeFree do
			table.clear(free)
		end
		folder:Destroy()
		shapeState = "failed"
		warn("Droplets: no splash shapes: " .. tostring(problem))
		return
	end
	folder.Parent = Workspace
	shapeFolder = folder
	shapeState = "ready"
end

local function freeShapes()
	for _, shape in shapes do
		shape.part = nil
	end
	table.clear(shapes)
	local folder = shapeFolder
	if folder then
		folder:Destroy()
		shapeFolder = nil
	end
	for _, mesh in shapeMeshes do
		mesh:Destroy()
	end
	table.clear(shapeMeshes)
	table.clear(shapeParts)
	for _, free in shapeFree do
		table.clear(free)
	end
	shapeState = "none"
end

local function shape(kind: number, x: number, z: number, radius: number, height: number, life: number, now: number)
	if shapeState == "failed" or radius <= 0 or height <= 0 or life <= 0 then
		return
	end
	shapeUsed = os.clock()
	if shapeState == "none" then
		shapeState = "making"
		task.spawn(makeShapes)
	end
	if #shapes >= SHAPE_MOST then
		return
	end
	shapes[#shapes + 1] = {
		kind = kind,
		part = nil,
		x = x,
		z = z,
		born = now,
		life = life,
		radius = radius,
		height = height,
		yaw = random:NextNumber(0, 2 * math.pi),
	}
end

-- A crown round a splash at (x, z): `radius` studs across its rim at its widest and `height` studs at its tallest,
-- standing for `life` seconds from `now` (the water's clock, as Droplets.update is given it).
function Droplets.crown(x: number, z: number, radius: number, height: number, life: number, now: number)
	shape(CROWN, x, z, radius, height, life, now)
end

-- The bulge of water a body pushes up as it goes in.
function Droplets.bulge(x: number, z: number, radius: number, height: number, life: number, now: number)
	shape(DOME, x, z, radius, height, life, now)
end

-- The jet a hole throws up as it closes.
function Droplets.jet(x: number, z: number, radius: number, height: number, life: number, now: number)
	shape(COLUMN, x, z, radius, height, life, now)
end

-- How many shapes are standing, and how many parts the pool holds.
function Droplets.shapes(): (number, number)
	return #shapes, #shapeParts
end

-- Every standing shape, as old as it is: p runs from 0 to 1 over its life.
--   The crown rises fast and falls slowly (tallest about a third of the way through), widening all the while, and
--   sinks as it falls, so it ends under the water, never fading.
--   The bulge swells and sinks back in the first two thirds.
--   The jet shoots up and thins.
function stepShapes(now: number)
	if #shapes == 0 then
		if shapeState == "ready" then
			-- (in Studio, Workspace's DevShapeIdle is the wait instead, for its playtest)
			local wait: any = if STUDIO then Workspace:GetAttribute("DevShapeIdle") else nil
			if os.clock() - shapeUsed > (if type(wait) == "number" then wait else SHAPE_IDLE) then
				freeShapes()
			end
		end
		return
	end
	local k = 0
	local hold: any = if STUDIO then Workspace:GetAttribute("DevSplashAge") else nil
	for index = #shapes, 1, -1 do
		local s = shapes[index]
		local p = (now - s.born) / s.life
		if type(hold) == "number" then
			p = math.clamp(hold / s.life, 0, 0.999)
		end
		local held = s.part
		if p >= 1 or p < -0.5 then
			if held then
				held.LocalTransparencyModifier = 1
				k += 1
				shapeMoving[k] = held
				shapeFrames[k] = AWAY
				table.insert(shapeFree[s.kind], held)
			end
			shapes[index] = shapes[#shapes]
			shapes[#shapes] = nil
			continue
		end
		if held == nil then
			held = table.remove(shapeFree[s.kind])
			if held == nil then
				continue
			end
			s.part = held
			held.LocalTransparencyModifier = 0
		end
		local part = held :: BasePart
		if p < 0 then
			p = 0
		end
		-- on the water as it's drawn, a splash's own heave and all: the dent takes its crown down with it
		local surface = Surface.drawnHeight(s.x, s.z, now) + (if Surface.tiles() then OceanTiles.heave(s.x, s.z) else 0)
		local wide: number, tall: number, middle: number
		if s.kind == CROWN then
			local rise = 4 * p ^ 0.62 * (1 - p ^ 0.62)
			tall = math.max(s.height * rise, 0.05)
			wide = s.radius * (0.5 + 0.5 * p ^ 0.5)
			local sink = if p > 0.55 then ((p - 0.55) / 0.45) ^ 2 * 0.5 else 0
			-- the mesh runs from CROWN_UNDER below its base to 1 above it
			middle = surface + tall * ((1 - CROWN_UNDER) / 2 - sink)
			part.Size = Vector3.new(2 * wide, tall * (1 + CROWN_UNDER), 2 * wide)
		elseif s.kind == DOME then
			local q = math.min(p / 0.66, 1)
			tall = math.max(s.height * 4 * q * (1 - q), 0.05)
			wide = s.radius * (0.6 + 0.4 * q ^ 0.5)
			-- a ball flattened, its middle just under the water
			middle = surface - tall * 0.15
			part.Size = Vector3.new(2 * wide, 2 * tall, 2 * wide)
		else
			local rise = math.sin(math.pi * p ^ 0.7)
			tall = math.max(s.height * rise, 0.05)
			wide = s.radius * (1 - 0.55 * p)
			-- the mesh runs from COLUMN_UNDER below its base to its tip, 0.85 + 0.2 * 0.6 above it
			middle = surface + tall * ((0.97 - COLUMN_UNDER) / 2)
			part.Size = Vector3.new(2 * wide, tall * (0.97 + COLUMN_UNDER), 2 * wide)
		end
		k += 1
		shapeMoving[k] = part
		shapeFrames[k] = CFrame.new(s.x, middle, s.z) * CFrame.Angles(0, s.yaw, 0)
	end
	for j = shapeListed, k + 1, -1 do
		shapeMoving[j] = nil
		shapeFrames[j] = nil
	end
	shapeListed = k
	if k > 0 then
		Workspace:BulkMoveTo(shapeMoving, shapeFrames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

return Droplets
