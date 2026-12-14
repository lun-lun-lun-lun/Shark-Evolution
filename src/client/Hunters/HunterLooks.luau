--!strict
-- Spec: wiki/systems/hunters.md (Drawing)
-- Draws the hunters from the server's stream: each packet is a snapshot of every hunter, and each is drawn
-- INTERP_DELAY seconds behind the server, between the two snapshots around that time. Each kind draws from its own
-- pool of anchored parts: its imported mesh when ReplicatedStorage.FishMeshes or HunterMeshes holds one, sized to
-- its length, else a stand-in block. Cosmetic only; Eating reads where they're drawn to aim bites.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))

local Shared = ReplicatedStorage:WaitForChild("Shared")
local HunterCodec = require(Shared:WaitForChild("Hunters"):WaitForChild("HunterCodec"))
local HunterConfig = require(Shared:WaitForChild("Hunters"):WaitForChild("HunterConfig"))
local FishConfig = require(Shared:WaitForChild("Fish"):WaitForChild("FishConfig"))
local EatProtocol = require(Shared:WaitForChild("Eating"):WaitForChild("EatProtocol"))
local Tug = require(Shared:WaitForChild("Eating"):WaitForChild("Tug"))
local Net = require(script.Parent.Parent:WaitForChild("Net"):WaitForChild("Blink"))
local Quality = require(script.Parent.Parent:WaitForChild("Quality"))

local C = HunterConfig
local P = EatProtocol

local HunterLooks = {}

-- Something with hold of a shark (EnemyGrip; eating-and-bites, Bitten back): a creature fighting back or a hunter, the
-- shark's owner, where it bit on the shark and which way it faces (the shark's frame), its share of the tug, its seed, and
-- when (os.clock) it lets go at the latest. Kept here, where hunters are drawn, for CarcassLooks and Eating to read too.
export type Grip = {
	kind: number,
	id: number,
	victim: number,
	point: Vector3,
	heading: Vector3,
	share: number,
	seed: number,
	ends: number,
	ended: number?, -- os.clock() it let go, once it has
}

local grips: { [number]: Grip } = {} -- by kind * 65536 + id
local lastOn: { [number]: Grip } = {} -- the latest grip on each shark, kept a moment after it lets go
local sharksFolder: Instance? = nil
local sharkOf: { [number]: Model } = {}

-- A hunter as drawn this frame.
export type Drawn = {
	id: number,
	kind: string,
	position: Vector3,
	forward: Vector3,
	part: BasePart,
}

local SNAPSHOTS = 6 -- kept, newest last
local snapshots: { HunterCodec.Snapshot } = {}
local spare: { HunterCodec.Snapshot } = {}
local lastSequence = -1
local folder: Folder
local templates: { [string]: BasePart } = {}
local turns: { [string]: CFrame } = {} -- a template's own turn, after facing it along its heading
local free: { [string]: { BasePart } } = {}
local usedAt: { [string]: number } = {} -- when each kind's spare parts were last taken or put back (trim)
local drawn: { [number]: Drawn } = {}
local seen: { [number]: boolean } = {}
-- Hunters not drawn until this os.clock(): one your crash broke, while the server answers (Breaking).
local hiddenUntil: { [number]: number } = {}
local moveParts: { BasePart } = {}
local moveCFrames: { CFrame } = {}
-- In Studio, Workspace's DevKeepTextureId keeps a copy's TextureID, to measure what letting go of it saves (FishLooks).
local keepTextureId = RunService:IsStudio() and workspace:GetAttribute("DevKeepTextureId") == true

local function meshFor(name: string): BasePart?
	for _, folderName in { "HunterMeshes", "FishMeshes" } do
		local meshes = ReplicatedStorage:FindFirstChild(folderName)
		local found = meshes and meshes:FindFirstChild(name)
		if found then
			return if found:IsA("BasePart") then found else found:FindFirstChildWhichIsA("BasePart", true)
		end
	end
	return nil
end

