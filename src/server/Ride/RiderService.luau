--!strict
-- Spec: wiki/systems/riders.md (Avatars)
-- Builds each player's own avatar as a template every client clones and seats on that player's shark (RiderLooks): R15
-- or R6 as the player wears it (their avatar type on the website), with their body, scales, clothing, accessories,
-- layered clothing and face, from their HumanoidDescription. Templates sit in ReplicatedStorage.RiderAvatars, named by
-- UserId. Clients can't build avatars themselves (the HumanoidDescription calls are the server's), so this is the
-- people system's way (PeopleService) for players. Nothing here moves.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local AvatarTrim = require(script.Parent.AvatarTrim)

local RiderService = {}

local RETRIES = 2 -- web calls that fail are tried again this many times...
local RETRY_GAP = 3 -- ...this many seconds apart, before the default avatar stands in

local folder: Folder
local builds = 0
local wanted: { [Player]: number } = {} -- each player's latest build, so a slow fetch can't overwrite a newer one

-- Readies an avatar to be cloned and posed by clients: no scripts, nothing that collides, touches, is queried or has
-- mass, no name or health over it, no state machine, and it can lose its neck without dying.
-- Its parts go in the Avatars collision group, which collides with nothing (SharkService registers it): a Humanoid
-- turns CanCollide back on for its torso (Torso on R6, UpperTorso and LowerTorso on R15) whatever is set here, and
-- that torso, sat in the shark's box, pushed the shark out from under it.
local function strip(model: Model, rig: Enum.HumanoidRigType)
	for _, d in model:GetDescendants() do
		if d:IsA("LuaSourceContainer") then
			d:Destroy()
		end
	end
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.CanCollide, d.CanQuery, d.CanTouch, d.Massless = false, false, false, true
			d.CollisionGroup = "Avatars"
		end
	end
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		humanoid.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
		humanoid.NameDisplayDistance = 0
		humanoid.EvaluateStateMachine = false
		humanoid.BreakJointsOnDeath = false
		humanoid.RequiresNeck = false
	end
	model:SetAttribute("Rig", if rig == Enum.HumanoidRigType.R6 then "R6" else "R15")
	-- and nothing Roblox builds into a character that the game never reads: about half an R15's instances. With them
	-- go its Animator and its joints' limits (the Avatar Joint Upgrade's BallSocketConstraints), which every client's
	-- copy of a rider was rid of before it was drawn: a rider is posed joint by joint, and nothing plays on it.
	AvatarTrim.trim(model, true)
end

-- The rig a player rides as: their own avatar type, or Studio's DevRiderRig ("R6" or "R15") to try both.
local function rigFor(userId: number): Enum.HumanoidRigType
	local forced = if RunService:IsStudio() then workspace:GetAttribute("DevRiderRig") else nil
	if forced == "R6" then
		return Enum.HumanoidRigType.R6
	elseif forced == "R15" or userId <= 0 then
		return Enum.HumanoidRigType.R15
	end
	local ok, info = pcall(function()
		return Players:GetCharacterAppearanceInfoAsync(userId)
	end)
	return if ok
			and type(info) == "table"
			and info.playerAvatarType == "R6"
		then Enum.HumanoidRigType.R6
		else Enum.HumanoidRigType.R15
end

local function make(userId: number, useDefault: boolean): Model?
	local ok, model = pcall(function(): Model
		local description = if userId > 0 and not useDefault
			then Players:GetHumanoidDescriptionFromUserIdAsync(userId)
			else Instance.new("HumanoidDescription")
		local rig = rigFor(userId)
		local made = Players:CreateHumanoidModelFromDescriptionAsync(description, rig)
		strip(made, rig)
		return made
	end)
	return if ok then model else nil
end

-- Builds `player`'s template, replacing the last one: their avatar, or the default one if Roblox can't give it.
local function build(player: Player)
	builds += 1
	local ticket = builds
	wanted[player] = ticket
	local userId = player.UserId
	local model = nil
	for attempt = 0, RETRIES do
		model = make(userId, false)
		if model or wanted[player] ~= ticket then
			break
		end
		if attempt < RETRIES then
			task.wait(RETRY_GAP)
		end
	end
	if not model and wanted[player] == ticket then
		model = make(userId, true)
	end
	if not model then
		return
	end
	if wanted[player] ~= ticket or player.Parent == nil then
		model:Destroy()
		return
	end
	model.Name = tostring(userId)
	model:SetAttribute("Build", ticket)
	model:SetAttribute("UserId", userId)
	local old = folder:FindFirstChild(model.Name)
	model.Parent = folder
	if old and old ~= model then
		old:Destroy()
	end
end

function RiderService.start()
	folder = Instance.new("Folder")
	folder.Name = "RiderAvatars"
	folder.Parent = ReplicatedStorage
	Players.PlayerAdded:Connect(function(player)
		task.spawn(build, player)
	end)
	for _, player in Players:GetPlayers() do
		task.spawn(build, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		wanted[player] = nil
		local template = folder:FindFirstChild(tostring(player.UserId))
		if template then
			template:Destroy()
		end
	end)
	-- In Studio, workspace's DevRiderRig ("R6" or "R15") rebuilds every rider in that rig, to try both on one avatar.
	if RunService:IsStudio() then
		workspace:GetAttributeChangedSignal("DevRiderRig"):Connect(function()
			for _, player in Players:GetPlayers() do
				task.spawn(build, player)
			end
		end)
	end
end

return RiderService
