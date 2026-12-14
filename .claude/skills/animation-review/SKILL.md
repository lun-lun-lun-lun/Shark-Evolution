---
name: animation-review
description: Makes sure Shark Evolution's animations actually look good before calling them done. It freezes key moments, offline in the ree emulator or in Roblox Studio, and shoots each from several angles (HUD hidden, plus the real chase camera at phone size), stitches contact sheets and slow-motion filmstrips, and reviews them against a game-animation checklist (contacts and clipping, silhouettes, timing and follow-through, reactions in proportion to speed, turns, spins and impacts, fit on every rig and shark, readability on a phone), then fixes and re-checks. Use it whenever an animation, pose, rider, swim, move, reaction, IK or procedural motion is added or changed, when the user says motion "looks off", stiff, floaty, glitchy, clipping or "doing the splits", asks to "check from multiple angles" or whether animations look good, or before reporting animation work as finished, even if they don't mention screenshots or this skill.
---

# Animation review

Specs prove the numbers; only eyes prove the look. A rider can pass every spec and still sit like a mannequin, a leg can clip through a shark that the spec's cross-section misses, and a pose that reads at full screen can vanish on a phone. The developer judges motion by feel and has asked, more than once, for animation to be checked from multiple angles before it's called done. So every animation change ends with this loop, and the sheets go to the developer with the report.

## The loop

1. **Say what should read.** For each moment you'll check, write one line of intent first: "on a boost the rider lags back, then crouches like a jockey", "on a wide back it sits with its legs out and its hands between them". Judging against an intent is what turns screenshots into a review.
2. **Capture** the moments, rigs and sharks the change touches (below).
3. **Review** the sheets against [references/checklist.md](references/checklist.md). Open single frames at full size wherever contacts matter: contact sheets are too small to see a hand off its grip.
4. **Fix** in code or config. Prefer the config module's named constants; when a review finds a rule that numbers can hold (no splits, legs clear of the body), add a Lune spec for it too, so it can't come back.
5. **Re-capture** the same moments under a new run name and compare old and new sheets side by side.
6. **Report** with the sheets: send the ones that show the change (SendUserFile), say what you judged and what you changed, and name anything you couldn't check (a phone, another avatar).

## Capturing

Capture offline first. It needs no Studio, runs the code on disk as it is, takes 2 to 3 minutes for two rigs and four moments, and comes out the same every time:

```bash
python tools/offline.py .claude/skills/animation-review/scripts/capture.py --shots --map --name <run>
```

The game plays in the ree emulator on the saved test tank with the map's own water, the session is recorded, and ror draws every shot afterwards through the camera this script set (`wiki/systems/offline-tools.md`, The animation review offline). The same options apply. What it shows is the game's own meshes, poses and sea, with the developer's own avatar riding and, in the phone view, the game's HUD as an iPhone 14 lays it out. What to know about it:

- **The avatar** is one Studio built once and `tools/avatar_pull.py` kept (`SE_STUDIO_NAME=Test1 python tools/avatar_pull.py` after the developer changes their look). `--avatar dummy` rides Roblox's default avatar in yellow, blue and green, which reads limbs apart best and is the same for everybody; `--avatar block` is plain blocks. What Roblox won't let Studio open isn't there: the developer's pants (bare legs), and the R15 head is Roblox's classic one.
- **Colour and light under water aren't Studio's.** Set side by side (2026-11-10), ror's picture is paler and bluer there, sand near white, the shark's back olive, and the water's underside has no ripple. Above the water the two agree closely. Judge poses, contacts, silhouettes and framing offline; judge colour in Studio.
- **The phone view's HUD** is the real layout for that phone with stand-in numbers in it, not the session's own. In Studio the phone view is the window scaled down, PC layout and dev panels included.
- **Physics isn't Studio's.** Nothing collides with a rider offline. A rider shoving its own shark about passed every offline check and showed in the first Studio sheet (`wiki/systems/riders.md`, History, 2026-11-10).
- If a still says things are missing, read them from Studio once: `SE_STUDIO_NAME=Test1 python tools/asset_pull.py .cache/rec/capture/scene.rbxm`.

Then capture in Studio for what offline can't show, before reporting rider work as finished, and set the two side by side: `python .claude/skills/animation-review/scripts/compare.py <studio run> <offline run>` writes one sheet a moment, Studio's shots over the offline ones, into `tools/shots/review/<first>-vs-<second>/`. A moment that differs in where things are, not only in colour, is a finding. The game must be in the open Studio place first. Test1 is the main place: check it's in edit mode (`python prototypes/map/tools/studio.py state`), install the current scripts with `python prototypes/map/tools/game_scripts.py`, then:

```bash
SE_STUDIO_NAME=Test1 python .claude/skills/animation-review/scripts/capture.py --name <run>
```

| Option | Default | |
|---|---|---|
| `--moments` | all: `idle swim boost turn roll bite cheer hurt impact air spin` | frozen multi-angle sheets (`spin`: a leap with the stick held, the spin winding up into a wheel) |
| `--strips` | `roll,impact` | slow-motion filmstrips (20% speed, from the left) of `roll bite cheer hurt impact` |
| `--angles` | `left right front back top close` (also `low`) | camera angles, level with the horizon, framed on the rider |
| `--rigs` | the developer's own avatar | `R6,R15` reviews both on the same avatar |
| `--species` | whatever spawns | any player shark, e.g. `lemon-shark,great-white,whale-shark` |
| `--poses` | each shark's own | `astride,forward,kneel,prone` forces each pose in turn |
| `--no-phone` | | skips the chase camera at phone size |

