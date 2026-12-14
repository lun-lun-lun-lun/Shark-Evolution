--!strict
-- Spec: wiki/systems/growth.md
-- Growth is the shark's health. Its mass runs from 1 (its base) to MAX_SCALE³ (MAX_SCALE times as long). Eating adds
-- prey mass, hunger burns mass back toward the base, and a hit takes growth away; a hit bigger than the growth left
-- kills. The growth fraction g = ln(mass) / ln(MAX_SCALE³) runs from 0 at the base to 1 at the most, so equal steps of
-- g are equal steps of length. Pure functions, the same on the server (which decides) and the client (which shows).

local EatConfig = require(script.Parent.EatConfig)
local Sections = require(script.Parent.Sections)

local C = EatConfig

local Growth = {}

-- The numbers one shark grows by. Every shark gets the defaults for now; upgrades will raise them per player
-- (a bigger base, a higher cap, slower hunger) without changing the rules.
export type Body = {
	baseLength: number, -- studs at scale 1
	baseMass: number, -- studs³ at scale 1: its body volume (SharkSizes.volume)
	baseClass: number, -- its size tier's index in TIERS
	maxScale: number,
	foodGain: number,
	hungerTime: number,
}

function Growth.body(baseLength: number, baseMass: number, baseClass: number): Body
	return {
		baseLength = baseLength,
		baseMass = math.max(baseMass, 1e-3),
		baseClass = baseClass,
		maxScale = C.MAX_SCALE,
		foodGain = C.FOOD_GAIN,
		hungerTime = C.HUNGER_TIME,
	}
end

-- The most mass a body reaches.
function Growth.maxMass(body: Body): number
	return body.maxScale ^ 3
end

-- The growth fraction of `mass`: 0 at the base, 1 at the most.
function Growth.fraction(body: Body, mass: number): number
	return math.clamp(math.log(math.max(mass, 1)) / (3 * math.log(body.maxScale)), 0, 1)
end

-- What clients are to be told of growth fraction g (to GROWTH_SHOWN), given what they were last told (`shown`): the new
-- value, or nil for nothing new. While hunger's drain is all that moved it (`draining`), nothing until it's
-- GROWTH_HUNGER_SHOWN from what they have, or at the bottom.
function Growth.told(g: number, shown: number, draining: boolean?): number?
	local exact = math.floor(g / C.GROWTH_SHOWN + 0.5) * C.GROWTH_SHOWN
	if exact == shown then
		return nil
	end
	if draining and exact > 0 and math.abs(exact - shown) < C.GROWTH_HUNGER_SHOWN - 1e-9 then
		return nil
	end
	return exact
end

-- The mass at growth fraction g.
function Growth.massAt(body: Body, g: number): number
	return math.exp(math.clamp(g, 0, 1) * 3 * math.log(body.maxScale))
end

-- The step the drawn length is on (0 to GROWTH_STEPS), and the scale that step draws.
function Growth.step(body: Body, mass: number): number
	return math.floor(Growth.fraction(body, mass) * C.GROWTH_STEPS + 0.5)
end

function Growth.stepScale(body: Body, step: number): number
	return body.maxScale ^ (math.clamp(step, 0, C.GROWTH_STEPS) / C.GROWTH_STEPS)
end

-- One frame of a drawn length easing to `goal`: a critically damped spring, solved exactly, so it takes the same time at
-- any frame rate, starts and ends with no jump and never overshoots. `rate` is its speed in studs a second. Returns the
-- new length and rate; once it's there it returns exactly `goal` and 0.
function Growth.easeLength(length: number, rate: number, goal: number, dt: number): (number, number)
	local w = C.GROW_EASE
	local gap = length - goal
	local k = (rate + w * gap) * dt
	local e = math.exp(-w * dt)
	local nextGap = (gap + k) * e
	local nextRate = (rate - w * k) * e
	local near = C.GROW_ARRIVED * goal
	if math.abs(nextGap) <= near and math.abs(nextRate) <= w * near then
		return goal, 0
	end
	return goal + nextGap, nextRate
