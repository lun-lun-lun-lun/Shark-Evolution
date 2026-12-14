--!strict
-- Spec: wiki/systems/destruction.md (Drawing)
-- Shows what's broken. The server keeps each thing's state as data and never touches its parts; this client hears of
-- it (Broke, PiecesGone) and shows it on the thing's own parts, as they are on this client: a piece still standing is
-- where it was built; a loose one has its parts moved, every frame until it comes to rest, along the path the hit
-- gave it (Break.pieceAt, the same closed form the server judges eats by), with collisions off; a piece eaten or past
-- its time is hidden. A thing whole again is put back as built. Things are found as their Models stream in (tagged
-- Breakable, with their piece numbers as their parts' names) and forgotten as they stream out; what the server said
-- of one is kept by its id, so it's shown right whenever its Model is here.
--
-- A thing as it arrives is a stub: its id, its kind and its box, which the server put on its Model, so nothing is read
-- off its parts. What it's made of (its detail: its parts, its pieces, each part's own box) is read the first time
-- the nose is at its box or its state first changes (BreakLooks.open), and let go again once it's whole and nothing
-- has looked at it for a while (BreakLooks.trim). Most things on a map are never touched.
--
-- A wreck, what a broken vehicle becomes (Wrecked), has no Model: it's drawn from its species' parts mesh, one skinned
-- mesh with a bone to each chunk (FishLooks.takeRig, as a bitten creature is), each chunk's bone left at rest while
-- it stands, moved along its path while it's loose, and out of sight once it's gone, with the vehicle's frame showing
-- where chunks are off until nothing stands. Where a place has no such mesh, or too many are out, it's blocks, one a
-- chunk, which are parts like any thing's.
--
-- Your own crashes and eats show at once, before the server answers (Breaking): predictHit, predictWreck and
-- predictEat hold what you did over what the server last said, until it answers.
--
-- Cosmetic: how many loose pieces move at once comes from the quality level, and a piece out of view isn't moved
-- until it rests. Nothing here decides anything. Its frame handler is connected only while a loose piece is on the
-- move. A piece at rest costs nothing a frame: a timer wakes for the next one due a look (a quarter more faded, or
-- gone), and whether the big ones stop your shark is looked at a few times a second, only while one is waiting for the
-- shark to be clear of it or the shark has changed. With nothing broken it costs nothing at all.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Break = require(Shared:WaitForChild("Break"):WaitForChild("Break"))
local BreakConfig = require(Shared:WaitForChild("Break"):WaitForChild("BreakConfig"))
local EatConfig = require(Shared:WaitForChild("Eating"):WaitForChild("EatConfig"))
local Sections = require(Shared:WaitForChild("Eating"):WaitForChild("Sections"))
local CalmSchool = require(Shared:WaitForChild("Fish"):WaitForChild("CalmSchool"))
local FishConfig = require(Shared:WaitForChild("Fish"):WaitForChild("FishConfig"))
local Probe = require(Shared:WaitForChild("Perf"):WaitForChild("Probe"))
local Client = script.Parent.Parent
local Sight = require(Client:WaitForChild("Look"):WaitForChild("Sight"))
local VehicleBodies = require(script.Parent:WaitForChild("VehicleBodies"))
local FishLooks = require(Client:WaitForChild("Fish"):WaitForChild("FishLooks"))
local Quality = require(Client:WaitForChild("Quality"))
local Net = require(Client:WaitForChild("Net"):WaitForChild("Blink"))

local C = BreakConfig

