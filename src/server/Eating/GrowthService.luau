--!strict
-- Spec: wiki/systems/growth.md
-- Owns every shark's growth, its health: the mass it has eaten up to, hunger burning it back toward the base, hits
-- taking it away, and death when a hit is bigger than the growth left. The drawn length moves in steps, and a step
-- resizes the shark (SharkService.setLength). What clients show comes from the shark model's attributes: Growth (the
-- fraction, 0 to 1), EatClass and BaseClass (indexes into EatConfig.TIERS), Hungry (shrinking now).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Probe = require(game:GetService("ReplicatedStorage").Shared.Perf.Probe)

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EatConfig = require(Shared.Eating.EatConfig)
local Growth = require(Shared.Eating.Growth)
local SharkSizes = require(Shared.Swim.SharkSizes)

local C = EatConfig

type Entry = {
	model: Model,
	body: Growth.Body,
	mass: number,
	step: number,
	lastEat: number, -- server time
	safeUntil: number, -- server time: nothing hurts it before this
	shown: number, -- the growth fraction clients were last told (its Growth attribute)
}

local GrowthService = {}

local entries: { [Player]: Entry } = {}
local setLength: (Player, number) -> () = function(_player: Player, _length: number) end
local respawn: (Player) -> () = function(_player: Player) end
local hurtListeners: { (Player, boolean, string) -> () } = {}

-- Tells clients where the shark's growth is now. `draining`: it's only hunger's steady drain, which every client near
-- the shark would otherwise hear of HUNGER_HZ times a second, so it's told in bigger steps (GROWTH_HUNGER_SHOWN), and
-- exactly when it reaches the bottom.
local function publish(player: Player, entry: Entry, draining: boolean?)
	local body = entry.body
	local g = Growth.fraction(body, entry.mass)
	local step = Growth.step(body, entry.mass)
	local scale = Growth.stepScale(body, step)
	local told = Growth.told(g, entry.shown, draining)
	if told then
		entry.shown = told
		entry.model:SetAttribute("Growth", math.floor(told * 1000 + 0.5) / 1000)
	end
	local class = body.baseClass + Growth.classBonus(scale)
	if class ~= entry.model:GetAttribute("EatClass") then
		entry.model:SetAttribute("EatClass", class)
	end
	if step ~= entry.step then
		entry.step = step
		setLength(player, body.baseLength * scale)
	end
end

-- Starts growing player's freshly built shark from its base. Called for every spawn (SharkService.onSpawn).
function GrowthService.attach(player: Player, model: Model)
	local length = model:GetAttribute("Length")
	local species = model:GetAttribute("Species")
	local baseLength = if type(length) == "number" and length > 0 then length else 7.9
	local name = if type(species) == "string" then species else "lemon-shark"
	local tier = SharkSizes.tier(name)
	local baseClass = (tier and EatConfig.classOf(tier)) or 1
	local now = workspace:GetServerTimeNow()
	local entry: Entry = {
		model = model,
		body = Growth.body(baseLength, SharkSizes.volume(name, baseLength) or 0.023 * baseLength ^ 3, baseClass),
		mass = 1,
		step = 0,
		lastEat = now,
		safeUntil = now + C.SPAWN_SAFE,
		shown = -1,
	}
	entries[player] = entry
	model:SetAttribute("BaseClass", baseClass)
	model:SetAttribute("Hungry", false)
	publish(player, entry)
end

-- The shark's growth body, mass, length as drawn and eat class, or nil if it has none.
function GrowthService.get(player: Player): (Growth.Body?, number, number, number)
	local entry = entries[player]
	if not entry then
		return nil, 1, 0, 0
	end
	local scale = Growth.stepScale(entry.body, entry.step)
	return entry.body, entry.mass, entry.body.baseLength * scale, entry.body.baseClass + Growth.classBonus(scale)
end

-- Whether nothing can hurt the shark just now (just back at the start, SPAWN_SAFE), or it has none.
function GrowthService.safe(player: Player): boolean
	local entry = entries[player]
	return not entry or workspace:GetServerTimeNow() < entry.safeUntil
end

