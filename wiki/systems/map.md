---
title: Map
status: in progress
code: [prototypes/map/tools/mapgen.py, prototypes/map/tools/testmap.py, prototypes/map/builder/, prototypes/map/src/shared/Map/MapLooks.luau, prototypes/map/src/client-water/Look.luau, prototypes/map/src/client/Explore.luau, prototypes/map/src/server/init.server.luau, prototypes/map/tools/game.py]
decisions: [D8, D14, D15]
related: [rendering, water, size-tiers, food-chain, people, fish-simulation]
last_verified: 2026-11-01, uncommitted prototype (built in Studio, not measured on a phone)
---

# Map

## Summary

Brickwater Bay is the first map: one open ocean about 5,600 studs across with an island town, built from stud-style parts. Spawn is a bright, shallow, safe lagoon. Biomes ring outward from it with depth and danger, each with one colour, one silhouette and one signature life. Landmarks that break the surface stand on every bearing. The deepest place, the Sunless Grotto, lies directly under spawn, reached through the Blue Hole. The layout follows the research report on Wuthering Waves and Subnautica ([reports](../../reports/Wuthering%20Waves%20and%20Subnautica%20environments.md)): per-biome colour data, a ring-and-depth map, one giant landmark, and an empty, dark edge.

The map exists as a prototype in `prototypes/map/`. A script generates and builds it in Studio, and nothing in it is measured on a phone yet.

## Spec

### Layout [proposed]

North is -Z and sea level is y = 0. Every position is in studs.

| Place | Where (x, z) | Size | Depth or height | What it is for |
|---|---|---|---|---|
| The Lagoon (spawn) | centre (0, 300) | ellipse 1,280 × 940 | floor -24, rising to -14 towards the beach | S sharks, swimmers and snorkellers. No threats |
| Rainbow Reef | ring round the lagoon | crest band about 130 wide | crest -12 (-10 to -14); outer slope to -82 | Reef fish, pufferfish, lionfish, divers. Coral is densest here |
| Reef channels | through the crest | North Pass 210 wide, East Pass 160 wide, six channels 36-50 wide | -28 | The channels fit sharks up to M; the passes fit XL sharks two abreast |
| The Blue Hole | centre (330, 160), inside the lagoon | 172 across | open from the lagoon floor down to the grotto floor (about -540) | The way down to the deepest place, right beside spawn |
| Sunless Grotto | under the lagoon, centre (330, 170) | ellipse 660 × 540 | floor about -540, domed ceiling -395 to -335 | Glowing crystals and plants, a giant stone head. Cave life |
| Studport Island | centre (0, 1120) | ellipse 1,880 × 800 | beach 1-9; town plateau 13; park hill to about +100; south cliffs +40-50 | The town, people, the beach |
| Studpoint islet and its lighthouse | (700, -265) | rock about 260 across | rock top +34; light at about +140 | North-east bearing; the surf break on the reef |
| Turtle Flats | centre (1380, 640) | radius 520 | -50 | Seagrass meadows: turtles and stingrays |
| Drowned District | x -1700 to -780, z 420 to 1360 | about 920 × 940 | streets at -60 | The old town the sea took. Divers, eels, giant crabs. S-L sharks |
| Kelpwood | centre (-1120, -900) | radius 600 | -100 ± 16 | Sardines, squid, barracuda |
| Galleon Graveyard | centre (1620, -860) | radius 640 | -152 | Spear divers, mines, treasure |
| The open shelf | between the biomes | - | about -112 | Tuna schools, orcas, sunfish. Four seamounts rise to -26 |
| North Drop | z about -1300 | - | -140 to -720 over about 240 | The edge of the shelf |
| The Abyss | z -1500 to -2700 | the full width | plain -720; trench to about -1,100 along z ≈ -2140 | Giants, jellies, giant squid; a 420-stud whale fall at (-620, -2000) for scale |
| Mount Brimstud | (-2330, -470) | about 900 across at the waterline | terraces up to 388, rim 395, lava bowl 326; flanks to -270 | The one giant landmark: smoke, lava falls, hot vents |
| The Rusty Rig | (1450, 1880) | 72 × 72 deck | deck +30, on a rise at -96 | South-east bearing; mines and debris round it |
| The south shelf | z 1550 to 2350 | - | about -150 | Open water south of the island |
| The Edge | past x = ±2740, z = -2740, z = 2350 | band about 330 wide | falls to -2,000 | The boundary |

