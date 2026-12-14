--!strict
-- A stand-in world to swim in until the map moves over from prototypes/map: a sandy seabed, rock pillars (some
-- breaking the surface, to bump into), coral hoops near the start to steer through, and stacks of crates beside
-- them. The hoops and crates break (wiki/systems/destruction.md): each is a Model with a `Break` attribute naming
-- its kind, which BreakService gives a record. Seeded, so it's the same every time.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MovementConfig = require(ReplicatedStorage.Shared.Movement.MovementConfig)
local WaterConfig = require(ReplicatedStorage.Shared.Water.WaterConfig)

local DevWorld = {}

local SEABED_Y = WaterConfig.SEA_LEVEL_Y - 160

local function block(parent: Instance, size: Vector3, cframe: CFrame, color: Color3, material: Enum.Material): Part
	local part = Instance.new("Part")
	part.Anchored = true
	part.Size = size
	part.CFrame = cframe
	part.Color = color
	part.Material = material
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.Parent = parent
	return part
end

-- Something that breaks: a Model of the kind `kind` (BreakConfig.KINDS), for its parts.
local function breakable(parent: Instance, kind: string): Model
	local model = Instance.new("Model")
	model.Name = kind
	model:SetAttribute("Break", kind)
	model.Parent = parent
	return model
end

-- A hoop of blocks, radius studs across, facing along `facing`.
local function hoop(parent: Instance, center: Vector3, facing: Vector3, radius: number, color: Color3)
	local model = breakable(parent, "hoop")
	local frame = CFrame.lookAlong(center, facing)
	local count = 14
	local width = 2 * math.pi * radius / count + 0.5
	for i = 0, count - 1 do
		local angle = 2 * math.pi * i / count
		local spot = frame * CFrame.Angles(0, 0, angle) * CFrame.new(0, radius, 0)
		block(model, Vector3.new(width, 2, 2), spot, color, Enum.Material.SmoothPlastic)
	end
end

-- A stack of eight crates, two each way, `side` studs a crate, its middle at `center`.
local function crates(parent: Instance, center: Vector3, side: number, turn: number, random: Random)
	local model = breakable(parent, "crate")
	local frame = CFrame.new(center) * CFrame.Angles(0, turn, 0)
	for x = -1, 1, 2 do
		for y = -1, 1, 2 do
			for z = -1, 1, 2 do
				local shade = random:NextNumber(0.85, 1.1)
				block(
					model,
					Vector3.new(side, side, side),
					frame * CFrame.new(x * side / 2, y * side / 2, z * side / 2),
					Color3.fromRGB(168 * shade, 124 * shade, 82 * shade),
					Enum.Material.WoodPlanks
				)
			end
		end
	end
end

function DevWorld.build()
	local world = Instance.new("Folder")
	world.Name = "DevWorld"

	block(
		world,
		Vector3.new(2048, 8, 2048),
		CFrame.new(0, SEABED_Y - 4, 0),
		Color3.fromRGB(214, 196, 150),
		Enum.Material.Sand
	)

	local random = Random.new(7)
	local spawnPoint = MovementConfig.SPAWN_CFRAME.Position
	local placed = 0
	while placed < 48 do
		local x = random:NextNumber(-700, 700)
		local z = random:NextNumber(-700, 700)
		if Vector2.new(x - spawnPoint.X, z - spawnPoint.Z).Magnitude < 70 then
			continue
		end
		placed += 1
		-- Every sixth pillar rises out of the sea; the rest stop short of the surface.
		local top = if placed % 6 == 0
			then WaterConfig.SEA_LEVEL_Y + random:NextNumber(10, 30)
			else random:NextNumber(-90, -14)
		local width = random:NextNumber(10, 26)
		local height = top - SEABED_Y
		local shade = random:NextNumber(0.8, 1.1)
		block(
			world,
			Vector3.new(width, height, width * random:NextNumber(0.7, 1.3)),
			CFrame.new(x, SEABED_Y + height / 2, z) * CFrame.Angles(0, random:NextNumber(0, math.pi), 0),
			Color3.fromRGB(110 * shade, 112 * shade, 118 * shade),
			Enum.Material.Slate
		)
	end

	-- A course of hoops ahead of the start (sharks spawn facing -Z), winding down and back up.
	local coral = { Color3.fromRGB(255, 120, 90), Color3.fromRGB(255, 196, 70), Color3.fromRGB(90, 220, 200) }
	for i = 1, 9 do
		local z = spawnPoint.Z - 40 - i * 34
		local x = 26 * math.sin(i * 0.9)
		local y = -22 - 18 * math.sin(i * 0.6)
		hoop(world, Vector3.new(x, y, z), Vector3.new(0, 0, -1), 9, coral[(i - 1) % #coral + 1])
	end

	-- Stacks of crates behind the start, either side, at the depth sharks start at: out of the way of the course
	-- ahead, where the playtests swim and fight.
	for i = 1, 6 do
		local side = if i % 2 == 0 then 1 else -1
		local at = Vector3.new(spawnPoint.X + side * (30 + 6 * i), spawnPoint.Y, spawnPoint.Z + 50 + 22 * i)
		crates(world, at, 3, random:NextNumber(0, math.pi), random)
	end

	world.Parent = workspace
end

return DevWorld
