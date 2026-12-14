---
title: Architecture
status: planned
code: []
decisions: [D4, D5, D6, D7, D8]
related: [networking, fish-simulation, eating-and-bites, shark-movement, rendering, persistence]
last_verified: n/a (no code yet)
---

# Architecture

## Summary

The server is the authority on outcomes (who ate what, growth, currency, unlocks), not on movement. Each phone simulates its own shark, and fish are compact server data that clients draw locally. This split keeps server CPU and bandwidth low enough for 10–20 players on mobile, which SMASH's full 60 Hz prediction model couldn't manage.

## Spec

### Who owns what [decided]

| State | Authority | How others learn it |
|---|---|---|
| Your shark's position, velocity, orientation | Your client, through network ownership | Engine physics replication; the server checks it ([shark-movement](shark-movement.md)) |
| Other players' sharks | Their own clients | Engine physics replication, about 15–20 Hz (sources disagree) [engine] |
| Tier-A fish positions | Nobody steps them: a closed-form function of the school record and server time | The school record, sent once when the school becomes relevant ([fish-simulation](fish-simulation.md)) |
| Tier-B fish and tier-C predator positions | Server | The state stream ([networking](networking.md)) |
| Whether something was eaten or bitten | Server | Reliable Blink events ([eating-and-bites](eating-and-bites.md)) |
| Growth, XP, currency, unlocks, purchases | Server | Reliable events and profile sync ([persistence](persistence.md)) |
| Chomp effects, hiding a bitten fish | The biting client, straight away | Undone if the server rejects the bite |

### Loops and rates [decided]

| Loop | Runs on | Rate |
|---|---|---|
| Server frame (Heartbeat) | Server | Capped at 60 FPS, 16.67 ms [engine] |
| Tier-B fish step | Server | About 10 Hz, time-sliced across Heartbeat frames under a fixed budget |
| Tier-C predator decisions / steering | Server | 2–5 Hz / 10–20 Hz |
| State stream | Server → client | 10–20 Hz near a player, 2–5 Hz farther out |
| Tier-A fish evaluation | Client | Every rendered frame for nearby fish, at estimated server time |
| Fish rendering updates | Client | Every frame near the camera, ≤ 30 Hz mid-range, 10–15 Hz at the fog edge |
| HUD values | Client | 10–15 Hz |
| Own shark physics | Client | Engine physics step |

### Data flow

```
Your client                               Server                                     Other clients
-----------                               ------                                     -------------
IAS input -> step() -> movers -> physics --engine replication--> movement checks --engine--> draw sharks
mouth overlaps target -> chomp, hide ----BiteClaim (Blink)-----> validate with rewind
                                                                  |- accept -> Eaten (Blink) ----> remove target, effects
                                    <----BiteRejected (Blink)-----'- reject
draw tiers B/C <-- state stream (unreliable, <=950 B) <-- per-player packets <-- cells encoded once per tick
evaluate tier A <-- SchoolEnter / Scatter (Blink, reliable)
```

### Place settings [decided]

- `Workspace.StreamingEnabled = true`, configured as on the [rendering](rendering.md) page.
- `Workspace.SignalBehavior = Deferred`, so Server Authority stays possible later (D4).
- Both are set in `default.project.json`, with `Players.CharacterAutoLoads` off: sharks aren't characters ([shark-movement](shark-movement.md#body-decided)).
- `Workspace.AuthorityMode` stays at its default (client authority) until D4 changes.
- No Terrain water anywhere.
- Lighting as on the [rendering](rendering.md) page.

### Never

- Server Instances for fish, or Humanoids on sharks or fish.
- Re-encoding shared state per player.
- Allocating tables per fish per frame.
- 60 Hz loops on the server: nothing in this game needs them.

### Admin commands [decided 2026-11-12]

