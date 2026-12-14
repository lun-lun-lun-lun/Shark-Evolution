--!strict
-- Spec: wiki/systems/sound-effects.md
-- The sounds of eating, biting and being bitten, for Eating and CarcassLooks to call where each thing happens. It picks
-- the effect for the moment and the material: a tear on a bony fish crunches, on a shark it's meatier, on the cage tour
-- boat it's a crash of steel, and on a person a toy's click-pop with no squish and no voice. Your own sounds play as yours
-- and on the frame; another shark's play in the world where it is.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EatConfig = require(Shared:WaitForChild("Eating"):WaitForChild("EatConfig"))
local FishConfig = require(Shared:WaitForChild("Fish"):WaitForChild("FishConfig"))
local Sfx = require(script.Parent.Sfx)

local EatSounds = {}

-- What a creature's tear sounds like (fx_bite.py's bite.tear.*), where it isn't flesh or, for an NPC shark, meat.
local MATERIAL: { [string]: string } = {
	["shark-cage"] = "cage",
	["mini-sub"] = "hull",
	["attack-sub"] = "hull",
	["big-sub"] = "hull",
	["cruise-ship"] = "hull",
	["aircraft-carrier"] = "hull",
	["fishing-boat"] = "wood",
	helicopter = "alu",
	["fighter-jet"] = "alu",
	airliner = "alu",
	["giant-crab"] = "shell",
	["hermit-crab"] = "shell",
	["sea-turtle"] = "shell",
	["ancient-turtle"] = "shell",
	squid = "squid",
	["giant-squid"] = "squid",
	kraken = "squid",
	jellyfish = "squid",
	["volt-jelly"] = "squid",
	orca = "whale",
	cachalot = "whale",
	moby = "whale",
	["shark-brute"] = "giant",
	cthulhu = "giant",
	jormungandr = "giant",
	leviathan = "giant",
	lyngbakr = "giant",
	umibozu = "giant",
	["scp-169"] = "giant",
	["scp-1128"] = "giant",
	["scp-3000"] = "giant",
	["scp-3700-1"] = "giant",
	["scp-3700-2"] = "giant",
}
-- Whole-only soft prey: a gelatinous bloop instead of a gulp.
local GEL: { [string]: boolean } = { jellyfish = true, ["volt-jelly"] = true, squid = true }
-- Thick steel rings when a bite glances off it.
local HULL: { [string]: boolean } = { hull = true, cage = true }
-- Prey this long next to the shark, or longer, goes down with the big swallow.
local BIG_SWALLOW = 0.45
-- How much quieter another shark's bite is than your own, at the same distance.
local OTHERS_GAIN = 0.8

-- A creature's material, for its tear: "flesh" (bony fish), "meat" (sharks), "person", or one of MATERIAL's.
function EatSounds.material(species: string): string
	local m = MATERIAL[species]
	if m then
		return m
	end
	local prey = EatConfig.PREY[species]
	if prey and prey.avatar then
		return "person"
	end
	local s = FishConfig.SPECIES[species]
	if s and s.meshFrom == "SharkMeshes" then
		return "meat"
	end
	return "flesh"
end

-- The jaws shutting on a bite move: the snap lands about half way through the move, when the teeth meet, so it waits for
-- that. `moveScale` is how many times as long the move lasts as a lemon shark's (bigger sharks bite slower).
function EatSounds.snap(length: number, moveScale: number, at: Vector3?)
	local delay = 0.5 * 0.42 * moveScale
	task.delay(delay, function()
		Sfx.play("bite.snap", at, length, if at then OTHERS_GAIN else nil)
	end)
end

-- A small fish caught in the suction cone, flying into the mouth.
function EatSounds.slurp(length: number)
	Sfx.play("bite.slurp", nil, length)
end

-- Prey reaching the mouth and going down whole. `sucked`: a small fish pulled in by suction, whose gulp is softer.
function EatSounds.swallowed(species: string, preyLength: number, length: number, sucked: boolean)
	local material = EatSounds.material(species)
	if material == "person" then
		Sfx.play("bite.gulp_dry", nil, length)
	elseif GEL[species] then
		Sfx.play("bite.gel", nil, length)
	elseif preyLength >= BIG_SWALLOW * length then
		Sfx.play("bite.gulp_big", nil, length)
	else
		Sfx.play("bite.gulp", nil, length, if sucked then 0.6 else nil)
	end
