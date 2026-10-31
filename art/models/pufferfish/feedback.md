# Pufferfish: feedback log

The user's comments on this model, newest first, and what each one changed. The table layout follows `art/models/lemon-shark/feedback.md`.

| Date | What the user said | Change |
|---|---|---|
| 2026-10-31 | "Continue with each model. I'll manually inform you if I want something paused or changed." | **v1, sent and not yet reviewed.** The hazard that puffs up when chased and hurts sharks below L: a stud-style pufferfish, built from the fish's general shape with no references downloaded. It's 1.4 studs long calm (proposed), with 680 triangles.<br>**Puffing** (creatures.md, option 1):<br>- Six puff bones around the centre move outward with `"loc"` to balloon the body, since Roblox bones can't scale.<br>- The skin follows them at 75% and the spines at 100%, so the spines lie nearly flush when calm and stand out when puffed.<br>- The tail stays on its own bone.<br>**Hero shot:** the puffed state, since that's what players must read; it reads as a spiky ball at 48 px.<br>**Fixed before sending:** 27 spines came to 836 triangles, over the 700 budget, so it now has 14. `TRI_BUDGET` is 700 because it's a hazard, a few per area.<br>**Approval:** recorded in `approved.json` as a baseline; the user hasn't reviewed it yet. |
