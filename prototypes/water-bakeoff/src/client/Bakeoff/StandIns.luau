--!strict
-- Stand-in sharks for the water bake-off: anchored blocks with a fin, moved along the route.
-- They are placeholders, not shark designs.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Route = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Bakeoff"):WaitForChild("Route"))

local COUNT = 4
local FIN_OFFSET = CFrame.new(0, 2.2, 0.8)
local HIDDEN = CFrame.new(0, -5000, 0)

local bodies: { BasePart } = {}
local parts: { BasePart } = {}
local cframes: { CFrame } = {}
local tracked: { BasePart } = {}
local trackedCount = 0

local StandIns = {}

local function make(className: string, name: string, size: Vector3, colour: Color3, parent: Instance): BasePart
	local part = Instance.new(className) :: BasePart
	part.Name = name
	part.Size = size
	part.Color = colour
	part.Material = Enum.Material.SmoothPlastic
	part.Anchored = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.Parent = parent
	return part
end

function StandIns.init()
	local folder = Instance.new("Folder")
	folder.Name = "StandIns"
	folder.Parent = Workspace
	for index = 1, COUNT do
		local hero = index == 1
		local colour = if hero then Color3.fromRGB(78, 92, 110) else Color3.fromRGB(104, 112, 124)
		local bodySize = if hero then Vector3.new(3.4, 2.8, 12) else Vector3.new(2.6, 2.2, 9)
		local body = make("Part", if hero then "Hero" else "Bot" .. index - 1, bodySize, colour, folder)
		local fin = make("WedgePart", "Fin", Vector3.new(0.6, 2.6, 3.2), colour, folder)
		bodies[index] = body
		table.insert(parts, body)
		table.insert(parts, fin)
		table.insert(cframes, HIDDEN)
		table.insert(cframes, HIDDEN)
	end
end

local function put(index: number, cframe: CFrame, show: boolean)
	local at = if show then cframe else HIDDEN
	cframes[index * 2 - 1] = at
	cframes[index * 2] = at * FIN_OFFSET
	if show then
		trackedCount += 1
		tracked[trackedCount] = bodies[index]
	end
end

function StandIns.place(pose: Route.Pose)
	trackedCount = 0
	put(1, pose.hero, pose.heroVisible)
	for bot = 1, COUNT - 1 do
		put(bot + 1, pose.bots[bot], pose.botsVisible)
	end
	Workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)
end

-- The visible stand-ins, for splash detection. Read only the first `count` entries.
function StandIns.tracked(): ({ BasePart }, number)
	return tracked, trackedCount
end

return StandIns
