# Creature session briefs

Ready-to-paste prompts for sessions that build the game's creatures with the stud-model skill, written 2026-10-30. Start each one in its own session in this folder. Briefs 1–3 and 5 are one session each; brief 4 is reused, once per shark tier. People need no brief: they're Roblox avatars, not stud models (wiki/systems/people.md).

**Status (2026-10-30):** the user asked the original session to build these models itself, one at a time, in this order: fish, crabs, pufferfish, the other release creatures, then the sharks tier by tier. Check `art/models/` before starting a brief, so two sessions never build the same model.

Every brief assumes the same ground rules, so each one repeats them:

- Load the stud-model skill and read `SKILL.md`, then `references/style.md`, `references/creatures.md`, `references/toolkit.md`, `references/rig-and-export.md` and `art/models/lemon-shark/feedback.md`. The lemon shark (`art/models/lemon-shark/`, v7) is the approved reference look.
- Several sessions share this folder, because the skill isn't committed yet, so no worktree would have it. Follow "Working alongside other sessions" in `SKILL.md`: touch only your own `art/models/<name>/`, extend studkit only by adding, run `python .claude/skills/stud-model/scripts/check_models.py` after any studkit change, log comments in your model's `feedback.md`, and add your own row to `art/PROVENANCE.md`. Don't commit, switch branches, or touch the water prototype or its wiki pages.
- Ask before downloading reference photos, naming the files, source and sizes. Wikimedia Commons worked for the lemon shark.
- D14: nothing copied from Hungry Shark Evolution or Hungry Shark World.
- The user often follows along over Remote Control. Send sheets with SendUserFile, and make every closing message stand on its own.

## 1. Fish variants

> Use the stud-model skill to make the game's prey fish in the advanced stud style. Ground rules: load the skill and read SKILL.md, references/style.md, references/creatures.md, references/toolkit.md, references/rig-and-export.md and art/models/lemon-shark/feedback.md first; the lemon shark (v7) is the approved reference look. Other sessions share this folder: touch only your own art/models/<name>/ folders, extend studkit only by adding, run check_models.py after any studkit change, log comments in each model's feedback.md, add your rows to art/PROVENANCE.md, and don't commit or switch branches. Ask before downloading reference photos. Nothing from Hungry Shark. Send sheets with SendUserFile and make closing messages stand alone (the user may be on Remote Control).
>
> Build the fish in the release food chain on wiki/systems/food-chain.md: small reef fish, sardines, tuna, ocean sunfish, Leedsichthys, and the barracuda that hunts the smallest sharks. Agree each one's size next to the 7.9-stud starter shark with the user, and write it in its recipe's docstring. Prey sizes aren't designed yet, so add the agreed sizes to food-chain.md too. Build one species at a time in art/models/<species>/ as an NPC: CLASS = "npc" (600 triangles, 256² map), EXPORTS = [dict(suffix="_rigid")], and a rig of Root plus a body bone and one or two tail bones. Then send sheets, take comments, iterate, and record each approval with check_models.py --approve.
>
> You also own colour variants for every NPC. Per D9 a variant is a tint of one colour map (creatures.md, "Colour variants are tints"). Add tint support to studkit by adding, not changing: a tint-ready map whose alpha marks where SurfaceAppearance.Color applies with AlphaMode TintMask, the tinted areas painted light and neutral, and a variants sheet that previews a few tints. Document it in toolkit.md and creatures.md.
>
> Done when those fish are approved and recorded, and tint support is documented, with a variants sheet for at least one fish (including the golden prey tint).

## 2. Pufferfish

> Use the stud-model skill to make a pufferfish in the advanced stud style, with a calm state and a puffed state. Ground rules: load the skill and read SKILL.md, references/style.md, references/creatures.md, references/toolkit.md, references/rig-and-export.md and art/models/lemon-shark/feedback.md first; the lemon shark (v7) is the approved reference look. Other sessions share this folder: touch only art/models/pufferfish/, extend studkit only by adding, run check_models.py after any studkit change, log comments in the model's feedback.md, add your row to art/PROVENANCE.md, and don't commit or switch branches. Ask before downloading reference photos. Nothing from Hungry Shark. Send sheets with SendUserFile and make closing messages stand alone (the user may be on Remote Control).
>
> Roblox bones move but can't scale, so read creatures.md "Pufferfish" for the options: radial puff bones moved with "loc", a second inflated mesh, or tweening the MeshPart's Size. Prototype the radial-bone option first unless the user prefers another, and put both states on the sheets (POSE_TESTS and readability.png at 48 px). Build it as an NPC: CLASS = "npc", EXPORTS = [dict(suffix="_rigid")]. Agree its size next to the 7.9-stud starter shark with the user. It's a hazard (wiki/systems/food-chain.md): it puffs up when chased and hurts sharks below L. Give a friendly face warning cues such as spines and contrasting spots; the damage numbers aren't yours to design. For colour variants, use the fish session's tint support instead of building your own.
>
> Done when the user approves the model, it's recorded with check_models.py --approve, and creatures.md "Pufferfish" says what worked.

## 3. Crabs

