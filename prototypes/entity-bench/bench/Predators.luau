--!nocheck
--!native
-- AI predators "thinking", the way HunterService does it on 2026-11-03 (src/server/Hunters/HunterService.luau): each
-- step every predator looks for the nearest shark among the players, runs its stalk / charge / retreat states,
-- turns toward its goal with CFrame.fromAxisAngle, raycasts ahead for walls every 0.25 s and down for the seabed
-- FLOOR_CHECK (2) times a second, and writes its position into a history ring. Stepped at the hunters' HZ (15).
--
-- Variants, same rules:
--   rays             as built: rays against the seabed parts, every predator's wall and floor timers starting
--                    together (as hunters sent at once do), so their rays land on the same steps
--   rays, staggered  the same rays, each predator's timers offset by its index
--   field            staggered, the seabed and walls from precomputed fields (a height field, and a blocked-cell
--                    grid for walls) instead of rays
--   decide           `field`, plus thinking (target, state) split from steering: each predator decides at 3 Hz,
--                    staggered across steps, and steers every step

local Predators = {}

local SHARKS = 20
local HISTORY = 16
local CHARGE_RANGE, BITE_REACH = 60, 6
local TURN = 1.6

local function turnToward(from, to, angle)
	local axis = from:Cross(to)
	local sine = axis.Magnitude
	local cosine = from:Dot(to)
	local between = math.atan2(sine, cosine)
	if between <= angle then
		return to
	end
	if sine < 1e-6 then
		axis = if math.abs(from.Y) < 0.9 then from:Cross(Vector3.yAxis) else from:Cross(Vector3.xAxis)
	end
	return CFrame.fromAxisAngle(axis.Unit, angle):VectorToWorldSpace(from).Unit
end

function Predators.world(n, half, seed, stagger)
	local rng = Random.new(seed or 3)
	local sharks = {}
	for k = 1, SHARKS do
		sharks[k] = Vector3.new(rng:NextNumber(-half, half) * 0.8, rng:NextNumber(-150, -20), rng:NextNumber(-half, half) * 0.8)
	end
	local list = table.create(n)
	for i = 1, n do
		local home = sharks[(i - 1) % SHARKS + 1]
		local p = home + Vector3.new(rng:NextNumber(-150, 150), rng:NextNumber(-10, 10), rng:NextNumber(-150, 150))
		list[i] = {
			position = p,
			forward = (home - p).Unit,
			target = (i - 1) % SHARKS + 1,
			speed = 0,
			state = 1, -- 1 stalk, 2 charge, 3 retreat
			since = 0,
			floorY = -400,
			floorAt = if stagger then (i % 8) / 16 - 0.5 else -math.huge,
			wallAt = if stagger then (i % 4) / 16 - 0.25 else -math.huge,
			decideAt = (i % 5) / 15,
			avoid = Vector3.zero,
			hist = table.create(HISTORY, p),
			head = 1,
		}
	end
	return { sharks = sharks, list = list }
end

-- One step of every predator. `env` answers floor(x, y, z) and wall(position, ahead) -> normal or nil.
function Predators.step(w, dt, now, env, split)
	local sharks = w.sharks
	for k = 1, SHARKS do
		local s = sharks[k]
		sharks[k] = s + Vector3.new(math.sin(now + k) * 9 * dt, 0, math.cos(now + k) * 9 * dt)
	end
	for _, h in w.list do
		local position = h.position
		-- Thinking: which shark is nearest (the hunters' nearestShark), and the state's transitions.
		if not split or now >= h.decideAt then
			if split then
				h.decideAt = now + 1 / 3
			end
			local best, bestK = math.huge, h.target
			for k = 1, SHARKS do
				local d = (sharks[k] - position).Magnitude
				if d < best then
					best, bestK = d, k
				end
			end
			h.target = bestK
			local distance = (sharks[h.target] - position).Magnitude
			if h.state == 1 and distance < CHARGE_RANGE and now - h.since > 1 then
				h.state, h.since = 2, now
			elseif h.state == 2 and (distance < BITE_REACH or now - h.since > 3) then
				h.state, h.since = 3, now
			elseif h.state == 3 and now - h.since > 2 then
				h.state, h.since = 1, now
			end
		end
		local target = sharks[h.target]
		local goal = if h.state == 3 then position - (target - position).Unit * 50 else target
		local speed = if h.state == 2 then 40 else 18
		if now - h.wallAt > 0.25 then
			h.wallAt = now
			local normal = env.wall(position, h.forward * (math.max(h.speed, 1) * 0.6 + 12))
			h.avoid = if normal then normal * 2 else h.avoid * 0.5
		end
		local want = goal - position
		want = (if want.Magnitude > 1e-3 then want.Unit else h.forward) + h.avoid
		want = if want.Magnitude > 1e-3 then want.Unit else h.forward
		local forward = turnToward(h.forward, want, TURN * dt)
		h.speed += (speed - h.speed) * (1 - math.exp(-2 * dt))
		position += forward * (h.speed * dt)
		if now - h.floorAt > 0.5 then
			h.floorAt = now
			h.floorY = env.floor(position.X, position.Y + 12, position.Z)
		end
		local top, bottom = -6, h.floorY + 6
		position = Vector3.new(position.X, math.clamp(position.Y, math.min(bottom, top), top), position.Z)
		h.position, h.forward = position, forward
		h.head = h.head % HISTORY + 1
		h.hist[h.head] = position
	end
end

-- The environment from rays against the seabed parts, as HunterService asks it.
function Predators.rays(field)
	local params = field.params
	return {
		floor = function(x, from, z)
			local hit = workspace:Raycast(Vector3.new(x, from, z), Vector3.new(0, -2000, 0), params)
			return if hit then hit.Position.Y else from - 2000
		end,
		wall = function(position, ahead)
			local hit = workspace:Raycast(position, ahead, params)
			return hit and hit.Normal
		end,
	}
end

-- The environment from fields: the height field for the seabed, and a 16-stud grid of blocked cells (baked from the
-- same seabed) for walls, stepping along the ray a cell at a time.
function Predators.fields(field, sample)
	local CELLW = 16
	local half = field.half
	local width = math.ceil(2 * half / CELLW)
	local blocked = {}
	-- A cell counts as blocked at a height if the seabed there is above it; the rocks are baked as raised floor.
	for i = 0, width - 1 do
		for j = 0, width - 1 do
			local x, z = -half + (i + 0.5) * CELLW, -half + (j + 0.5) * CELLW
			blocked[i * width + j + 1] = sample(x, z)
		end
	end
	return {
		floor = function(x, _from, z)
			return sample(x, z)
		end,
		wall = function(position, ahead)
			local steps = math.ceil(ahead.Magnitude / CELLW)
			local stepV = ahead / steps
			local p = position
			for _ = 1, steps do
				p += stepV
				local i = math.clamp((p.X + half) // CELLW, 0, width - 1)
				local j = math.clamp((p.Z + half) // CELLW, 0, width - 1)
				if blocked[i * width + j + 1] > p.Y then
					return -ahead.Unit
				end
			end
			return nil
		end,
	}
end

return Predators