Every bearing from spawn has something that breaks the surface:

| Bearing | Landmark |
|---|---|
| South | the town |
| North-east | the lighthouse, with the big galleon's masts farther out |
| West | the drowned clock tower, whose roof is about 44 studs above the sea |
| North-west | Mount Brimstud and its smoke |
| South-east | the rig, with its flare |

These landmarks are Models with `LevelOfDetail = StreamingMesh`, so they can show past the streaming radius.

### Scale [proposed]

Sizes are set for a default avatar, about 5 studs tall, and for the shark tiers: S 8 to 19 studs long, M 25, L 40, XL 55, XXL 78 ([size-tiers](size-tiers.md)).

| On land | Value |
|---|---|
| Storey | 12 |
| Door | 4.4 × 8 |
| Window | 4.6 × 6.2 |
| Railing height | 3.5 |
| Street | 32 wide, with 8-stud sidewalks |
| Lane | 26 wide |
| Promenade | 30 wide |
| Pier | 20 wide, deck 14 up |
| Beach and town steps | 1 stud, so avatars walk up them |

| Under water | Width | Fits |
|---|---|---|
| Reef channels | 36-50 | M or smaller |
| Reef passes | 160-210 | XL |
| Drowned streets | 48-56 | L |
| Kelp lanes (between cluster centres, at least 130) | 60-150 | L |
| Blue Hole | 172 | L-XL |
| Grotto | 540-660 across, 150-200 tall | XXL |
| Abyss | 1,200 wide, 700-1,100 deep | Giants to about 500 long |

- The lagoon is 14-24 deep. An XXL shark is cramped there on purpose: spawn is for small sharks.
- Open water is meant to feel open. The open shelf gets only sparse rocks, at least 60 studs apart.
- The town plateau (13) and the pier deck (14) sit clear of the swell's crests, which reach about 9 studs ([D15](../decisions.md#d15-gameplay-follows-the-swell)). The beach climbs to 9, so crests wash up it.

### Terrain [proposed]

`tools/mapgen.py` builds the terrain from a height field in 8-stud cells (768 × 768), shaped from the places above plus value noise.

**Terraces.** Heights round to terraces whose steps grow with distance from the sea surface:

| Height band | Step |
|---|---|
| Beach and town (0 to 10) | 1 |
| Hills | 4 |
| Down to -12 | 2 |
| -12 to -40 | 4 |
| -40 to -120 | 8 |
| -120 to -300 | 16 |
| -300 to -760 | 32 |
| Deeper | 64 |

Mount Brimstud is a stack of broad terraces at 2, 36, 84, 140, 200, 262, 326 and 388, with cliffs between, like a brick-built mountain.

**Blocks.** Open water merges into bigger cells: 16 studs from -40, 32 from -130 and 64 from -400. Cells with equal top, bottom and ground kind merge greedily into boxes, up to 2,000 studs a side, below Roblox's 2,048-stud part limit. A box reaches down only to its lowest neighbour's top, rounded down to 8 studs (32 in the deep), so neighbours along a contour merge.

**Caves.** The grotto is a void in the height field: its cells get a floor block and a roof block. The Blue Hole's cells have only the floor.

**Result.** 30,557 terrain parts [measured 2026-11-01, mapgen].

**Colour by depth:** the terrain builder (`builder/Terrain.luau`) tints each box's ground colour by the depth of its top, along a ladder from warm sand through turquoise to deep blue: the colour at each depth, and how much of the ground's own colour it replaces, from none at 4 studs through 16% at 12, 38% at 24, 68% at 40, 80% at 64 and 90% at 110 to all of it from 170. The bay's depths fall almost directly on the real sea's hue ladder at 1 stud = 0.28 m ([the ocean look report](../../reports/Ocean%20look%20film%20and%20game%20rendering.md)). It costs nothing per frame, survives every graphics level, and adds no parts, as each box is already one part. The shares stay low in the shallows so sand reads as sand from below: at 28% and 50% it read icy under water (Studio, 2026-11-05). Rebuilding terrain is what changes it: clear `Map.Terrain`, then `build.py terrain`.

