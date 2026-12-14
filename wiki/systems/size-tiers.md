---
title: Size tiers
status: in progress
code: [src/shared/Eating/EatConfig.luau, src/shared/Swim/SharkRigs.luau, src/shared/Swim/SharkSizes.luau]
decisions: [D14]
related: [animation, eating-and-bites, shark-movement, rendering]
last_verified: 2026-11-05 (uncommitted, branch stud-model-sharks; Lune specs and the Place1 playtests)
---

# Size tiers

## Summary

Player sharks come in 13 size tiers, from Small up to a secret top tier, "???". A tier is a shark's size class, shown on a badge. Decided so far:

- the ladder: names, order and badges;
- studs keep one size on every tier, so bigger sharks carry more studs;
- the big tiers fit those studs into their texture budget with shared stud tiles.

For now the roster stops at XXL: 34 sharks, 4 to 15 per tier, with S holding three built sizes. Open: sizes, how a shark moves up, what each tier can eat, and the tiers above XXL.

## Spec

### The ladder [decided]

Set by the user on 2026-10-30, smallest first; on 2026-11-05 they merged Tiny (T) and Extra Small (XS) into Small (S):

| # | Badge | Name |
|---|---|---|
| 1 | S | Small |
| 2 | M | Medium |
| 3 | L | Large |
| 4 | XL | Extra Large |
| 5 | XXL | Extra Extra Large |
| 6 | SP | Super |
| 7 | SPL | Super Large |
| 8 | H | Huge |
| 9 | MG | Mega |
| 10 | G | Giga |
| 11 | C | Colossal |
| 12 | ∞ (letter U) | Unbound |
| 13 | ??? | Secret |

A shark's eat class is its number on this ladder (`EatConfig.TIERS`), plus what growth adds ([growth](growth.md#size-class-proposed)).

### Studs [decided]

- **Every stud is Roblox's own** (user, 2026-11-01: "for any models or builds that use studs, make sure it uses one of the roblox official stud textures"). Models stamp their studs and inlets from the engine's Studs and Inlet surface texture, copied unchanged into `art/roblox/surfaces.png`, so a stud is a square lit on two edges, as on a Roblox Part. The map's textures use the same cells ([map](map.md)).
- Studs keep one size on every tier (user, 2026-10-30). A field stud is 0.12 studs wide on a lemon shark and on a Colossal one, so a bigger shark carries more studs, not bigger ones, and reads as bigger.
- Each tier's mesh is therefore built at its size in the game, and the game doesn't scale it up or down. The skill's stamps are sized in studs, so a scaled mesh would scale its studs.
- **Exception for growth [decided]:** a shark that eats grows up to 3 times its length ([growth](growth.md)), and the game scales its mesh to do it, so a grown shark's studs grow with it, up to 3 times as big (user, 2026-11-02: "Studs scale", picked over building every species again at its +1 and +2 sizes). Growth is the only thing that scales a mesh: each species is still built at its tier's size, and its studs are true size at its base.
- **Exception for small fish [proposed]:** small species are drawn up to 2.4 times as long as they're built ([fish-simulation](fish-simulation.md#tier-a-calm-schools)), and their studs grow with them. It follows from the user's "make the fish visually bigger" (2026-11-06); building them bigger instead would mean more studs and a new layout of every map.
- **Big tiers use shared stud tiles**, the cheapest option (user, 2026-10-30: "whatever the cheapest option is for big sharks will work"). Big NPCs use them too.
  - **How:** each tiled part gets a few studded tiles in the model's one colour map. The model's plates are built about tile-sized, and each shows a true-scale patch of one tile at a random spot and quarter turn. The skill's `STUD_TILES` does this, first used on the ocean sunfish on 2026-10-31.
  - **Cost:** no extra texture memory and no extra draw calls. Triangles grow with the model's surface area, since its plates are tile-sized; the 5.4-stud ocean sunfish came to 548 at 1-stud tiles [measured 2026-10-31, studkit build].
  - **Look:** tiles carry no bevel band, so a big model's plate edges read by lighting alone.
