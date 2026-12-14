--!strict
-- Spec: wiki/systems/shark-movement.md (Speed rings)
-- Lays out the speed rings as the server starts (the user's list, 2026-11-13: "Add rings that boost your speed around
-- the map") and builds them in workspace.SpeedRings, where every client finds them: a Model a ring, its pivot facing the
-- way through and its radius in its Radius attribute, of RingConfig.SEGMENTS neon blocks that stop nothing and are
-- found by no query. Seeded, so every server of a place has the same rings.
--
-- Each one is in open water, checked against the world before it's built (rendering's rule for what the server
-- places): under the sea's lowest by its swell and SURFACE_CLEAR, over the seabed by FLOOR_CLEAR, nothing of the world
-- within CLEAR of its edge (the world's real shapes, as SharkController's probe looks), a clear run of APPROACH studs
-- into it from either side, and at least SPACING from the rest. The speed check sees sharks go through them
-- (MovementGuard); the client surges its own (SharkController).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MovementGuard = require(script.Parent.MovementGuard)

local Shared = ReplicatedStorage:WaitForChild("Shared")
local RingConfig = require(Shared.Movement.RingConfig)
local SpeedRings = require(Shared.Movement.SpeedRings)
local SwimStep = require(Shared.Movement.SwimStep)
local WaterConfig = require(Shared.Water.WaterConfig)

local C = RingConfig

local RingService = {}

local rings: { SpeedRings.Ring } = {}

-- The map's half-width from its data (Shared.Map.MapData), or nil in a place without the map.
local function mapHalf(): number?
	local folder = Shared:FindFirstChild("Map")
	local module = folder and folder:FindFirstChild("MapData")
	if module and module:IsA("ModuleScript") then
		local ok, data = pcall(function()
			return (require :: any)(module)
		end)
		if ok and type(data) == "table" and type(data.HALF) == "number" then
			return data.HALF
		end
	end
	return nil
end

-- Builds a ring's blocks in a Model under `parent`.
local function build(ring: SpeedRings.Ring, parent: Instance, index: number)
	local model = Instance.new("Model")
	model.Name = "SpeedRing" .. index
	model:SetAttribute("Radius", ring.radius)
	local thick = math.max(C.THICK * ring.radius, C.THICK_LEAST)
	-- each block a little longer than its share of the way round, so they meet with no gap on the outside
	local along = 2 * math.pi * (ring.radius + thick / 2) / C.SEGMENTS * 1.04
	for k = 1, C.SEGMENTS do
		local part = Instance.new("Part")
		part.Name = "Segment"
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.CastShadow = false
		part.Material = Enum.Material.Neon
		part.Color = C.COLOUR
		part.TopSurface = Enum.SurfaceType.Smooth
		part.BottomSurface = Enum.SurfaceType.Smooth
		part.Size = Vector3.new(thick, thick, along)
		part.CFrame = SpeedRings.segment(ring, k, C.SEGMENTS)
		part.Parent = model
	end
	model.WorldPivot = SpeedRings.frame(ring)
	model.Parent = parent
end

function RingService.start()
	local world = workspace:FindFirstChild("Map") or workspace:FindFirstChild("DevWorld")
	if not world then
		return
	end
	local rayParams = RaycastParams.new()
	rayParams.FilterType = Enum.RaycastFilterType.Include
	rayParams.FilterDescendantsInstances = { world }
	local overlapParams = OverlapParams.new()
	overlapParams.FilterType = Enum.RaycastFilterType.Include
	overlapParams.FilterDescendantsInstances = { world }
	overlapParams.MaxParts = 1
	-- A ball as big as the ring and CLEAR more, unseen and found by nothing, for looking round it by the world's real
	-- shapes (a bounding box reaches far past a sloped block or a turned one).
	local probe = Instance.new("Part")
	probe.Name = "RingProbe"
	probe.Shape = Enum.PartType.Ball
	probe.Anchored = true
	probe.CanCollide = false
	probe.CanQuery = false
	probe.CanTouch = false
	probe.Transparency = 1
	probe.Parent = workspace

	local half = mapHalf() or C.DEV_HALF
	local reach = half - C.EDGE
	local area = (2 * half) ^ 2
	local count = math.clamp(math.round(area / C.AREA_PER_RING), C.COUNT_LEAST, C.COUNT_MOST)
	-- the sea's lowest anywhere, whatever the swell does
	local lowest = SwimStep.surfaceFloor()
	local rng = Random.new(C.SEED)
	local tries = 0
	while #rings < count and tries < C.TRIES do
		tries += 1
		local x, z = rng:NextNumber(-reach, reach), rng:NextNumber(-reach, reach)
		local picked = C.RADII[rng:NextInteger(1, #C.RADII)]
		-- the seabed under it: off the map (nothing under it) is no place for one
		local floorHit =
			workspace:Raycast(Vector3.new(x, WaterConfig.SEA_LEVEL_Y - 0.5, z), Vector3.new(0, -2000, 0), rayParams)
		if not floorHit then
			continue
		end
		-- as big as picked, or as big as the water's depth there lets it be, down to RADIUS_LEAST
		local water = lowest - C.SURFACE_CLEAR - (floorHit.Position.Y + C.FLOOR_CLEAR)
		local radius = math.min(picked, water / 2)
		if radius < C.RADIUS_LEAST then
			continue
		end
		local high = lowest - C.SURFACE_CLEAR - radius
		local low = floorHit.Position.Y + C.FLOOR_CLEAR + radius
		local band = C.DEPTH_BAND
		local y = low + (high - low) * rng:NextNumber(band[1], band[2])
		local center = Vector3.new(x, y, z)
		local near = false
		for _, other in rings do
			if (other.center - center).Magnitude < C.SPACING then
				near = true
				break
			end
		end
		if near then
			continue
		end
		local yaw = rng:NextNumber(0, 2 * math.pi)
		local tilt = rng:NextNumber(-C.TILT, C.TILT)
		local axis = Vector3.new(math.sin(yaw) * math.cos(tilt), math.sin(tilt), math.cos(yaw) * math.cos(tilt))
		local ring: SpeedRings.Ring = { center = center, axis = axis, radius = radius }
		-- nothing of the world round it
		local size = 2 * (radius + C.CLEAR)
		probe.Size = Vector3.new(size, size, size)
		probe.CFrame = CFrame.new(center)
		if #workspace:GetPartsInPart(probe, overlapParams) > 0 then
			continue
		end
		-- and a clear way in from either side, through its middle and its edge all round
		local frame = SpeedRings.frame(ring)
		local blocked = false
		for _, sign in { 1, -1 } do
			local way = axis * sign
			for k = 0, 4 do
				local from = center
				if k > 0 then
					local a = k * math.pi / 2
					from += (frame.RightVector * math.cos(a) + frame.UpVector * math.sin(a)) * (0.8 * radius)
				end
				if workspace:Raycast(from, way * C.APPROACH, rayParams) then
					blocked = true
					break
				end
			end
			if blocked then
				break
			end
		end
		if blocked then
			continue
		end
		table.insert(rings, ring)
	end
	probe:Destroy()

	local folder = Instance.new("Folder")
	folder.Name = "SpeedRings"
	for i, ring in rings do
		build(ring, folder, i)
	end
	folder.Parent = workspace
	if #rings < count then
		warn(string.format("Speed rings: placed %d of %d in open water", #rings, count))
	end
	MovementGuard.setRings(rings)
end

-- The rings laid out (empty before start, or with no world).
function RingService.rings(): { SpeedRings.Ring }
	return rings
end

return RingService
