--!strict
-- Spec: wiki/systems/ui.md (HUD v2)
-- STAND-IN. The HUD's items, catches, cash, quests, shop and Field Guide are made up and held on this client only,
-- until those systems are designed (wiki/README.md, "Not designed yet"). Nothing here is saved, and the server checks
-- none of it. When they're real, the server owns cash, items and purchases (wiki/systems/architecture.md) and this
-- module goes. What is real: eats count for the eating quest and fill the Field Guide, and depth counts for the
-- diving quest.

local StandIn = {}

export type Item = {
	name: string,
	trait: string?,
	short: string?,
	kind: string, -- "gear" or "catch"
	rarity: string,
	icon: string,
	tint: Color3?,
	kg: number?,
	value: number?,
	desc: string,
	cooldown: number?,
	price: number?,
	once: boolean?,
}

export type Objective = { text: string, need: number, have: number, key: string }
export type Quest = {
	id: string,
	title: string,
	giver: string,
	desc: string,
	objectives: { Objective },
	reward: number,
	done: boolean,
}
export type Creature = { key: string, name: string, known: boolean, hint: string, fresh: boolean }

StandIn.ITEMS = {
	chum = {
		name = "Chum Bucket",
		short = "Chum",
		kind = "gear",
		rarity = "common",
		icon = "bucket",
		cooldown = 6,
		price = 120,
		desc = "tip it out and fish crowd round for a while.",
	},
	sonar = {
		name = "Sonar Shell",
		short = "Sonar",
		kind = "gear",
		rarity = "uncommon",
		icon = "sonar",
		cooldown = 8,
		desc = "pings the water and counts the schools nearby.",
	},
	flare = {
		name = "Glow Flare",
		short = "Flare",
		kind = "gear",
		rarity = "uncommon",
		icon = "flare",
		cooldown = 4,
		price = 300,
		desc = "lights up the deep for a few seconds.",
	},
	tooth = {
		name = "Megalodon Tooth",
		short = "Meg Tooth",
		kind = "catch",
		rarity = "legendary",
		icon = "tooth",
		kg = 3.2,
		value = 18000,
		desc = "prised from the whale fall on the Abyss plain, 202 m down.",
	},
	tuna = {
		name = "Tuna",
		trait = "Albino",
		kind = "catch",
		rarity = "rare",
		icon = "tuna",
		tint = Color3.fromRGB(235, 235, 235),
		kg = 41.3,
		value = 2400,
		desc = "now and then a tuna on the open shelf is born white.",
	},
	goldfish = {
		name = "Reef Fish",
		trait = "Golden",
		kind = "catch",
		rarity = "epic",
		icon = "reef-fish",
		tint = Color3.fromRGB(255, 214, 70),
		kg = 0.4,
		value = 5200,
		desc = "golden prey turns up round the Rainbow Reef. catch it before it darts off.",
	},
	squid = {
		name = "Squid",
		trait = "Glowing",
		kind = "catch",
		rarity = "uncommon",
		icon = "squid",
		kg = 2.1,
		value = 640,
		desc = "glows blue in Kelpwood at night.",
	},
	sardine = {
		name = "Sardine",
		kind = "catch",
		rarity = "common",
		icon = "sardine",
		kg = 0.1,
		value = 12,
		desc = "comes in schools of hundreds.",
	},
	barracuda = {
		name = "Barracuda",
		kind = "catch",
		rarity = "uncommon",
		icon = "barracuda",
		kg = 6.1,
		value = 380,
		desc = "fast and toothy. hunts in Kelpwood.",
	},
	lionfish = {
		name = "Lionfish",
		kind = "catch",
		rarity = "common",
		icon = "lionfish",
		kg = 0.9,
		value = 220,
		desc = "venomous spines. lives on the reef.",
	},
	stingray = {
		name = "Stingray",
		kind = "catch",
		rarity = "uncommon",
		icon = "stingray",
		kg = 14.5,
		value = 450,
		desc = "hides in the sand of Turtle Flats.",
	},
	volt = {
		name = "Volt Jelly",
		kind = "catch",
		rarity = "rare",
		icon = "volt-jelly",
		kg = 1.2,
		value = 900,
		desc = "crackles when touched. drifts below the North Drop.",
	},
	hermit = {
		name = "Hermit Crab",
		kind = "catch",
		rarity = "common",
		icon = "hermit-crab",
		kg = 0.3,
		value = 90,
		desc = "borrowed its shell from a snail.",
	},
	puffer = {
		name = "Pufferfish",
		kind = "catch",
		rarity = "common",
		icon = "pufferfish",
		kg = 0.7,
		value = 160,
		desc = "its spines hurt sharks smaller than L.",
	},
	deepsonar = {
		name = "Deep Sonar",
		kind = "gear",
		rarity = "rare",
		icon = "sonar",
		price = 2500,
		once = true,
		desc = "your sonar reaches twice as far.",
	},
	bubbles = {
		name = "Bubble Trail",
		kind = "gear",
		rarity = "epic",
		icon = "bubbles",
		price = 5000,
		once = true,
		desc = "your shark leaves a trail of bubbles.",
	},
	saddle = {
		name = "Kelp Saddle",
		kind = "gear",
		rarity = "epic",
		icon = "saddle",
		price = 12000,
		once = true,
		desc = "woven from Kelpwood fronds. fits any shark.",
	},
	lantern = {
		name = "Abyss Lantern",
		kind = "gear",
		rarity = "legendary",
		icon = "lantern",
		price = 60000,
		once = true,
		desc = "lights the way through the Abyss.",
	},
} :: { [string]: Item }