It plays the place, hides the HUD, and for each moment starts from the same spot in the test tank's pit (600 studs of water, so no seabed in the way), sets the moment up, freezes every drawn shark and rider, shoots the game's own camera first (scaled to a phone's 390-point height), then each angle, unfreezes and moves on. Output goes to `tools/shots/review/<run>/`: `<shark>_<rig>[_<pose>]_<moment>_sheet.png`, the single frames beside them, `*_strip.png`, and an `index.md` listing them all with any script errors. It always stops play, even after an error. A full run takes about a minute per rig per shark; narrow it with the options.

`scripts/sheet.py` stitches any frames into a labelled grid (`sheet.grid`), a numbered filmstrip (`sheet.strip`) or a phone-size copy (`sheet.phone`), for comparisons the tool doesn't make, such as one angle across six sharks:

```bash
python -c "import sys; sys.path.insert(0, '.claude/skills/animation-review/scripts'); import sheet; sheet.grid('out.png', 'title', [('a.png', 'label'), ('b.png', 'label')], columns=4, width=480)"
```

### What it drives

Everything is Studio-only and set through attributes, because Studio's MCP can't require modules or fire remotes:

| Attribute | On | Does |
|---|---|---|
| `DevFreezeLooks` | Workspace | holds every drawn shark and rider still (SharkLooks skips its frame) |
| `DevLookTimeScale` | Workspace | slows drawn sharks and riders, e.g. 0.2 |
| `DevRiderRig` | Workspace (server) | rebuilds every rider as `R6` or `R15` |
| `DevRiderPose` | Workspace (client) | seats every rider `astride`, `forward`, `kneel` or `prone` |
| `DevSharkSpecies` | the player (server) | swaps your shark for that species at its built length |
| `DevPlayMove` | the player | plays a move (`roll`, `bite#2` to repeat) on your shark |
| `DevRiderEvent` | the player | `cheer`, `hurt` or `impact` on your rider |
| `DevTeleportCommand` | the player | moves your shark (a CFrame) |

A new animation system should add hooks like these so it can be frozen, slowed and triggered for review. Input itself goes in through the game's InputActions (`tools/playtest.py`'s Driver: `move`, `boost`, `look`).

## What to capture for which change

| Change | Moments | Rigs and sharks |
|---|---|---|
| Rider pose or seat | `idle swim boost turn` | `R6,R15`; a narrow, a wide, a giant, a flat and an eel-like shark: `lemon-shark,great-white,whale-shark,angel-shark,frilled-shark` |
| Rider reactions | `boost turn roll impact hurt air cheer`, strips `roll,impact` | both rigs, the starter and one big shark |
| A new riding pose | `idle turn` with `--poses <it>` | both rigs on the sharks it's meant for, and one it isn't |
| Swimming body or a shark move | the move's moment, strip of the move | the starter, a lamnid, a giant |
| Faces | `idle bite boost` with `--angles close,front` | two or three species |

Size matters as much as species: riders and moves change with the shark's length, so for growth changes capture one species at its built length and again after `DevSharkLength` (the player's attribute, on the server) makes it bigger.

## Reading the sheets

- **One angle lies.** A leg that looks fine from behind can be inside the body from the side; a lean that reads from the side can be invisible from behind, where players watch. Check every angle before passing a moment.
- **Frozen frames are honest about contacts, strips about motion.** Use the sheets for where things are and the strips for how they move: even spacing, eases in and out, follow-through, and no frame where a limb jumps.
- **Look at the phone view last and hardest.** It's what players see. If the pose doesn't read there, exaggerate it. Smash Bros shakes its fighters harder the further the camera is.
- **Compare across rigs and sizes, not just within one.** The developer plays both R6 and R15, and so does every player.

## Gotchas

- Play mode ends when the tool's Studio connection closes, and the tool always stops play itself. If a run is killed mid-way, check `state` and stop play before installing anything.
- The developer may be working in the same Studio window. Check its state first, never save or publish the place, and say what you ran.
- Freezing stops the drawn shark, not physics: the shark's physics body keeps moving under a frozen look, so long freezes drift. The tool teleports back to its spot before every moment, shoots the game's own camera first (it follows the body), and holds the angle cameras to the heading the shark had at the freeze (Workspace's `ReviewLook`). Until 2026-11-10 none of the three held: the teleport only worked the first time, the phone view of a moving moment had left the shark behind, and the angles swung round it in a turn. Sheets from before that date are suspect for any moment that moves.
- Offline, a shot is the last frame drawn before the call.
- The `air` moment is a real leap (camera pitched up, boost held, frozen 0.2 s after the shark leaves the water), and the camera is levelled again after it. Until 2026-11-10 it put the shark above the sea with a teleport, which the swim step pulls straight down to the surface: every air sheet from before that date, Studio's too, shows a landing, not a leap.
- Screenshots take 0.2–0.4 s each, so filmstrips need the time scale: real-time strips catch three frames of a 0.7 s move.
- The level cameras follow the shark's heading but not its pitch or roll, so a diving or rolling shark shows tilted against the horizon. That's intended: it shows the lean.
- R6 limbs are posed like a body's forearms and shins, not its upper arms and thighs (the developer's rule; see the riding reference). A review that finds an R6 limb aimed like a thigh has found a bug.

## References

- [references/checklist.md](references/checklist.md): what to look for, with the reasons and numbers behind each item. Read it before every review.
- [references/riding.md](references/riding.md): how real riders sit and move (motorbikes, jockeys, bareback, bull riding), how shipped games and Roblox seat riders, and the developer's R6 rules. Read it for rider work.
- `reports/Avatar riders and game animation.md`: the research behind both, with sources.
