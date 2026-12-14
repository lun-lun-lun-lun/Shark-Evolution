--!strict
-- Spec: wiki/systems/rendering.md (Quality levels)
-- Picks a quality level from the frame rate a device actually holds. Pure: it's given each frame's length and answers
-- with a level, so the Lune specs run it against made-up devices (tests/Governor.spec.luau) and the client's Quality
-- module runs it against the real one.
--
-- The frame time is smoothed over SMOOTH seconds. Under DOWN_SHARE of the device's rate for DOWN_AFTER seconds, the
-- level goes down (two at once under HALF_SHARE of it); over UP_SHARE for UP_AFTER seconds, the next level up is tried,
-- unless it failed lately: a level that had to be left is locked for LOCK seconds, doubling each time, up to LOCK_MAX.
-- After any change the rate isn't judged for SETTLE seconds.
--
-- A device whose frame rate is the same whatever the level isn't helped by lower levels: they'd cost it its looks for
-- nothing. It's one held to a rate (30 on a battery saver, say), or one whose graphics chip is the limit, not this
-- game's scripts. It shows at the bottom of the way down: a rate still under the target there that higher levels had
-- too when they were left (within SAME, and no longer ago than SEEN_FOR, so a way down broken off when the scene
-- eased still counts). Then that rate is taken for the device's own (`rate`), the highest level that had it comes
-- back, and "struggling" is measured against that rate from then on. A rate later beaten by more than SAME is
-- forgotten. The bottom is looked at again every DOWN_AFTER seconds while the rate stays under.
--
-- Such a device's rate still dips with the scene, and it would go down and come back every time. So once it has been
-- found out at a level, it isn't taken down from that level again for HELD seconds, doubling each time to LOCK_MAX,
-- unless its rate halves.
--
-- It aims for a steady rate, not a passable one (2026-11-12, the user: "aiming for constant 60fps"): DOWN_SHARE was 0.8
-- until then, which let a level sit at 49 frames a second for good, a frame missed every sixth.
--
-- A ceiling (setCeiling) holds the level under a number for a reason other than the frame rate: a Roblox graphics level
-- the player set by hand (QualityStart). Going under it is no failure: nothing is locked for it, and the level comes
-- back by the usual way up once the ceiling lifts. (Until 2026-11-23 the device's memory held it down this way too;
-- memory now holds only what holds memory, beside this level and not through it: Quality, MemoryWatch.)

local Governor = {}
Governor.__index = Governor

local TARGET = 60 -- frames a second no device is asked to beat
local SMOOTH = 1.5
local SETTLE = 3
local DOWN_SHARE = 0.9
local HALF_SHARE = 0.5
local UP_SHARE = 0.96
local DOWN_AFTER = 2.5
local UP_AFTER = 12
local LOCK = 60
local LOCK_MAX = 900
local SAME = 0.08
local SEEN_FOR = 120
local HELD = 60
local LONG_FRAME = 0.25 -- a frame longer than this is a hitch (loading, the app coming back), not a frame rate
local MIN_RATE = 15

export type Governor = typeof(setmetatable(
	{} :: {
		top: number,
		level: number,
		ceiling: number, -- the highest level it may be at now (setCeiling), top unless something holds it lower
		rate: number, -- the frame rate the device is taken to run at when it isn't struggling
		fps: number, -- smoothed
		clock: number,
		sinceChange: number,
		below: number,
		above: number,
		lockedUntil: { [number]: number },
		lockFor: { [number]: number },
		-- The rate it had at each level when it last had to leave it, and when (the clock): for the bottom to tell
		-- whether the level makes any difference.
		seen: { [number]: number },
		seenAt: { [number]: number },
		-- Found held to a rate: the level it was given back, and how long it's left there (HELD).
		heldLevel: number,
		heldUntil: number,
		heldFor: number,
		changes: number, -- level changes so far, for tests
	},
	Governor
))

function Governor.new(top: number, start: number): Governor
	local self = setmetatable({}, Governor) :: any
	self.top, self.level = top, math.clamp(start, 0, top)
	self.ceiling = top
	self.rate, self.fps = TARGET, TARGET
	self.clock, self.sinceChange, self.below, self.above = 0, 0, 0, 0
	self.lockedUntil, self.lockFor = {}, {}
	self.seen, self.seenAt = {}, {}
	self.heldLevel, self.heldUntil, self.heldFor = -1, 0, 0
	self.changes = 0
	return self
