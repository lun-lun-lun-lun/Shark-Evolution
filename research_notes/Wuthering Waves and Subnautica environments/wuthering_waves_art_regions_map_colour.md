# Wuthering Waves: art direction, regions, map and level design, theming and colour (current to 2026-11-01)

Labels used below: **[Primary]** = Kuro staff, official channels or official press text; **[Press]** = media report or analysis; **[Opinion]** = critic or player judgement; **[Fan]** = fan wiki or aggregator. **(snippet)** = the claim came from a search-result summary and the page itself was not opened or would not load, so check it before quoting. Game version and date are given wherever known. Live version on 2026-11-01 is **3.7** (30 Sep to 10 Nov 2026).

---

## 1. Stated art direction, world theme, who leads art, and the team's goals and process

### Takeaway
Kuro's own words describe a "post-disaster new world": a near future with a light sci-fi tone, where old and new civilisation interweave and players should feel "I changed the world". The stated visual goals are a weighty (厚重) look, strong contrast, more complementary colour, film-style grading with a custom LUT per scene, painted gradients, and texture and mesh density that reads on phones. No art director is publicly named. The art and tech staff that can be named are producer/director Solon Lee (李松伦), a 3D scene art lead who goes by "伽马" (Gamma), and graphics rendering lead 王鑫 (Wang Xin).

