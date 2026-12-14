--!nocheck
-- Edit mode: every method at 25, 50, 100, 200, 400 and 800 studs in front of the shot camera, each scaled with its
-- distance so it covers the same part of the screen, plus a row of ScreenGui labels. bench.py vis screenshots it at each
-- Editor Quality Level. Rows from the top: bb_text, bb_image, particle, particle_frozen, particle_rate, quad_decal,
-- quad_plain; the ScreenGui row is along the bottom.

local HttpService = game:GetService("HttpService")
local StarterGui = game:GetService("StarterGui")
local SPECIES = HttpService:JSONDecode([==[__SPECIES__]==])
local LIFETIME = __LIFETIME__
local TEX = "rbxasset://textures/tagbench/"
for _, s in SPECIES do
	s.colour = Color3.fromRGB(s.rgb[1], s.rgb[2], s.rgb[3])
end
for _, old in { workspace:FindFirstChild("TagBenchVis"), StarterGui:FindFirstChild("TagBenchVis") } do
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name = "TagBenchVis"
root.Parent = workspace
local CAM = CFrame.lookAt(Vector3.new(0, 500, 0), Vector3.new(0, 500, -100))
local tanV = math.tan(math.rad(35))
local tanH = tanV * 16 / 9
local ROWS = { "bb_text", "bb_image", "particle", "particle_frozen", "particle_rate", "quad_decal", "quad_plain" }
local DIST = { 25, 50, 100, 200, 400, 800 }

local function textLabel(parent, text, size, colour, y, height)
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Size = UDim2.new(1, 0, 0, height)
	label.Position = UDim2.fromOffset(0, y)
	label.Font = Enum.Font.GothamBold
	label.Text = text
	label.TextSize = size
	label.TextColor3 = colour
	label.TextStrokeTransparency = 0.2
	label.TextStrokeColor3 = Color3.fromRGB(8, 14, 22)
	label.Parent = parent
end

local function twoLines(parent, s)
	textLabel(parent, s.odds, 13, s.colour, 0, 16)
	textLabel(parent, s.name, 19, Color3.new(1, 1, 1), 16, 24)
end

for r, m in ROWS do
	for c, d in DIST do
		local s = SPECIES[1 + (r + c) % #SPECIES]
		local xn = -0.78 + (c - 1) * 0.31
		local yn = 0.74 - (r - 1) * 0.2
		local pos = CAM * Vector3.new(xn * tanH * d, yn * tanV * d, -d)
		local k = d / 50
		local p = Instance.new("Part")
		p.Size = Vector3.new(0.4, 0.4, 0.4) * k
		p.Transparency = 1
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CFrame = CFrame.new(pos)
		p.Parent = root
		if m == "bb_text" or m == "bb_image" then
			local bb = Instance.new("BillboardGui")
			bb.Size = UDim2.fromOffset(130, 42)
			bb.LightInfluence = 0
			if m == "bb_text" then
				twoLines(bb, s)
			else
				local image = Instance.new("ImageLabel")
				image.BackgroundTransparency = 1
				image.Size = UDim2.fromScale(1, 1)
				image.Image = TEX .. s.key .. "_wide.png"
				image.Parent = bb
			end
			bb.Adornee = p
			bb.Parent = p
		elseif m == "particle" or m == "particle_frozen" or m == "particle_rate" then
			local a = Instance.new("Attachment")
			a.Parent = p
			local e = Instance.new("ParticleEmitter")
			e.Texture = TEX .. s.key .. "_square.png"
			e.Size = NumberSequence.new(3.2 * k)
			e.Speed = NumberRange.new(0)
			e.SpreadAngle = Vector2.zero
			e.Rotation = NumberRange.new(0)
			e.RotSpeed = NumberRange.new(0)
			e.LightInfluence = 0
			e.LightEmission = 0
			e.LockedToPart = true
			e.Orientation = Enum.ParticleOrientation.FacingCamera
			if m == "particle_rate" then
				e.Lifetime = NumberRange.new(1)
				e.Rate = 2
				e.Transparency = NumberSequence.new({
					NumberSequenceKeypoint.new(0, 1),
					NumberSequenceKeypoint.new(0.2, 0),
					NumberSequenceKeypoint.new(0.8, 0),
					NumberSequenceKeypoint.new(1, 1),
				})
				e.Parent = a
			else
				e.Lifetime = NumberRange.new(LIFETIME)
				e.Rate = 0
				e.Parent = a
				e:Emit(1)
				if m == "particle_frozen" then
					e.TimeScale = 0
				end
			end
		else
			local q = Instance.new("Part")
			q.Size = Vector3.new(3.2 * k, 1 * k, 0.05)
			q.Anchored = true
			q.CanCollide = false
			q.CanTouch = false
			q.CanQuery = false
			q.CastShadow = false
			q.CFrame = CAM.Rotation + pos
			if m == "quad_decal" then
				q.Transparency = 1
				local decal = Instance.new("Decal")
				decal.Face = Enum.NormalId.Back
				decal.Texture = TEX .. s.key .. "_wide.png"
				decal.Parent = q
			else
				q.Material = Enum.Material.SmoothPlastic
				q.Color = s.colour
			end
			q.Parent = root
		end
	end
end

local sg = Instance.new("ScreenGui")
sg.Name = "TagBenchVis"
sg.IgnoreGuiInset = true
sg.Parent = StarterGui
for c = 1, #DIST do
	local f = Instance.new("Frame")
	f.BackgroundTransparency = 1
	f.AnchorPoint = Vector2.new(0.5, 1)
	f.Size = UDim2.fromOffset(130, 42)
	f.Position = UDim2.fromScale(0.5 + (-0.78 + (c - 1) * 0.31) / 2, 0.97)
	twoLines(f, SPECIES[c])
	f.Parent = sg
end
return "built " .. #root:GetChildren() .. " parts; ShowDevelopmentGui=" .. tostring(StarterGui.ShowDevelopmentGui)
