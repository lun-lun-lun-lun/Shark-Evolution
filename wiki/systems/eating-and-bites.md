---
title: Eating and bites
status: in progress
code: [src/shared/Eating/EatConfig.luau, src/shared/Eating/Growth.luau, src/shared/Eating/EatProtocol.luau, src/shared/Eating/Sections.luau, src/shared/Eating/Tug.luau, src/server/Eating/EatService.luau, src/server/Eating/WoundService.luau, src/client/Eating/Eating.luau, src/client/Eating/CarcassLooks.luau, src/client/Eating/EatEffects.luau, src/client/Fish/FishLooks.luau, src/shared/Movement/SwimStep.luau]
decisions: [D5, D7, D16]
related: [sections-and-skeletons, growth, hunters, fish-simulation, networking, shark-movement, persistence, food-chain, people, ui]
last_verified: 2026-11-21 (uncommitted, branch stud-model-sharks; Lune specs, ree, and the eat, bite, sound, music and movement playtests offline; in Studio, on Test1, last on 2026-11-09)
---

# Eating and bites

## Summary

Clients detect eats and show them immediately; the server decides whether they happened. An eat is a claim, "I sucked in or bit target X, seen at server time T, with my shark here", which the server checks against where X was at T, from where the claim says the shark was, so a claim that arrives late is judged as if it hadn't. How prey is eaten goes by its size next to this shark's own: what's no longer than the biggest shark on the rung it has reached is devoured whole (the smallest vacuumed in on its own), about its own size or a rung up is a fight, one bite at a time: the shark reaches it, thrashes for a moment while the two drag each other, tears off a large portion, the prey's thrown out of its mouth and the shark's yanked away, and it goes back for the next until the prey's dead. Anything bigger takes a longer thrash for less and less, until it's only a nick. Prey comes apart in chunks that reveal its skeleton, and bone with nothing holding it falls away ([sections-and-skeletons](sections-and-skeletons.md)). Sharks and a few other creatures fight back: free of the jaws they turn, charge and bite the shark that bit them; small fish and people scatter from a shark that comes near ([fish-simulation](fish-simulation.md#scatter-decided)).

Built for calm-school fish (tier A), hunters (tier C, [hunters](hunters.md)) and people; reacting fish aren't built yet.

## Spec

### The design [decided]

The user's design (2026-11-02), from two clips of the genre:

- "Some mobs take longer to eat."
- "There's also a certain suction/vacuuming for smaller mobs/mobs in schools."
- "If you're massively bigger than a really small mob it might not do the bite animation or you may not be able to see or eat it at all (may change in the future)."

Then (2026-11-03): "Remove the bite button, make it so that you automatically bit if the fish are in range (with the certain suction for schools or smaller entities, like HSW and HSE)." There's no Bite: sharks eat on their own.

