--!strict
--!native
-- Spec: wiki/systems/fish-simulation.md (Drawing)
-- The calm schools near you this frame, gathered once and evaluated at most once, for everything on the client that
-- draws or touches fish: FishLooks, PeopleLooks, eating and the sharks' eyes. No one loops over every school.
--
-- Each frame (the first caller's refresh) it reads the schools round the camera and the mouth from a static grid
-- (SchoolGrid), keeps those whose fish could be within their draw radius (plus DRAW_HYSTERESIS, so a school at the
-- edge doesn't come and go) or within reach of the mouth, sorts them nearest first, and marks which the camera can
-- see. A school's fish are evaluated when first asked for in a frame and kept: asked for exactly, they're always this
-- frame's; asked for loosely, a school past LOD_NEAR studs is re-evaluated every LOD_EVERY[1] frames and past
-- LOD_FAR every LOD_EVERY[2], staggered by its id, and keeps its last positions in between.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Probe = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))
local Fish = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Fish")
local CalmSchool = require(Fish:WaitForChild("CalmSchool"))
local FishConfig = require(Fish:WaitForChild("FishConfig"))
local SchoolGrid = require(Fish:WaitForChild("SchoolGrid"))

local C = FishConfig

local SchoolView = {}

local schools: { CalmSchool.School } = {}
local indexOf: { [CalmSchool.School]: number } = {}
local grid = SchoolGrid.new(C.VIEW_CELL)
local seen: { number } = {}
local found: { number } = {}
local mark = 0

-- This frame's gathered schools, nearest first, and per school (by index): its gap, whether the camera sees it.
local near: { CalmSchool.School } = {}
local nearGap: { number } = {}
local nearCount = 0
-- Gathered in grid order, then sorted by a number key (the gap in 1/16 studs, then the gather order): table.sort on
-- plain numbers is 3-30 times quicker than an insertion sort once there are more than a few dozen.
local unsorted: { CalmSchool.School } = {}
local unsortedGap: { number } = {}
local keys: { number } = {}
local gapOf: { number } = {}
local visibleOf: { boolean } = {}
local inNear: { number } = {} -- the frame a school was last gathered

-- Evaluated fish: a slot of positions and headings per gathered school, and the frame it was last evaluated.
local slotOf: { number } = {}
local slotPos: { { Vector3 } } = {}
local slotDir: { { Vector3 } } = {}
local slotFrame: { number } = {}
local freeSlots: { number } = {}
local active: { number } = {} -- schools holding a slot

-- How far off schools start skipping frames, as a share of LOD_NEAR and LOD_FAR: under 1 on weak devices (Quality).
local lodScale = 1
local frame = 0 -- counts frames (Heartbeat), so every PreRender handler in a frame sees the same one
local refreshed = -1
local now = 0
local eye = Vector3.zero
local mouth: Vector3? = nil
local mouthReach = 0
-- For benches and tests: a view and time to use instead of the camera's and the server clock.
type View = { cframe: CFrame, fov: number, aspect: number, t: number }
local fixedView: View? = nil

-- The camera's frustum: its axes and the cosines and sines of its half angles.
local camLook, camRight, camUp = Vector3.zAxis, Vector3.xAxis, Vector3.yAxis
local cosX, sinX, cosY, sinY = 1, 0, 1, 0

local function file(k: number, school: CalmSchool.School)
	indexOf[school] = k
	SchoolGrid.add(grid, k, school)
	seen[k] = 0
	gapOf[k] = math.huge
	visibleOf[k] = false
	inNear[k] = -1
	slotOf[k] = 0
end

-- A new set of schools (FishLooks, on FishSchools): forget the old.
function SchoolView.reset(list: { CalmSchool.School })
	schools = list
	table.clear(indexOf)
	grid = SchoolGrid.new(C.VIEW_CELL)
	table.clear(seen)
	table.clear(gapOf)
	table.clear(visibleOf)
	table.clear(inNear)
	table.clear(slotOf)
	table.clear(active)
	table.clear(freeSlots)
	for slot = 1, #slotPos do
		table.insert(freeSlots, slot)
	end
	nearCount = 0
	table.clear(near)
	for k, school in list do
		file(k, school)
	end
	refreshed = -1
end

