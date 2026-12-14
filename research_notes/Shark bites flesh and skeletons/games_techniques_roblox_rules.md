# Section damage and grapples: other games, phone techniques, Roblox engine limits and content rules

Researched 2026-11-05 for Shark Evolution. How to read these notes:

- Most pages were read through a summarising fetch tool, so the wording here is close paraphrase, not verbatim. There is one direct quotation in the whole file. Follow the link before relying on the exact wording of a policy.
- "Search excerpt" marks a fact seen only in a search tool's excerpt, because the page refused the fetch (Fandom wikis, NamuWiki, GECK and Nexus wikis, Roblox Help Center). Attribution among similar pages is less certain for these.
- Roblox docs pages carry no revision date. "Docs, read 2026-11-05" means the live page on that day (footer shows 2026).
- The shared web search budget ran out before the last few checks. What that left open is under each Gaps section.
- No files or images were downloaded and no PDFs were opened.

## 1. How do other games handle section damage, wound or skeleton reveals, biting bigger targets, latching, and size differences?

### Takeaway

Games use a small set of named zones with a visible damaged state in place of a health bar, and they gate grabs with a plain rank or number; 12 sections sits inside the published range (about 3 to 5 breakable parts on a Monster Hunter Rathalos, 19 points on a Killing Floor 2 zed). Grapples work when the victim has an input that can break free and the holder feels it. Camera behaviour during grapples is almost undocumented, and the complaints found are about camera and targeting.

### Cited Findings

#### Section or part damage