In the clips: small fish go into the mouth on contact, one after another, as the shark swims through a school; a big catch is grabbed, shaken and bitten down while it bleeds, and can break free; prey too big for the shark's tier says which tier it needs. Those behaviours are genre conventions; nothing here copies Hungry Shark's art, text or numbers ([D14](../decisions.md#d14-name-and-originality)).

Then (2026-11-05), the user's three rules:

- "For enemies that are a lower size category than the shark, the shark can devour them whole."
- "For enemies that are the same size category as the shark, the shark will struggle a bit and bite off a large portion of them. It will also drag them as the shark moves, and the enemy can drag the shark as well. Depends on whos going faster and whos stronger."
- "For enemies that are a higher size category, the shark struggles more and bites off less and less."

The research behind what follows is [reports/Shark bites flesh and skeletons.md](../../reports/Shark%20bites%20flesh%20and%20skeletons.md). Real sharks back the first and third rules. Nothing real backs the second's mutual drag, so it's built as a short contest that ends in release.

Then (2026-11-06), on how those categories are sized: "make sure the tiers for what sharks can swallow vs bite and other stuff are properly sized for each shark. Usually if its smaller than the biggest shark in the tier it can be swallowed whole. I noticed a lot of enemies seem 1-2 tiers higher than they should be."

And (2026-11-06), on how a fight goes: "Remove the UI with the meter and all that stuff. I dont like how it appears. Remove the shaken off mechanic (for now, i'll add it in a different way later). Make it so that the bites arent continuous. You go to them, you trash more violently than you do now for a bit, and pull off some chunk which pulls you in some direction away, and they get thrown out of your mouth. Then you have to repeat until they die." So there's no meter and no being shaken off, for now: the user means to bring something like that back another way.

Then (2026-11-07), after playing it:

- "Turn down the base screenshake for biting. And make it vary in strength based on how much you're gonna bite off."
- "Make hitboxes for enemies that are the same size as you more accurate. The sphere hitbox thing is so that its easy for a shark thats a bit bigger than its target to still eat it easily without constantly missing, but if your shark is up against an enemy at the same tier or higher then the hitbox should probably be more accurate to the size."
- "Include an animation for the enemy struggling when bitten (not sure if its there already, but im not seeing it)"
- "Fix being able to swim in the air. I noticed that when I let go of an enemy I was biting while we were midair, they started swimming in the air"
- "Make certain enemy species swim away when you get near or when you attack one. Make others fight back, like the enemy sharks"
- "Let me turn a bit (albeit, with worse handling/turn speed) while biting"

And then: "let the enemies work with the exact same biting thing I do, and maked sure that when I bite, Im actually attached to and swing with the part that is moving", and "make how much we affect our positions with the swing animation and my bite animation depend on our relative size and strength" (Bitten back; The tug, joined at the bite).

### Size categories [proposed]

A tier's letter can't carry the rules alone: S holds three built sizes, and a shark grows through a third of the ladder as it eats. So the gap goes by lengths in studs, on the ladder's **rungs** (`RUNG_TOP`, `RUNG_BOTTOM`), which come from the sharks' lengths as the game measures them (`SharkSizes`, read off each rig, so without a sawshark's saw: [size-tiers](size-tiers.md#open-questions) gives the bounding boxes):

| Rung | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Tier | S | S | S | M | L | XL | XXL | SP | SPL | H | MG | G | C | U | ??? |
| Smallest shark, studs | 0 | 10.4 | 15.3 | 22.4 | 35.8 | 50.8 | 73.5 | 107 | 153 | 223 | 325 | 474 | 688 | 1004 | 1465 |
| Biggest shark, studs | 7.9 | 13.1 | 18.2 | 27.1 | 42.9 | 58.3 | 79.6 | 123 | 177 | 257 | 375 | 546 | 792 | 1156 | none |

There are no sharks past XXL yet, so from SP up the rungs follow the size ladder's lengths.

`Growth.sizeGap`, from this shark's own length and body volume as it is now:

- **Its rung** is the first whose biggest shark is at least as long as the prey (`Growth.preyRung`). **The shark's rung** is the last whose smallest shark it's as long as (`Growth.sharkRung`).
- **Up to the top of the shark's rung,** the gap is -1 or less and it goes down whole. That's the user's rule, on the shark's own size: a 7.8-stud lemon shark doesn't swallow a 15.7-stud orca for both being S, and an 18-stud S shark does.
- **Unless it's about as big as the shark:** at `WHOLE_RATIO` 0.9 of its real size or more, it's a fight, gap 0. `Growth.sizeRatio` is the geometric mean of the prey's length over the shark's and the cube root of its mass over the shark's body volume, so long thin things count for less than their length and heavy ones for more.
- **The next rung up** is a fight for a large portion too, gap 0, and each rung past that adds 1.
- **A person** goes by its class alone: all people are S, so a shark in class S fights one, and from M a shark swallows one whole. A person's length is under most sharks', and limbs come off only in a fight ([people](people.md#bitten-decided)).

So a starter (a lemon shark, S, 7.76 studs) swallows a reef fish, a tuna, a squid and an ocean sunfish; fights a sea turtle or a giant crab (it's about their weight), another lemon shark, a barracuda, a stingray or a lionfish at gap 0, and an orca at 1; takes a nick from a cachalot; and can't bite a carrier. Grown to M it swallows all of those but the orca, which is a fight for a large portion until it's three times its base length. The whole table is on [food-chain](food-chain.md#prey-values-proposed).

**Hazards and hunters** have a separate gate, `needs` (below), which isn't about size.

### How prey is eaten [proposed]

`Growth.eatMode`:

| Gap | Mode | What happens |
|---|---|---|
| Any: a vehicle [since 2026-11-13] | ram | Never sucked in, swallowed, bitten or nicked, by any shark, and no "Needs": it's broken by a crash fast and heavy enough ([destruction](destruction.md#vehicles-proposed)), and its loose chunks eaten. A hunting sub too ([hunters](hunters.md#biting-back-proposed)). `EatConfig.PREY`'s `vehicle`, the same species as `BreakConfig.WRECKS` (a spec holds them to that). The server refuses any bite on one |
| Below 0, r below `IGNORE_RATIO` 0.05 | ignore | Too small to notice: your client doesn't draw that species at all, and the server refuses claims on it |
| Below 0, r below `BITE_RATIO` 0.35 | snap | Sucked in on its own, with a quick bite move |
| Below 0, r from 0.35 | swallow | Bitten on its own and down in one, a copy flying into the mouth over 2 × `SUCK_TIME` |
| 0 to 3 | tussle | A fight (Fights, below) |
| 4 to 6 | nick | Too big to hold: a bite takes a sliver and the shark bounces off |
| From `BOUNCE_GAP` 7 | needs | Too big to bite at all: when it touches the mouth, "Needs" the class shows, at most once every `NEEDS_COOLDOWN` 1.5 s |

r is its length over the shark's. A **hazard** that a shark's eat class hasn't reached its `needs` (`EatConfig.PREY`: jellyfish and pufferfish M, electric eels M, volt jellies L, sea mines ???; `EatConfig.needsClass`) is "needs" too: it stings, shocks or blows up. So is a **hunter** after you, below its `needs` ([hunters](hunters.md#biting-back-proposed)). The same species calm in a school is any other prey by size.

Prey too fast to hold on to (`fast`) is a nick for a shark that can't swallow it, since a fight would tow the shark past the server's speed check. That was the fighter jet until 2026-11-13; no species is now, and the rule stays.

For a lemon shark (7.76 studs): shrimp swarms (1.01) and reef fish (1.48) are snaps; at 3× (23.3 studs) shrimp swarms go unnoticed and reef fish are still snaps.

**Every eat plays the bite move** (the user, 2026-11-06: "The shark isnt biting when it eats some things"), at most one every `BITE_MOVE_COOLDOWN` 0.3 s, and it mixes with whatever else the shark is doing ([animation](animation.md)). So do other sharks' eats on your screen: `FishAlive` says who ate, and that shark bites. There used to be a "gulp" below a tenth of the shark's length with no bite at all (the user's idea on 2026-11-02, that a shark massively bigger "might not do the bite animation"), now gone.

### The mouth [proposed]

The mouth is `MOUTH_AHEAD` 0.42 body lengths ahead of the physics root (which is mid-body), along its look vector; the drawn snout is 0.5 ahead.

**What can be devoured whole is a sphere** (snap and swallow; the user, 2026-11-06: "Things you can fully devour have a spherical hitbox that is pretty generous. The sphere must cover 1.2x the whole body."). Its radius is `DEVOUR_SPHERE` 1.2 × the radius of the sphere holding the whole drawn body: half the diagonal of the body's box (`standIn` × drawn length, [fish-simulation](fish-simulation.md#tier-a-calm-schools)), by that one fish's own size. It's centred on the creature's middle, which is the mesh's, and it counts as soon as any of it touches the mouth (`MOUTH_RADIUS` 0.12 lengths) or reaches into the cone (`Growth.reachesSphere`), so a fish whose middle is outside the cone can still go down. A lemon shark sucks in a sardine from up to about 5.3 studs from its mouth, against 3.6 before. The server checks the same sphere round the same fish, with its extra reach and wider cone.

**What it has to fight is its real body** (tussles and nicks, first bites and bites on what's already bitten; the user, 2026-11-07: "if your shark is up against an enemy at the same tier or higher then the hitbox should probably be more accurate to the size"). `Growth.bodyInReach` goes by its chunks still on ([sections-and-skeletons](sections-and-skeletons.md)), each taken as a ball round its middle, solid `BODY_REACH` 0.6 of the way to its farthest point, in the creature's frame at its length (`Sections.gapTo`): it's bitten when the mouth touches one (within `MOUTH_RADIUS` 0.12 lengths), or one is within `FIGHT_REACH` 0.2 lengths of the mouth and within the cone. So a shark has to reach the body, not a fat line through it: a lemon shark side on to another used to be bitten from a third of a length off its flank, and a long, thin one along its whole length. Prey bigger than the shark takes the mouth on it (`LATCH_REACH`, Bites). What has no build of chunks keeps the old test: the point on its spine nearest the mouth (`Growth.inReachOf`), with a reach of `PREY_RADIUS` 0.25 of its length. So does what's left of a bitten creature that's now small enough next to a shark to go down whole, unless it's that shark's own fight. The server checks the same body from where the claim says the mouth was, with `FIGHT_REACH` + `TOLERANCE` and its wider cone.

- **A quick no [built 2026-11-09].** `Growth.bodyInReach` (a fight's prey, by its real body) first asks whether the mouth is further from the creature's middle than a ball holding its whole body (`Sections.bound`, worked out once a creature) plus the reach. If so nothing of it is in reach, and its chunks aren't placed or measured. The gap to the nearest chunk is never less than that distance less the ball, so the answer is the same: `tests/Bites.spec.luau` holds it equal to the long way round over 7,200 random mouths, creatures and bitten-off masks. Both sides use it; on a client, with 33 schools of big creatures near, `bodyInReach` went from 84 µs a frame to 4 (PC, interpreted, under Roblox's script profiler, which adds about a quarter).

### Suction [proposed]

Every frame (PreRender), your client looks for snap prey your class can eat whose sphere reaches the suction cone: `SUCK_REACH` 0.4 lengths and `SUCK_CONE` 40°. Each one it finds is:

1. hidden from the school, and a copy borrowed from the fish pools flies into the mouth over `SUCK_TIME` 0.18 s, shrinking to 40%;
2. claimed (`SUCK`), at most as fast as the server's bucket allows (the client keeps its own copy, so it doesn't claim what would be refused);
3. the bite move plays (at most one every `BITE_MOVE_COOLDOWN`).

Only the schools SchoolView gathered this frame are looked at ([fish-simulation](fish-simulation.md#drawing-proposed)): it gathers round the mouth too, out to the reach plus `MOUTH_GATHER` 60 studs. Schools whose paths can't come near the mouth are skipped, and the rest read SchoolView's positions for this frame, evaluated at most once for drawing and eating together; claims carry the server time those positions are at. On the server, a claim is checked against the one fish claimed (`CalmSchool.fish`), not its whole school.

- **One pass a frame [built 2026-11-21].** Suction and the bite share one loop over the frame's gathered schools (`Eating.feed`). Until then each had its own, and each worked the same things out again for every school, every frame: its mode, whether its path's bounds could reach the mouth, and for the bite its body's chunks and their mask. A school is one or the other by its species' mode at the shark's size (to suck in, or to bite), so the two never meet: a school to suck from has its fish tried and claimed as the pass comes to it, and a school to bite adds to the bite's choice, made once the pass is over, as it was.
  - **What's kept:** what a species' mode fixes, for as long as the shark's size holds (its `Length`, `Volume` and `EatClass`): the mode and gap, what the jaws do with it, its prey entry, its body and its mask of every chunk, and the reach a school's bounds are tried against (`SUCK_REACH` or `BITE_REACH` × the shark's length, plus the widest hit sphere a fish of it can have). A record a species, filled again in place when the size changes, so growing makes no garbage. It's worked out from the first school of the species met, which counts on a school's body radius being its species' alone and on a hunter's kind being as long as the species of its name (`tests/Bites.spec.luau` holds both).
  - **A school with none of its fish alive is passed over** before its fish are worked out; the old loops worked them out and then found none to try.
  - **What's claimed, when and from where is the same.** The two modules were run side by side through the same 540,000 frames (five seeds; the real `CalmSchool`, `Growth`, `Sections`, `Tug` and configs, stand-ins for the rest, the harness's own clocks): 20,890 claims (12,129 sucked, 6,978 bitten, 292 on hunters, 1,491 on bitten creatures), every one with the same numbers in the same order, and with them every fish hidden, burst of blood, sound and bite move; the schools whose fish were worked out fell by 11 to 21%. In `ree`, where the game's whole session ran on each module, the eat, bite and a long feeding playtest made the same 314 claims in the same order ([Tests](#tests)). From now on `tests/Eating.spec.luau` holds the module to the rules written out plainly.
  - **What it saves** (Lune's Luau VM on the PC, a frame of the pass with nothing to eat, the fish handed over ready, the two modules taking turns): 77 to 44 µs with 73 schools gathered and none near the mouth, 301 to 232 with 12 of them round it, 498 to 401 with 30. Lune's vectors are slower than Roblox's, so these rank the two and aren't the game's microseconds. The frame probe's `Eating` row in `ree`'s perf scenes (level 0, 30 frames a second, its modelled milliseconds, one tree with the old module and then the new; the row is mostly the frame's gather of schools and their fish worked out, which this doesn't touch but for the schools with none alive): 0.144 to 0.138 ms with 40 schools of small fish, 0.069 to 0.061 with 73 schools and a full server's sharks, 0.065 to 0.057 swimming through them, 0.030 to 0.023 hunted; level 3 read the same. Not measured in Studio or on a phone.

**A vehicle is never bitten** (since 2026-11-13, the user: "if a shark was on a boat, they shouldnt bite it. Sharks wouldnt be biting vehicles, they'd need speed and heaviness to ram and destroy them. So if you rush into a boat you'll break it, but you wont be biting boats"): its mode is "ram", so neither suction nor a bite takes one, fast or slow, and touching one with the jaws plays no refusal. A crash breaks it ([destruction](destruction.md#vehicles-proposed)). From 2026-11-11 to then a vehicle was left to the crash only while the shark was moving fast enough to break it (`Eating.leaves`, still set, now moot for vehicles), and slower it was eaten or fought as any prey.

**Loose pieces of broken things** go down the same way, on their own, when one small enough reaches the mouth; that's `Breaking`'s, with its own claims and bucket, and not while the jaws are taken ([destruction](destruction.md#eating-pieces-proposed)).

### Bites [proposed]

Every frame, unless it's holding prey or bit less than `BITE_COOLDOWN` 0.4 s ago, your client bites on its own: the nearest thing within `BITE_REACH` 0.6 lengths and `BITE_CONE` 50° that's too big to suck in: by its sphere if it would go down whole, otherwise by its body (The mouth), so a long thing can be bitten anywhere along it, but only where it is. Prey above you takes the mouth on it, within `LATCH_REACH` 0.15 lengths, so swimming past a whale doesn't stick you to it. It plays the bite move, throws blood and claims it (`BITE`, `BITE_HUNTER` or `BITE_WOUNDED`). Fish it would swallow fly into the mouth; a fight's drawn in your jaws at once, whether it's a first bite or going back for another, so most bites don't wait a round trip to start (`CarcassLooks.predict`, `CarcassLooks.claim`; a refusal puts it back).

### Fights [proposed]

`WoundService` on the server. A creature bitten but not finished is a **record**, not an Instance, out of its school until it heals (Messages, below). Everyone works out where it is from that and the clock (`Tug`), or from the shark holding it, so nothing about it is sent per frame.

A fight is one bite at a time:

1. **Hold.** The shark reaches it and holds on: the bite point, the mouth in the prey's frame pulled onto its body (`Sections.onBody`). There's no meter or bar. It thrashes, its head whipping from side to side harder than the old `shake` ([animation](animation.md#fights-and-carcasses-proposed)), with the prey struggling in its jaws, its whole body curling one way and then the other and twisting about its length ([sections-and-skeletons](sections-and-skeletons.md#drawing-proposed)), blood spurting and the view shaking (`SharkCamera.kick`, `THRASH_SHAKE` 0.45 × the bite's weight, below). The two drag each other all the while (The tug, below), and the stick still turns the shark, slowly ([shark-movement](shark-movement.md#the-tug-proposed)).
2. **Tear.** After `TEAR_TIME` seconds, times (length / 7.9) ^ `TEAR_SIZE` 0.2, a portion comes off near the bite point (below) and feeds the shark. At least a whole chunk comes off, however small the portion (`Sections.take`'s `aChunk`). It flies to the shark's jaws and stays there a moment before it's swallowed, and the prey spasms and blood goes everywhere ([Eat effect](#eat-effect-decided)). The server keeps the time; the client only shows it. The client hears `TORE`.
3. **Thrown.** The prey's thrown out of the mouth, off to one side and forward, the way the head last swung: it flies `THROW_SPEED` 3 of its lengths a second, between `THROW_MIN` 18 and `THROW_MAX` 80 studs a second, slowing over `THROW_TIME` 0.4 s, on top of its flight (`Tug.throwSpeed`, `FLAG_THROWN`), and tumbles once over `THROW_SPIN_TIME` 0.9 s (by its size). The path's checked for walls. Something too heavy to hang from the mouth isn't thrown: it carries on, and only the shark's flung off.
4. **Yanked away.** The shark's shoved to the side the prey wasn't thrown and `RECOIL_BACK` 0.55 as far back, for `RECOIL_TIME` 0.45 s, at `RECOIL_SPEED` 1.6 times its swim speed, taking `RECOIL_SHARE` 0.85 of its motion at first and none at the end (`SharkController.shove`, through `SwimStep`'s tug input, [shark-movement](shark-movement.md#the-tug-proposed)). The nose goes some way with it. It plays `bite` and `dodge`, and the view takes a kick of `TEAR_KICK` 0.75 × the bite's weight (a nick's is `NICK_KICK` 0.45 × its own).
**The bite's weight** goes with how much it takes next to the shark (the user, 2026-11-07: "Turn down the base screenshake for biting. And make it vary in strength based on how much you're gonna bite off"): the piece this bite takes, `PORTION` for the gap, no more than what's left (`SCAVENGE` of that for a second shark's), times the prey's mass over the shark's own (`Growth.biteSize`), then √(that / `BITE_SHAKE_FULL` 0.5) between `BITE_SHAKE_MIN` 0.3 and 1 (`Growth.biteShake`). For a lemon shark at its base: a first bite on another lemon shark weighs 0.71, on a sea turtle 0.68, on a slender barracuda 0.41 and on a giant squid 0.52; on an orca, or a nick off a whale shark, the piece is as heavy as the shark or more, so 1; the last twentieth of a lemon shark 0.32, and a second shark's bite 0.5. The client works it out when it starts the hold, from what it sees; the server isn't asked. Before, every hold shook at 0.6 and every tear at 1.

5. **Again.** It can't bite that one again for `REBITE` 0.8 s, and it has to go back to it. The fight stays a fight until the prey's dead, whatever each bite feeds the shark (or it would go down whole after a bite or two), unless the shark's grown `FIGHT_GROWN` 1.46 times as long since it began.

- **Dead.** Down to `DEATH_SHARE` 0.35 of its body, or with its head gone, it dies: a person at `DEATH_SHARE_AVATAR` 0.55. It falls apart: bone with nothing holding it and any stretch of flesh but the biggest fall away and are gone ([sections-and-skeletons](sections-and-skeletons.md#bone-with-nothing-holding-it-proposed)), and that's no longer there to eat. What's left doesn't fight: a bite on it takes `TEAR_DEAD` 0.35 s and throws it `THROW_DEAD` 0.5 as far, it drags at `DEAD_DRAG` 0.6 of its strength, and it sinks at `SINK_SPEED` 0.12 lengths a second, rolling over, for `CARCASS_TIME` 25 s, for anyone to finish.
- **Eaten.** When the last chunk goes, the shark's told `FINISHED`, and what's left of its bones falls apart. If what's left goes down whole (`FLAG_SWALLOWED`), so do its bones. A person goes in a burst.
- **Letting go.** Nothing lets go before the bite's done but being hit, or the server moving the shark (a reset, a pull-back): it would bring what hangs from it along, or be hauled straight back to what it hangs from. Those tell the client `RELEASED`, with no popup. Boosting away no longer lets go: a bite's too short for it to matter.
- **Between bites,** prey dashes off at its flee speed, slowing over `FLEE_DASH` 2.5 s to `CRUISE` 0.3 of it in a slow arc, along a way the server has checked for walls, level if it lives on the surface, in the air or on the beach. Too big to care (a gap of at least `UNFAZED_GAP` 2 and heavy enough to tow the shark), it just carries on along its school's path. Left alone for `HEAL_TIME` 30 s with no shark within `RESPAWN_CLEAR` 60 studs, it's whole again and back in its school. What fights turns on the shark instead (Fight back, below).
- **Never out of the water** (the user, 2026-11-07: let go in the air, "they started swimming in the air"). What lives under the water and is let go above it, by a shark that leapt, falls back in under the air's gravity (`AIR_GRAVITY`, [shark-movement](shark-movement.md#airborne-decided)), carried along by its throw, and swims on from where it went in, heading down `DIVE` 0.35 for each stud along. Let go under the water, it comes up no nearer the top than `UNDER_TOP` 0.3 of its length, or than it was let go if that was nearer. A carcass let go in the air falls the same way, then sinks (`Tug.pathAt`, `Tug.sinkAt`).
- **Other sharks.** A second shark biting prey another holds takes `SCAVENGE` 0.5 of the usual portion at once, and doesn't hold on. Smaller than a shark (and not in a fight with it), what's left of a bitten creature goes down whole.
- **Limits.** One hold per shark. At most `MAX_WOUNDED` 40 on the server; past that a bite that would start one is refused.
- **Claims on a bitten creature** are judged on the path it was on at the claim's time: `WoundService` keeps the paths it told everyone of, each from when it was sent, as far back as `CLAIM_MAX_AGE` (`Wound.past`), so one the server has since changed (a charge re-aimed, a throw) doesn't make a late claim miss. Where a shark held it then isn't kept, so a claim from then goes by where it is now, as before.

### Fight back [proposed]

Built 2026-11-07, at the user's word: "Make certain enemy species swim away when you get near or when you attack one. Make others fight back, like the enemy sharks". Which do which is `FishConfig.TEMPERS` ([fish-simulation](fish-simulation.md#scatter-decided) has the ones that flee). **Fighters:** every NPC shark, the orca, barracuda, giant squid, giant crab, electric eel and shark brute. The rest carry on as before. **Nothing with an engine fights** (since 2026-11-13, the user: "Vehicles dont BITE you (Why was that even allowed?)"): a fight ends in a bite, so the attack sub, a fighter until then, carries on until it has weapons of its own, and a hunting sub rams instead ([hunters](hunters.md#behaviour-proposed)). A Lune spec holds every vehicle to it.

A fighter a shark bites turns on that shark for `FIGHT_TIME` 15 s from its last bite (`WoundService`, a step `FIGHT_HZ` 10 times a second for each one angry):

0. **Never through the world** (since 2026-11-11). A fighter about to aim at its shark looks along a ray to where it would charge; with the world between them it breaks off and swims off instead (2), to come round again. And once a second, anything bitten that's swimming free (alive, out of its school, not held) looks `WALL_AHEAD` 1.5 s along its path, plus half its length; with the world in its way it turns off along the way reflected from what it would hit, a new path told to everyone once.
1. **In the jaws** it struggles, as everything does, and does nothing else.
2. **Free,** it swims off for `FIGHT_BACK` 1.2 s (never starting a charge above the water): on the path it was thrown or let go on, or, after its own bite, turning away from the shark as it can (3), at its flee speed.
3. **It charges,** turning toward a point `FIGHT_LEAD` 0.3 s ahead of the shark and speeding up toward `FIGHT_PACE` 1.1 times what a shark its length swims (`Tug.chargeSpeed`: at least its flee speed, at most `FIGHT_PACE_MAX` 90 studs a second: a lemon shark 32.7, a barracuda 37.3, an orca 46.5, a great white 70.3, each about 0.6 of a player's boost at its length). **It handles worse than a player's shark its length,** so it can be dodged (the user, 2026-11-07: "Give the enemies fair actual turning and movement", "Make it somewhat worse handling than players so it feels fair"): it turns at `ENEMY_TURN` 0.7 of that shark's turn rate, and speeds up and slows at `ENEMY_ACCEL` 0.7 of its `ACCEL` (`Tug.handling`). A lemon shark turns 3.8 radians a second where a player's turns 5.4, a great white 2.4 where a player's turns 3.4, so at its charge a lemon shark turns on a circle about 17 studs across (a great white's is 59), and each closes on its speed at 2.1 a second, a player's at 3. Its record is a steered path (`FLAG_STEERED`, Messages below), drawn swimming hard; the server re-aims it, one `Wounded` record to everyone, when the shark's `FIGHT_AIM_DEG` 8° off its aim, no more often than every `FIGHT_AIM_EVERY` 0.5 s. It stays under the water as any path does.
4. **It bites** when its nose (half its length ahead of its middle) is within `FIGHT_BITE_REACH` 0.45 of the shark's length plus half its own of the shark's middle: it takes hold, as a shark does (Bitten back, below). When the piece comes away, `GrowthService.hurt` takes `FIGHT_DAMAGE` of the growth fraction by the gap the shark bit it at (0.05, 0.08, 0.12, 0.15, then 0.2), and it swims off again (2), to come round once more. A charge that misses for `FIGHT_CHARGE` 2.5 s swims on past (2), slowing to its flee speed.
5. **It gives up** when `FIGHT_TIME` runs out, the shark's more than `FIGHT_GIVE_UP` 200 studs off or gone, or it dies; it then turns away, slowing to a cruise (`CRUISE` of its flee speed), and heals in time as anything bitten does.

- **Can it kill?** From `FIGHT_LETHAL_GAP` 1 up, a bite can, as a hunter's can (a shark at its base dies to any hit). An equal (gap 0) takes growth down to the base at most (`GrowthService.hurt`'s `lethal`), so a starter that picks a fight with another starter-sized shark isn't sent back to the start for it. Being hit makes the shark let go of whatever it holds, as a hunter's hit does.
- **The shark's told** `HURT` (or `KILLED`) with what bit it: `NAME_SPECIES` 256 + its species' number, or its hunter kind's number for a hunter. Since 2026-11-13 nothing says so in words: the hurt glow shows it (the popup said "Hit by a lemon shark" until then).
- **What it costs the network:** a fighter after a shark holding still sent 1.5 records a second in `ree` (22 in 15 s, steering, at 88 B each); one after a shark swimming about sends more, at most one each `FIGHT_AIM_EVERY`, or when it bites, lets go or swims off.
- Something big enough to be unfazed (`UNFAZED_GAP`) still fights back if it's a fighter: a small shark that nicks a big shark is chased off its school's path and bitten for 0.2 of its growth, which can kill it.

### Bitten back [proposed]

Built 2026-11-07, the user: "let the enemies work with the exact same biting thing I do". What bites a shark, a creature fighting back or a hunter ([hunters](hunters.md#behaviour-proposed)), bites it as a shark bites what it holds, where it used to take its growth the moment it touched:

1. **It takes hold** of the nearest point of the shark's body to its mouth (`WoundService.gripOn`: `Sections.onBody` on the shark's own build at its length now), facing the way it came at it, for the `TEAR_TIME` of the gap as it sees the shark (`WoundService.gripTime`, at least gap 0's: about 0.8 s at a starter's size). Not a shark that's just been put back at the start (`GrowthService.safe`). The shark lets go of whatever it held (`RELEASED`). Everyone's told by `EnemyGrip` (networking), and its path stops where it took hold.
2. **On the shark,** it's drawn and checked with its mouth on that point of the shark's body as the shark moves (`Tug.gripFrame`, from the shark's root), its head whipping `GRIP_WOBBLE_DEG` 24° either way `GRIP_WOBBLE_HZ` 2.6 times a second. **The two throw each other about** by size and strength, as when a shark holds something (The tug, joined at the bite): its share (`WoundService.gripShare`, `Tug.throwShare` with it as the prey) is how hard it drags the shark, along its heading and thrashing (`Tug.pullDirection` × its charge speed, through `SharkController.pull`), and the rest is how far its own body flails about the bite. A lemon shark on a lemon shark drags it half; a barracuda on a grown shark hardly moves it. The shark's view shakes (`THRASH_SHAKE` × (0.5 + half its share)), and blood spurts from where the teeth are in.
3. **The shark can't bite it back** meanwhile, as what a shark holds can't bite it: its client doesn't bite, and the server refuses a claim on it made more than `GRIP_GRACE` 0.5 s after it took hold. One made before, or within the grace (a client the news hadn't reached), counts however late it arrives, and the creature lets go into the shark's jaws.
4. **A piece comes away:** when its time's up, the shark's told `GRIP_TORE` and is thrown off, across the way the creature's head last whipped and back from it, at `GRIP_THROW` 1.4 times its swim speed for `RECOIL_TIME`, its view kicked (`TEAR_KICK`) and a burst of blood where it was bitten. Then the hit: a fighter's `FIGHT_DAMAGE` (an equal can't kill a shark at its base), a hunter's kind's `damage`, through `GrowthService.hurt`, which says `HURT` or `KILLED` as before. The creature lets go and swims off; the hunter backs off.
- **It lets go early** if the shark's moved by the server (a reset, a pull-back), leaves, or bites it first; if it dies or is eaten, cleared or gone. A hunter with hold of a shark finishes its bite before it gives up on a shark gone back to its base.
- **What the shark loses is growth,** its health, not chunks: the player's shark isn't drawn from a parts mesh.

### How much a bite takes [proposed]

By the gap, from the research: `0.25 / r²` of the prey, for a prey r times the shark's size, r being one ladder step per gap. At equal size that's a quarter of it and four bites to finish.

| Gap | `PORTION`, share of the body | `TEAR_TIME`, s | `CHUNK`, the most food in a bite, a share of the shark's body |
|---|---|---|---|
| 0 | 0.25 | 0.8 | 0.03 |
| 1 | 0.118 | 0.95 | 0.03 |
| 2 | 0.056 | 1.1 | 0.015 |
| 3 | 0.026 | 1.25 | 0.015 |
| 4 | 0.012 | (a nick) | 0.002 |
| 5 | 0.0058 | (a nick) | 0.002 |
| 6 | 0.0027 | (a nick) | 0.002 |

The rest of what a bite does is on [sections-and-skeletons](sections-and-skeletons.md#bite-proposed). `CHUNK` keeps the food in four bites at equal size to about 12% of the shark's body, a real stomach; a real chunk from something far bigger is about 1.5%. Growth multiplies food by `FOOD_GAIN` 14 ([growth](growth.md#mass-and-the-growth-fraction-proposed)), so a bite at equal size adds at most 42% of the shark's mass, about what one swallow may (`SWALLOW_GAIN` 0.35). A nick is worth so little that nibbling a giant only about holds a shark's size against hunger.

As built on the test tank (2026-11-06), a base-size lemon shark on a lemon shark, put back beside it after each throw: each hold about 0.8 s, 19–23% off each bite, dead on the third bite with about 22–28% left, then the rest down in one, its growth going from 0 to 0.32 by then. On an orca, two rungs up, a bite took 14%.

### The tug [proposed]

`Tug`. The user: "It will also drag them as the shark moves, and the enemy can drag the shark as well. Depends on whos going faster and whos stronger."

Each has a pull: **mass^(2/3) × speed**. Real bite force goes with mass^(2/3), and no one has measured a real pull, so a step up the ladder is 2.56 times the pull (at the game's speeds). The prey's pull is scaled by what's left of its body, so it weakens with each piece it loses. Its share is its pull over both. The two move at their velocities weighted by those shares:

    v = (1 - share) × the shark's velocity + share × the prey's

- **The shark's speed** is what it's going now, at least a quarter of its swim speed, so boosting pulls harder and a shark that's stopped is dragged.
- **The prey's velocity** is `Tug.pullDirection` × `Tug.fleeSpeed`. Its way at the bite wanders by up to `FLEE_WANDER` 0.9 radians and thrashes `THRASH_DEG` 26° either way `THRASH_HZ` 2.2 times a second, the same everywhere from the record's seed. Its speed is `FLEE_SPEED` 2.2 times its cruising speed, between `FLEE_MIN` 10 and `FLEE_MAX` 60 studs a second.
- **The movement** takes it through `SwimStep`'s input (`pull`, `pullShare`, [shark-movement](shark-movement.md#the-tug-proposed)). Eating sets them on `SharkController`.

**Who hangs from whom.** With a share under `TOW_AT` 0.55 at the moment of the bite (at the shark's swim speed), the prey hangs from the shark's jaws: its frame comes from the jaws as they're drawn, whipping about as they do (`SharkLooks.jaws`; from the physics' mouth if that shark isn't swimming on this client), lying across them the smaller it is, going its own way the bigger it is. From 0.55, the shark hangs from the prey: the prey goes its own way, on its path, and the shark's mouth is held to the bite (`TOW_PULL` 0.94 of the prey's velocity, plus `TOW_CATCH` 9 a second of the gap).

A lemon shark outpulls a barracuda (0.24), a calm mini-sub tows it (0.62), and a cachalot doesn't notice (0.99).

**Joined at the bite** (2026-11-07, the user: "make sure that when I bite, Im actually attached to and swing with the part that is moving. I noticed that the animation shows them thrashing their tail for example but im not actually attached based on the animation so I dont move with their tail", then "make how much we affect our positions with the swing animation and my bite animation depend on our relative size and strength and all the stuff that'd make sense. Like a mola mola wouldnt be throwing me around really but a cretoxyrhina would be throwing me around mostly"):

- **The bite stays on what it bit.** The spot bitten (`record.bite`) moves with the ring it's on as the struggling body bends (the ring of its nearest chunk, posed against that ring at rest; `CarcassLooks`' `swing`). Held, the creature's drawn body pivots so that spot stays in the drawn jaws, the body swinging about it. Towed, the shark's mouth is pulled to the spot as it swings, as fast as a shark may move; what it can't follow, the drawn body makes up, pivoting toward the jaws by up to `TOW_SLACK` 0.5 of its length (the tow itself still pulls by where its path has it). Measured in Studio on Place1 (2026-11-07): the mouth stayed a median 1.4 studs from a lionfish's spine and 3.9 from an orca's (it's thicker), holding them by the tail.
- **How much each throws the other about** goes by size and strength: the prey's share, `Tug.throwShare`, is its mass^(2/3) × its power, by what's left of it, against the shark's mass^(2/3) × what a shark its length swims. Its power (`Tug.power`): a shark's as a shark its length swims, anything else `FLEE_SPEED` times its own cruise with no floor, so slow, soft things are weak for their size. The spot swinging moves the shark by the prey's share (added to the tug's pull as a share of its own), and the shark's head thrashing moves the prey by the rest: what the shark holds goes with its jaws, so its head whips that much less (`SharkLooks.thrash`'s amount). Something with hold of a shark (Bitten back) is the same with the two the other way round. For a lemon shark at its base: a sunfish 10%, a sea turtle 18%, a barracuda 24%, another lemon shark 50%, an orca 83%, a great white 98%, a cretoxyrhina 100%; grown three times as long, 1%, 1%, 2%, 6%, 24%, 76% and 93%. A dead one moves nothing. Measured in Studio (2026-11-07): holding a lionfish by the tail the shark shook 0.15 studs off its own path, holding an orca by the tail 1.25.

### Flow [decided]

1. **Client:** the mouth reaches a target. Play the chomp and hide the target straight away.
2. **Client → server:** send the claim `{kind, target, renderServerTime, where your shark is, which way it's facing}` (Messages, below). `renderServerTime` is the server time at which the target was drawn: the client's estimated server time for tier A, or the interpolation time for tiers B and C (`HunterLooks.seenAt`).
3. **Server, cheap checks first, in this order** (as built):
   1. The claim's shape: whole numbers in range and a finite time, or nothing happens.
   2. The claim could be true: no older than `CLAIM_MAX_AGE` 10 s, a look that isn't nothing, and a position no further from where the server has the shark than that many seconds at its top speed (the movement check's, `SharkService.maxSpeed`, about 1,000 studs at the start). Otherwise `REJECTED`, with nothing taken from the bucket. A NaN or infinite position fails this too.
   3. The target exists and is alive (fish), or exists (hunter).
   4. The shark can bite it at all: not "needs", else `TOO_BIG`.
   5. Its size allows this kind of claim: not ignore-size, no suction claims on anything but snaps, no second hold.
   6. The eats-per-second leaky bucket has room (`EAT_BURST` 20, refilling at `EATS_PER_SECOND` 15). This bucket also caps how fast anyone can grow. There's no separate bite cooldown. It goes by the claims' own times, not when they arrive, as the client's copy does, so what a stall held up and delivered at once isn't refused for that. Its clock never goes back and a claimed time is never past now, so however a client lies about times it can't refill faster than time passes.

   The first valid claim on a target wins.
4. **The time:** the claim's own, or now if it says later (next section).
5. **Find the target's position** at that time: the closed-form function for tier A, or the hunter's position history, interpolated between samples, for tier C.
6. **Accept** if it's within reach and in the cone, measured from where the claim says the shark was and which way it faced, not from where the server has it by now [proposed]: by its sphere what goes down whole, with the claim's reach (`SUCK_REACH` for suction, `BITE_REACH` for bites), and by its body what's a fight, with `FIGHT_REACH` (The mouth), each plus `TOLERANCE` 0.3 lengths, and the cone is `SERVER_CONE` 75°. A fight's bite point comes from that mouth too. A fish whose school is scattering at the claim's time is also tried where it would have been without the scatter, which is what a client saw that hadn't heard of it yet ([fish-simulation](fish-simulation.md#scatter-decided)); a bitten creature, on the path it was on then (Fights).
7. **Accepted:** apply the eat on the server (growth, [growth](growth.md)) or start the fight (`GRABBED`, `NICKED`), remove the target from its school, and tell every client its school's new alive mask (`FishAlive`). **Rejected:** send `REJECTED` (or `TOO_BIG`) to the eater, whose client shows the target again.

### How old a claim can be [decided]

| Target | When the biter saw it | What the server checks |
|---|---|---|
| Tier-A fish | At estimated server time | Where it was at the claim's time, up to `CLAIM_MAX_AGE` 10 s back |
| Tier-C hunters | An interpolation delay back ([hunters](hunters.md#drawing-proposed)), or at the newest snapshot if a stall has stopped them coming | The same, from `HISTORY` 151 positions, about 10 s |
| Other players (PvP), not built | — | A ceiling of about 150–250 ms that favours the victim, plus a check that the victim is still near the attacker at the current server time [target] |

**Why the claim says where the shark was.** A claim used to say only what was bitten and when, and the server judged it from its latest copy of the shark. That held up at the 300 ms target but lost everything eaten in a stall: by the time a late claim lands, the server has the shark where it's swum to since, and the fish looks out of reach ([Measurements](testing-and-performance.md#measurements)). The client had already shown the eat, so the fish came back and the growth never came. Rewinding the shark on the server did no better, since the server never saw where the shark was during a stall. Only the client knows, so it says.

**What it gained [measured 2026-11-06, PC, not a phone].** In Studio, with a real client, nothing was rejected with steady lag up to 0.5 s each way or with stalls of 1, 3 and 5 s, where a 1 s stall had lost 13 of 13. In simulation, none of 15,795 fish and hunter claims was rejected on any connection (up to 40% before), and at most 1% of the bites in whole fights (up to 17% before). [Measurements](testing-and-performance.md#measurements) has the rest.

**What it costs.**

- 15 B a claim (28 after its id, was 13), so at most about 435 B/s while feeding flat out.
- A modified client can claim anything within `CLAIM_MAX_AGE` × its top speed of its shark, about 1,000 studs at the start, at the eat bucket's rate, and nothing checks the look at all. The movement check lets a 608-stud jump stand anyway ([shark-movement](shark-movement.md#server-checks-decided)), so this is the same order of hole. It's the user's call, until release (D4, D7).
- A claim made before the server moved the shark (a respawn, a pull-back) still counts if it lands within that distance of the new place.

The PvP ceiling stays short because a late claim there wrongs a person. Generous mouth radii and a short, telegraphed lunge do more for PvP fairness than a longer rewind.

### Fish coming back [proposed]

An eaten fish (not one that got away: that heals, Fights) comes back `RESPAWN_TIME` 40 s later plus up to `RESPAWN_JITTER` 15 s, once no shark is within `RESPAWN_CLEAR` 60 studs of where it would appear (checked once a second; a blocked one waits 5 s more). Its alive bit is set and `FishAlive` tells everyone ([fish-simulation](fish-simulation.md#eaten-fish-proposed)).

### Messages [proposed]

Blink events (`net.blink`, [networking](networking.md#channel-1-blink-events-reliable)), with the guard in front of the server's decoder; the numbers are in `EatProtocol`:

| Event | Way | Arguments |
|---|---|---|
| `EatClaim` | client → server | u8 kind (1 `SUCK`, 2 `BITE`, 3 `BITE_HUNTER`, 5 `BITE_WOUNDED`; 4 is free), u16 a, u16 b, f64 time, 3 f32 where the shark was, 3 i8 which way it faced (its `LookVector` × `LOOK_STEPS` 127, under half a degree a step). a, b: the school's id and the fish's index; the hunter's id and 0; or the bitten creature's id and 0. 28 B |
| `EatResult` | server → the eater | u8 code, u16 a, u16 b, f32 value (below) |
| `FishAlive` | server → everyone | u16 school id, u32 alive mask, f64 the eater's UserId (0 when a fish comes back or gets away) |
| `Wounded` | server → everyone, and each joiner | A bitten creature's record, whenever it changes: u16 id, u16 species' number (`FishConfig.ORDER`), u32 chunks still on, u8 flags, f64 the holder's UserId or 0, f64 the time its path starts, 3 f32 position, 3 f32 heading, u32 seed, u16 school or 0, u8 index, 3 f32 bite point, 3 f32 aim, f32 speed, f32 top speed (the last five for a steered path). 88 B |

| Flag | Meaning |
|---|---|
| 1 `FLAG_HELD` | It hangs from its holder's jaws |
| 2 `FLAG_DEAD` | Dead: it sinks, or is dragged |
| 4 `FLAG_SCHOOL` | It carries on along its school's path |
| 8 `FLAG_GONE` | Forget it: healed and back in its school, or eaten (no chunks left: its bones fall apart) |
| 16 `FLAG_THROWN` | It's just been thrown out of a mouth: its path starts with a fling, and it tumbles |
| 32 `FLAG_SWALLOWED` | With `FLAG_GONE`: what was left of it went down whole, so no bones are left either |
| 64 `FLAG_STEERED` | It's steered (Fight back): from its position and heading at the path's start it turns toward `aim`, in the plane of the two, at its turn rate, and its speed closes on `top` from `speed` at its acceleration (`Tug.handling`), then it swims straight on once it faces `aim`. A way straight back turns through the level side. Where it is comes from a closed form (`Tug.pathAt`), the same on the server and every client, with no step-by-step sum, so nothing's sent while it turns. Was `FLAG_CHARGING`, a straight charge, until 2026-11-07 |

| Code | Result | a, b, value |
|---|---|---|
| 1 | `EATEN` | school, fish, the growth fraction gained |
| 2 | `GRABBED` | school, fish (0, hunter), the bitten creature's id it became |
| 3 | `TORE` | bitten creature, chunks off, the growth fraction gained: you're free of it, and flung off |
| 4 | `RELEASED` | bitten creature, 0: your hold ended with no bite: you were hit or moved, or another shark ate it |
| 5 | `REJECTED` | school, fish (hunter, 0; bitten creature, 0) |
| 6 | `TOO_BIG` | school, fish (hunter, 0; bitten creature, 0), the class it needs |
| 8 | `HUNTER_KILLED` | hunter, 0, the growth fraction gained |
| 9 | `HURT` | 0, what hit it: the hunter kind's number, or `NAME_SPECIES` 256 + the species' number for a creature fighting back, 0 |
| 10 | `KILLED` | 0, what killed it, the same way, 0 |
| 11 | `FINISHED` | bitten creature, 0, the growth fraction gained |
| 12 | `NICKED` | bitten creature, chunks off, the growth fraction gained |
| 13 | `LATCHED` | bitten creature, 0, the gap: you've got hold of one already bitten |
| 14 | `GRIP_TORE` | what had hold of you (`GRIP_CREATURE` 1 or `GRIP_HUNTER` 2), its id, the bite's damage: a piece of you came away and you're thrown off (Bitten back) |

`EnemyGrip` (server → everyone: u8 what, u16 id, f64 the shark's owner, 3 f32 where it bit on the shark and 3 f32 which way it faces, both in the shark's frame, f32 its share, u32 seed, f32 seconds, 0 for let go) says what has hold of a shark ([networking](networking.md#channel-1-blink-events-reliable)). Clients keep them in `HunterLooks`, where hunters are drawn, for `CarcassLooks` and `Eating` to read.

Blink's types make a, b and the look whole numbers in range; the server still refuses a claim whose time or position isn't finite.

### Eat effect [decided]

Set by the user on 2026-10-30.

- **Blocky blood:** every eat, of fish or people, throws out a quick burst of red cubes that fade within about a second, each with a stud on its faces (the user, 2026-11-06: "put the stud texture on the blood parts, and make sure theyre not all the same orientation and size", "one stud on each face preferably"). There's no splatter, no pools and no lasting stain.
- **Blood setting:** a setting switches the bits to bubbles ([ui](ui.md)).
- **Why this is allowed:** Roblox counts blood as unrealistic when it's "pixelated or having a different color or shape". Its Minimal label allows "light unrealistic blood" and Mild allows "heavy unrealistic blood", and both are open to Roblox Kids (ages 5–8) and Roblox Select (ages 9–15) [engine] ([content maturity](https://create.roblox.com/docs/production/promotion/content-maturity)). Realistic blood raises the label, so the game never shows it.
- **Expected label:** Mild, for repeated mild violence and heavy unrealistic blood [proposed].

**As built [proposed]** (`EatEffects`), from a pool of up to `BITS` 120 cubes, in reds with no green in them, since the water turns any green in a red brown ([testing-and-performance](testing-and-performance.md)). The counts below are with every cube thrown, as at quality levels 2 and 3 (What it costs, below):

- **Each cube** is a Plastic part with `Studs` on all six surfaces, which is Roblox's own stud, with nothing uploaded. Roblox draws surfaces on Plastic and not on SmoothPlastic, and not at all on a part with a block mesh, and they never scale: one stud to a stud of size. So a side from `STUD_SIDE` 0.85 to 1.25 studs shows just one on each face: under that it's cut off, and over it the next one starts to show (checked by eye in Studio, 2026-11-06). Sizes are picked at random in that range. Prey big enough also throws `BIG_SHARE` 0.3 of whole cubes of 2 studs up to `BIG_PER_SIZE` 0.25 of its `size` and `BIG_MAX` 4 studs, tiled exactly, so with 4 to 16 studs a face. Each starts at a random angle and spins about its own axis at `SPIN` 1.5–7 radians a second.
- **Every eat** (other sharks' too, from `FishAlive`): `BITS_PER_EAT` 6 cubes flying out at up to 1.6 prey lengths a second (as if the prey were at least `MOTION_MIN` 4 studs, or cubes this big would sit on top of each other), slowing and fading out over 0.8 s.
- **A chunk coming off** (the user, 2026-11-06: "it needs to feel a bit more intense with the blocky blood and animation"), anyone's bite: `GORE_BITS` 28 cubes, sized for half the prey's length, most of them outward from the wound and along the way it's thrown, at up to `GORE_SPEED` 3 of those sizes a second, fading over at most `GORE_LIFE` 1.15 s, and a smaller burst at the mouth. In what that creature spills (`EatConfig.SPILL`, [sections-and-skeletons](sections-and-skeletons.md#flesh-proposed)).
- **Teeth in it:** `SPURT_BITS` 2 cubes every `SPURT_EVERY` 0.12 s from the bite point. Not from a person: a person's bite stays the plain burst, since people are the risk under the label ([sections-and-skeletons](sections-and-skeletons.md#content-proposed)).
- **A wounded creature** trickles 1 cube every `BLEED_EVERY` 0.45 s, or `BLEED_FRESH` 0.12 s for `BLEED_FRESH_TIME` 1.5 s after a chunk comes off, within `BLOOD_NEAR` 160 studs.

**What it costs [built 2026-11-21]:**

- **By quality level.** Each burst throws `Quality.now.gore` of its cubes, rounded, and at least one where there was one: 0.5 at level 0, 0.75 at level 1, all of them at 2 and 3. So an eat is 3, 5, 6 and 6 cubes, a chunk coming off 14, 21, 28 and 28, a spurt 1, 2, 2 and 2, and a trickle always 1. The pool is the same share of `BITS`: 60, 90, 120 and 120 cubes, thrown in turn, which is also the most that fly at once. More are made when the level rises (then, not in the middle of an eat), and spare ones are destroyed when it falls, each once it has landed.
- **What nobody could see isn't thrown.** A burst is skipped when none of it could be in view: its middle further from the camera than `SEEN_NEAR` by level (80, 120, 200, 300 studs) plus its own reach (`BURST_REACH` 2.5 of the size its cubes move by, and a cube), and outside the cone that holds the camera's whole view by more than that reach. Nearer than that it's always thrown, since the camera can swing round to it before it fades. At levels 0 and 1 a burst that far off is also skipped when its biggest cube would be under `SPECK` 0.006 and 0.004 of its distance across (a 1.25-stud cube past 208 and 312 studs). Other sharks' eats arrive from all over the sea (`FishAlive` goes to everyone), and until now each threw its cubes wherever it was.
- **A frame with cubes flying** looks only at those (a list of the ones flying, not the whole pool), keeps each one's place itself where it used to read every cube's CFrame back from the engine, works the frame's slowing out once (`BIT_DRAG` 3 a second) where it was once a cube, and moves them in one `BulkMoveTo` as before.
- **The fade is in steps.** A cube still fades out as the square of its age, but in steps, its Transparency written only as it comes to the next, where there was a write every frame and a cube see-through from its first one. `FADE_STEPS` by quality level: 6, 6, 16 and 16. At the two top levels each step is a sixteenth, finer than the ramp's own last frames were at 30 frames a second (a twelfth), so it reads as the ramp did: 16 writes in a cube's life where there were 24 at 30 frames a second and 48 at 60. At the two lowest a cube is solid for the first two fifths of its life and then fades in five steps a sixth apart. (As first written it was 6 at every level; the top two were given their ramp back the same day, since this pass changes looks only at the low levels.)
- **Measured** (`ree`, the frame probe's `EatEffects` row in its modelled milliseconds at 30 frames a second, with a fight's worth thrown by the game's own module: a chunk's burst twice a second, an eat's five times and a spurt eight times): 0.166 ms a frame before with 88 cubes flying; 0.136 at level 3 with the same 88 (with 6 steps there, before the top two levels got 16), and 0.069 at level 0 with 44. `ree`'s clock is a model, so this ranks the two builds; what the calls into the engine no longer made are worth on a phone isn't measured, nor what half as many see-through cubes save its graphics chip.

The Blood setting isn't built yet.

**Words [decided 2026-11-13]:** none rise from the bite (the user: "No more unnecessary subtitles or 'quip' text ever. I notice it when im eating fish"). Being hit is a coral glow round the screen's edges for 0.7 s, the HUD mockup's ([ui](ui.md#hud-v2-in-the-game-built)); a bite on prey too big ("needs M" until then) is its refusal sound. Being killed says "eaten by a barracuda. back to the start" on the HUD's alert line. A bite has no bar or meter on screen. Until 2026-11-13 popups from a pool of 6 rose from the mouth: "+3.0%" (the growth gained) in aqua, "needs M" in pale white, "hit by a mini sub" in coral.

### Studio tools

- Playtests reach the game through `ServerStorage.DevEatQuery` (Studio only), a folder that answers attributes: set its `Ask` to a JSON object with an `id`, and its `Answer` becomes a JSON object with the same `id`. `{ action = "nearest", at = { x, y, z }, maxClass, species? }` gives the nearest live fish (`x`, `y`, `z`, `school`, `index`, `species`, or no fields if there's none), and `{ action = "state", userId }` a shark's `growth`, `length`, `class`, `hunters` and `held`, whether it's holding prey, and `{ action = "wounded" }` a `list` of every bitten creature.
- The client counts results in Debug attributes on the player: `DebugEaten`, `DebugGrabbed`, `DebugTore`, `DebugNicked`, `DebugReleased`, `DebugRejected`, `DebugHunterKills`, `DebugHurt`, `DebugKilled`, and `DebugTorn` (a piece of you came away, `GRIP_TORE`). Holding something it also sets `DebugSwingMax` (the fastest the bitten spot has swung, studs a second; set it to 0 to start again), `DebugBiteRing` (the ring the bite's on) and `DebugThrow` (the prey's share of size and strength, or `TOW_PULL` when towed).
- `workspace`'s `DevAvatarRig` ("R6" or "R15") makes everyone wear the default avatar in that rig ([people](people.md#bitten-decided)).

### Logging [decided]

For every bite, record the rewind used, the player's RTT, the target tier, the result and any rejection reason, and tune the clamps from real mobile traffic. Aggregate before sending analytics; never send one event per fish ([persistence](persistence.md)). Not built yet.

### Constants [proposed]

In `src/shared/Eating/EatConfig.luau`. First guesses, to tune by playing.

| Constant | Value | What it sets |
|---|---|---|
| `RUNG_TOP`, `RUNG_BOTTOM` | above | The ladder's rungs in studs |
| `BELOW_S` | 7.7 studs | A prey's class is 0 under this: smaller than any shark |
| `WHOLE_RATIO` | 0.9 | From this share of the shark's real size, on its own rung, it's a fight |
| `NO_GRIP_GAP`, `BOUNCE_GAP` | 4, 7 | The gaps a nick and no bite at all start at |
| `IGNORE_RATIO`, `BITE_RATIO` | 0.05, 0.35 | How prey goes down whole, by length over the shark's |
| `PORTION`, `TEAR_TIME`, `CHUNK` | by the gap, above | What a bite takes, how long it thrashes, what it feeds |
| `TEAR_SIZE`, `TEAR_DEAD` | 0.2, 0.35 s | Longer for big sharks; a bite on a dead body |
| `DEATH_SHARE`, `DEATH_SHARE_AVATAR` | 0.35, 0.55 | What's left when it dies |
| `REBITE`, `SCAVENGE` | 0.8 s, 0.5 | Biting again; a second shark's portion |
| `FIGHT_GROWN` | 1.4573 | Times as long a shark must grow in a fight before what's left goes down whole |
| `THROW_SPEED`, `THROW_MIN`, `THROW_MAX` | 3 lengths/s, 18, 80 studs/s | How fast it's thrown out of the mouth |
| `THROW_TIME`, `THROW_DEAD`, `THROW_SPIN_TIME` | 0.4 s, 0.5, 0.9 s | How long the throw lasts; a dead one's; its tumble |
| `RECOIL_SPEED`, `RECOIL_TIME`, `RECOIL_SHARE`, `RECOIL_BACK`, `NICK_RECOIL` | 1.6, 0.45 s, 0.85, 0.55, 0.6 | The yank: times its swim speed, how long, how much of its motion at first, how far back for how far aside, a nick's |
| `THRASH_SHAKE`, `TEAR_KICK`, `NICK_KICK` | 0.45, 0.75, 0.45 | How hard the view shakes all through a bite's hold, as the piece comes off, and for a nick, each times the bite's weight |
| `BITE_SHAKE_FULL`, `BITE_SHAKE_MIN` | 0.5, 0.3 | A bite's weight: √(the piece over this share of the shark's mass), no less than this, at most 1 |
| `FLEE_SPEED`, `FLEE_MIN`, `FLEE_MAX` | 2.2, 10, 60 studs/s | How fast prey fights and flees |
| `FLEE_WANDER`, `THRASH_DEG`, `THRASH_HZ` | 0.9 radians, 26°, 2.2 Hz | Which way it pulls |
| `TOW_AT`, `TOW_CATCH`, `TOW_PULL`, `DEAD_DRAG` | 0.55, 9 /s, 0.94, 0.6 | Being towed; dead weight |
| `FLEE_DASH`, `CRUISE`, `UNFAZED_GAP`, `HEAL_TIME` | 2.5 s, 0.3, 2, 30 s | After it gets away |
| `UNDER_TOP`, `DIVE` | 0.3 of its length, 0.35 | No nearer the water's top than this; let go in the air, how steeply it swims down once it's back in |
| `WALL_AHEAD` | 1.5 s | How far along its path a bitten creature swimming free looks for the world, once a second |
| `FIGHT_TIME`, `FIGHT_BACK`, `FIGHT_CHARGE` | 15 s, 1.2 s, 2.5 s | Fight back: how long it stays angry after its last bite, swims off before each charge, and charges at most |
| `FIGHT_PACE`, `FIGHT_PACE_MAX` | 1.1, 90 studs/s | A charge's top speed, times what a shark its length swims, and its most |
| `ENEMY_TURN`, `ENEMY_ACCEL` | 0.7, 0.7 | Its handling, of a player's shark its length's: its turn rate (`TURN_RATE` scaled by length, [shark-movement](shark-movement.md#constants-proposed)), and how fast its speed closes on its goal (`ACCEL`). Hunters turn no faster than this of the shark they're after ([hunters](hunters.md#behaviour-proposed)) |
| `FIGHT_LEAD`, `FIGHT_AIM_DEG`, `FIGHT_AIM_EVERY`, `FIGHT_HZ` | 0.3 s, 8°, 0.5 s, 10 | Aiming ahead of the shark, re-aiming once it's this far off its aim but no more often than this, steps a second |
| `FIGHT_BITE_REACH`, `FIGHT_GIVE_UP` | 0.45, 200 studs | Its bite's reach, of the shark's length plus half its own; how far off it gives up |
| `FIGHT_DAMAGE`, `FIGHT_LETHAL_GAP` | 0.05, 0.08, 0.12, 0.15, 0.2; 1 | Its bite, of the growth fraction, by the gap; from which gap it can kill |
| `GRIP_WOBBLE_DEG`, `GRIP_WOBBLE_HZ` | 24°, 2.6 Hz | Something with hold of a shark whipping its head, times the rest of its share |
| `GRIP_THROW`, `GRIP_GRACE` | 1.4, 0.5 s | A shark thrown off when a piece comes away, times its swim speed; how long after being taken hold of a bite on what has it still counts |
| `TOW_SLACK` | 0.5 of its length | Towing, how far the drawn body pivots to keep the bitten spot in the jaws |
| `SWING_EASE` | 20 /s | Smoothing how fast the bitten spot swings |
| `SINK_SPEED`, `CARCASS_TIME`, `BONES_TIME` | 0.12 lengths/s, 25 s, 5.5 s | Carcasses and bones |
| `MAX_WOUNDED` | 40 | Bitten creatures on the server at once |
| `MOUTH_AHEAD`, `MOUTH_RADIUS` | 0.42, 0.12 lengths | The mouth |
| `DEVOUR_SPHERE` | 1.2 | The hit sphere of what's devoured whole, times the sphere holding its whole body |
| `PREY_RADIUS` | 0.25 | The reach of a spine, of its length: what has no build of chunks, and what's left of a bitten creature small enough to go down whole |
| `BODY_REACH`, `FIGHT_REACH` | 0.6, 0.2 lengths | What it has to fight: each chunk solid this share of the way to its farthest point, and bitten from this far off the mouth |
| `SUCK_REACH`, `SUCK_CONE` | 0.4 lengths, 40° | Suction |
| `SUCK_TIME` | 0.18 s | A sucked-in fish's flight |
| `BITE_MOVE_COOLDOWN` | 0.3 s | Between a shark's bite moves as it eats |
| `BITE_REACH`, `BITE_CONE` | 0.6 lengths, 50° | Biting |
| `LATCH_REACH` | 0.15 lengths | Biting prey above you takes the mouth on it |
| `BITE_COOLDOWN` | 0.4 s | Between bites |
| `NEEDS_COOLDOWN` | 1.5 s | Between refusal sounds for prey too big ("Needs M" popups until 2026-11-13) |
| `CLAIM_MAX_AGE` | 10 s | The oldest a claim can be, and how far off it can say its shark was, at top speed: the longest stall that loses no bites |
| `TOLERANCE` | 0.3 lengths | The server's extra reach |
| `LOOK_STEPS` | 127 | A claim's look, in whole steps of 1/127 |
| `SERVER_CONE` | 75° | The server's cone |
| `EATS_PER_SECOND`, `EAT_BURST` | 15, 20 | The eat bucket |
| `RESPAWN_TIME`, `RESPAWN_JITTER`, `RESPAWN_CLEAR` | 40 s, 15 s, 60 studs | Eaten fish coming back |

## Invariants

- The server never applies an eat it hasn't validated.
- A target is eaten at most once: the first valid claim wins.
- No rewind exceeds the tier's ceiling or the player's own clamp.
- No eat effect uses realistic blood, and with blood switched off no red bits appear at all (once the setting exists).
- A shark can't eat prey too small for it to notice, and can't swallow whole what's longer than the biggest shark on its rung, or what's about its own real size.
- The server, not a client, decides when a bite comes away and what it takes.
- A hold ends, in about `TEAR_TIME` seconds, with a chunk off and the prey thrown clear, or sooner if the shark's hit or moved.
- A fight's bite takes at least a chunk; a nick needn't.
- The tug and the yank never take a shark past its own top speed (`SwimStep` caps what it moves at), so the server's speed check needs no changes. The fastest of the roster's 1,342 tows asks for 51% of the check's limit (`tests/Bites.spec.luau`).

## Tests

- **The one pass, the eat effects and the sounds' bookkeeping (2026-11-21), offline** (`ree` at `RUR_EPOCH=1794510000`, PC):
  - **The same claims.** A scratch harness ran the module from before the pass and the new one through the same frames in Lune, each with the game's real shared modules and stand-ins for the rest that write down every call they're given: 540,000 frames over five seeds, 20,890 claims (12,129 `SUCK`, 6,978 `BITE`, 292 `BITE_HUNTER`, 1,491 `BITE_WOUNDED`) and 177 refusal sounds, every claim with every number, every fish hidden and shown, burst of blood, sound and bite move the same and in the same order. In `ree`, on the snapshot of the tree before the pass and on the same tree with only the new `Eating.luau`, `eat_playtest.py` made the same 6 claims, `bite_playtest.py` the same 16 and a long feed (every species in the sea visited at four sizes, then hunters) the same 292: the same thing claimed, in the same order, facing the same way. `ree`'s server time moves within a frame with the work the frame did, so a claim's time differed by up to 40 millionths of a second, two bites of the 292 landed a frame apart, and after a fight (whose tug reads that time) the shark's place differed by up to 0.08 studs; the same tree run again with a little idle work added to each frame moved its claims the same way, by less.
  - **The playtests,** on the tree as it is: `eat_playtest.py` 18 of 18 (2 eaten by suction and none rejected, a barracuda grabbed and torn, a hunter's bite, a kill, the guard's `NetDropped` nil, then 1, then a burst of five more told as 2 at once and 6 once the second was up: [networking](networking.md#channel-1-blink-events-reliable)), `bite_playtest.py` 35 of 35, `sfx_playtest.py` 11 of 11, `music_playtest.py` 13 of 13, `playtest.py` 20 of 20.
  - **The eat effects** (a scratch playtest calling the game's own `EatEffects` in the session): an eat, a chunk and a spurt threw 3, 14 and 1 cubes at level 0, 5, 21 and 2 at level 1, and 6, 28 and 2 at levels 2 and 3, a trickle 1 at each; at level 3 a burst 500 studs behind the camera threw none, one 60 studs behind it 6 and one 500 studs ahead 6; at level 0 specks 500 studs ahead threw none and 4-stud cubes there 3, a burst near but out of view 3 and one far and out of view none; a cube's Transparency took the values 0 to 5 sixths, written 30 times for 6 cubes over 74 frames (it was every cube every frame), and every cube landed; 200 cubes thrown at once put 120 in the world at level 3, 60 at level 0 and 90 at level 1, so the pool is made and unmade with the level.
  - **The soak** (`soak_playtest.py --laps 3 --only eat,bite,reset`): 7,165, 7,154 and 7,154 instances held after each lap and 659 connections after every one, nothing growing lap after lap but the heap by the playtest's own snippets (7,597 to 7,625 KB). With every quality level stepped through in each lap as well (`--only eat,bite,quality,reset`): 7,180, 7,174 and 7,177 instances, the pool's 120 cubes at the resting level and one connection each for the shark's hunger and growth among them, and the same of the heap (7,599 to 7,654 KB).
  - `tests/Eating.spec.luau` (new, Lune, 2.6 s): the game's own `Eating.luau`, loaded with the real shared modules and stand-ins for the rest, played through 5,000 frames of 70 schools of every species round a shark that's put by a fish, swims on and changes size, each frame's claims held to the rules written out plainly in the spec (suction school by school, then one bite of the nearest in reach, with only the bucket and the cooldown kept between frames); and a school with none of its fish alive is never asked for them. It fails as it should on copies of the module made wrong on purpose: ways kept past a change of size, suction's fish taken in the other order, the bite given to another candidate, the path's bounds left out, a wrong suction reach. The module from before the pass makes the same claims and fails only the second check (1,805 askings of schools with nothing alive).
  - `tests/Bites.spec.luau`: every school of a species has its species' body radius whatever its record; a hunter's kind is as long as the species of its name; a school whose mask is empty has no fish alive.
  - Not run in Studio or on a phone: how the stepped fade and the smaller bursts look is for eyes there.
- **Vehicles aren't bitten (2026-11-13):** `tests/Bites.spec.luau`: every vehicle is "ram" for a starter, a grown one, a great white and a megalodon at their classes and grown three times, nothing else is, and the vehicles are exactly the species that wreck; prey too fast to hold takes a nick (a made-up one, as no species is now). `tests/ree/ServerEat.luau`: a bite on a hunting sub is refused. `tools/bite_playtest.py` tows a starter by a nurse shark in place of a mini-sub. Lune 264 of 264, `ree_check.py` 248 of 248, `offline.py all` 258 of 258 at `RUR_EPOCH=1794510000`. In Test1 after the install: `bite_playtest.py` 35 of 35, `eat_playtest.py` 16 of 17 (the test tank had "No room for barracuda here" after the test's earlier spawns, as on 2026-11-12; replayed, the spawner said just that), `spawner_playtest.py` 19 of 19.
- `python tools/ree_check.py` (no Studio, [offline-tools](offline-tools.md); 2026-11-07, 129 of 129 on both server modes; charging, a horn shark turned at most 3.48 radians a second over 71 frames, its handling, where a player's horn shark turns 4.97, and sent 22 `Wounded` records in 15 s (1.5 a second); the grips: a fighter takes hold of the shark first, on its body, for a bite's time, the server has it on the shark, the shark can't bite it back past the grace, then a piece comes away, the shark's thrown off, and it held on as long as it said; a hunter takes hold, holds on as long as it said and throws the shark off): claims go through `EatService` itself: eaten whole with growth matching the answer, two sharks on one fish with one accepted, a claim 3 s old judged from where it says the shark was, one from further off than its top speed covers, NaN, infinite and empty positions and looks, 45 claims a stall delivered at once all eaten, an old time not refilling the bucket, a claim from the future, out of reach, infinite and NaN times, unknown targets, too big, a claim 30 s old, the bucket refusing a burst and recovering, fish coming back only with no shark near, and a whole fight from grab to eaten. Since 2026-11-07: sardines scatter from a shark whose mouth comes near, from a moment on, away from it and sideways, not again straight away, and eating one scatters the rest; a horn shark a starter bites comes back and bites it, named by its species, taking growth; at its base the next bite can't kill it; it gives up in time; 19 `Wounded` records in 15 s (1.3 a second) before it steered.
- `python tools/ree_check.py --network` (no Studio, about 2 minutes; [offline-tools](offline-tools.md)): how many of an honest player's claims the server rejects on each simulated connection, through `EatService` itself. It measures and has no pass mark. Results are in [Measurements](testing-and-performance.md#measurements).
- `tests/Growth.spec.luau` (Lune, in `bash tools/check.sh`): reach (touching, in the cone, too far, outside the cone, behind); the sphere (its size, in reach as soon as any of it is, a middle beside the cone counting where a point's test says no, not behind); what's drawn bigger is never torn; every fish species and hunter kind has a prey entry.
- `tests/Bites.spec.luau` (Lune): the three rules on real sizes, a shark's own rung against its letter, growing moving fights down to swallows, hazards, people, a fast jet, shares and the tug, what a bite takes, a fight's bite always taking a chunk, paths, a throw and sinking, and what holds a creature together alive and dead. Since 2026-11-07: let go in the air it falls back in and never swims above the water, let go under it heading up it stays under, a carcass let go in the air falls then sinks; a fight's prey is bitten by its real body, not a fat spine; a bite's shake goes with the piece it takes; a charge is faster than it flees and stays in the water; going after a shark, a creature turns and speeds up no better than a player's shark its length, its heading turning at its rate until it faces its aim, its speed closing on its top, and the closed form matching a step-by-step sum to 0.02 studs; every temper names a real species, and the damage table rises. Then: something with hold of a shark has its mouth on the spot, goes where the shark goes and whips its head about the bite; joined at a bite, two lemon sharks throw each other about evenly, a sunfish hardly moves a shark, a cretoxyrhina throws one about, less as the shark grows and as the prey's bitten down, and a dead one not at all.
- `tests/SwimStep.spec.luau` (Lune): a shove moves the shark its way, turns its nose some way, stays under its top speed and doesn't start a half loop.
- **Fight back in Studio** (2026-11-07, Place1, a scratch script with the playtests' driver): a lemon shark a starter bit was thrown off, turned and charged (`FLAG_CHARGING`, since `FLAG_STEERED`), bit it ("Hit by a lemon shark"), and didn't kill it at its base; no script errors. With grips (later that day): it came back and took hold of the shark's flank, a piece came away in a burst of blood and the shark was thrown off and told it was hit; a barracuda hunter took hold, tore and threw it off too; holding a lionfish and an orca by the tail, the mouth stayed on their bodies and the orca threw the shark about eight times as far (Joined at the bite).
- **The bite playtest with grips** (2026-11-07): 33 of 35 once, the last of a dead lemon shark not eaten in the six tries the check gives it, then 35 of 35 on the next run. `tools/eat_playtest.py` 17 of 17 once its kill check kept the shark's growth topped up (a hunter's bite now takes a hold's time, and hunger had taken the 0.02 left first); `tools/spawner_playtest.py` 14 of 14. With fighters and hunters steering (later that day, Place1): the bite playtest 35 of 35 (a run before it counted 34, all passed), the eat playtest 17 of 17, the spawner's 14 of 14.
- `python tools/bite_playtest.py Place1` (Studio; on Place1 2026-11-06, 35 of 35, and again 2026-11-07 with the real-body hitbox and fight back, 35 of 35; 2026-11-08, 35 of 35, after its meter check moved to the `HurtFlash` screen, since toasts now go to the HUD): there's no meter; a smaller thing goes down whole; the same size is held for about 0.85 s, lets go by itself with a large portion off, is thrown clear (34 studs from the shark half a second on) and needs biting again; bite after bite it dies, feeding the shark; the last of it is eaten and its bones go; bone with nothing holding it falls; the prey drags the shark with the stick let go, and a chunk coming off yanks it away; two rungs up gives a smaller bite; a calm mini-sub tows it, and a server move lets go instead of being hauled back; a whale shark takes a nick; a carrier can't be bitten; a nearby bull shark and orca swim on their bones with their rigid parts hidden; R15 and R6 lose limbs; the speed check never fired.
- `python tools/eat_playtest.py Place1` (Studio, 2026-11-02; on Place1 with the claim's position 2026-11-06, 17 of 17, and 2026-11-07, 17 of 17), all passed:
  - suction ate 6 small fish with none rejected, and growth rose;
  - a starter grabs a barracuda above it and tears a bite off on its own (since 2026-11-05);
  - a hunter bit and took growth; a hit near the base killed;
  - at full growth no shrimp swarm was drawn;
  - it bites as it eats, even prey tiny next to it (2026-11-06: the jaw opened 55° on a reef fish at 15.4 studs, 2° swimming);
  - no script errors.
- `tests/ree/ServerEat.luau` covers two claims on one fish and the bucket; `tests/ree/EatNetwork.luau` covers claims across round trips and stalls; `tests/NetGuard.spec.luau` holds `NetGuard`'s burst and the hunters' history to `CLAIM_MAX_AGE`.

## Open questions

- **How far to trust a claim before release.** `CLAIM_MAX_AGE` is what holds a modified client back, and it's generous on purpose (D7). Ways to take some back, each to be measured against honest players on real phones first: lower it, which loses honest bites only in stalls longer than it; allow a claim only as old as a silence the server really saw, which needs care because a shark holding still looks the same as a stall; or check each claim's place against the claim before it and the top speed, which a stall can't hide.
- **An unanswered claim leaves its fish invisible.** `FishLooks.hide` has no timer and `FishAlive` clears it only when a fish dies, so a claim that gets no answer hides a live fish from that player until something else eats it. Since 2026-11-06 nothing known does that in play: `NetGuard`'s `EatClaim` burst holds everything a client can save up in about 12 s of stall at full feeding, and a claim with no shark behind it now gets `REJECTED`. A timer on hidden fish would close it for good if it ever shows up.
- Bite range, cones, every ratio and the fight's numbers are first guesses; tune by playing, then on phones over a bad network. The tug's feel is the least certain thing here, with no real pull to tune it against.
- A lunge: biting doesn't push the shark forward.
- **Being shaken off, or letting go.** Gone for now, the user: "i'll add it in a different way later".
- **How long a bite thrashes and how far it flings,** by feel, then on a phone on a bad network: the thrash runs `TEAR_TIME` plus a round trip, since the client starts it at once and hears the end late.
- **A surprise bite.** The report suggests a boosted strike from below or behind can double the first bite's share, and that losing the tail should cut the prey's speed more than its share of the body does. Not built.
- **Prey that fights back by its own means:** stingray barbs, a marlin's bill, squid ink. Not built: what fights back now does it one way, charging and biting (Fight back).
- **Fight back, to play:** whether an equal should be able to kill a shark at its base (`FIGHT_LETHAL_GAP` 0 would let it; now it can't, so a starter loses nothing picking a fight with another starter); whether a fighter's school should join in; whether biting a big shark should be this dangerous (it chases and bites for 0.2 of the growth fraction). A charge's path isn't checked against the seabed or rocks (only the way it swims off is), so a fighter can swim through one on its way to the shark. **Its handling** (`ENEMY_TURN`, `ENEMY_ACCEL` 0.7, `FIGHT_PACE` 1.1) is a first guess at "somewhat worse": whether it's too easy to dodge, or a starter still can't get away from an orca, is for playing.
- **Grips, to play:** whether a shark should be able to fight free of what has hold of it, or bite it back (now it can't, past `GRIP_GRACE`); whether a grip should take a visible piece of the player's shark, which would mean drawing it from its parts mesh while it's bitten, instead of growth alone; and whether a hunter's bite should go by the gap's portion as a fighter's could, instead of its kind's `damage`. Something with hold of a shark is placed by the shark's physics root, not its drawn body, so on a shark bending hard it sits a little off the bent body.
- **Grips on bad networks:** a client that hasn't heard it's been taken hold of keeps biting what has it, and past `GRIP_GRACE` those bites are refused: in `ree_check.py --network` (2026-11-07) whole fights lost 1.8% of their bites at the 3G preset, 2.7% at 300 ms with 3% loss and 3.8% at 600 ms with outages, against 0–0.8% elsewhere. With fighters steering (later that day) 1.0% at the 3G preset and in 3 s stalls, 0.6% in 1 s stalls and none elsewhere; how often a fighter gets hold of the shark differs run to run, so these move about by a percent.
- **Scatters on bad networks:** a claim during a scatter is also judged where the fish would have been without it, for a client that hadn't heard of it. A modified client can use that to take a fleeing fish where it would have been, a hole of the same kind as `CLAIM_MAX_AGE`'s (D7).
- **Tooth dulling** (the report: each bite in a chain pays a tenth less, down to half), against camping a giant. Not built.
- **A held creature on a bad network:** it hangs from the shark's replicated root, so it lags with the shark. Measure it under the Bad Connection preset.
- Whether biting on its own should wait for the mouth to touch (as in HSW) rather than take prey anywhere in the bite cone.
- **Ignored prey.** Hiding prey too small to notice is the user's "may change in the future"; check it doesn't leave big sharks' seas looking empty.
- Whether the blood setting defaults to on and is saved in the player's profile ([persistence](persistence.md)).
- The PvP outcome: damage or an instant eat. Not designed.
- Scraps: a chunk that comes off drifting for a few seconds for smaller sharks to suck in, as the report suggests.
- PvP: both clients own their sharks, so a shark can't hold another yet.

## History

- 2026-11-21 — Suction and the bite make one pass over the frame's schools (`Eating.feed`), with what a species' mode fixes kept while the shark's size holds, and a school with none of its fish alive passed over before its fish are worked out; the claims are the same, in the same order (540,000 frames of the two modules side by side, 20,890 claims) — the user: "Lower memory usage ingame using any means, especially on mobile. Also improve performanc in general".
- 2026-11-21 — The eat effects cost less: a burst throws `Quality.now.gore` of its cubes (half at level 0, three quarters at level 1) from a pool of the same share of 120, a burst nobody could see isn't thrown, a frame looks only at the cubes flying and keeps their places itself, and a cube fades in steps, written as it reaches each (`FADE_STEPS` 6 at the two lowest levels, 16 at the top two, which read as the ramp did) — the user: "Lower memory usage ingame using any means, especially on mobile. Also improve performanc in general".
- 2026-11-14 — What a client keeps by a bitten creature's id is forgotten when it's no use: a wait that's over, and a fight with a creature that's gone, which had stayed until its id came round again 65,535 creatures later and would then have been taken for a fight with the new one. The server forgets a player who leaves as a wound's `fighter` — the user: "Try to lower the game's memory usage, especially on mobile, and remove any memory leaks during extended real play or possible scenarios".
- 2026-11-13 — Vehicles are never bitten: `Growth.eatMode` gives every vehicle (`EatConfig.PREY`'s `vehicle`, the species of `BreakConfig.WRECKS`) the mode "ram", which every bite path on both sides turns away; a crash breaks one, and hunting subs are rammed too ([hunters](hunters.md#biting-back-proposed)). The fighter jet isn't the `fast` prey any more, and `bite_playtest.py`'s tow is a nurse shark's, not a mini-sub's — the user: "Sharks wouldnt be biting vehicles, they'd need speed and heaviness to ram and destroy them".
- 2026-11-13 — No words rise from a bite: the growth gained, "needs M" and "hit by a …" popups went, a refusal keeping its sound and a hit its glow — the user: "No more unnecessary subtitles or 'quip' text ever. I notice it when im eating fish". And nothing with an engine fights back: the attack sub isn't a fighter any more, since a fight ends in a bite — the user: "Vehicles dont BITE you (Why was that even allowed?)".
- 2026-11-11 — Bitten creatures don't swim through the world: a fighter with the world between it and its shark breaks off its charge, and anything bitten that's swimming free looks `WALL_AHEAD` 1.5 s along its path once a second and turns from what's in its way — the user: "make sure entities dont ignore/noclip the map when moving." Bites reach vehicles as they did: giving them a solid vehicle's whole reach was tried and taken out the same day (a megalodon bit a carrier from 120 studs off).
- 2026-11-11 — A shark moving fast enough to break a vehicle by swimming into it leaves that species to the crash: neither suction nor a bite takes it (`Eating.leaves`). Slower, it's eaten as ever ([destruction](destruction.md#vehicles-proposed)) — the user, asked whether to build ramming for vehicles next: "Yes, vehicles".
- 2026-11-11 — Loose pieces of broken things are eaten on their own as small prey is, by `Breaking`, with their own claims and bucket; not while the jaws are taken (`Eating.busy`). A crash in a fight breaks what it breaks but doesn't slow or shove the shark, whose motion is the tug's ([destruction](destruction.md#eating-pieces-proposed)) — the user: "add prefabricated destruction Physics to the game".
- 2026-11-09 — `Growth.bodyInReach` says no from one distance when a creature's whole body is out of reach — the user: "Analyze my game for where its weakest and improve its performance, memory, recv, and other things so that low performance devices such as old phones can run it perfectly."
- 2026-11-07 — The eat popups and the hurt flash took the HUD mockup's look (Gotham Black in the HUD's colours, a coral glow round every edge for 0.7 s), and the old toast label went: toasts are the HUD's alert line ([ui](ui.md#hud-v2-in-the-game-built)) — the user: "also make all the other ui in the game work with and match the current ui".
- 2026-11-07 — Fighters and hunters steer, handling worse than a player's shark: a fighter turns toward the shark at `ENEMY_TURN` 0.7 of a player's shark its length's turn rate and closes on its speed at `ENEMY_ACCEL` 0.7 of its `ACCEL`, up to `FIGHT_PACE` 1.1 (was 1.15) of its swim speed, re-aimed at most every `FIGHT_AIM_EVERY` 0.5 s (`Tug.handling`, `FLAG_STEERED` with its aim, speed and top speed on `Wounded`, 68 → 88 B); it turns away to swim off too. A hunter turns no faster than 0.7 of the hunted shark's rate either (its kind's rate was already lower, but for a shark grown past about 27 studs that a barracuda hunts) and changes speed at 2.1 a second (was 2). Before, a charge set off at full speed straight at the shark and was snapped onto each new line — the user: "Give the enemies fair actual turning and movement", "Make it somewhat worse handling than players so it feels fair".
- 2026-11-07 — What bites a shark, a creature fighting back or a hunter, takes hold of it as a shark does: on its body for a bite's time, the two dragging and throwing each other about by size and strength, then a piece comes away (growth) and the shark's thrown off (`EnemyGrip`, `GRIP_TORE`, `GRIP_*`). Before, the hit landed the moment it touched — the user: "let the enemies work with the exact same biting thing I do".
- 2026-11-07 — A bite stays on the spot it bit as the body bends, held or towed, and the two throw each other about by size and strength (`Tug.throwShare`, `Tug.power`): the bitten spot's swing moves the shark by the prey's share, and the shark's head thrashes, moving the prey, by the rest. Before, the prey hung from the jaws by the unbent spot, its tail swinging away from them, and the shark didn't move with it — the user: "make sure that when I bite, Im actually attached to and swing with the part that is moving", then "make how much we affect our positions with the swing animation and my bite animation depend on our relative size and strength ... Like a mola mola wouldnt be throwing me around really but a cretoxyrhina would be throwing me around mostly".
- 2026-11-07 — Fighters fight back: every NPC shark, the orca, barracuda, giant squid, giant crab, electric eel, shark brute and attack sub, free of the jaws, swim off, charge the shark that bit them and bite (`FIGHT_*`, `FLAG_CHARGING`, `Tug.chargeSpeed`), for 15 s after their last bite; an equal can't kill a shark at its base. `HURT` and `KILLED` name a species too (`NAME_SPECIES`) — the user: "Make certain enemy species swim away when you get near or when you attack one. Make others fight back, like the enemy sharks".
- 2026-11-07 — A claim on a bitten creature is judged on the path it was on at the claim's time (`Wound.past`), and one on a scattering fish also where it would have been without the scatter. Without them, `ree_check.py --network` rejected 5–32% of the bites in whole fights against fighters and 1–3% of claims on scattering fish in stalls and losses; with them, 1 claim of 6,707 and 0–0.8% of fight bites, as before any of this ([Measurements](testing-and-performance.md#measurements)).
- 2026-11-07 — What it has to fight is hit by its real body, the chunks still on (`Growth.bodyInReach`, `BODY_REACH`, `FIGHT_REACH`), not a spine a quarter of its length thick; what goes down whole keeps its sphere — the user: "Make hitboxes for enemies that are the same size as you more accurate. The sphere hitbox thing is so that its easy for a shark thats a bit bigger than its target to still eat it easily without constantly missing, but if your shark is up against an enemy at the same tier or higher then the hitbox should probably be more accurate to the size."
- 2026-11-07 — A bite shakes the view by its weight, the piece it takes next to the shark: `THRASH_SHAKE` 0.6 → 0.45, the tear's kick 1 → `TEAR_KICK` 0.75, a nick's `NICK_KICK` 0.45, each times 0.3–1 — the user: "Turn down the base screenshake for biting. And make it vary in strength based on how much you're gonna bite off."
- 2026-11-07 — What lives under the water never swims above it: let go in the air it falls back in and swims down from there (`UNDER_TOP`, `DIVE`) — the user: "Fix being able to swim in the air. I noticed that when I let go of an enemy I was biting while we were midair, they started swimming in the air".
- 2026-11-07 — Bitten prey struggles harder, curling and twisting in the jaws ([sections-and-skeletons](sections-and-skeletons.md#drawing-proposed)), and the shark can turn while it bites ([shark-movement](shark-movement.md#the-tug-proposed)) — the user: "Include an animation for the enemy struggling when bitten (not sure if its there already, but im not seeing it)" and "Let me turn a bit (albeit, with worse handling/turn speed) while biting".
- 2026-11-06 — A claim says where the shark was and which way it faced, and the server judges reach from that, up to `CLAIM_MAX_AGE` 10 s old and within that many seconds at top speed of where it has the shark. `REWIND_*`, `TOLERANCE_TIME` and the use of `GetNetworkPing` are gone. The eat bucket goes by the claims' own times, `NetGuard`'s `EatClaim` burst went from 60 to 200, hunters remember 10 s and a hunter's claim says the time it was drawn at, so a stall loses nothing. The cost is that a modified client gets a long reach (D7, reversing the per-player windows) — the user, asked whether to build the position fix for bites: "Yes, build it".
- 2026-11-06 — Measured claims on bad connections, with no change to the game: fine up to the 300 ms target, lost in stalls. `tests/ree/EatNetwork.luau`, `tools/ree_check.py --network` — the user, asked whether to test eating and bites on bad connections: "Yes, test them".
- 2026-11-06 — Blood cubes wear Roblox's own stud, one on each face, as Plastic parts with `Studs` surfaces, so nothing's uploaded. Each has its own size within what shows one stud (0.85–1.25 studs), its own starting angle and its own tumble, and big prey throws some whole cubes of 2–4 studs too. There are fewer at a time now each is about a stud: 6 for an eat, 2 for a spurt, 1 for a trickle — the user: "put the stud texture on the blood parts, and make sure theyre not all the same orientation and size", "one stud on each face preferably".
- 2026-11-06 — Bites aren't continuous. A bite is one go: a short thrash, a chunk off (always at least one), the prey thrown out of the mouth and tumbling, the shark yanked away and its view shaken, and it has to go back until the prey's dead. The fight stays a fight as the bites feed it. The meter's gone, and so are being shaken off (`GRIP_TIME`, "Shaken off!") and boosting to let go (`LET_GO`, `LET_GO_TIME`, `LET_GO_DOT`); `ESCAPED` is `RELEASED`, with no popup. `TEAR_TIME` went from 1.5–4.8 s to 0.8–1.25 s and `TEAR_DEAD` from 0.5 to 0.35 s. A chunk coming off throws far more blood, and spurts while the teeth are in. A bite on prey already bitten is drawn at once instead of after a round trip. A refused bite on a bitten creature could raise an error when its id matched a school's, now it can't — the user: "Remove the UI with the meter and all that stuff. I dont like how it appears. Remove the shaken off mechanic (for now, i'll add it in a different way later). Make it so that the bites arent continuous. You go to them, you trash more violently than you do now for a bit, and pull off some chunk which pulls you in some direction away, and they get thrown out of your mouth. Then you have to repeat until they die." and "it needs to feel a bit more intense with the blocky blood and animation".
- 2026-11-06 — Every eat plays the bite move, your shark's and other sharks', and the gulp mode with no bite is gone: everything sucked in is a snap. `SNAP_COOLDOWN` is `BITE_MOVE_COOLDOWN`, `GULP_RATIO` is gone — the user: "The shark isnt biting when it eats some things".
- 2026-11-06 — What's devoured whole is hit as a sphere 1.2 times the whole drawn body, on the client's suction and bites and the server's checks; fights keep the spine test — the user: "Things you can fully devour have a spherical hitbox that is pretty generous. The sphere must cover 1.2x the whole body."
- 2026-11-06 — The size gap goes by each shark's own length on the ladder's rungs in studs, not by the prey's class against its letter. What's no longer than the biggest shark on its rung goes down whole, unless it's at least 0.9 of its real size, and prey's classes came down to what its length says: most were 1 to 4 tiers above its size. `CLASS_REACH` is gone; `WHOLE_RATIO` was 0.5. Hazards and hunters keep a separate `needs` — the user: "make sure the tiers for what sharks can swallow vs bite and other stuff are properly sized for each shark. Usually if its smaller than the biggest shark in the tier it can be swallowed whole. I noticed a lot of enemies seem 1-2 tiers higher than they should be".
- 2026-11-05 — Bites follow the user's three rules, by a size category from class and real size: lower goes down whole; the same is a fight that tears off a large portion while the two drag each other, by who's faster and stronger; higher takes less and less, then a nick. Prey comes apart in chunks that reveal its skeleton and swims off wounded; hold and chew are gone; "Needs" is only for what's too big or too dangerous to bite; a shark can't latch on to a hunter above its class. Numbers from new research — the user: "I want to upgrade my bite system in game. Research how sharks bite and eat their prey", and the rules above.
- 2026-11-05 — The classes behind these checks are S, M, L and up, now that T, XS and S are one tier; the checks are unchanged, and "Needs M" is the smallest thing a shark can be told — the user: "Merge the T, XS, and S tiers into just S (small)".
- 2026-11-05 — `DevEatQuery` is a folder that answers attributes instead of a BindableFunction, because Studio's 2026-11-04 update stopped playtest code invoking Bindables — the user, asked whether to fix the playtest checks that update broke: "Yes, fix them here".
- 2026-11-03 — Suction and the auto-bite read SchoolView's gathered, evaluated schools instead of looping over every school, and the server checks a claim against one fish, about 35 times less work than its whole school — the user: "Yes build every optimization", "Then test all the different possible considerations for further optimizations that may or may not boost performance".
- 2026-11-03 — No Bite: sharks bite on their own (the nearest prey too big to suck in, in the bite cone, every `BITE_COOLDOWN`) and chew held prey on their own; "Needs S" shows when prey too big touches the mouth; the suction no longer widens (`SUCK_REACH_HELD`, `SUCK_CONE_HELD` gone) — the user: "Remove the bite button, make it so that you automatically bit if the fish are in range (with the certain suction for schools or smaller entities, like HSW and HSE)".
- 2026-11-02 — Eating's events are Blink events behind the networking guard (were plain RemoteEvents for a few hours) — the user: "make the eating and other remotes use blink, im not sure why you made the choice to not have it that way".
- 2026-11-02 — Built for calm-school fish and hunters: classes from the food chain, five size modes (ignore, gulp, snap, bite, hold), suction, bites, holding and chewing with escapes, server checks in the decided order with per-tier rewind windows, fish coming back, plain RemoteEvents until Blink, blood bits, popups and the hurt flash — the user: "I want to add 2 new mechanics to place1: Eating, Growing… Some mobs take longer to eat. There's also a certain suction/vaccuming for smaller mobs/mobs in schools. If you're massively bigger than a really small mob it might not do the bite animation or you may not be able to see or eat it at all."
- 2026-10-30 — Added the eat effect: blocky red bits, with a setting that switches them to bubbles — the user's design, checked against Roblox's maturity labels.
- 2026-10-30 — Created with the planned design from the tech stack research.
