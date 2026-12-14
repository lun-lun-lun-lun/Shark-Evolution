--!strict
-- Spec: wiki/systems/shark-movement.md (Ownership, Reset)
-- Gives each player a shark: builds it at the start, hands its physics to the player's client, makes it the focus of
-- streaming (there's no character), stops sharks colliding with each other, and moves it on reset or a pull-back.

local PhysicsService = game:GetService("PhysicsService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local MovementConfig = require(ReplicatedStorage.Shared.Movement.MovementConfig)
local SwimStep = require(ReplicatedStorage.Shared.Movement.SwimStep)
local SharkSizes = require(ReplicatedStorage.Shared.Swim.SharkSizes)
local Admin = require(ReplicatedStorage.Shared.Dev.Admin)
local MovementGuard = require(script.Parent.MovementGuard)
local SharkBody = require(script.Parent.SharkBody)
local Net = require(script.Parent.Parent.Net.Blink)

local SharkService = {}

local folder: Folder
local sharks: { [Player]: Model } = {}
local lastReset: { [Player]: number } = {}
local lastDevSwap: { [Player]: number } = {}
local spawnListeners: { (Player, Model) -> () } = {}

local DEV_SWAP_COOLDOWN = 0.3 -- seconds between a player's Studio shark swaps
local DEV_TELEPORT_REACH = 5000 -- studs from the origin a Studio teleport may go, sideways
local DEV_TELEPORT_DEPTH = 3000 -- and down
local DEV_TELEPORT_HEIGHT = 500 -- and up: onto land, or into the air

local teleportListeners: { (Player) -> () } = {}

-- Where sharks start and reset to: the map's SharkSpawn when the place has a map that sets one, else the config's.
local function spawnCFrame(): CFrame
	local map = workspace:FindFirstChild("Map")
	local spawn = if map then map:GetAttribute("SharkSpawn") else nil
	return if typeof(spawn) == "CFrame" then spawn else MovementConfig.SPAWN_CFRAME
end

-- Calls fn just before the server moves a shark (a reset, a pull-back, a Studio teleport), while it's still where it was.
function SharkService.onTeleport(fn: (Player) -> ())
	table.insert(teleportListeners, fn)
end

-- Moves player's shark to cframe from the server. The client owns the shark's physics, so it's told through
-- attributes too and moves itself, whichever reaches it first.
function SharkService.teleport(player: Player, cframe: CFrame)
	local model = sharks[player]
	local root = model and model.PrimaryPart
	if not model or not root then
		return
	end
	for _, listener in teleportListeners do
		listener(player)
	end
	root.CFrame = cframe
	root.AssemblyLinearVelocity = Vector3.zero
	root.AssemblyAngularVelocity = Vector3.zero
	model:SetAttribute("TeleportCFrame", cframe)
	model:SetAttribute("TeleportId", ((model:GetAttribute("TeleportId") :: number?) or 0) + 1)
	MovementGuard.teleported(player, cframe.Position)
end

-- Puts player's shark back where sharks start.
function SharkService.respawn(player: Player)
	SharkService.teleport(player, spawnCFrame())
end

-- The player's shark, or nil.
-- The fastest the movement check lets player's shark go, in studs a second, or nil if there's no shark.
function SharkService.maxSpeed(player: Player): number?
	return MovementGuard.maxSpeed(player)
end

function SharkService.sharkOf(player: Player): Model?
	return sharks[player]
end

-- Calls fn(player, model) each time a player's shark is built: as they join, and on each Studio swap.
function SharkService.onSpawn(fn: (Player, Model) -> ())
	table.insert(spawnListeners, fn)
end

-- Player's shark is now `length` studs long, as it grows or shrinks: its Length, its weight and the top speed the check
-- allows it. Nothing here touches the physics the client owns: every client eases what it draws to the new length, and the
-- owner its body, its speeds and its camera, so a new size never interrupts a swim (growth.md).
function SharkService.setLength(player: Player, length: number)
	local model = sharks[player]
	if not model then
		return
	end
	local base = model:GetAttribute("BaseLength")
	MovementGuard.setMaxSpeed(player, SwimStep.stats(length, if type(base) == "number" then base else length).maxSpeed)
	model:SetAttribute("Length", length)
	local species = model:GetAttribute("Species")
	model:SetAttribute(
		"Volume",
		SharkSizes.volume(if type(species) == "string" then species else "lemon-shark", length)
	)
end

local function despawn(player: Player)
	MovementGuard.remove(player)
	local model = sharks[player]
	sharks[player] = nil
	if model then
		model:Destroy()
	end
end

local function spawnShark(player: Player, length: number, species: string?, at: CFrame?)
	despawn(player)
	local cframe = at or spawnCFrame()
	local model = SharkBody.build(player, length, cframe, species)
	model.Parent = folder
	model:AddPersistentPlayer(player)
	local root = model.PrimaryPart :: BasePart
	root:SetNetworkOwner(player)
	player.ReplicationFocus = root
	sharks[player] = model
	MovementGuard.add(player, root, SwimStep.stats(length).maxSpeed)
	for _, fn in spawnListeners do
		fn(player, model)
	end
end

function SharkService.start()
	PhysicsService:RegisterCollisionGroup("Sharks")
	PhysicsService:CollisionGroupSetCollidable("Sharks", "Sharks", false)
	-- Avatars, riders and people alike, collide with nothing (RiderService and PeopleService put every part of
	-- theirs in this group). CanCollide off isn't enough: a Humanoid turns its torso's collisions back on, and a
	-- rider's torso then shoved the shark it sat on.
	PhysicsService:RegisterCollisionGroup("Avatars")
	for _, other in { "Default", "Sharks", "Avatars" } do
		PhysicsService:CollisionGroupSetCollidable("Avatars", other, false)
	end

	folder = Instance.new("Folder")
	folder.Name = "Sharks"
	folder.Parent = workspace

	-- The folder for remotes that aren't Blink events: the hunters' unreliable stream (HunterService).
	local remotes = Instance.new("Folder")
	remotes.Name = "Remotes"
	remotes.Parent = ReplicatedStorage

	-- Reset carries nothing; it's rate-limited before anything else.
	Net.RequestReset.On(function(player: Player)
		local now = os.clock()
		if now - (lastReset[player] or -math.huge) < MovementConfig.RESET_COOLDOWN then
			return
		end
		lastReset[player] = now
		SharkService.teleport(player, spawnCFrame())
	end)

	-- For admins (Admin: anyone in Studio, the experience's owner in a live server), until the shop exists: DevShark
	-- swaps a player's shark for another species at its length as built, where it is (src/client/Dev/DevPanel.luau),
	-- and DevTeleport moves it (the map's explorer jumps between places with it). NetGuard drops both from anyone else
	-- before they're decoded.
	do
		Net.DevShark.On(function(player: Player, index: number)
			if not Admin.allowed(player) then
				return
			end
			local now = os.clock()
			local species = SharkSizes.order[index]
			if not species or now - (lastDevSwap[player] or -math.huge) < DEV_SWAP_COOLDOWN then
				return
			end
			local length = SharkSizes.length(species) :: number
			lastDevSwap[player] = now
			local root = sharks[player] and sharks[player].PrimaryPart
			spawnShark(player, length, species, if root then root.CFrame else nil)
		end)
		Net.DevTeleport.On(function(player: Player, x: number, y: number, z: number, lx: number, ly: number, lz: number)
			if not Admin.allowed(player) then
				return
			end
			local p = Vector3.new(x, y, z)
			local look = Vector3.new(lx, ly, lz)
			if
				p ~= p
				or look ~= look
				or look.Magnitude < 1e-3
				or math.max(math.abs(p.X), math.abs(p.Z)) > DEV_TELEPORT_REACH
				or p.Y > DEV_TELEPORT_HEIGHT
				or p.Y < -DEV_TELEPORT_DEPTH
			then
				return
			end
			SharkService.teleport(player, CFrame.lookAt(p, p + look))
		end)
	end

	MovementGuard.start(function(player, position)
		local root = sharks[player] and sharks[player].PrimaryPart
		if root then
			SharkService.teleport(player, CFrame.new(position) * root.CFrame.Rotation)
		end
	end)

	local function added(player: Player)
		spawnShark(player, MovementConfig.REFERENCE_LENGTH)
		-- In Studio only, a DevSharkLength attribute on the player respawns the shark at that length, to feel the
		-- size tiers before growth exists.
		if RunService:IsStudio() then
			-- And DevSharkSpecies swaps it for that species at its built length, where it is (the animation-review skill
			-- reviews riders and moves on each).
			player:GetAttributeChangedSignal("DevSharkSpecies"):Connect(function()
				local species = player:GetAttribute("DevSharkSpecies")
				local length = if type(species) == "string" then SharkSizes.length(species) else nil
				if length then
					local root = sharks[player] and sharks[player].PrimaryPart
					spawnShark(player, length, species :: string, if root then root.CFrame else nil)
				end
			end)
			player:GetAttributeChangedSignal("DevSharkLength"):Connect(function()
				local length = player:GetAttribute("DevSharkLength")
				if type(length) == "number" and length > 0 then
					local species = if sharks[player] then sharks[player]:GetAttribute("Species") else nil
					spawnShark(player, length, if type(species) == "string" then species else nil)
				end
			end)
		end
	end
	Players.PlayerAdded:Connect(added)
	for _, player in Players:GetPlayers() do
		added(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		despawn(player)
		lastReset[player] = nil
		lastDevSwap[player] = nil
	end)
end

return SharkService
