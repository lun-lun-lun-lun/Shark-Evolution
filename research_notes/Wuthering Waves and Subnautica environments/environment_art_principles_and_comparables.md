# Environment-art principles and comparables for judging Wuthering Waves and Subnautica

Compiled 2026-11-01 for a stylised, mobile-first underwater shark game on Roblox. **[s]** marks a finding seen only through a search engine's summary of the page (the page blocked fetching, was members-only or was too large to fetch); treat it as weaker than the fetched sources. Cost ratings are the researcher's inferences for Roblox phones with 2–3 GB RAM, on four steps: **free** (an authoring decision with no runtime cost), **cheap** (one built-in engine object, a few properties or one texture), **moderate** (adds overdraw, draw calls, particles or memory), **unavailable** (needs custom shaders or render passes that Roblox does not expose). Underwater light absorption, the never-grey water palette, the fog-bubble pattern, Maneater's per-region fog dials and Roblox's Atmosphere, ColorCorrectionEffect and TonemapperPreset behaviour are already covered by the repository's water report (`C:\Users\surge\CISC-121-Project\Shark-Evolution\reports\Game water visuals and techniques.md`, linked below as [Water report](../../reports/Game%20water%20visuals%20and%20techniques.md)); they are cited here, not repeated. Theming and environmental storytelling sit under question 5; stylised versus realistic rendering sits under question 7.

## 1. What do environment artists and art directors teach about value structure, hue and saturation hierarchy, limited palettes, colour scripts, focal points, readable silhouettes and the "three reads"?

### Takeaway
Acclaimed worlds are organised by value before hue: a few large value masses that survive a squint, the brightest and highest-contrast values spent on the path, the goal and the characters, muted dominant colours with small saturated accents, shadows that turn cool instead of black, and a limited palette planned across the whole game in a colour script. Almost all of this is decided while authoring, so it is the cheapest quality a phone game can buy.

### Cited Findings

