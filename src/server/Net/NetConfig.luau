--!strict
-- Spec: wiki/systems/networking.md (Channel 1: Blink events)
-- The limits NetGuard holds every client packet to before Blink decodes it. Blink sends all of a client's events
-- from one frame as one packet, so a packet may hold several. Named as in the page's Constants table.

export type Limit = {
	rate: number, -- events a second a player may send
	burst: number, -- and in one go
	studio: boolean?, -- allowed only in Studio
}

local NetConfig = {
	-- No legal packet is longer: a frame's worth of claims (the client claims at most 20 at once) is about 580 bytes.
	MAX_PACKET = 1024,

	-- Every client-to-server event in net.blink, with its bucket. A packet that holds an event missing here, or more
	-- of one than its bucket has, is dropped whole.
	LIMITS = {
		RequestReset = { rate = 2, burst = 4 },
		-- Suction and bites (15 a second at most, the eat bucket), with room to spare. The burst holds all a client saves up
		-- through the longest stall a claim outlives: 170, from EatConfig's CLAIM_MAX_AGE × EATS_PER_SECOND + EAT_BURST (a
		-- spec holds these together). A claim dropped here gets no answer, and its fish would stay hidden.
		EatClaim = { rate = 40, burst = 200 },
		-- Crashes and loose pieces eaten (destruction): 5 and 15 a second at most, BreakConfig's two buckets, with room
		-- to spare, and a burst that holds what a client saves up through the longest stall a claim outlives: 230, from
		-- CLAIM_MAX_AGE × (RAMS_PER_SECOND + PIECES_PER_SECOND) + RAM_BURST + PIECE_BURST (a spec holds these together).
		-- A client sends at most BreakConfig.CLAIMS_PER_FRAME in one frame, so a frame's packet stays under MAX_PACKET
		-- with a full frame of eat claims beside them.
		BreakClaim = { rate = 40, burst = 260 },
		DevShark = { rate = 10, burst = 10, studio = true },
		DevTeleport = { rate = 10, burst = 10, studio = true },
		DevEat = { rate = 10, burst = 10, studio = true },
		DevSpawn = { rate = 10, burst = 10, studio = true },
	} :: { [string]: Limit },

	-- Every this many dropped packets from one player, warn in the output.
	WARN_EVERY = 20,
	-- A player's NetDropped attribute, which shows the count of their dropped packets, is written no more often than
	-- every this many seconds: a change to an attribute goes to every client, and a flood drops hundreds a second.
	TELL_EVERY = 1,
}

return NetConfig
