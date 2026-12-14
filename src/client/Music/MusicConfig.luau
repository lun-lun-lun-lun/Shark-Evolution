--!strict
-- Spec: wiki/systems/music.md
-- The music's tunable numbers. Each song's own numbers (its grid, chords, sting regions, and the three states' layer
-- levels) are in src/shared/Music/MusicBank.luau, generated from prototypes/music.

return {
	-- Loudness. The sound effects were judged with the music 4 dB under its render (prototypes/sfx/bite_test.py's
	-- MUSIC_GAIN_DB), so the game plays it there: a tear sits about 1.5 LU over fight music.
	MASTER = 0.63,

	-- States. A hunter within CLOSE_RANGE studs of the shark is `close` (no more than HunterConfig.SPAWN_HIDE, so a
	-- spawn never raises the music); within its charge range (HunterConfig.CHARGE_RANGE times your length plus its own),
	-- or in a fight, is `charge`. A raised state holds STATE_HOLD seconds after what raised it has gone.
	CLOSE_RANGE = 120,
	STATE_HOLD = 1.5,
	-- How often the state, the place under the camera, the shark's tier and the song's own loop are looked at, in
	-- seconds. Every change they lead to waits for the song's grid anyway (a slot, a beat, the sting grid), so this
	-- only has to be short next to a beat. The fades themselves run every frame while a layer is moving.
	LOOK = 0.1,

	-- Fades, as time constants (a layer is 90% of the way after 2.3 of them). A rise starts on the song's next slot,
	-- a fall on its next beat. The user (2026-11-07): rising should "fade in a bit. Faster than when you go down".
	RISE = 0.5,
	FALL = 1.2,
	SONG_FADE = 3, -- seconds for the old song to fade out (in a straight line) when the place changes
	SONG_IN = 1, -- the new song's layers coming in
	RETURN = 1.5, -- back to `swim` after a death or leaving the sea, or a rest

	-- Stings. A death cuts the layers on the next slot and holds the quiet DIE_HOLD seconds; leaving the sea drains
	-- them on the sting grid and holds LEAVE_HOLD. A tier chime is quiet on purpose; over louder music it gets a little
	-- help.
	DIE_CUT = 0.05,
	DIE_HOLD = 7,
	LEAVE_CUT = 0.35,
	LEAVE_HOLD = 8,
	TIER_GAIN = { swim = 1, close = 1.3, charge = 1.8 } :: { [string]: number },
	LEAD = 0.02, -- seconds of warning before the next grid point counts as next

	-- Rests. After PASSES times round a song's loop in `swim`, the calm layer fades out (REST_FADE as a time constant,
	-- near silence in about 8 s) and the music rests REST seconds, unless the state rises or the place changes. 0
	-- passes turns rests off.
	PASSES = 3,
	REST = { 60, 120 },
	REST_FADE = 3.5,

	-- Which song where: by the biome under the camera (the map's MapData), Moonlit Sea at night in place of the day
	-- songs it replaces. With no map, DEFAULT_SONG.
	SONG_BY_BIOME = {
		lagoon = "open-water",
		shelf = "open-water",
		edge = "open-water",
		flats = "open-water",
		land = "open-water",
		south = "open-water",
		reef = "rainbow-reef",
		kelp = "kelpwood",
		drop = "the-abyss",
		abyss = "the-abyss",
		sunken = "drowned-district",
		wrecks = "drowned-district",
		volcano = "brimstud",
	} :: { [string]: string },
	DEFAULT_SONG = "open-water",
	NIGHT_SONG = "moonlit-sea",
	NIGHT_REPLACES = { ["open-water"] = true, ["rainbow-reef"] = true, kelpwood = true } :: { [string]: boolean },
	NIGHT = { 18.5, 5.5 }, -- Lighting.ClockTime: night from the first, until the second
	BIOME_EVERY = 0.5, -- seconds between looks at the biome under the camera
	-- Another place's song isn't loaded until the camera has been over that place for SONG_SETTLE seconds, nor while it
	-- couldn't start anyway (a chase, the quiet after a death): a song is four files, a minute of stereo each, and a
	-- shark swimming along the line between two places, or chased across one, would hold two songs for as long as it did.
	SONG_SETTLE = 3,
}
