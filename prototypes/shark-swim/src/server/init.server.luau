--!strict
-- The test place's water, roughly: a blue haze, a sandy floor far below and a few posts to swim past, so the motion
-- reads against something. No water surface: the game's ocean is dry (wiki/systems/shark-movement.md). The client
-- does the swimming.

local Lighting = game:GetService("Lighting")

for _, name in { "Baseplate", "SpawnLocation" } do
	local default = workspace:FindFirstChild(name)
	if default then
		default:Destroy()
	end
end

Lighting.ClockTime = 13
Lighting.Brightness = 2
Lighting.Ambient = Color3.fromRGB(70, 120, 160)
Lighting.OutdoorAmbient = Color3.fromRGB(90, 150, 200)
Lighting.FogColor = Color3.fromRGB(40, 110, 165)
Lighting.FogStart = 60
Lighting.FogEnd = 900

local scenery = Instance.new("Folder")
scenery.Name = "Scenery"
scenery.Parent = workspace

local floor = Instance.new("Part")
floor.Name = "Seabed"
floor.Anchored = true
floor.Size = Vector3.new(2048, 4, 2048)
floor.Position = Vector3.new(0, -120, 0)
floor.Material = Enum.Material.Sand
floor.Color = Color3.fromRGB(205, 186, 140)
floor.Parent = scenery

local random = Random.new(7)
for i = 1, 40 do
	local a = i / 40 * 2 * math.pi
	local r = random:NextNumber(90, 420)
	local height = random:NextNumber(40, 160)
	local post = Instance.new("Part")
	post.Name = "Post"
	post.Anchored = true
	post.Size = Vector3.new(6, height, 6)
	post.Position = Vector3.new(math.cos(a) * r, -118 + height / 2, math.sin(a) * r)
	post.Material = Enum.Material.Slate
	post.Color = Color3.fromRGB(70, 96, 112)
	post.Parent = scenery
end
