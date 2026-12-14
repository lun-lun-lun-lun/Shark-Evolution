--!nocheck
-- Specs for the school grid (wiki/systems/fish-simulation.md, Drawing): a query finds every school that could be
-- near, each once, without looking at the far ones; and a school drawn from far off (a "wide" one, filed by where it
-- could be wanted from) is found from everywhere it's wanted, scattered or shoved as far as either goes.

local roblox = require("@lune/roblox")
local Harness = require("./Harness")
local Loader = require("./Loader")

local Vector3 = roblox.Vector3
local test, check = Harness.test, Harness.check

local CalmSchool = Loader.require("src/shared/Fish/CalmSchool.luau")
local FishConfig = Loader.require("src/shared/Fish/FishConfig.luau")
local SchoolGrid = Loader.require("src/shared/Fish/SchoolGrid.luau")
local BreakConfig = Loader.require("src/shared/Break/BreakConfig.luau")

local C = FishConfig

-- 600 schools of every species over a 6,000-stud bay, from a fixed sequence (not Random: Lune's and Roblox's differ).
local function bay()
	local schools = {}
	local seed = 12345
	local function rand()
		seed = (seed * 1103515245 + 12345) % 2147483648
		return seed / 2147483648
	end
	for k = 1, 600 do
		local name = FishConfig.ORDER[(k - 1) % #FishConfig.ORDER + 1]
		local species = FishConfig.SPECIES[name]
		local count = math.min(species.count[2], FishConfig.MAX_COUNT)
		local radius = species.path[1] + (species.path[2] - species.path[1]) * rand()
		table.insert(
			schools,
			CalmSchool.new({
				id = k,
				species = name,
				count = count,
				seed = k * 7919,
				spawnTime = 0,
				center = Vector3.new(rand() * 6000 - 3000, -rand() * 300, rand() * 6000 - 3000),
				radiusX = radius,
				radiusZ = radius * 0.8,
				rise = 0.12 * radius,
				yaw = rand() * 6.28,
				speed = 4,
				alive = CalmSchool.fullMask(count),
			})
		)
	end
	return schools
end

local function gridOf(schools)
	local grid = SchoolGrid.new(FishConfig.VIEW_CELL)
	for k, school in schools do
		SchoolGrid.add(grid, k, school)
	end
	return grid
end

local function drawRadiusOf(school)
	return school.species.drawRadius or C.DRAW_RADIUS
end

-- How a school is filed: "near" by where its fish can be, "wide" by where it could be wanted from, "always" in the
-- list every query reads.
local function kind(school)
	local drawRadius = drawRadiusOf(school)
	return if drawRadius > C.WIDE_RADIUS then "always" elseif drawRadius > C.DRAW_RADIUS then "wide" else "near"
end

local function sideways(school, x, z)
	local c = school.record.center
	return math.sqrt((c.X - x) ^ 2 + (c.Z - z) ^ 2)
end

test("a query finds every school that could be near a point, each once", function()
	local schools = bay()
	local grid = gridOf(schools)
	local seen, out = {}, {}
	local mark = 0
	local kinds = { near = 0, wide = 0, always = 0 }
	for _, school in schools do
		kinds[kind(school)] += 1
	end
	check(#grid.wide == kinds.always, "the list every query reads holds " .. #grid.wide .. " of " .. kinds.always)
	local wideFound = 0
	for q = 1, 40 do
		local x, z = (q * 977) % 6000 - 3000, (q * 613) % 6000 - 3000
		local radius = if q % 2 == 0 then 280 else 60
		mark += 1
		local n = SchoolGrid.query(grid, x, z, radius, seen, mark, out, 0)
		local found = {}
		local near = 0
		for i = 1, n do
			check(not found[out[i]], "school " .. out[i] .. " returned twice")
			found[out[i]] = true
			local filed = kind(schools[out[i]])
			near += if filed == "near" then 1 else 0
			wideFound += if filed == "wide" then 1 else 0
		end
		for k, school in schools do
			if sideways(school, x, z) - SchoolGrid.bound(school) < radius then
				check(found[k], "school " .. k .. " is within reach of query " .. q .. " but wasn't found")
			end
			if kind(school) == "always" then
				check(found[k], "school " .. k .. ", drawn from past WIDE_RADIUS, must come with every query")
			end
		end
		-- It rules most of the bay out.
		check(near < kinds.near / 4, "query " .. q .. " returned " .. near .. " of " .. kinds.near .. " near schools")
	end
	-- And most of the wide schools: this bay has every species in turn, so a quarter of it is big NPC sharks on wide
	-- paths; the real one's are mostly seagulls and boats, which a square holds far fewer of.
	check(
		wideFound / 40 < 0.7 * kinds.wide,
		("a query returned %.0f of %d wide schools on average"):format(wideFound / 40, kinds.wide)
	)
end)

test("a scatter and a shove carry a fish no further than wide schools are filed for", function()
	-- The furthest a scatter darts a fish, and the furthest a shove has one: from PUSH_FAR off its place (shoved again
	-- on its way out, at destruction's fastest) and that shove's own carry (CalmSchool.push's reach).
	local scatter = C.SCATTER_DISTANCE[2] * (1 + C.SCATTER_JITTER)
	local carry = BreakConfig.PUSH_MAX / (C.PUSH_RETURN * math.exp(1))
	local shove = C.PUSH_FAR + 2 * carry
	check(
		scatter + shove <= C.WIDE_PAD,
		("a scatter's %.0f studs and a shove's %.0f come to more than WIDE_PAD %d"):format(scatter, shove, C.WIDE_PAD)
	)
	-- And as CalmSchool has it for a school scattered and shoved that hard.
	local school = bay()[1]
	local t = 100
	CalmSchool.scatter(school, t, school.record.center + Vector3.new(5, 0, 0), 99, C.SCATTER_DISTANCE[2])
	CalmSchool.push(school, 1, t, Vector3.new(C.PUSH_FAR + carry, 0, 0), Vector3.new(BreakConfig.PUSH_MAX, 0, 0))
	local reach = CalmSchool.scatterReach(school, t + 0.5)
	check(reach > 150 and reach <= C.WIDE_PAD, ("scattered and shoved, it reaches %.0f studs further"):format(reach))
end)

test("a wide school is found from wherever it's drawn or its fish could be reached, scattered and shoved", function()
	local schools = bay()
	local grid = gridOf(schools)
	-- Every wide school scattered and shoved as far as either goes, as the gather sees it (CalmSchool.scatterReach).
	local t = 50
	local carry = BreakConfig.PUSH_MAX / (C.PUSH_RETURN * math.exp(1))
	local reachOf = {}
	local wide = {}
	for k, school in schools do
		if kind(school) == "wide" then
			CalmSchool.scatter(school, t, school.record.center + Vector3.new(3, 0, 1), k, C.SCATTER_DISTANCE[2])
			CalmSchool.push(
				school,
				1,
				t,
				Vector3.new(C.PUSH_FAR + carry, 0, 0),
				Vector3.new(0, 0, BreakConfig.PUSH_MAX)
			)
			table.insert(wide, k)
		end
		reachOf[k] = CalmSchool.scatterReach(school, t + 0.3)
	end
	check(#wide > 50, "the bay has " .. #wide .. " wide schools")
	local seen, out = {}, {}
	local mark = 0
	local function found(x, z, radius)
		mark += 1
		local n = SchoolGrid.query(grid, x, z, radius, seen, mark, out, 0)
		local set = {}
		for i = 1, n do
			set[out[i]] = true
		end
		return set
	end
	-- The camera's query, the mouth's for a megalodon and for a shark far bigger than any there is, the server's look
	-- for schools to scatter, and what loads ahead: from points all over the bay, every wide school the client's
	-- gather would keep (SchoolView: by its draw radius from the camera, by reach from the mouth) or the server would
	-- scatter (EatService: by its anchor less its spread, wander and body) has to be among what the query gives.
	local megalodon = 80.3
	local radii = {
		C.DRAW_RADIUS + C.DRAW_HYSTERESIS, -- the camera's
		0.6 * megalodon + 60, -- the mouth's: the bite's reach and EatConfig.MOUTH_GATHER
		0.6 * 600 + 60, -- a shark 600 studs long
		C.SCATTER_SENSE * megalodon + C.SCATTER_SENSE_MIN, -- the server's
		C.PRELOAD_RADIUS,
	}
	local missed = 0
	local asked = 0
	for q = 1, 400 do
		local x, z = (q * 977.3) % 6600 - 3300, (q * 613.7) % 6600 - 3300
		for _, radius in radii do
			local set = found(x, z, radius)
			for _, k in wide do
				local school = schools[k]
				local record = school.record
				local d = sideways(school, x, z)
				local extra = reachOf[k]
				local drawn = d - math.max(record.radiusX, record.radiusZ) - school.spread - extra
					< drawRadiusOf(school) + C.DRAW_HYSTERESIS
				local reached = d - SchoolGrid.bound(school) - school.bodyRadius - extra < radius
				if drawn or reached then
					asked += 1
					if not set[k] then
						missed += 1
						if missed <= 3 then
							check(
								false,
								("wide school %d (%s) is %.0f studs from (%.0f, %.0f): %s, but a query of %.0f didn't give it"):format(
									k,
									record.species,
									d,
									x,
									z,
									if drawn then "drawn from there" else "in reach",
									radius
								)
							)
						end
					end
				end
			end
		end
	end
	check(missed == 0, missed .. " of " .. asked .. " wanted wide schools were missed")
	check(asked > 1000, "only " .. asked .. " wide schools were wanted in all: the case tests little")

	-- Right at the edge: a megalodon's mouth just inside its reach of a scattered, shoved fishing boat's furthest fish,
	-- from every side.
	for _, k in wide do
		local school = schools[k]
		if school.record.species ~= "fishing-boat" then
			continue
		end
		local c = school.record.center
		local reach = 0.6 * megalodon + 60
		local edge = reach + SchoolGrid.bound(school) + school.bodyRadius + reachOf[k] - 0.5
		for step = 0, 15 do
			local a = step * math.pi / 8
			local x, z = c.X + edge * math.cos(a), c.Z + edge * math.sin(a)
			check(
				found(x, z, reach)[k] == true,
				("fishing boat %d, %.0f studs from a mouth at the edge of its reach, wasn't found"):format(k, edge)
			)
		end
		-- and the camera, just inside where it's drawn from
		local far = drawRadiusOf(school)
			+ C.DRAW_HYSTERESIS
			+ math.max(school.record.radiusX, school.record.radiusZ)
			+ school.spread
			+ reachOf[k]
			- 0.5
		for step = 0, 15 do
			local a = step * math.pi / 8
			check(
				found(c.X + far * math.cos(a), c.Z + far * math.sin(a), C.DRAW_RADIUS + C.DRAW_HYSTERESIS)[k] == true,
				("fishing boat %d, %.0f studs from the camera, at the edge of where it's drawn, wasn't found"):format(
					k,
					far
				)
			)
		end
	end
end)

test(
	"what's about to be drawn is loaded ahead: a lead past each school's own draw reach, at every quality level",
	function()
		-- Each level's `fishRadius`, `fishFar` and `preload` (src/client/Quality.luau, read as text: the module itself
		-- needs the engine), from the bottom level up. FishLooks loads a species ahead once a school of it is within the
		-- level's lead of where the level draws it from (SchoolView.around, FishConfig.drawReach). As first written the
		-- level's number was a radius from the camera: under a ship's 2,500 studs, and no more than an ordinary school's
		-- own draw radius on a phone whose memory can't be read, so those were drawn before they were loaded.
		local fs = require("@lune/fs")
		local text = fs.readFile("src/client/Quality.luau")
		local function numbers(name)
			local list = {}
			for value in string.gmatch(text, "%s+" .. name .. " = ([%w%.]+),") do
				table.insert(list, if value == "math.huge" then math.huge else tonumber(value))
			end
			return list
		end
		local scales, fars, leads = numbers("fishRadius"), numbers("fishFar"), numbers("preload")
		check(
			#scales == 4 and #fars == 4 and #leads == 4,
			"didn't find four quality levels' fishRadius, fishFar and preload"
		)
		for level = 1, 4 do
			local lead = C.preloadLead(leads[level])
			-- a lead worth having: a second of a boosting shark's swim at the least, and no more than the grid hands over
			check(lead >= 58, ("level %d loads ahead only %.0f studs short of drawing"):format(level - 1, lead))
			-- (a wide school is filed out to WIDE_PAD past where it's drawn from at full radius, and the look's query
			-- reads further by what it asks past the camera's own DRAW_RADIUS + DRAW_HYSTERESIS)
			local past = math.max(C.DRAW_RADIUS * scales[level] + lead - (C.DRAW_RADIUS + C.DRAW_HYSTERESIS), 0)
			check(
				lead <= past + C.WIDE_PAD + C.DRAW_HYSTERESIS + C.DRAW_RADIUS * (1 - scales[level]),
				("level %d's lead of %.0f is more than a wide school is filed for"):format(level - 1, lead)
			)
			check(level == 1 or lead >= C.preloadLead(leads[level - 1]), "a stronger device loads ahead from nearer")
		end
		-- an ordinary species at the top level: from PRELOAD_RADIUS
		check(
			C.DRAW_RADIUS * scales[4] + C.preloadLead(leads[4]) == C.PRELOAD_RADIUS,
			"the top level's lead isn't PRELOAD_RADIUS"
		)

		-- The grid hands the look every school that's within the lead of being drawn, wide ones too, from all over the
		-- bay; with the bottom level's lead at every level's draw radius as well (memory tight or unreadable).
		local schools = bay()
		local grid = gridOf(schools)
		local seen, out = {}, {}
		local mark = 0
		local missed, asked, wideAsked = 0, 0, 0
		for level = 1, 4 do
			for _, lead in { C.preloadLead(leads[level]), C.preloadLead(leads[1]) } do
				local scale = scales[level]
				for q = 1, 200 do
					local x, z = (q * 977.3) % 6600 - 3300, (q * 613.7) % 6600 - 3300
					mark += 1
					local n = SchoolGrid.query(grid, x, z, C.DRAW_RADIUS * scale + lead, seen, mark, out, 0)
					local set = {}
					for i = 1, n do
						set[out[i]] = true
					end
					for k, school in schools do
						local record = school.record
						local gap = sideways(school, x, z) - math.max(record.radiusX, record.radiusZ) - school.spread
						if gap < drawRadiusOf(school) * scale + lead then
							asked += 1
							wideAsked += if kind(school) == "near" then 0 else 1
							if not set[k] then
								missed += 1
								if missed <= 3 then
									check(
										false,
										("level %d: school %d (%s), %.0f studs short of nothing, wasn't handed to the look"):format(
											level - 1,
											k,
											record.species,
											gap
										)
									)
								end
							end
						end
					end
				end
			end
		end
		check(missed == 0, missed .. " of " .. asked .. " schools about to be drawn were missed")
		check(wideAsked > 1000, "only " .. wideAsked .. " wide schools were wanted in all: the case tests little")

		-- What's drawn from further than the camera's own reach is loaded before it's drawn, at every level that draws it.
		for level = 1, 4 do
			local scale, far = scales[level], fars[level]
			for _, lead in { C.preloadLead(leads[level]), C.preloadLead(leads[1]) } do
				for _, drawRadius in { C.DRAW_RADIUS, 500, 900, 2500, 4000 } do
					local body = 40
					local reach = C.drawReach(drawRadius, scale, far, body)
					-- (FishLooks.preload's test: within the lead of the reach it's drawn from)
					check(
						reach + lead > reach and reach <= drawRadius * scale,
						("level %d: a species drawn from %d studs has no lead"):format(level - 1, drawRadius)
					)
					-- past the level's fishFar it's neither drawn nor loaded
					if drawRadius * scale > far then
						check(
							reach == math.min(drawRadius * scale, far + body),
							"what's past fishFar is drawn to that past its body, no further"
						)
					end
				end
			end
		end
	end
)
