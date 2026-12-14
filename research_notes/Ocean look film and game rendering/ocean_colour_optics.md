# Why the sea looks the colours it does, and how those colours shift (2026-11-05)

These notes add colour values to the earlier reports ([Game water visuals and techniques](../../reports/Game%20water%20visuals%20and%20techniques.md), [real_water_motion](../Game%20water%20interaction%20references/real_water_motion.md)), which cover techniques and motion. Only their headings were skimmed, as asked.

**How to read the values**

- **[M]** is a measured or published number. **[F]** is a published measured value read by eye from a figure, good to about 10–20%. **[E]** is my own estimate from the model below.
- **Exposure.** "x1" means white paper in the same sun would be #FFFFFF. "x2" is one stop brighter, closer to a photo that exposes for the water. Hex values change with exposure. Hue and the luminance ratios (Y) don't, so treat those as the durable output.
- **Hue** is sRGB HSV hue in degrees (blue 240, cyan 180, green 120). It is not the Forel-Ule hue angle, which is a different scale measured in CIE xy.
- **Clipped red.** Many turquoise and teal estimates have negative linear red, meaning they lie outside sRGB. They are clipped to 00. That is a real limit of sRGB, not an error.

**The model behind [E]**

- Reflectance comes from the Lee et al. shallow-water equations, as printed in [this paper](https://ar5iv.labs.arxiv.org/html/2002.02298).
- Water absorption is the Pope and Fry table below.
- Inputs I assumed, which come from memory of standard formulae and were not re-read: pure seawater backscatter 0.5 × 0.00288 × (500/λ)^4.32, phytoplankton absorption 0.06·Chl^0.65 with an assumed two-peak shape, particle scattering 0.416·Chl^0.766, CDOM slope 0.015, mineral absorption 0.04 and backscatter 0.0075 per mg/L.
- Sand is the carbonate sand curve from Werdell and Roesler (Fig. 4F).
- Clear sky radiance is an assumed ramp: Y about 0.09 at 60° elevation up to 0.34 at the horizon, x1.
- The sun is 30° from overhead (60° elevation) unless stated. Colours are integrated with the Wyman CIE fit, under D65, to sRGB.

**How well the model fits.** I compared it with irradiance reflectance measured in Exuma, Bahamas ([Werdell and Roesler 2003](https://pace.oceansciences.org/docs/lno2003481part20557.pdf), Fig. 3), assuming Q = 4.

| Wavelength (nm) | 410 | 443 | 490 | 510 | 555 | 665 |
|---|---|---|---|---|---|---|
| Deep water, measured [F] | .072 | .079 | .045 | .023 | .008 | ~0 |
| Deep water, model [E] | .076 | .054 | .032 | .018 | .008 | .001 |
| 3.1 m carbonate sand, measured [F] | .135 | .18 | .27 | .27 | .265 | .04 |
| 3.1 m carbonate sand, model [E] | .239 | .290 | .335 | .332 | .326 | .035 |

So the model's deep water is a little less blue than measured. Its sand water is about 20–25% too bright at 490–555 nm and too bright in the violet. Read [E] colours over sand as slightly light.

## What physically sets sea colour: absorption, scattering, sky reflection and upwelling light, and how much of the view is reflected sky?

### Takeaway
Seen from above, the sea is a dark body colour (light scattered back up from inside the water, or off the bottom) plus reflected sky, weighted by Fresnel. Over deep clear water the body is so dark that reflected sky makes up about half of the green light even looking straight down, and over 85% beyond about 70° from vertical. Over bright shallow sand the body wins at almost every angle.

### Cited Findings
- Pure water absorption [M], converted from the 1/cm table to 1/m, with the e-folding length 1/a that I computed — [Pope and Fry data file](https://omlc.org/spectra/water/data/pope97.txt):

| nm | 400 | 420 | 440 | 460 | 480 | 500 | 520 | 540 | 560 | 580 | 600 | 620 | 640 | 660 | 680 | 700 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a (1/m) | .0066 | .0045 | .0064 | .0098 | .0127 | .0204 | .0409 | .0474 | .0619 | .0896 | .222 | .276 | .311 | .410 | .465 | .624 |
| 1/a (m) | 151 | 220 | 157 | 102 | 79 | 49 | 24 | 21 | 16 | 11 | 4.5 | 3.6 | 3.2 | 2.4 | 2.2 | 1.6 |

- Note the cliff between 580 and 600 nm: absorption jumps 2.5× there. This one step is why the water's hue is cyan-blue and why yellow and red go first — [Pope and Fry data file](https://omlc.org/spectra/water/data/pope97.txt).
- Red light is said to be absorbed within about 50 m and blue to penetrate up to about 200 m — [Wikipedia, Ocean color](https://en.wikipedia.org/wiki/Ocean_color). That is loose: the Pope and Fry table leaves 1% of 700 nm light at about 7 m and of 600 nm light at about 21 m in pure water.
- Water's hue is intrinsic, from selective absorption. Pure water looks slightly blue, and a lab demonstration needs a pipe of at least 1 m. A deep pool looks sky blue, the same water in a bucket only light blue — [Wikipedia, Color of water](https://en.wikipedia.org/wiki/Color_of_water).
- Without scattering, bodies of water would look black, because a few tens of metres absorb all the light. Particles send light back up, and it comes back cyan because it has passed through cyan-tinted water — [Wikipedia, Color of water](https://en.wikipedia.org/wiki/Color_of_water).
- Reflected sky adds to the colour, usually making it more azure, but it isn't the sole cause. Its share depends on sky brightness and viewing angle — [Wikipedia, Color of water](https://en.wikipedia.org/wiki/Color_of_water).
- A level surface at normal incidence transmits about 97.9% for n = 1.34, so it reflects about 2.1%. Water-side light beyond the critical angle reflects totally, and all the sky is squeezed into a cone underwater (half-angle about 48.3° by my calculation) — [Ocean Optics Book, level sea surfaces](https://www.oceanopticsbook.info/view/surfaces/level-sea-surfaces).
- ρ is defined as surface-reflected radiance over sky radiance. It is not an inherent property of the surface and depends on sky, view, sea state and sometimes wavelength — [Ocean Optics Book, surface reflectance factors](https://oceanopticsbook.info/view/remote-sensing/level-3/surface-reflectance-factors/pdf).
- With the sun 30° from overhead, wind 6 m/s, clear sky: ρ is about 0.028–0.029 and flat across wavelengths at the view that avoids glitter (40° from nadir, 135° from the sun). Looking straight down it rises from about 0.05 at 350 nm to about 0.10 at 800 nm, because sun glitter is in view [F] — [Ocean Optics Book, surface reflectance factors](https://oceanopticsbook.info/view/remote-sensing/level-3/surface-reflectance-factors/pdf).
- ρ of about 0.028 at 40° holds only below about 5 m/s under clear sky, and for overcast skies at all wind speeds — [Mobley 1999 abstract](https://data.zhenzhi.com/details/1/904731020).
- Water-leaving light is under 10% of what a satellite sees, because air adds so much. Blue light has the highest reflectance in blue water — [Wikipedia, Ocean color](https://en.wikipedia.org/wiki/Ocean_color).
- Deep water near Exuma peaks at 410–443 nm and falls about 10× by 555 nm, while deep water in Long Island Sound peaks at 555 nm [F]. The body colour's peak can sit in violet-blue or green depending on the water — [Werdell and Roesler 2003](https://pace.oceansciences.org/docs/lno2003481part20557.pdf).
- In clear water over bright sand the bottom can dominate the surface signal. In turbid temperate water the bottom can contribute under 10% — [Werdell and Roesler 2003](https://pace.oceansciences.org/docs/lno2003481part20557.pdf).

### Inferences
- **A paintable formula [E]:** `seen = (1 − ρ(view)) · Body(water, depth, bottom) + ρ(view) · Sky(elevation of the reflected ray) + glitter`.
- **Share of radiance that is reflected sky over deep clear water (Chl 0.05, flat surface, assumed sky) [E]:**

| View angle from vertical | 0° | 40° | 53° | 60° | 70° | 75° | 80° | 85° |
|---|---|---|---|---|---|---|---|---|
| At 450 nm (blue) | 20% | 23% | 33% | 43% | 64% | 76% | 86% | 94% |
| At 550 nm (green) | 48% | 52% | 64% | 73% | 87% | 92% | 96% | 98% |

- The green column is the one to notice. Deep blue water has almost no green of its own, so even looking straight down, half its green is sky. That is why the sea greys and desaturates so readily with angle.
- **Body versus reflection in brightness, Y (x1, no reflection) [E]:** deep Chl 0.05 is 0.004, Chl 3 green water 0.010, 10 mg/L sediment 0.060, sand at 20 m 0.019, 10 m 0.048, 5 m 0.089, 2 m 0.146. Reflected clear sky at 75° adds about 0.04. So reflection overwhelms deep water but only tints sand shallows.
- The sea is never bright in absolute terms. Even water over bright sand at 2 m is under 15% of white paper in the same sun, before reflection. Brochure turquoise is an exposure and saturation choice on top of this.

### Gaps
- I couldn't open Mobley's rho tables as numbers (only the plot in the PDF above), so viewing-angle shares use my assumed sky rather than a measured sky-to-sun ratio.
- [Morel et al. 2007](https://hal-ensta-paris.archives-ouvertes.fr/UPMC/hal-03504961), on the clearest natural waters, could not be read for its numbers.

## How does colour change with viewing angle, and why does the far sea look different from the near sea?

### Takeaway
The near sea shows water, the far sea shows sky. Fresnel reflectance stays near 2% until about 40° from vertical, then climbs steeply, but waves cap it: a sea at 5 m/s reflects about 36–42% at the horizon rather than 60–80%, and what it reflects is sky 13° up, not the horizon. So the far sea becomes a pale slate darker than the horizon sky, whatever the water type.

### Cited Findings
- Fresnel at normal incidence is about 2.1%, as above; grazing air-side light goes to full reflection — [Ocean Optics Book, level sea surfaces](https://www.oceanopticsbook.info/view/surfaces/level-sea-surfaces).
- Sky light reflected from a flat sea is fully polarised at Brewster's angle, about 53° — [Radiometry paper](https://www.vliz.be/imisdocs/publications/ocrd/254530.pdf) (search summary; the page wasn't pinned down exactly, but atan(1.34) = 53.3° agrees).
- Mean square slope grows linearly with wind: σ² = 0.003 + 5.12×10⁻³U, for U in m/s at mast height. Along-wind is σa² = 3.16×10⁻³U, cross-wind σc² = 0.003 + 1.92×10⁻³U — [Ocean Optics Book, Cox-Munk](https://oceanopticsbook.info/view/surfaces/cox-munk-sea-surface-slope-statistics).
- The Cox-Munk slope variance reaches (tan 16°)² at 14 m/s — [Cox and Munk 1954](https://data-ww3.ifremer.fr/BIB/Cox_Munk_JOSA1954.pdf).
- Solar beam reflectance is put at about 3% at high sun, twice that at 30° elevation and almost 10× at 10° elevation. (My flat-surface numbers below are 2.1%, 6.1% and 35%, so the 10° figure there is low, or assumes a rough sea.) — [astro-geo-gis](https://astro-geo-gis.com/?p=16638).
- Painters separate the planes: crests and flat stretches take on sky and time of day, faces angled at the viewer show the water's own colour — [ScienceInsights painting guide](https://scienceinsights.org/how-to-paint-ocean-water-waves-color-light/). This is a low-authority source, but it agrees with the facet numbers below.
- Painting advice mostly lightens the far sea. One guide puts a narrow band light in value, sometimes close to the sky near the horizon — [ScienceInsights](https://scienceinsights.org/how-to-paint-ocean-water-waves-color-light/). Another adds deeper colours toward the foreground — [Watercolor Painting](https://watercolorpainting.com/?p=2803). A third tutorial in the same search said the reverse (dark at the horizon), but I couldn't pin down which page. The view ramp below supports the majority: for deep water the far sea is lighter than the near sea but still darker than the sky above it.

### Inferences
- **Fresnel reflectance, flat surface, n = 1.34 [E, computed]:**

| Angle from vertical | 0° | 20° | 40° | 50° | 60° | 65° | 70° | 75° | 80° | 82° | 84° | 85° | 86° | 87° | 88° | 89° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ρ | .021 | .021 | .025 | .035 | .061 | .089 | .135 | .215 | .350 | .429 | .527 | .585 | .650 | .723 | .805 | .897 |

- **Rough sea: mean ρ over visible facets, and the mean sky elevation those facets reflect [E, Monte Carlo with Cox-Munk slopes]:**

| View from vertical | Flat ρ | 2 m/s | 5 m/s | 10 m/s | 15 m/s |
|---|---|---|---|---|---|
| 60° | .061 | .063 (28°) | .066 (27°) | .069 (26°) | .071 (26°) |
| 70° | .135 | .136 (19°) | .135 (19°) | .131 (20°) | .125 (21°) |
| 75° | .215 | .208 (15°) | .197 (16°) | .178 (18°) | .162 (20°) |
| 80° | .350 | .312 (12°) | .275 (14°) | .233 (17°) | .206 (19°) |
| 85° | .585 | .440 (10°) | .364 (13°) | .294 (16°) | .254 (18°) |
| 88° | .805 | .520 (10°) | .418 (13°) | .332 (16°) | .284 (19°) |

  Rms slopes used: 6.6° at 2 m/s, 9.6° at 5 m/s, 13.1° at 10 m/s, 15.8° at 15 m/s. From about 70° out, 2–20% of the reflected energy goes downward into another wave instead of to sky, which this table counts as reflected but not as sky.
- Three things an artist can use from this:
  1. Below about 60° from vertical, wind barely changes reflectance.
  2. Near the horizon, wind matters a lot: stronger wind gives a darker far sea, because facets tip toward the viewer. So glassy calm has a bright far sea and a weak horizon line. Whitecap weather has a dark, hard horizon line.
  3. The far sea never reflects the horizon sky. It reflects sky at 10–20° elevation, which is darker and bluer. That's the step at the horizon.
- **View ramp by angle from vertical, wind 5 m/s, clear sky, sun 60° up, x2 exposure [E]:**

| Water | 0° | 50° | 60° | 70° | 75° | 80° | 85° | 88° |
|---|---|---|---|---|---|---|---|---|
| Deep blue, Chl 0.05 | #031A40 | #122446 | #20304F | #374662 | #465570 | #55647F | #63738D | #6A7A95 |
| Deep, Chl 0.3 | #002236 | #0F2A3E | #1F3448 | #37485D | #46576C | #55667C | #63748B | #6A7B93 |
| Green, Chl 3 | #08302C | #153636 | #223E42 | #384F59 | #475C69 | #566979 | #637789 | #6A7D92 |
| Sand at 20 m | #003E67 | #003D67 | #00436A | #2C5176 | #3F5D80 | #506A8B | #5F7797 | #677E9D |
| Sand at 10 m | #00647C | #00607B | #00627E | #156986 | #33708E | #497997 | #5A83A0 | #6288A5 |
| Sand at 5 m | #008389 | #008089 | #00808B | #228392 | #398798 | #4C8D9F | #5C93A7 | #6496AC |
| Sand at 2 m | #659D90 | #5F9B91 | #5E9B93 | #629C99 | #679E9F | #6FA1A5 | #77A4AC | #7BA5B0 |
| Seagrass at 3 m | #0F2A35 | #18303D | #243948 | #394B5D | #47596C | #56677C | #64758B | #6A7C93 |
| Sediment 10 mg/L | #4B694B | #4D6B50 | #506D58 | #597468 | #617B75 | #6A8283 | #738A90 | #778E98 |
| Assumed sky, by elevation | 0°: #D1D9E6 | 5°: #B2C3DD | 10°: #A5B9D7 | 20°: #92A9CD | 30°: #839CC2 | 45°: #6F89B1 | 60°: #5D759D | |

- **What the ramp shows:**
  - Deep water types are distinct near and identical far: Chl 0.05, Chl 3 and seagrass all converge to about #6A7A95. Water-type colour should be masked by distance.
  - Bright shallow water barely changes with angle (#659D90 to #7BA5B0). It holds its identity right out to the horizon, so a lagoon stays visibly turquoise when seen across at a low angle. This is the most useful asymmetry here.
  - Far sea luminance is about 28% of horizon sky luminance at 5 m/s clear (Y 0.095 against 0.344, x1). So the horizon reads as a dark sea against a light sky.
- **Camera height matters more than distance.** What counts is the angle to the surface, so a low camera gets far-sea colour close up. A chase camera 20–35° above the water (55–70° from vertical) sits right on the steep part of the curve, so small pitch changes shift deep water from navy to slate.
- **Haze is not in these numbers.** Airlight would lighten distant sea further, which may add to the "light horizon" painting advice.

### Gaps
- I found no source that measures sea colour against horizon distance directly or quantifies airlight over water at bay scale. The rough-sea table is my own calculation and hasn't been checked against published effective-reflectance curves.
- Minnaert's *Light and Color in the Open Air*, which likely discusses this first-hand, could not be retrieved.

## Colour by water type: what do Forel-Ule and Jerlov say, with values?

### Takeaway
Forel-Ule gives a 21-step hue ladder from indigo to cola, whose hue angles are published and whose colours I converted to hex. Jerlov classifies clarity, and I could only get partial Kd values. Water type is mostly set by what absorbs blue (phytoplankton, CDOM) and what scatters (particles). So the dial runs from clear to green by raising blue absorption, and from dark to milky by raising scattering.

### Cited Findings
- The Forel-Ule scale runs 1 (indigo-blue) to 21 (cola brown) — [Garaba et al. 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4690980/).
- Forel's original steps are 1–11, and Ule added 12–21, the greenish-brown to dark-brown waters. It is often read against a white Secchi disk at half the Secchi depth — [Wikipedia, Forel-Ule scale](https://en.wikipedia.org/wiki/Forel%E2%80%93Ule_scale). So FU describes water over white, and is much brighter than the open sea surface.
- FU hue angles [M], attributed to Novoa et al. 2013 Table 6 — [SenCast docs](https://sencast.readthedocs.io/en/latest/processors/forelule.html). They are in the table below.
- **Jerlov:** types are defined by the diffuse attenuation of downward light, running from clearest type I to murkiest 9C — [Limnology and Oceanography Letters 2023](https://doaj.org/article/be0f17febbe743e0bf530fff20f73193). Oceanic types are I–III, with IA and IB added later; coastal types are numbered 1–9 — [Journal paper on the classification](https://czasopisma.pan.pl/Content/100045) (search summary).
- Regional, satellite-derived Kd [M] gave IA 0.035–0.040, IB 0.042–0.065, II 0.07–0.10, III 0.115–0.14, coastal 0.15–0.35 per metre. The 1% light depths were about 88, 68, 58 and 34 m for IA, IB, II and III. These come from one Gujarat coast study, so they are not the canonical Jerlov table — [IAS repository](https://repository.ias.ac.in/98963).
- Nordic Atlantic and Polar waters are typically oceanic II–III, and algal blooms shift them to coastal 1, 3 and 5 — [Nordic Seas study](https://test01.ku.dk/:obvius/pureproxy/3974268/en/publications/optical-water-types-of-the-nordic-seas-and-adjacent-areas).
- The common notion that water attenuates red faster than blue and green holds only for oceanic types — [Akkaynak and Treibitz 2017](https://openaccess.thecvf.com/content_cvpr_2017/papers/Akkaynak_What_Is_the_CVPR_2017_paper.pdf) (search abstract; full text blocked).
- Phytoplankton pigments absorb blue and red, pushing water green. CDOM absorbs blue strongly and is "dark yet relatively transparent, much like tea". Sediment scatters all colours, and heavy loads go brown and opaque "much like chocolate milk" — [Wikipedia, Ocean color](https://en.wikipedia.org/wiki/Ocean_color).
- **Red tide:** red or brown water can come from dense algae, CDOM or sediment, and isn't tied to one phytoplankton group. Light from red tides often peaks in the yellow at 570–580 nm. The red look comes from overlap of the eye's red and green cones (centred at 564 and 534 nm), not from special algal optics. Only chlorophytes and prochlorophytes lacked enough accessory pigment to form one — [Dierssen et al. 2006 abstract](https://digitalcommons.odu.edu/oeas_fac_pubs/122).
- **Black water** occurs when water absorbs strongly but contains little backscattering material — [Dierssen et al. 2006 abstract](https://digitalcommons.odu.edu/oeas_fac_pubs/122).
- In Isahaya Bay, red-tide reflectance peaked near 589 nm against about 565 nm for other water — [Journal of Oceanography](https://www.doi.org/10.1007/S10872-008-0043-Z) (search summary).
- **Glacial lakes:** bedrock ground to very fine flour stays suspended, makes the water cloudy and gives milky to vivid turquoise. The colour depends on particle size, runoff, rock composition and viewing angle — [LAWA](https://www.lawa.org.nz/learn/glossary/g/glacial-flour), [Washington Trails Association](https://www.wta.org/news/signpost/what-makes-the-vivid-colors-in-mountain-lakes). Sources give no spectrum.

### Inferences
- **Forel-Ule table.** The x,y values are from my recollection of Novoa et al. 2013, because I couldn't open the paper. As a check, every row reproduces the published hue angle: 20 of 21 match to 0.01°, FU20 to 0.05°. The hex is my conversion [E]. Chromaticity doesn't fix lightness, so two versions are given: brightest possible in sRGB, and a fixed luminance Y = 0.25.

| FU | x | y | Hue angle [M] | Max-channel hex | Y = 0.25 hex | My description |
|---|---|---|---|---|---|---|
| 1 | .191 | .167 | 229.45 | #4885FF | #4784FD | indigo-azure |
| 2 | .199 | .200 | 224.79 | #479EFF | #3D8BE2 | azure |
| 3 | .210 | .240 | 217.12 | #4ABBFF | #3890C6 | blue |
| 4 | .227 | .288 | 203.09 | #5DDEFF | #3B94AB | blue-teal |
| 5 | .246 | .335 | 178.91 | #76FFFA | #429693 | teal |
| 6 | .266 | .376 | 147.64 | #83FFD8 | #4B977F | sea green |
| 7 | .291 | .412 | 118.29 | #9AFFBA | #58966C | green |
| 8 | .315 | .440 | 99.75 | #ADFFA0 | #64955C | green |
| 9 | .337 | .462 | 88.37 | #BEFF89 | #6D944D | yellow-green |
| 10 | .363 | .476 | 78.25 | #D5FF73 | #79923F | yellow-green |
| 11 | .386 | .487 | 71.08 | #E8FF5B | #83902F | olive |
| 12 | .402 | .481 | 65.06 | #FCFF56 | #8C8E2C | olive |
| 13 | .416 | .474 | 59.56 | #FFF04E | #948B29 | mustard olive |
| 14 | .431 | .466 | 53.64 | #FFDE45 | #9D8827 | mustard |
| 15 | .446 | .458 | 47.89 | #FFCF3E | #A58524 | ochre |
| 16 | .461 | .449 | 42.18 | #FFC037 | #AE8222 | ochre |
| 17 | .475 | .441 | 37.23 | #FFB331 | #B57E20 | tan-brown |
| 18 | .489 | .433 | 32.63 | #FFA72B | #BD7B1D | tan-brown |
| 19 | .503 | .425 | 28.38 | #FF9C25 | #C4771A | orange-brown |
| 20 | .516 | .416 | 24.30 | #FF9122 | #CB7319 | orange-brown |
| 21 | .528 | .408 | 20.98 | #FF871E | #D26E17 | cola when darkened |

  The hue moves fastest between FU3 and FU8. Most of the visible difference among real seas lives in those five steps.
- **Estimated deep-water colours by water type [E].** "Sky" columns add reflected clear sky at x1.

| Water | Rrs peak (nm) | Water only x1 | x2 | x4 | Nadir with sky | 60° with sky | Hue (water) |
|---|---|---|---|---|---|---|---|
| Clearest gyre, Chl 0.02 | ≤400 | #00082D | #001041 | #001A5B | #051131 | #111B38 | 229 |
| Clear blue, Chl 0.05 | ≤400 | #000B29 | #00143C | #001F54 | #04132E | #101C35 | 224 |
| Oceanic, Chl 0.1 | ≤400 | #000E26 | #001737 | #00234F | #03142B | #0F1E33 | 218 |
| Mid, Chl 0.3 | ≤400 | #001221 | #001D31 | #002C46 | #021827 | #0E2030 | 207 |
| Temperate, Chl 1 | ≤400 | #00181C | #00252B | #00363E | #031D23 | #0F242D | 188 |
| Green, Chl 3 | 510 | #001E18 | #002D25 | #004137 | #072220 | #11282B | 168 |
| Bloom, Chl 10 | 540 | #0A2414 | #13351F | #1E4B2F | #10271D | #172C28 | 142 |
| Dense bloom, Chl 30 | 550 | #15260F | #213819 | #314F26 | #192919 | #1E2E26 | 104 |
| Cold grey-green, Chl 1.5 + 1 mg/L | 500 | #022B25 | #043E36 | #07584C | #082D2A | #133232 | 171 |
| Coastal, Chl 2 + 3 mg/L + CDOM 0.2 | 555 | #1B301D | #29452C | #3C613F | #1E3224 | #22362D | 126 |
| Sediment 10 mg/L | 560 | #344B32 | #4A6948 | #689064 | #354C36 | #374D3C | 115 |
| Sediment 50 mg/L | 580 | #625732 | #877848 | #B9A665 | #615736 | #61583C | 46 |
| Sediment 300 mg/L | 685 | #7D5A31 | #AB7C47 | #E9AB63 | #7C5A35 | #7B5B3B | 32 |
| Tannin, a(440) = 1 | 565 | #030402 | #050804 | #0A0F07 | #090D11 | #131921 | 100 |
| Blackwater, a(440) = 20 | 680 | #000000 | #010000 | #010100 | #070A10 | #121721 | n/a |
| Glacial, bb 0.01, a 0.03 | 480 | #00303C | #004555 | n/a | n/a | n/a | 192 |
| Glacial, bb 0.03, a 0.06 | 500 | #004C4F | #006A6E | n/a | n/a | n/a | 182 |
| Glacial, bb 0.05, a 0.1 | 500 | #185952 | #257B72 | n/a | n/a | n/a | 174 |
| Glacial, bb 0.1, a 0.2 | 540 | #396855 | #509076 | n/a | n/a | n/a | 155 |
| Glacial, bb 0.2, a 0.4 | 560 | #577455 | #79A076 | n/a | n/a | n/a | 116 |
| Non-absorbing fine flour, bb 0.1 | 420 | #0089AD | #00BCEC | #00FFFF | #0089AC | #0C88AB | 192 |
| Milky coccolith-like bloom, bb 0.05 | 500 | #006866 | #008F8D | #00C4C1 | #006867 | #076869 | 179 |
| Red tide, Chl 30 + pigment + bb 0.03 | 585 | #30150F | #442119 | #603126 | #311A19 | #332226 | 12 |
| Red tide, Chl 100 + pigment + bb 0.1 | 625 | #3C0C0A | #541512 | #75211D | #3C1316 | #3E1D24 | 2 |

- Two checks on these. The modelled red tide peak (585–625 nm) sits at or above the published 570–589 nm, so treat Chl 100 as the extreme. The hue flipping quickly from green to rust as pigment rises agrees with Dierssen's hinge point.
- **Tea colour needs a bottom [E].** Optically deep tannin water reads black, not brown. It only looks like tea over a pale bottom or in thin layers:

| Depth over sand | a(440) = 0.5, x2 | a(440) = 2, x2 | a(440) = 5, x2 |
|---|---|---|---|
| 0.1 m | #CAB595 | #C9AF7F | #C7A25C |
| 0.25 m | #C0B089 | #BDA15C | #B6861D |
| 0.5 m | #B0A878 | #AB8C32 | #9C6300 |
| 1 m | #959A5C | #8D6C00 | #713800 |
| 2 m | #6E8035 | #5F4200 | #3A1100 |
| 4 m | #405909 | #291900 | #0C0200 |

  So a creek mouth in the bay should show amber at the edge going to near-black in the channel.
- **Sediment hue is a load dial [E]:** low loads are olive green (hue about 115), medium khaki (about 46), and high loads chocolate (about 32). It also makes the sea far brighter than clear water: 50 mg/L is about 25× brighter than the deep blue open sea.
- **Grey-green cold seas [E]** come from three things together: moderate chlorophyll and particles (hue about 170), low sun cutting the body brightness, and pale overcast reflection adding grey.
- **Glacial [E]:** more flour makes the water brighter and less saturated and pushes the hue from cyan-blue (192) toward green (116), if the flour absorbs a little blue. Purely scattering flour would stay cyan. So milky turquoise is mid-load with some blue absorption, around bb 0.03–0.05, about #006A6E to #257B72 at x2.
- **Absorption as a dial [E].** Effective attenuation per metre in sRGB channels, from white light through 1–3 m:

| Water | R | G | B |
|---|---|---|---|
| Chl 0.05 | 0.29–0.31 | 0.054 | 0.006–0.011 |
| Chl 0.3 | 0.29–0.31 | 0.056–0.058 | 0.027–0.032 |
| Chl 2 | 0.30–0.31 | 0.066–0.068 | 0.10–0.11 |
| Chl 2 + CDOM 0.2 | 0.30–0.31 | 0.10 | 0.27 |

  Red hardly moves, because it's water itself. **The blue coefficient is the water-type dial.** Beyond this range, sRGB red goes negative, so use a ramp rather than an exponential.

### Gaps
- I couldn't get the canonical Jerlov Kd table or RGB coefficients per type. Jerlov's *Marine Optics*, [Williamson and Hollins 2023](https://doaj.org/article/be0f17febbe743e0bf530fff20f73193) and [Solonenko and Mobley 2015](https://pubmed.ncbi.nlm.nih.gov/26192839) are the primary sources.
- I found no published sRGB table for FU that I could verify. A commonly copied RGB list exists, but I couldn't confirm it, so it's left out.
- Dierssen's full text, which gives perceived-colour plots, returned 403. Only the abstract was used.
- I found no reliable measured spectrum or colour for glacial lakes or coccolithophore blooms, so those rows are model only.
- Rendering papers with coefficients, such as Premože and Ashikhmin, were not obtained.

## Colour by depth over a seabed: how fast does turquoise go to blue, and how do reef patches, sand bars, drop-offs and edges look?

### Takeaway
Over clear water and bright sand, the hue passes 166° at 2 m, 176° at 3 m, 192° at 10 m, 205° at 20 m and 216° at 50 m, while brightness halves about every 5–8 m. The bottom stays visible to about 40–50 m in clear water and only 5–8 m in turbid water. Sharp colour edges mostly come from a change of bottom material, not depth.

### Cited Findings
- Carbonate tropical sand averages 40% reflectance, with red to blue ratio (A700:A400) of 2.2. Temperate sand is 8% and 1.8, clay and silt 5% and 1.2 [M]. Tropical sand is "brighter but not whiter, despite the appearance to the eye" — [Werdell and Roesler 2003](https://pace.oceansciences.org/docs/lno2003481part20557.pdf).
- Carbonate sand curve, about 0.20 at 400 nm, 0.32 at 500, 0.42 at 600, 0.46 at 700 [F]. Turtlegrass is flat at about 2–3%, kelp 2–5%, eelgrass about 4–7% with a 550 nm hump [F]. Turtlegrass blades looked much darker to the eye than temperate eelgrass — [Werdell and Roesler 2003](https://pace.oceansciences.org/docs/lno2003481part20557.pdf).
- Shallow submerged vegetation appears dark and is often indistinguishable from deep water — [Werdell and Roesler 2003](https://pace.oceansciences.org/docs/lno2003481part20557.pdf).
- A reading guide from the same paper for clear water: bright blue to dark blue means sand deepening; bright blue to dark green means sand to turtlegrass; dark blue to dark green means deep sand to turtlegrass, likely shallowing — [Werdell and Roesler 2003](https://pace.oceansciences.org/docs/lno2003481part20557.pdf).
- Diffuse attenuation was 0.05–0.5 per metre in Exuma and 0.2–0.9 per metre in Long Island Sound. A depth of 5–8 m counts as optically shallow in turbid water, and 40–50 m in clear water for some wavelengths — [Werdell and Roesler 2003](https://pace.oceansciences.org/docs/lno2003481part20557.pdf).
- Depth where optical depth reaches 3 in Exuma: about 27 m at 410 nm, 60 m at 490, 40 m at 555, 7 m at 665 [F]. In Long Island Sound the limit was 3–8 m, best at 555 nm — [Werdell and Roesler 2003](https://pace.oceansciences.org/docs/lno2003481part20557.pdf).
- **Measured reflectance over bottoms at Exuma [F]:** just under the surface over 3.1 m carbonate sand, about .135 (410 nm), .18 (443), .27 (490–555), .04 (665). Over 3.8 m mixed turtlegrass and sand, only about .04–.08 — [Werdell and Roesler 2003](https://pace.oceansciences.org/docs/lno2003481part20557.pdf).
- **Sharp edges:** along a 25 m Exuma transect, reflectance at 443 nm stepped from about 0.065 to about 0.19 over about 3–4 m of distance with almost no depth change (5–6 m), as turtlegrass gave way to sand [F]. The paper states the step had no similar trend in depth. A mixed site was matched by a linear area mix, 55:45 grass to sand observed against 57:43 modelled — [Werdell and Roesler 2003](https://pace.oceansciences.org/docs/lno2003481part20557.pdf).
- Sand reflectance varies across the Bahamas with grain size and algal material, and fine sediment west of Andros Island is a highly reflective white mud — [Dierssen MODIS poster](https://modis.gsfc.nasa.gov/sci_team/meetings/200503/posters/ocean/dierssen.pdf) (search snippet; the page wouldn't load).
- A dataset of about 13,100 in situ spectra covers 12 reef bottom types from 400–700 nm across three oceans, each with features that hold across regions. Earlier analysis found derivative peaks near 556 nm for algae and 585 nm for sand — [Hochberg et al.](https://search.isc.ac/inventory/10/1574177.htm), [Hochberg and Atkinson 2000](https://link.springer.com/doi/10.1007/s003380000087) (search summaries; I got no percentage values).

### Inferences
- **Depth ramp, clear water (Chl 0.05), straight down with sky reflection, sun 60° up [E].** Two versions, because the measured sand is yellowish while the eye adapts and reads it as white. Flat white sand (40% at all wavelengths) gives the cleaner turquoise people expect.

| Depth (m) | Measured sand x1 | x2 | Hue | Y | Flat white sand x1 | x2 | Hue |
|---|---|---|---|---|---|---|---|
| 0.25 | #86806C | #B7AF94 | 46 | .215 | #7D8588 | #ABB7BA | 194 |
| 0.5 | #7B7E6B | #A9AD94 | 69 | .202 | #728387 | #9DB4B9 | 192 |
| 1 | #687A6B | #8FA793 | 129 | .179 | #5F7F86 | #84AEB7 | 191 |
| 1.5 | #58766A | #7AA292 | 156 | .161 | #4E7B84 | #6DA9B6 | 190 |
| 2 | #497269 | #669D91 | 166 | .146 | #3F7783 | #59A4B4 | 190 |
| 3 | #2F6B67 | #43948E | 176 | .122 | #217080 | #319AB0 | 190 |
| 4 | #146565 | #208C8C | 180 | .104 | #00697D | #0091AC | 189 |
| 5 | #005F63 | #008489 | 183 | .090 | #00637A | #0089A8 | 191 |
| 6 | #005A61 | #007D87 | 185 | .079 | #005D77 | #0081A4 | 193 |
| 8 | #00505E | #007082 | 189 | .062 | #005372 | #00749D | 196 |
| 10 | #00485A | #00657D | 192 | .050 | #004B6D | #006896 | 199 |
| 12 | #004157 | #005B78 | 195 | .041 | #004368 | #005E8F | 201 |
| 15 | #003852 | #004F72 | 199 | .031 | #003A61 | #005286 | 204 |
| 20 | #002C4B | #004068 | 205 | .021 | #002E57 | #004279 | 209 |
| 25 | #002445 | #003560 | 209 | .016 | #00254F | #00366E | 212 |
| 30 | #001E40 | #002D5A | 212 | .012 | #001F48 | #002E65 | 214 |
| 40 | #001839 | #002451 | 215 | .009 | #00183E | #002558 | 217 |
| 50 | #001534 | #01214B | 216 | .008 | #001538 | #00214F | 218 |
| 75 | #03132F | #071E44 | 219 | .007 | #031330 | #071E45 | 219 |
| Deep | #04132E | #081E42 | 219 | .007 | same | same | 219 |

- **How quickly:** brightness halves from 1 m to 5 m, again by about 11 m and again by about 19 m. It spans about 30:1 from ankle-deep to open ocean. A 50% albedo bottom gets about the same hue with slightly more brightness (3 m: #34ADC6, 8 m: #0081AF, 20 m: #004885 at x2).
- **Turquoise lies in a narrow band.** Measured-sand hue only reaches true teal (170–190) between about 2.5 m and 8 m. Shallower than 2 m it is a pale, slightly grey-green with sand showing through, not more saturated. Real very shallow water loses saturation. Brochure images lift both.
- **Greener or murkier water, over sand, x2 [E]:**

| Depth | Chl 0.5 | Chl 2 | 2 mg/L + Chl 0.5 | 10 mg/L + Chl 1 |
|---|---|---|---|---|
| 1 m | #8FA68D | #8EA484 | #8CA082 | #858F62 |
| 2 m | #669B87 | #669776 | #649173 | #667C52 |
| 3 m | #459180 | #478C6A | #478468 | #57724D |
| 5 m | #007F74 | #157857 | #237059 | #4E6B4C |
| 8 m | #006A65 | #006145 | #0E5E4F | #4C6A4C |
| 12 m | #005556 | #004D38 | #0F534A | #4C6A4C |
| 20 m | #003C44 | #003932 | #134D49 | #4C6A4C |

  The 10 mg/L column stops changing by 5–8 m, in agreement with the measured "5–8 m optically shallow". In murky water the depth gradient is cut short, so edges vanish and the sea goes uniform.
- **Other bottoms, clear water, x2 [E].** Reef is an assumed spectrum (3% blue rising to 12% from 610 nm), since I have no measured percentages. Treat it as a stand-in for mixed coral and algae.

| Depth | Seagrass | Reef (assumed) | Dark rock, 5% |
|---|---|---|---|
| 0.5 m | #293035 | #5E4935 | #394146 |
| 1 m | #242F36 | #534736 | #314046 |
| 2 m | #1A2E36 | #404437 | #233D46 |
| 3 m | #132C37 | #324038 | #173A46 |
| 5 m | #0A2938 | #1E3A3A | #053645 |
| 8 m | #04263A | #0C333B | #003045 |
| 12 m | #04233B | #032C3D | #002A44 |
| 20 m | #05203D | #03243E | #002443 |

- **What the patches do:**
  - Seagrass at 3 m (#132C37) is darker than a lagoon by far and close to open-ocean value but greener, which matches "indistinguishable from deep water" and the bright-blue-to-dark-green rule.
  - Reef patches read warm brown only down to about 2 m, then neutral olive, then dark teal by 5 m.
  - Reef-to-sand contrast at the same depth is roughly 5:1 at 5 m and about 2.5:1 at 20 m. It disappears around 40–50 m.
  - Patches at any depth should be darker versions of the local water hue, not their own colour, once deeper than about 3 m.
- **Edges and drop-offs:**
  - Sand bars are the bright end of the depth ramp. Because hue changes fast shallower than 3 m, a bar reads as a pale crest with a tight colour halo.
  - A drop-off from sand at 8 m to 50 m takes the value from Y 0.062 to 0.008, about 8:1. On a 45° wall that happens in about 40 m of map distance. On a 1:50 shelf it takes about 2 km.
  - A real bay's gentle shelf has soft gradients and reef walls have hard edges. Substrate edges (sand to grass) are hardest of all: the measured factor of 3 over about 3 m.
  - Scattering in clear water doesn't blur them much at these depths, but multiple paths soften them with depth.
- **A proposal for the bay's zones, x2 [E, art choice from the ramp, not a measurement].** For a brick style, these can be flat bands rather than a gradient:

| Zone | Real depth | Measured sand | Flat white sand | Hue range |
|---|---|---|---|---|
| Wet edge | 0–0.5 m | #B7AF94 to #A9AD94 | #ABB7BA to #9DB4B9 | 46–69 / 192–194 |
| Shallows | 1–2 m | #8FA793 to #669D91 | #84AEB7 to #59A4B4 | 129–166 / 190 |
| Lagoon | 3–6 m | #43948E to #007D87 | #319AB0 to #0081A4 | 176–185 / 190–193 |
| Reef channels | 8–12 m | #007082 to #005B78 | #00749D to #005E8F | 189–195 / 196–201 |
| Shelf | 15–30 m | #004F72 to #002D5A | #005286 to #002E65 | 199–212 / 204–214 |
| Deep | 50 m+ | #01214B to #081E42 | same | 216–219 |

  Real values are dark. For a toy-like look, raise value and saturation together across all bands and keep the order and hue steps. The earlier report's "never grey" rule fits this: the model's grey only appears at grazing angles and under overcast.

### Gaps
- No percent reflectance for coral or reef algae was obtained, so the reef column is assumed. Hochberg's papers hold the measured data.
- A search snippet says sand-wave facets near Lee Stocking Island showed about 10–15% contrast from aircraft. I could not tie it to a specific paper, so it isn't used as a finding.
- I found no field data giving surface colour as a continuous function of depth. The ramp is modelled and only anchored at the 3.1 m site and deep water.

## Colour across time and weather: midday, golden hour, sunset, dusk, moon, overcast, storm. When is the sea lighter or darker than the sky?

### Takeaway
The deep sea's body hue barely changes through the day. It only dims, while warmth lives in reflection and glitter. The sea is darker than the sky at the same bearing in almost all conditions; the exceptions are sunlit shallows against the upper sky and sunlit water or foam under a dark storm cloud.

### Cited Findings
- **Illuminance [M]:** direct sun 32,000–100,000 lux; full daylight, not direct sun, 10,000–25,000; overcast 1,000; very dark overcast 100; sunrise or sunset on a clear day 400; dark limit of civil twilight 3.4; full moon 0.05–0.3; clear moonless night with airglow 0.002 — [Wikipedia, Lux](https://en.wikipedia.org/wiki/Lux).
- **Moon:** typical full moon about 0.05–0.1 lux, up to about 0.32 lux at best from the tropics. It is about 1/380,000 of the Sun in apparent brightness. Its spectrum is nearly the Sun's with slightly more red. The blue or silvery look is "an illusion due to the Purkinje effect" — [Wikipedia, Moonlight](https://en.wikipedia.org/wiki/Moonlight).
- **Overcast sky:** luminance at elevation θ follows Lz(1 + 2 sin θ)/3 (the CIE standard overcast sky from Moon and Spencer 1942), so the zenith is 3× the horizon — [Korean daylight study](https://koreascience.kr/article/JAKO201621650894553.do), [CIE vocabulary](https://cie.co.at/eilvterm/17-29-111).
- ρ of about 0.028 at 40° applies to overcast skies at all wind speeds — [Mobley 1999 abstract](https://data.zhenzhi.com/details/1/904731020).
- Glitter from the moon follows the same geometry as the sun — [NOAA, Glittering light on water](https://psl.noaa.gov/outreach/education/science/glitter).

### Inferences
- **Sun height and body colour, looking straight down, no reflection [E].** "Fixed" keeps noon exposure. "Auto" re-exposes so a horizontal white sheet stays white, which is closer to the eye and to a camera. All x2. Ed is downward light relative to a 60° sun, with a simple sky term.

| Sun elevation | Ed | Deep Chl 0.05 fixed | Auto | Hue | Sand 3 m fixed | Auto | Hue | Chl 3 auto | Hue |
|---|---|---|---|---|---|---|---|---|---|
| 60° | 1.00 | #001439 | #001439 | 223 | #429489 | #429489 | 171 | #002D24 | 166 |
| 30° | .54 | #000D28 | #001438 | 222 | #276D64 | #379286 | 172 | #002D23 | 165 |
| 15° | .25 | #000618 | #001536 | 220 | #154A42 | #309081 | 170 | #012D21 | 162 |
| 10° | .15 | #000410 | #001534 | 219 | #0F3A31 | #32907C | 167 | #012D20 | 160 |
| 5° | .06 | #000205 | #00152E | 216 | #082319 | #398F70 | 159 | #042D1C | 153 |
| 2° | .016 | #000001 | #001626 | 209 | #030D06 | #448E5D | 141 | #092C15 | 139 |
| 0.5° | .003 | #000000 | #00151C | 198 | #010201 | #4F8B47 | 113 | #0F2B0E | 117 |

  Ed at 0.5° (0.3%) agrees with the published sunset 400 lux against 100,000 lux direct sun (0.4%).
- Below about 5° the auto columns drift warm mainly because my sky term is crude and probably not blue enough. Real twilight skylight is blue, so treat 2° and 0.5° as upper limits on warmth. Deep water stays blue. Shallows do pick up a warmer green.
- **So at golden hour:** keep the deep body cold and darker, warm the shallows a little toward green, and put all the orange in reflection and glitter.
- **Sun colour by elevation, for glitter and for warm reflection [E].** Rayleigh, aerosol AOD 0.1, simple ozone, normalised so the top channel is 1. F is flat Fresnel at that elevation. Real sunsets vary a lot with aerosol.

| Sun elevation | Colour | Beam relative to overhead | Flat F | F × beam |
|---|---|---|---|---|
| 90° | #FFF8E9 | 1.00 | .021 | .021 |
| 45° | #FFF6E1 | .92 | .029 | .026 |
| 30° | #FFF3D6 | .81 | .061 | .049 |
| 20° | #FFEEC5 | .67 | .135 | .090 |
| 15° | #FFE9B5 | .55 | .215 | .117 |
| 10° | #FFDF9A | .38 | .350 | .132 |
| 7° | #FFD37D | .24 | .475 | .114 |
| 5° | #FFC65F | .14 | .585 | .082 |
| 3° | #FFAF2D | .05 | .723 | .037 |
| 2° | #FF9D00 | .02 | .805 | .018 |
| 1° | #FF8200 | .006 | .897 | .005 |
| 0.5° | #FF6F00 | .002 | .947 | .002 |

  A flat mirror of the sun is strongest around 10° elevation, 6× stronger than at noon, then falls by 25× by 1°. This matches the look of a blazing late-afternoon path.
- **Sea against sky [E, all relative to the assumed skies]:**

| Condition | Sky luminance | Sea luminance | Relation |
|---|---|---|---|
| Clear midday, deep | Zenith Y about .09–.12, horizon about .34 | Near .007, far about .095 | Sea always darker, by 13× near the zenith value and about 3.5× at the horizon |
| Clear midday, sand under 5 m | As above | Y .09–.18 | Shallows equal or brighter than upper sky, still darker than horizon sky |
| Golden hour | Sky near the sun far brighter than the sea; opposite side blue | Body as in table above, dimmer than noon but same hue | Darker than the sky, except along the glitter path |
| Sunset, dusk | Glow stays in the sky after the sun has gone; 400 lux down to 3.4 lux | Body near black; reflection only; no glitter once the sun is below the horizon | Far sea is sky-coloured but darker. Sea reads as a mirror of the glow |
| Moon | 0.05–0.3 lux | Same ratios as day at 1/380,000, with a moon glitter path | Sea darker than moonlit sky, except along the path |
| Overcast | Horizon #AFAFAF (Y .43), 30° #EEEEEE, zenith above white | Near deep #2D303E (Y about .03), far #8C8C8F (Y about .26) | Far sea about 60% of the horizon sky, near sea about 2–3% of the zenith sky |
| Storm | Very dark, about 100 lux under cloud | See next bullet | Can reverse |

- **When the sea is lighter than the sky [E, rough, from Y values and the lux table]:** water brightness is roughly (light falling on it) × Y(water). Deep water lit by 50,000 lux through a gap gives about 195 lux-equivalent, which beats a very dark 100 lux cloud base but not an ordinary 1,000 lux overcast. Sand at 5 m gives 4,500 and beats both. So sea brighter than sky needs a local break in the cloud, or bright shallows, or foam. This is the classic storm-light picture. If the same cloud covers both, the sea stays darker.
- **Overcast body colours [E]**, with uniform grey reflection, exposed so a white sheet is 1. Near and far:

| Water | 0° | 60° | 75° | 88° |
|---|---|---|---|---|
| Deep Chl 0.05 | #2D303E | #42434D | #66666C | #8C8C8F |
| Green Chl 3 | #2D3835 | #424947 | #666968 | #8C8D8D |
| Sand 5 m | #24676B | #3A6B71 | #617E82 | #8A989B |
| Sand 10 m | #145262 | #365968 | #60727C | #8A9298 |
| Sand 20 m | #223D54 | #3D4A5C | #636974 | #8B8D93 |
| Sand 2 m | #537970 | #597D76 | #718B87 | #92A09E |
| Sediment 10 mg/L | #465744 | #536152 | #6F786F | #919590 |

  Under overcast, deep water goes nearly neutral grey even looking down, because reflected bright sky (0.021 × 1.29 = .027) is 7× the body. Shallows keep their colour. So overcast is when a lagoon looks most vivid against a grey sea.
- **Dusk and moon as art choice:** physics says colours are unchanged at a tiny brightness, and our rods then lose colour, so film and games use a desaturated blue. A plausible stylised night palette is deep body about #020611–#050B1C and moon path about #C8D4E8, with crests and foam a step above the body. These values are my art suggestion, not measurements.

### Gaps
- I found no measured sea-colour series across a day, no measured spectral sky at sunset used here, and no source on blue-hour ozone colour, so those parts are modelled.
- I found no storm-specific optical measurement. Turbidity and foam both shift storm seas, and foam was left to the earlier report.
- I found no direct measurement for how much sea and sky differ in luminance at each time of day.

## Wave-level colour: dark and light faces, the backlit window, the glitter path and the sky-reflecting slopes

### Takeaway
The premise needs a correction: in deep water, the face toward the viewer is usually the dark one, because it reflects little and reflects high, dark sky, while faces tipped away are the bright ones. A face reads light when it's thin or over shallow water, or when it's lit through. The backlit "window" glows because light takes a short path through water, cyan in clear seas and emerald in greener ones. Glitter is the sun's colour, overexposed.

### Cited Findings
- In practice, the top plane of a wave reflects the sky, and a vertical face angled at the viewer reflects less and shows the water's own deep greens, teals or navy — [ScienceInsights painting guide](https://scienceinsights.org/how-to-paint-ocean-water-waves-color-light/).
- Thin water near the crest catches the light, so the blue-green should be more vibrant and saturated there — [Creative Bloq](https://www.creativebloq.com/how-to/how-to-paint-realistic-waves).
- Thin water glows in translucent greens and teals at the crest, while the thicker body absorbs more and reads as darker blue or blue-green — [ScienceInsights](https://scienceinsights.org/how-to-paint-ocean-water-waves-color-light/).
- **Glitter shape:** roughly elliptical, circular only for an overhead source — [Shaw and Churnside, OPN 1999](https://www.montana.edu/jshaw/documents/Glitter_patterns_OPN1999.pdf).
- Width to length equals the sine of the source elevation. For a high source, angular length is four times the maximum wave slope. The ratio is smallest when elevation is twice the maximum slope. Below that, shadowing shortens the path until it vanishes — [NOAA, Glittering light on water](https://psl.noaa.gov/outreach/education/science/glitter).
- Shuleikin's measurements of the setting sun's path over the Black Sea implied slopes of up to about 30° — [NOAA](https://psl.noaa.gov/outreach/education/pdf/glitter.html).
- Slope distribution is skewed downwind, more so in stronger wind, so the most probable slope at high wind is a few degrees, not zero — [Cox and Munk 1954](https://data-ww3.ifremer.fr/BIB/Cox_Munk_JOSA1954.pdf).

### Inferences
- **Facet table [E, geometry and Fresnel]:** viewer elevation E, facet tilted toward (+) or away (−) from the viewer. Each cell is Fresnel, then the sky elevation reflected.

| Tilt | E = 10° (low camera) | E = 20° | E = 35° (chase camera) | E = 60° |
|---|---|---|---|---|
| +25° toward | .044, 60° | .029, 70° | .022, 85° | .021, past zenith |
| +15° | .089, 40° | .044, 50° | .025, 65° | .021, overhead |
| +8° | .162, 26° | .070, 36° | .031, 51° | .021, 76° |
| 0° flat | .350, 10° | .135, 20° | .044, 35° | .022, 60° |
| −3° away | .475, 4° | .178, 14° | .053, 29° | .023, 54° |
| −8° | .805, hits next wave | .287, 4° | .076, 19° | .024, 44° |
| −15° | hidden | .585, hits next wave | .135, 5° | .029, 30° |

  At E = 10°, a face tilted +15° reflects a quarter as much as flat water and a darker, higher sky. A slope tilted −3° reflects nearly 50% of bright low sky. So ±15° slopes change reflected sky brightness by about 5–10×.
- **Which face goes dark, in deep water.** With a body colour near #031A40 (x2), faces tilted toward the viewer show mostly body, roughly #122446 to #20304F. Faces tilted away show low sky and approach #63738D or brighter. So the faces looking at you are dark and the far slopes are light.
- **When the near face looks light:** over sand shallower than about 8 m, the body is brighter than the reflection, so faces toward you look bright turquoise, and the far slopes look only slightly bluer. Near the crest of a steep wave, light through the thin part also lifts it. Sun behind the viewer adds to faces toward the viewer, and this is roughly ±40% in direct light for a 15° tilt at a 30° sun. The camera position relative to the sun also decides whether far slopes carry glitter.
- **Sunset alternation [E].** Looking toward the sun, faces toward you reflect sky at 30–50° elevation (blue-grey, pink), and slopes away reflect low sky by the sun (gold). So bands of warm and cool alternate on every wave. Slopes turned from the sun also fall into shade once its elevation is under the slope angle (rms slopes are 10–16°, steep faces go sooner).
- **Colour of the backlit window [E].** White daylight after a straight path through water:

| Path | Pure water | Clear, Chl 0.05 | Green, Chl 2 |
|---|---|---|---|
| 0.25 m | #F8FDFF | #F8FDFF | #F8FDFD |
| 0.5 m | #F0FCFF | #F0FCFF | #F0FBFA |
| 1 m | #E0F9FF | #E0F9FE | #E0F8F4 |
| 2 m | #C3F4FF | #C3F3FD | #C3F1E8 |
| 3 m | #A8EEFF | #A8EEFB | #A8EADD |
| 5 m | #76E3FF | #76E3F8 | #78DCC9 |
| 10 m | #00CBFC | #00C9EF | #00BD9D |
| 20 m | #00A1F4 | #009FDC | #008B5F |
| 40 m | #0066E4 | #0065B9 | #00491F |
| Hue | 191–213 | 189–207 | 145–170 |

- **What sets the window colour:**
  - At the short paths inside a crest (a few metres), hue depends on the water type: about 190 (cyan) in clear water, about 168 (sea green) with Chl 2, and greener only with more pigment. So a true emerald crest implies green water.
  - In real waves it's dimmed by surface transmission and scatter. It looks saturated next to the dark body, because the surrounding body is 5–30× darker.
  - The window sits where the wave is thin and the viewer looks toward the light, so it depends on sun direction: facing the sun, low in the sky, it shows best. A practical rule: colour = thickness ramp above × intensity from `max(0, dot(view, −sun))`.
- **Glitter colour [E, computed].** Sun luminance is about 1.5×10⁹ cd/m² (100,000 lux over its 0.53° disc), against about 3×10⁴ for white paper in sun. Even at 1° elevation, with 0.6% of the beam left and 90% reflected, a facet is about 250× paper white. So every sun glint clips to white, or to hot yellow right at sunset. The warm colour of the path comes from averaging: sparse glints on dark water, and bloom around them. For paint: core highlight near white, tinted only at the end (sun under about 5°, per the sun table), with an orange-to-gold halo using the sun colour.
- **Glitter width [E, from NOAA and Cox-Munk]:** facets tilt the mirror by twice their slope, so 2σ of slope gives about ±38° of spread at 5 m/s and ±52° at 10 m/s around the specular point for a high sun. A path ten times narrower than long needs sun at about 6°.
- **Sky-reflecting slopes** take the sky colour at the elevation in the table. Clear-sky values are in the view-ramp table: about #5D759D (60°) to #B2C3DD (5°) at x2.

### Gaps
- I found no authoritative physics source on backlit crest glow itself. Search results were painters' tutorials and low-quality pages, some with a doubtful chlorophyll-in-foam claim, which I ignored. The physics here is my reasoning from absorption data.
- I found no measured radiance or colour of a real crest window.
- Minnaert glow and bubbles' contribution to crests weren't confirmed.

## Large-scale patterns: cloud shadows, wind patches, slicks, current lines and river plumes

### Takeaway
Large patterns on the sea are mostly changes in roughness, which alter how much sky it reflects, or changes in the light or water, which alter the body. Roughness patterns (cat's paws, slicks, current lines) flip contrast with viewing direction: dark away from the sun and bright in the glitter, or the reverse. Cloud shadows show most when looking steeply into bright water, and fade toward grazing angles.

### Cited Findings
- Cat's paws are dark-looking patches formed when a gust generates capillary waves — [AMS Glossary](https://glossary.ametsoc.org/wiki/cat-s-paw/).
- The darker patches show where stronger gusts are, which sailors use to anticipate wind — [Natural Navigator](https://www.naturalnavigator.com/news/2017/11/cats-paws-on-water/).
- One observer's account: steep short ripples send light into the water rather than toward the viewer, so patches look darker, sometimes lighter, and decay quickly leaving no trail — [Kootenay Lake blog](https://blog.kootenay-lake.ca/?p=9678).
- Films such as oil damp the smallest waves and change slope variance — [Ocean Optics Book, Cox-Munk](https://oceanopticsbook.info/view/surfaces/cox-munk-sea-surface-slope-statistics).
- Under sunglint, oil slicks and clean water swap brightness at a critical angle, with positive contrast on one side and negative on the other — [USF, Refinement of the critical angle](https://pure.lib.usf.edu/en/publications/refinement-of-the-critical-angle-calculation-for-the-contrast-rev-2/).
- Local anomalies of currents, wind and surfactants all produce brightness anomalies in sunglint, and recent observations show the simple critical-angle picture doesn't always hold — [Rascle et al. 2018](https://data-ww3.ifremer.fr/BIB/Rascle_etal_RSE2018.pdf) (search summary; full text blocked).
- **Langmuir lines:** convergence zones 1–300 m apart gather seaweed, foam and debris into visible lines, while divergence zones are clear. Surface effects are visible above about 3 m/s wind, and strong winds disperse them. One Bering Sea example averaged about 129 m spacing, parallel to the wind — [Wikipedia, Langmuir circulation](https://en.wikipedia.org/wiki/Langmuir_circulation).
- **Plume fronts:** modelled tidal fronts at the Columbia River plume edge have strong gradients at about 100 m width — [Frontal Dynamics at the Edge of the Columbia River Plume](https://pdxscholar.library.pdx.edu/cengin_fac/430).
- A sharp front forms at the plume's leading edge and moves at about 0.9 m/s during main expansion. The plume's final extent is set by the Rossby radius and scales with discharge volume — [Kilcher and Nash 2010](https://zendy.io/title/10.1029/2009jc006066).
- Mississippi sediment after rain is clearly visible mixing into dark blue Gulf water — [NASA Earth Observatory via AMSER](https://amser.org/r10049/nasa_earth_observatory_mississippi_river_sediment_plume).
- Sediment plumes "snake" out of Greenland's glacial fjords into the sea — [NASA via Solar Daily](https://www.solardaily.com/reports/NASA_satellite_spies_sediment_plumes_along_Greenland_coast_999.html).
- Where plume and ocean water are chemically and physically similar, as at the Connecticut River, plumes are harder to delineate — [NASA ERTS report 1973](https://ntrs.nasa.gov/citations/19730010646).

### Inferences
- **Cloud shadow [E].** Direct beam removed, diffuse light 25% of total and bluer, sky reflection unchanged. Lit and shadow pairs at x2, with the luminance ratio:

| Water | 0° from vertical | 50° | 70° | 80° |
|---|---|---|---|---|
| Deep Chl 0.05 | #031A40 / #061029 (.51) | #122446 / #141D33 (.70) | #374662 / #384357 (.92) | #55647F / #566379 (.97) |
| Green Chl 3 | #08302C / #061A1F (.37) | #153636 / #14242C (.52) | #384F59 / #384654 (.82) | #566979 / #566477 (.92) |
| Sand 20 m | #003E67 / #002140 (.34) | #003D67 / #072744 (.47) | #2C5176 / #354660 (.78) | #506A8B / #54647D (.90) |
| Sand 10 m | #00647C / #00354C (.29) | #00607B / #003750 (.35) | #156986 / #314E67 (.60) | #497997 / #526982 (.77) |
| Sand 5 m | #008389 / #004654 (.27) | #008089 / #004758 (.31) | #228392 / #32596D (.47) | #4C8D9F / #526F85 (.65) |
| Sand 2 m | #659D90 / #2B5459 (.26) | #5F9B91 / #2C555D (.28) | #629C99 / #416371 (.39) | #6FA1A5 / #5A7688 (.54) |

  So:
  - Shadows are darker and bluer than the lit water, and strongest over bright shallows, where they reach about 4:1.
  - Over deep sea at a low viewing angle they nearly vanish (ratio .97). On the open sea, a far cloud patch is mostly seen as a change of reflected sky, not a shadow: the bright or dark reflection of the cloud itself, displaced toward the viewer from the true shadow.
  - Under a chase camera, cloud shadows only read properly in lagoon and shelf water.
- **Wind patches [E].** At steep views, wind doesn't change reflectance much. At low views the effect is strong: at 85° from vertical ρ falls from .585 (flat) to .440 (2 m/s), .364 (5 m/s) and .294 (10 m/s), and the reflected sky gets higher and darker as well. So gust patches are darker than the calm around them when you look away from the sun at low angles, which is what the AMS glossary describes. In the glitter direction, the reverse tends to apply: calm patches lose glitter and go dark, while ripples spread it and go bright.
- **Slicks [E].** Slicks are the same mechanism in reverse: smoother, so lighter than their surroundings when viewed at low angles away from the sun (mirroring low bright sky), and darker within the broad glitter zone, or bright at its very centre. From memory of Cox and Munk (not re-read), slicks cut mean-square slope by about 2–3×. Width in the bay would be metres to tens of metres, drawn as meandering streaks along current lines. That is my estimate, not a source.
- **Current lines [E]:** a line of foam and debris at the convergence, with rough water to one side and smooth to the other. The line can flip from dark to light as the camera turns against the sun. They run parallel to the wind (Langmuir) or along a current edge.
- **River plume in the bay [E].** Plume colour follows the sediment and tea rows above: from khaki (#877848, 50 mg/L at x2) or tea-amber near the mouth, through olive (#4A6948, 10 mg/L), to green-teal at the fade-out, against blue. The edge is sharp and irregular, with a foam and debris line along part of it. For scale, real fronts are about 100 m wide or less as gradients, and the real thing appears as a hard edge at bay scale. The plume stays on the surface: a thin layer over clear water, so water at depth can be blue beneath. Tide and wind bend it.

### Gaps
- I found no source that measures cloud shadow contrast on water; the table above is modelled. Cloud shadow size on the sea was not sourced either.
- Mississippi and other plume sizes in km, colour edge widths seen from above, and small-river plume extents were not found. The Earth Observatory pages have moved and redirect to a landing page.
- Rascle's and Alpers's work on slick and front contrast was not readable in full, so widths and slope changes for current fronts and natural slicks remain open.
- Bay-scale patterns from real photographs (for example cat's-paw patch sizes in metres) were not found. Sizes are left for an artist to judge from reference.
