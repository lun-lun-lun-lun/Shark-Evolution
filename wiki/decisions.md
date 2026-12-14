# Decisions

The choices that other work depends on. Every session follows these until an entry is changed.

- **Change a decision:** edit its entry (status, date, new choice, reason), then add a line to [CHANGELOG.md](CHANGELOG.md). Do this before changing the code that depends on it.
- **Add a decision:** append the next number and add it to the table.
- **Never delete an entry.** Mark it `superseded by Dn` instead.

The evidence for D1–D14 is in the [2026-10-30 tech stack report](../reports/Roblox%20shark%20game%20mobile%20tech%20stack.md); its sources are in `research_notes/`.

| ID | Topic | Status |
|---|---|---|
| [D1](#d1-toolchain) | Toolchain | active |
| [D2](#d2-packages) | Packages | active |
| [D3](#d3-luau-type-checking) | Luau type checking | active |
| [D4](#d4-movement-authority) | Movement authority | active |
| [D5](#d5-networking) | Networking | active |
| [D6](#d6-fish-model-and-ecs-scope) | Fish model and ECS scope | active |
| [D7](#d7-bite-and-eat-validation) | Bite and eat validation | active |
| [D8](#d8-world-rendering) | World rendering | active |
| [D9](#d9-fish-and-shark-rendering) | Fish and shark rendering, animation | active |
| [D10](#d10-player-data-and-purchases) | Player data and purchases | active |
| [D11](#d11-input-and-ui) | Input and UI | active |
| [D12](#d12-testing-and-delivery) | Testing and delivery | active |
| [D13](#d13-performance-budgets-and-first-milestone) | Performance budgets and first milestone | active |
| [D14](#d14-name-and-originality) | Name and originality | active |
| [D15](#d15-gameplay-follows-the-swell) | Gameplay follows the swell | active |
| [D16](#d16-size-categories-fights-and-carcasses) | Size categories, fights and carcasses | active |
| [D17](#d17-riders) | Riders | active |
| [D18](#d18-quality-levels-from-the-frame-rate) | Quality levels from the frame rate | active |

## D1. Toolchain

- **Status:** active, 2026-10-30
- **Decision:** Rokit 1.2.0 manages every tool, pinned in `rokit.toml`:

  ```toml
  [tools]
  rojo = "rojo-rbx/rojo@7.7.1"
  wally = "UpliftGames/wally@0.3.2"
  lune = "lune-org/lune@0.11.1"
  rodeo = "rodeo-rbx/rodeo@1.5.1"
  blink = "1Axen/blink@0.18.9"
  luau-lsp = "JohnnyMorganz/luau-lsp@1.70.1"
  stylua = "JohnnyMorganz/StyLua@2.6.0"
  selene = "Kampfkarren/selene@0.32.0"
  asphalt = "jackTabsCode/asphalt@2.0.2"
  ree = "Anime-Vanguards/roblox-engine-emulator@0.1.0"
  ror = "Anime-Vanguards/roblox-object-renderer@0.1.0"
  rur-native = "Anime-Vanguards/roblox-ui-renderer@0.1.0"
  ```

  Keep the Rojo Studio plugin on the same version as the CLI. No Aftman and no second tool manifest. Don't use Roblox's Script Sync on anything Rojo manages.
- **Why:** Rokit is the community standard and reads Aftman and Foreman manifests; Aftman is archived. Rojo 7.7.1 fixes Windows `\\?\` path bugs. Lune 0.11 fixes `CFrame.lookAt`, `lookAlong` and `CFrame.new(pos, lookAt)` rotations that aren't purely about the Y axis, which headless tests of a pitching, rolling shark depend on. Blink 0.18.9 stops NaN values passing range checks. Script Sync only syncs scripts, treats Studio as the source of truth and produces no sourcemap.
- **Revisit when:** Wally 0.4 is stable, Blink 1.0 ships (see D5), or a tool ships a fix we need.
- **The offline tools (2026-11-10):** ree, ror and rur-native joined `rokit.toml` at 0.1.0, their first releases with binaries, and Rokit installed all three (the developer's yes to those downloads). They're GPL development tools: nothing of theirs goes into the game. Sessions need our own build of ree as well, which Rokit can't install ([offline-tools](systems/offline-tools.md#whats-installed-measured-2026-11-10-pc)).
- **Status of `rokit.toml` (2026-11-01):** it exists and pins every tool above except rodeo and Asphalt. Rokit installed rojo, wally, lune, blink, luau-lsp, stylua and selene at these versions. It wouldn't install Asphalt until someone marks it trusted (`rokit add jackTabsCode/asphalt`, which asks), and rodeo wasn't tried. Neither is needed yet; add each to `rokit.toml` when it is.

## D2. Packages

- **Status:** active, 2026-10-30
- **Decision:** these Wally 0.3.2 packages:

  | Package | Wally id | Realm | Use |
  |---|---|---|---|
  | jecs | `ukendio/jecs@0.11.0` | shared | Sharks, predators, pickups. Not the fish swarm (D6). |
  | ProfileStore | `lm-loleris/profilestore@1.0.3` | server | Player data (D10) |
  | vide | `centau/vide@0.4.1` | shared | Menus (D11) |
  | TopbarPlus | `1foreverhd/topbarplus@3.5.0` | shared | Topbar icons |
  | LemonSignal | `data-oriented-house/lemonsignal@2.0.0` | shared | Signals |
  | Trove | `sleitnick/trove@1.8.0` | shared | Cleanup |
  | t | `osyrisrblx/t@3.1.1` | shared | Runtime type checks |
  | Jest Roblox | `roblox/jest@3.20.1` | dev | Engine-context tests (D12) |
  | Planck (optional) | `yetanotherclown/planck@0.2.0` | shared | System scheduling, if needed |
  | Charm and charm-sync (optional) | `littensy/charm@0.11.1`, `littensy/charm-sync@0.4.1` | shared | Syncing profile state to clients |

  Not used: Lyra (no release since July 2025, so staying means maintaining a fork), crunchyroll (no bone support, inactive since December 2025), red-blox utilities (archived March 2025), React-lua and Fusion (no releases since 2024), replecs (doesn't fit constantly shifting relevancy), Matter (inactive), pesde (the key packages aren't on it).
- **Why:** these are the maintained options in late 2026. See the report's library sections.
- **Revisit when:** Planck 0.3 is stable (it has sat at release candidate 2 since May 2026), or jecs releases its main-branch archetype fix. At scaffold time, confirm `lm-loleris/profilestore` is the official upload (ProfileStore issue #21 asks).

## D3. Luau type checking

- **Status:** active, 2026-10-30
- **Decision:** `--!strict` in every file, with zero type errors before committing. Trial the new type solver from day one: set `Workspace.UseNewLuauTypeSolver = Enabled` in Studio, turn it on in luau-lsp and use it in CI. Fall back to the old solver only if generic-heavy ECS types produce too many false errors, and record that here.
- **Why:** strict projects stay on the old solver unless they opt in, and Roblox guarantees the old solver only "through 2026".
- **Revisit when:** Roblox announces the old solver's end date or makes the new solver the default for strict mode.

## D4. Movement authority

- **Status:** active, 2026-10-30; checks lean toward bad connections 2026-11-06
- **Decision:** each client owns its shark's physics through network ownership. The server validates movement (3D speed budget, NaN checks, no shark-to-shark collisions) and pulls violators back; it never simulates players. Roblox Server Authority is not used yet. The swim step is a pure function, so it can be adopted later. Details: [shark-movement](systems/shark-movement.md).
- **The checks lean toward honest players on bad connections,** over catching cheats, until release (2026-11-06, the user: "game hasnt released yet. more worried about people with bad internet"). A wrong pull-back stops a shark dead, and many Roblox players are on bad connections. Details: [shark-movement](systems/shark-movement.md#server-checks-decided).
- **Why:** Server Authority (generally available since 2026-07-09) supports a mover-driven swimmer on paper. But an open report (2026-07-29, reproduced 2026-08-18) shows input delay growing with each added player at 100+ ms ping, until play becomes unplayable at about four players. Staff put client resimulation at about 6.25× normal load at 100 ms, and testers report stutter above about 40 studs/s. Fully custom prediction (SMASH, Chickynoid) is the most complex option, and SMASH missed its server budget with it.
- **Revisit when:** the high-ping input-delay bug is verifiably fixed AND a multi-device test at 150–300 ms round trip passes with a realistic player count.
- **Our own collisions in place of the engine's were weighed and not taken up for speed** (2026-11-10, the user: "Would custom physics and collisions be more performant?", then "Test the performance vs roblox"). On a PC in Studio the whole physics step is 0.15 to 0.46 ms of a 6 to 7 ms frame and 20 sharks' boxes about 0.06 ms of it, so there's little to win. Our own tests for spheres, boxes and slopes ran 2 to 6 times as fast as Roblox's queries compiled and up to 2 times slower interpreted, a few microseconds either way ([the bench](../prototypes/collision-bench/README.md), [the measurements](systems/testing-and-performance.md)). Reasons other than speed still stand: data that isn't Instances steering round terrain, the same step on server, client and offline, and the server checking a shark against walls. Bites are already our own sphere tests (`Growth.reachesSphere`). Nothing was measured on a phone.

## D5. Networking

- **Status:** active, 2026-10-30; built 2026-11-02
- **Decision:**
  - Typed low-rate events (bites, eats, spawns, growth) go through Blink 0.18.9. A byte-length check and a per-player rate check run before decoding.
  - Continuous fish and predator state is one hand-written stream of 10-byte quantized records over an UnreliableRemoteEvent: at most 950 B per packet, sequence-numbered, 10–20 Hz near a player and 2–5 Hz farther out, filtered by an interest grid.
  - No acknowledged delta snapshots, no custom codec generator, no 60 Hz streams.
  - Per-client ceiling 32 KiB/s; typical 10,000–20,000 B/s.
  - Built (2026-11-02): every typed event is a Blink event in `net.blink`, compiled by `tools/blink.py`, which puts `NetGuard`'s size and rate check at the top of the generated server's receive handlers ([networking](systems/networking.md#channel-1-blink-events-reliable)). The plain RemoteEvents used before it (reset from 2026-11-01, and eating's for a few hours on 2026-11-02, when Blink's setup was put off without reason enough) are gone. The hunters' stream is the first on the continuous channel, on its decided record layout ([hunters](systems/hunters.md#network-proposed)).

  Details: [networking](systems/networking.md).
- **Why:** Blink, Zap and ByteNet use about the same bandwidth, and all three have an open oversized-buffer server crash (Blink #45, Zap #219, ByteNet #34), so switching buys no safety. Deltas against acknowledged baselines save little when fish move every tick and baselines are already stale on 300 ms links. The unreliable payload cap has been 1,000 B since 2025-03-12, checked after compression.
- **Revisit when:** Blink 1.0 ships quantized numbers, bit-packing and the oversized-buffer guard, or a time-boxed trial of BlinkBlox (a September 2026 Blink fork with self-reported benchmarks) shows a clear win.
- **Evidence, 2026-11-03 (not yet acted on):** the "encode once" clause's reason (server CPU) didn't hold in the entity benchmark. Under native code, choosing and encoding each player's records was the fastest of five ways for 20 players up to 2,000 streamed entities and level at 5,000, and copying shared whole cells sent 4–30% more records than needed ([networking](systems/networking.md#encode-once-decided), [testing-and-performance](systems/testing-and-performance.md#measurements)). Bytes per packet, not server microseconds, look like the scarce resource. Decide before building the tier-B stream whether to keep the clause, allow exact per-player selection, or use cells small enough to strand little. A PC measurement; a live server is untested.

## D6. Fish model and ECS scope

- **Status:** active, 2026-10-30; interim note 2026-11-02
- **Decision:** three fish tiers: A, calm schools (closed-form, never stepped); B, reacting fish (server arrays, about 10 Hz); C, AI predators (jecs entities). Fish are never server Instances. No stepped flocking that has to match across machines; per-fish randomness comes from `bit32` hashes. The swarm lives in parallel arrays, not the ECS. Details: [fish-simulation](systems/fish-simulation.md).
  - Interim (2026-11-02): the first tier-C predators, the hunters, are a plain array of records in `HunterService`, because there are no Wally packages yet. They move to jecs when it's installed ([hunters](systems/hunters.md)).
- **Why:** server cost then scales with schools, not fish. A closed-form position has no error that builds up between x86 servers and ARM phones, and Roblox's `Random` isn't guaranteed identical across platforms. Keeping NPCs as data and rendering them on clients is the pattern every Roblox game that scaled NPCs converged on (Astro Force, a 10,000-NPC iPhone 8 Plus test, an 800+ unit RTS).
- **Revisit when:** measurements show tier-B cost or fish counts outside the D13 budgets.

## D7. Bite and eat validation

- **Status:** active, 2026-10-30; as-built windows 2026-11-02; revised 2026-11-06, a claim says where the shark was
- **Decision:** a bite is a client claim: `{target, the server time it was seen, where the biter's shark was then and which way it faced}`. The server rewinds the target to that time and judges reach from that place, not from where it has the shark by now:
  - PvE, fish and hunters alike: any claim up to `CLAIM_MAX_AGE` 10 s old, from anywhere within that many seconds at the shark's top speed of where the server has it. This leans on the client on purpose, until release (D4)
  - PvP, not built: a ceiling of about 150–250 ms that favours the victim, since a late claim there wrongs a person

  The first valid claim wins. Every bite is logged (rewind, round trip, result, reason) for tuning. Details: [eating-and-bites](systems/eating-and-bites.md).
  - In the same spirit (2026-11-07): a claim on a fish whose school is scattering is also judged where the fish would have been without the scatter, and one on a bitten creature on the path it was on at the claim's time, so news a client hadn't had yet doesn't cost it a bite.
  - From 2026-10-30 to 2026-11-06 a claim was only `{target, time}`, judged from the server's latest copy of the shark, with windows per player: 0.5 × RTT + 0.1 s, between 0.15 and 0.3 s, for a calm-school fish; RTT + its 0.2 s interpolation delay + 0.1 s, between 0.15 and 0.5 s, for a hunter. Logging isn't built yet. No PvP.
- **Why:** Roblox has no built-in server rewind under any authority model. Measured on 2026-11-06, the first form held up at the 300 ms target but lost whatever was eaten in a stall: 13 of 13 claims with a 1 s stall in Studio, and 15–40% on the worst simulated connection. By the time a late claim lands the server has the shark where it swam to since, and it never saw where the shark was during a stall, so a server-side rewind of the shark can't help (tried, no better). Only the client knows. The user put bad connections before cheaters until release (D4), and the PvE ceiling wrongs no human; the PvP ceiling protects victims.
- **Cost:** a modified client can eat anything within `CLAIM_MAX_AGE` × its top speed of its shark (about 1,000 studs at the start), at no more than the eat bucket's rate. Details and how to tighten it: [eating-and-bites](systems/eating-and-bites.md#how-old-a-claim-can-be-decided).
- **Revisit when:** the game is about to release, or logged mobile traffic shows rejection rates or player complaints that call for different caps, or PvP is built.

## D8. World rendering

- **Status:** active, 2026-10-30; the water clause confirmed 2026-10-31
- **Decision:**
  - Fog caps visibility at about 120–200 studs.
  - StreamingEnabled is on, with Opportunistic stream-out, Improved model streaming, a target radius of 256–512 and a minimum radius of 64–128.
  - Lighting is Soft, or Realistic with PrioritizeLightingQuality off, chosen by comparing both on a real phone. Bloom is subtle or off; no depth of field or sun rays.
  - No Terrain water: the water is a mesh that each client draws. The developer chose it over Terrain water on 2026-10-31, after six rounds of the water bake-off compared the two.

  Details: [rendering](systems/rendering.md), [water](systems/water.md).
- **Why:** low-end devices can already cut draw distance to 200 studs. Most mobile crashes are memory-related, and streaming is Roblox's biggest memory lever. Future lighting (Realistic with PrioritizeLightingQuality on) gives up draw distance on weak devices. Terrain water has open streaming bugs, and the developer chose the mesh water after seeing both side by side.
- **Revisit when:** Roblox ships the planned 500-stud minimum draw distance or adaptive streaming radius, or re-enables Expanded Terrain's client performance gains (switched off on 2026-10-27); or the [water bake-off](systems/water.md#terrain-water-bake-off)'s phone runs show even the lowest mesh water tier missing the budgets on the baseline phones.

## D9. Fish and shark rendering

- **Status:** active, 2026-10-30; amended twice on 2026-11-01, on 2026-11-06 (which big creatures are skinned), on 2026-11-11: "no EditableMesh" is about fish and sharks. The sea swap, a test a place opts into, draws the FFT tile water from EditableMesh tiles at the user's request ("put these in the real studio, let me swap between them"); and on 2026-11-12: the sunlit tile sea is the game's sea on the map, with no swap (the user: "I want the shining FFT ocean to be the definitive sea (no more need for the switch panel)"). Its tiles are the one use of EditableMesh. A client that can't make them (the experience's Mesh / Image APIs setting off, or a mesh budget too small for even one) draws the swell patch shaped by the same wave field ([water](systems/water.md#the-sea-built-2026-11-12))
- **Decision:**
  - Each fish species is one MeshPart asset with a shared appearance, tinted by Color.
  - Fish are anchored, pooled on the client, with physics and shadow flags off, moved by one `BulkMoveTo` per frame and updated less often with distance.
  - Skinned meshes only for player sharks and the 20–30 nearest fish. As built, those are at most `LIVE_MAX` 6 big creatures near the camera (amended 2026-11-06, the user: "with bigger enemies, like the other sharks, it looks odd"): NPC sharks on the same swimming body as a player's, from the mesh they already draw from, and other big animals waving the ring bones of their parts mesh.
  - Player sharks use AnimationController + Animator + one Animation Graph for bites, big bites, boost and face poses. Their swimming body (spine, roll, tail beat and fins) is posed by a client script every frame instead (amended 2026-11-01). So are one-shot body moves: dodges, rolls, breaches, each species' signature and a bite's head lift. Until the graph's bite clips exist, the script also opens the jaw for a bite (second amendment, 2026-11-01). The face is the script's too: blinks, gaze at the nearest creature, brows, and the faces of biting, boosting and leaping, on sharks near the camera; the graph keeps bites, big bites and boost (third amendment, 2026-11-01).
  - No Humanoids, no EditableMesh, no crunchyroll.

  Details: [rendering](systems/rendering.md), [animation](systems/animation.md).
- **Why:** instancing needs an identical mesh and appearance. Skinned meshes appear not to instance (one test went from 300 to over 1,000 draw calls). EditableMesh has tight memory budgets and creator restrictions. Animation Graphs (generally available since July 2026) run player graphs on the owning client. The 2026-11-01 amendment: the user asked for sharks whose bodies follow the head through turns, coil, twist and flex their fins, after a clip of a dragged creature ("Make sure the sharks move like this ingame and are able to move like this with the turning twisting and bending and bending fins"). Clips blended on a speed parameter can't follow the path the head takes, so the body is procedural, as fish already are ([animation](systems/animation.md), "Swimming body"). The second amendment followed research into real sharks and the best games and films ([report](../reports/Shark%20swimming%20in%20life%20and%20games.md)). A shark's drama is in short one-shots on top of its swimming: a C-start dodge, a tail slap, a thresher's overhead whip. They bend the same spine the swimming body poses, so the script plays them too — the user: "Implement all of what you've learned into the game and stuff". The third amendment: the user asked for faces that move on their own, eyes that look at the nearest creature and faces that follow what the shark is doing ("Animate the eyes and eyebrows and eye sparkles passively (blinks, looking at nearest entity) and based on what the shark is doing like squinting while biting or focusing while boosting"). A clip can't aim eyes at something that moves, so the face is posed every frame like the body, and only near the camera, which keeps the cost the decision worried about to the sharks you can see.
- **Revisit when:** a prototype shows Animation Graphs don't work on bone rigs, SLIM supports NPCs (planned for early 2027), or a phone measurement puts the swimming body's bone writes over the animation budget.

## D10. Player data and purchases

- **Status:** active, 2026-10-30
- **Decision:**
  - ProfileStore 1.0.3. Each profile has a schema version, and ordered migrations run before `Reconcile`.
  - Purchases are idempotent through a ring buffer of PurchaseIds in the profile.
  - Leaderboards are written at session end; the live board uses a MemoryStore sorted map.
  - Analytics are aggregated per life.

  Details: [persistence](systems/persistence.md).
- **Why:** Lyra's strengths (transactions, sharding) solve problems this game doesn't have, and it hasn't released since July 2025. ProfileStore's session lock suits flaky mobile rejoins. Ordered writes are the scarcest DataStore budget (30 + 5 × players per server per minute).
- **Revisit when:** the game adds trading; then reconsider transactions.

## D11. Input and UI

- **Status:** active, 2026-10-30
- **Decision:**
  - All gameplay input goes through the Input Action System: Move, Look, Boost, Bite.
  - vide for menus; the HUD is written directly at 10–15 Hz.
  - `ScreenInsets = CoreUISafeInsets`; touch targets of at least 9 mm (about 56 px).
  - TopbarPlus 3.5.0 for topbar icons.
  - The look follows Subnautica 2 (user, 2026-11-01): stud glass panels, a HUD that fades back when nothing is happening, and every menu on the Fin Tag. The details are proposed on the [ui](systems/ui.md) page.

  Details: [input-and-controls](systems/input-and-controls.md), [ui](systems/ui.md).
- **Why:** the Input Action System has been generally available since 2026-06-11, is the only input path Server Authority accepts, and will be required by default PlayerScripts by mid-2027. vide is the only declarative UI library releasing in 2026.
- **Revisit when:** the IAS gaps around the thumbstick and four-button movement are fixed, or they force a custom joystick.
- **2026-11-12, back and reach:** the HUD's back closes one layer a press (a gamepad's B), as consoles and phones do; Esc can't be that back, since Roblox keeps it for its own menu and lets no game catch it first, so the HUD closes everything as Roblox's menu opens (`GuiService.MenuOpened`). Small touch targets (a window's tabs and X, a card's buttons) keep their look and take presses past their edges towards the 9 mm rule through invisible buttons over them ([ui](systems/ui.md#what-closes-what-built-2026-11-12)).
- **2026-11-07, HUD v2 in the game (interim):** the HUD and its windows are plain Instances built by `src/client/Hud/`, not vide, because no Wally packages are installed yet (as with jecs). Its values are still written at 12 Hz and 4 Hz, not through reactive state. Its ScreenGui uses `DeviceSafeInsets` and puts its top row in Roblox's top bar itself (`GuiService.TopbarInset`), as the mockup does, instead of `CoreUISafeInsets`, which keeps everything below the bar ([ui](systems/ui.md#hud-v2-in-the-game-built)). When vide is installed, the windows move to it.
- **2026-11-07, no calm fade:** the user asked to remove the HUD fading back when nothing is happening ("also remove the fade the hud when calm thing"). The HUD stays at full strength; the rest of the Subnautica 2 look stands ([ui](systems/ui.md#calm-fade-removed)).
- **2026-11-07, menus:** the user asked for a UI "pretty close to Subnautica and Fisch", with a hotbar of items, a quest list, and a backpack, shop and sell of their own. So menus get round buttons on a rail and windows of their own, and the hotbar's slots become Input Action System actions (`1`–`8`). The Fin Tag stays only as an idea for now. Details are proposed on [ui](systems/ui.md#hud-v2-proposed).
- **2026-11-01, custom joystick:** that condition is met. The IAS has no touch joystick, and `InputAction:Fire` is deprecated, so the touch joystick is our own and hands its value to Move's reader directly. The camera's mouse and touch drags are read from UserInputService too, since they're deltas; the gamepad's right stick stays on the Look action. Every other input goes through the actions ([input-and-controls](systems/input-and-controls.md#bindings-proposed)). Revisit when Roblox adds a touch joystick to the IAS.

## D12. Testing and delivery

- **Status:** active, 2026-10-30; ree added beside the test layers 2026-11-06; the offline tools first, since 2026-11-10
- **Decision:**
  - Tests: Lune headless specs for logic; Jest Roblox through Open Cloud Luau Execution against a separate test universe; rodeo for local play-mode tests.
  - **Offline first (2026-11-10).** ree, rur and ror are the first stop for checking a change ([offline-tools](systems/offline-tools.md)): the whole game plays in ree, both sides, and the Studio playtests run against it unchanged; the HUD is checked in rur; ror draws the models, the map and recorded sessions. Studio and phones confirm what those can't see (real physics, the real network, what a player sees, uploads loading, frame time) before such a change is called finished. The developer asked for it: "Work on getting all our workflows using these instead of mainly studio so everything is easier". Before that day ree only ran the server's modules beside the Studio playtests and replaced none of them.
  - Network tests: Studio's Network Simulator plus real phones on cellular.
  - CI and publishing: GitHub Actions with `setup-rokit`; publish through the Open Cloud place-publishing API; Asphalt for assets.
  - AI agents edit files on disk and use Studio's MCP server only to run, playtest and inspect, after the offline check where one fits.

  Details: [testing-and-performance](systems/testing-and-performance.md).
- **Why:** TestEZ is archived. Luau Execution runs real engine code from CI. Tarmac and Mantle are stale. Studio edits to Rojo-synced scripts get overwritten.
- **Revisit when:** Roblox ships on-device testing from Studio (planned for early 2027), or the publishing API is shown to handle SurfaceAppearance and unions safely.

## D13. Performance budgets and first milestone

- **Status:** active, 2026-10-30
- **Decision:**
  - Budgets:
    - server frame p95 ≤ 10 ms
    - fish simulation plus packet building p95 ≤ 3 ms
    - client memory ≤ 500–600 MB on 2–3 GB phones
    - client Luau 2–4 ms per frame
    - network typically 10,000–20,000 B/s per client, ceiling 32 KiB/s
  - First milestone, before content production: 300 fish and 20 sharks on a 2–3 GB Android phone and an older iPhone over real cellular, measured against these budgets.

  Details: [testing-and-performance](systems/testing-and-performance.md).
- **Why:** SMASH failed on p95 (about 41 ms against a 12 ms target), not on averages. Every fish-movement cost in the research was measured on PC. The riskiest assumptions are cheap to test now and expensive to discover late.
- **Revisit when:** measured numbers come in. Record them on the testing-and-performance page.

## D14. Name and originality

- **Status:** active, 2026-10-30
- **Decision:** "Shark Evolution" is a working title; publish under a distinct name. Sharks, characters, UI, maps, logo and audio are original. Keep a record of where each asset came from (an asset provenance page, once assets exist).
  - Size tiers (user, 2026-10-30): the generic size letters S to XXL, which Hungry Shark World also uses, are allowed (T and XS merged into S, user, 2026-11-05). Its top tier's name, "Apex", and its roster order (which species sits in which tier) are not ([size-tiers](systems/size-tiers.md)).
  - UI (user, 2026-11-01): inspired by Subnautica 2. Its layout conventions and behaviours, such as vitals in a corner, a compass at the top and a HUD that fades when calm, are genre conventions and may be used. Its names (PDA, NoA, Alterra), icons, fonts, sounds and art may not, and nothing is traced from its screenshots ([ui](systems/ui.md#where-the-look-comes-from-decided)).
- **Why:** "Hungry Shark" is a Ubisoft trademark, the franchise is still supported, and rights holders can have whole games removed from Roblox. Genre ideas (eating to grow, real species, boosting, PvP biting) aren't protected. This is a reading of Roblox's policy, not legal advice; no trademark registry was checked.
- **Revisit when:** a title is chosen; then check that it isn't confusingly close to an existing game.

## D15. Gameplay follows the swell

- **Status:** active, 2026-10-31; amended 2026-11-11: while a place's sea swap has the FFT tile water on, `Swell.height` answers from that sea's wave field (`Swell.setOcean`), so gameplay still follows the sea that's drawn, through the same one function; amended 2026-11-12: on the map that field is the sea, with no swap (D9's amendment that day). The server decides it and says so in Workspace's `SeaKind`, so every client's gameplay follows the server's sea whatever it can draw
- **Decision:**
  - Gameplay's sea surface is the sea that's drawn: `SEA_LEVEL_Y + Swell.height(x, z, t)` at server time `t`, one pure function in `src/shared/` that every client and the server compute the same way, and that the drawn surface matches near the camera. It replaces the flat plane `y = SEA_LEVEL_Y`. On the map, where the place has the sunlit sea's frames, `Swell.height` answers from the FFT wave field (`OceanField`), which the server and every client bake from one seed; elsewhere (the game's own stand-in place) from the swell.
  - Whether a shark is in the water or out of it (swimming, leaving the water, re-entry) uses that height, and so do the server's position checks near the surface. Splashes and wakes, which are visual, read the drawn surface.
  - Every client draws the sea gameplay follows, so what players see matches gameplay: the tiles, or, where a client can't make them, the swell patch with its samplers (`Swell.sample`, `sampleRow`, `offset`, `shift`) answering from the same field. Off the map, every water tier draws the swell; tier 0 updates fewer bones a frame and doesn't tilt them.
  - Near land that stands above the sea the swell eases towards still water, in `Swell` itself, from the map's shore lines, so gameplay and the drawn surface stay the same function (2026-11-05, the user: "water to ease into stiller water the closer it gets to the edge of an above surface island"). The server and every client read the same `MapData`, so it stays deterministic.

  Details: [water](systems/water.md), [shark-movement](systems/shark-movement.md).
- **Why:** the developer chose surfer-sized waves, about 9 studs from trough to crest, and chose for gameplay to follow them (2026-10-31). Under a flat gameplay plane, a shark 2 studs under sea level would show in the air in a trough. The swell is a deterministic function of position and server time, so both sides compute it without sending anything.
- **Revisit when:** computing the swell for every client's physics or the server's checks breaks the frame budgets, or playtests find the moving surface gets in the way of eating and biting near it.

## D16. Size categories, fights and carcasses

- **Status:** active, 2026-11-05; the flesh redrawn, the sizes redone and fights made one bite at a time 2026-11-06 (see Why); some prey fights back, 2026-11-07
- **Decision:**
  - How prey is eaten goes by its size next to this shark's own length, on the ladder's rungs in studs. Up to the biggest shark on the rung it has reached, it's devoured whole, unless it's about the shark's own real size. About that size, or a rung up, it's a fight for a large portion, one bite at a time: a short thrash in which each drags the other, by who's stronger and faster, then a chunk comes off, the prey's thrown out of the mouth, the shark's yanked away, and it goes back for more until the prey's dead. Above that, the thrash grows and each bite takes less, down to a nick, then no bite at all. These are the user's three rules and their sizing of them; "Needs" is left for what's too big to bite at all, for hazards and for hunters below their own `needs`. Free of the jaws, sharks and a few other fighters turn on the shark that bit them, charging and biting it for a while (the user, 2026-11-07: "Make others fight back, like the enemy sharks"); the rest get away. What bites a shark, those and the hunters, bites it as a shark bites: it takes hold, the two drag and throw each other about by size and strength, a piece comes away (the shark's growth) and the shark's thrown off (the user, 2026-11-07: "let the enemies work with the exact same biting thing I do"). A bite stays on the spot it bit as that spot moves.
  - A bitten creature is a record on the server, not an Instance, sent reliably when it changes. Nothing about it goes out per frame: everyone works out where it is from the record and the clock, or from its holder's replicated root. The server times the bites.
  - A creature comes apart as one skinned mesh per species, drawn only while bitten and at most 8 at a time: skin cut into chunks that look torn at random, each on a bone, over a skeleton from its own shape, in one colour map. A gone chunk's bone moves out of sight, and bone with nothing holding it falls away. Intact prey stays the pooled rigid mesh, but for the few big ones swimming near the camera (D9).
  - The target stays Roblox's Mild label: pale, flat, stud-stamped flesh, no organs on any animal, blocky blood that fades within about a second, short bites with prey thrown clear after each, so it can get away. People lose limbs and parts of limbs on R6 and R15 (the user's call, against the report's advice), with no flesh or bone, and the head and body go last, whole.

  Details: [eating-and-bites](systems/eating-and-bites.md), [sections-and-skeletons](systems/sections-and-skeletons.md), [people](systems/people.md#bitten-decided).
- **Why:** the research supports the size rules: real sharks swallow what fits and gouge what doesn't, and a bite's share falls with the square of the size gap ([report](../reports/Shark%20bites%20flesh%20and%20skeletons.md)). The mutual drag has no real-world record: it's the user's game design, so it's built as a short contest that ends in release. On 2026-11-06 the user, having played it, had it end in release after every bite, with no meter and no being shaken off ("Make it so that the bites arent continuous", "i'll add it in a different way later"), which is what contradicted this decision's "short fights that can be escaped" as it stood. Records and the clock keep fights free of per-frame traffic on bad networks. One skinned mesh keeps a carcass to one draw call, where a part per chunk would be up to 30, and it can't scale bones or `Transparency` per bone, hence moving them. On 2026-11-06 importing the parts meshes got the developer's Roblox account banned for Sexual Content: this decision's pale flesh, painted as rings on a round disc, looks like a nipple in the flat colour map. That met the condition below for the flesh, so it was redrawn the same day as straight cream bands, with nothing round. It stayed out of Roblox until the developer agreed, and 68 of them went up later that day ([sections-and-skeletons](systems/sections-and-skeletons.md#flesh-proposed)). The size rules and fights don't depend on it. Also on 2026-11-06, the user found prey "1-2 tiers higher than they should be": classes had been read off the first food-chain tables, up to 4 tiers above a creature's length, and the gap trusted them up to 2 steps above real size. So the gap now goes by lengths ([eating-and-bites](systems/eating-and-bites.md#size-categories-proposed)), and "the biggest shark in the tier" is read as the biggest on the shark's own rung, because S alone holds three built sizes and a 7.8-stud shark swallowing a 15.7-stud orca isn't what the rule is for.
- **Revisit when:** importing the parts meshes shows that a far-parked bone stops a mesh culling or flickers, or that seams open too far when it bends; a phone measurement puts 8 carcasses over budget; or the maturity questionnaire, a private asset upload or a playtest with children of the target age rules against limbs on avatars or the flesh.

## D17. Riders

- **Status:** active, 2026-11-08
- **Decision:**
  - Every player rides their shark as their own avatar, R6 or R15 as they wear it, any proportions, with their clothing, accessories and layered clothing. The server builds it once from their HumanoidDescription as a template (`ReplicatedStorage.RiderAvatars`); every client clones it and draws it on the drawn shark. Cosmetic only, like the swimming body (D9): nothing about a rider is sent per frame.
  - It's posed procedurally every frame from the shark's drawn body and motion, with no AnimationTracks and nothing uploaded: measured from its own joints, seated on each shark's own cross-section, balancing against the slow part of what it feels and jolted by the quick part, in proportion and soft-capped. Joints get `Transform` writes; the root part moves with the seat.
  - How it sits fits the shark: astride where its legs go down the sides within 45° of straight down, otherwise sitting with its legs out in front and its hands between them; per species lying on its stomach or kneeling. Legs never splay into the splits.
  - R6 limbs are posed as a body's forearms and shins.
  - It's 0.7 of its own size on the starter, as in the user's sketch, growing with the square root of the shark's length above it.

  Details: [riders](systems/riders.md).
- **Why:** the user asked for it with a sketch of a figure on a lemon shark's back, and for reactions to speed, turns, spins, impacts and sudden stops, R6 and R15 of any proportion. Procedural fits any avatar and any of the 35 sharks where keyframed sit animations don't scale (Roblox's own staff told Adopt Me! to compute rider offsets from each rig in code), costs no network where played AnimationTracks or pose streams would, and needs no uploads after an upload got the developer's account banned on 2026-11-06. Red Dead Redemption 2, the best-documented rider, also drives its rider from its mount's motion. The R6 rule and the poses are the user's (2026-11-08: "animators make the r6 limbs positioned like the lower arms/lower legs", "currently it looks like players are doing the splits", "sitting with your legs out and hands between them. Or lying stomach down"); the evidence is in the [riders report](../reports/Avatar%20riders%20and%20game%20animation.md).
- **Revisit when:** a phone measurement puts the riders over the frame budget at 10–20 players; the Avatar Joint Upgrade gives description-built avatars joints that ignore `Transform`; the game wants keyframed riding moments (emotes, tricks) or getting on and off the shark; or players find riders unreadable at the size chosen here.

## D18. Quality levels from the frame rate

- **Status:** active, 2026-11-09; amended 2026-11-12: the level starts from the device and is held under a memory budget, the frame rate it aims for is a steady 60, the lighting and the sea take their part from it, and a setting can hold it (the user: "I want you to add automatic graphics settings based on the players device and its performance, aiming for constant 60fps and good memory and all that stuff"); amended 2026-11-23: memory holds down only what holds memory, and a phone's memory lines go by its age (the user, of their own phone: "the bubble uis stop animating after a while, and the setting for graphics says Low (due to memory)")
- **Decision:**
  - Every client draws at one of four quality levels, 0 to 3, and everything cosmetic takes its budget from the level: how many fish, swimming sharks, faces, riders, bitten creatures and avatars it draws or animates, how often far ones move, the water's tier, how far the sea's tiles reach and how much they're written, its foam layer, shadows and bloom, how often the camera looks for something in its way. Level 3 is everything.
  - The client picks its own level from the frame rate it actually holds (the governor): down when it can't hold its rate, back up slowly when it has room, with a level that failed locked for longer each time. No device is asked to beat 60 frames a second, and a device whose rate is the same whatever the level (held to 30, say, or limited by its graphics chip and not this game's scripts) keeps its looks: going down would cost them for nothing. Since 2026-11-12 it aims for a steady 60, not a passable one: down under 0.9 of the rate (it was 0.8, which let a level sit at 49 frames a second), up over 0.96.
  - It starts from what Roblox tells a script about the device: a phone or tablet (a Small screen) and a TV one level under the top, a computer at the top. A Roblox graphics level the player set by hand picks the start instead (1 to 3 the bottom, 8 to 10 the top) and holds the level at most one over it.
  - Memory has a budget per kind of device, a soft line and a hard one (for phones and tablets 1,000 and 1,250 MB, under Roblox's guidance of 1.3 GB for 2 GB phones). Over the soft line the level is held lower, a level at a time, and idle art is freed sooner; over the hard line it's held at the bottom; back under, it's let up again slowly. It holds a level set by hand down too: a crash is worse than any look.
  - Amended 2026-11-23, on the first evidence from a phone. Those lines held the developer's 12 GB iPhone at the bottom level for good: play took its reading over them and what play had loaded kept it there, the same reading is nothing on that phone and the edge on a 2 GB one, and a level held down for memory also stopped the HUD's motion and far sharks' swimming, which frees nothing. So: (1) there are two levels, the pace (the frame rate's, or a hand's) and the level (the pace, or lower while memory holds it down), and only what holds memory follows the level: avatars, art loaded ahead and the sea (shadows and bloom too for a day, until the phone's own test showed its reading not moving with them off); (2) a phone's or tablet's lines go by its age, told from how fast it steps a timed loop, since a script can read neither its memory nor its model: 1,150 and 1,300 MB older, 1,350 and 1,600 recent, 1,700 and 2,100 newest, with a device that can't be timed counted as older; (3) the way back up is 100 MB under the soft line, and a level let up that has to be held down again waits longer each time. A pace held by hand still has its level held under memory's line ([rendering](systems/rendering.md#pace-and-level-built-2026-11-23)). The same day that phone ran the memory test: it reads 768 MB with the game at rest (so it was play that took it over the old line, not the game standing still, as first written), its memory tracking is off though its total reads (so a phone counts as unable to read its memory only when its reading is 0), and the game's timings of the loop read it half again as slow as its bench, with Low Power Mode on (so it's classed recent, not newest: a phone saving power is read as an older one, never a newer, and the thresholds are kept where a chip sold with too little memory can't cross them).
  - Amended 2026-11-14: most Android phones can't read their memory at all since 2025-12-04 (`Stats.MemoryTrackingEnabled` false, every reading 0), so there the budget holds nothing down. Such a phone counts as tight for what's cheap to give up (idle pools, hidden riders, silent sound banks), and the level is left to the frame rate ([rendering](systems/rendering.md#quality-levels-built-2026-11-09)).
  - The HUD's settings can hold a level (low, medium, high, max) or leave it on auto, which is where it starts.
  - Nothing that decides the game reads the level: what you can eat, how you move and what the server accepts are the same at every one. The server never hears of it.
  - Your own shark and rider are never left out: they swim and are posed every frame at every level, your shark with every fin. Amended 2026-11-21: the substeps your own shark's swimming body takes in a frame are capped by the level too (`ownSteps` 1, 1, 2, then as the frame asks), as other sharks' already were: a device at the low levels can't hold 60 frames a second, and at 30 its own shark's body was worked out twice a frame (the user: "Lower memory usage ingame using any means, especially on mobile. Also improve performanc in general").
  - At every level, what can't be on screen isn't animated.

  Details: [rendering](systems/rendering.md#quality-levels-built-2026-11-09).
- **Why:** the user asked for the game to run on old phones ("so that low performance devices such as old phones can run it perfectly"). Measured with a full server's sharks in view, a client's script time is mostly what it animates, and that grows with how many there are: sharks' swimming bodies, riders, fish and the creatures swimming on their bones were 3.4 of 4.4 ms a frame interpreted on a PC ([measurements](systems/testing-and-performance.md#measurements), 2026-11-09). Making each one cheaper only goes so far, so a weak phone has to animate fewer, and a strong one shouldn't lose anything for it. The level can't come from the device alone: Roblox gives scripts no device model or memory size, and its own automatic graphics quality only governs the renderer, not our Luau, and can't be read under Automatic ([research](../research_notes/Roblox%20adaptive%20graphics%20and%20device%20signals/notes.md), 2026-11-12). What it does give (the kind of screen, how the player plays, a level they set by hand, the client's memory) is enough for a better first guess and a memory line, so the 2026-11-12 amendment uses it; the frame rate still decides. The frame rate is what the player feels, it's measurable everywhere, and following it corrects itself when the guess is wrong, on a hot phone or in a crowded bay. The governor is a pure module so the specs can run it against made-up devices (a weak phone, one capped at 30, one that stutters), which is where the lock and the cap rule came from. Keeping the game's rules out of it means two players at different levels never disagree about what happened.
- **Revisit when:** a phone measurement shows the levels' numbers wrong (level 0 still over budget on a 2-3 GB phone, or the governor flapping, settling lower than it needs, or leaving a phone the levels don't help at the bottom); players notice the change of level itself; a phone's report shows `Stats.RenderGPUFrameTime` real there (then a frame held up by the graphics chip can cut what the chip draws, the sea and the effects, rather than what the scripts animate); the memory lines prove wrong on a 2-3 GB phone; a phone's memory test shows its loop timed into the wrong kind, or its ordinary reading near its kind's soft line; or Roblox tells scripts the device's memory or its own quality level.

## D19. Breaking things

- **Status:** active, 2026-11-11
- **Decision:**
  - Things break by being crashed into, as a claim: the client says when its shark's nose met which thing, where, which way it was going and how fast; the server checks the shark could have been there and that fast, and decides what comes off with one shared pure function (`Break.hit`). The client predicts with the same function, so on a bad connection a thing breaks, and lets the shark through, at once on its own screen.
  - What's broken is data on the server, never a change to an Instance: a thing's pieces still standing and its loose ones, as two u32 masks, and the hit that knocked each loose piece off. Each client shows that on its own copy of the thing's parts.
  - A thing's pieces are prefabricated: the parts it's built from, in groups. Nothing is cut at run time.
  - Loose pieces move on a closed form of the hit and the clock, the same everywhere, so nothing is sent while they move and the server judges a piece eaten where it was at the claim's time. They don't collide with anything.
  - The crash is found with our own box tests on what the client already holds, before the engine's step, not with engine queries or `Touched`.
  - How hard a crash is goes by the shark's body volume times its speed squared, against a toughness per kind; a claimed speed counts as the shark's top speed at most.
  - Vehicles break the same way (2026-11-11, the user: "Yes, vehicles"): one in a calm school that loses a piece to a crash leaves its school and becomes a thing where it was, a wreck, its pieces the chunks its build already has, drawn from its parts mesh. A shark moving fast enough to break a vehicle crashes into it and doesn't bite it; slower, it eats it as before.

  - Vehicles are solid on each client alone (2026-11-11, the user: "Give the vehicles collision with the player sharks first. I want to be able to push and land on them"): a body where each vehicle near that client's own shark is, for its own physics (D4). The server has none. A push is a claim like a crash, which the server turns into a shove on the vehicle's closed-form course, by weight, and everyone is told.
  - Nothing the server places or moves goes through the world (2026-11-11, the user: "make sure entities dont ignore/noclip the map when moving"). What's never stepped (schools, a scatter, a shove, a hit's pieces) is walked or looked along before it's given, and shortened or refused; what's stepped (hunters, bitten creatures) is stopped as it moves.

  Details: [destruction](systems/destruction.md), [fish-simulation](systems/fish-simulation.md#out-of-the-world-decided).
- **Why:** it's the bite's design again (D7), for the same reasons: a phone on a 300 ms link can't wait for the server to learn it crashed, and the server can't simulate players (D4). Real physics debris would differ on every client, so its pieces couldn't be judged eaten, and unanchored parts by the hundred are what phones are worst at. Reusing the map's own parts as the pieces costs no new art and no uploads.
- **Revisit when:** a phone measurement shows a broken thing's moving parts or the grid test too dear; the map moves from parts to mesh kits, which need their pieces built in; or crash claims are abused before release (as bite claims may be, D7).

