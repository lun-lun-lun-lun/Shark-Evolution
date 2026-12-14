--!nocheck
-- Specs for rogue waves and flowing water (wiki/systems/water.md, Rogue waves and Flowing water): a rogue wave is
-- the same everywhere, stands where and when its hash says, and gameplay's surface rides it; flowing water keeps its
-- total, fills basins level, closes craters, pours in over a shore and stays finite.

local fs = require("@lune/fs")
local Harness = require("./Harness")
local Loader = require("./Loader")

local test, check = Harness.test, Harness.check

local WATER = "src/shared/Water/"
local shipped = Loader.require(WATER .. "WaterConfig")
local ShippedRogue = Loader.require(WATER .. "Rogue")
local ShippedSwell = Loader.require(WATER .. "Swell")

-- The swell alone, with rogue waves off, to compare against.
local offConfig = table.clone(shipped)
offConfig.ROGUE_CHANCE = 0
local OffRogue = Loader.requireWith(WATER .. "Rogue", { [WATER .. "WaterConfig"] = offConfig })
local PlainSwell =
	Loader.requireWith(WATER .. "Swell", { [WATER .. "WaterConfig"] = offConfig, [WATER .. "Rogue"] = OffRogue })

-- The shipped config with rogue waves on: every square gets one each minute.
local config = table.clone(shipped)
config.ROGUE_CHANCE = 1
config.ROGUE_PERIOD = 60
-- Squares wider than the shipped ones, so most waves stand alone.
config.ROGUE_CELL = 2048
local Rogue = Loader.requireWith(WATER .. "Rogue", { [WATER .. "WaterConfig"] = config })
local Swell = Loader.requireWith(WATER .. "Swell", { [WATER .. "WaterConfig"] = config, [WATER .. "Rogue"] = Rogue })

local LIFE = 2 * config.ROGUE_GROWTH

-- The first wave near (x, z) after t that's alone at its peak, so its height there is its own.
local function lonely(x, z, t)
	for _ = 1, 40 do
		local t0, x0, z0, dx, dz = Rogue.nextNear(x, z, t, 2000, 8)
		assert(t0, "no rogue wave found")
		if Rogue.near(x0, z0, t0, 0) == 1 then
			return t0, x0, z0, dx, dz
		end
		t = t0 + 1
	end
	error("every wave had company")
end

test("with rogue waves off, gameplay's surface is the swell's", function()
	check(OffRogue.ON == false and OffRogue.offset(10, 20, 1000) == 0, "an off rogue wave has height")
	local x, z, t = 37.5, -112.25, 5000.125
	local sx, sz = PlainSwell.shift(x, z, t)
	check(PlainSwell.height(x, z, t) == PlainSwell.offset(x - sx, z - sz, t), "the swell's height changed")
end)

test("the shipped config's rogue waves come, and gameplay's surface rides them", function()
	check(ShippedRogue.ON == (shipped.ROGUE_CHANCE > 0), "Rogue.ON doesn't follow ROGUE_CHANCE")
	local t0, x0, z0 = ShippedRogue.nextNear(0, 0, 1.7e9, 2000, 20)
	check(t0 ~= nil, "no rogue wave in 20 slots")
	if t0 then
		local lift = ShippedSwell.height(x0, z0, t0) - PlainSwell.height(x0, z0, t0)
		check(lift > 0.5 * shipped.ROGUE_AMPLITUDE, "lift at a shipped wave's peak " .. lift)
	end
	-- Where none reaches, nothing changes.
	local same = 0
	for k = 1, 40 do
		local x, z, t = k * 731.3, -k * 517.7, 1.7e9 + k * 13.1
		if ShippedRogue.near(x, z, t, 40) == 0 then
			same += 1
			check(ShippedSwell.height(x, z, t) == PlainSwell.height(x, z, t), "height changed away from any wave")
		end
	end
	check(same > 0, "every test point had a wave")
end)