### Cited Findings
**Theme and tone**
- [Primary] Producer Solon Lee, in a Famitsu interview translated on 2023-04-22: the game is set in a future "many years after" our own era. It takes the apocalypse as inspiration, with a light sci-fi tone. The art style should look unified and distinctive at first glance, to convey a weighty (厚重) worldview. The base is modern with a slight sci-fi colouring, and each nation adds modern elements. — [Tencent News / 篝火营地, translated Famitsu interview, 2023-04-22](https://news.qq.com/rain/a/20230422A06MMW00)
- [Primary] In the same interview, the team named three focuses: whether landmark sites are refined and beautiful, digging into open-world themes, and fully depicting the effects of the "鸣潮" (Wuthering) phenomenon. They built "a large number" of atmosphere systems and effects to match the game's identity. — [Tencent News, 2023-04-22](https://news.qq.com/rain/a/20230422A06MMW00)
- [Primary] Unreal Engine China developer interview, republished by GameRes (about 2024-04-02, date inferred from the page) and compiled on GCORES (2024-05-16): the team wanted to create "a new world after disaster", where old and new civilisations interweave. Abandoned modern vehicles and villages destroyed by Tacet Fields (无音区) are common sights. The field maps have different themes. Completing tasks gives a visual reward, a changed scene, so the player feels "我改变了世界" ("I changed the world"). — [GameRes](https://www.gameres.com/905377.html); [GCORES compilation](https://www.gcores.com/articles/181970)
- [Primary] The English version of the same interview, on Unreal Engine's site, has an interviewee surnamed Li speaking on art. Li describes a post-apocalyptic world under reconstruction, mixing ancient and modern remnants, with environments that blend modern, sci-fi and traditional Chinese architecture ("Lightless Forest" is the example given). (snippet; the page returned 403) — [Unreal Engine developer interview](https://unrealengine.com/en-US/developer-interviews/exploring-the-post-apocalyptic-charm-of-asg-open-worlds-in-wuthering-waves)
- [Fan] Wikipedia describes Solaris-3 as a futuristic post-apocalyptic world. A catastrophe called the Lament wiped out most of humanity and Tacet Discords appeared, and over millennia humanity rebuilt its civilisation. Regions named: Huanglong (seven cities guarded by Sentinels), Rinascita (city-states under competing governing bodies), Lahai-Roi (an underground tribal nation with the Exostrider mechanoid). — [Wikipedia](https://en.wikipedia.org/wiki/Wuthering_Waves)

**Stated visual goals (same 2024 interview)**
- [Primary] They wanted "更具有厚重感的文明世界" (a civilisation world with more weight), reached through stronger scene contrast, more complementary colour, and filter-like colour grading. — [GCORES](https://www.gcores.com/articles/181970); [GameRes](https://www.gameres.com/905377.html)
- [Primary] Character presentation borrows film colour grading instead of a flat anime look. Gradients are a stated key goal: artists paint gradient base colours and masks, and every scene gets its own LUT grade. Some engine physics features are deliberately under-sampled to get a hand-painted look. — [GCORES](https://www.gcores.com/articles/181970)
- [Primary] A dedicated character lighting pipeline uses UE curve tools to make character brightness follow the environment through the day. It adds custom facial shadows, including top-light shadow maps. — [GCORES](https://www.gcores.com/articles/181970); [GameRes](https://www.gameres.com/905377.html)
- [Primary] The texel and mesh density target was "details on a high-resolution screen, recognisable on mobile". GameRes quotes "2k 屏" and GCORES quotes "4k屏", so the sources disagree on the resolution. — [GameRes](https://www.gameres.com/905377.html); contradicted by [GCORES](https://www.gcores.com/articles/181970)
- [Primary] Process advice from the team: put IP and concept design first and add several validation checkpoints. Before art production, settle on distinctive traits from the setting that can carry through the whole pipeline. Build the mobile experience first, then add PC-only features. — [GCORES](https://www.gcores.com/articles/181970); [GameRes](https://www.gameres.com/905377.html)
- [Primary] Motifs: the Echo absorption effect is gold and spirals inward, after the Chinese 葫芦 (gourd) concept. Lingyang combines lion dance with Hung Gar. — [GCORES](https://www.gcores.com/articles/181970)
- [Press] The protagonist's in-world terminal follows each region's era: a gourd-shaped device in 1.0, a lantern in 2.0, a cassette tape in 3.0. — [游戏葡萄 via Sohu, 2025-12-25](https://www.sohu.com/a/969360483_204824)

**People and organisation**
- [Fan] Wikipedia lists Solon Lee as director and producer. — [Wikipedia](https://en.wikipedia.org/wiki/Wuthering_Waves). [Primary] He also produced *Punishing: Gray Raven*. — [Tencent News, 2023-04-22](https://news.qq.com/rain/a/20230422A06MMW00). [Press] 游戏葡萄 calls him CEO and describes Kuro as a studio of more than 2,000 people. — [Sohu, 2025-12-25](https://www.sohu.com/a/969360483_204824)
- [Press] Solon Lee's stated long-term aim is "the world's best long-running live-service open-world action game". His design bar: a player with only 3 minutes a day should still get a quality experience. — [游戏葡萄 via Eastmoney, 2024-12-27](https://caifuhao.eastmoney.com/news/20241227214635987619410)
- [Primary/Press] Baidu Baike quotes the 3D scene art lead "伽马" (Gamma): Rinascita was the first large landmass added since Huanglong, and the team made targeted iterations on models, materials, lighting, environment and weather. The original is reportedly an official "特别对谈——关卡篇" (Special Dialogue: Level Design). (snippet) — [Baidu Baike: 黎那汐塔](https://baike.baidu.com/item/%E9%BB%8E%E9%82%A3%E6%B1%90%E5%A1%94/64971326)
- [Primary] Graphics rendering lead 王鑫 (Wang Xin) gave the talk "Ray tracing in Wuthering Waves: building an anime-style open world with light" at Unreal Fest Shanghai 2025 and Unreal Fest Tokyo 2025. (snippet) — [Bilibili video](https://www.bilibili.com/video/BV1hSW4zTEgQ/); [Docswell slides (JP)](https://www.docswell.com/s/EpicGamesJapan/58W89L-UE_UFT2025_KUROGAMES)
- [Primary] The pre-launch "Dev Talk – Prelude EP.3: Art Design" was presented by an unnamed 美术策划 (art planner). It covered the overall art style, the inspiration behind scenes and props, and boss-fight art. The TapTap post was last modified 2023-01-10, and its body text was not accessible. — [TapTap](https://www.taptap.cn/moment/355298100039909641); [YouTube](https://www.youtube.com/watch?v=_Rj6VlyWX5Q)
- [Primary] Engine in 2024: UE4.26, which was stable when development began, with some UE5 features backported. The team named Lumen as the UE5 feature it most wanted, for dynamic GI under day/night and weather. — [GCORES](https://www.gcores.com/articles/181970). [Fan] Wikipedia's development section says Kuro moved to UE5 in May 2024 while its infobox still says UE4; this is unresolved. — [Wikipedia](https://en.wikipedia.org/wiki/Wuthering_Waves)
- [Press] Baidu Baike lists Pocket Gamer's 2024 award for best audio/visual achievement. (snippet) — [Baidu Baike: 鸣潮](https://baike.baidu.com/item/%E9%B8%A3%E6%BD%AE/60900055)

### Inferences
- The "post-apocalyptic but hopeful" reading comes through in mechanics and framing more than in any one Kuro sentence: "reconstruction", civilisations that "interweave", and visual rewards that restore a scene. Rinascita's restore-the-colour paintings (see Q2) follow the same pattern. A game can make a bleak world feel hopeful by letting the player visibly restore colour or life to it.
- Kuro's stated recipe is unusually concrete and fits a mobile Roblox game: decide the contrast and complementary-colour scheme up front, grade every scene with its own LUT, paint gradients instead of relying on lighting complexity, and test that silhouettes and texture density read on a phone before adding PC detail.

### Gaps
- No public source names an art director or overall art lead. Gamma's real name and Li's job title were not found.
- No official art book, concept-art release with a stated process, or colour-script material was found. No field-research (采风) trip was found for Italy, Hui-style villages or anywhere else; one search summary noted it found no such report.
- The English Unreal Engine interview returned 403, and the TapTap text of Dev Talk EP.3 was not readable. The YouTube Dev Talk could not be watched.

---

## 2. Region by region: cultural sources, palette, shapes and materials, flora, sky and weather, and contrast with neighbours

### Takeaway
Every region pairs one strong cultural register with one sci-fi twist:
- Huanglong and Jinzhou: Hui-style "Chinese light sci-fi" over post-apocalyptic ruins.
- Mt. Firmament: a loong-shaped sacred mountain.
- Black Shores: a blue-violet, star-speckled sci-fi archipelago.
- Rinascita: Venetian and Roman Renaissance, "sacred, vivid and noisy", with Echoes woven into civic life.
- Lahai-Roi: polar retro-futurism and "NASA-punk" over an underground lost world.
- Mengzhou (Xuanfang): Song-landscape painting, Suzhou gardens and Mohist machinery.

Neighbouring areas are set apart by palette temperature, landform and silhouette.

### Cited Findings

#### Version timeline (regions and areas)
- **1.0, 22 May 2024 (US) / 23 May elsewhere:** Huanglong, with Jinzhou and the surrounding wilds. — [Wikipedia](https://en.wikipedia.org/wiki/Wuthering_Waves)
- **1.1, late June 2024:** Mt. Firmament (乘霄山). — [Tencent News, 2024-12-27](https://news.qq.com/rain/a/20241227A0A11Z00); guides published June 2024: [GamerSky](https://www.gamersky.com/handbook/202406/1780608.shtml)
- **1.3 "行至海岸尽头", 29 Sep 2024:** Black Shores (黑海岸). — [GamerSky, 2024-09-22](https://www.gamersky.com/news/202409/1819805.shtml). It spans two maps: the Black Shores islands and Tethys' Deep (泰提斯之底). — [Bilibili 100% route video](https://www.bilibili.com/video/BV11ixreSEvW/)
- **1.4, mid-Nov 2024:** the last Huanglong patch before Rinascita. — [Game Rant (headline)](https://gamerant.com/wuthering-waves-1-4-last-huanglong-nation-patch-good-bad-why/); [Tencent News, 2024-11-27](https://news.qq.com/rain/a/20241127A0A5MD00)
- **2.0, 2 Jan 2025, launched together with the PS5 version:** Rinascita, with the flight module. — [Wikipedia](https://en.wikipedia.org/wiki/Wuthering_Waves)
- **2.4, 12 Jun 2025 (one source says 11 Jun):** Septimont, in south-east Rinascita. — [Game8](https://game8.co/games/Wuthering-Waves/archives/523424); [Sportskeeda 2.4](https://www.sportskeeda.com/esports/wuthering-waves-wuwa-2-4-livestream-summary-release-date-banners-events-everything-new)
- **2.6:** Sanguis Plateaus, part of the City-State of Septimont. (snippet) — [Sportskeeda 2.6](https://www.sportskeeda.com/esports/wuthering-waves-2-6-patch-notes-new-characters-area)
- **3.0, 25 Dec 2025:** Lahai-Roi (Roya Frostlands) and the Expedition Motorbike. — [Game8 3.0](https://game8.co/games/Wuthering-Waves/archives/567978); [Sportskeeda 3.0](https://www.sportskeeda.com/esports/wuthering-waves-3-0-update-patch-notes-new-characters-lahai-roi); [Wikipedia](https://en.wikipedia.org/wiki/Wuthering_Waves)
- **3.1, Feb 2026:** Lahai-Roi expanded. [Fan, low reliability; this site misdates 2.0 as April 2025] — [wutheringwavesguides](https://wutheringwavesguides.com/patches.html)
- **3.3 "Reverbs From the End of Galaxies", 30 Apr 2026:** Dimmr Plains, the deepest part of Lahai-Roi where the Keystone sits, with sub-areas Solisia Landing and Dimmr Deep. (snippet) — [Official 3.3 patch notes](https://wutheringwaves.kurogames.com/en/main/news/detail/4613); the fan site calls it "Gloomfield (4 areas)", which conflicts — [wutheringwavesguides](https://wutheringwavesguides.com/patches.html)
- **3.4, June 2026 (sources give 8 or 11 Jun):** "Somnoire: Night City", a *Cyberpunk 2077* collaboration area. (snippet) — [Game8 3.4](https://game8.co/games/Wuthering-Waves/archives/599097)
- **3.5 "Blade of Past Resounds, Lingering Dream Hymns", 10 Jul 2026, alongside the Xbox Series version:** "Mengzhou: Land of Xuanfang". — [Gematsu, 2026-06-26](https://www.gematsu.com/2026/06/wuthering-waves-version-3-5-update-blade-of-past-resounds-lingering-dream-hymns-launches-july-10-alongside-xbox-series-version). It expands Huanglong. (snippet) — [Sportskeeda 3.5](https://www.sportskeeda.com/esports/wuwa-3-5-patch-notes-wuthering-waves-new-characters-mengzhou-map-expansion-events). Sub-areas: Xuanfang Hold, Eastern Xuan Peaks, Western Fang Peaks, Southern Yuan Hills. — [wutheringwavesguides](https://wutheringwavesguides.com/patches.html)
- **3.6 "Heart of Sword, Mortal Blade Spirit", 20 Aug 2026:** Yunshuo, the "aerial state" of Xuanfang Hold (core area "Ren Realm"), plus sword-riding exploration. [Fan] — [wutheringwavesguides](https://wutheringwavesguides.com/patches.html)
- **3.7 "Prism's Illusion, Heart's Illumination", 30 Sep 2026:** the Simulacrum Nexus of Mengzhou (梦枢天罗), including the Heartscape Labyrinth (心相迷宫). Events run until 11 Nov 2026. (snippet) — [Official 3.7 patch notes](https://wutheringwaves.kurogames.com/en/main/news/detail/5571); [Sportskeeda 3.7](https://www.sportskeeda.com/esports/wuwa-3-7-patch-notes-wuthering-waves-new-characters-location-events)

#### Huanglong and Jinzhou (1.0)
- [Press] Jinzhou is mainly Hui-style (徽派) architecture: grey tiles, white walls and horse-head gables, combined with the post-apocalyptic setting. (snippet) — [Guancha, 2026-06-17](https://www.guancha.cn/economy/2026_06_17_820734.shtml). Another outlet calls Jinzhou "Jiangnan Hui-style", elegant and soft. (snippet) — [Tencent News, 2026-07-11](https://view.inews.qq.com/a/20260711A01LNR00). Media summarise the overall style as "中式轻科幻" (Chinese light sci-fi): a Hui-style main city fused with modern sci-fi high walls and skyline. (snippet) — [17173, 2025-06-03](https://news.17173.com/content/06032025/184801342.shtml)
- [Press] Jinzhou fuses "机能" (functional tech) with "国风" (Chinese style). Mountains, lakes and vegetation divide the terrain of the wilds. — [GCORES 2.0 preview, 2024-12-27](https://www.gcores.com/articles/192817)
- [Primary] Typical sights in the wilds: abandoned modern vehicles and villages flattened by Tacet Fields. — [GCORES](https://www.gcores.com/articles/181970). [Fan] Huanglong is a large landmass with a rich history and man-made contraptions such as cars and trucks. (snippet) — [Game8 Rinascita guide](https://game8.co/games/Wuthering-Waves/archives/492525)
- [Opinion] A Chinese critic calls 1.0 Huanglong a post-Lament wasteland whose style is "肃杀" (austere, bleak), with monotonous maps that were "中规中矩" (merely adequate). — [Tencent News / 游戏茶馆, 2024-12-27](https://news.qq.com/rain/a/20241227A0A11Z00)
- [Opinion] A Medium critic describes the world as mostly vast green fields with very limited verticality. (snippet) — [Medium](https://medium.com/@mizukkuro/wuthering-waves-masterclass-on-pointless-open-world-design-bd477f4ecdee). A GameFAQs reviewer found it almost alien, with remnants of human civilisation everywhere. (snippet) — [GameFAQs](https://gamefaqs.gamespot.com/ps5/447006-wuthering-waves/reviews/178370)

#### Mt. Firmament (乘霄山, 1.1)
- [Fan] Mt. Firmament is a secluded secret realm where the Sentinel Jué is said to have descended. (snippet) — [TapTap 1.1 overview](https://www.taptap.cn/moment/555885567728943519)
- [Press] Kuro tried to reproduce the form of a coiled loong (蟠龙形貌) in the mountain itself. — [Tencent News, 2024-12-27](https://news.qq.com/rain/a/20241227A0A11Z00). [Fan] The entrance is a mountain carved into a loong head. (snippet) — [Bahamut analysis](https://forum.gamer.com.tw/C.php?bsn=74934&snA=4912)
- [Opinion] One 1.1 review noted streams and droplets frozen into solid shapes that refract the scene and characters, and a clear jump in staging and camerawork. (snippet; attribution likely, not certain) — [游戏葡萄 via Sohu](https://www.sohu.com/a/790478617_204824)
- [Fan] In one puzzle the player angles a light beam so that a blue pearl appears in a distant loong's mouth, at "Panlong Cliff" (盘龙崖). (snippet) — [GamerSky guide](https://www.gamersky.com/handbook/202406/1780608.shtml)

#### Black Shores (黑海岸, 1.3)
- [Primary] Official lore: a hidden archipelago (黑石群岛) in the Solaris storm sea that cannot be reached from any land. Only those it recognises or invites can get there. It gathers elite talent working against the Lament. — [GamerSky, 2024-09-22](https://www.gamersky.com/news/202409/1819805.shtml)
- [Press] Level design: 1.3 used "场景遮罩" (scene masks) to guide players and built sci-fi pavilions. — [Tencent News, 2024-12-27](https://news.qq.com/rain/a/20241227A0A11Z00)
- [Opinion] Look: blue and purple dominate, with coral, fish and star-speckled sand and surf. Footprints and dash marks show in the sand, and the waves, clouds and deep-water sea fog were refined. There is a whale-shaped cloud easter egg. (snippet; the exact article is uncertain, possibly this one) — [Tencent News, 2025-02-21](https://news.qq.com/rain/a/20250221A084VB00)
- [Fan] Players call it the game's most beautiful scene. — [Bilibili scenery video](https://www.bilibili.com/video/BV1RN4y1M7Pb/)

#### Rinascita (2.0 to 2.8): Ragunna, Septimont, Sanguis Plateaus and others
- [Fan] Rinascita is independent city-states spread across a vast archipelago in the Stormy Sea. (snippet) — [Fandom](https://wutheringwaves.fandom.com/wiki/Rinascita). The name is Italian for "rebirth" and echoes *Rinascimento*, the Renaissance. (snippet) — [TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/Characters/WutheringWavesRinascita). [Press] Baidu Baike names Venice and Rome as prototypes. (snippet) — [Baidu Baike](https://baike.baidu.com/item/%E9%BB%8E%E9%82%A3%E6%B1%90%E5%A1%94/64971326)
- [Press] It has eight very different areas, including a lamenting tomb-isle, collapsed tower ruins, a sky-piercing tower and a city that never sleeps. The first city is Ragunna. Compared with Jinzhou, the style is "神圣、鲜艳与喧闹" (sacred, vivid and noisy). — [GCORES, 2024-12-27](https://www.gcores.com/articles/192817); eight zones also in [游戏葡萄 via Eastmoney](https://caifuhao.eastmoney.com/news/20241227214635987619410)
- [Press] Ragunna: low houses with fine ornament, tall solemn cathedral interiors, tangled canals, and arched stone bridges covered in carving. The Carnival makes the town festive. Baroque buildings, gondolas, and Echo puppets dressed as medieval buskers. — [GCORES](https://www.gcores.com/articles/192817). The city's overall design references Venice, with Baroque domes and Roman vaults. — [Tencent News, 2024-12-27](https://news.qq.com/rain/a/20241227A0A11Z00)
- [Press] An "Echo civilisation": street lamps are Echoes, lifts carry Echo engravings, and gondolas move by themselves because they are Echoes. — [GCORES](https://www.gcores.com/articles/192817). [Fan] Echoes replace Huanglong's cars and trucks, and Rinascita is an island "embraced by the sea", unlike landlocked Huanglong. (snippet) — [Game8](https://game8.co/games/Wuthering-Waves/archives/492525)
- [Press] Palette layout: each sub-area's dominant tone spreads outward from its centre, silhouettes vary, and the distant views are rich. Vegetation coverage and Echo density far exceed Huanglong's. Landmarks: a golden tree, a magic tower, a dragon and its burial ground, a broken castle, a sky temple. The tone overall is Western-European operatic and Western fantasy (the author compares it to *A Song of Ice and Fire* and *The Lord of the Rings*). — [Tencent News, 2024-12-27](https://news.qq.com/rain/a/20241227A0A11Z00)
- [Press] The wilds hold ruined castle walls, broken stained glass and statues, and European-style towns. — [GCORES](https://www.gcores.com/articles/192817)
- [Opinion] TheGamer (William Ritchie, 2025-01-11) picks the best-looking spots:
  - Ragunna: Venice-like canals and bridges, a monumental cathedral, Carnival colour.
  - Egla Town: golden-hour light on its walls, a central fountain.
  - Porto-Veno Castle (Thessaleo Fells): a "dark shroud", tall spires, detailed stonework.
  - Shores of Last Breath: a misty coast with shipwrecks and frequent rainstorms, a cool-toned contrast to the warmer areas.
  - Whisperwind Haven: an overlook of the whole region, with rainbows.
  - Averardo Bank: gold accents, vaulted atrium, polished marble.
  - Atrium of Reflections: a mist-filled valley with still pools and waterfalls.
  - Oakheart Highcourt: a fortress around a towering golden tree, compared to Elden Ring's Erdtree.
  — [TheGamer](https://www.thegamer.com/wuthering-waves-best-2-0-locations/)
- [Press/Fan] Colour as a mechanic: faded "Overflowing Palette" paintings (溢彩画) are restored by matching their colour palettes, which brings back the area's vibrancy. — [Sportskeeda (snippet)](https://www.sportskeeda.com/esports/wuthering-waves-whisperwind-haven-overflowing-palette-locations-guide); the paintings can change the scene — [Tencent News, 2024-12-27](https://news.qq.com/rain/a/20241227A0A11Z00)
- [Press] Weather used in story beats: lightning that shatters rock, gales that hold the player back, downpours that drown out the view. — [GCORES](https://www.gcores.com/articles/192817)
- [Primary/Press] The 3D scene art lead says Rinascita was the first large landmass since Huanglong and was iterated on models, materials, lighting, environment and weather. (snippet) — [Baidu Baike](https://baike.baidu.com/item/%E9%BB%8E%E9%82%A3%E6%B1%90%E5%A1%94/64971326)
- [Primary, via fan summary] Producer Solon (Bahamut GNN interview, Dec 2024): a European-style area meant to offer a fresh style, with new movement mechanics and unique cultures and landscapes. (snippet) — [X summary by Naru](https://x.com/Naruvt0/status/1872655723966189811)
- [Fan/Opinion] Septimont (2.4) is full of references to the Roman Empire and its Greek roots. (snippet) — [TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/Characters/WutheringWavesRinascita); location — [Sportskeeda](https://www.sportskeeda.com/esports/how-reach-septimont-wuthering-waves-wuwa)
- [Opinion] RPGFan: Rinascita is slightly narrower than Jinzhou but has more verticality. (snippet) — [RPGFan](https://www.rpgfan.com/review/wuthering-waves/)
- [Press] Story illustrations in Rinascita and Lahai-Roi look like printmaking. Mengzhou's use an aged handscroll style instead. — [Tencent News / 游戏茶馆, 2026-07-11](https://news.qq.com/rain/a/20260710A097SS00)

#### Lahai-Roi and the Roya Frostlands (3.0 to 3.3)
- [Fan] Lahai-Roi lies at one of Solaris-3's poles, beneath the Roya Frostlands, with advanced technology hidden under the ice. Players reach it through the Chapter 3 Prologue "When the Unknown Thrums". (snippet) — [Fandom](https://wutheringwaves.fandom.com/wiki/Lahai-Roi); [Game8 Roya Frostlands map](https://game8.co/games/Wuthering-Waves/archives/556889). Wikipedia calls it an underground tribal nation with the Exostrider mechanoid. — [Wikipedia](https://en.wikipedia.org/wiki/Wuthering_Waves)
- [Press] 游戏葡萄 (2025-12-25) on the style:
  - Overall: "retro-futurism plus underground fantasy", a "retro sci-fi renaissance", replacing 2.0's Western-fantasy romance.
  - Open world: an underground lost world of towering exotic plants, bioluminescent creatures, and spiral and crystal geology.
  - Interiors: 1980s retro-future, with low-res screens, chunky physical buttons, and Memphis-style colour (pastel blue-pink, purple-orange gradients).
  - Creatures: mechanical-biological hybrids (machine deer, cattle, bees, manta rays, sandworms).
  - References: *Evangelion* (a giant corpse-mountain "Badr", a Longinus-like spear, a pilot academy), a space elevator, Liu Cixin's *Ball Lightning*, and a *Dune*-style boss.
  - Ecology and theme: built on a "whale-fall" idea; with no god protecting the land, humans must recover lost technology.
  — [Sohu](https://www.sohu.com/a/969360483_204824)
- [Press] At a 3.0 offline trial, GCORES summed it up as "retro-futurism" plus "NASA-punk". It noted a vast polar wilderness, huge craters and space-age facilities, a beauty that comes from coldness, and a theme of humans using technology against nature rather than stories of gods. (snippet) — [GCORES, 3.0 trial](https://www.gcores.com/articles/208386)
- [Opinion] CGMagazine (Brendan Frye, 2025-12-21, work-in-progress demo) praised "strong lighting effects and textures". Startorch Academy felt "convincingly alive". — [CGMagazine](https://www.cgmagonline.com/articles/previews/wuthering-waves-3-0-hands-on/)
- [Primary] Dimmr Plains (3.3) is the subterranean space at the bottom of Lahai-Roi where the Keystone resides. (snippet) — [Official 3.3 patch notes](https://wutheringwaves.kurogames.com/en/main/news/detail/4613)

#### Somnoire: Night City (3.4, collaboration)
- [Fan] A *Cyberpunk 2077* crossover area that rebuilds Night City landmarks such as the Cherry Blossom Market and Arasaka HQ inside Solaris-3, with Adam Smasher as a world boss. Partly leak-based. (snippet) — [Game8 3.4](https://game8.co/games/Wuthering-Waves/archives/599097); [Joytify 3.3 map overview](https://www.joytify.com/blog/en-us/rpg-others/wuthering-waves/rpg-wuthering-waves-3-3-new-map/)

#### Mengzhou: Xuanfang, Yunshuo and the Simulacrum Nexus (3.5 to 3.7)
- [Opinion/Fan] Xuanfang City is a floating mechanism city in cloud and mist, one of Huanglong's main cities, inspired by Mohist mechanics and pre-Qin craft culture. (snippet) — [TapTap player post](https://www.taptap.cn/moment/855948767667424494)
- [Press] Tencent News / 游戏茶馆 (二弦, 2026-07-11):
  - Landscape: Zhangjiajie-like peak forests in the manner of Fan Kuan's *Travelers Among Mountains and Streams*. Mist works like the blank paper of an ink painting (虚实相生, solid and void producing each other), giving "咫尺千里" (a thousand li in a foot of space).
  - City: double-eaved pavilions with pyramidal roofs, lattice windows that throw dappled light, waterside terraces with reflections, ice-crack lattice, stacked rockery and wind-swept branches, following the Suzhou-garden ideal of "幽、雅、闲、静" (secluded, elegant, leisurely, still).
  - Interiors: bamboo-strip screens showing ink bamboo, inlaid wooden cabinets, porcelain, and square palace lanterns giving warm yellow light.
  - Centrepiece: a domed armillary-sphere device of gilded rings with seal script around a Big-Dipper light, expressing "round heaven, square earth" in a sci-fi way.
  - Palette: warm wood, porcelain, bamboo and paper; gilded wood against crimson and orange maples; ink-green bamboo; warm yellow light; white mist.
  - Echo enemies draw on porcelain, bronzes and pavilions.
  — [Tencent News](https://news.qq.com/rain/a/20260710A097SS00)
- [Press] Xuanfang deliberately breaks from Jinzhou's soft Jiangnan Hui-style elegance and leans toward a mix of mechanism craft and landscape. (snippet) — [Tencent News, 2026-07-11, "再蜕变"](https://view.inews.qq.com/a/20260711A01LNR00). Guancha's headline sums up 3.5 as "木鸢、机关术、写意水墨" (wooden kites, mechanism craft, freehand ink-wash). — [Guancha, 2026-06-17](https://www.guancha.cn/economy/2026_06_17_820734.shtml)
- [Opinion] An architect's video argues Xuanfang uses the Chinese-garden principle 移步易景 (the view changes with every step). (snippet) — [Bilibili](https://www.bilibili.com/video/BV1mgNj6MEYV/); also [Bilibili architect comparison](https://www.bilibili.com/video/BV1Z9786bER8/)
- [Opinion] Players praise the art of the 3.7 Simulacrum Nexus (梦枢天罗) and the fair light-and-shadow puzzles of the Heartscape Labyrinth. (snippet) — [TapTap reviews](https://www.taptap.cn/app/234280/review?page=5)

#### Visual references (URLs only, not copied)
- Official 1.3 Black Shores key visual: [GamerSky](https://www.gamersky.com/news/202409/1819805.shtml)
- Rinascita landscape photo set by a player: [Bahamut](https://forum.gamer.com.tw/C.php?bsn=74934&snA=8017)
- 1.0 4K max-settings scenery: [Bilibili](https://www.bilibili.com/video/BV1ju4m137o7/)
- Version 3.3 Geographic Preview: [YouTube](https://www.youtube.com/watch?v=3iLx189P7dQ)
- Xuanfang scene analysis: [YouTube](https://www.youtube.com/watch?v=KirURG1iSXY)
- Early concept-art compilation (fan): [YouTube](https://www.youtube.com/watch?v=zuRuNYotqOA)
- Interactive maps: [Rinascita](https://game8.co/games/Wuthering-Waves/archives/492525), [Ragunna](https://game8.co/games/Wuthering-Waves/archives/486210), [Septimont](https://game8.co/games/Wuthering-Waves/archives/523424), [Roya Frostlands](https://game8.co/games/Wuthering-Waves/archives/556889), [Lahai-Roi](https://game8.co/games/Wuthering-Waves/archives/614000)
- Official announcements: [3.5](https://wutheringwaves.kurogames.com/en/main/news/detail/4936), [3.3](https://wutheringwaves.kurogames.com/en/main/news/detail/4613), [3.7](https://wutheringwaves.kurogames.com/en/main/news/detail/5571); 2.0 event page: [WeGame](https://www.wegame.com.cn/act/wegame/mingchao20250102/)

### Inferences
- The neighbouring regions differ on three axes at once:
  - Landform: inland mountains and lakes (Huanglong), sea archipelago (Rinascita), polar ice over an underground world (Lahai-Roi), floating peaks in mist (Xuanfang).
  - Palette temperature: Black Shores' blue-violet night, Rinascita's warm gold set against cool misty coasts, Lahai-Roi's cold white with pastel interiors, Mengzhou's warm wood, maple and lantern light against white mist.
  - Silhouette: horse-head gables, Baroque domes and spires, craters and space-age structures, pavilions and armillary rings.
  An underwater game could vary its biomes the same way: landform, colour temperature and a signature silhouette.
- "Each sub-area's dominant tone spreads from its centre", combined with one tall landmark per sub-area (golden tree, tower, castle), is a cheap way to make zones readable from a distance. It also maps well onto depth or biome bands under water.
- Echoes standing in for everyday machines (lamps, gondolas, lifts) is a worldbuilding move worth copying: the region's creatures become its infrastructure, so living things fill out the scene without extra props.

### Gaps
- I found no verified official palette breakdown (hex values or colour script) for any region. The palette descriptions above come from the press and players.
- No sources were found for any new areas in 1.2, 1.4 or 2.1–2.3, 2.5, 2.7 and 2.8, or for which Rinascita sub-areas arrived in which 2.x version beyond Septimont (2.4) and Sanguis Plateaus (2.6). The fan wiki blocked access (HTTP 402).
- I found no official statement naming the real-world sites behind Jinzhou, Ragunna or Septimont. "Hui-style", "Venice" and "Rome" are media readings, and the Baidu Baike Venice/Rome note may itself rest on them.
- Few details were found on Mt. Firmament's palette or on the 1.0 wilds (Desorock Highland, Dim Forest and others); the subregion list could not be verified.

---

## 3. Map layout for exploration: landmarks and sightlines, verticality, density of points of interest, traversal shaping terrain, and borders and transitions

### Takeaway
1.0 relied on stamina-free sprinting, wall-running, a grappling hook and gliding over largely horizontal, themed field maps, which critics found sparse and short on verticality. Kuro's maps then changed in steps:
- 1.1 turned a whole mountain into a landmark, and 1.3 used scene masks to guide players.
- 2.0 brought free flight, denser and more vertical "diorama" sub-areas each with its own style, boost objects, and Echoes used as transport.
- 3.0 switched to a motorbike, a road network and weather-driven systems, with less change in height.
- 3.5–3.6 returned to vertical floating peaks with garden-style "view changes with every step" layouts and sword-riding.

Regions are separate maps unlocked through the story; there are no seamless borders.

### Cited Findings
- [Primary] Landmark sites were a named development focus before launch, as was whether the routes through the world are rich and keep surprising players. — [Tencent News, 2023-04-22](https://news.qq.com/rain/a/20230422A06MMW00)
- [Primary] Field maps are themed, and finishing a map's tasks changes how it looks, to give the "I changed the world" feeling. — [GCORES](https://www.gcores.com/articles/181970). [Press] Permanent terrain changes are still present in 2.0. — [GCORES 2.0](https://www.gcores.com/articles/192817)
- [Primary] Side-scrolling 2D sections vary the pacing and stretch the parkour. Because the path is fixed and the camera locked, artists can lay out those scenes more freely; custom camera rules and faster turning offset input lag. — [GCORES](https://www.gcores.com/articles/181970)
- [Fan/Press] 1.0 traversal: wall-running and retractable grappling hooks. — [Sportskeeda (snippet)](https://sportskeeda.com/esports/wuthering-waves-vs-genshin-impact-all-similarities-differences-explored). The official listing stresses freedom from stamina limits, wall dashing and parkour, later flight and a motorbike. (snippet, store text not opened) — [Wikipedia praise for movement](https://en.wikipedia.org/wiki/Wuthering_Waves)
- [Opinion] 1.0 criticism: the world is large but empty in places, and traversal lacks the "creative verticality" of competitors. — [Egg.network (snippet)](https://www.egg.network/en/reviews/wuthering-waves). Exploration can feel like a checklist. — [Steam discussion (snippet)](https://steamcommunity.com/app/3513350/discussions/0/595144212454885452)
- [Press] 1.0's maps were "中规中矩" because Kuro lacked open-world experience and had little stock of scene assets, set dressing and map interactions. That knowledge built up through 1.1 (Mt. Firmament shaped like a coiled loong) and 1.3 (scene masks guiding players, sci-fi pavilions) and paid off in 2.0. — [Tencent News, 2024-12-27](https://news.qq.com/rain/a/20241227A0A11Z00)
- [Press] 2.0 traversal and density:
  - Flight ("翱翔") unlocks with no prerequisites, and its stamina bar grows as the player explores more of the map.
  - Boost objects counter flight's dominance: cat-paw balls keep a sprint going, and Echo gondolas and High-Sky Patrol Echoes act as "air elevators".
  - Big height differences were kept so running on the ground still gives changing scenery.
  - Points of interest: treasure sites that cluster chests, Overflowing Palettes that change the scene, Echo puzzles, an Echo gramophone that plays music.
  — [Tencent News, 2024-12-27](https://news.qq.com/rain/a/20241227A0A11Z00). Players can also grapple to the High-Sky Patrol Echoes to reach heights that were out of reach before; there are also a "bathtub dog", gondolas that carry co-op partners, and repeatable flight races. — [GCORES 2.0](https://www.gcores.com/articles/192817). A teddy-bear transformation jump also appears. — [游戏葡萄 via Eastmoney](https://caifuhao.eastmoney.com/news/20241227214635987619410)
- [Press] Map UI in 2.0: exploration, puzzle, collection, quest and domain progress were folded into map guidance, and progress shows without unlocking teleports first. — [游戏葡萄 via Eastmoney](https://caifuhao.eastmoney.com/news/20241227214635987619410)
- [Press] Borders inside Rinascita: its sub-areas stress stylistic difference from one another, where Jinzhou was split naturally by mountains, lakes and vegetation. — [GCORES 2.0](https://www.gcores.com/articles/192817)
- [Fan] The flight module was later extended to Huanglong areas, including Jinzhou and the Black Shores. (snippet) — [Wikipedia](https://en.wikipedia.org/wiki/Wuthering_Waves). Flight-route 100% guides for Mt. Firmament exist. — [Bilibili](https://www.bilibili.com/video/BV1jBoqB3EDy/)
- [Press] 3.0 changed approach: "2.0 is flight plus spectacle, 3.0 is motorbike plus road network".
  - Earlier maps were "dioramas": separate zones, distinct styles, steep height changes, photogenic composition.
  - 3.0 adds roads, unlockable zones such as stations, and areas named after the remains of Badr.
  - Real-time weather changes the map: rain raises river levels.
  - A "drive and sightsee" story segment.
  — [游戏葡萄 via Sohu, 2025-12-25](https://www.sohu.com/a/969360483_204824). CGMagazine adds race missions, speed tests, obstacle tracks, and an autopilot that produces cinematic moments. — [CGMagazine](https://www.cgmagonline.com/articles/previews/wuthering-waves-3-0-hands-on/)
- [Opinion] Chinese commentary says 3.0 cut height variation (Z-axis) to fit vehicle play, which sets its look apart from 2.0. (snippet; source among Chinese commentaries) — [Honor community essay](https://community-cn.honor.com/cngm/game/topicdetail/topicid-3705334317285377)
- [Press] In 3.5, a story climb to a high lookout doubles as a panorama of the region. One storyline stages large spectacle across wide city depth while another plays out in small courtyards and interiors, moving from the large scale to the small. — [Tencent News, 2026-07-11](https://news.qq.com/rain/a/20260710A097SS00). [Fan] 3.6 adds sword-riding exploration across Yunshuo, the aerial state. — [wutheringwavesguides](https://wutheringwavesguides.com/patches.html)
- [Primary/Fan] Region transitions are gated by story or lore. The Black Shores can only be reached by those invited. — [GamerSky](https://www.gamersky.com/news/202409/1819805.shtml). Rinascita is reached through a quest. — [Sportskeeda](https://sportskeeda.com/esports/how-get-rinascita-wuthering-waves). Lahai-Roi through the Chapter 3 Prologue. (snippet) — [Game8](https://game8.co/games/Wuthering-Waves/archives/556889)
- [Primary] Terrain tech (Unreal Fest Shanghai 2023): Kuro rebuilt UE4's landscape system because the native one carried redundant data (vertex buffers, heightmap, collision, grass) that bloated memory and stopped draw calls from being instanced. Foliage switches by distance across platforms. (snippet) — [NetEase summary of UFSH 2023](https://www.163.com/dy/article/ILS592720511L9VL.html)

### Inferences
- Each new movement tool reshaped the terrain built for it. Gliding and grappling suited 1.0's broad fields. Free flight pushed 2.0 toward tall, vertical dioramas with landmark spires and floating anchors. The motorbike pushed 3.0 toward roads and less height change. Sword-riding fits 3.6's floating peaks. For a shark that swims freely in 3D, the equivalent lesson is to build vertical structure (kelp towers, trenches, arches, wrecks) that free 3D movement can use. Flat seabed wastes free movement the way 1.0's flat fields wasted the grapple.
- 2.0 balanced free flight against grounded travel by keeping big height differences and adding boost and lift objects, so the ground still mattered. Currents, jet vents and creature "elevators" could play the same role under water.
- "Diorama" sub-areas, each with its own style and photogenic framing, give strong first impressions. Kuro and the press both say this static spectacle hit a ceiling by about 2.8, after which Kuro turned to dynamic systems (weather that changes water levels, vehicles).

### Gaps
- No published figures on point-of-interest density, map sizes or sightline rules were found. RPGFan's "slightly smaller than Jinzhou in width" is the only scale comparison.
- No first-hand Kuro level-design talk was found. The "特别对谈——关卡篇" (Special Dialogue: Level Design) was cited secondhand only.

---

## 4. Skies, time of day and sky phenomena; how lighting and colour mark danger, safety, story beats and points of interest

### Takeaway
Kuro built a stylised, art-directed sky in place of UE4's physical atmosphere: painted 2D/3D skyboxes tinted by time of day, with no volumetric clouds. The sky works as a state signal. Inside a Tacet Field the sky goes to a "silent" cloud state and an inverted sea covers it; activating the field's core makes that sky-sea converge. A special "Reverse Rain" weather turns the whole sky into hanging seawater. Later regions use weather and light for story beats (lightning, gales and rain in Rinascita; rain raising rivers in Lahai-Roi; lantern light and mist in Mengzhou) and use gold for rewards.

### Cited Findings
- [Primary] "我们没有基于 UE4 的物理大气系统来制作昼夜光照" (we did not use UE4's physical atmosphere for day/night lighting). The team built its own stylised time-of-day system whose sky colours can be adjusted in real time without precomputation. — [GameRes](https://www.gameres.com/905377.html); [GCORES](https://www.gcores.com/articles/181970)
- [Primary] They dropped volumetric clouds for a skybox-painting pipeline that joins 2D and 3D. Most skies can be tinted by time of day, and cloud drift animation adds movement. — [GameRes](https://www.gameres.com/905377.html); [GCORES](https://www.gcores.com/articles/181970)
- [Primary] In "溯回雨" (Reverse/Retracing Rain) weather the whole sky becomes inverted seawater. When the player enters a Tacet Field, the sky switches to a silent-state cloud set. When the player activates the 声弦 (sound string) at the field's centre, the sky-sea gradually gathers. This sky and weather system plugs into the open-world, combat, cutscene and quest pipelines, which keeps the look consistent and avoids duplicate work. — [GCORES](https://www.gcores.com/articles/181970); [GameRes](https://www.gameres.com/905377.html)
- [Fan] Lore: Tacet Fields are where Tacet Discords are born. They come with an inverted sea that blots out the sky and cross-shaped star scars carved into the ground. (snippet) — [Fandom (zh): 无音区](https://wutheringwaves.fandom.com/zh/wiki/%E6%97%A0%E9%9F%B3%E5%8C%BA)
- [Opinion] One player says the wild areas feel more desolate and dead, which tells them something is wrong and dangerous, and names the sea reflected in the Tacet Field sky as the key image. (snippet) — [TapTap](https://www.taptap.cn/moment/543844367559823102)
- [Primary] The team chose dynamic global illumination over baked lighting because the world has dynamic day/night and weather. (snippet; consistent with the team naming Lumen) — [GameRes](https://www.gameres.com/905377.html)
- [Primary] Gold is the reward colour: the effects for an Echo being defeated, dropping, absorbed and awakening are all gold. — [GCORES](https://www.gcores.com/articles/181970)
- [Press] Rinascita weather in story: lightning breaks rock, gales hold the player back, rain swamps the view, all in time with real-time action. — [GCORES 2.0](https://www.gcores.com/articles/192817). [Opinion] Mood by place: Egla Town's golden-hour walls, rainbows over Whisperwind Haven, the rainstorms and mist of the Shores of Last Breath (cool against Rinascita's warm areas), and Porto-Veno Castle's "dark shroud". — [TheGamer](https://www.thegamer.com/wuthering-waves-best-2-0-locations/)
- [Opinion] Black Shores: starlight-speckled surf and sand, and refined clouds and deep-sea fog. (snippet) — [Tencent News, 2025-02-21](https://news.qq.com/rain/a/20250221A084VB00)
- [Press] Lahai-Roi: real-time weather (rain raises rivers) and "flowing light and shadow" at motorbike speed. The press describes this as a move from "static diorama" to "dynamic fluid" aesthetics. — [游戏葡萄 via Sohu](https://www.sohu.com/a/969360483_204824). [Press] An earlier essay says 2.0's static "bonsai-style" spectacle had peaked and 3.0 turned to dynamic, fluid visuals. (snippet) — [Honor community](https://community-cn.honor.com/cngm/game/topicdetail/topicid-3705334317285377)
- [Press] Mengzhou lighting: square palace lanterns give warm yellow light, lattice windows throw dappled light on the floor, terraces reflect in the water, and mist is used as blank space. — [Tencent News, 2026-07-11](https://news.qq.com/rain/a/20260710A097SS00)
- [Fan] Light used for puzzles: a light beam and pearl puzzle on Mt. Firmament (1.1). — [GamerSky](https://www.gamersky.com/handbook/202406/1780608.shtml). Light-and-shadow puzzles in the Heartscape Labyrinth (3.7). (snippet) — [TapTap](https://www.taptap.cn/app/234280/review?page=5)
- [Primary] Mobile lighting budget: mobile uses deferred shading so it can have SSR and GTAO. One-pass deferred saves about 1.5 GB/s of bandwidth at 60 fps, cutting heat and power. SSR runs at medium on most devices and GTAO at high. — [GCORES](https://www.gcores.com/articles/181970)
- [Primary] PC lighting later: hardware ray tracing in the toon pipeline (reflections, global illumination, shadows), prototyped on UE 4.26 using ReSTIR-style methods. Distant, silhouette and moving pixels still showed noise. (snippet) — [Bilibili UFSH 2025](https://www.bilibili.com/video/BV1hSW4zTEgQ/); [Docswell](https://www.docswell.com/s/EpicGamesJapan/58W89L-UE_UFT2025_KUROGAMES); [notes](https://wlxklyh.site/uf2025-shanghai/rendering/wuthering-waves-raytracing/)
- [Primary] Distance rendering for trees. PC and console use mesh cards up close, billboards at mid range and imposters far away. Mobile uses billboards up close and imposters at mid and far range. Billboards cost about 30–40% of the card polygons. Billboard shadows face the light rather than the camera, which stops them rotating when the camera turns. Imposters stream slices in and out and batch through a TextureArray. — [GCORES](https://www.gcores.com/articles/181970)

### Inferences
- A painted skybox tinted by time of day, with no volumetric clouds, is a cheap, art-directed solution that suits a Roblox phone budget. For an underwater game, the "sky" is the water surface and the fog colour. Kuro's Tacet Field trick of switching the sky to a silent state in a danger zone, then making it converge when the player clears it, translates directly: tint the fog and light shafts toward an alarm colour near a hazard and restore them when the hazard is cleared.
- The inverted-sea sky is already an underwater image. It shows that a single surreal image can carry a whole world's sense of threat.
- Gold for rewards, warm interior light for safety and culture, cool mist and rain for melancholy or danger: the colour signals are consistent across regions, and the press consistently picks out their places in its praise.

### Gaps
- No explicit Kuro statement was found defining colour codes for danger, safety or points of interest. The mapping above is partly inference.
- No detail was found on Lahai-Roi's sky (aurora or polar night) or on any big sky structure such as a moon or ring. No source was found on whether Huanglong's lighting was overhauled after 2.0.

---

## 5. How the art direction changed from 1.0 to Rinascita and later, and what Kuro said about why

### Takeaway
At 1.0 (May 2024) the world was a Chinese-sci-fi post-apocalypse that critics called bleak, monotonous, "stock sci-fi" or barren in places. Kuro and the press put the shortfall down to inexperience, then built up skills through 1.1 and 1.3. Rinascita (2.0, January 2025) was the first new large landmass: iterated models, materials, lighting and weather, denser plants and Echoes, sub-areas with distinct palettes, flight, and a vivid Western-fantasy look that was widely praised. 3.0 (December 2025) traded static spectacle for dynamic systems in a retro-futurist pole. 3.5–3.7 (2026) went back to Huanglong with a more refined "guofeng" in Mengzhou.

### Cited Findings
- [Opinion] 1.0 critiques:
  - MMORPG.com (6.5/10): the world feels "built from stock sci-fi aspects". (snippet) — [MMORPG.com](https://www.mmorpg.com/reviews/wuthering-waves-review-2000131768)
  - Mobalytics: some areas feel "a bit barren", others vibrant. (snippet) — [Mobalytics](https://mobalytics.gg/blog/wuthering-waves/review/)
  - Egg.network: empty in places. (snippet) — [Egg.network](https://www.egg.network/en/reviews/wuthering-waves)
  - PlayNForge: environments can look amazing but the world is less consistent than its characters. (snippet) — [PlayNForge](https://www.playnforge.com/wuthering-waves/)
  - Chinese press: "肃杀", "单调", "中规中矩" (bleak, monotonous, merely adequate). — [Tencent News, 2024-12-27](https://news.qq.com/rain/a/20241227A0A11Z00)
- [Opinion] Counterpoint: GamingBolt says the environments may start looking typical but open up into gorgeous chasms, detailed cities and surreal structures. (snippet) — [GamingBolt](https://gamingbolt.com/wuthering-waves-review-resonance-of-fate)
- [Press] Why the change: Kuro lacked open-world experience at launch, along with stocks of scene assets, set dressing and map interactions. It improved step by step: 1.1's loong-mountain, 1.3's scene masks and sci-fi pavilions, then 2.0. Staging and camerawork improved from 1.1, with far fewer static dialogue scenes by 1.4 (Camellya). — [Tencent News, 2024-12-27](https://news.qq.com/rain/a/20241227A0A11Z00)
- [Primary] The 3D scene art lead describes Rinascita as the first large landmass since Huanglong, with targeted iteration on models, materials, lighting, environment and weather. (snippet) — [Baidu Baike](https://baike.baidu.com/item/%E9%BB%8E%E9%82%A3%E6%B1%90%E5%A1%94/64971326)
- [Primary] Producer interview with GamesRadar before 2.0. The headline is his framing: "Issues encountered during the initial launch are a genuine part of the game's history". The team would pursue higher quality in character appearance, action design and voice acting. (snippet; body truncated when fetched) — [GamesRadar](https://www.gamesradar.com/games/action-rpg/issues-encountered-during-the-initial-launch-are-a-genuine-part-of-the-games-history-wuthering-waves-producer-on-the-road-to-2-0-and-the-open-world-action-rpgs-biggest-update-yet/)
- [Primary, via fan summary] Solon: 2.0 aimed at a fresh style with new movement and unique cultures and landscapes, and makes a good entry point for new players. (snippet) — [X summary of Bahamut GNN interview](https://x.com/Naruvt0/status/1872655723966189811)
- [Press] What changed in 2.0: vegetation coverage and Echo density "far exceed" Huanglong's, each sub-area's palette spreads from its centre, there are Western-fantasy landmarks, flight, and story with almost no static dialogue scenes. — [Tencent News, 2024-12-27](https://news.qq.com/rain/a/20241227A0A11Z00). "神圣、鲜艳与喧闹" versus Jinzhou's mix of functional tech and Chinese style. — [GCORES](https://www.gcores.com/articles/192817)
- [Press] By about 2.8 static spectacle had hit a "ceiling" with diminishing returns on added detail, so 3.0 moved to "gameplay rules built on content": vehicles, roads, weather systems. The author expects 3.0's first impression to be weaker than 2.0's. — [游戏葡萄 via Sohu, 2025-12-25](https://www.sohu.com/a/969360483_204824)
- [Opinion] Some found 3.0 more restrained, "a steady pipeline" rather than a breakthrough, a little "flat". Its night scenes and building clusters were praised as "anime-level". Some players argued character designs drifted away from the early Chinese tone. (snippet; aggregated Chinese commentary) — [Honor community](https://community-cn.honor.com/cngm/game/topicdetail/topicid-3705334317285377)
- [Press] 3.5: guofeng done with both "形" (form) and "意" (meaning), "用中式的方法论，做中式的内容" (using Chinese methods to make Chinese content). — [Tencent News, 2026-07-11](https://news.qq.com/rain/a/20260710A097SS00). A follow-up piece is titled "再蜕变" (transforming again). — [Tencent News](https://view.inews.qq.com/a/20260711A01LNR00)
- [Fan] Technical milestones:
  - 2.0 launched with the PS5 version (2 Jan 2025). — [Wikipedia](https://en.wikipedia.org/wiki/Wuthering_Waves)
  - Ray tracing on PC (talks in 2025). — [Bilibili](https://www.bilibili.com/video/BV1hSW4zTEgQ/)
  - 3.5 added XeSS 3 frame generation and cut the install size. (snippet) — [Sportskeeda 3.5](https://www.sportskeeda.com/esports/wuwa-3-5-patch-notes-wuthering-waves-new-characters-mengzhou-map-expansion-events)
  - 3.6 added DLSS 4.5 and about +10 fps. [Fan, low reliability] — [wutheringwavesguides](https://wutheringwavesguides.com/patches.html)

### Inferences
- The jump from 1.0 to 2.0 was less about the engine than about art direction and density: a brighter, more saturated cultural register; a planned colour per zone; many more plants and creatures; landmarks with silhouettes you can read from far off; and story moments built around weather. These are all choices about content and colour that a low-budget engine can afford.
- Kuro's own path (flat fields, then a landmark mountain, then guidance masks, then vertical dioramas, then dynamic systems) suggests building one dense, art-directed showcase zone first and growing outward from it, instead of making a wide, sparse first region.

### Gaps
- I found no direct Kuro statement admitting that 1.0 looked "grey" or "generic". The "why" comes from media analysis and the art lead's general remark about iteration.
- I found no English-language Kuro interview explaining Rinascita's art goals in depth. The GamesRadar body did not load, and the Bahamut interview is known only through a fan summary.

---

## 6. What players, critics and artists single out as best and worst, and how it compares with Genshin Impact and Breath of the Wild

### Takeaway
Critics consistently praise the vistas, movement, Rinascita (often called the best-looking region) and 3.5's refined Chinese style. They fault 1.0's sparse, less coherent, sometimes "stock sci-fi" world, its exploration rewards (chests and repeated puzzles), and limited verticality early on. Against Genshin Impact, players credit Wuthering Waves with smoother traversal and a more "stylish and modern", somewhat more realistic look, and credit Genshin with a larger, better-integrated world. Breath of the Wild is the benchmark critics measure exploration against, usually to Wuthering Waves' disadvantage before Rinascita.

### Cited Findings
- [Fan] Aggregate scores: Metacritic iOS 73, PC 71 ("mixed or average"), PS5 76 ("generally favorable"). OpenCritic 80–82% recommend; the page gives both figures. Critics and players praised the open world and movement mechanics. — [Wikipedia](https://en.wikipedia.org/wiki/Wuthering_Waves)
- [Opinion] Best:
  - TheGamer calls Rinascita the best-looking region yet. — [TheGamer](https://www.thegamer.com/wuthering-waves-best-2-0-locations/)
  - Butwhytho: "one of the most gorgeous and varied worlds". (snippet) — [Butwhytho](https://butwhytho.net/2025/01/wuthering-waves-2-0-review-p-c/)
  - RPGFan: Rinascita is "awash with beautiful landscapes and stunning set pieces", and every new location gets its "Breath of the Wild moment". (snippet) — [RPGFan](https://www.rpgfan.com/review/wuthering-waves/)
  - Players call the Black Shores the most beautiful scene. — [Bilibili](https://www.bilibili.com/video/BV1RN4y1M7Pb/)
  - Players praise the 3.7 Simulacrum Nexus art. (snippet) — [TapTap](https://www.taptap.cn/app/234280/review?page=5)
  - Chinese press praises Xuanfang's balance of form and meaning. — [Tencent News](https://news.qq.com/rain/a/20260710A097SS00)
- [Opinion] Worst:
  - 1.0's "stock sci-fi" world, barren areas and lack of verticality. — [MMORPG.com (snippet)](https://www.mmorpg.com/reviews/wuthering-waves-review-2000131768); [Mobalytics (snippet)](https://mobalytics.gg/blog/wuthering-waves/review/); [Egg.network (snippet)](https://www.egg.network/en/reviews/wuthering-waves)
  - Art quality varies a lot from chapter to chapter. (snippet) — [Zhihu answer](https://www.zhihu.com/question/653892848/answer/1889807202354697935)
  - Low variety between map scenes and weak interactivity, judged on a pre-launch beta. (snippet) — [Zhihu, 2022](https://zhuanlan.zhihu.com/p/538863628)
  - Rinascita felt disconnected from Huanglong's story (one Steam user). (snippet) — [Steam](https://steamcommunity.com/app/3513350/discussions/0/595158831570553865/)
- [Opinion] Genshin comparison:
  - Wall-running and retractable grappling make traversal smoother than Genshin's gliding, which derives from Breath of the Wild. Both games have "very similar art styles". (snippet) — [Sportskeeda](https://sportskeeda.com/esports/wuthering-waves-vs-genshin-impact-all-similarities-differences-explored)
  - Genshin wins on size, Wuthering Waves on compact detail and fast discovery. (snippet) — [Bahomu](https://www.bahomu.com/blogs/news/genshin-vs-wuwa-open-world-comparison-detailed-analysis)
  - Forum users say Genshin is more cartoonish, with big heads on small bodies, while Wuthering Waves is a bit more realistic. Some prefer Wuthering Waves' environment design. (snippet) — [Steam thread](https://steamcommunity.com/app/3513350/discussions/0/595151065797624772/?l=english)
  - Genshin's elemental puzzles gate exploration; Wuthering Waves never forces a party change, so exploration is easy. (snippet) — [Dexerto](https://www.dexerto.com/wuthering-waves/wuthering-waves-players-convinced-one-feature-makes-it-better-than-genshin-impact-2746441/)
- [Opinion] Breath of the Wild comparison: reviewers say the game struggles to escape the shadow of its biggest inspiration and mixes typical BotW-style world content with generic quests. Its later regions (Rinascita) earn "Breath of the Wild moments". (snippet; outlets for the first two remarks not confirmed) — [RPGFan](https://www.rpgfan.com/review/wuthering-waves/)
- [Opinion] 3.0 newcomer view: lighting and textures "would not feel out of place in a premium title". — [CGMagazine](https://www.cgmagonline.com/articles/previews/wuthering-waves-3-0-hands-on/)

### Inferences
- Praise centres on places with one dominant idea, a clear palette and a landmark silhouette: Ragunna's canals and cathedral, the golden tree, the Black Shores' blue-violet starlit beach, Xuanfang's misty peaks. Criticism centres on areas that are wide and similar-looking and offer few rewards. For a phone-first underwater game, a few strongly themed, dense zones will probably earn more goodwill than a large uniform ocean.
- Wuthering Waves sits between Genshin and Breath of the Wild in style: more muted and "modern" than Genshin's saturated anime look, more systemic in movement, and far less physics-driven than BotW. The reception suggests that movement quality excuses a lot, but a world still needs reasons to explore: points of interest and landmark goals.

### Gaps
- No professional side-by-side analysis was found comparing the art direction of Wuthering Waves with Genshin Impact or BotW. The comparisons above are mostly forum and fan articles.
- No ArtStation, Weibo or Bilibili posts by named Kuro environment artists were found. NGA threads and English video essays on Wuthering Waves' world design were not reached within the search budget.
