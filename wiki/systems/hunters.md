---
title: Hunters
status: in progress
code: [src/shared/Hunters/HunterConfig.luau, src/shared/Hunters/HunterCodec.luau, src/server/Hunters/HunterService.luau, src/client/Hunters/HunterLooks.luau, src/server/Dev/DevSpawner.luau]
decisions: [D5, D6, D7, D14, D16]
related: [growth, eating-and-bites, food-chain, fish-simulation, networking]
last_verified: 2026-11-21 (uncommitted, branch stud-model-sharks; tools/eat_playtest.py, spawner_playtest.py and break_playtest.py offline; in Studio last on 2026-11-13)
---

# Hunters

## Summary

The game sends hunters after sharks that grow, so staying big gets harder the bigger a shark is. They appear quietly, out of sight behind the shark, more often and more of them the more it has grown, and stronger kinds for bigger sharks: barracuda first, then the military's subs. Each stalks its shark, charges, bites (taking growth, the shark's health, [growth](growth.md)) and backs off, until the shark shrinks back to its base or gets away. A shark big enough can bite back and eat them. Hunters are tier-C predators: data on the server, streamed to clients, never Instances there.

## Spec

### The design [decided]

The user (2026-11-02): "It also gets harder to stay big because the game will try to secretly spawn more powerful enemies around to kill you like the military." Maneater does something similar with its hunters; heat that rises with size is our own take.

### Heat and spawning [proposed]

`HunterService` checks every player each step (`HZ` 15 a second):

