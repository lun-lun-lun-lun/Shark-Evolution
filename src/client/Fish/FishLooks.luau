--!strict
--!native
-- Spec: wiki/systems/fish-simulation.md (Drawing)
-- Draws the calm schools near the camera every frame from their records and the server clock: no fish is sent per
-- frame, and none exists on the server. Each species draws from its own pool of anchored parts: its imported mesh when
-- ReplicatedStorage.FishMeshes holds one (the `_rigid` export, D9), a stand-in block until then. The schools come
-- from SchoolView, gathered and evaluated once a frame for everything that touches fish. A school takes parts from
-- its pool when it comes within its draw radius and hands them back once it's DRAW_HYSTERESIS past it, with at most
-- MAX_DRAWN fish drawn in all, nearest schools first, and at most ACQUIRE_PER_FRAME parts handed out a frame. A weak
-- device (Quality) draws fewer, from nearer, is handed fewer a frame, and draws nothing whose body is past its
-- fishFar (far ships and giants); what's loaded ahead of being drawn goes by the level too (preload, warmRig). Pooled
-- parts stay parented and are hidden with Transparency, which costs a twelfth of unparenting them. A school the
-- camera can't see keeps its parts where they are, and a far school is moved only on its turns (SchoolView). A rigid
-- mesh can't bend, so each fish yaws side to side at its tail-beat rate instead. Fish the server says are dead (eaten,
-- held, not back yet) aren't drawn, nor are fish this client has claimed and is waiting to hear about, nor species too
-- small for your shark to notice (eating-and-bites). Eating borrows parts from the pools to draw fish being sucked in
-- or held. Near the camera the biggest creatures really swim instead, on their own bones (Live, below). Cosmetic only.

local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Fish = Shared:WaitForChild("Fish")
local CalmSchool = require(Fish:WaitForChild("CalmSchool"))
local FishConfig = require(Fish:WaitForChild("FishConfig"))
local SchoolCodec = require(Fish:WaitForChild("SchoolCodec"))
local EatConfig = require(Shared:WaitForChild("Eating"):WaitForChild("EatConfig"))
local Sections = require(Shared:WaitForChild("Eating"):WaitForChild("Sections"))
local SwimBody = require(Shared:WaitForChild("Swim"):WaitForChild("SwimBody"))
local SwimConfig = require(Shared:WaitForChild("Swim"):WaitForChild("SwimConfig"))
local HunterLooks = require(script.Parent.Parent:WaitForChild("Hunters"):WaitForChild("HunterLooks"))
local SharkRig = require(script.Parent.Parent:WaitForChild("Look"):WaitForChild("SharkRig"))
local Sight = require(script.Parent.Parent:WaitForChild("Look"):WaitForChild("Sight"))
local Quality = require(script.Parent.Parent:WaitForChild("Quality"))
local SharkController = require(script.Parent.Parent:WaitForChild("Movement"):WaitForChild("SharkController"))
local Net = require(script.Parent.Parent:WaitForChild("Net"):WaitForChild("Blink"))
local SchoolView = require(script.Parent:WaitForChild("SchoolView"))

local C = FishConfig

local FishLooks = {}

