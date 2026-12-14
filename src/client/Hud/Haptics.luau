--!strict
-- Spec: wiki/systems/ui.md (Every input answers: Haptics)
-- The phone's vibration for the HUD, through Roblox's HapticEffect (full release 2025-09-16: most iPhones, Pixels and
-- Galaxy phones, and gamepads). Sparing, as Apple and Google ask: a light click where something snaps into place (a
-- hold done, a switch, a slider's notch, a slot picked, an item lifted or dropped), a notification for an outcome
-- (bought, sold, a quest done), and two quick clicks for a refusal. Never on an ordinary tap or a hover. Settings has an
-- off switch (Haptics.on), since Roblox tells a game nothing of the phone's own haptics setting.
--
-- Where a client has no HapticEffect (an old Roblox, or the offline tools) nothing happens.

local Haptics = {}

Haptics.on = true

local effects: { [string]: HapticEffect } = {}
local parent: Instance? = nil
local failed = false

local function effect(kind: string): HapticEffect?
	if failed or not Haptics.on then
		return nil
	end
	local made = effects[kind]
	if made and made.Parent then
		return made
	end
	local ok, result = pcall(function(): HapticEffect
		local e = Instance.new("HapticEffect")
		e.Name = "Haptic" .. kind
		e.Type = (Enum.HapticEffectType :: any)[kind]
		e.Looped = false
		e.Parent = parent
		return e
	end)
	if not ok then
		failed = true
		return nil
	end
	effects[kind] = result
	return result
end

local function play(kind: string)
	local e = effect(kind)
	if e then
		pcall(function()
			(e :: HapticEffect):Play()
		end)
	end
end

-- Something snapped into place: a hold done, a switch, a notch, a slot picked, an item lifted or dropped.
function Haptics.click()
	play("UIClick")
end

-- An outcome: bought, sold, a quest done.
function Haptics.done()
	play("UINotification")
end

-- A refusal: two quick clicks, the shape of "no".
function Haptics.refuse()
	play("UIClick")
	task.delay(0.09, function()
		play("UIClick")
	end)
end

-- Where the effects live (the HUD's ScreenGui).
function Haptics.mount(at: Instance)
	parent = at
	for _, e in effects do
		e.Parent = at
	end
end

return Haptics