end

local function set(self: Governor, level: number)
	level = math.clamp(level, 0, math.min(self.top, self.ceiling))
	if level ~= self.level then
		self.level = level
		self.changes += 1
	end
	self.sinceChange, self.below, self.above = 0, 0, 0
end

-- One frame that took dt seconds. Returns the level to draw at.
function Governor.step(self: Governor, dt: number): number
	self.clock += dt
	if dt > LONG_FRAME or dt <= 0 then
		return self.level
	end
	local mean = 1 / self.fps
	local k = math.min(dt / SMOOTH, 1)
	mean += (dt - mean) * k
	local fps = 1 / mean
	self.fps = fps
	self.sinceChange += dt
	if self.sinceChange < SETTLE then
		return self.level
	end
	-- A rate it was taken to be held to, beaten: it wasn't held to it.
	if fps > self.rate * (1 + SAME) and self.rate < TARGET then
		self.rate = math.min(TARGET, fps)
	end
	local rate = self.rate
	if fps < rate * DOWN_SHARE then
		self.above = 0
		self.below += dt
		if self.below >= DOWN_AFTER then
			local from = self.level
			if from > 0 and from <= self.heldLevel and self.clock < self.heldUntil and fps >= rate * HALF_SHARE then
				-- Lately found to run at one rate whatever the level, and given this one back: going down again
				-- would cost its looks for the same frame rate. Not yet. And a level above that was left at this
				-- same rate is no worse than this one: it comes back too.
				self.below = 0
				local up = from
				for level, was in self.seen do
					if
						level > up
						and self.clock - self.seenAt[level] <= SEEN_FOR
						and math.abs(was - fps) <= SAME * fps
					then
						up = level
					end
				end
				if up > from then
					for level = from + 1, up do
						self.lockedUntil[level], self.lockFor[level] = nil, nil
					end
					self.heldLevel = up
					set(self, up)
				end
			elseif from > 0 then
				self.seen[from], self.seenAt[from] = fps, self.clock
				-- The level being left didn't hold: leave it alone for a while, longer each time.
				local wait = math.min((self.lockFor[from] or LOCK / 2) * 2, LOCK_MAX)
				self.lockFor[from] = wait
				self.lockedUntil[from] = self.clock + wait
				set(self, from - (if fps < rate * HALF_SHARE then 2 else 1))
			else
				-- At the bottom and still under the target. A rate that higher levels had as well when they were left
				-- is the device's own: go back to the highest of them, and judge by that rate from here on. If it
				-- doesn't show now, it's looked at again in DOWN_AFTER seconds.
				self.below = 0
				local held = 0
				for level, was in self.seen do
					if
						level > held
						and self.clock - self.seenAt[level] <= SEEN_FOR
						and math.abs(was - fps) <= SAME * fps
					then
						held = level
					end
				end
				if held > 0 then
					self.rate = math.max(MIN_RATE, fps)
					for level = 1, held do
						self.lockedUntil[level], self.lockFor[level] = nil, nil
					end
					self.heldFor = math.min(math.max(self.heldFor, HELD / 2) * 2, LOCK_MAX)
					self.heldUntil = self.clock + self.heldFor
					self.heldLevel = held
					set(self, held)
				end
			end
		end
	else
		-- Holding its rate.
		self.below = 0
		if fps > rate * UP_SHARE then
			self.above += dt
			local up = self.level + 1
			if
				self.above >= UP_AFTER
				and up <= math.min(self.top, self.ceiling)
				and self.clock >= (self.lockedUntil[up] or 0)
			then
				set(self, up)
			end
		else
			self.above = 0
		end
	end
	return self.level
end

-- Holds the level at `ceiling` or under (a Roblox graphics level set by hand), going under it at once if it's over. Going under it is no failure of the level's: nothing is locked, and the way up opens again as it lifts.
function Governor.setCeiling(self: Governor, ceiling: number)
	self.ceiling = math.clamp(ceiling, 0, self.top)
	if self.level > self.ceiling then
		set(self, self.ceiling)
	end
end

-- Holds nothing over from before: for a level set by hand.
function Governor.jump(self: Governor, level: number)
	set(self, level)
	table.clear(self.seen)
	table.clear(self.seenAt)
	self.heldLevel, self.heldUntil = -1, 0
end

return Governor