> Use the stud-model skill to make the two crabs in the release food chain (wiki/systems/food-chain.md) in the advanced stud style: a small hermit crab that the smallest sharks eat, and a giant crab that pinches smaller sharks. A crab has a wide carapace (a shell, for the hermit crab), 8 walking legs, 2 claws and eye stalks. Ground rules: load the skill and read SKILL.md, references/style.md, references/creatures.md, references/toolkit.md, references/rig-and-export.md and art/models/lemon-shark/feedback.md first; the lemon shark (v7) is the approved reference look. Other sessions share this folder: touch only art/models/hermit-crab/ and art/models/giant-crab/, extend studkit only by adding, run check_models.py after any studkit change, log comments in the model's feedback.md, add your row to art/PROVENANCE.md, and don't commit or switch branches. Ask before downloading reference photos. Nothing from Hungry Shark. Send sheets with SendUserFile and make closing messages stand alone (the user may be on Remote Control).
>
> Add a limb primitive to studkit as geo.limb: a chain of chamfered prisms between joint points, added without changing anything existing and documented in toolkit.md. Rig it as creatures.md "Crabs" suggests: a 2-bone alternating gait (legs L1, R2, L3 and R4 on one bone, the other four on a second) plus a bone per claw. Build it as an NPC: CLASS = "npc" (600 triangles, which the legs eat quickly), EXPORTS = [dict(suffix="_rigid")]. Show a scuttle and a claw snap in POSE_TESTS. Agree its size next to the 7.9-stud starter shark with the user. Crabs walk on the seabed, which the fish simulation doesn't cover yet: note that, but don't design it.
>
> Done when the user approves both crabs, each is recorded with check_models.py --approve, and creatures.md "Crabs" says what worked.

## 4. Shark size tiers (one session per tier)

This one is reusable: start a session from it for each tier in turn, beginning with T. Each session builds one tier's first wave of three sharks, then stops.

> Use the stud-model skill to build the first-wave player sharks for the next tier on wiki/systems/size-tiers.md that isn't finished yet. Ground rules: load the skill and read SKILL.md, references/style.md, references/creatures.md, references/toolkit.md, references/rig-and-export.md and art/models/lemon-shark/feedback.md first; the lemon shark (v7) is the approved reference look. Other sessions share this folder: touch only your own art/models/<name>/ folders, extend studkit only by adding, run check_models.py after any studkit change, log comments in each model's feedback.md, add your rows to art/PROVENANCE.md, and don't commit or switch branches. Ask before downloading reference photos. Nothing from Hungry Shark. Send sheets with SendUserFile and make closing messages stand alone (the user may be on Remote Control).
>
> The roster is on wiki/systems/size-tiers.md. For now it stops at XXL: 34 sharks, 4 to 6 per tier, with a first wave of three per tier and a note on what each shark is known for. The lemon shark (T) is done. Build the next tier's first-wave sharks that aren't built yet, one at a time, each in its own art/models/<name>/, with:
> - the shark bone names from rig-and-export.md;
> - its tier's proportion band from style.md "Size tiers";
> - its own face, colours and signature. Most are well-known real species that Hungry Shark also uses, so never copy theirs (D14).
>
> Sharks in one tier must tell apart at a glance, by outline first. Show each new shark's silhouette next to its tier-mates' and the tier below.
>
> The user has decided that studs keep one size on every tier, so each mesh is built at its size in the game, with the lemon shark's stamp sizes. Tier lengths aren't decided yet. If the wiki page still has no length for your tier, agree the lengths for every tier up to XXL with the user first, starting from the lemon shark's 7.9 studs. Record them on the page, following wiki/README.md "How to write a page", and add a CHANGELOG line.
>
> Fixed-size studs run out of pixels: the build's "smallest stud" check fails once a shark is much longer than the lemon shark on a 512² map. The user chose the cheapest fix, shared stud tiles (creatures.md "Fixed-size studs on big tiers"). When the first tier fails that check, add shared stud tiles to studkit behind a recipe option that is off by default, show the user the look on that shark before building further tiers, and report the triangle cost. If Studio is available, first try the tiling-material option listed there: it would cost no triangles if it works.
>
> Done for this session when your tier's first-wave sharks are approved and each is recorded with check_models.py --approve. Mark them as built on the size-tiers page, then stop: the next tier gets a new session from this brief.

## 5. Other release creatures

> Use the stud-model skill to make the rest of the release food chain on wiki/systems/food-chain.md in the advanced stud style: a shrimp swarm, a squid that escapes in an ink cloud, a giant squid that fights back, a jellyfish that stings and glows in the deep, and an orca, which hunts L and XL sharks in pods. Ground rules: load the skill and read SKILL.md, references/style.md, references/creatures.md, references/toolkit.md, references/rig-and-export.md and art/models/lemon-shark/feedback.md first; the lemon shark (v7) is the approved reference look. Other sessions share this folder: touch only your own art/models/<name>/ folders, extend studkit only by adding, run check_models.py after any studkit change, log comments in each model's feedback.md, add your rows to art/PROVENANCE.md, and don't commit or switch branches. Ask before downloading reference photos. Nothing from Hungry Shark. Send sheets with SendUserFile and make closing messages stand alone (the user may be on Remote Control).
>
> Build each one as an NPC: CLASS = "npc" (600 triangles, 256² map), EXPORTS = [dict(suffix="_rigid")], with tints for colour variants from the fish session's tint support. Agree sizes next to the 7.9-stud starter shark with the user, and add them to food-chain.md. Notes:
> - The shrimp swarm is eaten in bites, so it can be one cheap entity that looks like a cloud of tiny shrimp.
> - Squid and giant squid need tentacles that bend: a few bones each, shown in POSE_TESTS.
> - The jellyfish glows. Keep it one mesh with one material, as SKILL.md requires, and make the glow an emissive mask on that mesh (the rendering page allows emissive masks for bioluminescence) rather than a second Neon part.
> - The orca is an AI hunter. Style.md reserves all-dark "doll's eyes" for AI hunters, so players learn that dead eyes mean danger.
>
> Add what you learn to the "Other release creatures" section of creatures.md.
>
> Done when the user approves each creature and each is recorded with check_models.py --approve.
