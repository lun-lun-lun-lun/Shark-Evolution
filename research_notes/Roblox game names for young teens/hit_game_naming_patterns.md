# Naming patterns of successful Roblox games (2024 to November 2026), overall and in the sea, shark and eat-and-grow genre

Researcher notes, 2026-11-07. Scope: what the names of real, successful Roblox games look like, so the developer can place "Shark Feast" and "Sharks Vs World". Roblox's search rules, what appeals to 10 to 15 year olds, and a full check of the two candidates are covered by other researchers.

**Primary data used throughout.** Three snapshots taken on Saturday 2026-11-07 from Roblox's own public APIs:

- **Chart snapshot (20:52 UTC):** Roblox's explore API ([apis.roblox.com/explore-api/v1/get-sorts](https://apis.roblox.com/explore-api/v1/get-sorts)) returned the "Top Playing Now" (98 games), "Top Trending" (94) and "Up-and-Coming" (96) charts, with names exactly as shown and live player counts.
- **Title search (about 20:30 to 20:50 UTC):** Roblox's omni-search API ([apis.roblox.com/search-api/omni-search](https://apis.roblox.com/search-api/omni-search)), run through the provided `name_check.py`, listed live games whose titles contain each phrase, with player counts and votes. It sees only games that still have players, and only the first 2 to 5 result pages.
- **Game records (about 21:00 UTC):** Roblox's games API ([games.roblox.com/v1/games](https://games.roblox.com/v1/games)) gave total visits, creation date, favourites and creator name for about 60 games.

Player counts move fast. The same game read 372K to 666K within about 30 minutes across endpoints (Steal a Brainrot), so treat every count below as a Saturday-evening (UTC) snapshot.

---

## 1. What kinds of names do the top Roblox games have, and how has that changed?

### Takeaway
On today's chart, the biggest single type is the **verb-phrase instruction** ("Steal An Egg", "Grow a Garden", "Throw Food For Animals"). It covers 13 of the top 50 games and about 40% of their combined players. Coined brand words, genre-suffix names and plain descriptions make up most of the rest. "X vs Y" is rare: one game in the top 98. The verb-phrase share has risen sharply. Of the hits created before 2024 with 5 billion or more visits, about 1 in 5 has a verb-phrase name. Of the 2025 to 2026 hits, about 2 in 3 do.

### Cited Findings

