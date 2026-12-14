# What makes game character animation good: the craft side, for a stylised rider on a swimming shark

Researched 2026-11-08. Sources are animators' and designers' own words where I could open them (Cooper's book excerpt, Swink's article, Sakurai's column). Search-engine summaries, fan analysis, forums and vendor blogs are marked as such. Quotes are paraphrased except one; formulas and numbers are given as published.

## 1. How the 12 principles translate to games, and which ones games bend or drop

### Takeaway
All twelve still apply. Games bend the two that cost the player time: anticipation stays short on the player's own moves and long on enemy telegraphs, and follow-through plays out in full only when the player can cancel it. Squash and stretch is often faked with limb extension because many engines can't scale bones. Staging moves from the camera to level design. Cooper adds five game-specific fundamentals on top: Feel, Fluidity, Readability, Context and Elegance.

### Cited Findings
- **The main source.** Jonathan Cooper's *Game Anim: Video Game Animation Explained* (first edition 2019; second edition 2021, which adds 2D/pixel art and motion matching) has one chapter on the 12 principles and another on "The Five Fundamentals of Game Animation" — [Routledge, 2nd ed.](https://www.routledge.com/Game-Anim-Video-Game-Animation-Explained/Cooper/p/book/9780367707651). Game Developer published the 12-principles chapter as an excerpt on 2019-05-13 — [Cooper excerpt, Game Developer](https://gamedeveloper.com/production/the-12-principles-of-animation-in-video-games). Every item below marked "Cooper" comes from that excerpt.
- **Squash and stretch.** Keep the volume constant. Many game engines can't scale bones unless that's specifically needed, so on fixed rigs the principle becomes extending limbs to stretch poses, for example on jump take-offs and landings — [Cooper](https://gamedeveloper.com/production/the-12-principles-of-animation-in-video-games)
- **Staging.** Mostly a cinematics tool. In gameplay it's done through level layout that funnels the player, and through lighting, without taking over the camera or the character — [Cooper](https://gamedeveloper.com/production/the-12-principles-of-animation-in-video-games)
- **Anticipation (the main disagreement).** Cooper calls it controversial in games. Designers want as little as possible and animators want more frames. Too little anticipation and a punch or swing has no weight. Too much and the move feels unresponsive and takes agency away from the player. An NPC's anticipation (its telegraph) should be longer, and bigger, higher-damage moves earn longer wind-ups as risk against reward. He gives no frame counts, and says feedback can be sold with many techniques besides extra frames — [Cooper](https://gamedeveloper.com/production/the-12-principles-of-animation-in-video-games)
- **Straight ahead vs pose to pose.** Pose to pose is preferred for most game animation, because it suits iteration and wastes less work on animations that get cut. With mocap, the animator starts from the in-betweens and adds key poses and retiming — [Cooper](https://gamedeveloper.com/production/the-12-principles-of-animation-in-video-games)
- **Follow-through and overlapping action.**
  - A common junior mistake is having every part of a character start or stop at the same moment. Holding strong poses during recovery helps readability.
  - A follow-through that runs too long before the player gets control back makes the character feel unresponsive. The engine should let the animator mark a frame, before the end, where control returns, so the full follow-through plays only when no new input arrives. Engines without that force animators to end actions early.
  - Hair, cloth and soft parts go to real-time rigs and physics, which keep moving through whatever the player does next.
  - Source: [Cooper](https://gamedeveloper.com/production/the-12-principles-of-animation-in-video-games)
- **Slow in and slow out.** Not everything needs it. Objects that jump to full speed at once look weightless. A sword swing is fast in and slow out: the weight is in the follow-through. A cannon's recoil shows weight while the shot itself stays responsive — [Cooper](https://gamedeveloper.com/production/the-12-principles-of-animation-in-video-games)
- **Arcs.** The eye catches a body part that leaves its natural curve. But putting every part on a clean arc looks light or floaty. Breaking arcs on purpose adds realism, for example the head snapping after the body stops on a punch. Mocap cleanup removes arc breaks that look wrong when a move repeats — [Cooper](https://gamedeveloper.com/production/the-12-principles-of-animation-in-video-games)
- **Secondary action.** It must support the primary action and not muddy it. Examples: facial changes in combat or on taking damage, and tiredness layered over a run with additive or partial-body animation — [Cooper](https://gamedeveloper.com/production/the-12-principles-of-animation-in-video-games)
- **Appeal.** Appeal is not likeability or attractiveness. Even the player's enemies need it. It starts with proportions and colour blocking, and simple design and posing make a move readable. Clear silhouettes tell characters apart — [Cooper](https://gamedeveloper.com/production/the-12-principles-of-animation-in-video-games)
- **Timing.** An arm posed recoiled and then outstretched gives a faster punch over 2 frames than over 5. The faster a move, the less weight it has. Leaning and pushing off with a foot supply the weight that an instant start lacks. Hold a pose after a sword swing so the player sees it — [Cooper](https://gamedeveloper.com/production/the-12-principles-of-animation-in-video-games)
- **Exaggeration.** Cooper's line is "Real life never looks real enough". Motion should be hyper-real and read from every angle, since there's no fixed camera. Poses can be held longer than in life. "Plusing" actions helps players read gameplay, especially from distant cameras. The level of exaggeration must stay consistent across the whole project — [Cooper](https://gamedeveloper.com/production/the-12-principles-of-animation-in-video-games)
- **Solid drawing.** In 3D this becomes posing and body mechanics: centre of mass, balance, and reactions along limbs and spine, correct from every angle, so no cheating to one view — [Cooper](https://gamedeveloper.com/production/the-12-principles-of-animation-in-video-games)
- **Cooper's five fundamentals.** I could not open these pages myself; the sub-topics come from a search summary of Cooper's site.
  - **Feel:** response, inertia and momentum, visual feedback.
  - **Fluidity:** blending and transitions, seamless cycles, settling.
  - **Readability:** posing for game cameras, silhouettes, collision and centre of mass/balance.
  - **Context:** distinction vs homogeneity, repetition, on-screen placement.
  - **Elegance:** how efficient the animation system is and how well it fits game logic such as hitboxes.
  - Sources: [gameanim.com, via search summary](https://www.gameanim.com/?p=52801); a student summary of the book agrees on the five names — [UAL thesis blog, 2021](https://yufeizheng.myblog.arts.ac.uk/2021/10/24/thesis-research-week-3-the-five-fundamentals-of-game-animation/). Cooper's site was still promoting the framework in 2024, through a Sumo Developer Conference talk by Candace Debacker (Timbre Games) on how it depends on collaboration across disciplines — [gameanim.com, 2024-05-07](https://www.gameanim.com/2024/05/07/game-animation-fundamentals-for-everyone/).

### Inferences
- **The rider doesn't pay the anticipation cost.** For a passenger, the conflict between anticipation and responsiveness mostly disappears. The player steers the shark, so the rider can have full anticipation and follow-through as long as the shark itself reacts on the input frame. The rider trailing behind the shark is overlapping action, and it sells weight for free.
- **Squash and stretch will probably be posing on Roblox.** On a Roblox avatar it likely has to be faked the way Cooper describes: limb extension and posing rather than scaling. I did not check whether Roblox keyframes can scale body parts.
- **Match the sharks' exaggeration.** Cooper's consistency rule means the rider's reactions should be as exaggerated as the stud-style sharks' swimming body and face (blinks, glances, reactions). A realistic human beside cartoon sharks would break it.

### Gaps
- No source gave concrete anticipation frame counts for player moves. The only numbers are Cooper's 2- versus 5-frame punch example.
- I could not open Cooper's own write-up of the five fundamentals. The sub-topic names come from a search summary of gameanim.com and from student blogs, not from the book.

## 2. Responsiveness versus fidelity: latency, animation- vs code-driven motion, cancel windows

### Takeaway
The rule across these sources:
- Show a response on the first frame of input.
- Put a move's weight after that point, in the follow-through, recovery and physics.
- Let the player cancel out of recovery.

Swink's widely cited target is about 100 ms from input to a visible response, but the secondary sources frame that number differently. For a mount, the rider is driven by the mount's motion, not the other way round (Red Dead Redemption 2).

### Cited Findings
- **Swink's definition.** Game feel is the tactile sensation of controlling a digital agent: mostly subconscious, and made of sights, sounds and instant response to action — [Swink, "Game Feel: The Secret Ingredient", Game Developer, 2007-11-23](https://www.gamedeveloper.com/design/game-feel-the-secret-ingredient)
- **The 100 ms figure, and how the sources disagree.**
  - A university lecture deck cites Swink's book (pp. 34 f.): controls need a response within about 100 ms to feel comfortable — [Uni Bayreuth GxD 07 deck](https://medienwissenschaft.uni-bayreuth.de/wp-content/uploads/GxD-07-Interfaces.pdf)
  - A review of the book applies the 100 ms to the whole loop instead: feedback, decision, action and the game's response — [book review, lizengland.com](https://lizengland.com/blog/wp-json/wp/v2/posts/1812)
  - A low-quality summary gives a human correction cycle of about 240 ms, with lag noticeable above 100 ms and real-time control broken above 240 ms — [agent-skills page (weak source)](https://agent-skills.md/skills/jarrodmedrano/jarrod-claude-skills/game-feel)
  - These framings conflict. Swink's 2007 article itself gives no timing numbers — [Swink](https://www.gamedeveloper.com/design/game-feel-the-secret-ingredient)
- **Swimming was the hard part of Mario 64.** Swink quotes Giles Goddard: much of Mario 64's animation existed before the game did, and the team spent a long time on swimming, which was harder than running to get feeling right — [Swink](https://www.gamedeveloper.com/design/game-feel-the-secret-ingredient)
- **Metaphor.** The metaphor you choose changes game feel a lot. Players bring a mental model of how a horse or a car should behave, and the controls must match it — [Swink](https://www.gamedeveloper.com/design/game-feel-the-secret-ingredient)
- **Cooper's tools for weight without sluggishness:**
  - keep anticipation short on player moves;
  - put the weight in a slow-out recovery (the sword swing);
  - add a cancel frame so the recovery only finishes when the player does nothing;
  - use recoil to show weight while the action stays instant.
  - Source: [Cooper excerpt](https://gamedeveloper.com/production/the-12-principles-of-animation-in-video-games)
- **Physics first, animation on top.**
  - David Rosen (Wolfire) gave "An Indie Approach to Procedural Animation" at the GDC 2014 Animation Bootcamp. It covers simple procedural techniques for interactive, fluid animation with very few keyframes, with examples from Overgrowth, Receiver and Black Shades — [GDC Vault](https://gdcvault.com/play/1020049/Animation-Bootcamp-An-Indie-Approach)
  - Forum viewers say responsiveness was built into the physics first and animation layered on top, that the talk leans on spring-like curves, and that Overgrowth's character uses 13 keyframes in total. That count is an unverified forum figure — [Unity Discussions thread](https://discussions.unity.com/t/an-indie-approach-to-procedural-animation-gdc-video-talk/538228)
- **Riders follow the mount.**
  - Tobias Kleanthous (Rockstar North) gave "Making the Believable Horses of Red Dead Redemption II" at GDC 2021. Reference footage showed real horses side-stepping, then leaning into a turn. The rider, and any passenger, is fed new animations based on the horse's animations — [PC Gamer, seen only as a search excerpt; the article body would not load](https://www.pcgamer.com/the-mind-boggling-work-that-went-into-red-dead-2s-incredibly-lifelike-horses)
  - An Unreal forum answer describes the same structure: an attachment bone animated with the horse drives helper bones on the rider, so the rider follows the horse without a mocap set for every variant — [Unreal Engine forums](https://forums.unrealengine.com/t/horse-riding-animation-synchronization/2687582)
- **Multiplayer limits freezes.** Sakurai would make hitstop slightly longer in Smash, but in free-for-alls a frozen fighter hands a third player a free hit, so he holds back — [Sakurai, Famitsu Vol. 490–491, Source Gaming translation, 2015-11-11](https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/)

### Inferences
- **The rider only reads, never steers.** The shark is the controlled body and its physics belongs to the client, so the rider should only read the shark's local state (turn rate, pitch, speed, boost, bites) and have no gameplay role. Then it can lag and overshoot on springs without adding input latency. Only the shark has to answer on the first frame.
- **React at once, follow through later.** A rider reaction that starts on the same frame as the shark's change, even a small one, reads as responsive. The large follow-through can come a few frames later.
- **Remote riders come from replicated shark motion.** Remote sharks arrive 150–300 ms late on bad networks. Driving each remote rider from its shark's replicated motion keeps them together, and sends no rider state over the network.
- **Skip the wind-up when an event arrives late.** When a remote one-shot event (a bite, a hit) arrives late, start the reaction at its contact pose and drop the anticipation. This follows Cooper's point that anticipation is the part players will least miss.

### Gaps
- Root motion (animation-driven) versus code-driven movement wasn't covered by anything I found beyond Rosen's physics-first approach.
- I couldn't reach the RDR2 talk's material on balancing a horse's realistic turning and momentum against responsiveness: PC Gamer wouldn't load, and I didn't fetch GDC Vault.
- I couldn't reach the text of Swink's book (its Model Human Processor chapter). The 100 ms and 240 ms figures come from secondary sources that frame them differently.

## 3. Layering and blending as a design tool

### Takeaway
Build a character from layers:
- a base loop (breathing);
- additive and partial-body layers on top (look-at, face, fatigue, fidgets);
- short blends between states.

Break repetition by varying timing and by spreading larger variations over several loops, not by repeating one fidget. Mario Kart 8's drivers are a good model for a rider: a base action, independent head tracking and facial expressions.

### Cited Findings
- **Cooper on layers.** Additive and partial-body animations put secondary motion (facial changes, fatigue over a run) on top of base actions — [Cooper excerpt](https://gamedeveloper.com/production/the-12-principles-of-animation-in-video-games). His Fluidity fundamental covers blending and transitions, seamless cycles and settling — [gameanim.com, via search summary](https://www.gameanim.com/?p=52801)
- **AnimSchool on idles** (Seth Kendall, game animation instructor, 2024-06-14 per the URL) — [AnimSchool blog](https://blog.animschool.edu/2024/06/14/breathing-life-into-idle-animations):
  - The base loop is usually a breathing cycle (back and forth, tensing and relaxing). It should loop cleanly as a "ground texture".
  - Add macro variations spread over three to six loops, and don't repeat one fidget several times.
  - Blend and overlap fidgets so the character never fully stops.
  - Vary timing and frequency to create contrast and draw the eye.
  - Layer the motion: the body's up-and-down as the base, a slight head shake, and accessories jingling. The layers should complement each other.
  - The hips drive the motion, which overlaps up the spine and through the arms.
- **A vendor guide's numbers.** A commercial mocap vendor's guide says fidgets usually play as short additive clips over the base idle, that additive layers give more variety for less memory, and that breathing should move the body only about 1–2 cm vertically — [MoCap Online idle guide (vendor source, matched to this site by a search summary, numbers not corroborated)](https://mocaponline.com/blogs/mocap-news/idle-animation-game-dev-guide)
- **Naughty Dog.** Their character talk for *Uncharted: Drake's Fortune* describes separate layers for independent actions (moving, breathing, facial animation) blended into the final pose — [Naughty Dog slides on SlideShare, seen via search summary](https://www2.slideshare.net/naughty_dog/creating-a-character-in-uncharted-drakes-fortune)
- **Mario Kart 8.** A fan analysis splits driver animation into three layers that can be switched off independently: the base action, head tracking (the head turns toward other drivers and items as they pass) and facial expressions. The same fan source says the drivers' idle is slightly sped up on the Electrodrome track to match its music — [Supper Mario Broth (fan analysis)](https://www.suppermariobroth.com/tagged/mario%20kart%208)
- **A real blend length.** During hitstop, Smash takes four frames to blend from the first frame of the flinch into the hurt animation — [Sakurai, Source Gaming translation](https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/)
- **Variety at no cost.** Crowd tools play the same cycle from different start frames (animation offsets), so characters don't move in lockstep without needing extra data. The source is about offline rendering, but the trick carries over — [SuperRenders Farm article on crowd plugins](https://superrendersfarm.com/de/article/render-crowds-efficiently-anima-plugin-optimization)
- **Creature breathing.** Amy Drobeck's GDC 2013 Animation Bootcamp talk covered breathing life into virtual creatures, starting from the skeleton. I saw only its listing — [Game Developer video post](https://gamedeveloper.com/art/video-breathing-life-into-your-game-s-creatures-through-animation)

### Inferences
- **A layer stack for the rider:**
  1. a seated base pose for each shark size;
  2. a motion layer driven by the shark: lean into turns, pitch with dives and climbs, a push backwards on boost, a bob with the tail beat;
  3. an additive look-at toward the nearest threat, prey or player;
  4. the face (blinks and reactions, if the avatar's face allows it);
  5. one-shots for events (bite, hit, new tier) on a partial upper-body layer.
  Each layer can be dropped on its own on low-end phones.
- **Use the shark's clock.** Drive the rider's bob from the shark's swim clock, which the swimming body already has as its tail-beat phase, not from a fixed-length loop. It then never visibly repeats and always matches its shark.
- **Desynchronise riders.** Start each remote rider's loops at a random phase (the crowd-offset trick) so riders never move in sync.

### Gaps
- No source gave typical blend or crossfade lengths, such as 0.1–0.3 s. Roblox's default fade for `AnimationTrack:Play` is believed to be 0.1 s, but I didn't check Roblox's docs.
- I found no timings for idle breaks (how many seconds before a fidget plays). GamesRadar's piece on idles ("The deceptively complex art of just standing around") wouldn't load: [GamesRadar](https://www.gamesradar.com/deceptively-complex-art-doing-nothing-standing-around).

## 4. Readability: silhouettes, poses on small screens, exaggeration, holds, telegraphs

### Takeaway
Readability starts with design: distinct silhouettes, proportions, and blocks of colour and value. Then comes posing: simple, exaggerated and held long enough to register. It has to scale with how big the character is on screen; Sakurai deliberately makes hit vibration bigger when the camera is far away. Telegraphs on enemies should be longer than the anticipation on the player's own moves.

### Cited Findings
- **Cooper on readability:** proportions and colour blocking come first; posing is kept simple; clear silhouettes; "plusing" for distant cameras; poses held longer than in life; strong poses in recovery; longer telegraphs on NPCs — [Cooper excerpt](https://gamedeveloper.com/production/the-12-principles-of-animation-in-video-games). His Readability fundamental covers posing for game cameras, silhouettes, and collision and balance — [gameanim.com, via search summary](https://www.gameanim.com/?p=52801)
- **Team Fortress 2.** Valve's papers: Mitchell, Francke and Eng at NPAR 2007, and the GDC 2008 talk "Stylization with a Purpose". The details below come from a search summary of the paper and slides; I couldn't extract the PDF text myself.
  - Telling the classes apart is the core of the game, so the nine silhouettes were designed to be very distinct.
  - A gradient from dark feet to a bright chest pulls the player's eye to the weapon.
  - Red uses warm colours and Blu cool ones.
  - Rim highlights, not dark outlines, emphasise silhouettes.
  - Environments are kept low in contrast, so value contrast belongs to the characters.
  - Sources: [paper (Princeton course copy)](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf), [NPAR 2007 slides](https://cdn.fastly.steamstatic.com/apps/valve/2007/NPAR07_IllustrativeRenderingInTeamFortress2_Slides.pdf), [GDC 2008 slides](https://cdn.fastly.steamstatic.com/apps/valve/2008/GDC2008_StylizationWithAPurpose_TF2.pdf)
- **An opinion on value hierarchy.** A 2020 analysis argues TF2's strict value hierarchy keeps characters readable, and that Overwatch largely doesn't use one. This is third-party opinion — [Coelho-Kostolny, Medium](https://medium.com/@xavierck/character-readability-in-team-fortress-2-and-overwatch-68c41d454465)
- **Scaling reactions to screen size (Smash)** — [Sakurai, Source Gaming translation](https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/):
  - Hit vibration is scaled by the camera's distance: with a far camera, characters shake more than they would otherwise.
  - The vibration starts large and shrinks.
  - Grounded characters shake side to side and airborne ones up and down, because vertical shaking on the ground would sink feet into the stage.
  - Hurtboxes stay still, so the visual shake never changes whether attacks connect.
- **Mobile readability (Brawl Stars).** Supercell's GDC session "Making of a Brawler: Character Creation for Brawl Stars" frames its constraints as how a character reads in motion, at small size, in chaotic fights and next to dozens of other fighters. I saw only a teaser summary — [GameDev.net clip](https://gamedev.net/news/4113-making-of-a-brawler-character-creation-for-brawl-stars-clip-3/). A review credits the game with silhouettes and threat zones that still read on a cracked phone screen in bad light — [Orcz review](https://orcz.com/brawl-stars-review-is-this-the-best-quick-competitive-mobile-game/)

### Inferences
- **Poses must read as one shape.** A seated avatar on a large shark is a small part of a 6-inch phone screen. Rider poses need to read as a clear change of silhouette (arms up, body flattened, a hard lean), not as hand or finger detail. Save fine detail for close cameras: first person or zoomed in.
- **Scale reactions with the camera.** Make the rider's reactions bigger with camera distance, as Sakurai does. Push cheering and fear poses far enough to read when the shark is at its largest relative to the rider.
- **The shark's cues come first.** The rider must not compete with the shark's own bite cues and face. Following TF2's value hierarchy, keep the rider's value contrast below that of the shark's mouth and face.

### Gaps
- I found no primary source with numeric screen-size rules, such as a minimum pose size in pixels.
- I couldn't get the Brawl Stars talk beyond a teaser summary.

## 5. Game feel and juice: hitstop, recoil, camera shake vs character reaction, proportional response

### Takeaway
Hitstop (hitlag) is the best-documented technique with real numbers. Smash Ultimate:
- scales freeze frames linearly with damage, from a floor of about 6 frames up to a cap of 30 (0.5 s at 60 fps);
- shakes the victim, not the camera, more strongly when the camera is far;
- shortens freezes when more players are in the match.

Camera shake should grow faster than the impact (trauma squared), should have a direction, and should be used sparingly.

### Cited Findings
- **Sakurai's hitstop rules** — [Sakurai, Famitsu Vol. 490–491, Source Gaming translation, 2015-11-11](https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/):
  - Hitstop freezes both attacker and target for exactly the same time, to emphasise the impact.
  - More damage means a longer freeze, and there's a hard cap that no attack can exceed, needed for things like the Hammer and Final Smashes.
  - Modifiers vary by attack: more on Marth's sword tip, less on the blade's edge, less on projectiles, more on electric attacks.
  - Victims vibrate, and attackers slightly too.
  - The attacker keeps drifting at a tiny speed through the freeze, too small to see on any one frame. That drift can be removed per move, such as Mario's Up Special.
- **Smash hitlag formulas.** In frames at 60 fps, where d is the damage percentage — [SmashWiki: Hitlag](https://www.ssbwiki.com/Hitlag):
  - **Melee:** ⌊d/3 + 3⌋; electric 1.5× and crouch-cancel ≈0.67×, both on the victim only; cap 20.
  - **Brawl and Smash 4:** ⌊⌊(0.3846154·d + 5)·h·e⌋·c⌋, where h is a per-hitbox multiplier (default 1), electric is 1.5× on both fighters and crouch-cancel 0.67× on the victim; cap 30 (20 for a victim who is crouch-cancelling).
  - **Ultimate:** ⌊⌊⌊(0.65·d + 6)·h·e·s⌋·p⌋·c⌋, where s = 0.67 when shielding and electric and crouch-cancel apply to both fighters. The cap is 30 before p, a player-count reduction that skips freezes of 10 frames or less and 2-player matches.
  - The attacker freezes on the frame the hit lands. The victim freezes on the first frame of its flinch and shakes. An attack with no knockback gives no hitlag.
- **Nijman, "The Art of Screenshake"** (Control Conference, Amsterdam; reported 2014-01-02). He takes a dull side-scrolling shooter and shows 30 small tweaks that each improve it. The two reported here are shaking the screen slightly opposite to the player's fire, and a 33% chance that enemies explode harmlessly on death — [Game Developer, Alex Wawro](https://gamedeveloper.com/design/vlambeer-co-founder-shares-advice-on-building-better-action-games)
- **Eiserloh, "Math for Game Programmers: Juicing Your Cameras With Math"** (GDC 2016, SMU Guildhall). Gameplay adds to a "trauma" value from 0 to 1, which decays linearly. The visible shake is trauma raised to a power (squared, in one summary), sampled from Perlin noise so it moves smoothly — [GDC Vault](https://gdcvault.com/play/1023146/Math-for-Game-Programmers-Juicing), [Godot Recipes implementation](https://kidscancode.org/godot_recipes/3.x/2d/screen_shake/), [Bevy example based on the talk](https://bevy.org/examples/camera/2d-screen-shake/)
- **Swink on polish.** Polish is the effects that suggest physicality: particles, screen shake, shifts of view, squash and stretch. Their purpose is to show objects' physical properties through how they move and interact, and a little shake or a spray of particles can change a game's feel a great deal. Polish is also a time sink, so limit it to effects that serve the impression you want — [Swink](https://www.gamedeveloper.com/design/game-feel-the-secret-ingredient)
- **A counterpoint (anecdotal).** Developers on Reddit say some indie games overdo screen shake or the few-frame stop — [r/gamedev mirror](https://lr.in.psf.lt/r/gamedev/comments/yy79kh/juice_your_game_in_60_seconds)
- **Proportional response.** Game-feel writing agrees that a hit-stop's length should scale with how significant the impact is — [gamejuice article (low-quality site)](https://gamejuice.pages.dev/articles/hit-stop-frame-trick). Sakurai and the Smash formulas above are the primary evidence for it.

### Inferences
- **Worked numbers from Ultimate's formula.** A 1% hit freezes for 6 frames (0.10 s), 10% for 12 (0.20 s), 20% for 19 (0.32 s), and the 30-frame cap (0.5 s) arrives at about 37%. Melee freezes about half as long for the same damage: 6 frames at 10%. The template is: freeze = floor + slope × impact, capped. (This is arithmetic on SmashWiki's formulas.)
- **Freeze the picture, not the shark.** In this game, freezing the player's own shark would take away control and could fight the server's movement checks, since the client owns the physics. A safer version freezes or slows only what's drawn at the bite (shark head, rider, victim) for a few frames, the way Smash freezes poses while hurtboxes stay as they are.
- **Character reactions before camera shake.** On phones, prefer reactions on the characters (a rider jolt, the victim shaking) over shaking the camera. When the camera does shake, use trauma squared so small bites barely register, cap it, and give it a direction.
- **Keep freezes short with many players.** Sakurai's free-for-all point and Ultimate's player-count reduction both say: with 10–20 players, keep freezes short, so no shark or rider sits visibly frozen while others act.
- **Land it with the sound.** The game already plays sound effects on every event, and Swink counts sound as part of polish. Rider reactions should land on the same frame as the matching effect (for example a bite's crunch).

### Gaps
- I found no verifiable source for Nijman's specific numbers, such as his sleep or hitstop durations.
- I didn't verify what "Juice it or lose it" (Martin Jonasson and Petri Purho) contains.
- Sakurai's 2022 YouTube video on hitstop reportedly covers eight hit-stop techniques ([GoNintendo](https://www.gonintendo.com/contents/13581-sakurai-s-latest-game-dev-video-features-8-hit-stop-techniques)). I didn't check what they are.
- The Smash numbers come from a fighting game, where the freeze affects play. I found no figures for freezes in a 3D game with free swimming or flying.

## 6. Personality and appeal: emotion through animation without taking control away

### Takeaway
The cheapest well-attested way to keep an avatar expressive without taking control is a separate head and eye look-at layer, plus facial and partial-body reactions on top of whatever the player is doing. Mario Kart 8's head tracking and Naughty Dog's layers both work this way. Appeal and consistent exaggeration matter more than realism.

### Cited Findings
- **Mario Kart 8's look-at.**
  - Drivers' heads track other drivers and items as they pass, as a layer separate from the base action and the face — [Supper Mario Broth (fan analysis)](https://www.suppermariobroth.com/tagged/mario%20kart%208)
  - A review describes drivers exchanging glances as they pass — [MobyGames](https://www.mobygames.com/game/65975/)
  - This look-at became the "Luigi Death Stare" meme — [Uproxx](https://uproxx.com/?p=540155)
- **Cooper on expression.** Secondary actions such as facial changes in combat and on damage, and fatigue layered over a run. Appeal is not attractiveness, and enemies need it too — [Cooper excerpt](https://gamedeveloper.com/production/the-12-principles-of-animation-in-video-games)
- **Metaphor.** The metaphor sets what players expect of a character's motion — [Swink](https://www.gamedeveloper.com/design/game-feel-the-secret-ingredient)
- **Proportions as character.** Alexander Bereznyak (Ubisoft, IK Rig) has said a character's scale and proportions can be changed to express traits like strength and health, and that the motion style reflects them — [80.lv, via search summary](https://80.lv/articles/how-ubisoft-revolutionises-animation-in-games)
- **Riders in RDR2.** The rider's animations are fed from the horse's — [PC Gamer, via search excerpt](https://www.pcgamer.com/the-mind-boggling-work-that-went-into-red-dead-2s-incredibly-lifelike-horses)

### Inferences
- **Rider emotions from game state:**
  - **danger:** look at the nearest threat (a hunter, a bigger shark), lean back and grip;
  - **hunting:** look at the prey before a bite and lean forward;
  - **speed:** at high speed or on boost, flatten, with perhaps one arm thrown up for joy;
  - **a fall or death:** a held, exaggerated fear pose (holds read, per Cooper).
- **Use the existing events.** All of these can come from events and states the game already raises for the HUD and sound (bites, new tiers, hunters, deaths), and none of them blocks input.
- **No voices.** The project's rule is that people never get voices, so faces and poses must carry the emotion.

### Gaps
- I found no primary sources on how a rider or passenger shows emotion (fear, joy) in games.
- I found nothing official on how Nintendo builds Mario Kart 8's head tracking; only fan analysis.

## 7. Animating characters whose body shapes vary a lot

### Takeaway
Engines handle varied proportions by sharing the rotations from common animations and solving the contacts again with IK goals: pelvis height, hands on props, feet on the ground. Ubisoft's IK Rig went further and argued for generating poses procedurally instead of baking motion for each rig.

### Cited Findings
- **Unreal's approach.**
  - Retargeting changes only bone translation; rotation always comes from the animation — [Epic docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-retargeting-in-unreal-engine)
  - The usual setup puts the pelvis in an animation-based mode, so hip height follows each character, and takes the rest of the skeleton from the target mesh's proportions — [Ask Unreal Anything: Animation, 2022-07-13](https://forums.unrealengine.com/t/ask-unreal-anything-animation-july-13-2022-at-11am-edt/598687/97)
  - A separate "Hand IK" bone chain keeps the hands on props such as a rifle while the body retargets — [UE 4.27 docs](https://docs.unrealengine.com/4.27/AnimatingObjects/SkeletalMeshAnimation/AnimationRetargeting)
  - UE5's IK retargeting moves animation between characters of different proportions, at runtime or offline — [Epic IK Rig docs](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-ik-rig?lang=en-US). Its retarget asset uses Pelvis, FK Chain and IK Goal operations in most cases — [Unreal forums](https://forums.unrealengine.com/t/preferred-retargeting-workflow-for-meshes-with-different-proportions-using-the-same-skeleton/2675308)
- **Ubisoft's IK Rig** (Alexander Bereznyak, GDC 2016, "IK Rig: Procedural Pose Animation"):
  - it exports IK goal positions instead of baking every bone's translation;
  - it generates motion on the fly instead of trying to anticipate every combination;
  - it rests on the argument that shared rigs limit variety, because captured animation only fits the rig it was made on.
  - Sources: [GDC Vault](https://gdcvault.com/play/1022984/IK-Rig-Procedural-Pose), [Level1Techs thread](https://forum.level1techs.com/t/ubisofts-ik-rig-runtime-animation/104998), [80.lv](https://80.lv/articles/how-ubisoft-revolutionises-animation-in-games), [gameanim.com interview, 2016-04-12](https://www.gameanim.com/2016/04/12/interview-alexander-bereznyak/) (talk content seen only through these summaries)
- **Research.** ReConForM (2025) keeps contacts between characters of different body shapes using adaptive constraints, not fixed rules — [arXiv 2502.21207](https://www.arxiv.org/pdf/2502.21207)
- **Maya.** IK goals reach differently depending on the target character's scale, and there's a setting to control it — [Autodesk Maya 2014 docs](https://download.autodesk.com/us/maya/Maya_2014_GettingStarted/files/GUID-9F8D22A6-94BA-4E53-A3D2-6DB745741131.htm)
- **Two philosophies.** Unreal transfers one shared library of animations, while Ubisoft's IK Rig generates poses per character. Which suits user-made avatars depends on how far their proportions vary.

### Inferences
- **Rotations transfer, contacts don't.** For riders, author poses as joint rotations, which carry over to any R15 proportions. Solve the contacts as IK goals attached to the shark: the seat on its back, hands on the dorsal fin, legs around its body. Scale them by each avatar's measured hip height and arm length.
- **Avoid self-contact poses.** Hands on hips, hands to the face or arms hugging the torso clip into wide avatars and float off thin ones. Open poses avoid that and also read better as silhouettes.
- **Test the extremes.** Try riders on extreme avatars (tiny, very tall, very wide, blocky R6), since shared animations break first at the extremes, as Ubisoft argued.

### Gaps
- I didn't research Roblox specifics here: R15 scale values, how Roblox animations play across body types, and IKControl.
- I found no source on how particular games with user-made or varied avatars (Roblox titles, Fortnite skins, Sea of Thieves) keep animation looking right. The Ubisoft talk itself wasn't available, only summaries of it.

## 8. Animation for mobile and multiplayer: what to simplify, how many animations, procedural vs hand-keyed

### Takeaway
Small teams rely on a few strong poses plus procedural motion (Rosen: very few keyframes), and spend polish only where the player feels it most. On mobile the cost is mostly skinning and how often skeletons update, so distant and remote characters update less often and with fewer bones. Multiplayer is another reason to keep freezes short and to scale effects with the player count.

### Cited Findings
- **Few keyframes, procedural motion.** Rosen's GDC 2014 talk used very few keyframes plus procedural motion — [GDC Vault](https://gdcvault.com/play/1020049/Animation-Bootcamp-An-Indie-Approach). The figure of 13 keyframes for Overgrowth's character is an unverified forum claim — [Unity Discussions](https://discussions.unity.com/t/an-indie-approach-to-procedural-animation-gdc-video-talk/538228)
- **Budget polish.** Polish takes a lot of time; spend it on the effects that matter — [Swink](https://www.gamedeveloper.com/design/game-feel-the-secret-ingredient)
- **Mobile performance anecdotes.** These come from forums and blogs and are Unreal-based; which claim belongs to which forum thread is approximate.
  - A level-of-detail manager can skip skeleton updates on low-priority NPCs and crowds, and at a distance update only the major bones (spine, head, arms, legs) and skip fingers and neck — [blog, 2015](https://peyman-mass.blogspot.no/2015/02/)
  - On mobile, CPU skinning dominated at about 1.5 ms per character. The number of bones actually skinned matters more than the raw bone count. A crowd of about 400 needs fewer bones, compressed animation and lower-poly meshes — [Unreal forums: crowd thread](https://forums.unrealengine.com/t/crowd-performance-optimisation/343502), [mobile skeletal thread](https://forums.unrealengine.com/t/skeletal-animation-mobile/219071)
  - A vendor guide suggests under 40 bones per character on mid-range phones and about 10 at a distant level of detail. It also recommends update-rate optimisation and updating only when rendered, and using vertex-shader or blend-shape motion for cloth and hair rather than simulated bones — [MoCap Online mobile guide (vendor source)](https://mocaponline.com/blogs/mocap-news/mobile-game-animation-guide)
- **Multiplayer.** Sakurai holds back hitstop in free-for-alls — [Source Gaming](https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/). Ultimate cuts hitlag as the player count rises — [SmashWiki](https://www.ssbwiki.com/Hitlag)
- **LOD artefacts show.** Even polished games show them: Toads' heads visibly bob near a level-of-detail boundary in Mario Kart 8 — [Supper Mario Broth (fan analysis)](https://www.suppermariobroth.com/tagged/mario%20kart%208)
- **Elegance.** Cooper makes the efficiency of the animation system one of his five fundamentals — [gameanim.com, via search summary](https://www.gameanim.com/?p=52801)

### Inferences
- **A minimum rider set for a small team:**
  - one seated base pose for each shark size class, or one pose plus IK;
  - lean, pitch and bob generated from the shark's state;
  - an additive look-at;
  - about 4–6 one-shot reactions on the upper body: bite, being hit, boost, new tier, fear or a near miss, and death.
  The rider never walks, so it needs no locomotion set. This is inference, not sourced.
- **Remote riders cost no network.** Animate them on each client from the shark motion that's already replicated. Beyond a distance, drop fingers and face, update less often, and finally fall back to the base pose with no layers.
- **Cap one-shots.** With 10–20 players, limit how many rider one-shots play at once, and put the local player's rider first.

### Gaps
- I found no credible source on how many animations a small team really needs. The minimum set above is my inference.
- I found no measurements of Roblox's Animator and Humanoid animation cost on phones.
- On the trade-off between procedural and hand-keyed animation, I found only Rosen's talk listing and forum summaries of it.
