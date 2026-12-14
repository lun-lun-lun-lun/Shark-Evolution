--!strict
-- Spec: wiki/systems/shark-movement.md (The ragdoll)
-- How a shark's ragdoll flops on land: limp, thrown by each hop and landing as it falls (the user, 2026-11-14, with
-- a video of a limp avatar bouncing on its back: "Make sure they actually look like they're flopping ragdoll-like on
-- land. I can see the neutral animation and instead of a ragdoll it looks like theyre still trying to swim"). Nothing
-- here poses the body: its muscles only hold it weakly straight (SharkRagdoll), so between hops it lies as it fell,
-- and what moves it in the air is what each hop gives each of its bodies, here:
--
-- - the hop's way along the ground, the same for every body;
-- - its rise, the middle of the body more than its ends (HOP_ARCH), so it's thrown up from the middle and its head and
--   tail hang and swing, then slap down; the whole body's rise is the hop's, less what it's already rising;
-- - a twist: the chest rolls about its length and turns a little (HOP_ROLL, HOP_YAW), either way by chance, and the
--   head, the tail and the fins are each given a spin of their own (HOP_FLAIL), so every hop flails differently.
--
-- A jump flails JUMP_FLAIL times as much. Pure: it reads and writes no Instances, and its chance is its own (a small
-- generator from a seed), so a spec can replay it.

local C = require(script.Parent.RagdollConfig)

local LandFlop = {}

export type Flop = {
	state: number, -- the generator's state, never 0
	hops: number, -- how many hops it's given
}

-- What one body of the ragdoll is, for its kick: its place along the shark (0 the snout, 1 the tail's tip), its mass,
-- and whether it's the chest (it takes the twist), an end (the head, the tail: its own spin) or a fin.
export type Part = {
	place: number,
	mass: number,
	kind: string, -- "chest", "end", "fin" or "spine"
}

function LandFlop.new(seed: number?): Flop
	local state = math.floor(math.abs(seed or 20261114)) % 4294967296
	return { state = if state == 0 then 1 else state, hops = 0 }
end

-- The next number in [0, 1) from the flop's own generator (xorshift32).
function LandFlop.random(flop: Flop): number
	local x = flop.state
	x = bit32.bxor(x, bit32.lshift(x, 13))
	x = bit32.bxor(x, bit32.rshift(x, 17))
	x = bit32.bxor(x, bit32.lshift(x, 5))
	flop.state = if x == 0 then 1 else x
	return x / 4294967296
end

local function sign(flop: Flop): number
	return if LandFlop.random(flop) < 0.5 then -1 else 1
end

-- How central a place along the shark is: 1 at HOP_MIDDLE, falling to 0 at the snout and the tail's tip.
local function central(place: number): number
	local middle = C.HOP_MIDDLE
	local from = if place < middle then (middle - place) / middle else (place - middle) / (1 - middle)
	return math.clamp(1 - from, 0, 1)
end

-- One hop's kick for every body (parts, in the ragdoll's order): what to add to each one's velocity (`velocity`) and
-- to its spin (`spin`, radians a second about world axes), for a hop that goes `along` (studs a second, along the
-- ground) and rises at `rise` (studs a second) from a body whose middle already rises at `rising`. The shark's
-- `forward` and `up` are the chest's. Writes into the two tables given and returns nothing.
function LandFlop.kick(
	flop: Flop,
	parts: { Part },
	along: Vector3,
	rise: number,
	rising: number,
	forward: Vector3,
	up: Vector3,
	jump: boolean,
	velocity: { Vector3 },
	spin: { Vector3 }
)
	flop.hops += 1
	local flail = if jump then C.JUMP_FLAIL else 1
	-- the middle rises more than the ends, and the whole body by the hop's rise less its own
	local mass, mean = 0, 0
	for _, part in parts do
		mass += part.mass
		mean += part.mass * central(part.place)
	end
	mean = if mass > 0 then mean / mass else 0
	local lift = math.max(rise - rising, 0)
	local roll = sign(flop) * C.HOP_ROLL * (0.5 + 0.5 * LandFlop.random(flop)) * flail
	local yaw = sign(flop) * C.HOP_YAW * LandFlop.random(flop) * flail
	for i, part in parts do
		local arch = 1 + C.HOP_ARCH * (central(part.place) - mean)
		velocity[i] = along + Vector3.new(0, lift * arch, 0)
		if part.kind == "chest" then
			spin[i] = forward * roll + up * yaw
		elseif part.kind == "end" or part.kind == "fin" then
			-- a spin of its own, any way, as strong as the kind's
			local x, y, z = LandFlop.random(flop) * 2 - 1, LandFlop.random(flop) * 2 - 1, LandFlop.random(flop) * 2 - 1
			local axis = Vector3.new(x, y, z)
			axis = if axis.Magnitude > 1e-3 then axis.Unit else up
			local strength = if part.kind == "end" then C.HOP_FLAIL else C.FIN_FLAIL
			spin[i] = axis * (strength * (0.4 + 0.6 * LandFlop.random(flop)) * flail)
		else
			spin[i] = Vector3.zero
		end
	end
end

return LandFlop
