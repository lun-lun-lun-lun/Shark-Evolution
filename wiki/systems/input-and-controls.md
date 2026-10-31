---
title: Input and controls
status: planned
code: []
decisions: [D11]
related: [shark-movement, ui]
last_verified: n/a (no code yet)
---

# Input and controls

## Summary

All gameplay input goes through Roblox's Input Action System (IAS): it's the only input path Server Authority accepts, and Roblox's default PlayerScripts will require it by mid-2027. Four actions cover the game, and the controls are built for one thumb on each side of a phone.

## Spec

### Actions [decided]

| Action | Type | Used for |
|---|---|---|
| Move | Direction2D | Steering; in the air, turning the shark freely |
| Look | Direction2D | Camera, which can turn fully upside down |
| Boost | Bool | Press: an initial dash. Hold: keep boosting while the boost meter lasts |
| Bite | Bool | Bite or lunge |

- Keyboard and gamepad bindings aren't designed. Touch buttons bind through `UIButton` [engine].
- The shark cruises forward automatically and steers relative to the camera, which keeps simultaneous touches to a minimum.
- **Boost** (user, 2026-10-30): pressing it dashes, and holding it keeps the shark boosting ([shark-movement](shark-movement.md#boost-decided)).
- **In the air** (user, 2026-10-30): Move turns the shark like a Rocket League car's aerial controls, so players can flip and spin ([shark-movement](shark-movement.md#airborne-decided)).
- **Camera** (user, 2026-10-30): it can turn fully upside down, with no limit on how far it pitches or rolls. Roblox's default camera never rolls, so the camera is our own.
- **Reset** uses Roblox's own reset button and puts the shark back at its starting place ([shark-movement](shark-movement.md#reset-decided)).
- Boost and Bite are large buttons in the right-thumb zone, sized as on the [ui](ui.md) page.
- Every successful eat plays a `HapticEffect` pulse.

### IAS status [engine]

Generally available since 2026-06-11. Roblox's default PlayerScripts start using it in early 2027 and require it by mid-2027.

### Known gaps to prototype early

- Four on-screen buttons reportedly can't drive one Direction2D action.
- It's unclear how to read the default mobile thumbstick through IAS, so a custom UserInputService touch joystick may be needed.
- There's no gyroscope support yet.

## Invariants

- Gameplay code reads actions, never devices directly (except for a custom joystick, if the thumbstick gap forces one).

## Tests

None yet. SMASH's `tools/test-mobile-controls.luau` is a model for a headless touch-input spec.

## Open questions

- Keyboard and gamepad bindings.
- The default thumbstick or a custom joystick.
- Camera control on touch screens, and how an upside-down camera keeps steering easy to follow.
- Which input rolls the shark in the air: Rocket League has an air-roll button, and the phone layout has room for few more buttons.

## History

- 2026-10-30 — Boost dashes on press and keeps going while held, Move turns the shark freely in the air, the camera can turn upside down, and reset returns the shark to its starting place — the user's design.
- 2026-10-30 — Created with the planned design from the tech stack research.
