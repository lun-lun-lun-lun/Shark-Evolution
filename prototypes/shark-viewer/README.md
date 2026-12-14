# Swim viewer

A web page where you drag any player shark round a tank of water, watch it swim and play its moves. The body follows the head's path through turns and loops, the tail beats a wave written in body lengths in the shark's swim style, roll runs down the body as a short twist, the fins stay stiff until they have a job, and big sharks move slowly. It runs the swimming body from [wiki/systems/animation.md](../../wiki/systems/animation.md) ("Swimming body"), and `swim.js` is that page's reference implementation: the game's Luau port (`src/shared/Swim/SwimBody.luau`) must match it.

The user asked for it on 2026-11-01, with a clip of a long sea creature dragged round a 3D view, as a reference for the motion only: "Make sure the sharks move like this ingame and are able to move like this with the turning twisting and bending and bending fins. Build a model viewer that lets me drag around the sharks like this as well".

Published as a private artifact: https://claude.ai/artifact/FwKbMWfdPNqQ8GAy4RkNfT

## Use it

- **Drag** (one finger, or the left mouse button). In Drag the snout follows your finger. In Swim the shark swims on its own and steers towards your finger, at the game's speeds and turn rates for its size; hold Boost to speed up.
- **Moves.** The row above the controls plays the shark's one-shot moves: its signature first (outlined), then bite, shake, dodge, roll, breach and threat. Keys 1–7 play them too.
- **Turn the view** with two fingers, or the right mouse button (or Shift and drag). Pinch or scroll to zoom.
- **Look at me** (Drag): hold your finger still and the shark turns to face you, like the clip; drag it and it faces the way it goes, so the body shows.
- **Bones** shows the skeleton.
- The arrows by the name, or ← and →, step through the sharks; the list picks any of them. The line under the name gives its tier, size and swim style.

## Files

| File | What it is |
|---|---|
| `index.html` | The page: written without `<html>`, `<head>` or `<body>`, because the artifact host wraps it in its own |
| `viewer.js` | The scene, the controls, and stand-ins for the game's movement (Drag and Swim) |
| `swim.js` | The swimming body |
| `tools/export.py` | Exports each player shark's build to `models/` and writes `models/manifest.json` |
| `tools/export_glb_blender.py` | The Blender side of the export |
| `tools/smoke.mjs` | A headless check of every shark |

## Rebuild the models

1. Build the sharks with the stud-model skill. Each build saves `art/models/<name>/build/<name>.blend`.
2. Run `python prototypes/shark-viewer/tools/export.py`, or name the sharks to export. Each shark lands as `models/<name>.glb` and as `models/<name>.gltf.json`, the same glTF in one JSON file, because the artifact host serves `.json` but not `.glb`. The host also refuses the page's fetch() of `data:` URIs, which is how three.js would read the JSON's embedded buffer. So `viewer.js` decodes it itself and hands three.js a binary glTF, and has it load the colour map through an `<img>`. `models/manifest.json` lists each shark's tier, version, size and its bones' rest heads and tails, which glTF doesn't keep. `models/` is generated, so it isn't committed.

## Run and check it

- **Locally:** serve this folder, for example `python -m http.server 8000 --directory prototypes/shark-viewer`, and open `http://localhost:8000`. Opened as a file, it can't load its modules.
- **Check:** `node prototypes/shark-viewer/tools/smoke.mjs` loads every shark in headless Chrome, drags it through an S-curve, then plays each of its moves while it swims. It checks its bones for broken numbers and stretched spine bones throughout, and saves a screenshot of each shark and of its signature move halfway through to `smoke/` (not committed). It takes about ten minutes. It needs no web server: Chrome answers the page's requests from this folder. It serves the page under the artifact host's rules as its page contract describes them (a Content-Security-Policy), so what the host would refuse fails here too. The first version passed without them and failed on a phone.
- **Publish:** publish `index.html` as an artifact, with `swim.js`, `viewer.js`, `models/manifest.json` and every `models/*.gltf.json` as its files at the same paths. three.js 0.170.0 loads from jsDelivr.

## The Luau port

The game runs the same swimming body in Luau (`src/shared/Swim/SwimBody.luau`), and the spec `tests/SwimBody.spec.luau` replays swims recorded from `swim.js` through it. When `swim.js` changes, port the change, rerun `prototypes/shark-swim/tools/golden.mjs` (it writes `tests/fixtures/swim-golden.json`), then `bash tools/check.sh`.

## What it doesn't show

- **The game's movement.** Drag and Swim are stand-ins. Swim copies the game's first-guess speeds and turn rates (11 studs a second cruising and 36 boosting, turning at 3.6 radians a second, for a 7.9-stud shark, scaled by size as the game scales them), not its stick, dash, leaps or camera ([shark-movement](../../wiki/systems/shark-movement.md)).
- **Roblox's look.** The lighting is three.js's. Back faces are culled as Roblox culls them, so holes show.
- **The cost on a phone.** That waits for the Luau port, measured in Roblox on a real phone.
