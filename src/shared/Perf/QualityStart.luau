--!strict
-- Spec: wiki/systems/rendering.md (Quality levels)
-- The quality level a device starts at, and the highest it may reach, from what Roblox tells a script about the device
-- (research_notes/Roblox adaptive graphics and device signals). Pure: it's given the signals and answers with levels,
-- so the Lune specs run it against made-up devices, and the client's Quality module hands it the real ones.
--
-- What there is to go on: the kind of screen (GuiService.ViewportDisplaySize: Small for phones and tablets, Medium
-- for laptops and monitors, Large for TVs), how the player plays (UserInputService.PreferredInput, and the touch and
-- keyboard flags), and the player's own Roblox graphics level where they set it by hand (UserGameSettings'
-- SavedQualityLevel, 1 to 10; it reads 0 under Automatic, and the level Roblox picks then can't be read). Nothing tells
-- a script a device's memory, its chip or its model, so the start is a guess the frame rate corrects (Governor).
--
-- A level set by hand in Roblox says what the player wants: low for speed or battery, high for looks. It picks the
-- start and holds the level at most one over it. Under Automatic, a phone or tablet starts one under the top and a
-- computer at the top.

local QualityStart = {}

export type Signals = {
	-- GuiService.ViewportDisplaySize's name, or nil where it can't be read
	displaySize: string?,
	-- UserInputService.PreferredInput's name, or nil
	preferredInput: string?,
	touch: boolean,
	keyboard: boolean,
	-- UserGameSettings.SavedQualityLevel: 0 for Automatic, 1 to 10 set by hand
	saved: number,
	-- whether the device has an accelerometer or a gyroscope (UserInputService), or nil where that wasn't read
	motion: boolean?,
}

QualityStart.TOP = 3
-- Where a phone or tablet starts, and a TV, under Automatic: measured from there by the governor.
QualityStart.SMALL = 2
QualityStart.LARGE = 2

-- The level for a Roblox graphics level set by hand: 1 to 3 the lowest, 8 to 10 the top.
local function forSaved(saved: number): number
	if saved <= 3 then
		return 0
	elseif saved <= 5 then
		return 1
	elseif saved <= 7 then
		return 2
	end
	return 3
end

-- Whether the device is a phone or tablet: a Small screen, or, where the screen's kind can't be read, touch without a
-- keyboard.
function QualityStart.small(s: Signals): boolean
	if s.displaySize ~= nil then
		return s.displaySize == "Small"
	end
	return s.touch and not s.keyboard
end

-- Whether the device is one held in the hand, a phone or a tablet, for what goes by the device itself and not by how
-- big the game is drawn: its memory's lines (MemoryWatch.kind). A Small screen alone doesn't say so: the screen's kind
-- is the viewport's, and a small window on a computer, Studio's among them, is Small too (Test1 in Studio, 2026-11-23,
-- which until then had a phone's memory lines for it). So it also has a touch screen, and either motion sensors or no
-- keyboard: a tablet with a keyboard attached still has its sensors, and a laptop with a touch screen has neither
-- sensors nor a missing keyboard.
function QualityStart.handheld(s: Signals): boolean
	return QualityStart.small(s) and s.touch and (s.motion == true or not s.keyboard)
end

-- The level to start at, the highest the device may reach, and why, in a few words.
function QualityStart.pick(s: Signals): (number, number, string)
	local top = QualityStart.TOP
	if s.saved >= 1 and s.saved <= 10 then
		local level = forSaved(math.floor(s.saved))
		return level, math.min(level + 1, top), "Roblox graphics " .. math.floor(s.saved)
	end
	if QualityStart.small(s) or s.preferredInput == "Touch" then
		return QualityStart.SMALL, top, "phone or tablet"
	end
	if s.displaySize == "Large" then
		return QualityStart.LARGE, top, "TV"
	end
	return top, top, "computer"
end

return QualityStart