**Top 50 by live players, classified by name type** (chart snapshot, 2026-11-07 20:52 UTC, [Roblox explore API](https://apis.roblox.com/explore-api/v1/get-sorts); the classification is mine):

| Name type | Games in top 50 | Live players | Share of top-50 players | Examples (rank, players) |
|---|---|---|---|---|
| Verb-phrase instruction | 13 | 2,284,814 | 40% | Steal An Egg (#1, 777,775); Steal a Brainrot (#3, 517,409); Adopt Me! (#6, 232,329); Throw Food For Animals (#7, 216,475); DONT SPLASH (#12, 108,306); Dress To Impress (#14); Break and Steal an Egg (#21, 67,244); Fish It! (#22, 66,538); Survive Your Ideas; Sweep The Moon; Grow a Garden (#36, 39,790); Sell Fries!; Fling Things and People |
| Coined or brand word / proper noun | 11 | 1,031,554 | 18% | Blox Fruits (#5); RIVALS (#8, 184,052); Dandy's World (#9); Fisch (#13, 107,705); Forsaken; Evade; DOORS; Huss Valley; Evermore High; Violence District; A Bizarre Run |
| Genre suffix (RP, Simulator, Tower Defense, Battlegrounds, RNG, Obby) | 11 | 999,892 | 18% | Brookhaven RP (#2, 532,860); The Strongest Battlegrounds; Berry Avenue RP; Pet Simulator 99; LifeTogether RP; Cameraman Tower Defense; Tap Simulator; obby but you get smaller every stage; Sol's RNG; Bee Swarm Simulator; Criminal Simulator |
| Plain description | 9 | 831,156 | 15% | Murder Mystery 2 (#4, 318,921); Catalog Avatar Creator; Anime Adventures; Practical Basketball; Volleyball Legends; Ragdoll Physics; Illegal Soccer |
| Number hook | 3 | 236,908 | 4% | 99 Nights in the Forest (#10, 163,022); +1 Speed Keyboard Escape (#35, 40,339); +1 Venom Evolution (#47, 33,547) |
| Licensed or IP reference | 2 | 199,319 | 4% | Jujutsu Shenanigans; Attack on Titan Revolution |
| "X vs Y" | 1 | 78,837 | 1% | Murderers VS Sheriffs (#18), the only "vs" title in the whole top 98 |

- Names are short. With bracket tags removed, the top 50 average 3.0 words, and Top Trending and Up-and-Coming average 3.06 ([Roblox explore API snapshot](https://apis.roblox.com/explore-api/v1/get-sorts)).
- **Newest wave (Up-and-Coming, same snapshot).** The list is dominated by verb phrases and plain physics descriptions. Verb phrases: Survive Your Ideas (57.5K), DONT SPLASH (108K), Sweep The Moon (45.5K), Steal a Superpower!, Steal A Balut, Clean the Moon!, Raise A Catboy, Sell a Million Sushi, Cut a Rock. Physics descriptions: a "Ragdoll ___" wave of at least nine titles (Ragdoll Physics 58.5K, Ragdoll Research 37.4K, Ragdoll Playground, Ragdoll Wars!, Ragdoll Sandbox, Ragdoll Reality, Ragdoll Boxing 3D, Ragdoll MMA, Realistic Ragdoll Engine). Number hooks: 13 Days to Escape, 30 Floors Up, +1 Spider Arm, 1M Clicks To Escape ([Roblox explore API snapshot](https://apis.roblox.com/explore-api/v1/get-sorts)).
- **September 2026 top 10** (GGAID tracker, 2026-09-30): Steal An Egg (and Collect Rare Pets) 1.6M; Brookhaven RP 329.6K; Blox Fruits 245.2K; Ride A Pet 208.0K; Murder Mystery 2 192.1K; RIVALS 151.4K; 99 Nights in the Forest 146.9K; +1 Speed Keyboard Escape 137.9K; Adopt Me! 135.4K; Jujutsu Shenanigans 117.2K. By type that is 3 verb phrases, 2 number hooks, 3 brands, 1 description and 1 IP reference. The article calls the "+1 Speed" format "as simple as Roblox gets" and groups Steal An Egg, Ride A Pet and both +1 Speed games as titles built around one climbing stat — [StudioKrew, Top Roblox Games September 2026](https://studiokrew.com/blog/top-roblox-games-september-2026/)
- **March 2026 leaders:** Brookhaven RP (400K to 665K, record 1,296,208 on 2025-12-19), Adopt Me!, Blox Fruits, Grow a Garden (peak 22.3M on 2025-08-23, 1 billion visits in 33 days), RIVALS, Jujutsu Shenanigans, BedWars, Pet Simulator 99, Murder Mystery 2, 99 Nights in the Forest, Escape Tsunami for Brainrots! (169K to 200K) — [RoWatcher, Top 10 Roblox Games by Players: March 2026](https://rowatcher.com/news/top-10-roblox-games-by-players-march-2026-data-breakdown)
- **Mid-October 2026 top five** (RoWatcher live tracker): Steal An Egg 986K, Brookhaven RP 319K, Adopt Me! 243K, Murder Mystery 2 195K, Blox Fruits 141K — [RoWatcher](https://rowatcher.com/news/the-most-popular-roblox-games-right-now-ranked-by-live-players) (via search summary)
- **Record peaks of 2025 hits:** Steal a Brainrot peaked at 5M (July 2025), 20M (August 2025) and 25.4M (October 2025) — [RoWatcher, The Brainrot Invasion](https://rowatcher.com/news/the-brainrot-invasion-how-absurd-meme-games-conquered-roblox-s-charts). Bloomberg via The Star gives "as many as 24 million" — [The Star / Bloomberg, 2026-03-25](https://www.thestar.com.my/tech/tech-news/2026/03/25/robloxs-hit-game-steal-a-brainrot-battles-its-many-imitators). 99 Nights in the Forest peaked at 14.2 million — [PC Gamer](https://www.pcgamer.com/games/survival-crafting/with-a-peak-player-count-of-14-2-million-99-nights-in-the-forest-has-an-audience-other-multiplayer-games-would-kill-for-to-find-these-behemoth-playerbases-you-need-to-be-on-a-platform-like-roblox/) (headline only; date not retrieved).

**All-time visits and creation year, by name type** (Roblox games API, 2026-11-07, [games.roblox.com/v1/games](https://games.roblox.com/v1/games); a hand-picked set of commonly cited leaders, not a complete ranking):

| Game (name as shown today) | Created | Visits | Live now | Name type |
|---|---|---|---|---|
| Brookhaven 🏡RP | 2020-04-21 | 89.3B | 529K | place name + RP |
| [💀] Steal a Brainrot | 2025-05-16 | 74.4B | 372K–666K | verb phrase |
| [🎃] Blox Fruits | 2019-01-16 | 65.3B | 302K | coined |
| [⚡] Adopt Me! | 2017-07-14 | 45.3B | 232K | verb phrase |
| [🐪] Grow a Garden 🌶️ | 2025-03-25 | 36.0B | 43.5K | verb phrase |
| Murder Mystery 2 | 2014-01-18 | 32.1B | 321K | plain description |
| 99 Nights in the Forest 🔦 | 2025-03-04 | 30.4B | 162K | number hook |
| Tower of Hell | 2018-06-18 | 29.4B | 29.7K | description |
| The Strongest Battlegrounds | 2022-08-02 | 19.6B | 73.8K | genre suffix |
| RIVALS | 2024-05-26 | 19.2B | 184K | coined single word |
| MeepCity | 2016-02-23 | 16.3B | 153 | coined |
| Piggy | 2020-01-23 | 14.5B | 20.1K | single word |
| BedWars | 2021-05-27 | 11.8B | 31.5K | coined |
| Dress To Impress | 2023-10-18 | 11.3B | 90.3K | verb phrase (idiom) |
| Steal An Egg | **2026-07-25** | 10.7B | 769K | verb phrase |
| Royale High | 2017-04-10 | 10.5B | 14.2K | coined |
| Welcome to Bloxburg | 2014-11-04 | 10.2B | 27.0K | brand phrase |
| Pet Simulator X! | 2021-01-22 | 9.0B | 1.1K | Simulator |
| Berry Avenue RP | 2022-01-07 | 8.9B | 63.9K | place name + RP |
| Jailbreak | 2017-01-06 | 8.1B | 7.0K | single word |
| DOORS | 2021-03-14 | 8.0B | 35.1K | single word |
| Dead Rails | 2025-01-01 | 6.6B | 31.4K | coined |
| Blade Ball | 2023-06-17 | 6.5B | 21.2K | description |
| Arsenal | 2015-08-18 | 6.3B | 3.8K | single word |
| Toilet Tower Defense | 2023-06-17 | 6.2B | 13.9K | genre suffix |
| Flee the Facility | 2017-07-01 | 6.1B | 31.3K | verb phrase |
| Forsaken | 2024-07-28 | 5.9B | 55.2K | single word |
| Escape Tsunami For Brainrots! | 2025-12-15 | 5.7B | 4.3K | verb phrase + "for Brainrots" |
| Work at a Pizza Place | 2008-03-28 | 5.6B | 3.9K | verb phrase |
| Fisch | 2024-03-13 | 5.1B | 107K | coined |
| Tower Defense Simulator | 2019-06-05 | 5.1B | 28.5K | genre suffix |
| Fish It! | 2024-10-21 | 4.8B | 66.5K | verb phrase |
| Bee Swarm Simulator | 2018-03-21 | 4.7B | 33.7K | Simulator |
| Natural Disaster Survival | 2008-03-28 | 4.5B | 9.7K | plain description |

- Steal An Egg reached 10.7B visits in about 15 weeks (created 2026-07-25) — [Roblox games API](https://games.roblox.com/v1/games).
- A 2021 DevForum tutorial advised titles that convey the game's essence "in a playful but effective way". It warned against long, sentence-style titles (its example: "Survive as many waves of zombies as you can"), generic names ("Zombie Survival") and bracket tags. It praised Adopt Me and Jailbreak. It gave no data — [DevForum, Kostiskat, 2021-04-26](https://devforum.roblox.com/t/naming-your-game-and-presenting-it-to-the-public/1189366)

### Inferences
- **The 2025 to 2026 shift is real in the data.** Among the pre-2024 hits above with 5B or more visits, 4 of 22 (18%) have verb-phrase names: Adopt Me!, Dress To Impress, Flee the Facility and Work at a Pizza Place. Among the 2025 to 2026 hits with 5B or more, 4 of 6 (67%) do: Steal a Brainrot, Grow a Garden, Steal An Egg and Escape Tsunami For Brainrots. The 2024 hits with 5B or more are all coined: RIVALS, Forsaken and Fisch. Fish It!, a verb phrase, is just under at 4.8B.
- **The 2021 advice has been overturned.** "Survive as many waves of zombies as you can" was the bad example in 2021. In 2026, "Survive Your Ideas", "obby but you get smaller every stage" and "Can You Pass A Driving Test?" are on the front charts. Today's Roblox names tend to state the action a player will take, in about three words.
- **Long-term leaders are mostly not verb phrases.** Brookhaven, Blox Fruits, MM2, Tower of Hell and RIVALS are coined or plain nouns. Adopt Me! (2017) shows a verb phrase can also become a lasting brand. The word type matters less than owning the name, being first in its format and running for years of updates.
- **Where the candidates fit.** "Shark Feast" is a noun-noun description that reads like a brand ("Blade Ball", "Dead Rails", "Bee Swarm"): it names the creature and the action but isn't an instruction. "Sharks Vs World" is the rarest type on the charts (1 of 98). A verb-phrase variant ("Eat the Bay", "Grow a Shark") would match the current wave, but section 5 shows the cost of matching a wave.

### Gaps
- No industry analysis (Naavik, Deconstructor of Fun, GameRefinery, Bloxbiz) of Roblox naming patterns turned up in searches. The classification and the era comparison above are my own, from Roblox API data. The visits table is a hand-picked list of well-known leaders, not an exhaustive top 40.
- Peak CCU for many 2024 to 2025 games (Dead Rails, RIVALS, Forsaken) was not retrieved.
- An attempt to fetch a Wikipedia list of most-visited Roblox games failed (404).

---

## 2. "Vs" titles on Roblox and in wider gaming

### Takeaway
On Roblox, "vs" appears mostly in two forms: role-versus-role duels (the "Murderers VS Sheriffs" family, which is big) and a fresh autumn-2026 "___ vs 99 Players" one-versus-many format (small). **No live Roblox game has "vs World" or "vs the World" in its title.** The SharkBite studio itself launched "Shark Vs 99 Players" in October 2026, and it has barely any players. Outside Roblox, "Plants vs. Zombies" and "Scott Pilgrim vs. the World" are the best-known "vs" titles. One Roblox "vs" mega-hit, Plants vs Brainrots, now goes by "Plants & Brainrots".

### Cited Findings
- **Live "vs" titles, 2026-11-07** ([Roblox search API](https://apis.roblox.com/search-api/omni-search) and [games API](https://games.roblox.com/v1/games)):

| Title | Created | Visits | Live | Notes |
|---|---|---|---|---|
| [💀DUELS] Murderers VS Sheriffs | 2025-02-09 | 2.06B | 80,275 | #18 on Top Playing Now; the only "vs" title in the top 98 |
| MVSD \| Murderers VS Sheriffs Duels | 2023-02-02 | 2.76B | 12,194 | the earlier version |
| Murderers vs. Sheriffs | 2020-06-09 | 967M | 719 | the original format |
| (13 "Murderers VS Sheriffs" titles in all) | | | 95,675 total | leader holds 81% |
| T-Rex vs 99 Players | 2026-10-10 | 9.6M | 750 | 304,765 favourites in 4 weeks |
| Sniper VS 99 Players | 2026-09-07 | 9.55M | 289 | |
| **Shark Vs 99 Players** | 2026-10-07 | 34,168 | 35 | creator: **Abracadabra** (the SharkBite studio) |
| Monsters vs 99 Players / 1 Giant vs 99 Players / Sheriff VS 99 Players | 2026 | — | 56 / 5 / 13 | |
| High Tide: Sharks vs Divers | 2019-04-20 | 5.47M | 0 | an older shark "vs" game, now dead |
| [🎃] Sharks vs Minnows 🦈 | — | — | 0 | 30 votes |
| [EVENT!] Sharks and Minnows 🦈 | 2026-08-11 | 787K | 77 | |
| [RANKED!] Anime vs Anime! | — | — | 4,519 | on Top Trending |
| 🍊CHOMP 1v4! | 2016-08-25 | 54.7M | 12 | "1v4" form, asymmetric |

- A search for "vs the World" or "vs World" returned **no game with those words in the title** among about 170 results each. The nearest were "roll the world", "Control The World" and "RoWorld [World PvP]" (20.4K players) — [Roblox search API, 2026-11-07](https://apis.roblox.com/search-api/omni-search)
- A search for "Versus" found 9 live titles with 124 players in total — [Roblox search API](https://apis.roblox.com/search-api/omni-search)
- A search for "Noob vs Pro" found no live game with that title — [Roblox search API](https://apis.roblox.com/search-api/omni-search)
- Rotrends lists T-Rex vs 99 Players (released October 2026) as a "1 vs All" survival game, with a 9.6K peak — [Rotrends](https://rotrends.com/game/10770229863) (via search summary). RoWatcher lists a "100 Players vs 1 Gorilla" game — [RoWatcher](https://rowatcher.com/games/7614141751/100-players-vs-1-gorilla)
- **Plants vs Brainrots:** RoWatcher lists the game now titled "[🐰] Plants & Brainrots 🌻" (developer listed as Splitting Point - PVB, released August 2025). It shows an all-time peak of 8.7M in October 2025 and about 3,800 players now — [RoWatcher](https://rowatcher.com/games/8316902627/plants-brainrots). Rotrends gives a peak of 8.8M — [Rotrends](https://www.rotrends.com/game/8316902627/Plants-Brainrots). Roblox search for "Plants vs Brainrots" returned no title with "vs". Its top hit was "[💰] Plants & Brainrots 🌻" with 3,801 players — [Roblox search API](https://apis.roblox.com/search-api/omni-search). Pocket Tactics and others covered it as "Plants vs Brainrots", an homage to Plants vs. Zombies — [Pocket Tactics](https://www.pockettactics.com/plants-vs-brainrots-plants)
- EA and PopCap state that they own the Plants vs. Zombies IP, including the name, in a statement about a different fan project — [MP1st](https://mp1st.com/?p=260015) (via search summary)
- Scott Pilgrim vs. the World: The Game is a 2010 beat 'em up for 1 to 4 players, re-released as a Complete Edition on 2021-01-14. It is a tie-in to a film, not a one-versus-many game — [Gematsu](https://gematsu.com/2020/12/scott-pilgrim-vs-the-world-the-game-complete-edition-launches-january-14-2021); [VideoGameGeek](https://videogamegeek.com/videogame/79748/scott-pilgrim-vs-the-world-the-game)
- A PopCap co-founder recalled asking George Romero for permission to call Plants vs. Zombies "Lawn of the Dead" — [FRVR](https://frvr.com/blog/news/popcap-co-founder-recalls-sending-george-romero-a-special-request-begging-for-permission-to-call-plants-versus-zombies-lawn-of-the-dead/) (headline only)

### Inferences
- **On Roblox, "A vs B" usually names two playable sides** (murderers and sheriffs, sharks and minnows, sharks and divers). "X vs 99 Players" names a one-versus-all match. Both promise PvP or asymmetric team play. "Sharks Vs World" would likely read to Roblox players as a PvP or asymmetric mode, sharks against the human players, not as "a shark eats a world of AI fish". That is a mismatch for a mostly-PvE game. This is my reading of the format, not something a source measured.
- **"X vs the World" in wider culture** is a lone-hero-against-everything phrase (Scott Pilgrim), not a recognised game-genre label. Neither "vs the World" nor "vs World" appears in any live Roblox title, so the phrase is unclaimed. That is good for owning search results but gives no on-platform evidence that it pulls players.
- **The closest existing data point is discouraging for "vs" shark names.** Shark Vs 99 Players (from the SharkBite studio, October 2026) has 34K visits. High Tide: Sharks vs Divers and Sharks vs Minnows are dead. Meanwhile T-Rex vs 99 Players got 9.6M visits in the same weeks, so the format can work; the shark versions haven't.
- The biggest Roblox "vs" hit, Plants vs Brainrots, leaned on a famous "vs" brand. It now shows "&" instead of "vs", which may be a trademark-related change, but nothing found confirms why.

### Gaps
- No source explains why "Plants vs Brainrots" now shows as "Plants & Brainrots", or when the change happened.
- No peak CCU was found for Murderers VS Sheriffs Duels.
- No survey or study of what "vs" in a title signals to players turned up.
- Bloons (named in the brief) has no "vs" in its main titles, and I did not research it.

---

## 3. Food and eating words in Roblox titles

### Takeaway
"Eat" and "Hungry" are common in Roblox titles, and a few did well: Eat the World has 638M visits, Hungry Pig 278M and Eat Blobs Simulator 248M. "Mukbang" is the hot eating word of late 2026. **"Feast" is almost unused: one live game, 7 players.** "Devour" and "Chomp" exist but are small today. No eating-word title is near the top charts except Throw Food For Animals, which is about food rather than a creature eating.

### Cited Findings
All figures are from 2026-11-07 ([Roblox search API](https://apis.roblox.com/search-api/omni-search) and [games API](https://games.roblox.com/v1/games)) unless noted.

- **Eat:** [🎃] Eat the World (mPhase, created 2024-02-22): 637.9M visits, 28.4M favourites, 1,795 playing. Eat Blobs Simulator (2021-12-08): 248.3M visits, 882 playing. Eat Blobs to Grow MASSIVE: 98 playing. "Eat Blobs ___" has at least eight copies, most with 0 to 23 players.
- Eat the World's all-time peak was 53K (March 2025) per [RoWatcher](https://rowatcher.com/games/5677613211/eat-the-world) and 50.7K per [Rotrends](https://rotrends.com/game/5677613211/Eat-the-World). Another tracker page gives 13K (2025-12-23); the conflict is unresolved (via search summary). The game was part of Roblox's "The Games" event in August 2024 — [ItemLevel](https://itemlevel.net/eat-the-world-how-to-get-all-5-shines-3-silvers-the-games-roblox-event/)
- **Hungry:** at least 37 live titles. Hungry Pig (2024-06-24): 277.9M visits, 1,209 playing. Build to Survive Hungry Worms!: 836. Become Hungry Worm: 668. [🦈 NEW] Hungry Ocean (2026-10-01): 115.5K visits, 470 playing. There is a wave of "Hungry Worm" titles. "Be Hungry Shark 🦈" (1 playing) and "Angry Shark Evolution 🦈" (6,576 votes) riff on Ubisoft's title.
- **Feast:** the only live title is "THE FEAST: TEST YOUR MORALITY", with 7 playing and 9 votes.
- **Devour:** [S3🔥] DEVOUR 🦈 Eat Fish & Ocean Animals (created 2026-06-27): 4.47M visits, 95 playing. Devour Champions: 0.
- **Chomp:** 🍊CHOMP 1v4! (2016): 54.7M visits, 12 playing. [UPD] Chomped! 🐊 (2025-02-18): 63.1M visits, 15 playing. Chomp & Grow!: 123. CHOMP! Eat Everything: 18.
- **Mukbang:** 45 live titles with 19,733 players in total. Mukbang Game [Testing]🦇! has 14,603 by itself, and Crazy Mukbang! has 1,838.
- **Food words on the front charts:** Throw Food For Animals (#7 Top Playing Now, 216,475; #2 Top Trending), [💎] Sell Fries! [Anomaly] (32,602) and Sell a Million Sushi (11,273) — [Roblox explore API](https://apis.roblox.com/explore-api/v1/get-sorts)

### Inferences
- "Eat" titles that did well use the plain "Eat the ___" or "Eat ___ to grow" construction, which tells a player the loop immediately. "Shark Feast" swaps "eat" for a noun that names an event, not an action. It's distinctive and unclaimed on Roblox, but no Roblox evidence shows "Feast" pulling players either way.
- "Hungry" is crowded with low-effort copies, and Ubisoft's mark makes "Hungry" + "Shark" risky. "Feast" avoids both problems.

### Gaps
- No historical peaks were retrieved for Hungry Pig, Eat Blobs Simulator or the Mukbang titles.
- Whether "Feast" reads to 10 to 15 year olds as fun or as old-fashioned is for the audience researcher.

---

## 4. The sea and shark genre on Roblox

### Takeaway
**The sea games that won on Roblox are fishing games with short, punny or imperative names (Fisch, Fish It!), not shark-as-player games.** The biggest shark brand is SharkBite: a coined compound of the creature plus its action, from 2017, with 1.67B visits. On 2026-11-07, all 45 live games with "shark" in their titles had about **3,000 players combined**. The sea genre's recent shark-eating entrants (Fish Eat Fish, DEVOUR, Hungry Ocean, Grow A Shark, +1 Shark Evolution) are small.

### Cited Findings
**Sea and shark games, 2026-11-07** ([Roblox games API](https://games.roblox.com/v1/games), [search API](https://apis.roblox.com/search-api/omni-search)):

| Title as shown | Created | Visits | Live | Name type |
|---|---|---|---|---|
| Fisch 🦈 [HAMMI] | 2024-03-13 | 5.12B | 107,492 | coined respelling of "fish" |
| [5 HRS] Fish It! 🐟 | 2024-10-21 | 4.82B | 66,511 | 2-word imperative |
| 🦖 Creatures of Sonaria ✨ Survive Kaiju Animals | 2020-06-25 | 2.29B | 29,001 | brand + descriptive subtitle |
| SharkBite Classic 🦈 | 2017-04-10 | 1.67B | 526 | coined compound (creature + action) |
| [🎃] SharkBite 2 🦈 | 2022-02-22 | 502M | 581 | same + sequel number |
| Animal Sim: Underwater | 2023-04-13 | 272M | 728 | genre + place |
| Be a Shark🦈 | 2023-11-12 | 116M | 335 | "Be a ___" phrase |
| 🔥 Shark Evolution 🔥 | 2020-08-22 | 52.1M | 25 | description (last updated 2025-07-19) |
| 🐠🪸THE REEF🐬🪸 - Shark, Fish game | 2023-10-15 | 21.4M | 105 | brand + keyword subtitle |
| [🎃] Fish Eat Fish | 2026-06-10 | 9.85M | 872 | plain description |
| High Tide: Sharks vs Divers | 2019-04-20 | 5.47M | 0 | brand + "vs" subtitle |
| [S3🔥] DEVOUR 🦈 Eat Fish & Ocean Animals | 2026-06-27 | 4.47M | 95 | one-word verb + subtitle |
| [EVENT!] Sharks and Minnows 🦈 | 2026-08-11 | 787K | 77 | playground-game name |
| [🦈 NEW] Hungry Ocean | 2026-10-01 | 116K | 470 | adjective + place |
| 🦈Grow A Shark [UPD] | 2026-10-10 | 73.5K | 45 | "Grow a" copy format (creator name: "and Eat Fish") |
| +1 Shark Evolution | 2026-10-22 | 43.5K | 7 | "+1" copy format (two such games) |
| Shark Vs 99 Players | 2026-10-07 | 34.2K | 35 | "vs 99" copy format (by Abracadabra) |

- **The "Shark" title family:** 45 live games with players, 3,024 players combined. The leader, SharkBite 2, has 592, and 38 of the 45 have under 100 players. Other titles in the family include Climb Scary Shark Tower (384), Highest Shark Dive (424), Shark Survival (132), SCP-Shark (92), Escape Sharks for Fishes!, Survive SHARKS for Brainrots! and several "+1 Speed Shark Escape" variants — [Roblox search API, 2026-11-07](https://apis.roblox.com/search-api/omni-search). The search sees only the first five result pages, so this is a lower bound.
- **Fishing names:** 46 live "Fishing" titles have 24,955 players in total. The leader, [🔁Trade] Heavyweight Fishing, holds only 28%. Others include Ro-BassFishing (6,344), Deep Fishing (4,462) and Ice Fishing Simulator (2,703) — [Roblox search API](https://apis.roblox.com/search-api/omni-search)
- **Fisch peak:** RoWatcher gives an all-time peak of 600K in December 2024 — [RoWatcher Fisch page](https://rowatcher.com/games/5750914919/fisch-mariana). Another RoWatcher page for the same universe lists 510K on 2026-10-17 (via search summary — [RoWatcher](https://rowatcher.com/games/5750914919/fisch-venue-encore/dying)). The figures conflict.
- **Fish It! peak:** the same RoWatcher page gives 1.4M (November 2025) in its sidebar and about 2.7M in its body text — [RoWatcher Fish It!](https://rowatcher.com/games/6701277882). The figures conflict. RoWatcher put the fishing category at 110K to 356K+ players and +55% year over year in March 2026 — [RoWatcher March 2026](https://rowatcher.com/news/top-10-roblox-games-by-players-march-2026-data-breakdown). The "Hooked!" fishing game grew 9,019% in Q1 2026 (same source).
- **SharkBite history:** the Abracadabra studio was founded in 2017. SharkBite reached the PC front page and "a 35,000 concurrent player peak" ([Roblox Developer Medium, Developer Spotlight: Meet Abracadabra](https://medium.com/roblox-developer/developer-spotlight-meet-abracadabra-1687d0107dde), quoted from the search summary; the page itself returned 403). SharkBite 2's peak was 18K in August 2024 per RoWatcher, or 19.9K per Rotrends — [RoWatcher](https://rowatcher.com/games/3365661357/sharkbite-2); [Rotrends](https://rotrends.com/game/3365661357/SharkBite-2) (via search summary). Abracadabra later opened a studio in Liverpool — [Invest Liverpool](https://investliverpool.com/news/roblox-at-princes-dock-global-gaming-group-sets-up-new-design-and-development-studio-at-liverpool-waters/)
- **Ocean-themed trend copies** appear in the "Ocean" search: "[UPD🌊] 99 Nights in the Ocean 🔱" (7), "[🌊] Steal An Ocean Egg" (49), "Drink The Ocean For Brainrots" (4), "Empty a Bath with a Spoon [OCEAN UPD]" (641), "Ocean Evolution 🌊" (32) — [Roblox search API](https://apis.roblox.com/search-api/omni-search)

### Inferences
- **What the successful sea names share:** short (1 to 3 words); the sea or the creature compressed into a coined word or pun (Fisch, SharkBite, Sonaria); and the action implied (Bite, Fish It!). Creatures of Sonaria adds a plain keyword subtitle ("Survive Kaiju Animals"). Two other games use the same subtitle device: THE REEF ("Shark, Fish game") and DEVOUR ("Eat Fish & Ocean Animals").
- **"Shark" by itself is not a draw on Roblox in late 2026.** Combined live play across every "shark" title is about 3% of Fisch's alone. The word is crowded with obby, escape and "SCP-Shark" games aimed at quick clicks. A shark game's name has to set it apart from those, not just contain "shark".
- **"Shark Evolution" is already taken** by a 2020 game ("🔥 Shark Evolution 🔥", 52.1M visits, 25 players), plus two "+1 Shark Evolution" games. That supports replacing the working title. The candidate-names researcher should confirm.
- **"Shark Feast" has the same shape as SharkBite: creature + eating word, two syllables.** That is the most successful shark-name pattern on the platform, but it also sits closest to SharkBite. Whether the two are confusingly close is for the candidate-names researcher.

### Gaps
- No reliable peak CCU was found for Be a Shark, Creatures of Sonaria, Animal Sim: Underwater, THE REEF, Fish Eat Fish or DEVOUR.
- The Abracadabra spotlight article could not be fetched (403), so the 35K SharkBite peak comes from a search snippet and is undated (probably about 2018).
- Tracker "all-time peak" figures only cover the period since each tracker began, and they disagree (Fisch 600K vs 510K; Fish It! 1.4M vs 2.7M).

---

## 5. Copycat dynamics: does a copy-format name help or hurt?

### Takeaway
Inside a format, the original usually keeps 80% to 99% of the format's players, and most copies sit under 100 players. But a copy can win. **Steal An Egg copied the "Steal a ___" format in July 2026 and overtook Steal a Brainrot**: 1.6M vs about 101K on 2026-09-30. Trend formats also collapse fast. Grow a Garden fell from 22.3M to about 40K, and Escape Tsunami For Brainrots! fell from about 140K to 4.3K in eight months. Long-running brands such as Brookhaven, Adopt Me!, MM2 and Blox Fruits hold hundreds of thousands of players years later.

### Cited Findings
- RoWatcher counted 105 live "Steal a" games sharing about 110,000 players, with Steal a Brainrot holding about 92%. Second place had "a little over a thousand" and tenth had "double digits". Its claims: Roblox's discovery "demotes experiences whose names, thumbnails, and place files closely resemble ones already published"; the winner "keeps winning" while the copies "share scraps"; and survivors "mutate" the format with a new fantasy or a real twist. No date is given for the snapshot — [RoWatcher, 105 games cloned Steal a](https://rowatcher.com/news/105-games-cloned-steal-a-one-holds-92-of-the-players)
- **Format families on 2026-11-07** (live titles found by [Roblox search API](https://apis.roblox.com/search-api/omni-search), first two pages):

| Format | Live titles | Total players | Leader's share | Under 100 players | 1,000+ players |
|---|---|---|---|---|---|
| "Steal a ___" | 77 | 1,480,492 | 53% (Steal An Egg) | 14 | 31 |
| "Steal An Egg" variants only | 40 | 898,062 | 87% | 11 | 12 (e.g. Break and Steal an Egg 66,784; Climb and Steal an Egg 10,315; Steal an Clown Egg 7,607) |
| "Steal a Brainrot" variants | 29 | 669,762 | 99% | 20 | 2 |
| "Grow a ___" | 56 | 49,912 | 80% (Grow a Garden) | 39 | 4 |
| "+1 Speed ___" | 67 | 61,362 | 66% (+1 Speed Keyboard Escape) | 32 | 5 |
| "99 Nights in the Forest" riffs | 25 | 166,736 | 99% | 21 | 1 |
| "Forsaken" riffs | 39 | 68,426 | 81% | 27 | 4 |
| "Mukbang" | 45 | 19,733 | 74% | 39 | 3 |

- **A copy overtook its template.** Steal An Egg (creator group "and Collect Rare Pets", created 2026-07-25) had 1.6M players on 2026-09-30, while rblxdb had Steal a Brainrot at 101,018 — [StudioKrew](https://studiokrew.com/blog/top-roblox-games-september-2026/). On 2026-11-07, Steal An Egg was #1 with 777,775 — [Roblox explore API](https://apis.roblox.com/explore-api/v1/get-sorts)
- Steal a Brainrot was itself a follow-on. Its developer said it was inspired by Steal a Character, whose rights he acquired and improved upon — [The Star / Bloomberg](https://www.thestar.com.my/tech/tech-news/2026/03/25/robloxs-hit-game-steal-a-brainrot-battles-its-many-imitators). He bought the rights to the "steal a" concept from Killioz, creator of Steal a Character — [RoWatcher](https://rowatcher.com/news/the-brainrot-invasion-how-absurd-meme-games-conquered-roblox-s-charts)
- Hundreds of competing brainrot titles appeared, some drawing thousands of players before fading. Examples: Cut Grass for Brainrots, Survive LAVA for Brainrots, Grow a Beanstalk for Brainrots and Sail For Brainrots, which earned tens of thousands of dollars in a few weeks. KreekCraft: "Kids don't like change." The developers have filed at least four lawsuits since November 2025 — [The Star / Bloomberg, 2026-03-25](https://www.thestar.com.my/tech/tech-news/2026/03/25/robloxs-hit-game-steal-a-brainrot-battles-its-many-imitators)
- New titles follow formulas (Escape Tsunami, Swing Obby, Cut Grass, Grow Beanstalk, Survive LAVA + "for Brainrots"), "hundreds of variations appear daily", and many are asset flips built from kits sold on BuiltByBit and the Creator Store — [RoWatcher, The Brainrot Invasion](https://rowatcher.com/news/the-brainrot-invasion-how-absurd-meme-games-conquered-roblox-s-charts)
- **Trend decay:**
  - Escape Tsunami For Brainrots! had about 140,000 players in late March 2026 ([RoWatcher](https://rowatcher.com/news/the-brainrot-invasion-how-absurd-meme-games-conquered-roblox-s-charts)) and 4,275 on 2026-11-07, with 5.75B visits ([Roblox games API](https://games.roblox.com/v1/games)).
  - Grow a Garden peaked at 22.3M on 2025-08-23 ([RoWatcher](https://rowatcher.com/news/top-10-roblox-games-by-players-march-2026-data-breakdown)) and had 39,790 to 43,518 on 2026-11-07 ([Roblox API](https://games.roblox.com/v1/games)).
  - Plants vs Brainrots peaked at 8.7M in October 2025 and has about 3,800 now ([RoWatcher](https://rowatcher.com/games/8316902627/plants-brainrots)).
- **Long-lived brands on 2026-11-07:** Murder Mystery 2 (created 2014) 321K; Brookhaven RP (2020) 529K; Blox Fruits (2019) 302K; Adopt Me! (2017) 232K — [Roblox games API](https://games.roblox.com/v1/games). Murder Mystery 2 "has held a top-10 spot for over 12 years" — [RoWatcher March 2026](https://rowatcher.com/news/top-10-roblox-games-by-players-march-2026-data-breakdown)
- A DevForum developer reported that their "Steal a ___" names were being filtered, even names that already existed on the platform — [DevForum](https://devforum.roblox.com/t/why-does-almost-all-my-game-names-get-filtered/3742671) (via search summary)

### Inferences
- **A copy-format name buys a fast first wave of curious clicks, not longevity.** The data shows formats burning out within months (Grow a Garden, Escape Tsunami, Plants vs Brainrots). Among copies, a few dozen reach 1,000+ players and most never reach 100.
- **When a copy wins, the reason is gameplay plus timing, not the name.** Steal An Egg overtook Steal a Brainrot with the same name shape.
- **The games that last own a distinct name:** Brookhaven, Blox Fruits, MM2, Adopt Me!, DOORS, RIVALS, Fisch. That doesn't prove distinct names cause longevity; it may be that only games built to last bother to brand.
- **For a game meant to keep players across sessions with saved progression,** a distinct, ownable name fits the evidence better than the current "Grow a"/"Steal a"/"+1" formats. The shark-genre copies "Grow A Shark", "+1 Shark Evolution" and "Shark Vs 99 Players" each have under 50 players after a month.

### Gaps
- There are no longitudinal studies of copy-format vs brand-name survival rates. The comparison above is snapshots and anecdotes.
- The RoWatcher "105 clones, 92%" snapshot is undated.
- Whether Roblox's discovery system actually demotes look-alike names is a RoWatcher claim, not a Roblox statement. The discovery researcher should verify it.

---

## 6. Title tags: emoji and brackets

### Takeaway
Tags are now the norm. About three quarters of charting games carry a bracket tag ("[🎃]", "[UPD]", "[X10]"), an emoji or both. But the rate is flat across ranks, so tags don't track success: **the #1 game, Steal An Egg, has no tag at all**. Tags rotate with events and seasons. A sea game's name usually carries a sea emoji (🦈, 🐟, 🌊) as a quick signal.

### Cited Findings
- **Tag rates in the chart snapshot** (2026-11-07 20:52 UTC, [Roblox explore API](https://apis.roblox.com/explore-api/v1/get-sorts)):

| Chart | Top 10 | Top 25 | Top 50 | Whole list |
|---|---|---|---|---|
| Top Playing Now: bracket or emoji | 6/10 (60%) | 17/25 (68%) | 37/50 (74%) | 72/98 (73%) |
| Top Trending | 7/10 | 18/25 | 36/50 | 71/94 (76%) |
| Up-and-Coming | 7/10 | 18/25 | 39/50 | 72/96 (75%) |

- Untagged games in the top 10: Steal An Egg (#1), Murder Mystery 2 (#4), Throw Food For Animals (#7) and RIVALS (#8). Tagged ones: "Brookhaven 🏡RP", "[💀] Steal a Brainrot", "[🎃] Blox Fruits", "[⚡] Adopt Me!", "🌙 Dandy's World [ALPHA]", "99 Nights in the Forest 🔦" — [Roblox explore API](https://apis.roblox.com/explore-api/v1/get-sorts)
- Seasonal and event tags are everywhere on 2026-11-07: Halloween "[🎃]" (Blox Fruits, Dress To Impress, SharkBite 2, Fish Eat Fish), "[👻EVENT] Dead Rails", "[5 HRS] Fish It!", "[X10] +1 Speed Keyboard Escape", "[🔥2X XP] BedWars", "[💰X2] Cameraman Tower Defense" — [Roblox explore API](https://apis.roblox.com/explore-api/v1/get-sorts)
- +1 Speed Keyboard Escape rotated its multiplier tag from X10 to X2 by 2026-09-30, which advertises live boosts. Blox Fruits carried a magnet tag in early September. No game in the September top 10 used an emoji in GGAID's listing — [StudioKrew](https://studiokrew.com/blog/top-roblox-games-september-2026/). (Roblox's own listing today shows emoji on several of those same games, so third-party trackers may strip them.)
- The tag after a sea game's name changes with its updates: Fisch has been "[SKYCREST]", "[JOURNAL]", "[MARIANA]", "[HORSEMAN]", "[VENUE ENCORE]", "[ROAMING FISH]" and now "[HAMMI]" ([RoWatcher page titles](https://rowatcher.com/games/5750914919/fisch-skycrest)). The base name "Fisch" never changes.
- Sea games use creature emoji: "Fisch 🦈", "Fish It! 🐟", "SharkBite Classic 🦈", "Be a Shark🦈", "🐠🪸THE REEF🐬🪸", "DEVOUR 🦈" — [Roblox search API](https://apis.roblox.com/search-api/omni-search)
- The 2021 DevForum tutorial advised against stacking tags and against "UPDATE [number]" — [DevForum](https://devforum.roblox.com/t/naming-your-game-and-presenting-it-to-the-public/1189366)
- **Creator names finish the title.** Roblox shows "By <creator>" under each title, and hits now use joke creator names that complete the sentence: Steal An Egg by "and Collect Rare Pets", Ride A Pet by "this game is gud" ([StudioKrew](https://studiokrew.com/blog/top-roblox-games-september-2026/)), and in the shark genre 🦈Grow A Shark [UPD] by "and Eat Fish" ([Roblox games API](https://games.roblox.com/v1/games)).

### Inferences
- **Tags are a live-ops signal layered on a stable base name, not part of the brand.** The base name ("Fisch", "Blox Fruits") is what players remember and search. The bracket says "something is happening now".
- **The developer should pick a base name that works without tags,** then plan a rotating update tag and a sea emoji, as most charting games do.
- **There is no evidence that adding tags raises a game's rank.** Tag rates are the same in the top 10 as in the top 98.

### Gaps
- There are no controlled data (A/B tests) on whether a tag or emoji changes click-through. Roblox's thumbnail and title testing results aren't public.
- The share of untagged games on the 2024 charts was not measured, so the trend over time is unknown. The 2021 tutorial suggests tags were seen as clutter then.
