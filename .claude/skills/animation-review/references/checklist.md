# Review checklist

What to look for in a contact sheet or filmstrip, and why. Most of it comes from `reports/Avatar riders and game animation.md` (sources there); the rest is what reviews of this game have caught. Go through it in order: the early items are the ones players notice first.

## 1. Contacts: does it touch what it should?

- **Seat.** The rider's crotch or belly is on the skin: no gap a camera can see under it from the side, no pelvis sunk into the back from the front. On a wide back the thighs may carry the weight instead (RiderBody's rise), which is fine if the thighs touch.
- **Hands.** Each hand is on its grip, on the skin, not hovering or buried. A hand that can't reach goes straight-armed towards its grip; that should be rare, and never at rest.
- **Feet and legs.** Legs hang against the flanks, not floating away from them and not through them.
- How: open the single `close`, `left` and `front` frames at full size. The sheet tiles are too small for a hand.

## 2. Clipping: is anything inside something else?

- Limbs inside the shark's body. Check `front` and `top`: a leg through the flank hides from the side.
- Limbs through the dorsal fin when the rider leans back, and through the pectoral fins when legs hang low.
- Limbs through each other: arms through thighs (sitting with legs out), a head through a raised arm.
- Faces and heads through the shark's head on big bites.
- A little clipping on stud-style facets is fine; a limb half inside the body isn't.

## 3. Pose and silhouette: does it read?

- **The splits.** Legs splayed out sideways to clear a wide back read as the splits (the developer, 2026-11-08), and World of Warcraft players mock the same wide-legged anti-clipping stance on mounts. Legs go down the sides, out in front, folded under or back along the body, never sideways out.
- **Silhouette.** Shrink the frame to a thumbnail: can you still tell sitting from lying, holding on from waving? Avoid limbs lined up with the body or each other; they vanish in silhouette.
- **R6 rules.** Each rigid R6 limb is posed like a body's forearm or shin, not its upper arm or thigh, with its far end on the hand or foot's contact and its top floating a little off the shoulder or hip, as the developer's own R6 animations do (measured in [riding.md](riding.md)). A limb straight in line, like an arm raised overhead, is the same either way. A block's top far off its socket (more than about a third of its length) reads as detached: seat that rider another way.
- **Scale.** The rider sits at about a third of the starter's length when seated, like the developer's sketch. Players hate being shrunk on mounts, so keep riders big enough to read on big sharks.

## 4. Motion: timing, spacing, follow-through

- **No pops.** In a filmstrip, no limb jumps between frames. A jump means a glitch: a reset, a flipped IK, a spring blowing up.
- **Eases.** Moves ease in and out; nothing starts or stops at full speed except an impact.
- **Follow-through and overlap.** The head lags the torso, the legs swing after the body, a jolt rings down rather than stopping dead.
- **Anticipation.** Kept short on anything the player triggers (a bite, a boost): respond on the first frame and put the weight after it, in the recovery.
- **Settling.** After a jolt the rider is back to its pose within about half a second at real speed, a second at most for big riders.

## 5. Reactions: in proportion, and the right way round

- **Speed.** Upright and relaxed when slow; leaning forward and crouched like a jockey when boosting.
- **Turns.** Leaning into the turn and looking through it, hanging off to the inside harder in a harder turn, as motorbike riders do. Swaying outward means the balance sign is wrong.
- **Spins and rolls.** Holding on tight; legs flung out a little by a fast tumble; dizzy for a moment afterwards. Not swaying as if about to fall off: players mock that.
- **Stops and impacts.** Thrown forward on a sudden stop and back as a boost kicks in, about twice as far for twice the push, never past the limits. A big knock flails the arms and the rider recovers.
- **Air.** A free arm up like a rodeo rider when nothing's spinning.
- **Bob.** Moving with the swimming stroke, not bobbing on its own. "Bobbing like a cork" is another thing players mock.
- How: capture a soft and a hard version of the same moment and compare. The rider specs (`tests/Rider.spec.luau`) hold the numbers; this checks they look right.

## 6. Life: does it look alive at rest?

- Breathing, glances, the odd look round. Nothing stays perfectly still for long.
- Variation without repetition: the same glance every two seconds reads as a loop.

## 7. Fit: every rig, every body, every shark

- **R6 and R15**, and R15 tall, short, wide and slender. Avatars can be anything from about 4 to 10 studs tall.
- **Sharks:** narrow (lemon), wide (great white), giant (whale shark, megalodon), flat (angel shark, wobbegong), eel-like (frilled shark), hammer-headed (great hammerhead). Each shark's pose should suit its body; RiderConfig.SPECIES picks one where the automatic choice doesn't.
- **Sizes:** the same shark small and grown.

## 8. On a phone

- Judge the `chase, at phone size` tile: it's 390 points tall, like an iPhone held sideways. If the rider's pose doesn't read there, exaggerate it.
- Nothing important hides behind the HUD: the rider sits below the middle of the screen, clear of the hotbar.
- A performance claim needs a phone measurement (AGENTS.md), not a review.

## When it's done

Every moment you captured passes 1 to 3 from every angle, the strips pass 4 and 5, and the phone view reads. Send the sheets that show the change, say what you checked, and name what you couldn't (a real phone, an avatar unlike the developer's).
