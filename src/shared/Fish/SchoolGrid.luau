--!strict
--!native
-- Spec: wiki/systems/fish-simulation.md (Drawing)
-- Which calm schools could be near a point, without looking at every school. A school's path never moves, so the
-- squares of a 2D grid it can reach are worked out once, when its record arrives, and a query reads only the squares
-- round the point.
--
-- The species drawn from further than FishConfig.DRAW_RADIUS (seagulls, boats, big NPC sharks, ships, aircraft,
-- giants: "wide" schools, about 200 of the bay's 790) are wanted from much further off than their fish can be, so
-- they're filed apart, by where they could be wanted from, in a second grid of much bigger squares (WIDE_CELL): each
-- in every square within its draw radius of anywhere its fish can be. A query reads the one coarse square its point is
-- in. Only those drawn from past WIDE_RADIUS (helicopters, ships, giants: a few dozen), whose squares would be most
-- of the sea, go in a short list every query reads. Until 2026-11-21 every wide school was in that list, and every
-- frame's gather walked all 200.

local CalmSchool = require(script.Parent.CalmSchool)
local FishConfig = require(script.Parent.FishConfig)

local SchoolGrid = {}

export type Grid = {
	cell: number, -- studs a square
	cells: { [number]: { number } }, -- square key -> school numbers (indices into the list the grid was built from)
	wideCell: number, -- studs a square of the coarse grid
	wideCells: { [number]: { number } }, -- coarse square key -> the wide schools that could be wanted from it
	wide: { number }, -- schools every query returns: those drawn from past WIDE_RADIUS
	bound: { number }, -- how far each school's fish can be from its path's centre, studs
	drawRadius: { number }, -- each school's species' draw radius
	count: number,
}

local KEY = 65536 -- squares per row in a key; the map spans far fewer

local function key(cx: number, cz: number): number
	return cx * KEY + cz
end

-- How far any fish of `school` can stray from its path's centre, sideways: the path, its rise and dip, the
-- formation and the wander.
function SchoolGrid.bound(school: CalmSchool.School): number
	local record = school.record
	return math.max(record.radiusX, record.radiusZ) + record.rise + school.spread + school.wander
end

-- How far from a wide school's centre, sideways, a point can be and still want it: near enough to draw it (its draw
-- radius and the hysteresis past where its fish can be), which is further than any fish of it, body and all, can be
-- from a point a query of up to DRAW_RADIUS + DRAW_HYSTERESIS asks round. WIDE_PAD is for a scatter or a shove, which
-- carry a fish that much further at the most (a spec holds it to the scatter's and the shove's own constants).
function SchoolGrid.wideReach(school: CalmSchool.School): number
	local drawRadius = school.species.drawRadius or FishConfig.DRAW_RADIUS
	return drawRadius + FishConfig.DRAW_HYSTERESIS + SchoolGrid.bound(school) + school.bodyRadius + FishConfig.WIDE_PAD
end

function SchoolGrid.new(cell: number, wideCell: number?): Grid
	return {
		cell = cell,
		cells = {},
		wideCell = wideCell or FishConfig.WIDE_CELL,
		wideCells = {},
		wide = {},
		bound = {},
		drawRadius = {},
		count = 0,
	}
end

-- Lists school k in every square of `cells`, `cell` studs a side, within `reach` studs of (x, z).
local function file(cells: { [number]: { number } }, cell: number, x: number, z: number, reach: number, k: number)
	for cx = (x - reach) // cell, (x + reach) // cell do
		for cz = (z - reach) // cell, (z + reach) // cell do
			local k2 = key(cx, cz)
			local list = cells[k2]
			if list then
				table.insert(list, k)
			else
				cells[k2] = { k }
			end
		end
	end
end

-- Files school number k (its index in the caller's list).
function SchoolGrid.add(grid: Grid, k: number, school: CalmSchool.School)
	local bound = SchoolGrid.bound(school)
	local drawRadius = school.species.drawRadius or FishConfig.DRAW_RADIUS
	grid.bound[k] = bound
	grid.drawRadius[k] = drawRadius
	grid.count = math.max(grid.count, k)
	local center = school.record.center
	if drawRadius > FishConfig.WIDE_RADIUS then
		table.insert(grid.wide, k)
	elseif drawRadius > FishConfig.DRAW_RADIUS then
		file(grid.wideCells, grid.wideCell, center.X, center.Z, SchoolGrid.wideReach(school), k)
	else
		file(grid.cells, grid.cell, center.X, center.Z, bound, k)
	end
end

-- Appends to `out` (from out[n + 1]) every school that could have a fish within `radius` of (x, z) sideways, and
-- every wide school that could be drawn from there or have a fish within `radius` of it even scattered or shoved,
-- each once: `seen[k] == mark` means school k is already out. Returns the new count. Callers still check each
-- school's real distance; this only rules out the far ones.
function SchoolGrid.query(
	grid: Grid,
	x: number,
	z: number,
	radius: number,
	seen: { number },
	mark: number,
	out: { number },
	n: number
): number
	local cell = grid.cell
	local cells = grid.cells
	for cx = (x - radius) // cell, (x + radius) // cell do
		for cz = (z - radius) // cell, (z + radius) // cell do
			local list = cells[key(cx, cz)]
			if list then
				for _, k in list do
					if seen[k] ~= mark then
						seen[k] = mark
						n += 1
						out[n] = k
					end
				end
			end
		end
	end
	-- Wide schools: a school is filed wherever it could be wanted from by a query of up to DRAW_RADIUS +
	-- DRAW_HYSTERESIS (wideReach), so such a query reads the one coarse square its point is in, and a wider one the
	-- squares within what it asks past that.
	local wideCell = grid.wideCell
	local wideCells = grid.wideCells
	local past = math.max(radius - (FishConfig.DRAW_RADIUS + FishConfig.DRAW_HYSTERESIS), 0)
	for cx = (x - past) // wideCell, (x + past) // wideCell do
		for cz = (z - past) // wideCell, (z + past) // wideCell do
			local list = wideCells[key(cx, cz)]
			if list then
				for _, k in list do
					if seen[k] ~= mark then
						seen[k] = mark
						n += 1
						out[n] = k
					end
				end
			end
		end
	end
	for _, k in grid.wide do
		if seen[k] ~= mark then
			seen[k] = mark
			n += 1
			out[n] = k
		end
	end
	return n
end

return SchoolGrid