end

-- How many classes above its base a shark of `scale` eats at: one for each TIER_STEP of length.
function Growth.classBonus(scale: number): number
	return math.max(0, math.floor(math.log(math.max(scale, 1)) / math.log(C.TIER_STEP) + 1e-6))
end

-- The mass after eating prey of `preyMass` studs³, capped.
function Growth.feed(body: Body, mass: number, preyMass: number): number
	return math.min(mass + body.foodGain * preyMass / body.baseMass, Growth.maxMass(body))
end

-- The mass after swallowing prey whole: the same, but one swallow adds at most SWALLOW_GAIN of the shark's own mass.
function Growth.swallow(body: Body, mass: number, preyMass: number): number
	local gain = math.min(body.foodGain * preyMass / body.baseMass, C.SWALLOW_GAIN * mass)
	return math.min(mass + gain, Growth.maxMass(body))
end

-- The mass after `dt` seconds of hunger: it burns in proportion, never below the base.
function Growth.hunger(body: Body, mass: number, dt: number): number
	local rate = 3 * math.log(body.maxScale) / body.hungerTime
	return math.max(1, mass * math.exp(-rate * dt))
end

-- The mass after a hit that takes `damage` of the growth fraction, and whether it killed: a hit bigger than the
-- growth left kills, so a shark at its base dies to any hit.
function Growth.hurt(body: Body, mass: number, damage: number): (number, boolean)
	local g = Growth.fraction(body, mass)
	if damage > g + 1e-9 then
		return 1, true
	end
	return Growth.massAt(body, g - damage), false
end

-- How much bigger prey is than a shark, in its real size: its length over the shark's and the cube root of its weight
-- over the shark's, as their geometric mean. Long thin things count for less than their length, heavy ones for more.
function Growth.sizeRatio(length: number, volume: number, preyLength: number, preyMass: number): number
	local long = preyLength / math.max(length, 1e-3)
	local bulk = (preyMass / math.max(volume, 1e-3)) ^ (1 / 3)
	return math.sqrt(long * bulk)
end

-- The ladder's rung a thing of this length is on: the first whose biggest shark is at least as long.
function Growth.preyRung(length: number): number
	for k, top in C.RUNG_TOP do
		if length <= top then
			return k
		end
	end
	return #C.RUNG_TOP
end

-- The rung a shark of this length has reached: the last whose smallest shark it's as long as.
function Growth.sharkRung(length: number): number
	local rung = 1
	for k, bottom in C.RUNG_BOTTOM do
		if length >= bottom then
			rung = k
		end
	end
	return rung
end

-- The size category a length is in: 0 below every shark, then the first tier whose biggest shark is at least as long. S
-- holds the first three rungs, and each tier from M up one.
function Growth.classOfLength(length: number): number
	if length < C.BELOW_S then
		return 0
	end
	return math.max(Growth.preyRung(length) - 2, 1)
end

-- The gap between prey and a shark, in ladder rungs (below 0 it's devoured whole, at 0 it's a fight for a large portion,
-- above 0 the shark struggles more and takes less), from this shark's own length and volume, not its letter: a 7.8-stud
-- S shark isn't an 18-stud one. What's no longer than the biggest shark on the rung it has reached goes down whole, unless
-- it's about as big as the shark in real size, which is a fight. A person goes by its class alone.
function Growth.sizeGap(
	length: number,
	volume: number,
	class: number,
	preyLength: number,
	prey: { class: number, mass: number, avatar: boolean? }
): number
	if prey.avatar then
		return prey.class - class -- a person goes by its category alone
	end
	local up = Growth.preyRung(preyLength) - Growth.sharkRung(length)
	if up > 0 then
		return up - 1
	end
	if Growth.sizeRatio(length, volume, preyLength, prey.mass) >= C.WHOLE_RATIO then
		return 0
	end
	return up - 1
end

