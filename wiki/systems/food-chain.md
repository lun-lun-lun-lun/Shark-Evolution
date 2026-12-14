---
title: Food chain
status: in progress
code: [src/shared/Eating/EatConfig.luau]
decisions: [D9, D14, D16]
related: [size-tiers, people, eating-and-bites, sections-and-skeletons, growth, hunters, fish-simulation, rendering]
last_verified: 2026-11-06 (uncommitted, branch stud-model-sharks; Lune specs and the playtests on a scratch copy of Place1)
---

# Food chain

## Summary

What sharks eat at release, and what hurts or hunts them, for size tiers S to XXL. Prey are fish, crabs, squid and people. Hazards and AI hunters keep the smaller tiers on their toes. Each tier eats more as the shark grows, and every eat throws out blocky red bits ([eating-and-bites](eating-and-bites.md#eat-effect-decided)).

## Spec

### Release set [decided]

Set by the user on 2026-10-30, and changed by them on 2026-11-05 when T, XS and S became one tier. Each prey is listed under the tier it was first meant for. Since 2026-11-06, at the user's word, what a shark swallows or fights goes by real size instead ([Prey values](#prey-values-proposed)):

| Tiers | Prey | Hazards and hunters |
|---|---|---|
| S | Shrimp swarm, small reef fish, hermit crab; sardine schools; squid, which escapes in an ink cloud | Barracuda, an AI hunter |
| S–M | From M: tuna schools; swimmers and snorkelers; the barracuda itself | Pufferfish, which puffs up when chased and hurts sharks below L. Divers, whose harpoons hurt sharks below M |
| M–L | Divers (from M), surfers (from L), giant crab (pinches smaller sharks), jellyfish (from L) | Jellyfish, which sting and glow in the deep. Orca pods, which hunt L and XL sharks |
| XL | Ocean sunfish; giant squid, which fights back | — |
| XXL | Leedsichthys, a giant prehistoric fish; giant squid | — |

- **Golden prey [decided]:** a rare golden version of any prey, worth a bonus. It's shiny and reflective like gold (user, 2026-10-31), not just yellow:
  - Its SurfaceAppearance takes the same tint map (AlphaMode TintMask, a gold `Color`) plus a MetalnessMap and RoughnessMap from the build, which make the tinted parts polished metal [proposed].
  - Its appearance differs from the plain prey's, so golden prey don't share their draw call. They're rare, so that's cheap.
- **Later [proposed]:** flying fish, octopus, oarfish, ammonites, lionfish, and surface objects such as buoys and rubber ducks.

### Added overnight [proposed]

On 2026-10-31 the user listed about 40 more things to model and left their places to Claude: "You decide the size/tier of each. Can even be much bigger than the biggest sharks." Their models are built with the stud-model skill. These places are Claude's proposal, waiting for the user's review, and like the table above they say what each was first meant for, not what runs. Tiers past XXL have no sharks yet, so the table uses the lengths the size ladder gives them ([size-tiers](size-tiers.md#roster)).

| Tiers | Prey, under the smallest tier that eats it | Hazards, rivals and bosses |
|---|---|---|
| S | Seagulls on the surface | Stingray barbs. Electric eels shock S |
| S–M | From M: stingrays, sea turtles, electric eels and scuba divers | Spear divers harpoon sharks below M. Sea mines explode on S–XL. Lionfish fire beams at S–L. A bipedal shark brute bullies S–L |
| L | Surfers on their boards, mermaids, mini-subs and their drivers | Volt jellies shock M–XL. Sirens lure and stun M–XL |
| XL | Lionfish, sirens, the shark brute. Fishing boats and the shark-cage tour boat are smashed, and their crews and watchers eaten | Attack subs and their torpedoes (XL–XXL) |
| XXL | Volt jellies | Helicopters (XXL–SP). The cachalot, a rival that rams (XXL–SP) |
| SP | Attack subs; helicopters, by leaping | Fighter jets and their missiles (SP–SPL) |
| SPL | Cachalots; fighter jets, by leaping | The big sub, with torpedoes and missiles (SPL–H) |
| H | The ancient turtle; airliners, by leaping | Moby, the White Whale (boss) |
| MG | The big sub. The cruise ship and its passengers | The aircraft carrier, which launches jets (boss) |
| G | The aircraft carrier | The umibozu and the kraken (bosses). SCP-3700-1, a guardian |
| C | — | Cthulhu, the Leviathan and SCP-1128 (bosses). Lyngbakr, a gentle giant |
| U | — | Jormungandr and SCP-3000 (bosses) |
| ??? | The planets, then the stars | SCP-3700-2 (boss). SCP-169, a colossus only ever seen in part |

- **The ??? tier:** a goldfish so big it eats planets and stars (the user: "The Goldfish (Tasty Blue, its so big it could eat earth)"). Tasty Blue is another game; the goldfish is our own design.
- **People** in these (surfers, divers, drivers, pilots, crews, passengers) are avatars ([people](people.md#gear-and-seats-proposed)). Their gear and vehicles are stud models.
- **Originality:** vehicles are original designs of a generic type, with no real model, livery, flag or lettering. Myths and folklore are public domain, and each design is ours. The lionfish that fires a beam and the shark brute fill roles from the Roblox game Deepwoken with original designs and names; the volt jelly replaces its electric jellyfish ([D14](../decisions.md#d14-name-and-originality)).

### Prey values [proposed]

What the game uses now, in `EatConfig.PREY` (built 2026-11-02, [eating-and-bites](eating-and-bites.md), [growth](growth.md)). **Class** is the tier its length falls in, so it's sized against the sharks (`Growth.classOfLength`; a spec holds every creature to it): 0 if it's under 7.7 studs and smaller than any shark, otherwise the first tier whose biggest shark is at least as long ([eating-and-bites](eating-and-bites.md#size-categories-proposed)). The user, 2026-11-06: "I noticed a lot of enemies seem 1-2 tiers higher than they should be." Before this, classes were read off the tables above, and most sat 1 to 4 tiers above their size. **What a shark does with it goes by the lengths themselves**, not this letter. **Needs** is a separate gate on hazards and hunters, the class a shark must have to bite one at all, which isn't about size. **Mass** is its weight in studs³, a tenth of its built bounding box (from `art/models/<name>/build/report.json`), which comes out close to the sharks' body volumes (the lemon shark's box gives 11.9 against its 11.5).

| Class | Prey (length in studs) |
|---|---|
| Below S | shrimp swarm (1.0), hermit crab (1.4), jellyfish (1.4, needs M), pufferfish (1.4, needs M), reef fish (1.5), sardine (2.1), seagull (2.5), tuna (3.1), squid (3.6), volt jelly (5.3, needs L), ocean sunfish (5.7), giant crab (6.2), sea turtle (6.5), sea mine (7.0, needs ???: never prey) |
| S | people (5.0): swimmer, beach walker, beach idler, diver, mermaid, siren; electric eel (8.2, needs M), lionfish (9.2), barracuda (10.1, a hunter: needs M), mini-sub (11.8, a hunter: needs L), shark brute (11.9), stingray (12.0), leedsichthys (13.3), giant squid (14.2), orca (15.7) |
| L | fishing boat (32.0), shark cage (35.0), helicopter (38.2), attack sub (40.9, a hunter: needs SP) |
| XL | fighter jet (47.8, too fast to hold) |
| SP | cachalot (115.7) |
| SPL | ancient turtle (141.3), airliner (152.1) |
| H | big sub (232.2), Moby (248.6) |
| MG | cruise ship (340.0), Cthulhu (369.9) |
| G | aircraft carrier (420.0), umibozu (469.5), kraken (473.3) |
| C | SCP-3700-1 (548.3), Lyngbakr (655.4), SCP-1128 (753.6) |
| U | leviathan (797.9) |
| ??? | Jörmungandr (1,375), SCP-3000 (1,603), SCP-3700-2 (1,908), SCP-169 (2,000) |

What each of a range of sharks does with them, worked out from `Growth.eatMode`: `swallow` is whole (including what's sucked in), `fight` a large portion, `fight +n` n rungs further up, for less:

| Creature, smallest first | lemon, start | lemon at M | lemon at L | lemon x3 | blacktip | bull | great white | whale shark | megalodon |
|---|---|---|---|---|---|---|---|---|---|
| shrimp-swarm | whole | whole | whole | too small | whole | too small | too small | too small | too small |
| hermit-crab | whole | whole | whole | whole | whole | whole | too small | too small | too small |
| jellyfish, pufferfish | can't | whole | whole | whole | can't | whole | too small | too small | too small |
| reef-fish | whole | whole | whole | whole | whole | whole | too small | too small | too small |
| sardine, seagull-resting, seagull | whole | whole | whole | whole | whole | whole | whole | too small | too small |
| tuna, squid | whole | whole | whole | whole | whole | whole | whole | whole | too small |
| swimmer, beach-walker, siren, beach-idler, mermaid, diver | fight | whole | whole | whole | fight | whole | whole | whole | whole |
| volt-jelly | can't | can't | whole | whole | can't | can't | whole | whole | whole |
| ocean-sunfish | whole | whole | whole | whole | whole | whole | whole | whole | whole |
| giant-crab, sea-turtle | fight | whole | whole | whole | whole | whole | whole | whole | whole |
| sea-mine | can't | can't | can't | can't | can't | can't | can't | can't | can't |
| electric-eel | can't | whole | whole | whole | can't | whole | whole | whole | whole |
| lionfish, barracuda (calm) | fight | whole | whole | whole | whole | whole | whole | whole | whole |
| barracuda (hunting) | can't | whole | whole | whole | can't | whole | whole | whole | whole |
| mini-sub (calm) | fight | fight | whole | whole | whole | whole | whole | whole | whole |
| mini-sub (hunting) | can't | can't | whole | whole | can't | can't | whole | whole | whole |
| shark-brute | fight | fight | whole | whole | fight | whole | whole | whole | whole |
| stingray | fight | whole | whole | whole | whole | whole | whole | whole | whole |
| leedsichthys, giant-squid | fight +1 | fight | whole | whole | whole | whole | whole | whole | whole |
| orca | fight +1 | fight | fight | whole | fight | whole | whole | whole | whole |
| fishing-boat | fight +3 | fight +2 | fight +1 | fight | fight +1 | fight | fight | whole | whole |
| shark-cage | fight +3 | fight +2 | fight +1 | fight | fight +1 | fight | whole | whole | whole |
| helicopter | fight +3 | fight +2 | fight +1 | fight | fight +1 | fight | fight | whole | whole |
| attack-sub (calm) | fight +3 | fight +2 | fight +1 | fight | fight +1 | fight | whole | whole | whole |
| attack-sub (hunting) | can't | can't | can't | can't | can't | can't | can't | can't | can't |
| fighter-jet | nick | nick | nick | nick | nick | nick | nick | whole | whole |
| cachalot | nick | nick | nick | fight +3 | nick | fight +3 | fight +2 | fight +1 | fight |
| ancient-turtle, airliner | can't | nick | nick | nick | nick | nick | fight +3 | fight +2 | fight +1 |
| big-sub, moby | can't | can't | nick | nick | nick | nick | nick | fight +3 | fight +2 |
| cruise-ship, cthulhu | can't | can't | can't | nick | can't | nick | nick | nick | fight +3 |
| aircraft-carrier, umibozu, kraken | can't | can't | can't | can't | can't | can't | nick | nick | nick |
| scp-3700-1, lyngbakr, scp-1128 | can't | can't | can't | can't | can't | can't | can't | nick | nick |
| leviathan | can't | can't | can't | can't | can't | can't | can't | can't | nick |
| jormungandr, scp-3000, scp-3700-2, scp-169 | can't | can't | can't | can't | can't | can't | can't | can't | can't |

- **Below S:** class 0, smaller than any shark's rung. A starter swallows most of them, and fights the two heavy enough to match it (the giant crab and the sea turtle).
- **NPC sharks:** each roster shark is in its own tier's class, and goes by its length and body volume like any other prey (a lemon shark to a lemon shark is a fight; to a great white, down whole).
- **People** (`avatar`) are all S and go by their class alone: a shark in class S fights one and loses nothing, and from M a shark swallows one whole. They weigh 1.5 studs³ (divers 2), since they're avatars.
- **Hazards** (`hazard`: jellyfish, pufferfish, electric eels, volt jellies, sea mines) can't be bitten at all below `needs`, since they sting, shock or blow up: an 18-stud S shark waits for M before it bites a 1.4-stud jellyfish. These came down with the classes, from L to M for jellyfish and pufferfish and from XXL to L for volt jellies, as the tables above were first placed by hand.
- **Hunters** after a shark can't be bitten below `needs` ([hunters](hunters.md#biting-back-proposed)). Those gates stayed where they were, because the hunt depends on them. A calm barracuda, mini-sub or attack sub in a school is prey by size.
- **Masses** are a tenth of each model's bounding box, as above.
- **Vehicles are smashed too** (2026-11-11): a shark that swims into one fast enough wrecks it and eats its chunks, which are worth between them the vehicle's mass here ([destruction](destruction.md#vehicles-proposed)). The table above says what a shark's jaws do with one when it comes at it slowly.
- **One swallow** adds at most `SWALLOW_GAIN` 0.35 of the shark's own mass ([growth](growth.md#mass-and-the-growth-fraction-proposed)), so now that an ocean sunfish goes down a starter, it can't take it up a class in one go.
- How prey goes down depends on its size next to the shark, and how it's sucked in or swallowed on its length next to the shark ([eating-and-bites](eating-and-bites.md#how-prey-is-eaten-proposed)).
- Hazards don't hurt yet: they can't be bitten below their class, but they don't sting.

### How each kind is made [decided]

- **Animals:** every animal is a stud-model NPC mesh (the skill's `references/creatures.md`). Colour variants are tints of one map, and most species move in calm schools ([fish-simulation](fish-simulation.md)). Reacting prey (squid, giant crab, giant squid) and hunters (barracuda, orcas, divers) use the reacting and AI-predator tiers.
- **People:** they're Roblox avatars, not stud models ([people](people.md)).

### Originality [decided]

Eating people is a genre mechanic, not Hungry Shark's: Maneater is built around it (user, 2026-10-30). Every prey design is our own ([D14](../decisions.md#d14-name-and-originality)).

## Invariants

- Every creature's class is the one its length gives, people apart. The server decides what a shark can do with it from their lengths, and from `needs` for hazards and hunters ([eating-and-bites](eating-and-bites.md#size-categories-proposed)).

## Tests

`tests/Growth.spec.luau` (Lune, in `bash tools/check.sh`): every species and hunter is prey with a class on the ladder; every creature's class is the one its length gives (people apart); every shark sits on its own tier's rungs. `tests/Bites.spec.luau`: what's smaller than the biggest shark on a shark's rung goes down whole, an NPC shark is in its own tier's class, and hazards wait for what they need.

## Open questions

- **The tables above** ("Release set", "Added overnight") say what a tier was first meant to eat, and now disagree with the size rules in places: they put the ocean sunfish at XL and leedsichthys at XXL, and both go down a grown S shark. They're the design as placed, kept for their hazards and bosses; Prey values is what runs. Whether a creature that should feel big (the leedsichthys, 13.3 studs, or the orca, 15.7) ought to be rebuilt bigger is open.
- **Hunters' gates.** A base-size megalodon, about 79 studs, can't bite an attack sub of 40.9 hunting it, and needs SP, because the hunt depends on something a shark can't bite back. Whether that gate should come down as well is open.
- Bonus values (golden prey), and the damage from each hazard. Hunters' bites are on [hunters](hunters.md#kinds-proposed).
- School sizes and how many of each species live in a server (first milestone: 300 fish, [D13](../decisions.md#d13-performance-budgets-and-first-milestone)).
- Hunter behaviour for orca pods and divers. Barracuda and the military's subs hunt grown sharks ([hunters](hunters.md)).
- Where each prey lives: reefs, open water, the deep, beaches. The map isn't designed.
- **SCP creatures:** SCP-169, SCP-1128, SCP-3000 and both SCP-3700 entities come from SCP Foundation articles, licensed CC BY-SA 3.0. Models based on them are adaptations, so they would need the articles' credit in the game and the same licence. Decide whether that's acceptable before any of them ships.
- **Overnight places:** every row of "Added overnight" waits for the user's review, including the bosses past XXL and which prey each tier gets.
- **Golden prey in Studio:** metal reflects its surroundings, and the underwater sky is blue, so gold may look greenish in the game. The review previews used a neutral background, where a blue one turned gold olive-green. Check it in Studio and on the baseline phone at low graphics levels; if it reads wrong, lower the metalness or add a small sparkle.

## History

- 2026-11-11 — Vehicles are smashed as well as bitten: a shark that swims into one fast enough wrecks it and eats its chunks, worth between them the vehicle's mass here ([destruction](destruction.md#vehicles-proposed)) — the user, asked whether to build ramming for vehicles next: "Yes, vehicles".
- 2026-11-06 — Every class comes from the creature's length against the sharks (most came down 1 to 4 tiers: orca, leedsichthys and volt jelly by 4), and hazards and hunters get a separate `needs`. People are all S. The hazard gates came down: jellyfish and pufferfish M, volt jelly L. The fighter jet is `fast` — the user: "make sure the tiers for what sharks can swallow vs bite and other stuff are properly sized for each shark. Usually if its smaller than the biggest shark in the tier it can be swallowed whole. I noticed a lot of enemies seem 1-2 tiers higher than they should be".
- 2026-11-05 — A class is now a size category, from the user's three rules: prey below a shark's category goes down whole, in its category it's a fight, and above it the shark bites off less, instead of "Needs" until its class. So a starter's small prey moves below S (class 0), NPC sharks are in their own tier's class, not two above, and only hazards wait for their class, flagged `hazard`; people are `avatar` — the user: "For enemies that are a lower size category than the shark, the shark can devour them whole…".
- 2026-11-05 — T, XS and S prey are one class, S, except stingrays, barracuda and people in the water or on the beach, which move up to M with divers: a starter eats small prey at its base and grows before it eats those. One stingray would otherwise take a lemon shark from 1× to 2.07× in one catch. NPC sharks stay prey two classes above their tier, so every S shark is L prey — the user: "Merge the T, XS, and S tiers into just S (small)", and, asked what a starter should eat before it has grown, "Small prey; rest at M".
- 2026-11-03 — Mermaids and sirens weigh 1.5 like other people, now that they're avatars; their classes (L, XL) stay — the user: "make the mermaids use roblox characters instead", "and the sirens", "whatever is a humanoid uses roblox r6 or r15".
- 2026-11-03 — Every entity built is prey to some class: crabs, eels, birds, people, boats, aircraft, subs, the giants and the NPC sharks — the user: "Spawn all the entities like HSW and HSE does, in the appropriate spot for the entity. Humans on the beach, fish in the sea, pelicans in the air, divers, all the entities created... There shouldnt be spots where its empty of life.".
- 2026-11-02 — Each prey in the game has a class and a mass (Prey values); shrimp swarms join the calm schools as Tiny food; barracuda and the subs hunt grown sharks — the user asked for eating and growing, and for more mobs on the map.
- 2026-10-31 — About 40 new prey, hazards and bosses, from seagulls to a goldfish that eats planets, each placed on a tier, waiting for the user's review — the user: "You decide the size/tier of each. Can even be much bigger than the biggest sharks."
- 2026-10-31 — Golden prey is shiny and reflective metal, with metalness and roughness maps on its own SurfaceAppearance — the user's direction.

- 2026-10-30 — Created with the user's release food chain: prey, hazards and hunters for tiers T to XXL, golden prey, and people as prey.
