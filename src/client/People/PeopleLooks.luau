--!strict
-- Spec: wiki/systems/people.md (Draw)
-- Draws the people nearest the camera: of the calm schools of avatar species (swimmers, divers, mermaids, sirens,
-- beach walkers and idlers) SchoolView gathered this frame, the MAX_DRAWN nearest live ones within DRAW_RADIUS (a
-- person already drawn stays until FishConfig.DRAW_HYSTERESIS further), each a clone of the look its seed
-- picks (ReplicatedStorage.PeopleAvatars, built by the server), posed where the school puts it and playing Roblox's
-- own walk, idle, swim or swim-idle animation. Its root is anchored and its limbs hang off it on their joints, so
-- nothing simulates physics. Beach people stand on the ground under them; swimmers, divers and mermaids lie along
-- their way; sirens hang upright where they are. At most one new avatar is made a frame, and a person's animation is
-- stopped while the camera can't see it, and on a weak device while it's far off (PeopleConfig.STILL_*). Cosmetic only.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CalmSchool = require(Shared:WaitForChild("Fish"):WaitForChild("CalmSchool"))
local FishConfig = require(Shared:WaitForChild("Fish"):WaitForChild("FishConfig"))
local PeopleConfig = require(Shared:WaitForChild("People"):WaitForChild("PeopleConfig"))
local FishLooks = require(script.Parent.Parent:WaitForChild("Fish"):WaitForChild("FishLooks"))
local SchoolView = require(script.Parent.Parent:WaitForChild("Fish"):WaitForChild("SchoolView"))
local Quality = require(script.Parent.Parent:WaitForChild("Quality"))
local SharkController = require(script.Parent.Parent:WaitForChild("Movement"):WaitForChild("SharkController"))

local C = PeopleConfig

local PeopleLooks = {}

type Person = {
	key: number,
	look: string, -- the template it was cloned from
	model: Model,
	root: BasePart,
	lift: number, -- root above the feet, studs
	track: AnimationTrack?,
	still: boolean, -- its animation is stopped: the camera can't see it, or it's far off on a weak device
	seen: boolean, -- the camera could see it at the last look
	ground: number,
	groundAt: number,
	lookAt: number, -- os.clock() its look was last checked against its slot's template
}

-- A drawn person's look is checked against its slot's template (which may have loaded since) this often, not every
-- frame: finding the template and naming its build cost two strings and two engine calls a person a frame.
local LOOK_CHECK = 1

local folder: Folder
local avatars: Folder
local drawn: { [number]: Person } = {}
-- Spare avatars by look, out of the world, each with when it was put there. They don't stay: a whole Roblox character
-- is hundreds of instances with its own meshes and textures, so a spare nothing has worn for FishConfig.POOL_IDLE
-- seconds is destroyed, as a look's are at once when its slot's avatar has been built again since (trimPool).
local free: { [string]: { Model } } = {}
local freeAt: { [Model]: number } = {}
local spares = 0
local animations: { [string]: Animation } = {}
local rayParams = RaycastParams.new()
-- The nearest candidates this frame, kept sorted: key, school, index, position, heading, distance.
local nearKey: { number } = table.create(C.MAX_DRAWN, 0)
local nearSchool: { CalmSchool.School } = {}
local nearIndex: { number } = table.create(C.MAX_DRAWN, 0)
local nearPos: { Vector3 } = table.create(C.MAX_DRAWN, Vector3.zero)
local nearDir: { Vector3 } = table.create(C.MAX_DRAWN, Vector3.zero)
local nearDist: { number } = table.create(C.MAX_DRAWN, 0)
local nearFresh: { boolean } = table.create(C.MAX_DRAWN, false) -- its place was worked out this frame
local nearSeen: { boolean } = table.create(C.MAX_DRAWN, false) -- the camera could see its school this frame
local wanted: { [number]: boolean } = {}
local moveParts: { BasePart } = {}
local moveCFrames: { CFrame } = {}