- Monster Hunter, hidden part health: a player's explanation of Wilds (3 May 2025, no datamine cited) says each breakable part has its own hidden bar, tied to how the monster's skeleton is divided and separate from total health. Thresholds step the damage: on one tail the first softens it and the second severs it — [Steam discussion](https://steamcommunity.com/app/2246340/discussions/0/596273816172256772/)
- Monster Hunter, count on one large monster: Rathalos has roughly three to five zones, but sources differ by game. Wilds lists wings and a severable tail, with one guide adding the head; Rise lists head, back and wing breaks plus a carvable tail; a World thread says three breaks and one carve while others in it say four (search excerpts) — [Game8 Wilds](https://game8.co/games/Monster-Hunter-Wilds/archives/494628); [Monster Hunter Wiki, Rise](https://monsterhunterwiki.org/wiki/Rathalos_(MHRise)); [Steam, World](https://steamcommunity.com/app/582010/discussions/0/1735462352481591861)
- Monster Hunter, why a break matters: breaking Rathalos's wings cuts its flying time, and breaks pay out materials such as a wing reward per broken wing (search excerpts) — [Game8 Wilds](https://game8.co/games/Monster-Hunter-Wilds/archives/494628); [Push Square](https://www.pushsquare.com/guides/monster-hunter-wilds-how-to-beat-rathalos-weaknesses-and-rewards)
- Monster Hunter Wilds wounds show three visual stages: a white gash while building, a red glow once open, and black scar tissue when destroyed or expired. A scarred spot can't be wounded again until it heals, and wounds speed up the break counter on that zone (fan guide, published 1 Aug 2026) — [Switchblade Gaming](https://www.switchbladegaming.com/monster-hunter-wilds/wound-system/)
- Killing Floor 2 (Tripwire): 19 dismemberment points per zed against five in the first game, five of them on the head. Developer Hensley framed head damage as a difficulty gauge: weak zeds lose the head in one shot, tougher ones need two or three. Corpses can still be cut up. This is pre-release press from 8 Aug 2014, with marketing claims — [GamesBeat](https://gamesbeat.com/developers-killing-floor-2-will-have-the-most-dynamic-video-game-gore-system-in-history-will-hit-early-access-with-gallery/); PCGamesN reports 22 points, which looks like an outlier (search excerpt) — [PCGamesN](https://www.pcgamesn.com/killing-floor-2/painting-paris-red-with-killing-floor-2s-meat-system)
- Left 4 Dead 2: up to 54 unique wounds per model, only 2 active at once in the shipped solution, with wound size following weapon strength (Valve, GDC, 9 Mar 2010) — [Vlachos slides](https://www.slideshare.net/slideshow/vlachos-gdc10-left4-dead2-wounds/3533652)
- Dead Space (2008): strategic dismemberment was the pre-release term used by executive producer Glen Schofield; limbs, not the head, are the main way to stop enemies (search excerpts) — [Engadget, 23 Jun 2008](https://www.engadget.com/2008-06-23-dead-space-loses-limbs-thanks-to-strategic-dismemberment.html); [HeadStuff](https://headstuff.org/entertainment/gaming/late-capitalism-body-horror-dead-space-at-10/)
- Dead Space on phones: the 2011 iOS and Android game kept strategic dismemberment, which shows limb removal has been possible on phones since then. No implementation details are given — [Wikipedia](https://en.wikipedia.org/wiki/Dead_Space_(mobile_game))
- Dead Space (2023): Motive modelled each enemy from the skeleton out, with organs, flesh, tendons, fat and skin that peel away in chunks. There is no health bar: the enemy's body shows the damage and players pick their next target from it. The stated purpose is depth for dismemberment and impact for non-cutting weapons. No layer count or render details are published — [EA Motive](https://www.ea.com/ea-studios/motive/news/inside-dead-space-2-new-necromorph-nightmare). Flesh has to be stripped to expose bone before a limb comes off (search excerpts) — [VGC](https://www.videogameschronicle.com/news/the-dead-space-reboot-will-introduce-a-new-dynamic-flesh-peeling-system/); [GamesRadar](https://www.gamesradar.com/dead-space-peeling-tech-makes-dismemberment-even-grosser-in-a-good-way/)
- The Last of Us Part II: the system reads hit location, weapon and geometry and picks an effect. On limb loss the body's limb is hidden, a prepared gore piece is revealed on the body, and more pieces fly off with effects. Most characters also carry a blood map and a wound map, dynamic render targets written by particles that reveal flesh looks (Kirsten England, VFX artist, 8 Dec 2020) — [80 Level](https://80.lv/articles/how-naughty-dog-created-the-immersive-world-of-the-last-of-us-part-ii)
- Dead Island 2 FLESH (Fully Locational Evisceration System for Humanoids): damage passes through skin, fat and muscle to bone and organs, every zombie type is set up the same way, and repeated hits to one spot lead to dismemberment. Anatomy is reportedly built first with a skin shell over it (Dambuster, 30 Jan 2023; layer detail from search excerpts) — [Game Informer](https://gameinformer.com/exclusive-interview/2023/01/30/how-dead-island-2s-flesh-system-procedurally-breaks-skin-and-bones); [PC Gamer](https://www.pcgamer.com/dead-island-2-devs-detail-its-gruesome-procedural-violence-modelling-tech/); [DualShockers](https://www.dualshockers.com/dead-island-2-flesh-system-cooler-than-you-think/)
- Doom Eternal: bodies show damage amount and type, some weak spots both take extra damage and disable an attack (the mancubus and arachnotron guns), and limbs came off only on lethal damage (search excerpts) — [Doom Wiki](https://doomwiki.org/wiki/Destructible_demons); [GamesRadar](https://www.gamesradar.com/check-out-the-first-doom-eternal-gameplay-and-dont-miss-these-5-game-changing-details/)

#### Shark and fish games (genre reference only)

- Feed and Grow: Fish: the piranha's ability tears off an automatically eaten chunk on every third bite against a target under half health, and those targets take triple damage. Sharks have a passive that adds damage while clamped on (fan wiki, search excerpt) — [Abilities wiki](https://feed-and-grow-fish.fandom.com/wiki/Abilities)
- Maneater, as described before release: an account writing as part of the team (unverified, June 2018) described two inputs. A plain bite lands wherever it's aimed, and a gore mask system shows visible damage at that spot anywhere on the body. A held grab latches onto the nearest limb or the head, with nothing finer such as single fingers — [Steam discussion](https://steamcommunity.com/app/629820/discussions/0/3307213006849070341/)
- Maneater, as shipped: accounts conflict. In 2020 forum posts one player says corpses simply burst when finished, another says dismemberment is part of finishers, and nothing settles it — [Steam thread](https://steamcommunity.com/app/629820/discussions/0/1754653288010025016/?ctp=2). A review describes biting limbs off underwater predators, plus boss fights with makos, great whites and a sperm whale — [TryRolling](https://tryrolling.com/maneater-review/). ESRB rated it M for blood and gore and intense violence (search excerpt) — [ESRB](https://www.esrb.org/ratings/36871/maneater/)
- Hungry Shark World's Colossal Squid is a sectioned boss: boost into the eye to make it vulnerable, eat the legs while dodging tentacles, repeat until every segment is gone, then finish on the eye. Tentacles that catch you pull you to the beak (fan wiki, search excerpt) — [Colossal Squid](https://hungry-shark.fandom.com/wiki/Colossal_Squid). The Evolution Giant Crab also has a weak-spot fight; that page could not be read — [Giant Crab](https://hungry-shark.fandom.com/wiki/Giant_Crab_(HSE))
- Roblox comparison: the nearest documented title is DEVOUR Eat Fish, an eat-smaller, avoid-larger loop where a bigger body can eat more of the food chain, including players. Its fan wiki documents no grab or section system — [DEVOUR guide](https://devoureatfishoceananimals.wiki/guides/how-to-play/)

#### Biting something bigger than you

- Feed and Grow: Fish: big meat chunks must be broken down unless the fish is large enough to swallow them whole, and players latch and hold until a target turns its back, then bite again (Steam thread, search excerpt) — [Steam discussion](https://steamcommunity.com/app/429050/discussions/0/1728701877517388918/). An ability called Devour allows swallowing prey 50% larger than usual after a 10 second charge (search excerpt) — [Abilities wiki](https://feed-and-grow-fish.fandom.com/wiki/Abilities)
- Feed and Grow: Fish mouth types change the grip: toothed mouths struggle on armour, beaked ones grab armour more easily, and soft mouths are easy to grab (fan wiki, search excerpt) — [Mouth types](https://feed-and-grow-fish.fandom.com/wiki/Mouth_types)
- Maneater: players report biting working better on smaller or under-levelled prey and thrashing being used on larger prey (forum, search excerpt) — [GameFAQs](https://gamefaqs.gamespot.com/boards/279446-maneater/78713171)

#### Latching, dragging and being thrown

- Depth: the shark's one action is a lunging bite, and a hit starts a thrash driven by moving the mouse as fast as you can. The caught diver can stab back and kill the shark before it finishes. The reviewer calls this the most connected action in the game — [Rely on Horror](https://www.relyonhorror.com/reviews/review-depth/)
- Depth's developer pitched the shark as smashing through a wall, grabbing a diver and leaving through another wall, and admitted early builds of playing the shark were no fun (10 Oct 2014) — [ABC](https://www.abc.net.au/technology/articles/2014/10/10/4104358.htm). Upgrades let a shark lunge or thrash while holding a diver, and a hammerhead can ram the held diver into a surface for an instant kill (search excerpts) — [TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/VideoGame/Depth); [Steam guide](https://steamcommunity.com/sharedfiles/filedetails/?id=360720743). Divers counter with a net gun or a drag effect that slows the shark for 3 seconds (search excerpts) — [How to Shark](https://steamcommunity.com/sharedfiles/filedetails/?id=483522020); [How to Dive](https://steamcommunity.com/sharedfiles/filedetails/?id=532137970)
- Path of Titans (6 Nov 2023): raptors pounce and hang off a target's side as it tries to get away, and Sarcosuchus grabs prey and drags it into water. The article doesn't explain how escape works — [GamingOnLinux](https://www.gamingonlinux.com/2023/11/path-of-titans-pounce-update-brings-new-dino-combat-mechanics/). Players propose a break-free minigame and a key that lets medium dinosaurs throw off a latcher; these are suggestions, not features (search excerpt) — [Latching proposal](https://feedback.pathoftitans.com/suggestions/318035/latenivenatrix-latching-ability)
- Dino Crisis (community damage breakdown): a raptor arm grab does 30% to 62% damage and causes bleeding, button mashing nearly halves the damage, and failing to mash up after a knockdown before the raptor finishes roaring is instant death (search excerpt) — [GameFAQs](https://gamefaqs.gamespot.com/boards/197128-dino-crisis/79043775). A walkthrough describes a flashing DANGER sign as the prompt to mash during a Pteranodon grab (search excerpt) — [GameFAQs walkthrough](https://gamefaqs.gamespot.com/ps/197128-dino-crisis/faqs/76598/walkthrough)
- Ultimate Shark Simulator (Gluten Free Games, phone): caught prey dangles from the jaws on ragdoll physics while carried. It's a listed selling point — [developer page](https://glutenfreegaming.com/app/ultimate-shark-simulator/); [BlueStacks listing](https://www.bluestacks.com/apps/simulation/ultimate-shark-simulator-on-pc.html)
- Feed and Grow: Fish: some fish can pick the player up, and when you get stuck after biting into something, biting again releases you (search excerpts) — [official site](https://feedandgrow.net/); [Steam guide](https://steamcommunity.com/sharedfiles/filedetails/?id=1833236537)
- Dead by Daylight (outside the requested list, included because its numbers are documented): a carried survivor wiggles free after 16 seconds if every check is hit. Wiggling makes the carrier veer sideways involuntarily, and an escape stuns the carrier and drops the survivor. The wiki has no camera notes — [Dead by Daylight Wiki](https://deadbydaylight.wiki.gg/wiki/Carrying)

#### How size changes the result

- Hungry Shark World: enemy sharks outranking the player land one heavy bite, while equal or lower ranks latch on for continuous damage. Enemy Megalodon's bite is listed at 135 (fan wiki, search excerpts) — [Enemy Megalodon](https://hungry-shark.fandom.com/wiki/Enemy_Megalodon); [HSW Tips and Tricks](https://hungry-shark.fandom.com/wiki/HSW:_Tips_%26_Tricks)
- Ark uses a plain number: Argentavis can grab creatures up to drag weight 180 with its claws (usable every 5 seconds) and 50 with its beak. A carried creature usually can't hit back except on pickup or drop, or if held too close — [Ark Wiki](https://ark.wiki.gg/wiki/Argentavis). The grabbed creature's weight is added to the flyer's load (forum, search excerpt) — [Steam](https://steamcommunity.com/app/346110/discussions/0/208684375428321689/)

#### Feedback and camera while grappled

- Feedback by body state instead of a health bar is an explicit design goal in Dead Space (2023) — [EA Motive](https://www.ea.com/ea-studios/motive/news/inside-dead-space-2-new-necromorph-nightmare)
- Depth gives sharks a third-person view with perfect vision against first-person divers in murky water, to make sharks feel strong — [ABC](https://www.abc.net.au/technology/articles/2014/10/10/4104358.htm)
- Maneater's review calls combat sloppy, blaming the camera and the lack of lock-on: lunges can miss outright — [TryRolling](https://tryrolling.com/maneater-review/)
- A user comment on a phone shark game complains that a constantly spinning camera makes it hard to bite anything (search excerpt, surfaced with the Ultimate Shark Simulator listings; the exact page and game are not confirmed) — [Google Play listing](https://play.google.com/store/apps/details?id=com.glutenfreegames.sharksimulatortwo&hl=en_US)

### Inferences

- About 12 sections is in range for a large target. The closest comparisons are Rathalos at 3 to 5 gameplay zones and KF2 at 19 visual points. Small fish at 2 to 4 and giants above 12 match the idea that section count reads as toughness, as Hensley described for zed heads.
- Left 4 Dead 2's limit of 2 active wounds and the Maneater split between free visual bites and limited grab points both point the same way: keep the visible damage rich and the logic points few. For Shark Evolution, the server only needs to track a section mask per enemy, and only near sharks need to show it.
- The rank rule in Hungry Shark World and Ark's drag weight suggest one readable size ratio that picks the outcome: swallow whole, bite a section, latch and ride, or get bitten once and knocked away. A carried target's weight slowing the holder fits the same logic.
- Every grab found gives the victim an input or a counter (Depth stab, Dino Crisis mash, Dead by Daylight wiggle, net gun). Dead by Daylight's involuntary strafing is the clearest example of a victim's struggle being felt by the holder, and a small steering offset should cost little on the network.
- Thin evidence, but the camera complaints suggest not spinning or shaking the camera with a thrash. Put the thrash in the model and hold the camera steady, especially on phones.
- A sectioned boss with an order of operations (Colossal Squid) has a clear precedent if giants need more than chewing. Only the idea carries over, nothing to copy.

### Gaps

- I found no published description of the camera during any grapple in these games. Video evidence would be needed.
- Fish Feed Grow (Roblox): no page found for that title. DEVOUR was the nearest match, and its wiki covers no section or grab mechanics.
- Whether Hungry Shark or Feed and Grow show bones or a skeleton when bitten: no source. The Fandom wikis refused fetches (HTTP 402) and NamuWiki refused too (403).
- Feed and Grow: Fish wound visuals: the sources don't explain how wounds are tracked or drawn.
- No draw-call or memory numbers were published for Dead Space (either), The Last of Us Part II, Killing Floor 2, Dead Island 2 or Monster Hunter. Only L4D2 has numbers. No GDC talk or Digital Foundry piece on those systems surfaced before the search budget ended.
- Soldier of Fortune's GHOUL zone count and Ark's Rex, Tusoteuthis and Kraken grabs were not confirmed. Dino Crisis T-rex bite behaviour was not found.
- Maneater's shipped dismemberment rules remain unresolved between sources.

## 2. Which real-time techniques for section damage are cheap on phones, and how are caps and internals handled?

### Takeaway

Pre-cut closed chunks with caps hidden until needed are the old, proven and phone-friendly approach, and swapping to the sectioned version only while damaged caps the cost. Shader-driven wounds (L4D2's ellipsoids, The Last of Us's render-target maps) need custom shader or render-target access, while alpha-tested holes are on the costly path on phone GPUs. Bone scale to zero is the common trick elsewhere, but Roblox bones can't scale (see section 3).

### Cited Findings

#### Pre-cut chunks and partitions with caps

- Bethesda's Gamebryo games store dismemberment in a skin instance variant called BSDismemberSkinInstance. The mesh is split into partitions, each with visibility and enable flags and a body part ID. Polygons can't belong to more than one partition without crashing, and around 20 partitions per shape may be possible, unconfirmed (GECK wiki, search excerpt) — [GECK wiki](https://geckwiki.com/index.php?title=BSDismemberSkinInstance)
- Those games use two caps per cut, one for the body and one for the severed limb. Caps have the editor-visible flag off so they appear only once the part is dismembered (Nexus wiki, search excerpt) — [Nexus Mods wiki](https://wiki.nexusmods.com/index.php/Rigging_skinning_and_dismemberment)
- A mod project found radscorpion caps showing on intact creatures and traced it to caps being hidden by shape rather than by partition. It's labelled a hypothesis, low reliability, but it shows the typical failure — [NVForever issue](https://github.com/LootJunkieAzza/NVForever/issues/1075); [pull request](https://github.com/LootJunkieAzza/NVForever/pull/1155)
- A common Unity community pattern: each body part is a separate named object. On a hit, the game disables that part and its children, spawns a matching physics piece, and adds blood at the cut (search excerpt) — [Unity forum](https://discussions.unity.com/t/gore-system-ideas/655981)
- Madfinger listed a limb dismemberment system among the technical areas pushed in Dead Trigger on phones, in a GDC talk whose content I didn't find (search excerpt) — [Wikipedia, Dead Trigger](https://en.wikipedia.org/wiki/Dead_Trigger)

#### Bone hiding, gore bones and prebuilt combinations

- Unreal community advice (Nov 2023 to Jan 2025, not official): keep one monolithic mesh, scale a limb's bones to 0 and spawn a separate limb mesh. Intact characters stay at one draw call, while loose limbs and gore nubs add draw calls back. Drawbacks are loss of control, movement problems and stretched textures — [Unreal forum](https://forums.unrealengine.com/t/best-way-to-optimise-a-dismemberment-system/1398822)
- The same thread describes extra gore bones kept at zero scale and swapped in on dismemberment, offline meshes for each damage combination picked by a bitmask, and merging a character from a per-limb state array — [Unreal forum](https://forums.unrealengine.com/t/best-way-to-optimise-a-dismemberment-system/1398822)

#### Shader cut-outs with an interior model (Left 4 Dead 2)

- Technique: cull the base mesh inside a pose-space ellipsoid with a pixel clip, draw a wound model as a separate draw call attached to the base skeleton, and use a projected texture to hide the rough edge and lay on blood (GDC, 9 Mar 2010) — [Vlachos slides](https://www.slideshare.net/slideshow/vlachos-gdc10-left4-dead2-wounds/3533652)
- Cost: 15 vertex and 7 pixel shader instructions, each wound using 13% of the memory of the L4D1 system, no extra vertex data. The Xbox 360 was already at its memory limit, which drove the design — [Vlachos slides](https://www.slideshare.net/slideshow/vlachos-gdc10-left4-dead2-wounds/3533652)
- Rejected: pre-modelling every 1 and 2 wound combination (the simplest infected already had over 24,000 variations), index-buffer culling (poor with LODs and silhouettes), and auto-generated holes. Problems met: wound models need a lip and an exact fit, shadow and depth passes also need the cull or you get phantom shadows, and Hi-Z hurt performance — [Vlachos slides](https://www.slideshare.net/slideshow/vlachos-gdc10-left4-dead2-wounds/3533652)

#### Render-target wound masks

- Measured on a desktop GTX 970 at 1080p (Layopi Games, Game Industry Conference 2017): a 2048 mask costs 16 MB, 5.22 ms of scene capture per character and 0.35 ms per obstacle; 1024 costs 4 MB, 1.77 ms and 0.09 ms; 512 costs 1 MB, 1.02 ms and 0.025 ms. The talk targets 1 ms for VFX and suggests baking the rest pose once instead of capturing live — [Kłoś slides](https://www.slideshare.net/slideshow/dynamic-wounds-on-animated-characters-in-ue4/80756781)
- The same talk rejects projected decals on animated meshes because they slide on the surface — [Kłoś slides](https://www.slideshare.net/slideshow/dynamic-wounds-on-animated-characters-in-ue4/80756781)

#### Alpha masks and mobile GPUs

- Apple's GPUs remove hidden surfaces per pixel regardless of submission order for opaque geometry, but alpha test and discard sit in a separate, non-opaque class that forces the GPU back through hidden surface removal. Apple advises submitting all opaque meshes first and not interleaving (WWDC 2020) — [Apple](https://developer.apple.com/videos/play/wwdc2020/10602/)
- Arm: shaders that change coverage, such as discard, force late depth and stencil updates, which run after shading, and it says to keep such shaders cheap and draw them after opaque geometry (search excerpt; the page did not render in fetch) — [Arm depth testing guide](https://developer.arm.com/documentation/102540/latest/Depth--Z--and-stencil--S--testing). Arm also says high overdraw hurts even with cheap shaders, so limit transparency layers (search excerpt) — [Arm Mobile Studio post](https://developer.arm.com/community/arm-community-blogs/b/mobile-graphics-and-gaming-blog/posts/accelerating-mali-gpu-analysis-using-arm-mobile-studio)
- A PowerVR community post claims any discard in opaque geometry disables hidden surface removal for all opaque geometry. This is community-level and old, so treat it as a lead — [Imagination forum](https://forums.imgtec.com/t/hidden-surface-removal-for-alpha-blended-fragment-under-opaque-one/1585)
- Arm notes mobile targets need every vertex accounted for, and thinning a mesh late can break weights and animation, but gives no vertex budget — [Arm animation post](https://developer.arm.com/community/arm-community-blogs/b/mobile-graphics-and-gaming-blog/posts/experience-with-animating-for-mobile-devices)

#### How caps and internal geometry are usually handled

- Separate hidden caps per cut (Bethesda, above), a prepared gore piece revealed on the body (The Last of Us Part II, above), a wound model with a lip (L4D2, above), and gore bones or nubs (Unreal thread, above).
- Inside first, skin after: Dead Space (2023) builds each enemy from the skeleton outward, and Dead Island 2 reportedly builds anatomy first with a skin shell — [EA Motive](https://www.ea.com/ea-studios/motive/news/inside-dead-space-2-new-necromorph-nightmare); [DualShockers](https://www.dualshockers.com/dead-island-2-flesh-system-cooler-than-you-think/)

### Inferences

How each technique fits this game, from the facts above and in section 3. These are my estimates, not measurements. The draw-call figures assume the project wiki's note that skinned meshes appear not to instance holds true.

| Option | Draw calls | Main risk on Roblox | Fit |
|---|---|---|---|
| A. Intact pooled mesh swapped to rigid, unskinned closed chunks while damaged | One per distinct chunk mesh, shared by same-species enemies if opaque with the same appearance: about 13 for the first enemy of a species, near 0 more for the next | Visible pop unless the silhouette matches. Stiff joints if the body flexes | Best for NPC fish and giants, which are already anchored and moved by BulkMoveTo |
| B. Same chunks as 12 skinned MeshParts on one rig | About 12 per enemy | Reported T-pose flicker on property changes and multi-mesh deform failures. FastCluster rebuilds when moving | Risky. Test before relying on it |
| C. One skinned mesh, each pre-cut chunk on its own bone, removed by moving that bone out of sight | 1 per enemy | No bone scale, so the chunk must be parked somewhere. Bounds and culling behaviour unknown, and extra bones needed | Strong candidate for player sharks, already one skinned mesh with about 32 bones. Needs a Studio test |
| D. Alpha cut-outs via SurfaceAppearance Transparency mode | 1, on the non-opaque path | Masks need EditableImage (small budget) or many pre-made maps. 12 sections give 4,096 states | Poor |
| E. Decals for wounds | At least 1 more each, no batching | Mapping on MeshParts undocumented, and sliding on deforming meshes | Only as an occasional accent |
| F. EditableMesh per enemy | 1 each | Strict client budget, user-reported cap of 8, creator ID requirements | Not for crowds, already a project rule |
| G. Shader wounds or vertex masks | n/a | I saw no shader or per-vertex discard API in any page read | Not available |

- Closed chunks are the simplest cap: bake a flesh-coloured or bone-coloured face into each chunk at each cut line, so the cap needs no logic and is hidden by its neighbour until that neighbour goes. That costs about two small triangle fans per boundary, which is small against a 5,000 triangle budget. Bethesda's two caps per cut are the same idea with extra hide logic that a mod project found easy to get wrong.
- The skeleton can be one extra rigid mesh per species, shown only while the enemy is sectioned. Apple's order-independent removal for opaque geometry suggests hidden inner faces cost little to shade there. Other GPUs rely on depth ordering, so this is worth a phone test.
- Hide chunks by parking them outside the fog with the same BulkMoveTo call that moves the fish, or with Transparency 1, not by changing transparency gradually. Parking avoids the transparency path entirely.
- Cap how many enemies can be sectioned on one client at once, in the spirit of L4D2 capping active wounds at 2 per model. A cap of 4 to 8 nearby sectioned enemies is my starting guess for a test, not a measured figure.

### Gaps

- I couldn't find a primary source on the exact pre-cut methods in Dead Space (2008), Dead Trigger 2 or Hungry Shark. The mobile evidence is that it exists, not how it's built.
- The GECK and Nexus pages refused the fetch (403), so those points are search excerpts only.
- No mobile-specific cost numbers were found for any gore technique. The only render-target numbers are from a desktop GPU.
- No Arm or Qualcomm page could be read directly on discard cost. Adreno behaviour specifically is unsourced.

## 3. What does the Roblox engine import, support and limit for this?

### Takeaway

One FBX with several meshes comes in as a Model of MeshParts, and skinned meshes in one Model can share a rig by joint name, though the exact binding rule is undocumented and bug reports exist. Bones can move and rotate but can't scale as of July 2026. Identical opaque unskinned MeshParts instance by shared mesh and appearance, which favours rigid chunks. EditableMesh and EditableImage have too small a client budget for crowds, and Roblox publishes no mobile part limit.

### Cited Findings

#### Importing one FBX with several meshes

- FBX imports as a top-level Model with each mesh as a MeshPart directly inside it (glTF adds an extra Model per mesh). Merge Meshes, off by default, collapses them into one MeshPart. Import Only As Model is on by default. Rig Type offers R15, Custom or No Rig (docs, read 2026-11-05) — [3D Importer](https://create.roblox.com/docs/art/modeling/3d-importer)
- Keep Zero Influence Bones is off by default, so bones that don't affect the mesh are removed on import. The Anchored option is disabled for rigged meshes and avatars. The page doesn't explain where bones land in the hierarchy (docs, read 2026-11-05) — [3D Importer](https://create.roblox.com/docs/art/modeling/3d-importer)
- Limits: 20,000 triangles per mesh and 4 bones per vertex. No maximum bone count is stated, and the root bone should carry no influences. The specification page doesn't cover several meshes on one armature (docs, read 2026-11-05) — [Mesh specifications](https://create.roblox.com/docs/art/modeling/specifications)

#### Several meshes skinned to one armature

- Staff (RobieTheCat, 21 Oct 2020): skinned parts under one Model join smoothly when they share joint names, and the importer creates Bone instances for any joint without a matching named MeshPart. Bone movement doesn't affect collision or physics — [Skinned MeshParts are live](https://devforum.roblox.com/t/skinned-meshparts-are-live/831011)
- Reply presented as staff (V4_Ap3Dud3, 15 Feb 2022): a skinned mesh placed straight in Workspace makes Workspace its skeleton root, so all such parts share one hierarchy; put them under Models instead. An Avatar team member (NoLegDay4Ever, 24 Feb 2022) found that a colour change doesn't rebuild the skeleton — [Skinned mesh materials thread](https://devforum.roblox.com/t/skinned-mesh-materials-lose-performance-for-each-skinned-mesh/1667834)
- Community, unresolved: one user (23 Jul 2026) says a Bone with a matching name anywhere in the same parent Model is enough, while another reply in the thread disagrees. No staff answered — [DevForum](https://devforum.roblox.com/t/how-to-achieve-skinned-mesh-deformation-without-bones/4753104)
- Community guide (6 Jun 2021): one armature with several meshes imports as several MeshParts and works with AnimationController only, not a Humanoid — [Skinned rigs guide](https://devforum.roblox.com/t/skinneddeformation-rigs-your-pro-guide/1275799)
- Bug report (27 Nov 2021): several MeshParts on one bone structure deformed inconsistently, some stuck at rest pose. An Avatar team member asked about it in Sept 2025 and closed it for age on 20 Jan 2026, with no root cause given — [Multi-skinned meshes bug](https://devforum.roblox.com/t/multi-skinned-meshes-dont-deform-properly/1566666)
- Recent report (20 Jul 2026): face and eye bones glitching after importing a multi-mesh rig on one armature, unresolved in the part I could read, with no staff reply — [Custom rig thread](https://devforum.roblox.com/t/custom-rig-importing-issues-rootpart-offset-bone-visual-glitches/4747045)
- Flicker bug (reported 28 Jan 2021, still reported 14 Feb 2023): skinned MeshParts flash back to rest pose for a frame or more when properties change. The first report concerned removing a part from a welded group, with bones driven by Bone.Transform, and others added Color, Transparency, Position and TextureID changes. A staff member filed a ticket on 4 Feb 2021. The thread shows no fix, and I couldn't confirm the current state — [Flicker thread](https://devforum.roblox.com/t/skinned-meshparts-flicker-when-removing-meshpart-from-welded-group/1011915)
- Parts parented to a Bone didn't move in the Animation Editor in one report (19 Jan 2025), with no confirmed fix and no staff reply — [DevForum](https://devforum.roblox.com/t/meshes-parented-to-bone-in-a-skinned-mesh-doesnt-animate/3394528)

#### Can a Bone scale?

- Bone.Transform is a CFrame, marked not replicated, and the class inherits from Attachment. The reference page says nothing about scale (docs, read 2026-11-05) — [Bone](https://create.roblox.com/docs/reference/engine/classes/Bone)
- Feature request (18 Jul 2023): there's no way to give a bone scale or size, and Roblox orthonormalizes the CFrame when set, so a scaled matrix doesn't survive. No staff replies on the page. A community member later says the avatar team told them at RDC it had been considered (8 Sept 2024), which is secondhand — [Bone Size Property](https://devforum.roblox.com/t/bone-size-property/2475271)
- Community answer (7 Nov 2024): bone scale in Blender animations isn't preserved — [DevForum](https://devforum.roblox.com/t/does-bone-animation-scaling-work/3250316)
- Latest found (28 Jul 2026): a feature request says bones support only translation and rotation and that Bendy Bones import as a single bone. No staff reply on the page, and I found no announcement changing this — [Feature request](https://devforum.roblox.com/t/feature-request-bone-scaling-deformation-support/4761420)
- Staff in the 2020 beta called bone scaling a known issue and said scaling at export is much easier — [Skinned MeshPart Studio Beta](https://devforum.roblox.com/t/skinned-meshpart-studio-beta/705528?page=15)

#### Transparency per MeshPart

- Docs advise avoiding transparency values other than 0 and 1, and warn about overdraw from stacked transparent layers (read 2026-11-05) — [Design for performance](https://create.roblox.com/docs/performance-optimization/design)
- Staff (zeuxcg, 2018): transparent parts are forced to one instance per draw call because order-independent transparency is expensive; this doesn't apply to decal transparency — [Part Instancing post](https://devforum.roblox.com/t/part-instancing-pre-release-announcement/130333/19)
- Guest article in the Roblox Staff category, by a community expert rather than staff (20 Aug 2024): Part.Transparency can cause unexpected extra draw calls — [Real world optimization](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146)
- Transparency 1: I found no official doc saying these parts are skipped. Community posts say they aren't drawn but collision is still paid for (search excerpts) — [DevForum](https://devforum.roblox.com/t/do-invisible-parts-boost-or-decrease-performance/1485308); [DevForum](https://devforum.roblox.com/t/does-making-an-object-transparency1-derender-it-making-it-performant/2710288)
- A 2023 bug report said fully transparent parts still counted as entities. A reply (TigerRabbit2, 2 Nov 2023, apparently staff) said a fix was coming, but the page doesn't confirm it shipped — [DevForum](https://devforum.roblox.com/t/fully-transparent-parts-counts-as-unique-entities/2443528)

#### Instancing and draw calls

- The engine collapses identical meshes into one draw call when MeshContent matches and the SurfaceAppearance is identical (or the TextureContent, if there's no SurfaceAppearance). Duplicate uploads get separate IDs and defeat this. Docs recommend one texture with SurfaceAppearance.Color for variations (read 2026-11-05) — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- Staff (zeuxcg, 2018): many meshes with one asset ID share one vertex buffer with one copy of the geometry, so a mesh is in memory once — [Part Instancing post](https://devforum.roblox.com/t/part-instancing-pre-release-announcement/130333/19)
- Each mesh and material combination adds a draw call, and opaque meshes with the same mesh ID and material batch. Unique decal and texture IDs count as their own materials. Extreme bone counts on skinned meshes can add draw calls (guest article, 20 Aug 2024) — [Real world optimization](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146)
- Community test (10 Oct 2025): one mesh duplicated gave about one extra draw call per 73 instances under Vulkan, but stayed at 1 at 2,200 instances under Direct3D 11. Nobody confirmed why and no staff replied — [DevForum](https://devforum.roblox.com/t/why-does-the-same-mesh-use-more-than-1-draw-call-when-duped-a-lot/3988136)
- Decals, textures and particles don't batch well and add draw calls (docs, read 2026-11-05) — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve). Each particle emitter costs one draw call (guest article) — [Real world optimization](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146)
- Project wiki: skinned meshes appear not to instance (one test rose from about 300 to over 1,000 draw calls), and this is listed as undocumented. Posing by Bone.Transform cost 130 ns a fish against 885 ns for moving a part (measured 2026-11-03 on PC, script side only). See `wiki/systems/rendering.md`.

#### Skinned cost

- Skinned MeshParts in a Model with no Humanoid are grouped in spatial FastClusters and must be added and removed from clusters as they move. A Humanoid gives a single cluster, but docs limit this to parts expected to move. updateInvalidatedFastClusters over 4 ms is a warning sign, and too many parts in a Model can cause more rebuilds (docs, read 2026-11-05) — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- UpdateGeometryWithSkinning reports (Apr to Jun 2025, community only, no staff reply): about 5 ms on resizing a tool's MeshPart held by a character, and 144 to 70 FPS tied to layered clothing on characters — [Engine bug thread](https://devforum.roblox.com/t/updategeometrywithskinning-taking-loads-of-frame-time-with-skinned-mesh-rigs/3629660)
- About 30 animated skinned NPCs lagged on a Pixel 7 Pro, and RenderFidelity set to Performance made no measurable difference. The poster suspected memory; anecdote, date not checked (search excerpt) — [DevForum](https://devforum.roblox.com/t/game-with-skinned-meshes-has-poor-performance-on-mobile-renderfidelity-doing-nothing/2649641)

#### Swapping meshes and textures at runtime

- Scripts can't set MeshContent or MeshId directly. They can use AssetService:CreateMeshPartAsync or MeshPart:ApplyMesh, which overwrites mesh, texture and collision together. TextureContent is writable at runtime. RenderFidelity Automatic changes detail at 250 and 500 studs (docs, read 2026-11-05) — [MeshPart](https://create.roblox.com/docs/reference/engine/classes/MeshPart)
- Most SurfaceAppearance properties can't be set by scripts because preprocessing is too expensive at runtime, while Color can be, and ColorMapContent can hold an EditableImage (docs, read 2026-11-05) — [SurfaceAppearance](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance)

#### SurfaceAppearance

- How it looks depends on the device and graphics quality level, with no specific fallback described (docs, read 2026-11-05) — [SurfaceAppearance](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance)
- Alpha modes: Overlay shows the mesh's base colour through transparency, Transparency makes the mesh see-through, and TintMask limits tinting. With MeshPart.Transparency at 0 you get hard-edged cutouts, and from 0.02 up a different blend for soft edges. Tinting doesn't affect performance and saves memory by reusing one colour map (docs, read 2026-11-05) — [Surface appearance guide](https://create.roblox.com/docs/art/modeling/surface-appearance)
- Project wiki: each extra map costs as much memory as the colour map. See `wiki/systems/rendering.md`.

#### Decals

- Docs describe decals by part face and stretching to fit a surface, and don't say how they map to MeshParts or whether they follow skinning (read 2026-11-05) — [Textures and decals](https://create.roblox.com/docs/parts/textures-decals)

#### EditableMesh and EditableImage

- EditableMesh: limit of 60,000 vertices and 20,000 triangles, strict client memory budgets (unlimited on server, Studio and plugins), and assets must be owned by or shared with the game owner. Meshes from assets are fixed-size by default: no adding or deleting faces. It has bone APIs with up to 4 per vertex and an unstated maximum bone count. One EditableMesh can feed several MeshParts. Published games must enable the API setting (docs, read 2026-11-05) — [EditableMesh](https://create.roblox.com/docs/reference/engine/classes/EditableMesh)
- EditableImage: maximum 1024×1024, can't be resized, memory described as expensive, and Destroy reclaims it at once (docs, read 2026-11-05) — [EditableImage](https://create.roblox.com/docs/reference/engine/classes/EditableImage)
- Creation returns nil once the device-specific budget is exhausted, and no number is published (docs, read 2026-11-05) — [AssetService](https://create.roblox.com/docs/reference/engine/classes/AssetService)
- Users report a client cap of 8 EditableMesh and 8 EditableImage, even on high-memory devices (5 and 8 Jan 2026, no staff reply) — [Feature request](https://devforum.roblox.com/t/remove-editable-meshimage-limit-on-the-client/4219561)
- Staff on intent: the APIs are meant to work on low-end phones through a dynamic budget (search excerpts, dates not checked) — [Client beta](https://devforum.roblox.com/t/client-beta-in-experience-mesh-image-apis-now-available-in-published-experiences/3267293); [Studio beta update](https://devforum.roblox.com/t/studio-beta-updates-to-in-experience-mesh-image-apis/3172217)
- CreateDataModelContentAsync (Roblox Geometry Team; Studio beta 27 Mar 2026, published experiences 18 May 2026): bakes editable data into static content for the session that doesn't use Editable budgets and is paged to disk. Server-created content is limited to 200 MB, client-created is limited by disk space, and only server-to-client replication occurs. Permissions and ID verification requirements are still being worked on. No mention of skinning — [Announcement](https://devforum.roblox.com/t/full-release-introducing-createdatamodelcontent-convert-editable-mesh-and-image-data-into-static-content/4541898)

#### BulkMoveTo

- A very fast way to move many parts, avoiding a separate property set for each. Docs say to reach for it only when movement is a real bottleneck, and FireCFrameChanged limits which Changed events fire. Not thread safe (docs, read 2026-11-05) — [WorldRoot](https://create.roblox.com/docs/reference/engine/classes/WorldRoot)
- Project wiki: one BulkMoveTo per frame with FireCFrameChanged, and splitting it saved nothing (2026-11-03, PC). On PC with 1,000 assemblies it cost about 6 ms of script and 3 ms of engine work. See `wiki/systems/rendering.md`.

#### Recommended limits on mobile

- Docs give no mobile part limit. They give one example of staying under 1,000 draw calls and 1,000,000 triangles on a baseline device found by testing, and say to pick your own baseline. Studio's emulator isn't accurate for memory, and Roblox doesn't get all of a device's memory (read 2026-11-05) — [Design for performance](https://create.roblox.com/docs/performance-optimization/design)
- Guest article: 500 draw calls and 500,000 triangles in scene, with phones weak at raw draw calls; UI over about 150 draw calls is a concern (20 Aug 2024; a community expert, not staff) — [Real world optimization](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146)
- Texture memory follows pixel count: 1024 costs four times 512. Docs suggest at most 512 for most textures and under 256 for minor ones (read 2026-11-05) — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)

### Inferences

- For NPCs, unskinned chunk sets look best on Roblox's rules: chunks of one species instance together if opaque and sharing an appearance, so draw calls scale with species on screen, not with enemies. On a 500 draw call budget, four different species sectioned at 13 meshes each take about 52 draw calls, and a giant with 30 chunks takes 30 more. The per-part move cost scales with enemies: 12 chunks move at the fish rate.
- A multi-MeshPart skinned rig is possible but carries the most risk: 12 draw calls per enemy if the wiki's note holds, plus the flicker reports specifically on Transparency, Color, TextureID and part removal. Run a Studio and phone test before any design depends on it, and use a simple scene with Bone.Transform as this project already does.
- Since bones can't scale, bone-based removal has to translate a section away. To stop stretched triangles the chunk's vertices must not be shared with neighbours (pre-cut mesh), and each chunk's bone needs real weights or Keep Zero Influence Bones turned on. Whether a parked chunk changes the mesh's culling bounds is unknown and needs a test.
- Runtime MeshId swaps look wrong as a per-bite tool, since ApplyMesh also rewrites collision and neither it nor CreateMeshPartAsync is meant for per-frame use (cost not measured). Pool the section sets as prebuilt clones on the client and swap by moving them, the same way as the fish pool. Texture changes are cheap to write but carry the flicker report on skinned meshes.
- EditableMesh and EditableImage should stay out of this feature's core path: 8 or so objects per client (user-reported) can't cover 20 sharks and many fish. A rare single-use case, such as one painted wound map on the local player's shark, is the most they could do. CreateDataModelContent removes the budget problem for baked results but still needs the Editable APIs and their ID rules, and says nothing about skinning.
- Particles for bite bursts cost one draw call per emitter, so a shared pooled emitter or two is better than one per enemy.

### Gaps

- No official doc states how bones bind across MeshParts, or where they land in the hierarchy after import. A short Studio test with this project's rig would settle it faster than more reading.
- Whether Transparency 1 fully skips rendering today, and whether the skinned flicker bug still exists in 2026: not confirmed.
- Whether skinned meshes ever instance, and at what bone count extra draw calls begin: undocumented. No staff number found.
- Published EditableMesh budgets on phones: none. The cap of 8 is user-reported.
- A staff statement that Roblox has no custom shaders: I didn't get a citable page before the search budget ended. None of the pages read mention any shader API.
- How client-side preloading of section meshes behaves (first-use hitch) wasn't researched.
- Whether decals on skinned MeshParts follow deformation: docs don't say.

## 4. What do Roblox's content rules say about violence, blood, gore, dismemberment, skeletons, creatures and avatars?

### Takeaway

The rules turn on realism and not on the kind of creature: unrealistic consequences and unrealistic blood fit Mild even when repeated and heavy, while realistic exposed tissue reaches Moderate and graphic dismemberment or visible organs reach Restricted. No rule or staff ruling names stylised bones or blocky gore, so a stylised skeleton on sea creatures staying Mild is my reading rather than Roblox's statement, and 2025–26 forum reports show enforcement can be unpredictable and severe.

### Cited Findings

#### The labels (docs, read 2026-11-05)

All from [Content maturity and compliance](https://create.roblox.com/docs/production/promotion/content-maturity) unless noted.

| Label | Violence and blood it may contain | Who can play |
|---|---|---|
| Minimal | Occasional mild violence and/or light unrealistic blood | Roblox Kids (5–8), Roblox Select (9–15), with publishing requirements |
| Mild | Repeated mild violence, heavy unrealistic blood, mild fear content, mild crude humour | Kids and Select |
| Moderate | Moderate violence, light realistic blood, moderate fear content, moderate crude humour | Select and standard accounts (16+), not Kids |
| Restricted | Strong violence, heavy realistic blood, and more | Age-verified 18+ only. Unplayable in places such as Korea, Saudi Arabia and Türkiye |

#### Violence (docs, read 2026-11-05)

- Definition: intentional physical or psychological force against players or NPCs, disclosed including in any asset type. It makes no separate case for animals, creatures or humans — [Content maturity](https://create.roblox.com/docs/production/promotion/content-maturity)
- Mild: implied or unrealistic violence, with the example of a body vanishing when health hits zero. If the consequence is unrealistic the game is Mild. Any moment with a realistic consequence moves it to Moderate or Strong, even once — [Content maturity](https://create.roblox.com/docs/production/promotion/content-maturity)
- Moderate: non-graphic but realistic-looking violence or death, for example realistic real-life injuries — [Content maturity](https://create.roblox.com/docs/production/promotion/content-maturity)
- Restricted: graphic and realistic-looking violence or death. Examples include beheading, impalement, hanging, dismemberment and mutilation (not real-world), and also the presence of organs, maiming, disfigurement and electrocution — [Content maturity](https://create.roblox.com/docs/production/promotion/content-maturity)
- Frequency: occasional or repeated, and a small repeated part of the game makes the whole game repeated. Answers must be based on the most extreme content a player can meet, and intensity questions ask for the maximum level. The page doesn't address settings or toggles — [Content maturity](https://create.roblox.com/docs/production/promotion/content-maturity)

#### Blood (docs, read 2026-11-05)

- Blood is described as a liquid flowing through human and animal bodies, so fish and shark blood counts — [Content maturity](https://create.roblox.com/docs/production/promotion/content-maturity)
- Unrealistic means pixelated, or a different colour or shape. Realistic means real-world colour, shape and splatter. For unrealistic blood the question is how often it occurs; for realistic blood it's light (distant spatter) or heavy (pools, gushing, close-up spatter). Heavy realistic blood is 18+ — [Content maturity](https://create.roblox.com/docs/production/promotion/content-maturity)

#### Fear, flesh and bones (docs, read 2026-11-05)

- The Moderate fear row includes "lack of flesh with realistic-looking connective tissues" (with organs or blood vessels visible, realistic open wounds and bleeding eyes alongside), and its sample image is captioned as showing realistic blood and a lack of flesh — [Content maturity](https://create.roblox.com/docs/production/promotion/content-maturity)
- Mild fear includes creepy-looking NPCs and jump scares. The words skeleton, bones and monsters don't appear in the Fear section, and realistic-looking and lack of flesh aren't defined — [Content maturity](https://create.roblox.com/docs/production/promotion/content-maturity)

#### Community Standards and the limits above every label

- The Standards (no date shown, footer 2026) say no extreme violence or serious abuse, while noting some games include weapons and violence. They bar depicting or glorifying abuse and torture of humans, animals or fictional creatures, and realistic or real-world extreme gore, graphic violence or death. They don't mention blood, dismemberment, mutilation or exposed bones by name. Restricted games sit under a separate policy — [Community Standards](https://about.roblox.com/community-standards)
- They also bar content recreating real-world sensitive events, including mass violence against people or property — [Community Standards](https://about.roblox.com/community-standards)
- Realistic or excessive violence or blood may be moderated regardless of label, and uploaded assets (images, meshes, audio) carry additional rules under the Age-Restricted Content Policy (docs, read 2026-11-05) — [Content maturity](https://create.roblox.com/docs/production/promotion/content-maturity); [Age-Restricted Content policy](https://en.help.roblox.com/hc/en-us/articles/15869919570708-Restricted-Content-Policy) (page refused fetch)
- A community post quotes that policy as allowing graphic, realistic-looking violence and heavy bloodshed in Restricted games while still barring extreme violence (23 Nov 2025) — [DevForum](https://devforum.roblox.com/t/roblox-game-taken-down-for-gore-what-are-the-limits/4028826)

#### Who reaches what (2026)

- Official AMA wrap-up (16 Apr 2026, update 11 May 2026): users with no age check are limited to Minimal or Mild games, ages 5–8 get Kids accounts, ages 9–15 get Select accounts, publishing requirements launch 19 May 2026, and IARC ratings don't unlock anything the Community Standards prohibit — [AMA](https://devforum.roblox.com/t/ama-publishing-requirements-roblox-kids-select/4580953)
- To reach under-16s, a game needs a Minimal, Mild or Moderate (9+) rating, an ID or age-checked creator with 2-step verification, a refundable fee or Plus or Premium subscription, and an evaluation of 250 unique plays from highly engaged age-checked players within 60 days (docs, read 2026-11-05) — [Kids and Select](https://create.roblox.com/docs/production/publishing/kids-and-select)
- Staff (RbxRocketMan, signed by the Chief Safety Officer, 15 Aug 2025): questionnaire answers are checked for accuracy; inaccurate answers can lead to an unrated label, repeat violations to moderation, and unrated games are unavailable to players. Restricted games can't later change their label — [Strengthening Our Safety Policies](https://devforum.roblox.com/t/strengthening-our-safety-policies-and-tools/3882864)
- The label comes from the creator's own answers, and Moderation may review it, replace it or remove it — [Content maturity](https://create.roblox.com/docs/production/promotion/content-maturity)

#### Conflict in the sources

- A copy of the guidelines still in Roblox's public docs repository, apparently older, says 17+ and lists exposed organs, decapitation, dismemberment and mutilation under heavy bloodshed — [GitHub copy](https://github.com/Roblox/creator-docs/blob/main/content/en-us/production/promotion/experience-guidelines.md). The live page says 18+ and places those terms under strong violence — [Content maturity](https://create.roblox.com/docs/production/promotion/content-maturity). Treat the live page as current.

#### Reports of enforcement (all community, no staff replies in any of these threads)

- 14–19 Jun 2025: a developer asks about R6 and monster characters losing parts with non-red blood. Replies say the system is probably fine, or warn that many gore games were being banned and suggest a blood toggle — [Is Dismemberment Allowed?](https://devforum.roblox.com/t/is-dismemberment-allowed/3737528)
- 28 Oct 2025: a melee game with finishers and reset animations (peak about 80 concurrent) was removed for extreme violence and gore despite being age-restricted with gore toggles, and had to be re-uploaded as a new experience, losing its players. Replies call moderation inconsistent, and another game is reported taken down the same way (20 Dec 2025) — [Taken down for gore](https://devforum.roblox.com/t/roblox-game-taken-down-for-gore-what-are-the-limits/4028826)
- 25 Jun 2026: a game the poster says was properly rated 18+ was banned for violent content and gore three times. The poster says the action was automated and support was vague. Another user says the screenshots look mild — [Moderators thread](https://devforum.roblox.com/t/roblox-moderators-dont-even-know-the-rules/4702716)
- 9 Aug 2021: a complaint that excessive violence is undefined, citing a highly rated game with blood pools, exposed organs and dismemberment; another developer dropped a gibbing game over this fear — [TOS thread](https://devforum.roblox.com/t/tos-needs-to-clearly-define-excessive-violence/1402211)
- Skeletons alone: community replies (Oct 2020, not official) treat a stylised exposed skeleton as fine without blood or realism — [Halloween skeleton thread](https://devforum.roblox.com/t/is-a-skeleton-inappropriate-for-a-halloween-event/808205). A skeleton posed as hanged is a different matter under the self-harm rule (search excerpt, date not checked) — [Hanged skeleton thread](https://devforum.roblox.com/t/am-i-allowed-to-make-a-skeleton-look-as-if-it-was-hanged/2954348)

#### Outside rating systems, for comparison

- ESRB: bloodless dismemberment can fall under Violence, Blood and Gore means blood or mutilated body parts, and Animated Blood means discoloured or unrealistic blood — [ESRB ratings guide](https://www.esrb.org/ratings-guide/)
- PEGI: 7 covers very mild, implied or non-realistic violence, 12 covers slightly more graphic violence toward fantasy characters, 16 covers violence that looks as it would in real life, and 18 covers gross violence including against defenceless characters — [PEGI](https://pegi.info/what-do-the-labels-mean)

### Inferences

These are my readings. No Roblox source states them.

- Minimal is out for this game: eating is repeated by nature. Mild is the natural target because it explicitly allows repeated mild violence and heavy unrealistic blood.
- Does a skeleton or stylised flesh on sea creatures change the label from Mild? By the text, not if the consequence stays unrealistic. Every step up the ladder is worded around realistic-looking injuries, tissue, organs and blood. The practical risk is someone reading a bitten-off section as dismemberment, or a pink-red flesh cap as a lack of flesh with tissue showing. The table below is my risk reading:

| What the player sees | Likely reading | Why |
|---|---|---|
| Bitten section bursts into blocks and vanishes. Clean cartoon bones, plain flat-colour cut faces, no red | Mild | Unrealistic consequence, no tissue |
| Blood in stud-coloured blocks or a non-red colour, even a lot of it | Mild | Different colour or shape, heavy unrealistic blood allowed |
| Wet red meat texture on cut faces, tendons or veins modelled | Moderate | Fear row wording above |
| Organs or intestines visible | Restricted risk | Presence of organs in the strong row |
| Same bone reveal on avatars | Moderate or worse risk, plus moderation risk | Human-shaped bodies, closest to the dismemberment and mutilation examples |

- Moderate has a real cost beyond the label: it loses Kids accounts and everyone with no age check, per the April 2026 AMA. Restricted is a one-way door and removes the game's target audience altogether.
- Sea creatures get no written exemption, but neither is eating them treated as torture on its face. The torture clause suggests avoiding anything that dwells on a living creature's suffering: a bitten fish that keeps swimming with bones showing can read as a joke, but slow-repeating damage or a screaming animation is the part to keep away from.
- Avatars: violence against players counts equally, and the human-shaped body is where the risk concentrates. The safest match to the doc's own Mild example is that avatars never section and never show bones, and vanish or get swallowed whole. Dragging a live avatar around while biting off parts is the case most likely to read as torture or mutilation.
- Airliners and boats with people: fantasy biting is unlikely to be a problem, but keep anything from imitating a real disaster, given the real-world events clause.
- A toggle doesn't lower the label. The doc says to answer for the most extreme content a player can meet, and it says nothing about optional settings; one game with toggles was still taken down. So design the most extreme setting to fit Mild, and treat a setting as comfort rather than compliance.
- Because the label is self-declared and a wrong answer has consequences, answer the questionnaire honestly at the maximum level (repeated mild violence, unrealistic blood). Keep screenshots of what the worst state looks like, in case of review.
- A takedown appears to be the expensive failure: players lost on a forced re-upload. That argues for shipping the stylised version first and adding nothing more explicit later.

### Gaps

- I found no official ruling on stylised or blocky gore, skeletons, or sea creatures, and no staff reply in any enforcement thread read. No case about animals or fish surfaced.
- The Age-Restricted Content policy and Roblox's Content Maturity help article refused fetches (403). The asset rules for uploaded meshes and images are therefore unread. Whether a flesh texture or skeleton mesh trips automated asset moderation at upload needs an actual upload test on a private asset.
- The actual labels of comparable Roblox games, such as SharkBite: I could not find them. Checking the game pages directly would show real precedents.
- The date Moderate moved to 9+ wasn't confirmed before the search budget ended. The AMA wrap-up page doesn't mention that label.
- The forum reports are one-sided accounts from developers whose games were removed, so what was on screen isn't verifiable.

## 5. How do kids 8–15 react to skeleton and gore visuals, and what setting patterns exist?

### Takeaway

Direct research on skeleton or gore visuals in kids' games wasn't found. The nearest evidence is older TV research showing younger children react to appearance and older ones to realistic threats, and comparable shark games rate between 8+ and 13+ for blood. Blood settings are common, the usual pattern is to replace blood with something neutral, and at least one phone shark game makes blood opt-in.

### Cited Findings

- Joanne Cantor's work, reported in Education Week (1996): younger children react to how a character looks regardless of behaviour, older children weigh how the character acts and react more to realistic dangers they can imagine happening to them, and the oldest respond more to abstract threats. The article gives no exact age cutoffs, and it concerns TV and film — [Education Week](https://www.edweek.org/education/what-scares-children/1996/04)
- Same article: of 96 college students recalling childhood media scares, 30% cried or screamed, 19% had stomach problems, 46% had trouble sleeping, and nearly a third said effects lasted over a year. It's retrospective and self-selected — [Education Week](https://www.edweek.org/education/what-scares-children/1996/04)
- A Dutch survey of 7 to 12 year olds found TV fears and coping varied by age and gender (search excerpt, abstract only) — [Valkenburg et al., 2000](https://journals.sagepub.com/doi/10.1177/009365000027001004)
- Hungry Shark Evolution ratings disagree. Common Sense Media says age 8+, describing it as a simple, somewhat bloody game where blood comes from eating people and fish and from being hit (updated 30 Sept 2025) — [Common Sense Media](https://www.commonsensemedia.org/app-reviews/hungry-shark-evolution). Kid reviewers average 7+, based on just 5 reviews whose text I couldn't read — [Kid reviews](https://www.commonsensemedia.org/app-reviews/hungry-shark-evolution/user-reviews/child). The App Store shows 13+ — [App Store](https://apps.apple.com/us/app/hungry-shark-evolution/id535500008). Google Play shows Teen for violence and blood — [Google Play](https://play.google.com/store/apps/details/Hungry+Shark+Evolution?id=com.fgol.HungrySharkEvolution&hl=en_SG). SaferKid says 12+ (search excerpts for the last three) — [SaferKid](https://www.saferkid.com/app-reviews-for-parents/hungry-shark-evolution)
- Ultimate Shark Simulator on the App Store is 9+ with infrequent cartoon or fantasy violence, and its blood effects are something you turn on, with a line asking that you be of age or have a parent's permission — [App Store](https://apps.apple.com/us/app/ultimate-shark-simulator/id1010801515)
- Maneater, with realistic gore, is ESRB M (search excerpt) — [ESRB](https://www.esrb.org/ratings/36871/maneater/)
- Game Accessibility Guidelines: provide an option to reduce or remove blood and gore, since it can distress some players, while realism fans keep their option. Hit feedback must not rely on blood alone. Examples named include Tripwire's blood and dismemberment settings — [Game Accessibility Guidelines](https://gameaccessibilityguidelines.com/provide-an-option-to-disable-blood-and-gore/)

Toggle patterns seen (mostly community sources, search excerpts):

- Replace with smoke: Terraria's toggle removes blood and makes most enemies vanish in smoke — [TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/Main/AdjustableCensorship)
- Replace with sparks or dust: Gears of War's Gore Off (single blog source) — [KnowGamePlay](https://knowgameplay.blog/can-you-turn-off-blood-gears-of-war)
- Stop detaching: Warframe's setting means limbs don't detach and heads don't come off — [Steam discussion](https://steamcommunity.com/app/230410/discussions/0/3105773861171542480/)
- Blood off entirely: Monster Hunter Rise, reported as the first in the series with this option — [TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/Main/AdjustableCensorship)
- Opt-in rather than opt-out: Ultimate Shark Simulator, above.

Roblox-specific:

- Community advice is to default gore off (Jun and Nov 2025), but the toggle didn't protect the game in the October 2025 case — [Is Dismemberment Allowed?](https://devforum.roblox.com/t/is-dismemberment-allowed/3737528); [Taken down for gore](https://devforum.roblox.com/t/roblox-game-taken-down-for-gore-what-are-the-limits/4028826)
- PolicyService lets a game adapt per player, but the page's examples are only paid random items and trading (docs, read 2026-11-05) — [Content maturity](https://create.roblox.com/docs/production/promotion/content-maturity)

### Inferences

- A Mild label puts the game in front of 5 to 8 year olds too, and they are the group Cantor's work says reacts to looks. A half-eaten fish that keeps swimming may frighten them, or read as funny, depending on styling. Cartoon fishbones, big eyes and bright colours should help, but this is untested.
- For ages 8 to 15 the concern shifts to things that could happen to them, which again argues against section damage on human-shaped avatars more than on fish.
- A setting worth offering: a bones and blood option with a neutral replacement such as bubbles or stud blocks and no bones shown. Bite feedback must still work with it off (sound, a chunk disappearing, a pop), per the accessibility guideline. Whether it defaults on or off is a design call: an opt-in default is the most conservative and has a direct genre precedent.
- Short playtests with the target age and a parent present would give better evidence than anything published here.

### Gaps

- No published study of how 8 to 15 year olds respond to skeleton reveals or stylised gore in games was found. The evidence above is TV and film research from before Roblox existed, plus store ratings.
- The specific leads I wanted to check before the search budget ended: ESRB and PEGI ratings of very stylised games with bones or lost limbs (Among Us, Plants vs. Zombies) as precedents. Unverified, so not stated as fact.
- Whether Roblox exposes any per-player age signal suitable for defaulting a gore setting isn't documented in what I read. PolicyService's examples don't cover it.
- Kid review text on Common Sense Media didn't load, so what those children actually said about blood is unknown.
- One source in the search excerpts suggested about age 10 as a developmental threshold for these fear differences, but I couldn't tell which page it came from, so it isn't included as a finding.
