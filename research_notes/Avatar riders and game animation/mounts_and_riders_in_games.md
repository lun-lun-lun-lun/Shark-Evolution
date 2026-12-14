# Mounts and riders in games: how shipped games and Roblox games animate a rider on a moving creature

Research notes compiled 2026-11-08. Each finding is labelled by kind of source:

- **[dev]**: a statement by the game's developer or the platform owner (Roblox staff, Blizzard, Rockstar and so on).
- **[docs]**: official documentation.
- **[press]**: a journalist's write-up of a developer talk or interview.
- **[fan]**: a player, a fan wiki or a community developer. It is not a statement by the game's own developer.
- **[excerpt]**: the wording comes from a search engine's summary of the page, because the page itself could not be opened (blocked, 403 or 402, or too large). The wording is approximate.

Fandom wikis (Adopt Me!, Dragon Adventures and others) refused automated access (HTTP 402 and 403), and so did Bulbapedia, Zelda Dungeon, Icy Veins and TaleWorlds. Their facts below are excerpts only.

## 1. Horse riding in shipped games: what is authored, what is procedural, how riders react

### Takeaway
The best-documented system, Red Dead Redemption 2, treats the rider as one layer of the horse's locomotion. The rider's riding animations are authored separately and kept in step with the horse by rhythm "sync points" on footfalls and on the body's high and low points. Physics (Euphoria) takes over only when control is lost: falls, being dragged, impacts. Other studios document small procedural pieces on top of hand-authored poses: IK keeps the rein hand near the horse's neck in Bannerlord, and Team Ico used procedural foot placement and head look-at on its creatures. Designers repeatedly cut realism that fights the player, such as Agro refusing commands and RDR2's horses avoiding trees.