test("a rogue wave stands ROGUE_AMPLITUDE high on its focus at its peak", function()
	local t0, x0, z0 = lonely(0, 0, 1000)
	local h = Rogue.offset(x0, z0, t0)
	check(math.abs(h - config.ROGUE_AMPLITUDE) < 1e-9, "height at the peak " .. h)
	-- The troughs either side, half a wavelength away along the heading, are about 0.78 as deep.
	local _, _, _, dx, dz = Rogue.nextNear(0, 0, t0 - 1, 2000, 1)
	local half = 0.5 * config.ROGUE_LENGTH
	local trough = Rogue.offset(x0 + dx * half, z0 + dz * half, t0)
	check(trough < -0.7 * config.ROGUE_AMPLITUDE and trough > -0.85 * config.ROGUE_AMPLITUDE, "trough " .. trough)
end)

test("a rogue wave lives inside its slot and builds up and dies away", function()
	local t0, x0, z0 = lonely(500, -800, 3000)
	local early = math.abs(Rogue.offset(x0, z0, t0 - 16))
	check(early < 0.1 * config.ROGUE_AMPLITUDE, "16 s early it's already " .. early)
	check(
		math.floor(t0 / config.ROGUE_PERIOD) == math.floor((t0 - LIFE) / config.ROGUE_PERIOD)
			and math.floor(t0 / config.ROGUE_PERIOD) == math.floor((t0 + LIFE) / config.ROGUE_PERIOD),
		"its life crosses a slot's edge"
	)
end)

test("rogue waves are the same every time and differ between squares", function()
	local a = { Rogue.nextNear(100, 100, 2000, 400, 4) }
	local b = { Rogue.nextNear(100, 100, 2000, 400, 4) }
	check(a[1] == b[1] and a[2] == b[2] and a[3] == b[3], "two lookups disagree")
	local c = { Rogue.nextNear(100 + 3 * config.ROGUE_CELL, 100, 2000, 400, 4) }
	check(a[1] ~= c[1] or a[2] ~= c[2] - 3 * config.ROGUE_CELL, "two squares share a wave")
	check(Rogue.offset(120.5, 77.25, 2345.5) == Rogue.offset(120.5, 77.25, 2345.5), "a height changed between calls")
end)