**Coast lines:** both generators also write `MapData.COASTS`, the waterline and each reef's breaking line, from `tools/coastlines.py`, for the foam strips ([water](water.md#foam-proposed)) and, on both server and client, for the swell to still towards shores ([water](water.md#swell-proposed)).

### Biomes and looks [proposed]

The client reads a 32-stud biome grid (`MapData.biomeRows`, one letter per cell). It blends the looks of the four cells round the camera and eases towards the result at 12 Hz, with a time constant of 1.6 s (`Look.luau`). A look within `LOOK_SAME` 0.001 of the one last written to Lighting (a quarter of one step of an 8-bit colour, in every number and channel) isn't written again (2026-11-09): the blend never quite arrives, so it used to write its twelve properties twelve times a second however still the camera was, and each write has the engine light the scene again. Crossing the surface switches at once, behind a blur pulse, as the water's look does.

Each biome is one record (`MapLooks.BIOMES`), after Subnautica's per-biome water settings:

- Atmosphere density, offset, colour, decay, glare and haze.
- A near-neutral grade: tint, saturation, contrast, brightness.
- The two ambient colours.

Fog hues differ in lightness as well as hue. In order, lightest first:

| Biome | Fog colour (RGB) | Reads as |
|---|---|---|
| lagoon | 98, 224, 228 | bright aqua |
| reef | 62, 198, 232 | clear cyan |
| flats | 92, 202, 178 | green-teal |
| shelf | 50, 152, 212 | open blue |
| kelp | 122, 178, 108 | yellow-green |
| sunken | 112, 148, 216 | violet-blue |
| wrecks | 82, 138, 152 | murky grey-teal, no saturation |
| volcano | 124, 94, 78 | warm amber-brown |
| drop | 40, 102, 170 | dark blue |
| grotto | 56, 42, 108 | violet |
| abyss | 26, 46, 98 | indigo |
| edge | 6, 9, 18 | near black: the warning |

**Depth.** Deep places are dark because their ambient light is low and their fog is dim, not because their fog is thick. Every look dims linearly with depth, from 40 studs down (`DIM_START`) to 600 (`DIM_FULL`), where it reaches its floor of 0.62 (`FLOOR`).

**Muted** (2026-11-07). Every biome's fog colour and decay are pulled `MapLooks.UNDER_MUTE` 0.25 of the way to a grey as light as they are (by luminance), so the water reads calmer and the creatures in it, which the grade leaves their own colours, stand out more. The table above is before that. The sea's top colour (`surface`) and the look above water aren't touched. The user: "You can also make the undersea more muted if you want", with "add a bit more colour variance to each species while keeping them easily visible". In Place1 only so far (pushed by hand, the map's tools not rerun); the Shark Playtest place hasn't got it.

**No black.** No fog reaches black except the Edge's. Glow (Neon) carries the deep: crystals, glowing coral and plants, the whale fall's bacterial mats, the lava.