-- A copy of an imported mesh, kept as a fish's pooled part is (FishLooks.makePool). A hunter's part never bends (one
-- swimming on its bones is drawn from its parts mesh), so the copy has no Bones: a mini-sub's nine fewer instances a
-- hunter. And drawn through a SurfaceAppearance it lets go of its TextureID, which names the same colour map a second
-- time for whatever loads the part ahead (FishLooks' oneMap).
local function plain(copy: Instance)
	for _, d in copy:GetDescendants() do
		if d:IsA("Bone") then
			d:Destroy()
		end
	end
	if
		not keepTextureId
		and copy:IsA("MeshPart")
		and copy.TextureID ~= ""
		and copy:FindFirstChildWhichIsA("SurfaceAppearance")
	then
		copy.TextureID = ""
	end
end

local function template(name: string): BasePart
	local made = templates[name]
	if made then
		return made
	end
	local kind = C.KINDS[name]
	local mesh = meshFor(name)
	local part: BasePart
	if mesh then
		-- Imported like the fish: facing -Z at its built size (FishConfig.MESH_FRONT).
		part = mesh:Clone()
		plain(part)
		local along = math.abs(part.Size:Dot(FishConfig.MESH_FRONT))
		part.Size *= kind.length / math.max(along, 1e-3)
	else
		local block = Instance.new("Part")
		block.Color = kind.colour
		block.TopSurface = Enum.SurfaceType.Smooth
		block.BottomSurface = Enum.SurfaceType.Smooth
		if kind.military then
			-- A sub's hull: a cylinder along its X, turned to lie along the heading.
			local across = math.min(kind.standIn.X, kind.standIn.Y) * kind.length
			block.Shape = Enum.PartType.Cylinder
			block.Size = Vector3.new(kind.length, across, across)
			block.Material = Enum.Material.DiamondPlate
			turns[name] = CFrame.Angles(0, math.pi / 2, 0)
		else
			block.Size = kind.standIn * kind.length
			block.Material = Enum.Material.SmoothPlastic
		end
		part = block
	end
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.Name = name
	templates[name] = part
	free[name] = {}
	return part
end

local function take(name: string): BasePart
	local part = table.remove(free[name] or {}) or template(name):Clone()
	part.Parent = folder
	usedAt[name] = os.clock()
	return part
end

local function drop(entry: Drawn)
	entry.part.Transparency = 0 -- FishLooks may have been drawing it as a live one
	entry.part.Parent = nil
	local pool = free[entry.kind]
	if pool then
		table.insert(pool, entry.part)
		usedAt[entry.kind] = os.clock()
	else
		entry.part:Destroy()
	end
	drawn[entry.id] = nil
end

-- What nothing needs any more goes, every FishConfig.POOL_CHECK seconds: a kind's spare parts nothing has drawn from for
-- POOL_IDLE seconds (each keeps its kind's mesh and colour map, as the fish pools' spares do), hunters hidden for a
-- crash whose time is up, a grip that let go long ago, and the shark of a player who has left. Until 2026-11-14 all
-- four stayed for the session.
local GRIP_KEPT = 30 -- seconds after a grip lets go that it's still looked up (gripOn's `recent` is a second or two)
local trimAt = 0
local function trim(clock: number)
	if clock < trimAt then
		return
	end
	trimAt = clock + FishConfig.POOL_CHECK
	local idle = if Quality.tight then FishConfig.POOL_IDLE_TIGHT else FishConfig.POOL_IDLE
	for kind, pool in free do
		if #pool > 0 and clock - (usedAt[kind] or 0) >= idle then
			for _, part in pool do
				part:Destroy()
			end
			table.clear(pool)
		end
	end
	for id, untilAt in hiddenUntil do
		if clock >= untilAt then
			hiddenUntil[id] = nil
		end
	end
	for victim, g in lastOn do
		local ended = g.ended
		if ended and clock - ended > GRIP_KEPT then
			lastOn[victim] = nil
		end
	end
	for userId, model in sharkOf do
		if not model.Parent then
			sharkOf[userId] = nil
		end
	end
end

local seenAt = 0

-- The shark a UserId owns, or nil.
local function sharkFor(userId: number): Model?
	local known = sharkOf[userId]
	if known and known.Parent then
		return known
	end
	sharkOf[userId] = nil
	local folder_ = sharksFolder or workspace:FindFirstChild("Sharks")
	sharksFolder = folder_
	if folder_ then
		for _, child in folder_:GetChildren() do
			if child:IsA("Model") and child:GetAttribute("OwnerUserId") == userId then
				sharkOf[userId] = child
				return child
			end
		end
	end
	return nil
