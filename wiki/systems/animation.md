---
title: Animation
status: planned
code: []
decisions: [D9]
related: [rendering, shark-movement]
last_verified: n/a (no code yet)
---

# Animation

## Summary

Player sharks are skinned meshes animated by Roblox's Animator through one Animation Graph. Fish have no Animator; they move procedurally. crunchyroll, which SMASH used, isn't used here: it targets Motor6D/R6 rigs and has no bone support.

## Spec

### Player shark rig [decided]

- One skinned MeshPart with a few bones: spine, tail, jaw and fins.
- Face bones for expressions [proposed]: brows, eyes (gaze), blink lids, resting lids and mouth corners (smiles, frowns and smirks). They're poses on top of each shark's resting face, which is built into its mesh. The full list is in the stud-model skill's `references/rig-and-export.md`; a player shark has 31–32 bones, up to 35 with extras such as the thresher's whip or the swell shark's puff.
- An upper jaw for big bites [proposed]: `UpperJaw` carries the snout, upper teeth, eyes, brows and lids, and swings up while `Jaw` drops. Each mouth corner has two bones, one on each jaw, so the corners part as the mouth opens; a smile moves both.
- The jaws pivot inside the head, not at the mouth's corner [proposed]. `Jaw` pivots behind the corner and down in the throat, and `UpperJaw` as far back and up in the head. An open mouth bends the head up and the throat down with it, and the skin between stretches; hinged at the corner, the jaws swung as two plates on a still body. The positions and weights are in `rig-and-export.md`, "How the head opens".
- Face poses play on events (eat, boost, bite, hit) rather than running all the time, and stay still on distant sharks [proposed]. Roblox's animated faces drew player backlash in 2023 and 2026, and face bones cost per-frame updates.
- AnimationController + Animator; no Humanoid.
- One Animation Graph that blends idle, cruise and dash on a speed parameter, with bite, big bite and boost layered on top. A bite turns `Jaw` by the shark's gape (55–100°); a big bite opens up to 100° in all, about a third of it on `UpperJaw` [proposed].
- The graph runs in Automatic mode, where player graphs run on the owning client and replicate their parameters [engine]. That keeps animation responsive on bad networks.
- Risk: the Animation Graph docs don't confirm support for AnimationController or bone-driven rigs. Prototype this first, and watch the Animation category of Creator Hub's Client CPU Time chart while testing.

### Fish [decided]

- No Animator and no Humanoid.
- Skinned fish (the 20–30 nearest): 1–3 tail-bone transforms written per frame, as a procedural sway.
- Rigid fish: a small sway added to the CFrame passed to `BulkMoveTo` [proposed].
- Precedent: ABZÛ reportedly went from about 100 to about 10,000 on-screen fish by replacing skeletal animation with math.

## Invariants

- No fish has an Animator.

## Tests

None yet.

## Open questions

- Graph parameter names and states.
- **Bone count on phones.** About 20 sharks with 16 face and jaw bones each (brows, eyes, blink and resting lids, four mouth corners and the two jaws) is about 320 bone updates a frame. Roblox publishes no limit, so measure it on a real phone.
- **Moving skinned meshes without a Humanoid.** Roblox's docs say such meshes rebuild their spatial clusters, and the documented fix (a Humanoid) is ruled out for sharks. Profile it.
- The sway formula (amplitude and frequency against swim speed).
- How the rig scales as a shark grows (growth isn't designed).

## History

- 2026-10-31 — An upper jaw and big bites proposed, the jaws' pivots moved inside the head so the head bends open with them, and each mouth corner split into an upper and a lower bone: 32 bones on most sharks — the user: "let the sharks move their upper jaw up as well for big bites and exaggerated stylized animations"; "the body doesnt bend or open with how the jaw parts bend and the mouth should open up".
- 2026-10-31 — Face bones for expressions proposed: mouth corners and resting lids join the brows, eyes and blink lids. Face poses play on events, and bone cost needs a phone test — the user: "You can make the rigs animate smiles and frowns if you want".
- 2026-10-30 — Created with the planned design from the tech stack research.