-- How a shark eats prey: "ram" (a vehicle: never with its jaws, only broken by a crash), "ignore" (too small to
-- notice), "snap" (sucked in with a quick
-- bite), "swallow" (bitten and swallowed whole), "tussle" (held, fought over and torn apart a bite at a time), "nick"
-- (too big to hold on to: a bite and it bounces off) or "needs" (too big, or too dangerous, to bite at all), and the gap.
function Growth.eatMode(
	length: number,
	volume: number,
	class: number,
	preyLength: number,
	prey: {
		class: number,
		mass: number,
		hazard: boolean?,
		avatar: boolean?,
		fast: boolean?,
		needs: number?,
		vehicle: boolean?,
	}
): (string, number)
	local gap = Growth.sizeGap(length, volume, class, preyLength, prey)
	if prey.vehicle then
		return "ram", gap
	end
	if prey.hazard and (prey.needs or prey.class) > class then
		return "needs", gap
	end
	if gap >= C.BOUNCE_GAP then
		return "needs", gap
	elseif gap >= C.NO_GRIP_GAP or (prey.fast and gap >= 0) then
		return "nick", gap
	elseif gap >= 0 then
		return "tussle", gap
	end
	local r = preyLength / math.max(length, 1e-3)
	if r < C.IGNORE_RATIO then
		return "ignore", gap
	elseif r < C.BITE_RATIO then
		return "snap", gap
	end
	return "swallow", gap
end

-- Whether a mode devours its prey whole: those prey are hit as a sphere (Growth.reachesSphere).
function Growth.isWhole(mode: string): boolean
	return mode == "snap" or mode == "swallow"
end