StandIn.SHOP = { "chum", "flare", "deepsonar", "bubbles", "saddle", "lantern" }
StandIn.RARITY_NAMES =
	{ common = "Common", uncommon = "Uncommon", rare = "Rare", epic = "Epic", legendary = "Legendary" } :: {
		[string]: string,
	}
StandIn.CAPACITY = 24
StandIn.SLOTS = 8

StandIn.cash = 46602
StandIn.bag = {
	chum = 12,
	sonar = 1,
	flare = 3,
	tooth = 1,
	tuna = 1,
	goldfish = 1,
	squid = 1,
	sardine = 6,
	barracuda = 1,
	lionfish = 1,
	stingray = 1,
	volt = 1,
	hermit = 1,
	puffer = 1,
} :: { [string]: number }
StandIn.order = {
	"chum",
	"sonar",
	"flare",
	"tooth",
	"tuna",
	"goldfish",
	"squid",
	"sardine",
	"barracuda",
	"lionfish",
	"stingray",
	"volt",
	"hermit",
	"puffer",
}
StandIn.bar = { "chum", "sonar", "flare", "tooth", "tuna", "goldfish", "", "" } -- "" is an empty slot
StandIn.selected = 1
StandIn.owned = {} :: { [string]: boolean }
StandIn.cooling = {} :: { [string]: number } -- os.clock() when each item is ready again
StandIn.shopSeen = false

StandIn.quests = {
	{
		id = "q1",
		title = "Reef Patrol",
		giver = "Harbour Master Wren",
		desc = "the reef is overrun. thin out the fish before the coral pays for it.",
		objectives = { { text = "eat fish", need = 10, have = 7, key = "eat" } },
		reward = 250,
		done = false,
	},
	{
		id = "q2",
		title = "Into the Deep",
		giver = "Old Pell",
		desc = "Pell swears something big lies on the Abyss plain. go and see.",
		objectives = {
			{ text = "pass the North Drop (45 m)", need = 1, have = 0, key = "depth:45" },
			{ text = "touch the Abyss plain (202 m)", need = 1, have = 0, key = "depth:202" },
		},
		reward = 900,
		done = false,
	},
	{
		id = "q3",
		title = "Market Day",
		giver = "Fishmonger Ada",
		desc = "Ada pays well for fresh catches. sell some at her stall.",
		objectives = {
			{ text = "sell catches", need = 3, have = 1, key = "sell" },
			{ text = "buy a Chum Bucket", need = 1, have = 0, key = "buy:chum" },
		},
		reward = 400,
		done = false,
	},
} :: { Quest }
StandIn.tracked = "q2" :: string? -- the quest on the compass, if any