-- The look person i of `school` wears: its slot's avatar once it has loaded, the default ("0") until then. Weak
-- devices draw people from fewer of the slots (Quality's peopleLooks): each different avatar drawn is its own
-- textures and meshes in memory, several MB on a phone, and the engine keeps them long after the person has gone.
local function lookForSeed(seed: number, i: number): Instance?
	local looks = math.clamp(Quality.now.peopleLooks, 1, C.TEMPLATES)
	local slot = 1 + CalmSchool.hash32(seed, 1000 + i) % looks
	return avatars:FindFirstChild(tostring(slot)) or avatars:FindFirstChild("0")
end

local function lookFor(school: CalmSchool.School, i: number): Instance?
	return lookForSeed(school.record.seed, i)
end

local function animation(id: string): Animation
	local cached = animations[id]
	if cached then
		return cached
	end
	local made = Instance.new("Animation")
	made.AnimationId = id
	animations[id] = made
	return made
end

-- An avatar of a look, out of its spares or cloned, parented, with its animation loaded, and playing if `play`.
local function take(template: Model, anim: string, play: boolean): (Model, BasePart, number, AnimationTrack?)
	local pool = free[template.Name .. ":" .. tostring(template:GetAttribute("Build"))]
	local reused: Model? = if pool then table.remove(pool) else nil
	local m: Model
	if reused then
		m = reused
		freeAt[reused] = nil
		spares -= 1
	else
		m = template:Clone()
		for _, d in m:GetDescendants() do
			if d:IsA("BasePart") then
				d.Anchored = false
			end
		end
	end
	local root = (
		m:FindFirstChild("HumanoidRootPart")
		or m.PrimaryPart
		or m:FindFirstChildWhichIsA("BasePart")
	) :: BasePart
	root.Anchored = true
	m.Parent = folder
	local humanoid = m:FindFirstChildOfClass("Humanoid")
	local rig = m:GetAttribute("Rig")
	local lift = if rig == "R6" then 3 else (if humanoid then humanoid.HipHeight else 2) + root.Size.Y / 2
	local track: AnimationTrack? = nil
	if humanoid then
		local animator = humanoid:FindFirstChildOfClass("Animator")
		if not animator then
			local made = Instance.new("Animator")
			made.Parent = humanoid
			animator = made
		end
		local ids = C.ANIMATIONS[if rig == "R6" then "R6" else "R15"]
		local id = ids[anim] or ids.idle
		local ok, loaded = pcall(function()
			return (animator :: Animator):LoadAnimation(animation(id))
		end)
		if ok and loaded then
			loaded.Looped = true
			if play then
				loaded:Play(0)
			end
			track = loaded
		end
	end
	return m, root, lift, track
end

-- Starts a person's animation again after it was stopped, eased in from its rest pose over `fade` seconds, and at its
-- own place in the loop (by its key) once the animation's length is known: a beach of walkers coming into view
-- together would otherwise all start on the same foot.
local function resume(track: AnimationTrack, key: number, fade: number)
	track:Play(fade)
	local length = track.Length
	if length > 0 then
		track.TimePosition = (key * 0.618034 % 1) * length
	end
end

-- Puts an avatar away as a spare of its look, or destroys it when there are enough spares already.
local function shelve(look: string, model: Model, track: AnimationTrack?)
	if track then
		track:Stop(0)
		track:Destroy()
	end
	if spares >= C.POOL_SPARE then
		model:Destroy()
		return
	end
	model.Parent = nil
	local pool = free[look]
	if not pool then
		pool = {}
		free[look] = pool
	end
	table.insert(pool, model)
	freeAt[model] = os.clock()
	spares += 1
end

local function release(person: Person)
	drawn[person.key] = nil
	shelve(person.look, person.model, person.track)
end

-- Spares nothing has worn for a while go, and a look's go at once when its slot wears another avatar now (its own
-- loaded, or the server built it again): nothing will ask for that look again.
local trimAt = 0
local function trimPool(clock: number)
	if clock < trimAt then
		return
	end
	trimAt = clock + FishConfig.POOL_CHECK
	local idle = if Quality.tight then FishConfig.POOL_IDLE_TIGHT else FishConfig.POOL_IDLE
	for look, pool in free do
		local slot = string.match(look, "^[^:]+") or look
		local template = avatars:FindFirstChild(slot)
		local current = template ~= nil and look == slot .. ":" .. tostring(template:GetAttribute("Build"))
		for k = #pool, 1, -1 do
			local model = pool[k]
			if not current or clock - (freeAt[model] or 0) >= idle then
				table.remove(pool, k)
				freeAt[model] = nil
				spares -= 1
				model:Destroy()
			end
		end
		if #pool == 0 then
			free[look] = nil
		end
	end
end

