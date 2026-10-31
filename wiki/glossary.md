# Glossary

Use these terms exactly, in code names and in docs. Add new terms here when you introduce them.

| Term | Meaning |
|---|---|
| Calm school (tier A) | A group of fish whose positions are a closed-form function of the school record, each fish's index and server time. Never stepped. |
| Reacting fish (tier B) | A fish promoted out of its school (fleeing, chased) and stepped individually on the server at about 10 Hz. |
| AI predator (tier C) | A server-controlled predator: a jecs entity that decides at 2–5 Hz and steers at 10–20 Hz. |
| School record | id, species, seed, spawn time, path parameters and alive bitmask. Sent once when the school becomes relevant to a player. |
| Promotion | Moving a fish from tier A to tier B. |
| Scatter | A reliable event (school id, start time, origin, seed) after which the server and clients evaluate the same closed-form burst. |
| Record | The 10-byte quantized state of one tier-B or tier-C entity in the state stream. |
| State stream | The unreliable, sequence-numbered buffer packets that carry records. |
| Server time | `workspace:GetServerTimeNow()`. Every timestamp on the wire uses it. |
| Render time (`renderServerTime`) | The server time at which a client drew a target. Sent with a bite claim. |
| Bite claim | Client-to-server message: "I bit target X at render time T". |
| Rewind | Evaluating a target's position at a past server time to validate a claim. |
| Rewind clamp | The maximum rewind allowed for one claim, set per player and per tier. |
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
| Water tier | A client's water quality level, 0–2, picked from its measured frame time. |
| Size tier | One of a shark's 15 size classes, from T (Tiny) to the secret "???", shown on a badge ([size-tiers](systems/size-tiers.md)). Not the same as fish tiers A–C or water tiers. |
| Shared stud tiles | How big sharks keep fixed-size studs: big plates are cut into tile-sized pieces that reuse a few studded tiles in one colour map ([size-tiers](systems/size-tiers.md#studs-decided)). |
| Person | A human that sharks can eat, drawn from a real Roblox avatar ([people](systems/people.md)). Server-side data like a fish; never a player. |
| Golden prey | A rare gold tint of any prey, worth a bonus ([food-chain](systems/food-chain.md)). |
| Eat effect | The burst of blocky red bits on every eat, or bubbles with the Blood setting off ([eating-and-bites](systems/eating-and-bites.md#eat-effect-decided)). |
| Airborne | A shark above the swell's height, `SEA_LEVEL_Y + Swell.height(x, z, t)` ([D15](decisions.md#d15-gameplay-follows-the-swell)): gravity applies and it turns freely like a Rocket League car ([shark-movement](systems/shark-movement.md#airborne-decided)). |
| Water bake-off | The phone test of Terrain water against the mesh surface ([water](systems/water.md#terrain-water-bake-off)). |
| Working title | "Shark Evolution". Not the name the game ships under ([D14](decisions.md#d14-name-and-originality)). |