-- A piece's state as shown.
local STANDING, LOOSE, GONE, SWALLOWED = 0, 1, 2, 3
-- Where a chunk's bone goes when its chunk is gone, and a wreck's frame once nothing stands (as CarcassLooks parks them).
local CHUNK_PARKED = CFrame.new(0, -EatConfig.CARCASS_FAR, 0)
local RING_PARKED = CFrame.new(0, -EatConfig.RING_FAR, 0)
-- A wreck you made that the server hasn't answered yet has an id past any the server gives.
local PROVISIONAL = 70000
-- A thing whose detail isn't made shows every piece standing: every bit on, until its detail says how many it has.
local WHOLE = 0xFFFFFFFF
-- What a thing of parts has none of (a wreck's bones and boxes), what a wreck drawn from its mesh has none of (parts),
-- and what isn't worked out until a piece first changes (prepare): one empty table for them all, which nothing writes.
local NONE: any = table.freeze({})

-- A loose piece being shown.
export type Entry = {
	thing: Thing,
	detail: Detail,
	info: Break.Piece, -- the piece's own numbers: its ball, its solid size, its share
	piece: number,
	batch: Break.Batch,
	axis: Vector3, -- what it tumbles about (Break.axis)
	restAt: number, -- server time it stops moving
	expireAt: number, -- server time it's gone
	moving: boolean, -- flying, or going into your mouth: in BreakLooks.moving. Otherwise it's at rest
	restSolid: boolean?, -- at rest, whether it stops your shark now (REST_SOLID); nil: it never does
	where: Vector3, -- its middle now
	fade: number, -- how far it has faded, in quarters
	swallowFrom: Vector3?, -- going into your mouth, from here
	swallowBorn: number, -- os.clock() it set off
	at: number, -- its place in BreakLooks.moving, or at rest in the heap of what's due
	due: number, -- at rest: the server time it next needs looking at (its next quarter faded, or its end)
}

-- What a wreck was: the school it left and its place there, and where it was when it was hit.
export type Wreck = {
	school: number,
	index: number,
	species: string,
	position: Vector3,
	heading: Vector3,
}

-- What a thing is made of: read off its parts when it's first needed (BreakLooks.open), or made with a wreck.
export type Detail = {
	def: BreakConfig.Kind,
	seedKey: number, -- what its hits' seeds come from: its id, or for a wreck its school and place
	wreck: Wreck?,
	parts: { BasePart },
	rest: { CFrame }, -- each part as built
	rel: { CFrame }, -- each part against its piece's middle
	inverse: { CFrame }, -- the world against each part as built (a wreck's chunks: against each chunk's box)
	halves: { Vector3 },
	pieceOf: { number },
	partsOf: { { number } }, -- piece → its parts' places in `parts`
	collides: { boolean },
	queries: { boolean },
	solid: { boolean }, -- piece → whether any of its parts stops a shark
	pieces: { Break.Piece },
	links: { number }?, -- each piece's neighbours (the Model's BreakLinks, or Break.wreckLinks); nil from an old server
	ground: number, -- the pieces the world holds up (the Model's BreakGround); 0 for a wreck
	count: number,
	full: number,
	floorY: number,
	loose: number, -- the pieces shown loose
	mode: { number },
	entries: { [number]: Entry },
	nextRam: number, -- os.clock(): Breaking's own, not before then again
	usedAt: number, -- os.clock() it was last asked for: idle long enough and whole, a thing of parts lets it go
	-- A wreck drawn from its parts mesh: the mesh; each piece's chunk bone; the world against where that bone hangs
	-- now (it moves when the frame is put out of sight); the bone as built against the piece's middle, which a
	-- chunk is drawn from wherever its bone hangs; and whether its frame (what its ring bones carry) is in sight.
	rig: FishLooks.PartRig?,
	-- (and its chunks as unseen boxes, the ones the crash test uses, that stop a shark while they stand)
	hulls: Model?,
	hull: { [number]: BasePart },
	bones: { [number]: Bone },
	invHere: { [number]: CFrame },
	relBone: { [number]: CFrame },
	framed: boolean,
	-- Whether `rest`, `rel`, `collides` and `queries` are filled yet (prepare): not until a piece first changes.
	prepared: boolean,
}

-- A thing that breaks, as little as says where it is: eight fields, so a map's worth of them is small.
export type Thing = {
	id: number,
	kind: string,
	model: Model?, -- a thing's Model, or a wreck's blocks; nil for a wreck drawn from its parts mesh
	centre: Vector3, -- its box, sides along the world's axes
	half: Vector3,
	standing: number, -- the pieces shown standing (WHOLE while its detail isn't made)
	stamp: number, -- Breaking's own, for looking at a thing once a frame
	detail: Detail?,
}

-- What the server last said of a thing, and what you've done to it that it hasn't answered.
type State = {
	standing: number?, -- nil: never told, so whole
	loose: number,
	batchOf: { [number]: Break.Batch },
	hitOff: number, -- pieces your unanswered crash knocked off
	hitBatch: Break.Batch?,
	ate: number, -- pieces your unanswered eats took
}

local BreakLooks = {}

-- Every thing here now, by its id.
BreakLooks.things = {} :: { [number]: Thing }
-- Every loose piece on the move: read it, don't change it (Breaking eats from it).
BreakLooks.moving = {} :: { Entry }
-- And every one at rest: a heap by when each is next due a look (Break.dueAdd), so in no order to speak of. Read it,
-- don't change it. Breaking finds the ones round the mouth by where they lie (BreakLooks.restNear).
BreakLooks.resting = {} :: { Entry }
-- How many loose pieces are shown in all, on the move and at rest: Breaking reads it every step, to look no further
-- when there are none.
BreakLooks.loose = 0
-- Where your shark's mouth is, for a piece going into it (Breaking sets it).
BreakLooks.mouth = nil :: (() -> Vector3?)?
-- Where your shark's root is and how long it is, or nil if there's no shark (Breaking sets it): asked once each time
-- the big pieces at rest are looked at, for which of them stop it (Break.restSolid).
BreakLooks.shark = nil :: (() -> (Vector3?, number))?
-- Called with where, what and a piece's solid size when someone else's crash breaks something (Breaking plays its
-- dust and sound).
BreakLooks.onBroke = nil :: ((point: Vector3, kind: string, size: number) -> ())?

local things = BreakLooks.things
local moving = BreakLooks.moving
-- The loose pieces at rest again, filed by where they lie in cells of REST_CELL studs, and those of them big enough to
-- stop a shark.
local resting = BreakLooks.resting
local restCells: { [number]: { Entry } } = {}
local solids: { Entry } = {}
-- The widest ball of any piece at rest since none were.
local restWidest = 0
local states: { [number]: State } = {}
local stateCount = 0
local byModel: { [Instance]: Thing } = {}
local cells: { [number]: { Thing } } = {}
-- The things of parts whose detail is made: looked through every so often for what's idle (BreakLooks.trim).
local opened: { Thing } = {}
-- Wrecks you made that the server hasn't answered, by Break.wreckKey.
local provisional: { [number]: Thing } = {}
local rigsOut = 0 -- wrecks drawn from a parts mesh now
local blockFolder: Folder? = nil
local moveParts: { BasePart } = {}
local moveCFrames: { CFrame } = {}
local myUserId = 0
local player: Player? = nil
local studio = RunService:IsStudio()
-- The frame handler, while a loose piece is on the move.
local frames: RBXScriptConnection? = nil
local wake: () -> ()
-- The timer set for when the next piece at rest is due a look, and the server time it's set for.
local restTimer: thread? = nil
local restWake = math.huge
local onRest: () -> ()
-- The timer for the next look at which pieces at rest stop the shark, while there's a reason for one; and whether the
-- shark it's for is another shark than the last look's.
local solidTimer: thread? = nil
local solidFresh = false
local onSolid: () -> ()

local function cellKey(cx: number, cz: number): number
	return (cx + 32768) * 65536 + (cz + 32768)
end

local function restKey(where: Vector3): number
	return cellKey(math.floor(where.X / C.REST_CELL), math.floor(where.Z / C.REST_CELL))
end

-- For playtests, in Studio: what's held and what's running, on the player, written when it changes.
local said: { [string]: any } = {}
local function say(name: string, value: any)
	if said[name] ~= value then
		said[name] = value
		local me = player
		if me then
			me:SetAttribute(name, value)
		end
	end
end

local function note()
	if not studio then
		return
	end
	say("DebugDebris", #moving + #resting)
	say("DebugDebrisMoving", #moving)
	say("DebugBreakFrames", frames ~= nil)
	say("DebugBreakTimers", (if restTimer then 1 else 0) + (if solidTimer then 1 else 0))
	say("DebugBreakDetails", #opened)
	say("DebugBreakStates", stateCount)
end

-- Counts the loose pieces shown again: after any of them is added or goes.
local function tally()
	BreakLooks.loose = #moving + #resting
end

local function setState(id: number, state: State?)
	if (states[id] ~= nil) ~= (state ~= nil) then
		stateCount += if state then 1 else -1
	end
	states[id] = state :: State
end

local function stateOf(id: number): State
	local s = states[id]
	if s then
		return s
	end
	local fresh: State = { standing = nil, loose = 0, batchOf = {}, hitOff = 0, hitBatch = nil, ate = 0 }
	setState(id, fresh)
	return fresh
end

-- Sets the timer for the piece at rest that's due a look soonest, or takes it away when none is at rest. Called
-- whenever the heap's first may have changed.
local function armRest()
	local first = resting[1]
	local due = if first then first.due else math.huge
	if due == restWake then
		return
	end
	local timer = restTimer
	if timer then
		restTimer = nil
		task.cancel(timer)
	end
	restWake = due
	if first then
		restTimer = task.delay(math.max(due - workspace:GetServerTimeNow(), 0), onRest)
	end
end

-- Has the pieces at rest that could stop the shark looked at again in REST_LOOK seconds, if nothing has that in hand.
local function wakeSolid()
	if not solidTimer and #solids > 0 then
		solidTimer = task.delay(C.REST_LOOK, onSolid)
	end
end

-- With none of them left there's nothing to look at: the timer goes.
local function quietSolid()
	local timer = solidTimer
	if timer and #solids == 0 then
		solidTimer = nil
		solidFresh = false
		task.cancel(timer)
	end
end

-- Whether a piece at rest stops your shark, on its parts.
local function setSolid(entry: Entry, want: boolean)
	entry.restSolid = want
	local detail = entry.detail
	for _, j in detail.partsOf[entry.piece] do
		local part = detail.parts[j]
		part.CanCollide = want and detail.collides[j]
		part.CanQuery = want and detail.queries[j]
	end
end

-- Takes a piece out of the ones on the move.
local function unmove(entry: Entry)
	local at = entry.at
	if moving[at] == entry then
		local last = #moving
		local other = moving[last]
		moving[at] = other
		other.at = at
		moving[last] = nil
	end
end

-- Takes a piece out of everything that holds it at rest: the heap, the cell it lies in and the ones that could stop
-- the shark. (Before its `where` changes: that's what says which cell.) The caller sets the timers again.
local function unrest(entry: Entry)
	Break.dueTake(resting, entry)
	local key = restKey(entry.where)
	local list = restCells[key]
	local at = if list then table.find(list, entry) else nil
	if list and at then
		local last = #list
		list[at] = list[last]
		list[last] = nil
		if last == 1 then
			restCells[key] = nil
		end
	end
	if entry.restSolid ~= nil then
		entry.restSolid = nil
		local among = table.find(solids, entry)
		if among then
			local last = #solids
			solids[among] = solids[last]
			solids[last] = nil
		end
	end
	if #resting == 0 then
		restWidest = 0
	end
end

-- A piece at rest is on the move again (into your mouth, or to be placed afresh).
local function stir(entry: Entry)
	unrest(entry)
	entry.moving = true
	entry.at = #moving + 1
	moving[entry.at] = entry
end

local function dropEntry(entry: Entry)
	if entry.moving then
		unmove(entry)
	else
		unrest(entry)
		armRest()
		quietSolid()
	end
	entry.detail.entries[entry.piece] = nil
	tally()
end

-- Files a thing in the grid's cells its box lies in.
local function file(thing: Thing)
	local low, high = thing.centre - thing.half, thing.centre + thing.half
	local cell = C.GRID_CELL
	for cx = math.floor(low.X / cell), math.floor(high.X / cell) do
		for cz = math.floor(low.Z / cell), math.floor(high.Z / cell) do
			local key = cellKey(cx, cz)
			local list = cells[key]
			if not list then
				list = {}
				cells[key] = list
			end
			table.insert(list, thing)
		end
	end
end

-- And out of them again: the same cells, as its box doesn't change.
local function unfile(thing: Thing)
	local low, high = thing.centre - thing.half, thing.centre + thing.half
	local cell = C.GRID_CELL
	for cx = math.floor(low.X / cell), math.floor(high.X / cell) do
		for cz = math.floor(low.Z / cell), math.floor(high.Z / cell) do
			local key = cellKey(cx, cz)
			local list = cells[key]
			local at = if list then table.find(list, thing) else nil
			if list and at then
				local last = #list
				list[at] = list[last]
				list[last] = nil
				if last == 1 then
					cells[key] = nil
				end
			end
		end
	end
end

-- Takes a thing out of everything that holds it: the grid, the loose pieces shown, and what's known by its id.
local function forget(thing: Thing)
	if things[thing.id] == thing then
		things[thing.id] = nil
	end
	local detail = thing.detail
	if detail then
		for _, entry in detail.entries do
			if entry.moving then
				unmove(entry)
			else
				unrest(entry)
			end
		end
		table.clear(detail.entries)
		tally()
		armRest()
		quietSolid()
		local at = table.find(opened, thing)
		if at then
			opened[at] = opened[#opened]
			opened[#opened] = nil
		end
	end
	unfile(thing)
end

-- Puts a wreck's frame, what its ring bones carry (the vehicle's ribs, keel and engine), in or out of sight. Out, its
-- first ring is parked far off, and every chunk bone hanging from it is worked out from there.
local function frameShown(detail: Detail, shown: boolean)
	local rig = detail.rig
	if not rig or detail.framed == shown then
		return
	end
	detail.framed = shown
	local first = rig.rings[1]
	if not first then
		return
	end
	first.Transform = if shown then CFrame.identity else RING_PARKED
	local placed = rig.part.CFrame
	local base = placed * rig.rest[first.Name]
	local shift = if shown then CFrame.identity else base * RING_PARKED * base:Inverse()
	for i = 1, detail.count do
		local bone = detail.bones[i]
		if bone and bone:IsDescendantOf(first) then
			-- where its bone hangs now; the chunk itself is still drawn from where it was built (relBone)
			detail.invHere[i] = (shift * (placed * rig.rest[bone.Name])):Inverse()
		end
	end
	-- every loose chunk is placed again from where its bone hangs now
	local stirred = false
	for _, entry in detail.entries do
		if not entry.moving then
			stir(entry)
			stirred = true
		end
	end
	if stirred then
		armRest()
		wake()
	end
end

-- A thing's parts as they stand whole: where each is, where it sits against its piece's middle, and whether it
-- collides and is queried. Worked out the first time a piece of the thing changes, before anything of it is touched.
-- Most things the nose meets are never broken, and two of these four are a CFrame a part.
local function prepare(detail: Detail)
	if detail.prepared then
		return
	end
	detail.prepared = true
	local parts = detail.parts
	local n = #parts
	local rest: { CFrame } = table.create(n) :: any
	local rel: { CFrame } = table.create(n) :: any
	local collides: { boolean } = table.create(n) :: any
	local queries: { boolean } = table.create(n) :: any
	local pieces, pieceOf = detail.pieces, detail.pieceOf
	for j, part in parts do
		local cf = part.CFrame
		rest[j] = cf
		rel[j] = CFrame.new(-pieces[pieceOf[j]].centre) * cf
		collides[j] = part.CanCollide
		queries[j] = part.CanQuery
	end
	detail.rest, detail.rel, detail.collides, detail.queries = rest, rel, collides, queries
end

-- Shows piece i of a thing as `mode`; a loose one on `batch`'s path.
local function setPiece(thing: Thing, detail: Detail, i: number, mode: number, batch: Break.Batch?, now: number)
	prepare(detail)
	local old = detail.entries[i]
	if old then
		dropEntry(old)
	end
	local piece = detail.pieces[i]
	if mode == LOOSE and batch and now >= batch.t0 + Break.pieceTime(piece) then
		mode = GONE -- past its time already
	end
	detail.mode[i] = mode
	local bone = detail.bones[i]
	if bone then
		bone.Transform = if mode == GONE then CHUNK_PARKED else CFrame.identity
	end
	local hull = detail.hull[i]
	if hull then
		local stands = mode == STANDING
		hull.CanCollide, hull.CanQuery = stands, stands
	end
	for _, j in detail.partsOf[i] do
		local part = detail.parts[j]
		if mode == STANDING then
			part.CFrame = detail.rest[j]
			part.CanCollide = detail.collides[j]
			part.CanQuery = detail.queries[j]
			part.LocalTransparencyModifier = 0
		else
			part.CanCollide = false
			part.CanQuery = false
			part.LocalTransparencyModifier = if mode == GONE then 1 else 0
		end
	end
	if mode == LOOSE and batch then
		local at = #moving + 1
		local entry: Entry = {
			thing = thing,
			detail = detail,
			info = piece,
			piece = i,
			batch = batch,
			axis = Break.axis(batch, i),
			restAt = batch.t0 + Break.restTime(batch, i, piece, detail.def.float, detail.floorY),
			expireAt = batch.t0 + Break.pieceTime(piece),
			moving = true,
			restSolid = nil,
			where = piece.centre,
			fade = 0,
			swallowFrom = nil,
			swallowBorn = 0,
			at = at,
			due = 0,
		}
		detail.entries[i] = entry
		moving[at] = entry
		wake()
	end
	-- (one may have been added, and one taken out without dropEntry: the timer's own, as its time came)
	tally()
end

-- What a thing is made of, read off its parts (each part named by its piece's number), and the box that holds them.
local function survey(
	model: Model,
	def: BreakConfig.Kind,
	seedKey: number,
	floorY: number,
	clock: number
): (Detail, Vector3, Vector3)
	local parts: { BasePart } = {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			table.insert(parts, d)
		end
	end
	-- which pieces are joined and which the world holds up, as the server worked them out
	local linkText = model:GetAttribute("BreakLinks")
	local groundMask = model:GetAttribute("BreakGround")
	local n = #parts
	local inverse: { CFrame } = table.create(n) :: any
	local halves: { Vector3 } = table.create(n) :: any
	local pieceOf: { number } = table.create(n) :: any
	local centres: { Vector3 } = table.create(n) :: any
	local reaches: { number } = table.create(n) :: any
	local volumes: { number } = table.create(n) :: any
	local stops: { boolean } = table.create(n) :: any
	local count = 1
	local low = Vector3.new(math.huge, math.huge, math.huge)
	local high = -low
	for j, part in parts do
		local cf, size = part.CFrame, part.Size
		local at = cf.Position
		inverse[j] = cf:Inverse()
		halves[j] = size / 2
		local p = math.clamp(tonumber(part.Name) or 1, 1, C.MAX_PIECES)
		pieceOf[j] = p
		count = math.max(count, p)
		centres[j] = at
		reaches[j] = size.Magnitude / 2
		volumes[j] = size.X * size.Y * size.Z
		stops[j] = part.CanCollide
		local reach = Break.extent(cf, size)
		local a, b = at - reach, at + reach
		low = Vector3.new(math.min(low.X, a.X), math.min(low.Y, a.Y), math.min(low.Z, a.Z))
		high = Vector3.new(math.max(high.X, b.X), math.max(high.Y, b.Y), math.max(high.Z, b.Z))
	end
	local pieces = Break.pieces(centres, reaches, volumes, pieceOf, count)
	local partsOf: { { number } } = table.create(count) :: any
	local solid: { boolean } = table.create(count, false)
	for p = 1, count do
		partsOf[p] = {}
	end
	for j = 1, n do
		local p = pieceOf[j]
		table.insert(partsOf[p], j)
		if stops[j] then
			solid[p] = true
		end
	end
	local detail: Detail = {
		def = def,
		seedKey = seedKey,
		wreck = nil,
		parts = parts,
		-- (filled by prepare, the first time a piece changes)
		rest = NONE,
		rel = NONE,
		inverse = inverse,
		halves = halves,
		pieceOf = pieceOf,
		partsOf = partsOf,
		collides = NONE,
		queries = NONE,
		solid = solid,
		pieces = pieces,
		links = if type(linkText) == "string" then Break.decodeLinks(linkText, count) else nil,
		ground = if type(groundMask) == "number" then groundMask else 0,
		count = count,
		full = Break.full(count),
		floorY = floorY,
		loose = 0,
		mode = table.create(count, STANDING),
		entries = {},
		nextRam = -math.huge,
		usedAt = clock,
		rig = nil,
		hulls = nil,
		hull = NONE,
		bones = NONE,
		invHere = NONE,
		relBone = NONE,
		framed = true,
		prepared = false,
	}
	return detail, (low + high) / 2, (high - low) / 2
end

-- What a thing is made of: read off its parts the first time it's asked for, and kept while it's in use (a thing
-- that's broken, or that the nose keeps meeting). `clock` is os.clock() now.
function BreakLooks.open(thing: Thing, clock: number): Detail
	local had = thing.detail
	if had then
		had.usedAt = clock
		return had
	end
	-- (a wreck's is made with it, so this is a thing of parts, with its Model)
	local model = thing.model
	if not model then
		error("BreakLooks: a thing with neither a Model nor its detail")
	end
	local floor = model:GetAttribute("BreakFloor")
	local floorY: number = if type(floor) == "number" then floor else thing.centre.Y - thing.half.Y
	local detail = survey(model, C.KINDS[thing.kind], thing.id, floorY, clock)
	thing.detail = detail
	thing.standing = detail.full
	table.insert(opened, thing)
	note()
	return detail
end

-- A piece on the move has come to rest where it lies: out of the frame handler's list and into what looks at it only
-- when there's something to do. `shark` and `length` are your shark's root and length now (nil: there's no shark).
local function settle(entry: Entry, now: number, shark: Vector3?, length: number)
	unmove(entry)
	entry.moving = false
	local detail = entry.detail
	local info = entry.info
	-- when it's next due a look: its next quarter faded (a mesh's chunks can't each fade: a wreck's just go), or its end
	local left = entry.expireAt - now
	local _, wait = Break.fade(left)
	entry.due = now + math.max(if detail.rig then left else wait, 1e-3)
	Break.dueAdd(resting, entry)
	local key = restKey(entry.where)
	local list = restCells[key]
	if not list then
		list = {}
		restCells[key] = list
	end
	table.insert(list, entry)
	restWidest = math.max(restWidest, info.radius)
	-- Come to rest, a big piece stops a shark as it did standing (the user, 2026-11-13: big broken pieces could be swum
	-- through), but never one that shark can eat ("some debris that I eat still has collisions! Which pushes me back").
	-- (A wreck drawn from its mesh has bones for chunks, not parts.)
	if detail.rig == nil and info.size >= C.REST_SOLID and detail.solid[entry.piece] then
		entry.restSolid = false
		table.insert(solids, entry)
		if Break.restSolid(entry.where, info.radius, info.size, false, shark, length) then
			setSolid(entry, true)
		elseif shark and not Break.fits(info.size, length) then
			wakeSolid() -- (the shark's on it: it's looked at again until it's clear)
		end
	end
end

-- Shows a thing as the server last said, with what you've done to it since on top.
local function show(thing: Thing)
	local detail = BreakLooks.open(thing, os.clock())
	local id = thing.id
	local s = states[id]
	local standing = detail.full
	local loose = 0
	if s then
		standing = bit32.band(if s.standing then s.standing else detail.full, bit32.bnot(s.hitOff))
		loose = bit32.band(bit32.bor(bit32.band(s.loose, bit32.bnot(standing)), s.hitOff), bit32.bnot(s.ate))
	end
	-- a wreck's frame shows where chunks are off, until nothing of it stands
	frameShown(detail, standing ~= 0)
	local now = workspace:GetServerTimeNow()
	for i = 1, detail.count do
		local want = if Break.has(standing, i) then STANDING elseif Break.has(loose, i) then LOOSE else GONE
		local batch: Break.Batch? = nil
		if want == LOOSE and s then
			batch = s.batchOf[i] or s.hitBatch
			if not batch then
				want = GONE
			end
		end
		local mode = detail.mode[i]
		if mode == SWALLOWED and want == GONE then
			continue -- on its way down: it hides itself when it gets there
		end
		local entry = detail.entries[i]
		if want ~= mode or (want == LOOSE and entry and entry.batch ~= batch and not entry.swallowFrom) then
			-- a batch that says the same as the one it's on (your own crash, as the server tells it back) changes nothing
			local same = entry
				and batch
				and want == mode
				and entry.batch.t0 == batch.t0
				and entry.batch.seed == batch.seed
				and (entry.batch.velocity - batch.velocity).Magnitude < 1e-3
				and (entry.batch.point - batch.point).Magnitude < 1e-3
			if same and entry and batch then
				entry.batch = batch
			else
				setPiece(thing, detail, i, want, batch, now)
			end
		end
	end
	thing.standing, detail.loose = standing, loose
	-- Whole, with nothing of yours waiting on the server: there's nothing left to remember of it, and its detail can go
	-- once it's idle. (A whole thing never told of shows the same.)
	if s and standing == detail.full and loose == 0 and s.hitOff == 0 and s.ate == 0 and states[id] == s then
		setState(id, nil)
	end
	note()
end

-- A thing: with its detail if that's made already (a wreck's always is), else every piece standing.
local function newThing(id: number, kind: string, model: Model?, centre: Vector3, half: Vector3, detail: Detail?): Thing
	return {
		id = id,
		kind = kind,
		model = model,
		centre = centre,
		half = half,
		standing = if detail then detail.full else WHOLE,
		stamp = -1,
		detail = detail,
	}
end

-- A Model that breaks has arrived: a stub of it from what the server put on it, shown as it should be if the server
-- has said anything of it. Nothing is read off its parts, unless it's from a server that didn't say where its box is.
local function bind(model: Instance)
	if byModel[model] or not model:IsA("Model") then
		return
	end
	local id = model:GetAttribute("BreakId")
	local kind = model:GetAttribute("Break")
	local def = if type(kind) == "string" then C.KINDS[kind] else nil
	if type(id) ~= "number" or type(kind) ~= "string" or not def then
		return
	end
	local centre = model:GetAttribute("BreakCentre")
	local half = model:GetAttribute("BreakHalf")
	local thing: Thing
	if typeof(centre) == "Vector3" and typeof(half) == "Vector3" then
		thing = newThing(id, kind, model, centre, half, nil)
	else
		local floorY = model:GetAttribute("BreakFloor")
		if type(floorY) ~= "number" then
			return
		end
		local detail, middle, reach = survey(model, def, id, floorY, os.clock())
		if #detail.parts == 0 then
			return
		end
		thing = newThing(id, kind, model, middle, reach, detail)
		table.insert(opened, thing)
	end
	things[id] = thing
	byModel[model] = thing
	file(thing)
	if states[id] then
		show(thing)
	end
end

-- Its Model has streamed out, or gone: forget it. What the server said of it is kept.
local function unbind(model: Instance)
	local thing = byModel[model]
	if thing then
		byModel[model] = nil
		forget(thing)
		thing.detail = nil
		note()
	end
end

-- A wreck as blocks, one a chunk, turned as the vehicle was: for a place with no parts mesh of it.
local function blocksFor(species: string, def: BreakConfig.Kind, pieces: { Break.Piece }, frame: CFrame): Model
	local model = Instance.new("Model")
	model.Name = species
	local material = C.MATERIALS[def.material]
	local colour = if material then material.dust else Color3.fromRGB(130, 130, 130)
	for i, piece in pieces do
		local part = Instance.new("Part")
		part.Name = tostring(i)
		part.Anchored = true
		-- (solid while it stands, as a vehicle is: setPiece takes that away from a chunk that comes off)
		part.CanCollide, part.CanQuery, part.CanTouch = true, true, false
		part.CastShadow = false
		local side = 2 * C.CHUNK_SOLID * piece.radius
		part.Size = Vector3.new(side, side, side)
		part.CFrame = frame.Rotation + piece.centre
		-- (a plain part's own studs, and a shade a chunk, so the blocks read as the stud style's)
		local shade = 0.85 + 0.3 * ((i * 7) % 5) / 4
		part.Color = Color3.new(
			math.clamp(colour.R * shade, 0, 1),
			math.clamp(colour.G * shade, 0, 1),
			math.clamp(colour.B * shade, 0, 1)
		)
		part.Parent = model
	end
	model.Parent = blockFolder
	return model
end

-- The wreck a vehicle became: fish `index` of school `school`, hit where its middle was at `position` heading
-- `heading`, with the seabed under it at `floorY`. Drawn from its parts mesh if the place has one and not too many
-- are out, else as blocks.
local function makeWreck(
	id: number,
	species: string,
	school: number,
	index: number,
	position: Vector3,
	heading: Vector3,
	floorY: number
): Thing?
	local def = C.WRECKS[species]
	local prey = EatConfig.PREY[species]
	local info = FishConfig.SPECIES[species]
	if not def or not prey or not info then
		return nil
	end
	local data = Sections.of(species)
	local frame = Break.wreckFrame(position, heading)
	local scale = info.length / math.max(data.length, 1e-3)
	local pieces = Break.wreckPieces(data, frame, scale, prey.mass)
	local count = #pieces
	local wreck: Wreck = { school = school, index = index, species = species, position = position, heading = heading }
	local seedKey = Break.wreckKey(school, index)
	local clock = os.clock()
	local rig = if rigsOut < Quality.now.carcasses then FishLooks.takeRig(species) else nil
	local detail: Detail
	local model: Model? = nil
	if rig then
		rigsOut += 1
		rig.part.CFrame = frame * rig.offset
		rig.part.Transparency = 0
		-- tinted as it was in its school
		FishLooks.tint(rig.part, school, index)
		local inverse: { CFrame } = table.create(count) :: any
		local halves: { Vector3 } = table.create(count) :: any
		local pieceOf: { number } = table.create(count) :: any
		local bones: { [number]: Bone } = {}
		local invHere: { [number]: CFrame } = {}
		local relBone: { [number]: CFrame } = {}
		local placed = rig.part.CFrame
		local hulls = Instance.new("Model")
		hulls.Name = species
		local hull: { [number]: BasePart } = {}
		for i, piece in pieces do
			local side = C.CHUNK_SOLID * piece.radius
			inverse[i] = CFrame.new(-piece.centre)
			halves[i] = Vector3.new(side, side, side)
			pieceOf[i] = i
			local box = Instance.new("Part")
			box.Name = tostring(i)
			box.Anchored = true
			box.Transparency = 1
			box.CanCollide, box.CanQuery, box.CanTouch = true, true, false
			box.CastShadow = false
			box.Size = Vector3.new(2 * side, 2 * side, 2 * side)
			box.CFrame = CFrame.new(piece.centre)
			box.Parent = hulls
			hull[i] = box
			local chunk = data.chunks[i]
			local bone = rig.bones[chunk.bone]
			local rest = rig.rest[chunk.bone]
			if bone and rest then
				local here = placed * rest
				bones[i] = bone
				invHere[i] = here:Inverse()
				relBone[i] = CFrame.new(-piece.centre) * here
			end
		end
		local drawn: Detail = {
			def = def,
			seedKey = seedKey,
			wreck = wreck,
			-- (it has no parts: its chunks are its mesh's bones)
			parts = NONE,
			rest = NONE,
			rel = NONE,
			inverse = inverse,
			halves = halves,
			pieceOf = pieceOf,
			partsOf = table.create(count, NONE),
			collides = NONE,
			queries = NONE,
			solid = table.create(count, true),
			pieces = pieces,
			links = Break.wreckLinks(pieces),
			ground = 0,
			count = count,
			full = Break.full(count),
			floorY = floorY,
			loose = 0,
			mode = table.create(count, STANDING),
			entries = {},
			nextRam = -math.huge,
			usedAt = clock,
			rig = rig,
			hulls = hulls,
			hull = hull,
			bones = bones,
			invHere = invHere,
			relBone = relBone,
			framed = true,
			prepared = true,
		}
		detail = drawn
		hulls.Parent = blockFolder
	else
		local blocks = blocksFor(species, def, pieces, frame)
		detail = survey(blocks, def, seedKey, floorY, clock)
		-- (its pieces are the chunks' own, not what its blocks would give: the server's are, and so are its joins; each
		-- part against its piece's middle is worked out from these pieces, when a piece first changes: prepare)
		detail.pieces = pieces
		detail.links = Break.wreckLinks(pieces)
		detail.ground = 0
		detail.wreck = wreck
		model = blocks
	end
	local centre, half = Break.bounds(pieces)
	local thing = newThing(id, species, model, centre, half, detail)
	things[id] = thing
	file(thing)
	return thing
end

-- A wreck is gone: its mesh goes back to its pool, or its blocks go, and it's forgotten with what was said of it.
local function removeWreck(thing: Thing)
	local detail = thing.detail
	forget(thing)
	setState(thing.id, nil)
	thing.detail = nil
	local model = thing.model
	if model then
		thing.model = nil
		model:Destroy()
	end
	if not detail then
		return
	end
	local wreck = detail.wreck
	if wreck then
		local key = Break.wreckKey(wreck.school, wreck.index)
		if provisional[key] == thing then
			provisional[key] = nil
		end
	end
	local rig = detail.rig
	if rig then
		detail.rig = nil
		rigsOut -= 1
		FishLooks.giveRig(rig)
	end
	local hulls = detail.hulls
	if hulls then
		detail.hulls = nil
		table.clear(detail.hull)
		hulls:Destroy()
	end
	note()
end

-- The things whose boxes may lie in the square from (minX, minZ) to (maxX, maxZ), into `out`; returns how many.
-- A thing in several cells comes once: `stamp` is any number not used for the last call.
function BreakLooks.near(minX: number, minZ: number, maxX: number, maxZ: number, stamp: number, out: { Thing }): number
	local cell = C.GRID_CELL
	local n = 0
	for cx = math.floor(minX / cell), math.floor(maxX / cell) do
		for cz = math.floor(minZ / cell), math.floor(maxZ / cell) do
			local list = cells[cellKey(cx, cz)]
			if list then
				for _, thing in list do
					if thing.stamp ~= stamp then
						thing.stamp = stamp
						n += 1
						out[n] = thing
					end
				end
			end
		end
	end
	return n
end

-- The loose pieces at rest that may lie within `reach` studs of (x, z) across the ground, each by `sphere` times its
-- own ball: into `out` from 1; returns how many. (Breaking: what the mouth could reach.) With fewer at rest than
-- there are cells to look in, it's all of them.
function BreakLooks.restNear(x: number, z: number, reach: number, sphere: number, out: { Entry }): number
	local total = #resting
	if total == 0 then
		return 0
	end
	local far = reach + sphere * restWidest
	local cell = C.REST_CELL
	local x0, x1 = math.floor((x - far) / cell), math.floor((x + far) / cell)
	local z0, z1 = math.floor((z - far) / cell), math.floor((z + far) / cell)
	if (x1 - x0 + 1) * (z1 - z0 + 1) >= total then
		for k = 1, total do
			out[k] = resting[k]
		end
		return total
	end
	local n = 0
	for cx = x0, x1 do
		for cz = z0, z1 do
			local list = restCells[cellKey(cx, cz)]
			if list then
				for _, entry in list do
					n += 1
					out[n] = entry
				end
			end
		end
	end
	return n
end

-- Whether a thing is one of your own wrecks the server hasn't answered: nothing can be claimed on it yet.
function BreakLooks.unanswered(thing: Thing): boolean
	return thing.id >= PROVISIONAL
end

-- Your own crash, shown before the server answers: `off` come off `thing` on `batch`'s path.
function BreakLooks.predictHit(thing: Thing, off: number, batch: Break.Batch)
	local s = stateOf(thing.id)
	s.hitOff = bit32.bor(s.hitOff, off)
	s.hitBatch = batch
	show(thing)
end

-- The server has answered your crash on thing `id`: what it said stands (it told everyone, you too, before it
-- answered), or if it refused, the thing goes back to how it was.
function BreakLooks.settleHit(id: number)
	local s = states[id]
	if s then
		s.hitOff = 0
		s.hitBatch = nil
	end
	local thing = things[id]
	if thing then
		show(thing)
	end
end

-- Your own crash into a vehicle, shown before the server answers: fish `index` of `school` is out of its school and a
-- wreck where it was, whole until predictHit says what came off. Nil if it can't be made.
function BreakLooks.predictWreck(
	school: CalmSchool.School,
	index: number,
	position: Vector3,
	heading: Vector3,
	floorY: number
): Thing?
	local id = school.record.id
	local key = Break.wreckKey(id, index)
	if provisional[key] then
		return nil
	end
	local thing = makeWreck(PROVISIONAL + key, school.record.species, id, index, position, heading, floorY)
	if thing then
		provisional[key] = thing
		FishLooks.hide(school, index, true)
	end
	return thing
end

-- The server refused your crash into fish `index` of school `school`: the wreck you showed goes, and the vehicle is
-- back in its school.
function BreakLooks.dropWreck(school: number, index: number)
	local thing = provisional[Break.wreckKey(school, index)]
	if thing then
		removeWreck(thing)
	end
	local found = FishLooks.byId(school)
	if found then
		FishLooks.hide(found, index, false)
	end
end

-- Your own eat, shown before the server answers: piece i of `thing` goes into your mouth.
function BreakLooks.predictEat(thing: Thing, i: number)
	local detail = thing.detail
	if not detail then
		return
	end
	local s = stateOf(thing.id)
	s.ate = bit32.replace(s.ate, 1, i - 1)
	local entry = detail.entries[i]
	if entry then
		if not entry.moving then
			stir(entry)
			armRest()
			quietSolid()
		end
		entry.swallowFrom = entry.where
		entry.swallowBorn = os.clock()
		entry.restSolid = nil
		detail.mode[i] = SWALLOWED
		-- on its way into your mouth it stops nothing, even a piece that had come to rest solid
		for _, j in detail.partsOf[i] do
			local part = detail.parts[j]
			part.CanCollide = false
			part.CanQuery = false
		end
		wake()
	end
	detail.loose = bit32.replace(detail.loose, 0, i - 1)
end

-- The server has answered your eat of piece i of thing `id`: it's eaten (it told everyone), or it's shown again.
function BreakLooks.settleEat(id: number, i: number)
	local s = states[id]
	if s then
		s.ate = bit32.replace(s.ate, 0, i - 1)
	end
	local thing = things[id]
	if thing then
		show(thing)
	end
end

-- Your shark has changed: it's another length, or (`fresh`) another shark than the last one. Which pieces at rest stop
-- it is looked at again; another shark is stopped by none of them until it's clear of it.
function BreakLooks.sharkChanged(fresh: boolean)
	if #solids > 0 then
		solidFresh = solidFresh or fresh
		if fresh then
			-- another shark: looked at now, so nothing it's inside of stops it for a look's time first (it did for a
			-- quarter of a second, and the engine pushed the new body out of what it lay in: found by review)
			local timer = solidTimer
			if timer then
				solidTimer = nil
				task.cancel(timer)
			end
			onSolid()
		else
			wakeSolid()
		end
	end
end

local function onBroke(
	id: number,
	standing: number,
	off: number,
	t0: number,
	px: number,
	py: number,
	pz: number,
	vx: number,
	vy: number,
	vz: number,
	by: number
)
	local s = stateOf(id)
	local thing = things[id]
	local detail = if thing then thing.detail else nil
	local point = Vector3.new(px, py, pz)
	if off ~= 0 then
		local batch: Break.Batch = {
			t0 = t0,
			point = point,
			velocity = Vector3.new(vx, vy, vz),
			-- (a thing's hits are seeded by its id, a wreck's by its school and place: a wreck always has its detail)
			seed = Break.seed(if detail then detail.seedKey else id, t0),
		}
		for i = 1, C.MAX_PIECES do
			if Break.has(off, i) then
				s.batchOf[i] = batch
			end
		end
	end
	s.standing = standing
	s.loose = bit32.bor(bit32.band(s.loose, bit32.bnot(standing)), off)
	if not thing then
		-- Its Model isn't here (streamed out). Told it's whole again (the server's word for that: nothing off, at a
		-- time; a joiner's catching up carries no time), there's nothing to keep of it, unless a hit or an eat of
		-- this player's still waits on the server: without this its state waited for its Model to come back.
		if off == 0 and t0 ~= 0 and s.hitOff == 0 and s.ate == 0 then
			setState(id, nil)
		end
		return
	end
	local made = BreakLooks.open(thing, os.clock())
	if standing == made.full and off == 0 then
		-- whole again: nothing of the last break is left (and show, finding nothing to remember of it, forgets it)
		table.clear(s.batchOf)
		s.loose = 0
	end
	show(thing)
	-- someone else's crash, as it happens (not a joiner's catching up): its dust and its sound
	local hook = BreakLooks.onBroke
	if hook and off ~= 0 and by ~= myUserId and workspace:GetServerTimeNow() - t0 < 2 then
		hook(point, thing.kind, made.pieces[1].size)
	end
end

local function onPiecesGone(id: number, loose: number, _eater: number)
	local s = stateOf(id)
	s.loose = loose
	local thing = things[id]
	if thing then
		show(thing)
	end
end

-- A vehicle became a wreck. If it's the one you made and showed already, that wreck takes the server's id, with what
-- you did to it still held until the server answers; otherwise it's made here.
local function onWrecked(
	id: number,
	speciesIndex: number,
	school: number,
	index: number,
	_t: number,
	px: number,
	py: number,
	pz: number,
	hx: number,
	hy: number,
	hz: number,
	floorY: number
)
	local species = FishConfig.ORDER[speciesIndex]
	if not species then
		return
	end
	-- an id used again: whatever had it is gone
	local stale = things[id]
	if stale then
		removeWreck(stale)
	end
	setState(id, nil)
	local position, heading = Vector3.new(px, py, pz), Vector3.new(hx, hy, hz)
	local key = Break.wreckKey(school, index)
	local mine = provisional[key]
	if mine then
		provisional[key] = nil
		local made = mine.detail
		local was = if made then made.wreck else nil
		local held = states[mine.id]
		setState(mine.id, nil)
		if made and was and (was.position - position).Magnitude < 0.05 and (was.heading - heading).Magnitude < 0.01 then
			-- the same wreck: it's the server's now
			things[mine.id] = nil
			mine.id = id
			things[id] = mine
			setState(id, held)
			if made.floorY ~= floorY then
				made.floorY = floorY
				-- its loose pieces come to rest by the server's seabed, not the one found here
				local now = workspace:GetServerTimeNow()
				for i = 1, made.count do
					local entry = made.entries[i]
					if entry and not entry.swallowFrom then
						setPiece(mine, made, i, LOOSE, entry.batch, now)
					end
				end
			end
			note()
			return
		end
		-- the server had it somewhere else: its wreck replaces yours, with what you did to it
		removeWreck(mine)
		setState(id, held)
	end
	local thing = makeWreck(id, species, school, index, position, heading, floorY)
	if thing and states[id] then
		show(thing)
	end
end

local function onWreckGone(id: number)
	local thing = things[id]
	local detail = if thing then thing.detail else nil
	if thing and detail and detail.wreck then
		removeWreck(thing)
	end
	setState(id, nil)
	note()
end

-- The timer's: every piece at rest that's due a look gets it. One past its time is gone; one fading shows its next
-- quarter; each is then due again when that next changes. Then the timer is set for the next one due.
local function tendRest()
	restTimer = nil
	restWake = math.huge
	local now = workspace:GetServerTimeNow()
	while true do
		local entry = resting[1]
		if not entry or entry.due > now then
			break
		end
		local detail = entry.detail
		local i = entry.piece
		local left = entry.expireAt - now
		if not (left > 0) then
			-- its time is up (or isn't a number at all, which counts as up, so nothing is waited on for good)
			-- (out of what holds it first, so the timer isn't set again for each one that goes)
			unrest(entry)
			detail.entries[i] = nil
			setPiece(entry.thing, detail, i, GONE, nil, now)
			detail.loose = bit32.replace(detail.loose, 0, i - 1)
			continue
		end
		local fade, wait = Break.fade(left)
		if detail.rig then
			wait = left
		elseif fade ~= entry.fade then
			entry.fade = fade
			for _, j in detail.partsOf[i] do
				detail.parts[j].LocalTransparencyModifier = fade / 4
			end
		end
		-- (always later than now, so the loop gets on)
		entry.due = now + math.max(wait, 1e-3)
		Break.dueMoved(resting, entry)
	end
	armRest()
	quietSolid()
	note()
end
onRest = Probe.handler("BreakLooks", tendRest)

-- The timer's: which of the big pieces at rest stop your shark, from where it is and how long it is now. One it's on
-- stops it only once it's clear, so while there's one of those this looks again in REST_LOOK seconds; otherwise not
-- until the shark changes (BreakLooks.sharkChanged) or another piece comes to rest under it.
local function tendSolid()
	solidTimer = nil
	local sharkOf = BreakLooks.shark
	local shark: Vector3? = nil
	local length = 0
	if sharkOf then
		shark, length = sharkOf()
	end
	local fresh = solidFresh
	solidFresh = false
	local waiting = false
	for k = #solids, 1, -1 do
		local entry = solids[k]
		local info = entry.info
		local stops = entry.restSolid == true and not fresh
		local want = Break.restSolid(entry.where, info.radius, info.size, stops, shark, length)
		if want ~= entry.restSolid then
			setSolid(entry, want)
		end
		if not want and shark and not Break.fits(info.size, length) then
			waiting = true
		end
	end
	if waiting then
		wakeSolid()
	end
	note()
end
onSolid = Probe.handler("BreakLooks", tendSolid)

-- The frame handler's: every piece on the move is put where it is now. One that has come to rest, or is over this
-- device's budget, is put where it rests and handed on (settle); with none left on the move the handler goes.
local function update()
	local count = #moving
	local now = workspace:GetServerTimeNow()
	local clock = os.clock()
	local budget = Quality.now.debris
	local moved = 0
	local n = 0
	-- (your shark's mouth and its place are asked for at most once a frame, and only if something needs them)
	local mouthAsked, mouth: Vector3? = false, nil
	local sharkAsked, shark: Vector3?, length = false, nil, 0
	local rested = false
	if count > 0 then
		Sight.refresh()
	end
	for k = count, 1, -1 do
		local entry = moving[k]
		local thing = entry.thing
		local detail = entry.detail
		local i = entry.piece
		local piece = entry.info
		local turn: CFrame
		local from = entry.swallowFrom
		if from then
			-- into your mouth, then gone
			local u = (clock - entry.swallowBorn) / C.PIECE_SUCK
			if not mouthAsked then
				mouthAsked = true
				local mouthOf = BreakLooks.mouth
				mouth = if mouthOf then mouthOf() else nil
			end
			local into = mouth
			if u >= 1 or not into then
				setPiece(thing, detail, i, GONE, nil, now)
				continue
			end
			local at = from:Lerp(into, u * u)
			entry.where = at
			turn = CFrame.new(at)
		else
			local left = entry.expireAt - now
			if not (left > 0) then
				setPiece(thing, detail, i, GONE, nil, now)
				detail.loose = bit32.replace(detail.loose, 0, i - 1)
				continue
			end
			if left < C.PIECE_FADE then
				-- (a mesh's chunks can't each fade: a wreck's just go)
				local fade = Break.fade(left)
				if fade ~= entry.fade then
					entry.fade = fade
					for _, j in detail.partsOf[i] do
						detail.parts[j].LocalTransparencyModifier = fade / 4
					end
				end
			end
			local rests = now >= entry.restAt
			moved += 1
			if moved > budget then
				-- over this device's budget: it's put where it will come to rest, and left
				rests = true
			end
			local at, angle = Break.pieceAt(
				entry.batch,
				i,
				piece,
				detail.def.float,
				detail.floorY,
				if rests then entry.restAt else now
			)
			entry.where = at
			if rests then
				if not sharkAsked then
					sharkAsked = true
					local sharkOf = BreakLooks.shark
					if sharkOf then
						shark, length = sharkOf()
					end
				end
				settle(entry, now, shark, length)
				rested = true
			elseif not Sight.sees(at, piece.radius) then
				continue
			end
			turn = CFrame.new(at) * CFrame.fromAxisAngle(entry.axis, angle)
		end
		local bone = detail.bones[i]
		if bone then
			-- a chunk of a parts mesh: its bone, turned about from where it hangs
			bone.Transform = detail.invHere[i] * (turn * detail.relBone[i])
		else
			for _, j in detail.partsOf[i] do
				n += 1
				moveParts[n] = detail.parts[j]
				moveCFrames[n] = turn * detail.rel[j]
			end
		end
	end
	for k = #moveParts, n + 1, -1 do
		moveParts[k] = nil
		moveCFrames[k] = nil
	end
	if n > 0 then
		workspace:BulkMoveTo(moveParts, moveCFrames, Enum.BulkMoveMode.FireCFrameChanged)
	end
	if rested then
		armRest()
	end
	if #moving == 0 then
		-- nothing on the move: nothing to do each frame until something breaks again, or goes into your mouth
		table.clear(moveParts)
		table.clear(moveCFrames)
		local connection = frames
		if connection then
			frames = nil
			connection:Disconnect()
		end
	end
	if rested or not frames then
		note()
	end
end

function wake()
	if not frames then
		frames = Probe.connect(RunService.PreRender, "BreakLooks", update)
		note()
	end
end

-- How many loose pieces are shown, and how many of them are moving.
function BreakLooks.stats(): (number, number)
	return #moving + #resting, #moving
end

-- Lets go of what things are made of where nothing needs it: a thing of parts that's whole, with nothing of yours
-- waiting on the server, that nothing has asked about (the nose at its box, a change to it) for FishConfig.POOL_IDLE
-- seconds (POOL_IDLE_TIGHT while memory is tight). It's read off its parts again if it's ever needed. Breaking calls
-- this every few seconds. `clock` is os.clock() now.
function BreakLooks.trim(clock: number)
	local idle = if Quality.tight then FishConfig.POOL_IDLE_TIGHT else FishConfig.POOL_IDLE
	for k = #opened, 1, -1 do
		local thing = opened[k]
		local detail = thing.detail
		if
			not detail
			or (
				states[thing.id] == nil
				and thing.standing == detail.full
				and detail.loose == 0
				and next(detail.entries) == nil
				and clock - detail.usedAt >= idle
			)
		then
			thing.detail = nil
			thing.standing = WHOLE
			opened[k] = opened[#opened]
			opened[#opened] = nil
		end
	end
	note()
end

function BreakLooks.start()
	player = Players.LocalPlayer
	myUserId = if player then player.UserId else 0
	Sight.start()
	-- (wrecks stand with the vehicles' bodies: what your shark's ground ray and the offline session's stand-in for
	-- physics look at)
	blockFolder = VehicleBodies.folder()
	CollectionService:GetInstanceAddedSignal("Breakable"):Connect(function(model)
		-- (its attributes and parts come just after it on some paths in: look once they're here)
		task.defer(bind, model)
	end)
	CollectionService:GetInstanceRemovedSignal("Breakable"):Connect(unbind)
	for _, model in CollectionService:GetTagged("Breakable") do
		bind(model)
	end
	Net.Broke.On(onBroke)
	Net.PiecesGone.On(onPiecesGone)
	Net.Wrecked.On(onWrecked)
	Net.WreckGone.On(onWreckGone)
end

return BreakLooks
