# HUD mockup

A playable phone mockup of the HUD and the Fin Tag menus in the stud glass style, the look on [wiki/systems/ui.md](../../wiki/systems/ui.md). It's a web page, not Roblox code: it shows layout, behaviour and feel before any game UI is built.

The user asked for it on 2026-11-01: "I want subnautica 2 inspired ui for my maneater and HSW inspired roblox game".

Published as a private artifact: https://claude.ai/artifact/PUZbS5adiwGm1FMadrXY8X

On 2026-11-07 the user asked for a UI closer to Subnautica and Fisch. That's `prototypes/hud-v2/`, which is newer where the two differ.

## Use it

- **Steer** by dragging on the left half of the screen; the joystick appears where you press. Up and down dive and rise.
- **Bite** when the corner brackets lock onto a prey. Biting something too big shows the tier it needs.
- **Boost**: hold it. The ring round the button is the boost meter.
- **The Fin Tag**: the tag icon in the topbar row. Its Settings change the mockup (Blood, Text size, Colour-blind mode, Reduce flashing, Swap thumbs).
- **Try a moment** (beside the phone): a hunt with golden prey, a barracuda hunting you, a pufferfish hazard, a tier up, low health, and calm.
- **Biome** switches the water's look, the depth and the outline tint, including the Edge. **Phone** switches between an 800 × 360 Android, an iPhone 13 with its notch, and a large phone; **Show safe areas and touch zones** overlays the insets and thumb zones.
- **Keyboard**, after clicking the screen: arrows or WASD, Space bites, Shift boosts, F opens the Fin Tag.

## Files

| File | What it is |
|---|---|
| `index.html` | The page: written without `<html>`, `<head>` or `<body>`, because the artifact host wraps it in its own |
| `tools/thumbs.py` | Makes `thumbs/` from the stud-model renders: each shark's and prey's `hero.png`, and each shark's `follow.png` (the view from behind) |

`thumbs/` is generated, so it isn't committed.

## Run it

1. `python prototypes/hud-mockup/tools/thumbs.py`
2. Serve the folder, for example with the `hud-mockup` entry in `.claude/launch.json` (port 8843), or `python -m http.server 8843 --directory prototypes/hud-mockup`, and open `http://localhost:8843`. Opened as a file, it can't load the thumbnails.

**Publish:** publish `index.html` as an artifact with every `thumbs/*.webp` as its files at the same paths.

## What it is and isn't

- The numbers that make it playable (growth per eat, boost drain, damage) are placeholders: growth, health and the economy aren't designed.
- The water, the floor and the prey are drawn on a 2D canvas as stand-ins for the game's 3D view. Prey positions are a simple perspective projection, enough to place the target lock and threat arrows the way the game would.
- No backdrop blur: Roblox can't blur behind a GUI, so the glass is a see-through fill only, as it will be in the game.
- The HUD's values update at 12 Hz and the world markers and compass every frame, matching the spec.
