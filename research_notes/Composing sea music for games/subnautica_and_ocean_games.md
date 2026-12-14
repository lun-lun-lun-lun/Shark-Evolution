# Subnautica and other sea games: how their music was made and how it plays

Researched 2026-11-07 for Shark Evolution (an original Roblox shark game: open bay, biomes, day and night, AI hunters; six songs with three intensity layers each, plus stings). No audio or MIDI was downloaded and no melody is transcribed. Every fact below carries its source; anything I could not source is under Gaps. Confidence notes: fan wikis and fan-style "guide" pages are marked as secondary. The Subnautica fan wiki (Fandom, wiki.gg and two proxies) refused every fetch (HTTP 401/402 or a bot check), so its track-to-biome table is known only from search-result snippets.

## Subnautica (2018): Simon Chylinski's tools, sounds and zone moods

### Takeaway
Simon Chylinski was both composer and sound designer on Subnautica, and the developers credited him with blending music and ambience into one bed; his palette, as his successor describes it, was electronic percussion, a prominent kalimba and strong synths, with bass weight added for fear of the deep. No first-person interview with Chylinski about his tools or methods could be found, so his exact synths, DAW and process remain undocumented.

### Cited Findings
- **Role.** Chylinski is credited as composer and sound designer of the original Subnautica; the original soundtrack has 56 pieces. — [Chung 2024, Northeastern University paper](https://tychunedu.github.io/Game%20Audio%20Design,%20Composition,%20and%20Integration%20for%20Marine%20Environments.pdf); [The Ongaku](https://www.theongaku.com/posts/subnautica-digital-soundtrack) (56-track digital soundtrack)
- **Who he is.** His Bandcamp (as "simmix") describes him as a sound designer and composer based in NSW, Australia, with other credits including Vorax and EM8ER. — [simmix Bandcamp](https://simmix.bandcamp.com/community)
- **Developer's view of his method.** An Unknown Worlds forum account badged "Subnautica Developer" (user "Insane", January 2016) wrote that "Simon is a great sound designer, particularly when it comes to blending music and ambient sound", and that players "should already be hearing unique music for quite a few of those zones" (Blood Kelp was linked as an example). — [Unknown Worlds forum, "Music" thread](https://forums.unknownworlds.com/discussion/140363/music)
- **Palette, as inherited by the next composer.** Ben Prunty said that on Below Zero he deliberately carried over the original's electronic percussion, a prominent kalimba and a strong synth presence. This is the most reliable description of Chylinski's palette found, though it is second-hand. — [SPIN, 2021](https://www.spinmagazine.com/2021/05/ben-prunty-subnautica-below-zero/)
- **Wonder vs fear in the scoring.** A student analysis says the soundtrack blends synthetic instruments to evoke the wonder of the underwater world and adds more bass to evoke fear of the deep and the unknown. — [Towson University student page "Art of Sound"](https://wpstudents.towson.edu/rfland2/?p=105) (student work, no interview cited)
- **"Wet" soundscape (secondary).** A fan-style creative-team guide says his vision was a "wet" soundscape of bubbling textures and echoing synths, and credits him with the predators' vocalisations, including the Reaper Leviathan's roar. — [shapes.inc Subnautica creative-team guide](https://shapes.inc/fandom/subnautica/author) (unsourced, treat as secondary)
- **Genre description (secondary).** One profile describes his work as blending ambient synth-wave with high-energy techno. — [RAWG creator page](https://rawg.io/creators/simon-chylinski) (aggregator)
- **Form and length.** Subnautica's pieces run from about 50 seconds to 3 minutes, are mostly electronic, and feel "mysterious, adventurous, and eerie"; both Subnautica and Abzû use heavy reverberation and an occasional choir, which gives "a sense of ancient origins and exploration." — [Chung 2024](https://tychunedu.github.io/Game%20Audio%20Design,%20Composition,%20and%20Integration%20for%20Marine%20Environments.pdf)
- **Zone music (fan wiki, via search snippets only).** The fan wiki lists "Fear the Reapers" as playing in the Mountains, Inactive Lava Zone, Lost River and Blood Kelp Zone; "Dark Matter Reactor" plays inside the Aurora; "Under the Ice" and "Into the Unknown" are among the few tracks that play if the cut Arctic biome is re-enabled in the game files. — [Subnautica OST, Fandom wiki](https://subnautica.fandom.com/wiki/Subnautica_OST) (page blocked to fetching; snippet only). A user quiz instead ties a track named "Lost River" to the Lost River, Grand Reef, Deep Grand Reef and Bulb Zone. — [JetPunk quiz](https://www.jetpunk.com/user-quizzes/1849849/subnautica-soundtrack) (unreliable; conflicts with the wiki)
- **"Abandon Ship".** It is an official soundtrack track of 1:43. — [SteamDB, Subnautica Original Soundtrack](https://steamdb.info/app/1619300). The JetPunk quiz ties it to the end credits or the Cyclops being destroyed. — [JetPunk quiz](https://www.jetpunk.com/user-quizzes/1849849/subnautica-soundtrack) (unverified)
- **Departure.** Chylinski was fired by Unknown Worlds in February 2018 over social media posts. — [Shacknews](https://shacknews.com/article/103240/subnautica-sound-designer-fired-for-making-hateful-statements); [CGMagazine](https://www.cgmagonline.com/news/subnauticas-sound-designer-exhibits-transophobic-behaviour-online)

### Inferences
- Chylinski's defining move was treating music and ambience as one design job (the same person did both, and the developers praised the blend). For Shark Evolution, the calm layer of each song should be written to sit on top of, and partly be, the biome's ambience bed: sustained pads and slow textures that a listener cannot clearly separate from water sound.
- A usable translation of "wonder vs fear" from the Subnautica sources: wonder = bright plucked or mallet-like timbres (kalimba, bell-like synth plucks) with reverb, little low end; fear = the same harmonic world with added sub-bass, darker filtering and fewer high plucks.
- Short pieces (50 s to 3 min) fit a game where tracks fire on entering places and then give way to ambience; that shape also suits a Roblox client, where each loop is one uploaded asset.

### Gaps
- No interview in which Chylinski names his synths, plugins, DAW or recording methods was found; searches for interviews (Soundlister, A Sound Effect, podcasts) returned nothing with his own words.
- How "Into the Unknown" and "Abandon Ship" are triggered in the shipped game could not be confirmed from a primary source.
- The full track-to-biome table (Safe Shallows, Kelp Forest, Jellyshroom Caves, Lost River, Lava Zone and so on) could not be read: every copy of the wiki page blocked fetching.
- No source documents how the Reaper Leviathan's roar was produced.

## How Subnautica plays its music: biomes, discovery, leviathans and silence

### Takeaway
Subnautica uses FMOD (FMOD for Unity) and plays short pieces tied to biomes, rooms and places, with priority rules that let location tracks (Aurora, vehicles, bases) interrupt biome music; between pieces there is ambience and silence, and danger is carried mostly by creature sound rather than by a dedicated danger score. The exact trigger logic (chance, cooldowns) is not documented in any source found.

### Cited Findings
- **Engine.** Subnautica's sound engine is FMOD, used through FMOD for Unity; FMOD events can hold one sound or several random ones, are routed to buses and can carry effects. — [Nautilus modding docs, "FMOD and Custom Audio"](https://subnauticamodding.github.io/Nautilus/tutorials/audio.html). A developer called FMOD "pretty complex" and "quite sensitive to changes made to other parts in the game". — [Unknown Worlds forum](https://forums.unknownworlds.com/discussion/140363/music)
- **Per-zone music existed by early access.** "Unique music for quite a few of those zones", and a zone with none heard "could have been a bug". — [Unknown Worlds forum, Jan 2016](https://forums.unknownworlds.com/discussion/140363/music)
- **No mood-driven music (player view, 2016).** A player in the same thread said "the music stays the same" whatever the player is doing, and asked whether FMOD did interactive arrangement or only crossfaded finished tracks; the developer did not answer. — [Unknown Worlds forum](https://forums.unknownworlds.com/discussion/140363/music)
- **Entry triggers and priority (player reports).** Players describe entering a biome or a room (observatories, Precursor bases) triggering music; a vehicle track replacing the Crash Site track inside the Seamoth or Cyclops; a base track that lasts about 30 seconds and then gives way to silence; and Aurora repair and Prawn bay music interrupting biome music. — [Unknown Worlds forum, "Subnautica Music Track Bug"](https://forums.unknownworlds.com/discussion/comment/2397436); [Steam community discussion](https://steamcommunity.com/app/264710/discussions/0/1700541698688957573) (player reports gathered through search; which thread holds which report is not certain)
- **Overlap problems.** A Nexus mod listing describes fixing biome ambience music "overlapping" between biomes, which suggests biome beds can stack when the player crosses boundaries. — [Nexus Mods, Subnautica audio category](https://www.nexusmods.com/subnautica/mods/categories/18/) (via search summary)
- **Creature sound does the danger job.** The Reaper Leviathan's roar can be heard up to about five kilometres away, about a quarter of the map; it roars only when it can see the player; the roar does not tell the player its distance; and long quiet stretches make the game feel "awfully quiet", relying on the absence of noise as much as on sound. — [The Geekwave, "Subnautica and Sound", 2020](https://thegeekwave.com/2020/06/subnautica-and-sound) (opinion piece; the five-kilometre and line-of-sight claims are the author's research, not an official statement)
- **Spatial threat.** Creature sounds are unique to each creature type and spatialised, so a Reaper behind the player sounds behind them. — [Towson student page](https://wpstudents.towson.edu/rfland2/?p=105)
- **Terror, not horror.** The Geekwave author frames Subnautica's fear as Radcliffe's "terror": suspense from a threat that is heard but not seen, rather than jump scares. — [The Geekwave](https://thegeekwave.com/2020/06/subnautica-and-sound)

### Inferences
- Subnautica's lesson for an AI-hunter game: the most frightening cue is often a diegetic one (a roar, an engine, a sonar ping) with the score held back. Shark Evolution's "hunter close" layer could thin the music rather than thicken it (drop the melody, keep a low pulse) and let the hunter's own sound carry the threat; the "hunter charging" layer is where the music finally commits.
- Priority rules matter as much as the music: Subnautica's player complaints are mostly about tracks cutting off, overlapping or repeating. A small, explicit priority order (sting > charge layer > close layer > biome song > silence) with crossfades on biome boundaries would avoid that.
- Silence between tracks is part of Subnautica's design rather than a gap in it; long ambience-only stretches make the next cue land.

### Gaps
- No primary source gives Subnautica's music trigger rules (chance per biome entry, cooldowns, how long silence lasts between pieces).
- No source confirms whether any leviathan has a proximity music cue; the evidence found points to roars only.
- No developer talk (GDC or otherwise) on Subnautica's audio implementation was found.

## Subnautica: Below Zero (2021) and Subnautica 2 (early access, 2026)

### Takeaway
Ben Prunty scored both sequels. On Below Zero he chose a large library of fixed tracks over a dynamic system and left long stretches of silence on purpose, built around three feelings (loneliness, awe, fear of the unknown); Subnautica 2's soundtrack, released on Steam in May 2026 as a growing early-access album, keeps synths, electronics and vocals and adds a recurring six-note main theme.

### Cited Findings
- **Composer.** Ben Prunty (FTL) scored Subnautica: Below Zero. — [SPIN, 2021](https://www.spinmagazine.com/2021/05/ben-prunty-subnautica-below-zero/). Conflict: [RAWG](https://rawg.io/creators/simon-chylinski) and [shapes.inc](https://shapes.inc/fandom/subnautica/author) say Chylinski worked on Below Zero; this conflicts with SPIN and with his 2018 firing ([Shacknews](https://shacknews.com/article/103240/subnautica-sound-designer-fired-for-making-hateful-statements)). Prunty's credit is the reliable one.
- **Three focal points.** Below Zero's roughly 50 tracks each serve at least one of loneliness and isolation, the awe of an alien world, and fear of the unknown; safe areas lean to wonder and loneliness, dangerous areas to fear. — [SPIN](https://www.spinmagazine.com/2021/05/ben-prunty-subnautica-below-zero/)
- **No dynamic system, on purpose.** Prunty wrote a large volume of music instead of a dynamic or procedural system, and said "A game that emphasizes exploration and atmosphere actually benefits from long stretches with no music playing"; without a dynamic system, the craft was deciding how often tracks play versus how much silence to leave. — [SPIN](https://www.spinmagazine.com/2021/05/ben-prunty-subnautica-below-zero/)
- **Continuity.** He kept the original's electronic percussion, prominent kalimba and strong synth presence and blended them with his own style. — [SPIN](https://www.spinmagazine.com/2021/05/ben-prunty-subnautica-below-zero/)
- **Surface vs underwater.** He first planned no music above water, so harsh ambience would make returning underwater feel reassuring; the surface then felt lifeless, so he wrote surface pieces late, with less reverb and "colder" sounds: harsher synths, higher pitches, less bass. — [SPIN](https://www.spinmagazine.com/2021/05/ben-prunty-subnautica-below-zero/)
- **Below Zero playback complaints.** Players report music cutting out, repeating sections or stopping on the in-game jukebox. — [Steam community, Below Zero](https://steamcommunity.com/app/848450/discussions/0/3114781060440507254) (player reports)
- **Subnautica 2 soundtrack release.** "Subnautica 2 Original Soundtrack" released on Steam on 14 May 2026 at $4.99, described as a work in progress that grows during early access. — [Steam store, Subnautica 2 OST](https://store.steampowered.com/app/3803320) (via search summary)
- **Subnautica 2 sound.** Composer Ben Prunty; atmospheric synths, electronics and vocals, leaning more on electronics than the earlier scores; ethereal pads, "fluttering" textures, distorted electronics in action cues; vocals floating, gentle, shrill or high; percussion from upbeat beats to low hits; woodwinds, piano, and a choir burst in one cue; a six-note main motif introduced in the opening track and reprised across many cues; about 22 tracks and 67 minutes at review time. — [Zanobard Reviews, 22 May 2026](https://zanobardreviews.com/2026/05/22/subnautica-2-soundtrack-review/)
- **Subnautica 2 track moods (selected, as described by the reviewer).** "Mind Your Breath": tense, anxious beat with shrill vocals (about a minute). "A Beautiful Place To Die": gentle, classic Subnautica ambience. "I Can Hear The Tree": wonder with simmering wariness. "It Is Silent": colder, woodwinds and fluttering electronics. "Respect The Crush Depth": faster, tense action cue. "Heat Shock": darker, anxious version of the main theme. "It Likes How I Scream": low, fear-driven. "Titan Class Biosignatures": eerie percussion building into aggressive, distorted action. "Karakorum": gentle vocals and serene piano with the theme. "When The Daughter Fell From Space": soaring choir. — [Zanobard Reviews](https://zanobardreviews.com/2026/05/22/subnautica-2-soundtrack-review/)

### Inferences
- Subnautica 2 suggests one series-wide motif carried through calm, tense and action versions ("Heat Shock" is a darker take on the main theme). For Shark Evolution, a single short original motif shared across the six songs, re-voiced per biome and per intensity, would tie them together while keeping each different; the stings (growing, dying, leaving the sea) could quote it.
- Prunty's surface rule maps directly onto "leaving the sea": less reverb, harsher and higher, less bass reads as "out of the water". The leaving-the-sea sting could switch from wet to dry.
- Prunty's three feelings are a ready brief for six songs: wonder (shallows, reef), loneliness (deep water, night), fear (deep water near hunters, harbour at night).

### Gaps
- No interview with Prunty about Subnautica 2 (tools, playback system, whether early access adds dynamic music) was found.
- No source says whether Subnautica 2 plays music differently in game from Below Zero.
- No source names Prunty's synths or software for either sequel.

## Other sea games: composers, instruments, traits and music systems

### Takeaway
The sea games split into two schools: acoustic and mythic (Abzû's harp ensemble, high choir and oboe; Endless Ocean's licensed vocal songs) and synthetic and ambient (Ecco, Donkey Kong Country's "Aquatic Ambience", Subnautica, Dave the Diver's diving music). The adaptive ones mostly avoid heavy combat music: Sea of Thieves cut its proximity combat music back to stings, and Abzû was written to be remixed by the game rather than as fixed cues.

### Cited Findings

**Abzû (2016), Austin Wintory**
- The harp is "the backbone of this project"; Wintory first wanted no orchestra, used a choir in place of one, added orchestra when harp and choir were not enough (prominent early, then it "gradually taper[s] off"), and added solo oboe last. — [Player.One interview](https://www.player.one/abzu-soundtrack-composor-austin-wintory-how-music-and-gameplay-can-go-hand-hand-547959)
- Seven harps were used ("a big cluster of harps"); the choir was high only, soprano, alto and upper tenor, with "no 'bassy-ness'"; oboe soloist Kristin Naigus stood for the player ("a colour representative of the player"); he meant the score to be sparse and says "plenty of moments" still are, though he "finally caved" and added lush strings and winds in places. — [Laced Records blog, Wintory on Sword of the Sea's precursors](https://www.lacedrecords.com/blogs/blog/austin-wintory-on-precursors-to-sword-of-the-sea-part-1)
- Credits: Nashville Scoring Orchestra, London Voices, and the Abzû Harp Ensemble; recorded in the US and UK. — [American Composers Forum](https://www.americancomposers.org/composers/austin-wintory); [filmmusic.pl forum](https://forum.filmmusic.pl/viewtopic.php?f=4&t=3951)
- Adaptive: "The music is actually written from the ground up to be dynamic and interactive"; he wrote one piece the game could remix several ways, and designer Matt Nava lengthened that section so players would hear every variation; he avoids telling players how to feel ("I don't want to dictate to the player what they should be doing or thinking"); his image for the score is a beehive, a "rolling cloud of activity" that reads as one blurry object from afar. — [Player.One](https://www.player.one/abzu-soundtrack-composor-austin-wintory-how-music-and-gameplay-can-go-hand-hand-547959)
- Abzû integrated its audio with Wwise; its 18 pieces run from 1 to 10 minutes, it is described as entirely orchestral and "steady, mythological, and content". — [Chung 2024](https://tychunedu.github.io/Game%20Audio%20Design,%20Composition,%20and%20Integration%20for%20Marine%20Environments.pdf), citing the video [Bradley and Wintory, "Crafting the ocean in the music of ABZÛ"](https://youtu.be/0S8WGtbYvSg) (not watched)
- Related Wintory precedent (The Pathless, a land game): a percussion layer switches on when the player character speeds up. Sword of the Sea (Giant Squid's later game) uses a custom multi-chamber drone flute that is "essentially omnipresent" when riding sea creatures. — [Laced Records blog](https://www.lacedrecords.com/blogs/blog/austin-wintory-on-precursors-to-sword-of-the-sea-part-1)

**Sea of Thieves (2018 onward), Robin Beanland (Rare)**
- Beanland is Rare's Music Director; Sea of Thieves won the 2019 Ivor Novello Award for Best Original Video Game Score. — [Wikipedia, Robin Beanland](https://en.wikipedia.org/wiki/Robin_Beanland); [Windows Central](https://www.windowscentral.com/sea-thieves-wins-prestigious-ivor-novello-award-best-original-video-game-score)
- Instruments: hurdy-gurdy; a battered, creaky concertina chosen so the score would not sound "too polished or perfect"; a waterphone, which he recorded at length because "you'll never get the same performance out of it twice"; nyckelharpa, improvised on in the DAW. — [gamemusic.net interview](https://gamemusic.net/?p=11690)
- Combat music: an early plan triggered ship-combat music when ships came within a set distance; Gregg Mayles pointed out that players might just want to sail together and play shanties, and that combat music would push them to fire, so the team "scaled that music right back to simple combat stings", which play only for the player whose cannonball hits another ship; the aim was music that "felt tonally correct" without implying feelings the player did not have. — [gamemusic.net](https://gamemusic.net/?p=11690)
- Shanties are played by players on equipped instruments; game state changes them, for example grog makes them play out of tune and being underwater alters them; some, such as "Becalmed", were composed by Beanland for the game. — [Sea of Thieves wiki](https://seaofthieves.wiki.gg/wiki/Shanty_of_Legends) (via search summary)
- A secondary feature says ominous, swelling orchestration signals an approaching Kraken. — [mirror of a Sea of Thieves / Pirates of the Caribbean feature](https://node2.medicloud.intersales.de/news/sea-of-thieves-and-pirates) (original not confirmed; low confidence)

**Donkey Kong Country (1994), "Aquatic Ambience", David Wise**
- Plays in the underwater levels; took five weeks; composed on a Korg Wavestation; Wise said he "just [took] eight waveforms and played them in sequence" as the first experiment that became the track's base; he called it his favourite track and the game's biggest audio achievement. — [Wikipedia, Aquatic Ambience](https://en.wikipedia.org/wiki/Aquatic_Ambience)
- A 2016 review called it calm with "a sophisticated palette of synthesized instruments", more nocturnal and urban than submarine, and praised how much texture and ambience Wise drew from the SNES sound chip. — [A.V. Club, via Wikipedia](https://avclub.com/chill-out-with-donkey-kong-country-1798242884)

**Super Mario Bros. (1985), underwater theme, Koji Kondo**
- Written in C major in 3/4, like a waltz; plays in the underwater levels 2-2, 7-2 and 8-4; Kondo finished it first of the game's pieces because it was "easy to imagine what it should be like"; later arrangements often serve as title themes. — [Super Mario Wiki, Underwater BGM](https://mariowiki.com/Underwater_Theme)

**Ecco the Dolphin (Sega CD, 1993), Spencer Nilsen**
- Series creator Ed Annunziata asked for a score that did not sound human: "There is nothing human in this game – no people, weapons, cars, buildings… NOTHING!"; Nilsen hired two synthesists and sound designers to build a large set of original ocean-inspired "instruments"; the rig was about thirty synthesisers and keyboards, with David Young helping, plus a live guitarist, percussionist and wind player. — [Sega-16 interview](https://www.sega-16.com/?p=11332)
- Nilsen scored the Sega CD version only; the Genesis music was by other composers (Vice cites Brian Coburn and András Magyari from the Wikipedia infobox), and fans describe the Genesis score as "ethereal, alien and warbly" synths. — [Vice](https://vice.com/en/article/the-ecco-the-dolphin-soundtrack-is-a-goddamned-masterpiece) (Genesis credits not checked against a primary source)
- The album "Songs of Time" (1996) collects the Sega CD music for Ecco and Ecco: The Tides of Time. — [Songs of Time, Wikipedia mirror](https://ipfs.aleph.im/ipfs/QmXoypizjW3WknFiJnKLwHCnL72vedxjQkDDP1mXWo6uco/wiki/Songs_of_Time.html)

**Endless Ocean (Wii, 2007/2008), Arika**
- Mostly licensed vocal songs by Hayley Westenra (with Secret Garden and others), including "Prayer", "Pokarekare Ana", "Oh Shenandoah" and "Amazing Grace"; players could load their own MP3s from an SD card as a custom soundtrack. — [Nintendo World Report review](https://www.nintendoworldreport.com/review/15194); [Wikiwand, Endless Ocean](https://www.wikiwand.com/en/articles/Endless_Ocean)
- The sequel, Endless Ocean 2, credits Ayako Saso and Taihei Sato as composers. — [Wikipedia mirror, Endless Ocean 2](https://ipfs.ssi.eecc.de/ipns/en.wikipedia-on-ipfs.org/wiki/Endless_Ocean_2%3A_Adventures_of_the_Deep)

**Dave the Diver (2023), several composers**
- Credits: D'Anthoni Wooten, Jukio Kallio, Neo Sound, Jongho Yoo, Stephen Mo, Hansol Kim, Asteria and gogh.K. — [Norman Records](https://www.normanrecords.com/records/215399-d-anthoni-wooten-jukio-kallio-dave-the-driver-original-soundtrack)
- Kallio said he built synth sounds and interlaced rhythms to evoke underwater currents for the diving music; a 40-track 2LP was due October 2026. — [Bleeding Cool](https://bleedingcool.com/pop-culture/dave-the-diver-soundtrack-arrives-on-2xlp-vinyl-in-october-2026/); [NME](https://www.nme.com/news/gaming-news/dave-the-diver-soundtrack-vinyl-pre-order-tracklist-3941566)

**Dredge (2023), Black Salt Games**
- The soundtrack is described as atmospheric and relaxing; summaries credit it to "David Mason". — [SimpleGamer](https://www.simplegamer.co.uk/?p=18581) (credit not verified against Steam or the game's credits); released 30 March 2023 by Team17. — [SteamDB](https://steamdb.info/app/2198580/history)
- The developers discussed building Dredge's "aura of spookiness" on the AIAS Game Maker's Notebook podcast (January 2024). — [AIAS podcast listing](https://chartable.com/podcasts/the-aias-game-makers-notebook/episodes/160508490-creating-an-aura-of-spookiness-in-dredge) (not listened to)

**Under the Waves (2023), Beyond Blue (2020)**
- Under the Waves (Parallel Studio, published by Quantic Dream's Spotlight label): composer Nicolas Bredin; 2LP vinyl December 2023. — [VGC, Nicolas Bredin](https://www.videogameschronicle.com/people/nicolas-bredin); [The Ongaku](https://www.theongaku.com/posts/under-the-waves-original-game-soundtrack)
- Beyond Blue: score and main theme by Mahuia Bridgman-Cooper (who worked with The Rachtmans on Netflix's Moving Art), mixed with licensed songs by artists such as The Marías. — [Game Chronicles](https://gamechronicles.com/beyond-blue-game-soundtrack-release-announced); [Gaming Audio News](https://gamingaudionews.com/2020/07/07/beyond-blue-soundtrack-out-12-vinyl-pre-orders/)

**The Legend of Zelda: Ocarina of Time (1998), Koji Kondo**
- The Water Temple theme plays inside that dungeon (soundtrack track 64, 1:44). — [Zelda Dungeon wiki](https://zeldadungeon.net/wiki/Water_Temple_(Theme)). Commentary describes it as simple ambient chord progressions with sound design and unusual melody lines (fan commentary, via search summary). An academic article on Kondo's harmony in Ocarina of Time exists. — [Nota Bene, Western University](https://ir.lib.uwo.ca/notabene/vol8/iss1/4) (abstract only)

**Hungry Shark series (Future Games of London / Ubisoft): described only, not to be copied**
- The only page found that describes the music calls it a blend of electronic music styles. — [blog post](https://zerowastesonoma.org/blog/hungry-shark-evolution-dive-into) (low quality, unsourced). No composer credit was found; the credits are at [MobyGames](https://www.mobygames.com/game/61168/hungry-shark-evolution/credits/) (not read in full).

### Inferences
- Two proven palettes, and Shark Evolution can use both across its six songs: an acoustic one (harp or harp-like plucks, high wordless choir with no bass voices, one solo wind as "the player's voice") and a synthetic one (wavetable pads like the Wavestation's evolving timbres, kalimba and mallet plucks, sub-bass). Each source game committed to one, which keeps it recognisable; mixing both within one song risks blurring.
- Abzû's high-only choir is a cheap, effective "open water, daylight" colour; Subnautica's added bass is the "deep and dangerous" colour. The depth axis can be scored largely by register: high and airy in the shallows, low and sub-heavy in deep water.
- Sea of Thieves' lesson fits a mostly PvE game with some PvP biting: avoid long proximity-triggered combat music that tells players a fight is happening when it is not. Short stings on real events (a bite that lands, a hunter's charge starting) are more honest than a loop that starts on distance alone.
- Ecco's brief ("nothing human") is a good originality test for this game's sea songs, while the harbour biome (boats, people) is the one place a human-made instrument (accordion- or concertina-like reeds, Sea of Thieves' battered tone) could fit without clashing.
- The Mario waltz shows a swaying 3/4 reads as "swimming" with almost no other cue; a reef or shallows song in 3/4 or 6/8 would be the most direct original way to get that feel.

### Gaps
- Raft's composer and music approach: no information was found.
- Abzû's choir texts and language: not found in the sources read (the game's setting draws on Babylonian and Sumerian civilisations per [Chung 2024](https://tychunedu.github.io/Game%20Audio%20Design,%20Composition,%20and%20Integration%20for%20Marine%20Environments.pdf), but no source tied that to the lyrics).
- Abzû's in-game music logic (what triggers changes, how the shark sections are scored, how transitions work): the academic paper on it ([Freitas 2018, core.ac.uk](https://core.ac.uk/reader/288869465)) refused fetching (HTTP 403).
- Sea of Thieves' adaptive music beyond the combat stings (Kraken, Megalodon, skeleton forts) has no primary source here; no GDC talk by Beanland was found.
- Aquatic Ambience's tempo, harmony and reverb settings: not documented in the sources read (the Square Enix Music Online interview of 2010 cited by Wikipedia was not retrieved).
- Zelda's Zora's Domain theme: no analysis found.
- Hungry Shark's composer and in-game music behaviour: not found.
- Dredge's composer credit is unverified.

## Recurring techniques in underwater game music

### Takeaway
The techniques with sourced support are: swaying triple meter (Mario's 3/4 waltz), harp and plucked figures (Abzû's seven harps, Subnautica's kalimba), heavy reverb and wet, filtered textures (Subnautica, Abzû, Prunty's "less reverb" for the surface), high choir and vocal pads (Abzû, Subnautica 2), synthetic non-human timbres (Ecco, DKC, Subnautica) and added low end for fear of depth. Whole-tone and Lydian colour are common claims about the genre but no source found documents them for these games.

### Cited Findings
- **Triple meter.** Super Mario Bros.' underwater theme is in 3/4 like a waltz. — [Super Mario Wiki](https://mariowiki.com/Underwater_Theme)
- **Plucked and harp figures.** Abzû's harp is its backbone, seven harps in all. — [Player.One](https://www.player.one/abzu-soundtrack-composor-austin-wintory-how-music-and-gameplay-can-go-hand-hand-547959); [Laced Records](https://www.lacedrecords.com/blogs/blog/austin-wintory-on-precursors-to-sword-of-the-sea-part-1). Subnautica's series sound includes a prominent kalimba. — [SPIN](https://www.spinmagazine.com/2021/05/ben-prunty-subnautica-below-zero/)
- **Reverb as the underwater cue, dryness as the surface cue.** Both Subnautica and Abzû are marked by reverberation. — [Chung 2024](https://tychunedu.github.io/Game%20Audio%20Design,%20Composition,%20and%20Integration%20for%20Marine%20Environments.pdf). Prunty used less reverb, harsher and higher sounds and less bass to make the surface feel colder. — [SPIN](https://www.spinmagazine.com/2021/05/ben-prunty-subnautica-below-zero/)
- **Distance filtering.** A student underwater game modelled marine attenuation by lowering volume and closing a low-pass filter with distance from each source, and crossfaded reverb sends between zones (cave to shallows) through portals. — [Chung 2024](https://tychunedu.github.io/Game%20Audio%20Design,%20Composition,%20and%20Integration%20for%20Marine%20Environments.pdf) (student project, a technique example rather than a shipped game)
- **Choir.** Abzû's choir is high only (soprano, alto, upper tenor). — [Laced Records](https://www.lacedrecords.com/blogs/blog/austin-wintory-on-precursors-to-sword-of-the-sea-part-1). Both Subnautica and Abzû use an occasional choir for a sense of ancient origins. — [Chung 2024](https://tychunedu.github.io/Game%20Audio%20Design,%20Composition,%20and%20Integration%20for%20Marine%20Environments.pdf). Subnautica 2 uses floating and high vocals and a soaring choir cue. — [Zanobard Reviews](https://zanobardreviews.com/2026/05/22/subnautica-2-soundtrack-review/)
- **Non-human, synthetic timbres.** Ecco's score was built from custom ocean-inspired synth "instruments" on about thirty synths so that it would not sound human. — [Sega-16](https://www.sega-16.com/?p=11332). Aquatic Ambience came from sequencing eight Wavestation waveforms. — [Wikipedia](https://en.wikipedia.org/wiki/Aquatic_Ambience)
- **Low end for depth and fear.** Subnautica adds bass for fear of the deep. — [Towson student page](https://wpstudents.towson.edu/rfland2/?p=105). Subnautica 2's fear cues ("It Likes How I Scream", "Digital Reincarnation") lean on low pitches and low percussion. — [Zanobard Reviews](https://zanobardreviews.com/2026/05/22/subnautica-2-soundtrack-review/)
- **Rhythm as current.** Dave the Diver's diving music uses interlaced rhythms to suggest currents. — [Bleeding Cool](https://bleedingcool.com/pop-culture/dave-the-diver-soundtrack-arrives-on-2xlp-vinyl-in-october-2026/)
- **A sea-instrument for texture.** Sea of Thieves used a waterphone, recorded at length because no two performances match. — [gamemusic.net](https://gamemusic.net/?p=11690)
- **Mode example (student work).** A Subnautica-inspired cave track was written in E Phrygian, intro at 100 BPM then 120 BPM, synths throughout, everything sent to a reverb bus. — [Chung 2024](https://tychunedu.github.io/Game%20Audio%20Design,%20Composition,%20and%20Integration%20for%20Marine%20Environments.pdf) (one student's choice, not a shipped game)

### Inferences
- A composer's checklist from the sources, per layer: calm = wet pads and plucks (kalimba, harp-like, bell synths) in a swaying meter, reverb-heavy, little low end in shallow biomes; close = remove melody, add a low pulse or sub drone, narrow the filter; charge = add percussion (The Pathless's "percussion on speed-up" idea is a good model) and low brass-like or distorted synth weight, as in Subnautica 2's "Titan Class Biosignatures".
- Prunty's wet-vs-dry rule gives the "leaving the sea" sting a clear sound: cut the reverb tail and lift the register.
- For phones, a large reverb on the music itself is cheaper baked into the audio files than run live; the "wet" sound can be printed into each layer, which also keeps layers consistent when they crossfade.
- Whole-tone and Lydian colour are plausible tools for "floating" harmony, but the sources here do not show that these games use them; a composer should treat them as options, not genre rules.

### Gaps
- No source found documents whole-tone scales or Lydian mode in Subnautica, Abzû, DKC or Mario's water music.
- No source gives tempos (BPM) for any shipped track covered here.
- No source documents 6/8 specifically in a sea game.

## Adaptive music in these games: what changes with danger or depth, transitions and silence

### Takeaway
None of the sea games found uses the full "three looping intensity layers" model the project plans: Subnautica and Below Zero play fixed tracks by place and leave long silences, Sea of Thieves cut combat music down to hit stings, and Abzû remixes music written to be dynamic; the closest documented precedent for speed- or threat-driven layering is Wintory's The Pathless, where a percussion layer joins when the player speeds up.

### Cited Findings
- **Fixed tracks and chosen silence.** Below Zero has no dynamic system; the composer decided how often tracks play against how much silence to leave, and said exploration games benefit from "long stretches with no music playing". — [SPIN](https://www.spinmagazine.com/2021/05/ben-prunty-subnautica-below-zero/)
- **Place-triggered tracks with interruptions.** Subnautica's music starts on entering biomes and rooms; location and vehicle tracks override biome music; short base tracks give way to silence. — [Unknown Worlds forum](https://forums.unknownworlds.com/discussion/comment/2397436); [Unknown Worlds forum, "Music"](https://forums.unknownworlds.com/discussion/140363/music) (developer and player reports)
- **Stings, not loops, for combat.** Sea of Thieves replaced proximity combat music with short combat stings for the player who lands a hit. — [gamemusic.net](https://gamemusic.net/?p=11690)
- **Remixable music.** Abzû's music was "written from the ground up to be dynamic and interactive", and one piece is remixed by the game in several ways. — [Player.One](https://www.player.one/abzu-soundtrack-composor-austin-wintory-how-music-and-gameplay-can-go-hand-hand-547959). Abzû used Wwise. — [Chung 2024](https://tychunedu.github.io/Game%20Audio%20Design,%20Composition,%20and%20Integration%20for%20Marine%20Environments.pdf)
- **Speed-driven layer.** In The Pathless a percussion layer activates when the player speeds up, and the music progresses as each area is purified. — [Laced Records](https://www.lacedrecords.com/blogs/blog/austin-wintory-on-precursors-to-sword-of-the-sea-part-1)
- **Diegetic music changed by state.** Sea of Thieves' player-played shanties change with game state (out of tune under grog, altered underwater). — [Sea of Thieves wiki](https://seaofthieves.wiki.gg/wiki/Shanty_of_Legends) (via search summary)
- **Danger by sound rather than score.** Subnautica's Reaper roar is heard from far away and does not reveal distance. — [The Geekwave](https://thegeekwave.com/2020/06/subnautica-and-sound) (opinion piece)
- **Depth by register and reverb.** Bass is added for depth and fear in Subnautica. — [Towson student page](https://wpstudents.towson.edu/rfland2/?p=105); the surface is drier and higher in Below Zero. — [SPIN](https://www.spinmagazine.com/2021/05/ben-prunty-subnautica-below-zero/)
- **Custom or player music.** Endless Ocean let players replace the soundtrack with their own MP3s. — [Nintendo World Report](https://www.nintendoworldreport.com/review/15194)

### Inferences
- Shark Evolution's planned layers go further than any sea game found, so their rules have to be designed, not borrowed. Rules the sources support: (1) start the calm layer on entering a biome, then let it end and leave silence for a while, as Subnautica and Below Zero do; (2) raise intensity only on real threat (a hunter that has actually locked on), not on distance alone, the lesson of Sea of Thieves' cut proximity music; (3) mark real events with stings (a bite that lands, growing, dying, leaving the sea) rather than with long loops.
- Because all three layers of a song must loop together, they should share one tempo, bar length and key, so the game can crossfade on bar lines; Abzû's "one piece remixed many ways" is the same idea.
- The close layer should be allowed to play even when the calm layer has gone silent (a hunter arrives during a silence), so it needs to stand alone, not only as an add-on.
- Silence is a feature for a bay full of ambience, and it also saves phone memory and bandwidth: fewer and shorter streamed music assets.

### Gaps
- No sea game found documents its crossfade times, bar-synced transitions or cooldowns.
- No sea game found has published how often its music is silent (a percentage or a timer).
- No primary source on Abzû's transition logic or on Sea of Thieves' Kraken or Megalodon music was found.
