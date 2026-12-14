--!nocheck
-- Play-mode benchmark, run once in the Client datamodel by render.py (python render/render.py crowd): the game's fish
-- drawn two ways, moving in view of a fixed camera.
--
--   parts   one pooled, anchored MeshPart a fish, all moved by one workspace:BulkMoveTo a frame (the game's way)
--   bones   one skinned MeshPart a school, a bone a fish, each fish posed by its bone's Transform. The school's mesh
--           is an EditableMesh made here at run time from the species' own mesh, K copies of it, each copy's vertices
--           weighted wholly to one bone; schools of a species are clones of one part, so they share one mesh.
--
-- Both work out the same CFrame for every fish every frame, so the difference is what it costs to hand it to the
-- engine and what the engine then does with it. Each variant settles 1.5 s and is measured for 4 s: frame time, the
-- script's own time, draw calls and triangles, and Roblox's memory tags before and after (they carry Studio itself,
-- so only differences mean anything). Results go to the player's BenchResult attribute as JSON.

local AssetService = game:GetService("AssetService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera

-- The rigid imports' asset ids, from the place's FishMeshes (2026-11-21).
local MESHES = {
	{ "sardine", "rbxassetid://120794037444061", "rbxassetid://131300887248986" },
	{ "reef-fish", "rbxassetid://113613214474858", "rbxassetid://77468686870260" },
	{ "tuna", "rbxassetid://77051684213270", "rbxassetid://139509620587998" },
}

local EYE = CFrame.lookAt(Vector3.new(0, -40, 0), Vector3.new(0, -40, -100))
camera.CameraType = Enum.CameraType.Scriptable
RunService:BindToRenderStep("BenchCamera", Enum.RenderPriority.Last.Value + 1, function()
	camera.CFrame = EYE
end)

local folder = Instance.new("Folder")
folder.Name = "CrowdBench"
folder.Parent = workspace

local results = { variants = {}, meshes = {}, notes = {} }

local function note(text)
	table.insert(results.notes, text)
	player:SetAttribute("BenchProgress", text)
end

local function tags()
	local out = {}
	for _, tag in Enum.DeveloperMemoryTag:GetEnumItems() do
		local ok, mb = pcall(Stats.GetMemoryUsageMbForTag, Stats, tag)
		out[tag.Name] = if ok then mb else -1
	end
	out.Total = Stats:GetTotalMemoryUsageMb()
	return out
end

local function stat(name)
	local ok, v = pcall(function()
		return Stats[name]
	end)
	return if ok then v else nil
end

-- A species' mesh read out of its asset: positions, triangles and their UVs and normals, as plain arrays.
local function readMesh(def)
	local source = AssetService:CreateEditableMeshAsync(Content.fromUri(def[2]))
	local vertexIds = source:GetVertices()
	local index = {}
	local positions = table.create(#vertexIds)
	for i, id in vertexIds do
		index[id] = i
		positions[i] = source:GetPosition(id)
	end
	local uvIndex, uvs = {}, {}
	local normalIndex, normals = {}, {}
	local faces = source:GetFaces()
	local triangles = table.create(#faces)
	for f, face in faces do
		local corners = source:GetFaceVertices(face)
		local faceUvs = source:GetFaceUVs(face)
		local faceNormals = source:GetFaceNormals(face)
		local row = table.create(9)
		for c = 1, 3 do
			row[c] = index[corners[c]]
			local uvId = faceUvs[c]
			if uvIndex[uvId] == nil then
				table.insert(uvs, source:GetUV(uvId))
				uvIndex[uvId] = #uvs
			end
			row[3 + c] = uvIndex[uvId]
			local normalId = faceNormals[c]
			if normalIndex[normalId] == nil then
				table.insert(normals, source:GetNormal(normalId))
				normalIndex[normalId] = #normals
			end
			row[6 + c] = normalIndex[normalId]
		end
		triangles[f] = row
	end
	source:Destroy()
	return { name = def[1], texture = def[3], positions = positions, uvs = uvs, normals = normals, triangles = triangles }
end

-- Where copy k of a school's mesh rests in its part: on a ring, so the part's box covers about where a school swims.
local function restOf(k, count)
	local a = (k - 1) / count * 2 * math.pi
	return Vector3.new(math.cos(a) * 4, ((k % 3) - 1) * 1.2, math.sin(a) * 4)
end

-- One skinned part holding `count` copies of the species' mesh, a bone each. Returns the part (with its Bone
-- instances) and the mesh; `fixed` remakes the mesh FixedSize first.
local function schoolPart(data, count, fixed)
	local mesh = AssetService:CreateEditableMesh({ SkinningEnabled = true })
	local uvIds = table.create(#data.uvs)
	for i, uv in data.uvs do
		uvIds[i] = mesh:AddUV(uv)
	end
	local normalIds = table.create(#data.normals)
	for i, normal in data.normals do
		normalIds[i] = mesh:AddNormal(normal)
	end
	for k = 1, count do
		local rest = restOf(k, count)
		local bone = mesh:AddBone({ Name = "F" .. k, CFrame = CFrame.new(rest), Virtual = false })
		local ids = table.create(#data.positions)
		for i, position in data.positions do
			local id = mesh:AddVertex(position + rest)
			mesh:SetVertexBones(id, { bone })
			mesh:SetVertexBoneWeights(id, { 1 })
			ids[i] = id
		end
		for _, row in data.triangles do
			local face = mesh:AddTriangle(ids[row[1]], ids[row[2]], ids[row[3]])
			mesh:SetFaceUVs(face, { uvIds[row[4]], uvIds[row[5]], uvIds[row[6]] })
			mesh:SetFaceNormals(face, { normalIds[row[7]], normalIds[row[8]], normalIds[row[9]] })
		end
		if k % 4 == 0 then
			task.wait()
		end
	end
	if fixed then
		local frozen = AssetService:CreateEditableMeshAsync(Content.fromObject(mesh), { FixedSize = true })
		mesh:Destroy()
		mesh = frozen
	end
	local part = AssetService:CreateMeshPartAsync(Content.fromObject(mesh))
	part.TextureID = data.texture
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
	part.Name = data.name .. "School" .. count
	for k = 1, count do
		local bone = Instance.new("Bone")
		bone.Name = "F" .. k
		bone.CFrame = CFrame.new(restOf(k, count))
		bone.Parent = part
	end
	return part, mesh
end

local function rigidPart(def)
	local part = AssetService:CreateMeshPartAsync(Content.fromUri(def[2]))
	part.TextureID = def[3]
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
	part.Name = def[1]
	return part
end

-- School s's centre, and each fish's own phase and orbit: schools of `size` spread over the view, 20 to 250 studs away.
local function layout(n, size)
	local rng = Random.new(1)
	local centres, phases, radii = table.create(n), table.create(n), table.create(n)
	local schoolCentres = {}
	local schoolCentre
	for i = 1, n do
		if (i - 1) % size == 0 then
			local d = 20 + 230 * rng:NextNumber() ^ 0.7
			schoolCentre = EYE * Vector3.new(rng:NextNumber(-0.6, 0.6) * d, rng:NextNumber(-0.3, 0.3) * d, -d)
			table.insert(schoolCentres, schoolCentre)
		end
		centres[i] = schoolCentre
		phases[i] = rng:NextNumber(0, 2 * math.pi)
		radii[i] = rng:NextNumber(2, 5)
	end
	return centres, phases, radii, schoolCentres
end

local function pct(list, p)
	if #list == 0 then
		return nil
	end
	local sorted = table.clone(list)
	table.sort(sorted)
	return sorted[math.clamp(math.ceil(p * #sorted), 1, #sorted)]
end

-- Runs `stepFn(now)` every frame and records the frame, the script's share and the engine's counts.
local function measure(name, extra, stepFn)
	local frames, scripts, draws, tris = {}, {}, {}, {}
	local measuring = false
	local lastClock = os.clock()
	local conn = RunService.PreRender:Connect(function()
		local now = os.clock()
		local dt = now - lastClock
		lastClock = now
		local t0 = os.clock()
		if stepFn then
			stepFn(now)
		end
		local spent = os.clock() - t0
		if measuring then
			table.insert(frames, dt * 1000)
			table.insert(scripts, spent * 1000)
			local d, t = stat("SceneDrawcallCount"), stat("SceneTriangleCount")
			if d then
				table.insert(draws, d)
			end
			if t then
				table.insert(tris, t)
			end
		end
	end)
	task.wait(1.5)
	measuring = true
	task.wait(4)
	measuring = false
	conn:Disconnect()
	local now = tags()
	local row = {
		name = name,
		frames = #frames,
		frameP50 = pct(frames, 0.5),
		frameP95 = pct(frames, 0.95),
		frameP99 = pct(frames, 0.99),
		scriptP50 = pct(scripts, 0.5),
		scriptP95 = pct(scripts, 0.95),
		drawCalls = pct(draws, 0.5),
		triangles = pct(tris, 0.5),
		instances = stat("InstanceCount"),
		primitives = stat("PrimitivesCount"),
		memory = {
			Total = now.Total,
			Instances = now.Instances,
			GraphicsMeshParts = now.GraphicsMeshParts,
			GraphicsParts = now.GraphicsParts,
			BaseParts = now.BaseParts,
			GraphicsTexture = now.GraphicsTexture,
			PhysicsParts = now.PhysicsParts,
			Signals = now.Signals,
			Internal = now.Internal,
		},
	}
	for key, value in extra do
		row[key] = value
	end
	table.insert(results.variants, row)
	player:SetAttribute("BenchProgress", name)
end

local function clearAll()
	folder:ClearAllChildren()
	task.wait(0.6)
end

-- The game's way: a part a fish.
local function runParts(n, kinds, templates, moving)
	local size = 5
	local parts = table.create(n)
	for i = 1, n do
		local part = templates[((i - 1) // size) % kinds + 1]:Clone()
		part.Parent = folder
		parts[i] = part
	end
	local centres, phases, radii = layout(n, size)
	local cframes = table.create(n, CFrame.identity)
	local function place(t)
		for i = 1, n do
			local a = phases[i] + t * 0.8
			local r = radii[i]
			local p = centres[i] + Vector3.new(r * math.cos(a), 0.3 * r * math.sin(2 * a), r * math.sin(a))
			local v = Vector3.new(-math.sin(a), 0.6 * math.cos(2 * a), math.cos(a)).Unit
			cframes[i] = CFrame.lookAlong(p, v)
		end
		workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)
	end
	place(0)
	measure(
		string.format("parts, %s", if moving then "moving" else "still"),
		{ fish = n, kinds = kinds, schoolSize = size, way = "parts", moving = moving },
		if moving then place else nil
	)
	clearAll()
end

-- A skinned part a school, a bone a fish. `way` is the bone property written: Transform or CFrame.
local function runBones(n, kinds, schoolTemplates, size, moving, way)
	local schools = n // size
	local bones = table.create(schools * size)
	local centres, phases, radii, schoolCentres = layout(schools * size, size)
	local rests = table.create(schools * size)
	for s = 1, schools do
		local part = schoolTemplates[(s - 1) % kinds + 1]:Clone()
		part.CFrame = CFrame.new(schoolCentres[s])
		part.Parent = folder
		for k = 1, size do
			local i = (s - 1) * size + k
			bones[i] = part:FindFirstChild("F" .. k)
			rests[i] = restOf(k, size)
		end
	end
	local total = schools * size
	local function place(t)
		for i = 1, total do
			local a = phases[i] + t * 0.8
			local r = radii[i]
			-- in the school part's own space, less where the bone rests: the part sits at the school's centre, unturned
			local p = Vector3.new(r * math.cos(a), 0.3 * r * math.sin(2 * a), r * math.sin(a))
			local v = Vector3.new(-math.sin(a), 0.6 * math.cos(2 * a), math.cos(a)).Unit
			if way == "Transform" then
				bones[i].Transform = CFrame.lookAlong(p - rests[i], v)
			else
				bones[i].CFrame = CFrame.lookAlong(p, v)
			end
		end
	end
	place(0)
	measure(
		string.format("bones (%s), schools of %d, %s", way, size, if moving then "moving" else "still"),
		{ fish = total, kinds = kinds, schoolSize = size, way = "bones." .. way, moving = moving, schools = schools },
		if moving then place else nil
	)
	clearAll()
end

task.spawn(function()
	local ok, err = pcall(function()
		local before = tags()
		local rigid, data = {}, {}
		for i, def in MESHES do
			rigid[i] = rigidPart(def)
			data[i] = readMesh(def)
			table.insert(results.meshes, {
				name = def[1],
				vertices = #data[i].positions,
				triangles = #data[i].triangles,
				uvs = #data[i].uvs,
				normals = #data[i].normals,
			})
			note("read " .. def[1])
		end
		-- school meshes: 5 a school (the game's small schools) and 30, for each species; FixedSize where it can be
		local made = {}
		local school5, school30 = {}, {}
		local fixedWorked = true
		for i = 1, #MESHES do
			local okFixed, part, mesh = pcall(schoolPart, data[i], 5, true)
			if not okFixed then
				fixedWorked = false
				table.insert(results.notes, "FixedSize school mesh failed: " .. tostring(part))
				part, mesh = schoolPart(data[i], 5, false)
			end
			school5[i] = part
			table.insert(made, mesh)
			note("school of 5: " .. MESHES[i][1])
		end
		results.fixedSize = fixedWorked
		local afterFive = tags()
		for i = 1, #MESHES do
			local okBig, part, mesh = pcall(schoolPart, data[i], 30, fixedWorked)
			if okBig then
				school30[i] = part
				table.insert(made, mesh)
				note("school of 30: " .. MESHES[i][1])
			else
				table.insert(results.notes, "school of 30 failed for " .. MESHES[i][1] .. ": " .. tostring(part))
			end
		end
		local afterThirty = tags()
		results.meshMemory = {
			before = { Total = before.Total, GraphicsMeshParts = before.GraphicsMeshParts, Internal = before.Internal },
			afterSchoolsOf5 = { Total = afterFive.Total, GraphicsMeshParts = afterFive.GraphicsMeshParts, Internal = afterFive.Internal },
			afterSchoolsOf30 = { Total = afterThirty.Total, GraphicsMeshParts = afterThirty.GraphicsMeshParts, Internal = afterThirty.Internal },
		}

		measure("empty", { fish = 0, way = "none", moving = false }, nil)
		for _, n in { 165, 450, 2000 } do
			for _, kinds in { 1, 3 } do
				runParts(n, kinds, rigid, true)
				runBones(n, kinds, school5, 5, true, "Transform")
				if #school30 == #MESHES then
					runBones(n, kinds, school30, 30, true, "Transform")
				end
			end
		end
		-- still, and the other bone property
		runParts(2000, 3, rigid, false)
		runBones(2000, 3, school5, 5, false, "Transform")
		runBones(2000, 3, school5, 5, true, "CFrame")
		if #school30 == #MESHES then
			runBones(2000, 3, school30, 30, false, "Transform")
		end
		-- a school whose part sits off screen while its fish are on it: are they still drawn?
		do
			local part = school5[1]:Clone()
			part.CFrame = CFrame.new(EYE.Position + Vector3.new(0, 0, 400)) -- behind the camera
			part.Parent = folder
			for k = 1, 5 do
				local bone = part:FindFirstChild("F" .. k)
				bone.Transform = CFrame.new(Vector3.new(k * 3 - 9, 0, -460) - restOf(k, 5)) -- 60 studs ahead of it
			end
			measure("one school posed 460 studs from its part (part behind the camera)", { fish = 5, way = "bones.Transform", moving = false }, nil)
			clearAll()
		end
	end)
	results.error = if ok then nil else tostring(err)
	results.done = true
	player:SetAttribute("BenchResult", HttpService:JSONEncode(results))
end)

return "started: crowd"
