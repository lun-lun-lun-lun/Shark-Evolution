---
title: Growth
status: in progress
code: [src/shared/Eating/Growth.luau, src/shared/Eating/EatConfig.luau, src/server/Eating/GrowthService.luau, src/client/Hud/SizeRing.luau]
decisions: [D14, D16]
related: [eating-and-bites, hunters, size-tiers, food-chain, shark-movement, ui, persistence]
last_verified: 2026-11-09 (uncommitted, branch stud-model-sharks; Lune specs, ree and tools/eat_playtest.py on Test1)
---

# Growth

## Summary

Growth is the shark's health: there's no separate health bar. Eating makes a shark bigger, up to three times its base length and two size classes up, so it can eat bigger prey. Hunger keeps shrinking it back toward its base, and the bigger it is the more it must eat, so small prey can't keep a big shark big. Hunters ([hunters](hunters.md)) take growth away with every bite, and a bite bigger than the growth left kills. The server decides all of it; clients only show it.

## Spec

### The design [decided]

The user's design (2026-11-02), their own take on a health mechanic instead of Hungry Shark's:

- "You have to keep eating to get bigger. Eating more can up to triple your size and increase your shark's size class by 2, allowing you to eat bigger things."
- "If you don't keep eating big enough things for your newly grown appetite you'll go back to being small in your base class."
- "It also gets harder to stay big because the game will try to secretly spawn more powerful enemies around to kill you like the military" ([hunters](hunters.md)).
- Later, size and other stats will be upgradable ([Upgrades](#upgrades-proposed)).

### Mass and the growth fraction [proposed]

Each shark has a **mass** `m`, its weight over its base weight: 1 at its base, `MAX_SCALE³` = 27 at the most. Its length scale is `m^(1/3)`, so at the most it's `MAX_SCALE` = 3 times its base length.

The **growth fraction** `g = ln(m) / ln(MAX_SCALE³)` runs from 0 at the base to 1 at the most. Equal steps of `g` are equal steps of length, so the growth bar fills evenly with length.

- **Eating** prey of mass `p` (studs³, [food-chain](food-chain.md#prey-values-proposed)) adds `FOOD_GAIN × p / baseMass` to `m`, capped at 27. `baseMass` is the shark's body volume at its base length (`SharkSizes.volume`): 11.5 studs³ for the lemon shark. The same prey adds the same mass to any shark of a species, so it's worth less growth the bigger the shark already is: that's the appetite. A reef fish takes a lemon shark's growth up 3.0% at its base and 0.3% at `g` 0.7.
- **One swallow** adds at most `SWALLOW_GAIN` 0.35 of the shark's own mass (`Growth.swallow`), so one big meal can't take it up a class at once: a whole ocean sunfish, worth 7.9 mass, takes a base-size lemon shark from 1 to 1.35.
- **A torn bite** feeds the shark that bite's share of the prey's mass, up to `CHUNK` of the shark's own body in food, which `FOOD_GAIN` then multiplies like any other: at most 42% of its mass at its own size ([eating-and-bites](eating-and-bites.md#how-much-a-bite-takes-proposed)). It counts as eating, so a fight stops hunger.
- **Hunger:** `HUNGER_DELAY` 3 s after the last eat, mass burns in proportion: `m ← max(1, m·e^(−k·dt))` with `k = 3 ln(MAX_SCALE) / HUNGER_TIME`, so `g` falls by `1/HUNGER_TIME` a second. Hunger alone takes a shark from the most to its base in `HUNGER_TIME` 120 s, from two classes up in 82 s, from one class up in 41 s, and never below the base. The server ticks it `HUNGER_HZ` 4 times a second.
- **Hits** take `damage` off `g` (each hunter kind's own, [hunters](hunters.md#kinds-proposed), or a creature fighting back's, [eating-and-bites](eating-and-bites.md#fight-back-proposed)). A hit bigger than the `g` left kills: the shark goes back to the start at its base, and nothing can hurt it for `SPAWN_SAFE` 3 s. A shark at its base dies to any hit, except one that can't kill (`GrowthService.hurt`'s `lethal` false: an equal fighting back), which takes `g` down to 0 at most. Hunger never kills.

What it takes, for a lemon shark eating small prey (reef fish or shrimp swarms, 0.085–0.088 studs³) at `FOOD_GAIN` 14:

| | Mass | Length | Small prey to get there (no hunger) | Small prey a second to stay |
|---|---|---|---|---|
| Base (S) | 1 | 1× | — | 0 |
| One class up (M) | 3.09 | 1.46× | about 20 | 0.8 |
| Two classes up (L) | 9.6 | 2.12× | about 83 | 2.6 |
| The most | 27 | 3× | about 250 | 7.2 |

So a sustained frenzy on small prey can just reach two classes up, and holding it needs bigger prey: a person (worth 1.83 mass, about 18 small fish), or a barracuda or a stingray, worth more (4.6 and 7.8) but capped at 3.4 mass at L, about 13 s of hunger there. `SWALLOW_GAIN` and `CHUNK` keep one big catch from doing it all at once: a swallow adds at most 35% of the shark's mass and a torn bite at most 42%, so a whole fight with another lemon shark took a starter from `g` 0 to 0.43, one class up and a little more, in 5.4 s (Studio, 2026-11-06).

### Size class [proposed]

The **eat class** is the base tier's class plus one for every `TIER_STEP` (1.4573, the size ladder's step, [size-tiers](size-tiers.md)) the shark's length has grown: `baseClass + floor(ln(scale) / ln(TIER_STEP))`. Classes are indexes into the ladder S, M, L and up (`EatConfig.TIERS`), and the base class is the species' tier. Two steps are 2.12× and three are 3.09×, so tripling the length is two classes up and no more, as the user asked.

Every S shark goes S, M, L, whatever its length (the user's choice, 2026-11-05, over a class that follows length). So at the bottom of the ladder a class isn't a length: S holds sharks from 7.7 to 18.2 studs ([size-tiers](size-tiers.md#roster)), a lemon shark eats as M at 11.5 studs and as L at 17.0, a blacktip reef shark at about 23 and 34, and an L-tier shark is 36 to 43 studs at its base. From M up, a tier's sharks are about the length a shark of the tier below grows to.

So the class is for what isn't about size: hazards, hunters and people. What a shark swallows and fights goes by its own length ([eating-and-bites](eating-and-bites.md#size-categories-proposed)), so it changes with every step of growth, not only at a new class.

### The drawn size [proposed]

The length moves in `GROWTH_STEPS` 28 even steps of `g`, each about 4% of length: `length = baseLength × MAX_SCALE^(round(g × 28) / 28)`. The class is read off it, so it rises at step 10 (1.48×) and step 20 (2.19×). A new step only sets the shark model's `Length` attribute and its `Volume` (its weight, for splashes) (`SharkService.setLength`), and what eating needs (how prey is eaten, the mouth) reads `Length` at once. The rest happens on each client, a sliver at a time, so a new size never interrupts a swim (the user, 2026-11-06: "make growth less abrupt and snappy, and make it not affect movement, it kinda feels like a stutter"):

- **It eases in.** Every client draws the shark at a length easing to `Length` on a critically damped spring at `GROW_EASE` 4 a second (`Growth.easeLength`): about 90% there in 1 s, no jump at either end, no overshoot, and the same at any frame rate. A shark too far off to see, or just moved by the server (killed and back at the start), takes its new size at once.
- **The look is scaled in place, not rebuilt.** `SharkLooks` calls `Model:ScaleTo` whenever the drawn length is `GROW_SCALE_STEP` 0.25% from its last size, too little to see (since 2026-11-21, at the two lowest quality levels another player's shark every 1%, `SharkLooks`' `GROW_STEP_OTHERS`: 4 scales a growth step; your own keeps 0.25%, and every shark is scaled to its length exactly when it arrives), and the rig, the swimming body and the face rescale what they keep (`SharkRig.rescale`, `SwimBody.rescale`, `SharkFace.rescale`; `StandIn.rescale` for a stand-in). The body keeps its swing, and a bite or a roll plays on through it. Until a step's done it costs 12 scales at 30 frames a second and 14 at 60 (counted over all 28 steps, 2026-11-21) spread over a second instead of a clone, a rig fit and a new face in one frame.
- **Movement changes a bit, and only as it eases.** A grown shark moves `GROWTH_MOVE_SHARE` 0.5 of the way, on a log scale, from its base to a shark built that size (the user, 2026-11-06: "Make the players movement scale up with their new size a bit. Not as much as a shark that was starting at that size, but a bit, so they dont feel as sluggish, but still weighty."): it swims as a shark `base^0.5 × length^0.5` long, so at 3× its length it's as a shark 1.73× as long, swimming 1.32 times as fast against 1.73 for one built that size, and turning 0.85 as fast against 0.72. `BaseLength` is an attribute the server sets at spawn and never changes. A bigger shark also pulls harder in a tug ([eating-and-bites](eating-and-bites.md#the-tug-proposed)).
- **The physics body and its speeds** ease the same way on the owner's client, the only one that simulates it: every physics step while the length eases, everything that goes by it (`SwimStep.resize`), so its speed moves as smoothly as its size; the box's size in `GROW_SCALE_STEP` slivers, its forces following its mass. The server built the box at the base and never resizes it. The server's speed check raises its limit as soon as the shark grows, before the client can speed up, and lowers it `CHECK_SHRINK_WAIT` 3 s after it shrinks, once the client has eased down ([shark-movement](shark-movement.md#server-checks-decided)).
- **The camera** sits by the body's eased length, so it draws back with it.

Measured on a PC (2026-11-06, [testing-and-performance](testing-and-performance.md#measurements)): over 8 steps while swimming, no rebuilds against 8, the mesh's length changing at most 0.03 studs in a frame against 0.42, and the camera moving no more than it does on a plain swim (0.40 studs in a frame against 0.36) against up to 1.17. Speed rose smoothly from 30.0 to 32.4 over those 8 steps, by at most 0.3 in half a second, where it used to jump. Not measured on a phone, where the rebuild's hitch would have been far worse.

Growth scales the shark's mesh, so its studs grow with it, up to 3 times. That's the one exception to fixed-size studs, the user's choice (2026-11-02, [size-tiers](size-tiers.md#studs-decided)).

### What clients see [proposed]

The server writes, on the shark model: `Growth`, `EatClass`, `BaseClass` and `Hungry` (shrinking now). Everyone sees `Length`.

- **`Growth`** is `g` to `GROWTH_SHOWN` 0.001 whenever the shark eats or is hit. While hunger drains it, clients are told only once it has lost `GROWTH_HUNGER_SHOWN` 0.004 since they were last told, and when it reaches 0 (2026-11-09, `Growth.told`). An attribute's every change goes to every client near the shark, and hunger's ticks (`HUNGER_HZ` 4) each moved the third decimal: 4 changes a second for every hungry shark, 80 a second with a full server shrinking, against 2 a shark now. The HUD's ring eases between values, and takes a drop of more than `RING_HIT` 2% of the way through a size class at once for a hit and flashes: 0.0069 of growth in a whole class, 0.0063 in the shorter top one. A tick loses 0.0021, so the steps told are 0.004 or 0.005 and stay under that, which `tests/Growth.spec.luau` holds them to. (The first value, 0.005, told steps of up to 0.007, and a hungry shark's ring flashed as if hit every few seconds: found by review before anyone played it.) The server's own number is exact throughout.

### HUD [proposed]

HUD v2's size ring, in the middle of the hotbar ([ui](ui.md#hud-v2-proposed), `src/client/Hud/SizeRing.luau`), shows growth. It reads the attributes 12 times a second:

- the letter is the class the shark eats as (`EatClass`), and five arcs round the ring's top are S to XXL: those below it aqua, it gold;
- the water is the share of the way through the current class: each class up is `TIER_STEP` times bigger and growth runs to `MAX_SCALE`, so a class is `ln TIER_STEP / ln MAX_SCALE` of growth, and the water is how far `g` is through the class `EatClass - BaseClass` up. It eases there at 3.2 a second;
- a class up pops the letter, sloshes the water and says "you grew to M"; growth falling within a class (a bite, or hunger) flashes the water coral;
- at the top class with `g` at 1 it reads MAX in gold.

The stand-in growth panel (`GrowthHud`: badge, "Size ×1.62", growth bar and status line) is gone.

### Upgrades [proposed]

Every number a shark grows by sits in its `Growth.Body`: `baseLength`, `baseMass`, `baseClass`, `maxScale`, `foodGain`, `hungerTime`. Every shark gets `EatConfig`'s defaults for now. Upgrades (the user's plan: "In the future, I want size and other stats on your shark to be upgradable") would raise them per player from their saved profile ([persistence](persistence.md)), such as a bigger base, a higher cap or slower hunger, without changing the rules.

### Studio tools

`=` and `-` grow and shrink your shark by a tenth of `g` (the Studio-only `DevEat` Blink event). The dev panel shows `g`.

### Constants [proposed]

In `src/shared/Eating/EatConfig.luau`. First guesses, to tune by playing.

| Constant | Value | What it sets |
|---|---|---|
| `MAX_SCALE` | 3 | The most a shark grows, times its base length |
| `TIER_STEP` | 1.4573 | Length per class up (the size ladder's step) |
| `FOOD_GAIN` | 14 | Mass gained per unit of prey mass, over the base mass |
| `SWALLOW_GAIN` | 0.35 | The most one swallow adds, a share of the shark's own mass |
| `HUNGER_TIME` | 120 s | From the most back to the base, eating nothing |
| `HUNGER_DELAY` | 3 s | After an eat before hunger starts |
| `HUNGER_HZ` | 4 | The server's hunger ticks a second |
| `GROWTH_STEPS` | 28 | Length steps from the base to the most (about 4% each) |
| `GROW_EASE` | 4 /s | How fast a new length comes on: about 90% there in 1 s |
| `GROW_SCALE_STEP` | 0.0025 | How far the drawn length moves before the mesh and the body are resized |
| `GROW_ARRIVED` | 0.0005 | Within this share of the length and hardly moving, it's there |
| `SPAWN_SAFE` | 3 s | No hits after a respawn |

## Invariants

- Only the server changes a shark's mass. Clients never claim growth; they claim eats ([eating-and-bites](eating-and-bites.md)).
- Mass stays between 1 and `MAX_SCALE³`; hunger never takes it below 1.
- Tripling the length is exactly two classes up.
- A hit kills only if it's bigger than the growth left; hunger never kills.

## Tests

- `python tools/ree_check.py` (no Studio, [offline-tools](offline-tools.md); 2026-11-06): growth from eating and fights, hunger after its delay and all the way back to the base length, a hit, a kill that goes back to the start at no growth, and the safe moment after it.
- `tests/Growth.spec.luau` (Lune, in `bash tools/check.sh`): a new size eases in with no jump or overshoot, the same at any frame rate, and arrives; the ladder starts at S and every shark's tier is on it; an S shark eats as M, then L; two classes at 3×; fraction and mass round-trip; eating adds mass in proportion to the base, capped; one swallow can't take a shark up a class; the same prey is worth less to a bigger shark; hunger takes the most to the base in `HUNGER_TIME` and no further; a hit bigger than the growth left kills, any hit at the base kills.
- `tests/SwimStep.spec.luau`: growing changes where the body reaches, never how it moves (the same swim, boost and turn at 3×). `tests/SwimBody.spec.luau`: a body rescaled in place is the body built at that size, and growing mid-swim doesn't jump its pose and lets a move play on. `tests/studio/SharkLooksCheck.luau`: growing keeps the look and its mesh, never jumps, and arrives.
- `python tools/eat_playtest.py Place1` (Studio): eating grows the shark; growth to 0.75 resizes it to 18.01 studs (the expected step) with its body 0.9 of that once it has eased in; two classes up; hunger shrinks it (0.750 to 0.714 in 6 s); a hunter's bite takes growth; a hit near the base kills and the shark starts over back at the start, at `g` 0 plus whatever it has eaten there since (at S it can eat what swims there at once). All passed 2026-11-02, again with the merged tiers on 2026-11-05, with the new sizes on a test copy on 2026-11-06, and with growth easing in, on Place1, twice, later on 2026-11-06.

## Open questions

- **Tuning.** `FOOD_GAIN`, `HUNGER_TIME` and the hunters' damage are first guesses. The table above says a lemon shark needs about 2.6 small fish a second to hold L; play it and tune.
- **Heavy prey on small sharks.** Since S took in T and XS, the smallest sharks reach M and L at short lengths, so prey that used to be out of their reach is heavy for them. `CHUNK` caps each torn bite and `SWALLOW_GAIN` each swallow, but one fight with a shark of its own size still takes a starter up a class in about 5 s, against about 20 small fish. Play it and see.
- **How much a grown shark speeds up.** `GROWTH_MOVE_SHARE` 0.5 is a first guess at "a bit": tune it by playing.
- **Death.** What dying costs beyond losing growth (a score, a timer, the shark you picked), and whether there's a death screen.
- **Evolving.** Whether a shark that holds two classes up can turn into one of that tier's species ([ui](ui.md#tier-up-proposed)'s tier-up flow assumed so before this design).
- **Saving.** Whether growth survives leaving the server; for now it starts at the base every time.

## History

- 2026-11-09 — Hunger's drain is told to clients in steps of 0.005 instead of every tick — the user: "Analyze my game for where its weakest and improve its performance, memory, recv, and other things so that low performance devices such as old phones can run it perfectly."
- 2026-11-07 — HUD v2's size ring shows growth in place of the stand-in growth panel — the user: "Put all this new ui stuff into the actual game now", then "Ensure it looks the exact same as the HUD i was shown. Also ensure it is properly sized on all devices".
- 2026-11-07 — Creatures fighting back hit through `GrowthService.hurt` too, and one the shark's size can't kill it: its hit takes the growth down to the base at most (`lethal`) — the user: "Make others fight back, like the enemy sharks".
- 2026-11-06 — Growth moves a shark part of the way to how a shark built that size moves, half of it on a log scale, eased with its body so it can't stutter. The speed check follows it again (`MovementGuard.setMaxSpeed`), and so do the hunters' speed. Going by `BaseLength` alone, which is what the entry below built, made a grown shark sluggish — the user: "Make the players movement scale up with their new size a bit. Not as much as a shark that was starting at that size, but a bit, so they dont feel as sluggish, but still weighty."
- 2026-11-06 — A new size eases in over about a second and the shark is scaled in place, keeping its swing and any move, instead of being rebuilt at once. Growth no longer changes speeds, turn rates, hops or the speed check, which go by `BaseLength`; the owner's client resizes the physics box a sliver at a time and the server leaves it alone; the camera and the bar ease with it. The rebuild reset the body and cut moves off, and the camera jumped up to 1.17 studs at every step — the user: "make growth less abrupt and snappy, and make it not affect movement, it kinda feels like a stutter".
- 2026-11-06 — One swallow adds at most 35% of the shark's own mass, now that prey as heavy as an ocean sunfish goes down a starter: uncapped it would take it from S to M in one gulp — the user: "make sure the tiers for what sharks can swallow vs bite and other stuff are properly sized for each shark. Usually if its smaller than the biggest shark in the tier it can be swallowed whole. I noticed a lot of enemies seem 1-2 tiers higher than they should be".
- 2026-11-05 — A torn bite feeds its share of the prey, capped by `CHUNK`, as heavy prey is no longer eaten in one go ([eating-and-bites](eating-and-bites.md)) — the user: "I want to upgrade my bite system in game".
- 2026-11-05 — T, XS and S are one tier, S, so classes run S, M, L and up. Every S shark still goes two classes up, one per 1.46× of its length, whatever length it starts at, which means a class no longer matches a length below M — the user: "Merge the T, XS, and S tiers into just S (small)", and, asked how a class should rise now, "S, then M, then L".
- 2026-11-02 — A grown shark's studs scale with its mesh, decided as an exception to fixed-size studs — the user: "Studs scale".
- 2026-11-02 — Created and built: growth is health. Mass from eating, up to 3× length and two classes up; proportional hunger back to the base in 120 s; hunters' bites take growth and a bite bigger than what's left kills; the drawn length moves in 28 steps; a stand-in HUD. `FOOD_GAIN` was 8 while building, raised to 14 when the numbers showed a Tiny shark couldn't reach two classes up on Tiny prey at any rate it could eat — the user: "for growing, I want that to be my version of the health mechanic so I'm not copying HSW. In my game, you have to keep eating to get bigger…"
