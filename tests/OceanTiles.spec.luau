--!nocheck
-- Specs for the tile sea's drawing (wiki/systems/water.md, FFT tile water and The sea): the map's OceanTiles module
-- itself, run whole under Lune against stand-ins for the engine. The stand-ins keep what a real client would hold
-- (every EditableMesh's vertices as last written, every part's place and whether it's out of sight) and count what
-- the module asks of the engine, so a spec can say what would be on screen in a frame: whether neighbouring tiles
-- meet, whether anything in view is hidden, how many meshes exist. Nothing offline can run the real sea (ree has no
-- EditableMesh, and tools/offline.py plays the saved place's water scripts), so this is the only check of it without
-- Studio; how it looks is still Studio's to show.
--
--   lune run tests/OceanTiles.spec.luau
--
-- With SE_SEA_BEFORE naming an older copy of OceanTiles.luau, it also plays both through the same scenes and prints
-- them side by side (tiles written a frame, engine calls, field points blended, tiles drawn, meshes held and the
-- widest crack between neighbouring tiles), as the numbers on the wiki page were got:
--
--   SE_SEA_BEFORE=.cache/snap/2026-11-21-before/prototypes/water-bakeoff/src/client/Water/OceanTiles.luau \
--     lune run tests/OceanTiles.spec.luau

local fs = require("@lune/fs")
local luau = require("@lune/luau")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Harness = require("./Harness")
local Loader = require("./Loader")

local test, check = Harness.test, Harness.check

local SOURCE = "prototypes/water-bakeoff/src/client/Water/OceanTiles.luau"
local OceanConfig = Loader.require("src/shared/Water/OceanConfig")
-- The wave field asks nothing of the engine, so it loads as it is, compiled as the client compiles it (--!native):
-- under the spec loader's environment its buffer reads cost twenty times as much, and every frame here blends it.
local OceanField = luau.load(
	fs.readFile("src/shared/Water/OceanField.luau"),
	{ debugName = "src/shared/Water/OceanField.luau", codegenEnabled = true }
)()

-- The shipped sea, baked once. Each world reads it through a copy with `now` tables of its own, which is all the
-- tiles write to.
local baked = OceanField.bake(OceanConfig)

local VERTEX, COLOUR, NORMAL, UV, FACE = 1e6, 2e6, 3e6, 4e6, 5e6
-- Two tiles that agree on a vertex still keep it as 32-bit floats from their own middles, up to 1,024 studs away:
-- under this many studs apart is the same place.
local GAP = 2e-3
local POINTS = 81
local FOV = 70
local SCREEN = roblox.Vector2.new(844, 390) -- a phone held sideways
-- Pixels a radian at the middle of that screen.
local PIXELS = 390 / 2 / math.tan(math.rad(FOV) / 2)

-- Luau's own vectors stand in for Vector3: they read .X, .Y and .Z, and cost nothing to make.
local Vector3 = {
	new = vector.create,
	zero = vector.create(0, 0, 0),
	yAxis = vector.create(0, 1, 0),
	xAxis = vector.create(1, 0, 0),
}

local priorities = { First = 0, Input = 100, Camera = 200, Character = 300, Last = 2000 }
local enumKinds = {}
local Enum = setmetatable({}, {
	__index = function(_, kind)
		local items = enumKinds[kind]
		if not items then
			items = setmetatable({}, {
				__index = function(self, item)
					local made = { Name = item, Value = if kind == "RenderPriority" then priorities[item] else 0 }
					rawset(self, item, made)
					return made
				end,
			})
			enumKinds[kind] = items
		end
		return items
	end,
})

-- A tile's rim: the vertices of each of its four sides, as places in its lists (n = j * 9 + i + 1).
local RIM = { left = {}, right = {}, near = {}, far = {} }
for k = 0, 8 do
	RIM.left[k + 1] = k * 9 + 1
	RIM.right[k + 1] = k * 9 + 9
	RIM.near[k + 1] = k + 1
	RIM.far[k + 1] = 72 + k + 1
end

-- A world: one client's engine as far as the tiles use it, and the tiles' module loaded into it.
--   options.source      another copy of OceanTiles.luau to load
--   options.quality     the player's QualityNow, 0 to 3 (none: the module's own default)
--   options.config      fields to lay over OceanConfig
--   options.meshLimit   how many fixed-size meshes the budget holds
--   options.failAfter   the mesh APIs raise an error once this many copies exist
--   options.ripple      the place also has the lace set of ripple frames (OceanRipple01 to 32)
--   options.calm        Swell.calm's stand-in
--   options.writeCost   seconds of script time a batch write is taken to cost, for the tiles' budget
--   options.probe       the game's frame probe is there
--   options.interpreted the module runs in Luau's interpreter, as an iPhone runs it, for timing one copy against another
local function newWorld(options)
	options = options or {}
	local world = {
		clock = 1000,
		time = 100,
		frames = 0,
		meshes = 0,
		blanks = 0,
		mostBlanks = 0,
		copies = 0,
		parts = {},
		writes = { calls = 0, vertex = 0, normal = 0, colour = 0, alpha = 0, uv = 0 },
		vector2s = 0,
		moved = 0,
		renderSteps = {},
		waiting = {},
		warnings = {},
		attributes = { QualityNow = options.quality },
		override = "",
		writeCost = options.writeCost or 0,
	}

	local Mesh = {}
	Mesh.__index = Mesh
	local function newMesh(fixed)
		world.meshes += 1
		if not fixed then
			world.blanks += 1
			world.mostBlanks = math.max(world.mostBlanks, world.blanks)
		end
		return setmetatable({
			FixedSize = fixed,
			positions = {},
			normals = {},
			colours = {},
			alphas = {},
			uvs = {},
			faces = 0,
			alive = true,
			written = 0,
		}, Mesh)
	end
	function Mesh:AddVertex(position)
		table.insert(self.positions, position)
		return VERTEX + #self.positions
	end
	function Mesh:AddColor(colour, alpha)
		table.insert(self.colours, colour)
		table.insert(self.alphas, alpha)
		return COLOUR + #self.colours
	end
	function Mesh:AddNormal(normal)
		table.insert(self.normals, normal)
		return NORMAL + #self.normals
	end
	function Mesh:AddUV(uv)
		table.insert(self.uvs, uv)
		return UV + #self.uvs
	end
	function Mesh:AddTriangle()
		self.faces += 1
		return FACE + self.faces
	end
	function Mesh:SetFaceColors() end
	function Mesh:SetFaceNormals() end
	function Mesh:SetFaceUVs() end
	function Mesh:BatchSetValues(ids, values)
		assert(self.alive, "a write to a destroyed mesh")
		local kind = ids[1] // 1e6
		local list
		if kind == 1 then
			list = self.positions
			world.writes.vertex += 1
		elseif kind == 3 then
			list = self.normals
			world.writes.normal += 1
		elseif kind == 4 then
			list = self.uvs
			world.writes.uv += 1
		elseif type(values[1]) == "number" then
			list = self.alphas
			world.writes.alpha += 1
		else
			list = self.colours
			world.writes.colour += 1
		end
		for index, id in ids do
			list[id % 1e6] = values[index]
		end
		world.writes.calls += 1
		world.clock += world.writeCost
		self.written = world.frames
	end
	function Mesh:Destroy()
		if self.alive then
			self.alive = false
			world.meshes -= 1
			if not self.FixedSize then
				world.blanks -= 1
			end
		end
	end

	local methods = {}
	local meta = {
		__index = function(self, key)
			if key == "Parent" then
				return rawget(self, "_parent")
			end
			return methods[key]
		end,
		__newindex = function(self, key, value)
			if key ~= "Parent" then
				rawset(self, key, value)
				return
			end
			local old = rawget(self, "_parent")
			if old then
				table.remove(old.children, table.find(old.children, self))
			end
			rawset(self, "_parent", value)
			if value then
				table.insert(value.children, self)
			end
		end,
	}
	local function newInstance(class, name)
		return setmetatable({
			ClassName = class,
			Name = name or class,
			children = {},
			attributes = {},
			destroyed = false,
			CFrame = roblox.CFrame.new(),
			LocalTransparencyModifier = 0,
			Transparency = 0,
			MaterialVariant = "",
		}, meta)
	end
	function methods:Destroy()
		if self.destroyed then
			return
		end
		self.destroyed = true
		self.Parent = nil
		for _, child in table.clone(self.children) do
			child:Destroy()
		end
	end
	function methods:FindFirstChild(name)
		for _, child in self.children do
			if child.Name == name then
				return child
			end
		end
		return nil
	end
	methods.WaitForChild = methods.FindFirstChild
	function methods:GetChildren()
		return table.clone(self.children)
	end
	function methods:IsA(class)
		return self.ClassName == class
			or (class == "BasePart" and (self.ClassName == "Part" or self.ClassName == "MeshPart"))
	end
	function methods:Clone()
		local copy = newInstance(self.ClassName, self.Name)
		for key, value in self do
			if key ~= "_parent" and key ~= "children" and key ~= "attributes" then
				rawset(copy, key, value)
			end
		end
		return copy
	end
	function methods:SetAttribute(name, value)
		self.attributes[name] = value
	end
	function methods:GetAttribute(name)
		return self.attributes[name]
	end

	local workspace = newInstance("Workspace")
	function workspace:BulkMoveTo(parts, frames)
		for index, part in parts do
			part.CFrame = frames[index]
			part.movedAt = world.frames
		end
		world.moved += #parts
	end
	world.workspace = workspace

	local materials = newInstance("MaterialService")
	local flipbook = newInstance("Folder", "WaterFlipbook")
	flipbook.Parent = materials
	for index = 1, 32 do
		newInstance("MaterialVariant", ("OceanPlain%02d"):format(index)).Parent = flipbook
		if options.ripple then
			newInstance("MaterialVariant", ("OceanRipple%02d"):format(index)).Parent = flipbook
		end
	end
	function materials:SetBaseMaterialOverride(_, name)
		world.override = name
	end
	world.flipbook = flipbook

	local storage = newInstance("ReplicatedStorage")
	local shared = newInstance("Folder", "Shared")
	shared.Parent = storage
	local water = newInstance("Folder", "Water")
	water.Parent = shared
	newInstance("ModuleScript", "OceanField").Parent = water
	if options.probe then
		local perf = newInstance("Folder", "Perf")
		perf.Parent = shared
		newInstance("ModuleScript", "Probe").Parent = perf
	end

	local run = {}
	function run:IsStudio()
		return true
	end
	function run:BindToRenderStep(name, priority, fn)
		world.renderSteps[name] = fn
		world.renderPriority = priority
	end
	function run:UnbindFromRenderStep(name)
		world.renderSteps[name] = nil
	end

	local assets = {}
	function assets:CreateEditableMesh()
		if options.failAfter and world.copies >= options.failAfter then
			error("the mesh APIs are off")
		end
		return newMesh(false)
	end
	function assets:CreateEditableMeshAsync(content)
		if options.failAfter and world.copies >= options.failAfter then
			error("the mesh APIs are off")
		end
		if world.meshLimit and world.meshes - world.blanks >= world.meshLimit then
			return nil
		end
		local source = content.Object
		assert(source.alive, "a copy of a destroyed mesh")
		local mesh = newMesh(true)
		mesh.positions = table.clone(source.positions)
		mesh.normals = table.clone(source.normals)
		mesh.colours = table.clone(source.colours)
		mesh.alphas = table.clone(source.alphas)
		mesh.uvs = table.clone(source.uvs)
		world.copies += 1
		return mesh
	end
	function assets:CreateMeshPartAsync(content)
		local part = newInstance("MeshPart")
		part.mesh = content.Object
		table.insert(world.parts, part)
		return part
	end
	world.meshLimit = options.meshLimit

	local services = {
		AssetService = assets,
		Lighting = {
			GetSunDirection = function()
				return vector.create(0.41, 0.82, 0.4)
			end,
		},
		MaterialService = materials,
		Players = {
			LocalPlayer = {
				GetAttribute = function(_, name)
					return world.attributes[name]
				end,
			},
		},
		ReplicatedStorage = storage,
		RunService = run,
		Workspace = workspace,
	}

	local config = table.clone(OceanConfig)
	for key, value in options.config or {} do
		config[key] = value
	end
	world.config = config
	local field = table.clone(baked)
	field.now = {}
	for mip, list in baked.now do
		field.now[mip] = table.create(#list, 0)
	end
	world.field = field

	-- The module, with its stand-ins handed in as the first line's locals rather than as an environment of its own:
	-- a chunk with its own environment loses Luau's built-in calls (math.sqrt and the rest) and runs a quarter as
	-- fast, and compiled as the client compiles it (--!native). The line count is kept, so errors point at the file.
	local chunk = luau.load(
		"local game, require, Vector3, Vector2, CFrame, Color3, Enum, Instance, Content, task, os, warn = ... "
			.. fs.readFile(options.source or SOURCE),
		{ debugName = options.source or SOURCE, codegenEnabled = not options.interpreted }
	)
	world.tiles = chunk(
		{
			GetService = function(_, name)
				return services[name] or error("no stand-in for " .. name)
			end,
		},
		function(target)
			if target.Name == "OceanField" then
				return OceanField
			end
			-- the game's frame probe: its bind is all the tiles ask of it
			return {
				bind = function(name, priority, fn)
					world.probed = name
					run:BindToRenderStep(name, priority, fn)
				end,
			}
		end,
		Vector3,
		{
			new = function(x, y)
				world.vector2s += 1
				return roblox.Vector2.new(x, y)
			end,
			zero = roblox.Vector2.new(0, 0),
		},
		roblox.CFrame,
		roblox.Color3,
		Enum,
		{
			new = function(class)
				return newInstance(class)
			end,
		},
		{
			fromObject = function(object)
				return { Object = object }
			end,
		},
		{
			spawn = function(fn, ...)
				local thread = coroutine.create(fn)
				local fine, problem = coroutine.resume(thread, ...)
				assert(fine, problem)
				return thread
			end,
			wait = function()
				table.insert(world.waiting, coroutine.running())
				return coroutine.yield()
			end,
		},
		setmetatable({
			clock = function()
				return world.clock
			end,
		}, { __index = os }),
		function(message)
			table.insert(world.warnings, message)
		end
	)

	world.camera = { CFrame = roblox.CFrame.new(0, 20, 0), ViewportSize = SCREEN, FieldOfView = FOV }

	-- Runs what waits on the next frame (the pool's growing thread, a start between its bursts).
	function world.pump()
		local threads = world.waiting
		world.waiting = {}
		for _, thread in threads do
			local fine, problem = coroutine.resume(thread)
			assert(fine, problem)
		end
	end

	-- OceanTiles.start, through its yields, and then what the map's client does with a sea that started: sunlit, 20%
	-- see-through, and told the quality level. Returns what the start returned.
	function world.start()
		local result
		local thread = coroutine.create(function()
			result = { world.tiles.start(config, field, workspace, 0, options.calm) }
		end)
		local fine, problem = coroutine.resume(thread)
		assert(fine, problem)
		while coroutine.status(thread) ~= "dead" do
			world.pump()
		end
		if result[1] then
			world.tiles.setRide(true)
			world.tiles.setTransparency(0.2, 0)
			if options.quality then
				world.tiles.setQuality(options.quality)
			end
		end
		return result[1], result[2]
	end

	function world.look(x, y, z, towardX, towardY, towardZ)
		world.camera.CFrame =
			roblox.CFrame.lookAt(roblox.Vector3.new(x, y, z), roblox.Vector3.new(towardX, towardY, towardZ))
	end

	-- One frame as the engine runs it: the render step, the picture (world.onRender sees what it would hold), then
	-- the frame's step.
	function world.frame(dt)
		dt = dt or 1 / 30
		world.frames += 1
		world.clock += dt
		world.time += dt
		for _, fn in world.renderSteps do
			fn(dt)
		end
		if world.onRender then
			world.onRender()
		end
		world.tiles.step(world.time, world.camera)
		world.pump()
	end

	-- The parts alive, by kind, and how many aren't out of sight.
	function world.count()
		local out = { tiles = 0, foams = 0, placed = 0, shown = 0, foamPlaced = 0, foamShown = 0, parkedShown = 0 }
		for _, part in world.parts do
			if part.destroyed then
				continue
			end
			local on = part.CFrame.Y > -1000
			local seen = part.LocalTransparencyModifier < 1
			if string.find(part.Name, "^OceanFoam") then
				out.foams += 1
				out.foamPlaced += if on then 1 else 0
				out.foamShown += if on and seen then 1 else 0
			else
				out.tiles += 1
				out.placed += if on then 1 else 0
				out.shown += if on and seen then 1 else 0
			end
			if seen and not on then
				out.parkedShown += 1
			end
		end
		return out
	end

	-- Every water tile in place: its level and square, worked out from where its part stands (a tile's middle is an
	-- odd number of half widths along each axis), its mesh, and whether it's out of sight.
	function world.placed()
		local out = {}
		for _, part in world.parts do
			if part.destroyed or part.CFrame.Y < -1000 or not string.find(part.Name, "^OceanTile") then
				continue
			end
			local cx, cz = part.CFrame.X, part.CFrame.Z
			local halves = math.abs(cx) / 32
			local level = 0
			while halves % 2 == 0 do
				halves /= 2
				level += 1
			end
			local size = 64 * 2 ^ level
			table.insert(out, {
				part = part,
				mesh = part.mesh,
				level = level,
				size = size,
				x0 = cx - size / 2,
				z0 = cz - size / 2,
				cx = cx,
				cz = cz,
				hidden = part.LocalTransparencyModifier >= 1,
				leaving = false,
			})
		end
		-- A tile let go is drawn one frame more where it was, under or over what took its place: of two tiles on the
		-- same water, the one that was put there first is on its way out.
		for _, a in out do
			for _, b in out do
				if
					a ~= b
					and a.part.movedAt < b.part.movedAt
					and b.x0 < a.x0 + a.size
					and b.x0 + b.size > a.x0
					and b.z0 < a.z0 + a.size
					and b.z0 + b.size > a.z0
				then
					a.leaving = true
					break
				end
			end
		end
		return out
	end

	-- Whether a point of the world is on the screen, exactly: no margin.
	function world.onScreen(x, y, z)
		local frame = world.camera.CFrame
		local dx, dy, dz = x - frame.X, y - frame.Y, z - frame.Z
		local look, right, up = frame.LookVector, frame.RightVector, frame.UpVector
		local ahead = dx * look.X + dy * look.Y + dz * look.Z
		if ahead <= 0 then
			return false
		end
		local tanUp = math.tan(math.rad(FOV) / 2)
		local tanSide = tanUp * SCREEN.X / SCREEN.Y
		return math.abs(dx * right.X + dy * right.Y + dz * right.Z) <= ahead * tanSide
			and math.abs(dx * up.X + dy * up.Y + dz * up.Z) <= ahead * tanUp
	end

	-- What a frame's picture holds, among the tiles in place:
	--   holes     tiles out of sight with a point of their square, at sea level, on the screen
	--   gap       the furthest a vertex on the rim of a tile on screen stands from every rim vertex of the neighbour
	--             it lies against, in studs: 0 where tiles meet. Of the vertices within `exact` studs of the camera
	--             (all of them without it); farGap is the same for the rest
	--   opening   the furthest any such vertex stands from the neighbour's edge as it's drawn, the line through its
	--             rim vertices: how wide a crack between the two can be, in studs; and `pixels` the most that comes
	--             to on a phone's screen at the vertex's distance
	--   bend      where a rim vertex of one tile and one of its neighbour are at the same place (within `exact`),
	--             the widest angle between the normals the two give it, in degrees: light falls on a face by its
	--             corners' normals, so two tiles that disagree show a line with no gap; `shade` is the same for
	--             their colours, in 255ths of the channel furthest apart, `clear` for how see-through each makes
	--             it (0 to 1), and `met` how many such vertices there were
	--   onScreen  tiles with a vertex on the screen, and `shown` those not out of sight
	-- Tiles on their way out (world.placed) count as in place and shown, and for nothing else.
	function world.picture(exact)
		local placed = world.placed()
		local out = {
			holes = 0,
			gap = 0,
			farGap = 0,
			opening = 0,
			pixels = 0,
			onScreen = 0,
			shown = 0,
			placed = #placed,
			pairs = 0,
			bend = 0,
			shade = 0,
			clear = 0,
			met = 0,
		}
		local eye = world.camera.CFrame
		local limit = (exact or math.huge) ^ 2
		local seen = {}
		for _, tile in placed do
			if tile.leaving then
				out.shown += if tile.hidden then 0 else 1
				continue
			end
			if tile.hidden then
				local step = tile.size / 8
				local hole = false
				for j = 0, 8 do
					for i = 0, 8 do
						if world.onScreen(tile.x0 + i * step, 0, tile.z0 + j * step) then
							hole = true
							break
						end
					end
					if hole then
						break
					end
				end
				if hole then
					out.holes += 1
				end
				continue
			end
			out.shown += 1
			-- its vertices in the world, and whether any is on the screen
			local positions = tile.mesh.positions
			local xs, ys, zs = table.create(POINTS), table.create(POINTS), table.create(POINTS)
			local any = false
			for n = 1, POINTS do
				local p = positions[n]
				local x, y, z = tile.cx + p.X, p.Y, tile.cz + p.Z
				xs[n], ys[n], zs[n] = x, y, z
				any = any or world.onScreen(x, y, z)
			end
			if any then
				tile.xs, tile.ys, tile.zs = xs, ys, zs
				table.insert(seen, tile)
			end
		end
		out.onScreen = #seen
		-- Each rim vertex of a tile, against the side of each neighbour its place on the grid lies on.
		for _, a in seen do
			local step = a.size / 8
			for _, b in seen do
				if a == b then
					continue
				end
				-- do their squares touch?
				if b.x0 > a.x0 + a.size or b.x0 + b.size < a.x0 or b.z0 > a.z0 + a.size or b.z0 + b.size < a.z0 then
					continue
				end
				out.pairs += 1
				for j = 0, 8 do
					for i = 0, 8 do
						if i > 0 and i < 8 and j > 0 and j < 8 then
							continue
						end
						-- where this vertex belongs on the grid: is that on b's square, and on which of its sides?
						local gx, gz = a.x0 + i * step, a.z0 + j * step
						if gx < b.x0 or gx > b.x0 + b.size or gz < b.z0 or gz > b.z0 + b.size then
							continue
						end
						local n = j * 9 + i + 1
						local x, y, z = a.xs[n], a.ys[n], a.zs[n]
						local nearest = math.huge
						local nearestAt = 0
						local apart = math.huge
						for name, side in RIM do
							local on = if name == "left"
								then gx == b.x0
								elseif name == "right" then gx == b.x0 + b.size
								elseif name == "near" then gz == b.z0
								else gz == b.z0 + b.size
							if on then
								for at, m in side do
									local ex, ey, ez = b.xs[m] - x, b.ys[m] - y, b.zs[m] - z
									local d = ex * ex + ey * ey + ez * ez
									if d < nearest then
										nearest = d
										nearestAt = m
									end
									-- and how far it stands from the neighbour's edge as drawn, a line through its vertices
									local nextOne = side[at + 1]
									if nextOne then
										local sx, sy, sz =
											b.xs[nextOne] - b.xs[m], b.ys[nextOne] - b.ys[m], b.zs[nextOne] - b.zs[m]
										local length2 = sx * sx + sy * sy + sz * sz
										local along = if length2 > 0
											then math.clamp(-(ex * sx + ey * sy + ez * sz) / length2, 0, 1)
											else 0
										local ox, oy, oz = ex + sx * along, ey + sy * along, ez + sz * along
										local off = ox * ox + oy * oy + oz * oz
										if off < apart then
											apart = off
										end
									end
								end
							end
						end
						local away = (x - eye.X) ^ 2 + (y - eye.Y) ^ 2 + (z - eye.Z) ^ 2
						if nearest < GAP * GAP and away <= limit then
							-- the same place: do the two tiles light and colour it alike?
							local mine, theirs = a.mesh.normals[n], b.mesh.normals[nearestAt]
							if mine and theirs then
								local dot = mine.X * theirs.X + mine.Y * theirs.Y + mine.Z * theirs.Z
								local bend = math.deg(math.acos(math.clamp(dot, -1, 1)))
								if bend > out.bend then
									out.bend = bend
									out.bendWorst = ("level %d vertex (%d, %d) against level %d, %d studs off"):format(
										a.level,
										i,
										j,
										b.level,
										math.sqrt(away)
									)
								end
							end
							local tint, other = a.mesh.colours[n], b.mesh.colours[nearestAt]
							if tint and other then
								local shade = math.max(
									math.abs(tint.R - other.R),
									math.abs(tint.G - other.G),
									math.abs(tint.B - other.B)
								) * 255
								if shade > out.shade then
									out.shade = shade
									out.shadeWorst = ("level %d at (%d, %d) vertex (%d, %d), against level %d at (%d, %d), frame %d, %d studs off"):format(
										a.level,
										a.x0,
										a.z0,
										i,
										j,
										b.level,
										b.x0,
										b.z0,
										world.frames,
										math.sqrt(away)
									)
								end
							end
							local mineClear, theirClear = a.mesh.alphas[n], b.mesh.alphas[nearestAt]
							if mineClear and theirClear then
								out.clear = math.max(out.clear, math.abs(mineClear - theirClear))
							end
							out.met += 1
						end
						if apart < math.huge then
							-- as seen on a phone held sideways (390 pixels of a 70 degree view), at its distance
							local opening = math.sqrt(apart)
							out.opening = math.max(out.opening, opening)
							out.pixels = math.max(out.pixels, opening / math.sqrt(away) * PIXELS)
						end
						if away > limit then
							if math.sqrt(nearest) > out.farGap then
								out.farGap = math.sqrt(nearest)
								out.farLevels = a.level .. " against " .. b.level
								out.farWorst = ("level %d at (%d, %d) written %d, vertex (%d, %d), against level %d at (%d, %d) written %d, frame %d, %d studs off"):format(
									a.level,
									a.x0,
									a.z0,
									a.mesh.written,
									i,
									j,
									b.level,
									b.x0,
									b.z0,
									b.mesh.written,
									world.frames,
									math.sqrt(away)
								)
							end
						elseif math.sqrt(nearest) > out.gap then
							out.gap = math.sqrt(nearest)
							out.worst = ("level %d at (%d, %d), vertex (%d, %d), against level %d at (%d, %d), frame %d, %d studs off"):format(
								a.level,
								a.x0,
								a.z0,
								i,
								j,
								b.level,
								b.x0,
								b.z0,
								world.frames,
								math.sqrt(away)
							)
						end
					end
				end
			end
		end
		return out
	end

	return world
end

-- A shark's camera swimming just over the sea, turning as it goes: `frame` counts from 1, at 30 a second.
local function swim(world, frame, speed, height)
	local t = frame / 30
	local heading = 0.5 * math.sin(t * 0.7) + t * 0.15
	local x = 40 + speed * t * math.cos(0.3)
	local z = -25 + speed * t * math.sin(0.3)
	world.look(x, height, z, x + math.cos(heading) * 60, height - 6, z + math.sin(heading) * 60)
end

test("the tiles' numbers by quality level are whole, and the pools hold what each level can ask for", function()
	for _, name in
		{
			"LEVEL_REACH_BY_QUALITY",
			"BUDGET_MS",
			"FOAM_LEVELS",
			"POOL_BY_QUALITY",
			"FOAM_POOL_BY_QUALITY",
			"LEVEL_GAP_BY_QUALITY",
		}
	do
		check(#OceanConfig[name] == 4, name .. " has " .. #OceanConfig[name] .. " levels")
	end
	for level = 1, 4 do
		local pool, foam = OceanConfig.POOL_BY_QUALITY[level], OceanConfig.FOAM_POOL_BY_QUALITY[level]
		check(pool >= OceanConfig.POOL_LEAST and pool <= OceanConfig.POOL, "level " .. level - 1 .. " pool " .. pool)
		check(foam >= 0 and foam <= OceanConfig.FOAM_POOL, "level " .. level - 1 .. " foam pool " .. foam)
		check(
			(foam == 0) == (OceanConfig.FOAM_LEVELS[level] == 0),
			"a foam pool with no level to lie on, or none with one"
		)
		local gap = OceanConfig.LEVEL_GAP_BY_QUALITY[level]
		check(gap >= 1 and gap % 1 == 0, "a gap of " .. gap)
		if level > 1 then
			check(pool >= OceanConfig.POOL_BY_QUALITY[level - 1], "a pool smaller than the level under it")
			check(foam >= OceanConfig.FOAM_POOL_BY_QUALITY[level - 1], "a foam pool smaller than the level under it")
		end
	end
	-- What each level's reach asks for, from cameras all round a block of the sea, near the surface, and what the
	-- foam layer does over it. A camera that jumps wants every tile new: none may go without.
	for level = 0, 3 do
		local world = newWorld({ quality = level })
		check(world.start() == true, "the sea didn't start")
		local count = world.count()
		check(
			count.tiles == OceanConfig.POOL_BY_QUALITY[level + 1]
				and count.foams == OceanConfig.FOAM_POOL_BY_QUALITY[level + 1],
			("level %d made %d + %d"):format(level, count.tiles, count.foams)
		)
		check(
			world.mostBlanks == 1 and world.blanks == 0,
			"blank meshes held: " .. world.mostBlanks .. ", left " .. world.blanks
		)
		local stats = world.tiles.stats()
		local most, mostFoam, short = 0, 0, 0
		local seed = 11 + level
		for _ = 1, 40 do
			seed = (seed * 48271) % 2147483647
			local x = seed % 512 - 256
			seed = (seed * 48271) % 2147483647
			local z = seed % 512 - 256
			seed = (seed * 48271) % 2147483647
			local y = seed % 60 + 4
			seed = (seed * 48271) % 2147483647
			local heading = seed % 628 / 100
			world.look(x, y, z, x + math.cos(heading) * 80, y - 10, z + math.sin(heading) * 80)
			world.frame()
			most = math.max(most, stats.tiles)
			mostFoam = math.max(mostFoam, stats.foam)
			short += stats.starved
		end
		check(short == 0, ("level %d went %d tiles short"):format(level, short))
		check(stats.squeeze == 1, "the reach shrank to " .. stats.squeeze)
		check(most <= count.tiles, ("level %d wanted %d of %d"):format(level, most, count.tiles))
		check(mostFoam <= count.foams, ("level %d wanted %d foam tiles of %d"):format(level, mostFoam, count.foams))
		check(most > count.tiles * 0.6, ("level %d only ever wanted %d of %d"):format(level, most, count.tiles))
	end
end)

-- How far from the camera tiles meet exactly at a quality level: to where the near levels' vertices start to slide
-- towards the first far one (0.7 of level LEVEL_NEST's reach), less what the levels' cameras may lag behind it.
local function exactTo(level)
	local reach = OceanConfig.LEVEL_REACH_BY_QUALITY[level + 1] * 64 * 2 ^ OceanConfig.LEVEL_NEST
	return reach * (1 - OceanConfig.MORPH_BAND - OceanConfig.LEVEL_LAG)
end

test("within their budget, tiles on screen meet edge to edge whenever each was last written", function()
	-- Level 0: far levels at half their old rate, so neighbours of different levels are frames apart. A camera
	-- swimming fast, so every level's idea of where it is matters.
	local world = newWorld({ quality = 0 })
	check(world.start() == true, "the sea didn't start")
	local stats = world.tiles.stats()
	local widest, beyond, holes, looked, most = 0, 0, 0, 0, 0
	local worst
	world.onRender = function()
		if world.frames > 3 and world.frames % 5 == 0 then
			local picture = world.picture(exactTo(0))
			if picture.gap > widest then
				widest, worst = picture.gap, picture.worst
			end
			beyond = math.max(beyond, picture.farGap)
			holes += picture.holes
			looked += picture.pairs
		end
	end
	for frame = 1, 130 do
		swim(world, frame, 45, 9)
		world.frame()
		if frame > 4 then
			most = math.max(most, stats.written / stats.inView)
		end
	end
	check(stats.slow == 1, "the tiles fell back to every " .. stats.slow .. " frames")
	check(looked > 1500, "only " .. looked .. " pairs of neighbours were looked at")
	check(widest < GAP, ("a gap of %.4f studs on screen: %s"):format(widest, tostring(worst)))
	-- past where the two groups of levels meet, hundreds of studs off, a few studs at the most for a frame
	check(beyond < 6, ("a gap of %.2f studs far off"):format(beyond))
	check(holes == 0, holes .. " tiles on screen were out of sight")
	check(most < 0.85, ("%.0f%% of the tiles in view were written in one frame"):format(most * 100))
	-- With every level in one group, they meet exactly everywhere.
	local one = newWorld({ quality = 0, config = { LEVEL_NEST = OceanConfig.LEVELS - 1 } })
	check(one.start() == true, "the sea didn't start")
	widest = 0
	one.onRender = function()
		if one.frames > 3 and one.frames % 5 == 0 then
			widest = math.max(widest, one.picture().gap)
		end
	end
	for frame = 1, 60 do
		swim(one, frame, 45, 9)
		one.frame()
	end
	check(widest < GAP, ("one group of levels: a gap of %.4f studs on screen"):format(widest))
end)

test("where tiles meet, both light and colour the shared edge alike", function()
	-- Light falls on a face by its corners' normals and it's coloured by their colours, so two tiles that give one
	-- place two normals, colours or alphas show a straight line along their edge with no gap in it. A vertex that
	-- has slid onto a coarser grid point has to be judged as the vertex already there is: until 2026-11-24 its
	-- colour went by its own cell and this frame's camera, and wherever colour goes by distance the two were a
	-- step apart (47 of 255 in the foam layer's fade at the top two quality levels, 6 at the others).
	for level = 0, 3 do
		local world = newWorld({ quality = level })
		check(world.start() == true, "the sea didn't start")
		local bend, shade, clear, met = 0, 0, 0, 0
		local bendWorst, shadeWorst
		world.onRender = function()
			if world.frames > 3 and world.frames % 5 == 0 then
				local picture = world.picture(exactTo(level))
				if picture.bend > bend then
					bend, bendWorst = picture.bend, picture.bendWorst
				end
				if picture.shade > shade then
					shade, shadeWorst = picture.shade, picture.shadeWorst
				end
				clear = math.max(clear, picture.clear)
				met += picture.met
			end
		end
		for frame = 1, 130 do
			swim(world, frame, 45, 9)
			world.frame()
		end
		check(world.tiles.stats().slow == 1, "the tiles fell back to every " .. world.tiles.stats().slow .. " frames")
		check(met > 5000, ("level %d: only %d shared vertices were looked at"):format(level, met))
		check(bend < 0.1, ("level %d: normals %.2f degrees apart at %s"):format(level, bend, tostring(bendWorst)))
		check(shade < 0.5, ("level %d: colours %.1f of 255 apart at %s"):format(level, shade, tostring(shadeWorst)))
		check(clear < 0.004, ("level %d: alphas %.3f apart at one place"):format(level, clear))
	end
end)

test("over their budget the tiles go back to a level a frame, and no frame carries a whole turn", function()
	-- Writes dear enough that the tiles fall back to every fourth frame.
	local world = newWorld({ quality = 0, writeCost = 1e-4 })
	check(world.start() == true, "the sea didn't start")
	local stats = world.tiles.stats()
	local holes, most, written, frames = 0, 0, 0, 0
	world.onRender = function()
		if world.frames > 60 and world.frames % 5 == 0 then
			holes += world.picture().holes
		end
	end
	for frame = 1, 150 do
		swim(world, frame, 45, 9)
		world.frame()
		if frame > 60 then
			most = math.max(most, stats.written / stats.inView)
			written += stats.written / stats.inView
			frames += 1
		end
	end
	check(stats.slow == 4, "the dear writes only slowed the tiles to " .. stats.slow)
	check(holes == 0, holes .. " tiles on screen were out of sight")
	check(most < 0.6, ("%.0f%% of the tiles in view were written in one frame"):format(most * 100))
	check(written / frames < 0.25, ("%.0f%% of the tiles in view written a frame"):format(written / frames * 100))
end)

test("a camera that turns however fast shows no hole and no stale water", function()
	local world = newWorld({ quality = 2 })
	check(world.start() == true, "the sea didn't start")
	local widest, beyond, holes, shown, placed = 0, 0, 0, 0, 0
	local pictures = 0
	local worstPair
	world.onRender = function()
		-- (the frame a camera jumps in still shows the sea round where it was: the tiles follow in that frame's step)
		if world.frames > 2 and world.frames % 17 ~= 0 then
			local picture = world.picture(exactTo(2))
			if picture.gap > widest then
				worstPair = picture.worst
			end
			widest = math.max(widest, picture.gap)
			beyond = math.max(beyond, picture.farGap)
			holes += picture.holes
			shown += picture.shown
			placed += picture.placed
			pictures += 1
		end
	end
	local seed = 5
	local x, z = 100, -60
	for frame = 1, 70 do
		-- a new heading and pitch every frame, anywhere, and now and then a jump of the camera
		seed = (seed * 48271) % 2147483647
		local heading = seed % 6283 / 1000
		seed = (seed * 48271) % 2147483647
		local pitch = (seed % 1200 - 700) / 1000
		seed = (seed * 48271) % 2147483647
		local y = if frame % 2 == 0 then 6 + seed % 30 else -4 - seed % 30
		if frame % 17 == 0 then
			x += 900
			z -= 400
		end
		x += 1.2
		world.look(
			x,
			y,
			z,
			x + math.cos(heading) * math.cos(pitch) * 50,
			y + math.sin(pitch) * 50,
			z + math.sin(heading) * math.cos(pitch) * 50
		)
		world.frame()
	end
	check(holes == 0, holes .. " tiles on screen were out of sight")
	check(widest < GAP, ("a gap of %.4f studs between two tiles on screen: %s"):format(widest, tostring(worstPair)))
	check(beyond < 6, ("a gap of %.2f studs far off"):format(beyond))
	-- and it's worth doing: well under the tiles in place are drawn
	check(shown < placed * 0.75, ("%d of %d tiles in place were drawn over %d frames"):format(shown, placed, pictures))
	local count = world.count()
	check(count.parkedShown == 0, count.parkedShown .. " tiles waiting in the pool aren't out of sight")
end)

test("at the top levels the foam layer stays under the surface, as it always did", function()
	local world = newWorld({ quality = 3 })
	check(world.start() == true, "the sea didn't start")
	local stats = world.tiles.stats()
	for _ = 1, 12 do
		world.look(60, 14, -30, 160, 10, 40)
		world.frame()
	end
	local over = stats.foam
	for _ = 1, 25 do
		world.look(60, -14, -30, 160, -18, 40)
		world.frame()
	end
	check(over > 5 and stats.layer == 1, ("under the sea at the top level: layer %.2f"):format(stats.layer))
	check(stats.foam > 5, ("under the sea at the top level: %d foam tiles (%d over it)"):format(stats.foam, over))
end)

test("on a weak device the foam layer is put away under the surface, and it eases back over it", function()
	local world = newWorld({ quality = 1 })
	check(world.start() == true, "the sea didn't start")
	local stats = world.tiles.stats()
	local function hold(y, frames)
		for _ = 1, frames do
			world.look(60, y, -30, 160, y - 4, 40)
			world.frame()
		end
	end
	hold(14, 12)
	local over = stats.foam
	-- (the second quality level's layer is one level of tiles: a view like this one has five of them)
	check(over >= 4 and stats.layer == 1, ("over the sea: %d foam tiles, layer %.2f"):format(over, stats.layer))
	local before = world.writes.calls
	hold(14, 10)
	local callsOver = (world.writes.calls - before) / 10
	-- under: it eases out over FOAM_SIDE_FADE, then every foam tile is back in the pool and out of sight
	hold(-14, 3)
	check(stats.layer > 0 and stats.layer < 1, ("three frames under, the layer is at %.2f"):format(stats.layer))
	hold(-14, 20)
	local count = world.count()
	check(
		stats.foam == 0 and stats.layer == 0,
		("under the sea: %d foam tiles, layer %.2f"):format(stats.foam, stats.layer)
	)
	check(count.foamPlaced == 0 and count.foamShown == 0, count.foamPlaced .. " foam tiles still in place")
	before = world.writes.calls
	hold(-14, 10)
	local callsUnder = (world.writes.calls - before) / 10
	check(
		callsUnder < callsOver * 0.85,
		("%.0f batch writes a frame under the sea, %.0f over it"):format(callsUnder, callsOver)
	)
	-- and back: not all at once
	hold(14, 3)
	check(
		stats.layer > 0 and stats.layer < 1 and stats.foam > 0,
		("three frames back over, layer %.2f, %d foam tiles"):format(stats.layer, stats.foam)
	)
	hold(14, 20)
	check(
		stats.layer == 1 and stats.foam >= 4,
		("back over the sea: %d foam tiles, layer %.2f"):format(stats.foam, stats.layer)
	)
	-- a camera riding the surface within the hysteresis doesn't flip it
	local surface = OceanField.height(world.field, 60, -30, world.time + 1 / 30)
	world.look(60, surface - OceanConfig.FOAM_SIDE_HYSTERESIS * 0.5, -30, 160, surface - 4, 40)
	world.frame()
	check(stats.layer == 1, "half the hysteresis under the surface put the layer away")
end)

test("the foam layer's UVs wait for the camera to travel", function()
	local function play(travel)
		local world = newWorld({ quality = 3, config = { FOAM_UV_TRAVEL = travel } })
		check(world.start() == true, "the sea didn't start")
		for frame = 1, 20 do
			swim(world, frame, 30, 10)
			world.frame()
		end
		local stats = world.tiles.stats()
		local uv, made, foamFrames = world.writes.uv, world.vector2s, 0
		for frame = 21, 80 do
			swim(world, frame, 30, 10)
			world.frame()
			foamFrames += stats.foam
		end
		return (world.writes.uv - uv) / foamFrames, (world.vector2s - made) / 60
	end
	local each, vectors = play(0)
	local waited, fewer = play(OceanConfig.FOAM_UV_TRAVEL)
	check(each > 0.5, ("with no wait a foam tile's UVs are written %.2f times a frame"):format(each))
	check(
		waited < each * 0.6,
		("waiting %g studs: %.2f times a frame, from %.2f"):format(OceanConfig.FOAM_UV_TRAVEL, waited, each)
	)
	check(fewer < vectors * 0.6, ("%.0f Vector2 a frame, from %.0f"):format(fewer, vectors))
end)

test("a level out has its turn half as often, and no frame carries the whole sea", function()
	local function play(gap)
		local world = newWorld({ quality = 2, config = { LEVEL_GAP_BY_QUALITY = { gap, gap, gap, gap } } })
		check(world.start() == true, "the sea didn't start")
		world.look(30, 12, 10, 200, 0, 120)
		for _ = 1, 4 do
			world.frame()
		end
		local stats = world.tiles.stats()
		local writes = {}
		local written, most = 0, 0
		for _ = 1, 64 do
			world.frame()
			for _, tile in world.placed() do
				if tile.mesh.written == world.frames then
					writes[tile.part] = (writes[tile.part] or 0) + 1
				end
			end
			written += stats.written
			most = math.max(most, stats.written)
		end
		-- how often the tiles in view were written, by level: every tile of a level alike
		local least = { math.huge, math.huge, math.huge, math.huge, math.huge, math.huge }
		local mostOften = { 0, 0, 0, 0, 0, 0 }
		for _, tile in world.placed() do
			if not tile.hidden then
				local times = writes[tile.part] or 0
				least[tile.level + 1] = math.min(least[tile.level + 1], times)
				mostOften[tile.level + 1] = math.max(mostOften[tile.level + 1], times)
			end
		end
		for level = 1, 6 do
			check(
				least[level] == mostOften[level],
				("level %d tiles were written %d to %d times"):format(level - 1, least[level], mostOften[level])
			)
		end
		return least, written / 64, most, stats.inView
	end
	local least, written, most, inView = play(1)
	check(
		least[1] == 64 and least[2] == 64 and least[3] == 32 and least[4] == 16 and least[5] == 8 and least[6] == 4,
		"gap 1, times each level's tiles were written in 64 frames: " .. table.concat(least, " ")
	)
	check(most < inView * 0.85, ("gap 1: %d of the %d tiles in view written in one frame"):format(most, inView))
	local halved, fewer, mostHalved = play(2)
	check(
		halved[1] == 64 and halved[2] == 32 and halved[3] == 16 and halved[4] == 8 and halved[5] == 4 and halved[6] == 2,
		"gap 2, times each level's tiles were written in 64 frames: " .. table.concat(halved, " ")
	)
	check(fewer < written * 0.8, ("%.1f tiles written a frame at gap 2, %.1f at gap 1"):format(fewer, written))
	check(
		mostHalved < inView * 0.7,
		("gap 2: %d of the %d tiles in view written in one frame"):format(mostHalved, inView)
	)
end)

test("a level of the field is blended only for a turn something reads", function()
	local points = 0
	for _, size in baked.sizes do
		points += size * size
	end
	-- near the surface the finest level is read every frame
	local world = newWorld({ quality = 3 })
	check(world.start() == true, "the sea didn't start")
	local stats = world.tiles.stats()
	world.look(30, 12, 10, 200, 0, 120)
	for _ = 1, 4 do
		world.frame()
	end
	local before = stats.blended
	for _ = 1, 32 do
		world.frame()
	end
	local near = (stats.blended - before) / 32
	check(
		near < points and near >= baked.sizes[1] ^ 2,
		("%.0f points a frame near the surface, of %d"):format(near, points)
	)
	-- from high over the sea nothing reads the finest level, so it's never blended
	world.look(30, 260, 10, 400, 0, 120)
	for _ = 1, 4 do
		world.frame()
	end
	before = stats.blended
	for _ = 1, 32 do
		world.frame()
	end
	local high = (stats.blended - before) / 32
	check(high < baked.sizes[2] ^ 2 + 100, ("%.0f points a frame from high up"):format(high))
	-- and with the tiles over their budget, written every fourth frame, a quarter as much
	local dear = newWorld({ quality = 3, writeCost = 1e-4 })
	check(dear.start() == true, "the sea didn't start")
	dear.look(30, 12, 10, 200, 0, 120)
	for _ = 1, 120 do
		dear.frame()
	end
	local dearStats = dear.tiles.stats()
	check(dearStats.slow == 4, "the dear writes only slowed the tiles to " .. dearStats.slow)
	before = dearStats.blended
	for _ = 1, 32 do
		dear.frame()
	end
	local slowed = (dearStats.blended - before) / 32
	check(slowed < near * 0.45, ("%.0f points a frame at a quarter the rate, %.0f at full"):format(slowed, near))
end)

test("the pool grows when the level rises, with no hole meanwhile, and lets the spare go after a while", function()
	local world = newWorld({ quality = 0 })
	check(world.start() == true, "the sea didn't start")
	local stats = world.tiles.stats()
	world.look(30, 12, 10, 200, 0, 120)
	for _ = 1, 5 do
		world.frame()
	end
	local low = stats.tiles
	check(stats.pool == 120 and stats.foamPool == 0, ("level 0: %d + %d"):format(stats.pool, stats.foamPool))
	-- up to the top level: the reach waits for the pool, a few tiles a frame
	world.tiles.setQuality(3)
	local short, grewOver, heldReach = 0, 0, true
	for frame = 1, 80 do
		world.frame()
		short += stats.starved
		if stats.pool < 200 then
			grewOver = frame
			heldReach = heldReach and stats.tiles <= low + 2
		end
	end
	check(short == 0 and stats.squeeze == 1, ("%d tiles short while it grew, reach %.2f"):format(short, stats.squeeze))
	local foamTop, foamMid = OceanConfig.FOAM_POOL_BY_QUALITY[4], OceanConfig.FOAM_POOL_BY_QUALITY[3]
	check(stats.pool == 200 and stats.foamPool == foamTop, ("level 3: %d + %d"):format(stats.pool, stats.foamPool))
	check(grewOver >= 10, "the pool grew in " .. grewOver .. " frames")
	check(heldReach, "the reach grew before the pool had")
	check(
		stats.tiles > low * 1.4 and stats.foam > 0,
		("at the top: %d tiles wanted (%d before), %d foam"):format(stats.tiles, low, stats.foam)
	)
	check(
		world.blanks == 0 and world.mostBlanks == 1,
		"blank meshes: " .. world.mostBlanks .. " at once, " .. world.blanks .. " left"
	)
	-- down again: the reach at once, the spare tiles only after POOL_SPARE_SECONDS
	world.tiles.setQuality(0)
	for _ = 1, 30 do
		world.frame()
	end
	check(
		stats.tiles <= low + 2 and stats.foam == 0,
		("back at level 0: %d wanted, %d foam"):format(stats.tiles, stats.foam)
	)
	check(stats.pool == 200 and stats.foamPool == foamTop, "the spare tiles went at once")
	world.clock += OceanConfig.POOL_SPARE_SECONDS + 1
	for _ = 1, 60 do
		world.frame()
	end
	local count = world.count()
	check(stats.pool == 120 and stats.foamPool == 0, ("after the wait: %d + %d"):format(stats.pool, stats.foamPool))
	check(
		count.tiles == 120 and count.foams == 0 and world.meshes == 120,
		("%d parts and %d meshes left"):format(count.tiles + count.foams, world.meshes)
	)
	check(stats.starved == 0, "short of tiles after the spare went")
	-- and a level that comes back before the wait is over costs nothing
	world.tiles.setQuality(2)
	for _ = 1, 40 do
		world.frame()
	end
	world.tiles.setQuality(1)
	world.clock += OceanConfig.POOL_SPARE_SECONDS * 0.5
	world.frame()
	world.tiles.setQuality(2)
	world.clock += OceanConfig.POOL_SPARE_SECONDS * 0.8
	for _ = 1, 10 do
		world.frame()
	end
	check(
		stats.pool == 168 and stats.foamPool == foamMid,
		("level 2 again: %d + %d"):format(stats.pool, stats.foamPool)
	)
end)

test("short of mesh budget the sea shortens its reach, and under POOL_LEAST it leaves nothing behind", function()
	-- room for 90 tiles where the top level wants 200
	local world = newWorld({ quality = 3, meshLimit = 90 })
	check(world.start() == true, "the sea didn't start with 90 tiles")
	local stats = world.tiles.stats()
	world.look(30, 12, 10, 200, 0, 120)
	for _ = 1, 40 do
		world.frame()
	end
	check(
		stats.pool == 90 and stats.squeeze < 1 and stats.squeeze >= OceanConfig.POOL_SQUEEZE_LEAST,
		("%d tiles, reach %.2f"):format(stats.pool, stats.squeeze)
	)
	check(stats.starved == 0 and stats.tiles <= 90, ("%d wanted, %d short"):format(stats.tiles, stats.starved))
	local holes = world.picture().holes
	check(holes == 0, holes .. " tiles on screen were out of sight")
	-- room for 40: under POOL_LEAST
	local small = newWorld({ quality = 3, meshLimit = 40 })
	local made, why = small.start()
	check(
		made == false and string.find(why or "", "40 tiles") ~= nil,
		"40 tiles: " .. tostring(made) .. ", " .. tostring(why)
	)
	check(
		small.meshes == 0 and small.count().tiles == 0,
		("%d meshes and %d parts left"):format(small.meshes, small.count().tiles)
	)
	check(small.workspace:FindFirstChild("OceanTiles") == nil, "the folder was left")
	-- the mesh APIs failing part way through the pool
	local broken = newWorld({ quality = 3, failAfter = 70 })
	made, why = broken.start()
	check(
		made == false and string.find(why or "", "mesh APIs") ~= nil,
		"a failing start: " .. tostring(made) .. ", " .. tostring(why)
	)
	check(
		broken.meshes == 0 and broken.count().tiles == 0,
		("%d meshes and %d parts left"):format(broken.meshes, broken.count().tiles)
	)
	check(broken.workspace:FindFirstChild("OceanTiles") == nil, "the folder was left")
	-- and none at all
	local off = newWorld({ quality = 3, failAfter = 0 })
	made = off.start()
	check(made == false and off.meshes == 0, "no meshes: " .. tostring(made) .. ", " .. off.meshes .. " left")
end)

test("the sunlit sea makes only its own far ripple frame, and the view pass is timed by the game's probe", function()
	local world = newWorld({ quality = 3, ripple = true, probe = true })
	check(world.start() == true, "the sea didn't start")
	check(world.probed == "OceanTilesView", "the view pass was bound without the probe: " .. tostring(world.probed))
	check(
		world.renderPriority > 2001,
		"the view pass runs at " .. tostring(world.renderPriority) .. ", before a test camera"
	)
	world.tiles.setRide(true)
	world.look(30, 12, 10, 200, 0, 120)
	for _ = 1, 4 do
		world.frame()
	end
	check(world.flipbook:FindFirstChild("OceanPlainFar") ~= nil, "no far frame for the sunlit sea")
	check(
		world.flipbook:FindFirstChild("OceanRippleFar") == nil,
		"the lace set's far frame was made for a sea that never wears it"
	)
	-- hidden, the tiles are out of sight and the pass is off; shown again they're back within a frame
	world.tiles.show(false)
	local count = world.count()
	check(count.placed == 0 and count.shown == 0 and count.parkedShown == 0, "hidden: " .. count.placed .. " in place")
	check(next(world.renderSteps) == nil, "the view pass still runs with the sea hidden")
	world.tiles.show(true)
	world.frame()
	world.frame()
	check(world.count().shown > 20 and world.picture().holes == 0, "shown again: " .. world.count().shown .. " drawn")
end)

-- The height of a water tile's drawn surface over the world point (x, z): the triangle of its mesh that the
-- point is over, by buildTemplate's diagonals. nil off the tile.
local function heightOn(tile, x, z)
	local positions = tile.mesh.positions
	local function corner(i, j)
		local p = positions[j * 9 + i + 1]
		return tile.cx + p.X, p.Y, tile.cz + p.Z
	end
	local function over(ax, ay, az, bx, by, bz, cx, cy, cz)
		local det = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
		if math.abs(det) < 1e-9 then
			return nil
		end
		local wa = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / det
		local wb = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / det
		local wc = 1 - wa - wb
		if wa < -1e-4 or wb < -1e-4 or wc < -1e-4 then
			return nil
		end
		return wa * ay + wb * by + wc * cy
	end
	for j = 0, 7 do
		for i = 0, 7 do
			local forward
			if i % 2 == 1 and j % 2 == 1 then
				forward = ((i - 1) / 2 + (j - 1) / 2) % 2 == 0
			else
				forward = (i + j) % 2 == 0
			end
			local ax, ay, az = corner(i, j)
			local bx, by, bz = corner(i + 1, j)
			local cx, cy, cz = corner(i, j + 1)
			local dx, dy, dz = corner(i + 1, j + 1)
			local found
			if forward then
				found = over(ax, ay, az, cx, cy, cz, dx, dy, dz) or over(ax, ay, az, dx, dy, dz, bx, by, bz)
			else
				found = over(ax, ay, az, cx, cy, cz, bx, by, bz) or over(bx, by, bz, cx, cy, cz, dx, dy, dz)
			end
			if found then
				return found
			end
		end
	end
	return nil
end
local function patches(world)
	local out = {}
	for _, part in world.parts do
		if
			not part.destroyed
			and string.find(part.Name, "^OceanFoam")
			and math.abs(part.CFrame.Y - OceanConfig.MARK_SORT_LIFT) < 1e-6
		then
			table.insert(out, part)
		end
	end
	return out
end

test("a mark's foam lies in the water's own faces, and its tiles go back to the pool", function()
	local world = newWorld({ quality = 3 })
	check(world.start() == true, "the sea didn't start")
	world.look(30, 30, 10, 80, 0, 70)
	for _ = 1, 4 do
		world.frame()
	end
	-- where four tiles meet, so it has a patch on each
	check(world.tiles.mark(66, 62, 9, 1, world.time, 4, 0.4) == true, "no mark near the camera")
	-- a second splash of the same event, a moment later and a few studs off, joins it
	world.frame()
	world.frame()
	check(world.tiles.mark(70, 66, 7, 1, world.time, 4, 0.4) == true, "the second mark was refused")
	check(world.tiles.marks() == 1, "two marks of one event stayed apart: " .. world.tiles.marks())
	local over = OceanConfig.FOAM_LIFT + OceanConfig.MARK_LIFT
	local worst, looked, most = 0, 0, 0
	local missed = 0
	for frame = 1, 40 do
		world.frame()
		if frame % 4 == 1 then
			local parts = patches(world)
			most = math.max(most, #parts)
			local placed = world.placed()
			for _, part in parts do
				local under
				for _, tile in placed do
					if
						tile.level == 0
						and math.abs(tile.cx - part.CFrame.X) < 0.01
						and math.abs(tile.cz - part.CFrame.Z) < 0.01
					then
						under = tile
					end
				end
				if not under then
					missed += 1
					continue
				end
				if part.LocalTransparencyModifier >= 1 then
					continue
				end
				for n = 1, POINTS do
					if (part.mesh.alphas[n] or 0) > 0.02 then
						local p = part.mesh.positions[n]
						local surface = heightOn(under, part.CFrame.X + p.X, part.CFrame.Z + p.Z)
						if surface then
							worst = math.max(worst, math.abs(part.CFrame.Y + p.Y - surface - over))
							looked += 1
						end
					end
				end
			end
		end
	end
	check(most == 4, "a mark over four tiles had " .. most .. " patches")
	check(missed == 0, missed .. " patches with no first-level tile under them")
	check(looked > 300, "only " .. looked .. " of the mark's vertices showed")
	check(worst < 2e-3, ("a vertex of the mark %.4f studs off the water's own face"):format(worst))
	local count, held = world.tiles.marks()
	check(count == 1 and held == 4, ("%d marks holding %d tiles"):format(count, held))
	-- one far off is refused: the water there isn't the first level's own
	check(world.tiles.mark(700, 600, 9, 1, world.time, 4, 0.4) == false, "a mark was laid 900 studs off")
	-- when its life is over its tiles are the pool's again
	for _ = 1, 30 * 6 do
		world.frame()
	end
	count, held = world.tiles.marks()
	check(count == 0 and held == 0 and #patches(world) == 0, ("after its life: %d marks, %d tiles"):format(count, held))
	-- a device with no patches for marks is told so
	local weak = newWorld({ quality = 1 })
	check(weak.start() == true, "the sea didn't start")
	weak.look(30, 30, 10, 80, 0, 70)
	for _ = 1, 4 do
		weak.frame()
	end
	check(weak.tiles.mark(66, 62, 9, 1, weak.time, 4, 0.4) == false, "a mark at quality level 1")
	-- hidden, the sea keeps none
	check(world.tiles.mark(66, 62, 9, 1, world.time, 4, 0.4) == true, "no mark near the camera")
	world.tiles.show(false)
	count, held = world.tiles.marks()
	check(count == 0 and held == 0, "marks kept by a hidden sea")
end)

test("a wake's foam is a ribbon in the water's own faces, tile by tile, and its tiles go back to the pool", function()
	local world = newWorld({ quality = 3 })
	check(world.start() == true, "the sea didn't start")
	world.look(60, 40, 40, 70, 0, 80)
	for _ = 1, 4 do
		world.frame()
	end
	-- A swimmer going 60 studs a second across the corner where four tiles meet, turning a little as it goes, all of
	-- its way within a mark's reach of the camera.
	local id = {}
	local drawn, refused = 0, 0
	local over = OceanConfig.FOAM_LIFT + OceanConfig.MARK_LIFT
	local worst, looked, most, missed = 0, 0, 0, 0
	for frame = 1, 50 do
		local along = frame * 2
		local heading = 0.6 + 0.004 * along
		local x, z = 30 + along * math.cos(heading), 30 + along * math.sin(heading)
		if world.tiles.wake(id, x, z, -math.sin(heading), math.cos(heading), 3, 3, 1, world.time, 2.5) then
			drawn += 1
		else
			refused += 1
		end
		world.frame()
		if frame % 5 == 0 then
			local placed = world.placed()
			local parts = patches(world)
			most = math.max(most, #parts)
			for _, part in parts do
				local under
				for _, tile in placed do
					if
						tile.level == 0
						and math.abs(tile.cx - part.CFrame.X) < 0.01
						and math.abs(tile.cz - part.CFrame.Z) < 0.01
					then
						under = tile
					end
				end
				if not under then
					missed += 1
				elseif part.LocalTransparencyModifier < 1 then
					for n = 1, POINTS do
						if (part.mesh.alphas[n] or 0) > 0.02 then
							local p = part.mesh.positions[n]
							local surface = heightOn(under, part.CFrame.X + p.X, part.CFrame.Z + p.Z)
							if surface then
								worst = math.max(worst, math.abs(part.CFrame.Y + p.Y - surface - over))
								looked += 1
							end
						end
					end
				end
			end
		end
	end
	check(refused == 0, "the sea refused the wake on " .. refused .. " of " .. drawn + refused .. " frames")
	check(most >= 2, "a wake across tiles had " .. most .. " patches at the most")
	check(missed == 0, missed .. " patches with no first-level tile under them")
	check(looked > 40, "only " .. looked .. " of the wake's vertices showed")
	check(worst < 2e-3, ("a vertex of the wake %.4f studs off the water's own face"):format(worst))
	local trails, held = world.tiles.wakes()
	local _, markHeld = world.tiles.marks()
	check(
		trails == 1 and held >= 2 and markHeld == held,
		("%d wakes on %d tiles, %d counted"):format(trails, held, markHeld)
	)
	-- only between its inner vertices does it show: every edge is clear, and so is the column between its two
	-- strips, which lies on the first one's edge, so the squares either side of it draw nothing
	local edged, apart = 0, 0
	for _, part in patches(world) do
		for row = 0, 8 do
			for _, column in { 0, 3, 4, 5, 8 } do
				if (part.mesh.alphas[row * 9 + column + 1] or 0) > 0 then
					edged += 1
				end
			end
			local edge, between = part.mesh.positions[row * 9 + 3 + 1], part.mesh.positions[row * 9 + 4 + 1]
			apart = math.max(
				apart,
				math.abs(edge.X - between.X) + math.abs(edge.Y - between.Y) + math.abs(edge.Z - between.Z)
			)
		end
	end
	check(edged == 0, edged .. " of the ribbon's edge vertices show foam")
	check(apart < 1e-6, ("the column between the strips stands %.4f studs off the first one's edge"):format(apart))
	-- once the swimmer has gone and the foam has had its life, nothing is kept
	for _ = 1, 30 * 5 do
		world.frame()
	end
	trails, held = world.tiles.wakes()
	_, markHeld = world.tiles.marks()
	check(trails == 0 and held == 0 and markHeld == 0, ("after its life: %d wakes, %d tiles"):format(trails, held))
	check(#patches(world) == 0, "a wake's tile is still on the water")
	-- far from the camera, and on a device with no tiles to spare, the sea says no
	check(world.tiles.wake({}, 700, 600, 0, 1, 3, 3, 1, world.time, 2.5) == false, "a wake laid 900 studs off")
	local weak = newWorld({ quality = 1 })
	check(weak.start() == true, "the sea didn't start")
	weak.look(60, 44, 10, 90, 0, 70)
	for _ = 1, 4 do
		weak.frame()
	end
	check(weak.tiles.wake({}, 60, 50, 0, 1, 3, 3, 1, weak.time, 2.5) == false, "a wake at quality level 1")
end)

test("a wide mark is the tiles' own foam: no patches, any distance, and gone at the end of its life", function()
	-- The same sea with a wide mark and without: how much whiter the vertices round the mark's middle are, summed
	-- over every tile there (a vertex's foam whitens its colour, the red of it most).
	local function white(world, x, z, reach)
		local total, counted = 0, 0
		for _, tile in world.placed() do
			if tile.level <= 1 and not tile.leaving then
				for n = 1, POINTS do
					local p = tile.mesh.positions[n]
					local dx, dz = tile.cx + p.X - x, tile.cz + p.Z - z
					local colour = tile.mesh.colours[n]
					if colour and dx * dx + dz * dz < reach * reach then
						total += colour.R
						counted += 1
					end
				end
			end
		end
		return total / math.max(counted, 1), counted
	end
	local function sea(quality)
		local world = newWorld({ quality = quality })
		check(world.start() == true, "the sea didn't start")
		world.look(30, 30, 10, 80, 0, 70)
		for _ = 1, 4 do
			world.frame()
		end
		return world
	end
	for _, quality in { 1, 3 } do
		local plain, marked = sea(quality), sea(quality)
		-- one by the camera, and one far past where patches can go
		check(
			marked.tiles.mark(70, 60, 30, 1, marked.time, 5, 0.5) == true,
			"no wide mark at quality level " .. quality
		)
		check(marked.tiles.mark(260, 200, 40, 1, marked.time, 5, 0.5) == true, "no wide mark 300 studs off")
		local count, held = marked.tiles.marks()
		check(count == 2 and held == 0, ("%d marks holding %d tiles"):format(count, held))
		for _ = 1, 30 do
			plain.frame()
			marked.frame()
		end
		local before, looked = white(plain, 70, 60, 14)
		local after = white(marked, 70, 60, 14)
		check(looked > 8, "only " .. looked .. " vertices under the mark")
		check(
			after > before + 0.15,
			("level %d: the water under a wide mark is %.2f red, %.2f without it"):format(quality, after, before)
		)
		for _ = 1, 30 * 6 do
			plain.frame()
			marked.frame()
		end
		check(marked.tiles.marks() == 0, "a wide mark outlived its life")
		before, after = white(plain, 70, 60, 14), white(marked, 70, 60, 14)
		check(
			math.abs(after - before) < 0.01,
			("after its life the water is %.2f red, %.2f without"):format(after, before)
		)
	end
	-- the weakest devices draw none: whoever asked lays its foam another way
	check(sea(0).tiles.mark(70, 60, 30, 1, 0, 5, 0.5) == false, "a wide mark at quality level 0")
end)

-- A stand-in for the water's Ripples: a bell of water `high` studs at (x0, z0), `wide` across, that swings with the
-- clock, so tiles written at different times would disagree if they went by anything but the first level's turn.
local function bell(x0, z0, high, wide)
	local function sample(x, z, time)
		local dx, dz = x - x0, z - z0
		local h = high * math.exp(-(dx * dx + dz * dz) / (wide * wide)) * math.cos(time * 2)
		return h, h * -2 * dx / (wide * wide), h * -2 * dz / (wide * wide)
	end
	local function box()
		return x0 - 3 * wide, z0 - 3 * wide, x0 + 3 * wide, z0 + 3 * wide
	end
	return sample, box
end

test("the first level draws a splash's heave, and tiles still meet, light and colour alike", function()
	-- A camera swimming over a heave: tiles on screen meet edge to edge, and agree on what they share.
	for level = 2, 3 do
		local world = newWorld({ quality = level })
		check(world.start() == true, "the sea didn't start")
		world.tiles.setHeave(bell(130, 5, 3, 30))
		local widest, bend, shade, met = 0, 0, 0, 0
		local worst
		world.onRender = function()
			if world.frames > 3 and world.frames % 5 == 0 then
				local picture = world.picture(exactTo(level))
				if picture.gap > widest then
					widest, worst = picture.gap, picture.worst
				end
				bend = math.max(bend, picture.bend)
				shade = math.max(shade, picture.shade)
				met += picture.met
			end
		end
		for frame = 1, 130 do
			swim(world, frame, 45, 9)
			world.frame()
		end
		check(met > 5000, ("level %d: only %d shared vertices were looked at"):format(level, met))
		check(
			widest < GAP,
			("level %d: a gap of %.4f studs with a heave on the water: %s"):format(level, widest, tostring(worst))
		)
		check(bend < 0.1, ("level %d: normals %.2f degrees apart with a heave on the water"):format(level, bend))
		check(shade < 0.5, ("level %d: colours %.1f of 255 apart with a heave on the water"):format(level, shade))
	end

	-- The same sea with a heave and without: a first-level vertex under the bell stands that much higher, one of
	-- the second level not at all, and a device that doesn't draw heaves shows none.
	local function heights(quality, heaved)
		local world = newWorld({ quality = quality })
		check(world.start() == true, "the sea didn't start")
		local sample
		if heaved then
			local box
			sample, box = bell(72, 56, 2, 14)
			world.tiles.setHeave(sample, box)
		end
		world.look(30, 30, 10, 80, 0, 70)
		for _ = 1, 4 do
			world.frame()
		end
		local near, far
		for _, tile in world.placed() do
			if tile.level == 0 and tile.x0 == 64 and tile.z0 == 0 then
				-- its vertex resting at (72, 56)
				near = tile.mesh.positions[7 * 9 + 1 + 1].Y
			elseif tile.level == 1 and far == nil then
				far = tile
			end
		end
		return world, near, far, sample
	end
	local plain, plainNear = heights(3, false)
	local heaved, heavedNear, _, sample = heights(3, true)
	check(plainNear ~= nil and heavedNear ~= nil, "no first-level tile over the heave")
	if plainNear and heavedNear then
		local expected = sample(72, 56, heaved.time)
		check(
			math.abs(heavedNear - plainNear - expected) < 1e-3 and math.abs(expected) > 0.5,
			("a vertex under the heave rose %.3f studs, where the heave is %.3f"):format(
				heavedNear - plainNear,
				expected
			)
		)
	end
	-- every second-level tile is the same with it and without
	local same, looked = true, 0
	local without = {}
	for _, tile in plain.placed() do
		if tile.level >= 1 then
			without[tile.level .. ":" .. tile.x0 .. ":" .. tile.z0] = tile
		end
	end
	for _, tile in heaved.placed() do
		local twin = if tile.level >= 1 then without[tile.level .. ":" .. tile.x0 .. ":" .. tile.z0] else nil
		if twin then
			looked += 1
			for n = 1, POINTS do
				if math.abs(tile.mesh.positions[n].Y - twin.mesh.positions[n].Y) > 1e-6 then
					same = false
				end
			end
		end
	end
	check(looked > 10 and same, "a tile past the first level moved with the heave (" .. looked .. " looked at)")
	local _, weakPlain = heights(1, false)
	local _, weakHeaved = heights(1, true)
	check(
		weakPlain ~= nil and weakHeaved ~= nil and math.abs(weakPlain - weakHeaved) < 1e-6,
		"a heave drawn at quality level 1"
	)

	-- A mark over a heave stands on the heaved water's own faces, as it does on still water.
	local world = newWorld({ quality = 3 })
	check(world.start() == true, "the sea didn't start")
	world.tiles.setHeave(bell(66, 62, 2.5, 12))
	world.look(30, 30, 10, 80, 0, 70)
	for _ = 1, 4 do
		world.frame()
	end
	check(world.tiles.mark(66, 62, 9, 1, world.time, 4, 0.4) == true, "no mark near the camera")
	local over = OceanConfig.FOAM_LIFT + OceanConfig.MARK_LIFT
	local worstOff, seen = 0, 0
	for frame = 1, 24 do
		world.frame()
		if frame % 4 == 1 then
			local placed = world.placed()
			for _, part in patches(world) do
				for _, tile in placed do
					if
						tile.level == 0
						and math.abs(tile.cx - part.CFrame.X) < 0.01
						and math.abs(tile.cz - part.CFrame.Z) < 0.01
						and part.LocalTransparencyModifier < 1
					then
						for n = 1, POINTS do
							if (part.mesh.alphas[n] or 0) > 0.02 then
								local p = part.mesh.positions[n]
								local surface = heightOn(tile, part.CFrame.X + p.X, part.CFrame.Z + p.Z)
								if surface then
									worstOff = math.max(worstOff, math.abs(part.CFrame.Y + p.Y - surface - over))
									seen += 1
								end
							end
						end
					end
				end
			end
		end
	end
	check(seen > 200, "only " .. seen .. " of the mark's vertices showed")
	check(worstOff < 2e-3, ("a vertex of the mark %.4f studs off the heaved water's own face"):format(worstOff))
end)

test("each ripple frame is held for the same whole number of frames drawn, at any frame rate", function()
	-- A sea warmed up, so it plays all its frames: the warming goes by the clock, 0.75 s a frame.
	local function warmed()
		local world = newWorld({ quality = 3 })
		check(world.start() == true, "the sea didn't start")
		world.look(30, 12, 10, 200, 0, 120)
		world.frame(1 / 60)
		world.clock += OceanConfig.RIPPLE_WARM_STEP * (OceanConfig.RIPPLE_FRAMES + 2)
		return world
	end
	-- How many frames drawn each ripple frame was held for, over `frames` of them `dt` seconds apart (the `hitch`-th
	-- six times as long), after `settle` more for the pace to find the rate. The first and last runs are left out:
	-- the count starts and ends part way through them.
	local function holds(world, dt, settle, frames, hitch)
		for _ = 1, settle do
			world.frame(dt)
		end
		local runs, shown, run = {}, world.override, 0
		for frame = 1, frames do
			world.frame(if frame == hitch then dt * 6 else dt)
			if world.override ~= shown then
				table.insert(runs, run)
				shown, run = world.override, 0
			end
			run += 1
		end
		table.remove(runs, 1)
		return runs
	end
	local function spread(runs)
		local least, most = math.huge, 0
		for _, run in runs do
			least, most = math.min(least, run), math.max(most, run)
		end
		return least, most
	end
	-- Frames a second, and how many of them a ripple frame is held for where RIPPLE_HZ divides the rate. At any
	-- other rate the hold is one number, within the slack of what the rate asks for: which of two near ones depends
	-- on the rate the pace came from.
	local hz, slack = OceanConfig.RIPPLE_HZ, OceanConfig.RIPPLE_HOLD_SLACK
	local cases =
		{ { 60, 4 }, { 30, 2 }, { 120, 8 }, { 45, 3 }, { 59.94, 4 }, { 90, 6 }, { 165, 11 }, { 40 }, { 20 }, { 52 } }
	for _, case in cases do
		local rate, want = case[1], case[2]
		local world = warmed()
		local runs = holds(world, 1 / rate, 500, math.ceil(rate * 4))
		local least, most = spread(runs)
		check(#runs >= 10, ("%g frames a second: only %d ripple frames played"):format(rate, #runs))
		check(least == most, ("%g frames a second: held for %d to %d frames"):format(rate, least, most))
		check(
			math.abs(least - rate / hz) <= slack + 0.01 or least == 1,
			("%g frames a second: held for %d frames, where %.2f would keep the rate"):format(rate, least, rate / hz)
		)
		if want then
			check(least == want, ("%g frames a second: held for %d frames, not %d"):format(rate, least, want))
		end
	end
	-- every frame of the set is played, in order
	local world = warmed()
	local seen, count = {}, 0
	for _ = 1, 60 * 3 do
		world.frame(1 / 60)
		if not seen[world.override] then
			seen[world.override] = true
			count += 1
		end
	end
	check(count == OceanConfig.RIPPLE_FRAMES, count .. " different ripple frames in 3 s")
	-- one long frame changes nothing, nor do six in a row: the hold is the same before and after
	local hitched = warmed()
	local least, most = spread(holds(hitched, 1 / 60, 90, 240, 100))
	check(least == 4 and most == 4, ("a hitch: held for %d to %d frames"):format(least, most))
	for _ = 1, 6 do
		hitched.frame(1 / 20)
	end
	least, most = spread(holds(hitched, 1 / 60, 0, 240))
	check(least == 4 and most == 4, ("six slow frames: held for %d to %d frames"):format(least, most))
	-- a frame rate that really halves is followed within two seconds
	local dropped = warmed()
	holds(dropped, 1 / 60, 90, 60)
	least, most = spread(holds(dropped, 1 / 30, 60, 120))
	check(least == 2 and most == 2, ("from 60 to 30 a second: held for %d to %d frames"):format(least, most))
end)

-- With an older copy named, both through the same scenes, side by side: a camera swimming at 45 studs a second over
-- the sea and under it, within the tiles' script budget and with writes dear enough to put them over it.
local older = process.env.SE_SEA_BEFORE
if older and older ~= "" then
	local function play(source, level, height, cost)
		local world = newWorld({ source = source, quality = level, writeCost = cost })
		assert(world.start() == true)
		local stats = world.tiles.stats()
		local settle, frames = 30, 128
		local opening, pixels, drawn, placed, looks = 0, 0, 0, 0, 0
		world.onRender = function()
			if world.frames > settle and world.frames % 3 == 0 then
				local picture = world.picture()
				opening = math.max(opening, picture.opening)
				pixels = math.max(pixels, picture.pixels)
				drawn += picture.shown
				placed += picture.placed
				looks += 1
			end
		end
		for frame = 1, settle do
			swim(world, frame, 45, height)
			world.frame()
		end
		local calls, uv, made, blended = world.writes.calls, world.writes.uv, world.vector2s, stats.blended or 0
		local revealed = stats.revealed or 0
		local written, foam = {}, 0
		for frame = settle + 1, settle + frames do
			swim(world, frame, 45, height)
			world.frame()
			-- (the view pass's own writes count with the step's)
			table.insert(written, stats.written + (stats.revealed or 0) - revealed)
			revealed = stats.revealed or 0
			foam += stats.foam
		end
		table.sort(written)
		local sum = 0
		for _, count in written do
			sum += count
		end
		local count = world.count()
		return {
			written = sum / frames,
			p95 = written[math.ceil(frames * 0.95)],
			most = written[frames],
			calls = (world.writes.calls - calls) / frames,
			uv = (world.writes.uv - uv) / frames,
			vectors = (world.vector2s - made) / frames,
			blended = if stats.blended then (stats.blended - blended) / frames else 1365,
			foam = foam / frames,
			drawn = drawn / math.max(looks, 1),
			placed = placed / math.max(looks, 1),
			meshes = count.tiles + count.foams,
			opening = opening,
			pixels = pixels,
			slow = stats.slow,
		}
	end
	print("\nOceanTiles, " .. older .. " against " .. SOURCE)
	for _, cost in { 0, 1e-4 } do
		for level = 0, 3 do
			for _, height in { 9, -14 } do
				local a = play(older, level, height, cost)
				local b = play(SOURCE, level, height, cost)
				print(
					("level %d, %s the sea, %s (a turn every %d frames, then every %d)"):format(
						level,
						if height > 0 then "over" else "under",
						if cost == 0 then "within the script budget" else "over it",
						a.slow,
						b.slow
					)
				)
				for _, row in
					{
						{ "tiles written a frame", "written", "%.1f" },
						{ "  in the 95th frame of 100", "p95", "%d" },
						{ "  the most in a frame", "most", "%d" },
						{ "batch writes a frame", "calls", "%.1f" },
						{ "  of foam UVs", "uv", "%.2f" },
						{ "Vector2 made a frame", "vectors", "%.0f" },
						{ "field points blended a frame", "blended", "%.0f" },
						{ "foam tiles in use", "foam", "%.1f" },
						{ "tiles drawn", "drawn", "%.1f" },
						{ "  of those in place", "placed", "%.1f" },
						{ "meshes held", "meshes", "%d" },
						{ "widest crack between tiles, studs", "opening", "%.2f" },
						{ "  on a phone's screen, pixels", "pixels", "%.2f" },
					}
				do
					print(("  %-36s " .. row[3] .. " -> " .. row[3]):format(row[1], a[row[2]], b[row[2]]))
				end
			end
		end
	end
	-- (no exit here: run from tests/run.luau the specs after this one still have to run, and run.luau reports)
end

return { newWorld = newWorld, OceanConfig = OceanConfig, OceanField = OceanField }
