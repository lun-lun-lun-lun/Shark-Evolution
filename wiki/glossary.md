# Glossary

Use these terms exactly, in code names and in docs. Add new terms here when you introduce them.

| Term | Meaning |
|---|---|
| Calm school (tier A) | A group of fish whose positions are a closed-form function of the school record, each fish's index and server time. Never stepped. |
| Reacting fish (tier B) | A fish promoted out of its school (fleeing, chased) and stepped individually on the server at about 10 Hz. |
| AI predator (tier C) | A server-controlled predator: a jecs entity that decides at 2–5 Hz and steers at 10–20 Hz. |
| School record | id, species, seed, spawn time, path parameters and alive bitmask. Sent once when the school becomes relevant to a player. |
| Promotion | Moving a fish from tier A to tier B. |
| Scatter | A reliable event (school id, start time, origin, seed, distance; `FishScatter`) after which the server and clients evaluate the same closed-form burst: the school's fish dart away from a shark and come back. |
| Temper | How a species takes a shark (`FishConfig.TEMPERS`): it flees (its school scatters), fights (it charges and bites the shark that bit it), or carries on. |
| Grip | Something with hold of a shark (`EnemyGrip`): a creature fighting back or a hunter, its mouth on the shark's body for a bite's time, before a piece of the shark comes away. |
| Throw share | How much one of two joined at a bite throws the other about: mass^(2/3) × power each (`Tug.throwShare`). |
| Record | The 10-byte quantized state of one tier-B or tier-C entity in the state stream. |
| State stream | The unreliable, sequence-numbered buffer packets that carry records. |
| Server time | `workspace:GetServerTimeNow()`. Every timestamp on the wire uses it. |
| Render time (`renderServerTime`) | The server time at which a client drew a target. Sent with a bite claim. |
| Thing | Something that breaks ([destruction](systems/destruction.md)): a Model with a `Break` attribute naming its kind, holding the parts it's built from, with an id and a record on the server. |
| Piece | A group of a thing's parts that comes off together, one bit of the thing's u32 masks: standing, loose (knocked off and there to eat) or gone. Not a chunk, which is a creature's. |
| Batch | One hit's loose pieces: the hit's time, point and velocity, and a seed, from which every side works out where each piece is (`Break.pieceAt`). |
| Impact | A crash's strength: the shark's body volume × its speed squared (`Break.impact`). A kind's `tough` is the impact that breaks a whole one. |
| Wreck | What a vehicle becomes when a crash takes a piece off it ([destruction](systems/destruction.md#vehicles-proposed)): out of its school, a thing lying where it was hit, its pieces its build's chunks. |
| Crash claim | Client-to-server message (`BreakClaim`, kind `RAM`): "my nose met thing X at time T, here, going this way this fast". |
| Body | The unseen, solid copy of a vehicle's drawn part that a client keeps where each vehicle near its own shark is, so the shark is stopped by it and can land on it ([destruction](systems/destruction.md#solid-vehicles-decided)). The server has none. |
| Push claim | Client-to-server message (`BreakClaim`, kind `PUSH`): "I'm against vehicle X, swimming this way this fast". |
| Shove | A calm-school fish moved off its place, easing back by a closed form everyone evaluates alike (`FishPush`): what a push becomes ([fish-simulation](systems/fish-simulation.md#shoves-proposed)). |
| Walk | Looking up each fish's own box in the world along a path, a scatter or a shove before it's given, so nothing that's never stepped goes through the map ([fish-simulation](systems/fish-simulation.md#out-of-the-world-decided)). |
| Bite claim | Client-to-server message: "I bit target X at render time T, with my shark here". |
| Rewind | Evaluating a target's position at a past server time to validate a claim. |
| Rewind clamp | The maximum rewind allowed for one claim: `CLAIM_MAX_AGE` for fish and hunters, a short ceiling planned for PvP. |
| Interest (relevancy) | The set of grid cells, and the entities in them, that a player receives. |
| Cell | One cell of the interest grid (128–256 studs across). |
| Hysteresis band | The extra distance (20–40 studs) an entity must move past the interest radius before it stops being relevant. Prevents flicker at the edge. |
| Priority accumulator | Per-player priority that grows every tick until something is sent, so nothing starves (Gaffer On Games). |
| Interpolation buffer | How far behind server time a client draws streamed entities: about 3 send intervals. |
| Error offset | A visual offset that hides a correction (for example at promotion) and decays every frame. |
| Leaky bucket | A budget that refills at a fixed rate and is spent by actions; used for speed checks and eats per second. |
| Pull-back | A server correction that returns a client-owned shark to its last valid position. |
| RTT | Round-trip time between a client and the server. |
| Data ping | Latency including queueing. It rises above network ping when a link is saturated. |
| p95, p99 | The 95th and 99th percentile of a measurement, such as frame time. Budgets are set on p95. |
| Dry ocean | The world has no Terrain water; the underwater look and swimming are our own. |
| Sea level | `SEA_LEVEL_Y`, the sea's mean height. The swell moves the surface around it. |
| Swell | The sea's big waves: a function of position and server time that gameplay treats as the sea surface ([D15](decisions.md#d15-gameplay-follows-the-swell)), drawn by surface bones near the camera. |
| Splash ring | A flat particle that grows and fades where something crosses the surface. |
| Ripple | A ring wave that a big splash adds to the swell bones at water tier 2. |
| Water tier | A client's water quality level, 0–2. The quality level picks it. |
| Quality level | How much a client draws and animates, 0 to 3, picked from the frame rate it holds ([rendering](systems/rendering.md#quality-levels-built-2026-11-09)). Cosmetic only. |
| Governor | What picks the quality level: it goes down when the device can't hold its frame rate, tries the next level up after a while, and gives a device the levels don't help (one held to 30 frames a second, say) its looks back. |
| Frame probe | Times each system's share of every frame on the device, when Workspace's `PerfProbe` is on ([testing-and-performance](systems/testing-and-performance.md#the-frame-probe-built-2026-11-09)). |
| Bot shark | A stand-in player shark the server simulates, so one client can be loaded as a full server would load it. Studio and test places only. |
| Size tier | One of a shark's 13 size classes, from S (Small) to the secret "???", shown on a badge ([size-tiers](systems/size-tiers.md)). Not the same as fish tiers A–C or water tiers. |
| Shared stud tiles | How big sharks keep fixed-size studs: big plates are cut into tile-sized pieces that reuse a few studded tiles in one colour map ([size-tiers](systems/size-tiers.md#studs-decided)). |
| Person | A human that sharks can eat, drawn from a real Roblox avatar ([people](systems/people.md)). Server-side data like a fish; never a player. |
| Size category | Where prey stands next to a shark, in steps of the size ladder, from its class and real size. It decides how it's eaten: whole, a fight, or less and less ([eating-and-bites](systems/eating-and-bites.md#size-categories-proposed)). |
| Fight | A shark holding prey in its own category or above, tearing bites off it while each drags the other. |
| Tug | The drag between a shark and what's in its jaws, by who's stronger and faster ([eating-and-bites](systems/eating-and-bites.md#the-tug-proposed)). |
| Tow | The tug when the prey wins: it goes its own way, with the shark on its bite point. |
| Nick | A bite on something too big to hold, which takes a sliver and bounces off. |
| Bitten creature | A creature out of its school with a record of what's left of it: its body as chunks, its path and who holds it. Also a wound on the server. |
| Chunk | A piece of a creature's skin and flesh that comes away in a bite, on its own bone (`S01`…). About 12 on most models ([sections-and-skeletons](systems/sections-and-skeletons.md)). |
| Ring bone | One of the bones along a carcass's skeleton (`R01`…), which it bends on. |
| Parts mesh | A species' second mesh, `<name>_parts`, drawn while it's bitten: its chunks over its skeleton. |
| Golden prey | A rare gold tint of any prey, worth a bonus ([food-chain](systems/food-chain.md)). |
| Eat effect | The burst of blocky red bits on every eat, or bubbles with the Blood setting off ([eating-and-bites](systems/eating-and-bites.md#eat-effect-decided)). |
| Airborne | A shark above the swell's height, `SEA_LEVEL_Y + Swell.height(x, z, t)` ([D15](decisions.md#d15-gameplay-follows-the-swell)): gravity applies and it turns freely like a Rocket League car ([shark-movement](systems/shark-movement.md#airborne-decided)). |
| Water bake-off | The phone test of Terrain water against the mesh surface ([water](systems/water.md#terrain-water-bake-off)). |
| Working title | "Shark Evolution". Not the name the game ships under ([D14](decisions.md#d14-name-and-originality)). |
| Biome | One region of the map with its own ground, life and underwater look (`MapLooks.BIOMES`), read from a 32-stud grid. |
| Look | One record of Atmosphere, grade and ambient settings: the above-water look, or one biome's underwater look. |
| Terrace | A level step of the map's terrain. Steps grow away from the sea surface: 1 stud on beaches, up to 64 in the abyss. |
| The Edge | The map's border band, where the floor falls away to -2,000 and the look turns near black. |
| Landmark | Something players steer by. The ones that break the surface keep a LevelOfDetail stand-in past the streaming radius. |
| Stud glass | The UI's style: dark see-through panels, thin outlines in the biome's tint, white line icons and the stud as a recurring shape. After Subnautica 2. |
| Fin Tag | The research tag on the shark's fin that holds every menu: Evolve, Field Guide, Map, Goals, Settings. |
| Calm fade | The HUD fading to 35% after 6 s with nothing happening, and coming back on any event. |
| Target lock | The corner brackets round the one prey that Bite would hit. |
| Threat arrow | A red triangle at the screen's centre ring pointing at a hunter off screen. |
| ree | An engine emulator that runs the game's Luau with no Studio, on a virtual clock ([offline-tools](systems/offline-tools.md)). |
| rur | An offline renderer for Roblox UI ([offline-tools](systems/offline-tools.md)). |
| ror | An offline renderer for Roblox 3D that also estimates draw calls ([offline-tools](systems/offline-tools.md)). |
| Harness | A ModuleScript that drives a ree run: it starts the game's modules and plays the part of what ree doesn't have. |
