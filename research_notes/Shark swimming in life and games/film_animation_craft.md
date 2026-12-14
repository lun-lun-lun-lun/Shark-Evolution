# Film, animation and graphics craft: making sharks and fish swim convincingly

Compiled 2026-11-01 for Shark Evolution. Each finding has a label so documented practice stays separate from general advice:

- **[Studio]**: documented production practice (interviews, making-of reporting, supervisors' talks)
- **[Research]**: peer-reviewed graphics or robotics work
- **[Biology]**: measurements of real animals, included only where the film and graphics sources give no numbers
- **[Craft]**: codified animation principles
- **[Advice]**: tutorials and forum posts (general advice, low authority)
- **[Critic]**: reviews

Source wording is paraphrased, apart from one marked quote. Some pages blocked fetching and I saw them only as search-result summaries; those findings say "search summary only" and are less reliable.

## 1. Animation principles for swim cycles, and the mistakes that make swimming look wrong

### Takeaway
Animators build a swim from one side-to-side motion copied down the body, each segment a frame or two behind the one in front. That makes a wave that starts small near the head and grows toward the tail, while the head and the centre of mass swing slightly against it. Fins follow the body and only gesture when something physical drives them. The documented failures are:

- stiffness from poses that aren't offset
- loops with jerks or snap-backs
- big creatures that move too fast
- floating with no intent
- motion that is accurate but isn't what the audience expects

### Cited Findings
**Principles behind the swim**
- [Craft] Thomas and Johnston's principles (*The Illusion of Life*, 1981), as Wikipedia summarises them:
  - Follow-through: loosely attached parts keep moving after the body stops.
  - Overlapping action: different parts move at different rates.
  - Drag: parts take a few frames to catch up when the body starts to move.
  - Arcs: natural action follows arcs; mechanical action goes in straight lines.
  - Timing: the number of frames per action sets its speed and conveys weight.
  - Slow in and slow out: more frames go near the start and end of a move.
  - Exaggeration: needed because a perfect copy of reality looks static and dull, but it needs restraint.
  - Anticipation: prepares the audience for an action.

  — [Wikipedia: Twelve basic principles of animation](https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation)

**How a swim cycle is built (general advice)**
- [Advice] A Maya fish-swim tutorial (Alexander Williams, Animation Apprentice blog, May 2024) builds a 24-frame, one-second cycle in this order:
  1. Bend all five body controls about 15–17° to one side on frames 1 and 25, and the other way on frame 13.
  2. Set the curves to cycle and flatten the tangents.
  3. Shift each control's curve two frames later than the control above it, adjusting until the tail moves smoothly.
  4. Give the head the same side-to-side motion, offset by two frames.
  5. Give the centre-of-gravity control a sideways translation offset by four frames.
  6. Animate each pectoral fin like an oar that dips as it moves forward (to cut resistance), offset down its own chain.

  The author notes that the first pass, before the offsets, does not look natural. — [Animation Apprentice](https://animationapprentice.blogspot.com/2024/05/fish-swim-free-animation-tutorial.html)
- [Advice] Blender Artists forum thread:
  - Tail tips should trail the tail base and keep moving after the base has reversed.
  - The wave starts at the head with little amplitude and grows toward the tail.
  - One user's hand-posed bones looked stiff until timing and overlap were fixed; the rig was not the problem.
  - A wave modifier on the mesh passes at a distance or in a school, but gives less control.

  — [Blender Artists](https://blenderartists.org/t/any-tips-on-animating-a-fish-tail/504247) (search summary only)
- [Advice] A Polycount forum post says the usual way to animate a shark is to move the main controller and wave the tail with some overlap. — [Polycount](https://polycount.com/discussion/comment/2469697) (search snippet only)

**What Pixar's animators established on Finding Nemo**
- [Studio] Supervising animator Dylan Brown:
  - When a fish turns its head, its whole body may turn with it, unlike a human's.
  - Fish can cover about three feet almost instantly, so the team studied slow-motion video to get crisp timing.

  Supervising animator Alan Barillaro:
  - Without gravity, a gesturing character drifts more.
  - Many human gestures can be reduced to eye and face movements.

  — [Computer Graphics World, May 2003](https://www.cgw.com/Publications/CGW/2003/Volume-26-Issue-5-May-2003-/Cover-Story-Depth-Perception.aspx)
- [Studio] Brown also said:
  - Fin gestures were used sparingly, as body accents, and only when something physical drove them, because a big fin gesture would move the whole body, as it does for a diver.
  - The fish body is basically a head with a tube attached, so the silhouette carries most of the communication.

  — [AWN](https://www.awn.com/animationworld/finding-right-cg-water-and-fish-nemo)
- [Studio] Pixar's fin tools:
  - **Wigglet** (led by Stefan Gronsky) read how a fish moved from frame to frame and how it changed direction. That drove whichever fin deformers the animator switched on.
  - **The fin deformer package** was built on a series of rays that could be rippled. It was written twice so it could handle both rowing pectoral fins (clownfish) and flapping ones (blue tang).

  — [CGW, May 2003](https://www.cgw.com/Publications/CGW/2003/Volume-26-Issue-5-May-2003-/Cover-Story-Depth-Perception.aspx)

**Documented mistakes and their fixes**
- [Studio] Accurate but not believable: Brown first animated Dory with a real blue tang's swim, an up-and-down motion that rarely uses the tail. Executive producer John Lasseter questioned the missing tail motion. Brown added a tail wiggle because the accurate motion did not read as believable to audiences. — [AWN](https://www.awn.com/animationworld/finding-right-cg-water-and-fish-nemo)
- [Studio] Jerks and snap-backs in a loop: Disney's 1940 sweatbox notes on *Fantasia*'s Arabian Dance told the effects animator to take the jerks out of both ends of the seaweed's sway and to smooth a quick return in its action. — [Cartoon Brew, on John Canemaker's research](https://www.cartoonbrew.com/classic/john-canemaker-unlocks-the-secrets-of-fantasias-sweatbox-notes-109312.html)
- [Studio] Too fast for its size: Sue Rowe (VFX supervisor, Scanline VFX) on *Meg 2* (the one direct quote in these notes): "the biggest mistake is to make massive characters move too fast". Such creatures then look miniature. She compares them to whales, which stay slow even when breaching or turning. — [Art of VFX, Nov 2023](https://www.artofvfx.com/?p=44961)
- [Studio] Floating instead of swimming with intent: on *The Meg*, Rowe (then at Sony Pictures Imageworks, SPI) wanted the shark driven and purposeful rather than floating. The team added tail flicks and other motion so it travelled powerfully. — [fxguide, Aug 2018](https://www.fxguide.com/?p=243817)
- [Studio] Lifeless eye: Rowe gave the Meg a controllable eyebrow because it broke the perfectly circular outline of the eye. — [fxguide](https://www.fxguide.com/?p=243817)
- [Studio] Bad surface: Marcin Kolendo (Outpost VFX, *47 Meters Down*) says a CG shark with wrong skin shaders will never look good on screen, however strong the compositing. — [VFX Voice, Sept 2018](https://vfxvoice.com/?p=3023063)
- [Research] Tu and Terzopoulos argue that real fish motion is not entirely predictable. Their unscripted, perception-driven fish gain realism from that unpredictability. — [Tu & Terzopoulos 1994](https://www.cs.princeton.edu/courses/archive/spr15/cos426/papers/Tu94.pdf)

### Inferences
- The craft sources and Pixar's tools agree on the structure the game already plans: one oscillation phase-shifted down a chain, amplitude growing toward the tail, and a small counter-swing in the head and centre of mass. A follow-the-leader spine with a travelling tail wave matches it.
- Wigglet is a production precedent for "fins on springs": fins driven by the body's motion from frame to frame and its changes of direction, not by their own timers. Fins whose springs respond to turn rate and acceleration should read the way Pixar's did.
- Avoiding a metronome beat: the Disney notes point to smoothing each reversal, with no snap at the end of a half-beat. The speed, amplitude and frequency link in section 4 points to letting the beat change with speed and turning instead of repeating a fixed loop.
- No source I found names "a roll that happens all at once" as a mistake. Overlapping action implies the roll should start at the front and lag down the body, which the planned travelling roll already does. The ABZU-style shader in section 4 puts its roll on the same travelling phase as its wave.
- Sliding comes from moving a creature along a path with a cycle on top. Both the Polycount advice and Pixar's path tool (section 2) work this way. The usual fix is to tie beat frequency and amplitude to actual speed (Tu & Terzopoulos, section 4) so the body doesn't seem to glide on rails.
- The Dory lesson matters for players aged 8 to 15: motion should match what they expect a fish or shark to do (tail-driven, side to side), even where a real species differs.

### Gaps
- I couldn't find the fish or flexibility passages of *The Animator's Survival Kit* online, or Animation Mentor and iAnimate material specific to fish or shark swim cycles. The swim-cycle numbers above come from one blog tutorial and some forums.
- No source names "fins that don't react" or "rolls all at once" as mistakes; those points are inferred from the principles.

## 2. How specific films and series animated their sharks and fish

### Takeaway
Pixar's *Finding Nemo* team combined biology lectures, aquarium study and slow-motion video with purpose-built tools: a ray-based fin deformer, Wigglet to drive the fins from body motion, a spline-path tool, and a surge-and-swell system that moved even idle fish. Where accuracy didn't read, they caricatured the motion on purpose.

The live-action shark films (*Jaws*, *Deep Blue Sea*, *47 Meters Down*, *The Shallows*, *The Meg*, *Meg 2*) grounded their sharks in real footage. Their big fight was scale: slow motion, cues in the environment and muscle simulation, with the action pushed a few percent beyond reality. *Jaws*' mechanical shark worked so badly in seawater that Spielberg showed much less of it.

### Cited Findings
**Finding Nemo (Pixar, 2003)**
- [Studio] Reference: aquariums, dives, documentaries including *Blue Planet*, and a 25-gallon tank at Pixar. The team also studied how swimming differs between species. — [CGW, May 2003](https://www.cgw.com/Publications/CGW/2003/Volume-26-Issue-5-May-2003-/Cover-Story-Depth-Perception.aspx)
- [Studio] More from AWN:
  - Brown and seven crew spent a full day at the Monterey Bay Aquarium with a scientist, back rooms included.
  - The team studied *Bambi* (1942) as a model of natural animal movement without anthropomorphism.
  - Brown described the fish as caricatures in Pixar's hyper-real style, never meant to be photoreal.

  — [AWN](https://www.awn.com/animationworld/finding-right-cg-water-and-fish-nemo)
- [Studio] Ichthyologist Adam Summers (then at UC Irvine) lectured the animators. CGW counts 12 lectures, covering for example clownfish that row with their pectoral fins and blue tangs that flap them. — [CGW](https://www.cgw.com/Publications/CGW/2003/Volume-26-Issue-5-May-2003-/Cover-Story-Depth-Perception.aspx). A Nature piece reportedly puts it at about 20 lectures, from swimming mechanics to social behaviour. — [Nature](https://www.nature.com/articles/427672a) (search summary only; the two counts conflict)
- [Studio] Pixar's motion tools:
  - **Patht** (John Halstead, Warren Trezevant and others) let fish swim along 3D spline curves. Supervising technical director Oren Jacob said fish were popped on and off the path, as in the cycling swim loops when Marlin and Dory go after the mask.
  - **Surge and swell** (John Pottebaum and John Alex) generated ocean motion from speed and timing parameters. It moved grass, soft coral and particles, and even moved fish in place.
  - **Snst** let animators control fish inside that surge.

  — [CGW](https://www.cgw.com/Publications/CGW/2003/Volume-26-Issue-5-May-2003-/Cover-Story-Depth-Perception.aspx)
- [Studio] Procedural secondary motion:
  - Anemones were about 95% procedural, like Sulley's fur in *Monsters, Inc.* but with buoyancy in place of gravity.
  - Coral moved procedurally with the surge and swell.
  - Jellyfish combined hand-animated base shapes with three procedural controls: speed, amount and offset.
  - Animators had to learn to read surge, swell and flow speed.

  — [AWN](https://www.awn.com/animationworld/finding-right-cg-water-and-fish-nemo)
- [Studio] Pixar split the underwater look into five parts: lighting (caustics and light beams), particulate matter, surge and swell, murk (colour filtering with distance) and surface conditions. — [CGW](https://www.cgw.com/Publications/CGW/2003/Volume-26-Issue-5-May-2003-/Cover-Story-Depth-Perception.aspx)
- [Studio] The Daily Bruin (2003) reported that Pixar's software had to add oscillation and sway to idle fish while leaving animators creative freedom. — [Daily Bruin](https://dailybruin.com/2003/05/24/nemo-swims-past-limits-of-3-d/) (page blocked; search summary only)

**Finding Dory (Pixar, 2016)**
- [Studio] Summers advised again. Pixar's questions shifted from whether the animals think to how each one swims. UW credits his advice for Mr. Ray's gliding and Hank's curling tentacles. — [UW News](https://washington.edu/news/2016/06/15/adam-summers-advises-pixar-on-fish-movements-in-new-finding-dory-film)
- [Studio] Hank the octopus:
  - He has no real skeleton and undulates constantly.
  - The cost of each tentacle limited him to seven.
  - One wide shot took an animator six months (Andrew Stanton).

  Stanton also wanted Destiny the whale shark to have small eyes, like the puppet Lamb Chop. — [BFI](https://www.bfi.org.uk/interviews/pixar-directors-animation-secrets-finding-dory)
- [Studio] Supervising animator Michael Stocker led about 70 animators. Rebuilding Dory for the new software was hard, because any change stopped her reading as Dory. — [Spokesman-Review](https://www.spokesman.com/stories/2016/jun/25/finding-dory-animator-knew-his-team-had-to-get-it-/)
- [Studio] ABC7 reported that animators learned fish swimming by filming real tangs and clownfish, matching that motion with the Dory and Marlin models, then layering the acting on top. — [ABC7](https://abc7news.com/post/behind-the-scenes-look-at-making-of-finding-dory/1389447/) (search summary only)

**Shark Tale (DreamWorks, 2004)**
- [Studio] Production practice:
  - Producer Janet Healy: the team skipped shape interpolation so animators could go off model, as in hand drawing. Oscar's fin flaps used extreme deformation, including frame-by-frame Picasso-style in-betweens where chin and forehead shift independently.
  - VFX supervisor Doug Cooper: co-director Bibo Bergeron's squash-and-stretch style pulled the rigs further than ever before.
  - The world was built so fish could sit at tables, use their fins as hands, then swim away.
  - Most animators came from 2D.

  — [CGW, Oct 2004](https://www.cgw.com/Publications/CGW/2004/Volume-27-Issue-10-October-2004-/Reef-Madness.aspx)
- [Studio] Post Magazine reported that the jellyfish hit men were the hardest characters to animate because of their soft, diaphanous undulation. — [Post Magazine](https://www.postmagazine.com/Publications/Post-Magazine/2004/October-1-2004/GRAPHICS-ANIMATION-SHARK-TALE.aspx) (search summary only)

**Jaws (1975)**
- [Studio] The mechanical sharks:
  - **The builds:** three sharks, all called "Bruce": one open on one side for left-to-right shots, one open on the other side for right-to-left shots, and a fully skinned one for frontal shots. Effects expert Robert Mattey had to finish them.
  - **What failed:** in the sea, hoses burst, mechanisms failed, one shark ran aground, and a platform sank with its rig and shark. Moving the tail side to side was a major problem because the water pushed back too hard. The sharks had been designed for fresh water, not salt water.
  - **The effect on the film:** Spielberg said the failures turned a Saturday-matinee monster film into a thriller where seeing less gives you more. His storyboards had shown the shark three times as often as the finished film does.
  - **Real footage:** underwater shots of real sharks came from Ron and Valerie Taylor.

  — [TCM](https://www.tcm.com/articles/615782/behind-the-camera-jaws)

**Deep Blue Sea (1999)**
- [Studio] The sharks:
  - The main animatronic was 26 ft long, with moving gills, plus three 15-ft animatronics.
  - Real sharks were filmed in the Bahamas, and the aim was to mix real, animatronic and CG sharks.
  - Renny Harlin chose to show the sharks more than *Jaws* did.

  — [Wikipedia](https://en.wikipedia.org/wiki/Deep_Blue_Sea_(1999_film))
- [Studio] Walt Conti's Edge Innovations built the animatronic sharks over about eight months. — [Mental Floss](https://www.mentalfloss.com/article/58020/17-fun-facts-about-deep-blue-sea) (search summary only)
- [Critic] Roger Ebert wrote that some of the sharks look like cartoons; Variety's reviewer called the CG sharks inconsistently realised. — [Wikipedia](https://en.wikipedia.org/wiki/Deep_Blue_Sea_(1999_film))

**47 Meters Down (2017), The Shallows (2016), Kon-Tiki (2012), Pirates of the Caribbean: Dead Men Tell No Tales (2017)**
- [Studio] Outpost VFX was the sole vendor on *47 Meters Down*, with more than 420 shots. — [AWN news](https://awn.com/news/outpost-vfx-delivers-photoreal-cg-sharks-and-more-47-meters-down) (search summary only)
- [Studio] Kolendo (Outpost) on *47 Meters Down*:
  - Reference was *Blue Planet*-style documentary footage and amateur cage-diving video.
  - The team studied how the jaws move in an attack, what the gills do when the shark turns in anger, and how fast the tail moves, then exaggerated the action by a few percent.
  - The team kept the classic shark behaviour while adding terror.
  - The skin had to look wet, glistening and rubbery.

  — [VFX Voice, Sept 2018](https://vfxvoice.com/?p=3023063)
- [Studio] Niklas Jacobson (Important Looking Pirates, *The Shallows* and *Kon-Tiki*):
  - The closer the reference matches the goal, the less raw genius the work needs.
  - On *Kon-Tiki*, a team with little character-animation experience studied *Planet Earth* shark footage.
  - They used a grey ball or rubber shark underwater to see how light and depth behave.

  — [VFX Voice](https://vfxvoice.com/?p=3023063)
- [Studio] Patrick Ledda (MPC, *Pirates 5*): the ghost sharks' broken anatomy justified erratic, jagged, inelegant swimming, like zombie sharks, but the motion still had to respect weight and speed. — [VFX Voice](https://vfxvoice.com/?p=3023063)

**The Meg (2018)**
- [Studio] Overall VFX supervisor Adrian de Wet on motion:
  - Hours of great white footage were the basis, because the topology and hydrodynamics are similar despite the size difference.
  - The creature could not move too quickly or the scale would be lost, yet the final act needed speed for peril. He called it a fine balance.

  On design:
  - A correctly proportioned shark looked too sleek and thin, with too small a dorsal fin. The final shark is fatter, with smaller eyes and a bigger dorsal.
  - Too bulbous read as a tuna or a giant guppy; too lean read as an eel.
  - The mouth was turned down, because great whites look smiley head-on, and the shark got eight gills.

  For underwater plates, the practical head buck was a frame of steel rods, because a solid one met too much water resistance. — [Art of VFX](https://www.artofvfx.com/the-meg-adrian-de-wet-overall-vfx-supervisor/)
- [Studio] Rowe (SPI) on selling scale and intent:
  - **Scale cues:** alone on screen, the 75-ft shark didn't read as 75 ft. The team added the water surface behind it, fine particulate, schools of fish, and elements in the foreground and background. Kelp didn't help, because it can be 200 ft tall.
  - **Bubble streamers:** small trails of bubbles from the gills, nose and fin edges showed both speed and scale.
  - **Ripple:** she gave the shark a racehorse-like ripple down the back, admitting it was probably not correct but felt right.
  - **Muscle simulation:** Ziva added ripple and bulge while swimming, and fat that reacted to water pressure near the surface. SPI exaggerated the ripple for effect.
  - **Head and face:** with animation supervisor Craig McPherson, she animated the head subtly, sometimes turning it about 15° or moving the nose slightly off-centre, and added a lip curl, a nose curl and a controllable eyebrow.
  - **Pacing:** third-act shots lasted only about 2–3 seconds.

  — [fxguide, Aug 2018](https://www.fxguide.com/?p=243817)
- [Studio] SPI's soft tissue and bubbles:
  - Ziva VFX handled skin sliding.
  - A thoroughbred horse was the reference for a muscle shudder rippling down the body.
  - Small twitches in the muscles and gills were amplified.
  - Bubble streams followed the tail.
  - The director preferred cavitation that rose upward, even though that is physically wrong.

  — [VFX Voice](https://vfxvoice.com/the-meg-how-imageworks-helped-make-a-massive-megalodon/)
- [Studio] Scanline and Ziva ran physical simulations of the shark moving through water, then posed the simulated shark for each shot. The work ran on about 2,500 Xeon processors. — [VentureBeat](https://venturebeat.com/business/intel-ai-and-2500-xeons-bring-the-meg-mega-shark-to-the-big-screen)
- [Studio] Axios reported that the team checked the motion by scaling the shark down to real great white size and playing it next to real footage. It quoted Ziva's Michael Smit saying that muscle dynamics are needed to sell scale. — [Axios](https://www.axios.com/2018/08/15/the-meg-shark-ai-cgi-1534261054) (page blocked; search summary only)

**Meg 2: The Trench (2023)**
- [Studio] Rowe, now at Scanline VFX:
  - Massive creatures that move too fast look miniature; like whales, they should stay slow even when breaching or turning. For the faster third act the team kept the camera moving.
  - She brought over from *The Meg* the tricks that make sharks look angry and move with intent.
  - Her favourite details were a slight head turn and the twitch of the nictitating membrane.
  - Her guiding rule was to keep it real.
  - The first film's single breach took six months to perfect.

  The animation supervisors were Christian Liliedahl and Tom Goodenough. — [Art of VFX, Nov 2023](https://www.artofvfx.com/?p=44961)

**Fantasia (1940)**
- [Studio] The Arabian Dance:
  - Don Lusk animated the fish alone, on ones (24 drawings per second).
  - Walt Disney called the fish beautiful, lazy things, and pointed to the natural hip-shaking wiggle of goldfish as something to use.
  - Sweatbox notes asked for the glide to speed up before the wiggle, a slow entrance and a float-up.
  - The tails were shot twice at different exposures so they looked see-through.
  - Steam had to move slower than the bubbles, with a back row of bubbles slower still.
  - The jerks and the quick return were smoothed out of the seaweed.

  Thomas and Johnston later described the fish as diaphanous and delicate. — [Cartoon Brew](https://www.cartoonbrew.com/classic/john-canemaker-unlocks-the-secrets-of-fantasias-sweatbox-notes-109312.html)

**CGI in nature documentaries**
- [Studio] *Prehistoric Planet* (Apple TV+, 2022; MPC with BBC Studios), directed by Andy Jones (former animation supervisor on *The Lion King* and *The Jungle Book*) and Adam Valdez:
  - They leaned away from anthropomorphism, because otherwise viewers see animation; mammal-style emotional cues were rare.
  - Stillness can show an animal taking in an event.
  - Behaviour had to follow natural history, not Hollywood convention.
  - Animatics had to feel as though a real crew had shot them, with single-camera coverage.
  - Valdez called animation a balance between looks and physics.

  — [VFX Voice](https://vfxvoice.com/combining-nature-with-cg-to-produce-a-prehistoric-planet/)
- [Studio] MPC animation supervisor Seng Lau checked creature movement and behaviour with palaeontologist Darren Naish. — [Post Magazine](https://www.postmagazine.com/Publications/Post-Magazine/2022/May-June-2022/-I-Prehistoric-Planet-I-AppleTV-aims-to-authenti.aspx) (search summary only)
- [Studio] Nature documentaries were also the motion reference for the shark films: Pixar used *Blue Planet* ([CGW](https://www.cgw.com/Publications/CGW/2003/Volume-26-Issue-5-May-2003-/Cover-Story-Depth-Perception.aspx)), Outpost used *Blue Planet*-style footage, and ILP used *Planet Earth* ([VFX Voice](https://vfxvoice.com/?p=3023063)).

### Inferences
- *The Meg* sold scale through restraint plus context: slow body motion, environmental cues, bubble streamers and soft-tissue ripple. A phone game can't run muscle simulation, but bubble trails from the gills and fin edges, particulate, and fish schools around big sharks are cheap stand-ins.
- The same pattern repeats across studios: start from real reference, then exaggerate a little where it helps the read (Dory's tail, the racehorse ripple, the rising cavitation, a few percent more on attacks).
- *Jaws* shows what a tail that can't move convincingly costs: the fix was to show less. In a third-person game the tail is always on screen, so it needs the most careful tuning.
- Pixar's toolset maps closely onto the planned body. A path-following body (Patht) matches the follow-the-leader spine, fins driven by body motion (Wigglet) match fins on springs, and the surge's idle motion matches a small idle sway.

### Gaps
- No animation-specific source on Bruce, Anchor or Chum in *Finding Nemo*. I found no published list of Pixar "fishy rules"; the rules above are put together from CGW and AWN.
- No source found on fish animation in *The Little Mermaid* (1989).
- The *Shark Tale* sources don't describe swim cycles.
- Details of how the megalodons swim in *Meg 2* are missing; AWN's Scanline article was blocked.
- *Jaws*' platform mechanics (pneumatics, range of motion) need books such as Carl Gottlieb's *The Jaws Log*.
- Not covered in this pass: *Avatar: The Way of Water* (Weta FX) and *Walking with Dinosaurs*' sea episodes.
- A search summary said Scanline's animators called the Meg a soft balloon and added ripples on sharp turns. I couldn't find the page behind it, so it's left out.

## 3. Stylization: how far to exaggerate, how size changes timing, and anticipation and follow-through on lunges and bites

### Takeaway
Every source exaggerates from reality, but by measured amounts:

- Pixar caricatured the fish but kept the motion physically motivated.
- DreamWorks went fully off model.
- The realistic shark films pushed attacks only a few percent.

On size, the studio sources agree that big creatures must move slowly and need cues in the environment to read as big. Documented practice on anticipation and follow-through for bites is thin. The best evidence is a turn that bends fast and recovers slowly (Tu & Terzopoulos) and white sharks speeding up their tail beat several times over before a breaching strike.

### Cited Findings
- [Studio] Pixar caricatured its sea creatures in a hyper-real style. It replaced species-accurate swimming that didn't read (Dory's tail) and used fins as gestures only when something physical drove them. — [AWN](https://www.awn.com/animationworld/finding-right-cg-water-and-fish-nemo)
- [Studio] DreamWorks' *Shark Tale* went off model, with extreme squash and stretch and independent shifts of chin and forehead, which pushed the rigs to new limits. — [CGW, Oct 2004](https://www.cgw.com/Publications/CGW/2004/Volume-27-Issue-10-October-2004-/Reef-Madness.aspx)
- [Studio] *Prehistoric Planet* kept anthropomorphism out because it makes viewers see animation. — [VFX Voice](https://vfxvoice.com/combining-nature-with-cg-to-produce-a-prehistoric-planet/)
- [Studio] On *The Meg* the team at first resisted making the shark human-like. They settled on subtle facial acting: head turns of up to about 15°, a nose slightly off-centre, a lip curl and an eyebrow. — [fxguide](https://www.fxguide.com/?p=243817)
- [Studio] Exaggeration in realistic films:
  - Outpost studied real attacks, then added a few percent ([VFX Voice](https://vfxvoice.com/?p=3023063)).
  - SPI exaggerated the Meg's muscle ripple for effect and gave it a racehorse ripple Rowe called probably not correct ([fxguide](https://www.fxguide.com/?p=243817)).
  - The director kept physically wrong upward cavitation because it looked better ([VFX Voice](https://vfxvoice.com/the-meg-how-imageworks-helped-make-a-massive-megalodon/)).
- [Studio] Shape exaggeration helps size read: the Meg became fatter, with a bigger dorsal and smaller eyes. Too bulbous made it read as a small fish (tuna, guppy); too lean made it read as an eel. — [Art of VFX](https://www.artofvfx.com/the-meg-adrian-de-wet-overall-vfx-supervisor/)
- [Studio] Size and speed:
  - De Wet: move too quickly and the scale is lost ([Art of VFX](https://www.artofvfx.com/the-meg-adrian-de-wet-overall-vfx-supervisor/)).
  - Rowe: massive characters that move too fast look miniature. Whales stay slow when breaching or turning, and camera movement can carry the energy instead ([Art of VFX](https://www.artofvfx.com/?p=44961)).
- [Studio] Scale cues: the water surface behind the shark, particulate, schools of fish, foreground and background elements, and bubble streamers. — [fxguide](https://www.fxguide.com/?p=243817)
- [Studio] Even stylized, erratic swimming (the *Pirates 5* zombie sharks) had to respect weight and speed. — [VFX Voice](https://vfxvoice.com/?p=3023063)
- [Critic] *Deep Blue Sea*'s CG sharks were criticised as cartoon-like in a realistic film. — [Wikipedia](https://en.wikipedia.org/wiki/Deep_Blue_Sea_(1999_film))
- [Studio] *Jaws*: when the creature can't move well, show less of it. — [TCM](https://www.tcm.com/articles/615782/behind-the-camera-jaws)
- [Studio] Disney's notes asked for the fish's glide to speed up before the wiggle, an acceleration accent ahead of the main move. — [Cartoon Brew](https://www.cartoonbrew.com/classic/john-canemaker-unlocks-the-secrets-of-fantasias-sweatbox-notes-109312.html)
- [Research] In Tu & Terzopoulos's fish:
  - Cruising uses the posterior muscles and turning the anterior ones, following fish biology.
  - A turn quickly contracts one side to deflect the fish's momentum, then restores the springs to rest length more slowly, so the body regains its shape with little further change of heading.
  - Natural-looking turns of about 30, 45, 60 and 90° come from four key parameter sets. Larger turns are chains of smaller ones.

  — [Tu & Terzopoulos 1994](https://www.cs.princeton.edu/courses/archive/spr15/cos426/papers/Tu94.pdf)
- [Biology] White sharks breaching on prey beat their tails 2.1–4.2 times faster (0.83–1.67 Hz) than on non-predatory ascents (about 0.4 Hz), with a peak increase of about 6.5 times (0.39 to 2.50 Hz). — [Semmens et al. 2019, *Preparing to launch*, JCU repository](https://researchonline.jcu.edu.au/61784/) (search summary only)

### Inferences
- For a blocky stud style built from rigid parts, exaggeration has to come from pose amplitude, contrast in timing and silhouette, not from squashing the mesh. *Shark Tale*'s squash-and-stretch route isn't available to rigid segments; Pixar's route (clear silhouette, a few readable cues, physically motivated fins) is.
- Size tiers: beats, turn rates and settling should all slow as sharks grow. Rowe's trick of moving the camera rather than speeding up the creature suits large tiers, for example a bit of extra camera motion when a big shark boosts.
- Lunges and bites could take their anticipation from biology (a short burst of faster tail beats before the strike) and from the principles (a slight pull-back or bend of the front body before release). Follow-through could be Tu & Terzopoulos's turn: fast in, slow recovery, with tail and fins overlapping behind.
- Push attacks a little past "realistic" (Outpost's few percent) and keep cruising grounded. Pixar's approach (expected motion over accurate motion) fits players aged 8 to 15.

### Gaps
- No source puts a number on how far to exaggerate bends, turns or rolls for a cartoony or blocky creature. "A few percent" applies only to realistic film.
- No film source gives frame counts for a bite's anticipation or follow-through, or how long a big shark's turn should take.
- No source covers stud or voxel-style creatures specifically.

## 4. Computer graphics research on swimming creatures, and what each approach costs in real time

### Takeaway
Graphics research has moved through several kinds of swimmer:

- Tu & Terzopoulos's spring-and-mass fish with simulated muscles (1994)
- learned controllers (Grzeszczuk & Terzopoulos 1995; SoftCon 2019, with deep reinforcement learning)
- articulated swimmers coupled to simulated fluid, with optimised periodic joint motion (Tan et al. 2011)
- a planner that picks a swimming style (Satoi et al. 2016)
- central pattern generators (CPGs), mainly in robotics (Ijspeert)

The cheapest believable methods are kinematic: a travelling sinusoid per vertex or joint (the ABZU technique, documented by Godot) or a chain of points held at fixed distances. The physics papers are most useful as a source of rules to bake into cheap motion:

- the rear of the body lags the front
- speed scales with amplitude times frequency
- a turn bends fast and recovers slowly
- fins act as rudders and brakes

### Cited Findings
- [Research] **Tu & Terzopoulos 1994** (*Artificial Fishes*, SIGGRAPH 94):
  - **Body:** 23 point masses joined by 91 springs; 12 of the springs act as muscles, contracting when their rest length is shortened.
  - **Water force:** each surface triangle gets a reaction force set by its area and the part of its velocity, relative to the water, along its normal.
  - **Integration:** implicit Euler, with the stiffness matrix factorised once at the start; the fixed time step is 0.055, units not given in the extracted text.
  - **Controllers:** three motor controllers (swim, left turn, right turn).
  - **Wave:** contractions in the rear swim segment lag the front segment by 180°, which gives a sinusoidal body.
  - **Speed:** speed and turn angle are roughly proportional to contraction amplitude and frequency, citing fish biology.
  - **Pectoral fins:** modelled like aircraft wings, as reaction forces on the midsection nodes. Fin angle controls pitch; unequal fin angles produce yaw and roll; fins tuck in to cut drag for speed and extend to brake.
  - **Cost:** 10 fish, 15 food particles and 5 obstacles ran at about 4 frames per second, including wireframe rendering, on an SGI R4400 Indigo2 workstation.

  — [Tu & Terzopoulos 1994 (PDF)](https://www.cs.princeton.edu/courses/archive/spr15/cos426/papers/Tu94.pdf)
- [Research] The fish model extends Miller's 1988 spring-and-mass snakes and worms. The paper contrasts its fish with Reynolds's simpler procedural boids. — [Tu & Terzopoulos 1994](https://www.cs.princeton.edu/courses/archive/spr15/cos426/papers/Tu94.pdf)
- [Research] **Grzeszczuk & Terzopoulos 1995** (SIGGRAPH 95):
  - Muscle control functions were learned by repeated locomotion trials, with few assumptions about their form.
  - Short-time Fourier analysis then compressed the good ones into compact controllers that expose their quasi-periodic patterns and muscle coordination.
  - Demonstrated on snakes, fish, and marine mammals that learned SeaWorld-style stunts.

  — [SIGGRAPH history archive](https://history.siggraph.org/?p=118720)
- [Research] **Tan, Gu, Turk & Liu 2011** (*Articulated Swimming Creatures*, SIGGRAPH 2011):
  - The fluid and the articulated body push on each other, solved as one linear system.
  - Each joint's motion is a periodic function, optimised so the creature swims straight within an energy budget.
  - Turning manoeuvres are learned offline and then chosen to follow a path.
  - Shown on a clownfish, eel, sea turtle, manta ray, frog and an invented creature.
  - The archive page gives no computation cost. The CMA evolution strategy appears in the references, but the page doesn't confirm it is the optimiser.

  — [SIGGRAPH history archive](https://history.siggraph.org/?p=114645)
- [Research] **Satoi et al. 2016** (*Unified Motion Planner for Fishes with Various Swimming Styles*, SIGGRAPH 2016):
  - A two-stage planner modelled on fish decision-making: a probability distribution built from perception sets a short-term target position and speed, then a swimming style is chosen to reach the target speed.
  - Shown on 12 models of very different sizes and skeletons (including manta ray, tuna and boxfish) and on a school of a few thousand fish.
  - Movement traits are tuned by parameters, and school-wide patterns such as tornadoes can be set from the top down. The page gives no runtime.

  — [SIGGRAPH history archive](https://history.siggraph.org/?p=102803)
- [Research] **SoftCon, Min et al. 2019** (SIGGRAPH Asia 2019):
  - Soft-bodied animals are finite-element meshes, driven by a muscle excitation model with a deep reinforcement-learning controller.
  - The abstract says the animals are simulated in real time, can be controlled interactively and recover from pushes ([project page](https://mrl.snu.ac.kr/publications/ProjectSoftCon/SoftCon.html), search summary only).
  - The code's training command runs 8 MPI processes on TensorFlow and OpenAI Baselines, and its example animal is an octopus ([GitHub](https://github.com/seiing/SoftCon)).
- [Research] **Central pattern generators** (robotics and neuromechanics; search summaries only):
  - Ijspeert and Kodjabachian evolved neural controllers for a simulated lamprey; the best produced travelling waves of activity that drove swimming ([Edinburgh report](https://www.inf.ed.ac.uk/publications/report/0256.html)).
  - The salamander extension produces travelling waves for swimming and standing waves for walking ([EPFL BioRob](https://www.epfl.ch/labs/biorob/research/neuromechanical/page-36368-en-html)).
  - Robots run these CPGs as coupled nonlinear oscillators that generate travelling waves in real time ([EPFL BioRob](https://www.epfl.ch/labs/biorob/page-36368-en-html/)).
- [Research] A search for SIGGRAPH 2024–2025 fish-locomotion papers turned up none. The recent fish-optimisation work it found is arXiv preprints, for example [Optimized Fish Locomotion using Design-by-Morphing and Bayesian Optimization](https://arxiv.org/pdf/2510.00044).
- [Studio, real time] **The ABZU technique**, as Godot's documentation describes it:
  - **No bones:** fish are animated entirely in the vertex shader, because bones are computed on the CPU.
  - **Four cosine motions** on the mesh:
    - side to side (a sideways offset of the whole fish)
    - pivot (a whole-body yaw, with its angle scaled by 0.1 so the fish bends rather than spins)
    - wave (a sideways offset whose phase depends on position along the body, so it travels)
    - twist (a roll about the spine with the same travelling phase, scaled by 0.3)
  - **Rear-half mask:** wave and twist are masked to the rear half with a smoothstep, because fish swim mostly with the back half. The twist is blended in with the mask rather than multiplied by it, or the fish shrinks.
  - **Variation in a school:** each fish gets a random phase offset and a speed of 50% to 150%.
  - **Cost:** the page says this draws thousands of animated fish even on low-end hardware, but that updating every fish's transform each frame would still likely be slow.

  The page cites the GDC talk *Creating the Art of ABZÛ* as its source. — [Godot docs: Animating thousands of fish](https://docs.godotengine.org/en/stable/tutorials/performance/vertex_animation/animating_thousands_of_fish.html)
- [Advice, real time] **Distance-constrained chains** (hobby and teaching implementations of argonaut's video *A simple procedural animation technique*): each joint is pulled to a fixed distance from the joint ahead of it ([Observable notebook](https://observablehq.com/@real-john-cheung/procedural-animation-1)). A fish version also caps the angle between neighbouring vertebrae ([ChuGL fish example](https://chuck.cs.princeton.edu/chugl/examples/deep/fish.ck)).
- [Studio] Pixar's production layers were also procedural: Patht's spline paths, Wigglet's motion-driven fins, and the surge and swell moving idle fish. — [CGW](https://www.cgw.com/Publications/CGW/2003/Volume-26-Issue-5-May-2003-/Cover-Story-Depth-Perception.aspx)

### Inferences
- **Cost ladder, cheapest first:**
  1. Kinematic sinusoids (the ABZU style): a few trigonometric calls per vertex or bone.
  2. A distance- and angle-constrained chain: O(n) per creature per frame, a handful of vector operations per joint.
  3. A CPG of coupled phase oscillators: a few ODE steps per segment. Its advantage is that frequency and amplitude change smoothly with no pops.
  4. Tu & Terzopoulos's spring-and-mass fish with an implicit solve: 23 nodes and 91 springs per fish. It managed 4 fps for 10 fish on 1994 hardware.
  5. Fluid coupling (Tan et al.) and finite-element bodies with learned policies (SoftCon): offline, or real time for only one creature on a desktop, plus costly training.

  These rankings are reasoned from the methods, not measured.
- **Roblox platform (inference, to confirm in the platform notes):** Roblox exposes no custom vertex shaders, so the per-vertex ABZU wave isn't available. The equivalent is a per-bone transform on skinned sharks, or a whole-mesh CFrame for pooled fish. The two unmasked ABZU components (side to side and pivot) need only one CFrame per fish, which fits pooled, anchored fish meshes. The travelling wave and twist need bones.
- **Physics as tuning, not runtime:** running Tu & Terzopoulos's physics for hundreds of fish on interpreted Luau (iPhone) looks out of reach. Even for the player's own shark it would cost more and be harder to art-direct than kinematics. Its findings carry over cheaply:
  - the rear lags the front by about half a cycle
  - speed scales with amplitude times frequency
  - turns bend fast and recover slowly
  - fins tuck for speed and spread to brake
- **A few sine terms are enough:** Grzeszczuk & Terzopoulos found that learned swimming controllers reduce to compact quasi-periodic (Fourier) forms. That supports driving the tail with a few sine terms rather than anything more complex.
- **Swim states:** Satoi et al.'s "pick a style by the speed change needed" maps onto states such as cruise, burst, glide and brake, with blending between them.

### Gaps
- I found no measured runtime costs for Tan et al. 2011, Satoi et al. 2016 or SoftCon, and no perceptual studies comparing methods.
- No Eurographics or Symposium on Computer Animation fish papers came up in this pass. Searches turned up no 2024–2026 graphics papers on fish swimming.
- I didn't open the ABZU GDC talk itself, only Godot's write-up of the technique.

## 5. Concrete parameter guidance found in these sources

### Takeaway
Few sources give numbers. The ones that do:

- a 24-frame (one-second) cycle with 15–17° bends and two-frame offsets per control, about 30° of phase each (tutorial)
- a 180° lag between the front and rear swim segments (Tu & Terzopoulos)
- about 1 radian of phase from nose to tail, with the wave and roll masked to the rear half (ABZU via Godot)
- head turns of up to about 15° as acting choices (The Meg)

For timing by size, only biology gives figures: white sharks beat about 0.4 Hz outside attacks and 0.8–2.5 Hz in bursts; a captive whitetip reef shark beat about 0.9 Hz. No source gives fin settle times.

### Cited Findings
- [Advice] **Small fish cycle:** 24 frames at 24 fps (one beat per second), body controls bent about 15–17°, each control offset two frames from the one above, head offset two frames, centre-of-gravity translation offset four frames, pectorals rowing with a dip on the forward stroke. — [Animation Apprentice](https://animationapprentice.blogspot.com/2024/05/fish-swim-free-animation-tutorial.html)
- [Research] **Phase lag:** contractions in the rear swim segment lag the front segment's by 180°. — [Tu & Terzopoulos 1994](https://www.cs.princeton.edu/courses/archive/spr15/cos426/papers/Tu94.pdf)
- [Studio, real time] **ABZU constants** (Godot docs):
  - The wave and twist phase is time plus position along the body, with position running from 0 at the tail to 1 at the head.
  - Wave and twist are masked to the rear half.
  - The pivot angle is scaled by 0.1 and the twist by 0.3 before their strength settings.
  - Each fish in a school gets a random phase and a speed of 50–150%.

  — [Godot docs](https://docs.godotengine.org/en/stable/tutorials/performance/vertex_animation/animating_thousands_of_fish.html)
- [Studio] **Head:** the Meg's head was turned subtly, sometimes about 15°, with the nose moved slightly off-centre ([fxguide](https://www.fxguide.com/?p=243817)). A fish's head and body turn together ([CGW](https://www.cgw.com/Publications/CGW/2003/Volume-26-Issue-5-May-2003-/Cover-Story-Depth-Perception.aspx)).
- [Research] **Speed:** swimming speed is roughly proportional to the amplitude and frequency of the side-to-side motion, as Tu & Terzopoulos report from fish biology. — [Tu & Terzopoulos 1994](https://www.cs.princeton.edu/courses/archive/spr15/cos426/papers/Tu94.pdf)
- [Research] **Turns:** key turns of about 30, 45, 60 and 90°, with anything up to 90° interpolated; larger turns chained from smaller ones; fast contraction, slower recovery. — [Tu & Terzopoulos 1994](https://www.cs.princeton.edu/courses/archive/spr15/cos426/papers/Tu94.pdf)
- [Research] **Fins:** pectorals tuck for speed and spread to brake; unequal fin angles produce yaw and roll. — [Tu & Terzopoulos 1994](https://www.cs.princeton.edu/courses/archive/spr15/cos426/papers/Tu94.pdf)
- [Studio] **Smoothness:** Disney animated the Arabian Dance fish on ones (24 drawings per second) and the sparkle effects on twos. — [Cartoon Brew](https://www.cartoonbrew.com/classic/john-canemaker-unlocks-the-secrets-of-fantasias-sweatbox-notes-109312.html)
- [Studio] **Shot length:** the Meg's third-act shots were about 2–3 seconds long. — [fxguide](https://www.fxguide.com/?p=243817)
- [Biology] **Which part of the body moves:**
  - Anguilliform swimmers send a roughly constant-size wave along the whole body.
  - Subcarangiform swimmers do the work with the rear half.
  - Carangiform swimmers concentrate the motion in the very rear and tail.
  - Thunniform swimmers, which include tunas and several lamnid sharks, put almost all sideways motion in the tail and the narrow stalk joining it to the body.
  - Sharks are denser than water and must keep swimming, using lift from their pectoral fins.

  — [Wikipedia: Fish locomotion](https://en.wikipedia.org/wiki/Fish_locomotion)
- [Biology] **White shark tail beats:** about 0.4 Hz on non-predatory ascents, 0.83–1.67 Hz when breaching, up to about 2.5 Hz at peak. — [Semmens et al. 2019 (JCU repository)](https://researchonline.jcu.edu.au/61784/) (search summary only)
- [Biology] **Captive whitetip reef shark:** a mean of about 0.89 tail beats per second. — [Aquatic Living Resources, 2008](https://www.alr-journal.org/10.1051/alr:2008006) (search summary only)

### Inferences
- **The phase arithmetic** (my own calculation from the sources above):
  - Tutorial: two frames of a 24-frame cycle is 30° per control. Across five controls that's about 120° from the first body control to the tail; the centre of mass lags 60°.
  - ABZU: the whole body holds only about 1 radian (57°) of phase, and the masked rear half about 0.5 radian, so it reads as a flapping tail rather than a full body wave.
  - Tu & Terzopoulos: 180° between the two halves.

  The lag should therefore be a tunable parameter per tier. Somewhere between 90° and 180° from mid-body to tail covers what the sources use; the biology notes should set the realistic target.
- **Wave crest direction:** in the ABZU formula the crests travel from head to tail, which is correct for fish. A sign error would send the wave forward and look wrong.
- **Starting points per tier**, derived from the findings above and to be tuned in play:

  | Parameter | Small tiers | Large tiers | Basis |
  |---|---|---|---|
  | Cruise tail-beat period | about 1 s (≈1 Hz) | about 2.5 s (≈0.4 Hz) or slower for the biggest | tutorial; whitetip about 0.9 Hz; white shark about 0.4 Hz; Rowe and de Wet on slowness |
  | Burst or attack beat | 2–4× the cruise rate | 2–4× the cruise rate, briefly | white shark breaching data |
  | Lag from mid-body to tail | 90–180° | 90–180°, concentrated near the tail | Godot, tutorial, Tu & Terzopoulos; thunniform for lamnid sharks |
  | Where the wave and roll act | rear half | rear third and tail stalk | Godot mask; Wikipedia swimming modes |
  | Turn shape | fast bend, slow recovery | the same, slower overall | Tu & Terzopoulos |
  | Head | small counter-swing; deliberate turns up to about 15° for intent | smaller and slower | Pixar; ABZU pivot; *The Meg* |
  | Fins | tuck when fast, spread to brake, react to direction changes | the same, with longer lag | Tu & Terzopoulos; Pixar Wigglet |
  | Variation in a school | per-fish phase, 50–150% speed | n/a | Godot |

- The game's planned link from speed to beat already follows Tu & Terzopoulos's speed ∝ amplitude × frequency. If amplitude and frequency both follow throttle, a boost reads as effort, not sliding.

### Gaps
- No source gives how long fins take to settle after a turn, or their spring stiffness or damping. Pixar's Wigglet is described only qualitatively.
- No film or graphics source I opened gives the body's wavelength, the number of waves on the body, or head yaw amplitude during cruising. Those numbers should come from the biology notes.
- I found no animation source with a scaling law for tail-beat timing against body size; the size figures above are biology.
