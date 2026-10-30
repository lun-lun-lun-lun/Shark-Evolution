--!strict
-- The bake-off timeline: an intro, then for each variant a title gap followed by every route leg.
-- Server and client both read it against server time, so they agree on what is playing.

local BakeoffConfig = require(script.Parent.BakeoffConfig)

export type Segment = {
	kind: string, -- "intro", "gap", "leg" or "done"
	variant: string,
	leg: string,
	label: string,
	start: number,
	duration: number,
}

local segments: { Segment } = {}
local total = 0

local function push(kind: string, variant: string, leg: string, label: string, duration: number)
	table.insert(segments, {
		kind = kind,
		variant = variant,
		leg = leg,
		label = label,
		start = total,
		duration = duration,
	})
	total += duration
end

push("intro", "", "intro", "Water bake-off", BakeoffConfig.INTRO_SECONDS)
local only = BakeoffConfig.ONLY
local variants: { string } = if only then { only } else BakeoffConfig.VARIANTS
for _, variant in variants do
	local gap = if variant == "T" then BakeoffConfig.TERRAIN_GAP_SECONDS else BakeoffConfig.GAP_SECONDS
	push("gap", variant, "gap", BakeoffConfig.VARIANT_LABELS[variant] or variant, gap)
	for _, leg in BakeoffConfig.LEGS do
		push("leg", variant, leg.name, leg.label, leg.seconds)
	end
end

local done: Segment = {
	kind = "done",
	variant = "",
	leg = "done",
	label = "Done",
	start = total,
	duration = math.huge,
}

local Schedule = {}

-- The segment `elapsed` seconds after the start, and how many seconds into it.
function Schedule.locate(elapsed: number): (Segment, number)
	if elapsed < 0 then
		return segments[1], 0
	end
	for _, segment in segments do
		if elapsed < segment.start + segment.duration then
			return segment, elapsed - segment.start
		end
	end
	return done, elapsed - total
end

function Schedule.total(): number
	return total
end

return Schedule
