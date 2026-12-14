# How games animate swimming sharks and fish: shipped examples, how they were received, and the real-time techniques behind them

Notes compiled 2026-11-01. Each finding carries a tag for its source type, so facts can be told apart from opinions:

- **[Dev]**: a developer's own statement (talk, interview, dev vlog).
- **[Dev-informed]**: a journalist's write-up built from interviews with the developers.
- **[Docs]**: engine or official documentation.
- **[Critic]**: a professional review. Opinion.
- **[Player]**: a forum, Steam or store post. Opinion or anecdote.
- **[Vendor]**: marketplace marketing. Unmeasured claims.
- **[Fan wiki]**: a fan-maintained page.
- **(excerpt)**: the claim was seen only in a search-result excerpt. The page itself was not opened, or failed to load, so the wording may be out of context.

Hungry Shark appears only as a reference for qualities, such as how its motion and controls are received. Nothing here describes how to reproduce its designs.

## 1. Shark games: how their sharks turn, bend, roll and bite, and how players and critics react

### Takeaway
The best-documented shark motion in a shipped game is Sea of Thieves' AI shark. It never stops, it swims in arcs, its turn rate is capped at speed, and it slows for tight corrective turns before it accelerates into an attack. Its animation is driven from the movement speed. Maneater's shark was keyframed by hand, with the animators thinking about force, momentum and mass. Critics of 3D shark games complain far more about camera, lock-on and steering precision (Maneater, Jaws Unleashed, Hungry Shark World on Switch) than about body animation. Bites that visibly whiff, tank-like turning and sharks clipping through terrain are the motion failures named most often.

### Cited Findings