-- The Field Guide: real creatures (FishConfig keys). Eating one fills its card.
StandIn.GUIDE = {
	{ key = "reef-fish", name = "Reef fish", known = true, hint = "Rainbow Reef, 0 to 23 m", fresh = false },
	{ key = "sardine", name = "Sardine", known = true, hint = "everywhere shallow", fresh = false },
	{ key = "lionfish", name = "Lionfish", known = true, hint = "Rainbow Reef", fresh = false },
	{ key = "pufferfish", name = "Pufferfish", known = true, hint = "Rainbow Reef", fresh = false },
	{ key = "squid", name = "Squid", known = true, hint = "Kelpwood, 23 to 45 m", fresh = false },
	{ key = "tuna", name = "Tuna", known = true, hint = "the open shelf", fresh = false },
	{ key = "barracuda", name = "Barracuda", known = true, hint = "Kelpwood", fresh = false },
	{ key = "hermit-crab", name = "Hermit crab", known = true, hint = "Studport beach", fresh = false },
	{ key = "volt-jelly", name = "Volt jelly", known = true, hint = "below the North Drop", fresh = false },
	{ key = "stingray", name = "Stingray", known = false, hint = "the sand of Turtle Flats", fresh = false },
	{ key = "jellyfish", name = "Jellyfish", known = false, hint = "the Abyss", fresh = false },
	{ key = "sea-turtle", name = "Sea turtle", known = false, hint = "Turtle Flats", fresh = false },
	{
		key = "giant-crab",
		name = "Giant crab",
		known = false,
		hint = "the streets of the Drowned District",
		fresh = false,
	},
	{ key = "ocean-sunfish", name = "Ocean sunfish", known = false, hint = "the open shelf", fresh = false },
	{ key = "orca", name = "Orca", known = false, hint = "the open shelf", fresh = false },
	{ key = "giant-squid", name = "Giant squid", known = false, hint = "the trench, 300 m down", fresh = false },
} :: { Creature }

local listeners: { () -> () } = {}

function StandIn.changed(f: () -> ())
	table.insert(listeners, f)
end

-- Tells the listeners once, at the end of this frame, however many changes it made: a window that refills itself
-- when told can't set off another refill while it builds.
local pending = false
function StandIn.fire()
	if pending then
		return
	end
	pending = true
	task.defer(function()
		pending = false
		for _, f in listeners do
			f()
		end
	end)
end

function StandIn.name(id: string): string
	local it = StandIn.ITEMS[id]
	return if it.trait then it.trait .. " " .. it.name else it.name
end

-- An item's numbers for its details card, as the mockup's: weight, what it sells for, how many, its cooldown.
function StandIn.stats(id: string): { { string } }
	local it = StandIn.ITEMS[id]
	local rows = {}
	if it.kg then
		table.insert(rows, { "weight", string.format("%.1f kg", it.kg) })
	end
	if it.value then
		table.insert(rows, { "sells for", "$" .. tostring(it.value) })
	end
	local n = StandIn.bag[id] or 0
	if n > 1 then
		table.insert(rows, { "in backpack", "x" .. n })
	end
	if it.cooldown then
		table.insert(rows, { "cooldown", string.format("%d s", it.cooldown) })
	end
	return rows
end

function StandIn.count(): number
	local n = 0
	for _, id in StandIn.order do
		if (StandIn.bag[id] or 0) > 0 then
			n += 1
		end
	end
	return n
end

function StandIn.sellValue(): number
	local v = 0
	for _, id in StandIn.order do
		local it = StandIn.ITEMS[id]
		if it.kind == "catch" and (StandIn.bag[id] or 0) > 0 then
			v += (it.value or 0) * StandIn.bag[id]
		end
	end
	return v
end

function StandIn.slotOf(id: string): number?
	return table.find(StandIn.bar, id)
end

