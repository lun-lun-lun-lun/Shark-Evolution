---
name: stud-model
description: Builds and revises 3D models for Shark Evolution in the project's "advanced stud" art style, from player sharks and monsters on every size tier to fish and their colour variants, pufferfish, crabs, squid, jellyfish, other sea creatures, gear for avatars, boats, submarines, aircraft, ships, mythic giants, planets and props. A Python recipe drives headless Blender to make a faceted, skinned mesh with a posable rig, bake one colour map with classic Roblox stamps (studs, inlets, Weld X marks), export Roblox-ready FBX files (plus a bone-free one for pooled NPCs), and render sheets that put each reference image next to the model in the same pose. Use it whenever the user asks for a new model, creature, shark, size tier, fish, crab, pufferfish, vehicle, boss or prop, wants a model to bend, swim, walk, puff up or be posed, shares reference images for a model, or comments on a model render, even if they don't mention Blender, studs or this skill.
---

# Stud model

One recipe file becomes one finished model. `scripts/build.py` runs inside headless Blender and turns `art/models/<name>/recipe.py` into these files in `art/models/<name>/build/`:

| File | What it's for |
|---|---|
| `<name>.fbx` | Import into Roblox Studio: mesh, bones, weights, embedded colour map |
| `<name>_rigid.fbx` | NPCs only: the same mesh and colour map with no bones, for the anchored pool |
| `<name>.blend` | Open in Blender to inspect or pose by hand |
| `<name>_color.png` | The baked colour map |
| `<name>_tint.png` | With `TINT_PARTS`: the tint-ready map for colour variants (SurfaceAppearance, AlphaMode TintMask) |
| `<name>_glow.png` | With `GLOW_PARTS`: the emissive mask for glowing parts |
| `<name>_metal.png`, `<name>_rough.png` | With a metal tint (golden prey): metalness and roughness maps for that variant's SurfaceAppearance |
| `<name>_metalness.png`, `<name>_roughness.png` | With `MATERIALS`: each part's surface (paint, glass, chrome, rubber, wet skin…) as the SurfaceAppearance's MetalnessMap and RoughnessMap |
| `<name>_glass.fbx` | With `GLASS_PARTS`: the see-through parts (canopies, domes, lenses) as their own mesh, a transparent Glass MeshPart in the game |
| `<name>_parts.fbx` | With `INSIDES`: the model cut into chunks that come away in a bite, over its skeleton: one skinned mesh, drawn only while it's bitten ([sections-and-skeletons](../../../wiki/systems/sections-and-skeletons.md)). **Don't import it without the developer's yes: an earlier version got their Roblox account banned** ([Uploading to Roblox](../../../AGENTS.md#uploading-to-roblox)) |
| `<name>_parts_color.png`, `<name>_parts.json` | Its colour map (the model's map with a band of skeleton and flesh below it), and its chunks' numbers for `tools/make_sections.py` |
| `parts.png` | With `INSIDES`: intact, exploded, one big bite, half gone, bare, and bare from the other side |
| `variants.png` | With `TINTS`: the model in each colour variant |
| `compare-1.png`, `compare-2.png`, … | Each reference image above the model in the same pose, three per sheet |
| `poses.png` | Bend and pose test of the rig |
| `details.png` | Close-ups for judging the stamps, plates and face |
| `expressions.png` | Face close-ups for each emote: gaze, blink, happy, angry, sleepy, surprised, wink |
| `readability.png` | Hero shot, silhouettes, and the model at phone-screen sizes (48 and 96 px wide) |
| `report.json` | Triangle, bone and influence counts, texel density, pass/fail checks and a fingerprint of the exported model |

The model's folder also holds `feedback.md`, the user's comments on it, and, once the user approves a version, `approved.json` (see "Approval").

Everything is generated, so a change is a diff to the recipe and every build can be repeated. The user judges the model from the sheets, not from Blender, so the sheets are the real deliverable. Look at them yourself before you send them.

## Before you start

- Read [references/style.md](references/style.md) for the look and the reasons behind each rule, and [references/rig-and-export.md](references/rig-and-export.md) for the bone layout and Roblox's limits.
- Read [references/creatures.md](references/creatures.md) for what changes by kind of creature: class and budgets, scale, colour variants, rig and face for player sharks, fish, pufferfish and crabs.
- Read [references/toolkit.md](references/toolkit.md) for the recipe API. For a new creature, copy the closest existing recipe. A new tier shark is built with `studkit.shark` on a body of its own, not copied from the lemon shark (creatures.md, "Building a tier shark"), and gets a personality of its own from the real animal, shown through its face, teeth, mouth and silhouette (style.md and creatures.md, "Personality"). Its outline and fins are an exaggerated take on the species (style.md, "Silhouettes"), and its eyes and brows are its own (style.md, "Eyes by shark"). `art/models/lemon-shark/recipe.py` is the reference model: the user called its v6 "everything I want in a model" and approved v7 with "Its good now" (both 2026-10-30), so match its style (studs, plates, faces) unless told otherwise, but not its shape.
- Read the model's `feedback.md` if it exists, and `art/models/lemon-shark/feedback.md`: together they record what the user has already asked for, so earlier corrections don't come back.
- The evidence behind the face, colour, size tier and rarity rules is the research report [reports/Shark character design appeal.md](../../../reports/Shark%20character%20design%20appeal.md). Read it before designing a new species or size tier.

## Reference images

References are for anatomy, proportions, pose range and readability at phone size. Don't reproduce a specific existing character: its face and expression, signature markings, exact colour combination or name. This matters twice over for Hungry Shark Evolution and Hungry Shark World, which decision D14 rules out because the game's working title is already close to them. Base the colours on the real species, design an original face, and tell the user what you changed and why.

Save references as `art/models/<name>/refs/ref-01.png`, `ref-02.png`, … in the order the user gave them. The folder is git-ignored because they are third-party screenshots. Prefer photos of the real animal and our own thumbnails as references. Matching another game's screenshots pose by pose pulls a model toward a copy, so when that's all you have, say so. Downloading photos needs the user's go-ahead first: say which files, from where, and how big. Wikimedia Commons worked well for the lemon shark. Record every asset's sources in `art/PROVENANCE.md`.

## Workflow

1. Copy the references, then write or edit the recipe: geometry in `build(mb)`, `BONES`, `PALETTE`, `STAMPS`, and one `VIEWS` entry per reference whose pose matches that image.
2. Build (about a minute with renders):

   ```bash
   "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup --python .claude/skills/stud-model/scripts/build.py -- art/models/<name>/recipe.py
   ```

   `--no-render` gives a quick geometry and texture check. `--views 2,5` re-renders only those views.

   Faster still, with no Blender, for a big tiled model:
   - `scripts/estimate.py <name>` prints the triangles and smallest stud the build will report. `--scale`, `--tile` and `--variants` try other settings without editing the recipe.
   - `scripts/stretch.py <name>` shows where plates bigger than their tile stretch its studs.
3. Read `report.json`. Fix every failed check before going further. After changing anything in the export, also run `scripts/verify_fbx.py` on the FBX (see toolkit.md).
4. Look at every sheet with the Read tool, and crop in closer where a joint or the face is small. Fix anything plainly wrong before showing anyone:
   - a fin through the body
   - a gap where a fin meets the body (check the tail fork)
   - a part hovering in front of another, such as a lid in front of an eye
   - a stamp across a seam
   - a pose that doesn't match its reference
   - a face turned inside out. Roblox draws only a face's front, but the renders draw both sides, so no sheet shows one. The build's winding check catches faces turned against their neighbours (2026-10-31: a scan found 12 models with them); a lone wall facing the wrong way, it can't.

   For a player shark, also run `scripts/lineup.py` with the sharks of its tier: tier-mates must differ by outline, not only by colour (creatures.md, "Player sharks"). To compare sizes across tiers, `scripts/true_size.py` lines up hero poses at their true relative size.

   Compare proportions against the references, not against your memory of the species. Run the readability tests in style.md on `readability.png`: the signature must read at 48 px and from the follow camera, and in greyscale the eye must be the highest-contrast spot.
5. Send the sheets that changed with SendUserFile: compare, poses, details, expressions, readability. Say what changed since the last version and ask for comments by number ("REF 3 / MODEL 3").
6. Handle every comment in three places, because the next model must not repeat the mistake:
   - **The recipe:** the fix for this model.
   - **The general rule:** if the cause isn't specific to this model, write the rule into `style.md` (looks), `creatures.md` (one kind of creature), `rig-and-export.md` (bones and export) or `toolkit.md` plus studkit code (how to build it), dated, with the user's words. For example, after "the eyelid looks like it's floating", lids became `geo.eyelid` and style.md gained "lids are part of the eye".
   - **`art/models/<name>/feedback.md`:** what the user said and what changed where, newest first. Copy the table layout from the lemon shark's.

   Then rebuild and resend.
7. When the user approves a version, record it (see "Approval").

The user may have Blender open. Don't try to drive their Blender window. Build headless, and tell them that File → Revert reloads the rebuilt `.blend`.

## Approval

When the user approves a model ("looks good", "it's done"), record that version:

```bash
python .claude/skills/stud-model/scripts/check_models.py --approve <name> --note "v3: <the user's words>"
```

This writes `art/models/<name>/approved.json` with a fingerprint of the mesh, weights, UVs, rig and colour map. From then on, `check_models.py` with no options rebuilds every approved model and reports any that changed. Run it after every change to studkit, so a toolkit change made for one creature can't quietly alter a model the user has already signed off. If the user later asks for changes to an approved model, make them, then approve the new version.

## Working alongside other sessions

Several sessions may use this skill at once, one per creature (fish, crabs, pufferfish, shark tiers), in the same folder. To keep out of each other's way:

- **Stay in your model's folder.** A session owns `art/models/<name>/`: recipe, refs, build and feedback.md. Never edit another model's files.
- **studkit: add, don't change.** New behaviour goes in a new function or behind a new parameter whose default keeps today's output. Then run `check_models.py` (toolkit.md, "Extending studkit").
- **Shared docs:** write what you learn about your creature in its section of creatures.md. Edit style.md, toolkit.md and rig-and-export.md only for rules that really are general, and re-read a file just before editing it, since another session may have changed it.
- **Provenance:** add your model's row to `art/PROVENANCE.md`, and nothing else in it.
- Don't commit or switch branches unless the user asks.

## Limits, and why they exist

- **One mesh, one material, one colour map per model.** Each shark is one skinned MeshPart. Every extra part or material is another draw call on a phone ([D9](../../../wiki/decisions.md#d9-fish-and-shark-rendering)).
- **Colour map 512² for player sharks, 256² for NPCs** such as fish ([rendering](../../../wiki/systems/rendering.md)). Texture memory, not file size, is what crashes 2–3 GB phones. The classes added on 2026-10-31 follow the same logic by how many share a screen: 256² for props and projectiles, 512² for vehicles, 1,024² for a boss that is one of only one or two in view (creatures.md, "Classes").
- **Triangles: at most 5,000 on a player shark and 600 on an NPC** (400 on a projectile, 1,500 on a prop, 5,000 on a vehicle, 10,000 on a boss). Roblox allows 20,000 per mesh, but 20 sharks and hundreds of fish share one phone. The recipe's `CLASS` sets both budgets, and the build fails above them. The shark cap was 3,000 until the user asked to raise it (2026-10-31: "see if the limit can be upped"): 20 sharks at 5,000 is 100,000 triangles, a tenth of Roblox's example budget of 1 million for a baseline device, and a shark's draw calls and mesh memory don't grow with its triangles. Confirm it on a real phone in the first 20-shark test ([testing-and-performance](../../../wiki/systems/testing-and-performance.md)).
- **NPCs ship a bone-free copy too.** Skinned meshes appear not to instance, so only the 20–30 nearest fish are skinned ([D9](../../../wiki/decisions.md#d9-fish-and-shark-rendering)); the rest use `<name>_rigid.fbx`.
- **Colour variants are tints of one colour map**, not extra textures (D9; creatures.md).
- **At most 4 bone influences per vertex. The Root bone sits at the origin with no weights. Bones and objects keep scale 1 and rotation 0.** These are Roblox's mesh rules, and the build checks them.
- **Bake the bevel shading and stamps into the colour map.** The game won't use Future lighting, and phones below graphics level 4 drop shadows, so lighting alone won't show the detail.
- **Studs and inlets are Roblox's official surface textures**, stamped from `art/roblox/surfaces.png` (user, 2026-11-01). Never draw a stud of your own. If the file is missing, or `scripts/roblox_surfaces.py --check` says the installed client's texture has changed, rerun `scripts/roblox_surfaces.py` (toolkit.md, Stamps).
- **People are avatars.** Never model a person: model the gear, seats and decks around them, and show them in the renders with `studkit.standin` figures in `preview()` (toolkit.md), which never export.
- **Studs keep one size on every model** (user, 2026-10-30). Stamps are sized in studs at the model's base size and would grow if the game scaled the mesh, so build each model at its size in the game (the game scales only growing sharks and small fish, by the user's choice). Bigger models need more pixels for the same studs; the build fails when studs drop below 4.5 px, and big sharks get them from shared stud tiles instead. A tiled plate bigger than its tile stretches the tile's studs, so every plate is cut to tile size (`scripts/stretch.py` checks). See "Scale" in style.md, and creatures.md for each tier's sizes and tiles. Giants past XXL can't hold studs of that size inside any budget; they use macro studs, a proposed exception waiting for the user's go-ahead (style.md, "Giants past XXL").

## When the toolkit doesn't fit

Extend studkit instead of editing the mesh by hand in Blender. A scripted change survives the next rebuild; a manual one is lost. Add the primitive or stamp to `scripts/studkit/`, document it in `toolkit.md`, and use it from the recipe.
