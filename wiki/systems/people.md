---
title: People
status: planned
code: []
decisions: [D9, D13]
related: [food-chain, fish-simulation, eating-and-bites, rendering, animation]
last_verified: n/a (no code yet)
---

# People

## Summary

The people sharks eat are real Roblox avatars, in R6 or R15 with their clothing and accessories, just like players' own characters. Their looks come from the friends of the players in the server, or from a list of 100+ popular and niche Roblox accounts. Like fish, people are data on the server; clients draw them from a small set of avatar models, which keeps their memory and CPU cost bounded on phones.

## Spec

### Whose avatars [decided]

Set by the user on 2026-10-30:

- People are Roblox characters wearing real avatars' clothing and accessories, in R6 or R15.
- Looks come from the friends of the players in the server. When there aren't enough, they come from a curated list of 100+ popular and niche Roblox accounts.

### How [proposed]

1. **Pick:** the server collects user IDs from each player's friends (`Players:GetFriendsAsync`), then tops up from the curated list, a config module of user IDs.
2. **Fetch:** for each ID, the server fetches and caches a `HumanoidDescription` (`Players:GetHumanoidDescriptionFromUserId`). These are web calls, so it spreads them out over time, retries failures, and skips any account that fails to load.
3. **Build:** the server builds a small set of avatar models (`Players:CreateHumanoidModelFromDescription`) into ReplicatedStorage, R6 or R15 as each account uses.
4. **Draw:** people are data on the server, like fish (swimmers drift, divers hunt). Each client clones avatar models from the set into a local pool and moves them.
5. **Strip:** each clone keeps its Humanoid only because clothing and accessories need one. Its state machine is off (`Humanoid.EvaluateStateMachine = false`), its parts are anchored with collisions off, and no name shows above it.
6. **Layered clothing** is left off, since it deforms every frame.

### Gear and seats [proposed]

Proposed on 2026-10-31, when the user asked for surfers, divers, pilots, drivers, crews and passengers:

- People stay avatars; what they use is stud-modelled: a surfboard, scuba kits, a speargun and its spear, a shark cage, and the seats, decks and cockpits of boats, subs and aircraft.
- Gear an avatar wears or holds is a set of accessory meshes sharing one colour map (a tank on the back, a mask, a fin per foot), each attached to the avatar like an accessory.
- Seats, decks, rails and cockpits are sized for a default avatar, about 5 studs tall. A cockpit or dome that must show its avatar is a transparent glass mesh ([rendering](rendering.md#vehicles-gear-and-giants-proposed)).
- The model renders show avatars as plain stand-in figures that never ship.

### Budgets [target]

- Unique avatars loaded per client: about 8–16. Accessories bring their own meshes and textures, which cost memory on 2–3 GB phones ([D13](../decisions.md#d13-performance-budgets-and-first-milestone)).
- Animated people: only the 10–20 nearest the camera swim and flail. Farther ones hold a pose.

## Invariants

- People never simulate physics or collide.
- No layered clothing on people.

## Tests

None yet.

## Open questions

- Whether a phone can afford 8–16 avatars with their Humanoids, and how many animated people it can run. Measure on the first-milestone phones.
- Whether `CreateHumanoidModelFromDescription` can run on the client, which would avoid replicating the avatar models.
- **Names:** whether to show an account's name over its person. The proposal is no names, so being eaten never reads as targeting a real user.
- **Policy:** whether using other users' avatars as prey needs an opt-out. Check Roblox's Terms before release.
- What the fallback looks like when an avatar fails to load.
- Swim and flail animations: which ones, and whether people use Roblox's default swim animation.
- Who makes the curated list, and how often it's refreshed.

## History

- 2026-10-31 — Gear and seats proposed: avatars wear stud-modelled gear and ride stud-modelled vehicles, sized for a 5-stud avatar — from the user's list of things to model.
- 2026-10-30 — Created: people are Roblox avatars in R6 or R15, taken from the server's friends lists or a curated list of 100+ accounts — the user's design.