-- More schools of the same set (FishLooks, on FishSchoolsMore).
function SchoolView.add(list: { CalmSchool.School })
	for _, school in list do
		table.insert(schools, school)
		file(#schools, school)
	end
	refreshed = -1
end

function SchoolView.schools(): { CalmSchool.School }
	return schools
end

-- Where your shark's mouth is and how far it reaches (Eating, every frame): schools within reach of it are gathered
-- even when they're too small to draw.
function SchoolView.setMouth(at: Vector3?, reach: number)
	mouth = at
	mouthReach = reach
end

local function gather(k: number)
	local school = schools[k]
	local record = school.record
	local center = record.center
	-- A school scattering reaches that much further (CalmSchool.scatter).
	local scatter = CalmSchool.scatterReach(school, now)
	local gap = (center - eye).Magnitude - math.max(record.radiusX, record.radiusZ) - school.spread - scatter
	local keep = gap < grid.drawRadius[k] + C.DRAW_HYSTERESIS
	local m = mouth
	if not keep and m then
		keep = (center - m).Magnitude - grid.bound[k] - scatter < mouthReach
	end
	if not keep then
		return
	end
	gapOf[k] = gap
	inNear[k] = frame
	-- The camera sees it unless its whole sphere is outside a side of the frustum or behind the camera.
	local d = center - eye
	local r = grid.bound[k] + school.bodyRadius + C.VIEW_MARGIN + scatter
	local z = d:Dot(camLook)
	local x = d:Dot(camRight)
	local y = d:Dot(camUp)
	visibleOf[k] = z >= -r
		and -x * cosX + z * sinX >= -r
		and x * cosX + z * sinX >= -r
		and -y * cosY + z * sinY >= -r
		and y * cosY + z * sinY >= -r
	nearCount += 1
	unsorted[nearCount], unsortedGap[nearCount] = school, gap
	keys[nearCount] = math.floor((gap + 10000) * 16) * 65536 + nearCount
end

-- Gathers this frame's schools, once a frame however many ask.
function SchoolView.refresh()
	if refreshed == frame then
		return
	end
	refreshed = frame
	local cf: CFrame, fov: number, aspect: number
	local view = fixedView
	if view then
		cf, fov, aspect, now = view.cframe, view.fov, view.aspect, view.t
	else
		local camera = workspace.CurrentCamera
		if not camera then
			return
		end
		now = workspace:GetServerTimeNow()
		cf, fov = camera.CFrame, camera.FieldOfView
		local viewport = camera.ViewportSize
		aspect = viewport.X / math.max(viewport.Y, 1)
	end
	eye = cf.Position
	camLook, camRight, camUp = cf.LookVector, cf.RightVector, cf.UpVector
	local halfY = math.rad(fov) / 2
	local halfX = math.atan(math.tan(halfY) * aspect)
	cosX, sinX, cosY, sinY = math.cos(halfX), math.sin(halfX), math.cos(halfY), math.sin(halfY)

	mark += 1
	local n = SchoolGrid.query(grid, eye.X, eye.Z, C.DRAW_RADIUS + C.DRAW_HYSTERESIS, seen, mark, found, 0)
	local m = mouth
	if m then
		n = SchoolGrid.query(grid, m.X, m.Z, mouthReach, seen, mark, found, n)
	end
	nearCount = 0
	for i = 1, n do
		gather(found[i])
	end
	-- Nearest first.
	for j = #keys, nearCount + 1, -1 do
		keys[j] = nil
	end
	table.sort(keys)
	for j = 1, nearCount do
		local i = keys[j] % 65536
		near[j], nearGap[j] = unsorted[i], unsortedGap[i]
	end
	for j = #near, nearCount + 1, -1 do
		near[j] = nil
		nearGap[j] = nil
	end
	-- Schools that left hand their slots back.
	local j = 1
	while j <= #active do
		local k = active[j]
		if inNear[k] ~= frame then
			table.insert(freeSlots, slotOf[k])
			slotOf[k] = 0
			active[j] = active[#active]
			active[#active] = nil
		else
			j += 1
		end
	end
end

-- The schools within `lead` studs of being drawn, or drawn already, at a quality level whose fishRadius is `scale`: the
-- nearest of its fish could be nearer the camera than its species' draw radius times `scale`, plus `lead`. What's
-- likely to come into view next, for FishLooks to load ahead (not every frame); a ship drawn from 2,500 studs is one
-- from `lead` past that, as a sardine is from `lead` past its 260. Fills `out` from 1, in no order, with each one's gap
-- in `gaps` (studs from the camera to the nearest its fish could be, as SchoolView.gap has it for a gathered school),
-- and returns how many.
local aroundFound: { number } = {}
function SchoolView.around(lead: number, scale: number, out: { CalmSchool.School }, gaps: { number }): number
	SchoolView.refresh()
	mark += 1
	-- (an ordinary species' reach. The grid hands a wide school over from wherever it could be drawn and WIDE_PAD
	-- further, and further again by what this asks past DRAW_RADIUS + DRAW_HYSTERESIS: tests/SchoolGrid.spec.luau
	-- holds every quality level's lead to that, and finds every school this keeps among what the query gives)
	local radius = FishConfig.DRAW_RADIUS * scale + lead
	local found_ = SchoolGrid.query(grid, eye.X, eye.Z, radius, seen, mark, aroundFound, 0)
	local drawRadius = grid.drawRadius
	local n = 0
	for i = 1, found_ do
		local k = aroundFound[i]
		local school = schools[k]
		local record = school.record
		local gap = (record.center - eye).Magnitude - math.max(record.radiusX, record.radiusZ) - school.spread
		if gap < drawRadius[k] * scale + lead then
			n += 1
			out[n], gaps[n] = school, gap
		end
	end
	for i = #out, n + 1, -1 do
		out[i] = nil
		gaps[i] = nil
	end
	return n
end

-- This frame's schools near the camera or the mouth, nearest first, and how many.
function SchoolView.near(): ({ CalmSchool.School }, number)
	SchoolView.refresh()
	return near, nearCount
end

-- Studs from the camera to the nearest a school's fish could be (its path's centre less its radii), this frame.
function SchoolView.gap(school: CalmSchool.School): number
	local k = indexOf[school]
	return if k then gapOf[k] else math.huge
end

-- Whether the camera could see any of a school's fish this frame.
function SchoolView.visible(school: CalmSchool.School): boolean
	local k = indexOf[school]
	return k ~= nil and visibleOf[k]
end

-- The server time this frame's fish are at.
function SchoolView.time(): number
	SchoolView.refresh()
	return now
end

-- A gathered school's fish: positions and headings (1..count), and whether they were evaluated this frame. `exact`
-- asks for this frame's; otherwise a far school may keep its last positions (LOD_NEAR, LOD_FAR, LOD_EVERY). Nil for
-- a school not gathered this frame.
function SchoolView.fish(school: CalmSchool.School, exact: boolean): ({ Vector3 }?, { Vector3 }?, boolean)
	local k = indexOf[school]
	if not k or inNear[k] ~= frame then
		return nil, nil, false
	end
	local slot = slotOf[k]
	if slot == 0 then
		slot = table.remove(freeSlots) or (#slotPos + 1)
		if not slotPos[slot] then
			slotPos[slot] = table.create(C.MAX_COUNT, Vector3.zero)
			slotDir[slot] = table.create(C.MAX_COUNT, Vector3.zero)
		end
		slotOf[k] = slot
		slotFrame[slot] = -math.huge
		table.insert(active, k)
	end
	local pos, dir = slotPos[slot], slotDir[slot]
	local last = slotFrame[slot]
	if last == frame then
		return pos, dir, true
	end
	if not exact and last > -math.huge then
		local gap = gapOf[k]
		local every = if gap > C.LOD_FAR * lodScale
			then C.LOD_EVERY[2]
			elseif gap > C.LOD_NEAR * lodScale then C.LOD_EVERY[1]
			else 1
		if every > 1 and (frame + school.record.id) % every ~= 0 and frame - last < every then
			return pos, dir, false
		end
	end
	CalmSchool.evaluate(school, now, pos, dir)
	slotFrame[slot] = frame
	return pos, dir, true
end

-- The last positions evaluated for a gathered school, without evaluating (nil if it has none): for look targets.
function SchoolView.cached(school: CalmSchool.School): { Vector3 }?
	local k = indexOf[school]
	if not k or inNear[k] ~= frame then
		return nil
	end
	local slot = slotOf[k]
	return if slot ~= 0 and slotFrame[slot] > -math.huge then slotPos[slot] else nil
end

-- The same, but only if they were worked out within the last few frames: a school being drawn in view is worked out
-- at least every LOD_EVERY[2] frames, so nil here means nothing is working the school out any more and what's kept is
-- where its fish were, not where they are.
function SchoolView.fresh(school: CalmSchool.School): { Vector3 }?
	local k = indexOf[school]
	if not k or inNear[k] ~= frame then
		return nil
	end
	local slot = slotOf[k]
	return if slot ~= 0 and frame - slotFrame[slot] <= C.LOD_EVERY[2] + 1 then slotPos[slot] else nil
end

-- Far schools start skipping frames at `scale` times LOD_NEAR and LOD_FAR (1: as the config has them).
function SchoolView.setLod(scale: number)
	lodScale = scale
end

-- For benches and tests: draw from `cframe` (vertical field of view `fov` degrees, width over height `aspect`) at
-- server time `t` instead of the camera and clock, and step to the next frame by hand (nil goes back to the camera).
function SchoolView.setView(cframe: CFrame?, fov: number?, aspect: number?, t: number?)
	fixedView = if cframe then { cframe = cframe, fov = fov or 70, aspect = aspect or 16 / 9, t = t or 0 } else nil
end

function SchoolView.nextFrame()
	frame += 1
end

function SchoolView.start()
	Probe.connect(RunService.Heartbeat, "SchoolView", function()
		frame += 1
	end)
end

return SchoolView
