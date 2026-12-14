--!strict
-- Spec: wiki/systems/shark-movement.md (Server checks)
-- Checks every client-owned shark every CHECK_INTERVAL seconds: NaN and infinite values, and the 3D speed budget.
-- A violation pulls the shark back to its last good position. It never kicks: Roblox warns these heuristics flag
-- innocent players on unstable connections. A shark seen going through a speed ring between two checks may go faster
-- for a while (SpeedRings, SpeedBudget.surge): the server sees it for itself, from the positions it's sent.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Probe = require(game:GetService("ReplicatedStorage").Shared.Perf.Probe)

local MovementConfig = require(ReplicatedStorage.Shared.Movement.MovementConfig)
local SpeedBudget = require(ReplicatedStorage.Shared.Movement.SpeedBudget)
local SpeedRings = require(ReplicatedStorage.Shared.Movement.SpeedRings)

type Entry = {
	root: BasePart,
	budget: SpeedBudget.Budget,
	violations: number,
	lowerTo: number?, -- it's shrunk: its allowance comes down to this once its client has eased down...
	lowerAt: number, -- ...at this server time
}

local MovementGuard = {}

local entries: { [Player]: Entry } = {}
local rings: { SpeedRings.Ring } = {}

-- Starts checking. pullBack(player, position) is called on each violation, with the last good position.
function MovementGuard.start(pullBack: (Player, Vector3) -> ())
	local elapsed = 0
	Probe.connect(RunService.Heartbeat, "MovementGuard", function(dt)
		elapsed += dt
		if elapsed < MovementConfig.CHECK_INTERVAL then
			return
		end
		local now = workspace:GetServerTimeNow()
		for player, entry in entries do
			local root = entry.root
			local lower = entry.lowerTo
			if lower and now >= entry.lowerAt then
				entry.lowerTo = nil
				SpeedBudget.setMaxSpeed(entry.budget, lower, MovementConfig.CHECK_BURST_SECONDS)
			end
			local position = root.Position
			local budget = entry.budget
			if
				#rings > 0
				and budget.movedAt == nil
				and SpeedRings.through(rings, budget.lastPosition, position, MovementConfig.RING_REACH_SERVER)
			then
				SpeedBudget.surge(
					budget,
					MovementConfig.RING_SURGE,
					now,
					MovementConfig.RING_TIME + MovementConfig.RING_GRACE
				)
			end
			if SpeedBudget.check(budget, position, root.AssemblyLinearVelocity, elapsed, now) then
				continue
			end
			entry.violations += 1
			player:SetAttribute("MovementViolations", entry.violations)
			if entry.violations % 20 == 1 then
				warn(string.format("Movement check pulled back %s (%d so far)", player.Name, entry.violations))
			end
			pullBack(player, entry.budget.lastValid)
		end
		elapsed = 0
	end)
	Players.PlayerRemoving:Connect(function(player)
		entries[player] = nil
	end)
end

-- The speed rings (RingService lays them out as the server starts).
function MovementGuard.setRings(list: { SpeedRings.Ring })
	rings = list
end

-- Starts checking a shark whose top speed is maxSpeed studs a second.
function MovementGuard.add(player: Player, root: BasePart, maxSpeed: number)
	entries[player] = {
		root = root,
		budget = SpeedBudget.new(
			root.Position,
			maxSpeed * MovementConfig.CHECK_SPEED_SLACK,
			MovementConfig.CHECK_BURST_SECONDS
		),
		violations = 0,
		lowerTo = nil,
		lowerAt = 0,
	}
end

-- A shark's top speed is now maxSpeed, as it grows or shrinks. Up, at once: its client only speeds up after this. Down, in
-- a moment: its client is still easing down to it.
function MovementGuard.setMaxSpeed(player: Player, maxSpeed: number)
	local entry = entries[player]
	if not entry then
		return
	end
	local limit = maxSpeed * MovementConfig.CHECK_SPEED_SLACK
	if limit >= entry.budget.maxSpeed then
		entry.lowerTo = nil
		SpeedBudget.setMaxSpeed(entry.budget, limit, MovementConfig.CHECK_BURST_SECONDS)
	else
		entry.lowerTo = limit
		entry.lowerAt = workspace:GetServerTimeNow() + MovementConfig.CHECK_SHRINK_WAIT
	end
end

function MovementGuard.remove(player: Player)
	entries[player] = nil
end

-- The fastest the check lets player's shark go, in studs a second, or nil if there's no shark.
function MovementGuard.maxSpeed(player: Player): number?
	local entry = entries[player]
	return if entry then entry.budget.maxSpeed else nil
end

-- The server moved the shark to position.
function MovementGuard.teleported(player: Player, position: Vector3)
	local entry = entries[player]
	if entry then
		SpeedBudget.teleport(entry.budget, position, workspace:GetServerTimeNow(), MovementConfig.TELEPORT_GRACE)
	end
end

return MovementGuard
