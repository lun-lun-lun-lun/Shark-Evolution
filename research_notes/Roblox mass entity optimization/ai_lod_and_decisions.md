# Making hundreds to thousands of AI agents think cheaply: AI LOD, decision architectures, flocking at scale and spawn directors

Scope note: these notes go past the 2026-10-30 tech-stack report (`reports/Roblox shark game mobile tech stack.md`). That report already covers closed-form calm schools, the bit32-hash rule, the Scatter event, the 6–7 topological neighbour cap (Ballerini et al.), Gaffer's priority accumulator, the 128–256-stud interest grid, the 5 µs-per-fish estimate and Parallel Luau worker counts. None of that is repeated here. Project facts come from `wiki/systems/fish-simulation.md` and `wiki/systems/hunters.md`. One discrepancy: the brief says hunters step at 10 Hz, but `hunters.md` documents `HZ` 15 (steps and stream packets), `MAX_TOTAL` 20, `MAX_PER_SHARK` 1→4 by heat, and spawning 170–230 studs away, preferring a 60° cone behind the shark, with no shark within `SPAWN_HIDE` 120 studs.

## 1. AI level of detail in shipped games: thinking that scales with distance and visibility, simulation bubbles, cheap off-screen simulation, and promotion/demotion without pops

### Takeaway
Shipped crowds use three or four detail tiers, picked by distance and visibility. Each tier has its own per-agent cost, and the top tier has a hard **count cap**: Assassin's Creed Unity allowed at most 40 fully autonomous NPCs within 12 m, and Unreal Mass gives every LOD level a maximum entity count. Population exists only inside a bubble around the players (Left 4 Dead's Active Area Set). Outside it, the population is stored as plain counts. Budgeted, importance-based LOD selection (the LOD Trader) beats fixed distance thresholds for both frame rate and noticeable pops, and costs only about 57 µs a frame.