-- Put an item on the hotbar: its own slot if it has one, else the first empty one, else the selected one.
function StandIn.equip(id: string, slot: number?): number
	local at = StandIn.slotOf(id)
	if slot then
		if at then
			StandIn.bar[at] = StandIn.bar[slot]
		end
		StandIn.bar[slot] = id
		at = slot
	elseif not at then
		local free: number = table.find(StandIn.bar, "") or StandIn.selected
		StandIn.bar[free] = id
		at = free
	end
	StandIn.selected = at :: number
	StandIn.fire()
	return at :: number
end

function StandIn.swap(a: number, b: number)
	StandIn.bar[a], StandIn.bar[b] = StandIn.bar[b], StandIn.bar[a]
	if StandIn.selected == a then
		StandIn.selected = b
	elseif StandIn.selected == b then
		StandIn.selected = a
	end
	StandIn.fire()
end

function StandIn.clear(slot: number)
	StandIn.bar[slot] = ""
	StandIn.fire()
end

local questListeners: { (Quest, Objective?) -> () } = {}

-- Called when an objective moves, and with no objective when a quest is done.
function StandIn.questChanged(f: (Quest, Objective?) -> ())
	table.insert(questListeners, f)
end

function StandIn.progress(key: string, n: number?)
	for _, q in StandIn.quests do
		if q.done then
			continue
		end
		for _, o in q.objectives do
			if o.key == key and o.have < o.need then
				o.have = math.min(o.need, o.have + (n or 1))
				for _, f in questListeners do
					task.spawn(f, q, o)
				end
			end
		end
		local all = true
		for _, o in q.objectives do
			if o.have < o.need then
				all = false
			end
		end
		if all then
			q.done = true
			StandIn.cash += q.reward
			for _, f in questListeners do
				task.spawn(f, q, nil)
			end
		end
	end
end

function StandIn.removeQuest(id: string)
	for i, q in StandIn.quests do
		if q.id == id then
			table.remove(StandIn.quests, i)
			break
		end
	end
	if StandIn.tracked == id then
		StandIn.tracked = nil
	end
	StandIn.fire()
end

-- Spends cash and adds the item. Returns false if there isn't enough.
function StandIn.buy(id: string): boolean
	local it = StandIn.ITEMS[id]
	local price = it.price or 0
	if StandIn.cash < price or (it.once and StandIn.owned[id]) then
		return false
	end
	StandIn.cash -= price
	if it.once then
		StandIn.owned[id] = true
	else
		StandIn.bag[id] = (StandIn.bag[id] or 0) + 1
	end
	StandIn.progress("buy:" .. id)
	StandIn.fire()
	return true
end

-- Sells these catches. Returns the cash they made.
function StandIn.sell(ids: { string }): number
	local made, n = 0, 0
	for _, id in ids do
		local count = StandIn.bag[id] or 0
		if count > 0 then
			made += (StandIn.ITEMS[id].value or 0) * count
			n += 1
			StandIn.bag[id] = 0
			local at = StandIn.slotOf(id)
			if at then
				StandIn.bar[at] = ""
			end
		end
	end
	StandIn.cash += made
	if n > 0 then
		StandIn.progress("sell", n)
	end
	StandIn.fire()
	return made
end

-- Your shark ate something (real). Counts for the eating quest and fills its Field Guide card the first time.
function StandIn.ate(species: string?): Creature?
	StandIn.progress("eat")
	for _, c in StandIn.GUIDE do
		if c.key == species and not c.known then
			c.known = true
			c.fresh = true
			StandIn.fire()
			return c
		end
	end
	return nil
end

-- The depth each objective's key asks for ("depth:60": 60), read from the key once (-1: not a depth). The HUD says how
-- deep the shark is a dozen times a second, and each time used to match every objective's key again.
local depthKeys: { [string]: number } = {}

function StandIn.depth(metres: number)
	for _, q in StandIn.quests do
		for _, o in q.objectives do
			if o.have < o.need then
				local at = depthKeys[o.key]
				if not at then
					at = tonumber(string.match(o.key, "^depth:(%d+)$") or "") or -1
					depthKeys[o.key] = at
				end
				if at >= 0 and metres >= at then
					StandIn.progress(o.key)
				end
			end
		end
	end
end

return StandIn
