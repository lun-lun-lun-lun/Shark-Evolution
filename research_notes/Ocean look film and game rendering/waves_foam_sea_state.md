# How real sea surfaces, waves and foam look at each scale and sea state

Compiled 2026-11-05. Extends `research_notes/Game water interaction references/real_water_motion.md` (the "2026-10-30 brief"), whose facts are not repeated unless a new number builds on them.

Units: 1 stud = 0.28 m, so 1 m = 3.57 studs, 1 m/s = 3.57 studs/s, 1 km/h ≈ 1 stud/s, 1 m² = 12.8 studs², and g = 35 studs/s². "(d)" marks a number I derived from the cited figures, not a measurement. "Read-off" means estimated by eye from a published figure. "Digest" means the fact came from a search-result summary of a paper whose full text could not be opened (`data-ww3.ifremer.fr` and `mdpi.com` refused the fetch), so check it before relying on it.

## Sea states: what each Beaufort or Douglas step looks like, and what makes a sea read as calm, moderate, rough or stormy

### Takeaway
A sea is judged by what the white does, not by wave height. Whitecaps go from none, to scattered, to frequent, to many, to extensive. Then at Force 7 the foam changes direction and lies in streaks along the wind, at Force 8–9 spray comes off the crests, and at Force 10 the whole surface turns pale. The game's 9-stud maximum sits at about Force 5–6 or the Douglas Moderate/Rough boundary, so whitecaps and short waves can carry most of the sea-state change, with streaks reserved for storms.

