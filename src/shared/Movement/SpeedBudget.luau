--!strict
-- Spec: wiki/systems/shark-movement.md (Server checks)
-- The server's speed check for one client-owned shark, in full 3D. Each check adds top speed × the time since the
-- last one to an allowance capped at a burst, then takes off the distance the shark actually moved; an allowance
-- below zero is a violation. After the server moves a shark, positions from before the move may still be arriving, for
-- seconds on a bad connection, so for a grace period it may be near where it really was or near where it was sent, and
-- when the grace ends it must be near where it was sent. While a speed ring's surge may be carrying it (SpeedBudget.surge)
-- its top speed is that many times higher. It leans toward honest players on bad connections, over catching cheats.
-- Pure, so the Lune specs run it; MovementGuard owns one per shark.

export type Budget = {
	maxSpeed: number,
	burst: number,
	allowance: number,
	lastPosition: Vector3, -- where it was last seen, good or not
	lastValid: Vector3, -- where a violation pulls the shark back to
	graceUntil: number,
	movedAt: number?, -- the server time the server moved it, until the check after that move's grace
	movedFrom: Vector3, -- where it was last seen before that move
	surgeFactor: number, -- a speed ring's surge: its top speed times this...
	surgeUntil: number, -- ...until this server time
}

local SpeedBudget = {}

local function finite(v: Vector3): boolean
	local s = v.X + v.Y + v.Z
	return s == s and s ~= math.huge and s ~= -math.huge
end

function SpeedBudget.new(position: Vector3, maxSpeed: number, burstSeconds: number): Budget
	return {
		maxSpeed = maxSpeed,
		burst = maxSpeed * burstSeconds,
		allowance = maxSpeed * burstSeconds,
		lastPosition = position,
		lastValid = position,
		graceUntil = -math.huge,
		movedAt = nil,
		movedFrom = position,
		surgeFactor = 1,
		surgeUntil = -math.huge,
	}
end

-- Its top speed now: times a speed ring's surge while one may be carrying it.
local function topSpeed(budget: Budget, now: number): number
	return if now < budget.surgeUntil then budget.maxSpeed * budget.surgeFactor else budget.maxSpeed
end

-- Checks a newly measured position, elapsed seconds after the last check, at server time now. Returns false on a
-- violation: a NaN or infinite position or velocity, or more distance than the allowance covers.
function SpeedBudget.check(budget: Budget, position: Vector3, velocity: Vector3, elapsed: number, now: number): boolean
	if not finite(position) or not finite(velocity) then
		return false
	end
	local movedAt = budget.movedAt
	if movedAt then
		-- As far as it could have gone since the move, from either end of it. lastValid is where it was sent.
		local reach = budget.allowance + topSpeed(budget, now) * (now - movedAt)
		local fromGoal = (position - budget.lastValid).Magnitude
		budget.lastPosition = position
		if now < budget.graceUntil then
			-- Not trusted either way: neither becomes its good position.
			return fromGoal <= reach or (position - budget.movedFrom).Magnitude <= reach
		end
		budget.movedAt = nil
		if fromGoal > reach then
			return false
		end
		budget.allowance = math.min(reach - fromGoal, budget.burst)
		budget.lastValid = position
		return true
	end
	local moved = (position - budget.lastPosition).Magnitude
	budget.lastPosition = position
	budget.allowance = math.min(budget.allowance + topSpeed(budget, now) * elapsed, budget.burst) - moved
	if budget.allowance < 0 then
		return false
	end
	budget.lastValid = position
	return true
end

-- The shark's top speed has changed, as it grows or shrinks.
function SpeedBudget.setMaxSpeed(budget: Budget, maxSpeed: number, burstSeconds: number)
	budget.maxSpeed = maxSpeed
	budget.burst = maxSpeed * burstSeconds
	budget.allowance = math.min(budget.allowance, budget.burst)
end

-- It went through a speed ring at server time `now`: for `seconds` its top speed is `factor` times as high. Another
-- ring on the way makes the time longer, never shorter, and a weaker surge never lowers a stronger one still running.
function SpeedBudget.surge(budget: Budget, factor: number, now: number, seconds: number)
	local running = now < budget.surgeUntil
	budget.surgeFactor = if running then math.max(budget.surgeFactor, factor) else factor
	budget.surgeUntil = math.max(budget.surgeUntil, now + seconds)
end

-- The server moved the shark to position (a reset or a pull-back): start over from there. Being where it was last seen
-- is forgiven until the news reaches it, even a spot it's being pulled back from, so one wrongly pulled back on a slow
-- connection is pulled back once and not again while it waits to hear.
function SpeedBudget.teleport(budget: Budget, position: Vector3, now: number, grace: number)
	budget.movedFrom = budget.lastPosition
	budget.lastPosition = position
	budget.lastValid = position
	budget.allowance = budget.burst
	budget.movedAt = now
	budget.graceUntil = now + grace
end

return SpeedBudget
