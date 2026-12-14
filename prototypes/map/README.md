# Brickwater Bay map prototype

The first map, generated and built in Studio from this folder, in the stud style of mint's builds. Spec: [wiki/systems/map.md](../../wiki/systems/map.md). The research behind it is [reports/Wuthering Waves and Subnautica environments.md](../../reports/Wuthering%20Waves%20and%20Subnautica%20environments.md).

![The map from above](gallery/map_top.png)

| Folder | What's in it |
|---|---|
| `tools/mapgen.py` | The layout: terrain, biomes, caves, every prop's place. Seeded, so it always writes the same map. |
| `tools/testmap.py` | The test tank: a plain 800-stud map for quick tests (a lagoon, a beach island, a reef patch, a deep pit), written to the same files, so `build.py` builds whichever ran last. |
| `tools/textures.py` | Draws the stud-style ink textures and uploads new or changed ones through Studio. Studs, inlets and stud clusters are cells of Roblox's own Studs and Inlet surface texture (`../../art/roblox/surfaces.png`). |
| `tools/build.py` | Bundles `builder/*.luau` and builds the map in the open place through Studio's MCP server. |
| `tools/install.py` | Copies the runtime scripts into the place, for when Studio's Rojo plugin is on another project. |
| `tools/game.py` | Puts the game's sharks and fish on the map (or `off`, back to the explorer). |
| `tools/shots.py`, `tools/playtest.py` | The screenshot tours: edit view, and play mode driving the explorer. |
| `tools/studio.py` | A small client for Studio's built-in MCP server (`StudioMCP.exe`). |
| `builder/` | Luau that runs in Studio's edit mode: part helpers, terrain, props, the town, the landmarks. |
| `src/` | The runtime, laid out by `default.project.json`: the biome looks, the water look, the explorer, time of day. |
| `gallery/` | Chosen screenshots. `shots/` (ignored) has every capture. |

## Build it

You need Python 3 with numpy, scipy and Pillow, and Roblox Studio open on the place, with its MCP server reachable (the same `StudioMCP.exe` that `%LOCALAPPDATA%\Roblox\mcp.bat` starts). The place to aim at is the open Studio whose name contains `Place1`; set `SE_STUDIO_NAME` to aim elsewhere.

1. `python tools/mapgen.py` writes `build/*.json`, `src/shared/Map/MapData.luau` and the previews `shots/map_top.png` and `shots/map_depth.png`.
2. `python tools/textures.py upload` uploads only images that are new or changed, and writes `src/shared/Map/MapTextures.luau`. New images take a few minutes before they show, while Roblox processes them.
3. `python tools/build.py all` deletes the place's `Baseplate` (it sits at sea level, over the lagoon) and moves the water bake-off's `WaterPatch` into ServerStorage. It then builds `Workspace.Map` in about 35 calls of a few seconds each.
   - `build.py reterrain` rebuilds only the terrain.
   - `build.py props kelp coral_brain` rebuilds only the props of those kinds. Clear their folders first, or they get added twice.
4. Scripts: either run `rojo serve` here and connect Studio's Rojo plugin, or run `python tools/install.py`, which copies the same tree in and turns off the water bake-off's scripts.
5. Save the place in Studio. Nothing here saves it.

About 125,000 parts in all: 30,557 terrain boxes and about 95,000 in props and landmarks. Edit mode shows them all at once. Play mode streams them (target radius 512).

## The test tank

`python tools/testmap.py`, then `python tools/build.py all` (and `python tools/game.py` for the game) builds a small, plain map instead of the bay: 800 studs across, a flat floor 60 down, the lagoon where sharks start, an island with a beach and grass, a reef patch, a pit down to 600, and the edge. About 4,500 parts. `python tools/mapgen.py` and `build.py all` bring the bay back. Place1 has the tank (2026-11-03). Spec: [wiki/systems/map.md](../../wiki/systems/map.md), "The test tank".

## Look round it

- **Edit view:** the map with the day look, and a see-through sheet at sea level that the client deletes in play. Edit mode has no water surface, sun rays or underwater fog.
- **Play:** you start as your avatar on the promenade.

| Key | What it does |
|---|---|
| F | Swim as a brick stand-in shark, or back to walking |
| 1-7 | Pick a shark size: S at 8, 12 or 19 studs, then M to XXL (78) |
| W, A, S, D | Swim relative to the camera |
| Space | Up |
| Ctrl | Down |
| Shift | Boost |
| G | Jump to the next place |
| T | Cycle day, golden hour, night and dawn |

The HUD shows the biome and depth. The water is the bake-off's tier 1 surface with its underwater dressing, and `src/client-water/Look.luau` swaps the bake-off's depth zones for per-biome looks. The stand-in is a viewer for judging space at every size, not the game's shark movement.

## Play as the game's shark

`python tools/game.py` puts the game's own sharks and fish on the map (it runs `install.py` too); `python tools/game.py off` brings the explorer back. Spec: [wiki/systems/map.md](../../wiki/systems/map.md), "The game on the map".

- **Play:** you start in the lagoon as the game's shark, with its movement, camera and swimming body, and calm schools of fish around you.
- **Keys:** W, A, S, D swim relative to the camera (right-drag turns it, the wheel zooms). Shift or Space boosts, and starting a boost rolls the shark, at most once every 3 seconds. F or a click bites. 1–7 play its moves. N and B swap to the next or previous shark by size. G jumps to the next place. T changes the time of day.
- **Models:** Place1 has every shark and fish imported (2026-11-01). Elsewhere sharks and fish are stand-ins until their meshes are imported: run `python ../../tools/gather_imports.py`; then in Studio, File > Import 3D, open `art/import/`, select every file (Ctrl+A), Open, then Import from the queue. The next Play (or `tools/game.py`) moves the imports to where the game draws them from. Importing uploads them to Roblox under your account: read [Uploading to Roblox](../../AGENTS.md#uploading-to-roblox) first.

## Known gaps

- Nothing is measured on a phone. The part count is high; the likely cuts are in the wiki's Open questions.
- The template's skybox is still in use; a painted one is proposed.
- The step from the beach up to the town is 3-5 studs, too tall to walk.
- The Edge has no threat yet.
- There are no people yet. Fish swim only with the game on (`tools/game.py`).
- The harbour's boats stand on cradles rather than riding the swell.
