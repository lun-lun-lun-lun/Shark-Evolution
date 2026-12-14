--!nocheck
-- Specs for the prey marker's rules (wiki/systems/ui.md, The prey marker): what it points at goes by Growth.isWhole,
-- when it changes its mind, how big its ring is, which way its arrow points and where on the edge it sits.

local roblox = require("@lune/roblox")
local Harness = require("./Harness")
local Loader = require("./Loader")

local Vector2, Vector3 = roblox.Vector2, roblox.Vector3

local test, check = Harness.test, Harness.check

local PreyPick = Loader.require("src/client/Eating/PreyPick.luau")
local Growth = Loader.require("src/shared/Eating/Growth.luau")
local EatConfig = Loader.require("src/shared/Eating/EatConfig.luau")

local function near(a, b, tolerance)
	return math.abs(a - b) <= (tolerance or 1e-6)
end

test("the marker points only at what goes down whole: never a fight, a nick or a vehicle", function()
	check(Growth.isWhole("snap") and Growth.isWhole("swallow"), "snap and swallow are whole")
	for _, mode in { "tussle", "nick", "needs", "ram", "ignore" } do
		check(not Growth.isWhole(mode), mode .. " isn't whole")
	end
	-- a starter shark (7.9 studs, class 1): a sardine goes down whole, a fishing boat never does
	local sardine = EatConfig.PREY["sardine"]
	local boat = EatConfig.PREY["fishing-boat"]
	check(sardine ~= nil and boat ~= nil, "the sardine and the fishing boat are prey")
	local mode = Growth.eatMode(7.9, 11.5, 1, 0.6, sardine)
	check(Growth.isWhole(mode), "sardine: " .. mode)
	mode = Growth.eatMode(400, 1e6, 9, 30, boat)
	check(mode == "ram", "a boat, even to a giant: " .. mode)
end)

test("a new nearest takes over only once it's clearly nearer", function()
	check(PreyPick.takes(nil, 50, 0.25), "nothing held: anything takes over")
	check(not PreyPick.takes(40, 35, 0.25), "35 against 40 held: not enough")
	check(PreyPick.takes(40, 29, 0.25), "29 against 40 held: it takes over")
	check(not PreyPick.takes(40, 40, 0), "as near, with no margin: the held one stays")
end)

test("the ring is the fish's size on the screen with some room, held between its least and most", function()
	-- a 1-stud ball 10 studs off, 70 degrees of view on a 400-pixel screen: 2 / 10 * 285.6 = 57 px, plus 2 × 5
	local focal = 200 / math.tan(math.rad(35))
	local across = PreyPick.ring(1, 10, 70, 400, 5, 18, 90)
	check(near(across, 2 / 10 * focal + 10, 1e-3), "ring " .. across)
	check(PreyPick.ring(0.1, 200, 70, 400, 5, 18, 90) == 18, "far off: never under the least")
	check(PreyPick.ring(5, 2, 70, 400, 5, 18, 90) == 90, "right in front: never over the most")
	check(PreyPick.ring(1, 0, 70, 400, 5, 18, 90) == 90, "at the camera: no division by zero")
end)

test("the ring is drawn in whole pixels and doesn't flicker between two of them", function()
	check(PreyPick.whole(57.2, nil, 0.75) == 57, "nothing drawn yet: the nearest whole pixel")
	check(PreyPick.whole(57.6, nil, 0.75) == 58, "and up from half")
	-- a fish drifting nearer by a fraction of a pixel a frame: the size holds until it's most of a pixel off
	check(PreyPick.whole(57.4, 57, 0.75) == 57, "0.4 off: it keeps its size")
	check(PreyPick.whole(57.74, 57, 0.75) == 57, "0.74 off: still")
	check(PreyPick.whole(57.8, 57, 0.75) == 58, "0.8 off: the next pixel")
	check(PreyPick.whole(56.2, 57, 0.75) == 56, "and down as readily")
	-- one hovering about a half pixel, which plain rounding would flip every frame, never changes
	local held: number? = nil
	local changes = 0
	for i = 1, 200 do
		local now = PreyPick.whole(40.5 + 0.2 * math.sin(i * 1.7), held, 0.75)
		if held and now ~= held then
			changes += 1
		end
		held = now
	end
	check(changes == 0, "hovering between two sizes: " .. changes .. " changes in 200 frames")
	-- and one that grows steadily is never more than the slack from its true size, a step a pixel
	held = nil
	local worst, steps = 0, 0
	for i = 0, 400 do
		local across = 18 + i * 0.13
		local now = PreyPick.whole(across, held, 0.75)
		if held and now ~= held then
			steps += 1
			check(math.abs(now - held) == 1, "a step of " .. math.abs(now - held))
		end
		held = now
		worst = math.max(worst, math.abs(now - across))
	end
	check(worst < 0.75 and steps >= 50, ("growing: at most %.2f px off, %d steps"):format(worst, steps))
end)

test("out of view, the arrow points the way to turn, behind the camera too", function()
	local way = PreyPick.way(Vector3.new(5, 0, -10))
	check(near(way.X, 1) and near(way.Y, 0), "ahead to the right: right")
	way = PreyPick.way(Vector3.new(0, 4, -10))
	check(near(way.X, 0) and near(way.Y, -1), "above: up the screen")
	way = PreyPick.way(Vector3.new(-3, 0, 10))
	check(near(way.X, -1) and near(way.Y, 0), "behind to the left: left")
	way = PreyPick.way(Vector3.new(0, 0, 10))
	check(near(way.X, 0) and near(way.Y, 1), "straight behind: down")
end)

test("the arrow sits on the edge of its box, the way it points", function()
	local low, high = Vector2.new(10, 20), Vector2.new(110, 80)
	local centre = (low + high) / 2 -- (60, 50)
	local p = PreyPick.edge(Vector2.new(1, 0), centre, low, high)
	check(near(p.X, 110) and near(p.Y, 50), ("right: %.1f, %.1f"):format(p.X, p.Y))
	p = PreyPick.edge(Vector2.new(0, -1), centre, low, high)
	check(near(p.X, 60) and near(p.Y, 20), ("up: %.1f, %.1f"):format(p.X, p.Y))
	local diagonal = Vector2.new(1, 1).Unit
	p = PreyPick.edge(diagonal, centre, low, high)
	-- the box is wider than tall: down and right meets the bottom first, 30 px down and 30 across
	check(near(p.X, 90, 1e-3) and near(p.Y, 80, 1e-3), ("diagonal: %.1f, %.1f"):format(p.X, p.Y))
	p = PreyPick.edge(Vector2.new(1, 0), centre, centre, centre)
	check(near(p.X, 60) and near(p.Y, 50), "a box of no size: its middle")
end)

test("on screen means in front of the camera and inside the margin", function()
	local size = Vector2.new(800, 400)
	check(PreyPick.onScreen(Vector2.new(400, 200), 10, size, 4), "the middle")
	check(not PreyPick.onScreen(Vector2.new(400, 200), -10, size, 4), "behind the camera")
	check(not PreyPick.onScreen(Vector2.new(2, 200), 10, size, 4), "in the margin")
	check(not PreyPick.onScreen(Vector2.new(400, 401), 10, size, 4), "below the screen")
end)