### Cited Findings
**Red Dead Redemption 2 (Rockstar, 2018)**
- [press] GDC 2021 AI Summit talk "Making the Believable Horses of Red Dead Redemption II" by Tobias Kleanthous (Rockstar North), written up by Tommy Thompson on 18 Nov 2021. Rider animation is largely separate from the horse's: a dedicated team made "a whole bunch of separate human animations for horseriding" — [Game Developer](https://www.gamedeveloper.com/design/rockstar-s-quest-for-the-ultimate-video-game-horse)
- [press] Rider and horse are kept together by "sync points". Horse animations carry rhythm metadata tied to the footfalls and to the high and low points of the body in each gait. Rider animations get matching rhythm tags, so the rider bobs in time with the horse — [Game Developer](https://www.gamedeveloper.com/design/rockstar-s-quest-for-the-ultimate-video-game-horse)
- [press] The locomotion system treats "the horse rider themself" as one of its motion layers. It also reacts to conditions such as "turning into the wind", with wind strength measured at runtime. The same locomotion framework is reused for other animals and for human characters — [Game Developer](https://www.gamedeveloper.com/design/rockstar-s-quest-for-the-ultimate-video-game-horse)
- [press] Horse locomotion uses six blend spaces covering three velocities (linear, angular, lateral), terrain pitch and lead foot. Animations are analysed automatically instead of by hand-tuned blend points. Acceleration and deceleration cycles govern gait changes, and the stopping animation leaves the player room to change their mind. Standard IK alone made hill-climbing look wrong, so the team added incline and decline animations clustered by pitch. Nav-mesh checks detect deep surfaces (water, snow, mud) — [Game Developer](https://www.gamedeveloper.com/design/rockstar-s-quest-for-the-ultimate-video-game-horse)
- [press] Avoidance predicts the horse's path and strafes laterally away from obstacles. Designers tagged cliff edges by hand. Avoidance was toned down so players can still ride into trees. About 6,300 unique motions cover 19 breeds. A utility-based "motivation" system (agitation, tiredness, injury and more) changes which animations play and how much the horse responds to input — [Game Developer](https://www.gamedeveloper.com/design/rockstar-s-quest-for-the-ultimate-video-game-horse)
- [press, excerpt] PC Gamer's write-up of the same talk says the riders "have a simple animation loop that plays as the horse moves, but the rider (and any passenger) is then 'fed' new animations based on the horse's animations, and their rhythms are blended together" — [PC Gamer](https://www.pcgamer.com/the-mind-boggling-work-that-went-into-red-dead-2s-incredibly-lifelike-horses) (page body not retrievable)
- [excerpt] An unofficial copy of the talk's slides reportedly says the rider and passenger are driven by two layers of the horse's locomotion data, and that the rider's parameters are interpolated separately from the locomotion controller — [slides copy](https://gta.com.ua/img/news/making-horses-rdr2-gdc2021.pdf) (over 10 MB, not opened)
- [dev, via press] Phil Hooker, Rockstar North's director of technology (VG247, 23 Oct 2018; reported by Wccftech on 24 Oct 2018): "We use Euphoria specifically to enhance the physics-based reactions of both humans and animals." When a rider's horse is shot, the outcomes include "rolling off the horse, being dragged in the stirrups, or even being trapped under a dead horse and fighting to get free." He also mentioned "making sure running your horse into vehicles, trees or buildings feels suitably intense" — [Wccftech](https://wccftech.com/rockstar-euphoria-evolved-rdr2/)
- [fan, secondhand] Actor Roger Clark (C2E2 2025) recalled that "they got all the horse animation done in 2 and a half weeks" with real horse wranglers. This is an actor's memory. A Wccftech headline quotes a Rockstar art lead: "We Iterated on RDR2's Horses for Years". The two probably describe the capture sessions and the overall iteration — [Popverse](https://www.thepopverse.com/gaming-rockstar-games-red-dead-redemption-2-real-horses-roger-clark-c2e2-2025/); [Wccftech](https://wccftech.com/rockstar-iterated-rdr2-horses-for-years/) (headline only)

**Mount & Blade II: Bannerlord (TaleWorlds)**
- [dev, excerpt] Dev Blog 14/03/19 (14 Mar 2019) calls riding and mounted combat "one of the focal points of our games". The rider's arm uses inverse kinematics so the hand stays "more or less in a position close to the horse's neck". The rider drops the reins during attack or defend animations and picks them up again afterwards, and "you can still steer the horse as normal" while the reins are down — [TaleWorlds blog](https://taleworlds.com/en/Games/Bannerlord/Blog/101) (403 on fetch)
- [dev, excerpt] Dev Blog 5, "Virtual Skeletons": mounted and melee animations are "inherently linked to gameplay", and motion-capturing a horse in combat "might present some animal rights issues" — [TaleWorlds blog](https://taleworlds.com/en/Games/Bannerlord/Blog/6)

**Shadow of the Colossus (Team Ico, 2005), and Team Ico/genDESIGN procedural animation**
- [dev, translated] GlitterBerri's translation of a staff interview with Fukuyama, Tanaka, Ueda and Niwa, posted 23 Jan 2012. Agro originally resisted the player, Ueda said: "if you were galloping along and suddenly attempted to reign in, Agro would resist you two or three times". It was cut because it got annoying. Tanaka: "I think it can be interesting when a horse doesn't want to listen to you." The team spent a day horse riding at Ueda's suggestion, and Agro's run "was redone countless times" — [GlitterBerri](https://glitterberri.com/?p=3489)
- [dev, translated] Early in development there was no strength stat: "Whether or not you'd fall depended on the speed and acceleration directly exerted on the player." Wander needed separate bow-holding animations on foot, on horseback and on a colossus. Ueda said the colossi came alive when "they'd crane their necks to look at Wander". Tanaka said size needed more than slowness: "it wasn't enough for them to be slow, we had to express their size as well". The camera angle also changed how big they looked — [GlitterBerri](https://glitterberri.com/?p=3489)
- [dev] genDESIGN's CEDEC 2017 slides (31 Aug 2017, English translation) list Agro and the four-legged and snake-like colossi as Shadow of the Colossus examples of procedural animation. They list ICO's "matching feet with steps of different heights" and "holding hands" — [slides](https://docs.google.com/presentation/d/1cYDabTQGYe09w3PyUU4XLrDn2fHy9X5eJIFUjVDt89U/htmlpresent)
- [ref, excerpt] Wander grips fur and ledges on a colossus "while it thrashes about in an attempt to dislodge him", limited by a stamina gauge that drains while he hangs on — [Wikipedia](https://en.wikipedia.org/wiki/Shadow_of_the_Colossus). A fan site claims IK makes his body follow each surface. No developer confirmation was found.

**Ghost of Tsushima (Sucker Punch, 2020) and Ghost of Yōtei (2025)**
- [fan, expert critique] Alice Ruppert, an equestrian games blogger at The Mane Quest (1 May 2023):
  - Jin can "mount and dismount without the horse coming to a complete halt", which she calls "buttery smooth and intuitive".
  - "You can't jump on purpose, but the horse will leap by itself when necessary."
  - Walk and trot are blended by stick pressure, so holding a walk "requires active concentration".
  - In the gallop, "the forelegs are thrown forward almost horizontally", and the head bob is "too extreme". The canter through tight turns becomes "hectic stomping".
  - She suggests better inverse kinematics — [The Mane Quest](https://www.themanequest.com/blog/2023/5/1/the-horses-in-ghost-of-tsushima-wonderful-details-and-fundamental-problems)
- [dev, excerpt] Creative director Jason Connell told US Gamer: "Your horse is not gonna die". It gets scared and runs away instead — [GamesRadar](https://gamesradar.com/your-horse-cant-die-in-ghost-of-tsushima-and-were-eternally-grateful)
- [dev, excerpt] For Ghost of Yōtei, Nate Fox said Sucker Punch invested in making horse riding "feel more like a skill", and horses can now jump — [Gaming Bible](https://www.gamingbible.com/features/ghost-of-yotei-developer-interview-833781-20251008)

**Zelda: Breath of the Wild (Nintendo, 2017)**
- [fan wiki, excerpt] Bond is a 100-point scale, and a horse obeys Link more as it rises. A horse with high bond follows roads without being steered. Soothing it after a gallop, or when it strays, raises the bond — [Zelda Dungeon wiki](https://www.zeldadungeon.net/wiki/Horse_(Breath_of_the_Wild)); [Zelda Wiki: Bond](https://zeldawiki.wiki/wiki/Bond)

**Elden Ring (FromSoftware, 2022)**
- [dev, secondary, excerpt]
  - Miyazaki (Famitsu): Torrent is a spectral steed so it can be summoned and dismissed instantly.
  - Miyazaki (EDGE 367): "At no point do we want to enforce horse riding or mounted combat on the player."
  - Producer Yasuhiro Kitao (Tokyo Game Show 2021): Torrent can double jump and can't be called in dungeons.
  - Previews: you can't block on horseback, and attacks go only to the left or right of the mount — [GamesRadar](https://gamesradar.com/elden-ring-adds-horseback-riding-to-help-cross-an-open-world-more-vast-than-dark-souls); [PSX Extreme](https://psxextreme.com/news/mounted-combat-in-elden-ring-will-be-optional/)

**Assassin's Creed and The Witcher 3**
- [dev anecdote, excerpt] A developer said the first Assassin's Creed's (2007) horses were "just twisted f***ed up human skeletons" — [GamesRadar](https://gamesradar.com/the-original-assassins-creed-horses-are-just-twisted-fed-up-human-skeletons); [80.lv](https://80.lv/articles/former-ubisoft-developer-on-assassin-s-creed-s-horses-malik)
- [press] Ubisoft motion-captured a camel for Assassin's Creed Origins (2017) — [Kotaku AU](https://www.kotaku.com.au/2017/10/ubisoft-mo-copped-a-camel/)
- [excerpt] Simon Clavet introduced motion matching at GDC 2016 (For Honor). A Russian report says Ubisoft also used it partly in Assassin's Creed Odyssey. No source confirms it for AC's horses — [DTF](https://dtf.ru/gameindustry/181778)
- [dev/press, excerpt] CD Projekt Red's April Fools video of 1 Apr 2016 joked that Roach's glitches were deliberate. A later GamesRadar report says CDPR fixed Roach's movement behaviour but lets players switch the fix off. No rider-animation tech was found — [Tech Times](https://www.techtimes.com/articles/146402/20160401/cd-projekt-red-explains-why-the-witcher-3s-horse-was-so-buggy.htm); [GamesRadar](https://www.gamesradar.com/games/the-witcher/cd-projekt-red-defies-all-that-is-good-in-the-witcher-3-songs-of-the-past-by-fixing-roachs-movement-behavior-but-mercifully-lets-us-turn-the-fix-off-to-preserve-the-horses-shenanigans/)

### Inferences
- The industry pattern is that the rider is a function of the mount. Authored base loops carry phase (rhythm) tags matched to the mount's cycle, and small procedural fixes sit on top: a hand pinned to a grip, a look-at. Physics comes in only when control is lost. For a swimming shark, the equivalent of RDR2's footfall tags is the tail-beat phase and its high and low points. The rider's bob should be phase-locked to the stroke the client already computes to draw the swim.
- Developers keep cutting "realistic" mount behaviour that fights player control: Agro's resistance, RDR2's tree avoidance, Ghost's automatic leaps, BotW's road-following. A ridden shark should obey the stick, and the rider's body should sell the physicality.
- Shadow of the Colossus's early rule, falling "depended on the speed and acceleration directly exerted on the player", is a ready-made rule for being thrown: compare the shark's sudden deceleration or impact acceleration against a grip threshold.
- Separate holds for actions (Wander's bow on horseback, Bannerlord letting go of the reins to attack) suggest the rider should briefly release or shift a grip when the shark bites, then re-grip.

### Gaps
- No primary technical source was found for rider lean, IK or turn reactions in The Witcher 3, Ghost of Tsushima, Breath of the Wild or Tears of the Kingdom, Elden Ring, or any Assassin's Creed. The GDC Vault recording and slides of the RDR2 talk were not opened, so the "two layers of locomotion data" detail is unverified. The TaleWorlds blog pages returned 403, so their wording is from excerpts.

## 2. Flying and swimming mounts (WoW, Guild Wars 2, Monster Hunter, ARK, Horizon, dragons, ocean games, shark riding)

### Takeaway
MMOs document how hard it is to fit one rider system to hundreds of mounts. WoW scales mounts per rider race, and players still complain that riders look stiff, bob "like a cork", or sway "like they're about to be thrown off" once momentum flight arrived. Swimming-mount precedents split into two readings:

- **Sitting astride a saddle:** ARK's Megalodon, and WoW's sea mounts as players know them; nothing below documents those.
- **Holding on and being towed:** grabbing a fin in ABZÛ and Endless Ocean, the Guild Wars 2 skimmer's "scuba scooter" handlebars underwater (one player's description), and Fortnite's Loot Shark towing a water-skier.

The holding-on reading suits small or fast creatures. The only shipped shark mounts found are Pokémon Sun/Moon's Sharpedo, Fortnite's Loot Shark and ABZÛ's great white.

### Cited Findings
**World of Warcraft (Blizzard)**
- [dev] Patch 8.2 PTR, community manager Kaivax (Wowhead news, 22 May 2019): "We're adjusting their sizing down on normal* mounts. This allows us to correct many art and animation bugs with these specific races when mounted." He added that "gnomes can actually reach their reins, and tauren can fit through more doorways when mounted". Small mounts such as hyenas were excluded: "we're not sizing tauren differently on small mounts at this time." The headlines of the time describe it as WoW shrinking the mounts of tauren and gnomes — [devtrackers.gg copy](https://devtrackers.gg/warcraft/p/a4abac59-gnome-and-tauren-mount-size-update); [Wowhead](https://www.wowhead.com/news=291877/gnome-and-tauren-mount-size-changes); [MeinMMO](https://mein-mmo.de/en/wow-shrinks-the-mounts-of-tauren-and-gnomes-in-the-next-patch,350702)
- [press, headline only] "Size matters: Tauren shrinkage" (Engadget/WoW Insider, 27 Mar 2008). The headline suggests tauren riders were already being shrunk on mounts in 2008. The article body was not read — [Engadget](https://www.engadget.com/2008-03-27-size-matters-tauren-shrinkage.html)
- [fan] Player reactions on the official forum, 23–24 May 2019:
  - Draenei were left out. A player explained that draenei mounts "need better upscaling, especially when it comes to horses and male draenei."
  - Zandalari trolls are much bigger than their mounts, and the Cobalt Pterrordax shrinks its riders.
  - Male pandaren make many mounts look small, and some seats "clip into the rider's back" (the priest class mount) — [Blizzard forums](https://us.forums.blizzard.com/en/wow/t/gnome-and-tauren-mount-size-update/181108)
- [fan, excerpt] In a thread titled "Mounts that shrink your character are a huge slap in the face", a player reports a shaman class mount shrinking a Dark Iron Dwarf "to half size or less". Posters asked for mounts to scale up instead — [Blizzard forums](https://us.forums.blizzard.com/en/wow/t/mounts-that-shrink-your-character-are-a-huge-slap-in-the-face/405890)
- [dev, excerpt] Taivan (Dragonflight): Blizzard said it "recently reduced the default size of the mount to alleviate some animation bugs". Players objected that it went from nearly mammoth size to about the size of a dire wolf or horse — [Icy Veins forum](https://www.icy-veins.com/forums/topic/78489-taivan-size-change-clarifications); [Icy Veins forum](https://www.icy-veins.com/forums/topic/78408-taivans-size-nerfed/?tab=comments)
- [fan] Raptora mounts, 16 Apr 2022:
  - The wide-legged rider stance "just looks so silly" and "doesn't really fix clipping issues anyway".
  - The Skyblazer uses the same skeleton with the legs clipping through, yet "looks more elegant".
  - Riders bob up and down independently of the mount, "like a cork bobbing in water".
  - Robes make the wide stance look worse.
  - No Blizzard reply — [Blizzard forums](https://us.forums.blizzard.com/en/wow/t/raptora-mounts-riders-pose/1220538)
- [fan] Bug report of 10 Sep 2024, after Skyriding came to most mounts: riders are "swaying back and forth in the saddle like they're about to be thrown off!", and on the Skyriding skeleton some wings sit too far down the spine. It asks that "Rider animations really need some stabilization!" — [Blizzard forums](https://us.forums.blizzard.com/en/wow/t/mount-riding-animation/1951093)
- [fan] EU forum, 29 May 2023: the poster calls the character's stiffness on mounts, "whether running or flying", the problem, while saying the mounts' own animations are fine. They call Guild Wars 2's riding "top notch" — [Blizzard EU forums](https://eu.forums.blizzard.com/en/wow/t/any-chance-for-update-riding-animation-in-the-near-future-or-distant-one/450844)
- [press, excerpt] Dragonriding and Skyriding:
  - MeinMMO: it needs special animations for takeoff and diving, and over 600 mounts share over 150 models, so retrofitting is "quite a massive task".
  - Windows Central: Blizzard "had to refactor aspects of the game's movement engine" for its physics while keeping Warcraft's responsiveness.
  - Shacknews: physics flight stayed on the Dragon Isles partly because "there's a ton of animation support for it".
  - Wowhead datamining (10.1.5 PTR, 2023): over 100 old drake mounts received dragonriding animations, and a Wowhead commenter wrote "drake animations are really sick, player character could use some work though" — [MeinMMO](https://mein-mmo.de/en/wow-dragonriding-in-the-old-world-blizzard-has-no-choice,974134); [Windows Central](https://www.windowscentral.com/gaming/pc-gaming/world-of-warcraft-dragonflight-mega-interview-the-future-of-the-mmo); [Shacknews](https://shacknews.com/article/129925/world-of-warcraft-dragonflight-keeps-dragon-riding-to-dragon-isles-for-now); [Wowhead](https://www.wowhead.com/news/dragonriding-in-patch-10-1-5-old-world-more-mounts-and-flight-styles-332944?page=3)

**Guild Wars 2 (ArenaNet)**
- [dev] Developer diary by Roy Cronacher (29 Aug 2017):
  - Mounts were meant to be "a visceral, organic experience that feels like you're riding a real animal". "Joy of Movement" was a pillar.
  - Each mount's physics reflects its anatomy. The skimmer "never touches the ground", so it has low friction and slides like a drift car.
  - Each mount got a custom camera.
  - "Engage skills" let riders attack straight from the mount, because in testing manual dismounting "felt clunky and bad".
  - When a mount's health reaches zero the rider is forcibly dismounted, but stays at full health — [GuildWars2.com](https://www.guildwars2.com/en/news/developer-diary-joy-of-movement-on-mounts/)
- [press] ArenaNet's Roller Beetle video (MMOBomb, 28 Jun 2018): "One of the most challenging aspects of the beetle was where the rider would sit." An early unicycle concept was dropped in favour of an asura speeder-bike saddle — [MMOBomb](https://mmobomb.com/news/arenanet-dives-design-latest-gw2-mount-roller-beetle)
- [press, excerpt] The griffon "took a lot more iteration than any of the mounts in order to dial in its movement" (Cronacher) — [PCGamesN](https://www.pcgamesn.com/guild-wars-2/gw2-griffon-path-of-fire-secret-design)
- [wiki, excerpt] The skimmer dives underwater after the "Skimming the Depths" mastery. Visions of Eternity (2025) added an "Advanced Hydrodynamics" Dive skill and "Riptide Rider" — [GW2 Wiki](https://wiki.guildwars2.com/wiki/Skimmer); [GW2 news](https://www.guildwars2.com/news/new-skimmer-updates-splash-onto-the-scene-with-visions-of-eternity/)
- [fan, excerpt] A player post says that underwater the character "holds the handlebars of the skimmer like a scuba scooter" — [GW2 forums](https://en-forum.guildwars2.com/topic/38390-underwater-mount-needed/page/2/) (which thread it came from is uncertain)

**ARK: Survival Evolved / Ascended (Studio Wildcard)**
- [fan wiki, excerpt] The Megalodon Saddle is a standard riding saddle, and riders must keep their oxygen up. The Mosasaur Platform Saddle carries structures (a 4×6 foundation) and can't be removed while structures are on it. The Mosasaur can still attack and harvest while carrying it — [ARK wiki](https://ark.wiki.gg/wiki/Mosasaur_Platform_Saddle); [ARK wiki (fandom)](https://ark.fandom.com/wiki/Megalodon_Saddle)
- [fan, modders] Rideable dino skeletons carry "a player & saddle socket", which modders copy to a new skeleton and scale. One suggests mounting the saddled dino in Play In Editor and adjusting the socket "whilst that is live". The rider sits differently in-game until the skeleton and animations are retargeted — [UE forums](https://forums.unrealengine.com/t/please-help-cant-make-dodo-rideable/39735); [UE forums](https://forums.unrealengine.com/t/rider-position-unchanged-in-game-compared-to-devkit/84886); [UE forums](https://forums.unrealengine.com/t/making-a-non-ridable-dino-rideable-help/38828)

**Pokémon Sun/Moon (Game Freak, 2016): Sharpedo, a shark mount**
- [fan wiki, excerpt] Ride Pokémon replace the HM moves, and Lapras and Sharpedo take over Surf. "Sharpedo Jet" surfs rapidly and smashes rocks in the water. The player wears special Riding Wear while riding, and its look changes on Pokémon that travel on water — [Bulbapedia: Poké Ride](https://bulbapedia.bulbagarden.net/wiki/Poké_Ride); [Bulbapedia: Sharpedo Jet](https://bulbapedia.bulbagarden.net/wiki/Sharpedo_Jet)

**Ocean games: ABZÛ, Endless Ocean, Fortnite**
- [press, excerpt] ABZÛ (Giant Squid, 2016): "You can grab onto many of the larger creatures and take them for a ride, either letting them take you where they want to go or guiding their movement yourself." Rideable creatures include manta rays, turtles, goliath groupers and dolphins, and whales breach the surface while ridden. The great white can be ridden only in the last chapter — [Windows Central](https://windowscentral.com/abzu-review); [GamesRadar](https://www.gamesradar.com/getting-lost-in-beautiful-underwater-paradise-abzu); [TrueAchievements](https://www.trueachievements.com/game/ABZU/walkthrough/3)
- [press/fan, excerpt] Endless Ocean: Blue World (2009–2010): you grab a dolphin's or whale's fin "to take a ride", and a befriended dolphin partner gives a player-controlled lift. Per Tropedia, rides in the first game can't be steered. A trailer showed multiplayer whale-riding — [Common Sense Media](https://www.commonsensemedia.org/game-reviews/endless-ocean-blue-world); [Scout Life](https://scoutlife.org/?p=12148); [Tropedia](https://tropedia.fandom.com/wiki/Endless_Ocean); [Shacknews](https://www.shacknews.com/article/62246/endless-ocean-blue-world-trailer)
- [press/fan wiki, excerpt] Fortnite Loot Sharks (Chapter 2 Season 3, June 2020): you cast a fishing rod in front of a shark, and once it bites you are pulled behind it on water skis. Staying on land too long disconnects the rod, and the shark goes back to its AI — [GameSpot](https://www.gamespot.com/articles/fortnites-new-loot-sharks-are-spicing-up-season-3/1100-6478656/); [Looper](https://www.looper.com/218721/heres-how-to-ride-a-shark-in-fortnite-chapter-2-season-3); [Fortnite wiki](https://fortnite-archive.fandom.com/wiki/Fishing_Rod)

**Monster Hunter and Horizon**
- [press/guide, excerpt] Monster Hunter's "mounting", where the hunter clings to a monster's back, began in MH4 (Sep 2013). In World the mounted monster concentrates on bucking the rider. In Wilds the hunter is dismounted when stamina reaches 0, and holding the brace button before a big hit reduces the stamina drain — [GameRevolution](https://www.gamerevolution.com/guides/364109-monster-hunter-world-mount-monsters); [PCGamesN](https://www.pcgamesn.com/monster-hunter-wilds/mount-how-to); [Kotaku](https://kotaku.com/monster-hunter-wilds-how-to-mount-master-mounter-1851775446)
- [guide] In Horizon Zero Dawn, Aloy must sneak up undetected to override a machine, and only a few overridden machines (the Strider first) can be ridden. No developer material on the riding animation was found — [Shacknews](https://www.shacknews.com/article/99124/horizon-zero-dawn-how-to-override-machines)

### Inferences
- MMO evidence says riders, not mounts, draw the "stiff" complaints. One sit pose reused across hundreds of mounts, bobbing out of phase with the mount and anti-clipping stances read as cheap.
- Momentum flight such as Dragonriding forced a large new set of mount animations (takeoff, dive), and the rider lagged behind. A diving, rolling shark needs rider poses for those moves too, not just a seat.
- For a swimming shark, "hold the dorsal fin and trail or straddle" is what ABZÛ, Endless Ocean and the Guild Wars 2 skimmer show for swimming creatures. It also hides leg clipping on thin bodies. Sitting astride suits big, broad sharks (ARK's Megalodon). Fortnite's tow keeps the avatar off the shark altogether, which suits tiny sharks.
- ARK's Megalodon oxygen rule and Fortnite's "too long on land" rule are examples of environment-based dismount rules for sea mounts.

### Gaps
- No developer statements were found on rider animation for Monster Hunter Rise (Palamute, Wyvern Riding) or Monster Hunter Stories, Horizon (Strider, Sunwing), How to Train Your Dragon games, Skyrim's dragon riding, ARK's rider IK, or Palworld (not searched).
- Spyro has no rider. No rideable creatures were found for Sea of Thieves, and Subnautica's were not checked.
- No primary source shows how WoW stores per-race seat offsets or chooses rider animations per mount type.

## 3. Roblox: how games put a player's own avatar on a pet or creature

### Takeaway
Roblox's built-in Seat welds any avatar's root a fixed 2 studs above the seat, and HipHeight does nothing while seated. A sit animation that moves the root is not scaled with the avatar, so small or tall avatars float or sink. Roblox staff advice since 2018–2019 is to remove root translation from ride animations and compute the seat offset in code from the avatar's actual rig and scale, on every client.

The common do-it-yourself mount is a model joined to the HumanoidRootPart with a Motor6D or weld, with a custom sit animation and humanoid states set so the avatar doesn't "trip". IKControl (out of beta in January 2023) can pin hands and feet to grips but is R15-centred. Since July 2025, Avatar Settings let a game scale avatars to a set height or range while keeping their proportions.

How Adopt Me!, Dragon Adventures and the horse games actually pose and scale riders could not be verified. One exception: Adopt Me!'s programmer hit the scaled-character seat problem in 2018.

### Cited Findings
**Engine facts**
- [docs] Seat: when a character touches an enabled Seat, a weld named "SeatWeld" is made between the seat and its HumanoidRootPart, with C0 and C1 set so the character sits 2 studs above the seat. The default character scripts play the sitting animation. `Occupant` is read-only and is not replicated. Jumping leaves the seat. There is a per-seat cooldown, currently 3 s, which the docs say not to rely on. `Seat:Sit(humanoid)` forces a sit — [Roblox creator-docs, Seat](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Seat.yaml)
- [fan] CriticalDucky (13 Jul 2021), whose custom character's legs are 2.575 studs (0.575 longer than standard): seats weld characters "2 studs above the seat, with HipHeight doing no effect". The only workaround was offsetting the animation, which they found hacky and which made the sit transition look wonky — [DevForum](https://devforum.roblox.com/t/custom-character-is-sitting-at-the-wrong-height/1346896)
- [dev] TheGamer101 (Roblox staff, announcement of 27 Mar 2019): the HumanoidRootPart of scaled Humanoids was moved so its bottom sits at the hip joints, and HipHeight now reflects leg length. The post warns about "custom seat code which uses a hard coded offset for the HumanoidRootPart above the seat", and gives code that computes the offset from the rig and scale. Animations that offset the Root joint for knee bend become more accurate for scaled R15 and Rthro characters — [DevForum](https://devforum.roblox.com/t/humanoidrootpart-positioning-adjustment-for-automatically-scaled-humanoids/258555)
- [dev] NewFissy (Adopt Me!'s programmer) on 19–24 Mar 2018: a custom sit animation on a VehicleSeat works for a normal-size Humanoid, but a half-scaled baby character hovers.
  - TheGamer101 (Roblox staff) explained that the hover comes from a translation on the Root joint baked into the animation: "When you scale the character this translation is not scaled so it results in a positioning issue for the scaled character." His fix: remove the translation and set the Root joint's Transform in code with the scale factor, which "must run on all clients". Or, if only a few sizes are allowed, make one animation per size.
  - NewFissy later reported a working fix. Its details are only in screenshots — [DevForum](https://devforum.roblox.com/t/custom-seating-animation-issues/106733); his role and Adopt Me!'s 13 Jul 2017 release are on [Wikipedia](https://en.wikipedia.org/wiki/Adopt_Me!)
- [fan, excerpt] Roblox does not change animations for a character's original size, so a custom animation's XYZ bone offsets are kept as authored — [DevForum](https://devforum.roblox.com/t/custom-character-rig-scaling-crucial/1636543)
- [fan, excerpt]
  - HipHeight is not recalculated when an Rthro package's parts or scales change, which leaves feet floating or sunk — [DevForum](https://devforum.roblox.com/t/rthro-packages-make-the-position-of-humanoidrootpart-inconsistent-with-avatar-scale-settings-disabled/207610)
  - A UGC bundle's HipHeight comes from the bottom of its feet mesh — [DevForum](https://devforum.roblox.com/t/ugc-hipheight-faulty-derivation/3292272)
  - Characters sat lower on unanchored Seats and VehicleSeats (an older report; whether it was fixed is unknown) — [DevForum](https://devforum.roblox.com/t/character-sit-height-is-lower-than-before-on-unanchored-seats-and-vehicleseats/197004)
- [fan, community spec] "Rthro Scaling Specification" by Maximum_ADHD (11 Nov 2018, revised 23 Apr 2019; a community member, not staff):
  - BodyTypeScale blends Classic to Rthro, and BodyProportionScale blends Normal to Slender, each from 0 to 1.
  - Going from R15 to Rthro scales upper-leg height by 1.506 (Normal) or 1.401 (Slender), upper-torso height by 1.310 or 1.204, and the head by 0.942 — [DevForum](https://devforum.roblox.com/t/rthro-scaling-specification/199611)
- [docs, deprecated, excerpt] R6 avatars have only 6 parts, "giving them a very limited range of animated motion", while R15 has 15 — [old Developer Hub mirror](https://devel.pages.dev/developer.roblox.com/en-us/articles/roblox-avatars)
- [dev] Avatar Settings (Roblox staff, 21 Jul 2025; update 19 Aug 2025):
  - Controls cover body proportions, parts and "a new Custom Scale control": "When you set a specific height or range, Avatars are scaled to that height while maintaining their proportions."
  - Other options: managing overly large clothing, removing or replacing accessories by category, and "a uniform collision box for all avatars".
  - Caveat: "Certain UGC avatars will still appear to be smaller than the chosen height." Scripts may need to read the Settings height because scaling may not have finished.
  - R15-only, R6-only or both is said to be under a menu (community reply) — [DevForum](https://devforum.roblox.com/t/introducing-avatar-settings-more-control-for-developers-better-expression-for-players/3828640)
- [docs] IKControl:
  - It "generate[s] procedural animation poses using Inverse Kinematics" and must be a child of a Humanoid or AnimationController that has an Animator.
  - Types are Transform, Position, Rotation and LookAt. EndEffector can be a BasePart, Motor6D, Bone or Attachment.
  - It "will override the animation for all the parts between the ChainRoot and the EndEffector", and Weight (0–1) blends it. Weight 0 doesn't disable it; Enabled does.
  - `Pole` sets the bend direction. SmoothTime defaults to 0.05. Higher Priority is resolved later.
  - Replication and performance are not documented — [Roblox creator-docs, IKControl](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/IKControl.yaml)
- [dev+fan] IKControl left beta on 20 Jan 2023 (Roblox announcement posted by sg3cko), adding support for custom rigs, smoothing, poles and Attachment end-effectors. It also changed BasePart end-effectors: "Specifying a BasePart as EndEffector now moves its center to the target, not the motor or joint." In the replies, community members disagree on R6: one says it is "currently limited to R15 rigs", another that it works on non-R15 rigs with an AnimationController. Others report chains that "twist like a candy wrapper" — [DevForum](https://devforum.roblox.com/t/ik-controls-are-now-out-of-beta/2156480). A search excerpt says one user saw frame rates in single digits with IK on. The setup is unknown, and so is which reply in the beta thread says it — [DevForum IK beta thread](https://devforum.roblox.com/t/inverse-kinematics-control-instance-for-animation-is-now-in-beta/1999010?page=7)

**How community developers build mounts**
- [fan] "How To Make A Rideable Mount, Such As Riding A Horse" (22–23 Oct 2018):
  - A VehicleSeat with BodyVelocity and BodyAngularVelocity "was only working in a straight area".
  - The mount can be "a model inside the character with it's torso connected to your humanoidrootpart with a Motor6D joint", so rider and mount animate as one rig.
  - A reply of 18 Apr 2026 suggests getting a leaning bike stable first, then hiding it and welding the horse model on — [DevForum](https://devforum.roblox.com/t/how-to-make-a-rideable-mount-such-as-riding-a-horse/192015)
- [fan + dev] "Humanoids Trip When Mounting Horses" (12 Dec 2018): the mounts use an AnimationController, and the rider is joined by a Motor6D with the hip height offset so they look seated. Humanoids sometimes stay "tripping" for about a minute. TheGamer101 (staff) said FallingDown and Ragdoll are the tripping states. PlatformStanding "was made for skateboards" and turns off floor raycasting and hovering, so it might suit mounts — [DevForum](https://devforum.roblox.com/t/humanoids-trip-when-mounting-horses/210642)
- [fan, excerpt] Other threads:
  - A "Mount" part on the creature's rig works as the seat, but "the seat just has to be adjusted" because the rider floats — [DevForum](https://devforum.roblox.com/t/looking-for-help-with-fixing-a-humanoid-rigged-animal/1575462)
  - Detect the rider through the Seat's Occupant, then join the character to the mount with a Motor6D — [DevForum](https://devforum.roblox.com/t/how-do-i-make-a-ridable-mount-mech-robot-creature/2034476)
  - If the mount's Humanoid has the same name as the player's, the seat script can sit the wrong one — [DevForum](https://devforum.roblox.com/t/help-with-horse-or-custom-humanoid/1845791)

**Big Roblox games**
- [fan, speculation] "How adopt me made pets?" (23 Jan 2021) has no Adopt Me! developer in it. Users guess AnimationControllers and AlignOrientation, and note that when you fly on a pet "the pet looks where the camera looks" — [DevForum](https://devforum.roblox.com/t/how-adopt-me-made-pets/1001055)
- [fan wiki, excerpt] In Adopt Me! a Ride-A-Pet Potion makes a pet permanently rideable through a "Ride" option, and a Fly-A-Pet Potion makes it fly. Some event pets ship able to ride and fly — [Adopt Me! Wiki](https://adoptme.fandom.com/wiki/Fly-A-Pet_Potion); [U7BUY guide](https://www.u7buy.com/blog/adopt-me-ride-vs-fly-potion/)
- [fan] A commissioned developer was asked for "a rideable mount/pet ... similar to the Adopt Me! pet system" and found no clear technique on the forum (27 Jul 2021). This shows Adopt Me!'s riding is the reference players expect — [DevForum](https://devforum.roblox.com/t/how-to-make-a-rideable-pet/1377083)
- [fan] The Mane Quest's survey of Roblox horse games (Wild Horse Islands, Horse Valley; 8 Apr 2022) does not cover riding animation ("This isn't a review however") — [The Mane Quest](https://themanequest.com/blog/2022/4/8/wild-horse-islands-horse-valley-and-more-horse-games-on-roblox)

### Inferences
- A physical Seat is the wrong tool for riders of any size: its 2-stud weld ignores leg length. A joint from the shark's seat point to the HumanoidRootPart, whose offset is computed from that avatar's hip height or leg part sizes (TheGamer101's 2019 approach), fixes floating and sinking. Ride animations should carry no root translation. Any root offset should be set in code, scaled per avatar, and run on every client (TheGamer101, 2018).
- Rthro legs are roughly 40–50% longer relative to the body than classic R15 (factors 1.401–1.506). A straddle pose authored on a classic R15 will push Rthro feet far below a small shark's belly or into its flanks. Leg spread and knee bend need to depend on leg length and on the shark's girth at the seat, through IKControl targets on R15 or several pose variants.
- R6 has no knees or elbows, and community reports disagree on IKControl for R6. R6 riders probably need their own authored poses per mount size class, or Motor6D C0 and Transform tweaks, instead of IK.
- Avatar Settings' custom height or range is the platform's own way to bound extremes, but UGC avatars can still come out smaller, so the rider code must still handle odd sizes.
- Humanoid state matters. Disabling FallingDown and Ragdoll, or using PlatformStanding or Physics while mounted, avoids the "tripping" bug.

### Gaps
- How Adopt Me! actually poses or scales an avatar on pets of different sizes (baby to adult, mega/neon) was not found: the wiki is blocked and no developer statement exists.
- Dragon Adventures (Sonar Studios), Wild Horse Islands (Happy Acres) and other horse games, Creatures of Sonaria (players are the creatures), Shark Bite (no riding found) and Pet Simulator riding were not documented. Reddit complaints about Roblox riding did not surface in search.

## 4. Fitting riders of different body sizes and proportions onto many mounts

### Takeaway
Shipped games use six levers, often together:

1. Scale the rider on the mount. A 2008 "Tauren shrinkage" headline suggests WoW did this early, and some class mounts still shrink riders, which players hate.
2. Scale the mount for the rider. WoW did this for tauren and gnomes on "normal" mounts in 2019, and FFXIV players say some mounts resize per race.
3. Use mount size categories that skip some rules. WoW's "small" mounts don't get the tauren change.
4. Tune per-mount sockets and seat positions by hand: ARK's player and saddle sockets; Guild Wars 2's "where the rider would sit" as one of the hardest parts of the Roller Beetle.
5. Pin hands and feet to grips with IK (Bannerlord's rein hand; Roblox's IKControl).
6. Control what the rider wears while riding (Pokémon's Riding Wear).

Visible failures players call out: shrunken riders, hands that don't reach the reins or handlebars, floating, seats clipping into backs, robes and wide stances.

### Cited Findings
- [dev] WoW 8.2 (2019): resizing for tauren and gnomes on normal mounts was done to "correct many art and animation bugs" so that "gnomes can actually reach their reins, and tauren can fit through more doorways". Small mounts were excluded — [devtrackers.gg](https://devtrackers.gg/warcraft/p/a4abac59-gnome-and-tauren-mount-size-update)
- [fan] WoW players: draenei need "better upscaling"; Zandalari trolls dwarf their mounts; the Cobalt Pterrordax shrinks riders; male pandaren make mounts look small, and some seats clip into the rider's back (May 2019) — [Blizzard forums](https://us.forums.blizzard.com/en/wow/t/gnome-and-tauren-mount-size-update/181108). A class mount shrinks a Dark Iron Dwarf "to half size or less" (excerpt) — [Blizzard forums](https://us.forums.blizzard.com/en/wow/t/mounts-that-shrink-your-character-are-a-huge-slap-in-the-face/405890)
- [fan] The anti-clipping wide-legged stance "doesn't really fix clipping issues anyway" and "looks so silly" (Raptora, Apr 2022), and robes make it worse — [Blizzard forums](https://us.forums.blizzard.com/en/wow/t/raptora-mounts-riders-pose/1220538)
- [fan, excerpt] FFXIV players (official forums and Steam, threads not opened):
  - Some mounts resize per race and others don't. Multi-seat mounts keep a fixed size.
  - Per a mount guide, Sleipnir "changes size to fit its rider".
  - Some Roegadyn clip through a mount's hull, and some Lalafell float above the handlebars.
  - A Hrothgar player says their hands don't touch the handlebars.
  - One player guesses that mounts that don't scale use a different seating pose per race.
  - There is no official Square Enix rule — [Square Enix forum](https://forum.square-enix.com/ffxiv/showthread.php?p=4398096); [Square Enix forum, Hrothgar complaint](https://forum.square-enix.com/ffxiv/threads/398137-Hrothgar-General-complaint); [Steam discussion](https://steamcommunity.com/app/39210/discussions/0/2147595247330981312)
- [press] Guild Wars 2's Roller Beetle: "One of the most challenging aspects of the beetle was where the rider would sit" (2018) — [MMOBomb](https://mmobomb.com/news/arenanet-dives-design-latest-gw2-mount-roller-beetle)
- [fan, modders] ARK: each rideable skeleton has a player socket and a saddle socket, copied and scaled per creature and tuned live with the rider mounted — [UE forums](https://forums.unrealengine.com/t/please-help-cant-make-dodo-rideable/39735)
- [fan wiki, excerpt] Pokémon Sun/Moon puts the player in special Riding Wear while riding, with a separate look on water Pokémon — [Bulbapedia](https://bulbapedia.bulbagarden.net/wiki/Poké_Ride)
- [dev, excerpt] Bannerlord: IK keeps the rider's hand "close to the horse's neck" — [TaleWorlds blog](https://taleworlds.com/en/Games/Bannerlord/Blog/101)
- [docs, middleware] Malbers Animal Controller (a widely used Unity riding asset, not a shipped game):
  - "The Character needs to be rigged as a Humanoid in order to share the riding animations."
  - When mounting, "the rider will be parented to the Mount → MountPoint transform". With Parent to Mount off, it is repositioned to that point every frame.
  - The rider's Rigidbody goes kinematic so its collider doesn't push the horse's colliders.
  - A dedicated animator layer synchronises rider and horse, with a forced re-sync past a threshold, Rein Offsets to place the reins on the hands, and debug spheres on the rider's head to show sync — [Malbers docs](https://malbersanimations.gitbook.io/animal-controller/riding/mrider)
- [dev] Roblox: seat offsets must come from the rig and scale, not be hard-coded (2019); an animation's root translation is not scaled with the avatar (2018); Custom Scale sets one height or range "while maintaining their proportions" (2025) — [DevForum 2019](https://devforum.roblox.com/t/humanoidrootpart-positioning-adjustment-for-automatically-scaled-humanoids/258555); [DevForum 2018](https://devforum.roblox.com/t/custom-seating-animation-issues/106733); [DevForum 2025](https://devforum.roblox.com/t/introducing-avatar-settings-more-control-for-developers-better-expression-for-players/3828640)

### Inferences
- With mounts of many sizes and arbitrary avatars, no single lever is enough. A hybrid suits this case:
  - Pick a rider mode per shark size class: towed or holding the fin for small sharks; astride with knees gripping for medium; kneeling, sitting or standing on the back for very large. This is like WoW's small vs normal mount categories.
  - Within a class, clamp-scale the rider by a modest factor. WoW players accept fitting adjustments but resent "half size".
  - Pin hands to fin or grip attachments with IKControl (R15), and set leg spread from the shark's girth at the seat.
- Hands touching the grip is a frequent and noticed failure (gnomes, Hrothgar). A hand IK target on the dorsal fin or a strap is worth more than perfect legs.
- A fixed outfit (Pokémon) isn't acceptable in a Roblox game, where avatars are personal. The Roblox equivalent is Avatar Settings' clothing and accessory controls, or hiding accessories that clip while mounted. Players would need to accept that trade-off.

### Gaps
- No developer source was found on how Guild Wars 2 fits asura, charr (with tails) and norn on the same mounts, how FFXIV decides per-race scaling, or how WoW authors per-race offsets.

## 5. Rider reactions: what makes a rider feel alive or stiff

### Takeaway
The documented ingredients of a live rider:

- a bob phase-locked to the mount's gait (RDR2's rhythm tags);
- reactions to the environment (wind);
- hands that follow the action (Bannerlord drops the reins to attack);
- separate holds for actions (Wander's bow on horseback);
- looking at things (colossi looking at Wander, The Last Guardian's head-first look-at);
- physics only where control is lost (Euphoria: rolling off, dragged in stirrups, trapped under the horse).

Players call riders stiff when they are frozen on the mount, bob out of phase ("cork bobbing"), sway as if about to fall, or use silly anti-clipping stances.

### Cited Findings
- [press] RDR2: rider animations carry rhythm tags matched to the horse's footfalls and body high and low points, and the rider layer reacts to "turning into the wind" — [Game Developer](https://www.gamedeveloper.com/design/rockstar-s-quest-for-the-ultimate-video-game-horse)
- [dev, via press] RDR2 falls use Euphoria: "rolling off the horse, being dragged in the stirrups, or even being trapped under a dead horse and fighting to get free". Crashes into trees and buildings are made to feel "suitably intense" — [Wccftech](https://wccftech.com/rockstar-euphoria-evolved-rdr2/)
- [dev, excerpt] Bannerlord: the rider drops the reins to attack or defend and picks them up after, and steering still works with the reins down — [TaleWorlds blog](https://taleworlds.com/en/Games/Bannerlord/Blog/101)
- [dev, translated] Shadow of the Colossus: whether Wander fell "depended on the speed and acceleration directly exerted on the player"; separate bow-holding animations on foot, on horseback and on a colossus; the colossi came alive when they "crane[d] their necks to look at Wander" — [GlitterBerri](https://glitterberri.com/?p=3489)
- [dev] genDESIGN, CEDEC 2017 (The Last Guardian):
  - Trico's body "bends to match an AI Bezier [curve]", with the bend angle limited so the body never contorts.
  - Feet are pinned to stop slipping. Foot displacement adjusts posture, and ceiling sensors lower the head and body.
  - The "Lion Dance Method" decides the head's position and rotation first, then derives the neck.
  - Principles: "Processing doesn't break the animations", "a low number of animation assets", results "need to be convincing (look good)", and think "from an animator's perspective" — [slides](https://docs.google.com/presentation/d/1cYDabTQGYe09w3PyUU4XLrDn2fHy9X5eJIFUjVDt89U/htmlpresent)
- [fan] WoW riders: "like a cork bobbing in water" (2022); "swaying back and forth in the saddle like they're about to be thrown off!" (2024); stiffness "whether running or flying" (2023) — [Raptora thread](https://us.forums.blizzard.com/en/wow/t/raptora-mounts-riders-pose/1220538); [Skyriding thread](https://us.forums.blizzard.com/en/wow/t/mount-riding-animation/1951093); [EU thread](https://eu.forums.blizzard.com/en/wow/t/any-chance-for-update-riding-animation-in-the-near-future-or-distant-one/450844)
- [dev] Guild Wars 2: engage skills attack from the mount because manual dismounting "felt clunky and bad". When a mount's health hits zero the rider is forcibly dismounted at full health — [GuildWars2.com](https://www.guildwars2.com/en/news/developer-diary-joy-of-movement-on-mounts/)
- [press/guide, excerpt] Monster Hunter: the mounted monster bucks the rider. Bracing before a big hit saves stamina, and the hunter is thrown at 0 stamina (Wilds) — [PCGamesN](https://www.pcgamesn.com/monster-hunter-wilds/mount-how-to); [GameRevolution](https://www.gamerevolution.com/guides/364109-monster-hunter-world-mount-monsters)
- [fan, expert] Ghost of Tsushima: mounting and dismounting without stopping feels "buttery smooth"; the horse "will leap by itself when necessary" — [The Mane Quest](https://www.themanequest.com/blog/2023/5/1/the-horses-in-ghost-of-tsushima-wonderful-details-and-fundamental-problems)
- [docs, technique tutorial; not a shipped game] Khronos's Vulkan tutorial applies physics-driven lean as a procedural rotation of the spine joints layered on the base animation. A tighter turn at the same speed needs more lean, and so does a faster turn — [Vulkan docs](https://docs.vulkan.org/tutorial/latest/Advanced_glTF/Procedural_Animation_IK/06_physics_driven_lean.html)
- [fan, excerpt] Unreal community practice for lean is a 1D blendspace with a null additive pose in the middle and lean-left and lean-right additive poses at the ends, scaled by speed and turn and clamped (one poster used 15°). A naive additive lean can look "very jittery" or exaggerate the animation instead of leaning — [UE forums](https://forums.unrealengine.com/t/how-to-add-lean-to-character-movement/773529)

### Inferences
These are proposals for a shark rider, built from the cited patterns. Every input is already known on each client.

- **Swim stroke bob and sway:** phase-locked to the tail-beat (RDR2), with amplitude by speed and shark size: big sharks give slow, deep motion, small ones quick and shallow.
- **Turns:** lean into the turn by turn rate × speed, clamped (Vulkan, UE), through a damped spring to avoid jitter. The head leads into the turn, as in the head-first Lion Dance look-at.
- **Speed and boost:** crouch forward and flatten, grip tighter; a short lag on boost start and an overshoot on release.
- **Sudden stops, hits and bites:** pitch forward by deceleration, then spring back. Past a grip threshold, throw the rider (SotC's acceleration rule; MH's stamina and brace), as a tumble or Euphoria-style flail before re-seating or respawning.
- **The shark biting:** release a hand or brace (Bannerlord dropping the reins), with a short "whoa" recoil.
- **Rolls, flips and dives:** switch to a hug or clamp pose with both hands on the fin and legs locked, then return. A breach gives a lift and float.
- **Idle:** breathing, and glances at nearby targets (fish, hunters, other players), chosen the way Trico and the colossi choose what to look at.
- **Rule from the WoW complaints:** never let the rider bob out of phase with the mount, and keep corrective sway small. Big sway reads as about to fall off.

### Gaps
- No shipped game's rider-specific lean, crouch or stop-recoil implementation was found documented in public, beyond RDR2's rhythm syncing. Celebrations and idle "life" on mounts in particular are undocumented.

## 6. Multiplayer: driving rider animation from mount state at no extra network cost

### Takeaway
Engines generally don't stream per-frame animation. Each machine evaluates animation locally from state it already receives. On Roblox, AnimationTracks started by a player's client on their own character replicate automatically, but only their playback (start, stop, weight). Procedural joint edits (a Root joint's Transform, IK targets computed locally) must be computed on every client.

Roblox also throttles animation for remote characters (PreferLodEnabled), and the docs say to skip procedural offsets on a throttled frame. So a rider whose pose is a deterministic function of the shark's replicated state, plus the avatar's own dimensions, costs no extra bandwidth.

### Cited Findings
- [docs] The Roblox Animator:
  - It is "the main class responsible for the playback and replication of Animations".
  - For an Animator under a player's Character, "animations started on that player's client will be replicated to the server and other clients."
  - For other Animators, "its animations must be loaded and started on the server to replicate."
  - "If an Animator is created locally, then AnimationTracks loaded with that Animator will not replicate."
  - `PreferLodEnabled` (default true): "the engine may reduce animation evaluation frequency for remotely-simulated characters" by distance, screen coverage and frame budget.
  - `EvaluationThrottled`: the Animator "reused the pose from the previous frame", and then "applying procedural offsets would fight the stale pose and should be skipped" — [Roblox creator-docs, Animator](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Animator.yaml)
- [dev] TheGamer101 (staff, 2018): setting the Root joint's Transform in code to fix scaled riders "must run on all clients" — [DevForum](https://devforum.roblox.com/t/custom-seating-animation-issues/106733)
- [docs] `Seat.Occupant` is not replicated — [Roblox creator-docs, Seat](https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Seat.yaml)
- [press] In RDR2 the rider is one layer of the horse's locomotion system, kept in sync by rhythm tags on the horse's animations. The rider's motion is derived from the horse's state — [Game Developer](https://www.gamedeveloper.com/design/rockstar-s-quest-for-the-ultimate-video-game-horse)
- [fan, excerpt] Unreal community answers: animations "aren't really replicated over the network" and are played locally. Replicated position, rotation and velocity, with interpolation, keep them in step. For custom data, replicate the few driving values and rebuild the pose on each client. Montages arriving mid-transition are a known trouble spot — [UE forums](https://forums.unrealengine.com/t/why-are-my-animations-not-syncing-on-the-client-server/283221); [Unreal issue UE-199251](https://issues.unrealengine.com/issue/UE-199251)

### Inferences
- The rider's pose each frame can be a pure function of things every client already has:
  - the shark's interpolated CFrame, velocity and angular velocity;
  - the swim phase the client computes to draw the shark;
  - its size tier;
  - typed events already sent (bite, hit, boost, death);
  - the rider avatar's measured hip height and limb sizes.

  This needs no new network data, and the server never needs rider poses: bites are judged from the shark.
- A per-class looping "ride" AnimationTrack can be started on the player's own client and left to replicate, which costs little and rarely. Lean, bob, recoil and IK should run locally on every client for every visible rider.
- For 10–20 riders on phones, use the Animator's own LOD. When a remote rider's `EvaluationThrottled` is true, skip the procedural layer, as the docs advise. Distant riders can fall back to the base pose.
- A remote player's character arrives through Roblox's own replication, which may disagree with where the local client draws that player's shark. Re-seating the remote rider's root locally, relative to the locally drawn shark, every frame avoids visible slip. This is an untested design inference.

### Gaps
- No primary source was found on how WoW, Red Dead Online, Guild Wars 2 or Fortnite network riders, beyond the general rule that animation is derived locally. Whether IKControl's results replicate is not documented. The design implies they don't, because IKControl evaluates in each client's animation step.
