--!nocheck
-- Spec: wiki/systems/offline-tools.md
-- The whole game, server and client, in one ree run with no Studio (tests/ree/Session.luau). It needs our build of
-- ree and `--run-context both`, where one DataModel holds both sides and the remotes between them are joined. The
-- game's code is its own, unchanged, started from its own entry points. What ree doesn't have is stood in for here,
-- never in the game:
-- - Script startup: ree starts no Script or LocalScript, so each entry point's source runs as a ModuleScript in its
--   place, with its children, which is what `script` then is to it.
-- - The client's copy of its scripts: Roblox copies StarterPlayerScripts into the player's PlayerScripts.
-- - One VM: Blink's two modules mark their remote scope in _G, which a server and a client never share in Roblox, so
--   the server's mark is cleared before the client's module loads.
-- - The place: with Context.Map the saved place's map, its modules and its two scripts are mounted and started as
--   the place starts them, so the sea is drawn by the map's own water code.
-- - Avatars: nothing can build one from a description offline. With Context.Avatars (files tools/avatar_pull.py had
--   Studio build: the developer's own avatar or Roblox's default, as R6 and R15) the engine hands the game a copy of
--   those for Players:CreateHumanoidModelFromDescriptionAsync, in place of its rig of blocks (our ree's
--   Context.SetAvatar). Every player gets the same one.
-- - Physics: ree simulates no constraint and no collision, so a shark's box stays where it's put. `movers` moves it
--   by its three movers as its owner's physics would (SharkBody), and keeps it out of the world roughly: a ball the
--   box's width that slides along what it meets. Nothing else collides, and nothing here is Roblox's solver.

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")
local StarterPlayer = game:GetService("StarterPlayer")

local Game = {}

-- How long an entry point may take to return, in virtual seconds, before the run says where it's waiting.
local START_SECONDS = 20

