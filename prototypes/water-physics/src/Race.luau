--!strict
--!native
-- The water-drawing race (see ../README.md): one flowing-water simulation (the bake-off's Flow) in a 96-stud tank,
-- drawn each frame by one method at a time: bones in tiles of the game's swell patch, one EditableMesh, a part per
-- cell (see-through or opaque), or Terrain water written as voxels. The tank has a deep pool fed by the sea at one
-- end, a beach, a sill and a basin behind it; craters are dug in the pool every 0.8 s and two surges pour the sea
-- over the sill, so every method draws water filling spaces. Each variant runs the same 5.8 s of simulation at a
-- fixed 1/60 s step and records frame time, the sim's and the drawing's script time, and the engine's stats, then
-- holds still for race.py's screenshot. Results go to the player's RaceResult attribute as JSON.

local AssetService = game:GetService("AssetService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")
local Workspace = game:GetService("Workspace")

local Flow = require(ReplicatedStorage:WaitForChild("WaterPhysics"):WaitForChild("Flow"))

local player = Players.LocalPlayer
local camera = Workspace.CurrentCamera

local HALF = 48
local DT = 1 / 60
local WARM_STEPS = 48
local MEASURED_STEPS = 300
local WET = 0.05
local WATER_COLOUR = Color3.fromRGB(67, 154, 248)
local SEE_THROUGH = 0.5
local EYE = CFrame.lookAt(Vector3.new(-4, 40, -80), Vector3.new(2, -6, 10))
-- The flow sequence's camera: lower, from the pool's side, so craters and the flood over the sill show.
local CLOSE_EYE = CFrame.lookAt(Vector3.new(-62, 22, -58), Vector3.new(2, -3, 6))
local eye = EYE

-- The tank's ground: a pool 8 studs deep fed by the sea along x = −48, a beach rising to 2 studs, a sill at 2.5
-- and a basin at 0.3 behind it, then a wall.
local function groundAt(x: number): number
	local u = x + HALF
	if u < 36 then
		return -8
	elseif u < 60 then
		return -8 + 10 * (u - 36) / 24
	elseif u < 64 then
		return 2.5
	elseif u < 88 then
		return 0.3
	end
	return 8
end

local folder = Instance.new("Folder")
folder.Name = "WaterRace"
folder.Parent = Workspace

local function block(size: Vector3, position: Vector3, colour: Color3, material: Enum.Material): Part
	local part = Instance.new("Part")
	part.Size = size
	part.Position = position
	part.Color = colour
	part.Material = material
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.Parent = folder
	return part
end

-- The ground's parts: the slope as 2-stud steps under the simulation's ramp.
local SAND = Color3.fromRGB(214, 196, 150)
local ROCK = Color3.fromRGB(110, 110, 118)
block(Vector3.new(36, 4, 96), Vector3.new(-HALF + 18, -10, 0), SAND, Enum.Material.Sand)
for step = 0, 11 do
	local u0 = 36 + step * 2
	local top = groundAt(u0 + 1 - HALF)
	block(Vector3.new(2, top + 12, 96), Vector3.new(u0 + 1 - HALF, (top - 12) / 2, 0), SAND, Enum.Material.Sand)
end
block(Vector3.new(4, 14.5, 96), Vector3.new(62 - HALF, 2.5 - 7.25, 0), ROCK, Enum.Material.Slate)
block(Vector3.new(24, 12.3, 96), Vector3.new(76 - HALF, 0.3 - 6.15, 0), SAND, Enum.Material.Sand)
block(Vector3.new(8, 20, 96), Vector3.new(92 - HALF, -2, 0), ROCK, Enum.Material.Slate)
block(Vector3.new(96, 18, 2), Vector3.new(0, -4, -HALF - 1), ROCK, Enum.Material.Slate)
block(Vector3.new(96, 18, 2), Vector3.new(0, -4, HALF + 1), ROCK, Enum.Material.Slate)

camera.CameraType = Enum.CameraType.Scriptable
RunService:BindToRenderStep("RaceCamera", Enum.RenderPriority.Last.Value + 1, function()
	camera.CFrame = eye
end)

-- The simulation, `cells` across, and the grid of points the mesh methods draw: one at each corner of a cell.
type Sim = {
	field: Flow.Field,
	cells: number,
	cell: number,
	points: number,
	pointX: { number },
	pointZ: { number },
	pointY: { number },
}

local function newSim(cells: number): Sim
	local cell = 2 * HALF / cells
	local field = Flow.new(cells, cell, -HALF + cell / 2, -HALF + cell / 2)
	for j = 0, cells - 1 do
		for k = 0, cells - 1 do
			local i = j * cells + k + 1
			local g = groundAt(field.originX + k * cell)
			field.ground[i] = g
			field.land[i] = g > 0
			field.sea[i] = k == 0
		end
	end
	Flow.fill(field, 0)
	local points = cells + 1
	local pointX, pointZ = table.create(points * points, 0), table.create(points * points, 0)
	for j = 0, points - 1 do
		for i = 0, points - 1 do
			pointX[j * points + i + 1] = -HALF + i * cell
			pointZ[j * points + i + 1] = -HALF + j * cell
		end
	end
	return {
		field = field,
		cells = cells,
		cell = cell,
		points = points,
		pointX = pointX,
		pointZ = pointZ,
		pointY = table.create(points * points, 0),
	}
end

-- The sea's level at the tank's open end: a small swell and two surges.
local function seaLevel(t: number): number
	local a = (t - 2) / 1.2
	local b = (t - 4.6) / 1.2
	return 0.5 * math.sin(t * math.pi / 2) + 4.5 * math.exp(-a * a) + 4.5 * math.exp(-b * b)
end

local function stepSim(sim: Sim, step: number)
	local field = sim.field
	local t = step * DT
	local level = seaLevel(t)
	for j = 0, sim.cells - 1 do
		field.seaLevel[j * sim.cells + 1] = level
	end
	-- A crater every 0.8 s somewhere in the pool, from a fixed sequence.
	if step % 48 == 24 then
		local n = step // 48
		local x = -HALF + 8 + (n * 37 % 22)
		local z = -30 + (n * 53 % 60)
		Flow.dent(field, x, z, 4 + n % 3, 3.5)
	end
	Flow.step(field, DT)
end

-- Each point's height: the water surface over the cells round it where they're wet, or just under the ground where
-- they're dry, so the mesh dips under the beach at the waterline.
local function samplePoints(sim: Sim)
	local field = sim.field
	local n = sim.cells
	local points = sim.points
	local depth = field.depth
	local ground = field.ground
	local pointY = sim.pointY
	for j = 0, points - 1 do
		local j0 = math.clamp(j - 1, 0, n - 1)
		local j1 = math.clamp(j, 0, n - 1)
		for i = 0, points - 1 do
			local i0 = math.clamp(i - 1, 0, n - 1)
			local i1 = math.clamp(i, 0, n - 1)
			local sum, wet = 0, 0
			local a = j0 * n + i0 + 1
			local b = j0 * n + i1 + 1
			local c = j1 * n + i0 + 1
			local d = j1 * n + i1 + 1
			if depth[a] > WET then
				sum += ground[a] + depth[a]
				wet += 1
			end
			if depth[b] > WET then
				sum += ground[b] + depth[b]
				wet += 1
			end
			if depth[c] > WET then
				sum += ground[c] + depth[c]
				wet += 1
			end
			if depth[d] > WET then
				sum += ground[d] + depth[d]
				wet += 1
			end
			local index = j * points + i + 1
			if wet > 0 then
				pointY[index] = sum / wet
			else
				pointY[index] = math.min(ground[a], ground[b], ground[c], ground[d]) - 0.5
			end
		end
	end
end

-- A drawing method: built for a sim, updated every frame, torn down after.
type Method = {
	update: (Sim) -> (),
	destroy: () -> (),
	note: string?,
	points: boolean, -- whether it draws the corner points (samplePoints) rather than the cells
}

local function prepare(part: BasePart, transparency: number)
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Material = Enum.Material.SmoothPlastic
	part.Color = WATER_COLOUR
	part.Transparency = transparency
end

-- Bones: tiles of the swell patch (13 × 13 bones), scaled so their bones sit `spacing` studs apart, each bone lifted
-- to its point's height every frame.
local function bonesMethod(sim: Sim, spacing: number): Method
	local template = ReplicatedStorage:WaitForChild("WaterPatch") :: Model
	local tileSpan = 12 * spacing
	local tiles = math.max(1, math.round(2 * HALF / tileSpan))
	local models: { Model } = {}
	local bones: { Bone } = {}
	local ups: { Vector3 } = {}
	local pointOf: { number } = {}
	for tj = 0, tiles - 1 do
		for ti = 0, tiles - 1 do
			local model = template:Clone()
			local bottom = model:FindFirstChild("WaterBottom", true)
			if bottom then
				bottom:Destroy()
			end
			model:ScaleTo(tileSpan / 384)
			local top = model:FindFirstChild("WaterTop", true) :: MeshPart
			for _, d in model:GetDescendants() do
				if d:IsA("BasePart") then
					prepare(d, if d == top then SEE_THROUGH else 1)
					for _, c in d:GetChildren() do
						if c:IsA("SurfaceAppearance") then
							c:Destroy()
						end
					end
				end
			end
			local centre = Vector3.new(-HALF + (ti + 0.5) * tileSpan, 0, -HALF + (tj + 0.5) * tileSpan)
			model:PivotTo(model:GetPivot() + (centre - top.Position))
			model.Parent = folder
			table.insert(models, model)
			for _, d in model:GetDescendants() do
				if d:IsA("Bone") and d.Name ~= "Root" then
					local p = d.WorldPosition
					local i = math.round((p.X + HALF) / sim.cell)
					local j = math.round((p.Z + HALF) / sim.cell)
					if i >= 0 and i < sim.points and j >= 0 and j < sim.points then
						table.insert(bones, d)
						table.insert(ups, d.WorldCFrame.Rotation:VectorToObjectSpace(Vector3.yAxis))
						table.insert(pointOf, j * sim.points + i + 1)
					end
				end
			end
		end
	end
	return {
		note = ("%d tiles, %d bones %g studs apart"):format(tiles * tiles, #bones, spacing),
		points = true,
		update = function(s: Sim)
			local pointY = s.pointY
			for b = 1, #bones do
				bones[b].Transform = CFrame.new(ups[b] * pointY[pointOf[b]])
			end
		end,
		destroy = function()
			for _, model in models do
				model:Destroy()
			end
		end,
	}
end

-- One EditableMesh with a vertex at every point, moved each frame with one BatchSetValues (or one SetPosition per
-- vertex).
local function editableMethod(sim: Sim, batched: boolean, transparency: number?): Method
	local mesh = AssetService:CreateEditableMesh()
	local points = sim.points
	local ids: { number } = table.create(points * points, 0)
	local positions: { Vector3 } = table.create(points * points, Vector3.zero)
	for index = 1, points * points do
		ids[index] = mesh:AddVertex(Vector3.new(sim.pointX[index], 0, sim.pointZ[index]))
	end
	for j = 0, points - 2 do
		for i = 0, points - 2 do
			local a = ids[j * points + i + 1]
			local b = ids[j * points + i + 2]
			local c = ids[(j + 1) * points + i + 1]
			local d = ids[(j + 1) * points + i + 2]
			mesh:AddTriangle(a, c, b)
			mesh:AddTriangle(b, c, d)
		end
	end
	-- Two corners high and low, so the part's bounds hold every height the water reaches.
	mesh:SetPosition(ids[1], Vector3.new(-HALF, -12, -HALF))
	mesh:SetPosition(ids[points * points], Vector3.new(HALF, 12, HALF))
	local part = AssetService:CreateMeshPartAsync(Content.fromObject(mesh))
	prepare(part, transparency or SEE_THROUGH)
	part.CFrame = CFrame.new(0, 0, 0)
	part.Parent = folder
	return {
		note = ("%d vertices, %d triangles, part %s"):format(
			points * points,
			2 * (points - 1) ^ 2,
			tostring(part.Size)
		),
		points = true,
		update = function(s: Sim)
			local pointX, pointY, pointZ = s.pointX, s.pointY, s.pointZ
			if batched then
				for index = 1, points * points do
					positions[index] = Vector3.new(pointX[index], pointY[index], pointZ[index])
				end
				mesh:BatchSetValues(ids, positions)
			else
				for index = 1, points * points do
					mesh:SetPosition(ids[index], Vector3.new(pointX[index], pointY[index], pointZ[index]))
				end
			end
		end,
		destroy = function()
			part:Destroy()
			mesh:Destroy()
		end,
	}
end

-- A part per cell, lifted to the cell's water surface, hidden where it's dry; all moved with one BulkMoveTo.
local function partsMethod(sim: Sim, transparency: number): Method
	local n = sim.cells
	local cell = sim.cell
	local field = sim.field
	local parts: { BasePart } = table.create(n * n)
	local cframes: { CFrame } = table.create(n * n, CFrame.identity)
	local shown: { boolean } = table.create(n * n, true)
	for i = 1, n * n do
		local part = Instance.new("Part")
		part.Size = Vector3.new(cell, 0.4, cell)
		part.TopSurface = Enum.SurfaceType.Smooth
		part.BottomSurface = Enum.SurfaceType.Smooth
		prepare(part, transparency)
		part.Parent = folder
		parts[i] = part
	end
	return {
		note = ("%d parts"):format(n * n),
		points = false,
		update = function()
			local depth = field.depth
			local ground = field.ground
			for j = 0, n - 1 do
				local z = field.originZ + j * cell
				for k = 0, n - 1 do
					local i = j * n + k + 1
					local wet = depth[i] > WET
					if wet ~= shown[i] then
						shown[i] = wet
						parts[i].LocalTransparencyModifier = if wet then 0 else 1
					end
					cframes[i] = CFrame.new(field.originX + k * cell, ground[i] + depth[i] - 0.2, z)
				end
			end
			Workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)
		end,
		destroy = function()
			for _, part in parts do
				part:Destroy()
			end
		end,
	}
end

-- Terrain water: the tank's region written as 4-stud voxels, each filled to the water surface over it, every
-- `every` frames.
local function terrainMethod(sim: Sim, every: number): Method
	local terrain = Workspace.Terrain
	local region = Region3.new(Vector3.new(-HALF, -12, -HALF), Vector3.new(HALF, 8, HALF)):ExpandToGrid(4)
	local size = region.Size / 4
	local nx, ny, nz = math.round(size.X), math.round(size.Y), math.round(size.Z)
	local materials: { { { Enum.Material } } } = {}
	local occupancies: { { { number } } } = {}
	for x = 1, nx do
		materials[x] = {}
		occupancies[x] = {}
		for y = 1, ny do
			materials[x][y] = table.create(nz, Enum.Material.Air)
			occupancies[x][y] = table.create(nz, 0)
		end
	end
	local bottom = region.CFrame.Position.Y - region.Size.Y / 2
	local left = region.CFrame.Position.X - region.Size.X / 2
	local near = region.CFrame.Position.Z - region.Size.Z / 2
	local field = sim.field
	local n = sim.cells
	local frame = 0
	return {
		note = ("%d × %d × %d voxels every %d frame%s"):format(nx, ny, nz, every, if every == 1 then "" else "s"),
		points = false,
		update = function()
			frame += 1
			if frame % every ~= 0 then
				return
			end
			local depth = field.depth
			local ground = field.ground
			for x = 1, nx do
				local k = math.clamp(math.floor((left + (x - 0.5) * 4 - field.originX) / sim.cell + 0.5), 0, n - 1)
				for z = 1, nz do
					local j = math.clamp(math.floor((near + (z - 0.5) * 4 - field.originZ) / sim.cell + 0.5), 0, n - 1)
					local i = j * n + k + 1
					local surface = if depth[i] > WET then ground[i] + depth[i] else -math.huge
					for y = 1, ny do
						local y0 = bottom + (y - 1) * 4
						local fill = math.clamp((surface - y0) / 4, 0, 1)
						occupancies[x][y][z] = fill
						materials[x][y][z] = if fill > 0 then Enum.Material.Water else Enum.Material.Air
					end
				end
			end
			terrain:WriteVoxels(region, 4, materials, occupancies)
		end,
		destroy = function()
			terrain:Clear()
		end,
	}
end

local function stat(name: string): number?
	local ok, value = pcall(function()
		return (Stats :: any)[name]
	end)
	return if ok then value else nil
end

local function memory(tag: Enum.DeveloperMemoryTag): number?
	local ok, value = pcall(function()
		return Stats:GetMemoryUsageMbForTag(tag)
	end)
	return if ok then value else nil
end

local function pct(list: { number }, p: number): number?
	if #list == 0 then
		return nil
	end
	local sorted = table.clone(list)
	table.sort(sorted)
	return sorted[math.clamp(math.ceil(p * #sorted), 1, #sorted)]
end

local results: { [string]: any } = { variants = {} }

local function waitForShot(name: string)
	player:SetAttribute("RaceShot", "")
	player:SetAttribute("RaceProgress", name .. "|shoot")
	local deadline = os.clock() + 20
	while player:GetAttribute("RaceShot") ~= name and os.clock() < deadline do
		task.wait(0.1)
	end
end

-- One variant: build its method, run the simulation, measure, and hold for a screenshot at the end, and also at
-- each step in `shotsAt` (those holds pause the simulation, so a variant with them isn't for timing).
local function run(name: string, cells: number, build: ((Sim) -> Method)?, shotsAt: { number }?)
	player:SetAttribute("RaceProgress", name)
	local sim = newSim(cells)
	local ok, method = true, nil :: Method?
	if build then
		ok, method = pcall(build, sim)
		if not ok then
			table.insert(results.variants, { name = name, error = tostring(method) })
			return
		end
	end
	local frames, sims, draws = {}, {}, {}
	local cpu, gpu, calls, tris = {}, {}, {}, {}
	local step = 0
	local last = os.clock()
	local done = false
	local hold = false
	local finished = false
	local shotIndex = 1
	local pauseAt = if shotsAt then shotsAt[1] else nil
	local connection = RunService.PreRender:Connect(function()
		local now = os.clock()
		local dt = now - last
		last = now
		if done or hold then
			return
		end
		step += 1
		local t0 = os.clock()
		stepSim(sim, step)
		local t1 = os.clock()
		if method then
			if method.points then
				samplePoints(sim)
			end
			method.update(sim)
		end
		local t2 = os.clock()
		if step > WARM_STEPS then
			table.insert(frames, dt * 1000)
			table.insert(sims, (t1 - t0) * 1000)
			table.insert(draws, (t2 - t1) * 1000)
			local c, g, d, tr =
				stat("RenderCPUFrameTime"),
				stat("RenderGPUFrameTime"),
				stat("SceneDrawcallCount"),
				stat("SceneTriangleCount")
			if c then
				table.insert(cpu, c)
			end
			if g then
				table.insert(gpu, g)
			end
			if d then
				table.insert(calls, d)
			end
			if tr then
				table.insert(tris, tr)
			end
		end
		if step == pauseAt then
			hold = true
		end
		if step >= WARM_STEPS + MEASURED_STEPS then
			hold = true
			finished = true
		end
	end)
	while true do
		while not hold do
			task.wait()
		end
		if finished then
			break
		end
		waitForShot(("%s at %.1f s"):format(name, step * DT))
		shotIndex += 1
		pauseAt = if shotsAt then shotsAt[shotIndex] else nil
		hold = false
	end
	local entry = {
		name = name,
		cells = cells,
		note = if method then method.note else nil,
		frames = #frames,
		frameP50 = pct(frames, 0.5),
		frameP95 = pct(frames, 0.95),
		frameP99 = pct(frames, 0.99),
		simP50 = pct(sims, 0.5),
		simP95 = pct(sims, 0.95),
		drawP50 = pct(draws, 0.5),
		drawP95 = pct(draws, 0.95),
		renderCpuP50 = pct(cpu, 0.5),
		renderGpuP50 = pct(gpu, 0.5),
		drawCalls = pct(calls, 0.5),
		triangles = pct(tris, 0.5),
		memoryInstancesMb = memory(Enum.DeveloperMemoryTag.Instances),
		memoryMeshesMb = memory(Enum.DeveloperMemoryTag.GraphicsMeshParts),
		memoryTerrainMb = memory(Enum.DeveloperMemoryTag.GraphicsTerrain),
		memoryVoxelsMb = memory(Enum.DeveloperMemoryTag.TerrainVoxels),
		memoryTotalMb = Stats:GetTotalMemoryUsageMb(),
		volume = Flow.volume(sim.field),
	}
	table.insert(results.variants, entry)
	task.wait(0.3)
	waitForShot(("%s at %.1f s"):format(name, step * DT))
	done = true
	connection:Disconnect()
	if method then
		method.destroy()
	end
	task.wait(0.5)
end

local Race = {}

-- Runs every variant, or with only = "sequence" just the flow sequence, opaque so its shading shows the craters and
-- the flood, from a lower camera.
function Race.start(only: string?)
	task.spawn(function()
		local ok, err = pcall(function()
			if only == "sequence" then
				eye = CLOSE_EYE
				run("sequence, EditableMesh, opaque", 48, function(sim)
					return editableMethod(sim, true, 0)
				end, { 40, 66, 100, 118, 132, 150, 170, 190, 240, 300 })
				return
			end
			run("none", 48, nil)
			run("bones, 1 patch (8-stud bones)", 48, function(sim)
				return bonesMethod(sim, 8)
			end)
			run("bones, 16 tiles (2-stud bones)", 48, function(sim)
				return bonesMethod(sim, 2)
			end)
			run("EditableMesh, batched", 48, function(sim)
				return editableMethod(sim, true)
			end)
			run("EditableMesh, per vertex", 48, function(sim)
				return editableMethod(sim, false)
			end)
			run("parts, see-through", 48, function(sim)
				return partsMethod(sim, SEE_THROUGH)
			end)
			run("parts, opaque", 48, function(sim)
				return partsMethod(sim, 0)
			end)
			run("Terrain voxels, every frame", 48, function(sim)
				return terrainMethod(sim, 1)
			end)
			run("Terrain voxels, every 4th frame", 48, function(sim)
				return terrainMethod(sim, 4)
			end)
			-- The same tank at twice the resolution: 1-stud cells.
			run("none, 1-stud", 96, nil)
			run("bones, 64 tiles (1-stud bones)", 96, function(sim)
				return bonesMethod(sim, 1)
			end)
			run("EditableMesh, batched, 1-stud", 96, function(sim)
				return editableMethod(sim, true)
			end)
			run("parts, see-through, 1-stud", 96, function(sim)
				return partsMethod(sim, SEE_THROUGH)
			end)
			run("parts, opaque, 1-stud", 96, function(sim)
				return partsMethod(sim, 0)
			end)
			-- Not timed: the flow as it goes, from craters in the pool through the first surge filling the basin.
			run("sequence, EditableMesh", 48, function(sim)
				return editableMethod(sim, true)
			end, { 66, 100, 118, 132, 150, 190, 300 })
		end)
		results.error = if ok then nil else tostring(err)
		results.done = true
		player:SetAttribute("RaceProgress", "done")
		player:SetAttribute("RaceResult", HttpService:JSONEncode(results))
	end)
	return "started"
end

return Race
