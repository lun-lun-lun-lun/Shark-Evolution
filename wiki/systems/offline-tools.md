---
title: Offline tools
status: in progress
code: [tools/offline.py, tools/ree_check.py, tools/studio_check.py, tools/hud_check.py, tools/hud_overlay.py, tools/asset_pull.py, tools/avatar_pull.py, tools/ror_shots.py, tools/place_split.luau, tools/ree_path.py, tools/ror_path.py, tests/ree/Session.luau, tests/ree/Session/Game.luau, tests/ree/ServerEat.luau, tests/ree/EatNetwork.luau, tests/rur/Hud.luau]
decisions: [D1, D12]
related: [testing-and-performance, eating-and-bites, growth, hunters, shark-movement, ui, rendering, animation, persistence]
last_verified: 2026-11-10, the uncommitted stud-model-sharks tree (7cfd99d plus changes); ree, ror and rur 0.1.0, and our ree at its shark-evolution branch (49bdb7f)
---

# Offline tools

## Summary

Three open-source tools from the Anime Vanguards organisation run Roblox code and draw Roblox scenes with no Studio open: [ree](https://github.com/Anime-Vanguards/roblox-engine-emulator) emulates the engine and runs Luau, [rur](https://github.com/Anime-Vanguards/roblox-ui-renderer) lays out and draws UI, and [ror](https://github.com/Anime-Vanguards/roblox-object-renderer) draws 3D. Since 2026-11-10 they're the first stop for checking a change: the whole game plays in ree, server and client together, and the Studio playtests run against it unchanged; the HUD is checked on every screen in rur; ror draws the models, the map and recorded sessions. Studio and phones are for what these can't do, listed below. They're development tools on the developer's PC, and nothing from them ships in the game.

## Spec

### Which tool for which job [decided]

Check this table when a request comes in. The offline command runs first; the Studio one confirms a change before it's called finished where the last column says so.

| Job | Run | Takes | Still needs Studio or a phone for |
|---|---|---|---|
| Any change to server logic: eating, growth, bites, hunters, the movement check | `python tools/ree_check.py` | 1 s | Nothing it covers |
| Movement, eating, bites, the camera, riders, sounds, music, land, the spawner, breaking things, both sides together | `python tools/offline.py all`, or one: `python tools/offline.py eat_playtest.py` | 45 s for all eleven (2026-11-11; 76 s for nine on 2026-11-10), 3 to 22 s each | Real physics and collisions (a rider's torso shoving its shark passed here: [below](#agreement-with-studio-measured-2026-11-10-pc)), real network, what's drawn, uploads loading |
| The HUD on 18 screens, its windows, keys and chat, what opens and closes what with real taps, holds, drags and keys, what a HUD at rest writes at each quality level, and the HUD drawn without its bubble sheets | `python tools/hud_check.py` (`behaviour`, `quiet` or `fallback` for only those; `--sheets none` or `buttons` for the whole check without the sheets) | 12 s | Keys through the Input Action System, Roblox's real top bar, chat and menu (Esc), safe areas on a device, text with Roblox's Text Size setting on, vibration. `tools/hud_input_playtest.py` checks the clicks, Esc and chat in Studio with Roblox's own mouse and keys |
| The HUD's motion, frame by frame | `python tools/hud_film.py` | 30 s | How it feels under a finger, a phone's frame rate |
| The swimming body and faces on a rig (`tests/studio/*.luau`) | `python tools/studio_check.py` | 2 s | `--studio` runs the same file in real Studio (26 s) |
| What a change costs, by system | `python tools/offline.py perf_playtest.py run --map --tag before`, then `compare` | 30 s to 2 min | The number that decides: a phone. Studio for the map's water and what the engine spends |
| Where the time goes, by function and line | `python tools/offline.py eat_playtest.py --map --profile DIR`, then `ree profile report DIR` | minutes (profiling is slow) | Roblox's script profiler for real times |
| How many of an honest player's bites a change costs on bad connections | `python tools/ree_check.py --network` | 2 min | Studio's Network Simulator, phones on cellular |
| A model in Roblox's renderer from four sides | `python tools/ror_shots.py model lemon-shark` | 4 s a model | How it looks under the sea's light and on a phone |
| The map from above and from the spawn; its draw calls | `python tools/ror_shots.py place`, `cost` | 15 s | Phone numbers; fish and sharks, which are drawn at run time |
| Pictures of what a playtest did | `python tools/offline.py playtest.py --map --shots` | 2 to 7 s a picture after the run | The HUD over it; Studio's own picture |
| An animation from six angles, the phone view and filmstrips | `python tools/offline.py .claude/skills/animation-review/scripts/capture.py --shots --map --name <run>` | 2.7 min for two rigs, four moments and a strip | Studio's own light and water (ror's is paler and bluer under water), clothing Roblox won't let Studio open, the session's own numbers in the HUD |
| The same moments from Studio and offline, one over the other | `python .claude/skills/animation-review/scripts/compare.py <studio run> <offline run>` | seconds | |
| A real avatar for offline riders | `SE_STUDIO_NAME=Test1 python tools/avatar_pull.py` once; sessions then ride as it (`--avatar dummy` or `block` for another) | 40 s | A head or clothing Roblox won't let Studio open |
| The HUD alone as one screen lays it out, to lay over a picture | `python tools/hud_overlay.py out.png` (`--over picture.png`) | 1 s | The session's own numbers in it |
| Reproducing a bug as a script | A new ree harness on the game's modules (below), or a snippet in a session | | |
| Something that may leak over a long session | `python tools/offline.py soak_playtest.py [--map] --laps 6` ([the soak](testing-and-performance.md#the-soak-built-2026-11-14)): ree's `Context.Census` after each lap, `Context.Holders` at the end | 5 min | MB on a device; textures, meshes and audio, which ree doesn't hold; what Roblox's caches do |
| Client feel, touch input, frame time, memory, the real network | | | Studio and real phones, as [testing-and-performance](testing-and-performance.md) says: none of these tools can |

### What's installed [measured 2026-11-10, PC]

- **The releases, through Rokit.** `rokit.toml` pins `ree`, `ror` and `rur-native` at 0.1.0; `rokit install` puts them in `~/.rokit/bin` (7.8, 9.7 and 17.3 MB downloads). `ree_check.py` runs on the release as it is.
- **Our build of ree.** `../roblox-engine-emulator`, beside this repository, on its local branch `shark-evolution` (never pushed). It's a separate checkout so its GPL code stays out of this repository. Build it with `RUSTUP_TOOLCHAIN=1.90.0 cargo build --release -j 4` there (a clean build took 5 min 51 s; after a change, 20 s to 90 s). `tools/ree_path.py` finds it: `SE_REE`, else our build, else the release. Sessions and `studio_check.py` need ours. What it adds is under [Our changes to ree](#our-changes-to-ree-measured-2026-11-10).
- **The other two checkouts.** `../roblox-ui-renderer` (with `npm install` run, for its asset helper) and `../roblox-object-renderer`, for reading their docs and source. Their binaries are the releases. ror draws a GUI in the world (a BillboardGui) through rur's checkout and Node, driving the rur engine Rokit installed (`tools/ror_path.py` sets `ROR_RUR` and `RUR_NATIVE_ENGINE`); without them it draws no GUIs and says so.
- **Avatars.** `.cache/avatars/<mine|dummy>-<R6|R15>.rbxm`, built by an open Studio for `tools/avatar_pull.py` ([Sessions](#sessions-the-whole-game-in-ree-measured-2026-11-10-pc)).
- **A saved copy of the place.** `.cache/place/Test1.rbxl`, from Studio's File, Download a Copy (which first saves the open place's pending changes to Roblox: a save, not a publish). `lune run tools/place_split.luau` splits it into `.cache/place/Test1/<Service>.<Name>.rbxm`: the three mesh template folders, the map, the map's own modules, the Lighting and the materials. Do both again after importing models or rebuilding the map.
- **The place's meshes and images.** `.cache/ror/assets`, filled by `tools/asset_pull.py` ([below](#ror-3d-with-no-studio-measured-2026-11-10-pc)).

All of `.cache/` is git-ignored and stays on this PC.

### Sessions: the whole game in ree [measured 2026-11-10, PC]

`tools/offline.py` gives the Studio playtests the three things Studio's MCP server gives them: run this Luau on the client or the server, let time pass, read the output. `tools/studio.py`'s `Studio` is the `Offline` class when `SE_OFFLINE` is set, so a playtest runs unchanged: `python tools/offline.py eat_playtest.py` is `SE_OFFLINE=1 python tools/eat_playtest.py`.

- **How it runs.** `tests/ree/Session.luau` is a ree harness started with `--run-context both`. `Session/Game.luau` runs the game's own entry points, `init.server.luau` then `init.client.luau`, from their own source, so nothing about how the game starts is copied into the harness. The harness then takes orders a line at a time on standard input: `{"run": "<Luau>", "side": "Client"}`, `{"advance": 1.5}`, `{"console": 0}`, `{"quit": true}`, each answered on standard output.
- **Time.** `time.sleep` and `time.time` in the playtest become the game's virtual clock. While the playtest thinks, nothing runs, so a run comes out the same every time (`REE_RANDOM_SEED=1`). Each `run` call costs 0.05 virtual seconds (`SE_OFFLINE_CALL_SECONDS`), because the playtests' polling loops count on time passing between reads, as it does in Studio. The whole game runs at about 2 to 2.5 times real time on this PC. The wall clock starts at the whole hour the run starts in, and the schools move by server time, so where every fish is when a playtest reaches it, and so a few checks, pass or fail by that hour: `RUR_EPOCH=<Unix seconds>` pins it (our ree's `Scheduler.Configure`). Pin it before blaming a change. At `1794510000` (14:00 on 2026-11-12) every playtest passes (2026-11-13); at `1794520000` `break_playtest.py --map`'s megalodon swallows every chunk of the attack sub it has just gone through before the test steers it away, so there's no wreck left to look at.
- **Edit mode.** A call on the Edit side before play (an attribute on Workspace, say) is kept and runs before the game starts. After play there's nothing to put back.
- **What it mounts.** `src/shared`, `src/server`, `src/client` and the `PlayerModule` stub where the place has them. With the saved place split, also its mesh templates (`SharkMeshes`, `FishMeshes`, `PartMeshes`), so sharks and fish are their real rigs with their bones. `--map` plays on the saved place as the place has it: the map, its `Shared.Map` and its copy of `Shared.Water` in place of the game's (as `prototypes/map/tools/game.py` leaves the place), its materials, Lighting and water models, and its two scripts, `MapServer` and `MapClient`, started as the place starts them. So the sea, its foam and splashes and the look under the water are there, drawn by the map's own code. `--no-water` leaves `MapClient` out; `--bare` mounts nothing from the place.
- **The water is the map's, not the game's.** It isn't in `src/`: it's the map prototype's client script in the place. The first sessions only started the game's two entry points, so they had no sea; since later on 2026-11-10 `--map` starts the map's too.
- **Avatars.** Nothing can build an avatar from a description offline, so a rider is a copy of one kept on this PC. `SE_STUDIO_NAME=Test1 python tools/avatar_pull.py` has Studio, in edit mode, build the signed-in developer's avatar (`mine`) and Roblox's default one in yellow, blue and green (`dummy`), each as R6 and R15, with the two calls `RiderService` makes, and serialise them (`SerializationService`); the models are never parented into the place. A session hands them to the engine (our ree's `Context.SetAvatar`), which gives the game a copy for `CreateHumanoidModelFromDescriptionAsync`. `--avatar mine|dummy|block` picks; with none it's the developer's if kept, else the dummy, else ree's plain blocks. Every player rides the same one. What Studio won't open for reading can't be drawn offline, so the tool deals with it and says so:
  - Roblox's default R15 head is a mesh Studio refuses ("no permission to load asset"). Roblox's classic head from Studio's own files stands in, with the classic face.
  - A classic clothing image Studio refuses comes off the kept avatar, because ror dresses an R6 body only when every template it wears loads. The developer's pants (a marketplace item) are one, so offline their rider has bare legs under its jacket.
- **A census.** A session answers two more orders (`tests/ree/Session.luau`; `Offline.census()` and `Offline.holders()` in `tools/offline.py`): `{"census": true}` gives ree's `Context.Census` of the moment (after a full collection: live threads, connections and timers by the Luau line that made them, instances by class and top-level parent, and the heap that's left), and `{"holders": [...]}` says what keeps the trees outside the DataModel alive whose root reads "Class Name" starting with one of the filters (`Context.Holders`). A census asked for before play starts counting before the game does, so every line has its site.
- **Options.** `--device phone` (a touch device, at a phone's prices on ree's clock), `--fps 30` (the game's own frames a second), `--src DIR` (another copy of `src/`), `--avatar`, `--profile DIR`, `--record DIR`, `--shots`.
- **Errors.** When play stops it prints each different script error once with its stack, which the playtests' own lines leave out. `SE_OFFLINE_START` names a Luau file to run once the game is up, for a watcher when chasing a failure.

Stand-ins, all in `tests/ree/Session/Game.luau`, never in the game:

| ree doesn't | What the session does |
|---|---|
| Start a Script or LocalScript | Runs each entry point's source as a ModuleScript in its place, holding its children |
| Copy `StarterPlayerScripts` into the player's `PlayerScripts` | Moves them there, as Roblox does for a joining client |
| Keep the two sides' `_G` apart: Blink's server and client modules each mark the remote scope `SHARK` as taken there | Clears the server's mark before the client's module loads |
| Simulate constraints or collisions | Moves each unanchored shark by its three movers (toward `Thrust`'s velocity by at most its `MaxForce`, turned to `Heading` at once), and keeps it out of the world roughly: a ball the box's width that slides along what it meets, and a box put inside the ground comes out on top. Vehicles' bodies (`Workspace.VehicleBodies`) stop it as the world does, and one that has sailed onto it shoves it out through the nearest face of its box (2026-11-11) |

**What a session isn't.** Both sides share one Luau VM: a module both require is one module (the frame probe's table holds both sides' systems, so `server script` in a perf run repeats the client's), and a remote's arguments are copied as a BindableEvent copies them. Blink's packets, `NetGuard` and the movement check still run for real, end to end. Nothing is replicated because nothing needs to be, so nothing about streaming or replication lag is tested. A message arrives the frame it's sent unless a harness sets a link (`Context.SetLink`).

**Checks noted offline, not made [since 2026-11-13].** On land the engine moves a shark, by its gravity, collisions and grip, and a vehicle's deck carries one by its friction ([shark-movement](shark-movement.md#on-land-decided)); the session simulates none of that. So offline `land_playtest.py` prints a NOTE for its hops, its jump and its hop into the water, and `break_playtest.py` for a deck carrying a shark, each with what it would have said, and Studio checks them.

**Checks that pass on nothing offline.** ree reports every sound as loaded and never moves `TimePosition`, so `sfx_playtest`'s "every sound file that played loaded" and `music_playtest`'s "its layers play together (drift 0 ms)" say nothing there. `hud_playtest.py` is refused: ree lays nothing out, so every box would read 0 by 0.

### Results [measured 2026-11-10, PC]

`python tools/offline.py all`, three at a time, 73 s:

| Playtest | Checks | Passed | Seconds | Needs |
|---|---|---|---|---|
| `playtest.py` (movement) | 17 | 17 | 18.5 | |
| `eat_playtest.py` | 17 | 17 | 24.9 | the mesh templates, for the jaw's bone |
| `bite_playtest.py` | 35 | 35 | 29.4 | |
| `camera_playtest.py` | 19 | 19 | 29.2 | |
| `rider_playtest.py` | 12 | 12 | 14.7 | |
| `sfx_playtest.py` | 11 | 11 | 5.6 | |
| `music_playtest.py` | 13 | 13 | 14.4 | |
| `land_playtest.py` | 8 | 8 | 10.2 | `--map`: the beach |
| `spawner_playtest.py` | 14 | 14 | 25.6 | `--map`: the beach (10 of 11 without) |
| `break_playtest.py` (2026-11-11) | 30 | 30 | 22 | the dev world's hoops and crates, and a megalodon at an attack sub |
| `break_playtest.py --map` (2026-11-11) | 23 | 23 | 16 | `--map`: the map's props, and the megalodon and the sub |

Alone, each takes 5 to 23 s. None of these was changed to run offline.

**Since [measured 2026-11-21, PC]:** thirteen playtests, 302 checks, 153 s alone (6 minutes with other work on the machine): `playtest.py` 20, `eat_playtest.py` 18, `bite_playtest.py` 36, `camera_playtest.py` 20, `rider_playtest.py` 23, `swimfx_playtest.py` 10, `admin_playtest.py` 13, `sfx_playtest.py` 11, `music_playtest.py` 13, `land_playtest.py` 5, `spawner_playtest.py` (on the map) 31, `break_playtest.py` 54 and, on the map, 48. The same files in Studio on a local copy of the place that day: 475 checks over sixteen playtests, the HUD's 172 and its real-input 17, the quality playtest's 9 and the sea's 19 among them. Three of them can race in Studio and passed on a rerun: a megalodon sometimes swallows a whole wreck before `break_playtest.py` asks whether it lies there, a hunting sub's head-on charge can miss within the 8 s the playtest gives it, and `bite_playtest.py`'s drag is sometimes measured at exactly its 0.5-stud mark.

### Agreement with Studio [measured 2026-11-10, PC]

- **The looks check.** `tests/studio/SharkLooksCheck.luau` prints 35 checks and their measurements. In ree (2.0 s) and in headless Studio (26 s) all 35 pass, and the printed numbers are the same but for three: the parts' span 0.52 against 0.53 lengths, the bones' span 16.21 against 16.19 studs, a turned import's bones off by 0.093 against 0.074 degrees. Its timing line differs by design: ree's clock is modelled (0.329 ms a frame for 20 sharks), Studio's is measured (0.768 ms).
- **The HUD.** At Studio's own viewport and scale, rur's boxes for five screens, the backpack, the player board and chat were Studio's to 0.05 px, but for the quest list's height on PC layouts while Nunito's bold faces weren't cached (18 px shorter) and the depth label's text.
- **The frame probe.** The same three scenes at 60 frames a second on the test tank, Studio interpreted against ree with the map's water running: much the same things drawn (165 against 155 fish, 220 against 206), ree's script time 0.41, 0.54 and 0.51 of Studio's (0.31 ms against 0.76, 0.72 against 1.33, 1.08 against 2.11). By system it runs from about 0.2 of Studio's (`SharkController`, `SharkCamera`, `UnderwaterFx`) to 1.2 (`Eating` among fish); `FishLooks` about 0.5, `WaterSurface` 0.5 to 0.6. Before the water ran offline the three were 0.22, 0.60 and 0.76 ms. ree's clock is fitted to a live client, not to Studio's play mode with the probe on. So ree's numbers rank systems and compare builds; they aren't Studio's milliseconds, and neither is a phone's.
- **The playtests.** Not compared line by line with a Studio run of the same day. That they pass in both says the same checks hold, not that the numbers match.
- **The animation review's pictures.** The same capture (two rigs; idle, boost, turn, a leap; a roll strip) in Studio on Test1 and offline, set side by side by `compare.py` (`tools/shots/review/studio-compare-vs-offline-compare/`):
  - **The same:** the scene, the shark's and the rider's poses and where they sit in each shot, the hair, the jacket, bubbles, rays, the splash ring and the white dome of spray a leap leaves in the phone view.
  - **Above the water** the two pictures' average colours are within 5 to 18 of 255 a channel (2 to 6 on the sky and sea).
  - **Under the water ror's picture is paler and bluer:** 8 to 28 apart. Looking along the reef Studio averages (66, 116, 156) and ror (67, 125, 169); straight down into the pit, (10, 25, 81) against (15, 38, 106). Sand that is warm beige in Studio is near white in ror, the shark's back reads olive where Studio's is yellow, and skin goes pale blue. The lighting the map's client sets (ambient, the Atmosphere, the grade) is all in the recording, so this is how ror draws that atmosphere and sunlight under a sea, not missing data.
  - **The water from below** is a rippled sheet in Studio (the map's `WaterBottom`, a Pebble mesh). ror draws it as a flat tint, so the sky shows clear through it.
  - **Not the same by design:** Studio's shots are its viewport's shape (1332 by 638 here) and ror's 1280 by 720; Studio's phone view is its live HUD at the window's size, dev panels and all, and offline's is the HUD for a phone.
  - So offline sheets are for poses, contacts, silhouettes and framing. Colour and light under water are Studio's to judge.
- **What only Studio showed.** The comparison's first Studio sheet had an idle shark at the surface that offline had 45 studs down. A rider's torso was shoving the shark it sat on: a Humanoid turns its torso's `CanCollide` back on, the torso sits inside the shark's box, and physics pushes the box out, 4.6 studs a second down under an R6 rider and 39 up under an R15 one ([riders](riders.md#avatars-proposed)). Offline nothing collides with a rider, so every offline check passed with the fault in. It also explains the land playtest's big hop, which had failed only in Studio.
- **What only the place opened from Roblox showed [2026-11-12].** Test1 with Team Create on hands a folder's children over in another order than the file downloaded from it. The server told the map's props apart by that order, and made 1,726 things of 252 props there while every offline check, and a local copy in Studio, passed: they all open the saved file ([destruction](destruction.md#prefabricating-proposed)). What goes into Test1 is playtested in Test1.
- **What only a phone showed [2026-11-12].** Three things in the user's first play of the published game that every check, offline and in Studio, had passed. Roblox's Text Size setting, a player's own, drew every word in the HUD 12 px bigger than its box ([ui](ui.md#hud-v2-in-the-game-built)): rur and ree don't draw text with it on, and Studio only once it is turned up by hand in a playtest's own Roblox menu, which is how the fix was tried, and how its first version was found not to work. The sunlit sea's ripple frames took the phone about 0.7 s each to make ready, and a third of every cycle was drawn with none ([water](water.md#the-riding-surface)): a PC has them ready within a frame. And its foam layer, judged from stills, turned and jumped in play: a still can't show what pops between frames, so what moves is judged from frames in a row or a recording.

### Our changes to ree [measured 2026-11-10]

On `../roblox-engine-emulator`'s `shark-evolution` branch, described in its `docs/engine.md` ("Shark Evolution's changes"). Two are fixes to bugs in 0.1.0, checked against Studio:

- **DataModel globals read live.** `workspace.Gravity`, `workspace.CurrentCamera.CFrame` and any chain through `game`, `workspace` or `script` were read once when a script loaded and never again: 0.1.0 compiled them as constants. The game's shark dived at 45° offline because `SharkController` kept reading the camera's first CFrame. The compiler now treats those globals as mutable, as Roblox does.
- **`CFrame:ToAxisAngle` at a half turn** returned not-a-number, which went through `SharkRig`'s root bone into the whole swimming body, then the camera. It now reads the axis from the diagonal there, and matches Studio on 18 rotations measured in Studio 0.745's edit mode.

The rest are additions that follow Roblox's documentation and are not measured against it:

- **`--run-context both`:** a playing client whose DataModel holds the server's side too. `IsClient()` and `IsServer()` are both true, as Studio's Run mode answers; `FireServer` reaches `OnServerEvent` with the local player, `FireClient` to it and `FireAllClients` reach `OnClientEvent`. `Context.SetLink(function(ToServer, Remote, Deliver))` puts a network between them.
- **`Context.ReadLine` and `Context.WriteLine`:** a harness takes orders from the program that started it while virtual time stands still.
- **`InputAction`:** `GetState` and `Fire`, with `StateChanged`, `Pressed` and `Released`. No key reaches an `InputBinding`; only `Fire` moves an action.
- **A blocky R15 rig** from `Players:CreateHumanoidModelFromDescription` on a server, beside ree's R6 one. 0.1.0 returned a Model with no parts, which `PeopleLooks` can't draw. Its sizes are the block rig's, written from documentation: a stand-in for code that walks a rig, not for how any avatar looks.
- **`Sound.IsPlaying`** reads what `Playing` holds, and **`Stats:GetTotalMemoryUsageMb`** and `GetMemoryUsageMbForTag` return the VM's own heap, where they returned nil.
- **`Context.SetAvatar(Rig, Model)`:** the avatar `CreateHumanoidModelFromDescription(Async)` copies for "R6" or "R15" from then on, in place of the block rig.
- **`AnimationConstraint` is a rigid joint.** A real R15 avatar comes with the Avatar Joint Upgrade's joints, not Motor6Ds, and 0.1.0 left such a rig's parts where the file had them (the first R15 rider measured 71 studs across). It now holds its attachments' parts as a Motor6D holds its own, with its `Transform`.
- **A recording keeps Humanoids.** 0.1.0 skipped them, and a Humanoid is what makes a model a character to ror: without it a recorded avatar drew in bare body colours, no shirt.
- **`REE_RECORD_SCREEN_GUIS=0`** leaves the player's ScreenGuis out of a recording. `tools/offline.py` sets it: the HUD in a session has placed itself for an 800 by 600 screen (ree lays nothing out), and ror drew it like that over a still.
- **Its own tests** (`cargo test --release --lib`): 531 of 537 pass. Two profiler tests fail because their expected tables have no global lookups and reading `game` live is one; two service tests need 2 GB of memory free.

After `git pull` there: rebase the branch, rebuild, rerun `ree_check.py`, `offline.py all` and `studio_check.py`.

### ree alone: the server test and harnesses

- **The check:** `python tools/ree_check.py` runs `tests/ree/ServerEat.luau` as a Studio server, then as a live server (`--studio false`). `-v` lists every check, and `--src DIR` runs it on another copy of `src/`. It exits 1 on a failed check or a script error.
- **Any other harness:**

```bash
REE_RANDOM_SEED=1 ree run --harness "$PWD/tests/ree/ServerEat.luau" --run-context server --seconds 900 --verbose --mount "ReplicatedStorage/Shared=$PWD/src/shared" --mount "ServerScriptService/Server=$PWD/src/server"
```

Stdout is one JSON object: `status`, `frames`, `errors`, `done` and `output`, a list of `{kind, message, time}` with the virtual time of each line. Use `--verbose` on any new harness: a member ree doesn't emulate only shows there, on stderr, as `[stub] X is not emulated; returned nil`, and the first sign otherwise can be a nil error several lines later.

`tests/ree/ServerEat.luau` makes 129 checks on the game's own server modules, on both server modes, in about 190 virtual seconds that take about 0.5 s. It covers:

- **Boot and joining:** life is laid out and a joining player gets a shark with the right attributes.
- **Eating whole:** a claim in reach is eaten and growth rises by what the answer says. The first valid claim wins, against another shark or the same one.
- **Claims that fail:** out of reach, an infinite or NaN time, an unknown school or fish, prey too big.
- **Claims from a stall:** a claim 3 s old is judged from where it says the shark was, one further off than its top speed covers isn't, nor NaN, infinite or empty positions and looks, nor anything older than `CLAIM_MAX_AGE`, and 45 claims delivered at once are all eaten.
- **The rewind limit:** a claim 30 s old is rejected, and so is one from the future.
- **The claim bucket:** past the burst even a good claim is dropped, 0.2 s later it works, and lying about the time doesn't refill it.
- **Fish coming back:** an eaten fish stays gone while a shark is near and returns once none is.
- **Hunger:** it starts after the delay and burns growth back to the base length.
- **A whole fight:** grabbed, torn repeatedly, re-bitten until eaten (15.5 virtual seconds and 7 tears against a fishing boat).
- **Hits and death:** hurt, killed, back at the start, safe for a moment.
- **Hunters:** heat sends them, one bites a shark that holds still, and biting one is answered by its size.
- **A school that flees** (2026-11-07): a shark's mouth coming near sardines scatters them (`FishScatter`), from a moment on; its fish dart away and sideways, not again straight away, and eating one scatters the rest.
- **What fights back** (2026-11-07): an NPC shark a starter bites comes back and takes hold of it (`EnemyGrip`), on its body, for a bite's time, the server having it on the shark; the shark can't bite it back past the grace; then a piece comes away and the shark's thrown off (`GRIP_TORE`), named by its species, taking growth; at its base the next bite can't kill it if it's an equal (or does, if it's bigger); it gives up in time. Charging, it turns no faster than its handling (`Tug.handling`). A hunter takes hold too, holds on as long as it said and throws the shark off.
- **The movement check:** a jump is pulled back, so is another somewhere new straight after it, and one that stays where it was seen last is pulled back when the grace ends.
- **Reset and leaving.**

To check it can fail, it ran against 15 deliberately broken copies of `src/` (2026-11-06) and caught all 15; nine more broke the claim's position in other ways, and after two got checks of their own it catches all nine. It doesn't cover Blink's encoding or NetGuard, which `tests/NetGuard.spec.luau` and the sessions do.

Its stand-ins, which stay in the harness: Blink's tables are wrapped to hand over the listener a packet would reach (a server run has no client), a shark's root is anchored and moved with `SharkService.teleport`, the services are started in `init.server.luau`'s order (if that order changes, change the harness), and `SharkBody`'s one `GetMass()` call is swapped for the same sum (0.1.0 reads mass, so that swap can go once it's been checked).

**Bites on bad connections.** `tests/ree/EatNetwork.luau` runs an honest client against the real `EatService`: it swims on the real `SwimStep` and claims as `Eating.luau` does, and its claims and positions reach the server on separate channels, with delay, jitter, loss and outages. It re-creates the client's decision instead of running `Eating.luau`, so a change to when the client claims has to go there too. Results: [Measurements](testing-and-performance.md#measurements). A session with a link (`Context.SetLink`) could run the real client on a bad connection instead; that isn't built.

Also tried in ree (2026-11-06): a leak census of 200 players joining and leaving (none kept alive on a live server), and the boundary profile (`--profile boundary`).

### rur: the HUD with no Studio [measured 2026-11-10, PC]

`python tools/hud_check.py` runs the game's own `src/client/Hud` in `rur-native` and makes the checks `tools/hud_playtest.py` makes in Studio, on the same 17 screens and 6 chat screens with the same pass marks (it imports that file's lists and box arithmetic): 146 checks in about 9 s, three runs at once, and a picture of every screen in `tools/shots/hud_offline/`.

- **The fixture.** `tests/rur/Hud.luau` starts the HUD as `init.client.luau` does, on a stand-in shark, then plays a list of timed steps (`HudDevice`, presses, ghosts, reads) and prints what each read. `rur-native sequence` gives several pictures and the script's output from one run of 0.4 to 1.5 s.
- **Its stand-ins:** Blink's two remotes (the settings pane loads the music, which loads the client's network module), a shark model with the server's attributes, the icon sheet read from `art/ui/hud_icons.png` through a `file://` address (nothing uploaded is needed), and `Hud.ghosts(19)` called directly.
- **Keys.** The release doesn't run the Input Action System, so a press calls what `Hud.luau`'s `keys()` connects to each action, and the check confirms all 14 actions exist with the right keys. Taps are real: rur's pointer presses the rail's Backpack button and a hotbar slot.
- **Fonts.** Nunito's Bold, Extra Bold and Black faces are Roblox cloud fonts. One run with `RUR_ASSET_REPO` set to `../roblox-ui-renderer` fetched them with no login into rur's cache (`%LOCALAPPDATA%/rur/assets`), done on this PC on 2026-11-10. Without them rur measures that text in Regular, which is narrower, and says so.
- **One known difference.** With those faces cached, on the small window with chat open, rur can't settle the quest list's height where the hotbar caps it: `Quests.fitPanel` flips it between two values a pixel apart on every pass until the engine's re-entrancy limit stops it (1,320 size changes in 2 s). Studio settles the same screen with no error, checked the same day. `hud_check.py` notes it and doesn't fail on it (`KNOWN`); anything else from `fitPanel` still fails.
- **It can't check:** a key reaching its action, Roblox's real top bar and chat, safe areas on a device, players' faces, or how any of it feels under a thumb.
- **The HUD over a picture.** `python tools/hud_overlay.py out.png ["<a screen's spec>"]` runs the same fixture on a see-through background with the stand-in screen's dark backing off (the fixture's `backdrop` step), and keeps the picture: the real HUD's layout for that screen, its safe area and Roblox's two buttons, with the fixture's stand-in numbers. An iPhone 14 by default, 1688 by 780 pixels, 1 s. `--over picture.png` lays it over one.
- **It can fail.** Twelve deliberately broken copies of `src/` (a wrong key, a missing action, the quest list too wide, text too small, the top row 4 px low, a window off centre, too many GuiObjects, a script error and so on) all failed, each on the checks expected.

### ror: 3D with no Studio [measured 2026-11-10, PC]

- **Assets.** ror draws a mesh or an image by its asset id, and Roblox refuses both to a download with no login (HTTP 401, "Authentication required to access Asset"). No login is used here ([Rules](#rules-decided)). `tools/asset_pull.py` gets them another way: Studio is signed in as the developer, and in edit mode it opens what the place's creator owns as an `EditableMesh` or `EditableImage` and says what's in it. For each id ror reports missing, the tool asks Studio through its MCP server and writes the answer where ror looks for a download (`.cache/ror/assets`, in ror's cache layout, marked as read from Studio). A mesh is written as a FileMesh 4.00 from its vertices, faces, bones and weights: the uploaded geometry and skinning, not the uploaded file byte for byte (no levels of detail, flat tangents). An image is written as a PNG, losslessly. Studio's MCP server cuts a reply at 100,000 characters, so an answer is kept in Studio's `_G` and handed over in slices. It only reads; nothing in the place changes and nothing is uploaded. On 2026-11-10 it read about 545 assets for Test1 in about 16 minutes over three runs (193 meshes, the rest images), none refused; `python tools/asset_pull.py --list` says what's kept (170 MB). ror names one missing thing a part, a mesh before its colour map, so the tool asks again until a pass names nothing new.
- **Its own state.** `tools/ror_path.py` gives ror `.cache/ror` as its state folder, `ROR_TRANSCODES=0` (the uploaded image, which the pull keeps, not Roblox's transcode of it) and a memory floor of 0.5 GB (ror's default waits for 4 GB free, which this PC rarely has with Studio open).
- **`python tools/ror_shots.py`:** `model <names>` or `--all sharks|fish|parts` (four views each), `place` (the saved map), `cost` (`ror cost`: draw calls and triangles by view), and `session DIR --at 4,8.5` or `--every 2` (stills of a recording through the game's camera). A model takes 2 s. The test tank's map: 4,476 parts, 11 draw calls and 14,000 triangles a view on average over the three densest spots, 14 at most (`cost --sweep 3`): at Studio's top quality, by ror's rules, not checked against Studio or a phone here.
- **Pictures of a playtest.** `python tools/offline.py playtest.py --shots` records the session (`ree record`: `scene.rbxm`, `playback.json`, `camera.json`, `events.json`, about 110 MB for 30 s, kept under `.cache/rec/`) and, when play stops, has ror draw each `shot()` the playtest took at its moment, through the camera the game had then, a playtest's own camera override included. About 7 s a picture.
- **Limits for this game:**
  - It aims at what Studio draws at quality level 21, not what a phone draws.
  - Terrain isn't drawn (the game uses none). With `--map` the sea is in the picture: the surface, foam, splashes, sun rays, bubbles and the blue under it, as the map's client makes them. Set beside Studio ([Agreement with Studio](#agreement-with-studio-measured-2026-11-10-pc)) it's close above the water and paler and bluer under it; a splash is as white in Studio.
  - A recording names things the saved place doesn't: the water's beams and flipbook frames, a sky the time of day puts on. `SE_STUDIO_NAME=Test1 python tools/asset_pull.py .cache/rec/<name>/scene.rbxm` looks at five moments of the recording and reads what's missing from Studio (18 more for the capture's recording). A still says how many things it couldn't load.
  - A session's own HUD isn't in its pictures: ree lays nothing out, so the recording leaves the player's ScreenGuis out. A playtest's `phone_shot()` gets the HUD for a phone laid over it instead (`tools/hud_overlay.py`).
  - A model that isn't uploaded has no id to pull. Trying one before upload still needs `tools/fish_local.py` or `tools/parts_local.py` in Studio, or a mesh file written from Blender, which isn't built.
  - Its accuracy figures (98 to 99% of pixels within 2 of 255) are its authors', from other games.

### The animation review offline [measured 2026-11-10, PC]

`.claude/skills/animation-review/scripts/capture.py` runs unchanged through `tools/offline.py` with `--shots --map`: it plays the game in ree on the saved test tank, sets up each moment, freezes the looks, binds its camera for each angle and takes its shots. The session is recorded, and when play stops ror draws every shot through the camera the script had set, then the script stitches its sheets and filmstrips as before, into `tools/shots/review/<run>/`.

- **Timing.** Two rigs, four moments and one filmstrip (76 pictures): 2.7 minutes, 25 s of it the session. The same in Studio took 1.8 minutes. Stills are drawn three at a time (`SE_ROR_JOBS`), and one ror's render service drops is drawn again alone.
- **A shot is the last frame drawn.** It's taken half a frame before the call's moment: the frame in progress hasn't drawn yet, and what the script does next (unbinding its camera, binding the next angle) happens before it does. Without that every angle showed the next one's view.
- **The rider is the developer's avatar** as Studio built it once (`tools/avatar_pull.py`; `--avatar dummy` for Roblox's default one, `block` for ree's plain blocks): its own proportions, hair and jacket, in the rig asked for. Its pants don't show and its R15 head is Roblox's classic one ([Sessions](#sessions-the-whole-game-in-ree-measured-2026-11-10-pc), Avatars).
- **The phone view** is drawn at an iPhone 14's shape (1688 by 780, then scaled to 390 points high) with the game's HUD for that phone over it. Studio's phone view is its own window scaled down, with the PC layout.
- **The air moment is a real leap.** It used to put the shark 24 studs above the sea with a teleport. That shark isn't airborne (only one that leaves the water rising is), and the swim step pulls it straight down to the surface at 78 studs a second, so every air sheet, Studio's too, showed it landing in its own splash. Now the camera pitches up and the shark swims up hard with the boost held, as `tools/playtest.py` leaps, and it's frozen 0.2 s after it leaves the water; the camera is levelled again afterwards.
- **Three faults in the capture itself, found here and fixed for Studio too:**
  - Its teleport back to the same spot before each moment only worked the first time: an attribute set to the value it already has tells nobody. Every later moment started wherever the last ended (a shark against the tank's wall). Each teleport now differs by a hair.
  - The game's own camera was shot last, after the angles. It follows the shark's physics body, which swims on under a frozen look, so in every moment that moves the phone view had left the shark behind. It's shot first now.
  - The angle cameras took their heading from the same moving body, so in a turn they swung round the frozen shark from one shot to the next. The heading is held at the freeze (`ReviewLook`).
- **Compared with Studio:** [Agreement with Studio](#agreement-with-studio-measured-2026-11-10-pc). `python .claude/skills/animation-review/scripts/compare.py <studio run> <offline run>` sets two captures of the same moments one over the other, angle by angle, and prints how far their average colours are apart.

### Rules [decided]

- **No Roblox cookie, ever.** ror and rur can take a `.ROBLOSECURITY` cookie for assets the public route refuses. It's a full login, and their docs suggest a separate account for it, which [Uploading to Roblox](../../AGENTS.md#uploading-to-roblox) forbids. Assets come from an open Studio instead (`tools/asset_pull.py`), which uses no credential of ours.
- **Only what Studio opens.** Studio refuses to open for reading what the place's creator doesn't own ("no permission to load asset"): a marketplace shirt, Roblox's default head. Nothing here gets round that (no reading Studio's own download cache, no photographing an image off the screen) without the developer's say. The tools stand something in or leave it off, and say which.
- **Nothing uploads.** A search of all three found no Roblox upload endpoints. These tools don't change the upload rules: everything there still applies before anything goes up.
- **No performance claims.** Nothing here counts as a phone measurement. ree's numbers compare versions on a modelled clock, at desktop prices or times 2.77 for `--device phone`: a conversion, not a measurement.
- **A pass offline isn't the last word on what offline can't see.** Before a change to how something looks, feels or loads is called finished, the Studio playtest or a phone still confirms it. For server logic and the HUD's layout, the offline checks are the check.
- **GPL.** All three are GPL-2.0-or-later, and built binaries GPL-3.0-or-later. Running them doesn't affect the game. Copying their code into it would, so they stay in their own folders, and our changes to ree stay in its checkout.
- **Young projects.** 0.1.0 came out on 2026-11-09 and their interfaces may change. Note the version or commit a result came from.

## Invariants

- Nothing from these tools ships in the place.
- No game code changes to suit them. The one change made alongside this work, a nil check on `LocalPlayer` in `SharkLooks.start`'s Studio-only block, is for Studio's own edit mode, where the looks check runs.
- A stand-in for what a tool lacks lives in the harness or fixture, with a comment saying why, never in `src/`.

## Tests

- `python tools/ree_check.py`: 129 of 129 as a Studio server and as a live server, on the 0.1.0 release and on our build (2026-11-10); 187 of 187 with breaking's 58 (2026-11-11, our build).
- `python tools/offline.py all`: 9 playtests, 149 checks, all passed, 76 s, the developer's avatar riding (2026-11-10). With breaking: 11 playtests, 203 checks, all passed, 45 s (2026-11-11). With solid vehicles and the path walk: 223 checks, 51 s.
- `python tools/offline.py all` (2026-11-13): 13 playtests, 248 checks, all passed at `RUR_EPOCH=1794510000`, with what needs the engine's physics noted (land 5 and 3 noted, breaking 42 in the dev world and 33 on the map, each with a boat's and a stand-in deck's carry noted, the spawner 19 on the map); at `1794520000` the map's megalodon pair fails (Time, above).
- `python tools/studio_check.py`: 35 of 35 in ree; `--studio`: 35 of 35 in Studio (2026-11-10).
- `python tools/hud_check.py`: 146 of 146, one known difference noted (2026-11-10).
- `bash tools/check.sh` runs `ree_check.py` and `studio_check.py` when ree is installed.
- In Studio on Test1 after the Avatars collision group: `tools/rider_playtest.py` 16 of 16, `tools/land_playtest.py` 8 of 8, its big hop included, and `tools/bite_playtest.py` 35 of 35 twice after 34 once (a carcass's last bones still drawn 8 s after it was eaten, not seen again) (2026-11-10).

## Open questions

- **Four offline checks failed unexplained [2026-11-12; explained 2026-11-13].** The dev-world megalodon wrecking an attack sub, and the bite playtest's carcass ("the last of it is eaten", "and what's left of its bones goes"), passed and failed with no change to the game between. It was the hour ree's clock starts in (Sessions, Time): pinned with `RUR_EPOCH`, they pass. Which checks an hour breaks changes as the game does, so a suite run says its epoch.
- **`tools/place_local.luau`** writes the saved place back out through Lune's serializer (3.6 MB against the download's 3.0 MB). Studio opened it and both break playtests passed on it (2026-11-11), with the map, its water and the imported meshes; nothing else in it was compared with the download.
- **The same playtest, both ways, the same day.** The nine pass in ree; a Studio run of each beside it, compared line by line, would show how far to trust the numbers and not only the passes.
- **A network between the sides.** `Context.SetLink` exists and nothing uses it. With it the real client could play on a simulated bad connection, which would replace `EatNetwork.luau`'s re-created client.
- **ror under the sea.** Its picture is paler and bluer than Studio's there, and the water's underside has no ripple. Whether that's its Atmosphere at this haze and density, the sun through the surface, or the Pebble sheet isn't worked out; `ror compare` is its authors' tool for that.
- **The developer's pants.** A marketplace item Studio won't open for reading, so the offline rider has bare legs. Showing the image in a GUI in Studio and photographing it twice, on black and on white, would recover it; not done without their say ([Rules](#rules-decided)).
- **Physics offline.** A session's stand-in moves a shark by its movers and stops it at the map. It has no collisions between parts, which is why a rider shoving its shark passed. Whether to give it that much is open.
- **Models before upload.** A mesh file written straight from Blender would let ror draw a model that has never been uploaded, which fits the upload rules better than anything else here.
- **rur's quest list.** Whether the pixel flip is rur's layout timing or a real weakness in `fitPanel` that Studio's rounding hides.
- **Upstream.** The two fixes are bugs in ree 0.1.0 its authors would want. Nothing has been reported; the developer chose local patches only.
- Whether `tests/ree` should grow a session-based test of its own (the client on the saved map with every species spawned), run by `check.sh`.

## History

- 2026-11-21 — `hud_check.py` gained `quiet`, `fallback` and `--sheets none|buttons`, a read of text holds and of what the HUD writes at rest (335 checks, 12 s); the suite is 302 checks in thirteen playtests, with new ones for a far giant by quality level, people's animation, one avatar a frame, pieces at rest, a far carcass waking, and someone else's crash; the fixture tells the HUD of a level change through `Quality.onChange` — the user: "Lower memory usage ingame using any means, especially on mobile. Also improve performanc in general".
- 2026-11-14 — A session takes `census` and `holders` orders (ree's `Context.Census` and `Context.Holders`), and `tools/soak_playtest.py` uses them to find what a long session never lets go — the user: "Try to lower the game's memory usage, especially on mobile, and remove any memory leaks during extended real play or possible scenarios".
- 2026-11-13 — The start hour (`RUR_EPOCH`) explains the offline checks that passed and failed with no change; what needs the engine's physics on land, now that the engine moves a shark there, is noted offline and checked in Studio; the spawner's pufferfish check puts its shark back at its base first (offline on the map it had grown big enough to eat them).
- 2026-11-12 — `hud_check.py` plays what opens and closes what with real input from rur's own pointer and keyboard (`tools/hud_behaviour.py`, eight scenarios), 247 checks in all; `hud_film.py` films the HUD's motion into filmstrips. rur's model of Roblox's input (a press goes to the first button under the pointer, the frames over it seeing it too) found that a tap inside an open window also reached the dimmed screen under it and closed the window, which Studio confirmed with Roblox's own mouse (`tools/hud_input_playtest.py`). Studio showed what rur can't: Roblox's chat window, its Performance Stats bar and the Rojo plugin's notifications each take the clicks over them, though the first two show little and the last nothing.
- 2026-11-12 — Noted what only a phone showed, from the user's first play of the published game: the player's Text Size setting, the time a phone takes to make a material ready, and motion that stills pass. `hud_check.py` has 177 checks on 18 screens.
- 2026-11-12 — Noted what only the place opened from Roblox showed: its children come in another order than the saved file's, which broke the gathering of the map's props in Test1 with every offline check passing. The server harness has 4 checks for gathering props.
- 2026-11-11 — `break_playtest.py` also wrecks an attack sub with a megalodon (30 checks in the dev world, 23 on the map; `--bare` for the wreck as blocks), the server harness has 27 checks for vehicles, and the eat playtest's kill check allows for its own top-up landing just after the kill, a race in the test that the new timing exposed — the user, asked whether to build ramming for vehicles next: "Yes, vehicles".
- 2026-11-11 — `break_playtest.py` joins the suite twice, in the dev world and on the map (11 playtests, 183 checks), the server harness has 31 checks for breaking, and `tools/place_local.luau` writes a local copy of the saved place with `src/` as it is now, to playtest in Studio without touching the published place — the user: "add prefabricated destruction Physics to the game".
- 2026-11-10 — Offline riders are real avatars (`tools/avatar_pull.py`, our ree's `Context.SetAvatar`, AnimationConstraint joints and Humanoids kept in recordings), the review's phone view has the game's HUD for a phone (`tools/hud_overlay.py`), its air moment is a real leap, and a Studio capture was set beside the offline one (`compare.py`): alike above the water, paler and bluer under it. The comparison found riders shoving their own sharks in Studio, which no offline check could see ([riders](riders.md#history)) — the user: "Try to fix the limits. Use my avatar or a dummy. And compare too."
- 2026-11-10 — The animation review's capture runs offline (`tools/offline.py ... capture.py --shots --map`), and `--map` sessions start the map's own scripts, so the sea is drawn. Three faults in the capture were fixed on the way (its teleport, the phone view shot last, cameras turning with the body). The stand-in rider rigs are coloured — the user: "Yes, do it", and "also why cant offline do the water".
- 2026-11-10 — The offline tools became the first stop. All three installed through Rokit at 0.1.0. Our build of ree runs the whole game, both sides, and the nine Studio playtests run against it unchanged (`tools/offline.py`, 146 checks, 73 s); two bugs in ree 0.1.0 found and fixed on the way. The HUD is checked in rur (`tools/hud_check.py`). ror draws the game's models, map and recorded sessions from assets read out of Studio with no login (`tools/asset_pull.py`, `tools/ror_shots.py`). `tools/studio_check.py` runs in ree by default; it had been failing in Studio since `DevPlayMove`, and its far-camera check since Sight's once-a-frame view, and both are fixed — the user: "Work on getting all our workflows using these instead of mainly studio so everything is easier", "If one of the repos is missing something then feel free to add it to our version", and local patches only.
- 2026-11-07 — `ServerEat.luau` covers schools scattering and creatures fighting back (118 checks); `EatNetwork.luau` bites fights by their real body, hears of scatters late as a client would, and ends a fight the shark loses — the user: "Make certain enemy species swim away when you get near or when you attack one. Make others fight back, like the enemy sharks", and the hitbox change.
- 2026-11-06 — `ServerEat.luau` covers claims that say where the shark was, and `EatNetwork.luau` has no variants now that's built — the user: "Yes, build it".
- 2026-11-06 — `tests/ree/EatNetwork.luau` and `tools/ree_check.py --network`: bites on bad connections — the user, asked whether to test them: "Yes, test them".
- 2026-11-06 — Page created. ree built and run on the server's eating, growth, bites and hunters (`tests/ree/ServerEat.luau`, `tools/ree_check.py`), which also showed a hole in the movement check's grace ([shark-movement](shark-movement.md#server-checks-decided)); rur and ror noted from their docs — the user: "note all them in the wiki for possible uses in the future to speed up my future requests and improve them. And try ree please."