end

-- What has hold of a shark of kind `kind` (GRIP_*) and id `id`, if anything.
function HunterLooks.gripOf(kind: number, id: number): Grip?
	return grips[kind * 65536 + id]
end

-- What has hold of the shark a UserId owns now, if anything; or with `recent`, what let go of it within that many seconds.
function HunterLooks.gripOn(userId: number, recent: number?): Grip?
	local g = lastOn[userId]
	if not g then
		return nil
	end
	local ended = g.ended
	if ended then
		return if recent and os.clock() - ended <= recent then g else nil
	end
	return g
end

-- Where something `length` long with hold `g` is at server time t, as drawn: its mouth on the shark's body as that shark is
-- now, its head whipping about (Tug.gripFrame). The stronger it is next to the shark, the more its shaking moves the shark
-- (Eating) and the less itself: it flails about the bite by the rest of the share. Nil if the shark isn't here.
function HunterLooks.gripFrame(g: Grip, length: number, t: number): CFrame?
	local model = sharkFor(g.victim)
	local root = model and model:FindFirstChild("Root")
	if not root or not root:IsA("BasePart") then
		return nil
	end
	return Tug.gripFrame(root.CFrame, g.point, g.heading, length, Tug.gripWobble(g.seed, t) * (1 - g.share))
end

local function onGrip(
	kind: number,
	id: number,
	victim: number,
	px: number,
	py: number,
	pz: number,
	hx: number,
	hy: number,
	hz: number,
	share: number,
	seed: number,
	seconds: number
)
	local key = kind * 65536 + id
	if seconds <= 0 then
		local g = grips[key]
		if g then
			g.ended = os.clock()
			grips[key] = nil
		end
		return
	end
	local g: Grip = {
		kind = kind,
		id = id,
		victim = victim,
		point = Vector3.new(px, py, pz),
		heading = Vector3.new(hx, hy, hz),
		share = math.clamp(share, 0, 1),
		seed = seed,
		-- A little past when it should: the server lets go, and says so.
		ends = os.clock() + seconds + 2,
	}
	grips[key] = g
	lastOn[victim] = g
end

-- Where hunter `id` is in a snapshot's lists, or nil. (Its own function, not one made inside `sample`: that was a
-- closure allocated for every hunter every frame.)
local function placeIn(s: HunterCodec.Snapshot?, id: number): number?
	if not s then
		return nil
	end
	for i = 1, s.count do
		if s.id[i] == id then
			return i
		end
	end
	return nil
end

-- Hunter `id`'s position and heading at server time t, from the snapshots around t; nil if it isn't in them.
local function sample(id: number, t: number): (Vector3?, Vector3?, string?)
	local n = #snapshots
	local older: HunterCodec.Snapshot? = nil
	local newer: HunterCodec.Snapshot? = nil
	for k = n, 1, -1 do
		local s = snapshots[k]
		if s.time <= t then
			older = s
			newer = snapshots[k + 1]
			break
		end
	end
	if not older then
		older = snapshots[1]
	end
	local a = older and placeIn(older, id)
	if not older or not a then
		return nil, nil, nil
	end
	local b = placeIn(newer, id)
	if not newer or not b or newer.time <= older.time then
		return older.position[a], older.forward[a], older.kind[a]
	end
	local u = math.clamp((t - older.time) / (newer.time - older.time), 0, 1)
	local f = older.forward[a]:Lerp(newer.forward[b], u)
	return older.position[a]:Lerp(newer.position[b], u),
		if f.Magnitude > 1e-3 then f.Unit else older.forward[a],
		older.kind[a]
end