**Grade.** The grade's tint stays near white, because it scales every pixel, the player's shark too ([rendering](rendering.md#depth-zones-proposed)).

**Glare.** Every underwater record has a little glare, since Roblox documents Atmosphere's Decay as needing Glare above 0.

**The sea from above:** each biome's look also holds `surface`, the sea's top colour there, and `rough`, how much it breaks into whitecaps with open sea at 1: lagoon 0.06, flats 0.5, reef 1.8, land 0. The look blends `surface` across the four nearest biome cells like the rest and eases it over about 2.5 s ([water](water.md#look-proposed)); `rough` is read from a point's own cell.

### Sky and time of day [proposed]

Each preset has its own painted skybox, from `tools/make_sky.py`: six 512² faces worked out per pixel from where they look, so the gradient and clouds carry on across faces, with white rationed so foam stays the brightest thing near the player. Clouds lie on a flat ceiling, so they shrink into the horizon. The lower half is painted to match the depth sheets ([water](water.md#look-proposed)). `make_sky.py test` tries one without uploading; `upload` uploads what changed and writes the ids into `MapLooks.SKIES`. There is no running clock. Instead there are four presets (`TimeOfDay.luau`), each client setting its own. Since 2026-11-21 the map's server also sets Day's faces on Lighting's Sky as it starts, before anyone joins: the place's own Sky is Studio's default, three 1,024-pixel faces (16.8 MB as a client holds them, and a Sky isn't streamed) which every joining client fetched for the moment before its `TimeOfDay` swapped them for Day's, and now never asks for. Not measured in Studio yet. The presets:

| Preset | ClockTime | Brightness | How much the underwater looks dim |
|---|---|---|---|
| Day | 14.3 | 2.6 | 1 |
| Golden hour | 17.7 | 2.2 | 0.82 |
| Night | 0.6 | 1.1 | 0.55 |
| Dawn | 6.4 | 1.8 | 0.8 |

Each preset also sets the sun's colour shift and its own above-water look. At night the deep's glow takes over.

The static lighting is:

- `LightingStyle` Soft, with `PrioritizeLightingQuality` off (D8: not Future lighting).
- No depth of field and no sun rays.
- Bloom at intensity 0.35, threshold 1.6.
- GeographicLatitude 18.

### Stud style on parts [proposed]

The map is built from Parts, not meshes. Studio's MCP can upload images but not meshes, and meshes need the 3D Importer.

**Plates and shades.** Each part has one flat colour, varied by about 2-4% from its neighbours (plate variation).

**Materials.** The stamps come from 13 MaterialVariants (`SE_*`, in `MaterialService.SE_Map`). Each one's colour map is a stud-style ink drawing (`tools/textures.py`) baked over light grey, and the part's colour multiplies it.

- **Studs and inlets are Roblox's own** (user, 2026-11-01: "for any models or builds that use studs, make sure it uses one of the roblox official stud textures"). Every stud, inlet and small stud cluster is a cell of the engine's Studs or Inlet surface texture (`art/roblox/surfaces.png`) turned into ink, at Roblox's own layout of one stud per stud.
- **The engine's own surfaces wouldn't do it.** A Part's `Studs` surface shows only on the Plastic material, and the map's parts use these MaterialVariants.
- **Uploaded and applied (2026-11-01).** `tools/textures.py upload` sent the 20 changed images through the open Studio, and the map's 10 MaterialVariants with studs (`SE_Studs`, `SE_StudsFull`, `SE_Inlets`, `SE_Plain`, `SE_Rock`, `SE_Sand`, `SE_Stone`, `SE_Bricks`, `SE_Metal`, `SE_Asphalt`) were pointed at them in the open place. Coral, planks and shingles have no studs and keep theirs. The place shows them once it's saved.

- Sand, rock, stone, bricks, planks, shingles, coral polyps, asphalt and metal.
- Studs: random patches on a 32-stud tile, and full fields for plates.
- Inlets, and a plain plate with a faint checker.

**Cost.** One texture per material, whatever the number of parts, and no per-part instances.

**Brightening.** Parts using a material are drawn 1 / 0.8588 brighter to make up for the grey (`MapTextures.MV_BRIGHTNESS`).

**Glass and sails.** Window glass gets a decal with two cartoon glints, as the style guide asks; sails get a stitched-canvas decal.

### Props [proposed]

`mapgen.py` places about 8,200 props by dart-throwing within each biome's cells, each kind with its own spacing:

- **Coral:** brain, branching, table, tube and fan coral, anemones and sponges. About 2,600 on the reef's upper slope, 10 studs apart.
- **The rest by biome:** seagrass, kelp clusters, rocks, debris, mines, crystals, glowing coral and plants, black smokers, vents and basalt pillars.
- **On the island:** palms, umbrellas, beach huts and lifeguard towers.
- **Studport:** 82 buildings in mint's style and its streets.
- **The Drowned District:** 63 faded buildings, about a third collapsed.

Props under about 4 studs don't collide, so sharks don't snag on them.

**Things that break** (2026-11-11). The builder leaves each kind's parts loose in one folder (`Map.Props.palm` holds every palm's), so as the game's server starts it gathers them into one Model per prop, by a count of parts or by how far a part lies from its prop's first, and gives each a record to break by ([destruction](destruction.md#prefabricating-proposed)): 252 things from the test tank's 2,258 prop parts. Nothing in the saved place changes. A builder that made each prop a Model with its `Break` kind would save the guesswork.

**Constructors.** The builder's constructors (`builder/Props.luau`, `Town.luau`, `Landmarks.luau`) make each kind from Parts. All told, about 95,000 prop and landmark parts [measured 2026-11-01, build log].

### Building the map [decided for the prototype]

1. `python tools/mapgen.py` writes `build/terrain.json`, `build/props.json`, `src/shared/Map/MapData.luau` and the previews `shots/map_top.png` and `shots/map_depth.png`. `MapData` carries the biome grid, the shark and avatar spawns (`SPAWN`, `AVATAR_SPAWN`), the landmarks and the places G jumps to (`PLACES`), so the builder and the explorer work with either map (The test tank, above).
2. `python tools/textures.py upload` draws the textures and uploads the new or changed ones through Studio. Then it writes `src/shared/Map/MapTextures.luau`.
3. `python tools/build.py all` builds the map in the open place, through Studio's MCP server, into `Workspace.Map`:
   - It bundles `builder/*.luau` with the shared modules.
   - It sends the data in slices: 3,000 boxes or 700 props per call.
   - It also sets up the materials and the lighting, and adds an edit-only sea sheet and a spawn.
   - Each part of a prop gets a `Prop` number attribute, the prop's number within its kind, so the game can tell one prop's parts from the next whatever order a place hands them over in ([destruction](destruction.md#prefabricating-proposed)). `python tools/tag_props.py` gives a map built before 2026-11-12 the same tags. The game's server takes the tag off each part once it has read it, as it starts (since 2026-11-21, [destruction](destruction.md#prefabricating-proposed)): in the running game only, the place keeps its tags.
4. `python tools/install.py` copies the runtime scripts in, matching `default.project.json`, when Studio's Rojo plugin is on another project. It also turns off the water bake-off's own scripts.

### The test tank [decided for the prototype]

A small, plain map for testing the game quickly, built in place of Brickwater Bay (user, 2026-11-03: "Change the map into a smaller test map", choosing a plain test tank over a mini bay). `python tools/testmap.py` writes the same files as `mapgen.py` (`build/*.json`, `MapData.luau`, and a preview, `shots/testmap_top.png`), so `build.py all` builds whichever ran last, and `mapgen.py` then `build.py all` bring the bay back. Place1 has the tank since 2026-11-03.

| Part | Where (x, z) | Size | Depth or height | Biome |
|---|---|---|---|---|
| The whole tank | -400..400 on both | 800 × 800 | - | - |
| Open floor | everywhere else | - | -60, flat | shelf |
| The lagoon (spawn) | centre (0, 70) | ellipse 340 × 220 | -20, sloping to -60 | lagoon |
| The island | centre (0, 270) | ellipse 640 × 160 | a flat beach at 6 (32 studs deep from the waterline), grass at 12 | land |
| The reef patch | centre (210, -120) | radius 95 | crest -12 with 2-stud lumps, sloping to -60 | reef |
| The pit | centre (-200, -170) | rim radius 125, floor radius 50 | terraced funnel from -60 to -600 | drop, abyss under -560 |
| The edge | the outer 40 studs | - | falls to -400 | edge |

- **Sizes** (`testmap.py`): `HALF` 400, `FLOOR` -60, `LAGOON_FLOOR` -20, `BEACH_Y` 6, `GRASS_Y` 12, `BEACH_DEPTH` 32, `REEF_CREST` -12, `PIT_FLOOR` -600, `EDGE_BAND` 40, `EDGE_FLOOR` -400. Terraces as the bay's.
- **Props:** 252 of the bay's kinds: beach huts, a lifeguard tower, umbrellas, towels, sandcastles, palms and bushes on the island; seagrass, starfish, clams and rocks in the lagoon; 68 corals, anemones and sponges on the reef; rocks and seagrass patches on the floor; crystals and glowing coral on the pit's floor. 2,216 terrain parts and about 2,260 prop parts, against the bay's 125,000.
- **Spawn:** sharks at (0, -6, 40) in the lagoon; avatars on the beach at (0, 6.6, 210). G jumps between six places (`MapData.PLACES`): the lagoon, the reef, the pit, the pit's floor, the edge and the beach.
- **Nothing lives there by itself** (since 2026-11-03, user: "dont make the test tank spawn any mobs. Give me a spawner gui where I can choose to spawn them myself"): `MapData.SPAWNS` is false, so the server lays out no schools and heat sends no hunters. In Studio the spawner panel opens on its own; whatever you pick spawns ahead of your shark ([fish-simulation](fish-simulation.md#the-spawner-decided-for-studio-tools)).
- **What lived there by itself before** (Place1, 2026-11-03): 186 schools, 1,016 creatures, laid out in 33 ms (137 in the water, 14 on the surface, 17 in the air, 18 on the beach). 50 species are placed. Not placed: the kinds whose only biomes the tank lacks (turtles, eels, lionfish, the shark-brute), the giants and big ships, whose paths are hundreds of studs across, and the NPC sharks from L up, for the same reason. A few small NPC sharks (horn shark, spiny dogfish, swell shark, bonnethead, epaulette) missed too: rare species get `RARE_TRIES` 120 random spots over the whole map, and only 13% of the tank is lagoon or reef.

### Exploring the prototype [decided for the prototype]

Play in Studio. You start as your avatar on the promenade.

| Key | What it does |
|---|---|
| F | Switch to swimming as a brick stand-in shark, or back |
| 1-7 | Pick a shark size: S at 8, 12 or 19 studs, then M to XXL |
| W, A, S, D | Swim relative to the camera |
| Space | Up |
| Ctrl | Down |
| Shift | Boost |
| G | Jump to the next place (12 in the bay, 6 in the test tank) |
| T | Change the time of day |

The stand-in stops at the map and slides along it. This is a viewer for judging space at every size, not the game's shark movement ([shark-movement](shark-movement.md)).

### The game on the map [decided for the prototype]

`python tools/game.py` puts the game's own sharks and fish on the map in the open place; `python tools/game.py off` goes back to the explorer. It installs the map's scripts (`install.py`), then the game's from `src/`, and sets Workspace's `SharkGame` attribute, which both sides read as they start. It updates the scripts the place already has and removes the game's that are gone from `src/`. Since Studio's 2026-11-04 update its MCP can't parent a new script into a place, so if the map or the game needs one the place lacks, `install.py` and `game.py` stop before changing anything, and that script has to come in through Rojo. Updating only some of them would leave the map's client hanging at start on a `WaitForChild`, with no sea drawn.

To add new scripts, serve a small temporary Rojo project holding only those scripts and their parents, with `$ignoreUnknownInstances` true on every parent, on a free port (`rojo serve file.project.json --port 34899`), connect the place's Rojo plugin, read its change list, accept and disconnect; `game.py` then updates the rest. Name the project exactly as the place (`"name": "Place1.rbxl"`): Rojo otherwise offers to rename the place to the project's name. Place1 got `Shared.Water.Rogue`, `Water.Droplets` and `Water.Flow` this way on 2026-11-05, so its water matches `prototypes/`, with rogue waves and thrown droplets.

Never connect the game's own Rojo project (`default.project.json`) to a place with the map installed. It owns all of `ReplicatedStorage.Shared`, so accepting it deletes `Shared.Map` and replaces `Shared.Water.WaterConfig` with the game's small one. In play the map's server then waits forever for `Shared.Map`, and its client fails at `Flipbook:15` (`invalid argument #1 to 'create'`), which shows as `MapClient:12: Requested module experienced an error while loading`, with no sea drawn. The plugin offers this connection by itself whenever that project is being served.

- **In the place.** The game's scripts go in as `ServerScriptService.SharkServer` and `StarterPlayerScripts.SharkClient`, beside the water bake-off's old `Server` and `Client`, which `install.py` turns off by name, and its shared `Movement`, `Swim` and `Fish` join `ReplicatedStorage.Shared`. Its own `Shared.Water` stays out: the map's copy from the bake-off has the same swell and more besides. So do its PlayerModule stubs, since the explorer's avatar needs Roblox's own; the game turns Roblox's controls off itself ([input-and-controls](input-and-controls.md)). With `SharkGame` off, the game's scripts stay idle.
- **Fall limit.** `game.py` also sets `Workspace.FallenPartsDestroyHeight` to −5,000. The map reaches 2,432 studs down, and at Roblox's default −500 the engine deleted a shark's physics body in the Abyss.
- **The map's server**, with `SharkGame` on: no avatars, the map's `SharkSpawn` attribute set to `MapData.SPAWN` in the lagoon, facing north, where sharks start and reset to ([shark-movement](shark-movement.md#where-sharks-start-proposed)), and `MapStart` 0. The water's clock is then server time itself, the clock gameplay's swell runs on, so the sea you see is the one sharks leap out of. The explorer runs its clock from the server's start.
- **The map's client.** No avatar or stand-in. G asks the game's server to move your shark to the next of the map's places (skipping any on land); T changes the time of day. The explorer's own label hides: the game's HUD shows the depth and biome, and its Studio dev label lists G and T ([ui](ui.md#hud-v2-in-the-game-built)). The game's shark makes the splashes. Everything else is the game's: its movement, camera, swimming body, Studio dev panel (Ctrl+N, Ctrl+B, Ctrl+1–7; the bare keys are the HUD's) and calm schools of fish ([fish-simulation](fish-simulation.md)).
- **Meshes.** Sharks and fish are drawn with their imported meshes when the place has them, else stand-ins. Place1 has every one (35 sharks, 48 others, 2026-11-03). `python ../../tools/gather_imports.py` gathers every FBX into `art/import/` for Studio's import queue. On the next Play, imports left in Workspace move into `ReplicatedStorage.SharkMeshes` and `FishMeshes`. Importing uploads them to Roblox: read [Uploading to Roblox](../../AGENTS.md#uploading-to-roblox) first.

## Invariants

- Spawn is in the lagoon, with no threats placed in the lagoon.
- Every bearing from spawn has a landmark that breaks the surface.
- No look's fog colour is black except the Edge's.
- The town plateau and the pier deck stay above the swell's highest crest (9 studs).
- No part is longer than 2,000 studs on any axis.
- The seed (`SEED = 20261101`) gives the same map every time.

## Tests

- `python tools/playtest.py` plays the place, drives the explorer through 17 stops and screenshots each one. It reports errors in the output. The run on 2026-11-01 had none.
- Rojo builds `default.project.json`.
- `luau-lsp analyze` passes the runtime scripts, with Roblox's definitions.
- None of this measures anything on a phone.

## Open questions

- **Phone cost.** About 125,000 parts in all. Streaming and LevelOfDetail are set, but nothing is measured on the baseline phones. The likely cuts:
  - mesh kits made with the stud-model skill, imported once;
  - fewer parts per building;
  - SLIM on dense clusters;
  - coarser kelp.
- **Scripted Decay.** Whether scripted Atmosphere Decay applies with Glare at 0.08, and how the biome blend looks at graphics level 1.
- **Beach to town.** The step from the beach (9) to the town plateau (12-14) is 3-5 studs, too tall for avatars to walk. It needs stairs or a ramp.
- **Boats.** Boats afloat would need to ride the swell; the harbour's boats are on cradles for now.
- **The Edge's threat.** It has a near-black look but no threat yet. Subnautica's Void escalates a predator on a timer.
- **Life.** The fish schools: where each species' calm schools run ([fish-simulation](fish-simulation.md)), and the people on beaches and boats ([people](people.md)).
- **Currents.** Visible currents and creature lifts as travel routes, from the report.
- **Name.** "Brickwater Bay" is a working name.

## History

- 2026-11-21 — The map's server sets Day's sky faces as it starts, so a joining client never fetches the place's default Sky (three 1,024-pixel faces), and takes the importer's `InitialPoses` out of the water patch's template before any client has it (525 instances sent to every client, and as many again kept in its own copy of the patch); the game's server takes each prop part's `Prop` tag off once it has read it — the user: "Lower memory usage ingame using any means, especially on mobile. Also improve performanc in general".
- 2026-11-12 — The builder tags each prop's parts with the prop's number (`Prop`), and `tools/tag_props.py` tags a map already built; Test1's was tagged that day. The game's server had told props apart by the order of their parts, which a place opened from Roblox doesn't keep ([destruction](destruction.md#prefabricating-proposed)).
- 2026-11-11 — The game's server gathers each kind's loose prop parts into one Model per prop as it starts, so props can break: 252 things on the test tank. Nothing in the saved place changes ([destruction](destruction.md#prefabricating-proposed)) — the user: "add prefabricated destruction Physics to the game".
- 2026-11-09 — A look that's all but the one already on Lighting isn't written again — the user: "Analyze my game for where its weakest and improve its performance, memory, recv, and other things so that low performance devices such as old phones can run it perfectly."
- 2026-11-07 — With the game on, the explorer's label hides, since it sat over the HUD's menu rail; the HUD shows the depth and biome and the dev label lists G and T — the user: "also make all the other ui in the game work with and match the current ui".
- 2026-11-07 — On the game, the dev panel's keys are Ctrl+N, Ctrl+B and Ctrl+1–7, and the game's HUD has 1–8, B, N, V, F and Q; the explorer keeps G and T — the user: "Put all this new ui stuff into the actual game now", then "Ensure it looks the exact same as the HUD i was shown. Also ensure it is properly sized on all devices".
- 2026-11-07 — The undersea is muted: every biome's fog colour and decay go `UNDER_MUTE` 0.25 of the way to grey, so the creatures stand out — the user: "You can also make the undersea more muted if you want".
- 2026-11-05 — The swell reads `MapData.COASTS` too, to still towards shores — the user: "I want water to ease into stiller water the closer it gets to the edge of an above surface island".
- 2026-11-05 — `MapData.COASTS`, the coast lines the foam strips follow — the user: "Yes, build them".
- 2026-11-05 — Colour by depth on the seabed, `surface` and `rough` per biome, sky reflection (`EnvironmentSpecularScale`) from 0.25 to 1, and painted skies per time of day, with night's haze thinned so it doesn't leave a black band at the horizon — the user: "Do deep research on the ocean and sea... to create a more good looking representation for the game", then "once its done, implement".
- 2026-11-05 — The explorer's keys 1 to 3 are all S, at its three built sizes, now that T, XS and S are one tier; the sizes and keys are unchanged — the user: "Merge the T, XS, and S tiers into just S (small)".
- 2026-11-05 — Recorded that the game's Rojo project breaks a place with the map installed, after the Shark Playtest window, connected to it, stopped at `MapClient:12` in play. No change to the code.
- 2026-11-05 — `game.py` updates scripts in place and checks first, because Studio's 2026-11-04 update stopped its MCP parenting new scripts and requiring modules: the old delete-then-recreate left a place with no game scripts. It reads the spawn from `MapData`'s source text, and imports now move only on Play. `install.py`'s list had fallen behind `default.project.json`, missing `Droplets`, `Flow` and the shared water, so an install left Place1's map client hanging at start with no sea drawn; the list now matches, and `install.py` checks first too. Place1's water went back to its saved set, then got the three new scripts through a small Rojo project and the rest through `game.py`, so it matches `prototypes/` — the user, asked whether to bring the newer water into Place1 through Rojo: "Yes, add it". The Studio tools wait for the window they're aimed at and no longer fall back to the only one open, which could have cleared another place's map — the user: "Put the current shark evolution map on a simple, smaller test map".
- 2026-11-03 — The test tank lays out no life (`MapData.SPAWNS = false`); its life comes from the Studio spawner — the user: "dont make the test tank spawn any mobs. Give me a spawner gui where I can choose to spawn them myself".
- 2026-11-03 — The test tank: `tools/testmap.py` generates an 800-stud map with a lagoon, an island beach, a reef patch, a pit to -600 and the edge, which `build.py` builds in place of the bay; Place1 has it now. The spawns and G's places moved into `MapData`, and the edit-only sea sheet fits the map's size — the user: "Change the map into a smaller test map", choosing a plain test tank.
- 2026-11-01 — The game runs on the map: `tools/game.py` installs the game's sharks and fish beside the map's scripts and turns on `SharkGame`. Sharks start in the lagoon, the water's clock becomes server time so the drawn swell matches gameplay's, and the explorer keeps G and T. `game.py off` brings the explorer back — the user: "Can you let me test the swimming as the shark models with the fish around in Place1?"
- 2026-11-01 — Studs, inlets and stud clusters in the map's textures are now Roblox's official Studs and Inlet surface texture instead of drawn ones; the plank joints' nails stay round. 20 textures changed, were uploaded through the open Studio, and the place's 10 MaterialVariants with studs now use them — the user: "for any models or builds that use studs, make sure it uses one of the roblox official stud textures".
- 2026-11-01 — Created with the first map, Brickwater Bay, built overnight as a Studio prototype. The user asked for a map in the old Roblox stud style of mint's builds, using the research, "properly sized and spaced for roblox bodies and the sharks", with open spaces that don't feel cramped.
