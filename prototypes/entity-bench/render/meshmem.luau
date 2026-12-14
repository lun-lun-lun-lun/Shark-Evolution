--!nocheck
-- Play-mode benchmark, run once in the Client datamodel by render.py (python render/render.py meshmem): what the
-- sea's EditableMesh tiles hold in memory and what writing them costs, against a skinned mesh posed by its bones.
--
-- Tiles are built the way the game's sea builds them (prototypes/water-bakeoff/src/client/Water/OceanTiles.luau,
-- buildTemplate and buildTile): a 9 x 9 grid, 128 triangles and one more for the bounding box, each tile a FixedSize
-- copy of one template with a MeshPart of its own. Memory is Roblox's own tags, read before and after: they carry
-- Studio itself, so only the differences mean anything. Results go to the player's BenchResult attribute as JSON.

local AssetService = game:GetService("AssetService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera

local QUADS = 8
local SIDE = QUADS + 1
local POINTS = SIDE * SIDE
local CELL = 8

local EYE = CFrame.lookAt(Vector3.new(0, 40, 0), Vector3.new(0, 0, -160))
camera.CameraType = Enum.CameraType.Scriptable
RunService:BindToRenderStep("BenchCamera", Enum.RenderPriority.Last.Value + 1, function()
	camera.CFrame = EYE
end)

local folder = Instance.new("Folder")
folder.Name = "MeshMem"
folder.Parent = workspace

local results = { steps = {}, writes = {}, notes = {} }

local function tags()
	local out = {}
	for _, tag in Enum.DeveloperMemoryTag:GetEnumItems() do
		local ok, mb = pcall(Stats.GetMemoryUsageMbForTag, Stats, tag)
		out[tag.Name] = if ok then mb else -1
	end
	out.Total = Stats:GetTotalMemoryUsageMb()
	return out
end

-- The tags settle a little after things are made or destroyed.
local function settle(seconds)
	task.wait(seconds or 2.5)
end

local last = nil
local function step(name, extra)
	settle()
	local now = tags()
	local row = { name = name, tags = {}, delta = {} }
	for key, mb in now do
		if mb > 0.005 then
			row.tags[key] = math.floor(mb * 100 + 0.5) / 100
		end
		if last then
			local d = mb - (last[key] or 0)
			if math.abs(d) >= 0.05 then
				row.delta[key] = math.floor(d * 100 + 0.5) / 100
			end
		end
	end
	if extra then
		for key, value in extra do
			row[key] = value
		end
	end
	last = now
	table.insert(results.steps, row)
	player:SetAttribute("BenchProgress", name)
end

local function buildTemplate(options)
	local mesh = AssetService:CreateEditableMesh(options)
	local vertexIds, colourIds, normalIds, uvIds = table.create(POINTS), table.create(POINTS), table.create(POINTS), table.create(POINTS)
	local n = 0
	for j = 0, QUADS do
		for i = 0, QUADS do
			n += 1
			vertexIds[n] = mesh:AddVertex(Vector3.new((i - QUADS / 2) * CELL, 0, (j - QUADS / 2) * CELL))
			colourIds[n] = mesh:AddColor(Color3.new(1, 1, 1), 1)
			normalIds[n] = mesh:AddNormal(Vector3.yAxis)
			uvIds[n] = mesh:AddUV(Vector2.new(i / QUADS, j / QUADS))
		end
	end
	local function triangle(a, b, c)
		local face = mesh:AddTriangle(vertexIds[a], vertexIds[b], vertexIds[c])
		mesh:SetFaceColors(face, { colourIds[a], colourIds[b], colourIds[c] })
		mesh:SetFaceNormals(face, { normalIds[a], normalIds[b], normalIds[c] })
		mesh:SetFaceUVs(face, { uvIds[a], uvIds[b], uvIds[c] })
	end
	for j = 0, QUADS - 1 do
		for i = 0, QUADS - 1 do
			local a = j * SIDE + i + 1
			local b = a + 1
			local c = a + SIDE
			local d = c + 1
			triangle(a, c, b)
			triangle(b, c, d)
		end
	end
	-- the bounding-box triangle the game's tiles carry
	local half = QUADS * CELL / 2
	local corner = mesh:AddVertex(Vector3.new(-half, -24, -half))
	local opposite = mesh:AddVertex(Vector3.new(half, 24, half))
	local middle = mesh:AddVertex(Vector3.zero)
	mesh:AddTriangle(corner, middle, opposite)
	return mesh, vertexIds, colourIds, normalIds
end

local function place(part, index)
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
	part.Material = Enum.Material.SmoothPlastic
	part.Color = Color3.fromRGB(40, 120, 150)
	local across = 16
	local x = ((index - 1) % across - across / 2) * QUADS * CELL
	local z = -((index - 1) // across) * QUADS * CELL - 40
	part.CFrame = CFrame.new(x, 0, z)
	part.Parent = folder
end

-- N tiles as the game makes them: each a copy of the template with a MeshPart of its own.
local function tilesOwn(count, fixed)
	local template, vertexIds, colourIds, normalIds = buildTemplate()
	local made = {}
	local failed = nil
	for index = 1, count do
		local ok, mesh = pcall(function()
			return AssetService:CreateEditableMeshAsync(Content.fromObject(template), if fixed then { FixedSize = true } else nil)
		end)
		if not ok or not mesh then
			failed = string.format("tile %d: %s", index, tostring(mesh))
			break
		end
		local okPart, part = pcall(function()
			return AssetService:CreateMeshPartAsync(Content.fromObject(mesh))
		end)
		if not okPart or not part then
			mesh:Destroy()
			failed = string.format("part %d: %s", index, tostring(part))
			break
		end
		place(part, index)
		table.insert(made, { mesh = mesh, part = part })
		if index % 40 == 0 then
			task.wait()
		end
	end
	template:Destroy()
	return made, failed, vertexIds, colourIds, normalIds
end

-- N MeshParts sharing ONE EditableMesh (clones of the first part): what the tiles would hold if they could share.
local function tilesShared(count)
	local template = buildTemplate()
	local mesh = AssetService:CreateEditableMeshAsync(Content.fromObject(template), { FixedSize = true })
	template:Destroy()
	local first = AssetService:CreateMeshPartAsync(Content.fromObject(mesh))
	local made = {}
	for index = 1, count do
		local part = if index == 1 then first else first:Clone()
		place(part, index)
		table.insert(made, { part = part })
	end
	made[1].mesh = mesh
	return made
end

local function clear(made)
	for _, tile in made do
		tile.part:Destroy()
		if tile.mesh then
			tile.mesh:Destroy()
		end
	end
end

local function pct(list, p)
	if #list == 0 then
		return nil
	end
	local sorted = table.clone(list)
	table.sort(sorted)
	return sorted[math.clamp(math.ceil(p * #sorted), 1, #sorted)]
end

-- Writes `perFrame` of the tiles each frame, `what` of each, and times the frame and the script.
local function writeCost(name, made, vertexIds, colourIds, normalIds, perFrame, what)
	local positions = table.create(POINTS, Vector3.zero)
	local normals = table.create(POINTS, Vector3.yAxis)
	local colours = table.create(POINTS, Color3.new())
	local frames, scripts = {}, {}
	local measuring = false
	local lastClock = os.clock()
	local cursor = 0
	local conn = RunService.PreRender:Connect(function()
		local now = os.clock()
		local dt = now - lastClock
		lastClock = now
		local t0 = os.clock()
		for _ = 1, perFrame do
			cursor = cursor % #made + 1
			local tile = made[cursor]
			local n = 0
			for j = 0, QUADS do
				for i = 0, QUADS do
					n += 1
					local h = math.sin(now * 2 + i * 0.7 + cursor) * 2 + math.cos(now * 1.3 + j * 0.9) * 1.5
					positions[n] = Vector3.new((i - QUADS / 2) * CELL, h, (j - QUADS / 2) * CELL)
					normals[n] = Vector3.new(0.1 * math.cos(now + i), 0.98, 0.1 * math.sin(now + j))
					colours[n] = Color3.new(0.1, 0.4 + 0.02 * h, 0.6)
				end
			end
			if what.positions then
				tile.mesh:BatchSetValues(vertexIds, positions)
			end
			if what.normals then
				tile.mesh:BatchSetValues(normalIds, normals)
			end
			if what.colours then
				tile.mesh:BatchSetValues(colourIds, colours)
			end
		end
		local spent = os.clock() - t0
		if measuring then
			table.insert(frames, dt * 1000)
			table.insert(scripts, spent * 1000)
		end
	end)
	task.wait(1.5)
	measuring = true
	task.wait(4)
	measuring = false
	conn:Disconnect()
	table.insert(results.writes, {
		name = name,
		tilesAFrame = perFrame,
		frames = #frames,
		frameP50 = pct(frames, 0.5),
		frameP95 = pct(frames, 0.95),
		scriptP50 = pct(scripts, 0.5),
		scriptP95 = pct(scripts, 0.95),
	})
	player:SetAttribute("BenchProgress", name)
end

-- A skinned grid posed by its bones, as the game's swell patch is: SIDE x SIDE bones, one a vertex, one mesh.
local function bonePatch(side)
	local mesh = AssetService:CreateEditableMesh({ SkinningEnabled = true })
	local points = side * side
	local vertexIds = table.create(points)
	local boneIds = table.create(points)
	local quads = side - 1
	local n = 0
	for j = 0, quads do
		for i = 0, quads do
			n += 1
			local at = Vector3.new((i - quads / 2) * CELL, 0, (j - quads / 2) * CELL)
			vertexIds[n] = mesh:AddVertex(at)
			boneIds[n] = mesh:AddBone({ Name = "B" .. n, CFrame = CFrame.new(at), Virtual = false })
			mesh:SetVertexBones(vertexIds[n], { boneIds[n] })
			mesh:SetVertexBoneWeights(vertexIds[n], { 1 })
		end
	end
	for j = 0, quads - 1 do
		for i = 0, quads - 1 do
			local a = j * side + i + 1
			local b = a + 1
			local c = a + side
			local d = c + 1
			mesh:AddTriangle(vertexIds[a], vertexIds[c], vertexIds[b])
			mesh:AddTriangle(vertexIds[b], vertexIds[c], vertexIds[d])
		end
	end
	local part = AssetService:CreateMeshPartAsync(Content.fromObject(mesh))
	local bones = table.create(points)
	n = 0
	for j = 0, quads do
		for i = 0, quads do
			n += 1
			local bone = Instance.new("Bone")
			bone.Name = "B" .. n
			bone.CFrame = CFrame.new((i - quads / 2) * CELL, 0, (j - quads / 2) * CELL)
			bone.Parent = part
			bones[n] = bone
		end
	end
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
	part.Material = Enum.Material.SmoothPlastic
	part.Color = Color3.fromRGB(40, 120, 150)
	part.CFrame = CFrame.new(0, 0, -160)
	part.Parent = folder
	return mesh, part, bones
end

local function boneCost(name, bones, side)
	local frames, scripts = {}, {}
	local measuring = false
	local lastClock = os.clock()
	local quads = side - 1
	local conn = RunService.PreRender:Connect(function()
		local now = os.clock()
		local dt = now - lastClock
		lastClock = now
		local t0 = os.clock()
		local n = 0
		for j = 0, quads do
			for i = 0, quads do
				n += 1
				local h = math.sin(now * 2 + i * 0.7) * 2 + math.cos(now * 1.3 + j * 0.9) * 1.5
				bones[n].Transform = CFrame.new(0, h, 0)
			end
		end
		local spent = os.clock() - t0
		if measuring then
			table.insert(frames, dt * 1000)
			table.insert(scripts, spent * 1000)
		end
	end)
	task.wait(1.5)
	measuring = true
	task.wait(4)
	measuring = false
	conn:Disconnect()
	table.insert(results.writes, {
		name = name,
		bones = #bones,
		frames = #frames,
		frameP50 = pct(frames, 0.5),
		frameP95 = pct(frames, 0.95),
		scriptP50 = pct(scripts, 0.5),
		scriptP95 = pct(scripts, 0.95),
	})
	player:SetAttribute("BenchProgress", name)
end

task.spawn(function()
	local ok, err = pcall(function()
		step("start")
		step("start again (noise)")

		-- 1. The game's pool: 240 FixedSize tiles, each its own mesh.
		local made, failed, vertexIds, colourIds, normalIds = tilesOwn(240, true)
		step("240 tiles, FixedSize, a mesh each", { made = #made, failed = failed, triangles = #made * 129 })

		-- What writing them costs: nothing written, then 10 and 40 tiles a frame, by what's written.
		writeCost("no writes (240 tiles drawn)", made, vertexIds, colourIds, normalIds, 0, {})
		for _, perFrame in { 10, 40 } do
			writeCost("positions", made, vertexIds, colourIds, normalIds, perFrame, { positions = true })
			writeCost("positions + normals", made, vertexIds, colourIds, normalIds, perFrame, { positions = true, normals = true })
			writeCost("positions + normals + colours", made, vertexIds, colourIds, normalIds, perFrame, { positions = true, normals = true, colours = true })
			writeCost("colours only", made, vertexIds, colourIds, normalIds, perFrame, { colours = true })
		end
		step("after writing them")
		clear(made)
		step("240 tiles destroyed")

		-- 2. Fewer tiles: 86 (what the lowest quality level needs) and 120.
		made, failed = tilesOwn(86, true)
		step("86 tiles, FixedSize", { made = #made, failed = failed })
		clear(made)
		step("86 tiles destroyed")

		-- 3. Without FixedSize: said to be charged for a mesh's full capacity.
		made, failed = tilesOwn(40, false)
		step("40 tiles, not FixedSize", { made = #made, failed = failed })
		clear(made)
		step("40 not-FixedSize tiles destroyed")

		-- 4. 240 MeshParts sharing one mesh.
		made = tilesShared(240)
		step("240 parts sharing one FixedSize mesh", { made = #made })
		clear(made)
		step("shared tiles destroyed")

		-- 5. How many FixedSize tiles fit the budget at all.
		made, failed = tilesOwn(1200, true)
		step("as many FixedSize tiles as fit, up to 1200", { made = #made, failed = failed, triangles = #made * 129 })
		clear(made)
		step("those destroyed")

		-- 6. Skinned grids posed by bones: 13 x 13 (the swell patch's 169) and 33 x 33 (1,089).
		for _, side in { 13, 33 } do
			local mesh, part, bones = bonePatch(side)
			step(string.format("bone grid %d x %d (%d bones)", side, side, #bones), { bones = #bones })
			boneCost(string.format("bone grid %d x %d, every bone a frame", side, side), bones, side)
			part:Destroy()
			mesh:Destroy()
			step(string.format("bone grid %d x %d destroyed", side, side))
		end
	end)
	results.error = if ok then nil else tostring(err)
	results.done = true
	player:SetAttribute("BenchResult", HttpService:JSONEncode(results))
end)

return "started: mesh memory"
