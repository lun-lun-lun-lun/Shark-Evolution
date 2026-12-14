---
title: Input and controls
status: in progress
code: [src/client/Movement/Input.luau, src/client/Movement/TouchControls.luau, src/client/Movement/SharkCamera.luau, src/client/Hud/Hud.luau]
decisions: [D11]
related: [shark-movement, ui]
last_verified: 2026-11-01 (uncommitted, branch stud-model-sharks)
---

# Input and controls

## Summary

All gameplay input goes through Roblox's Input Action System (IAS): it's the only input path Server Authority accepts, and Roblox's default PlayerScripts will require it by mid-2027. Three actions cover the game (sharks bite on their own), and the controls are built for one thumb on each side of a phone.

## Spec

### Actions [decided]

| Action | Type | Used for |
|---|---|---|
| Move | Direction2D | Underwater, which way to swim, relative to the camera; in the air, flips (up/down) and spins (left/right) |
| Look | Direction2D | Camera, which turns round and tilts up and down but stays upright |
| Boost | Bool | Press: an initial dash. Hold: keep boosting while the boost meter lasts. On land a press jumps (since 2026-11-13) |

- Bindings are below. Touch buttons bind through `UIButton` [engine].
- The shark swims where the stick points, relative to the camera, and glides to a stop when it's let go, so one thumb drives it.
- **The stick points the way** (user, 2026-11-01, picked over "the stick steers the shark" and "the camera aims and the shark follows"): Maneater with a controller. Move is a direction on screen: forward swims where the camera looks, left swims to the camera's left, back turns the shark round towards the camera, and the shark turns to face that way at its turn rate. Up and down come from the camera's pitch, so tilting the camera is how a shark dives or climbs. Letting go, it glides to a stop on its heading (the user, 2026-11-01). The camera follows the shark on its own but can be turned with Look ([shark-movement](shark-movement.md#steering-decided)).
- **Boost** (user, 2026-10-30): pressing it dashes, and holding it keeps the shark boosting ([shark-movement](shark-movement.md#boost-decided)). On land a press jumps (the user, 2026-11-13: "make the boost button, when on land, do a jump instead"; [shark-movement](shark-movement.md#on-land-decided)).
- **In the air** (user, 2026-10-30): Move turns the shark like a Rocket League car's aerial controls, so players can flip and spin ([shark-movement](shark-movement.md#airborne-decided)). Up and down pitch it, for front and back flips, and left and right roll it, for spins, so every trick takes one thumb and no air-roll button (user, 2026-11-01, picked over Rocket League's default of yaw on left/right plus an air-roll button). Holding a spin winds it up, faster and faster, with the body curling into a wheel until it's let go (user, 2026-11-03).
- **Turning round** (user, 2026-11-03): stick back turns the shark through a half loop, diving under, or over the top when the camera looks down at it steeply, rather than round to a side, holding its depth as it goes.
- **Camera** (user, 2026-11-03: "remove the tilting and upside down camera"): it turns round freely and tilts up and down to 80°, but never rolls or goes upside down. Until then it could turn fully upside down, with no limit on how far it pitched or rolled (the user's call, 2026-10-30). It zooms from first person out to 1,000 studs and doesn't clip into the map ([shark-movement](shark-movement.md#camera-proposed)). The camera is our own.
- **Reset** uses Roblox's own reset button and puts the shark back at its starting place ([shark-movement](shark-movement.md#reset-decided)).
- Boost is a large button in the right-thumb zone, sized as on the [ui](ui.md) page. There's no Bite (user, 2026-11-03): sharks bite and suck in prey on their own ([eating-and-bites](eating-and-bites.md#bites-proposed)).
- Every successful eat plays a `HapticEffect` pulse (not built yet).
- **Eating** takes no input: small prey is sucked in and bigger prey bitten, on their own. A fight tears on its own too; boosting against the way it's pulling lets go ([eating-and-bites](eating-and-bites.md#fights-proposed)).

### Bindings [proposed]

`Input.start` builds one InputContext, `Swim`, under the client script, with these actions and bindings (built 2026-11-01):

| Action | Keyboard and mouse | Gamepad | Touch |
|---|---|---|---|
| Move | WASD; the arrow keys | Left stick | The joystick (below) |
| Look | Drag with the right mouse button held, or just move the mouse in shift lock (Shift toggles it); the wheel zooms | Right stick, as a rate | Drag on the right half of the screen; pinch there to zoom; the shift lock button toggles shift lock |
| Boost | Space | A, R2 | The Boost button |

- **Look is split.** The Look action carries only the right stick, which is a rate. Mouse and touch drags are deltas, so the client reads them from UserInputService and turns them into radians (`MOUSE_SENSITIVITY`, `TOUCH_SENSITIVITY` on the [shark-movement](shark-movement.md#camera-proposed) page). While the right mouse button is held, the cursor is locked in place, as with Roblox's own camera.
- **Shift lock** (the user, 2026-11-03: "Make shiftlock work"): Left or Right Shift toggles it on a device with a mouse, unless a text box has focus. The cursor locks to the middle of the screen (`MouseBehavior.LockCenter`, held every frame by the camera) with Roblox's shift-lock icon, the mouse turns the camera with no button held, and the camera sits pushed to the right, as Roblox's does ([shark-movement](shark-movement.md)). Boost moved off Left Shift to Space, so the two don't share a key. In Studio, the player's `DevShiftLockCommand` attribute sets it and `DevZoomCommand` zooms, for playtests.
  - **On a touch screen [built 2026-11-13]** (the user: "Enable shift lock button on left side on mobile"): the HUD's shift lock button, at the bottom left ([ui](ui.md#hud-v2-in-the-game-built)), toggles it. There's no cursor to hold where there's no mouse (`UserInputService.MouseEnabled` false), so it only does the rest: the camera sits pushed to the right and doesn't swing back behind the shark (`Input.holdingLook`), and drags on the right half still turn it.
- **Pinch to zoom:** a second finger on the camera's half while the first drags pinches: the zoom's distance multiplies by how far apart the fingers were over how far apart they are now, and the drag waits until one lifts; the other then carries on dragging.
- **The touch joystick is our own** (`TouchControls`). The Input Action System has no touch joystick, and `InputAction:Fire`, the way to push a value into an action from a script, is deprecated in the API dump (luau-lsp's definitions, 2026-11-01). So the joystick hands its value to `Input.move()`, which returns it in place of Move's state while a thumb is on it.
  - It appears where a touch lands on the left half of the screen, outside any button: the HUD mockup's look, a 96 px dark well ringed in light with a 40 px round knob lit from above. Full deflection is 44 px from the base's centre; up on the screen is forward.
  - A touch on the right half, outside the buttons, turns the camera instead.
  - A thumb on the stick or the camera that slides onto a HUD button doesn't press it (`Press` starts a press only under a finger that came down on the button; Roblox tells a button about a finger that slides onto it too). Since 2026-11-14 (the user: "my thumb accidentally dragging onto an item slot while im trying to move makes me press it"); not yet checked on a phone.
  - Neither starts on the HUD: a touch on one of its parts, or anywhere while one of its windows is open, is the HUD's (`Hud.covers`, through `TouchControls.blocked`). The joystick draws over the HUD's parts (DisplayOrder 1), as the mockup's.
  - The joystick, in its own full-screen ScreenGui, takes a touch's position less that gui's own `AbsolutePosition`: touch positions and a gui's `AbsolutePosition` are in the same space, so its corner is the offset between them whatever insets the device has. Until 2026-11-14 it added `GuiService:GetGuiInset()`, which is only the top bar's, and on the developer's phone (with a notch) the stick came down about 55 points left of the thumb ("Fix the position of the joystick relative to my finger"). In Studio the gui's corner is (0, -58) and the inset (0, 58), so there it's where it was; not yet checked on a phone.
  - **Letting go [decided 2026-11-12].** A touch is followed from `TouchStarted` to `TouchEnded`, and Roblox doesn't always send the end. When one of its own menus opens over the game (the escape menu, the avatar inspect menu the player board's "avatar" opens, a friend or block prompt), the fingers already down belong to the menu, and lifting them over it sends the game nothing. On the user's phone the joystick stuck, deflected, with the shark swimming on by itself, after they looked at an avatar from the player board ("my joystick got stuck"). So:
    - everything held (the stick, the camera drag, the pinch) is let go on `GuiService.MenuOpened`, which the inspect menu fires too, when `MenuIsOpen` turns true, and when the app loses focus (`WindowFocusReleased`); the player board also calls `TouchControls.releaseAll` itself just before it opens the inspect menu or a prompt (`Leaderboard.beforeRobloxMenu`);
    - a touch ends on `TouchEnded` or on `InputEnded`, where a cancelled touch may come instead, and a held touch whose `UserInputState` has become End or Cancel is dropped when the next touch starts;
    - a new touch on the left half always takes the stick, held or not, so a stick still held by a touch that has gone is freed by touching again. Before, a second touch there was ignored while the first was held, so nothing freed it.
    - No touch starts the stick or the camera while a Roblox menu is open.
  - Roblox's own thumbstick lets go on `MenuOpened` the same way (a [forum report](https://devforum.roblox.com/t/opening-the-menu-breaks-user-input-service/96504) of the menu swallowing a second finger's end).
- **Buttons:** Boost is the HUD's ([ui](ui.md#hud-v2-in-the-game-built)): an 80 px orb with its chevrons, bottom right (14 px in on phones, 20 on PC-sized touch screens, 12 up), on phones and touch screens only, bound to the Boost action through `Input.bindButton`. Its meter is a smooth ring round its track, lit clockwise from the top, turning Warning below 25%, read 12 times a second ([ui](ui.md#hud-v2-in-the-game-built), The boost meter; twenty short bars until 2026-11-12). Before HUD v2: Boost, 96 px, at 20 px from the right and 18 px from the bottom, where Bite was. Boost wore the meter as a ring of 20 studs, lit clockwise from the top, turning Warning below 25%, updated 15 times a second. The look is a stand-in for the stud glass HUD.

### Studio keys

The HUD's keys are Input Action System actions in its own `Hud` context: `1`–`8` hotbar slots, `B` backpack, `N` shop, `V` sell, `F` Field Guide, `Q` folds the quest list, `Tab` swaps the depth meter for the player board and back ([ui](ui.md)). They do nothing while a text box or Roblox's chat bar has focus (`ChatInputBarConfiguration.IsFocused`), or with either Ctrl held.

In Studio only, read from UserInputService because they're tools, not gameplay: `Ctrl`+1–7 play your shark's moves, its signature first ([animation](animation.md)); `Ctrl`+N and `Ctrl`+B swap your shark for the next or previous species (with `Ctrl` since 2026-11-07, as the bare keys are the HUD's), and I turns infinite boost off and on ([shark-movement](shark-movement.md#studio-tools)); = and - grow and shrink your shark ([growth](growth.md#studio-tools)), and J sends a hunter after you ([hunters](hunters.md#studio-tools)); P opens the spawner panel ([fish-simulation](fish-simulation.md#the-spawner-decided-for-studio-tools)). On the map prototype, its explorer keeps G (next place) and T (time of day) ([map](map.md)).

### Roblox's own controls

The game's place replaces Roblox's PlayerModule with an empty stub (`src/stubs`), so its camera and controls never run. The map prototype's place keeps Roblox's own, because its explorer walks an avatar, so there the game turns Roblox's controls off as it starts (`PlayerModule:GetControls():Disable()`). The game's camera is Scriptable, so Roblox's camera leaves it alone.

### IAS status [engine]

Generally available since 2026-06-11. Roblox's default PlayerScripts start using it in early 2027 and require it by mid-2027.

- Bindings: `InputBinding` has `KeyCode`, `Up`, `Down`, `Left`, `Right` (a Direction2D from four keys), `UIButton`, `Scale`, `Vector2Scale`, `ResponseCurve`, `ClampMagnitudeToOne`, `Deadzone` and modifiers. `Enum.KeyCode` has `MouseDelta`, `MouseLeftButton` and `MouseRightButton` for bindings (Studio 0.745, 2026-11-01).
- `InputAction:Fire(state)` works (Studio, 2026-11-01) but is deprecated. `tools/playtest.py` uses it to drive the game from outside, since nothing else can.

### Known gaps

- Four on-screen buttons reportedly can't drive one Direction2D action.
- There's no touch joystick in the IAS, so ours is custom (above).
- There's no gyroscope support yet.

## Invariants

- Gameplay code reads actions, never devices directly. The exceptions: the custom touch joystick, and the camera's mouse and touch drags and mouse wheel, which are deltas.

## Tests

- `python tools/playtest.py` drives Move, Look and Boost through the actions in Studio and checks the shark responds ([shark-movement](shark-movement.md#tests)). All passed 2026-11-01.
- The stuck joystick, in Studio's phone emulator (the mouse is a finger), 2026-11-12, on a local copy of Test1: hold the stick and swim, open the avatar inspect menu (`GuiService:InspectPlayerFromUserId`) as the board's "avatar" does, lift over the menu, close it. Before the fix the joystick stayed up and deflected and the shark swam on at 29.5 studs a second, and a fresh tap on the left half didn't free it. After it, the joystick went as the menu opened, the shark slowed to a stop, and a fresh hold swam and stopped as usual. By hand under computer control: no playtest can hold a touch, and ree has no touches.
- Not tested: the touch joystick and touch look on a phone, two fingers at once (the emulator has one), and gamepads. SMASH's `tools/test-mobile-controls.luau` is a model for a headless touch-input spec.

## Open questions

- Whether mouse look should lock the mouse all the time (as Maneater does on PC) instead of on a right-button drag or in shift lock.
- Camera control on touch screens.
- Swap thumbs ([ui](ui.md)): mirroring the joystick and look halves as well as the buttons.

## History

- 2026-11-13 — On land a Boost press jumps (it had made hops twice as big while held) — the user: "make the boost button, when on land, do a jump instead".
- 2026-11-13 — On a touch screen the HUD's shift lock button toggles shift lock, which there moves the camera and holds it, with no cursor to lock — the user: "Enable shift lock button on left side on mobile".
- 2026-11-12 — The touch joystick and camera drag let go of every touch when one of Roblox's menus opens, the app loses focus or a touch is cancelled, and a new touch on the left half always takes the stick — the user: "Encountered a strange bug where I was poking around with the leaderboard and avatar and my joystick got stuck". Reproduced in Studio's phone emulator with the avatar inspect menu, and gone with the fix.
- 2026-11-12 — The boost button's meter is a smooth ring in place of twenty short bars ([ui](ui.md#hud-v2-in-the-game-built)).
- 2026-11-07 — The joystick and touch look leave touches on the HUD alone, and the HUD's keys wait while typing or with Ctrl held, so the dev keys no longer fire them too — the user: "also make all the other ui in the game work with and match the current ui".
- 2026-11-07 — Boost's button and meter moved into HUD v2, on phones and touch screens only; the joystick took the HUD mockup's look; the HUD's keys arrived (`1`–`8`, `B`, `N`, `V`, `F`, `Q`), and Studio's move and species keys moved behind `Ctrl` — the user: "Put all this new ui stuff into the actual game now", then "Ensure it looks the exact same as the HUD i was shown. Also ensure it is properly sized on all devices".
- 2026-11-03 — The camera stays upright, zooms by wheel and pinch from first person to 1,000 studs, and Shift toggles shift lock; Boost is on Space only — the user asked for all four ("remove the tilting and upside down camera", "Let me zoom as much As I want in, and zoom out as much as I want", "Make shiftlock work").
- 2026-11-03 — Studio key P opens the spawner panel — the user asked for a spawner they choose from.
- 2026-11-03 — No Bite action or button: sharks eat on their own; Boost moves into Bite's corner at 96 px — the user: "Remove the bite button, make it so that you automatically bit if the fish are in range (with the certain suction for schools or smaller entities, like HSW and HSE)".
- 2026-11-03 — Stick back turns round through a half loop (down, or up and over), and a held air spin winds up and curls the shark into a wheel — the user: "Up the base turn speed"; "if my shark is facing forward and I hold S to turn around, currently it chooses left or right. But can It choose to turn down (or up if up would be more efficient) to get around?"; the user: "make it so that if I spin in the air and I keep holding the key to spin, i spin faster and faster over time, curled up like im in a wheel till I let go".
- 2026-11-02 — Bite eats: it bites the nearest edible prey or chews held prey, and held it widens the suction; Studio keys =, - and J grow, shrink and send a hunter — the user asked for eating and growing.
- 2026-11-01 — Bite plays your shark's bite move, and its face squints, until the eating and bites system plays real bites.
- 2026-11-01 — Letting go of the stick stops the shark (it glides to a stop) instead of cruising — the user: "Make them not keep swimming forward if im not doing anything to swim forward".
- 2026-11-01 — Studio key I turns infinite boost off and on.
- 2026-11-01 — Studio keys N and B swap species; in a place that keeps Roblox's own PlayerModule (the map prototype's), the game turns Roblox's controls off as it starts.
- 2026-11-01 — Built: the Swim InputContext with Move, Look, Boost and Bite and their bindings, our own touch joystick and touch look, and the Boost and Bite buttons with the meter ring. The joystick feeds Move's value directly because `InputAction:Fire` is deprecated; camera drags are read as deltas. Answers the bindings and thumbstick questions.
- 2026-11-01 — The stick points the way underwater, relative to the camera (Maneater with a controller), and in the air up/down flips and left/right spins, with no air-roll button — the user's picks. This answers which input rolls the shark in the air.
- 2026-10-30 — Boost dashes on press and keeps going while held, Move turns the shark freely in the air, the camera can turn upside down, and reset returns the shark to its starting place — the user's design.
- 2026-10-30 — Created with the planned design from the tech stack research.