-- The growth fraction, 0 to 1.
function GrowthService.fraction(player: Player): number
	local entry = entries[player]
	return if entry then Growth.fraction(entry.body, entry.mass) else 0
end

-- Feeds player prey of `preyMass` studs³ (or a share of it). Returns how much the growth fraction rose.
function GrowthService.feed(player: Player, preyMass: number): number
	local entry = entries[player]
	if not entry then
		return 0
	end
	local before = Growth.fraction(entry.body, entry.mass)
	entry.mass = Growth.feed(entry.body, entry.mass, preyMass)
	entry.lastEat = workspace:GetServerTimeNow()
	entry.model:SetAttribute("Hungry", false)
	publish(player, entry)
	return Growth.fraction(entry.body, entry.mass) - before
end

-- Feeds player prey swallowed whole: one swallow adds at most SWALLOW_GAIN of its mass. Returns how much the growth fraction rose.
function GrowthService.swallow(player: Player, preyMass: number): number
	local entry = entries[player]
	if not entry then
		return 0
	end
	local before = Growth.fraction(entry.body, entry.mass)
	entry.mass = Growth.swallow(entry.body, entry.mass, preyMass)
	entry.lastEat = workspace:GetServerTimeNow()
	entry.model:SetAttribute("Hungry", false)
	publish(player, entry)
	return Growth.fraction(entry.body, entry.mass) - before
end

-- Hits player for `damage` of the growth fraction; `source` names what hit it (a hunter kind or a species). Returns
-- "safe" (just respawned, or no shark), "hurt" or "killed"; a kill puts the shark back at the start at its base. A hit
-- with `lethal` false takes at most the growth the shark has, so it can't kill (a fight with an equal, WoundService).
function GrowthService.hurt(player: Player, damage: number, source: string, lethal: boolean?): string
	local entry = entries[player]
	local now = workspace:GetServerTimeNow()
	if not entry or now < entry.safeUntil then
		return "safe"
	end
	if lethal == false then
		damage = math.min(damage, Growth.fraction(entry.body, entry.mass))
	end
	local mass, killed = Growth.hurt(entry.body, entry.mass, damage)
	entry.mass = mass
	if killed then
		entry.safeUntil = now + C.SPAWN_SAFE
		entry.lastEat = now
	end
	publish(player, entry)
	for _, fn in hurtListeners do
		fn(player, killed, source)
	end
	if killed then
		respawn(player)
		return "killed"
	end
	return "hurt"
end

-- Calls fn(player, killed, source) after every hit that lands.
function GrowthService.onHurt(fn: (Player, boolean, string) -> ())
	table.insert(hurtListeners, fn)
end

-- Sets player's growth fraction outright (Studio tools only).
function GrowthService.setFraction(player: Player, g: number)
	local entry = entries[player]
	if entry then
		entry.mass = Growth.massAt(entry.body, g)
		entry.lastEat = workspace:GetServerTimeNow()
		publish(player, entry)
	end
end

-- Starts hunger. resize(player, length) resizes a shark; backToStart(player) moves a killed one back to the start.
function GrowthService.start(resize: (Player, number) -> (), backToStart: (Player) -> ())
	setLength = resize
	respawn = backToStart
	local elapsed = 0
	local interval = 1 / C.HUNGER_HZ
	Probe.connect(RunService.Heartbeat, "GrowthService", function(dt)
		elapsed += dt
		if elapsed < interval then
			return
		end
		local now = workspace:GetServerTimeNow()
		for player, entry in entries do
			if not entry.model.Parent then
				entries[player] = nil
				continue
			end
			local hungry = entry.mass > 1 and now - entry.lastEat >= C.HUNGER_DELAY
			if hungry then
				entry.mass = Growth.hunger(entry.body, entry.mass, elapsed)
				publish(player, entry, true)
			end
			if entry.model:GetAttribute("Hungry") ~= hungry then
				entry.model:SetAttribute("Hungry", hungry)
			end
		end
		elapsed = 0
	end)
	Players.PlayerRemoving:Connect(function(player)
		entries[player] = nil
	end)
end

return GrowthService
