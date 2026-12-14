--!strict
-- Spec: wiki/systems/shark-movement.md (Speed rings)
-- The speed rings as the server built them (workspace.SpeedRings: RingService), for SharkController to surge your shark
-- through, and the flash a ring gives as your shark goes through it: its blocks white, fading back to their colour.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Movement = Shared:WaitForChild("Movement")
local RingConfig = require(Movement:WaitForChild("RingConfig"))
local SpeedRings = require(Movement:WaitForChild("SpeedRings"))
local Probe = require(Shared:WaitForChild("Perf"):WaitForChild("Probe"))

local C = RingConfig

local Rings = {}

local list: { SpeedRings.Ring } = {}
-- Each ring's model and each model's ring, while the model is here: a ring that streams out is forgotten, and one that
-- streams back in is the same ring again, not a second one.
local modelOf: { [SpeedRings.Ring]: Model } = {}
local ringOf: { [Model]: SpeedRings.Ring } = {}
local flashing: { [SpeedRings.Ring]: number } = {} -- os.clock() each started flashing
local fading: RBXScriptConnection? = nil

-- The rings, as the server laid them out (empty until they've arrived).
function Rings.list(): { SpeedRings.Ring }
	return list
end

local function paint(ring: SpeedRings.Ring, colour: Color3)
	local model = modelOf[ring]
	if model then
		-- (its blocks as they are now: they arrive after their model, and some later than others)
		for _, part in model:GetChildren() do
			if part:IsA("BasePart") then
				part.Color = colour
			end
		end
	end
end

local function fade()
	local now = os.clock()
	for ring, at in flashing do
		local t = (now - at) / C.FLASH_TIME
		if t >= 1 then
			flashing[ring] = nil
			paint(ring, C.COLOUR)
		else
			paint(ring, C.FLASH:Lerp(C.COLOUR, t * t))
		end
	end
	if next(flashing) == nil and fading then
		fading:Disconnect()
		fading = nil
	end
end

-- Your shark went through `ring`: it flashes.
function Rings.passed(ring: SpeedRings.Ring)
	flashing[ring] = os.clock()
	paint(ring, C.FLASH)
	if not fading then
		fading = Probe.connect(RunService.Heartbeat, "Rings", fade)
	end
end

local function add(model: Instance)
	if not model:IsA("Model") or ringOf[model] or not model.Parent then
		return
	end
	local radius = model:GetAttribute("Radius")
	if type(radius) ~= "number" then
		return
	end
	local pivot = model:GetPivot()
	local ring: SpeedRings.Ring = { center = pivot.Position, axis = pivot.LookVector, radius = radius }
	ringOf[model] = ring
	modelOf[ring] = model
	table.insert(list, ring)
end

local function remove(model: Instance)
	local ring = if model:IsA("Model") then ringOf[model] else nil
	if not ring then
		return
	end
	ringOf[model :: Model] = nil
	modelOf[ring] = nil
	flashing[ring] = nil
	local at = table.find(list, ring)
	if at then
		table.remove(list, at)
	end
end

function Rings.start()
	task.spawn(function()
		local folder = workspace:WaitForChild("SpeedRings", 30)
		if not folder then
			return
		end
		folder.ChildAdded:Connect(function(child)
			-- its attributes arrive with it or just after
			task.defer(add, child)
		end)
		folder.ChildRemoved:Connect(remove)
		for _, child in folder:GetChildren() do
			add(child)
		end
	end)
end

return Rings
