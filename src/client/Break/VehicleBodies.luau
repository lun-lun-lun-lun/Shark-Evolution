--!strict
-- Spec: wiki/systems/destruction.md (Solid vehicles)
-- Vehicles are solid to your shark. A vehicle in a school is data, drawn from a pooled part that stops nothing; so
-- for each vehicle near your shark this keeps a body where it is: a copy of the part it's drawn from, unseen, that
-- your shark's own physics collides with and its ground ray finds. So the shark is stopped by a hull, shoved by one
-- that sails into it, and can land on a deck and be carried along (each body moves as its vehicle does, and the
-- engine's friction carries what rests on it, as a conveyor's does). Only your own shark needs them, since each
-- client simulates its own: there are at most BODY_MAX, round your shark alone.
--
-- A body is where its vehicle is at this frame's school time (SchoolView), shoves included (CalmSchool.push), and
-- goes the moment the vehicle leaves its school (eaten, bitten or wrecked: your own crash hides it at once, before
-- the engine's step, so a vehicle you break never stops you). Breaking runs this from the shark controller's step,
-- after its crash test.
--
-- A body no vehicle needs waits out of the world for the next of its species; a species' spares nothing has taken or
-- given back for FishConfig.POOL_IDLE seconds are destroyed (POOL_IDLE_TIGHT while memory is tight), as every other
-- pool's are: each is a whole copy of the vehicle's mesh.
--
-- This decides nothing the server checks: where your shark can be is its own client's physics (D4).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Break = require(Shared:WaitForChild("Break"):WaitForChild("Break"))
local BreakConfig = require(Shared:WaitForChild("Break"):WaitForChild("BreakConfig"))
local CalmSchool = require(Shared:WaitForChild("Fish"):WaitForChild("CalmSchool"))
local FishConfig = require(Shared:WaitForChild("Fish"):WaitForChild("FishConfig"))
local Client = script.Parent.Parent
local FishLooks = require(Client:WaitForChild("Fish"):WaitForChild("FishLooks"))
local SchoolView = require(Client:WaitForChild("Fish"):WaitForChild("SchoolView"))
local SharkController = require(Client:WaitForChild("Movement"):WaitForChild("SharkController"))
local Quality = require(Client:WaitForChild("Quality"))

local C = BreakConfig

type Body = {
	part: BasePart,
	species: string,
	school: number, -- the school its vehicle is in, by id, and its place there
	index: number,
	size: Vector3, -- the part's size at its species' own size
	scale: number, -- the size it's at now, as a share of that
	last: Vector3, -- where its vehicle was at the last step
	velocity: Vector3, -- how fast its vehicle is moving, studs a second
	fresh: boolean, -- just placed: no velocity to speak of yet
	seen: number, -- the step it was last wanted at
}

local VehicleBodies = {}

-- This step's schools of vehicles, of those gathered this frame (SchoolView), nearest the camera first, and how far
-- from its path's middle each one's fish can be: found once a step (VehicleBodies.gather), for the crash test's look
-- along the nose (Breaking) and the bodies here. Read them, don't change them.
VehicleBodies.schools = {} :: { CalmSchool.School }
VehicleBodies.reaches = {} :: { number }

local bodies: { [number]: Body } = {} -- by Break.wreckKey(school, place in it)
local byPart: { [Instance]: Body } = {} -- every body there is, out or spare, by its part
local spare: { [string]: { Body } } = {}
local spareAt: { [string]: number } = {} -- os.clock() a species' spares were last taken from or given to
local spares = 0 -- how many bodies wait out of the world
local trimAt = 0
local folder: Folder? = nil
local stepNow = 0
local out = 0 -- how many bodies are out now
local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Include
local schoolsNow = VehicleBodies.schools
local reachesNow = VehicleBodies.reaches
local gathered = 0
-- This step's vehicles in range: their keys, how far off, and where and how they are.
local keys: { number } = {}
local ids: { number } = {}
local indexes: { number } = {}
local gaps: { number } = {}
local places: { Vector3 } = {}
local ways: { Vector3 } = {}
local names: { string } = {}
local scales: { number } = {}
local order: { number } = {}
local studio = RunService:IsStudio()

local function nearer(a: number, b: number): boolean
	return gaps[a] < gaps[b]
end

-- For playtests, in Studio: how many bodies wait out of the world, on the player.
local function note()
	if studio then
		local player = Players.LocalPlayer
		if player and player:GetAttribute("DebugBodySpares") ~= spares then
			player:SetAttribute("DebugBodySpares", spares)
		end
	end
end

-- Where the bodies are: Workspace's VehicleBodies folder, made when first asked for. Wrecks stand in it too
-- (BreakLooks): everything in it stops your shark and can be landed on.
function VehicleBodies.folder(): Folder
	local made = folder
	if not made then
		local new = Instance.new("Folder")
		new.Name = "VehicleBodies"
		new.Parent = workspace
		folder = new
		rayParams.FilterDescendantsInstances = { new }
		return new
	end
	return made
end

local function take(species: string, scale: number, clock: number): Body
	local pool = spare[species]
	local body = if pool then table.remove(pool) else nil
	if body then
		spares -= 1
		spareAt[species] = clock
	else
		local part = FishLooks.solid(species)
		body = {
			part = part,
			species = species,
			school = 0,
			index = 0,
			size = part.Size,
			scale = 1,
			last = Vector3.zero,
			velocity = Vector3.zero,
			fresh = true,
			seen = 0,
		}
		byPart[part] = body
	end
	local made = body :: Body
	if made.scale ~= scale then
		made.scale = scale
		made.part.Size = made.size * scale
	end
	made.fresh = true
	made.velocity = Vector3.zero
	made.part.Parent = VehicleBodies.folder()
	return made
end

local function release(key: number, body: Body, clock: number)
	bodies[key] = nil
	out -= 1
	body.part.Parent = nil
	local species = body.species
	local pool = spare[species]
	if not pool then
		pool = {}
		spare[species] = pool
	end
	table.insert(pool, body)
	spares += 1
	spareAt[species] = clock
end

-- A species' spare bodies nothing has taken or given back for a while go, every FishConfig.POOL_CHECK seconds, and
-- what's known of them by their parts with them. Until 2026-11-21 a session kept every body it had ever made.
local function trim(clock: number)
	trimAt = clock + FishConfig.POOL_CHECK
	local idle = if Quality.tight then FishConfig.POOL_IDLE_TIGHT else FishConfig.POOL_IDLE
	for species, pool in spare do
		if clock - (spareAt[species] or 0) >= idle then
			for _, body in pool do
				byPart[body.part] = nil
				body.part:Destroy()
			end
			spares -= #pool
			spare[species] = nil
			spareAt[species] = nil
		end
	end
	note()
end

-- Finds this step's schools of vehicles among those gathered this frame, once, for everything that looks at vehicles
-- this step: VehicleBodies.schools and VehicleBodies.reaches, from 1. Returns how many. Breaking calls it at the start
-- of each step, before its crash test and VehicleBodies.step.
function VehicleBodies.gather(): number
	local schools, found = SchoolView.near()
	local t = SchoolView.time()
	local n = 0
	for k = 1, found do
		local school = schools[k]
		local record = school.record
		if not C.WRECKS[record.species] or record.alive == 0 then
			continue
		end
		n += 1
		schoolsNow[n] = school
		-- how far from its path's middle any of its school could be: said from its path's bounds alone
		reachesNow[n] = math.max(record.radiusX, record.radiusZ)
			+ record.rise
			+ school.spread
			+ school.wander
			+ CalmSchool.scatterReach(school, t)
	end
	for k = gathered, n + 1, -1 do
		schoolsNow[k] = nil
		reachesNow[k] = nil
	end
	gathered = n
	return n
end

-- Puts a body where each vehicle near the shark is, and takes away the bodies of those that aren't near or aren't
-- in their schools any more. `dt` is the step's seconds, for how fast each is moving, and `clock` os.clock() now. It
-- goes by this step's schools of vehicles (VehicleBodies.gather).
function VehicleBodies.step(root: BasePart, length: number, dt: number, clock: number)
	stepNow += 1
	local centre = root.Position
	local range = C.BODY_RANGE + C.BODY_LENGTHS * length
	local n = 0
	for k = 1, gathered do
		local school = schoolsNow[k]
		local record = school.record
		-- none of its school could be that near
		if (record.center - centre).Magnitude - reachesNow[k] - school.bodyRadius > range then
			continue
		end
		local positions, headings = SchoolView.fish(school, true)
		if not positions or not headings then
			continue
		end
		for i = 1, school.count do
			if not CalmSchool.alive(school, i) or FishLooks.isHidden(school, i) then
				continue
			end
			local gap = (positions[i] - centre).Magnitude - school.bodyRadius * school.scale[i]
			if gap > range then
				continue
			end
			n += 1
			keys[n] = Break.wreckKey(record.id, i)
			ids[n] = record.id
			indexes[n] = i
			gaps[n] = gap
			places[n] = positions[i]
			ways[n] = headings[i]
			names[n] = record.species
			scales[n] = school.scale[i]
			order[n] = n
		end
	end
	-- The nearest BODY_MAX of them.
	if n > C.BODY_MAX then
		for k = #order, n + 1, -1 do
			order[k] = nil
		end
		table.sort(order, nearer)
		n = C.BODY_MAX
	end
	for k = 1, n do
		local j = order[k]
		local key = keys[j]
		local body: Body = bodies[key]
		if not body then
			local fresh = take(names[j], scales[j], clock)
			fresh.school, fresh.index = ids[j], indexes[j]
			bodies[key] = fresh
			out += 1
			body = fresh
		end
		local at, forward = places[j], ways[j]
		-- As it's drawn (FishLooks): its back toward the sky, as near as its heading lets it be.
		local level = Vector3.yAxis - forward * forward.Y
		local up = if level.Magnitude > 1e-3 then level.Unit else Vector3.zAxis
		body.part.CFrame = FishLooks.cframeFor(body.species, at, forward, up)
		if body.fresh or dt <= 0 then
			body.fresh = false
			body.velocity = Vector3.zero
		else
			body.velocity = (at - body.last) / dt
		end
		-- An anchored part given a velocity carries what rests on it by the engine's friction, as a conveyor does: on
		-- land your shark is the engine's to move (SharkController), so a deck carries it so (2026-11-13). Along the
		-- level only: a boat rising and falling on the swell moves its body's place, which the engine pushes a shark
		-- resting on it up by; given that as a velocity too, which changes sharply from frame to frame (a fishing
		-- boat's went from +6 to −17 studs a second in a tenth of one), the deck threw what lay on it.
		local velocity = body.velocity
		body.part.AssemblyLinearVelocity = Vector3.new(velocity.X, 0, velocity.Z)
		body.last = at
		body.seen = stepNow
	end
	if out > n then
		for key, body in bodies do
			if body.seen ~= stepNow then
				release(key, body, clock)
			end
		end
		note()
	end
	if clock >= trimAt then
		trim(clock)
	end
end

-- How many bodies are out now, and how many wait out of the world.
function VehicleBodies.count(): (number, number)
	return out, spares
end

-- The vehicle whose body a ray from `from` by `step` meets first: its school's id and its place there, how far along
-- the ray, and where. Nil if it meets none, or meets a wreck first (which stands in the same folder, and is a
-- thing: BreakLooks).
function VehicleBodies.ahead(from: Vector3, step: Vector3): (number?, number, number, Vector3)
	if out == 0 then
		return nil, 0, 0, from
	end
	local hit = workspace:Raycast(from, step, rayParams)
	local body = if hit then byPart[hit.Instance] else nil
	if not hit or not body then
		return nil, 0, 0, from
	end
	return body.school, body.index, hit.Distance, hit.Position
end

function VehicleBodies.start()
	local made = VehicleBodies.folder()
	-- What your shark can stand on, besides the world: a deck carries it by its velocity (VehicleBodies.step).
	SharkController.alsoGround = { made }
end

return VehicleBodies
