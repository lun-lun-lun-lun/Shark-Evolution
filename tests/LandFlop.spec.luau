--!nocheck
-- Specs for how a shark's ragdoll flops on land (wiki/systems/shark-movement.md, The ragdoll): limp, every hop throws
-- its bodies: the hop's way along the ground for all, the whole body rising at the hop's speed less what it already
-- rises, the middle more than the ends, a twist on the chest either way by chance, and spins of their own for the
-- head, the tail and the fins, different every hop; a jump flails more. Nothing poses it.

local roblox = require("@lune/roblox")
local Harness = require("./Harness")
local Loader = require("./Loader")

local Vector3 = roblox.Vector3

local test, check = Harness.test, Harness.check

local LandFlop = Loader.require("src/shared/Movement/LandFlop.luau")
local C = Loader.require("src/shared/Movement/RagdollConfig.luau")

-- A lemon shark's bodies, roughly: their place along it (0 the snout), mass and kind, in SharkRagdoll's order.
local PARTS = {
	{ place = 0.34, mass = 3.6, kind = "chest" },
	{ place = 0.12, mass = 4.4, kind = "end" },
	{ place = 0.5, mass = 1.6, kind = "spine" },
	{ place = 0.6, mass = 1.3, kind = "spine" },
	{ place = 0.68, mass = 0.8, kind = "spine" },
	{ place = 0.76, mass = 0.6, kind = "spine" },
	{ place = 0.9, mass = 0.9, kind = "end" },
	{ place = 0.36, mass = 0.2, kind = "fin" },
	{ place = 0.36, mass = 0.2, kind = "fin" },
}

local FORWARD, UP = Vector3.new(0, 0, -1), Vector3.new(0, 1, 0)

local function hop(flop, rise, rising, jump)
	local v, w = {}, {}
	LandFlop.kick(flop, PARTS, Vector3.new(3, 0, -10), rise, rising, FORWARD, UP, jump, v, w)
	return v, w
end

local function middle(v)
	local m, sum = 0, Vector3.zero
	for i, part in PARTS do
		m += part.mass
		sum += v[i] * part.mass
	end
	return sum / m
end

test("every body goes the hop's way along the ground, and the whole body rises at its speed", function()
	local v = hop(LandFlop.new(7), 28, 0, false)
	for i in PARTS do
		check(v[i].X == 3 and v[i].Z == -10, "body " .. i .. " goes the hop's way")
	end
	local mid = middle(v)
	check(math.abs(mid.Y - 28) < 1e-3, string.format("its middle rises at 28: %.4f", mid.Y))
end)

test("what it already rises counts, and it's never pushed down", function()
	local v = hop(LandFlop.new(7), 28, 10, false)
	check(math.abs(middle(v).Y - 18) < 1e-3, string.format("rising at 10, it's given 18: %.4f", middle(v).Y))
	v = hop(LandFlop.new(7), 28, 40, false)
	for i in PARTS do
		check(v[i].Y == 0, "already rising faster: nothing up or down for body " .. i)
	end
end)

test("the middle is thrown up more than the ends, so they hang", function()
	local v = hop(LandFlop.new(7), 28, 0, false)
	check(
		v[1].Y > v[2].Y and v[1].Y > v[7].Y,
		string.format("chest %.1f, head %.1f, tail %.1f", v[1].Y, v[2].Y, v[7].Y)
	)
	check(v[7].Y > 0 and v[2].Y > 0, "the ends still rise")
end)

test("the chest twists either way by chance; the ends and fins spin; the spine doesn't", function()
	local flop = LandFlop.new(11)
	local rolls = { left = 0, right = 0 }
	local different = false
	local last = nil
	for _ = 1, 40 do
		local _, w = hop(flop, 28, 0, false)
		local roll = w[1]:Dot(FORWARD)
		check(
			math.abs(roll) >= 0.5 * C.HOP_ROLL - 1e-6 and math.abs(roll) <= C.HOP_ROLL + 1e-6,
			"a roll within its range"
		)
		if roll > 0 then
			rolls.right += 1
		else
			rolls.left += 1
		end
		check(w[2].Magnitude > 0 and w[7].Magnitude > 0 and w[8].Magnitude > 0, "the head, tail and a fin spin")
		check(w[2].Magnitude <= C.HOP_FLAIL + 1e-6 and w[8].Magnitude <= C.FIN_FLAIL + 1e-6, "within their strength")
		check(w[3] == Vector3.zero, "the spine is only carried")
		if last and (w[7] - last).Magnitude > 1e-3 then
			different = true
		end
		last = w[7]
	end
	check(rolls.left > 5 and rolls.right > 5, string.format("both ways: %d left, %d right", rolls.left, rolls.right))
	check(different, "every hop flails differently")
end)

test("a jump flails more than a hop", function()
	local total = { hop = 0, jump = 0 }
	local a, b = LandFlop.new(3), LandFlop.new(3)
	for _ = 1, 30 do
		local _, w = hop(a, 28, 0, false)
		local _, wj = hop(b, 28, 0, true)
		total.hop += w[1].Magnitude + w[7].Magnitude
		total.jump += wj[1].Magnitude + wj[7].Magnitude
	end
	check(total.jump > total.hop * 1.2, string.format("%.0f against %.0f", total.jump, total.hop))
end)

test("the same seed throws the same way", function()
	local _, w1 = hop(LandFlop.new(99), 28, 0, false)
	local _, w2 = hop(LandFlop.new(99), 28, 0, false)
	for i in PARTS do
		check(w1[i] == w2[i], "body " .. i)
	end
	check(LandFlop.random(LandFlop.new(0)) >= 0, "a seed of 0 still runs")
end)
