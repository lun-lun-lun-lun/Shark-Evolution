---
title: Food chain
status: planned
code: []
decisions: [D9, D14]
related: [size-tiers, people, eating-and-bites, fish-simulation, rendering]
last_verified: n/a (no code yet)
---

# Food chain

## Summary

What sharks eat at release, and what hurts or hunts them, for size tiers T to XXL. Prey are fish, crabs, squid and people. Hazards and AI hunters keep the smaller tiers on their toes. Each tier eats more as the shark grows, and every eat throws out blocky red bits ([eating-and-bites](eating-and-bites.md#eat-effect-decided)).

## Spec

### Release set [decided]

Set by the user on 2026-10-30. Each prey is listed under the smallest tier that can eat it:

| Tiers | Prey | Hazards and hunters |
|---|---|---|
| T–XS | Shrimp swarm, small reef fish, hermit crab | Barracuda, an AI hunter |
| S–M | Sardine schools; squid, which escapes in an ink cloud; tuna schools; swimmers and snorkelers (from S) | Pufferfish, which puffs up when chased and hurts sharks below L. Divers, whose harpoons hurt sharks below M |
| M–L | Divers (from M), surfers (from L), giant crab (pinches smaller sharks), jellyfish (from L) | Jellyfish, which sting and glow in the deep. Orca pods, which hunt L and XL sharks |
| XL | Ocean sunfish; giant squid, which fights back | — |
| XXL | Leedsichthys, a giant prehistoric fish; giant squid | — |

- **Golden prey [decided]:** a rare golden version of any prey, worth a bonus. It's shiny and reflective like gold (user, 2026-10-31), not just yellow:
  - Its SurfaceAppearance takes the same tint map (AlphaMode TintMask, a gold `Color`) plus a MetalnessMap and RoughnessMap from the build, which make the tinted parts polished metal [proposed].
  - Its appearance differs from the plain prey's, so golden prey don't share their draw call. They're rare, so that's cheap.
- **Later [proposed]:** flying fish, octopus, oarfish, ammonites, lionfish, and surface objects such as buoys and rubber ducks.

### How each kind is made [decided]

- **Animals:** every animal is a stud-model NPC mesh (the skill's `references/creatures.md`). Colour variants are tints of one map, and most species move in calm schools ([fish-simulation](fish-simulation.md)). Reacting prey (squid, giant crab, giant squid) and hunters (barracuda, orcas, divers) use the reacting and AI-predator tiers.
- **People:** they're Roblox avatars, not stud models ([people](people.md)).

### Originality [decided]

Eating people is a genre mechanic, not Hungry Shark's: Maneater is built around it (user, 2026-10-30). Every prey design is our own ([D14](../decisions.md#d14-name-and-originality)).

## Invariants

- Every prey has a smallest tier that can eat it, and the server's "big enough to eat it" check uses that tier ([eating-and-bites](eating-and-bites.md)).

## Tests

None yet.

## Open questions

- Each prey's size in studs, next to its tier's sharks ([size-tiers](size-tiers.md)).
- Growth, health and bonus values per prey, and the damage from each hazard and hunter.
- School sizes and how many of each species live in a server (first milestone: 300 fish, [D13](../decisions.md#d13-performance-budgets-and-first-milestone)).
- Hunter behaviour: barracuda, orca pods and divers ("AI predator behaviour and other hazards" in the [wiki index](../README.md#not-designed-yet)).
- Where each prey lives: reefs, open water, the deep, beaches. The map isn't designed.
- **Golden prey in Studio:** metal reflects its surroundings, and the underwater sky is blue, so gold may look greenish in the game. The review previews used a neutral background, where a blue one turned gold olive-green. Check it in Studio and on the baseline phone at low graphics levels; if it reads wrong, lower the metalness or add a small sparkle.

## History

- 2026-10-31 — Golden prey is shiny and reflective metal, with metalness and roughness maps on its own SurfaceAppearance — the user's direction.

- 2026-10-30 — Created with the user's release food chain: prey, hazards and hunters for tiers T to XXL, golden prey, and people as prey.