### Cited Findings
Heights are the NWS "probable (max)" values converted to studs (d). Visual clues are paraphrased from the [NWS visual clues table](https://www.weather.gov/media/pqr/beaufort/beaufort.pdf). Wind bands are from [Wikipedia's Beaufort table](https://en.wikipedia.org/wiki/Beaufort_scale). Coverage W is the Monahan & O'Muircheartaigh fit from the 2026-10-30 brief, evaluated at each band's middle (d).

| Force | Wind m/s | Height, studs | W (d) | What the eye sees |
|---|---|---|---|---|
| 0 | <0.3 | 0 | 0 | Mirror |
| 1 | 0.3–1.5 | <0.5 | 0 | Scale-like ripples, no foam |
| 2 | 1.6–3.3 | 0.5 (1.1) | ~0.01% | Short wavelets, glassy crests, no breaking |
| 3 | 3.4–5.4 | 2.2 (3.3) | 0.06% | Large wavelets, crests start to break, glassy foam, perhaps scattered white horses |
| 4 | 5.5–7.9 | 3.3 (5.4) | 0.25% | Small waves getting longer, fairly frequent white horses |
| 5 | 8–10.7 | 6.5 (8.7) | 0.8% | Moderate waves with a clear long form, many white horses, some spray possible |
| 6 | 10.8–13.8 | 9.8 (13) | 2% | Large waves begin, white crests extensive everywhere, probably some spray |
| 7 | 13.9–17.1 | 14 (21) | 4.4% | Sea heaps up; foam starts to be blown in streaks along the wind |
| 8 | 17.2–20.7 | 20 (27) | 9% | Longer, moderately high waves; crest edges break into spindrift; well-marked streaks |
| 9 | 20.8–24.4 | 25 (35) | 16% | High waves, dense streaks, crests topple and roll, spray may cut visibility |
| 10 | 24.5–28.4 | 32 (45) | 27% | Long overhanging crests, great patches of foam in dense streaks, sea looks whitish |
| 11 | 28.5–32.6 | 40 (57) | 44% | Sea covered in long white patches along the wind; all crest edges blown to froth |
| 12 | ≥32.7 | 49+ | n/a | Air full of foam and spray; sea completely white |

- The Beaufort scale is not exact, and its wave heights apply to open ocean, not near shore — [Wikipedia](https://en.wikipedia.org/wiki/Beaufort_scale). Tables differ somewhat: Wikipedia gives Force 5 as 2–3 m where NWS gives about 1.8 m.
- Douglas wind-sea degrees in studs (d): 0 glassy; 1 rippled 0–0.4; 2 smooth 0.4–1.8; 3 slight 1.8–4.5; 4 moderate 4.5–8.9; 5 rough 8.9–14; 6 very rough 14–21; 7 high 21–32; 8 very high 32–50; 9 phenomenal >50 — [Douglas sea scale](https://en.wikipedia.org/wiki/Douglas_sea_scale).
- Douglas swell classes in studs (d): short <357, average 357–714, long >714 wavelength; low <7, moderate 7–14, high >14 height; degree 9 means confused, with no definable length or height — [Douglas sea scale](https://en.wikipedia.org/wiki/Douglas_sea_scale).
- WMO sea state code 3700 largely adopts the Douglas wind-sea definitions, and observers estimate it by eye — [Wikipedia, Sea state](https://en.wikipedia.org/wiki/Sea_state); [NERC vocabulary](https://vocab.nerc.ac.uk/collection/P01/current/WMOCSSXX/).
- Whitecap coverage does not depend on wind alone. In North Atlantic data above 15 m/s, wind-only fits caught the trend, and did better at high wind than low, but missed variation caused by the mix of wind sea and swell. Swell crossing wind sea at 120–200° gave a chaotic sea — [Shi et al. 2025](https://doi.org/10.3389/fmars.2025.1486860).
- After a wind drop, wave heights stayed large while the wind fell, and in one case swell grew to nearly 6 m (21 studs) as wind waves shrank — [Shi et al. 2025](https://doi.org/10.3389/fmars.2025.1486860). At the North Sea Ekofisk site, Hs 2.6 m (9.3 studs) with 2 m/s wind gave limited breaking, whose largest breaker had about 4 m of crest (14 studs, read-off label in Figure 3) — [Bjørnestad et al. 2025](https://doi.org/10.1029/2025GL117684).

### Inferences
- A 9-stud swell with no wind should show almost no white. Big smooth swell and small whitecapped chop are different looks, and the second one reads as windier (d, from the Ekofisk calm case).
- Foam budget for a view of 400 × 400 studs (160,000 studs²): Force 3 about 100 studs² of white, Force 4 about 400, Force 5 about 1,300, Force 6 about 3,200, Force 7 about 7,000 (d). At Force 5 that is only a handful of patches, which is less than most game water shows.
- Glance rules: **calm** has no white, and sparkle holds together in a clean glitter path. **Moderate** has isolated white flecks that come and go, and clear long wave shapes. **Rough** has white on most big crests and the first streaks. **Stormy** has streak texture dominating and spray softening the horizon.
- Streaks that follow the wind, not the crests, are the cheapest single cue that separates "rough" from "storm".

### Gaps
- No source quantified how water colour changes step by step with sea state. Sea colour as a Beaufort cue appears in no table found.
- The Met Office photo guide's text was not retrieved, and no source gave photos with per-step whitecap counts.

## The scales of wave that combine, how they sit on each other, how gusts show, and what groups and sets look like

### Takeaway
Long waves set the shape and rhythm, while short waves set the texture and the sparkle. Short waves ride and break on the crests of long ones, and breaking pulses with wave groups about once a minute. The game's 128–256 stud waves are physically a wind sea or short swell (periods of 4.8–6.8 s), and true long swell would be 2–8 times longer.

### Cited Findings
Deep-water figures for the game's waves and for comparison (d, from c = √(gL/2π), with group speed half of c, per [Bosboom & Stive](https://geo.libretexts.org/Bookshelves/Oceanography/Coastal_Dynamics_(Bosboom_and_Stive)/03%3A_Ocean_waves/3.05%3A_Wind_wave_generation_and_dispersion/3.5.3%3A_Wave_groups)):

| Wavelength, studs | Metres | Period, s | Crest speed, studs/s | Group speed, studs/s |
|---|---|---|---|---|
| 128 | 36 | 4.8 | 27 | 13 |
| 256 | 72 | 6.8 | 38 | 19 |
| 557 | 156 | 10 | 56 | 28 |
| 1,092 | 306 | 14 | 78 | 39 |

Fully developed seas from [Wikipedia, Wind wave](https://en.wikipedia.org/wiki/Wind_wave), converted to studs (d). The "average wavelength" here works out to 2/3 of gT²/2π (d), the same mean-wavelength definition [Shi et al. 2025](https://doi.org/10.3389/fmars.2025.1486860) use, so peak wavelengths are 1.5× longer:

| Wind km/h | Fetch km | Duration h | Height, studs | Avg wavelength, studs | Period, s | Speed, studs/s |
|---|---|---|---|---|---|---|
| 19 | 19 | 2 | 1.0 | 30 | 3.0 | 10 |
| 37 | 139 | 10 | 5.4 | 121 | 5.7 | 21 |
| 56 | 518 | 23 | 15 | 273 | 8.6 | 32 |
| 74 | 1,313 | 42 | 30 | 486 | 11.4 | 43 |
| 92 | 2,627 | 69 | 53 | 758 | 14.3 | 53 |

- **Capillary ripples:** under about 1.7–2 cm long (0.06 studs), dominated by surface tension, and fading fast once the wind stops — [Wikipedia, Wind wave](https://en.wikipedia.org/wiki/Wind_wave); [Capillary wave](https://Www.Wikipedia.org/wiki/Capillary_wave). Phase speed exceeds 0.2–0.3 m/s (0.7–1.1 studs/s) — [Capillary wave](https://Www.Wikipedia.org/wiki/Capillary_wave).
- **Cat's paws:** a dark-looking patch on the water, made when a gust raises capillary waves — [AMS Glossary](https://glossary.ametsoc.org/wiki/cat-s-paw/). Sailors read that darkening to windward as a puff on its way, and the patch vanishes as quickly as it formed if the wind stops — [Boating NZ](https://www.boatingnz.co.nz/2019/10/when-cats-paws-grow-claws). The explanation for the darkness: steep ripples favour seeing into the depths over reflecting the bright horizon — [MiraCosta Oceanography](https://geo.libretexts.org/Bookshelves/Oceanography/Oceanography_101_(Miracosta)/10%3A_Waves/10.08%3A_Cat's_Paws) (digest).
- **Gusts in sun glitter:** gusts roughen the water and make the glitter pattern locally wider, and slicks do the reverse — [NOAA PSL](https://psl.noaa.gov/outreach/education/science/glitter).
- **Wind sea:** irregular, gravity-restored, outlasts the wind for a while — [Wikipedia, Wind wave](https://en.wikipedia.org/wiki/Wind_wave). Most whitecap coverage in 10–20 m/s winds came from short gravity waves with phase speeds above 1.25 m/s — [Black Sea platform study, Remote Sensing 2021](https://mdpi.com/2072-4292/13/16/3321) (digest). That speed means wavelengths of about 1 m or more, or 3.6 studs (d).
- **Swell:** has left its storm and sorted into groups of common direction and wavelength — [Wikipedia, Wind wave](https://en.wikipedia.org/wiki/Wind_wave). Swell is typically long-crested because waves travelling in other directions never reach the observer — [Taylor & Francis topic page](https://taylorandfrancis.com/knowledge/Engineering_and_technology/Chemical_engineering/Swells).
- **Stacking:** in the most energetic sea at Ekofisk (Hs > 5 m), shorter waves were seen breaking on top of longer ones, as long-wave modulation theory predicts — [Bjørnestad et al. 2025](https://doi.org/10.1029/2025GL117684). The breaking rhythm tracks the dominant wave's peak period, within an area of about one dominant crest — [Malila et al. 2022](https://research.universityofgalway.ie/en/publications/on-the-groupiness-and-intermittency-of-oceanic-whitecaps-5/).
- **Groups:** crests form at the back of a group, run forward through it, and vanish at the front, because crests move at twice the group speed in deep water. A broad spectrum makes groups less distinct, and grouping is strongest in dispersed swell — [Bosboom & Stive](https://geo.libretexts.org/Bookshelves/Oceanography/Coastal_Dynamics_(Bosboom_and_Stive)/03%3A_Ocean_waves/3.05%3A_Wind_wave_generation_and_dispersion/3.5.3%3A_Wave_groups).
- **Measured group timing:** mean group period was 62–69 s at wave periods of 7.4–7.8 s, and 51 s at 6.0 s — [Bjørnestad et al. 2025](https://doi.org/10.1029/2025GL117684). That is about 8–9 waves per group (d).
- **Sets at the beach:** groups hold anywhere from 3 to 15 or more waves, and the count looks random. Sets arrive every few minutes to every half hour or more, depending on how far the waves travelled — [NC Sea Grant](https://ncseagrant.ncsu.edu/coastwatch/sea-science-ask-a-scientist-why-do-waves-come-in-groups/) (digest).
- Near shore, minute-to-minute variation in breaker height from groups drives edge waves with periods of a few minutes and alongshore wavelengths around 1 km (3,570 studs) — [Stewart, Introduction to Physical Oceanography](https://geo.libretexts.org/Bookshelves/Oceanography/Introduction_to_Physical_Oceanography_(Stewart)/17%3A_Coastal_Processes_and_Tides/17.1%3A_Shoaling_Waves_and_Coastal_Processes).

### Inferences
- A bay cannot grow long waves itself. The fully developed 37 km/h sea needs 139 km of fetch, so long waves must arrive from outside, while local wind only adds short ones on top. Two independent layers with separate directions and strengths would match this: swell from outside, chop from local wind (d).
- For a wave train of 128–256 studs, a group of 8–9 waves is about 1,000–2,300 studs long and passes at 13–19 studs/s, so 50–120 s between peaks is a realistic pulse if the bay is big enough to see it (d).
- A crest runs forward through its group at 13–19 studs/s relative to it, so a crest grows, peaks and dies in about one group length, not forever. Fixed-amplitude Gerstner-style crests never do this. Beating two or three close wavelengths gives it for free (d).
- Cat's paws are mostly dark patches, not visible waves: they should change the normal strength and sky reflection in a soft patch that moves downwind at gust speed, and should fade in about a second when the gust stops (the timing is my estimate).

### Gaps
- No source gave cat's paw sizes or travel speeds in numbers.
- "Chop" has no agreed definition in the sources. The closest data are the short wavelets in the Force 2–4 rows and the 19 km/h row above (30 studs, 1 stud high).
- The surf-site rule of about 1.5 × period in knots for group speed is from a [kayak navigation text](https://www.bookdown.org/rbown250/sea_kayak_navigation/ground-swell.html) (digest), and it is deep-water only.

## Wave shapes: crests, troughs, steepness, swell versus wind sea, and how much of the look comes from short waves

### Takeaway
Pointed crests and flat troughs are the classic shape, but real open-sea crests are also short and broken along their length, and that matters as much. Most of the surface's tilt, and so its look, comes from waves far shorter than the game's geometric waves, so at moderate wind the normal maps must carry over half of the roughness.

### Cited Findings
- Waves are classically described as pointed at the crest and flat at the trough, which gives positive skewness — [Statistical distributions of crests and troughs](https://ogarev-online.ru/2413-5577/article/view/271080) (digest). Skewness is the up-down asymmetry and "asymmetry" is the front-back one, and front-back asymmetry of short wind waves depends on wind speed — [Zdyrski & Feddersen 2020](https://tzdyrski.physics.ucsd.edu/Documents/Zdyrski2020Wind.pdf) (digest).
- Deep-water waves are nearly sinusoidal, with a linear random sea having zero skewness. Shape changes gradually with shoaling (see the shoreline question) — [Bosboom & Stive 5.3](https://geo.libretexts.org/Bookshelves/Oceanography/Coastal_Dynamics_(Bosboom_and_Stive)/05%3A_Coastal_hydrodynamics/5.03%3A_Wave_asymmetry_and_skewness).
- For the highest wave in Black Sea coastal records, the trough-to-crest ratio ran 0.37–1.47, averaging 0.79, and the trough beat the crest about 11% of the time in the calmer records — [Black Sea study](https://cyberleninka.ru/article/n/ratio-between-trough-and-crest-of-surface-waves-in-the-coastal-zone-of-the-black-sea) (digest). So crest height is usually, but not always, greater than trough depth.
- Steepness: wind waves are often below H/L = 0.05, and the deep-water limit is 0.142 with a crest angle near 120° — [Bosboom & Stive 5.2.5](https://geo.libretexts.org/Bookshelves/Oceanography/Coastal_Dynamics_(Bosboom_and_Stive)/05%3A_Coastal_hydrodynamics/5.02%3A_Wave_transformation/5.2.5%3A_Wave_breaking). Wikipedia gives breaking at about 0.17, which conflicts — [Wind wave](https://en.wikipedia.org/wiki/Wind_wave). Fully developed seas in the table above run 0.032–0.07, steeper as they grow (d).
- Dominant-wave whitecap coverage and crest length depend very strongly on dominant wave steepness, with coverage proportional to steepness to the 6th power — [MDPI Remote Sensing paper](https://mdpi-res.com/d_attachment/remotesensing/remotesensing-13-02825/article_deploy/remotesensing-13-02825.pdf) (digest).
- Crest length: the narrower the spread of directions, the longer the crests relative to wavelength — [Longuet-Higgins 1956](https://data-ww3.ifremer.fr/BIB/Longuet-Higgins_JFM1956.pdf) (digest). The transition from short- to long-crested behaviour is sharp, at about 10 wavelengths of crest — [Gramstad & Trulsen, EGU 2007](https://meetings.copernicus.org/www.cosis.net/abstracts/EGU2007/02194/EGU2007-J-02194.pdf) (digest). Steep open-ocean waves are dominated by short crests — [Scott et al.](https://digitalcommons.uri.edu/gsofacpubs/1371) (digest).
- Who carries the slope: long gravity waves hold most of the height variance but contribute less of the slope variance. Gravity-capillary waves hold the largest share of slope, and pure capillary waves the least — [Laxague et al. 2015](https://data-ww3.ifremer.fr/BIB/Laxague_etal_JGR2015.pdf); [OS 2015-39 preprint](https://os.copernicus.org/preprints/os-2015-39) (digest; which paper said which was not pinned down).
- Cox-Munk total mean square slope is 0.003 + 5.12×10⁻³·U: 0.029 at 5 m/s, 0.054 at 10 m/s, 0.080 at 15 m/s. Along-wind is 0.0316 versus cross-wind 0.0222 at 10 m/s — [Ocean Optics Web Book](https://oceanopticsbook.info/view/surfaces/cox-munk-sea-surface-slope-statistics). Downwind slopes are more likely than upwind, because small waves lean downwind — [NOAA PSL](https://psl.noaa.gov/outreach/education/science/glitter).

### Inferences
- The game's top wave is 9/128 = 0.07 or 9/256 = 0.035 steep (d). The 128-stud case is steeper than typical wind waves, about half the breaking limit, so it should look aggressive and carry heavy whitecapping, while 256 is a comfortable swell. If "9 studs" means amplitude rather than crest-to-trough, these double, and 128 would hit the limit.
- Slope budget (d): a 9-stud wave has mean square slope (πH/L)²/2 = 0.024 at 128 studs and 0.006 at 256. At 10 m/s wind the real sea totals 0.054, so waves below geometry must supply 55–89% of the surface's slope. Below about 5 m/s wind, the 128-stud wave alone would exceed the real total, which is another reason it reads as steep.
- Use normal maps stronger along the wind than across it (variance ratio 1.4 at 10 m/s) and lean them downwind for a touch of the real skew.
- Break up long crests: at wind-sea steepness, crest length should be only a few wavelengths with gaps and offsets. Long unbroken parallel lines read as swell only, and only when spread is narrow.

### Gaps
- No field number was found for how much sharper a crest is than a trough, for typical waves, in percent.
- The swell steepness of about 1/100 commonly quoted could not be confirmed. A swell-specific buoy statistic would be needed.
- Forward tilt of the crest for open-sea wind waves was not quantified.

## Foam in detail: each kind's shape, size, spacing, direction, colour, lifetime and decay

### Takeaway
Foam comes in distinct families with different geometry and clocks: active crest foam (seconds, moving fast), residual lace (seconds to tens of seconds, sitting still in the water), wind streaks and windrows (minutes, along the wind), beach foam (hours to days), and bubble clouds under the surface (minutes, drifting away from where they formed). A convincing sea needs at least the first three.

### Cited Findings
**Active whitecaps (stage A).** They form and travel along the breaking crest, and generate bubbles that later feed stage B — [Yang & Potter 2021](https://par.nsf.gov/servlets/purl/10387934).
- In the Gulf of Mexico at 13–16 m/s wind with Hs about 2.2 m (8 studs, nearly the game's top wave), stage A lasted 1–2 s in 10 cases, 2–3 s in 9, and over 3 s in 3, out of 22 — [Yang & Potter 2021](https://par.nsf.gov/servlets/purl/10387934). A wider reported range is 0.4–5 s (digest of whitecap remote-sensing papers, exact paper not confirmed).
- Foam surface motion falls to zero about 1 s before stage A ends — [Yang & Potter 2021](https://par.nsf.gov/servlets/purl/10387934).
- Brightness alone doesn't separate the stages. The change from active to residual is continuous and subtle in visible light — [Yang & Potter 2021](https://par.nsf.gov/servlets/purl/10387934). Stage A pixels are not always brighter than stage B, and position relative to the crest, texture and shape separate them better — [Scanlon & Ward 2013](https://research.universityofgalway.ie/en/publications/oceanic-wave-breaking-coverage-separation-techniques-for-active-a/).

**Residual foam (stage B).** It lingers after breaking and moves with the surface water, while active foam outpaces it — [Yang & Potter 2021](https://par.nsf.gov/servlets/purl/10387934).
- Residual whitecaps can last tens of seconds, and stage B contributes 1.5–40 times more coverage than stage A (digest; exact paper not confirmed). The 2026-10-30 brief's figure of about 10% active agrees with the middle of that range.
- Decay is roughly exponential from the time of maximum area, and effective decay time varies by up to 4× with patch area — [Callaghan et al. 2012](https://data-ww3.ifremer.fr/BIB/Callaghan_etal_JGR2012.pdf) (digest).
- Surfactants barely change how foam grows but clearly slow its decay — [Callaghan et al. 2017](https://spiral.imperial.ac.uk/entities/publication/f5ec2a64-a0b2-42ff-8013-c5eb1ceb3ef1) (digest). Seawater whitecaps last longer than fresh water ones, and large surface bubbles in clean water last under 0.01 s to about 3 s — [arXiv 2505.04819](https://arxiv.org/html/2505.04819v2) (digest).
- Patches breathe: during decay, foam area fluctuates as passing waves' orbital motion stretches and squeezes it — [Bjørnestad et al. 2025](https://doi.org/10.1029/2025GL117684).
- One big event, on a wave almost 10 m high with an 8 s period, in 15 m/s wind: foam area rose to about 1,000–1,250 m² within about 3 s, held 750–1,000 m² to about 15 s, fell to about 500 m² at 20–25 s and under 100 m² by about 40 s with rebounds, and was gone by about 55 s. The patch was about 40–50 m across (140–180 studs) — read-off from Figure 1, [Bjørnestad et al. 2025](https://doi.org/10.1029/2025GL117684).
- Lab and ocean whitecaps have similar growth and decay timescales despite the ocean ones being much larger — [Callaghan et al. 2024](https://spiral.imperial.ac.uk/entities/publication/de14d9d5-97ce-48b2-b98a-70ea024589c7) (digest).

**Foam streaks along the wind.** They start at Force 7, are well-marked at Force 8, dense at Force 9, and become long white patches lying along the wind at Force 11 — [NWS](https://www.weather.gov/media/pqr/beaufort/beaufort.pdf). They point downwind regardless of where the crests point.

**Langmuir windrows.** These are lines of foam, seaweed and debris gathered at surface convergence lines between counter-rotating cells, with clear water between them — [Wikipedia, Langmuir circulation](https://en.wikipedia.org/wiki/Langmuir_circulation).
- Spacing: about 2–300 m apart (7–1,070 studs), and tight 2–10 cm bands appear just after wind onset — [Thorpe 2004](https://data-ww3.ifremer.fr/BIB/Thorpe_ARFM2004.pdf) (digest). In the Bering Sea, jellyfish rows averaged about 129 m apart, or 460 studs — [Wikipedia](https://en.wikipedia.org/wiki/Langmuir_circulation).
- Direction: 0–20° to the right of the wind in the Northern Hemisphere — [Wikipedia](https://en.wikipedia.org/wiki/Langmuir_circulation). A quasi-regular pattern of streaks roughly aligned with the wind — [Marmorino et al. 2005](https://data-ww3.ifremer.fr/BIB/Marmorino_etal_CSR2005.pdf) (digest).
- Wind range: most visible above about 3 m/s, while in strong wind breaking waves scatter the floating material and hide the pattern. Measured downwelling was 2–10 cm/s in 2–12 m/s wind (0.07–0.36 studs/s) — [Wikipedia](https://en.wikipedia.org/wiki/Langmuir_circulation).
- Spacing vs wind: in theory cells grow with wind unless a density layer caps them, but one field study found spacing depended on more than wind — [Wikipedia](https://en.wikipedia.org/wiki/Langmuir_circulation); [windrow study](https://core.ac.uk/download/36706561.pdf) (digest).
- Shallow water: in a Baltic lagoon, the most likely streak spacing was about twice the local depth — [Baltic lagoon study](https://gamtostyrimai.lt/wp-content/uploads/2022/06/101_d4fa73412dc3cb72748d1305114771cd.pdf) (digest). In about 5 m of water on the Great Bahama Bank, cells reached the seabed in 8–13 m/s winds — [Wikipedia](https://en.wikipedia.org/wiki/Langmuir_circulation).
- Floating material in windrows moves downwind faster than the mean surface flow — [Thorpe 2004](https://data-ww3.ifremer.fr/BIB/Thorpe_ARFM2004.pdf) (digest).

**Spume and spindrift.** Spume is foam or froth on the sea — [WordWeb](https://wordwebonline.com/en/SPUME). Spindrift is spray blown off cresting waves in a gale, and British mariners use it as a sign of Force 8 — [Spindrift (Wikipedia mirror)](https://ipfs.ssi.eecc.de/ipns/en.wikipedia-on-ipfs.org/wiki/Spindrift). Spray comes from wind tearing wave crests during stage A — [Yang & Potter 2021](https://par.nsf.gov/servlets/purl/10387934).

**Sea foam on beaches.** Churning, especially in surf, whips up dissolved organic matter, often from offshore algal blooms, into foam. Transient foams last seconds, while metastable foams last hours to days. Waves push it into the intertidal zone, where it can stay after the tide falls, and strong onshore wind blows it inland. Reported accumulations: drifts about 1 m high (3.6 studs) and over 2 m thick (7 studs) — [Wikipedia, Sea foam](https://en.wikipedia.org/wiki/Sea_foam).

**Bubble plumes under the surface.** Two layers, from the same stereo-and-sonar study — [Bjørnestad et al. 2025](https://doi.org/10.1029/2025GL117684):
- **Active layer:** relatively large bubbles injected by breakers, directly below surface whitecaps, typically about 1.5–2 m deep and up to about 3 m (5–11 studs), short-lived.
- **Deep plumes:** radius about 10 µm, visible on sonar for over 50 wave periods (about 5 min). Plume depth reached 13–15 m (46–55 studs) at 15 m/s wind and Hs 6 m, but only 3.4 m (12 studs) at 2 m/s and Hs 2.6 m. Plumes lasted 24–30 s on average in the windy case and 9 s in the calm case.
- **They don't sit under the whitecaps:** deep plumes were offset from whitecaps in space and time, and they drifted with the current at 0.09–0.2 m/s (0.3–0.7 studs/s), for example 35 m in 3 min. Rise speed is about 1 cm/s (about 0.04 studs/s).
- Other reports: mean cloud depth is near 4× Hs and up to about 6× — [arXiv physics/0006060](https://arxiv.org/pdf/physics/0006060) (digest). Deep plumes form mostly at Langmuir convergences, while a 1–2 m layer is fed by breaking — [NOAA repository](https://repository.library.noaa.gov/view/noaa/48979/noaa_48979_DS1.pdf) (digest). Depth runs about 0.04–0.2 of the dominant breaking wavelength as wind-to-wave speed ratio goes from 0.6 to 2 — [Thorpe 1992 via arXiv 1410.0418](https://arxiv.org/pdf/1410.0418) (digest).

**Rip foam.** Persistent foam streaks outside the surf zone outline pulses of exiting rip current — [Monterey Bay study, AGU 2014](https://agu.confex.com/agu/fm14/webprogram/Paper30120.html) (digest).

**Colour and structure (tutorials, weak sources).** Painting guides describe foam as lace rather than clouds, and tinted by the sky rather than pure white — [eHow](https://ehow.com/how_8162410_paint-sea-foam-acrylics.html); [Inside Art](https://streamlinepublishing.com/inside-art/making-waves/) (digest; several pages returned were low quality). Lace is visible in the sea photos of [Yang & Potter 2021](https://par.nsf.gov/servlets/purl/10387934), Figures 3 and 5.

### Inferences
Summary for the game, from the above. Numbers are scaled from the findings (d); shapes, and any lifetime without a finding above (streaks, for example), are my estimates:

| Kind | Shape | Size, studs | Direction | Lifetime | Moves |
|---|---|---|---|---|---|
| Active | Dense, on the crest's front | 5–40 along crest, rarely 150 | Along crest | 1–3 s | With the crest, then slowing |
| Residual | Lace with holes, trailing behind | 15–45 across | Formless, stretched by flow | 5–30 s, rarely 55 s | Only with water |
| Streaks | Long thin lines | Length many waves; spacing unknown | Downwind | Tens of seconds or more | Slowly downwind |
| Windrows | Long, near-parallel, soft lines | Spacing 7–1,070; lagoon about 2× depth | 0–20° off wind | Minutes | Slowly drifting |
| Beach foam | Lumps and rafts at the tide line | Up to 3–7 thick when extreme | Follows shore | Hours to days | Rolled by wind |
| Bubbles, shallow | Bright milky cloud | 5–11 deep | Under the break | Seconds | Follows the break |
| Bubbles, deep | Faint pale columns or blobs | 12–55 deep | Offset from whitecaps | Up to minutes | 0.3–0.7 studs/s drift |

- Sizes: the Ekofisk big breaker's patch was about 4–5× wave height across, so a breaker on a 9-stud wave would make a patch of 36–45 studs (d). That matches Froude scaling, which would also halve the time, so rare top-wave patches on 9-stud waves could last up to 25–30 s (d). Typical patches are smaller: in the Hs 2.2 m Gulf data, one whitecap filled a roughly 16–28 m² camera view, or about 14–18 studs across (read-off).
- Since the shark spends much of its time below the surface, the bubble data is a rare chance: milky clouds right under breakers, and separate faint columns that drift off and have no whitecap above them, would both be true to life.
- Foam area should wobble as waves pass, about ±10–25% for a big patch going by the Figure 1 curve (read-off). It costs little if the foam mask samples the wave's horizontal stretch.
- Fade residual foam by eroding its holes outward, not by lowering opacity alone: brightness alone doesn't mark stage. This is my reading of the Scanlon & Ward result, not a direct finding.

### Gaps
- **Tide lines and convergence lines (fronts):** no dedicated source with sizes was found. From general knowledge, not verified here: long lines of foam and debris where two water masses meet, with a change in texture across them.
- **Foam streak sizes:** no measured width, length or spacing for wind-blown streaks at Force 7+ was found.
- **Propeller and animal wake foam:** not researched beyond the 2026-10-30 brief's ship-wake and flukeprint facts. The 10 µm bubble rise speed above suggests fine wake bubbles could persist for many minutes (d).
- **Y-junctions in windrows, drop sizes in spindrift, and the beach foam colour** (white versus brown) were not found. Thorpe's review likely covers Y-junctions, but it could not be opened.

## How a real whitecap forms, moves along a crest, how long it lasts, what it leaves, how much crest breaks, and how far apart they are

### Takeaway
A whitecap starts as a short stretch of steep crest, usually on a smaller wave riding a bigger crest. It runs at about the crest's speed, slows to about half within 1–3 s, stops, and leaves a stationary lace patch that the wave has already left behind. Roughly 1 in 8 dominant waves breaks, mostly clumped in the middle of groups, so activity surges about once a minute rather than sprinkling evenly.

### Cited Findings
- **Life cycle:** whitecap area climbs fast during active breaking and then decays gradually after the breaker has passed, and crest length follows the same curve — [Bjørnestad et al. 2025](https://doi.org/10.1029/2025GL117684).
- **Timing inside one event:** in two sample Gulf events, normalized area peaked at about 0.8–1.5 s after onset, with stage A ending at about 2–2.3 s — read-off from Figure 7, [Yang & Potter 2021](https://par.nsf.gov/servlets/purl/10387934). Growth takes 20–100% of decay time — [Monahan & Callaghan 2015](https://ams.confex.com/ams/95Annual/webprogram/Paper260568.html).
- **Speed:** breaker fronts start at about the speed of the underlying wave, then slow to about half that during active breaking — digest of the Λ(c) papers: [Banner et al. 2014](https://data-ww3.ifremer.fr/BIB/Banner_etal_JPO2014.pdf); [Romero 2019](https://data-ww3.ifremer.fr/BIB/Romero_GRL2019.pdf). Different measuring methods assign different speeds to the same front, so published speed distributions disagree (same digest).
- **How many break:** 10–16% of waves broke in open water off the Dutch coast, varying with wind speed, and two-thirds of breakers fell within one-third of wave groups — [Holthuijsen & Herbers 1986](https://scilit.com/publications/47495ba3a03f0e97bb85c0d50096889e) (digest).
- **Clumping:** when a group passes, total coverage is about 2–3× higher and active coverage about 5× — [Malila et al. 2022](https://research.universityofgalway.ie/en/publications/on-the-groupiness-and-intermittency-of-oceanic-whitecaps-5/). Whitecap area and breaking crest length both peak at two rhythms, the group scale of about 60 s and the wave period of about 7.5 s, and the strongest breaking sits near the centre of groups — [Bjørnestad et al. 2025](https://doi.org/10.1029/2025GL117684).
- **Clumping seen directly:** in a 9-minute record at 15 m/s wind and Hs 5.9 m, summed whitecap area swung from under about 100 m² to 500–1,000+ m² and back, with bursts about a minute apart — read-off from Figure 2, [Bjørnestad et al. 2025](https://doi.org/10.1029/2025GL117684).
- **Small breakers:** very short breakers may not trap air visibly at all. Whether these non-air-entraining micro-breakers and very small whitecaps matter is disputed, in terms of energy — [Banner & Morison, arXiv 1602.06649](https://arxiv.org/abs/1602.06649).
- **Definition:** Λ(c), breaking crest length per unit area binned by speed, is the standard measure, and its integral is total breaking crest length per area — [Kleiss & Melville 2010](https://data-ww3.ifremer.fr/BIB/Kleiss_etal_JPO2010.pdf) (digest; full numbers unavailable).

### Inferences
For the game's waves, all (d):
- **Motion:** a breaker on a 128–256 stud wave starts at 27–38 studs/s and slows to about 13–19 studs/s, covering about 20–60 studs in 1–3 s. So the bright trail it paints is about that long, then the crest leaves it behind at the full wave speed.
- **Dominant breakers:** 10–16% of crests is one every 6–10 waves. For crests about 2.5 wavelengths long, that is one per about 15–25 λ², or one every about 4–5 wavelengths: 500–640 studs for 128-stud waves and 1,000–1,280 for 256-stud ones. (The 2.5 is my assumption.)
- **All whitecaps:** at Force 5 (W 0.8%) in a 400 × 400 view, about 1,300 studs² of foam divided into patches of about 300 studs² gives about 4–5 live patches, averaging about 180 studs apart. With about 5 s of life each, that is about 1 new patch per second, clumped in groups. Most patches would be on short waves riding the crests.
- **Force 7 check:** in Bjørnestad's Figure 2 at 15 m/s, about 10–40 tracked events and about 100–300 m² typical sum over a region of order 10⁴ m² gives W about 1–3% and spacing of 16–32 m, or 56–114 studs (rough read-off, ±2×).
- **Sensitivity:** with steepness to the 6th power, a 10% steeper local wave gives about 1.8× more dominant-wave whitecaps. Steepness times group envelope makes a natural trigger: most crests stay clean, and a few spots flare up.
- **Placement:** put a whitecap on the crest's front, near a group peak, where the local crest is steepest, and let it begin at a point and spread along the crest for about a second rather than appearing at full size.

### Gaps
- **The share of crest length that breaks** could not be found as a percentage. Kleiss & Melville and Sutherland & Melville likely have Λ(c) totals, but those PDFs could not be opened.
- **Whitecap spacing vs wind** has no direct table anywhere found; the numbers above are derived.
- **Whether a whitecap travels along a crest** (sideways), and how fast, was not found. The sources describe it moving forward with the crest and spreading along it.

## The shoreline: shoaling, refraction, breakers, surf bands, swash, wet sand, rips, rocks and halos

### Takeaway
Wave period stays fixed while speed and wavelength shrink with depth, so crests bunch up, slow, bend toward the shore and steepen into sawtooth shapes. For 9-stud waves in the game, depth starts to matter around 32–64 studs, breaking begins near 11–20 studs, and beach slope picks the breaker type. A reef stops almost all of the wave energy, leaving a lagoon nearly flat.

### Cited Findings
- **Shoaling:** period is constant, and L/L₀ = c/c₀ = sin α/sin α₀ = tanh(2πd/L). Speed starts depending on depth at about a quarter of the deep-water wavelength — [Stewart](https://geo.libretexts.org/Bookshelves/Oceanography/Introduction_to_Physical_Oceanography_(Stewart)/17%3A_Coastal_Processes_and_Tides/17.1%3A_Shoaling_Waves_and_Coastal_Processes). Depth dominates below about 1/20 of wavelength — [DFO Canada](https://waves-vagues.dfo-mpo.gc.ca/Library/487-12.pdf) (digest). So for 128–256 stud waves that is 32–64 studs and 6–13 studs (d).
- **Shape on the way in:** crests become narrower and more peaked, troughs wider and flatter. Near the surf zone the front face steepens into a sawtooth, rising fast and falling slowly, since crests travel faster than troughs. Asymmetry keeps growing while skewness eventually falls — [Bosboom & Stive 5.3](https://geo.libretexts.org/Bookshelves/Oceanography/Coastal_Dynamics_(Bosboom_and_Stive)/05%3A_Coastal_hydrodynamics/5.03%3A_Wave_asymmetry_and_skewness).
- **Breaking depth:** height-to-depth ratio is about 0.6–0.8 for spilling, 0.8–1.2 for plunging, averaging 0.8. For significant height in a random sea, the limit is H_s/h about 0.4–0.5 — [Bosboom & Stive 5.2.5](https://geo.libretexts.org/Bookshelves/Oceanography/Coastal_Dynamics_(Bosboom_and_Stive)/05%3A_Coastal_hydrodynamics/5.02%3A_Wave_transformation/5.2.5%3A_Wave_breaking).
- **Breaker types:** spilling on flat beaches, breaking gradually over 6–7 wavelengths with a foam line at the crest and a thin foam sheet left behind. Plunging curls over and throws turbulence. Surging is on steep shores with long swell: little air, a very narrow breaker zone, and over half the energy reflected. Collapsing sits between plunging and surging — [Bosboom & Stive 5.2.5](https://geo.libretexts.org/Bookshelves/Oceanography/Coastal_Dynamics_(Bosboom_and_Stive)/05%3A_Coastal_hydrodynamics/5.02%3A_Wave_transformation/5.2.5%3A_Wave_breaking). A vertical wall is the extreme surging case: no white water — [Stewart](https://geo.libretexts.org/Bookshelves/Oceanography/Introduction_to_Physical_Oceanography_(Stewart)/17%3A_Coastal_Processes_and_Tides/17.1%3A_Shoaling_Waves_and_Coastal_Processes).
- **After breaking:** the wave becomes a nearly vertical turbulent wall (a bore) running up the beach. An air-water roller rides the upper water column, moving at about √(gh) — [Stewart](https://geo.libretexts.org/Bookshelves/Oceanography/Introduction_to_Physical_Oceanography_(Stewart)/17%3A_Coastal_Processes_and_Tides/17.1%3A_Shoaling_Waves_and_Coastal_Processes); [Bosboom & Stive 5.2.5](https://geo.libretexts.org/Bookshelves/Oceanography/Coastal_Dynamics_(Bosboom_and_Stive)/05%3A_Coastal_hydrodynamics/5.02%3A_Wave_transformation/5.2.5%3A_Wave_breaking).
- **Refraction:** wave energy focuses on headlands, where breakers are much larger than in bays. At La Jolla, breakers can be knee high behind a submarine canyon while waves just north are surfable — [Stewart](https://geo.libretexts.org/Bookshelves/Oceanography/Introduction_to_Physical_Oceanography_(Stewart)/17%3A_Coastal_Processes_and_Tides/17.1%3A_Shoaling_Waves_and_Coastal_Processes). So bumps on the seabed make visible bright and quiet stretches of surf.
- **Diffraction:** energy moves sideways along a crest into the sheltered lee of a headland, island or breakwater, and there can be less shelter than expected — [CoastAdapt](https://coastadapt.com.au/sites/default/files/factsheets/T3I4_Coastal_waves.pdf) (digest).
- **Rip currents:**
  - Signs: a gap in the breaking wave lines where the water looks flatter; a narrow seaward "river" of foam; water that is cloudier or muddier, looking darker or lighter by sun angle; and foam on it moving out while foam beside it moves in — [Wikipedia, Rip current](https://en.wikipedia.org/wiki/Rip_current).
  - Numbers: typically about 0.5 m/s, up to 2.5 m/s (1.8–9 studs/s). At La Jolla they lasted several minutes, recurred 1–4 times an hour, and fanned into a wedge with a radius of 200–400 m (714–1,430 studs) — [Wikipedia](https://en.wikipedia.org/wiki/Rip_current). Usually hundreds of metres apart — [Stewart](https://geo.libretexts.org/Bookshelves/Oceanography/Introduction_to_Physical_Oceanography_(Stewart)/17%3A_Coastal_Processes_and_Tides/17.1%3A_Shoaling_Waves_and_Coastal_Processes).
  - Rips usually run in channels between sandbars and beside structures such as jetties — [NWS](https://www.weather.gov/media/ohx/PDF/Weather101RipCurrents.pdf). Inside the surf zone breakers mask them, and they are easier to see beyond it — [AGU 2014 abstract](https://agu.confex.com/agu/fm14/webprogram/Paper30120.html) (digest).
- **Swash and backwash:** swash runs up the beach and backwash drains down it — [Oceanography text](https://opencontent.ccbcmd.edu/ccardona2023oceanography/?p=146). Foam is the natural tracer: researchers track foam patches between frames to measure swash flow — [WHOI](https://www2.whoi.edu/staff/elgar/wp-content/uploads/sites/153/2025/07/160.pdf) (digest). On sandy beaches the effluent line separates saturated from unsaturated sand — [ICCE paper](https://icce-ojs-tamu.tdl.org/icce/article/view/8022) (digest; attribution among results not firm). Waterline detection in beach video depends on foam, sand colour and water depth — [VLIZ paper](https://www.vliz.be/imisdocs/publications/ocrd/53455.pdf) (digest; attribution not firm).
- **Reefs:** reefs cut wave energy by 97% on average across studies, and reef crests alone by 86% — [USGS on Ferrario et al. 2014](https://www.usgs.gov/news/coral-reefs-are-critical-risk-reduction-adaptation); [EurekAlert](https://www.eurekalert.org/news-releases/625597).

### Inferences
All (d):
- **Shallow speed √(gh):** 10 studs deep is 19 studs/s, 5 studs 13, 2 studs 8. Compared to deep crest speeds of 27–38, crests visibly slow and close up: wavelength falls from 128–256 to about 90–127 at 10 studs depth, 63–90 at 5 studs, 40–57 at 2 studs. That bunching is a strong cue of shallowing, if the wave shader can reduce wavelength by depth.
- **Breakers on the game's 9-stud waves:** the biggest break at about 11 studs depth, and the sea is mostly breaking by 20 studs. A 3-stud wave breaks at about 4 studs, so sets move the break line in and out.
- **Breaker type by slope, 9-stud wave** (Iribarren thresholds in the 2026-10-30 brief):

| Beach slope | 128-stud wave ξ | 256-stud wave ξ | Type |
|---|---|---|---|
| 1:20 | 0.19 | 0.27 | Spilling |
| 1:10 | 0.38 | 0.53 | Spilling, borderline at 256 |
| 1:5 | 0.75 | 1.07 | Plunging |
| 1:2 | 1.9 | 2.7 | Plunging |
| 1:1 | 3.8 | 5.3 | Surging |

- **Surf bands on a gentle beach:** with spilling over 6–7 shoaled wavelengths of 60–100 studs, the surf zone is about 360–700 studs wide. Expect multiple parallel foam bands, one per bore, with thin foam sheets between them, and the gaps equal to the shoaled wavelength.
- **Lagoon:** 97% of energy gone is 83% of height gone, as energy goes with height squared, so 9-stud waves leave about 1.6 studs behind a reef, and crest dissipation alone leaves about 3.4 studs. Reef crest gets a stationary white break line; lagoon gets ripples and a gentle pulse.
- **Rips on a game bay:** one or two rips is realistic. A foam-free gap in the break plus a seaward foam ribbon is cheap, since it only needs a mask, and it marks channels and reef passes well.
- **Rocks:** steep smooth faces reflect rather than break (surging, little air), so a real rock gets a bright ring mainly from irregular ledges and from big sets. A constant uniform halo is not supported by the sources. Reflected waves should cross incoming ones and give a messy, choppy zone close to the rock.

### Gaps
- **Bright halo round rocks:** no source measured or described it. Only the reflection and air-entrainment physics above applies.
- **Wet-sand shine:** no source explained it directly or gave a brightness change. From general knowledge, not verified here: a water film makes sand darker and mirror-like right after backwash, and the shine fades as water sinks in.
- **Swash timing:** no uprush/backwash durations or foam line lifetimes were found. Runup asymmetry is known to relate to slope and swash period ([PUC thesis](https://repositorio-az.uc.cl/dspace/items/45db0bc2-74cf-41fa-ab03-462ebc4bcfc4)), but no values were obtained.
- **Sea-kayak practical guide** on waves near topography was blocked (403), so nothing on clapotis or rebound distance was obtained.

## What sits on the surface: sun glitter, slicks, lee ripples, and flat water behind reefs versus exposed water

### Takeaway
Glitter is a direct readout of slope. Its shape follows sun height, its size follows roughness, and it breaks where gusts or slicks change the surface. Slicks halve the slope variance or better and show up as smooth shiny lanes, so they're a cheap way to make water look real and varied.

### Cited Findings
- **Glitter geometry:** a pattern of separate glints that blend into a path at distance. The pattern is roughly elliptical, circular with overhead sun and elongated with low sun. Its angular length is about 4× the maximum wave slope for a high source, and its width-to-length ratio equals the sine of the sun's elevation. It is narrowest when elevation is twice the maximum slope. Below that, shadowing shortens it until it vanishes near the horizon — [NOAA PSL](https://psl.noaa.gov/outreach/education/science/glitter).
- **Glint behaviour:** on a smooth surface with 1 m/s wind, glints form large, slow closed loops around waves. As roughness rises, the loops shrink and change faster — [NOAA PSL](https://psl.noaa.gov/outreach/education/science/glitter). Longuet-Higgins called glint pairs that are created and annihilated "twinkles" — [Lynch et al., core.ac.uk](https://core.ac.uk/download/216940196.pdf) (digest).
- **Brightness:** radiance peaks toward the horizon, as Fresnel reflectance rises at grazing angles — [Ocean Optics Web Book](https://oceanopticsbook.info/view/surfaces/cox-munk-sea-surface-slope-statistics).
- **Non-wind effects:** water warmer than the air gave a rougher surface than wind predicted, and colder water a smoother one — [NOAA PSL](https://psl.noaa.gov/outreach/education/science/glitter). The Cox-Munk cross-wind term keeps 0.003 at zero wind, from slope not caused by local wind — [Ocean Optics Web Book](https://oceanopticsbook.info/view/surfaces/cox-munk-sea-surface-slope-statistics).
- **Slicks:** oil slicks cut mean square slope by a factor of 2–3 and removed skewness, leaving peakedness alone — [Cox & Munk 1954](https://data-ww3.ifremer.fr/BIB/Cox_Munk_JOSA1954.pdf) (digest). Films damp the smallest scales most — [Ocean Optics Web Book](https://oceanopticsbook.info/view/surfaces/cox-munk-sea-surface-slope-statistics).
- **Flukeprints** (from the 2026-10-30 brief) are the same effect in miniature: smooth ovals lasting minutes.
- **Windrow lines** also gather surfactants and debris — [Wikipedia, Langmuir circulation](https://en.wikipedia.org/wiki/Langmuir_circulation), and surfactant-driven surface stress can enlarge the cells in simulation (same page).

### Inferences
- Glitter size by wind (d, assuming maximum slope is about 2× rms): at 1 m/s, rms 5° and path length about 41°; at 5 m/s, rms 10° and about 77°; at 10 m/s, rms 13° and about 105°; at 15 m/s, rms 16° and about 126°. Width = length × sin(sun elevation), so a 20° sun gives a width of about a third of the length. A low sun gives a long narrow road on the water, and that shape is mostly fixed by sun angle.
- Slick lanes: multiply normal strength by about 0.6–0.7 (1/√2 to 1/√3 of the slope) in soft wandering bands, especially in sheltered water, along windrows, and in reef lee (d). They should catch sky as smooth bright or dark ribbons depending on view angle.
- Exposed versus sheltered: drive one "roughness" value from a shelter map (fetch from shore, reef protection), so that flat lagoon and rough reef edge can change the glitter as well as wave height.
- Low-cost sparkle: glints should wander in loops at low wind and flicker quickly at high wind rather than just scaling in number.

### Gaps
- **Ripples in the lee of objects:** no direct source found on wind shadow length behind rocks, boats or headlands, nor on how far a slick or glassy strip extends.
- **Glint lifetimes:** no numeric lifetime or flash rate was found. The Longuet-Higgins theory paper could be checked.
- **Biogenic slick looks:** size, shape and lifetime of natural slicks were not found. Figures are for added oil.
- **A closed-form path width vs wind** was not found. The width above is my derivation.

## What photographers, sailors and oceanographers say are the telling details

### Takeaway
No strong marine-photography source was found, so this list leans on oceanographic observation and sailors' tables. The details that recur are irregularity at every scale, things coming in clumps, foam left behind rather than carried along, and the darkness of a cat's paw.

### Cited Findings
- **Variation over repetition:** spacing between waves should vary to avoid stripes — tutorial guidance [Watercolour Workout](https://watercolourworkout.substack.com/p/making-waves) (digest, low-quality set). Real seas agree: only narrow-spectrum swell shows clear rhythm — [Bosboom & Stive](https://geo.libretexts.org/Bookshelves/Oceanography/Coastal_Dynamics_(Bosboom_and_Stive)/03%3A_Ocean_waves/3.05%3A_Wind_wave_generation_and_dispersion/3.5.3%3A_Wave_groups).
- **Anatomy of a breaking wave** in a 19th-century seascape analysis: dark shadow under the curl, bright foam at the forward edge, and a reflection of that foam in the water — [Inside Art](https://streamlinepublishing.com/inside-art/making-waves/) (digest, attribution not firm).
- **Lighting:** one painter finds seascapes easiest with the light from the side or behind the water — [Painting article](https://hadenwishave.blogspot.com/2022/02/how-to-paint-waves-crashing-on-rocks.html) (digest, attribution not firm; one blog's opinion).
- **Sailors:** darkened water to windward means a puff is coming — [Boating NZ](https://www.boatingnz.co.nz/2019/10/when-cats-paws-grow-claws). Spindrift marks Force 8 — [Spindrift](https://ipfs.ssi.eecc.de/ipns/en.wikipedia-on-ipfs.org/wiki/Spindrift). The sea heaping up at Force 7 and tumbling becoming heavy and shock-like at Force 10 are noted on [NWS](https://www.weather.gov/media/pqr/beaufort/beaufort.pdf).
- **Oceanographers:** short waves breaking on long ones, and activity clumped in group centres — [Bjørnestad et al. 2025](https://doi.org/10.1029/2025GL117684); [Malila et al. 2022](https://research.universityofgalway.ie/en/publications/on-the-groupiness-and-intermittency-of-oceanic-whitecaps-5/). Foam breathing with passing waves — [Bjørnestad et al. 2025](https://doi.org/10.1029/2025GL117684). Residual foam going with the water while active foam outruns it — [Yang & Potter 2021](https://par.nsf.gov/servlets/purl/10387934). Deep plumes offset from whitecaps — [Bjørnestad et al. 2025](https://doi.org/10.1029/2025GL117684).
- **Surf observers:** gaps in breaker lines and seaward foam ribbons mark rips — [Wikipedia, Rip current](https://en.wikipedia.org/wiki/Rip_current). Wave heights vary sharply along a shore with the seabed — [Stewart](https://geo.libretexts.org/Bookshelves/Oceanography/Introduction_to_Physical_Oceanography_(Stewart)/17%3A_Coastal_Processes_and_Tides/17.1%3A_Shoaling_Waves_and_Coastal_Processes).

### Inferences
A ranked checklist for the game, from what has the most effect for the least cost (my judgement):
1. **Foam falls behind the crest.** Active foam rides the crest for 1–3 s, then stops in the water while the wave moves on. Foam stuck to crests forever is the most common fake look.
2. **Keep white scarce and clumped.** Under 1% at Force 5, surging about once a minute with the wave groups, and silent between surges.
3. **Texture, not shape, shows wind.** Normal strength and glitter change first; geometry can stay the same while the sea reads rougher or calmer.
4. **Most foam is old foam.** About 90% lace, thin and holed; about 10% dense crest foam.
5. **Short, offset crests** at wind-sea states. Long unbroken lines only for narrow-direction swell.
6. **Streaks only from Force 7**, along the wind and not the crests. Use windrows at lighter wind for lazy lines on calm days.
7. **Crests that live and die.** Beat wavelengths so a crest grows and fades running through its group.
8. **Shallows change speed and spacing.** Crests bunch up, slow and bend; breaking starts at a depth of about 1.25× wave height.
9. **Breaks in the pattern at the shore.** Bright surf on points, quiet in pockets, gaps at channels, and white lines on the reef with flat water behind.
10. **Dark moving gust patches and smooth slick lanes** add cheap large-scale variety that breaks up visible tiling.
11. **Underwater, separate clouds.** Milky near the break and faint, drifting columns away from it.

Tie-in for the rebuilt whitecap system: the steepness-to-the-6th-power finding and the group clumping argue for a trigger based on local steepness times the group envelope, with foam age tracked in water rather than wave coordinates. This is a suggestion; the current system was not reviewed for this note.

### Gaps
- No credible marine photography guide with specific observations was found. Search results were mostly tutorials, and several appeared machine-reworded. Artists Network's seascape pages returned headings only.
- A published book on wave anatomy by Dave White was noted ([Search Press](https://www.searchpress.com/info.aspx?id=3101)) but not available to read.
- Photographic exposure effects (shutter speed smearing foam, and polarising filters removing sky reflection) were not researched.