-- One entry of a table indexed by gap + 1, the last entry for anything higher.
function Growth.byGap(list: { number }, gap: number): number
	return list[math.clamp(gap + 1, 1, #list)]
end

-- How big a bite is next to the shark: the piece it takes, as a share of the shark's own mass `volume`. `share` of the
-- usual portion for the gap (SCAVENGE for a second shark's), and no more than what's `left` of prey of mass `preyMass`.
function Growth.biteSize(volume: number, preyMass: number, gap: number, left: number, share: number): number
	local portion = math.min(Growth.byGap(C.PORTION, gap) * share, math.max(left, 0))
	return portion * preyMass / math.max(volume, 1e-6)
end

-- How hard a bite shakes the view, BITE_SHAKE_MIN to 1, from its size next to the shark (Growth.biteSize).
function Growth.biteShake(size: number): number
	return math.clamp(math.sqrt(math.max(size, 0) / C.BITE_SHAKE_FULL), C.BITE_SHAKE_MIN, 1)
end

-- Seconds of struggle before a bite comes away.
function Growth.tearTime(length: number, gap: number): number
	return Growth.byGap(C.TEAR_TIME, gap) * (math.max(length, 1) / 7.9) ^ C.TEAR_SIZE
end

-- Whether a point `radius` across is within reach of a mouth at `mouth` facing `forward` (a unit vector): touching
-- the mouth (MOUTH_RADIUS lengths), or within `reach` lengths and `coneDeg` degrees of the nose.
function Growth.inReach(
	mouth: Vector3,
	forward: Vector3,
	length: number,
	target: Vector3,
	radius: number,
	reach: number,
	coneDeg: number
): boolean
	local offset = target - mouth
	local distance = offset.Magnitude
	if distance <= C.MOUTH_RADIUS * length + radius then
		return true
	end
	if distance > reach * length + radius then
		return false
	end
	return offset:Dot(forward) >= math.cos(math.rad(coneDeg)) * distance
end

-- The same for prey with length: the point nearest the mouth along its spine, heading `dir` through `position`, so a
-- shark can bite a long thing anywhere along it, with PREY_RADIUS of its length (capped by the shark's size) as its girth.
function Growth.inReachOf(
	mouth: Vector3,
	forward: Vector3,
	length: number,
	position: Vector3,
	dir: Vector3,
	preyLength: number,
	reach: number,
	coneDeg: number
): boolean
	local along = math.clamp((mouth - position):Dot(dir), -0.42 * preyLength, 0.42 * preyLength)
	local point = position + dir * along
	local radius = C.PREY_RADIUS * math.min(preyLength, 1.5 * length)
	return Growth.inReach(mouth, forward, length, point, radius, reach, coneDeg)
end

-- Whether prey a shark has to fight is within reach of its mouth, by its real body: its chunks as built (`data`, those in
-- `mask` still on, Sections.gapTo), drawn `preyLength` long, at `position` heading `dir`. The mouth bites if it touches
-- that body (MOUTH_RADIUS lengths), or the body's within `reach` lengths and `coneDeg` degrees of the nose. Prey with no
-- build goes by its spine (Growth.inReachOf).
function Growth.bodyInReach(
	mouth: Vector3,
	forward: Vector3,
	length: number,
	position: Vector3,
	dir: Vector3,
	preyLength: number,
	data: Sections.Data,
	mask: number,
	reach: number,
	coneDeg: number
): boolean
	if not Sections.shaped(data) then
		return Growth.inReachOf(mouth, forward, length, position, dir, preyLength, reach, coneDeg)
	end
	local scale = preyLength / math.max(data.length, 1e-3)
	-- Too far from its middle for any of its body to be in reach: said from one distance, without placing its chunks.
	-- (The gap to the nearest chunk is never less than the distance to the middle less the ball that holds them all.)
	if
		(mouth - position).Magnitude - Sections.bound(data) * scale
		> math.max(reach, C.MOUTH_RADIUS) * length + 1e-3
	then
		return false
	end
	local up = Vector3.yAxis - dir * dir.Y
	up = if up.Magnitude > 1e-3 then up.Unit else Vector3.zAxis
	local frame = CFrame.lookAt(position, position + dir, up)
	local gap, at = Sections.gapTo(data, mask, frame:PointToObjectSpace(mouth) / scale)
	gap *= scale
	if gap <= C.MOUTH_RADIUS * length then
		return true
	end
	if gap > reach * length then
		return false
	end
	local toward = frame:PointToWorldSpace(at * scale) - mouth
	local distance = toward.Magnitude
	return toward:Dot(forward) >= math.cos(math.rad(coneDeg)) * distance
end

-- The hit sphere's radius for prey devoured whole, from the radius of the sphere that holds its whole drawn body.
function Growth.devourRadius(bodyRadius: number): number
	return C.DEVOUR_SPHERE * bodyRadius
end

-- Whether prey devoured whole, a sphere of `radius` round `center`, is within reach of a mouth at `mouth` facing `forward`
-- (a unit vector): the sphere touching the mouth (MOUTH_RADIUS lengths), or reaching into the cone of `coneDeg` degrees
-- round the nose and `reach` lengths long. So it counts as soon as any of the sphere is in there, not only its middle.
function Growth.reachesSphere(
	mouth: Vector3,
	forward: Vector3,
	length: number,
	center: Vector3,
	radius: number,
	reach: number,
	coneDeg: number
): boolean
	local offset = center - mouth
	local distance = offset.Magnitude
	if distance <= C.MOUTH_RADIUS * length + radius then
		return true
	end
	if distance > reach * length + radius then
		return false
	end
	-- Along the nose and square to it. The centre's distance from the cone's side is across·cos − along·sin; if it's
	-- nearer the cone's tip than its side, it's outside: the first test has already said no to the tip.
	local along = offset:Dot(forward)
	local across = math.sqrt(math.max(distance * distance - along * along, 0))
	local angle = math.rad(coneDeg)
	local c, s = math.cos(angle), math.sin(angle)
	return along * c + across * s >= 0 and across * c - along * s <= radius
end

-- Where the mouth of a shark `length` long is, from its physics root's CFrame.
function Growth.mouth(root: CFrame, length: number): Vector3
	return root.Position + root.LookVector * (C.MOUTH_AHEAD * length)
end

return Growth