**Value first, and light leads the eye**
- Scott Rogers' GDC 2009 talk on level-design lessons from Disneyland: light guides movement (Disneyland dims everything except the exits after the fireworks), and squinting at a Crash Bandicoot screenshot shows that the main path is its brightest area. — [Cory Doctorow's notes on Rogers' talk, 27 Mar 2009](https://craphound.com/disneylandleveldesign.txt)
- Valve learned in Left 4 Dead that playtesters go wherever there is light, and it lightened its fog because the more accurate, darker fog made silhouettes hard to read. — [Water report, section "Underwater games show a small fog bubble"](../../reports/Game%20water%20visuals%20and%20techniques.md)
- A practitioner's "three reads" scheme: the first read is the big primary shapes that make the silhouette (checked by squinting until detail disappears), the second is the secondary shapes that give individuality, the third is tiny tertiary detail that carries story, and a fourth read is sometimes added for the finest detail. This is a personal study page, not a canonical source. — [Steve Yang, "Composition – 123"](https://steveyang.readthedocs.io/Modeling/123/) [s]
- Nintendo's Breath of the Wild field team used triangular landforms at three scales: large (landmark mountains), medium (shielding landmarks and routes) and small (setting the tempo of exploration), a level-design version of big/medium/small. — [Gigazine on CEDEC 2017, via attendee Matt Walker's tweets](https://gigazine.net/gsc_news/en/20171004-breath-of-the-wild-design-secret)

**Silhouette and the read hierarchy: Team Fortress 2 is the clearest primary source**
- Valve (Mitchell, Francke and Eng, NPAR 2007) designed TF2's nine classes so each is identifiable in pure silhouette, and used a silhouette-only test to validate designs during concept work; clothing folds inside the outline were chosen to echo the outline's shapes. — [Illustrative Rendering in Team Fortress 2](https://steamcdn-a.akamaihd.net/apps/valve/2007/NPAR07_IllustrativeRenderingInTeamFortress2.pdf)
- TF2 codified its illustration rules: shading follows a warm-to-cool hue shift and shadows go cool rather than black; saturation rises at the light-to-shadow terminator, which is often reddened; high-frequency detail is left out; silhouettes get rim highlights instead of outlines. Its 1D lighting ramp (Figure 7 of the paper) is a cool gradient on the dark side, a small reddish band at the terminator and a grey gradient on the lit side. — [TF2 paper](https://steamcdn-a.akamaihd.net/apps/valve/2007/NPAR07_IllustrativeRenderingInTeamFortress2.pdf)
- TF2's world colours sit near realism but with more saturation and value contrast; muted colours dominate with small saturated areas, and secondary and tertiary complementary colours appear only on small props such as fire extinguishers and telephones (team swatches in Figure 4). — [TF2 paper](https://steamcdn-a.akamaihd.net/apps/valve/2007/NPAR07_IllustrativeRenderingInTeamFortress2.pdf)
- Valve argues that the high-frequency geometry and texture detail of photorealistic games can overwhelm designers' ability to compose scenes and to point at gameplay features with deliberate value changes; TF2 keeps repeated structures (bridge trusses, telephone poles, railroad ties) and visual noise to a minimum and paints its textures impressionistically. — [TF2 paper](https://steamcdn-a.akamaihd.net/apps/valve/2007/NPAR07_IllustrativeRenderingInTeamFortress2.pdf)
- TF2 also darkens characters' lower bodies, lightens their torsos and adds rim highlights to lift them off the background. — [Water report, section "Glints carry the surface and lighter fog carries the depths"](../../reports/Game%20water%20visuals%20and%20techniques.md)

**Saturation and hue as signals**
- Left 4 Dead's colour correction pushed everything below a saturation threshold toward grey so that health packs, blood and exits stayed vivid. — [Water report, section "Keep the absorption hue order and refuse the fade to grey"](../../reports/Game%20water%20visuals%20and%20techniques.md)
- Mirror's Edge (DICE, 2008) paints its city mostly off-white with a few reused colours and turns traversal objects such as doors, rails, ledges and pipes red as the player approaches ("Runner Vision"); art director Johannes Söderqvist was asked for a look that would stand out among other games. — [Wikipedia: Mirror's Edge](https://en.wikipedia.org/wiki/Mirror%27s_Edge) [s]; [World of Level Design](https://www.worldofleveldesign.com/categories/game_environments_design/mirrors-edge-color.php) [s]; [AWN](https://www.awn.com/vfxworld/mirrors-edge-leap-faith) [s]. DICE's SIGGRAPH 2010 slides on its white balance, lighting and Runner Vision (reference slides): [SlideShare](https://www.slideshare.net/slideshow/style-and-gameplay-in-the-mirrors-edge/127661765) [s]

**Limited palettes**
- James Gurney formalised gamut masking: any colour scheme can be drawn as a shape cut from the colour wheel, and limiting a painting to the colours inside it creates harmony because the excluded hues tie the rest together. — [Krita manual: Gamut masks](https://docs.krita.org/user_manual/gamut_masks.html) [s]; Gurney's blog series is indexed at [Lines and Colors, 2011](https://linesandcolors.com/2011/09/19/james-gurney-on-gamut-masking/) [s]
- Gurney reports that the American Museum of Natural History's diorama painter James Perry Wilson used nine colours plus white, no black and few browns, and painted the whole distance of his Connecticut shoreline diorama with only ultramarine, light red and yellow ochre. — [Gurney Journey, 12 Jan 2009](http://gurneyjourney.blogspot.com/2009/01/james-perry-wilsons-dioramas-part-2.html)
- Hollow Knight's Ari Gibson ties the game's limited, near-monotone palette to production speed for a very small team. — [Adelaide Review](https://adelaidereview.com.au/?p=52171) [s]; [Nintendo Life, Jan 2018](https://www.nintendolife.com/news/2018/01/feature_bugging_out_with_hollow_knights_team_cherry) [s]

**Colour scripts**
- Ralph Eggleston drew Pixar's first colour script, for Toy Story, as small pastel drawings of every scene concentrating on basic colour; John Lasseter had never seen one before, and Pixar made one for every film afterwards. — [MoMA audio guide, Pixar: 20 Years of Animation](https://www.moma.org/audio/playlist/192/2581) [s]
- Exhibition texts describe the colour script as a way to see a film's whole colour-mood arc at a glance and to map its emotional arc through colour and light. — [Cooper Hewitt exhibition text](https://www-3.collection.cooperhewitt.org/exhibitions/102147315/text) [s]; [Hyperallergic on The Art of Pixar](https://hyperallergic.com/610771/the-art-of-pixar-chronicle-books/) [s]
- Firewatch tied a colour script to narrative moments and avoided bright, festive schemes in tense scenes. — [Thumbsticks on Jane Ng's GDC 2015 talk, 5 Mar 2015](https://www.thumbsticks.com/gdc-2015-the-art-of-firewatch)
- ABZÛ shaped light, colour and sound into an emotional curve that tells its story without dialogue. — [80.lv interview with Matt Nava, 9 Dec 2016](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)

**Focal points through detail and shape**
- Firewatch composes mostly in flat shapes with strong silhouettes and abstract interior detail, and gives extra texture detail only to objects that matter to the story. — [Thumbsticks, 2015](https://www.thumbsticks.com/gdc-2015-the-art-of-firewatch)
- ABZÛ guides players through composition, colour and where it places detail. — [80.lv, 2016](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)

### Inferences
Principle cards (cost ratings are inference):

| Principle | Mechanism | Shipped example | Cost on Roblox phones |
|---|---|---|---|
| Plan 3–4 value masses; make the path or goal the brightest | The eye goes to the highest local contrast; a squint removes detail and leaves value | Crash Bandicoot's path (Rogers); Left 4 Dead's lights | Free; check greyscale, blurred screenshots taken on a phone |
| Saturation budget | Saturation reads as importance only while it is scarce | TF2's small accents; Left 4 Dead's threshold; Mirror's Edge red | Free in assets. ColorCorrectionEffect saturation is global, so the hierarchy must be painted into textures and vertex colours |
| Cool shadows, never black | Shadows are lit by the sky; black shadows flatten form and read as holes on small, dim screens | TF2's ramp; Gurney (darks lighten and cool with distance) | Cheap: tint the ambient light and bake cool shadow colours into textures |
| One limited palette per zone (gamut mask) | The hues left out make the kept ones harmonise | Wilson's three-pigment distance; Hollow Knight | Free |
| A colour script for the whole game | Plans contrast between zones and beats so neighbours never share a palette | Pixar; Firewatch; ABZÛ | Free (pre-production) |
| Silhouette first | Identity must survive at thumbnail size | TF2's nine classes | Free; matters most on a 6-inch screen |
| Quiet, low-frequency distance | Background noise competes with the play space | TF2's skybox; Firewatch's flat shapes | Free, and it saves memory |

- For a shark game, the player's shark, prey, threats and pickups should carry the frame's highest local contrast and saturation, while reef and seabed stay mid-value and muted; this matches the mid-value fog targets the water report proposes.
- Questions for judging Wuthering Waves and Subnautica: does a greyscale screenshot still read; where is saturation spent; are shadows coloured; is there a planned colour arc from region to region; does detail density point at what matters?

### Gaps
- I found no canonical or primary source for the "three reads", only practitioner pages; no Blizzard or Riot primary source turned up.
- Gurney's book *Color and Light* was not accessed; the findings rely on his blog and on secondary summaries.
- The Pixar colour-script, Hollow Knight and Mirror's Edge findings were seen only as search summaries.
- No source found quantifies a saturation or contrast budget (for example, the share of the frame allowed to be saturated).

## 2. How do fog, atmospheric perspective, height fog and colour-gradient fog create depth and mood cheaply?

### Takeaway
Atmospheric perspective is the cheapest depth cue there is: with distance, darks lighten first, contrast and saturation fall, hues slide toward the sky's colour (blue-violet by day, warmer toward a low sun) and detail drops away. Games implement it as fog keyed to distance and sometimes height, increasingly as an art-directed colour gradient rather than one physical colour, and the same fog hides the draw distance. In an engine that ships fog as a built-in object, as Roblox does with Atmosphere, the runtime cost is near zero and the real work is choosing the colours for each zone and time of day.

### Cited Findings

**What real air does, as painters record it**
- Gurney, summarising and quoting Wilson's notes: darks are the first values the atmosphere affects; dark greens lose their colour; middle-distance foliage shadows turn violet while sunlit parts stay only slightly cooler; several miles out the violet turns bluer; a forested mountain 15–20 miles away in clear air looks violet and one 50–60 miles away a clear pale blue; deep shadows and half-tones merge while highlights keep their detail; darks and lights both approach the sky's value, with the lights holding out longest; objects lighter than the sky get darker and warmer as they recede, so distant cumulus turn yellowish and then pinkish; at sunset the veil over distant mountains turns reddish. — [Gurney Journey, 12 Jan 2009](http://gurneyjourney.blogspot.com/2009/01/james-perry-wilsons-dioramas-part-2.html)
- Normally warm colours drop out with distance and darks become lighter and cooler. In rare "reverse atmospheric perspective", when moisture or dust hangs in the air near sunrise or sunset and the viewer looks toward the sun, the scene gets warmer with distance for a short time; the Hudson River painters Sanford Gifford and Frederic Church used it often. — [Gurney Journey, 18 Sep 2007](http://gurneyjourney.blogspot.com/2007/09/reverse-atmospheric-perspective.html)
- NASA: near the horizon the sky fades to a lighter blue or white because light from there crosses much more air and is scattered again and again, and reflection from the ground mixes in more white. — [NASA Space Place: Why is the sky blue?](https://spaceplace.nasa.gov/blue-sky/en/)

**Games that art-direct their fog**
- Firewatch (Campo Santo; Jane Ng's GDC 2015 talk): bold colours in distinct layers build depth and distance, fog supplements the lighting for depth, and most of the composition is flat shapes with strong silhouettes. — [Thumbsticks, 5 Mar 2015](https://www.thumbsticks.com/gdc-2015-the-art-of-firewatch)
- Campo Santo's blog describes two fog systems plus a colour-correction post effect, and says that much of the game's colour comes from lighting, fog and colour correction together (exact post uncertain). — [Campo Santo blog](https://blog.camposanto.com/post/112703721804/this-blog-post-is-an-in-detail-explanation-of-part) [s]
- A community Unity asset credits Jane Ng's GDC 2015 talk as the inspiration for "gradient fog", in which the fog colour is read from a gradient by distance; a Godot shader does the same from the depth buffer and a gradient texture (inspired by the game Among Trees). — [Gradient Fog for Unity (itch.io)](https://hyphinett.itch.io/gradient-fog-for-unity) [s]; [Godot Shaders: Distance Gradient Fog](https://godotshaders.com/shader/distance-gradient-fog-4-3/) [s]
- Valve's Source engine has a gradient fog entity that reads a 2D texture by distance and height, with RGB for colour and alpha for opacity. — [Valve Developer Wiki: SteamVR fog tutorial](https://developer.valvesoftware.com/wiki/SteamVR/Environments/Fog_Tutorial) [s]
- TF2 relies on depth fog, the smoothing of normal maps at a distance and broadened specular highlights to simplify the distance automatically. — [TF2 paper](https://steamcdn-a.akamaihd.net/apps/valve/2007/NPAR07_IllustrativeRenderingInTeamFortress2.pdf)
- Genshin Impact's console pipeline uses physically based volumetric fog lit by the scene's lights, with parameters that can vary by area, at under 1 ms of GPU time, plus a separate half-resolution god-ray pass with artist-adjustable parameters. — [Zhenzhong Yi (miHoYo), Genshin rendering talk, Unity Dojo 2021 (dubbed from Unite Seoul 2020), slides 47–50](https://docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)
- Sea of Thieves composites its clouds with additional fog computed from reconstructed depth. — [Ang, Catling, Cifariello Ciardi and Kozin, SIGGRAPH 2018 talk](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- Sucker Punch's SIGGRAPH 2021 rendering talk describes Ghost of Tsushima's art direction as "stylized realism", using physically based sky models for clouds and haze. — [Patry, Advances in Real-Time Rendering 2021](https://www.advances.realtimerendering.com/s2021/jpatry_advances2021.pdf) [s]
- Sébastien Hillaire's physically based sky and aerial-perspective method (EGSR 2020, Epic Games) uses a few small lookup tables instead of high-dimensional ones, runs from a low-end iPhone 6s up to high-end PCs, and lets the atmosphere's make-up change for weather or art direction; his SIGGRAPH 2020 slides say its cost is decoupled from screen resolution and is scaled by table resolution and sample count. — [Hillaire 2020, Computer Graphics Forum](https://diglib.eg.org/handle/10.1111/cgf14050) [s]; [SIGGRAPH 2020 slides](https://blog.selfshadow.com/publications/s2020-shading-course/hillaire/s2020_pbs_hillaire_slides.pdf) [s]
- Underwater, the water report already documents ABZÛ's murk distance as an emotional control, Maneater's region identity from fog extinction plus red subtraction, Dredge's player-centred fog that closes in at night, and Subnautica players' rule that fog must reach full density before objects stop rendering. — [Water report, section "Underwater games show a small fog bubble"](../../reports/Game%20water%20visuals%20and%20techniques.md)

**Roblox's built-in fog**
- Roblox's Atmosphere object has six properties: Density (how much the air hides objects, which also changes how visible the skybox is through them), Offset (high values give a silhouetted horizon; low values blend distant objects into the sky for an open-world look; it should be balanced against Density), Haze (visible near the horizon and far from the camera), Color (best seen with high Haze), Glare (a glow around the sun, which needs Haze above 0) and Decay (shifts the hue away from the sun, from Color toward the Decay colour, which needs Glare and Haze above 0). The guide says nothing about performance or graphics quality levels. — [Roblox: Atmosphere guide](https://create.roblox.com/docs/environment/atmosphere)
- With an Atmosphere present, Lighting's older fog properties stop applying, a ColorCorrectionEffect can carry a depth tint, and low graphics quality strips several effects. — [Water report, section "On Roblox, author quality level 1 first and add from there"](../../reports/Game%20water%20visuals%20and%20techniques.md)

### Inferences

| Principle | Mechanism | Shipped example | Cost on Roblox phones |
|---|---|---|---|
| Fog colour matches the horizon or sky at that moment | Distance converges on the sky's value and hue (Gurney, NASA) | Every example above | Cheap: one Atmosphere object, tweened per time of day or zone |
| Depth banding (foreground, middle and background value bands) | Each band a step lighter and lower in contrast than the one in front | Firewatch's distinct colour layers | Free: place silhouettes at banded distances and tint their materials |
| Colour-gradient fog (several colours by distance) | Near fog one hue, far fog another | Firewatch (as reimplemented by the community); Valve's gradient fog | Unavailable as a shader. Approximations: Atmosphere Decay gives a sun-relative two-colour sweep; a painted horizon band in the skybox; sparse translucent fog cards at band distances (moderate, overdraw) |
| Height fog (denser low down) | Haze pools in valleys and over water | Valve's distance-and-height lookup | The Atmosphere guide documents no height falloff. Fake it with low-lying particle sheets, or tween Density with camera altitude (moderate) |
| Fog hides the draw and streaming distance | Full density before the cut-off removes pop-in | Subnautica; the water report's draw-distance notes | Cheap and essential on phones |

- Atmosphere's Offset is the atmospheric-perspective lever: a low Offset blends distant objects into the sky colour, which is Gurney's convergence on the sky's value, while a higher Offset keeps distant silhouettes readable, which helps landmarks.
- Above and below the water, fog does opposite things: above, distance gets lighter and bluer, toward the sky's value; below, it gets darker and bluer with depth (water report). A shark game that crosses the surface needs two Atmosphere presets swapped at the waterline.
- Questions for judging the two games: is fog colour tied to the sky and time of day; does each region have its own fog; does fog reach full density before pop-in; does it separate the scene into readable bands?

### Gaps
- Firewatch's exact fog implementation (whether gradients changed with time of day, and what the "two fog systems" were) is unconfirmed: Campo Santo's blog and Boing Boing's write-up returned 403 and the GDC Vault video is members-only. One search snippet described "colour banded fog" that simplifies distant silhouettes, but I could not open the article or confirm its author.
- The Roblox Atmosphere guide documents no height falloff, phone cost or behaviour at low graphics quality.
- The Ghost of Tsushima SIGGRAPH 2021 PDF exceeded the fetch size limit, so its sky details come from a search summary.

## 3. What makes game skies and times of day beautiful: real sky physics versus art-directed gradients and painted skyboxes, the sky as a story device, and how stylised games art-direct their skies?

### Takeaway
A few physical drivers set real sky colour, and stylised games keep them as cues while art-directing everything else: Rayleigh scattering (a blue zenith and paler horizon), the long path of low sunlight (warm golden light and red sunsets, strengthened by aerosols), scattering by larger particles (white haze, glare around the sun, white clouds) and ozone absorption that makes twilight's "blue hour" blue. Sea of Thieves builds its clouds as stylised opaque meshes and uses skull-shaped clouds as gameplay signals, Firewatch builds its sky from a three-colour gradient and lets it set half the screen's colour, Journey keeps its goal on the skyline from the first dune, and Genshin lights a real-time day cycle but rejected ACES as off-style. The sky is the cheapest large area of colour in the frame, so it is where mood is bought.

### Cited Findings

**Sky physics**
- Air scatters blue light more than other colours, so the sky looks blue; near the horizon it fades toward white; when the sun is low its light crosses more atmosphere, more blue is scattered out and reds and yellows pass through; dust, pollution and other aerosols can redden the sky further. — [NASA Space Place](https://spaceplace.nasa.gov/blue-sky/en/)
- Clouds and haze look white because droplets and particles comparable in size to light's wavelength scatter all colours about equally (Mie scattering). — [Space.com](https://www.space.com/sky-colors-explained-blue-and-beyond) [s]; [Encyclopédie de l'environnement: The colours of the sky](https://www.encyclopedie-environnement.org/en/air-en/colours-sky/) [s]
- "Blue hour" is a colloquial term for the light around nautical twilight. Ozone's weak Chappuis absorption band (about 400–650 nm) matters only on the long light paths of dawn and dusk; Edward Hulburt showed in 1952 that twilight's blue cannot be explained by Rayleigh scattering alone; a later analysis of his figures attributes the zenith's blue with the sun on the horizon about one-third to Rayleigh scattering and two-thirds to ozone absorption; and a 2023 study confirms that ozone's influence grows as the sun sinks. — [Wikipedia: Blue hour](https://en.wikipedia.org/wiki/Blue_hour) [s]; [Wikipedia: Chappuis absorption](https://en.wikipedia.org/wiki/Chappuis_absorption) [s]; [Atmospheric Chemistry and Physics, 2023](https://acp.copernicus.org/articles/23/14829/2023/acp-23-14829-2023.pdf) [s]
- Wilson's painting advice, via Gurney: keep the sky's blue quiet so bright clouds look luminous, and keep all the tones of a sunset harmonious. — [Gurney Journey, 2009](http://gurneyjourney.blogspot.com/2009/01/james-perry-wilsons-dioramas-part-2.html)
- Physically based skies now scale down to phones: Hillaire's method runs on an iPhone 6s, is used in Unreal Engine, and lets weather or art direction change the atmosphere without heavy table updates. — [Hillaire 2020](https://diglib.eg.org/handle/10.1111/cgf14050) [s]

**Art-directed skies in stylised games**
- Sea of Thieves (Rare, 2018): its art direction called for volumetric cloudscapes, storms and skull-shaped clouds that feel part of the world. For performance and artistic control Rare rejected the ray-marched clouds of photorealistic games and instead renders opaque cloud meshes with simple per-vertex lighting that approximates subsurface scattering, drawn into an off-screen buffer at quarter resolution, blurred, given fluffy edges by a distortion texture and blended between low- and high-frequency noise by distance. Distant clouds get an alpha threshold that sharpens them into more cartoon-like shapes than the soft clouds overhead. The cloud meshes are spread over a square several miles across, wrapped around the player and moved by the wind with the offset synchronised for every player, and level artists place high- and low-pressure zones to open or thicken the cover. — [Ang et al., SIGGRAPH 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- Rare's Valentine Kozin explained in a 2016 trailer that the clouds can take shapes such as a skull for narrative effect, and he covered clouds and lightning in his GDC 2019 talk. — [GamingBolt](https://gamingbolt.com/sea-of-thieves-new-trailer-shows-off-the-tech-powering-the-clouds) [s]; [Kozin, GDC 2019 (Vimeo)](https://vimeo.com/326413164) [s]
- Sea of Thieves' broad sun glint lets players read the time of day off the water. — [Water report, section "The best-looking seas run deterministic waves"](../../reports/Game%20water%20visuals%20and%20techniques.md)
- Firewatch: the sky decides much of the colour and can fill half the screen; the team used the Marmoset Skyshop extension for Unity, and dynamic lighting shifts the colours as the player moves. — [Thumbsticks, 2015](https://www.thumbsticks.com/gdc-2015-the-art-of-firewatch)
- A Campo Santo graphics programmer's post describes a sky shader whose main colour comes from a three-colour gradient (top, middle and bottom), built so that Jane Ng and Olly Moss could paint the skies. — [Campo Santo blog](https://blog.camposanto.com/page/6) [s]
- TF2 deliberately builds its 3D skybox (a distant, unreachable model that still gives parallax) with less detail and more painterly shading than the playable space, both for level of detail and so the sky never produces distracting high-frequency noise. — [TF2 paper](https://steamcdn-a.akamaihd.net/apps/valve/2007/NPAR07_IllustrativeRenderingInTeamFortress2.pdf)
- Genshin Impact computes its lighting in real time for its day cycle and dynamic weather, which ruled out baked cubemaps, so reflection probes are relit at runtime. — [Zhenzhong Yi, slides 10 and 56](https://docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)
- Journey (thatgamecompany, 2012): the destination, a large mountain with a glowing crevice splitting its peak, is visible from the opening dune, and the ending walks into the crevice as the screen fills with white. — [Wikipedia: Journey](https://en.wikipedia.org/wiki/Journey_(2012_video_game))
- Breath of the Wild: art director Satoru Takizawa says the team chose a painterly style to combine a realistic world with playability, evolving it from Wind Waker HD mock-ups because Wind Waker's look told lies too big for a game built on physics and chemistry systems. — [TweakTown](https://www.tweaktown.com/news/63954/legend-zelda-breath-wild-art-style-explained/index.html) [s]; [Zelda Universe, 14 Mar 2017](https://zeldauniverse.net/2017/03/14/takizawa-explains-how-the-wind-waker-hd-inspired-the-visual-style-for-breath-of-the-wild/) [s]
- Ghost of Tsushima made wind both a visual and a gameplay element and spent upwards of 60,000 leaf particles on it. — [VFX Voice, 15 Sep 2020](https://vfxvoice.com/creating-the-way-of-the-warrior-for-ghost-of-tsushima/)

**Roblox's sky tools**
- The Sky object holds six skybox faces, a SkyboxOrientation that the documented code sample rotates in degrees per second, sun and moon textures with angular sizes, a star count and a switch for showing the sun and moon. — [Roblox: Sky class](https://create.roblox.com/docs/reference/engine/classes/Sky)
- Dynamic clouds render only when the Clouds object sits under Terrain; Cover runs from sparse (0) to full (1), Density from light and translucent to dark and stormy, global wind moves them, and Lighting and Atmosphere tint them, so their Color is not meant for coloured sunsets. — [Roblox: Dynamic clouds](https://create.roblox.com/docs/environment/clouds) [s]
- Atmosphere's Haze, Glare and Decay supply the horizon haze, the glow around the sun and a hue shift away from the sun. — [Roblox: Atmosphere guide](https://create.roblox.com/docs/environment/atmosphere)
- The water report notes that the docs say only that Atmosphere density does not "directly" affect the skybox, and recommends a gradient skybox underwater. — [Water report, section "Four cheap layers fake the ocean's colour filter"](../../reports/Game%20water%20visuals%20and%20techniques.md)

### Inferences

| Physical cue to keep | Why it reads as real | Cheap Roblox form |
|---|---|---|
| Horizon lighter and less saturated than the zenith | Rayleigh scattering over a long path (NASA) | Paint it into the skybox; Atmosphere Haze |
| Low sun means warm key light, long shadows and a warm horizon on the sun's side | Blue is scattered out of long light paths | Lighting time of day plus a warm light tint; Atmosphere Decay for the warm-to-cool sweep |
| Glare and white haze around the sun | Scattering by larger particles | Atmosphere Glare |
| Blue-violet zenith at twilight | Ozone absorption | A dedicated "blue hour" preset |
| Clouds brighter than a quiet sky; distant clouds darker and warmer | Gurney and Wilson's observations | Painted skybox clouds, or dynamic Clouds where the phone can afford them |

- The cheapest robust day cycle (inference): five keyed presets (dawn, day, golden hour, blue hour, night), each a skybox plus Atmosphere, ColorCorrectionEffect and Lighting colours, blended by short tweens rather than updated every frame.
- A painted skybox is the most art-directable and cheapest sky but it is static; dynamic Clouds add motion at an unmeasured phone cost and must be tested.
- The sky as a signal: Sea of Thieves' skull cloud is a landmark seen over the horizon that announces an event, and Journey's peak is the goal itself. A shark game could mark surface events with a storm column or cloud shape visible when breaching, though the sky barely registers below the surface.
- Questions for judging the two games: does the sky drive the fog and ambient colour; is it simpler and more painterly than the playable space; is time of day used as a story beat; are sky events used as signals?

### Gaps
- I found no public developer account of how Genshin Impact draws its sky and clouds (as of 2026-11-01); its GDC 2021 talk was not accessible.
- Nothing found on Breath of the Wild's sky rendering, or on how Journey's art direction handled its skies (the GDC 2013 talk is members-only).
- Ryan Stevenson's GDC 2018 "few simple rules" behind Sea of Thieves' style could not be retrieved (the 80.lv page is a stub and Rare's own article returned 403).

## 4. How do open worlds guide players with landmarks and layout (the weenie, the triangle rule and gravity, sightlines, breadcrumbs), and how does this change underwater, where fog limits sight?

### Takeaway
Open worlds steer without arrows by giving players something big, distinctive and visible to want (Walt Disney's "weenie"), by hiding and revealing it with terrain (Breath of the Wild's triangles reveal gradually, rectangles reveal suddenly or hide completely), by scattering many smaller pulls of graded strength (Nintendo's "gravity"), and by brightening the intended path. Underwater, fog cuts sightlines to a short bubble, so the weenie must be closer, self-lit or audible, and secondary guides such as flowing water and particles, animals, light from above and seabed lines do the work that skylines do on land.

### Cited Findings
- Rogers' Disneyland lessons: the castle is the first weenie, and later ones (rivers, the Matterhorn, Space Mountain) hint at what lies ahead; open worlds such as GTA use weenies to navigate, and God of War's view of Athens is a "picture spot". Changes of altitude add drama and scale, switchbacks turn players around (Ratchet and Clank), entry posters foreshadow places, dangers and rewards, side paths ("fingers of distraction" in Maximo) make a world feel bigger, Frontierland's many paths all lead to the same place to give an illusion of freedom, narrow spaces signal danger and wide ones invite exploration, and exits stay clearly lit. — [Doctorow's notes, 2009](https://craphound.com/disneylandleveldesign.txt)
- Jenova Chen (2012): Journey is huge but the experience is guided because there is always a doorway, a giant weenie in the distance, a term he credits to Disney. — [Push Square interview, Feb 2012](https://www.pushsquare.com/news/2012/02/interview_thatgamecompany_journey) [s]
- Breath of the Wild's CEDEC 2017 session on field level design was given on 31 August 2017 by director Hidemaro Fujibayashi and lead artist Makoto Yonezu. — [Gamer.ne.jp report](https://www.gamer.ne.jp/news/201709010048/) [s]; [Denfaminicogamer](https://news.denfaminicogamer.jp/kikakuthetower/171016)
- The triangle rule: triangular hills and mountains offer a choice between climbing over and walking around, and reveal what lies behind them gradually as the player moves; square obstacles reveal it suddenly; a mountain blocks the view but suggests that climbing it will reveal something. — [Denfaminicogamer](https://news.denfaminicogamer.jp/kikakuthetower/171016)
- Triangles are used at three scales; Korok seeds often sit at triangle tips; rectangles (for example trees hiding mushrooms and bee nests) are used when something should be fully hidden; a Sheikah Tower (Gigazine's "Seeker Tower") is hidden behind rocks, slopes and buildings and revealed in steps, from hill to bridge to tower. — [Gigazine, 2017](https://gigazine.net/gsc_news/en/20171004-breath-of-the-wild-design-secret)
- "Gravity" (引力): Fujibayashi explained guidance as attraction, with story-critical, distinctive buildings pulling hardest; elements of different visibility and importance are placed to pull players in different directions and sidetrack them, with each pull's strength set by its size and purpose. Famitsu headlined attraction and terrain as the keys to level design that makes players want to take detours. — [Denfaminicogamer](https://news.denfaminicogamer.jp/kikakuthetower/171016); [Gigazine](https://gigazine.net/gsc_news/en/20171004-breath-of-the-wild-design-secret); [Famitsu CEDEC 2017 index](https://www.famitsu.com/matome/cedec2017) [s]
- Playtest heat maps showed that early on most players followed similar paths and visited few regions; after Nintendo placed events between points on the field, with towers as anchors, routes spread to more corners of the map. Earlier testers had said the game felt too linear and guided (secondhand, via an attendee's tweets, partly garbled in translation). — [Gigazine](https://gigazine.net/gsc_news/en/20171004-breath-of-the-wild-design-secret)
- Reference slides as embedded in Gigazine (shortened links, unverified): triangle scales https://t.co/FjmNvP0w8l, gradual reveal https://t.co/0ECKE6oUv6, triangle tips and Korok seeds https://t.co/TEcDFwycBB, rectangles that hide https://t.co/oqSp5oMxwv, tower reveal chain https://t.co/E3lTOKWYrD, heat maps before and after https://t.co/Bp1X11Gd7H, visibility ranking of structures https://t.co/xlTargVRHf. — [Gigazine](https://gigazine.net/gsc_news/en/20171004-breath-of-the-wild-design-secret)
- Ghost of Tsushima has no minimap and no waypoint arrow: once a destination is set, the wind blows toward it. Jason Connell says animals and the wind subtly guide players, that following foxes and guide birds came from the goal of a minimal UI, and that the art teams made distinctive trees and mountains that beckon. — [VFX Voice, 2020](https://vfxvoice.com/creating-the-way-of-the-warrior-for-ghost-of-tsushima/); [USgamer](https://www.usgamer.net/articles/ghost-of-tsushima-dev-promises-theres-no-waypoint-to-follow) [s]. Bill Rockenbeck's GDC 2021 talk covers the wind system. — [GDC](https://gdconf.com/news/see-how-ghost-tsushima%E2%80%99s-guiding-wind-came-life-gdc-2021) [s]
- Genshin Impact's Statues of the Seven act as landmarks. — [Wikipedia: Genshin Impact](https://en.wikipedia.org/wiki/Genshin_Impact)
- ABZÛ tested its environments with players so they felt they were exploring but never too lost, guiding them with composition, colour and detail placement. — [80.lv, 2016](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- Underwater precedents already in the water report: Subnautica's trail of breadcrumbs off into the fog instead of quests, Valve's flowing water that cut wrong turns in Left 4 Dead 2's swamps by 17%, and the report's own proposal of glowing landmarks at about 0.7–0.9 of the fog distance plus shelves where the seabed falls into near-black. — [Water report](../../reports/Game%20water%20visuals%20and%20techniques.md)

### Inferences

| Guide | Above water | Underwater equivalent | Cost on Roblox phones |
|---|---|---|---|
| Weenie | A tall, unique silhouette on the skyline | A self-lit or very large landmark inside the fog bubble (about 0.7–0.9 of the fog distance), seen as a glow or a dark silhouette | Cheap (emissive or Neon parts); test whether Atmosphere fogs Neon at the phone's quality level |
| Reveal choreography | Triangle hills and rectangle walls | Ridges, kelp walls and trenches that hide; drop-offs and cave mouths that reveal | Free (layout) |
| Gravity | Many small pulls of graded strength | Prey schools, glints, wrecks and bubble vents at graded brightness and size | Free to cheap; particles are moderate |
| Path brightness | The lit path; Mirror's Edge red | Light shafts, brighter sand trails, flowing particles and currents | Moderate (Beams and particles cost overdraw) |
| Global orientation | Sun and skyline | Surface brightness shows "up"; depth darkens toward danger and reward | Cheap (gradient skybox, depth zones) |
| Living guides | Ghost of Tsushima's foxes and birds | Guide fish or a pod that leads the way | Cheap if pooled |

- Because the fog bubble caps sightlines, the weenie must be close and plentiful: several medium weenies per region instead of one distant castle. Sound (a whale call, a vent's rumble) is the one channel that passes through fog, but I found no source on underwater audio wayfinding, so that point is unsourced inference.
- Atmosphere's Offset trades a silhouetted horizon against blending into the sky; a higher Offset in landmark-heavy zones should keep weenie silhouettes readable (inference from the Roblox guide).
- Questions for judging the two games: what is each region's weenie; how are reveals choreographed; how many pulls of what strength sit in a typical view; and, for Subnautica, how much guidance falls back on HUD beacons rather than the world itself?

### Gaps
- The full Japanese reports (Gamer.ne.jp, Famitsu) were blocked or not fetched; the English accounts are secondhand.
- No primary source found on ABZÛ's currents as navigation, or on underwater audio wayfinding.
- The sources found give no density figures for Breath of the Wild's "gravity" points.

## 5. How do games give regions or biomes a distinct identity (signature colour, shape, light and sound), handle the transitions between them, and use theming and environmental storytelling?

### Takeaway
Distinct regions come from a small, consistent bundle: a signature hue family and light, a signature vocabulary of shape and material, one dominant plant, creature or landmark repeated in mass, and a signature sound, so that any screenshot says where it was taken. Transitions are either hard (a tunnel, bridge, gate or drop-off) or soft (blended planting, fog and music crossfades), and both should be designed rather than left to chance. Theming gives each place a goal and a story told by objects instead of text.

### Cited Findings

**Identity bundles**
- TF2's two team bases contrast on three axes at once: red uses warm colours, natural materials and angular geometry; blue uses cool colours, industrial materials and orthogonal forms. — [TF2 paper, Figure 3](https://steamcdn-a.akamaihd.net/apps/valve/2007/NPAR07_IllustrativeRenderingInTeamFortress2.pdf)
- Ghost of Tsushima: Sony Japan's feedback that the game was not green enough made saturation and bold natural colour a recurring theme, and Connell describes large fields of a single flower and dense forests of a single tree species as ways of giving the game style. — [VFX Voice, 2020](https://vfxvoice.com/creating-the-way-of-the-warrior-for-ghost-of-tsushima/)
- Genshin Impact's seven nations are each ruled by an archon tied to one element, and draw on real cultures (Liyue on ancient China, Fontaine on Industrial Revolution-era Europe); its music differs by region too, with woodwinds for windy Mondstadt and Chinese folk instruments with a pentatonic scale for Liyue. — [Wikipedia: Genshin Impact](https://en.wikipedia.org/wiki/Genshin_Impact)
- Genshin's fog parameters can vary by area. — [Zhenzhong Yi, slide 47](https://docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)
- Hollow Knight's areas each have a distinct look (overgrown Greenpath, dark Deepnest), and late in the game the Forgotten Crossroads becomes the Infected Crossroads, filled with orange goo, so the palette changes with the plot. — [Sportskeeda](https://sportskeeda.com/esports/hollow-knight-an-ode-subtle-storytelling-video-games) [s]; [Game Informer, Oct 2018](https://gameinformer.com/2018/10/16/the-making-of-hollow-knight) [s]
- Maneater gives regions identity with two dials, the fog's extinction and the red subtraction, so swamp water reads amber and open ocean blue; Genshin kept Fontaine's underwater areas bright and clear so players would not feel thalassophobia. — [Water report, section "Underwater games show a small fog bubble"](../../reports/Game%20water%20visuals%20and%20techniques.md)
- Beyond Blue (E-Line Media, 2020) is structured as zones of falling light: a sunlit atoll, a dim twilight zone and an abyssal zone where creatures make their own light. — [Gematsu, Apr 2020](https://www.gematsu.com/2020/04/beyond-blue-for-ps4-xbox-one-and-pc-launches-during-the-week-of-june-8) [s]
- Hungry Shark World (built by FGOL, run by Ubisoft) launched with three worlds, the Pacific Islands, Arctic Ocean and Arabian Sea, and later added the South China Sea, sold as a vibrant urban destination. Under decision D14 this is a genre reference only, never something to copy. — [Pocket-lint](https://www.pocket-lint.com/games/news/ubisoft/137504-what-s-new-in-hungry-shark-world-6-new-features-revealed) [s]; [Ubisoft](https://www.ubisoft.com/en-us/games/hungry-shark-world) [s]

**Transitions**
- Fan and trade writing on Disney parks describes soft transitions hidden in landscaping, berms and graduated directional speakers that keep one land's sound out of the next, area music that changes with the theme, and hard transitions such as the tunnels under the railroad at Disneyland and the bridge between Liberty Square and Frontierland. — [TouringPlans: Transitions between lands](https://touringplans.com/blog/?p=26828) [s]; [MousePlanet](https://mouseplanet.com/walt-disney-world-theming-part-2/774/) [s]
- Unreal Engine 3 blends colour-grading lookup tables over time as the camera moves between volumes. — [UE3 Color Grading docs](https://docs.unrealengine.com/udk/Three/ColorGrading.html) [s]
- The water report recommends changing all four underwater layers with a short tween when the camera enters a new depth zone, never every frame. — [Water report, section "Four cheap layers fake the ocean's colour filter"](../../reports/Game%20water%20visuals%20and%20techniques.md)

**Theming and environmental storytelling**
- Rogers: design top-down from game to world to level to experience; give each attraction a thematic goal (escape for Space Mountain, exploration for Tarzan, education for the Jungle Cruise, a moral for Pirates of the Caribbean); foreshadow with posters; Peter Pan's "illusional narrative" swaps an animation once the rider looks away, which keeps production cheap; the Indiana Jones queue's puzzles and hieroglyphs are story elements, not gates. — [Doctorow's notes, 2009](https://craphound.com/disneylandleveldesign.txt)
- Journey's ruins and wall art show the rise and fall of a civilisation that mirrors the player's own journey, and the team designed the game like a Japanese garden, removing anything that did not serve the intended emotion and aiming to make the player feel small. — [Wikipedia: Journey](https://en.wikipedia.org/wiki/Journey_(2012_video_game))
- Firewatch gives more texture detail to the objects that matter to the story. — [Thumbsticks, 2015](https://www.thumbsticks.com/gdc-2015-the-art-of-firewatch)
- Subnautica builds dread from ambiguous shapes in the fog, and BioShock frames its ocean through Rapture's windows. — [Water report, section "Underwater games show a small fog bubble"](../../reports/Game%20water%20visuals%20and%20techniques.md)

### Inferences
- A zone identity card for a shark game (inference): one hue family for water, fog and grade; one light signature (shafts, caustics, glow or darkness); one or two shape motifs (rounded coral, jagged basalt, geometric wreck); one hero plant or animal species repeated in mass (the Tsushima rule); one ambient sound bed. All of it is free to cheap if the mass-repeated asset is a single pooled mesh.
- Transitions underwater (inference): the hard ones are drop-offs, cave mouths, thermoclines and kelp walls; the soft ones are blend bands about 10–20 seconds of swimming long, in which Atmosphere and ColorCorrectionEffect tween between zone presets. A hard transition can also hide a streaming or quality change.
- Questions for judging the two games: write out each region's bundle (hue, light, shape, hero species, sound); check whether transitions are gates or blends; check whether the environmental storytelling rides on objects or on text.

### Gaps
- No primary developer source was found on Hollow Knight's per-area palettes; the Disney transition material comes from fan and trade sites.
- No published art-direction write-ups were found for Hungry Shark World or Beyond Blue.

## 6. What do stylised underwater games teach about colour, light and readability in water (ABZÛ and Matt Nava's GDC art-direction talk, with Endless Ocean, Beyond Blue, Maneater and Hungry Shark World as genre references)?

### Takeaway
The genre's lessons converge: do not simulate scuba diving, communicate the dream of the ocean; control mood by how far players can see; keep the image readable by reducing species to their iconic features; build the game as an emotional curve of light, colour and sound (ABZÛ) or as a descent through light zones (Beyond Blue); let sea life and filtered sunlight carry the atmosphere (Endless Ocean); and give regions identity with two cheap dials (Maneater). The colour physics and fog techniques are in the water report; this section adds the structure and art direction.

### Cited Findings
- Matt Nava's GDC 2017 talk "Creating the Art of ABZÛ" covered the game's art style and the processes Giant Squid developed to create it; the recording is free on GDC's YouTube channel. — [GDC Vault](https://www.gdcvault.com/play/1024409/Creating-the-Art-of-ABZ) [s]; [Game Developer](https://gamedeveloper.com/art/video-creating-the-striking-underwater-seascapes-of-i-abzu-i-) [s]
- In his 2016 80.lv interview Nava says the goal was to communicate the dream of the ocean rather than simulate diving; that mood comes largely from lighting, atmospheric density and colour; that light, colour and sound form an emotional curve; that species are reduced to their most iconic features for a stylised representation; that the stylised look keeps busy scenes parsable; and that playtests checked players felt they were exploring without getting too lost. — [80.lv, 9 Dec 2016](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- The water report adds ABZÛ's custom lighting built from Unreal Engine 4's source so artists could paint the world, its schools of tens of thousands of fish animated in their materials, Maneater's red subtraction, fog dials, heavy bloom and reverse-LOD fish schools, Pixar's never-grey Finding Nemo, and Beyond Blue's bioluminescent creatures in pitch-black water. — [Water report, section "Underwater games show a small fog bubble"](../../reports/Game%20water%20visuals%20and%20techniques.md)
- Beyond Blue tried to reproduce how light and sound behave differently underwater, and gives the player photo and sound filters that show what marine life perceives. — [GamingTrend E3 2018 preview](https://gamingtrend.com/previews/dive-in-with-our-beyond-blue-e3-2018-preview/) [s]. Its descent runs from a sunlit atoll through a twilight zone to an abyss lit only by its creatures. — [Gematsu, 2020](https://www.gematsu.com/2020/04/beyond-blue-for-ps4-xbox-one-and-pc-launches-during-the-week-of-june-8) [s]. It was previewed as bringing the BBC's nature series to games. — [Push Square, Apr 2019](https://www.pushsquare.com/news/2019/04/hands_on_beyond_blue_helps_bring_bbcs_nature_series_to_gaming) [s]
- Reviews of Endless Ocean (Arika, Wii, 2007–08) broadly credit its detailed, varied fish and the sunlight filtering through the water for a soothing mood, while calling its seabed landscapes somewhat repetitive, its human models blocky and its sparse sound effects fitting for a dive. — [Nintendo World Report](https://www.nintendoworldreport.com/review/15194/endless-ocean-wii) [s]; [GamesRadar](https://gamesradar.com/endless-ocean-review) [s]; [Nintendo Life](https://www.nintendolife.com/games/wii/endless_ocean/review) [s]
- Hungry Shark World's maps are listed under question 5; neither its studio nor Maneater's has published how its surface effects work. — [Water report, section "Water physics splits into true simulation, coupled oceans and convincing fakes"](../../reports/Game%20water%20visuals%20and%20techniques.md)

### Inferences
- For a stylised mobile shark game (inference): sea life is the spectacle, so spend the budget on pooled fish schools rather than seabed detail (Endless Ocean); treat each depth zone as one beat of the colour script (Beyond Blue, ABZÛ); keep prey readable against the fog by value (ABZÛ, Valve); give each region two cheap dials, an Atmosphere preset and a ColorCorrectionEffect preset (Maneater).
- Brightness is a design choice tied to the audience: a bright, clear default with darkness as a payoff (Genshin's Fontaine, Beyond Blue's abyss) suits a young audience better than constant murk.

### Gaps
- The ABZÛ GDC talk itself was not accessible, so its specific colour and zone techniques are unconfirmed.
- No primary art-direction sources were found for Beyond Blue, Endless Ocean or Hungry Shark World.

## 7. How do tone mapping and colour grading shape a game's colour (ACES versus filmic versus custom curves, LUTs per region or time of day), what are the common mistakes, and where do stylised and realistic rendering differ?

### Takeaway
The tone mapper is the last colour decision in every frame: it squeezes scene light into display range and changes saturation and hue on the way (ACES skews bright colours toward yellow, cyan and magenta, AgX is deliberately less saturated, Hable's filmic curve is a tunable toe and shoulder). Stylised games often choose or simulate their own curve, as Genshin did when it rejected ACES as off-style and re-created the hue shifts its artists relied on, and then grade with lookup tables that cost almost nothing and blend between regions and times of day. The common failures are a global tint that turns everything one hue (the 2005–13 "piss filter"), washed-out greys from flat curves or blanket desaturation, and oversaturation that erases the saturation hierarchy. The sources agree that stylisation is a readability and production strategy, not only a look.

### Cited Findings

**Tone curves**
- John Hable's 2010 comparison of operators: linear with gamma (a fixed exposure followed by pow 1/2.2), Reinhard's x/(1+x), Duiker's log-space film curve, Jim Hejl and Richard Burgess-Dawson's optimised formula, and his own Uncharted 2 curve with constants A 0.15, B 0.50, C 0.10, D 0.20, E 0.02, F 0.30 and white point W 11.2. — [Filmic Worlds, 5 May 2010](http://filmicworlds.com/blog/filmic-tonemapping-operators/)
- Filmic curves are S-curves with a toe (shadow lift) and a shoulder (highlight roll-off) tuned to imitate film. — [Aximmetry docs](https://aximmetry.com/learn/virtual-production-workflow/obtaining-graphics-and-virtual-assets/creating-content-in-aximmetry-se/post-processing-in-aximmetry-se/tone-mapping-methods/) [s]
- ACES's "Notorious Six": tone curves applied per channel push bright colours toward the three primaries and three secondaries, giving, for example, unnaturally yellow sunsets; ACES 2.0 adds gamut mapping to preserve hue. — [ACES Central forum: hue skew](https://community.acescentral.com/t/clarification-about-hue-skew-and-path-to-white/4717) [s]; [ACES Central: validity of ACES criticisms](https://community.acescentral.com/t/validity-of-aces-criticisms/4579?page=2) [s]
- Practitioners report that ACES 1.3 shifts overexposed colours toward orange and then yellow, that AgX's base look is less saturated than ACES by design, that swapping tone mappers on a finished scene needs re-grading, and that toggling the tone mapper is a quick way to tell scene problems from curve problems (which page says which is uncertain). — [Stefan Groenewoud, ArtStation](https://stefangroenewoud.artstation.com/blog/2Ap3z/day-23-deep-dive-tone-mapping) [s]; [Blender Artists](https://blenderartists.org/t/dealing-with-aces-agx-srgb/1480752/7) [s]

**Grading and lookup tables**
- Genshin Impact rejected ACES because it did not fit the game's style, simulated in a shader the hue shift its artists had relied on from the old tone curve so assets needed no changes, authors its grading LUTs in external software at a cost under 0.05 ms, and skips SDR tone mapping, grading and gamma on its HDR10 output. — [Zhenzhong Yi, slides 77–80](https://docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)
- Naughty Dog's 2016 tech-art talk encodes the artistic grade and the tone-mapping curve together in one HDR LUT. — [Naughty Dog, Advances in Real-Time Rendering 2016](https://www.advances.realtimerendering.com/other/2016/naughty_dog/NaughtyDog_TechArt_Final.pdf) [s]
- Unreal Engine 3 blends LUTs over time between volumes, but a weighted blend cannot layer effects, such as a tint on top of an environment LUT. — [UE3 Color Grading docs](https://docs.unrealengine.com/udk/Three/ColorGrading.html) [s]
- Factorio keys colour LUTs to the time of day and interpolates between neighbouring entries. — [Factorio API: DaytimeColorLookupTable](https://lua-api.factorio.com/latest/types/DaytimeColorLookupTable.html) [s]
- GDC 2019's "LUTious Color: Grading for Games" is an introduction to colour-grading analysis and techniques in games. — [GDC Vault](https://www.gdcvault.com/play/1026004/LUTious-Color-Grading-for) [s]
- On Roblox, the Default tone mapper gives vivid colours and high contrast against the flatter, less saturated Retro preset, and ColorCorrectionEffect's TintColor scales the channels of every pixel, the player's shark included, and can be applied to one player through the camera. — [Water report, sections "Glints carry the surface" and "Four cheap layers"](../../reports/Game%20water%20visuals%20and%20techniques.md)

**Common mistakes**
- The "piss filter" was a golden-yellow grade common in seventh-generation console games from about 2005 to 2013, such as Deus Ex: Human Revolution, Fallout 3, Resident Evil 5 and Metal Gear Solid 4 (a meme-site source of low authority). — [Know Your Meme](https://amp.knowyourmeme.com/memes/piss-filter) [s]. PC Gamer reports players modding the yellow filter out of Assassin's Creed Black Flag Resynced. — [PC Gamer](https://www.pcgamer.com/games/assassins-creed/you-can-mod-out-the-yellow-filter-in-assassins-creed-black-flag-resynced/) [s]
- Pixar refused real water's fade to grey to keep Finding Nemo's sea saturated, and Valve lightened Left 4 Dead's darker, more accurate fog because silhouettes stopped reading. — [Water report](../../reports/Game%20water%20visuals%20and%20techniques.md)
- A convincing black-and-white mode was hard to make for Ghost of Tsushima precisely because the game leans so heavily on saturated colour. — [VFX Voice, 2020](https://vfxvoice.com/creating-the-way-of-the-warrior-for-ghost-of-tsushima/)

**Stylised versus realistic rendering**
- Genshin's rendering talk names its target as "Fresh, bright, clean, anime-like" rather than dirty, noisy and dark, says that impressive technology does not necessarily suit the style, and makes mobile its primary development platform with a separate mobile pipeline. — [Zhenzhong Yi, slides 9, 12 and 14](https://docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)
- Sea of Thieves rejected the ray-marched clouds of photorealistic games for performance and artistic control and sharpened its distant clouds into cartoon-like shapes. — [Ang et al., SIGGRAPH 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf). Rare started its water from a photorealistic base precisely so artists could stylise it. — [Water report](../../reports/Game%20water%20visuals%20and%20techniques.md). The team aimed for a look recognisable but timeless and landed on a slightly wonky, painted style. — [Checkpoint Gaming, Nov 2017](https://checkpointgaming.net/features/2017/11/pax-aus-2017-sea-of-thieves/) [s]
- Ghost of Tsushima did not aim for pure realism; it found its style through colour choices grounded in reference trips to the island. — [VFX Voice, 2020](https://vfxvoice.com/creating-the-way-of-the-warrior-for-ghost-of-tsushima/). Its renderers call the result "stylized realism". — [Patry 2021](https://www.advances.realtimerendering.com/s2021/jpatry_advances2021.pdf) [s]
- Breath of the Wild's painterly style combined realism with playability, because Wind Waker's look told lies too big for a physics-driven world. — [TweakTown](https://www.tweaktown.com/news/63954/legend-zelda-breath-wild-art-style-explained/index.html) [s]
- TF2 chose an illustrative style to stand apart from photorealistic shooters and to keep players readable, and argues that photorealistic detail can overwhelm composition. — [TF2 paper](https://steamcdn-a.akamaihd.net/apps/valve/2007/NPAR07_IllustrativeRenderingInTeamFortress2.pdf)
- ABZÛ's stylisation is what keeps its crowded scenes parsable. — [80.lv, 2016](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)

### Inferences

| Decision | Recommendation for a stylised Roblox phone game | Cost |
|---|---|---|
| Tone curve | Pick Roblox's tone-mapper preset early (Default for vivid colour) and author every colour under it; never swap it late | Free |
| Grade per zone and time of day | Tweened ColorCorrectionEffect presets (brightness, contrast, saturation, tint) instead of LUTs; I found no documented Roblox LUT support | Cheap |
| Saturation | Keep the hierarchy in the assets; global grades only nudge it | Free |
| Mistake checks | A greyscale test for value, a one-hue test (hue spread per zone), and a check on a phone screen at the lowest quality level | Free |

- Avoiding "everything one hue": because a tint multiplies every pixel, a strong zone tint also tints the player, prey and blood (water report). Keep zone tints mild and push each zone's hue through fog colour and materials instead.
- Questions for judging the two games: which tone curve does each appear to use (hue skews in bright fire or skies suggest ACES); is the grade per region or per time of day; does the stylisation serve readability; what happens to the image at low settings on phones?

### Gaps
- Hable's companion posts on Reinhard's desaturation and the filmic curve's saturated blacks were not fetched.
- No authoritative study of brown or grey grading in 2000s games was found; the "piss filter" sources are a meme site and enthusiast press.
- Roblox's full grading feature set (including any LUT support) was not checked in this pass beyond what the water report documents.