**Sea of Thieves (Rare): sharks and the Megalodon**
- [Dev-informed] Sharks only operate within a short range and spawn in when needed. They are designed to stalk players who stay in the water too long, to keep players from idling there. — [Tommy Thompson, AI and Games, Game Developer, 12 Jun 2019 (Part 2)](https://www.gamedeveloper.com/design/the-secrets-of-skeleton-and-shark-ai-in-sea-of-thieves-part-2-of-4-)
- [Dev-informed] A 2D navmesh doesn't scale to water volumes. Rare built a custom underwater navigation system that plugs into Unreal's existing navigation, movement and AI-controller code. — [same](https://www.gamedeveloper.com/design/the-secrets-of-skeleton-and-shark-ai-in-sea-of-thieves-part-2-of-4-)
- [Dev-informed] Locomotion rules, all from the same source:
  - The shark can't stop moving. The AI imitates this with frequent small direction corrections at varying speeds.
  - Unless it's attacking, the shark swims in arcs of a given diameter toward a target. The turning rate follows from the arc, and designers tune the speed along it.
  - The speed value goes to the movement component so the animation matches the current speed.
  - Turn rates are capped so the shark can't turn sharply at high speed.
  - When attacking, it slows down for tight corrective turns, lines up with the player, then speeds up again, and never fully stops.
  - Small overshoots are allowed if there's no obstacle. The author says this makes the movement look more natural.
  - Depth changes use a simple Bézier curve.
  - Whisker-like sensors and Unreal's Environment Query System keep sharks from swimming face-first into boats. Beaching on islands was a bigger problem during development.
  - [Source](https://www.gamedeveloper.com/design/the-secrets-of-skeleton-and-shark-ai-in-sea-of-thieves-part-2-of-4-)
- [Dev-informed] The Megalodon is essentially a larger version of the shark AI, retargeted to attack ships:
  - Timers schedule its behaviours: surfacing to swim beside the ship, swimming under the hull, and taking a large chunk out of it.
  - Custom VFX make its fin and the top of its body easier to see at the surface, so players can target it.
  - Its development codename was "Tiny Shark", chosen to mislead data miners.
  - Andy Bastable was largely responsible for it.
  - [Source: Thompson, Game Developer, 19 Jun 2019 (Part 3)](https://www.gamedeveloper.com/design/how-megaladons-krakens-and-skeleton-ships-work-in-sea-of-thieves-part-3-of-4-)
- [Dev] (excerpt) Andy Bastable presented at Unreal Fest Europe 2018 on how the team built the AI that drives the sharks' movement. — [3DVF](https://3dvf.com/actualite-23349-sea-of-thieves-studio-rare-detaille-ia-requins-html/)

**Maneater (Tripwire Interactive, 2020)**
- [Dev] Game Director Bill Munk said all of the shark and wildlife animation was keyframed by hand, not motion-captured. The team tried to convey water resistance and floating through the keys, which required "thinking about force, momentum, where force is created, and where it's going." — [80.lv, 31 Jul 2020](https://80.lv/articles/sharks-and-blood-how-maneater-was-developed)
- [Dev] Munk read academic studies on what each shark fin does and watched a lot of wild-shark footage. Mass changes how the shark swims: a large, evolved shark should feel more powerful than a baby bull shark in shallow water. Mass also affects grappling and damage. The human characters were motion-captured, with a rope around the performers' waists to simulate drag in shallow water. — [80.lv](https://80.lv/articles/sharks-and-blood-how-maneater-was-developed)
- [Critic] Game Informer (Andrew Reiner, 22 May 2020, 8/10) found several things:
  - The shark is easy to steer in open water and tight caves, but becomes hard to control in combat.
  - Even with lock-on, you often lose track of your target.
  - Bites flail and mostly catch water.
  - Boss fights against orcas and sperm whales look like a chaotic mess.
  - The moveset is a tail whip, a dodge roll and more biting.
  - Its land movement, bouncing along the ground and lunging at people, is handled very well.
  - [Source](https://gameinformer.com/review/maneater/maneater-review-king-of-the-sea)
- [Critic] GameCritics (C.J. Salcedo, 30 May 2020, PS4, 7.5/10) found moving through the water excellent but the camera sometimes bothersome. Swimming felt like a bloody interactive documentary, and frame rate and resolution dropped. — [GameCritics](https://gamecritics.com/c-j-salcedo/maneater-review/)
- [Critic] (excerpt) Common Sense Media says the camera controls sometimes make it hard to truly stalk your prey. — [Common Sense Media](https://www.commonsensemedia.org/game-reviews/maneater)

**Hungry Shark Evolution and Hungry Shark World (Future Games of London / Ubisoft), qualities only**
- [Critic] Nintendo Life reviewed Hungry Shark World on Switch (Gavin Lane, 25 Jul 2018, 5/10):
  - The left stick steers, ZR gives a brief speed boost, and ZL chews larger prey.
  - Movement feels somewhat imprecise at first.
  - The reviewer wanted to zoom out, and found their own shark hard to make out when the screen got busy.
  - Base gameplay is fast and satisfying, if repetitive.
  - [Source](https://www.nintendolife.com/reviews/switch-eshop/hungry_shark_world)
- [Critic] Pocket Gamer reviewed Hungry Shark World on mobile (Harry Slater, 6 May 2016, 4/5). A floating virtual joystick moves the shark, tapping the screen fires a rechargeable boost, and biting something outside your size range costs you. — [Pocket Gamer](https://www.pocketgamer.com/hungry-shark-world/review)
- [Docs/Critic/Player] (excerpts) Hungry Shark Evolution offers both tilt and tap/touch steering, per the App Store listing. AppGamer calls tilt the most fun way to play, and a TouchArcade forum user rated the tilt controls "pretty good". Older AppSpy reviews of earlier entries praised maneuverable tilt controls (Part 2) and fluid tilt or touch controls (Part 3). — [App Store](https://apps.apple.com/app/535500008); [AppGamer](https://www.appgamer.com/hungry-shark-evolution/reviews/); [TouchArcade forum](https://toucharcade.com/community/threads/163192); [AppSpy Part 2](https://www.appspy.com/hungry-shark-review); [AppSpy Part 3](https://www.appspy.com/reviews/hungry-shark-part-3-review/)

**Jaws Unleashed (Appaloosa Interactive, 2006)**
- [Critic] (excerpt) Wikipedia's review table lists GameSpot at 3.8/10. — [Wikipedia](https://en.wikipedia.org/wiki/Jaws_Unleashed)
- [Critic] (excerpts) Critics singled out the steering and the camera:
  - GamesRadar lists tank-like controls as a con. The page failed to load, so this rests on the excerpt alone.
  - WorthPlaying describes unwieldy controls and a camera that keeps changing your direction.
  - Cheat Code Central says the shark isn't very maneuverable and the camera angles are limiting.
  - An earlier WorthPlaying preview described the scheme: point the shark the way you want to go and hold an accelerate button.
  - [GamesRadar](https://gamesradar.com/jaws-unleashed-review); [WorthPlaying review](https://worthplaying.com/article/2006/8/5/reviews/35162-xbox-review-jaws-unleashed/); [Cheat CC](https://cheatcc.com/articles/jaws-unleashed-review-preview-for-playstation-2-ps2-psx2/); [WorthPlaying preview](https://worthplaying.com/article/2006/5/11/previews/33242-ps2xboxpc-preview-jaws-unleashed/)

**Depth (Digital Confectioners, 2014; asymmetric sharks vs divers)**
- [Critic] Power Up Gaming (Jake Richards, 2 Nov 2014) described the sharks this way:
  - A shark charges, clamps its jaws on a diver and shakes him violently.
  - Sharks ram walls and ceilings to open new routes of attack.
  - A shark that's been shot dead goes limp and drifts.
  - Playing a diver is frightening because a shark can appear out of the gloom and lunge at any moment.
  - Prowling as a shark is exhilarating.
  - [Source](https://powerupgaming.co.uk/2014/11/02/depth-review/)
- [Dev] (excerpt) The official press page credits an Animation Director (Alex Yao) and several animators. — [depthgame.com/press](https://www.depthgame.com/press)
- [Critic] (excerpt; the page it came from wasn't identified) IGN scored it 7.7 and called it fast, fun and frantic for both roles. GameSpot gave it 5/10, a criticism of its design rather than its controls. The Metacritic aggregate is about 65. The search listing that produced this included [Wikipedia: Depth](https://en.wikipedia.org/wiki/Depth_(video_game)) and [Metacritic](https://legacy.prod.metacritic.com/game/pc/depth).

**Stranded Deep (Beam Team)**
- [Player/Dev] (excerpt) The official forum has a "[Known Issue]" thread on sharks clipping through land and objects. Players report sharks grabbing them in ankle-deep water or through the shoreline. Sleeping or a storm can reset a stuck shark; this is a player workaround, not a fix. — [Stranded Deep forum, known issue](https://forums.strandeddeepgame.com/t/known-issue-sharks-clipping-through-land-and-objects/519); [ankle-deep thread](https://forums.strandeddeepgame.com/t/sharks-grabbing-you-through-land-ankle-deep-water/516)
- [Dev] (excerpt) The console update 2121 release notes list an improved Tiger Shark animation. — [Stranded Deep forum](https://forums.strandeddeepgame.com/t/console-update-2121-release-notes-and-info/6381)

### Inferences
- **The camera is the most consistent failure point**, more than body animation. Maneater (camera and lock-on), Jaws Unleashed (a camera that changes your direction) and Hungry Shark World on Switch (losing your shark in busy scenes) are all faulted for it. On a phone, camera follow and target framing deserve as much attention as the spine.
- **Sea of Thieves' rules map onto a momentum-driven spine.** Those rules are: never stop, follow arcs, cap the turn rate at speed, slow down to turn tightly, then accelerate, and allow some overshoot. A follow-the-leader spine shows the arc and the overshoot as visible body curvature without extra animation work. The same rules could drive AI sharks and large fish.
- **Steering must not turn into "tank" or "imprecise" steering.** Critics penalise that directly (Jaws Unleashed, Hungry Shark World early on). This suggests letting the head or root respond quickly to input while the body visibly lags, so the bend shows momentum without delaying control.
- **Bites need to read clearly.** Game Informer's complaint that bites flail and mostly catch water suggests bites should be legible and confirmed by clear feedback, more than they need extra animation detail.
- **AI sharks need terrain awareness.** Stranded Deep's clipping complaints and Sea of Thieves' whiskers and beaching problems show that terrain-aware steering is part of what makes a shark look alive. A shark that passes through land breaks the threat.

### Gaps
- **Several named games turned up no usable motion sources:** GTA V's sharks, Shark Attack Deathmatch 2, the "Shark Simulator" titles, Feed and Grow: Fish, and SharkBite and other Roblox shark games. For SharkBite, searches returned only SEO and spam pages. For Feed and Grow, an excerpt said the early-access developers planned "new animations", but its source page wasn't identified, so it is excluded.
- **No developer source on Hungry Shark's animation** (rig, procedural or keyed, turning or bending) was found. Reviews discuss controls, boost and progression, not body motion.
- **No source describes banking or roll** in any of these shark games. Maneater's turning, bend and fin technique is undocumented beyond "hand-keyed with force and momentum". Whether it layers procedural bend or IK on top is unknown.
- **Maneater 2:** a search listing dated 4 Sep 2026 says it was announced ([playday.one](https://playday.one/2026/09/04/sharkpg-maneater-2-announced/)). This was not verified, and nothing about its animation was found.
- **Depth's control scheme** (short and long lunges, thrashing the mouse) appeared only in an unattributed excerpt, so it is not reported as fact.

## 2. Other games with notable swimming creatures, and what reads as alive

### Takeaway
ABZÛ, the most praised "living ocean", animated most fish without skeletons. It used procedural motion in the material (vertex animation) plus morph-target poses, with per-fish phase and speed variation, and drove schools mathematically to reach about 10,000 fish. Endless Ocean is praised for smooth creature motion, though not unanimously. Subnautica 2's Collector Leviathan drives its tentacles with Unreal physics, physical animation and Control Rig. A Subnautica 2 player request criticises large creatures that turn by pivoting rigidly. As in the shark games, the camera is the usual complaint about underwater control (Monster Hunter Tri).

### Cited Findings

**ABZÛ (Giant Squid, 2016, Unreal Engine 4)**
- [Dev] The GDC 2017 talk "Creating the Art of ABZÛ" (Matt Nava, creative director) lists the challenges as animating vast numbers of fish, simulating large dynamic kelp forests, and modelling undersea lighting. — [GDC Vault](https://gdcvault.com/play/1024409/)
- [Dev] The team's methods, per an 80.lv interview with Matt Nava (9 Dec 2016):
  - Most fish use procedural motion in their materials combined with morph-target posing, which avoids the cost of a skeletal rig per fish. This let them render schools of tens of thousands of fish dynamically.
  - The diver uses skeletal animation and a complex state machine.
  - Kelp uses a rope simulation with tidal forces.
  - The team had no dedicated animator.
  - Fish designs were simplified to each species' most iconic features, to reduce visual noise.
  - [Source](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- [Docs] Godot's "Animating thousands of fish" tutorial reproduces ABZÛ's technique and credits the GDC talk. The full technique is described under question 3. — [Godot docs](https://docs.godotengine.org/en/stable/tutorials/performance/vertex_animation/animating_thousands_of_fish.html)
- [Dev-informed] (excerpt) A 2016 hands-on preview reports the team went from about 100 on-screen fish to 10,000 by driving schools with mathematical equations instead of simulating each fish. — [God is a Geek](https://godisageek.com/2016/07/abzu-e3-hands-on-preview/)
- [Player] (excerpt) A 2016 Steam thread claims ABZÛ's fish AI surpassed Subnautica's. Fan opinion. — [Steam](https://steamcommunity.com/app/264710/discussions/0/360671352682049454/)

**Subnautica, Below Zero and Subnautica 2 (Unknown Worlds)**
- [Dev] (excerpt) In Subnautica 2 Dev Vlog #3, "Creating the Collector Leviathan" (16 Sep 2025), a senior technical animator says the tentacles' general movement runs in Unreal's physics system. Player and vehicle interactions additionally use physical animation and Control Rig. The name is spelled "Stefan" or "Stefaan" Sorensen in different sources. — [Dev vlog video](https://www.dailymotion.com/video/x9ru50a); [Notebookcheck](https://www.notebookcheck.net/Subnautica-2-reveals-Leviathan-Collector-in-the-latest-dev-vlog.1116957.0.html)
- [Fan wiki] (excerpt) The Collector's animator used UE5's Control Rig for the first time in the franchise, since the earlier games were made in Unity. The tentacles grab, crush and swat with procedural physics rather than scripted animation. The wiki is internally inconsistent. — [thegameswiki](https://thegameswiki.com/subnautica-2/wiki/collector-leviathan)
- [Player] (excerpt; the page returned HTTP 403) A Subnautica 2 feedback-board request says large creatures' turns look like rigid pivots around a central origin using plain slerp, and asks for physics-based procedural movement. — [Subnautica 2 feedback board](https://subnautica2.nolt.io/13132)

**Endless Ocean series (Arika / Nintendo)**
- [Critic] (excerpts) Reviews of the first game:
  - Nintendo World Report: from tiny squid to huge animals, the detail is right and the animation is very smooth.
  - Gamereactor: the sea animals look great and move nicely, while the human divers look stiff.
  - VideoGamer dissents, calling the animation rather poor.
  - [NWR](https://www.nintendoworldreport.com/review/15194/endless-ocean-wii); [Gamereactor](https://www.gamereactor.eu/?p=2565); [VideoGamer](https://www.videogamer.com/?p=164162)
- [Critic] (excerpt) Of Blue World, Stars and Stripes says players often ignore their diver and just watch the animals. Of the 2024 Luminous, NY Game Critics describes whales gliding gracefully through open water. — [Stripes](https://www.stripes.com/living/endless-ocean-blue-world-relax-and-enjoy-the-view-1.migrated); [NY Game Critics](https://nygamecritics.com/2024/07/02/the-insight-endless-ocean-luminous-has-plenty-of-underwater-spectacles-but-how-long-will-you-play/)

**Beyond Blue (E-Line Media, 2020)**
- [Dev] (excerpts) An in-house ocean scientist worked with the artists and animators on creature accuracy, and the team consulted seven marine-science experts and drew on BBC footage. — [PlayStation Blog](https://blog.playstation.com/?p=332113); [TechRaptor](https://techraptor.net/gaming/features/beyond-blue-e-line-bbc-collaboration)
- [Critic] (excerpts) Reviews were mixed. One praised the realistic animal behaviour, while another said the technical execution doesn't do the subject justice. Which outlet said which was not verified. — [God is a Geek](https://www.godisageek.com/reviews/beyond-blue-review); [Finger Guns](https://fingerguns.net/reviews/2020/06/23/beyond-blue-ps4-review-a-whale-of-a-time/)

**Monster Hunter Tri (Capcom, 2009/2010), underwater hunts**
- [Critic] (excerpts) Reviewers liked the swimming but criticised the camera:
  - The camera sets your swim direction, so to dive you first have to reposition the camera, which is costly against a boss.
  - The camera doesn't stay behind the character.
  - Vertical movement makes early fights harder.
  - [God is a Geek](https://godisageek.com/2010/08/monster-hunter-tri/); [Den of Geek](https://www.denofgeek.com/games/monster-hunter-tri-nintendo-wii-review); [Nintendo Everything](https://nintendoeverything.com/monster-hunter-tri-review/). The excerpts didn't tie each comment to an outlet.
- [Dev] (excerpt) The director said underwater combat took too much development time away from other parts of the game. The excerpt says it was not carried forward, though Tri G and 3 Ultimate kept it. — [Wikipedia](https://en.wikipedia.org/wiki/Monster_Hunter_Tri)

**Dave the Diver (Mintrocket, 2023, Unity)**
- [Dev] (excerpt) Director Jaeho Hwang describes mixing pixel art with 3D in places, such as the underwater backgrounds. — [Game Developer](https://www.gamedeveloper.com/design/dave-the-diver)
- [Player] (excerpt) Players speculate that small fish are pixel art or voxels while big bosses are 3D models. Unverified. — [Steam](https://steamcommunity.com/app/1868140/discussions/0/3814034217016826784)

**Rain World (Videocult) and Spore (Maxis)**: procedural creatures, not aquatic. The techniques are covered under questions 3 and 6.
- [Dev] (excerpt; the page it came from wasn't confirmed, but the search listing was led by Wikipedia) Rain World's creatures are several sprites puppeted by real-time algorithms rather than playing pre-made animations. — [Wikipedia](https://en.wikipedia.org/wiki/Rain_World)

### Inferences
- **What reads as alive in ABZÛ** is cheap procedural motion with individual variation: each fish has its own phase and speed, the wave is concentrated in the rear body, and schools behave at scale. Expensive per-fish rigs are not part of it. This fits a game where fish are server data drawn from pooled meshes.
- **Rigid pivoting is noticed by players.** The Subnautica 2 request shows that players notice large creatures that turn by rotating rigidly instead of bending. That supports a bending spine for the player sharks, the most-watched bodies on screen.
- **Underwater 3D games keep failing on camera and vertical steering** (Monster Hunter Tri, Maneater). This reinforces question 1: camera design is a first-class part of swim feel.

### Gaps
- **No developer source confirms that the original Subnautica's or Below Zero's leviathans use procedural spines.** The brief assumes they do. Searches for Unity component names known from modding found nothing citable, and the ECCLibrary README doesn't describe them.
- **Not covered:**
  - Ecco the Dolphin's animation: no relevant source was found.
  - Monster Hunter's swimming-monster animation: reviews cover only the player's controls.
  - Spore's aquatic creatures: no source was found.
  - Dave the Diver's fish animation pipeline: not documented.
- **Beyond Blue's animation method** (keyframe or mocap-style reference) was not documented in the sources found.

## 3. Techniques and their trade-offs

### Takeaway
Sources document three families of technique:
- **Keyframed clips:** Maneater, hand-keyed with physical reasoning. Spore made keyframes retargetable through IK.
- **Procedural motion:** ABZÛ's rear-masked travelling cosine wave in the vertex shader. Follow-the-leader chains with distance and angle constraints, from the widely copied argonaut devlog. Rain World's code-puppeted creatures. Rosen's "few keyframes plus procedural" approach.
- **Physics-driven motion:** Subnautica 2's tentacles, and spring or jiggle bones for secondary motion.

Sea of Thieves shows how locomotion should drive animation: the movement component owns speed and turning, and the animation follows the speed.

### Cited Findings
- [Docs] **Vertex-shader swimming, the ABZÛ method, as documented by Godot:**
  - Four cosine motions are applied to model-space vertices:
    - **Side to side:** a cosine of time offsets x.
    - **Pivot:** a yaw of about cos(time) × 0.1, kept small so the fish doesn't spin.
    - **Wave:** an x offset of cos(time + body), where "body" runs from 0 at the tail to 1 at the head, so the wave travels along the body.
    - **Twist:** a roll about the spine of about cos(time + body) × 0.3.
  - A smoothstep mask confines the wave and twist to the rear half, "since real fish swim mainly with their rear bodies".
  - The twist is blended with mix() rather than multiplied by the mask, because multiplying would shrink the fish.
  - Each instance gets a random phase offset (2π × random) and a random speed of 50–150%. Because the motion depends only on time, a per-fish time offset is enough to desynchronise a school.
  - [Source](https://docs.godotengine.org/en/stable/tutorials/performance/vertex_animation/animating_thousands_of_fish.html)
- [Dev] **Material-driven motion plus morph targets** (ABZÛ): used instead of a skeletal rig per fish. — [80.lv](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- [Docs/community] (excerpts) **Follow-the-leader spine chains:**
  - A widely copied devlog by "argonaut" ([YouTube qlfh_rv6khY](https://www.youtube.com/watch?v=qlfh_rv6khY)) is credited by a cables.gl patch and by Princeton's ChuGL fish example.
  - The ChuGL example builds a fish from a chain of vertebrae. Each point is held a fixed distance from the previous one, and curvature is limited by an angle constraint. The body outline comes from Catmull-Rom splines, with trail renderers for fins.
  - An Observable notebook implements the same chain, resolved outward from a fixed joint.
  - [ChuGL fish.ck](https://chuck.cs.princeton.edu/chugl/examples/deep/fish.ck); [cables.gl](https://cables.gl/p/ocCn6p); [Observable](https://observablehq.com/@real-john-cheung/procedural-animation-1)
- [Dev-informed] **Locomotion drives animation, not the other way round** (Sea of Thieves sharks):
  - Movement follows arcs with turn-rate caps at speed.
  - Designers tune the speed along each arc, and that speed goes to the movement component so the animation matches.
  - Depth changes are blended in with a Bézier curve.
  - The article doesn't mention root motion.
  - [Source](https://www.gamedeveloper.com/design/the-secrets-of-skeleton-and-shark-ai-in-sea-of-thieves-part-2-of-4-)
- [Dev] **Keyframing with physical reasoning** (Maneater): hand-keyed shark animation that conveys drag, buoyancy and the source and direction of force, with mass scaling how powerful the shark feels. — [80.lv](https://80.lv/articles/sharks-and-blood-how-maneater-was-developed)
- [Dev] **Keyframes retargeted through IK** (Spore; Hecker et al., SIGGRAPH 2008):
  - Animators keyed in familiar tools and annotated the meaning of each movement.
  - At runtime, the motion was turned into body-specific pose constraints and fed to an IK solver.
  - This animated creatures whose skeletons didn't exist when the animation was authored.
  - [chrishecker.com](https://chrishecker.com/Real-time_Motion_Retargeting_to_Highly_Varied_User-Created_Morphologies)
- [Dev] (excerpt) **Few keyframes plus procedural motion** (David Rosen, Wolfire, GDC 2014, "An Indie Approach to Procedural Animation"): simple procedural techniques make interactive, fluid animation from very few keyframes (examples: Overgrowth, Receiver). — [Game Developer video page](https://gamedeveloper.com/design/video-an-indie-approach-to-procedural-animation); [Unity forum discussion](https://discussions.unity.com/t/an-indie-approach-to-procedural-animation-gdc-video-talk/538228)
- [Dev] (excerpt; which of these pages it came from wasn't confirmed) **Code-puppeted creatures** (Rain World): Joar Jakobsson says he never set out to do procedural animation. Code was simply how he could make the slugcat's limbs move. — [Unity blog, Rain World: The Watcher](https://unity.com/en/blog/exploring-procedural-design-rain-world); [Game Developer, Rain World ecosystem](https://gamedeveloper.com/design/crafting-the-complex-chaotic-ecosystem-of-i-rain-world-i-)
- [Dev] (excerpt) **Physics plus Control Rig** (Subnautica 2 Collector): tentacles in Unreal physics, with physical animation and Control Rig layered on for interactions. — [Dev vlog](https://www.dailymotion.com/video/x9ru50a)
- [Docs] (excerpts) **Spring and jiggle bones for secondary motion:**
  - Valve's Jiggle Bone flags bones for runtime simulation, used for things like floppy ears and antennae. Its "base spring" simulates a mass at the bone's base.
  - Flax's Spring Bone Physics node leaves the chain's root following the keyframed animation while child bones trail with sway and flutter.
  - Godot's jigglebones add-on lists fish fins as a use case.
  - [Valve Developer Wiki](https://developer.valvesoftware.com/wiki/Jiggle_Bone); [Flax docs](https://docs.flaxengine.com/manual/animation/anim-graph/physics.html); [godot-jigglebones](https://awesome.ecosyste.ms/projects/github.com%2Fbauxitedev%2Fgodot-jigglebones)
- [Docs] **Roblox Bone.Transform:**
  - The reference page lists it as Not Replicated and Read Parallel.
  - TransformedCFrame and TransformedWorldCFrame are read-only.
  - (Excerpt from localized versions of the page) Transform holds the bone's current animated offset. Roblox usually sets it when skinned-mesh animations play, but scripts can set it manually.
  - [Roblox Bone reference](https://create.roblox.com/docs/reference/engine/classes/Bone)

### Inferences
- **The target design is a combination of documented methods.** It uses:
  - a follow-the-leader spine with momentum: argonaut-style distance and angle constraints;
  - a travelling tail-beat wave: ABZÛ's rear-masked cos(time + position), applied to bone rotations instead of vertices;
  - spring fins: jiggle or spring bones whose root follows the body.

  Each piece has precedent. None of the sources describes all of them combined in a shipped shark game.
- **Per-bone cost replaces per-vertex cost.** Applying ABZÛ's wave to Spine1–4 and Tail bones turns a per-vertex GPU cost into a per-bone CPU cost, about 5–8 rotations per shark per frame. The rear-body mask becomes a per-bone weight: small near the head, large at the tail.
- **Speed should drive the wave.** Sea of Thieves' "speed goes to the animation" rule suggests making the tail-beat frequency and amplitude functions of current speed and turn rate, with a boost raising both.
- **Sea of Thieves likely uses code-driven movement rather than root motion.** Its write-up has movement code computing the arcs and speeds, then handing the speed to the animation. That fits a client-owned physics shark whose bones follow its motion.
- **Physics-driven bodies are the most expensive option, and the least predictable over the network.** That is Subnautica 2's approach. A deterministic procedural chain is cheaper and could be reproduced on other clients from replicated position and heading.
- **Spring fins should be driven only by their parents.** Don't also key the spring bones, or the keys override the spring. This is standard practice rather than something the sources here state.
- **Layering bites over procedural swimming is an engine-specific question.** If an Animator clip moves only Jaw and UpperJaw while scripts write the spine and fin bones, the two touch different bones. If both touch the same bone, the order of writes decides which wins, because Roblox's animation system sets Transform itself. This needs testing in Studio.
- **Read Parallel likely allows a split.** It suggests Bone.Transform can be read from parallel Luau but must be written in the serial phase. Spine maths could then run in parallel, with the writes batched in serial. This is inferred from the property tags only.

### Gaps
- **Banking and roll:** no developer source describes banking or roll propagating down a body in a shipped game, or look-at head control for sharks or fish.
- **Blend spaces:** no source describes a speed or turn blend space for a shark in any of the named games.
- **Root motion versus physics movement:** not documented for Maneater, Hungry Shark or Depth.
- **Bites layered over swimming:** no shipped-game source describes the mixing technique (additive layers, upper-body masks or bone masks).
- **Roblox write order:** the docs pages fetched don't say when the Animator writes Transform relative to script callbacks such as PreRender or Stepped. Mixing Animator clips with script-written bones needs an official source or a test.

## 4. Performance on weak hardware: vertex animation, baked textures, bone counts, animation LOD, and Roblox specifics

### Takeaway
Elsewhere, the cheap way to animate thousands of fish is GPU vertex animation, as in ABZÛ and Godot, or baked vertex-animation textures. Skeletal bones cost CPU per bone per frame. Roblox offers no custom shaders, judging by long-running DevForum feature requests, so its creatures bend only through skinned-mesh Bones written from Luau, or rigid parts. Forum anecdotes put about 290 constantly updated bones as manageable on mobile and 2,000–3,000 per frame as borderline or PC-only. The standard engine answer to many skinned creatures is update-rate LOD with interpolation (Unreal's Animation Budget Allocator, 1 ms default budget). None of these figures were measured on target phones.

### Cited Findings
- [Docs] Godot's fish tutorial on cost:
  - Skeletal bones are animated on the CPU, which means thousands of operations every frame for a crowd. Vertex animation runs on the GPU instead.
  - Byte-format per-instance data is smaller and faster than Float but may show artifacts.
  - Updating thousands of instance transforms every frame, even in a MultiMesh, is still likely to be slow. Its advice is to use fewer fish.
  - [Source](https://docs.godotengine.org/en/stable/tutorials/performance/vertex_animation/animating_thousands_of_fish.html)
- [Dev] ABZÛ avoided per-fish skeletal rigs and animated fish in materials with morph targets to reach tens of thousands of fish. — [80.lv](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- [Vendor] (excerpts) Baked and vertex-animated schools:
  - A Blender asset claims a 30-fish baked loop school (540 triangles per fish, 32.3k in total) runs smoothly even on mobile and VR. This is unmeasured marketing.
  - An Unreal Fab listing animates swimming and tail bending with GPU vertex animation on hierarchical instanced static meshes.
  - A SideFX forum user baking vertex-animation textures for mobile reports vertex errors in their own baker.
  - [Superhive](https://superhivemarket.com/products/animated-school-of-30-fusilier-fish-baked-loop); [Fab](https://www.fab.com/listings/76de2f9e-b1c3-4f91-a15a-5a8980ebbf66); [SideFX forum](https://www.sidefx.com/forum/topic/92868/)
- [Docs] (excerpts) Unreal's **Animation Budget Allocator**:
  - It throttles skeletal-mesh ticking to stay inside a time budget, by updating at lower rates (a tick rate of 5 means every 5th frame), optionally interpolating between updates, and deferring to a leader pose.
  - The default budget (a.Budget.BudgetMs) is 1.0 ms.
  - Budgets can be set per platform or scalability level.
  - [Epic docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-budget-allocator-in-unreal-engine)
- [Player] (excerpts) **No custom shaders on Roblox.** DevForum threads keep requesting them ("We. want. shaders", "Shaders on Roblox", per-pixel GPU manipulation, fur shaders). Some replies argue that device fragmentation and mobile support are why Roblox doesn't ship them. — [We. want. shaders](https://devforum.roblox.com/t/we-want-shaders/3985196); [Shaders on Roblox](https://devforum.roblox.com/t/shaders-on-roblox/2710781); [Per Pixel Manipulation in GPU](https://devforum.roblox.com/t/per-pixel-manipulation-in-gpu/4106020)
- [Player] **Roblox bone update cost**, from a DevForum thread of 15 Aug 2023:
  - One developer runs about 2,000 constantly moving bones across 4 objects at 60 FPS but calls it borderline, and suggests no more than about 3,000 bone updates per frame, "for sure" PC-only.
  - The same developer said 290 bones could probably run on both PC and mobile. Their bones also used several noise values each.
  - The original poster's idea of staggering groups at different update intervals got no answer.
  - [DevForum t/2528802](https://devforum.roblox.com/t/2528802)
- [Player] (excerpts) Other DevForum reports:
  - In the "Skinned MeshParts are live" thread, a developer says per-frame bone updates are too heavy for dense setups. They split bones into tables that are interpolated over a few frames.
  - The "Infinite Sea" open-source project drives a skinned-mesh sea by updating bones every frame from time and each bone's last position, and says the cost scales linearly with bone count.
  - [Skinned MeshParts are live](https://devforum.roblox.com/t/skinned-meshparts-are-live/831011); [Infinite Sea](https://devforum.roblox.com/t/infinite-sea-open-source/1586621)
- [Dev/Vendor] (excerpts) **Roblox skinning limits:**
  - The 2020 Skinned MeshPart beta announcement says each vertex can have 1–4 joint influences. It raised the per-rig triangle limit from 10k to 50k and the per-mesh limit from 5k to 10k. These are beta-era figures.
  - A vendor blog (Nilo) also says 4 influences at most, that the root bone must sit at the origin with no influences, and that meshes are capped at 20k triangles.
  - [DevForum beta](https://devforum.roblox.com/t/skinned-meshpart-studio-beta/705528); [Nilo](https://nilo.io/articles/rig-3d-assets-roblox)
- [Docs] (excerpt; a different runtime, for scale only) Esoteric's Spine 2D runtime metrics say bone-transform cost is small on desktop, but on mobile more than a couple of thousand bones may become a problem. A Nexus 4 managed about 2,000 bones before dropping below 60 FPS. — [Spine metrics](https://esotericsoftware.com/spine-metrics)
- [Project file] The player-shark rig in this repo has 32 bones. About 15 are relevant to swimming: Chest, Head, Spine1–4, Tail, TailUpper/Lower, PectoralL/R, PectoralL2/R2, Dorsal and Dorsal2. The rest serve the jaws, brows, eyes, lids and mouth corners. Weights are capped at 4 influences, the Roblox maximum, and the Root bone sits at the origin with no influences. — [rig-and-export.md](C:/Users/surge/CISC-121-Project/Shark-Evolution/.claude/skills/stud-model/references/rig-and-export.md)

### Inferences
- **Swim-bone writes at full rate fall right at the forum's mobile-OK figure.** 20 sharks × about 15 swim bones is about 300 Bone.Transform writes per frame. That is about the 290 the forum poster judged OK on mobile, and an order of magnitude below the 3k "PC-only" figure. These are anecdotes, not phone measurements; the project rules require a p95 measurement on a real phone.
- **Distance LOD would cut the writes further.** Bones on near sharks would update every frame, mid-distance sharks every 2–3 frames with interpolation, and far sharks would be rigid or drop fin bones. This copies the pattern of Unreal's budget allocator and the DevForum "interpolate over a few frames" trick. Roblox has no built-in equivalent for script-written bones in the sources found.
- **ABZÛ's per-vertex trick isn't available on Roblox**, because there are no custom vertex shaders. Hundreds of fish therefore can't bend per vertex cheaply. Their life has to come from whole-mesh motion: per-fish phase and speed offsets on a small yaw wiggle and bob of an anchored, pooled mesh, plus school-level paths. Bending is kept for the few nearby, large or important creatures. This is consistent with the project's plan of fish as data drawn from pooled, anchored meshes.
- **iPhones interpret Luau** (a project rule), so per-bone maths must stay cheap. A cosine wave plus a distance-constraint step per bone fits that. A physics solver per fin chain would cost more.

### Gaps
- **No official Roblox figure** was found for bone-write cost, Bone.Transform versus CFrame cost, or a recommended number of bones per frame on mobile. The current skinned-mesh documentation page returned 404.
- **No measured mobile frame times** were found for any of the techniques: vertex-animation textures, vertex shaders or bone LOD. All the numbers above are anecdotes or vendor claims.
- **The cost of EditableMesh** for animated crowds wasn't researched. The project has already ruled it out for crowds.

## 5. Stylization: how games exaggerate shark motion, and how it reads on phones and to younger players

### Takeaway
No game or developer source was found that directly describes exaggerating shark motion: S-curves, snappy turns, squash and stretch, or anticipation before a lunge. What sources do support is indirect:
- simplify creatures to their iconic features to cut visual noise (ABZÛ);
- start from real rhythm, then exaggerate for clarity (animation-education advice);
- make key silhouettes such as fins readable (Sea of Thieves);
- playful physical exaggeration, such as Maneater's shark bouncing along land, is praised;
- readability failures, such as losing your own shark in busy scenes, are criticised.

### Cited Findings
- [Dev] ABZÛ stylised each fish species down to its most iconic features to reduce visual noise and keep busy scenes readable. — [80.lv](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- [Dev-informed] Sea of Thieves added custom VFX so the Megalodon's fin and back read clearly at the surface. — [Game Developer Part 3](https://www.gamedeveloper.com/design/how-megaladons-krakens-and-skeleton-ships-work-in-sea-of-thieves-part-3-of-4-)
- [Critic] Game Informer praised Maneater's shark bouncing along the ground and lunging at people, and its leaps over walls and through the air. The same review criticised chaotic, hard-to-read combat. — [Game Informer](https://gameinformer.com/review/maneater/maneater-review-king-of-the-sea)
- [Critic] Power Up Gaming's description of Depth's shark attacks centres on the bite-and-shake, the ramming, and the limp drift of a dead shark. These are big, readable actions. — [Power Up Gaming](https://powerupgaming.co.uk/2014/11/02/depth-review/)
- [Critic] Nintendo Life found its own shark hard to make out in busy Hungry Shark World scenes and wanted a wider camera. — [Nintendo Life](https://www.nintendolife.com/reviews/switch-eshop/hungry_shark_world)
- [Docs/education] (excerpt) Animation Mentor's swim-cycle tutorial advises studying live reference for the main rhythm and how body parts offset each other, then exaggerating for clarity and character. It blocks a swim like a walk cycle, with matched first and last frames so it loops. — [Animation Mentor](https://www.animationmentor.com/?p=89845)
- [Docs/education] (excerpt) A jellyfish animation breakdown ties a body shape to each point in the swim cycle and to a speed, with fast and slow beats. That fast/slow contrast is the basis for anticipation and follow-through. — [Clip Studio tips](https://tips.clip-studio.com/de-de/articles/11345?org=1)

### Inferences
- **Readability beats fidelity on small screens.** The sources point the same way: simplify, make silhouettes and fins legible, and make actions big. On phones, and for younger players, a larger S-curve, a clear wind-up before a lunge and a strong bite-and-shake will likely read better than subtle realistic motion. No game source tested this directly.
- **Anticipation and overshoot can come from the momentum spine and speed-driven wave.** A brief slow-down before a burst mirrors the Sea of Thieves attack pattern of slowing to line up, then accelerating. An overshoot after a sharp turn comes free from the lagging chain. Neither needs keyed clips, which keeps them consistent across all size tiers.

### Gaps
- **No developer talk or interview was found** on stylised shark motion, squash and stretch for fish, or tuning motion for children or phones in any shark game, including Hungry Shark. This is the thinnest area of the research.
- **Not researched (out of scope for games):** film practice, such as Pixar's Finding Nemo fish animation or Disney's "mathematical tricks" crowd paper for Raya, which mentions procedural fish layers ([Disney Animation PDF](https://media.disneyanimation.com/technology/publications/2021/mathematical-tricks-for-scalable-and-appealing-crowds-in-walt-disney-animation-studios-raya-and-the-last-dragon.pdf)). These could fill this gap.

## 6. GDC talks, developer blogs and postmortems on creature and fish animation

### Takeaway
The primary developer sources found are:
- ABZÛ's GDC 2017 art talk and 80.lv interview (fish animated in materials with morph targets);
- Maneater's 80.lv interview (hand-keyed shark, force and momentum);
- Sea of Thieves' shark AI, via Tommy Thompson's developer-informed series and an Unreal Fest Europe 2018 talk;
- Subnautica 2's Collector dev vlog (physics, physical animation, Control Rig);
- Spore's SIGGRAPH 2008 paper (keyframes plus IK retargeting);
- David Rosen's GDC 2014 procedural talk;
- Rain World's GDC 2016 Animation Bootcamp session.

No GDC talk on Hungry Shark's, Maneater's or Subnautica 1's creature animation was found.

### Cited Findings
- [Dev] **GDC 2017, "Creating the Art of ABZÛ"** (Matt Nava, Visual Arts track). It covers animating vast amounts of fish and simulating kelp forests. Godot's fish tutorial credits it for the vertex-animation method. — [GDC Vault](https://gdcvault.com/play/1024409/); [Godot docs](https://docs.godotengine.org/en/stable/tutorials/performance/vertex_animation/animating_thousands_of_fish.html)
- [Dev] **80.lv interview with Matt Nava** (9 Dec 2016): fish moved in their materials with morph targets, no per-fish rigs, no dedicated animator. — [80.lv](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- [Dev] (excerpt) **ABZÛ's engineering**: an Unreal Engine developer interview (Japanese) names engineer Derek Cornish as building custom systems on the UE4 source. — [Unreal Engine (JA)](https://www.unrealengine.com/ja/developer-interviews/get-to-know-the-ocean-in-journey-like-diving-adventure-abzu)
- [Dev] **80.lv, "Sharks and Blood: How Maneater Was Developed"** (Bill Munk, 31 Jul 2020): hand-keyed animation, fin research, mass. — [80.lv](https://80.lv/articles/sharks-and-blood-how-maneater-was-developed)
- [Dev-informed] **AI and Games' Sea of Thieves series** (Tommy Thompson, June 2019; Part 2 covers sharks, Part 3 the Megalodon), plus (excerpt) Andy Bastable's Unreal Fest Europe 2018 talk on shark AI. — [Part 2](https://www.gamedeveloper.com/design/the-secrets-of-skeleton-and-shark-ai-in-sea-of-thieves-part-2-of-4-); [Part 3](https://www.gamedeveloper.com/design/how-megaladons-krakens-and-skeleton-ships-work-in-sea-of-thieves-part-3-of-4-); [3DVF](https://3dvf.com/actualite-23349-sea-of-thieves-studio-rare-detaille-ia-requins-html/)
- [Dev] (excerpt) **Subnautica 2 Dev Vlog #3, "Creating the Collector Leviathan"** (16 Sep 2025): visual development, character art and animation of a leviathan in UE5; tentacles in Unreal physics with physical animation and Control Rig. — [Video](https://www.dailymotion.com/video/x9ru50a); [Notebookcheck](https://www.notebookcheck.net/Subnautica-2-reveals-Leviathan-Collector-in-the-latest-dev-vlog.1116957.0.html)
- [Dev] **SIGGRAPH 2008, "Real-time Motion Retargeting to Highly Varied User-Created Morphologies"** (Hecker, Raabe, Enslow, DeWeese, Maynard, van Prooijen; Spore). The companion talk is "How To Animate a Character You've Never Seen Before". — [Paper page](https://chrishecker.com/Real-time_Motion_Retargeting_to_Highly_Varied_User-Created_Morphologies); [Talk page](https://chrishecker.com/How_To_Animate_a_Character_You%27ve_Never_Seen_Before)
- [Dev] (excerpt) **GDC 2014 Animation Bootcamp, "An Indie Approach to Procedural Animation"** (David Rosen, Wolfire): about 30 minutes, procedural techniques with very few keyframes. The Game Developer page hosting the free video has a mismatched page title. — [Game Developer](https://gamedeveloper.com/design/video-an-indie-approach-to-procedural-animation); [Unity forum](https://discussions.unity.com/t/an-indie-approach-to-procedural-animation-gdc-video-talk/538228)
- [Dev] (excerpt) **GDC 2016 Animation Bootcamp, Rain World's animation process** (Joar Jakobsson and James Therrien, Videocult): about 30 minutes, 14 Mar 2016. No GDC Vault page was confirmed. The session listing appeared on one of these GameAnim pages, and which one wasn't confirmed: [GameAnim listing p.8](https://www.gameanim.com/category/learn/presentations/page/8/); [GameAnim listing p.7](https://www.gameanim.com/category/learn/presentations/page/7/)
- [Community devlog] (excerpt) **argonaut's procedural-animation video**: a chain with distance and angle constraints that builds a fish or snake body, credited by several community re-implementations. — [YouTube](https://www.youtube.com/watch?v=qlfh_rv6khY); [ChuGL fish.ck](https://chuck.cs.princeton.edu/chugl/examples/deep/fish.ck)

### Inferences
- **The sources split by kind of creature.** The most transferable to a mobile procedural shark are ABZÛ (cheap per-individual procedural wave and variation), Sea of Thieves (locomotion rules that make a shark read as a shark) and the argonaut chain (the spine itself). Maneater and Spore show how keyed animation can sit on top of runtime systems. Bites, emotes and other signature moves could be keyed while the swim stays procedural.

### Gaps
- **Not found:**
  - GDC Vault entries or slides for the Rain World and Rosen talks (only listings and pages hosting the video);
  - any Hungry Shark or Future Games of London animation talk;
  - any Subnautica 1 or Below Zero creature-animation talk;
  - any Roblox-specific talk (RDC) on procedural skinned-mesh creatures.
- **Not opened:** the Sea of Thieves Unreal Fest Europe 2018 talk itself, so its specifics (animation blending, turn handling) are unverified beyond Thompson's write-up.