end

-- The jaws closing on something for a fight.
function EatSounds.hold(length: number)
	Sfx.play("bite.hold", nil, length)
end

-- A chunk torn off: the material's tear, the chunk popping free and the throw. Without `at` it's your own bite.
function EatSounds.tore(species: string, length: number, at: Vector3?)
	local gain = if at then OTHERS_GAIN else nil
	Sfx.play("bite.tear." .. EatSounds.material(species), at, length, gain)
	Sfx.play("bite.pop", at, length, gain)
	Sfx.play("bite.whoosh", at, length, gain)
end

-- A bite glancing off: teeth skidding, and on steel a dull ring.
function EatSounds.nick(species: string, length: number)
	if HULL[EatSounds.material(species)] then
		Sfx.play("bite.nick_hull", nil, length)
	else
		Sfx.play("bite.nick", nil, length)
	end
end

-- Prey too big to bite touched the mouth.
function EatSounds.needs()
	Sfx.play("bite.needs")
end

-- The last of it eaten: a person goes in a burst, anything else with a last gulp.
function EatSounds.finished(species: string, length: number)
	if EatSounds.material(species) == "person" then
		Sfx.play("bite.burst", nil, length)
	else
		Sfx.play("bite.gulp_big", nil, length)
	end
end

-- Something has you: a sub rams and holds, anything else bites.
function EatSounds.gripped(kind: string, length: number)
	if kind == "mini-sub" or kind == "attack-sub" or kind == "big-sub" then
		Sfx.play("hunted.ram", nil, length)
	else
		Sfx.play("hunted.grip", nil, length)
	end
end

-- It tore a piece off you and let go.
function EatSounds.gripTore(length: number)
	Sfx.play("hunted.tore", nil, length)
	Sfx.play("hunted.hurt")
end

-- The loops of a fight, set every frame: your thrash (0 to 1, by how hard the bite shakes), a tow you're winning or
-- losing (share of the tug, from Tug), and your struggle in something's grip (0 to 1).
local thrashLoop: Sfx.Loop? = nil
local towLoop: Sfx.Loop? = nil
local towedLoop: Sfx.Loop? = nil
local struggleLoop: Sfx.Loop? = nil
local fightLength = 7.9
local fightSeen = -math.huge
local calmed = true -- the fight's loops have been told to ease out, and nothing has asked them for more since

function EatSounds.fight(thrash: number, towShare: number?, struggle: number, length: number)
	calmed = false
	if thrash > 0.01 or towShare ~= nil or struggle > 0.01 then
		fightSeen = os.clock()
	end
	thrashLoop = thrashLoop or Sfx.loop("bite.thrash")
	towLoop = towLoop or Sfx.loop("bite.tow")
	towedLoop = towedLoop or Sfx.loop("bite.towed")
	struggleLoop = struggleLoop or Sfx.loop("hunted.struggle")
	fightLength = length
	local speed = Sfx.sizeSpeed(length)
	Sfx.setLoop(thrashLoop, thrash, speed)
	local share = towShare or 0
	-- Tug.towed is a share of 0.55 or more: the prey's the stronger
	Sfx.setLoop(towLoop, if towShare and share < 0.55 then 0.3 + share else 0)
	Sfx.setLoop(towedLoop, if towShare and share >= 0.55 then share else 0)
	Sfx.setLoop(struggleLoop, struggle, speed)
end

-- Nothing in your jaws and nothing has you: the fight's loops ease out. Eating says so every frame it's free, and only
-- the first of those frames tells the loops: they keep what they were last asked for.
function EatSounds.calm()
	if thrashLoop and not calmed then
		EatSounds.fight(0, nil, 0, fightLength)
		calmed = true
	end
end

-- Whether a fight is on now: something in your jaws or something has you (the music's `charge`).
function EatSounds.fighting(): boolean
	return os.clock() - fightSeen < 0.5
end

return EatSounds