- If a Studio test shows that a tiling material (a MaterialVariant) works on a skinned MeshPart that also has a colour map, it would cost no extra triangles and would replace the tiles.
- **Giants past XXL use macro studs [proposed].** Tiled plates make triangles grow with the square of the length, so studs of one size fit no budget past about 80 studs: a 500-stud kraken would need about 40 times the megalodon's triangles. The giants built on 2026-10-31 carry studs K times bigger instead, K being about their length over 80 (over 110 for a 10,000-triangle boss), so each carries about as many studs as an XXL shark. This is an exception to the rule above, so it waits for the user's go-ahead. The alternatives are a tiling material, if the Studio test above passes, or far bigger budgets.

### Roster

**Scope [decided]:** for now the roster stops at XXL. SP and above come later (user, 2026-10-30).

**S to XXL [decided]:** 34 sharks, approved by the user on 2026-10-30. Each tier lists the first wave, the sharks to build first, ahead of the rest [proposed]; S holds the first waves of the three tiers it took in. Each shark's note is what it's known for, a starting point for its signature feature (the skill's `references/style.md`: "one clear idea and one signature feature").

| Tier | First wave | Later |
|---|---|---|
| S | Lemon shark (built, the starter); dwarf lanternshark (glowing belly); cookiecutter shark (bites round plugs); epaulette shark (walks on its fins); horn shark (horn-like ridges over its eyes); bonnethead (a mini hammerhead); blacktip reef shark; zebra shark (striped pup, spotted adult); wobbegong (frilly beard) | Bamboo shark (striped pup); swell shark (puffs up with water); spiny dogfish (spines on its back); leopard shark; angel shark (flat, hides in sand); sawshark (saw snout) |
| M | Mako (the fastest shark); bull shark (swims up rivers); goblin shark (jaws shoot forward) | Nurse shark; blue shark; frilled shark (eel-like living fossil) |
| L | Great white (the user's pick); tiger shark (eats almost anything); great hammerhead | Thresher (tail as long as its body); sand tiger (snaggle-toothed grin) |
| XL | Whale shark (the biggest fish alive); basking shark (giant open mouth); Greenland shark (lives for centuries) | Sixgill shark (deep-sea) |
| XXL | Megalodon (the biggest shark ever); Helicoprion (buzz-saw spiral of teeth); Cretoxyrhina (the prehistoric "ginsu shark") | Ptychodus (giant prehistoric shell-crusher) |

- No species sits in the tier Hungry Shark World gives it. Many of them also appear in Hungry Shark World or Evolution, since both use well-known real species, so every design must be our own ([D14](../decisions.md#d14-name-and-originality)).
- **Built:** the whole roster, S to XXL: all 34 sharks, first wave and later ones, as of 2026-10-31. Apart from the lemon shark, every model is a version the user hasn't reviewed yet. Each is in `art/models/<name>/`, and `art/lineup-*.png` compares each tier's outlines (`lineup-t`, `lineup-xs` and `lineup-s` are S's three sizes, named from before the merge).
- **Personality [proposed]:** each shark has an archetype drawn from its real behaviour, with no two of one built size sharing a temperament, shown through its face, teeth, mouth line and silhouette (the stud-model skill's `references/creatures.md`, "Personality"; the research is `reports/Shark character personality design.md`).
- **Later, at SP [proposed]:** a monster in the spirit of the one in the game *Iron Lung* (user, 2026-10-30). It must be our own design, not Iron Lung's monster.
- **Past XXL [proposed]:** no sharks yet, but the prey, rivals and bosses the user asked for on 2026-10-31 are placed by the same 1.457 step: SP about 115 studs, SPL 165, H 240, MG 350, G 510, C 740, U 1,080 and ??? 1,575 ([food-chain](food-chain.md#added-overnight-proposed)). A Roblox part can't be longer than 2,048 studs, so nothing is built past 2,000.
- **??? [proposed]:** a gigantic goldfish of our own design that eats planets and stars (the user: "The Goldfish (Tasty Blue, its so big it could eat earth)"), built at about 1,575 studs with the player rig's bone names.

### Models [proposed]

- Each tier's shark is its own mesh, built with the stud-model skill (`.claude/skills/stud-model/`). Every tier uses the same bone names, so one set of animations drives them all ([animation](animation.md)).
- The look per tier (proportions, outline, teeth, colour) is in the skill's `references/style.md`, "Size tiers".

### Originality [decided]

- S to XXL are generic size letters that Hungry Shark World also uses for its tiers. That's allowed ([D14](../decisions.md#d14-name-and-originality)). Its top tier's name, "Apex", and its roster order (which species sits in which tier) are not.
- A creature from another game, like Iron Lung's monster, can inspire a role or a mood but not a design.

## Invariants

- Every tier has its own badge.
- Every tier's shark uses the shark bone names from the skill's `references/rig-and-export.md`.
- Every tier's studs are at least 4.5 px wide in its colour map at the starter's stud size. The stud-model build checks this ("smallest stud").

## Tests

None yet.

## Open questions

- **XXL's name.** The user's list called XXL "extra large", the same as XL. This page assumes Extra Extra Large.
- **Sizes:** each tier's length in the game, in studs. Since meshes are built at their game size, the lemon shark is 7.9 studs long in the game unless it's rebuilt.
  - **Now** (user, 2026-10-31): each step of size is 1.2 × 3.2^(1/6) ≈ 1.457 times the length of the one below. The user said: "make the size difference between the biggest and smallest sharks 3.2x bigger (bigger sharks scale up accordingly, no scaling down)". The biggest became 3.2 times its size, the lemon shark stayed, and the step stays even.
  - **S holds three steps** (user, 2026-11-05: "Merge the T, XS, and S tiers into just S (small)", then "Keep built lengths"). The sharks of the old T, XS and S kept their meshes and lengths, so S alone spans 7.8 to 22.1 studs and is the only tier with more than one step.
  - **Before:** proposed while building the second size, each step was 1.2 times the one below. The other reading of the request, the gap in studs growing 3.2 times, would make XXL about 7.4 times the lemon shark instead of 9.6.
  - Lengths, in studs, vary with each shark's tail and snout:

  | Tier | S | S | S | M | L | XL | XXL |
  |---|---|---|---|---|---|---|---|
  | Scale (times the lemon shark) | 1 | 1.46 | 2.12 | 3.09 | 4.50 | 6.56 | 9.56 |
  | Built lengths | 7.8–8.0 | 10.7–13.3 | 15.5–22.1 | 22.8–27.5 | 36.1–43.2 | 51.6–59.0 | 74.5–80.3 |

  - The game measures a shark snout to tail tip along its rig (`SharkSizes`), a little under these bounding boxes, and without a sawshark's saw: S 7.7–7.9, 10.4–13.1 and 15.3–18.2; M 22.5–27.1; L 35.8–42.8; XL 50.9–58.3; XXL 73.6–79.6. What a shark swallows or fights goes by these ([eating-and-bites](eating-and-bites.md#size-categories-proposed)).
  - Tier sharks are drawn at one scale and built at their tier's, so a different step is a one-number change per recipe (its `SCALE`). Above the lemon shark's size, every shark uses shared stud tiles.
  - Long snouts and tails still make some lengths overlap: the sawshark (S, 22.1) is about as long as the bull shark (M, 22.8). Bulk reads the tier first.
  - Each shark's weight is its body's volume as built, without fins (`SharkRigs` `volume`, from its recipe's cross-sections, by `prototypes/shark-swim/tools/make_rigs.py`; `SharkSizes.volume`). Across the roster it runs from 0.002 of the length³ (the sawshark, its saw counted in its length) to 0.042 (the bull shark), so build matters as much as length: the bull shark (M, 22.8 studs, 499 studs³) weighs as much as a typical shark 33 studs long. Splashes scale with it ([water](water.md#splashes-and-wakes-proposed)).
- **Triangles on the largest tiers.** With shared stud tiles, a model's triangles grow with its surface area, about the square of its length.
  - **How the bigger tiers fit:** once the tiers were spread out (2026-10-31), XXL is about 10 times the starter's length and 100 times its surface. It still fits the skill's 5,000-triangle budget ([testing-and-performance](testing-and-performance.md)) and one 512² colour map:
    - bigger tiles on bigger tiers: 1.2 studs from S's two bigger sizes to M, about 2 at L, 2.2–2.8 at XL, 3.4–3.6 at XXL;
    - fewer tile variants on the biggest (one at XXL);
    - gill slits built as plates on L and up, so the skin under them can share the tiles;
    - every tiled plate cut to tile size, so no stud stretches.
  - **Measured** [2026-10-31, studkit build]: XXL comes to 4,058–4,998 triangles and the whole roster to 2,406–4,998. The smallest studs are 4.57 px, against a 4.5 px floor.
  - **Compromises at the top:** the megalodon and Ptychodus fit only with plates cut up to 1.25 times a tile, so their studs stretch up to that much in places. Ptychodus's paved jaws dropped from 5 by 5 crushers to 4 by 4 bigger ones.
  - **Above XXL:** tiers past XXL will need the budget raised or a cheaper technique, such as a tiling material (MaterialVariant), if a Studio test shows it works on a skinned MeshPart.
- **Roster above XXL:** SP and above are bigger than any real shark, so they need original designs. Check them against Hungry Shark World's roster too.
- **Sizes within a tier:** S varies by nearly three times, as built (user, 2026-11-05). Whether the other tiers' sharks are all one length or vary a little is open.
- **The starter:** the lemon shark was built as the starter, so the bottom of S is the working assumption for it. Now that any S shark eats what the lemon shark eats, what makes one a better pick than another is open.
- **???:** what the secret tier is, and how players find it.
- **Moving up:** XP, evolving into the next tier's species, or unlocking sharks to pick. Growing by eating raises a shark's eat class by up to two for as long as it stays big, whatever its length ([growth](growth.md#size-class-proposed)); whether that leads to a new species is open.
- **Food chain:** what can eat each tier. What each class eats is on [food-chain](food-chain.md#prey-values-proposed).
- **Unbound:** whether ∞ means endless growth or is only the badge.
- **Per-tier gameplay:** camera distance, bite reach and speed ([shark-movement](shark-movement.md), [eating-and-bites](eating-and-bites.md)).

## History

- 2026-11-06 — Noted that the game's shark lengths (`SharkSizes`, along the rig) are shorter than this page's bounding boxes, by up to 4.6 studs for the sawshark's saw. Both are right for what they measure. Found when the bite rungs were built from them — the user: "make sure the tiers for what sharks can swallow vs bite and other stuff are properly sized for each shark".
- 2026-11-05 — T and XS are merged into S, leaving 13 tiers. No model changes: each shark keeps its built length, so S runs 7.8 to 22.1 studs at three sizes. A tier's letter sets its eat class and where its NPCs live; everything that follows length (speed, turning, swimming, mesh scale) stays as it was — the user: "Merge the T, XS, and S tiers into just S (small)", and, asked about the T and XS sharks' sizes, "Keep built lengths".
- 2026-11-06 — Small fish drawn bigger have bigger studs, a second exception to fixed-size studs, proposed — the user: "make the fish visually bigger".
- 2026-11-02 — A grown shark's studs scale with it: growth is decided as the one exception to fixed-size studs — the user: "Studs scale".
- 2026-11-02 — Sharks grow up to 3× as they eat, which scales their meshes and studs: proposed as an exception to fixed-size studs, waiting for the user. A shark's eat class rises one per tier step it grows — the user asked for eating and growing.
- 2026-11-01 — Each shark's volume is recorded as its weight, for splashes sized by weight — the user: "make the splashes equivalent to the size/weight of the shark".
- 2026-11-01 — Every stud and inlet on the models is now Roblox's official surface texture instead of a drawn one; sizes and placement are unchanged — the user: "for any models or builds that use studs, make sure it uses one of the roblox official stud textures".
- 2026-10-31 — Lengths proposed for the tiers past XXL, the goldfish proposed as the ??? tier's player, and macro studs proposed for giants past XXL, an exception to fixed-size studs — the user: "You decide the size/tier of each. Can even be much bigger than the biggest sharks."
- 2026-10-31 — The tiers are spread out: each is now about 1.46 times the one below (was 1.2), so XXL is 9.56 times T, about 80 studs. Bigger tiles, built gill slits and tile-sized plates keep every shark inside 5,000 triangles and one 512² map. Lengths and triangle counts are updated — the user: "Okay. Now make the size difference between the biggest and smallest sharks 3.2x bigger (bigger sharks scale up accordingly, no scaling down)".
- 2026-10-31 — Every shark's eyes and brows are its own (shape, pupils, sparkle, iris colour, brow shape), and two sharks are villains: the megalodon (evil) and the goblin shark (psycho); every other shark keeps white sclera. Triangle counts are updated — the user: "I wanna see the eyes changed per shark the same way the bodies were just now"; "The megalodon and goblin shark are the only ones I want to be ‘evil’ or ‘psycho’ for now".
- 2026-10-31 — Every shark's outline is pushed into an exaggerated, stylised take on its species and personality, with fins that differ in size, curve and placement. Lengths and triangle counts are updated, and neighbouring tiers' lengths now overlap — the user: "Try to have every sharks’ shape be an exaggerated stylized version of the real shark and their personality"; "the fins shape is differently exaggerated or lessed or curved or positioned between all sharks too".
- 2026-10-31 — Every shark gets its teeth set in the mouth, a throat, a waving colour line, gills by species, an upper jaw for big bites with the head bending open as the jaws part, and eight of them a pattern; the player-shark budget rises to 5,000 triangles, and the S lengths and triangle counts are updated — the user: "Also, see if the limit can be upped"; "I also feel like currently the body doesnt bend or open with how the jaw parts bend and the mouth should open ip, which looks odd".
- 2026-10-31 — Every shark gets a round nose that rises off its mouth, a mouth front that curves round, and teeth that mesh without clipping; the S lengths and XXL triangle counts are updated — the user: "the noses look flattened down instead of rounded like a sharks".
- 2026-10-31 — Each shark gets a personality archetype, shown in its model; XXL triangle counts updated — the user: "The designs and faces of the sharks should be stylized to the sharks personality".
- 2026-10-31 — The rest of the roster is built (13 later sharks), so all 34 T–XXL sharks exist as models; built lengths and XXL triangle counts updated — the user: "then once youve done that, do the later sharks".
- 2026-10-31 — The first wave is built from T to XXL as v1 models, at the proposed 1.2 step, with built lengths and the XXL triangle counts recorded — the user: "Continue with the next tier and the next and the next."
- 2026-10-31 — Tier sharks get their own body plans instead of copies of the lemon shark's — the user: "I feel like the sharks so far have had very similar shapes, I want them to be more different". Proposed a 1.2× length step per tier for XS.
- 2026-10-31 — Shared stud tiles are built: tile-sized plates, each showing a true-scale patch of a shared tile. The ocean sunfish's measured cost replaces the earlier triangle estimates; it was the first model that needed tiles.
- 2026-10-30 — The T to XXL roster: 34 sharks, 4 to 6 per tier, with a first wave of three per tier — the user approved the proposed list.
- 2026-10-30 — The roster stops at XXL for now, with several sharks per tier (about 3 to 6, including well-known ones) — the user's direction for the first roster.
- 2026-10-30 — 15 tiers: SL became SPL and a secret top tier, "???", was added. The great white is picked for L and an original monster for SP. Big tiers use shared stud tiles for fixed-size studs, the cheapest option — the user's updated list and answer.
- 2026-10-30 — Super's badge is SP, and studs keep one size on every tier (meshes built at their game size, not scaled) — the user's answers to the page's open questions.
- 2026-10-30 — Created with the user's 14-tier ladder (T to Unbound), plus proposed model rules from the stud-model skill — the user listed the tiers when asking for shark lines at each size.
