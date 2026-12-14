--!strict
-- Spec: wiki/systems/rendering.md (Quality levels, Memory)
-- Keeps a device's memory under its budget by holding down what holds memory. Pure: it's given the client's memory
-- every so often and answers with the highest level allowed, so the Lune specs run it against made-up devices and the
-- client's Quality module runs it against the real one.
--
-- Roblox tells a script how much memory the client uses (Stats:GetTotalMemoryUsageMb) but not how much the device has,
-- and gives no warning before the system closes an app that uses too much, which is most crashes on phones (Roblox
-- staff, 2025-11-10). So each kind of device has a budget, a soft line and a hard one (LINES, below). Over the soft line
-- for SOFT_AFTER seconds, the level is held one under where it is, and one lower again every CUT_EVERY seconds it stays
-- over; over the hard line, at the bottom at once. Back under the soft line by EASE MB for HOLD seconds, one more level
-- is allowed again, and so on to the top. A level let back up that has to be held down again within RECUT seconds was
-- let up too soon: the wait doubles each time, up to HOLD_MAX, so what a level turns on (shadows, say) doesn't come and
-- go by the minute.
--
-- The level it answers with holds down only what holds memory (Quality: avatars, art loaded ahead, the sea's pools).
-- What only costs time goes by the frame rate whatever memory does: until 2026-11-23 it held the whole level down, and
-- a phone over its line stopped animating its HUD, which frees nothing.
--
-- Which lines a phone or tablet gets goes by how new it is, since the same reading is nothing on one phone and the edge
-- on another. Until 2026-11-23 every phone had 1,000 and 1,250 MB. The one phone measured (an iPhone 17 Pro Max, 12
-- GB) reads 768 MB with the game at rest (the memory test, 2026-11-23; 920 to 1,017 MB in the entity bench with
-- thousands of fish drawn, 2026-11-03). In play it went over that soft line, was held at the bottom level, and with
-- what play had loaded never came back under 850 MB, the way back up. A script can't read a device's memory or its
-- model. It can time a loop (Quality does), and a chip's speed says how old the device is, which says how much memory
-- it was sold with:
-- Apple has sold no phone or tablet with an A14 or later and under 4 GB, nor one with an A17 Pro or later and under
-- 8 GB, and fast Android chips come with more. Where the loop isn't timed, or runs slow because the phone is hot or
-- saving power, the device counts as older: the mistake is towards the strict lines.
--
-- While memory is tight the fish pools free idle art sooner (FishConfig.POOL_IDLE_TIGHT) and less is loaded ahead, so
-- it comes back down, as fast as the engine lets go of what nothing uses any more.

local MemoryWatch = {}
MemoryWatch.__index = MemoryWatch

local SMOOTH = 6 -- seconds the readings are smoothed over
local SOFT_AFTER = 4 -- seconds over the soft line before the level is held down
local CUT_EVERY = 20 -- seconds between further cuts while it stays over: time for what's freed to show
local HOLD = 60 -- seconds back under the soft line, by EASE, before one more level is allowed
local HOLD_MAX = 480 -- the most HOLD doubles to
local RECUT = 180 -- seconds: a level let up and held down again within this was let up too soon
local EASE = 100 -- MB

-- The soft and hard lines in MB of the client's own reading, by kind of device (MemoryWatch.kind). What they rest on
-- is in research_notes/Roblox adaptive graphics and device signals/notes.md (section 3):
--   older: developers report crashes from readings of 1.4 to 1.5 GB on iPhones and iPads of 2 to 4 GB with chips up
--     to the A13 (a fifth and a ninth generation iPad, an iPhone 11), and Roblox's own figure is 1.3 GB ("going over
--     1.3 GB on Android substantially increases crash rate", staff, 2025-10-02).
--   recent: at least 4 GB. The system's limit reported for an iPhone 12 is about 2.1 GB, but whether Roblox's reading
--     counts all that the system counts isn't known (that iPhone 11 has 4 GB too), so its lines sit only a little over
--     an older phone's.
--   newest: at least 8 GB. Well over what such a phone reads (the one measured, with 12 GB, reads 768 MB with the
--     game at rest and went over 1,000 in play), and under the 3 GB limit reported for one 8 GB iPad.
--   TVs and computers have more; their lines are guesses, set where only a starved device reaches them.
MemoryWatch.LINES = {
	older = { 1150, 1300 },
	recent = { 1350, 1600 },
	newest = { 1700, 2100 },
	tv = { 2000, 2600 },
	computer = { 3500, 4500 },
} :: { [string]: { number } }

-- Nanoseconds a step of Quality's loop takes, at most, for a phone or tablet to count as recent, and as newest. An
-- iPhone 17 Pro Max steps it in 14.3 at its fastest (measured 2026-11-03, the same loop in the entity bench, its second
-- two million steps). The rest are that time scaled by the chips' published single-core scores, not measured: an A17
-- Pro about 19, an A16 21, an A15 24, an A14 27, an A13 32, an A12 42, an A9 86. These are chips at their fastest, and
-- the thresholds sit where a chip sold with too little memory can't cross them even then. A phone can be read slower
-- than that: with Low Power Mode on, the same iPhone's short runs in the game came to 21.3 ns at best in six minutes,
-- and 27.7 in 30 ms on end (2026-11-23), so it was taken for recent, not newest. A phone is read as too old, never as
-- too new.
MemoryWatch.RECENT_NS = 28
MemoryWatch.NEWEST_NS = 20

export type Watch = typeof(setmetatable(
	{} :: {
		soft: number,
		hard: number,
		top: number,
		mb: number, -- smoothed, 0 before the first reading
		ceiling: number, -- the highest level allowed
		clock: number,
		over: number, -- seconds over the soft line in a row
		cutAt: number, -- when the level was last held down
		underFor: number, -- seconds well under the soft line in a row
		hold: number, -- seconds under before a level is let up: HOLD, doubled while levels let up don't last
		raisedAt: number, -- when a level was last let up
	},
	MemoryWatch
))

-- The kind of device, for its lines: a phone or tablet (`small`: QualityStart.small) by how long a step of Quality's
-- loop takes there in nanoseconds (0 or less: not timed), a TV by its screen (GuiService.ViewportDisplaySize "Large"),
-- anything else a computer.
function MemoryWatch.kind(small: boolean, displaySize: string?, stepNs: number): string
	if small then
		if stepNs > 0 and stepNs <= MemoryWatch.NEWEST_NS then
			return "newest"
		elseif stepNs > 0 and stepNs <= MemoryWatch.RECENT_NS then
			return "recent"
		end
		return "older"
	end
	return if displaySize == "Large" then "tv" else "computer"
end

function MemoryWatch.new(soft: number, hard: number, top: number): Watch
	local self = setmetatable({}, MemoryWatch) :: any
	self.soft, self.hard, self.top = soft, hard, top
	self.mb = 0
	self.ceiling = top
	self.clock = 0
	self.over = 0
	self.cutAt = -math.huge
	self.underFor = 0
	self.hold = HOLD
	self.raisedAt = -math.huge
	return self
end

-- Other lines for the same device (it turned out to be of another kind: a loop timed faster than any before). What the
-- old lines held down is given back at once, and the new ones judge from here.
function MemoryWatch.setLines(self: Watch, soft: number, hard: number)
	if soft == self.soft and hard == self.hard then
		return
	end
	self.soft, self.hard = soft, hard
	self.ceiling = self.top
	self.over = 0
	self.underFor = 0
	self.cutAt = -math.huge
	self.hold = HOLD
	self.raisedAt = -math.huge
end

-- Holds the level at `to` or under, from now. One let up less than RECUT ago was let up too soon: the next wait is
-- twice as long. One that lasted longer than that was let up rightly, and the wait is HOLD again.
local function cut(self: Watch, to: number)
	if to < self.ceiling then
		self.hold = if self.clock - self.raisedAt <= RECUT then math.min(self.hold * 2, HOLD_MAX) else HOLD
		self.ceiling = to
	end
	self.cutAt = self.clock
end

-- `dt` seconds since the last reading, the client's memory now in MB (0 or less: no reading), and the level what holds
-- memory is drawn at. Returns the highest level allowed.
function MemoryWatch.step(self: Watch, dt: number, mb: number, level: number): number
	self.clock += dt
	if mb <= 0 then
		return self.ceiling
	end
	if self.mb <= 0 then
		self.mb = mb
	else
		self.mb += (mb - self.mb) * math.min(dt / SMOOTH, 1)
	end
	local now = self.mb
	if now >= self.hard then
		cut(self, 0)
		self.over = 0
		self.underFor = 0
		return 0
	end
	if now >= self.soft then
		self.underFor = 0
		self.over += dt
		if self.over >= SOFT_AFTER and self.clock - self.cutAt >= CUT_EVERY then
			cut(self, math.max(0, math.min(self.ceiling, level) - 1))
		end
		return self.ceiling
	end
	self.over = 0
	if now < self.soft - EASE then
		self.underFor += dt
		if self.underFor >= self.hold and self.ceiling < self.top then
			self.ceiling += 1
			self.underFor = 0
			self.raisedAt = self.clock
		end
	else
		self.underFor = 0
	end
	return self.ceiling
end

-- Whether memory is tight: the level is held down for it, or it's near the soft line.
function MemoryWatch.tight(self: Watch): boolean
	return self.ceiling < self.top or (self.mb > 0 and self.mb >= self.soft - EASE)
end

return MemoryWatch
