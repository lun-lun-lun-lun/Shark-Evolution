--!strict
-- Spec: wiki/systems/sound-effects.md
-- The sound player's tunables. Each effect's own level, takes, voices, gap and reach come from its recipe (SfxBank.luau,
-- generated); these are the mix around them.

return {
	-- Every effect's Volume is multiplied by this: 1 plays the tear at -20 over its loudest 50 ms, as on the listening page.
	MASTER = 1,
	-- At most this many one-shots at once per bank: 2D (the player's own and the interface) and 3D (the world).
	VOICES_2D = 8,
	VOICES_3D = 10,
	-- A world sound plays at full level within this many studs and fades to nothing at its effect's reach.
	ROLLOFF_MIN = 8,
	-- Takes of frequent effects (4 or more takes) are also nudged up to this many semitones either way, at random.
	JITTER_SEMITONES = 0.5,
	-- How fast a loop eases to the level it's asked for, per second. Within LOOP_SETTLED of it (a thousandth of full
	-- level, far less than can be heard) it's given it, so a loop holding steady stops changing and nothing is
	-- written to its Sound.
	LOOP_EASE = 8,
	LOOP_SETTLED = 0.001,
	-- A bank's voices are destroyed once none has played for VOICE_IDLE seconds, and a loop's Sound once it has been
	-- silent for LOOP_IDLE (the _TIGHT ones while memory is tight, Quality.tight), looked at every IDLE_CHECK seconds:
	-- a bank is decoded whole into memory while any Sound has it, about 63 KB a second of audio, and freed when none has.
	VOICE_IDLE = 60,
	VOICE_IDLE_TIGHT = 15,
	LOOP_IDLE = 45,
	LOOP_IDLE_TIGHT = 10,
	IDLE_CHECK = 5,
	-- Sounds from above the water, heard with the camera under it: their level, and their top end cut (dB on Roblox's
	-- equaliser's mid and high bands), so a helicopter overhead is a murmur.
	ABOVE_UNDER_GAIN = 0.2,
	ABOVE_UNDER_MID_DB = -12,
	ABOVE_UNDER_HIGH_DB = -30,
	-- The size rule: an effect marked `sized` plays this many semitones away at a shark of `length` studs:
	-- SIZE_SEMITONES - SIZE_PER_DOUBLING * log2(length / SIZE_LENGTH). +4 for a starter lemon shark, 0 at 16.7 studs
	-- (where the recipes are rendered), about -4 for a great white.
	SIZE_SEMITONES = 4,
	SIZE_PER_DOUBLING = 3.7,
	SIZE_LENGTH = 7.9,
	-- The player's own volumes, 0 to 1, until Settings has a Sounds row.
	EFFECTS_VOLUME = 1,
	INTERFACE_VOLUME = 1,
}
