# HUD v2 mockup

A playable mockup of HUD v2, the game's UI after Subnautica and Fisch, described on [wiki/systems/ui.md](../../wiki/systems/ui.md#hud-v2-proposed). It's a web page, not Roblox code: it shows layout, behaviour and feel before any game UI is built.

The user asked for it on 2026-11-07: "I want a mockup of the UI style for my game. I want it in a style pretty close to Subnautica and Fisch."

Published as a private artifact: https://claude.ai/artifact/6XcxUc8q6P5YpWmpvF5mMj

## What's in it

- Icons that are renders of small stud models, Luckiest Guy and Nunito type, and cash as the currency.
- Bright Reef colours for 10 to 15 year olds by default, with Shark fin and the first dark look (Old glass) in a Colours switch beside the screen.
- Round glass lit from above and darker below, with drifting colour and motes inside, and filled full-colour icons outlined like stickers.
- Windows and drags on springs after Apple's fluid interfaces: interruptible, keeping their speed when let go, rubber-banding at their limit.
- A hotbar with a size ring in its middle that fills with water while you ride your shark and goes away when you hop off (the whistle, slot 1).
- A depth meter down the right edge with every player's face at their depth.
- A quest list that slides away when no quest is active.
- Labelled buttons and windows for the backpack, shop, sell and field guide, and Settings in the top bar.
- Every element answers hover, press, tap, hold, right-click, drag, scroll and keys. [ui](../../wiki/systems/ui.md#every-input-answers-proposed) has the table.
- Phone (844 × 390) and PC (1280 × 720) screens, switched beside the screen, with buttons to eat, grow a tier, take a hit, add or finish quests.

## Files

| File | What it is |
|---|---|
| `index.html` | The page, written without `<html>`, `<head>` or `<body>`, because the artifact host wraps it in its own |
| `thumbs/` | 21 renders copied from `../hud-mockup/thumbs/` (made by its `tools/thumbs.py`), and the 14 icons `icon-*.webp` that `tools/icons.py` makes from `art/models/icon-*/build/renders/hero.png`. Not committed |
| `_preview.html` | `index.html` inside the skeleton the artifact host adds, for local testing. Not committed |

## Run it

1. Make the thumbnails if they're missing: `python prototypes/hud-mockup/tools/thumbs.py`, then copy the 21 that `index.html` names into `prototypes/hud-v2/thumbs/` (the five `follow-*` sharks for S to XXL, and the prey).
2. Serve the folder with the `hud-v2` entry in `.claude/launch.json` (port 8844), or `python -m http.server 8844 --directory prototypes/hud-v2`.
3. Open `http://localhost:8844/` (or `_preview.html` after rebuilding it, which matches the published page exactly).

**Publish:** publish `index.html` as an artifact with every `thumbs/*.webp` as files at the same paths.

## What it is and isn't

- The items, catches, rarities, prices, quests and their givers are made up. Riding, items, quests and the economy aren't designed.
- The water, the fish and your shark are stand-ins for the game's 3D view.
- The sounds are made in the browser. The game's would be uploaded audio, which follows the upload rules in `AGENTS.md`.
- Nothing here has been measured on a phone. [ui](../../wiki/systems/ui.md#alive-glass-proposed) says how each effect would be built in Roblox, and estimates the HUD at about 180 GuiObjects.