The user, 2026-11-12: "let me press buttons to switch sharks and do the other admin stuff", after testing the published game on a phone, where there are no keys. `src/shared/Dev/Admin.luau` says who's an admin: anyone in Studio, and in a live server the experience's owner, when a user owns it (`game.CreatorType` User and `player.UserId == game.CreatorId`; Test1's owner is the developer). Groups aren't handled.

- **The server decides.** Every admin event is checked against `Admin.allowed` where it's handled: `DevShark` and `DevTeleport` (SharkService), `DevEat` (EatService: growth and a hunter now), `DevSpawn` (DevSpawner: spawning and clearing schools and hunters in the whole server). `NetGuard` lets the Studio-only frames through from admins too, and drops them from anyone else before they're decoded. The playtests' query folder (`DevEatQuery`) and the attribute-only commands set on the server stay Studio-only.
- **The client only shows.** The admin panel (`src/client/Dev/DevPanel.luau`) and the spawner start for admins. The panel's lines name your shark, count the fish and say what the sea is doing (the player's `SeaStatus`, from the map's client, with the quality level and Roblox's graphics setting: [water](water.md#the-sea-built-2026-11-12)), then the client's memory, and since 2026-11-23 the lines memory holds the level down at and the kind of device they were set for ([rendering](rendering.md#pace-and-level-built-2026-11-23)). The admin's own infinite boost and the moves' keys and `DevPlayMove` are client-side looks and feel and follow the same check (in a live server infinite boost is off until the panel turns it on). Since 2026-11-21 the client's entry script (`src/client/init.client.luau`) requires each dev module where it starts it and nowhere else: `DevPanel` and `Spawner` for admins (the same `Admin.allowed` test that starts them), `PerfPanel` with the frame probe on (`Probe.on`), and `DevSurface` in a place with no map. A player who is none of those loads none of their code: offline, with `Admin.allowed` made to say no, none of the four loaded on the map and only `DevSurface` without one, and the Luau heap at rest was 8,634 KB where it was 8,736 with the old entry script (ree, both sides in one VM).
- **The panel:** a chip of the HUD's glass in the open water above the hotbar (`Hud.area`): an "admin" button that folds it, a line about your shark, and buttons three to a row: "< shark", "shark >", "hunter", "shrink", "grow", "inf boost" (gold while infinite boost is on), one for each of your shark's moves, "spawner", "mem test" and "mem log" (since 2026-11-23: the memory test and the session's memory so far, [testing-and-performance](testing-and-performance.md#the-memory-test-built-2026-11-23)), and with the map prototype's map "next place" and "time". Studio's keys still work (Ctrl+N and Ctrl+B, `=` and `-`, `I`, `J`, Ctrl+1 to 7, `P`, `G`, `T`). It starts open in Studio and folded in a live server; the spawner starts shut in a live server. Since 2026-11-21 neither is built until it's first shown: the panel is built as it first opens and destroyed once it has stayed folded for `FOLD_KEEP` (30 s), the spawner's as it's shown and destroyed once it has stayed shut for `SHUT_KEEP` (30 s), and what their buttons do is kept apart from the buttons, so `DevPanelPress` and `DevSpawnCommand` work with neither built ([ui](ui.md#built-only-when-needed-built-2026-11-21)). Folded and shut, the two hold 17 instances where they held 1,214. Its words are held against Roblox's Text Size setting as the HUD's are.
- **Grow and shrink** step a tenth of the growth range from the last step asked for within 4 s, else from the shark's Growth: that eases in, so a step from what's shown could land under where growth was already going (seen in Studio: two presses ended lower).
- **Checked:** `tools/admin_playtest.py` presses each button by its name through the player's `DevPanelPress` attribute (playtests can't click) and checks what it did: 12 of 12 in Studio on a local copy and in Test1, 11 of 11 offline (no map there, so no "time"). By hand in Studio, pressing "shark >", "grow" and "boost" with the mouse did as they should. Not checked in a live server: that the owner gets the panel and the server takes the owner's commands, and that anyone else gets neither.

## Invariants

- The server never trusts a client for eats, growth, currency, unlocks or purchases.
- Fish never exist as server Instances.
- Anything both sides must compute identically (school paths, hashes, quantization) lives in `src/shared/`.

## Tests

None yet.

## Open questions

- Should other players' sharks stay on engine physics replication, or move into the state stream? Decide after measuring receive bandwidth and smoothness with 20 sharks on a phone.
- Roblox hasn't published how server CPU is allocated per player since November 2025. Measure on live servers.

## History

- 2026-11-23 — The admin panel has a "mem test" button, which runs the memory test (`src/client/Dev/MemoryTest.luau`, loaded only for admins, as the panel is), and a fifth line: memory's lines and the kind of device they were set for — the user: "you can set up some way for me to send the results of some test".
- 2026-11-21 — The client's entry script requires the dev modules only where they run (the admin panel and the spawner for admins, the frame probe's panel with the probe on, the stand-in sea with no map); each was required for every player, though it built nothing for them. The admin gate is as it was — the user: "Lower memory usage ingame using any means, especially on mobile. Also improve performanc in general".
- 2026-11-12 — Admin commands: the experience's owner may use the dev events in a live server as well as anyone in Studio (`Admin.allowed`, checked by the server for each), and the dev label became an admin panel of buttons — the user: "let me press buttons to switch sharks and do the other admin stuff".
- 2026-10-30 — Created with the planned design from the tech stack research.
