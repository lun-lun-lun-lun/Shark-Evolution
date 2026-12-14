--!strict
-- Spec: wiki/systems/people.md
-- Every tunable number for people: whose avatars they wear, how many looks the server builds, how many each client
-- draws, and the animations they play. People live in calm schools like fish (FishConfig: swimmer, diver,
-- beach-walker, beach-idler, and mermaids and sirens, since every humanoid is an avatar); this is only how they look.

local PeopleConfig = {
	-- The server builds up to TEMPLATES looks: first the friends of the players in the server (FRIENDS_PER_PLAYER
	-- each), then FAMOUS accounts to top up, one web call every LOAD_GAP seconds. Each person wears look
	-- 1 + hash32(seed, index) % TEMPLATES, or the default look until that one has loaded.
	TEMPLATES = 16,
	FRIENDS_PER_PLAYER = 12,
	LOAD_GAP = 0.25,
	-- Well-known Roblox staff and developers, by username (looked up as the server starts; one that fails is
	-- skipped). Add or remove names freely: no names are ever shown over people.
	FAMOUS = {
		"Roblox",
		"builderman",
		"Shedletsky",
		"Telamon",
		"Stickmasterluke",
		"Merely",
		"asimo3089",
		"badcc",
		"loleris",
		"Quenty",
		"Coeptus",
		"Seranok",
	},

	-- Each client draws the MAX_DRAWN nearest people within DRAW_RADIUS studs of the camera, from a pool per look.
	MAX_DRAWN = 16,
	DRAW_RADIUS = 220,
	-- A person who goes out of range leaves its avatar as a spare, out of the world, for the next one of its look. At
	-- most POOL_SPARE spares are kept in all, and one nothing has worn for FishConfig.POOL_IDLE seconds is destroyed
	-- (POOL_IDLE_TIGHT while memory is tight): each is a whole Roblox character.
	POOL_SPARE = 6,
	-- People on the beach stand on the ground under them, found by a ray every GROUND_CHECK seconds.
	GROUND_CHECK = 0.25,
	-- Its animation plays only while a person could be on screen: one the camera can't see has it stopped until it's
	-- seen again, at every quality level. And on a weak device (STILL_RADIUS by quality level, 0 to 3) so has one
	-- further than that many studs from the camera, STILL_HYSTERESIS further before it stops, so one at the line
	-- doesn't stop and start. Stopped, not paused: a paused track is still worked out and its rig posed every frame,
	-- and one left paused would be frozen mid-stride. A stopped one stands, floats or glides in its rest pose, eased
	-- to and from it over STILL_FADE seconds while it's in view.
	STILL_RADIUS = { [0] = 100, [1] = 100, [2] = math.huge, [3] = math.huge },
	STILL_HYSTERESIS = 10,
	STILL_FADE = 0.3,

	-- Roblox's own default animations, by rig.
	ANIMATIONS = {
		R15 = {
			walk = "rbxassetid://507777826",
			idle = "rbxassetid://507766388",
			swim = "rbxassetid://507784897",
			tread = "rbxassetid://507785072", -- swim idle
		},
		R6 = {
			walk = "rbxassetid://180426354",
			idle = "rbxassetid://180435571",
			swim = "rbxassetid://180426354",
			tread = "rbxassetid://180435571",
		},
	} :: { [string]: { [string]: string } },
}

return PeopleConfig
