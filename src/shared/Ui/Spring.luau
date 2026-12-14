--!strict
-- Spec: wiki/systems/ui.md (Motion)
-- Springs set by Apple's response and damping (WWDC 2018, "Designing Fluid Interfaces"), for anything a finger moves
-- in the HUD: they can be turned round mid-flight and keep their speed. Plain Luau, so the Lune specs run it.

local Spring = {}

export type Spring = {
	x: number,
	v: number,
	target: number,
	k: number, -- stiffness, (2π / response)²
	c: number, -- damping, 4π × ratio / response
	rest: boolean,
	eps: number, -- settles when within this of the target, and slower than eps × 10 a second
}

local SUBSTEP = 1 / 240

function Spring.new(x: number, eps: number?): Spring
	return { x = x, v = 0, target = x, k = 0, c = 0, rest = true, eps = eps or 0.001 }
end

-- Head for `target` with `response` seconds and a damping ratio (1: no overshoot). `v` replaces the speed: a flick's.
function Spring.to(s: Spring, target: number, response: number, damping: number, v: number?)
	s.target = target
	s.k = (2 * math.pi / response) ^ 2
	s.c = 4 * math.pi * damping / response
	if v then
		s.v = v
	end
	s.rest = false
end

function Spring.set(s: Spring, x: number)
	s.x = x
	s.target = x
	s.v = 0
	s.rest = true
end

function Spring.step(s: Spring, dt: number)
	if s.rest then
		return
	end
	local n = math.max(1, math.ceil(dt / SUBSTEP))
	local h = dt / n
	for _ = 1, n do
		local a = -s.k * (s.x - s.target) - s.c * s.v
		s.v += a * h
		s.x += s.v * h
	end
	if math.abs(s.x - s.target) < s.eps and math.abs(s.v) < s.eps * 10 then
		s.x = s.target
		s.v = 0
		s.rest = true
	end
end

-- How much further a flick at `v` (per second) coasts, at Apple's normal scroll deceleration (0.998 a millisecond).
local RATE = 0.998
function Spring.project(v: number): number
	return (v / 1000) * RATE / (1 - RATE)
end

-- Rubber-banding past a limit: pulled `x`, it moves this much, never more than `dim`.
function Spring.rubber(x: number, dim: number): number
	return (1 - 1 / (x * 0.55 / dim + 1)) * dim
end

return Spring