test("a rogue wave's slope matches its height's differences", function()
	local t0, x0, z0 = lonely(-3000, 2000, 7000)
	local worst = 0
	for k = 0, 24 do
		local x = x0 + (k % 5 - 2) * 61.3
		local z = z0 + (k // 5 - 2) * 47.9
		local t = t0 + (k % 3 - 1) * 4.5
		local _, slopeX, slopeZ = Rogue.sample(x, z, t)
		local e = 0.01
		local fx = (Rogue.offset(x + e, z, t) - Rogue.offset(x - e, z, t)) / (2 * e)
		local fz = (Rogue.offset(x, z + e, t) - Rogue.offset(x, z - e, t)) / (2 * e)
		worst = math.max(worst, math.abs(fx - slopeX), math.abs(fz - slopeZ))
	end
	check(worst < 1e-5, "worst slope error " .. worst)
end)

test("the drawn surface's gathered waves give the same samples as point queries", function()
	local t0, x0, z0 = lonely(4000, 4000, 9000)
	local t = t0 + 2.25
	Rogue.near(x0, z0, t, 300)
	local worst = 0
	for k = 0, 15 do
		local x = x0 + (k % 4 - 1.5) * 90
		local z = z0 + (k // 4 - 1.5) * 90
		local a = { Rogue.sample(x, z, t) }
		local b = { Rogue.sampleNear(x, z, t) }
		for m = 1, 6 do
			worst = math.max(worst, math.abs(a[m] - b[m]))
		end
	end
	check(worst < 1e-12, "worst difference " .. worst)
end)

test("gameplay's surface rides a rogue wave's crest", function()
	local t0, x0, z0 = lonely(0, 3000, 11000)
	local lift = Swell.height(x0, z0, t0) - PlainSwell.height(x0, z0, t0)
	check(lift > 0.85 * config.ROGUE_AMPLITUDE and lift < 1.15 * config.ROGUE_AMPLITUDE, "lift " .. lift)
	-- Far from every wave, nothing changes.
	local far = 0
	for k = 1, 8 do
		local x, z, t = k * 333.3, -k * 271.7, t0 - 40 + k
		if Rogue.near(x, z, t, 40) == 0 then
			far = math.max(far, math.abs(Swell.height(x, z, t) - PlainSwell.height(x, z, t)))
		end
	end
	check(far == 0, "height changed away from any wave by " .. far)
end)

-- Flowing water, with the bake-off's flow constants read from its config (which needs Roblox's Enum to load).
local FLOW_CONFIG = "prototypes/water-bakeoff/src/shared/Water/WaterConfig"

test("the depth sheets sit between the map's terraces, never level with one", function()
	-- The steps of the map's terraces by depth (wiki/systems/map.md, Terrain): a sheet level with a terrace z-fights.
	local function terraceStep(depth: number): number
		if depth <= 12 then
			return 2
		elseif depth <= 40 then
			return 4
		elseif depth <= 120 then
			return 8
		elseif depth <= 300 then
			return 16
		elseif depth <= 760 then
			return 32
		end
		return 64
	end
	local list = string.match(fs.readFile(FLOW_CONFIG .. ".luau"), "DEPTH_SHEET_DEPTHS = {([^}]*)}")
	local levels = 0
	for text in string.gmatch(list, "%d+") do
		local depth = tonumber(text)
		local step = terraceStep(depth)
		local off = depth % step
		check(
			math.min(off, step - off) >= 4,
			string.format("%d is %d from a terrace", depth, math.min(off, step - off))
		)
		levels += 1
	end
	check(levels == 2, "two levels of sheet, found " .. levels)
end)

-- The bake-off's underwater numbers, read from its config's text as above.
local function configNumber(name: string): number
	return tonumber(string.match(fs.readFile(FLOW_CONFIG .. ".luau"), name .. " = ([%d%.]+)"))
end

local function configRange(name: string): (number, number)
	local low, high = string.match(fs.readFile(FLOW_CONFIG .. ".luau"), name .. " = { ([%d%.]+), ([%d%.]+) }")
	return tonumber(low), tonumber(high)
end

test("the ambient bubbles stay in budget and under the surface", function()
	-- The old emitter's count: 10 a second for 4–6 s.
	local budget = 50
	-- Each band (BUBBLE_BANDS, since 2026-11-14): its biggest size, fastest rise and share of the lives.
	local text = fs.readFile(FLOW_CONFIG .. ".luau")
	local bands = {}
	for _, top, vary, fastest, life in
		string.gmatch(
			text,
			"size = { ([%d%.]+), [%d%.]+, ([%d%.]+) },%s*vary = ([%d%.]+),%s*rise = { [%d%.]+, ([%d%.]+) },%s*life = ([%d%.]+)"
		)
	do
		table.insert(bands, {
			half = tonumber(top) * (1 + tonumber(vary)) / 2,
			fastest = tonumber(fastest),
			life = tonumber(life),
		})
	end
	check(#bands >= 2, "found " .. #bands .. " bands of ambient bubbles")
	for _, state in { "REST", "SWIM" } do
		local low, high = configRange("BUBBLE_" .. state .. "_LIFE")
		local alive = configNumber("BUBBLE_" .. state .. "_RATE") * (low + high) * 0.5
		check(alive <= budget, string.format("%s: %.0f bubbles alive", state, alive))
		-- Each band's fastest bubble, in its longest life, and half its biggest width, against the box's ceiling.
		for index, band in bands do
			local reach = band.fastest * high * band.life + band.half
			check(
				reach < configNumber("BUBBLE_CEILING"),
				string.format("%s: band %d's bubbles could rise out of the water (%.1f studs)", state, index, reach)
			)
		end
	end
	check(configNumber("BUBBLE_REST_RATE") <= configNumber("BUBBLE_SWIM_RATE"), "a moving camera gets fewer bubbles")
	check(configNumber("BUBBLE_FILL") <= budget, "a refill is over the budget")
end)

test("whitecaps stay in their particle budget and where every phone draws them", function()
	-- The old whitecap's 5 patches, against what a whitecap has on average, spread evenly over the sea it can fall on.
	local near, far = configNumber("WHITECAP_NEAR"), configNumber("WHITECAP_RADIUS")
	local inner, outer = configRange("WHITECAP_PATCH_RANGE")
	local list = string.match(fs.readFile(FLOW_CONFIG .. ".luau"), "WHITECAP_PATCHES = {([^}]*)}")
	local patches = {}
	for text in string.gmatch(list, "%d+") do
		table.insert(patches, tonumber(text))
	end
	check(#patches == 3, "three patch counts, found " .. #patches)
	local area = far * far - near * near
	local mean = (
		patches[1] * (inner * inner - near * near)
		+ patches[2] * (outer * outer - inner * inner)
		+ patches[3] * (far * far - outer * outer)
	) / area
	check(mean <= 3, string.format("%.1f patches a whitecap", mean))
	-- Whitecap groups fall between surges but never stop altogether, and a surge is at most about 3 times the average.
	local floor = configNumber("WHITECAP_GROUP_FLOOR")
	check(floor > 0 and floor < 1, "group floor " .. floor)
	check(floor + (1 - floor) / 0.375 <= 3, "a surge is more than 3 times the average")
	-- Particles draw out to 200 studs at the lowest graphics levels (wiki/systems/rendering.md).
	check(far <= 200, "whitecaps reach " .. far .. " studs")
end)

test("the map's coast lines are whole and point out to sea", function()
	local text = fs.readFile("prototypes/map/src/shared/Map/MapData.luau")
	local lines = 0
	for kind, list in string.gmatch(text, 'kind = "(%a+)", closed = %a+, points = {([^}]*)}') do
		lines += 1
		check(kind == "shore" or kind == "reef", "a coast line of kind " .. kind)
		local numbers = {}
		for value in string.gmatch(list, "[-%d%.]+") do
			table.insert(numbers, tonumber(value))
		end
		check(#numbers % 6 == 0, kind .. " has " .. #numbers .. " numbers, not sixes")
		for at = 0, #numbers - 6, 6 do
			local length = math.sqrt(numbers[at + 3] ^ 2 + numbers[at + 4] ^ 2)
			check(math.abs(length - 1) < 0.02, "a way out to sea of length " .. length)
			check(numbers[at + 6] >= 0 and numbers[at + 6] <= 1, "facing " .. numbers[at + 6])
		end
	end
	check(lines > 0, "no coast lines in MapData")
end)

test("under water the patch still reaches over the camera and across the swell in view", function()
	local half = configNumber("PATCH_SIZE") * 0.5
	local step = configNumber("FLIPBOOK_STUDS")
	local lead = configNumber("PATCH_LEAD")
	local swell = configNumber("SWELL_ZERO_RADIUS")
	-- The camera, the lead back from the patch's centre and half a step off either way.
	local x0, z0 = -lead - step * 0.5, step * 0.5
	-- The lead's axis is at most about 50° from the look, and a wide phone sees about 56° either side of it.
	for degrees = 0, 106, 2 do
		local dx, dz = math.cos(math.rad(degrees)), math.sin(math.rad(degrees))
		local reach = math.huge
		if dx > 1e-6 then
			reach = math.min(reach, (half - x0) / dx)
		elseif dx < -1e-6 then
			reach = math.min(reach, (-half - x0) / dx)
		end
		if dz > 1e-6 then
			reach = math.min(reach, (half - z0) / dz)
		end
		check(reach >= swell, string.format("%d° from the lead the patch stops at %.0f studs", degrees, reach))
	end
	-- Further along the view than any ray with real strength, even looking 45° off the axis it leads along: past that
	-- a ray would be dimmed by the patch and step in brightness at its edge, so it must be faint there already.
	local start, stop = configNumber("RAY_FADE_START"), configNumber("RAY_FADE_END")
	local t = (stop - lead * math.cos(math.rad(45))) / (stop - start)
	local strength = t * t * (3 - 2 * t)
	check(strength < 0.1, string.format("a ray at %.0f%% strength could draw before the patch", strength * 100))
	-- A ray has to be gone before it wraps to the far side of its square.
	check(stop < configNumber("RAY_SPAN"), "rays wrap before they've faded")
end)

local flowConfig = {}
for name, value in string.gmatch(fs.readFile(FLOW_CONFIG .. ".luau"), "(FLOW_[%u_]+) = ([%d%.]+)") do
	flowConfig[name] = tonumber(value)
end
local Flow = Loader.requireWith("prototypes/water-bakeoff/src/client/Water/Flow", { [FLOW_CONFIG] = flowConfig }, {
	ReplicatedStorage = { Shared = "prototypes/water-bakeoff/src/shared" },
})

local function field(n, cell, ground)
	local f = Flow.new(n, cell, 0, 0)
	for j = 0, n - 1 do
		for k = 0, n - 1 do
			f.ground[j * n + k + 1] = ground(k, j)
		end
	end
	return f
end

local function run(f, seconds, each)
	local dt = 1 / 60
	for s = 1, math.floor(seconds / dt) do
		if each then
			each(s * dt)
		end
		Flow.step(f, dt)
	end
end

test("water poured into one side fills a basin over a sill to a level surface, the total kept", function()
	-- A 32 × 32 grid of 2-stud cells: a basin at −4 left of a sill at −1, and a shelf at −2 to its right.
	local f = field(32, 2, function(k)
		return if k < 12 then -4 elseif k < 14 then -1 else -2
	end)
	for j = 0, 31 do
		for k = 24, 31 do
			f.depth[j * 32 + k + 1] = 10
		end
	end
	local before = Flow.volume(f)
	run(f, 40)
	local after = Flow.volume(f)
	check(math.abs(after - before) / before < 1e-9, ("volume %.6f then %.6f"):format(before, after))
	local low, high = math.huge, -math.huge
	for i = 1, 32 * 32 do
		if f.depth[i] > 0.01 then
			local h = Flow.surface(f, i)
			low, high = math.min(low, h), math.max(high, h)
		end
	end
	check(f.depth[5 * 32 + 3] > 0.5, "the basin stayed dry")
	check(high - low < 0.05, ("the surface isn't level: %.3f to %.3f"):format(low, high))
end)

test("a crater dug into a pool fills back in", function()
	local f = field(40, 2, function()
		return -6
	end)
	Flow.fill(f, 0)
	local before = Flow.volume(f)
	Flow.dent(f, 40, 40, 6, 3)
	local middle = 20 * 40 + 20 + 1
	check(Flow.surface(f, middle) < -2.5, "the crater is only " .. -Flow.surface(f, middle) .. " deep")
	check(math.abs(Flow.volume(f) - before) / before < 1e-9, "the dent changed the total")
	run(f, 8)
	check(math.abs(Flow.surface(f, middle)) < 0.3, "after 8 s the middle is at " .. Flow.surface(f, middle))
	check(math.abs(Flow.volume(f) - before) / before < 1e-9, "the flow changed the total")
end)

test("the sea pours in over a shore, fills a hollow and drains back out", function()
	-- Ground rising from −6 at the sea's edge to +6, crossing sea level at x = 47, with a hollow at x 60–70 above sea
	-- level but below its near lip (1.4 studs), so a surge leaves water in it.
	local n, cell = 48, 2
	local f = field(n, cell, function(k)
		local x = k * cell
		local g = -6 + 12 * x / ((n - 1) * cell)
		if x >= 60 and x <= 70 then
			g -= 1.5
		end
		return g
	end)
	for j = 0, n - 1 do
		f.sea[j * n + 1] = true
		for k = 0, n - 1 do
			f.land[j * n + k + 1] = f.ground[j * n + k + 1] > 0
		end
	end
	local function level(sea)
		for j = 0, n - 1 do
			f.seaLevel[j * n + 1] = sea
		end
	end
	level(0)
	Flow.fill(f, 0)
	run(f, 2)
	local hollow = 10 * n + 31 + 1
	check(f.depth[hollow] == 0, "the hollow had water before the surge")
	-- A surge 2.5 studs high for 5 s, then the sea goes back down.
	level(2.5)
	run(f, 5)
	local flooded = f.depth[hollow]
	level(0)
	run(f, 10)
	check(flooded > 0.5, "the surge only put " .. flooded .. " in the hollow")
	check(f.depth[hollow] > 0.2, "the hollow drained to " .. f.depth[hollow])
	-- The slope the surge ran up, between the sea and the hollow, dries out again.
	local slope = 10 * n + 27 + 1
	check(f.depth[slope] < 0.05, "the slope still has " .. f.depth[slope])
end)

test("flowing water stays finite and never negative through a minute of splashes", function()
	local f = field(32, 2, function(k, j)
		return -4 + 3 * math.sin(k * 0.4) * math.cos(j * 0.3)
	end)
	Flow.fill(f, 0)
	local seed = 7
	run(f, 60, function(t)
		if math.floor(t * 60) % 30 == 0 then
			seed = (seed * 1103515245 + 12345) % 2147483648
			Flow.dent(f, (seed % 64), ((seed // 64) % 64), 4 + seed % 5, 2 + seed % 3)
		end
	end)
	local bad = 0
	for i = 1, 32 * 32 do
		local d = f.depth[i]
		if d ~= d or d < 0 or d > 100 then
			bad += 1
		end
	end
	check(bad == 0, bad .. " cells went bad")
end)

-- Costs, printed (Lune interprets Luau, as iPhones do; a phone is several times slower than this PC).
test("costs", function()
	local f = field(48, 2, function(k)
		return -6 + 0.2 * k
	end)
	Flow.fill(f, 0)
	Flow.dent(f, 48, 48, 8, 3)
	local steps = 200
	local t0 = os.clock()
	for _ = 1, steps do
		Flow.step(f, 1 / 60)
	end
	local perCell = (os.clock() - t0) / steps / (48 * 48) * 1e9
	local calls = 20000
	local t1 = os.clock()
	for i = 1, calls do
		PlainSwell.height(i * 0.37, i * 0.21, 1000 + i * 0.001)
	end
	local plain = (os.clock() - t1) / calls * 1e9
	local tw, xw, zw = lonely(0, 0, 1000)
	local before = os.clock()
	for i = 1, calls do
		Swell.height(xw + (i % 200) - 100, zw + (i % 170) - 85, tw + i * 0.0001)
	end
	local rogue = (os.clock() - before) / calls * 1e9
	Rogue.near(xw, zw, tw, 300)
	local t4 = os.clock()
	for i = 1, calls do
		Rogue.sampleNear(xw + (i % 200) - 100, zw + (i % 170) - 85, tw)
	end
	local near = (os.clock() - t4) / calls * 1e9
	print(
		("     flow step: %.0f ns a cell; Swell.height %.0f ns plain, %.0f ns in a rogue wave; a drawn point's rogue sample %.0f ns"):format(
			perCell,
			plain,
			rogue,
			near
		)
	)
	check(perCell > 0 and plain > 0 and rogue > 0, "timings")
end)

-- Still water near land (wiki/systems/water.md, Swell): the swell eases down towards a shore, from the map's coast lines.
local WAVE_CONFIG = "prototypes/water-bakeoff/src/shared/Water/WaterConfig"
local function freshSwell()
	return Loader.requireWith(WATER .. "Swell", { [WATER .. "WaterConfig"] = offConfig, [WATER .. "Rogue"] = OffRogue })
end
-- A 200-stud square island, its near shore along z = 0, and a reef well away from it. Six numbers a point, as in MapData.
local SHORE = {
	kind = "shore",
	closed = true,
	points = { -100, 0, 0, -1, 0.5, 0, 100, 0, 0, -1, 0.5, 0, 100, 200, 1, 0, 0.5, 0, -100, 200, -1, 0, 0.5, 0 },
}
local REEF = {
	kind = "reef",
	closed = true,
	points = { 700, 700, 0, -1, 0.5, 0, 800, 700, 0, -1, 0.5, 0, 800, 800, 1, 0, 0.5, 0, 700, 800, -1, 0, 0.5, 0 },
}
local MAP_HALF = 1024
local REACH = shipped.CALM_REACH
local FLOOR = shipped.CALM_FLOOR
local CELL = shipped.CALM_CELL

test("the swell eases down towards a shore", function()
	local swell = freshSwell()
	swell.setCoasts({ SHORE }, MAP_HALF)
	check(math.abs(swell.calm(0, -1) - FLOOR) < 0.03, "not nearly still at the shore: " .. swell.calm(0, -1))
	local before = swell.calm(0, -1)
	for out = 8, REACH, 8 do
		local calm = swell.calm(0, -out)
		check(calm >= before - 0.01, "got rougher nearer the shore at " .. out)
		before = calm
	end
	check(swell.calm(0, -REACH / 2) > FLOOR + 0.2 and swell.calm(0, -REACH / 2) < 0.8, "no gradual ease halfway out")
	local t = 1234.5
	for out = 10, REACH, 37 do
		local x, z = 13, -out
		local want = PlainSwell.offset(x, z, t) * swell.calm(x, z)
		check(math.abs(swell.offset(x, z, t) - want) < 1e-9, "the height isn't the swell scaled at " .. out)
	end
end)

test("out of a shore's reach, and on a map without shores, the sea is the plain swell", function()
	local swell = freshSwell()
	swell.setCoasts({ SHORE }, MAP_HALF)
	local far = -(REACH + 2 * CELL)
	check(swell.calm(0, far) == 1, "calmed out of reach")
	-- Off the map too.
	check(swell.calm(MAP_HALF + 500, 0) == 1, "calmed off the map")
	local t = 77.25
	check(swell.height(0, far, t) == PlainSwell.height(0, far, t), "the height changed out of reach")
	local bare = freshSwell()
	bare.setCoasts(nil, MAP_HALF)
	check(bare.calm(0, -1) == 1 and bare.height(0, -1, t) == PlainSwell.height(0, -1, t), "no coasts changed the sea")
end)

test("land has to stand above the sea: a reef doesn't still the swell", function()
	local swell = freshSwell()
	swell.setCoasts({ REEF }, MAP_HALF)
	check(swell.calm(750, 695) == 1, "a reef calmed the sea beside it")
	swell.setCoasts({ SHORE, REEF }, MAP_HALF)
	check(swell.calm(750, 695) == 1 and swell.calm(0, -1) < 0.2, "a reef changed what a shore does")
end)

test("a row of samples agrees with single samples where the swell is stilled", function()
	local swell = freshSwell()
	swell.setCoasts({ SHORE }, MAP_HALF)
	local n, step, z, t = 12, 32, -60, 500.5
	local heights, slopesX, slopesZ, shiftsX, shiftsZ = {}, {}, {}, {}, {}
	swell.sampleRow(-180, z, t, step, n, heights, slopesX, slopesZ, shiftsX, shiftsZ)
	for k = 1, n do
		local h, sx, sz, hx, hz = swell.sample(-180 + (k - 1) * step, z, t)
		check(
			math.abs(heights[k] - h) < 1e-5
				and math.abs(slopesX[k] - sx) < 1e-5
				and math.abs(slopesZ[k] - sz) < 1e-5
				and math.abs(shiftsX[k] - hx) < 1e-5
				and math.abs(shiftsZ[k] - hz) < 1e-5,
			"a row disagrees at point " .. k
		)
	end
end)

test("a rogue wave dies down near a shore as well", function()
	local stilled =
		Loader.requireWith(WATER .. "Swell", { [WATER .. "WaterConfig"] = config, [WATER .. "Rogue"] = Rogue })
	stilled.setCoasts({ SHORE }, MAP_HALF)
	local x, z = 0, -4
	local most, mostOpen = 0, 0
	for t = 0, 600, 0.5 do
		most = math.max(most, math.abs(stilled.height(x, z, t)))
		mostOpen = math.max(mostOpen, math.abs(Swell.height(x, z, t)))
	end
	check(most < mostOpen * 0.3, "still " .. most .. " tall against " .. mostOpen .. " in open water")
end)

test("the game's swell and the water prototype's are one module with one set of constants", function()
	for _, name in { "Swell", "Rogue" } do
		check(
			fs.readFile(WATER .. name .. ".luau")
				== fs.readFile("prototypes/water-bakeoff/src/shared/Water/" .. name .. ".luau"),
			"the two copies of " .. name .. " differ"
		)
	end
	local big = fs.readFile(WAVE_CONFIG .. ".luau")
	for _, name in { "CALM_REACH", "CALM_FLOOR", "CALM_CELL" } do
		local want = string.match(big, name .. " = ([%d%.]+)")
		check(tonumber(want) == shipped[name], name .. " differs between the two configs")
	end
end)

test("the sea paint tiles with the first wave, which runs along x, and its bands sit on that wave's crests", function()
	local big = fs.readFile(WAVE_CONFIG .. ".luau")
	local tile = tonumber(string.match(big, "PAINT_STUDS = (%d+)"))
	check(tile % shipped.WAVE_LENGTH[1] == 0, "the image's tile isn't a whole number of wave lengths")
	check(shipped.WAVE_DIR_X[1] == 1 and shipped.WAVE_DIR_Z[1] == 0, "the first wave no longer runs along +x")
	local painter = fs.readFile("prototypes/water-bakeoff/tools/make_sea_paint.py")
	check(tonumber(string.match(painter, "TILE = ([%d%.]+)")) == tile, "the image is painted for another tile")
	check(
		tonumber(string.match(painter, "WAVE_LENGTH = ([%d%.]+)")) == shipped.WAVE_LENGTH[1],
		"painted for another wave"
	)
	local oneWave = table.clone(offConfig)
	oneWave.WAVE_AMPLITUDE = { shipped.WAVE_AMPLITUDE[1] }
	local swell =
		Loader.requireWith(WATER .. "Swell", { [WATER .. "WaterConfig"] = oneWave, [WATER .. "Rogue"] = OffRogue })
	for t = 0, 50, 7.3 do
		local top = swell.offset(swell.firstCrestX(t), 40, t)
		check(math.abs(top - shipped.WAVE_AMPLITUDE[1]) < 1e-6, "not a crest at t = " .. t)
	end
end)

test("timing: what stilling the swell adds to a height", function()
	local swell = freshSwell()
	swell.setCoasts({ SHORE }, MAP_HALF)
	local calls = 200000
	local t0 = os.clock()
	for i = 1, calls do
		PlainSwell.height(i * 0.0037 - 300, -50, 100 + i * 0.001)
	end
	local plain = (os.clock() - t0) / calls * 1e9
	local t1 = os.clock()
	for i = 1, calls do
		swell.height(i * 0.0037 - 300, -50, 100 + i * 0.001)
	end
	local stilled = (os.clock() - t1) / calls * 1e9
	print(("     Swell.height %.0f ns plain, %.0f ns near a shore (three grid reads)"):format(plain, stilled))
	check(plain > 0 and stilled > 0, "timings")
end)