-- Runs `entry`'s source as a ModuleScript named `name` under `parent`, holding its children. Returns whether it
-- returned within START_SECONDS and, if it raised, the error.
local function start(Context, entry: Instance, parent: Instance, name: string): (boolean, string?)
	local runner = Instance.new("ModuleScript")
	runner.Name = name
	-- (a Script's body ends without a value, and a module must return one)
	Context.StandIn(runner, entry.Source .. "\nreturn true\n")
	for _, child in entry:GetChildren() do
		child.Parent = runner
	end
	entry:Destroy()
	runner.Parent = parent

	local finished, failure = false, nil
	task.spawn(function()
		local ok, err = pcall(require, runner)
		finished = true
		failure = if ok then nil else tostring(err)
	end)
	local waited = 0
	while not finished and waited < START_SECONDS do
		waited += task.wait()
	end
	return finished, failure
end

-- The world a shark can run into: the map, or the server's stand-in world.
local worldParams = RaycastParams.new()
worldParams.FilterType = Enum.RaycastFilterType.Include
local worldOverlap = OverlapParams.new()
worldOverlap.FilterType = Enum.RaycastFilterType.Include
local worldNow: Instance? = nil
local bodiesNow: Instance? = nil
local function world(): Instance?
	local found = workspace:FindFirstChild("Map") or workspace:FindFirstChild("DevWorld")
	-- and the bodies the client keeps where vehicles are (VehicleBodies), which stop a shark as the world does
	local bodies = workspace:FindFirstChild("VehicleBodies")
	if found ~= worldNow or bodies ~= bodiesNow then
		worldNow, bodiesNow = found, bodies
		local list = {}
		if found then
			table.insert(list, found)
		end
		if bodies then
			table.insert(list, bodies)
		end
		worldParams.FilterDescendantsInstances = list
		worldOverlap.FilterDescendantsInstances = list
	end
	return found
end

-- How high a part's box reaches, whichever way it's turned.
local function topOf(part: BasePart): number
	local cf, size = part.CFrame, part.Size
	return cf.Position.Y
		+ (
				math.abs(cf.RightVector.Y) * size.X
				+ math.abs(cf.UpVector.Y) * size.Y
				+ math.abs(cf.LookVector.Y) * size.Z
			)
			/ 2
end

-- Where a ball `radius` wide at `from` gets to, moving by `step`, with the world in its way: up to what it meets,
-- then along it. Also the direction it was stopped in, if it was.
local function sweep(from: Vector3, radius: number, step: Vector3): (Vector3, Vector3?)
	if step.Magnitude < 1e-6 then
		return from, nil
	end
	local hit = workspace:Spherecast(from, radius, step, worldParams)
	if not hit then
		return from + step, nil
	end
	local way = step.Unit
	local at = from + way * math.max(hit.Distance - 0.02, 0)
	local left = step - (at - from)
	local slide = left - hit.Normal * left:Dot(hit.Normal)
	if slide.Magnitude > 1e-6 and not workspace:Spherecast(at, radius, slide, worldParams) then
		at += slide
	end
	return at, hit.Normal
end

-- Moves every shark whose box isn't anchored by its movers: toward Thrust's velocity by at most its MaxForce, turned to
-- Heading's CFrame at once (it's rigid), and Lift cancelling gravity. The world stops it, roughly: a ball as wide as
-- the box slides along what it meets, and a box put inside the ground (a teleport onto a beach) comes out on top, as
-- physics would push it. PostSimulation is where physics has just run.
local velocities: { [BasePart]: Vector3 } = setmetatable({}, { __mode = "k" }) :: any
local function movers(dt: number)
	local sharks = workspace:FindFirstChild("Sharks")
	if not sharks then
		return
	end
	local solid = world() ~= nil
	for _, model in sharks:GetChildren() do
		local root = model:IsA("Model") and model.PrimaryPart
		if not root or root.Anchored then
			continue
		end
		local thrust = root:FindFirstChild("Thrust")
		local heading = root:FindFirstChild("Heading")
		if not thrust or not heading then
			continue
		end
		local velocity = velocities[root] or Vector3.zero
		-- (a script's own write to the box's velocity, a teleport's zero, is what physics would start from)
		local written = root.AssemblyLinearVelocity
		if written ~= velocity then
			velocity = written
		end
		local change = thrust.VectorVelocity - velocity
		local mass = root.AssemblyMass
		local most = if mass > 0 then thrust.MaxForce / mass * dt else math.huge
		if change.Magnitude > most then
			change = change.Unit * most
		end
		velocity += change
		local position = root.Position
		local radius = math.min(root.Size.X, root.Size.Y) / 2
		if solid then
			-- its middle inside something: out through the top. Inside a vehicle's body (the hull has sailed onto it),
			-- out through the nearest of the hull's faces instead, as physics shoves a body aside.
			local top = -math.huge
			for _, part in workspace:GetPartBoundsInBox(CFrame.new(position), Vector3.one * radius, worldOverlap) do
				if bodiesNow and part:IsDescendantOf(bodiesNow) then
					local own = part.CFrame:PointToObjectSpace(position)
					local half = part.Size / 2 + Vector3.one * radius
					local dx, dy, dz = half.X - math.abs(own.X), half.Y - math.abs(own.Y), half.Z - math.abs(own.Z)
					if dx > 0 and dy > 0 and dz > 0 then
						if dx <= dy and dx <= dz then
							own = Vector3.new(math.sign(own.X) * half.X, own.Y, own.Z)
						elseif dz <= dy then
							own = Vector3.new(own.X, own.Y, math.sign(own.Z) * half.Z)
						else
							own = Vector3.new(own.X, math.sign(own.Y) * half.Y, own.Z)
						end
						position = part.CFrame:PointToWorldSpace(own)
					end
				else
					top = math.max(top, topOf(part))
				end
			end
			if top > -math.huge then
				position = Vector3.new(position.X, top + radius, position.Z)
				velocity = Vector3.new(velocity.X, math.max(velocity.Y, 0), velocity.Z)
			end
			local stopped
			position, stopped = sweep(position, radius, velocity * dt)
			if stopped then
				velocity -= stopped * math.min(velocity:Dot(stopped), 0)
			end
		else
			position += velocity * dt
		end
		velocities[root] = velocity
		root.CFrame = heading.CFrame.Rotation + position
		root.AssemblyLinearVelocity = velocity
	end
end

-- The saved place's map, as the place has it (Context.Map: tools/offline.py --map): the map, its own modules and its
-- copy of the water's shared code in place of the game's (as prototypes/map/tools/game.py leaves the place), its
-- materials, Lighting and water models, and its two scripts, which draw the sea and the look under it. Context.Pieces
-- lists what to mount where, each a file in Context.Place.
local function mountMap(Context)
	workspace:SetAttribute("SharkGame", true)
	local shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
	for _, piece in Context.Pieces do
		local path, file = piece[1], piece[2]
		if path == "ReplicatedStorage/Shared/Water" then
			local own = shared:FindFirstChild("Water")
			if own then
				own:Destroy()
			end
		end
		Context.Mount(path, Context.Place .. "/" .. file)
	end
end

-- Starts the server, then the client, as a place would. Returns a list of what went wrong, empty if nothing did.
function Game.boot(Context): { string }
	local problems = {}
	local player = Players.LocalPlayer
	local function said(what: string, finished: boolean, failure: string?)
		if failure then
			table.insert(problems, what .. " raised: " .. failure)
		elseif not finished then
			table.insert(problems, what .. " was still waiting after " .. START_SECONDS .. " s")
		end
	end

	RunService.PostSimulation:Connect(movers)

	-- real avatars for the riders, kept out of the game's sight in ServerStorage
	if Context.Avatars and Context.SetAvatar then
		for rig, file in Context.Avatars do
			local ok, avatar = pcall(Context.Mount, "ServerStorage/OfflineAvatar" .. rig, file)
			if ok and typeof(avatar) == "Instance" and avatar:IsA("Model") then
				Context.SetAvatar(rig, avatar)
			else
				table.insert(problems, "the " .. rig .. " avatar at " .. file .. " didn't mount: " .. tostring(avatar))
			end
		end
	end

	if Context.Map then
		mountMap(Context)
		-- the map's server first: it says where sharks start and hands the water's patch to clients
		local mapServer = ServerScriptService:FindFirstChild("MapServer")
		if mapServer then
			said("the map's server", start(Context, mapServer, ServerScriptService, "MapServer"))
		end
	end

	local server = ServerScriptService:WaitForChild("Server")
	local finished, failure = start(Context, server, ServerScriptService, "Server")
	said("the server's entry point", finished, failure)

	-- One VM holds both sides here, so they share _G, where Blink's two modules each note that their remote scope is
	-- taken (a client's and a server's never meet in Roblox). The server's note is cleared before the client's loads.
	local blink = (_G :: any)._BLINK
	if type(blink) == "table" then
		table.clear(blink)
	end

	-- What Roblox gives a joining player's client: its own copy of the starter scripts.
	local scripts = player:FindFirstChild("PlayerScripts")
	if not scripts then
		scripts = Instance.new("Folder")
		scripts.Name = "PlayerScripts"
		scripts.Parent = player
	end
	local starter = StarterPlayer:WaitForChild("StarterPlayerScripts")
	local client = starter:WaitForChild("Client")
	for _, child in starter:GetChildren() do
		if child ~= client then
			child.Parent = scripts
		end
	end
	finished, failure = start(Context, client, scripts, "Client")
	said("the client's entry point", finished, failure)
	-- and the map's client: the sea's surface, foam and splashes, and the look under the water
	local mapClient = scripts:FindFirstChild("MapClient")
	if Context.Map and mapClient and Context.Water ~= false then
		said("the map's client", start(Context, mapClient, scripts, "MapClient"))
	end
	return problems
end

return Game