### Cited Findings
- **Assassin's Creed Unity (Ubisoft Montreal, GDC 2015, François Cournoyer, "Massive Crowd on Assassin's Creed Unity: AI Recycling").** The talk presents an AI level-of-detail technique for "thousands" of replicated, persistent, interactive NPCs. It also describes a pooling system that swaps low-res NPCs for high-res ones without the player noticing — [GDC Vault](https://gdcvault.com/play/1022141/Massive-Crowd-on-Assassin-s); [Game Developer preview](https://www.gamedeveloper.com/programming/get-coding-advice-from-insomniac-riot-and-ubisoft-at-gdc-2015)
- AC Unity tiers, as reported from the talk:
  - **Low-res bulk** (40 m and beyond): only basic reactive AI, about 2,000 polys (1,700 elsewhere in the same article), 11 bones, no Havok, collisions only push agents aside, movement along predetermined navmesh paths, under 25 µs CPU each.
  - **Puppet bulk** (12–40 m): autonomous with limited features, under 150 µs.
  - **Autonomous** (within 12 m): full features, up to ~20,000 polys and ~300 bones, 500 µs–5 ms, **capped at 40**.

  The previous AnvilNext system managed at most 100 NPCs, about 20 of them dialogue-capable and about 4 citizen-level NPCs near the player. The new system's average CPU cost was about 1/100 of the old one's. "Shepherd" NPCs carry the AI data and lead nearby crowds, and the LOD applies to AI logic, not just rendering — [GAME Watch (Japanese), 2015-03-07](https://game.watch.impress.co.jp/docs/news/20150307_691715.html)
- Ubisoft publicly claimed AC Unity "can support crowds of 30,000" (headline of a pre-release marketing interview, not a technical figure) — [GameSpot](https://www.gamespot.com/articles/assassins-creed-unity-can-support-crowds-of-30-000/1100-6421542/)
- Players later noticed AC Unity's tier swaps: NPC LOD models change in plain view, and a community mod targets the NPC LOD issues — [DSOGaming](https://www.dsogaming.com/videotrailer-news/after-7-whole-years-assassins-creed-unity-remains-a-visually-impressive-pc-game/)
- **Hitman: Absolution (IO Interactive, GDC 2012, Kasper Fauerby, "Crowds in Hitman").** Crowds of up to 1,200 characters ran at 30 fps on PS3/360-generation consoles — [GDC Vault](https://gdcvault.com/play/1016443/Crowds-in-Hitman); [MCV](https://mcvuk.com/?p=99805). A GDC Europe 2012 listing gives "as many as 500 onscreen characters", which conflicts with or measures something different from the 1,200 figure — [Game Developer](https://www.gamedeveloper.com/business/gdc-europe-2012-adds-i-hitman-i-bigpoint-breakdancing-talks)
- **Left 4 Dead (Valve, Michael Booth, "The AI Systems of Left 4 Dead", 2009).** The Active Area Set (AAS) is the set of navigation areas around the survivor team. The AI Director creates and destroys population as the AAS moves, which "allows for hundreds of enemies using a small set of reused entities".
  - Wandering infected are stored as a simple count N per area, rolled at map start from escape-route length and desired density.
  - When an area enters the AAS, N infected are created. When it leaves (or a pending mob needs members), its wanderers are deleted and N goes back up.
  - N is zeroed when the area becomes visible to any survivor, and during the Director's Relax mode.
  — [Valve PDF](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)
- **The LOD Trader (Ben Sunshine-Hill, Game AI Pro 1, ch. 14).**
  - **Approach:** LOD choice is framed as minimising the probability that the player notices a "break in realism" (BIR) under a CPU budget. Probabilities are kept as x = −log(1−p), so independent risks add.
  - **Three BIR kinds:** unrealistic state (needs observability and attention); fundamental discontinuity, such as a character vanishing round a corner or frozen while the player was away (needs memory and return time); and unrealistic long-term behaviour (needs attention, memory and duration).
  - **Observability:** Oᵢ = min(screen pixels / p_sat, 1), with p_sat set to the screen size of a fully visible character 4 m away. The attention decay used gives a 95% falloff in 1.5 s, and return time is modelled with a Weibull hazard, k ≈ 0.8.
  - **The trader:** a greedy trade loop. It buys upgrades by realism gained per unit of cost until over budget, then sells the cheapest downgrades until back under, using priority queues and a lazy "expansion queue".
  - **Results:** it ran in **57 µs a frame (0.17% of the target frame)**, with 500 kB of transition data plus **48 bytes per entity**. It held frame rate in the most crowded scenes and ran most characters at top LOD in sparse areas. In a blinded study, viewers noticed BIRs less often than with distance-based LOD.

  — [Game AI Pro PDF](http://www.gameaipro.com/GameAIPro/GameAIPro_Chapter14_Phenomenal_AI_Level-of-Detail_Control_with_the_LOD_Trader.pdf)
- The same chapter lists common AI LOD "hacks": cheaper locomotion and avoidance beyond about 10 m, lower update rates when out of view, and deleting characters that are far away. It also notes that AI, unlike graphics, has no natural cap on cost when NPCs cluster near the player — [Game AI Pro PDF](http://www.gameaipro.com/GameAIPro/GameAIPro_Chapter14_Phenomenal_AI_Level-of-Detail_Control_with_the_LOD_Trader.pdf)
- **Unreal Engine Mass (Epic, used for the City Sample / Matrix Awakens).**
  - LOD levels are High, Medium, Low and Off. Each has its own distances **and a maximum entity count**, and an optional significance value runs from 0.0 (High) to 3.0 (Off).
  - Representation LOD can use different distances inside and outside the camera frustum. Simulation LOD groups same-LOD entities into chunks and supports a variable update frequency. Replication LOD is computed **per entity per connected client**.
  - At each LOD, the representation picks a high-res Actor, a low-res Actor, an instanced static mesh or nothing, and recycles pooled Actors.
  - StateTree only configures entity data. Processors do the work, and payload-free "signals" wake entities that have something to do.

  — [Epic docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-mass-gameplay-in-unreal-engine)
- The Matrix Awakens demo is reported to run 35,000 simulated MetaHuman pedestrians on Mass — [80.lv](https://80.lv/articles/city-sample-from-the-matrix-demo-released-for-ue5)
- **Project Highrise (SomaSim, Game AI Pro 3, ch. 34, Robert Zubek).** The target was 1,000 NPCs at 60 fps on a desktop PC, simulated all the time rather than culled, because NPCs drive the economy. The team's conclusion: the value of a detailed NPC model is inversely proportional to the number of NPCs, so raise the level of abstraction as counts grow — [Game AI Pro PDF](http://www.gameaipro.com/GameAIPro3/GameAIPro3_Chapter34_1000_NPCs_at_60_FPS.pdf)
- **Kingdom Come: Deliverance 1 and 2 (Warhorse).** A GDC session, "Supporting Thousands of NPCs in Kingdom Come: Deliverance and KCD II", says the team added new AI-simulation LOD techniques while keeping the scripting interface "as unaware of the LODs as possible" — [GDC schedule (via search snippet; page returned 403)](https://schedule.gdconf.com/session/supporting-thousands-of-npcs-in-kingdom-come-deliverance-kingdom-come-deliverance-ii/915120). A 2018 Czech slide deck by the AI programmer reportedly gives ~600 concurrently active NPCs with jobs, homes and daily cycles, a 60 fps (~17 ms) frame and ~5 GB console memory as the constraints, and about 50 NPCs at full detail. **Unverified:** the PDF link now redirects, and these figures come only from a search-engine summary — [slides URL](https://www.karlin.mff.cuni.cz/mffseminar/prezentace_smrcek.pdf)
- **Academic AI LOD (Wißner, Kistler and André, Augsburg).** Configuration uses discrete distance thresholds d0–d5 plus an "invisibleAdd" value added to an entity's LOD when it is not visible — [Augsburg PDF](https://opus.bibliothek.uni-augsburg.de/opus4/frontdoor/deliver/index/docId/46028/file/46028.pdf). O'Halloran (Trinity College Dublin, 2016) built a multi-tier simulation-LOD system for persistently simulated NPCs — [TCD dissertation](https://publications.scss.tcd.ie/theses/diss/2016/TCD-SCSS-DISSERTATION-2016-055.pdf)

### Inferences
- **Cap each tier by count, not just distance.** AC Unity (40 autonomous) and Unreal Mass (a maximum count per LOD) both bound the expensive tier no matter how many agents crowd in. For Shark Evolution:
  - Tier C already has `MAX_TOTAL` 20 hunters. NPC sharks that hunt should share one global tier-C cap, or have their own.
  - Tier B needs a hard slot count, e.g. the 600 the wiki's estimate uses, filled by priority. Nearest-first or "being chased" first works, like the client's `MAX_DRAWN` 450 insertion sort.
  - When the slots are full, new disturbances fall back to the closed-form Scatter burst, which costs nothing per fish.
- **The tier-A design is L4D's "count per area", taken further.** A calm school is a seed plus an alive bitmask. The Active Area Set maps onto the union of the sharks' interest radii (about 200 studs, matching the fog). Promotion to B or C should only happen inside it. Respawn should, like L4D, wait until no shark can see the spot; the wiki's "no shark within 60 studs" rule is the same idea.
- **AC Unity's per-tier costs set a ratio, not an absolute.** Native console code gave roughly 25 µs : 150 µs : 0.5–5 ms, a 20–200× span. Luau (interpreted on iPhones, native on servers) will have different absolute numbers. Still, the shape suggests tier A should cost close to nothing, tier B about 1/10 of tier C, and tier C be capped hard.
- **A light LOD Trader fits tier-B slots.** Score each candidate fish by criticality (near a shark × in front of that shark's camera × being chased) divided by cost, and fill slots greedily under a per-frame µs budget instead of fixed radii. The trader's own measured overhead (57 µs, 48 B/entity) is small next to a 3 ms budget. The server has no camera, but each client camera follows its own shark, so "within fog range and inside a cone ahead of the shark" is a usable stand-in for observability, playing the role of Wißner's "invisibleAdd".
- **Demotion is the pop risk, more than promotion.** A fish leaving tier B is the LOD Trader's "fundamental discontinuity" case. It can be handled in three ways:
  - **Homing:** let the fish steer back toward its own slot on the school's closed-form path, and demote it only once it is within a small error, decaying any remaining offset as the wiki already plans for promotion.
  - **Out of sight:** demote it only when it is outside every shark's interest radius.
  - **Forgotten:** if it fled far and no shark has observed it for several seconds (the memory and return-time idea), clear its bit and let it respawn with its school later.

  Use separate promote and demote radii (hysteresis) so a fish at the edge doesn't flip back and forth.
- **Keep three LODs separate, as Mass does:** server simulation tier (A/B/C), per-client replication rate (the wiki's 10–20 Hz near, 2–5 Hz far), and client representation (pooled anchored meshes). One fish can be tier B on the server, far-rate for one player and not drawn for another.

### Gaps
- Hitman: Absolution's LOD scheme. The slide PDF (twvideo01.ubm-us.net, GDC 2012) returned 403, so tier counts, rates and costs are unknown.
- No primary sources were found for GTA V's population budgets, Watch Dogs 1's crowd LOD, Total War's unit AI LOD or Planet Zoo's animal AI. The GDC postmortem "Developing Systemic Crowd Events" turned out to be about AC Unity, not Watch Dogs ([GDC Vault](https://gdcvault.com/play/1022211/Postmortem-Developing-Systemic-Crowd-Events)). Watch Dogs 2's crowd talk (GDC 2017, Roxanne Blouin-Payer) exists, but its content was not retrieved ([Game Developer](https://gamedeveloper.com/design/video-how-i-watch-dogs-2-i-created-a-reactive-crowd-of-npcs)).
- Kingdom Come's figures (600 active, ~50 at full detail) are unverified.
- Unreal Mass gives no default LOD distances, tick intervals or per-level counts in its overview doc, and no City Sample LOD settings were found.
- The AC Unity article doesn't say whether "500 µs–5 ms" is per NPC or per group, or whether costs are per frame.
- Mark Brockington's "Level-of-Detail AI for a Large Role-Playing Game" (AI Game Programming Wisdom, 2002; BioWare) was not checked.

## 2. Decision architectures and their per-agent cost: FSMs, behaviour trees, utility AI, GOAP/HTN, separate decide and steer rates, event-driven vs polled perception, staggered updates, per-frame AI budgets

### Takeaway
At scale, the cheapest decision is the one you don't re-make. Highrise ran 1,000 NPCs open-loop, re-deciding only when an action queue emptied. Event queues make waiting agents cost nothing. Time-slicing smooths spikes but doesn't lower the average. Planners can be cheap when plans are cached and spaces are small, but stereotyped scripts or FSMs won for large populations. For a few smart predators, a small FSM or utility selector running to completion at a low tick, plus interrupts for urgent events, is the proven shape.

### Cited Findings
- **Project Highrise (1,000 NPCs at 60 fps).**
  - **Planner first:** they first built a propositional planner with bit-vector preconditions and postconditions, so precondition checks are bitwise ops. Plan caching kept planning rare, since only "a handful of distinct plans" were ever created and then reused.
  - **Scripts instead:** they dropped the planner, for authoring rather than speed reasons, in favour of time-of-day daily scripts. They also removed hunger and tiredness models, because hidden internal state made whole populations behave inexplicably.
  - **Open-loop actions:** actions go into a queue and run open-loop. The world is checked only when the queue is empty or an action detects a failure, and because selection is cheap, on failure they just start over.
  - **Smaller search space:** pathfinding was cut from 15,000 grid cells to about 100 nodes and 400 edges using floor plates plus connectors.

  — [Game AI Pro 3 ch. 34](http://www.gameaipro.com/GameAIPro3/GameAIPro3_Chapter34_1000_NPCs_at_60_FPS.pdf)
- **Event-based simulation (Rez Graham, Game AI Pro Online 2021).**
  - Per-frame `Update()` loops cost O(n) even when most objects are only counting down a timer.
  - A time-sliced loop with a 2 ms slice spreads work out, but "time-slicing reduces spikes; it doesn't improve overall framerate". It can also starve objects and make durations inconsistent.
  - The alternative: compute when each future event will happen and push it onto a min-heap. Each frame, pop only the events that are due, so cost scales with events, not agents.

  — [Game AI Pro PDF](http://www.gameaipro.com/GameAIProOnlineEdition2021/GameAIProOnlineEdition2021_Chapter02_Efficient_Event_Based_Simulations.pdf)
- **Behaviour Selection Algorithms overview (Dawe et al., Game AI Pro 1, ch. 4).** Behaviour-tree behaviours are stateless, which can cause oscillation (a fleeing citizen stops fleeing and walks straight back into the fight). HTN search size is controlled by method conditions that prune whole branches, and by partial plans that defer expensive calculations to execution. Utility architectures suit "economic" decision layers with many priority axes — [Game AI Pro PDF](http://www.gameaipro.com/GameAIPro/GameAIPro_Chapter04_Behavior_Selection_Algorithms.pdf)
- **Networked FPS AI (Jakatdar, Game AI Pro 3, ch. 10).** A server-authoritative behaviour tree keeps a simple tree reactive to high-priority events through "interrupts". A blackboard holds the world knowledge, with update functions for derived values — [Game AI Pro PDF](http://www.gameaipro.com/GameAIPro3/GameAIPro3_Chapter10_A_Reactive_AI_Architecture_for_Networked_First-Person_Shooter_Games.pdf)
- **Killzone 3 multiplayer bots (Guerrilla, Game AI Pro 1, ch. 29).** A three-layer hierarchy per team: a commander that runs the game mode and assigns squads, squads, and individual bots using HTN planners. Orders flow down (attack area, defend area, escort, regroup) and reports flow up (done, or about to fail). Individuals stay autonomous inside their orders — [Game AI Pro PDF](http://www.gameaipro.com/GameAIPro/GameAIPro_Chapter29_Hierarchical_AI_for_Multiplayer_Bots_in_Killzone_3.pdf)
- **Left 4 Dead** uses "reactive path following" for every actor (cheap path plus local avoidance), and climbing is algorithmic, using a technique similar to local obstacle avoidance — [Valve PDF](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)
- **Planners and utility.** Shipped NPC planning tends to produce many short plans over small search spaces (Conway, Higley and Jacopin, "GOAP: Ten years old and no fear!", GDC 2015, as cited in the Highrise chapter) — [Game AI Pro 3 ch. 34](http://www.gameaipro.com/GameAIPro3/GameAIPro3_Chapter34_1000_NPCs_at_60_FPS.pdf). Game AI Pro also has utility chapters, including Dragon Age: Inquisition's Behavior Decision System and Mike Lewis on considerations — [index](http://www.gameaipro.com/); these were not read in depth.
- **Throttled ticking in middleware.** NPBehave uses separate clocks to throttle trees for far-away AI ([GitHub example](https://github.com/meniku/NPBehave/blob/master/Examples/Scripts/NPBehaveExampleClockThrottling.cs)), and Behavior Designer offers "every frame" or "every N seconds" ticking ([Opsive docs](https://opsive.com/support/documentation/behavior-designer/behavior-manager/)).
- **Spreading one decision over frames adds latency.** Unity staff confirmed that Unity's Behavior Graph runs each child of a sequence on successive frames, which delays reactions, and said they were changing it to do as much as possible in one frame — [Unity Discussions](https://discussions.unity.com/t/slow-update-rate-in-the-behavior-graph/1585238)
- **Roblox practice (DevForum, 2018–2019).**
  - Update NPCs in random order so they don't all reach waypoints on the same frame.
  - Climbing-state Humanoids raycast constantly looking for ladders.
  - One poster argues for batches of 30–50 NPCs per script; another for a single server and a single client script.

  These are opinions, not benchmarks — [DevForum](https://devforum.roblox.com/t/supporting-a-large-amount-of-ai/171487)

### Inferences
- **Tier B (reacting fish) needs no decision architecture.** Its behaviour can be reflexes decided once, at promotion: flee direction from the threat's gradient, scatter seed, panic duration. It then runs open-loop, Highrise-style, until an event re-triggers it: the threat closes within X, the fish is cornered against the seabed or surface, or the panic timer expires. That keeps per-fish cost to steering plus a neighbour query.
- **Use an event heap for everything time-based.** Respawns (`RESPAWN_TIME` 40–55 s), hunter `LIFETIME` 150 s and `LEAVE_TIME` 8 s, scatter end times, panic timers and NPC-shark cooldowns should be scheduled events, not per-tick countdowns. Cost then scales with events due, not with ~5,200 creatures or ~790 schools.
- **Time-slicing needs a fixed budget and a correct `dt`.** Stepping tier B at about 10 Hz across Heartbeat frames is right for p95 spikes, as the earlier report says. It only helps if the average fits, and each fish's `dt` must be its own elapsed time since its last step, not the frame's, or slices drift. Rez Graham's starvation warning applies when the budget overruns: rotate the start index, or the tail of the array never runs.
- **Tier C (2–5 Hz decide, 10–20 Hz steer).**
  - **Decide:** a small FSM (stalk/charge/retreat/leave, as hunters already do) or a utility selector over 4–6 options (hunt, flee, fight, wander, school) is the right cost class. At 20 agents and 5 Hz that's only 100 decisions a second; the per-decision cost is dominated by perception (raycasts, neighbour queries), not by the selector.
  - **Interrupts:** add them (bitten, a bigger shark within flee range, target lost) so a slow decide tick still reacts within one steer tick.
  - **Run to completion:** never spread one decision over several ticks. At 2–5 Hz, a 3-step sequence spread across ticks would add 0.6–1.5 s of latency.
- **A school "commander" saves per-fish thinking, Killzone-style.** One school-level brain, at 1–2 Hz or event-driven, can pick the school's response (bait-ball, split, flee to depth) and hand each promoted fish a cheap order, like AC Unity's "shepherds". Only the fish nearest the shark need individual steering.
- **Stagger by agent id.** For the 15 Hz hunters and future tier-C agents, decide on frame `(id + frame) % k == 0` rather than all at once. This is the Roblox "random order" advice made deterministic, and it spreads raycasts evenly.

### Gaps
- No shipped-game source in this research gives a millisecond budget for AI perception, or specific decide and steer rates (e.g. "BT ticks at 5 Hz"); the Killzone 3 chapter text has no update frequencies.
- No measured per-agent costs were found for behaviour trees vs utility vs GOAP in any engine, let alone Luau.
- Cost of Roblox raycasts and `GetPartBoundsInRadius`/spatial queries per call on live servers: not found. Needs MicroProfiler measurement.
- The Guild Wars 2 talk "Building a Better Centaur: AI at Massive Scale" (Mike Lewis and Dave Mark, GDC 2015) is listed, but no content or numbers were retrieved — [GDC Vault](https://www.gdcvault.com/play/1021848/)

## 3. Flocking and swarms at scale: neighbour caps, spatial hashing, school-level vs per-fish AI, flow fields, potential/influence fields for predator avoidance, scatter/flee, closed-form motion

### Takeaway
Neighbour search, not the steering maths, is the dominant runtime cost of flocking. Shipped systems bound it with spatial hashing or loose trees and small neighbour radii, and replace per-agent pathfinding with one shared field (flow fields, panic fields, fluid grids) whose cost is independent of agent count. For predator avoidance with few threats, grid-free influence (a sum of falloff functions over nearby threats) is cheaper and more precise than a 3D grid.

### Cited Findings
- **Craig Reynolds, "Big Fast Crowds on PS3" (Sony, 2006).** About 10,000 individuals at 60 fps on PS3 using spatial hashing mapped to the Cell's SPUs ([AAAI AIIDE 2006 listing](https://aaai.org/?p=40805)). The paper's abstract says simple crowds of up to 15,000 at 60 fps ([ACM record via Unpaywall](https://unpaywall.org/10.1145%2F1183316.1183333); also [GDC 2006 "Crowd Simulation on PS3"](https://gdcvault.com/play/1013476/Crowd-Simulation-on)). The two sources give different figures.
- **Fieldrunners 2 (mobile tower defense, Game AI Pro 1, ch. 24, Graham Pentheny).**
  - **Scale:** "thousands" of units on mobile at interactive frame rates.
  - **Flow fields:** one per unique destination set (at most 3 per map), generated by a full Dijkstra flood and sampled with bilinear interpolation. Path cost is constant with respect to unit count.
  - **Steering:** units are boids with a **prioritised, truncated sum** of five forces (flow following, obstacle avoidance, separation, alignment, cohesion). Forces are added in priority order until a per-unit maximum force is reached, and the rest are ignored. Separation is scaled by the neighbour's kinetic energy relative to the unit's, so small units yield to big ones.
  - **Cost:** the "largest runtime performance issue" was building neighbour lists, cut with a loose quadtree. Large neighbour radii hurt, and squared magnitudes avoided square roots.

  — [Game AI Pro PDF](http://www.gameaipro.com/GameAIPro/GameAIPro_Chapter24_Efficient_Crowd_Simulation_for_Mobile_Games.pdf)
- **Hitman: Absolution panic fields.** A Hacker News commenter says Absolution used vector fields for its crowds ([HN](https://news.ycombinator.com/item?id=8060982)). Unofficial talk notes describe "panic fields": a 2D grid whose cells hold directions to the nearest exit, so a thousand NPCs don't each run a navigation query when they all head for a couple of exits ([unofficial notes, Google Docs](https://docs.google.com/document/d/1FFjnTGEEn9MuyIRpqSn3BoA2-rmFCWRG/export?format=pdf)). Treat these with caution.
- **Planet Coaster (Frontier).** Programmers reportedly used a fluid-dynamics approach instead of pathfinding to raise the number of fully simulated guests. The crowd grid has a fixed size divided into cells, so scan time stays constant as the park grows — [Frontier crowd audio blog (search excerpt)](https://www.frontier.co.uk/node/763); [Edge via PressReader](https://www.pressreader.com/australia/edge/20160915/282544427753277)
- **ABZÛ (Giant Squid, 2016).**
  - The programmers simplified each fish's animation, which Wikipedia credits with a tenfold rise in on-screen fish — [Wikipedia](https://en.wikipedia.org/wiki/Abz%C3%BB)
  - The creative director credits Unreal's rendering for schools of "tens of thousands of fish" — [Unreal Engine interview](https://www.unrealengine.com/developer-interviews/get-to-know-the-ocean-in-journey-like-diving-adventure-abzu)
  - Audio was reportedly driven by school-level parameters (density and overall school speed, about four sound files) rather than per fish — [Audiokinetic, "ABZÛ – The 10,000 Fish Game Audio Challenge" (page 403; via search excerpt)](https://www.audiokinetic.com/en/blog/abzu_game_audio)
  - A secondary write-up says ABZÛ used an enhanced boids variant with fish kept about 1 m apart — [Medium (secondary)](https://medium.com/fragmentblog/simulating-flocking-with-the-boids-algorithm-92aef51b9e00)
- **Grid-free influence maps (Mike Lewis, ArenaNet, Game AI Pro 2, ch. 29, "Escaping the Grid").**
  - **Grids:** grid influence maps cost memory quadratic in resolution, and propagation touches the 8+ neighbours per cell, so "hundreds of cells" per update.
  - **Grid-free:** treating each influence source as a point with a differentiable falloff, and summing falloffs at query time, makes memory linear in the number of sources and resolution unlimited. Queries become O(n) in sources, which a spatial partition (a k-d tree range query) cuts back down.
  - **Gradients:** because falloffs are differentiable, the gradient can be computed analytically for steering.

  — [Game AI Pro PDF](http://www.gameaipro.com/GameAIPro2/GameAIPro2_Chapter29_Escaping_the_Grid_Infinite-Resolution_Influence_Mapping.pdf). A GDC preview says Guild Wars 2 combined a modular AI system with an influence-map engine to "field large numbers" of creatures in an online game — [GDC news](https://gdconf.com/news/learn_to_make_games_smarter_at)
- **Roblox boids.** A DevForum boids module lists spatial-grid partitioning, a network replicator and Parallel Luau, but publishes no timings — [DevForum](https://devforum.roblox.com/t/roblox-boids-implementation/4204884). The DevForum custom-NPC thread points to flow fields (FastFlow) for swarms, recomputing paths less often, and skipping pathfinding when a straight path is clear — [DevForum](https://devforum.roblox.com/t/performance-tips-network-bandwidth-client-framerate-etc-for-custom-npc-replication/4202236)

### Inferences
- **Budget the neighbour query, not the boid maths.** Fieldrunners 2 confirms neighbour lists dominate.
  - Use one uniform hash rebuilt once per tier-B step: integer cell keys and preallocated arrays, with no tables made per step. Make cells about the neighbour radius, so a query reads 27 cells in 3D, or 9 if fish keep to a thin depth band.
  - Stop after 6–7 neighbours (the cap already decided), and skip alignment and cohesion entirely during a scatter's first burst, when fish should diverge.
- **Use a truncated priority sum for fleeing fish.** Order: flee (the gradient of threat influence), then surface/seabed/obstacle avoidance, then separation, then alignment/cohesion, under a maximum-force budget. This stops a fish being pulled back into a shark by cohesion. Fieldrunners' mass-scaled separation fits a food chain directly: smaller fish yield to larger ones.
- **Get predator avoidance from grid-free influence, not a grid.** The ocean is 3D and up to about 8,192 studs across, so even a coarse 3D grid costs far more memory than the few dozen threats in it (≤20 players plus ≤20 hunters plus active NPC sharks).
  - Each threat is a point source with a falloff radius scaled by its size class relative to the prey.
  - A fleeing fish sums the threats in neighbouring hash cells and steers down the analytic gradient.
  - The same function gives tier-A schools a cheap "should I scatter?" test, evaluated per school, not per fish.
- **Give each school one brain, ABZÛ-style.** One school-level state (calm, alarmed, bait-ball, fleeing) with school-level parameters (density, speed, threat direction) can drive audio and VFX and choose which fish get promoted. Per-fish cost is then spent only where a shark is close enough to tell individual fish apart.
- **Closed form stays the default.** The Scatter burst evaluated from `{schoolId, startTime, origin, seed}` is the "flow field" of this game: a shared function, constant cost per fish, and identical on every client. Stepped boids should only be the visible top tier.

### Gaps
- No primary source on ABZÛ's fish AI: no programmer talk was found, and the exact fish count and how behaviour was simplified are unknown.
- No Roblox/Luau benchmark of boids neighbour queries (µs per fish) on live servers or phones was found.
- Measured costs of flow fields versus influence fields in 3D water were not found. Most sources are 2D ground crowds.
- Hitman's grid cell size and field update rate are unknown (slides inaccessible).

## 4. Director and spawn systems that keep the active AI count small: Left 4 Dead's AI Director, Subnautica streaming, threat/pressure spawning in survival and shark games, caps on simultaneous agents

### Takeaway
Directors keep the active count small by spawning only inside the bubble around the players, in places the players can't see, mostly behind them. They modulate pressure with a per-player intensity value that builds, peaks, fades and relaxes. L4D's published numbers (mobs of 20–30 every 90–180 s, 75% from behind, 3–5 s sustain, 30–45 s relax) are a concrete template. Shark games use a threat meter that escalates hunter waves. That's the same mechanism this project's `heat`-driven hunters already use.

### Cited Findings
- **Left 4 Dead's AI Director (Valve, 2009).**
  - **Population mix:** "structured unpredictability" superposes population functions: wanderers (high frequency), mobs of **20–30** commons (medium), special infected (medium), bosses (low) and item caches.
  - **Mobs:** spawn every **90–180 s on Normal** at a random spot behind the team, and a Boomer's vomit forces one. Mob size grows from a minimum to a maximum over time, so frequent mobs stay balanced.
  - **Where:** specials spawn in AAS areas not visible to survivors, suited to their class (Boomers ahead, Smokers above). Spawns are chosen at or behind the team's flow distance, and **75% of mobs come from behind**.
  - **Intensity:** each survivor's intensity rises with damage taken, being incapacitated or pulled off a ledge, and nearby infected deaths (inversely with distance). It decays toward zero, but not while infected are actively engaging.
  - **Pacing:** the Director tracks the maximum of the four survivors. **Build Up** runs a full threat population until intensity crosses the peak. **Sustain Peak** holds it **3–5 s** more. **Peak Fade** drops to a minimal population and waits for a natural break. **Relax** holds the minimum for **30–45 s**, or until the team has travelled far enough.
  - **Minimal population:** no wanderers until the team is calm, no mobs and no new specials. Boss encounters ignore the pacing.

  — [Valve PDF](https://steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf)
- **Pacing in procedural levels.** Warframe has a Game AI Pro chapter on managing pacing in procedural levels (Daniel Brewer), not read here — [index](http://www.gameaipro.com/)
- **Maneater (Tripwire, 2020; a shark game; technique-level only).** The director said rising infamy sends local bounty hunters to search for the player, escalating from small skiffs to the coast guard ([SciFi.radio interview, 2019](https://scifi.radio/2019/07/29/talking-maneater-with-bill-munk/)). A preview compared the waves to GTA's police ([MediaStinger](https://mediastinger.com/maneater-gameplay-revealed-at-e3-2019-we-get-a-closer-look-at-the-shark-pg-with-the-devs-from-tripwire-interactive/)). Guides describe a threat meter that fills with kills and then sends hunters out, with ten infamy levels each capped by a named boss ([GosuNoob](https://www.gosunoob.com/guides/maneater-infamy-rank-threat-level-how-to-increase/); [GameWatcher](https://www.gamewatcher.com/maneater-threat-infamy-rank)). Reviewers found filling the meter repetitive ([Wikipedia summary of reception](https://en.wikipedia.org/wiki/Maneater_(video_game)))
- **Days Gone (Sony Bend).** A GDC 2018 talk covered the "Freak-O-System" open-world AI and how its units interact ([GDC](https://gdconf.com/news/study-ai-freak-o-system-sonys-days-gone-gdc-2018)). A press session faced a "300-freaker strong horde", which is an anecdote, not an engine cap ([Game Informer](https://www.gameinformer.com/b/features/archive/2018/05/16/days-gones-horde-vs-game-informer.aspx?amp))
- **Subnautica (Unknown Worlds).** World data covers 4096 × 3200 × 4096 m, in **batches 160 m on a side**. Each batch holds 5×5×5 octrees of 32 m, at 1 m voxels — [Unknown Worlds, "Terrain data format"](https://unknownworlds.com/news/terrain-data-format). The third-party Nitrox multiplayer mod describes cells that load and unload by player proximity, with entities synced only in visible cells (a mod's sync layer, not official engine docs) — [Nitrox docs](https://www.mintlify.com/Papela/Nitrox-Cracked-Mod/features/synchronization)
- **Roblox (2024).** One developer keeps 900+ standing Humanoid NPCs on a large map by showing only nearby ones, re-checking distances every 12 frames. Others suggest despawning NPCs left idle for 15–30 minutes — [DevForum](https://devforum.roblox.com/t/are-humanoids-laggy/2979226)

### Inferences
- **The hunters already follow L4D's spawn rules.** They appear 170–230 studs out (past the fog), preferably in a 60° cone behind the shark, with no shark within 120 studs. That matches L4D's "behind and not visible" rule. With 10–20 players, "not visible" must hold for every shark, not just the target, as it already does.
- **One director should own all predators.** Hunters and future NPC sharks that hunt should share one per-player intensity value:
  - **Rises with:** bites taken, health lost (growth is health here) and near misses.
  - **Decays:** toward zero, but not while a predator is engaging.
  - **Phases:** build up, sustain a few seconds, fade, then a relax period during which no new predators target that player.

  This caps simultaneous tier-C agents by design and gives players on bad networks breathing room. Bosses or giants can bypass it, as L4D's bosses do.
- **Escalate heat by type, not count.** The existing `heat` → `MAX_PER_SHARK` 1→4 scale is Maneater's threat meter in technique terms. Escalating the hunter's type rather than its number keeps the tier-C count, bandwidth (hunters already cost ≤3.2 KB/s per player) and server time flat while pressure rises. Reviewers' complaint suggests varying the pattern so it doesn't feel like a grind.
- **NPC sharks should be director-spawned, not resident.** "NPC sharks of every size that hunt, flee and fight" should be tier-A calm schools while unobserved, promoted to tier C only inside a player's bubble and only within the director's budget. Promotion slots should go first to sharks the player can see or that are near the player's size class (most relevant to the food chain).
- **Use L4D's count bookkeeping for NPC sharks that leave.** When one leaves every bubble, demote it back to a calm-school record, not delete it. This is "add it back to the area's N", which keeps the ocean's population persistent without simulating it.

### Gaps
- Subnautica's creature spawning, leashing and despawn rules were not found from any official source. Player-forum claims (only small creatures respawn; living creatures don't despawn) are anecdotal and conflicting.
- No sourced data was found on active-agent caps for Days Gone, World War Z or Dying Light.
- No published caps or spawn rules for other shark games were found beyond Maneater's player-facing behaviour.

## 5. Multiplayer specifics: who runs the AI, keeping AI fair and responsive under 150–300 ms, and Roblox NPC experience

### Takeaway
Gameplay-relevant AI runs on the server. Clients get compact state (position plus state and animation indices) and pick the same animation from shared tables, so what a player sees matches what the server judges. On Roblox, Humanoid NPCs start hurting the server at roughly 60–200 agents (anecdotes from 2018–2024), while Humanoid-free, custom-replicated NPCs reach hundreds to a few thousand positions at 12–120 KB/s. The deciding factors are the server's per-agent work and bandwidth, both of which a buffer-based design controls.

### Cited Findings
- **Networked FPS AI (Game AI Pro 3, ch. 10).**
  - The server is authoritative for position, orientation and gameplay logic, and clients interpolate between snapshots at 60 fps.
  - For AI animation, the server sends only the animation-state-machine state index plus the row indices chosen in each animation table (full-body, additive aim and others). The client then picks exactly the same animations without a blackboard of its own.
  - If client and server poses differ, players see hits on the client that the server rejects, "we will have to make sure that this never happens".

  — [Game AI Pro PDF](http://www.gameaipro.com/GameAIPro3/GameAIPro3_Chapter10_A_Reactive_AI_Architecture_for_Networked_First-Person_Shooter_Games.pdf)
- **Unreal Mass** computes replication LOD per entity per client to set relevancy and cut bandwidth — [Epic docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-mass-gameplay-in-unreal-engine)
- **Roblox Humanoid NPC limits (DevForum, anecdotes).**
  - **2018–2019:** lag began at 80–100 Humanoid AIs for one developer, and another called 200+ Humanoid NPCs a "dead" server. A 2019 laptop test of 250 moving NPCs went from ~27 fps to ~35 fps with 13 Humanoid states disabled. The same posters advise disabling the Climb state (constant ladder raycasts) and NPC-to-NPC collisions — [DevForum, "Supporting a large amount of AI"](https://devforum.roblox.com/t/supporting-a-large-amount-of-ai/171487)
  - **2024:** a 1,024-NPC test turned "really bad on the server" at 150–200 NPCs while the client was "relatively fine". Another developer saw server lag at 60–130. Advice was to disable out-of-range Humanoids on the server, and the thread notes that tower-defense games use custom humanoids and networking at scale. No Roblox staff replied — [DevForum, "Are Humanoids laggy?"](https://devforum.roblox.com/t/are-humanoids-laggy/2979226)
- **Roblox Humanoid-free NPCs (2018).** One developer ran 175 NPCs without trouble: each AI on the server was an anchored 1×1×1 part moved by CFrame (still usable with PathfindingService), and clients spawned the models, tweened them to server positions and played animations from a state value. Server owns movement and money; animations are visual only — [DevForum](https://devforum.roblox.com/t/supporting-a-large-amount-of-ai/171487)
- **Roblox custom-replication bandwidth (DevForum, 2025–2026).**
  - **Default replication:** `:MoveTo()` Humanoids cost ~4 KB/s for 5, ~40 KB/s for 75, ~110 KB/s for 200 and ~160 KB/s for 500.
  - **Custom RemoteEvent system:** ~25 KB/s at ~500 positions, peaking at ~120 KB/s at 2,000 positions, sending about every 10 Heartbeats (~6 Hz).
  - **An obby with 500–700 NPCs:** 20 Hz updates at ~0.2-stud and ~10° yaw quantisation came to ~20+ KB/s, cut to ~12 KB/s with delta-of-delta coding. Animation state took 3 bits per NPC. Moving them with `Motor6D.Transform` instead of `BulkMoveTo` dropped script activity from ~20% to ~7%.
  - **Render hysteresis:** draw inside 250 studs, hide beyond 270.

  — [DevForum](https://devforum.roblox.com/t/performance-tips-network-bandwidth-client-framerate-etc-for-custom-npc-replication/4202236)
- **Roblox pathfinding cost.** No official per-call cost for `PathfindingService:ComputeAsync` was found. A DevForum thread reports server frame time climbing with ~250–300 pathfinding NPCs but doesn't isolate pathfinding as the cause. Community advice is to recompute on a staggered schedule and share targets — [DevForum (search excerpt)](https://devforum.roblox.com/t/how-to-optimize-npcs/3166282)

### Inferences
- **Who runs what.** The server runs everything that touches eating, growth or damage: tier B and C positions, predator decisions and bites on players. Clients may run purely cosmetic AI locally and differently per client: idle wiggles, birds wheeling, fish turning away from the camera, and the drawn spread inside a school. These are like the obby's animation state and Highrise's "flavour" and need no replication. Rule of thumb: if two players could disagree about it without either noticing or losing anything, it's client-side.
- **Replicate decisions as indices, not results.** Add a u8 behaviour/animation-state index to the tier-B/C record (the wiki's ~10 B record has room as a flag byte, or replace an angle byte for tier C). Clients pick the animation, expression and VFX from shared tables, as in Jakatdar's design, so a predator's lunge is visible on every client exactly when the server starts it.
- **Telegraph predator attacks to stay fair under latency.** A client sees a hunter `INTERP_DELAY` 0.2 s behind server time, and the server sees a 300 ms player's shark about 150 ms late. A predator's attack therefore needs a visible wind-up at least as long as interpolation delay plus half the round trip (about 0.35–0.5 s at the target ranges) before its damage check. The server should check the bite against the player's shark position history, the mirror of how players' bites are rewound, with a capped window. Otherwise players on bad networks take hits they never saw coming.
- **Don't rely on Roblox's own NPC machinery.** Humanoid limits observed on Roblox (60–200) sit far below this game's ~5,200 creatures, which confirms the no-Humanoid rule for fish and sharks. People keep Humanoids only on the client, capped and anchored, as the wiki already says. The custom systems above (500–2,000 NPCs at 12–120 KB/s) are what the planned quantised-buffer design already improves on, because it encodes once per tick and avoids per-NPC RemoteEvent fires.
- **Steer predators without PathfindingService.** It should stay out of the tier-C hot path: the ocean is open 3D water, there's no published per-call cost, and the community reports frame growth at 250–300 agents. Use steering with forward rays (as hunters already do: 4 Hz look-ahead rays, 2 Hz floor checks), and grid-free threat and attraction fields. Run a coarse precomputed graph or flow field only around reefs and caves, if those are ever needed.

### Gaps
- No Roblox staff or official numbers were found on server NPC counts, Humanoid cost or PathfindingService cost. All Roblox figures here are developer anecdotes, mostly without frame-time measurements.
- No sources were found on AI fairness techniques under latency in shipped PvE games (e.g. attack wind-ups tuned to RTT). The wind-up rule above is an inference.
- How Luau per-agent costs compare with the console C++ costs quoted (AC Unity, LOD Trader) is unknown and must be measured with the MicroProfiler on live servers and on a low-end phone, as `AGENTS.md` requires for performance claims.