-- A species' pool: the template every part is cloned from, and how its own axes map onto a fish's forward, up and
-- right (x = xF·F + xU·U + xR·R for the part's X axis, and the same for Y). Free parts are parented and hidden.
type Pool = {
	template: BasePart,
	meshed: boolean,
	xF: number,
	along: Vector3, -- 1 on the part's axis that runs nose to tail, 0 on the others (a puff swells it less)
	xU: number,
	xR: number,
	yF: number,
	yU: number,
	yR: number,
	free: { BasePart },
	usedAt: number, -- os.clock() a part was last taken from it or handed back
}

local folder: Folder
local pools: { [string]: Pool } = {}
local drawn: { [CalmSchool.School]: { BasePart } } = {}
local shown: { [BasePart]: boolean } = {} -- whether a part is visible (Transparency 0)
local scaleOf: { [BasePart]: number } = {} -- the share of its template's size a part is now
local moveParts: { BasePart } = {}
local moveCFrames: { CFrame } = {}
local moved = 0 -- how many of those are this frame's
local stale = false -- FishMeshes changed: rebuild the pools
local rebuilds = 0 -- how many times they've been rebuilt, so what was loaded ahead is loaded again
local byId: { [number]: CalmSchool.School } = {}
local hidden: { [CalmSchool.School]: number } = {} -- fish claimed here, not drawn until the server answers
local minLength = 0 -- species shorter than this are too small for your shark to notice
local viewerLength = 0 -- your shark's length
-- Where your own shark is, as its movement has it (read once a frame in update; nil with no shark).
local mineAt: Vector3? = nil

-- The quality level's fishFar for one school: it counts only for what's past it from your own shark as well as from
-- the camera. With the camera pulled far back, a ship beside your shark still stops and carries it (VehicleBodies
-- goes by the shark), so it has to be drawn; as first written the cut went by the camera alone (found by review).
local function farFor(school: CalmSchool.School, far: number): number
	local at = mineAt
	if at and far < math.huge then
		local record = school.record
		local gap = (record.center - at).Magnitude
			- math.max(record.radiusX, record.radiusZ)
			- school.spread
			- school.bodyRadius
		if gap <= far then
			return math.huge
		end
	end
	return far
end
local drawnNow: { [CalmSchool.School]: boolean } = {}
local liveMask: { [CalmSchool.School]: number } = {} -- fish drawn by Live, below, instead of from their pools
-- Schools let go while still in range because the budget ran out, and how many the player was last told (Studio only:
-- the player's DebugFishDropped attribute, for playtests).
local dropped = 0
local droppedSeen = 0
local droppedTold = 0
local studio = RunService:IsStudio()
-- The gathered schools that want drawing this frame, as their places in SchoolView.near's list, in the order the
-- budget goes by (update), and how many the list held last frame. Made once, reused. On a frame the budget binds
-- they're sorted as plain numbers, with no function called to compare two (as SchoolView sorts what it gathers): each
-- school's key in 1/ORDER_STEP studs, ORDER_BASE studs added so none is negative, times ORDER_SLOTS, plus its place.
local order: { number } = {}
local orderGap: { number } = {} -- each one's gap this frame, by its place in `order`
local ordered = 0
local ORDER_STEP = 16
local ORDER_BASE = 10000 -- more than any path is wide: a gap is never further under 0
local ORDER_SLOTS = 65536 -- more than a frame ever gathers (FishConfig.MAX_SCHOOLS)

-- The vector library's own functions, 2-4 times quicker than Vector3's methods under native code (testing-and-
-- performance). A Vector3 is a vector at run time; the type checker keeps them apart, hence the casts.
local magnitude = (vector.magnitude :: any) :: (Vector3) -> number
local cross = (vector.cross :: any) :: (Vector3, Vector3) -> Vector3

local function show(part: BasePart, on: boolean)
	if (shown[part] == true) ~= on then
		shown[part] = on
		part.Transparency = if on then 0 else 1
	end
end

-- A species' imported mesh: from its own folder (FishMeshes, or SharkMeshes for NPC sharks), under its model's name.
local function meshFor(name: string): BasePart?
	local species = C.SPECIES[name]
	local meshes = ReplicatedStorage:FindFirstChild(species and species.meshFrom or "FishMeshes")
	local found = meshes and meshes:FindFirstChild(species and species.model or name)
	if not found then
		return nil
	end
	if found:IsA("BasePart") then
		return found
	end
	return found:FindFirstChildWhichIsA("BasePart", true)
end

-- Which way an imported mesh's head and back point in its own space: as any imported shark's bones show the importer
-- turned the export, or FishConfig's MESH_FRONT and MESH_UP until a shark is imported.
local function meshAxes(): (Vector3, Vector3)
	local sharks = ReplicatedStorage:FindFirstChild("SharkMeshes")
	if sharks then
		for _, shark in sharks:GetChildren() do
			local front, up = SharkRig.exportAxes(shark, shark.Name)
			if front and up then
				return front, up
			end
		end
	end
	return C.MESH_FRONT, C.MESH_UP
end

-- Something to tint: a SurfaceAppearance on the mesh's colour map. The importer gave most fish one; the rest get theirs
-- in Studio (tools/tint_ready.py, tagged Tint), since a game script can't give a SurfaceAppearance a map.
local function tintable(part: BasePart): SurfaceAppearance?
	return part:FindFirstChildWhichIsA("SurfaceAppearance")
end

-- A part drawn through a SurfaceAppearance doesn't draw its own TextureID, but still names it, and what loads a part
-- ahead (ContentProvider:PreloadAsync) fetches every asset a part names, at full size: the colour map a second time,
-- outside the SurfaceAppearance's own packed and streamed copy. The importer and tools/tint_ready.py leave both on the
-- same map, so a copy that keeps its SurfaceAppearance lets go of the name. (A player's shark strips the
-- SurfaceAppearance instead and draws by TextureID: SharkLooks.) In Studio, Workspace's DevKeepTextureId keeps it, to
-- measure the difference.
local keepTextureId = RunService:IsStudio() and workspace:GetAttribute("DevKeepTextureId") == true
local function oneMap(part: Instance)
	if keepTextureId then
		return
	end
	if part:IsA("MeshPart") and part.TextureID ~= "" and part:FindFirstChildWhichIsA("SurfaceAppearance") then
		part.TextureID = ""
	end
	for _, d in part:GetDescendants() do
		if d:IsA("MeshPart") and d.TextureID ~= "" and d:FindFirstChildWhichIsA("SurfaceAppearance") then
			d.TextureID = ""
		end
	end
end

-- One enemy's own tint (TINTS), from the school it's in and its place there: 0, 0 for none.
function FishLooks.tint(part: BasePart, school: number, index: number)
	local look = tintable(part)
	if look then
		local h = bit32.bxor((school * 2654435761) % 4294967296, (index * 2246822519) % 4294967296)
		look.Color = if school == 0 then C.TINTS[1] else C.TINTS[h % #C.TINTS + 1]
	end
end

-- `variant`: the pool of another mesh of the species (its puffed pose: the puff's `model`, found beside its own mesh),
-- drawn at the scale its own mesh is, so the two keep the sizes they were built at; nil if the place hasn't that mesh.
local function makePool(name: string, variant: string?): Pool?
	local species = C.SPECIES[name]
	local mesh = meshFor(name)
	local drawn = CalmSchool.drawnLength(species)
	local template: BasePart
	local front, up
	if variant then
		local meshes = ReplicatedStorage:FindFirstChild(species.meshFrom or "FishMeshes")
		local found = meshes and meshes:FindFirstChild(variant)
		local other = if found and found:IsA("BasePart")
			then found
			elseif found then found:FindFirstChildWhichIsA("BasePart", true)
			else nil
		if not other or not mesh then
			return nil
		end
		front, up = meshAxes()
		local along = math.abs(mesh.Size:Dot(front))
		template = other:Clone()
		for _, d in template:GetDescendants() do
			if d:IsA("Bone") then
				d:Destroy()
			end
		end
		template.Size *= drawn / math.max(along, 1e-3)
		oneMap(template)
	elseif mesh then
		template = mesh:Clone()
		-- A pooled part never bends (what swims on its bones is drawn from its own rig, Live below): without its bones
		-- it's a plain mesh, drawn in the same shape, with a thirtieth of the instances to copy and half the cost to move.
		for _, d in template:GetDescendants() do
			if d:IsA("Bone") then
				d:Destroy()
			end
		end
		front, up = meshAxes()
		local along = math.abs(template.Size:Dot(front))
		template.Size *= drawn / math.max(along, 1e-3)
		oneMap(template)
	else
		local block = Instance.new("Part")
		block.Size = species.standIn * drawn
		block.Color = species.colour
		block.Material = Enum.Material.SmoothPlastic
		block.TopSurface = Enum.SurfaceType.Smooth
		block.BottomSurface = Enum.SurfaceType.Smooth
		template = block
		front, up = Vector3.new(0, 0, -1), Vector3.yAxis
	end
	template.Anchored = true
	template.CanCollide = false
	template.CanQuery = false
	template.CanTouch = false
	template.CastShadow = species.length >= C.SHADOW_LENGTH
	template.Transparency = 0
	template.Name = variant or name
	local right = front:Cross(up)
	return {
		template = template,
		meshed = mesh ~= nil,
		xF = front.X,
		along = Vector3.new(math.abs(front.X), math.abs(front.Y), math.abs(front.Z)),
		xU = up.X,
		xR = right.X,
		yF = front.Y,
		yU = up.Y,
		yR = right.Y,
		free = {},
		usedAt = os.clock(),
	}
end

local function poolFor(name: string): Pool
	local pool = pools[name]
	if not pool then
		pool = makePool(name) :: Pool
		pools[name] = pool
	end
	return pool :: Pool
end

-- A species' puffed pool (its puff's `model`), or nil where the place hasn't that mesh: then it's stretched instead.
local noVariant: { [string]: boolean } = {} -- meshes looked for and not found, until the pools are rebuilt
local function puffedPool(name: string, model: string): Pool?
	local pool = pools[model]
	if pool or noVariant[model] then
		return pool
	end
	local made = makePool(name, model)
	if made then
		pools[model] = made
	else
		noVariant[model] = true
	end
	return made
end

-- How puffed up a school of fish that puff is (FishConfig: a species' `puff`), 0 to 1: it heads for 1 from the moment
-- its school begins to scatter until `hold` seconds after, at 1 / `rise` a second, and back to 0 at 1 / `fall`. A
-- level that eases, not a closed form of the last scatter, so a school scattered again before it has gone down (a shark
-- staying by it: SCATTER_COOLDOWN) stays puffed instead of starting from flat. Kept per school, weakly.
local PUFF_STEPS = 10
local puffLevel: { [any]: number } = setmetatable({}, { __mode = "k" }) :: any
local puffClock: { [any]: number } = setmetatable({}, { __mode = "k" }) :: any
local function puffStepOf(school: any, puff: { rise: number, hold: number, fall: number }, u: number): number
	local now = os.clock()
	local dt = math.min(now - (puffClock[school] or now), 0.5)
	puffClock[school] = now
	local level = puffLevel[school] or 0
	local target = if u >= 0 and u < puff.hold then 1 else 0
	if level < target then
		level = math.min(target, level + dt / puff.rise)
	elseif level > target then
		level = math.max(target, level - dt / puff.fall)
	end
	if level > 0 then
		puffLevel[school] = level
	else
		puffLevel[school] = nil
	end
	return math.round(level * level * (3 - 2 * level) * PUFF_STEPS)
end
-- each part's puff step now; a part that's never puffed has none
local puffOf: { [BasePart]: number } = {}

-- A part of the pool's, parented and hidden, at `scale` times the template's size.
local function take(pool: Pool, scale: number): BasePart
	pool.usedAt = os.clock()
	local part = table.remove(pool.free)
	if not part then
		local made = pool.template:Clone()
		made.Transparency = 1
		made.Parent = folder
		shown[made] = false
		scaleOf[made] = 1
		part = made
	end
	local p = part :: BasePart
	if scaleOf[p] ~= scale then
		scaleOf[p] = scale
		p.Size = pool.template.Size * scale
	end
	return p
end

local function put(pool: Pool?, part: BasePart)
	show(part, false)
	if puffOf[part] then
		-- puffed: taken again, it's sized afresh, unpuffed
		puffOf[part] = nil
		scaleOf[part] = -1
	end
	if pool and #pool.free < C.FREE_MAX and part.Name == pool.template.Name then
		pool.usedAt = os.clock()
		table.insert(pool.free, part)
	else
		shown[part] = nil
		scaleOf[part] = nil
		part:Destroy()
	end
end

-- Which species' art has been loaded ahead (preload, below): false while loading, true once done.
local loaded: { [string]: boolean } = {}

-- Spare parts nothing has wanted for a while go (POOL_IDLE), so their species' mesh and colour map can leave memory.
-- The species is loaded ahead again the next time it's near, as it was the first time: with no part of it left in the
-- world the engine may have let its art go, and it would come back grey.
local trimAt = 0
local function trimPools(clock: number)
	if clock < trimAt then
		return
	end
	trimAt = clock + C.POOL_CHECK
	local idle = if Quality.tight then C.POOL_IDLE_TIGHT else C.POOL_IDLE
	for name, pool in pools do
		local free = pool.free
		if #free > 0 and clock - pool.usedAt >= idle then
			for _, part in free do
				shown[part] = nil
				scaleOf[part] = nil
				part:Destroy()
			end
			table.clear(free)
			if loaded[name] then
				loaded[name] = nil
			end
		end
	end
end

local function acquire(school: CalmSchool.School): { BasePart }
	local pool = poolFor(school.record.species)
	local parts: { BasePart } = {}
	for i = 1, school.count do
		parts[i] = take(pool, school.scale[i])
		if pool.meshed then
			FishLooks.tint(parts[i], school.record.id, i)
		end
	end
	drawn[school] = parts
	return parts
end

local function release(school: CalmSchool.School)
	local parts = drawn[school]
	if not parts then
		return
	end
	drawn[school] = nil
	local pool = pools[school.record.species]
	for _, part in parts do
		put(pools[part.Name] or pool, part)
	end
end

local function clearPools()
	for school in drawn do
		release(school)
	end
	for _, pool in pools do
		for _, part in pool.free do
			shown[part] = nil
			scaleOf[part] = nil
			part:Destroy()
		end
		pool.template:Destroy()
	end
	table.clear(pools)
	table.clear(noVariant)
end

local function update()
	if stale then
		stale = false
		rebuilds += 1
		clearPools()
	end
	local quality = Quality.now
	SchoolView.setLod(quality.fishLod)
	local near, count = SchoolView.near()
	local t = SchoolView.time()
	local moves = 0
	table.clear(drawnNow)
	-- Weak devices draw fewer fish at once and from nearer (Quality): the nearest schools first either way. They're
	-- handed fewer parts a frame as well, a quarter of the most they draw, so a crowd coming into range at once (a
	-- join, a teleport) is cloned over a few frames and not in one long one.
	local budget = math.min(C.MAX_DRAWN, quality.fishMax)
	local radiusScale = quality.fishRadius
	local far = quality.fishFar
	local mine = SharkController.state
	mineAt = if mine then mine.position else nil
	local handOut = math.min(C.ACQUIRE_PER_FRAME, math.floor(quality.fishMax * C.ACQUIRE_SHARE))
	-- The schools that want drawing, in the order the budget goes by: in range (a drawn one DRAW_HYSTERESIS further),
	-- and neither people, drawn by PeopleLooks, nor too small for your shark to notice. Nearest first. But when they
	-- come to more fish than the budget, one already drawn holds its place against one up to DRAW_HYSTERESIS nearer,
	-- twice that while the camera can see it, so two schools about as far off don't take turns being drawn as they
	-- swim, and the ones let go are those out of sight (the user, 2026-11-13: "Fix entities seemingly despawning").
	-- Offline, at the lowest level with 50 schools about, 30 s of swimming let 47 drawn schools go, 22 of them in view;
	-- this way 19, none in view.
	local wanted, fish = 0, 0
	for k = 1, count do
		local school = near[k]
		local species = school.species
		if species.length < minLength or species.draw == "avatar" then
			continue
		end
		local had = drawn[school] ~= nil
		-- What's drawn from far off (ships, giants, aircraft) isn't on a weak device once the nearest any of its body
		-- could be is past the level's fishFar: its parts, mesh and maps are a phone's memory for a speck.
		local drawRadius = species.drawRadius or C.DRAW_RADIUS
		local reach = C.drawReach(
			drawRadius,
			radiusScale,
			if drawRadius * radiusScale > far then farFor(school, far) else far,
			school.bodyRadius
		)
		local gap = SchoolView.gap(school)
		if gap >= (if had then reach + C.DRAW_HYSTERESIS else reach) then
			continue
		end
		wanted += 1
		order[wanted] = k
		orderGap[wanted] = gap
		fish += school.count
	end
	for j = wanted + 1, ordered do
		order[j] = nil
		orderGap[j] = nil
	end
	ordered = wanted
	if fish > budget then
		for j = 1, wanted do
			local k = order[j]
			local school = near[k]
			local key = orderGap[j]
			if drawn[school] then
				key -= (if SchoolView.visible(school) then 2 else 1) * C.DRAW_HYSTERESIS
			end
			order[j] = math.floor((key + ORDER_BASE) * ORDER_STEP) * ORDER_SLOTS + k
		end
		table.sort(order)
		for j = 1, wanted do
			order[j] %= ORDER_SLOTS
		end
	end
	for j = 1, wanted do
		local school = near[order[j]]
		local species = school.species
		local parts = drawn[school]
		local n = school.count
		if budget < n then
			if parts then
				-- Drawn and still in range, let go for the budget: counted in Studio (DebugFishDropped), and those the
				-- camera could see (DebugFishDroppedSeen).
				dropped += 1
				if SchoolView.visible(school) then
					droppedSeen += 1
				end
			end
			continue
		end
		if not parts then
			if handOut < n then
				continue -- next frame
			end
			handOut -= n
			parts = acquire(school)
		end
		budget -= n
		drawnNow[school] = true
		-- Out of view, its parts stay where they are; a far school moves only on its turns.
		if not SchoolView.visible(school) then
			continue
		end
		local pos, dir, fresh = SchoolView.fish(school, false)
		if not pos or not dir then
			continue
		end
		local record = school.record
		-- Not drawn: fish that are dead (eaten, held, not back yet), claimed here, or swimming on their own bones.
		local gone = bit32.bor(bit32.bnot(record.alive), hidden[school] or 0, liveMask[school] or 0)
		local list = parts :: { BasePart }
		if not fresh then
			-- Not its turn: only hide fish that have just died or been claimed.
			if gone ~= 0 then
				for i = 1, n do
					if bit32.extract(gone, i - 1) == 1 then
						show(list[i], false)
					end
				end
			end
			continue
		end
		local pool = pools[record.species]
		local swing = math.rad(species.wiggle)
		local beat = 2 * math.pi * species.beat
		local tau = t - record.spawnTime
		local wiggle = school.wiggle
		local xF, xU, xR, yF, yU, yR = pool.xF, pool.xU, pool.xR, pool.yF, pool.yU, pool.yR
		-- In danger (its school scattering), a fish that puffs swells: its parts' size changes only as the puff steps. From
		-- `swap` of the way up it's drawn with its own puffed pose, where the place has that mesh.
		local puff = species.puff
		local puffStep = if puff then puffStepOf(school, puff, t - school.scatterAt) else 0
		local swollen: Pool? = nil
		if puff and puff.model and puffStep >= math.ceil((puff.swap or 0) * PUFF_STEPS - 1e-9) and puffStep > 0 then
			swollen = puffedPool(record.species, puff.model)
		end
		for i = 1, n do
			local part = list[i]
			if bit32.extract(gone, i - 1) == 1 then
				show(part, false)
				continue
			end
			if puff and (puffOf[part] or 0) ~= puffStep then
				-- the calm mesh or the puffed one, swapped in place: the same box, its shape changes
				local want = swollen or pool
				if part.Name ~= want.template.Name then
					local swapped = take(want, school.scale[i])
					if want.meshed then
						FishLooks.tint(swapped, record.id, i)
					end
					put(pools[part.Name] or pool, part)
					list[i] = swapped
					part = swapped
				end
				local swell = (puff.scale - 1) * puffStep / PUFF_STEPS
				local across = 1 + swell
				local lengthwise = 1 + swell * puff.along
				local axis = pool.along
				local grow = Vector3.new(
					across + (lengthwise - across) * axis.X,
					across + (lengthwise - across) * axis.Y,
					across + (lengthwise - across) * axis.Z
				)
				part.Size = pool.template.Size * school.scale[i] * grow
				if puffStep == 0 then
					puffOf[part] = nil
				else
					puffOf[part] = puffStep
				end
				-- (taken again, it's sized afresh)
				scaleOf[part] = if puffStep == 0 then school.scale[i] else -1
			end
			if not shown[part] then
				show(part, true) -- it came back: shown as it's moved
			end
			local forward = dir[i]
			local level = Vector3.yAxis - forward * forward.Y
			local lm = magnitude(level)
			local up = if lm > 1e-3 then level / lm else Vector3.zAxis
			local right = cross(forward, up)
			-- The tail beat: the whole fish yaws about its up.
			local a = swing * math.sin(beat * tau + wiggle[i])
			local ca, sa = math.cos(a), math.sin(a)
			local f = forward * ca + right * sa
			local r = right * ca - forward * sa
			local x = f * xF + up * xU + r * xR
			local y = f * yF + up * yU + r * yR
			moves += 1
			moveParts[moves] = part
			moveCFrames[moves] = CFrame.fromMatrix(pos[i], x, y)
		end
	end
	for school in drawn do
		if not drawnNow[school] then
			release(school)
		end
	end
	if studio and dropped ~= droppedTold then
		droppedTold = dropped
		Players.LocalPlayer:SetAttribute("DebugFishDropped", dropped)
		Players.LocalPlayer:SetAttribute("DebugFishDroppedSeen", droppedSeen)
	end
	-- last frame's leftovers past this frame's count go: BulkMoveTo takes the whole of both lists
	for i = moved, moves + 1, -1 do
		moveParts[i] = nil
		moveCFrames[i] = nil
	end
	moved = moves
	if moves > 0 then
		workspace:BulkMoveTo(moveParts, moveCFrames, Enum.BulkMoveMode.FireCFrameChanged)
		Probe.count("fishMoved", moves)
	end
end

-- A species' parts mesh, one skinned mesh of its chunks on bones over its skeleton on ring bones: what a bitten creature's
-- drawn with (CarcassLooks), and a big one swimming whole near the camera (Live, below). The skeleton waits inside the skin.
export type PartRig = {
	species: string,
	model: Model,
	part: BasePart,
	bones: { [string]: Bone },
	rest: { [string]: CFrame }, -- each bone's rest in the part's space
	rings: { Bone }, -- its ring bones, head first, those the importer kept
	ringIndex: { number }, -- each one's place in the species' list of rings
	ringLocal: { CFrame }, -- each one's own CFrame in the bone it hangs from: read once here, not from the Bone a frame
	upOf: { Vector3 }, -- each one's up, and its right, in its own frame
	rightOf: { Vector3 },
	offset: CFrame, -- where the part goes in the creature's frame (X right, Y up, Z back, from its box's middle)
}

local rigPools: { [string]: { PartRig } } = {}
-- When each species' spare rigs were last taken or given back (trimRigs).
local rigUsedAt: { [string]: number } = {}

local function fitRig(species: string, model: Model): PartRig?
	oneMap(model)
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch = true, false, false, false
			d.CastShadow = false
		end
	end
	local bones: { [string]: Bone } = {}
	for _, d in model:GetDescendants() do
		if d:IsA("Bone") then
			bones[d.Name] = d
		end
	end
	local rootBone = bones.Root
	local part = (rootBone and rootBone:FindFirstAncestorWhichIsA("BasePart"))
		or model:FindFirstChildWhichIsA("BasePart", true)
	if not part then
		return nil
	end
	-- Each bone's rest in the part's space, and each ring's up and right in its own frame.
	local rest: { [string]: CFrame } = {}
	local function walk(b: Bone): CFrame
		local cached = rest[b.Name]
		if cached then
			return cached
		end
		local parent = b.Parent
		local cf = if parent and parent:IsA("Bone") then walk(parent) * b.CFrame else b.CFrame
		rest[b.Name] = cf
		return cf
	end
	for _, b in bones do
		walk(b)
	end
	local data = Sections.of(species)
	local rings: { Bone } = {}
	local ringIndex: { number } = {}
	local ringLocal: { CFrame } = {}
	local upOf: { Vector3 } = {}
	local rightOf: { Vector3 } = {}
	-- Where the part goes in the creature's frame: its middle is where the build says, or better, where its bones say it
	-- is, so an importer that centres the mesh another way doesn't matter.
	local o = data.offset
	local offset = Vector3.new(o[1], o[2], o[3])
	local measured = Vector3.zero
	for k, ring in data.rings do
		local bone = bones[ring.bone]
		local at = rest[ring.bone]
		if bone and at then
			table.insert(rings, bone)
			table.insert(ringIndex, k)
			table.insert(ringLocal, bone.CFrame)
			table.insert(upOf, (at:VectorToObjectSpace(Vector3.yAxis)))
			table.insert(rightOf, (at:VectorToObjectSpace(Vector3.xAxis)))
			local head = ring.head
			measured += Vector3.new(head[1], head[2], head[3]) - at.Position
		end
	end
	if #rings > 0 then
		local fromBones = measured / #rings
		if RunService:IsStudio() and (fromBones - offset).Magnitude > 0.05 * data.length then
			warn(
				string.format(
					"%s's parts mesh sits %.2f studs off the build's middle",
					species,
					(fromBones - offset).Magnitude
				)
			)
		end
		offset = fromBones
	end
	return {
		species = species,
		model = model,
		part = part,
		bones = bones,
		rest = rest,
		rings = rings,
		ringIndex = ringIndex,
		ringLocal = ringLocal,
		upOf = upOf,
		rightOf = rightOf,
		offset = CFrame.new(offset),
	}
end

-- A species' parts mesh out of its pool, parented and at rest, its skeleton's head out of sight; nil if it has none.
function FishLooks.takeRig(species: string): PartRig?
	local pool = rigPools[species]
	local rig: PartRig? = if pool then table.remove(pool) else nil
	rigUsedAt[species] = os.clock()
	if not rig then
		local meshes = ReplicatedStorage:FindFirstChild("PartMeshes")
		local source = meshes and meshes:FindFirstChild(species)
		if not source or not source:IsA("Model") then
			return nil
		end
		rig = fitRig(species, source:Clone())
		if not rig then
			return nil
		end
	end
	local taken = rig :: PartRig
	taken.model.Parent = folder
	for _, b in taken.bones do
		b.Transform = CFrame.identity
	end
	-- Everything starts on: the head's bones wait out of sight until the head comes off, and what has a bone of its own until
	-- what holds it does. A mesh imported before they had their own has no such bones, and they stay where they are.
	local data = Sections.of(species)
	local parked = CFrame.new(0, -EatConfig.CARCASS_FAR, 0)
	if data.skull and taken.bones[data.skull] then
		taken.bones[data.skull].Transform = parked
	end
	if data.loose then
		for _, loose in data.loose do
			local bone = taken.bones[loose.bone]
			if bone then
				bone.Transform = parked
			end
		end
	end
	return taken
end

function FishLooks.giveRig(rig: PartRig)
	rig.model.Parent = nil
	rig.part.Transparency = 0
	local pool = rigPools[rig.species] or {}
	rigPools[rig.species] = pool
	table.insert(pool, rig)
	rigUsedAt[rig.species] = os.clock()
end

-- Loading parts meshes ahead of when they're needed: a species' is false while it's loading, and true once it's ready. A
-- species without one is true at once.
local warm: { [string]: boolean } = {}
local warming = false

local function warmRig(species: string)
	if warm[species] ~= nil or warming then
		if warm[species] then
			-- still near: its spare rig stays, loaded (trimRigs)
			rigUsedAt[species] = os.clock()
		end
		return
	end
	local rig = FishLooks.takeRig(species)
	if not rig then
		warm[species] = true
		return
	end
	warm[species] = false
	warming = true
	-- In the world, out of sight, which is what makes it load all the way.
	rig.part.CFrame = CFrame.new(0, -EatConfig.RING_FAR, 0)
	task.spawn(function()
		pcall(ContentProvider.PreloadAsync, ContentProvider, { rig.model })
		-- The next species' load can start now: only this one's rig waits out the rest. (Until 2026-11-21 the queue
		-- was held through the wait too, which mattered little while every creature was warmed from 280 studs; on a
		-- weak device that warms from WARM_NEAR, the second species near a shark started a second later than it
		-- could, and nearer than a bite's time: found by review.)
		warming = false
		task.wait(C.WARM_MORE)
		FishLooks.giveRig(rig)
		warm[species] = true
	end)
end

-- Loading ahead: each species near enough to come into view soon has its own mesh and colour map loaded out of sight,
-- one at a time, the nearest to being drawn first, so it isn't drawn black or grey before its map comes (preload).
local loading = false
local aroundList: { CalmSchool.School } = {}
local aroundGap: { number } = {}
local preloadAt = 0
local loadedFor = 0 -- the pools' rebuild that `loaded` is for

-- One species' load: its probes parked in the world, out of sight, which is what makes it load all the way (as
-- warmRig's), until WARM_MORE past what the content provider says.
local function loadAhead(species: string, probes: { Instance })
	local built = rebuilds
	pcall(ContentProvider.PreloadAsync, ContentProvider, probes)
	-- The next species can be looked for at once: only this one's probes wait out the rest. Held through the wait and
	-- the next one-second look as well, loads began up to two seconds apart, which the short lead of a weak device
	-- (80 studs: under a second and a half of a boosting shark's swim) can't afford: of several species coming into
	-- range together only the first was loaded before it was drawn (found by review, 2026-11-21).
	loading = false
	preloadAt = 0
	task.wait(C.WARM_MORE)
	for _, probe in probes do
		probe:Destroy()
	end
	-- (the pools rebuilt meanwhile: what was loaded was the old meshes', and it's looked for again)
	if built == rebuilds then
		loaded[species] = true
	end
end

-- Looks for the next species to load, when none is loading: of the schools within the level's lead of being drawn
-- (its `preload`, past each one's own draw reach at this level: FishConfig.drawReach, as update has it), the one
-- nearest to being drawn that isn't loaded yet, in one pass over them. So a ship drawn from 2,500 studs is loaded as
-- it nears that, and nothing this client won't draw is loaded: not people, species too small for your shark to
-- notice, or what's past the level's fishFar. While memory is tight or can't be read the lead is the bottom level's:
-- what's drawn is still loaded first, from nearer. Until 2026-11-21 it took every school a grid query gave (every
-- giant, ship, aircraft and big shark in the sea with them), sorted them all with a comparator made for the call and
-- queued every species, each call, before asking whether a load was under way. (As first rewritten that day the
-- level's number was a radius from the camera, which loaded nothing drawn from further than it before it showed, and
-- nothing at all ahead on a phone whose memory can't be read: found by review.)
local function preload()
	if loading then
		return
	end
	if loadedFor ~= rebuilds then
		loadedFor = rebuilds
		table.clear(loaded)
	end
	local quality = Quality.now
	local lead = C.preloadLead((if Quality.tight then Quality.LEVELS[0] else quality).preload)
	local scale = quality.fishRadius
	local far = quality.fishFar
	local n = SchoolView.around(lead, scale, aroundList, aroundGap)
	local nearest: string? = nil
	local nearestShort = math.huge
	for i = 1, n do
		local school = aroundList[i]
		local species = school.species
		-- how far it has to come before it's drawn (under 0: it is already)
		local drawRadius = species.drawRadius or C.DRAW_RADIUS
		local short = aroundGap[i]
			- C.drawReach(
				drawRadius,
				scale,
				if drawRadius * scale > far then farFor(school, far) else far,
				school.bodyRadius
			)
		if short < lead and short < nearestShort then
			local name = school.record.species
			if loaded[name] == nil and species.draw ~= "avatar" and species.length >= minLength then
				nearest, nearestShort = name, short
			end
		end
	end
	if not nearest then
		return
	end
	local pool = poolFor(nearest)
	if not pool.meshed then
		loaded[nearest] = true
		return
	end
	loading = true
	loaded[nearest] = false
	-- Its puffed pose too, so the first time it puffs it isn't drawn before its mesh has loaded.
	local probes: { Instance } = { pool.template:Clone() }
	local puff = C.SPECIES[nearest].puff
	local swollen = if puff and puff.model then puffedPool(nearest, puff.model) else nil
	if swollen then
		table.insert(probes, swollen.template:Clone())
	end
	for _, probe in probes do
		(probe :: BasePart).CFrame = CFrame.new(0, -EatConfig.RING_FAR, 0)
		probe.Parent = folder
	end
	task.spawn(loadAhead, nearest, probes)
end

-- Live: big creatures near the camera, swimming on their own bones instead of yawing whole. At most LIVE_MAX, chosen a few
-- times a second by how big they look. NPC sharks run the swimming body on their own rig, the same as a player's; the rest
-- wave the ring bones of their parts mesh. The fish's part in its pool is hidden meanwhile, and shown again when it goes
-- back to the crowd.
type Live = {
	key: number,
	species: string,
	school: CalmSchool.School?, -- a fish of a school...
	index: number,
	hunter: number, -- ...or a hunter's id
	hunterPart: BasePart?,
	length: number,
	rig: SharkRig.SharkRig?, -- how it's drawn: on the swimming body...
	mesh: Model?,
	pivotOffset: CFrame,
	parts: PartRig?, -- ...or waving its parts mesh's rings
	beat: number,
	amount: number,
	pitch: boolean,
	clock: number, -- its rate, by its size
	phase: number,
	position: Vector3,
	velocity: Vector3,
	up: Vector3,
	started: boolean,
	swum: boolean, -- its bones were written last frame (it was on screen)
}

local lives: { [number]: Live } = {}
-- This frame's moves of the creatures swimming on their bones, in one BulkMoveTo.
local liveParts: { BasePart } = {}
local liveFrames: { CFrame } = {}
local liveCount = 0
local sharkPools: { [string]: { SharkRig.SharkRig } } = {}
local sharkUsedAt: { [string]: number } = {}
local pickAt = 0
local pickList: { number } = {}
local pickApparent: { [number]: number } = {}
local pickSchool: { [number]: CalmSchool.School } = {}
local pickIndex: { [number]: number } = {}

local function setLiveBit(school: CalmSchool.School, i: number, on: boolean)
	liveMask[school] = bit32.replace(liveMask[school] or 0, if on then 1 else 0, i - 1)
end

local function releaseLive(live: Live)
	lives[live.key] = nil
	liveCount -= 1
	local school = live.school
	if school then
		setLiveBit(school, live.index, false)
	end
	if live.hunterPart then
		live.hunterPart.Transparency = 0
	end
	local rig = live.rig
	local mesh = live.mesh
	if rig and mesh then
		rig:clear()
		mesh.Parent = nil
		local pool = sharkPools[live.species] or {}
		sharkPools[live.species] = pool
		table.insert(pool, rig)
		sharkUsedAt[live.species] = os.clock()
	end
	local parts = live.parts
	if parts then
		FishLooks.giveRig(parts)
	end
end

-- Starts a creature swimming, if it has what to swim with. Returns false if it hasn't.
local function startLive(
	key: number,
	species: string,
	school: CalmSchool.School?,
	index: number,
	hunter: number
): boolean
	local config = C.SPECIES[species]
	if not config then
		return false
	end
	local rig: SharkRig.SharkRig? = nil
	local mesh: Model? = nil
	local pivotOffset = CFrame.identity
	local parts: PartRig? = nil
	if config.liveRig then
		local pool = sharkPools[species]
		local reused: SharkRig.SharkRig? = if pool then table.remove(pool) else nil
		sharkUsedAt[species] = os.clock()
		local drawn: SharkRig.SharkRig
		local model: Model
		if reused then
			drawn = reused
			model = reused.model :: Model
		else
			local meshes = ReplicatedStorage:FindFirstChild("SharkMeshes")
			local template = meshes and meshes:FindFirstChild(species)
			if not template or not template:IsA("Model") then
				return false
			end
			model = template:Clone()
			oneMap(model)
			for _, d in model:GetDescendants() do
				if d:IsA("BasePart") then
					d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch = true, false, false, false
				end
			end
			drawn = SharkRig.new(model, species, config.length)
		end
		rig, mesh = drawn, model
		pivotOffset = drawn.part.CFrame:Inverse() * model:GetPivot()
		model.Parent = folder
		-- The tint it had in its school (or none, a hunter), so swimming up close doesn't change its colour.
		FishLooks.tint(drawn.part, if school then school.record.id else 0, index)
	elseif config.liveDeg then
		-- Not until it's loaded: till then it stays as it is, with its colours on.
		if not warm[species] then
			return false
		end
		parts = FishLooks.takeRig(species)
		if not parts then
			return false
		end
		FishLooks.tint(parts.part, if school then school.record.id else 0, index)
	else
		return false
	end
	local size = SwimConfig.SIZE
	local live: Live = {
		key = key,
		species = species,
		school = school,
		index = index,
		hunter = hunter,
		hunterPart = nil,
		length = config.length,
		rig = rig,
		mesh = mesh,
		pivotOffset = pivotOffset,
		parts = parts,
		beat = config.beat,
		amount = math.rad(config.liveDeg or 0),
		pitch = config.livePitch == true,
		clock = math.clamp((config.length / size.REF) ^ size.EXPONENT, size.MIN, size.MAX),
		phase = (key % 628) / 100,
		position = Vector3.zero,
		velocity = Vector3.zero,
		up = Vector3.yAxis,
		started = false,
		swum = false,
	}
	lives[key] = live
	liveCount += 1
	if school then
		setLiveBit(school, index, true)
	end
	return true
end

-- Spare rigs nothing has drawn from for a while go, as the pools' spare parts do (trimPools): the parts meshes bitten,
-- wrecked and swimming creatures draw from, and the NPC sharks' own rigs. Each is a whole skinned model out of the
-- world, a species' mesh and colour map with it, and until 2026-11-14 a session kept one of every species it had ever
-- been near. A species whose rigs went is loaded ahead again the next time it's near (warm), as it was the first time.
local trimRigsAt = 0
local function trimRigs(clock: number)
	if clock < trimRigsAt then
		return
	end
	trimRigsAt = clock + C.POOL_CHECK
	local idle = if Quality.tight then C.POOL_IDLE_TIGHT else C.POOL_IDLE
	for species, pool in rigPools do
		-- (not while it's loading ahead: that rig is out, and comes back to this pool)
		if warm[species] ~= false and clock - (rigUsedAt[species] or 0) >= idle then
			for _, rig in pool do
				rig.model:Destroy()
			end
			rigPools[species] = nil
			rigUsedAt[species] = nil
			warm[species] = nil
		end
	end
	for species, pool in sharkPools do
		if clock - (sharkUsedAt[species] or 0) >= idle then
			for _, rig in pool do
				local model = rig.model
				if model then
					model:Destroy()
				end
			end
			sharkPools[species] = nil
			sharkUsedAt[species] = nil
		end
	end
end

local function byApparent(a: number, b: number): boolean
	return pickApparent[a] > pickApparent[b]
end

-- Who should be swimming: the biggest-looking near the camera, a few times a second. And what's worth loading.
local function pickLive(eye: Vector3)
	table.clear(pickList)
	-- (these three are only for this pick: left to grow, they kept every school a big creature had ever been seen in)
	table.clear(pickApparent)
	table.clear(pickSchool)
	table.clear(pickIndex)
	-- A weak device loads a parts mesh ahead from nearer (the level's `warm`: FishConfig.warmFrom), by the bottom
	-- level's while memory is tight or can't be read, and loads none for what's past the level's fishFar, which isn't
	-- drawn there either (update).
	local warmFactor = if Quality.tight then Quality.LEVELS[0].warm else Quality.now.warm
	local far = Quality.now.fishFar
	local near, count = SchoolView.near()
	for k = 1, count do
		local school = near[k]
		local species = school.species
		local gap = SchoolView.gap(school)
		if gap - school.bodyRadius > far and farFor(school, far) == far then
			continue
		end
		local name = school.record.species
		local swims = species.liveRig or species.liveDeg
		if
			(swims or (species.length >= C.WARM_LENGTH and species.length <= C.WARM_REACH * viewerLength))
			and gap <= C.warmFrom(species.length, warmFactor)
		then
			warmRig(name)
		end
		-- Only one of a school that's drawn swims: where this level doesn't draw a school (past its draw radius here,
		-- or let go for the budget) there's no fish of it for one to stand in for.
		if not swims or drawn[school] == nil or not SchoolView.visible(school) then
			continue
		end
		local pos = SchoolView.fish(school, true)
		if not pos then
			continue
		end
		-- What swims on its parts mesh can't start until that's loaded (startLive), so it takes no place in the
		-- ranking until then: a place it couldn't use would be one fewer swimming.
		local ready = species.liveRig or warm[name] == true
		local claimed = hidden[school] or 0
		for i = 1, school.count do
			if CalmSchool.alive(school, i) and bit32.extract(claimed, i - 1) == 0 then
				local key = school.record.id * 64 + i
				local swimming = lives[key] ~= nil
				local apparent = species.length / math.max(magnitude(pos[i] - eye), 1e-3)
				if swimming then
					apparent *= C.LIVE_KEEP
				end
				if apparent >= C.LIVE_MIN_APPARENT and (ready or swimming) then
					table.insert(pickList, key)
					pickApparent[key], pickSchool[key], pickIndex[key] = apparent, school, i
				end
			end
		end
	end
	for id, hunter in HunterLooks.drawn() do
		local species = C.SPECIES[hunter.kind]
		if not species then
			continue
		end
		-- Every hunter in the server is drawn, whoever it's after: one far off is no more loaded ahead than a fish.
		local gap = magnitude(hunter.position - eye)
		if gap - 0.5 * species.length > far then
			-- (past the level's fishFar from the camera: it's left only if it's as far from your shark too)
			local mine = mineAt
			if not mine or magnitude(hunter.position - mine) - 0.5 * species.length > far then
				continue
			end
		end
		if gap <= C.warmFrom(species.length, warmFactor) then
			warmRig(hunter.kind)
		end
		if species.liveDeg then
			local key = -id
			local swimming = lives[key] ~= nil
			local apparent = species.length / math.max(gap, 1e-3)
			if swimming then
				apparent *= C.LIVE_KEEP
			end
			if apparent >= C.LIVE_MIN_APPARENT and (swimming or warm[hunter.kind] == true) then
				table.insert(pickList, key)
				pickApparent[key] = apparent
			end
		end
	end
	if #pickList > 1 then
		table.sort(pickList, byApparent)
	end
	-- Those that fell out of the list stop first, then the first of those that came in starts.
	local most = math.min(C.LIVE_MAX, Quality.now.liveMax)
	for key, live in lives do
		local rank = table.find(pickList, key)
		if not rank or rank > most then
			releaseLive(live)
		end
	end
	for rank = 1, math.min(#pickList, most) do
		local key = pickList[rank]
		if not lives[key] and liveCount < most then
			local started
			if key > 0 then
				local school = pickSchool[key]
				started = startLive(key, school.record.species, school, pickIndex[key], 0)
			else
				local hunter = HunterLooks.drawn()[-key]
				started = hunter ~= nil and startLive(key, hunter.kind, nil, 0, -key)
			end
			if started then
				break
			end
		end
	end
end

local function updateLive(dt: number)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local clock = os.clock()
	trimPools(clock)
	trimRigs(clock)
	if clock >= pickAt then
		pickAt = clock + C.LIVE_EVERY
		pickLive(camera.CFrame.Position)
	end
	if clock >= preloadAt then
		preloadAt = clock + C.PRELOAD_EVERY
		preload()
	end
	if liveCount == 0 then
		return
	end
	Sight.refresh()
	local t = SchoolView.time()
	local moves = 0
	for _, live in lives do
		local position: Vector3
		local forward: Vector3
		local school = live.school
		if school then
			-- Eaten, bitten or claimed, or its school's gone: it's someone else's to draw now.
			if
				byId[school.record.id] ~= school
				or not CalmSchool.alive(school, live.index)
				or bit32.extract(hidden[school] or 0, live.index - 1) == 1
			then
				releaseLive(live)
				continue
			end
			position, forward = CalmSchool.fish(school, live.index, t)
		else
			local hunter = HunterLooks.drawn()[live.hunter]
			if not hunter then
				live.hunterPart = nil
				releaseLive(live)
				continue
			end
			position, forward = hunter.position, hunter.forward
			if live.hunterPart ~= hunter.part then
				live.hunterPart = hunter.part
				hunter.part.Transparency = 1
			end
		end
		local level = Vector3.yAxis - forward * forward.Y
		local lm = magnitude(level)
		local up = if lm > 1e-3 then level / lm else Vector3.zAxis
		local previous = live.velocity
		if live.started then
			live.velocity = previous:Lerp((position - live.position) / math.max(dt, 1e-3), 1 - math.exp(-12 * dt))
		end
		live.position = position
		local rig = live.rig
		local mesh = live.mesh
		local parts = live.parts
		if rig and mesh then
			local body = rig.body
			-- Banked into its turns a little, as a player's shark is.
			local accel = (live.velocity - previous) / math.max(dt, 1e-3)
			accel -= forward * accel:Dot(forward)
			local most = 8 * live.length
			if accel.Magnitude > most then
				accel = accel.Unit * most
			end
			local goal: Vector3 = SwimBody.bankUp(forward :: any, accel :: any, body.length, body.style.bankDeg) :: any
			local bank = live.up:Lerp(goal, 1 - math.exp(-SwimConfig.BANK.RATE * body.clock * dt))
			bank -= forward * bank:Dot(forward)
			up = if bank.Magnitude > 1e-4 then bank.Unit else up
			live.up = up
			-- Moved with the rest in one go; swum only while it could be on screen (it stops being picked a moment after
			-- its school leaves the view, and until then its bones can wait).
			local snout = position + forward * (0.5 * live.length)
			moves += 1
			liveParts[moves] = rig.part
			liveFrames[moves] = rig:place(snout, forward, up)
			if Sight.sees(position, live.length + 12) then
				if not live.swum then
					rig:resetPlaced()
				end
				-- Substeps as a player's shark takes them: none for a frame only a hair long, and no more than the
				-- quality level gives another shark (SharkLooks).
				local steps = math.min(SwimBody.stepsFor(dt), Quality.now.sharkSteps)
				rig:swimPlaced(dt, live.velocity.Magnitude, 0, 0, steps)
				live.swum = true
			else
				live.swum = false
			end
		elseif parts then
			moves += 1
			liveParts[moves] = parts.part
			liveFrames[moves] = CFrame.lookAt(position, position + forward, up) * parts.offset
			live.phase = (live.phase + 2 * math.pi * live.beat * dt) % (2 * math.pi)
			if Sight.sees(position, live.length + 12) then
				local axes = if live.pitch then parts.rightOf else parts.upOf
				local n = #parts.rings
				for k, bone in parts.rings do
					local a = live.amount * (k / n) * math.sin(live.phase - 1.1 * k)
					bone.Transform = CFrame.fromAxisAngle(axes[k], a)
				end
			end
		end
		live.started = true
	end
	for i = #liveParts, moves + 1, -1 do
		liveParts[i] = nil
		liveFrames[i] = nil
	end
	if moves > 0 then
		workspace:BulkMoveTo(liveParts, liveFrames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

-- The nearest drawn fish to `position` within `range` studs, and not further behind `forward` than the cosine
-- `field` (nil: none), for sharks' eyes to find: from SchoolView's evaluated positions, not the parts.
function FishLooks.nearest(position: Vector3, range: number, forward: Vector3, field: number): Vector3?
	local best: Vector3? = nil
	local bestDistance = range
	for school in drawn do
		local pos = SchoolView.cached(school)
		if not pos then
			continue
		end
		local claimed = hidden[school] or 0
		for i = 1, school.count do
			if not CalmSchool.alive(school, i) or bit32.extract(claimed, i - 1) == 1 then
				continue
			end
			local offset = pos[i] - position
			local distance = magnitude(offset)
			if distance < bestDistance and distance > 1e-3 and offset:Dot(forward) >= field * distance then
				best, bestDistance = pos[i], distance
			end
		end
	end
	return best
end

-- Every school, and the school with an id.
function FishLooks.schools(): { CalmSchool.School }
	return SchoolView.schools()
end

function FishLooks.byId(id: number): CalmSchool.School?
	return byId[id]
end

-- Hides fish i of `school` (or shows it again) while a claim on it waits for the server.
function FishLooks.hide(school: CalmSchool.School, i: number, on: boolean)
	hidden[school] = bit32.replace(hidden[school] or 0, if on then 1 else 0, i - 1)
end

function FishLooks.isHidden(school: CalmSchool.School, i: number): boolean
	return bit32.extract(hidden[school] or 0, i - 1) == 1
end

-- Your shark is `length` studs long: species shorter than IGNORE_RATIO of it aren't drawn.
function FishLooks.setViewerLength(length: number)
	minLength = EatConfig.IGNORE_RATIO * length
	viewerLength = length
end

-- A part that looks like species `name`, out of its pool, for drawing a fish being sucked in or held. Give it back.
function FishLooks.borrow(name: string): BasePart
	local part = take(poolFor(name), 1)
	show(part, true)
	return part
end

function FishLooks.giveBack(name: string, part: BasePart)
	scaleOf[part] = -1 -- eating resizes what it borrows: set the size again when it's next taken
	local pool = pools[name]
	if pool and part.ClassName == pool.template.ClassName then
		put(pool, part)
	else
		put(nil, part)
	end
end

-- A part shaped as species `name` is drawn, to stand unseen where one is and be solid there (VehicleBodies): its
-- pool's own template again, stopping what runs into it and found by rays. The caller keeps it.
function FishLooks.solid(name: string): BasePart
	local made = poolFor(name).template:Clone()
	made.Transparency = 1
	made.CanCollide, made.CanQuery, made.CanTouch = true, true, false
	made.CastShadow = false
	made.Anchored = true
	return made
end

-- The CFrame that draws a part of species `name` at `position`, its head toward `forward` and back toward `up`.
function FishLooks.cframeFor(name: string, position: Vector3, forward: Vector3, up: Vector3): CFrame
	local pool = poolFor(name)
	local right = forward:Cross(up)
	local x = forward * pool.xF + up * pool.xU + right * pool.xR
	local y = forward * pool.yF + up * pool.yU + right * pool.yR
	return CFrame.fromMatrix(position, x, y)
end

-- Called with where a fish died, its species, and the UserId of the shark that ate it, for fish other sharks eat.
FishLooks.onDied = nil :: ((Vector3, string, number) -> ())?
-- Told when a school scatters: its species, where from, and in how many seconds it starts (the sounds listen).
FishLooks.onScatter = nil :: ((string, Vector3, number) -> ())?

-- How many schools there are and how many fish are drawn now, and whether each species has its mesh: for the HUD and
-- playtests.
function FishLooks.stats(): (number, number, { [string]: boolean })
	local count = 0
	for _, parts in drawn do
		for _, part in parts do
			if shown[part] then
				count += 1
			end
		end
	end
	local meshed = {}
	for name, pool in pools do
		meshed[name] = pool.meshed
	end
	return #SchoolView.schools(), count, meshed
end

-- The schools in a payload. `adding` (FishSchoolsMore): one this client has already, the same school, is left as it is,
-- its parts and any scatter or shove with it (a school spawned as a player joins can come both ways).
local function decode(payload: buffer, adding: boolean?): { CalmSchool.School }
	local list = {}
	for _, record in SchoolCodec.decode(payload) do
		local had = byId[record.id]
		if adding and had and had.record.seed == record.seed and had.record.spawnTime == record.spawnTime then
			continue
		end
		if C.SPECIES[record.species] then
			local school = CalmSchool.new(record)
			table.insert(list, school)
			byId[record.id] = school
		end
	end
	return list
end

function FishLooks.start()
	folder = Instance.new("Folder")
	folder.Name = "FishLooks"
	folder.Parent = workspace
	SchoolView.start()

	-- A new set of schools (as you join, or when Studio's spawner clears them), sent nearest first: the first part
	-- replaces what was there, the rest add to it. Schools the spawner adds come as more (FishService.append), so what's
	-- drawn stays drawn: until 2026-11-13 each spawn sent a whole new set, and everything drawn was let go and taken
	-- again, a few frames' worth of fish blinking out and back in.
	-- In Studio, how many new sets have come, on the player as DebugFishSets, for tools/spawner_playtest.py.
	local sets = 0
	Net.FishSchools.On(function(payload: buffer)
		if studio then
			sets += 1
			Players.LocalPlayer:SetAttribute("DebugFishSets", sets)
		end
		for school in drawn do
			release(school)
		end
		for _, live in lives do
			if live.school then
				releaseLive(live)
			end
		end
		table.clear(byId)
		table.clear(hidden)
		table.clear(liveMask)
		SchoolView.reset(decode(payload))
	end)
	Net.FishSchoolsMore.On(function(payload: buffer)
		SchoolView.add(decode(payload, true))
	end)

	-- A school's alive mask changed: fish eaten, held, got away or came back. Claims the server has settled stop
	-- hiding their fish.
	local me = Players.LocalPlayer.UserId
	Net.FishAlive.On(function(id: number, mask: number, eater: number)
		local school = byId[id]
		if not school then
			return
		end
		local record = school.record
		local died = bit32.band(record.alive, bit32.bnot(mask))
		record.alive = mask
		if hidden[school] then
			hidden[school] = bit32.band(hidden[school], mask)
		end
		local onDied = FishLooks.onDied
		if died ~= 0 and eater ~= 0 and eater ~= me and onDied then
			local t = workspace:GetServerTimeNow()
			for i = 1, school.count do
				if bit32.extract(died, i - 1) == 1 then
					onDied((CalmSchool.fish(school, i, t)), record.species, eater)
				end
			end
		end
	end)

	-- A fish is shoved off its place (fish-simulation, Shoves: a vehicle a shark pushes): from the numbers the server
	-- used, so it's where the server has it.
	Net.FishPush.On(
		function(
			id: number,
			index: number,
			at: number,
			fx: number,
			fy: number,
			fz: number,
			vx: number,
			vy: number,
			vz: number
		)
			local school = byId[id]
			if school and index >= 1 and index <= school.count then
				CalmSchool.push(school, index, at, Vector3.new(fx, fy, fz), Vector3.new(vx, vy, vz))
			end
		end
	)

	-- A school scatters from a shark (fish-simulation, Scatter): from the numbers the server used, so the fish are where
	-- it has them. It begins a moment after it's sent, so on most connections it arrives first.
	Net.FishScatter.On(function(id: number, at: number, x: number, y: number, z: number, seed: number, distance: number)
		local school = byId[id]
		if school then
			local origin = Vector3.new(x, y, z)
			CalmSchool.scatter(school, at, origin, seed, distance)
			local onScatter = FishLooks.onScatter
			if onScatter then
				onScatter(school.record.species, origin, at - workspace:GetServerTimeNow())
			end
		end
	end)

	-- Meshes imported while playing (or replicating late) replace the stand-ins.
	local function watch(meshes: Instance)
		meshes.ChildAdded:Connect(function()
			stale = true
		end)
		meshes.ChildRemoved:Connect(function()
			stale = true
		end)
		stale = true
	end
	-- A shark's import can change how the fish meshes are turned (meshAxes), so watch both.
	for _, name in { "FishMeshes", "SharkMeshes" } do
		local meshes = ReplicatedStorage:FindFirstChild(name)
		if meshes then
			watch(meshes)
		end
	end
	ReplicatedStorage.ChildAdded:Connect(function(child)
		if child.Name == "FishMeshes" or child.Name == "SharkMeshes" then
			watch(child)
		end
	end)
	-- Parts meshes imported while playing: the next ones drawn use them.
	local function watchParts(meshes: Instance)
		meshes.ChildAdded:Connect(function()
			for _, pool in rigPools do
				for _, rig in pool do
					rig.model:Destroy()
				end
			end
			table.clear(rigPools)
			table.clear(warm)
		end)
	end
	local partMeshes = ReplicatedStorage:FindFirstChild("PartMeshes")
	if partMeshes then
		watchParts(partMeshes)
	end
	ReplicatedStorage.ChildAdded:Connect(function(child)
		if child.Name == "PartMeshes" then
			watchParts(child)
		end
	end)

	local live = Probe.part("FishLive", "FishLooks", updateLive)
	Probe.connect(RunService.PreRender, "FishLooks", function(dt: number)
		update()
		live(dt)
	end)
end

-- For tests: draw now; and how many creatures are swimming, of which species.
FishLooks.update = update
function FishLooks.liveNow(): { string }
	local out = {}
	for _, live in lives do
		table.insert(out, live.species)
	end
	return out
end

return FishLooks
