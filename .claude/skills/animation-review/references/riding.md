# Riding references

How real riders sit and move, how games seat riders, and the developer's R6 rules. Use it to judge a rider's pose and to pick a pose for a new shark. The rider code is `src/shared/Ride/` (wiki/systems/riders.md); its constants are named in the brackets.

## Real riders

**Motorbike cornering.** Riders lean the upper body to the inside of a turn, the inside shoulder low and forward, eyes through the curve. They hang off the inside more as the corner gets faster: just enough for the speed, a little at street pace, hips off the seat at racing pace. The head goes lowest on the exit. A rider who slides the hips over but keeps the head and shoulders high looks wrong. In the rider: the balance lean into turns (`BALANCE`), the head looking through the turn (`TURN_LOOK`), and the pelvis hanging off by how hard the turn is (`HANG_OFF`).
Sources: [Riding in the Zone](https://www.ridinginthezone.com/body-position-tips-2/), [Visordown](https://www.visordown.com/features/advanced-riding/hang-tight-how-hang-motorcycle-correctly-and-safely), [bikesales](https://www.bikesales.com.au/editorial/details/riding-techniques-body-position-no-3-13001/).

**Jockeys.** At a gallop a jockey crouches forward, up off the saddle (the "martini glass"), and lets the legs absorb the horse's rise and fall of about 6 cm a stride, so the body stays level. A rider sitting upright rises and falls with every stride. The crouch made race times 5–7% faster after Tod Sloan brought it in around 1898. In the rider: the crouch at speed (`CROUCH_PITCH`, `CROUCH_BOOST`) lifts the pelvis off the seat (`CROUCH_LIFT`), and the head stays level (`HEAD_LEVEL`).
Sources: [Scientific American on Pfau et al. 2009](https://www.scientificamerican.com/blog/news-blog/secret-of-jockeys-strange-posture-r-2009-07-16/), [The Naked Scientists](https://www.thenakedscientists.com/node/172263).

**Bareback.** The rider sits tall over the horse's centre of balance just behind the withers, legs hanging long with thighs and calves against the sides, and grabs the mane when insecure. Leaning forward and gripping with the knees pushes a rider forward over the neck. In the rider: the seat behind the head on the shark's shoulders (`SEAT_SHOULDER`), the legs down the sides, and the hands on the shark's head like a mane.
Sources: [Horse Illustrated](https://www.horseillustrated.com/young-rider-bareback-riding/), [Equisearch](https://equisearch.com/articles/bareback070100b-16934/).

**Bull riding.** Riders lean back as the animal surges forward, shift opposite to sideways lunges, keep hips and knees bent to absorb, and use the free arm as a counterweight. These sources are weak: mechanical-bull guides, nothing from rodeo coaching. In the rider: the jolts against sudden pushes (`JOLT`) and the free arm up in the air (`RODEO_IN`).
Source: [mechanical-bull tips](https://services.flexco.com/tag/mechanical-bull-riding).

## Ways of sitting, by body

| Pose | When | How |
|---|---|---|
| `astride` | the legs can go down the sides within 45° of straight down | the classic straddle, legs wrapped round, hands ahead on the head |
| `forward` | a back too broad to straddle (great white, whale shark, megalodon) | sitting with the legs out in front and the hands between them (the developer's suggestion; Roblox's own R6 sit) |
| `prone` | flat or eel-like bodies (angel shark, wobbegong, frilled shark) | lying on its stomach along the back, legs stretched out behind, hands either side of the head, head up (the developer's suggestion; like a bodyboard or sled) |
| `kneel` | R15 only, chosen per species | kneeling on the back, sitting on its heels |

RiderBody picks `astride` or `forward` from the legs and the back; `RiderConfig.SPECIES` picks any pose for a species. Never splay the legs sideways to make a straddle fit: that's the splits.

## How games seat riders

- **Red Dead Redemption 2.** The best-documented rider: one layer of the horse's locomotion, its bob tagged to the hooves' rhythm, with Euphoria physics only when control is lost (thrown, dragged). Here the rider rides the drawn swimming body, so its sway follows the tail beat by itself.
- **World of Warcraft.** Blizzard resized mounts for tauren and gnomes in 2019 so riders reach the reins. Players complain about being shrunk, wide anti-clipping stances, riders bobbing like corks, and Skyriding riders swaying as if about to fall off.
- **Roblox.** A Seat welds any avatar 2 studs up whatever its size, and a sit animation's baked-in root motion doesn't scale. Adopt Me!'s programmer hit that with half-size babies in 2018, and Roblox staff's fix was to compute the offset in code from each avatar's rig. That's what RiderBody does.
- **Swimming mounts.** Either astride (ARK's Megalodon) or holding on and towed (fin-grabbing in ABZÛ and Endless Ocean).

## The developer's R6 rules

- Animators pose R6 limbs like a body's lower arms and lower legs, not its upper arms and thighs, with exceptions (the developer, 2026-11-08). The SMASH retargeting handoff does the same: R6 arms follow elbow-to-wrist and legs knee-to-ankle. In the rider, each R6 arm is aimed as the forearm of an arm reaching its grip, and each leg as a shin hanging down the side.
- The exceptions are limbs in line: an arm raised straight overhead, a leg kicked straight out. There the forearm and the whole arm point the same way.
- R6's hips pivot at the torso's bottom outer corners, so a leg swung out turns about its outer edge, and the torso, not the hips, sits on the back.

### What the developer's own R6 animations do

On 2026-11-08 the 234 R6 animations the developer marked as favourites in their SMASH motion viewer (export `KBS-TorsoTest-workspace.json`) were resolved through the viewer's merged catalogs (all 234; one duplicate alias), evaluated through its own `pose-core.js` with their saved settings (79 have them), and measured. Renders of key frames and of the nearest analogues to riding are in [r6-study/](r6-study/). The measured conventions:

- **Lower segment, always.** Arms follow elbow to wrist and legs knee to ankle, within 1° in 99.9% of 44,934 frames: no exception for raised arms, straight legs or kicks. Below 10° of bend the block also matches the whole limb.
- **The far end is the contact.** The block's far face's middle sits on the virtual wrist or ankle. The elbow lies on the block's axis about 0.9 stud up, the knee 0.99, so the block runs about a stud past the joint. Their chains are arm 1.11 + 0.88 and leg 1.03 + 0.99 studs.
- **The top floats.** How far the arm's top misses the virtual shoulder (±1.5, +1, 0) grows with the bend: 0.20 stud straight, 0.84 at 30–60°, 1.30 at 60–90°, 1.69 at 90–120°, 1.96 past 120°. Straight punches attach exactly; guards float 1.3–1.7. Transform translations run 0.55 / 1.12 / 1.67 studs (p5 / p50 / p95) for arms and 0.24 / 0.85 / 1.77 for legs.
- **A fit pass keeps limbs near the torso.** Arms only: a clip's mean surface gap stays under 0.3 (median 0.25), and a downward arm's top stays within about 0.2 of the torso's top, moving arms a median 0.18 stud, mostly down and in. Legs usually sink slightly into the torso (surface gap median −0.15) and that's accepted. Moves that would push into the torso are stopped.
- **Directions.** Forearms sit horizontal at the median (90° from hanging, IQR 63–107), rolled 51° inward; shins hang 30° from straight down (IQR 21–43), down, back and out, rolled 11° outward. The torso sits 0.34 below standing, leans 5.6° forward at the median and is turned 40° from the root (a bladed stance); the head pitches 18° down.
- **Their native R6 files** keep limbs closer to their sockets than their retargets: arm translation 0.50 against 1.14, leg 0.38 against 0.88.
- **The developer's edits.** In all 79 saved settings the arms stay on forearm mode; legs are released in 31 (all hand strikes); 62 lock horizontal travel; 43 extend reach (×1.4–2.0) on striking limbs; ends ease back to neutral over a median 0.85 s.

For riders the study's advice, partly inferred from the nearest frames: hands holding the head with the forearm about 60° from hanging and the elbow bent about 44° (the KneeStrike clinch); shin blocks hanging near-vertical just outside the flank, which stays attached only on backs up to about 2 studs wide for a 5-stud avatar, so seat R6 riders astride where the back is narrow; legs out in front at about 59° from hanging with the top sinking a little into the torso; lying prone at 80–90° with the arms forward and the head up 60–70° (no favourite does that); and in a barrel roll leaning 35–45° with the forearms about 70°. The rider follows the measured conventions (`R6_ARM_UPPER`, `R6_LEG_UPPER`, `R6_ARM_GAP`, `R6_LEG_GAP`, `R6_TOP_GRAZE`; wiki/systems/riders.md, R6); the rolls aren't applied yet.