local function update()
	-- A grip the server never said was over is, once its time's well past.
	local clock = os.clock()
	for key, g in grips do
		if clock > g.ends then
			g.ended = clock
			grips[key] = nil
		end
	end
	trim(clock)
	local count = #snapshots
	if count == 0 then
		return
	end
	local now = workspace:GetServerTimeNow()
	local t = now - C.INTERP_DELAY
	local latest = snapshots[count]
	if now - latest.time > C.STREAM_STALE then
		-- nothing has come for a while: there are none (the packet that said so can be lost)
		for _, entry in drawn do
			drop(entry)
		end
		return
	end
	seenAt = math.min(t, latest.time)
	table.clear(seen)
	table.clear(moveParts)
	table.clear(moveCFrames)
	for i = 1, latest.count do
		local id = latest.id[i]
		local hidden = hiddenUntil[id]
		if hidden then
			if clock < hidden then
				continue -- (not seen: dropped below)
			end
			hiddenUntil[id] = nil
		end
		local position, forward, kind = sample(id, t)
		if not position or not forward or not kind then
			continue
		end
		-- With hold of a shark, it's on that shark as it's drawn now, not where the stream had it a moment ago.
		local g = grips[P.GRIP_HUNTER * 65536 + id]
		local config = C.KINDS[kind]
		if g and config then
			local frame = HunterLooks.gripFrame(g, config.length, now)
			if frame then
				position, forward = frame.Position, frame.LookVector
			end
		end
		seen[id] = true
		local old = drawn[id]
		if old and old.kind ~= kind then
			drop(old)
		end
		local e = drawn[id]
		if not e then
			e = { id = id, kind = kind, position = position, forward = forward, part = take(kind) }
			drawn[id] = e
		end
		e.position, e.forward = position, forward
		local up = Vector3.yAxis - forward * forward.Y
		up = if up.Magnitude > 1e-3 then up.Unit else Vector3.zAxis
		table.insert(moveParts, e.part)
		local cf = CFrame.lookAt(position, position + forward, up)
		local turn = turns[kind]
		table.insert(moveCFrames, if turn then cf * turn else cf)
	end
	for id, entry in drawn do
		if not seen[id] then
			drop(entry)
		end
	end
	if #moveParts > 0 then
		workspace:BulkMoveTo(moveParts, moveCFrames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

-- The server time hunters are drawn at now: an interpolation delay behind, or the newest snapshot if none's come since.
function HunterLooks.seenAt(): number
	return seenAt
end

-- Every hunter as drawn now.
function HunterLooks.drawn(): { [number]: Drawn }
	return drawn
end

-- Stops drawing hunter `id` for `seconds` (0: draws it again): one your crash broke, until the server's stream
-- drops it or the server says no.
function HunterLooks.hide(id: number, seconds: number)
	if seconds > 0 then
		hiddenUntil[id] = os.clock() + seconds
	else
		hiddenUntil[id] = nil
	end
end

function HunterLooks.start()
	folder = Instance.new("Folder")
	folder.Name = "HunterLooks"
	folder.Parent = workspace
	Net.EnemyGrip.On(onGrip)
	for _ = 1, SNAPSHOTS + 1 do
		table.insert(spare, HunterCodec.newSnapshot())
	end
	local stream = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("Hunters") :: UnreliableRemoteEvent
	stream.OnClientEvent:Connect(function(payload: unknown)
		if typeof(payload) ~= "buffer" then
			return
		end
		local s = table.remove(spare) or HunterCodec.newSnapshot()
		if not HunterCodec.decode(payload, s) then
			table.insert(spare, s)
			return
		end
		-- Unreliable packets can arrive out of order: drop one older than the newest (sequence numbers wrap).
		local gap = (s.sequence - lastSequence) % 65536
		if lastSequence >= 0 and (gap == 0 or gap > 32768) then
			table.insert(spare, s)
			return
		end
		lastSequence = s.sequence
		table.insert(snapshots, s)
		if #snapshots > SNAPSHOTS then
			table.insert(spare, table.remove(snapshots, 1) :: HunterCodec.Snapshot)
		end
	end)
	-- Imports replace the stand-ins on the next hunter drawn.
	for _, name in { "HunterMeshes", "FishMeshes" } do
		local meshes = ReplicatedStorage:FindFirstChild(name)
		if meshes then
			meshes.ChildAdded:Connect(function()
				for _, made in templates do
					made:Destroy()
				end
				table.clear(templates)
				table.clear(turns)
			end)
		end
	end
	Probe.connect(RunService.PreRender, "HunterLooks", update)
end

return HunterLooks