- **Heat:** a shark whose growth fraction `g` is `HEAT_START` 0.2 or more is hunted. `heat = (g − 0.2) / 0.8`, 0 to 1.
- **How often:** a new hunter is due every `SPAWN_INTERVAL` seconds, from 28 at heat 0 to 9 at heat 1, times a random 0.75–1.25. The first comes half of 28 s after the shark crosses `HEAT_START`.
- **Not on an empty map:** where the map's `MapData.SPAWNS` is false (the test tank), heat sends no hunters; the spawner does ([fish-simulation](fish-simulation.md#the-spawner-decided-for-studio-tools)).
- **How many:** at most `MAX_PER_SHARK`, from 1 at heat 0 to 4 at heat 1 (rounded), and `MAX_TOTAL` 20 in the server.
- **Which kind:** picked by weight among the kinds whose power range holds the shark's eat class ([Kinds](#kinds-proposed)).
- **Where, secretly:** `SPAWN_DISTANCE` 170–230 studs away, past the fog ([D8](../decisions.md#d8-world-rendering)): the first half of `SPAWN_TRIES` 10 tries within 60° of straight behind the shark, the rest anywhere round it (for sharks with land or shallows behind). The spot's height is the shark's ± 15 studs, kept under the swell and over the seabed (the first thing a ray down meets), and no shark may be within `SPAWN_HIDE` 120 studs. Nothing tells the player a hunter has come.
- **With a clear way to its shark** (since 2026-11-11: a hunter never swims through the world, so it mustn't start behind it). A ray from the shark to the spot that meets the world pulls the spot in to this side of what it met, half the hunter's length and `FLOOR_CLEARANCE` clear. Where no spot is then `SPAWN_HIDE` from every shark (a lagoon, the test tank), the hunter takes the farthest pulled-in spot that's at least `SPAWN_NEAR` 60 studs off, and is seen coming; with none, no hunter comes this time.

### Kinds [proposed]

In `HunterConfig.KINDS`; `ORDER` numbers them in the stream (append, never reorder). Speeds are times the target's own swim speed, which is its base's however big it's grown ([shark-movement](shark-movement.md#size-proposed)), so hunters keep pace with a shark of any size; a held boost is 1.8 and a dash 2.6, so boosting gets away.

| Kind | Length | Hunts classes | Weight | Military | Bite (growth) | Grips | Stalk | Charge | Turn | Eaten from, or rammed |
|---|---|---|---|---|---|---|---|---|---|---|
| barracuda | 10.1 | S–M | 3 | no | 0.08 | yes | 0.8 | 1.3 | 2.6 rad/s | M |
| mini-sub | 11.8 | M–L | 2 | yes | 0.12 | no: rams | 0.7 | 1.2 | 1.5 | never eaten: rammed (1.2 million) |
| attack-sub | 40.9 | XL–SPL | 2 | yes | 0.15 | no: rams | 0.65 | 1.15 | 0.9 | never eaten: rammed (80 million) |

- So an S shark meets barracuda from `g` 0.2; mini-subs join at M, where it can eat the barracuda and break a mini-sub with a boost; at L only mini-subs come. Attack subs start at XL, which no S shark reaches. A sub is a vehicle, never bitten, only broken by a crash ([Biting back](#biting-back-proposed); since 2026-11-13): the number is its toughness, against which a shark's impact (its volume times its speed squared) is set. By a lemon shark's build, every shark a mini-sub hunts breaks one with a boost (1.1 to 11 times its toughness, M to L); an attack sub, at XL only a dash at its very top (0.6 to 1.0 times), at XXL a boost (1.1 to 1.4), and from SP anything faster than swimming. Until then the mini-sub was eaten from L and the attack sub from SP.
- "Eaten from" is its `needs` ([food-chain](food-chain.md#prey-values-proposed)), which isn't about its size: by length the barracuda is S. A calm barracuda in a school is prey by its size; a calm sub is a vehicle, as a hunting one is.
- **Drawing:** the barracuda uses the calm schools' imported barracuda mesh. The subs use their stud models (`art/models/mini-sub`, `attack-sub`) once imported into `ReplicatedStorage.HunterMeshes` (the server's `DevImports` moves them there); until then a grey cylinder hull of their length.

### Behaviour [proposed]

Each step a hunter steers toward a goal at a speed, turning at most its turn rate (in the plane its heading and the goal span, 3.5 times quicker than building a CFrame for the turn). **It handles worse than the shark it hunts** (the user, 2026-11-07: "Make it somewhat worse handling than players so it feels fair"): its turn rate is its kind's, or `ENEMY_TURN` 0.7 of the shark's own (as last thought, [shark-movement](shark-movement.md#size-proposed)) if that's less, which against a barracuda's 2.6 is only for a shark that swims like one over about 27 studs long; and its speed closes on the goal's at `ENEMY_ACCEL` 0.7 of a player's `ACCEL`, 2.1 a second ([eating-and-bites](eating-and-bites.md#constants-proposed)). It **thinks** `THINK_HZ` 3 times a second instead of every step: it sizes up its shark (length and swim speed), decides whether to give up, and once leaving checks whether any shark can still see it. Steering, charging and biting stay at every step. Its thinking, wall and seabed timers start at random phases, so hunters sent together don't all think or raycast on the same step (2026-11-03: with the timers started together, a step's p95 was five times its median, testing-and-performance).

- **stalk:** toward the shark at the stalk speed. Within `CHARGE_RANGE` 4 of the shark's base lengths plus its own length, after at least 1 s of stalking, it charges. By its base, since that's mostly what its speeds go by: from four of a grown shark's lengths a charge ran out before it got there (2026-11-06).
- **charge:** toward where the shark will be in 0.3 s at the charge speed, for up to `CHARGE_TIME` 1.4 s. If its nose (half its length ahead) comes within `BITE_REACH` 0.45 × (the shark's length + half its own), it bites, as a shark bites (since 2026-11-07, [eating-and-bites](eating-and-bites.md#bitten-back-proposed)): it takes hold of the nearest point of the shark's body. **A sub rams** instead (`grips` false; since 2026-11-13, the user: "Vehicles dont BITE you (Why was that even allowed?)"): its hit lands as it touches, taking its kind's bite off the shark's growth (none while the shark is safe just now), and it retreats; it never takes hold, drags or shakes. Its weapons, torpedoes and missiles, would need projectiles.
- **grip:** it's on the shark's body, its position each step from the shark's root (so its history matches what clients draw), for the tear time of the gap as it sees the shark, dragging and shaking the shark by its share of size and strength. Then the shark's thrown off and the server takes the kind's bite off its growth ([growth](growth.md#mass-and-the-growth-fraction-proposed)), which can kill, and it retreats. It lets go early if the shark's moved by the server, and it finishes its bite before giving up on a shark gone back to its base. Missing, it retreats too.
- **retreat:** away from the shark at the stalk speed for `RETREAT_TIME` 1.6 s, then stalks again.
- **leave:** it gives up when the shark is back at its base (`g` 0), more than `GIVE_UP_DISTANCE` 450 studs away, or gone, or after `LIFETIME` 150 s. It swims straight on and vanishes after `LEAVE_TIME` 8 s, or as soon as no shark is within 180 studs (1.5 × `SPAWN_HIDE`). A hunter asked for by name doesn't give up on a shark at its base until that shark is killed ([Studio tools](#studio-tools)).

It keeps `SURFACE_CLEARANCE` 3 studs under the swell and `FLOOR_CLEARANCE` 3 over the seabed (checked `FLOOR_CHECK` 2 times a second, by a ray down from a length above it), plus 0.3 of its length. `WALL_CHECK` 4 times a second it casts a ray ahead (0.6 s of travel plus its length); a hit pushes its heading off the wall along the wall's normal, the push halving each check after.

**It never swims through the world** (since 2026-11-11, the user: "make sure entities dont ignore/noclip the map when moving"; before, the push above only steered it, and it went through what it didn't turn from in time). Each step, before it moves, a ball as wide as its body (half its length times the wider of its `standIn`'s width and height) is swept from its middle along its heading, as far as this step and its nose reach. If the ball meets the world the hunter goes no nearer: its heading is pushed off along the normal, and it slides along what it met if a second sweep that way is clear, or stays where it is. In `ree` a 40.9-stud attack sub after a shark behind a wall came within 7.9 studs of it by its middle (its body is 13.1 wide) and never into it.

### Biting back [proposed]

**A sub is rammed, never bitten** (since 2026-11-13, the user: "Sharks wouldnt be biting vehicles, they'd need speed and heaviness to ram and destroy them"). Its eat mode is "ram" ([eating-and-bites](eating-and-bites.md#how-prey-is-eaten-proposed)): your jaws pass it by, and the server refuses a bite on it. Your shark's nose crashing into one breaks it as it breaks a vehicle in a school ([destruction](destruction.md#vehicles-proposed)): your client finds the sub drawn ahead (`Breaking`'s `hunterAhead`, its chunks where `HunterLooks` draws it, at its species' size), and if the hit takes a piece off, the sub isn't drawn for `HUNTER_HIDE` 2 s while it claims the crash (`RAM_HUNTER`, at the time it was drawn). The server judges it against where the sub was then (`HunterService.peek`), within the nose's reach plus `HUNTER_RAM_TOLERANCE` 0.25 of the sub's length (it knows only the sub's heading now), and a crash that takes a piece off ends its hunt (`HunterService.remove`) and leaves its wreck where it was, from no school (school 0), which nothing takes back; its chunks are eaten as any wreck's. Refused (`HUNTER_REFUSED`), it's drawn again. Too soft a hit leaves it be, and the shark swims on through it: it has no body.

The rest of this section is the barracuda's.

A shark whose eat class reaches the kind's "eaten from" class bites it on its own ([eating-and-bites](eating-and-bites.md#bites-proposed)), and how goes by the same sizes as any prey ([eating-and-bites](eating-and-bites.md#how-prey-is-eaten-proposed)). Smaller than the biggest shark on the shark's rung, it goes down whole, feeding the shark its mass, up to `SWALLOW_GAIN` of the shark's own (`HUNTER_KILLED`). About its size or a rung up, it's a fight: the server takes it out of the hunt (`HunterService.remove`) and it becomes a bitten creature like any other, held, torn and left swimming off wounded (`WoundService`), which drops out of the stream. A barracuda then fights back as any fighter does, charging and biting the shark that bit it until it gives up ([eating-and-bites](eating-and-bites.md#fight-back-proposed), since 2026-11-07); a sub doesn't (the attack sub did from 2026-11-07 to 2026-11-13). Its bite is named by its hunter kind.

With hold of the shark, the hunter can't be bitten by it (`HunterService.isGripping`), past a grace for a client the news hadn't reached (`GRIP_GRACE`). Below the "eaten from" class a shark can't bite it at all, whatever their real sizes, and gets "Needs M" (or whichever class). Other prey above a shark's class can be bitten for a smaller portion, but a hunter can't: holding on would take it out of the hunt, so one latched on before it had ever bitten back would feed the shark instead of hunting it.

The server checks a bite on a hunter like one on a fish, against where the hunter was at the claim's time (`HunterService.peek`): it keeps `HISTORY` 151 positions (about 10 s at 15 Hz, as far back as a claim can be) and interpolates between them, using the oldest if the time is older. The claim's time is when the hunter was drawn (`HunterLooks.seenAt`): an interpolation delay ago, or the newest snapshot if a stall has stopped them coming.

### Network [proposed]

Every step with hunters (and one empty packet after the last goes), the server encodes them all once into one buffer and sends it to every player on the `ReplicatedStorage.Remotes.Hunters` UnreliableRemoteEvent: Channel 2, the continuous state stream, not a Blink event ([networking](networking.md#channel-2-the-state-stream-unreliable), D5). A 10-byte header, then the stream's decided 10-byte record per hunter, little-endian:

| Offset | Type | Field |
|---|---|---|
| 0 | u16 | sequence, wrapping at 65,536 |
| 2 | f64 | server time |
| per hunter, from 10: | | |
| +0 | u16 | id: the kind's number in `ORDER` in the top 4 bits, a slot (1–4,095, the next free one) in the low 12 |
| +2 | u16 × 3 | x, y, z: round((v − mapMin) × 8), 1/8-stud steps, with `mapMin` −4,096 on every axis |
| +8 | u8 | yaw, 256 steps a turn (0 faces −Z) |
| +9 | u8 | pitch, 256 steps from −90° to +90° |

- 20 hunters make 210 bytes, under the 950-byte packet cap ([D5](../decisions.md#d5-networking)). At 15 Hz that's at most about 3.2 KB/s to each player, and nothing when there are none.
- Decoding checks the size first: shorter than the header, not a whole number of hunters, more than `MAX_TOTAL`, or a time that isn't finite, decodes to nothing. A hunter of an unknown kind is skipped.
- Clients drop a packet whose sequence isn't newer than the last (unreliable packets can arrive out of order).
- Not yet: interest filtering (every player gets every hunter) and lower rates far away.

### Drawing [proposed]

`HunterLooks` keeps the last 6 snapshots and draws each hunter `INTERP_DELAY` 0.2 s behind the server's clock, between the two snapshots around that time (or the last one it was in). Each kind draws from its own pool of anchored parts with no collisions, queries or touches, moved by one `BulkMoveTo` a frame. Eating aims bites at hunters where they're drawn.

- **A hunter's part [2026-11-21]** is a copy of its kind's imported mesh kept as a fish's pooled part is ([fish-simulation](fish-simulation.md#drawing-proposed)): it never bends (a barracuda hunter swimming on its bones near the camera is drawn from its parts mesh, and this part hidden meanwhile), so the copy has no `Bone`s, where a mini-sub's had kept its nine on every hunter drawn; the server takes them out of the models in `HunterMeshes` and `FishMeshes` as it starts as well. And drawn through a SurfaceAppearance, it lets go of its `TextureID`, which named the same colour map a second time.
- **Its parts mesh** (what it's drawn from once it's bitten, wrecked, or swimming on its bones) is loaded ahead as any creature's is, by how near the hunter is and by the quality level (`FishConfig.warmFrom`, [fish-simulation](fish-simulation.md#drawing-proposed)): from 1,010 studs for a barracuda, 1,180 for a mini-sub and 4,090 for an attack sub at the top level, and from 202, 236 and 818 studs at the lowest (an attack sub's, not past the level's `fishFar` 600 from its body). Hunters appear 170 to 230 studs from their shark, so one that's after you is loaded for as it comes, at any level. Until 2026-11-21 every hunter in the server had it loaded and kept on every client, wherever it was and whoever it was after.
- **Each frame** every hunter in the newest snapshot is placed between two snapshots (`sample`), whatever its distance, and they're moved in one `BulkMoveTo`. Finding a hunter in a snapshot is a function of its own (`placeIn`); until 2026-11-21 `sample` made a closure for it on every call, one allocated for every hunter every frame.
- **What's kept [2026-11-14].** A kind's spare parts are destroyed once nothing has drawn from them for `FishConfig.POOL_IDLE` 30 s (5 s while memory is tight), as the fish pools' are. A client that hasn't had a packet for `HunterConfig.STREAM_STALE` 2 s takes it there are no hunters: the server streams every tick while there are any and once more, empty, when the last has gone, and that one packet is unreliable like the rest, so losing it left the hunters of the newest packet drawn, with their parts, until the next hunter came. A grip's record goes 30 s after it lets go, a hidden hunter's when its time is up, and a shark's model when its player has left.

### Constants [proposed]

In `src/shared/Hunters/HunterConfig.luau`, besides each kind's numbers above. First guesses.

| Constant | Value | What it sets |
|---|---|---|
| `HZ` | 15 | Steps a second, and stream packets |
| `HISTORY` | 151 | Positions kept for bite checks: `CLAIM_MAX_AGE` × `HZ` + 1 |
| `HEAT_START` | 0.2 | Growth fraction from which a shark is hunted |
| `SPAWN_INTERVAL` | 28 → 9 s | Between hunters, from heat 0 to 1 |
| `MAX_PER_SHARK` | 1 → 4 | Hunters on one shark, from heat 0 to 1 |
| `MAX_TOTAL` | 20 | Hunters in the server |
| `SPAWN_DISTANCE` | 170–230 studs | Where they appear |
| `SPAWN_HIDE` | 120 studs | No shark this close to a new hunter |
| `SPAWN_NEAR` | 60 studs | The nearest a hunter appears where nowhere with a clear way to its shark is `SPAWN_HIDE` off |
| `SPAWN_TRIES` | 10 | Spots tried, half behind the shark |
| `CHARGE_RANGE` | 4 lengths | Charge from this many of the shark's base lengths plus its own |
| `CHARGE_TIME` | 1.4 s | Longest charge |
| `BITE_REACH` | 0.45 | Bite reach, × (shark's length + half its own) |
| `RETREAT_TIME` | 1.6 s | Backing off |
| `GIVE_UP_DISTANCE` | 450 studs | Gives up past this |
| `LIFETIME` | 150 s | Gives up after this |
| `LEAVE_TIME` | 8 s | Vanishes this long after giving up |
| `SURFACE_CLEARANCE`, `FLOOR_CLEARANCE` | 3, 3 studs | Room under the swell and over the seabed |
| `FLOOR_CHECK` | 2 | Seabed checks a second |
| `WALL_CHECK` | 4 | Wall checks a second |
| `THINK_HZ` | 3 | Thinks a second (sizing up, giving up, out of sight) |
| `INTERP_DELAY` | 0.2 s | How far behind the server clients draw them |

### Studio tools

`J` sends a hunter after your shark now (the Studio-only `DevEat` Blink event), of a kind that hunts your class. The spawner panel sends one of any kind, whatever your class, and its Clear all removes every hunter ([fish-simulation](fish-simulation.md#the-spawner-decided-for-studio-tools)).

A hunter asked for by name (`stays`, set by the spawner's `spawnNow(player, kind)`) hunts a shark at its base (`g` 0), which any other gives up on. A hit at the base kills, so when its shark is killed, by anything, every hunter on that shark loses `stays` and leaves: otherwise it would kill the shark again each time `SPAWN_SAFE` ran out, a small map being all inside `GIVE_UP_DISTANCE`. `J`'s hunter, of a kind the game picks, gives up as the game's do: at its first think, and about 5 in 6 of them vanish at once, since they appear 170 to 230 studs away and a leaving hunter goes as soon as no shark is within 180. So grow first to see `J`'s hunt.

## Invariants

- No hunter exists as a server Instance; clients draw them from the stream.
- The stream is encoded once per step and the same buffer goes to everyone.
- Only the server applies a hunter's bite, and only through growth.
- A hunter never appears within `SPAWN_HIDE` of any shark, unless nowhere with a clear way to its shark is that far, and never within `SPAWN_NEAR`.
- A hunter appears with nothing of the world between it and its shark, and its middle never comes within half its body's width of the world.

## Tests

- **Ramming a sub (2026-11-13):** `tests/ree/ServerEat.luau`, "ramming a hunting sub": a crash too slow, from off it or on a hunter that isn't there is refused; a grown shark's dash wrecks a hunting mini-sub, its hunt is over, and everyone hears of its wreck from no school; a bite on a sub is refused. `tools/break_playtest.py`, in the dev world and on the map: a mini-sub sent by name comes, a grown shark that dashes at it (homing, its camera on the sub) breaks it, the server has one hunter fewer, a mini-sub wreck lies there, and the shark's jaws never took hold of it. `ree_check.py` 248 of 248; offline 47 of 47 and 38 of 38.
- `python tools/ree_check.py` (no Studio, [offline-tools](offline-tools.md); 2026-11-06): heat sends hunters after a shark at `g` 0.9, one bites a shark that holds still (8.1 s in that run), and biting one in reach is answered by its size. Since 2026-11-13, last of all, a barracuda sent by name takes hold of a shark that holds still and throws it off, and a mini-sub sent by name hits it without taking hold (230 of 230).
- `tests/Growth.spec.luau` (Lune): which kinds hunt each class from S to SPL, and which class eats them; a snapshot round-trips (ids, kinds, positions within 1/8 stud, headings), and ragged, short, oversized and NaN-timed packets are refused.
- `python tools/eat_playtest.py` and `tools/spawner_playtest.py` (Studio, a copy of Place1, 2026-11-05, and again with the new sizes 2026-11-06): a hunter above the shark's class bites it and kills it, and isn't bitten back; 16 and 14 checks, all passed.
- `python tools/eat_playtest.py Place1` (Studio, test tank, 2026-11-03): out in open water at `g` 0.75, two hunters are sent (the shark ate a lone barracuda hunter before it could bite); both are drawn, one bites and growth falls (0.653 to 0.539). All 16 checks passed.
- `python tools/eat_playtest.py Place1` (Studio, 2026-11-02): with the shark at `g` 0.75, a hunter is sent; the server has 2 (one due by heat as well) and the client draws 2; one bites within 25 s and growth falls (0.750 to 0.609); at `g` 0.02 a barracuda's bite kills and the shark starts over. All passed.
- `python tools/ree_check.py`, "nothing through the world" (2026-11-11): a hunter sent while its shark is 60 studs from a wall appears on the shark's side with nothing between them; with the shark moved behind the wall it comes up to it and never into it, over 20 s. `tools/spawner_playtest.py` on the test tank, offline and in Studio: a sub sent by name still hunts its shark down and kills it.
- Not yet measured: the server's cost per hunter step (now with one or two ball sweeps in it), and drawing on a phone.

## Open questions

- **Secret or warned.** The [ui](ui.md#world-markers-proposed) page plans threat arrows and a "Barracuda hunting you" alert. The user said the game spawns hunters secretly; whether a hunter that has found you shows an arrow is still open. None do now.
- **More military.** Spear divers and their harpoons, helicopters, sea mines and torpedoes (all on [food-chain](food-chain.md), with stud models) aren't hunters yet. Subs ram (again since 2026-11-13); firing torpedoes needs projectiles.
- **jecs.** [D6](../decisions.md#d6-fish-model-and-ecs-scope) puts tier-C predators in jecs. There are no Wally packages yet, so hunters are a plain array of records for now; move them when jecs lands.
- **Paths.** Hunters push off walls and are stopped by them, but don't path-find, so a reef between one and its shark holds it there; it gives up in time. A shark can now hide behind a rock.
- **A shark hugging a wall** is harder to bite: a hunter's nose stops short of the wall behind it. Not tried in play.
- **A stalled shark holds still on the server** (found 2026-11-06 by reading the code, not measured). Hunters chase the server's copy of a shark, which doesn't move during a stall, so one can catch a shark that was swimming away the whole time. Its bites are the server's, so nothing on the client can undo them. Watch for it on a bad connection.
- **Tuning:** every number, especially how fast heat brings them and how hard they bite.
- **Nothing it can't bite back at L.** An S shark grown to L meets only mini-subs and can eat them. Before the merge a starter two classes up still met subs it couldn't eat. Play it, and if the top of S feels safe, keep mini-subs inedible until XL or send attack subs at L.
- **Interest:** send each player only hunters near them once there are many players.

## History

- 2026-11-21 — A hunter's part has no Bones and lets go of its `TextureID` (not yet looked at in Studio beside the old), its parts mesh is loaded ahead only when the hunter is near enough by the quality level's rule, and placing a hunter no longer allocates a closure each frame — the user: "Lower memory usage ingame using any means, especially on mobile. Also improve performanc in general".
- 2026-11-14 — Idle spare parts are freed, a stream gone quiet for 2 s means no hunters (`STREAM_STALE`), and records kept by hunter or by player are swept — the user: "Try to lower the game's memory usage, especially on mobile, and remove any memory leaks during extended real play or possible scenarios".
- 2026-11-13 — Subs are rammed, never bitten: a crash that takes a piece off a hunting sub ends its hunt and leaves its wreck (`RAM_HUNTER`, `HUNTER_REFUSED`, `HunterLooks.hide`); a bite on one is refused. The mini-sub was eaten from L and the attack sub from SP — the user: "Sharks wouldnt be biting vehicles, they'd need speed and heaviness to ram and destroy them. So if you rush into a boat you'll break it, but you wont be biting boats".
- 2026-11-13 — Subs ram: a hunting mini-sub or attack sub's hit lands the moment it touches, and it backs off, with no hold, drag or shake (`grips` false); a sub taken out of the hunt by a fight doesn't fight back. The barracuda still bites as a shark does — the user: "Vehicles dont BITE you (Why was that even allowed?)".
- 2026-11-11 — A hunter never swims through the world: it appears with a clear way to its shark (pulled in to this side of whatever's between, `SPAWN_NEAR` 60 at the nearest), and a ball as wide as its body swept ahead each step stops it, sliding along what it meets — the user: "make sure entities dont ignore/noclip the map when moving." On the test tank a sub sent by name used to appear outside the tank and swim in through its wall.
- 2026-11-07 — A hunter turns no faster than `ENEMY_TURN` 0.7 of the shark it hunts, besides its kind's rate, and its speed closes on its goal's at `ENEMY_ACCEL` × `ACCEL`, 2.1 a second (was 2) — the user: "Give the enemies fair actual turning and movement", "Make it somewhat worse handling than players so it feels fair".
- 2026-11-07 — A hunter's bite takes hold of the shark as a shark's does, drags and shakes it by size and strength, then tears its bite and throws it off; it was a hit the moment it touched. `tools/eat_playtest.py`'s kill check keeps the shark's last growth topped up, since hunger used to take it before the hold's end — the user: "let the enemies work with the exact same biting thing I do".
- 2026-11-07 — A barracuda or attack sub taken out of the hunt by a fight fights back as other fighters do ([eating-and-bites](eating-and-bites.md#fight-back-proposed)) — the user: "Make others fight back, like the enemy sharks".
- 2026-11-06 — `HISTORY` 16 → 151, and a bite says when the hunter was drawn, so a claim held up by a stall finds the hunter where the shark saw it ([eating-and-bites](eating-and-bites.md#how-old-a-claim-can-be-decided)) — the user: "Yes, build it".
- 2026-11-06 — A hunter's speed goes by its shark's speed as it is now, part of the way up with its growth ([growth](growth.md#the-drawn-size-proposed)), since it's set against that shark's swim speed. Its charge range stays by the base. A barracuda hunter near the camera swims on its bones ([animation](animation.md#fish-decided)) — the user: "Make the players movement scale up with their new size a bit. Not as much as a shark that was starting at that size, but a bit, so they dont feel as sluggish, but still weighty."
- 2026-11-06 — Hunters' speeds and charge range go by the shark's base length, now that growing doesn't change how it swims. Going by its grown length, a charge ran out of time short of it, and a stationary shark at `g` 0.75 went 25 s unbitten — the user: "make growth less abrupt and snappy, and make it not affect movement, it kinda feels like a stutter".
- 2026-11-06 — "Eaten from" is a hunter's `needs`, separate from its size class now that classes follow length; the gates themselves are unchanged, so a shark can't simply out-grow what hunts it by size. Noted on [food-chain](food-chain.md#open-questions) that a megalodon still can't bite an attack sub — the user: "make sure the tiers for what sharks can swallow vs bite and other stuff are properly sized for each shark. Usually if its smaller than the biggest shark in the tier it can be swallowed whole. I noticed a lot of enemies seem 1-2 tiers higher than they should be".
- 2026-11-05 — A hunter in a shark's size category is held and torn like any prey, and leaves the hunt when bitten; it no longer has a number of bites in it, flashes or retreats from a bite. A hunter above a shark's class still can't be bitten, or a starter would have latched on to its first barracuda and fed on it instead of being hunted: found when `tools/eat_playtest.py` and `tools/spawner_playtest.py` stopped being able to get a shark killed — the user: "I want to upgrade my bite system in game", and the three rules on [eating-and-bites](eating-and-bites.md#the-design-decided).
- 2026-11-05 — T, XS and S are one class. Barracuda hunt S and M and are eaten from M; mini-subs hunt M and L; attack subs keep XL to SPL. So a starter meets barracuda first and subs join once it has grown a class, as before — the user: "Merge the T, XS, and S tiers into just S (small)", and, asked which sizes they should hunt, "Barracuda S-M, mini-subs M-L".
- 2026-11-05 — A hunter asked for by name stays on a shark at its base until that shark is killed, then leaves. It used to give up at its first think, and about 5 in 6 vanished at once, so the spawner said "Sent" and nothing came, which `tools/spawner_playtest.py` only passed by catching it in time. Each kind sent after a base-size lemon shark on the test tank killed it in 12 to 18 s and left about 8 s later; three barracuda at once killed it once, in 9.9 s, and all left — the user, asked whether hunters sent from the spawner should stay after a base-size shark: "Yes, make them stay".
- 2026-11-03 — Hunters think at `THINK_HZ` 3 and steer every step, their timers start at random phases, they turn without building a CFrame, and the server finds one by id from a table instead of a search. Measured: 20 hunters cost under 0.1 ms a step either way; staggering cut a step's p95 from five times its median — the user: "Yes build every optimization", "Then test all the different possible considerations for further optimizations that may or may not boost performance".
- 2026-11-03 — Heat sends no hunters on a map with `MapData.SPAWNS` false (the test tank); the spawner sends any kind (`spawnNow(player, kind)`) and clears them — the user: "dont make the test tank spawn any mobs. Give me a spawner gui where I can choose to spawn them myself".
- 2026-11-02 — The stream's records follow the decided layout on [networking](networking.md) (u16 id, u16 positions at 1/8 stud from `mapMin`, u8 yaw and pitch) instead of a kind byte and i16 positions at 1/4 stud; the kind moves into the id's top bits, and the hurt flash is the biter's own. Found while moving the remotes to Blink — the user: "make the eating and other remotes use blink, im not sure why you made the choice to not have it that way".
- 2026-11-02 — Created and built: heat from growth, secret spawns behind the shark, barracuda, mini-subs and attack subs with stalk, charge, bite and retreat, biting back, a 10-byte stream, and interpolated drawing with sub stand-ins — the user: "It also gets harder to stay big because the game will try to secretly spawn more powerful enemies around to kill you like the military."
