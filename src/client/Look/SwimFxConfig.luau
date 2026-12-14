--!strict
-- Spec: wiki/systems/swim-effects.md
-- The numbers behind what a swimming shark leaves in the water (SwimFx). Sizes are for a shark REFERENCE_LENGTH
-- studs long; a longer one's grow as the page says.

return {
	-- A ribbon of fine streaks for the trails (art/fx/swim_streaks.png, painted by tools/swimfx_textures.py and
	-- uploaded 2026-11-12). The water effects' shafts of light, rbxassetid://123905494680428, stood in before it.
	TEXTURE_STREAKS = "rbxassetid://106154564251493",
	-- A 2 x 2 sheet of four wobbling bubbles, played as a flipbook so each changes shape as it rises
	-- (art/fx/swim_bubbles.png, painted by tools/swimfx_textures.py and uploaded 2026-11-12): the large bubbles until
	-- 2026-11-14, and every bubble until the flipbook below is uploaded. (The water effects' own bubble,
	-- rbxassetid://125472469990684, was the small ones until then.)
	TEXTURE_BLOBS = "rbxassetid://116064211395642",
	-- Every bubble's flipbook since 2026-11-14 (the user: "make the bubble texture/flipbook more realistic", then "Look
	-- at the ambient bubbles in this video and their differences"): sixty-four frames in an 8 x 8 sheet of an air
	-- bubble changing shape as it rises, lumpy and uneven, now capped, now stretched, now bulging on one shoulder, with
	-- soft edges glowing in patches and a clear middle (art/fx/bubble_flip.png, painted by tools/bubble_flipbook.py and
	-- uploaded 2026-11-14 at the developer's "upload and install"). Each bubble starts at a frame of its own, so no two
	-- look alike. With "" the wobbling bubbles above stand in for every bubble. In Studio, Workspace's DevBubbleFlip (an
	-- rbxasset:// address from tools/bubble_flipbook.py local) tries another there with nothing uploaded.
	TEXTURE_BUBBLE_FLIP = "rbxassetid://83836041024716",
	-- The water effects' own textures, uploaded long since (prototypes/water-bakeoff's FxTextures): a soft droplet for
	-- the boost's streaks and a cluster of fine droplets for its puffs. (Their ring of lacy foam was a boost's ring
	-- until 2026-11-14.)
	TEXTURE_SPARK = "rbxassetid://81291951520913",
	TEXTURE_SPRAY = "rbxassetid://140713281548533",

	REFERENCE_LENGTH = 8,

	-- Trails: a ribbon of fine streaks off the tip of each tail lobe, pectoral fin and second dorsal fin. The fins named
	-- in TRAIL_SKIP leave none: the first dorsal, in the middle of the back (the user, 2026-11-13: "Remove swim trail
	-- from middle back fin").
	TRAIL_SKIP = { Dorsal = true } :: { [string]: boolean },
	-- How wide a tail lobe's ribbon is, and a fin's, in shark lengths.
	TRAIL_WIDTH = 0.16,
	TRAIL_WIDTH_FIN = 0.11,
	-- How bright its light is: the streaks are thin, and at 1 they hardly showed against bright water.
	TRAIL_BRIGHTNESS = 2.2,
	-- How long a ribbon lasts at the reference length, in seconds: longer by the square root of the shark's length
	-- over the reference, up to TRAIL_LIFE_MAX.
	TRAIL_LIFE = 0.55,
	TRAIL_LIFE_MAX = 1.5,
	-- A shark's trails and emitters are destroyed once it has had no turn for IDLE_KEEP seconds (off screen, drawn at
	-- rest, or one too many for the quality level's fxSharks), longer than its slowest bubble lasts, and made again
	-- the next time it has one.
	IDLE_KEEP = 12,
	-- Where the ribbons come on and how strong they are: faint from TRAIL_FROM of the shark's swimming speed, clear
	-- past TRAIL_DASH of it, and bright from TRAIL_BOOST of its boosting speed. One drops back at TRAIL_BACK of
	-- where it came on, so a speed sitting on a line doesn't flicker.
	TRAIL_FROM = 0.5,
	TRAIL_DASH = 1.2,
	TRAIL_BOOST = 0.8,
	TRAIL_BACK = 0.85,
	-- How see-through a ribbon is at its strongest point, by strength (faint, clear, bright); 1 is invisible. Each lets
	-- half as much show as it did (the user, 2026-11-13: "Make the swim trails 50% more transparent"), from 0.55, 0.3
	-- and 0.08.
	TRAIL_CLEAR = { 0.775, 0.65, 0.54 },
	-- A tip this many studs under the surface or deeper leaves a ribbon; in the air it leaves none.
	TRAIL_DEPTH = 0.3,
	-- A tip that moves this many shark lengths in a frame has been moved, not swum: its ribbon starts afresh.
	TRAIL_JUMP = 0.75,

	-- Bubbles shed by the tail, from BUBBLE_FROM of the shark's swimming speed: one every BUBBLE_SPACING studs
	-- travelled, times the bubbles' size ratio, at most BUBBLE_FRAME_MAX a frame.
	BUBBLE_FROM = 0.7,
	BUBBLE_SPACING = 1.4,
	BUBBLE_FRAME_MAX = 4,
	-- Bubbles come in bands, from specks to huge, each its own emitter (the user, 2026-11-14: "make the ambient bubbles
	-- able to be different sizes", "like ambient bubbles can have larger bubbles or slightly smaller than now, a wide
	-- range", then "looked like the bubbles were flickering different sizes": an emitter's Size is every one of its
	-- bubbles' size at once, and changing it between bubbles had every bubble in the water jump to the newest one; and
	-- "make the bubbles rise at different speeds, just vary more in general"). A bubble goes to a band by the band's
	-- `share`. Within its band its own are its size (`across`, give or take `vary`, studs at the reference length), how
	-- fast and which way it leaves the tail (`speed`, within `spread` degrees of straight back), how long it lasts
	-- (`life`, seconds) and how quickly it changes shape (`fps`, the flipbook's frames a second); the band sets how hard
	-- it rises (`rise`, studs a second each second) and how quickly it slows (`drag`, as the engine has it: half its
	-- speed gone each 1/drag seconds), so the bigger rise faster, as real bubbles do (from about 0.5 to 5 studs a
	-- second), and how much it wobbles (`wobble`).
	BUBBLE_BANDS = {
		{
			share = 0.34,
			across = 0.11,
			vary = 0.05,
			rise = 1,
			drag = 2.8,
			speed = { 0.3, 2.6 },
			spread = 85,
			life = { 0.7, 2.2 },
			wobble = 0.02,
			fps = { 1, 3 },
		},
		{
			share = 0.3,
			across = 0.24,
			vary = 0.09,
			rise = 1.8,
			drag = 2.3,
			speed = { 0.4, 3.2 },
			spread = 70,
			life = { 0.9, 2.4 },
			wobble = 0.06,
			fps = { 2, 5 },
		},
		{
			share = 0.2,
			across = 0.46,
			vary = 0.16,
			rise = 2.7,
			drag = 1.9,
			speed = { 0.4, 3 },
			spread = 60,
			life = { 1.1, 2.6 },
			wobble = 0.12,
			fps = { 3, 7 },
		},
		{
			share = 0.11,
			across = 0.85,
			vary = 0.28,
			rise = 3.6,
			drag = 1.6,
			speed = { 0.3, 2.4 },
			spread = 55,
			life = { 1.4, 2.9 },
			wobble = 0.2,
			fps = { 4, 9 },
		},
		{
			share = 0.05,
			across = 1.45,
			vary = 0.45,
			rise = 4.4,
			drag = 1.3,
			speed = { 0.2, 1.8 },
			spread = 50,
			life = { 1.6, 3.2 },
			wobble = 0.28,
			fps = { 4, 10 },
		},
		-- Giant, and rare: since 2026-11-14 (the user: "Make the possible max size of the ambient bubbles 4x bigger"),
		-- the biggest reach 8.5 studs at the reference length, 4 times the 2.1 the band above tops out at.
		{
			share = 0.02,
			across = 4.8,
			vary = 2.8,
			rise = 4.2,
			drag = 1.2,
			speed = { 0.2, 1.4 },
			spread = 45,
			life = { 1.6, 2.6 },
			wobble = 0.32,
			fps = { 3, 8 },
		},
	},
	-- A bubble is let go only where it has room to rise for BUBBLE_ROOM of its band's longest life, plus half its
	-- width, under the surface; where it hasn't, the biggest smaller band that has is used. By then it's fading out.
	BUBBLE_ROOM = 0.75,
	BUBBLE_GROWTH = 0.6,
	-- How bright the bubbles' light is, so their thin rims show.
	BUBBLE_BRIGHTNESS = 2.6,
	-- The burst's streaks and puffs are lit less: thrown back at a camera close behind, brighter ones went white.
	BURST_BRIGHTNESS = 1.2,

	-- Where a boost starts: a ring of bubbles left standing across the shark's path, spreading out (since 2026-11-14,
	-- the user: "make the rings rings of bubbles"; it was a ring of foam), a burst of streaks and bubbles thrown back
	-- from its tail, and puffs of fine bubbles. Then streaks every SPARK_SPACING shark lengths travelled while it
	-- boosts.
	-- The boost (0 to 1, eased) it must pass, rising, and the seconds before another burst.
	BURST_AT = 0.3,
	BURST_COOLDOWN = 0.9,
	BURST_SPARKS = 16,
	BURST_BUBBLES = 16,
	BURST_PUFFS = 3,
	-- The ring: RING_BUBBLES bubbles (times the quality level's share, at least RING_LEAST) from RING_ARMS points
	-- evenly round it, each point spraying its share out from the ring's middle over RING_ARC degrees either way, so
	-- they join up into a ring that thickens as it spreads, each bubble going out a little faster or slower
	-- (RING_SPREAD of its speed); each its own size, RING_SIZE across give or take RING_VARY (studs at the reference
	-- length); its width across as it appears and as it ends, in shark lengths, how long its bubbles last, and how
	-- quickly they slow as it spreads (RING_DRAG, as the engine has it).
	RING_BUBBLES = 64,
	RING_LEAST = 16,
	RING_ARMS = 8,
	RING_ARC = 24,
	RING_SPREAD = 0.15,
	RING_SIZE = 0.34,
	RING_VARY = 0.22,
	RING_START = 0.3,
	RING_END = 1.25,
	RING_LIFE = { 0.9, 1.3 },
	RING_DRAG = 2.5,
	SPARK_SPACING = 0.45,
	-- And a puff of fine bubbles every PUFF_SPACING lengths.
	PUFF_SPACING = 1.5,
	-- A streak's length in studs at the reference length, and the speeds it's thrown back at (studs a second there).
	SPARK_SIZE = 0.9,
	SPARK_SPEED = { 14, 32 },

	-- A bite lets bubbles go from the jaws: BITE_BUBBLES of them as any of BITE_MOVES starts.
	BITE_MOVES = { "bite", "strike", "slingshot", "spin" },
	BITE_BUBBLES = 6,

	-- A rider breathes out: a few bubbles from its head every BREATH_EVERY seconds (between the two), while its
	-- head is under water.
	BREATH_EVERY = { 3.5, 6.5 },
	BREATH_BUBBLES = { 4, 7 },
	BREATH_SIZE = 0.3,

	-- How often the sea's height over a shark is worked out, in seconds: its tips are judged against that.
	SURFACE_EVERY = 0.1,
}