local function update()
	local camera = workspace.CurrentCamera
	if not camera or not avatars then
		return
	end
	local eye = camera.CFrame.Position
	local count = 0
	local near, nearCount = SchoolView.near()
	local reach = C.DRAW_RADIUS + FishConfig.DRAW_HYSTERESIS
	-- Weak devices draw fewer avatars at once (Quality): each is a whole Roblox character.
	local most = math.max(1, math.floor(C.MAX_DRAWN * Quality.now.people + 0.5))
	for j = 1, nearCount do
		local school = near[j]
		local species = school.species
		if species.draw ~= "avatar" or SchoolView.gap(school) > reach then
			continue
		end
		local record = school.record
		-- Far off they're placed on their school's turns, as fish are (SchoolView's LOD): they walk and swim slowly.
		local pos, dir, fresh = SchoolView.fish(school, false)
		if not pos or not dir then
			continue
		end
		local seen = SchoolView.visible(school)
		for i = 1, school.count do
			if not CalmSchool.alive(school, i) or FishLooks.isHidden(school, i) then
				continue
			end
			local distance = (pos[i] - eye).Magnitude
			local limit = if drawn[record.id * 64 + i] then reach else C.DRAW_RADIUS
			if distance > limit or (count >= most and distance >= nearDist[count]) then
				continue
			end
			-- Insert, keeping the nearest `most` sorted.
			count = math.min(count + 1, most)
			local k = count
			while k > 1 and nearDist[k - 1] > distance do
				nearKey[k], nearSchool[k], nearIndex[k] = nearKey[k - 1], nearSchool[k - 1], nearIndex[k - 1]
				nearPos[k], nearDir[k], nearDist[k] = nearPos[k - 1], nearDir[k - 1], nearDist[k - 1]
				nearFresh[k], nearSeen[k] = nearFresh[k - 1], nearSeen[k - 1]
				k -= 1
			end
			nearKey[k], nearSchool[k], nearIndex[k] = record.id * 64 + i, school, i
			nearPos[k], nearDir[k], nearDist[k] = pos[i], dir[i], distance
			nearFresh[k], nearSeen[k] = fresh, seen
		end
	end

	table.clear(wanted)
	table.clear(moveParts)
	table.clear(moveCFrames)
	local clock = os.clock()
	if spares > 0 then
		trimPool(clock)
	end
	if count == 0 and next(drawn) == nil then
		return
	end
	-- At most one avatar is made a frame, the nearest not yet drawn: each is a whole character cloned (or a spare
	-- parented) and an animation loaded, and a beach coming into range at once made a dozen in one frame (1.9 to 3.5
	-- ms on a PC, 2026-11-09). The rest come on the frames after, nearest first.
	local built = false
	local stillPast = C.STILL_RADIUS[Quality.pace] or math.huge
	-- (far from the camera and from your own shark: the camera sits 2.4 of a shark's lengths behind it, so for a
	-- shark 35 studs long the people at its own nose were past the line from the camera alone, and never moved)
	local mine = SharkController.state
	local mineAt: Vector3? = if mine then mine.position else nil
	for k = 1, count do
		local key, school, i = nearKey[k], nearSchool[k], nearIndex[k]
		wanted[key] = true
		local species = school.species
		local existing: Person? = drawn[key]
		if not existing and built then
			continue
		end
		local placed = existing ~= nil
		local seen = nearSeen[k]
		if not existing or clock - existing.lookAt >= LOOK_CHECK then
			local template = lookFor(school, i)
			if not template or not template:IsA("Model") then
				continue
			end
			local look = template.Name .. ":" .. tostring(template:GetAttribute("Build"))
			if existing and existing.look == look then
				existing.lookAt = clock
			elseif not built then
				if existing then
					release(existing) -- its own look has loaded since
					placed = false
				end
				built = true
				local off = nearDist[k]
				if mineAt and off > stillPast then
					off = math.min(off, (nearPos[k] - mineAt).Magnitude)
				end
				local still = not seen or off > stillPast + C.STILL_HYSTERESIS
				local model, root, lift, track = take(template, species.anim or "idle", not still)
				local made: Person = {
					key = key,
					look = look,
					model = model,
					root = root,
					lift = lift,
					track = track,
					still = still,
					seen = seen,
					ground = nearPos[k].Y,
					groundAt = -math.huge,
					lookAt = clock,
				}
				existing = made
				drawn[key] = made
			end
			-- (else its own look has loaded since, and this frame's one avatar is made: it wears the old one until its
			-- turn, looked at again next frame)
		end
		local p = existing :: Person
		-- Its animation plays only while it could be on screen, and on a weak device only near the camera
		-- (PeopleConfig.STILL_RADIUS): stopped, the engine has no track to work out and no rig to pose for it.
		local still = not seen
		if seen and nearDist[k] > stillPast then
			local off = nearDist[k]
			if mineAt then
				off = math.min(off, (nearPos[k] - mineAt).Magnitude)
			end
			if off > stillPast then
				still = p.still or off > stillPast + C.STILL_HYSTERESIS
			end
		end
		if still ~= p.still then
			p.still = still
			local track = p.track
			if track and still then
				track:Stop(if seen then C.STILL_FADE else 0)
			elseif track then
				-- One the camera has only now come round to is in its stride at once, as it was before people
				-- were stopped out of view (it came onto the screen stiff, bending into its stroke: found by
				-- review); one in view that had stopped for being far off eases back in.
				resume(track, key, if p.seen then C.STILL_FADE else 0)
			end
		end
		p.seen = seen
		-- Out of the camera's view, or between its school's turns, it stays where it is (once it's been put somewhere).
		if placed and (not nearFresh[k] or not seen) then
			continue
		end
		local at, heading = nearPos[k], nearDir[k]
		local level = Vector3.new(heading.X, 0, heading.Z)
		level = if level.Magnitude > 1e-3 then level.Unit else Vector3.new(0, 0, -1)
		local cframe: CFrame
		if species.anim == "swim" then
			-- Lying face down along its way: head forward, back up.
			local along = if species.habitat == "surface" then level else heading
			cframe = CFrame.fromMatrix(at, along:Cross(Vector3.yAxis).Unit, along)
		elseif species.anim == "tread" then
			-- Upright in the water where it is, facing its way.
			cframe = CFrame.lookAt(at, at + level)
		else
			-- Standing on the ground under it.
			if clock - p.groundAt > C.GROUND_CHECK then
				p.groundAt = clock
				local hit = workspace:Raycast(at + Vector3.new(0, 6, 0), Vector3.new(0, -14, 0), rayParams)
				p.ground = if hit then hit.Position.Y else at.Y
			end
			local feet = Vector3.new(at.X, p.ground + p.lift, at.Z)
			cframe = CFrame.lookAt(feet, feet + level)
		end
		table.insert(moveParts, p.root)
		table.insert(moveCFrames, cframe)
	end
	for key, person in drawn do
		if not wanted[key] then
			release(person)
		end
	end
	if #moveParts > 0 then
		workspace:BulkMoveTo(moveParts, moveCFrames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

-- A pooled avatar for a person a shark has bitten, wearing the look it wears in its school. Give it back.
export type Borrowed = { look: string, model: Model, root: BasePart, lift: number, track: AnimationTrack? }

function PeopleLooks.borrow(seed: number, school: number, index: number, species: string): Borrowed?
	if not avatars then
		return nil
	end
	local found = FishLooks.byId(school)
	local template = lookForSeed(if found then found.record.seed else seed, index)
	if not template or not template:IsA("Model") then
		return nil
	end
	local kind = FishConfig.SPECIES[species]
	local model, root, lift, track = take(template, if kind and kind.anim then kind.anim else "swim", true)
	return {
		look = template.Name .. ":" .. tostring(template:GetAttribute("Build")),
		model = model,
		root = root,
		lift = lift,
		track = track,
	}
end

function PeopleLooks.giveBack(person: Borrowed)
	shelve(person.look, person.model, person.track)
end

-- How many spare avatars are kept out of the world now (for playtests and the soak).
function PeopleLooks.spares(): number
	return spares
end

-- How many people are drawn now (for playtests).
function PeopleLooks.count(): number
	local n = 0
	for _ in drawn do
		n += 1
	end
	return n
end

function PeopleLooks.start()
	folder = Instance.new("Folder")
	folder.Name = "PeopleLooks"
	folder.Parent = workspace
	local world = workspace:FindFirstChild("Map") or workspace:FindFirstChild("DevWorld")
	rayParams.FilterType = Enum.RaycastFilterType.Include
	rayParams.FilterDescendantsInstances = if world then { world } else {}
	task.spawn(function()
		avatars = ReplicatedStorage:WaitForChild("PeopleAvatars") :: Folder
	end)
	Probe.connect(RunService.PreRender, "PeopleLooks", update)
end

return PeopleLooks
