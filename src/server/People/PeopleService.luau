--!strict
-- Spec: wiki/systems/people.md
-- Builds the looks people wear: real Roblox avatars, R15 or R6 as each account uses, from the friends of the players
-- in the server, topped up from a list of well-known accounts. Each look is a stripped avatar model in
-- ReplicatedStorage.PeopleAvatars, named by its slot ("0" is the default avatar, built at once); clients clone them.
-- People themselves are calm-school data (FishService); nothing here moves.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local PeopleConfig = require(Shared.People.PeopleConfig)

local AvatarTrim = require(script.Parent.Parent.Ride.AvatarTrim)

local C = PeopleConfig

local PeopleService = {}

local folder: Folder
local queued: { [number]: boolean } = {}
local friendIds: { number } = {}
local famousIds: { number } = {}
local filled: { [number]: string } = {} -- slot → "friend" or "famous"
local builds = 0 -- each look's Build attribute, so clients can tell a slot's new look from its old one
local testingRig = false -- Studio's DevAvatarRig is set: no more looks load

-- Readies an avatar model to be cloned and posed by clients: no scripts, no layered clothing, no name or health over
-- it, no state machine, nothing that collides. Its parts go in the Avatars collision group, which collides with
-- nothing (SharkService registers it): a Humanoid turns its torso's CanCollide back on whatever is set here.
local function strip(model: Model, rig: Enum.HumanoidRigType)
	for _, d in model:GetDescendants() do
		if d:IsA("LuaSourceContainer") or d:IsA("WrapLayer") then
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
	end
	model:SetAttribute("Rig", if rig == Enum.HumanoidRigType.R6 then "R6" else "R15")
	-- and nothing Roblox builds into a character that the game never reads: about half an R15's instances
	AvatarTrim.trim(model)
end

-- Builds the look for `userId` (the default avatar if nil) into `slot`, replacing what was there. False if Roblox
-- couldn't give it.
local function build(userId: number?, slot: number, forced: Enum.HumanoidRigType?): boolean
	local ok, model = pcall(function(): Model
		local description = if userId
			then Players:GetHumanoidDescriptionFromUserIdAsync(userId)
			else Instance.new("HumanoidDescription")
		local rig = forced or Enum.HumanoidRigType.R15
		if userId then
			local info = Players:GetCharacterAppearanceInfoAsync(userId)
			if type(info) == "table" and info.playerAvatarType == "R6" then
				rig = Enum.HumanoidRigType.R6
			end
		end
		local made = Players:CreateHumanoidModelFromDescriptionAsync(description, rig)
		strip(made, rig)
		return made
	end)
	if not ok or not model then
		return false
	end
	local old = folder:FindFirstChild(tostring(slot))
	builds += 1
	model:SetAttribute("Build", builds)
	model.Name = tostring(slot)
	model.Parent = folder
	if old then
		old:Destroy()
	end
	return true
end

-- Queues a player's friends' avatars, ahead of the famous ones.
local function addFriends(player: Player)
	local ok, pages = pcall(function()
		return Players:GetFriendsAsync(player.UserId)
	end)
	if not ok or not pages then
		return
	end
	local taken = 0
	while taken < C.FRIENDS_PER_PLAYER do
		for _, friend in pages:GetCurrentPage() do
			local id = friend.Id
			if type(id) == "number" and not queued[id] then
				queued[id] = true
				table.insert(friendIds, id)
				taken += 1
				if taken >= C.FRIENDS_PER_PLAYER then
					break
				end
			end
		end
		if pages.IsFinished or taken >= C.FRIENDS_PER_PLAYER then
			break
		end
		if not pcall(function()
			pages:AdvanceToNextPageAsync()
		end) then
			break
		end
	end
end

-- The slot the next look goes in: an empty one, else (for a friend) one a famous account holds.
local function freeSlot(forFriend: boolean): number?
	for slot = 1, C.TEMPLATES do
		if not filled[slot] then
			return slot
		end
	end
	if forFriend then
		for slot = 1, C.TEMPLATES do
			if filled[slot] == "famous" then
				return slot
			end
		end
	end
	return nil
end

function PeopleService.start()
	folder = Instance.new("Folder")
	folder.Name = "PeopleAvatars"
	folder.Parent = ReplicatedStorage
	-- In Studio, workspace's DevAvatarRig ("R6" or "R15") makes everyone wear the default avatar in that rig: for testing
	-- what happens to each, since most accounts are R15.
	if RunService:IsStudio() then
		workspace:GetAttributeChangedSignal("DevAvatarRig"):Connect(function()
			local want = workspace:GetAttribute("DevAvatarRig")
			if want ~= "R6" and want ~= "R15" then
				return
			end
			testingRig = true
			for _, look in folder:GetChildren() do
				if look.Name ~= "0" then
					look:Destroy()
				end
			end
			table.clear(filled)
			build(nil, 0, if want == "R6" then Enum.HumanoidRigType.R6 else Enum.HumanoidRigType.R15)
		end)
	end
	task.spawn(function()
		build(nil, 0)
		for _, player in Players:GetPlayers() do
			addFriends(player)
		end
		for _, name in C.FAMOUS do
			local ok, id = pcall(function()
				return Players:GetUserIdFromNameAsync(name)
			end)
			if ok and type(id) == "number" and not queued[id] then
				queued[id] = true
				table.insert(famousIds, id)
			end
			task.wait(C.LOAD_GAP)
		end
		-- Fill the slots, friends first, and keep listening for new players' friends.
		while true do
			local id = table.remove(friendIds, 1)
			local kind = "friend"
			if not id then
				id = table.remove(famousIds, 1)
				kind = "famous"
			end
			local slot = id and freeSlot(kind == "friend")
			if id and slot and not testingRig then
				if build(id, slot) then
					filled[slot] = kind
				end
				task.wait(C.LOAD_GAP)
			else
				if id then
					-- nowhere to put it: forgotten, so the ids of every joiner's friends don't pile up for the server's life
					queued[id] = nil
				end
				task.wait(1)
			end
		end
	end)
	Players.PlayerAdded:Connect(function(player)
		task.spawn(addFriends, player)
	end)
end

return PeopleService
