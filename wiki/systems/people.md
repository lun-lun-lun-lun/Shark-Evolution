---
title: People
status: in progress
code: [src/shared/People/PeopleConfig.luau, src/server/People/PeopleService.luau, src/client/People/PeopleLooks.luau, src/client/Eating/AvatarLimbs.luau, src/shared/Fish/FishConfig.luau]
decisions: [D9, D13, D16]
related: [food-chain, fish-simulation, eating-and-bites, sections-and-skeletons, rendering, animation]
last_verified: 2026-11-21 (uncommitted, branch stud-model-sharks; tools/spawner_playtest.py and tools/bite_playtest.py offline; in Studio last on 2026-11-09)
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

### As built [proposed]

Built 2026-11-03, when the user asked for "Humans on the beach... Humans use r15 or r6 of popular roblox figures of friends of players in the server".

- **Who and where.** People are calm-school species ([fish-simulation](fish-simulation.md#habitats-proposed)): `beach-walker` (walks a small loop on Studport's beaches), `beach-idler` (stands), `swimmer` (on the surface of the lagoon, flats and reefs), `diver` (6–90 studs down on reefs, the Drowned District and the Galleon Graveyard), `mermaid` (4–40 down on reefs, in kelp and the Drowned District) and `siren` (10–90 down by wrecks, the drop-off and kelp). Every humanoid is an avatar (user, 2026-11-03: "whatever is a humanoid uses roblox r6 or r15"), so mermaids and sirens wear the same looks as everyone else; their stud models aren't drawn. Monsters with a humanoid build stay stud models (user, 2026-11-03, of the shark-brute: "Keep it a model"): the shark-brute, the umibozu and Cthulhu. The server never steps them; they're eaten like fish, and all are class S.
- **Looks** (`PeopleService`): look "0" is the default avatar, built at once. Then up to `TEMPLATES` 16 looks, one web call every `LOAD_GAP` 0.25 s: first `FRIENDS_PER_PLAYER` 12 friends of each player in the server (`Players:GetFriendsAsync`), then `FAMOUS` usernames resolved with `GetUserIdFromNameAsync`. Each is `CreateHumanoidModelFromDescriptionAsync(GetHumanoidDescriptionFromUserIdAsync(id), rig)`, R6 if the account's avatar type is R6 (`GetCharacterAppearanceInfoAsync`), else R15. A later player's friends replace famous looks. A failed account is skipped.
- **Stripped:** no scripts, no layered clothing (`WrapLayer` accessories removed), no name or health over it (`DisplayDistanceType` None, `NameDisplayDistance` 0), `EvaluateStateMachine` off, nothing collides, queries, touches or has mass. Every part is in the `Avatars` collision group, which collides with nothing (`SharkService.start` registers it): a Humanoid turns its torso's `CanCollide` back on whatever is set. Each look carries a `Build` number so clients can tell a replaced look from the old one.
- **The famous list** (`PeopleConfig.FAMOUS`, by username): Roblox, builderman, Shedletsky, Telamon, Stickmasterluke, Merely, asimo3089, badcc, loleris, Quenty, Coeptus, Seranok. Usernames rather than IDs, so a typo is skipped rather than loading a stranger; names I wasn't sure of were left off.
- **Which look a person wears:** look `1 + hash32(seed, 1000 + index) % 16`, the same on every client; the default until that one has loaded.
- **Draw** (`PeopleLooks`): every frame, from the calm schools SchoolView gathered ([fish-simulation](fish-simulation.md#drawing-proposed)), evaluated exactly, the `MAX_DRAWN` 16 nearest live people within `DRAW_RADIUS` 220 studs of the camera (one already drawn stays until `FishConfig.DRAW_HYSTERESIS` 20 studs further), each a pooled clone of its look. The root is anchored and the limbs hang off it on their joints (an anchored assembly, so nothing simulates), moved by one `BulkMoveTo` of the roots. Beach people stand on the ground under them (a ray every `GROUND_CHECK` 0.25 s) facing their way, the root `HipHeight + half its height` up (3 studs for R6). Swimmers, divers and mermaids lie face down along their way. Sirens hang upright where they are, facing their way, and drift slowly (`speed` 0.15).
- **One new avatar a frame [since 2026-11-21].** Of the people wanted but not drawn yet, only the nearest is made each frame, and the rest on the frames after: an avatar is a whole character cloned (109 instances for an R15, or a spare parented back) and an animation loaded, and a beach coming into range at once made a dozen in one frame (PeopleLooks' worst frame 1.9 to 3.5 ms on a PC against a mean of 0.04 to 0.12, 2026-11-09). A person whose own look has loaded since keeps the default one until its turn. A person a shark bites is made at once, whatever the frame has made (`PeopleLooks.borrow`).
- **Animated only when it could be seen [since 2026-11-21].** A person the camera can't see (its school's bounds outside the view, as fish aren't moved there) has its animation stopped until it's seen again, at every quality level. And on a weak device so has one far off: further than `STILL_RADIUS` studs from the camera, by quality level 100, 100, never, never (levels 0 to 3), `STILL_HYSTERESIS` 10 further before it stops, so one at the line doesn't stop and start. Further from your own shark as well as from the camera: the camera sits 2.4 of a shark's lengths behind it, so for a shark 35 studs long the people at its own nose were past the line from the camera alone and never moved (found by the second review). Stopped, not paused: a paused track (`AdjustSpeed(0)`) still plays, so the engine works it out and poses the rig every frame, and it would hold whatever stride it was paused in. A stopped one costs the engine nothing and stands, floats or glides in its rest pose, eased to and from it over `STILL_FADE` 0.3 s while it's in view, and it starts again at its own place in the loop (by its key), so a beach coming into view isn't all on the same foot. One the camera has only now come round to starts at once, with no ease: as first written every start eased in, so a quick pan found swimmers lying straight and bending into their stroke, at every level (found by review the same day). A person in a shark's jaws always plays.
- **Animations:** Roblox's own defaults, looped: R15 walk 507777826, idle 507766388, swim 507784897, swim idle 507785072 (`tread`, for sirens); R6 walk 180426354 and idle 180435571 (R6 has no swim, so its swimmers walk and its sirens stand idle).
- **Eaten:** by its class alone ([eating-and-bites](eating-and-bites.md#size-categories-proposed)): a shark in class S holds one and tears it apart a limb at a time (below), and from M bites and swallows one whole, in a burst of blocky blood; the server checks it like a fish. So limbs only come off for a shark in class S, whatever its length, and a shark grown one class up doesn't fight people.
- **Measured** (Place1, 2026-11-03, PC): 10 looks loaded within 15 s (all R15); 9 people drawn at the beach, 7 among the swimmers, 3 with the divers; no errors.

### Bitten [decided]

The user (2026-11-05): "also for humanoids, limbs and parts of limbs will be ripped off (ensure it works with r6 and r15 bodies)". What comes off, when and how it's drawn on each rig is on [sections-and-skeletons](sections-and-skeletons.md#people-decided): the server speaks one list of limb parts for both rigs, and `AvatarLimbs` hides R15's parts or shortens R6's limbs.

- **While bitten** a person is `PeopleLooks.borrow`ed by `CarcassLooks` out of its people's pool, held in the jaws, and `giveBack` restores it before the pool has it back. Each bite ends as any other's does, with it thrown clear, lying along its way until it's back in the crowd ([eating-and-bites](eating-and-bites.md#fights-proposed)); the blood stays the plain burst, with no spurts.
- **Nothing is added to the avatar:** no flesh and no bones, since those are real users' looks, and the head and body go last, in one swallow.
- **Studio:** `workspace`'s `DevAvatarRig` attribute ("R6" or "R15") makes everyone wear the default avatar in that rig, so `tools/bite_playtest.py` can test both whatever accounts load.

### Gear and seats [proposed]

Proposed on 2026-10-31, when the user asked for surfers, divers, pilots, drivers, crews and passengers:

- People stay avatars; what they use is stud-modelled: a surfboard, scuba kits, a speargun and its spear, a shark cage, and the seats, decks and cockpits of boats, subs and aircraft.
- Gear an avatar wears or holds is a set of accessory meshes sharing one colour map (a tank on the back, a mask, a fin per foot), each attached to the avatar like an accessory.
- Seats, decks, rails and cockpits are sized for a default avatar, about 5 studs tall. A cockpit or dome that must show its avatar is a transparent glass mesh ([rendering](rendering.md#vehicles-gear-and-giants-proposed)).
- The model renders show avatars as plain stand-in figures that never ship.

### Budgets [target]

- Unique avatars loaded per client: about 8–16. Accessories bring their own meshes and textures, which cost memory on 2–3 GB phones ([D13](../decisions.md#d13-performance-budgets-and-first-milestone)).
- Animated people: only the 10–20 nearest the camera swim and flail. Farther ones hold a pose. As built (2026-11-21): at most 16 are drawn, those out of the camera's view aren't animated, and at the two lowest quality levels nor are those past 100 studs ([As built](#as-built-proposed)).

- **Memory [2026-11-14].** A look's template is trimmed of what Roblox builds into every character and the game never reads (`src/server/Ride/AvatarTrim.luau`, [riders](riders.md#avatars-proposed)): about half an R15's instances, on the server, in every client's copy of the template and in every person drawn. A person who goes out of range leaves its avatar as a spare, out of the world; at most `PeopleConfig.POOL_SPARE` 6 are kept in all, one nothing has worn for `FishConfig.POOL_IDLE` 30 s is destroyed (5 s while memory is tight), and a look's spares go at once when its slot's avatar has been built again (its own loaded, or a friend's took a famous one's place). Until then spares were never destroyed: after one lap of the soak 12 avatars of the default look, 5,267 instances, were held for good. And weak devices draw people from fewer of the slots (the quality level's `peopleLooks`: 4, 8, 12, 16 of the 16): each different avatar drawn is its own textures and meshes, several MB on a phone, which the engine keeps long after the person has gone. Which look a person wears is then one client's own; it was already cosmetic.

## Invariants

- People never simulate physics or collide.
- No layered clothing on people.

## Tests

`python tools/bite_playtest.py Place1` (Studio; on a test copy 2026-11-05): a swimmer held by a starter loses a limb part, read off the drawn avatar: its foot and shin hidden on R15, its leg shortened on R6. Both passed.

`python tools/spawner_playtest.py` (offline on the map, 2026-11-21), read off the avatars drawn round swimmers it spawns (how many, and how many have a track playing): 150 studs off and in view at the top level, 5 drawn and 5 playing; behind the camera, 5 drawn and none playing; at the lowest level 150 studs off and in view, none playing, and from 45 studs all 5 again; and the most the folder of drawn people grew by in any one frame was 1. On the source as it was before, the second, third and last of those fail (5 playing, 5 playing, 5 made in one frame). `bite_playtest.py` offline still passes its people checks on R15 and R6 (35 of 35).

**Not verified:** how it looks in Studio or on a phone (a person stopping and starting at the edge of the view, far people gliding in their rest pose at levels 0 and 1), and what stopping the tracks saves the engine: its animation work isn't in any script's timing. The script's own row, by ree's modelled clock with 8 people drawn, is 0.018 ms a frame before and 0.019 after at the top level, and 0.017 both at the lowest. Everything else on this page has no test yet.

## Open questions

- Whether a phone can afford 16 avatars with their Humanoids and 16 animated people. Measure on the first-milestone phones.
- Mermaids and sirens have no tails: they're plain avatars. A tail worn as an accessory would set them apart.
- Gear: divers have no tank, mask or fins yet, and there are no surfers, spear divers or boat crews; their stud-model gear exists ([Gear and seats](#gear-and-seats-proposed)).
- Beach idlers stand; sunbathing and sitting need their own poses.
- Whether `CreateHumanoidModelFromDescription` can run on the client, which would avoid replicating the avatar models.
- **Names:** whether to show an account's name over its person. The proposal is no names, so being eaten never reads as targeting a real user.
- **Policy:** whether using other users' avatars as prey needs an opt-out. Check Roblox's Terms before release.
- What the fallback looks like when an avatar fails to load.
- **Limbs and Roblox's rating:** [sections-and-skeletons](sections-and-skeletons.md#content-proposed). Real users' avatars losing limbs is the riskiest thing in the game for a Mild label, and harder to defend than a shark's, so settle it before publishing. Whether it needs its own setting, or the people on the [Names and Policy](#open-questions) lines here.
- A flail when grabbed: people hang still in the jaws, their walk or swim playing on.
- The curated list is 12 names, not 100+: who adds more, and whether famous accounts' owners would mind being prey.

## History

- 2026-11-21 — At most one new avatar is made a frame; a person's animation is stopped while the camera can't see it, and at the two lowest quality levels past 100 studs (`STILL_RADIUS`, `STILL_HYSTERESIS`, `STILL_FADE`), starting again at its own place in the loop, at once for one just come into view and eased in for one in view — the user: "Lower memory usage ingame using any means, especially on mobile. Also improve performanc in general".
- 2026-11-14 — Templates are trimmed of Roblox's own bookkeeping (`AvatarTrim`), spare avatars are capped at 6 and freed when idle or stale, and the lower quality levels draw people from fewer different avatars (`peopleLooks`) — the user: "Try to lower the game's memory usage, especially on mobile, and remove any memory leaks during extended real play or possible scenarios".
- 2026-11-10 — People's parts are in the `Avatars` collision group, which collides with nothing, as riders' are ([riders](riders.md#history)): a Humanoid turns its torso's `CanCollide` back on, so a person's torso could have stopped a shark. That it did was not measured for people, only for riders — the user: "And compare too."
- 2026-11-09 — People are placed on their school's turns when far (as fish are) and not at all out of the camera's view; a drawn person's look is checked against its slot's template once a second, not every frame (two strings and two engine calls a person a frame); below the top quality level fewer are drawn (`people` 0.5 or 0.75 of `MAX_DRAWN`, [rendering](rendering.md#quality-levels-built-2026-11-09)) — the user: "Analyze my game for where its weakest and improve its performance, memory, recv, and other things so that low performance devices such as old phones can run it perfectly."
- 2026-11-06 — People are all class S: they were S to XL by what they were (a siren at XL), and at 5 studs that put them far above their size — the user: "make sure the tiers for what sharks can swallow vs bite and other stuff are properly sized for each shark. Usually if its smaller than the biggest shark in the tier it can be swallowed whole. I noticed a lot of enemies seem 1-2 tiers higher than they should be".
- 2026-11-05 — A person in a shark's size category or above is held and loses limbs and parts of limbs, then its head and body in one swallow, on R6 and R15, and nothing's added to the avatar. The report advised against tearing avatars at all (the docs name dismemberment under Restricted's graphic violence), so that risk stands, flagged to the user — the user: "also for humanoids, limbs and parts of limbs will be ripped off (ensure it works with r6 and r15 bodies)".
- 2026-11-03 — People come from SchoolView's gathered schools instead of a loop over every school, and a drawn person stays 20 studs past the draw radius, so one at the edge isn't cloned and dropped over and over — the user: "Yes build every optimization", "Then test all the different possible considerations for further optimizations that may or may not boost performance".
- 2026-11-03 — Mermaids and sirens are avatars too (R15 or R6, the same looks as other people): mermaids swim face down, sirens tread water upright with Roblox's swim idle — the user: "make the mermaids use roblox characters instead", "and the sirens", "whatever is a humanoid uses roblox r6 or r15".
- 2026-11-03 — Built: beach walkers and idlers, swimmers and divers as calm-school species, wearing friends' and famous accounts' avatars (R15 or R6), drawn 16 at a time with Roblox's default animations — the user: "Humans use r15 or r6 of popular roblox figures of friends of players in the server".
- 2026-10-31 — Gear and seats proposed: avatars wear stud-modelled gear and ride stud-modelled vehicles, sized for a 5-stud avatar — from the user's list of things to model.
- 2026-10-30 — Created: people are Roblox avatars in R6 or R15, taken from the server's friends lists or a curated list of 100+ accounts — the user's design.
