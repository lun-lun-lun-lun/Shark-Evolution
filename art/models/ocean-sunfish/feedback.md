# Ocean sunfish: feedback log

The user's comments on this model, newest first, and what each one changed. The table layout follows `art/models/lemon-shark/feedback.md`.

| Date | What the user said | Change |
|---|---|---|
| 2026-10-31 | "Continue with each model. I'll manually inform you if I want something paused or changed." | **v1, sent and not yet reviewed.** A stud-style ocean sunfish, built from the species' general shape with no references downloaded. It's 5.4 studs long and 6.7 tall (proposed), with 548 triangles.<br>**Design:**<br>- a tall, flattened disc with very tall dorsal and anal fins set far back;<br>- a frilly rudder (clavus) instead of a tail, a small beak mouth and a round eye.<br>**Rig:** the two fins scull on their own bones.<br>**Stud tiles:** this is the first model with shared stud tiles (`STUD_TILES`). It's too big for fixed-size studs in a 256² map, so its plates show patches of 3 studded tiles per part, at the lemon shark's stud size. That gives about 300 studs, so it reads big.<br>**Fixed before sending:**<br>- Stretching each tile corner to corner squashed studs into bars, so plates now show a true-scale patch of a tile.<br>- 6 tiled parts with 4 variants each pushed the studs under the 4.5 px floor. It's now 4 parts with 3 variants.<br>**Approval:** recorded in `approved.json` as a baseline; the user hasn't reviewed it yet. |
