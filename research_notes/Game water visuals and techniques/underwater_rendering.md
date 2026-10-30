# Underwater rendering: how games make underwater scenes look good

Research notes, 2026-10-30. Scope: underwater visual techniques and art direction in shipped games, mapped to a stylized Roblox shark game on low/mid phones. That game has no custom shaders, only Atmosphere, Lighting fog, post-processing effects (ColorCorrection, Blur and others), ParticleEmitters, Beams, Trails, Textures and meshes.

Source tags:
- **[primary]**: a developer statement or official documentation.
- **[secondary]**: press, reviews or third-party documentation.
- **[community]**: forum posts.
- **(search summary)**: seen only in a search engine's summary, not on the opened page. These findings are weaker.

Project context: [wiki/systems/rendering.md](../../wiki/systems/rendering.md) already decides on a fog bubble of about 120–200 studs, colour shifts by depth zone, marine snow and rare huge silhouettes. [wiki/systems/water.md](../../wiki/systems/water.md) plans the surface mesh, the crossing switch and pooled splashes. The earlier [mobile_rendering_performance.md](../Roblox%20shark%20game%20mobile%20tech%20stack/mobile_rendering_performance.md) notes cover Roblox lighting and post-processing costs. These notes add the game case studies and the techniques behind them.

## 1. Case studies: what each game does underwater, and why it works

### Takeaway
The best-looking underwater games don't simulate the ocean. They art-direct three things and keep the image readable:
- how far you can see (the murk),
- what colour the light is (graded by depth and region),
- what fills the space near the camera (fish, particles and light shafts).

ABZÛ and Maneater are the closest models for a stylized shark game:
- **ABZÛ:** murk painted per area, species simplified to their iconic features, and huge, cheap schools of fish.
- **Maneater:** red removed by the colour grade, water colour per region, and fish schools that exist only near the player.

Subnautica and Dredge show how fog, together with information the game holds back, makes a small visible bubble feel deep and dangerous.

### Cited Findings

#### ABZÛ (Giant Squid, 2016, Unreal Engine 4)
- **Goal and stylization:** The goal "was not to simulate scuba diving, but to communicate the majestic 'dream' of the ocean." **[primary]** Matt Nava, creative director — [80.lv interview](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- **Clarity:** A key challenge was balancing "visual noise versus clarity" in areas crowded with fish, kelp, particles, seagrass and coral. "The stylized look was both aesthetic and also very functional in keeping the image parsable." **[primary]** — [80.lv interview](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- **Species simplified:** Real species were reduced to their most iconic features, because each real fish is "infinitely complex" in movement, behaviour and appearance. **[primary]** — [80.lv interview](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- **Mood tools:** Lighting, atmospheric density and colour were the main tools for mood. How far the player can see into the murk strongly affects their emotional state. **[primary]** — [80.lv interview](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- **Fish rendering:**
  - Most fish are animated by mathematical motion in their materials plus morph-target posing, not skeletal rigs. This allowed "schools of tens of thousands of fish". **[primary]** — [80.lv interview](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
  - UE4 was extended with custom features for rendering large fish groups, volumetric undersea murk and light rays. **[primary]** — [80.lv interview](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- **Painted murk:** Engineer Derek Cornish said standard engines are built for air, and thick fog only works underwater to a degree: "But we wanted to allow the artists to essentially paint the world." The team used UE4's source code to build custom underwater lighting. **[primary]** — [PCGamesN interview](https://www.pcgamesn.com/abzu/abzu-journey-developer-interview)
- **Kelp:** Cornish: "Every single leaf, every bit of kelp is independently simulated and can interact with divers or creatures in the game." **[primary]** — [PCGamesN](https://www.pcgamesn.com/abzu/abzu-journey-developer-interview)
- **Real life is enough:** Lead programmer Brian Balamut: "The ocean is alien enough, we don't need to make things up." **[primary]** — [PCGamesN](https://www.pcgamesn.com/abzu/abzu-journey-developer-interview)
- **What the player sees:** PCGamesN describes:
  - a bright, colourful ocean in soft blues and greens;
  - "shafts of light" the player drifts through;
  - small fish that fall in behind the player "like iron filings around a magnet";
  - a food chain "dominated by bigger predators you can cling to and steer".

  **[secondary]** — [PCGamesN](https://www.pcgamesn.com/abzu/abzu-journey-developer-interview)
- **GDC 2017 talk:** Nava's talk "Creating the Art of ABZÛ" covered animating "vast amounts of fish", simulating large dynamic kelp forests, modelling undersea lighting and atmospherics, and terrain authoring flexible enough for "near constant large scale revision". **[secondary]** — [Game Developer write-up](https://gamedeveloper.com/art/video-creating-the-striking-underwater-seascapes-of-i-abzu-i-); [GDC Vault](https://www.gdcvault.com/play/1024409/Creating-the-Art-of-ABZ)
- **Guiding the player:** Composition, colour and detail placement guide players. Playtesting made sure they "never felt too lost". **[primary]** — [80.lv interview](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- **Godot's write-up of the fish technique:** Godot's docs describe the technique "used in the game ABZU": static instanced meshes animated in the vertex shader.
  - The motion is four cosine waves: side-to-side, pivot, a wave travelling along the spine, and a twist.
  - Each instance gets a time offset so a school doesn't look "robotic".

  **[secondary] (search summary)** — [Godot docs: Animating thousands of fish](https://docs.godotengine.org/en/stable/tutorials/performance/vertex_animation/animating_thousands_of_fish.html)

#### Subnautica (Unknown Worlds, 2018) and Below Zero (2021)
- **Fear of the unknown:** The developers call "fear of the unknown" the most fundamental fear the game targets, portrayed "at all times". Shapes in the water stay ambiguous: "Is that a big creature in the distance? Will it eat me?" Most turn out harmless, "but not always". **[primary]** — [PlayStation Blog, Unknown Worlds (2018)](https://blog.playstation.com/2018/11/20/terror-in-the-deep-sea-of-subnautica/)
- **Fog and terrain:**
  - Instead of quests, the game "leaves a trail of breadcrumbs off into the fog".
  - Reefs give way suddenly: "the ocean floor suddenly drops off into an abyss".
  - Terrain is "gently sloping down into the depths".
  - Night at the surface and deep dives supply darkness.
  - Scale comes from "giant underwater mushroom forests" and serpents "thicker and longer" than a sunken school bus.

  **[primary]** — [PlayStation Blog](https://blog.playstation.com/2018/11/20/terror-in-the-deep-sea-of-subnautica/)
- **Darkness with depth:** A reviewer: "The light filtering in from the surface slowly dims to a complete and terrifying darkness." **[secondary] (search summary)** — [Corrosion Hour review](https://www.corrosionhour.com/subnautica-review/)
- **Kelp Forest:** Its slightly green water reduces the field of vision. **[secondary] (search summary)** — [Revere Lantern podcast write-up](https://reverelantern.com/podcasts/2016/09/20/subnautica-offers-unusual-aquatic-adventures/)
- **Player forum on murk:**
  - The water is "quite clear": you "can see for a very far distance (up to a fifth of the entire map ahead in some biomes)".
  - The water fog in most biomes stops a decent way beyond the distance where entities un-render, so denser fog could hide pop-in.
  - A suggestion: very dark water suits tight spaces (Kelp Caves, Shipwrecks), and open areas should be lighter.

  **[community] (search summary)** — [Unknown Worlds forums: "Making the Case for Murkiness"](https://forums.unknownworlds.com/discussion/comment/2399383)
- **Green water:** Asked about physically accurate fog, the Unknown Worlds developer "Flayra" replied that such values hold for some water bodies, but "there are many water bodies that fog green due to high concentrations of chlorophyll based single cellular organisms". **[community, developer reply] (search summary; the exact post URL isn't confirmed)** — [Unknown Worlds forums thread](https://forums.unknownworlds.com/discussion/comment/2181383/)
- **No official tech write-up:** No official write-up of Subnautica's water or fog rendering was found. A 2025 Unity forum thread asking how it's done got only guesses, such as "probaly just some simple fog with a tint". The posters claim no inside knowledge. **[community]** — [Unity Discussions](https://discussions.unity.com/t/subnautica-water-shaders-and-effects/1637842)

#### Maneater (Tripwire, 2020, Unreal Engine 4): the shark game closest to ours
All findings in this section come from game director Bill Munk's breakdown. **[primary]** — [80.lv: Sharks and Blood](https://80.lv/articles/sharks-and-blood-how-maneater-was-developed)
- **Red removed:** Red light is removed to mimic real scattering, by "subtracting the red channel contribution using post-process color grading".
- **Lighting:** Heavy post diffuse bloom softens the look. Volumetric fog and shadowing make the world's lights and local lights interact with the water. Light shafts show along sewer tunnel walls, and at sunset "long tree shadows pierce the swamp water".
- **Region identity comes from two settings:**
  - a volume fog extinction scale that varies with the water type and how dirty it is;
  - the red subtraction.

  Muddy swamp water is more amber because of suspended dirt, and the open ocean is bluer.
- **Waterline:**
  - A material function uses absolute world position to blend between opaque and transparent, so particles fade as they cross the waterline.
  - A custom Cascade module stops particles spawning while crossing the waterline, "for performance".
  - Above-water and below-water effects are timed to hand off to each other.
- **Underwater blood:** "volumetric cloud emitters, animated smoke ribbons, small masked particulate particles, and animated smoke textures for impacts". The volumetric particles blend with the underwater fog lighting and "fill more space with less particle count". The same flipbook ribbon material is reused for smoke, oil and radioactive goop.
- **Above-water blood:**
  - Dissolving masked materials also serve as splashes, to limit overdraw on the ocean plane.
  - A custom sort orders particles by their position relative to the ocean plane.
  - Blood pools are a mask-driven colour channel on the ocean surface material.
- **Fish use Unreal's LOD system in reverse:**
  - The farthest LOD switches the system on.
  - A middle LOD spawns an idle school in a designated volume.
  - The nearest LOD makes the fish "escape" in various directions.
  - A culling system keeps the emitters active only within a set range.
- **Scalability:** Every effect has high, medium and low resolution-scaled emitters, chosen by a detail-mode bitmask. The lowest tier uses additive or dithered masked materials.
- **Readability:** Rival apex predators give "tells" before they attack. All animation was hand-keyframed from studies of shark fins and real footage.

#### Beyond Blue (E-Line Media, 2020)
- **Origins:** It was made with BBC Studios' *Blue Planet II* team and with scientists. **[secondary] (search summary)** — [TechRaptor](https://techraptor.net/gaming/features/beyond-blue-e-line-bbc-collaboration)
- **Bioluminescence:** Launch coverage mentions bioluminescent creatures glowing in otherwise pitch-dark water. **[secondary] (search summary)** — [Gematsu](https://www.gematsu.com/2020/04/beyond-blue-for-ps4-xbox-one-and-pc-launches-during-the-week-of-june-8)
- **Switch version:** Reviewers praised its clarity, but one argued that more accurate lighting could have reduced its pop-in. **[secondary] (search summary)** — [Pure Nintendo](https://purenintendo.com/review-beyond-blue-nintendo-switch/)

#### Endless Ocean Luminous (Arika / Nintendo, 2024, Switch)
- **Reception:** Reviews praise the look but not the game: "looks fantastic, but is ultimately a disappointing dive". Other reviews note the Switch's limits. **[secondary]** — [The AU Review](https://www.theaureview.com/games/endless-ocean-luminous-is-a-disappointing-dive/); [Nintendo Life review round-up](https://nintendolife.com/news/2024/04/round-up-the-reviews-are-in-for-endless-ocean-luminous)

#### Hungry Shark Evolution / World (Future Games of London / Ubisoft, mobile)
- **Studio and engine:** Future Games of London was founded in 2009 and bought by Ubisoft in 2013. The first Hungry Shark game came out in 2012. Wikipedia's series infobox lists Unity. **[secondary] (search summary)** — [Wikipedia: Hungry Shark](https://en.wikipedia.org/wiki/Hungry_Shark)
- **Downloads:** Hungry Shark World (2016) passed 10 million downloads in its first six days. **[secondary]** — [MCV/Develop](https://www.mcvuk.com/development-news/hungry-shark-world-gobbles-up-10m-downloads-in-first-week/)

#### Sea of Thieves (Rare, Unreal Engine 4)
- **Water:** Despite heavily stylised visuals, Rare made water behave as realistically as possible. It gave different forms of water different behaviours, and keeps the waves synchronised for every player. **[secondary]** — [MCV/Develop on Rare's dev diary](https://www.mcvuk.com/development-news/rares-sea-of-thieves-started-with-photorealistic-water/)

#### BioShock (Irrational, 2007)
- **Water team:** Irrational hired a dedicated water programmer and a water artist. **[secondary] (search summary)** — [Giant Bomb](https://www.giantbomb.com/wd/3030-17280/)
- **Leaks:** Ocean windows crack and spurt jets of water, and tunnel sections collapse with containment doors bowing and leaking. **[secondary] (search summary)** — [Shacknews: Water in BioShock](https://www.shacknews.com/article/46753/water-in-bioshock)
- **Windows on the ocean:** Rapture's windows and observation areas expose the player to the surrounding ocean. **[secondary] (search summary)** — [Wikipedia: Rapture](https://en.wikipedia.org/wiki/Rapture_(BioShock))

#### Song of the Deep (Insomniac, 2016, 2D)
- **Layers:** Ted Price said a 2D underwater world with "lots of layers in terms of visuals" gives "a lot of artistic options". **[primary] (search summary; Xbox Wire or GameSpot, exact page not confirmed)** — [Xbox Wire](https://news.xbox.com/2016/03/17/insomniacs-song-of-the-deep-explores-life-under-the-sea/)
- **Parallax:** "Layers and layers of parallax ocean and Gaelic imagery" tell the story of a lost civilization reclaimed by nature. **[secondary]** — [PC Gamer preview](https://www.pcgamer.com/uk/song-of-the-deep-preview)
- **Colour and light:** "Deep blues coalesce with translucent lights." **[secondary]** — [CGMagazine review](https://www.cgmagonline.com/review/song-of-the-deep-ps4-review/)

#### Dave the Diver (Mintrocket, 2023)
- **Mixed 2D and 3D:** Pixel art is mixed with 3D artwork, for example in the backgrounds of the underwater sections. Director Jaeho Hwang said mixing 3D objects into the background "felt much deeper and looked unique". Making 3D sea creatures was "the most difficult task for us, making 2D Dave fight 3D sharks". **[primary]** — [Game Developer interview](https://www.gamedeveloper.com/design/dave-the-diver)

#### Dredge (Black Salt Games, 2023, Unity): a surface game, but its fog lessons transfer
All findings in this section are from 3D art director Michael Bastiaens unless noted. **[primary]** — [Game Developer: Leveraging the unseen in Dredge](https://www.gamedeveloper.com/production/leveraging-the-unseen-to-turn-players-worst-fears-against-them-in-dredge)
- **Fog:**
  - Fog is "quite limiting in terms of being able to see how far you're going".
  - The team wrote a custom fog shader centred on the player rather than the camera, because Unity's default was too restrictive.
  - The fog shader touches most materials, so each material was tuned for the "fade off".
- **Day and night:** Days are calm and open. At night, "everything becomes incredibly claustrophobic once the fog comes in".
- **Holding back:** The biggest monsters were withheld: "the longer we could keep things unknown or unpredictable, the better." Once monsters are fully visible, "they almost lose their impact".
- **Faked rising creatures:** Big creatures below the surface are static. A slider that refracts the creature makes it look as if it is rising.
- **Low poly:** The team chose low poly partly for time, for its clean, crisp edges, with detail modelled into the geometry. **[primary] (search summary)** — [Unity: Crafting DREDGE's cozy atmospheric horror](https://unity.com/resources/crafting-dredge-cozy-atmospheric-horror)

#### Far Cry and Assassin's Creed diving
- No source describing how either series renders its diving sections was found (see Gaps).

### Inferences
- **Why these games work:** None of them shows more than a small bubble. They all spend their effort on:
  1. the colour of that bubble (by depth and region);
  2. life and motion inside it (schools, particles, shafts);
  3. hints at what lies beyond it (silhouettes, drop-offs, breadcrumbs into the fog).

  ABZÛ and Maneater both treat the grade as art direction, not physics: ABZÛ "paints" the murk, and Maneater subtracts red and tints regions amber or blue.
- **What to copy in spirit**, each built only from Roblox's built-in tools:

  | From | Idea | Roblox tools | Cost |
  |---|---|---|---|
  | ABZÛ | Murk distance as an emotional dial. A distinct colour per area. Iconic, simplified species. Schools that react to the player. | Atmosphere Density and Color per zone or area. Low-poly, readable fish. Pooled anchored fish (already planned). | Low |
  | Maneater | Remove red with the grade. Amber for murky water, blue for open ocean. Fish schools only near the player. Every effect in three quality tiers. | `ColorCorrectionEffect.TintColor` with R < G < B. Atmosphere Color per region. A fish render radius. Effect tiers like the water tiers. | Low |
  | Subnautica | Breadcrumbs into the fog. Sudden drop-offs into an abyss. Ambiguous large shapes in the distance. Darkness with depth. | Landmarks at the fog edge. Terrain cliffs. Dark low-poly silhouettes. Zone darkening. | Low |
  | Dredge | Fog tightens at night or in danger zones. Hold back the big reveal. Fake a "rising" creature. | Tween Atmosphere Density. A reveal schedule. Tween a silhouette in from deep fog. | Low |
  | BioShock | Frame the ocean through openings; the ocean as a pressure or threat. | Ruins and wrecks with openings onto the blue. | Low |
  | Song of the Deep, Dave the Diver | Layered depth: simple shapes far away, detail up close; mixed fidelity. | Rows of silhouette meshes at stepped distances, fogged progressively. | Low |
  | Beyond Blue | Bioluminescent light shows in dark zones. | Neon or emissive masks, additive particles. | Low to medium |
  | Sea of Thieves | Stylized look, but water that behaves consistently and in sync for everyone. | The server-time swell already in water.md. | n/a |

- **Hungry Shark is a reference to avoid.** It shows that a mobile shark game can be a mass-market hit, but [D14](../../wiki/decisions.md#d14-name-and-originality) forbids copying its name, sharks, UI, maps or audio. Its specific look shouldn't be a reference.

### Gaps
- **Far Cry and Assassin's Creed:** No developer or technical source was found for their underwater sections (AC IV's diving bells, AC Odyssey's diving, Far Cry's diving). The searches weren't done in depth, for lack of time.
- **Subnautica and Below Zero:** No official technical source on their fog, absorption, caustics or surface rendering. Below Zero wasn't covered separately.
- **Subnautica 2 (Unreal Engine 5):** Only fan-wiki and press snippets about "darkening water" and UE5 lighting were found. The Creative Bloq article couldn't be read.
- **Others with no primary rendering source:** Beyond Blue, Endless Ocean Luminous, Hungry Shark (art direction and mobile rendering), Song of the Deep (beyond press quotes), and Sea of Thieves underwater.
- **Unverified fish claim:** A search snippet claimed ABZÛ's simplified fish animation "multiplied the number of fish possible on screens by 10". The PCGamesN article doesn't contain it, so it's unverified.
- **The ABZÛ GDC talk itself** (video only) wasn't watched. Its specific tricks for fog colour volumes, light rays and caustics are not captured here.

## 2. Techniques: how each underwater effect works, and its Roblox equivalent

### Takeaway
- **Physics:** Real water removes red first: most of it within about 10 m, nearly all by 40 m. Below that only blue is left, and light dims fast with depth.
- **Engines:** Engines fake this with distance fog (the light path) plus a colour grade (depth). Maneater does exactly that in its post-process grade.
- **Roblox:** Atmosphere covers the fog half, and `ColorCorrectionEffect.TintColor` covers the grade half; it literally scales each RGB channel. Light shafts become additive Beams, caustics become scrolled Textures or flat Beams, and the bright Snell's-window disc overhead becomes a camera-following mesh.
- **What Roblox can't do** is anything per-pixel: real refraction, a true waterline split, caustics on moving creatures, or volumetric shadows. Fake those or drop them.

### Cited Findings

#### The physics behind the look (light absorption by wavelength)
- **The first 10 m:** Water absorbs "more than 50 percent of the visible light energy" within the first 10 m.
- **Red:** Red light is absorbed most readily, and red fish look nearly black at about 20 m. At 40 m, seawater has absorbed "nearly all the red visible light". A diver there without a flashlight sees only shades of blue.
- **100 m:** In clear tropical water, "only about 1 percent of visible light" reaches 100 m, mostly blue.
- **Zones:** The euphotic zone reaches about 80 m in clear tropical water. The disphotic zone may extend to about 800 m.

  **[secondary, university course]** — [University of Hawaiʻi: Light in the Ocean](https://manoa.hawaii.edu/exploringourfluidearth/physical/ocean-depths/light-ocean)
- **Colour by depth:** Red is absorbed in the upper 10 m, orange by about 40 m, and yellow before 100 m. **[secondary] (search summary)** — [Introduction to Oceanography, 6.5 Light](https://pressbooks.ccconline.org/introduction-to-oceanography/chapter/6-5-light/)
- **Order of absorption:** Blue is absorbed least and penetrates deepest. Water absorbs infrared, red and ultraviolet first. **[secondary] (search summary)** — [Live Science, citing NOAA and NASA](https://www.livescience.com/44205-why-is-the-ocean-blue.html)
- **Green water:** Chlorophyll-rich water "fogs green". **[community, developer reply] (search summary)** — [Unknown Worlds forums](https://forums.unknownworlds.com/discussion/comment/2181383/)

#### Distance fog and colour grading
- **Maneater** removes red with the colour grade and sets each region's identity with a fog extinction scale: amber swamp, blue ocean. **[primary]** — [80.lv](https://80.lv/articles/sharks-and-blood-how-maneater-was-developed)
- **ABZÛ** uses custom volumetric murk that artists "paint". **[primary]** — [80.lv](https://80.lv/articles/interview-with-the-creative-director-of-abzu/); [PCGamesN](https://www.pcgamesn.com/abzu/abzu-journey-developer-interview)
- **Dredge** uses a custom fog centred on the player. **[primary]** — [Game Developer](https://www.gamedeveloper.com/production/leveraging-the-unseen-to-turn-players-worst-fears-against-them-in-dredge)
- **Crest** (a widely used Unity ocean system) applies underwater fog as a full-screen pass with a "Depth Fog Density Factor". Its example script "reduces environmental lighting with depth underwater". **[secondary, third-party docs]** — [Crest docs: Underwater](https://crest.readthedocs.io/en/4.23.0/user/underwater.html)
- **Roblox Atmosphere:**
  - **Density** is the amount of particles in the air; higher values obscure more objects and terrain. "Note that density does not **directly** affect the skybox."
  - **Offset** "Controls how light transmits between the camera and the sky background". A low Offset may cause "ghosting", where the skybox shows through objects.
  - **Color** works best with a higher Haze. **Decay** needs Haze and Glare above 0.
  - "Fog properties are hidden when Lighting contains an Atmosphere object."

  **[primary]** — [Atmosphere reference](https://create.roblox.com/docs/reference/engine/classes/Atmosphere)
- **Roblox post-processing:**
  - ColorCorrectionEffect has Brightness, Contrast, Saturation and TintColor, which "sets how much the RGB channels of pixels scale".
  - ColorGradingEffect has TonemapperPreset (Default or Retro).
  - Effects parented to Lighting display to all players. Effects parented to the Camera display "only … to a specific player".

  **[primary]** — [Post-processing effects](https://create.roblox.com/docs/environment/post-processing-effects)

#### Light shafts (god rays)
- **Expensive versions:**
  - ABZÛ added custom light rays to UE4. **[primary]** — [80.lv](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
  - Maneater gets its shafts from volumetric fog with shadowing. **[primary]** — [80.lv](https://80.lv/articles/sharks-and-blood-how-maneater-was-developed)
- **Cheap fakes from a 2010–2014 mobile (iPhone) thread:**
  - "creating a trapeze with transparent 'rays' texture", improved by layering several concentric trapezoids;
  - a line renderer with "a alpha'd texture", which "Works quite well";
  - shafts generated from planes, suggested for large scenes and underwater.

  **[community]** — [Unity Discussions: god rays that will work on iPhone](https://discussions.unity.com/t/good-looking-god-rays-that-will-work-on-iphone/7651)
- **Roblox Beam:**
  - **TextureSpeed** "Sets the number of texture cycles per second at which the Texture image moves along the beam".
  - **LightEmission** runs from 0 (normal blending) to 1 (additive), and does not light the surroundings.
  - **LightInfluence** at 0 ignores the environment's lighting.
  - **Brightness** scales the emitted light when LightInfluence is below 1 (range 0–10000).
  - **Segments** defaults to 10.
  - **FaceCamera** keeps the beam facing the camera.
  - **Transparency** keypoints need n−1 segments to display correctly.

  **[primary]** — [Beam reference](https://create.roblox.com/docs/reference/engine/classes/Beam)
- **Beam quality varies:** "The visual quality of your beams can change depending on the graphics settings on the player's device." **[primary]** — [Beams guide](https://create.roblox.com/docs/effects/beams)
- **Roblox SunRaysEffect** creates a halo with rays around the sun, shaped by objects between the camera and the sun. **[primary]** — [Post-processing effects](https://create.roblox.com/docs/environment/post-processing-effects)

#### Caustics
- **Generic cheap caustics:** Cycle a looping set of caustic frames (for example 32 images) or project a texture. **[community, generic engine forum; cited in the earlier project notes]** — [Irrlicht forum](https://irrlicht.sourceforge.io/forum/viewtopic.php?p=18317)
- **Roblox constraints:**
  - Decals and Textures batch poorly, and partial transparency causes overdraw. **[primary, via earlier project notes]** — [Roblox: Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
  - SurfaceAppearance has no UV offset or scroll property. **[primary, via project wiki]** — [water.md](../../wiki/systems/water.md); [SurfaceAppearance](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance)

#### The surface seen from below (Snell's window, total internal reflection)
- **Snell's window** is "a cone of light of width of about 96 degrees": refraction squeezes the 180° view above the water into about 97°.
- **Outside the window**, the surface is either dark or shows underwater objects reflected by total internal reflection.
- **Ripples** distort the window or break it apart.
- **At the edge**, the image fades to nothing at the horizon, because more low-angle light is reflected (Fresnel). Turbidity veils the image.

  **[secondary]** — [Wikipedia: Snell's window](https://en.wikipedia.org/wiki/Snell%27s_window)
- **Shader version:** A Godot shader tests the dot product of the surface normal and the view direction against water's index of refraction (1.333) to mask inside versus outside the window. It applies only to back faces, which are seen from below. **[community] (search summary)** — [godotshaders: Snell's Window](https://godotshaders.com/shader/snells-window/)
- **Crest** draws the underside of the surface by turning off back-face culling or making the material double-sided. **[secondary]** — [Crest docs](https://crest.readthedocs.io/en/4.23.0/user/underwater.html)
- **Our prototype:** A uniform glow on the underside hid the ripples completely. A "light web" of bright lines in the colour map and emissive mask worked better. **[project measurement]** — [water.md](../../wiki/systems/water.md)

#### Particles: marine snow, bubbles, blood
- **Clarity:** ABZÛ names particles among the sources of "visual noise" it had to balance against clarity. **[primary]** — [80.lv](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- **Maneater:**
  - Volumetric cloud particles "fill more space with less particle count".
  - Particles fade at the waterline using world position.
  - Spawning stops while crossing the waterline.

  **[primary]** — [80.lv](https://80.lv/articles/sharks-and-blood-how-maneater-was-developed)

#### Bioluminescence
- **Beyond Blue** shows bioluminescent creatures glowing in otherwise pitch-dark water. **[secondary] (search summary)** — [Gematsu](https://www.gematsu.com/2020/04/beyond-blue-for-ps4-xbox-one-and-pc-launches-during-the-week-of-june-8)
- **Roblox lights:** Shadows are off entirely below quality level 4. Official advice is fewer lights, with limited Range and Angle. **[primary, via earlier project notes]** — [Roblox: Improve performance](https://create.roblox.com/docs/performance-optimization/improve)

#### Distortion and blur
- **Maneater** softens the underwater image with heavy post diffuse bloom. **[primary]** — [80.lv](https://80.lv/articles/sharks-and-blood-how-maneater-was-developed)
- **A common Roblox recipe:** When the camera goes below the water line, a full-screen blue Frame tweens to 0.3 transparency and a BlurEffect tweens to Size 10, each over 0.3 s. A ReverbSoundEffect muffles the audio. **[community]** — [DevForum: Under Water Effect](https://devforum.roblox.com/t/under-water-effect/1197858)
- **Terrain water and fog:** Standard fog settings don't apply when the camera is inside Terrain water. **[community] (search summary)** — [DevForum: FogEnd not applying](https://devforum.roblox.com/t/2709719)

#### Crossing the surface (the half-in, half-out waterline)
- **Crest's waterline:**
  - It offers a meniscus: "a subtle line at the intersection between the camera lens and the water".
  - Its underwater pass is a full-screen effect, disabled when the camera isn't underwater "for performance reasons".
  - Its older method placed "underwater curtain" geometry under the camera (now deprecated).
  - `ViewerHeightAboveWater` gives the camera's signed height above the surface.

  **[secondary]** — [Crest docs](https://crest.readthedocs.io/en/4.23.0/user/underwater.html)
- **Avoiding the half state:** Engine forum posters flip between above-water and below-water modes. One turns the underwater effect on "very slightly early to make sure there is never a half in half out situation". **[community] (search summary)** — [jMonkeyEngine hub](https://hub.jmonkeyengine.org/t/basic-filter-effect-for-underwater-objects/45073)
- **Maneater** times its above-water and below-water effects to hand off to each other. **[primary]** — [80.lv](https://80.lv/articles/sharks-and-blood-how-maneater-was-developed)
- **In real photography,** half-in, half-out shots rely on dome ports, and the meniscus distorts and fades colours along the line. **[secondary] (search summary)** — [PictureCorrect](https://www.picturecorrect.com/how-to-do-half-underwater-photos-with-a-camera-fishtank/)

### Inferences
All of these recipes are proposals. None has been measured on a phone.

- **Absorption as two cheap layers:**
  - Atmosphere supplies the distance part: objects fade into the zone's water colour as the path through water gets longer.
  - A ColorCorrectionEffect parented to `workspace.CurrentCamera` supplies the depth part: per zone, TintColor scales red down first, then green (Maneater's method).

  Suggested starting tints, an art call to tune on a phone:

  | Zone | TintColor (R, G, B) | Other |
  |---|---|---|
  | Shallow | (0.85, 0.97, 1.0) | |
  | Mid | (0.6, 0.85, 1.0) | |
  | Deep | (0.4, 0.65, 0.9) | Lower Saturation and Contrast |
  | Abyss | (0.3, 0.45, 0.7) | Lower Brightness, near-black fog |

  - **Tween on zone change, not every frame.**
  - **Readability problem:** TintColor is global, so it also darkens the player's shark, blood and red UI-in-world cues.
  - **Go stylized, not physical:** keep red at 0.4 or more so blood still reads, as ABZÛ chose the "dream" over simulation.
- **An underwater skybox:** Atmosphere Density "does not directly affect the skybox". When submerged, swap in a small skybox with a vertical gradient (light cyan above, deep blue to black below), or one per zone. This gives the "light comes from above" gradient at no per-frame cost. It also stops a bright above-water sky showing through at the horizon or through gaps.
  - The project's [rendering.md](../../wiki/systems/rendering.md) says "Atmosphere doesn't fog the sky". The docs are more nuanced: Density doesn't *directly* affect the sky, while Offset, Haze and Color do involve the sky. Test it rather than assume.
- **Light shafts as Beams:** A pool of 4–8 Beams near the camera, shallow and mid zones only.
  - Each runs from the surface down 40–80 studs, widening downward (Width0 < Width1).
  - Texture: soft vertical streaks.
  - LightEmission 1, LightInfluence 0, Brightness 1–2.
  - A Transparency NumberSequence that fades out at the bottom.
  - TextureSpeed 0.05–0.15, for a slow shimmer.
  - FaceCamera on, and few Segments.
  - Sway them by moving their anchor part slowly, and fade them out with depth.

  This is the Unity mobile "transparent trapezoid card" trick in Roblox form. Keep them few, wide and faint, because each pixel covered is overdraw. Don't use SunRaysEffect underwater: it is sun-centred and screen-space.
- **Caustics without scripts:** The earlier notes propose two Textures with scrolled `OffsetStudsU/V`. A possibly cheaper idea is two flat Beams lying on the seabed near the camera:
  - FaceCamera off, so attachment orientation lays them flat;
  - a tiling caustic texture with additive LightEmission;
  - crossing at an angle, with different TextureSpeeds.

  Beams scroll by themselves, so no script writes texture offsets each frame. This is untested, and it is limited to the shallow zone. Caustics on moving creatures aren't possible without projection or a SurfaceAppearance scroll. Skip them, or bake a faint ripple into the shark's colour map.
- **Snell's window as a cheap disc:** The critical angle is arcsin(1/1.333) ≈ 48.6°. At depth d below a flat surface, the window's radius on the surface is about d × tan(48.6°) ≈ 1.13 d.
  - Put a bright, sky-tinted disc on the underside of the surface tiles, centred over the camera, with radius about 1.13 × depth and a ragged, rippled rim texture.
  - Outside the disc, keep the darker, reflective tone; real total internal reflection mirrors the deep.
  - Distance fog hides the disc naturally once the camera is deeper than the fog distance (matching `HIDE_DEPTH` in water.md).
  - It costs one part in the existing BulkMoveTo, and combines with the planned light web.
- **Marine snow:**
  - One ParticleEmitter in a box (about 60 × 40 × 60 studs) on an invisible anchored part that follows the camera.
  - Low rate (about 20–40 per second), lifetimes of 4–8 s, sizes of 0.1–0.3 studs, slight sinking, and soft fade-in and fade-out.
  - Particles stay in world space (not locked to the part), so the shark swims through them and speed reads as parallax even in empty blue water.
  - Lower the rate on low tiers.
- **Bubbles and blood:** Pooled `Emit` bursts (as in water.md's splash pool) from gills on boost and from bites. Copy Maneater:
  - a few large, soft cloud particles that grow and fade, rather than many small ones;
  - no emitting while the shark is above the plane.

  Boost blood's red, because the deep-zone tint will darken it.
- **Bioluminescence:** Use Neon or emissive masks, plus additive particles (LightEmission 1) as halos. Allow at most a small pool of shadowless PointLights near the camera. It works best against near-black abyss fog, where the contrast does the work.
- **Distortion:** No refraction wobble without shaders. Use a short BlurEffect pulse (Size about 6 → 0 over 0.3 s) only when crossing the surface. Constant blur hurts readability in an action game, and its cost on phones is unmeasured.
- **The waterline:** Keep water.md's hysteresis switch, and add the "switch slightly early" trick. Tween Atmosphere and ColorCorrection over 0.2–0.4 s, fire the bubble burst, muffle sound, and pulse the blur.
  - **Optional fake meniscus, untested:** a ScreenGui Frame whose top edge follows the line where the camera's near plane meets the sea plane (projected with `Camera:WorldToViewportPoint`). It tints below the line, with a thin bright line on top, and is shown only within a stud or two of the surface.

### Gaps
- **Whether Atmosphere fog applies to Beams and particles:** It wasn't confirmed. It decides whether far light shafts and bioluminescence fade with distance.
- **Which post-processing effects survive low quality levels:** Roblox says only that "some post effects may be completely disabled". If ColorCorrection is among them, the depth grade must also live in Atmosphere Color and the skybox.
- **Whether post-processing tints ScreenGui elements:** Not found. It matters for the fake meniscus.
- **No Roblox measurements:** None exist for Beam-based shafts or caustics, ColorCorrection, Blur, or emitter rates on phones.
- **No published game source on marine snow:** The idea rests on general practice and the earlier notes.
- **No primary sources** for how Subnautica or ABZÛ do caustics on creatures, or the Snell's window and surface from below.

## 3. Conveying vastness and depth with short draw distances

### Takeaway
Every case study works inside a fog bubble. Vastness comes from:
- the vertical light gradient and colour shift with depth;
- motion parallax near the camera (schools and particles);
- scale references (huge creatures, kelp, ruins);
- terrain that drops away into darkness;
- things half-seen at the fog edge, which the player's imagination fills in.

None of these needs draw distance. Subnautica's player forum adds a technical rule: the fog must end before objects un-render, or pop-in breaks the illusion.

### Cited Findings
- **ABZÛ's murk as a dial:** How far the player sees into the murk is a deliberate emotional dial. Lighting, atmospheric density and colour are the main mood tools. Composition, colour and detail placement guide players so they "never felt too lost". **[primary]** — [80.lv](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- **ABZÛ's life near the player:**
  - ABZÛ fills the near field with "schools of tens of thousands of fish". **[primary]** — [80.lv](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
  - Fish fall in behind the player, and large predators can be ridden. **[secondary]** — [PCGamesN](https://www.pcgamesn.com/abzu/abzu-journey-developer-interview)
- **Subnautica:** Its sense of depth comes from:
  - ambiguous distant shapes ("Is that a big creature in the distance?");
  - "breadcrumbs off into the fog";
  - reefs that "suddenly drop off into an abyss";
  - terrain "gently sloping down into the depths";
  - giant scale references.

  **[primary]** — [PlayStation Blog](https://blog.playstation.com/2018/11/20/terror-in-the-deep-sea-of-subnautica/)
- **Fog versus pop-in:** Subnautica players note that fog in most biomes ends beyond the entity un-render distance, so denser fog could hide pop-in. They suggest darker water for tight spaces and lighter water for open ones. **[community] (search summary)** — [Unknown Worlds forums](https://forums.unknownworlds.com/discussion/comment/2399383)
- **Dredge:** Fog limits sight, and night fog makes the world "incredibly claustrophobic". Monsters are withheld because "the longer we could keep things unknown or unpredictable, the better". Rising creatures are faked with a refraction slider. **[primary]** — [Game Developer](https://www.gamedeveloper.com/production/leveraging-the-unseen-to-turn-players-worst-fears-against-them-in-dredge)
- **Maneater** spawns fish schools only within range of the player (reverse LOD and culling). The ocean feels alive without being simulated everywhere. **[primary]** — [80.lv](https://80.lv/articles/sharks-and-blood-how-maneater-was-developed)
- **Layering:**
  - Song of the Deep's "layers and layers of parallax ocean" carry depth and story. **[secondary]** — [PC Gamer](https://www.pcgamer.com/uk/song-of-the-deep-preview)
  - Dave the Diver's 3D background objects "felt much deeper". **[primary]** — [Game Developer](https://www.gamedeveloper.com/design/dave-the-diver)
- **Framing:** BioShock frames the ocean through windows and observation areas. **[secondary] (search summary)** — [Wikipedia: Rapture](https://en.wikipedia.org/wiki/Rapture_(BioShock))
- **Colour alone signals depth:** At 40 m a diver sees only shades of blue, and at 100 m only about 1% of visible light remains. **[secondary]** — [University of Hawaiʻi](https://manoa.hawaii.edu/exploringourfluidearth/physical/ocean-depths/light-ocean)
- **Roblox draw distance:** The minimum on low-end devices is 200 studs today, with 500 planned for late 2026. **[primary, via earlier project notes]** — [Creator Roadmap 2026: Fall Update](https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)
- **The project's decision:** Fog caps visibility at about 120–200 studs. The ocean should feel big through colour shifts by depth zone, marine snow and rare huge silhouettes. **[project wiki]** — [rendering.md](../../wiki/systems/rendering.md)

### Inferences
- **The case studies back the project's fog-bubble decision.** None of the best underwater games relies on long sight lines. Add to it:
  - **Edge rule (from Subnautica):** fog must reach full density before the streaming radius, the fish render radius and the 200-stud low-end draw distance. The world's edge should always be hidden by fog, never by pop-in.
  - **Breadcrumbs:** Place landmarks visible from the fog edge (glowing objects, a light-shaft cluster over a reef, a wreck mast) at about 0.7–0.9 × the fog distance. Additive or emissive things read as faint glows through murk before their shapes resolve.
  - **Drop-offs:** Build sudden shelves where the seabed falls into near-black. Crossing one is the cheapest "it's deep here" moment.
  - **Ambiguous giants:** A handful of huge, very low-poly, dark silhouettes (whales, a leviathan-sized shape, wreck ribs, kelp walls) move slowly at 0.6–0.9 × the fog distance. Most are harmless, as in Subnautica. Hold back the "real" big threat, as in Dredge.
  - **Near-field motion:** Marine snow and fish schools spawned around the camera only (Maneater's reverse LOD, ABZÛ's schools) give speed and life. Rendering stays inside the bubble.
  - **Vertical cues:** As the camera descends, darken, desaturate and shift the hue (section 2). The bright Snell's-window disc overhead shrinks into fog and disappears. In the deepest zones, the only light is bioluminescence.
  - **Stepped silhouette layers:** Rows of silhouettes (Song of the Deep and Dave the Diver style) fog progressively and suggest distance with no detail.
- **Fog as a gameplay dial:** Tightening Atmosphere Density in danger zones or at events (Dredge's night) changes the mood at almost no cost.

### Gaps
- **Sound:** No primary source was found on the sound design behind the sense of depth (Subnautica's distant leviathan calls, for example), though the PS Blog lists darkness and the unknown as fear sources.
- **No numbers on fog distance in these games:** None was found for Subnautica's per-biome distances or ABZÛ's murk ranges.
- **Draw distance versus streaming:** How Roblox's 200-stud low-end draw distance interacts with StreamingEnabled radii in an ocean map is covered in the earlier notes, not here.

## 4. Cheap fakes versus expensive effects, and mobile examples

### Takeaway
- **Expensive:** anything volumetric or per-pixel. ABZÛ's custom murk and light rays, Maneater's shadowed volumetric fog, Crest's full-screen underwater pass, real refraction, Snell's window and real-time caustics.
- **Cheap:**
  - global fog plus a colour grade (Maneater's red subtraction is one post-process);
  - textured cards for light shafts;
  - flipbooks or scrolled textures for caustics;
  - a few large particles instead of many small ones;
  - fish animated without skeletons;
  - effects spawned only near the player;
  - quality tiers where the lowest swaps to additive or dithered materials.

Roblox offers only the cheap column, which happens to be what makes these games look good. Phone cost on Roblox is unmeasured for all of it.

### Cited Findings
- **Expensive, from the case studies:**
  - ABZÛ needed engine extensions for volumetric undersea murk, light rays and multitudes of fish. **[primary]** — [80.lv](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
  - ABZÛ simulates every kelp leaf. **[primary]** — [PCGamesN](https://www.pcgamesn.com/abzu/abzu-journey-developer-interview)
  - Maneater uses UE4 volumetric fog and shadowing. **[primary]** — [80.lv](https://80.lv/articles/sharks-and-blood-how-maneater-was-developed)
  - Crest's underwater effect is a full-screen pass, switched off when not underwater "for performance reasons". **[secondary]** — [Crest docs](https://crest.readthedocs.io/en/4.23.0/user/underwater.html)
- **Cheap, from the case studies:**
  - ABZÛ's fish use material math and morph targets instead of skeletons, which is what makes "tens of thousands" possible. **[primary]** — [80.lv](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
  - Maneater:
    - one post-process grade for red removal;
    - volumetric particles that "fill more space with less particle count";
    - schools spawned only near the player;
    - spawning stopped across the waterline "for performance";
    - dissolving blood that doubles as splashes to limit overdraw on the ocean plane;
    - high, medium and low emitters, where the low tier uses additive or dithered masked materials.

    **[primary]** — [80.lv](https://80.lv/articles/sharks-and-blood-how-maneater-was-developed)
  - Mobile-era light shafts used textured trapezoid cards or alpha-textured line renderers. **[community]** — [Unity Discussions](https://discussions.unity.com/t/good-looking-god-rays-that-will-work-on-iphone/7651)
  - Caustics can be a looping set of frames or a projected texture. **[community]** — [Irrlicht forum](https://irrlicht.sourceforge.io/forum/viewtopic.php?p=18317)
- **Mobile and low-power examples:**
  - Hungry Shark World was a mobile hit (10 million downloads in six days), but no rendering breakdown was found. **[secondary]** — [MCV/Develop](https://www.mcvuk.com/development-news/hungry-shark-world-gobbles-up-10m-downloads-in-first-week/)
  - Beyond Blue on Switch was praised for clarity but criticised for pop-in. **[secondary] (search summary)** — [Pure Nintendo](https://purenintendo.com/review-beyond-blue-nintendo-switch/)
  - Endless Ocean Luminous, on the Switch alone, "looks fantastic" per one review, while others note the hardware's limits. **[secondary]** — [The AU Review](https://www.theaureview.com/games/endless-ocean-luminous-is-a-disappointing-dive/)
- **Roblox limits relevant to these effects:**
  - Shadows are off below quality level 4. **[primary, via earlier project notes]** — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
  - "On low quality levels some post effects may be completely disabled." **[primary, via earlier project notes]** — [QualityLevel enum](https://create.roblox.com/docs/reference/engine/enums/QualityLevel)
  - A community wiki says level 1 turns off sun rays, depth of field and neon/bloom. **[secondary, via earlier project notes]** — [Roblox Wiki: Graphics settings](https://roblox.fandom.com/wiki/Graphics_settings)
  - Beam quality varies with device graphics settings. **[primary]** — [Beams guide](https://create.roblox.com/docs/effects/beams)
  - Decals and Textures batch poorly, and partial transparency causes overdraw. **[primary, via earlier project notes]** — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
  - At the lowest graphics level, the prototype surface mesh lost its normal map and specular. **[project measurement, PC Studio]** — [water.md](../../wiki/systems/water.md)

### Inferences
- **Cost map:** Roblox costs below are judgment calls, unmeasured, and must be checked on the baseline phones as p95 frame time.

  | Effect | Expensive version (who) | Cheap fake (who) | Roblox build | Roblox cost | Low tier |
  |---|---|---|---|---|---|
  | Distance murk | Volumetric murk (ABZÛ), volumetric fog (Maneater) | Distance fog plus tint | Atmosphere per zone | Built-in, unpublished | Keep |
  | Reds fade first | Per-channel absorption in a fog shader | Grade that subtracts red (Maneater) | `ColorCorrectionEffect.TintColor` on the Camera | One full-screen effect | Keep; if disabled, rely on fog colour |
  | Light from above | Scattering simulation | Gradient sky | Underwater gradient skybox | About 0 per frame; texture memory | Keep, small textures |
  | Light shafts | Shadowed volumetrics (Maneater), custom rays (ABZÛ) | Textured trapezoid cards (Unity mobile thread) | Additive scrolling Beams | Overdraw | 0–2 Beams |
  | Caustics | Computed caustics | Looping frames or projection (Irrlicht) | Scrolled Textures or flat Beams near the camera, shallow zone only | Overdraw; Textures batch poorly | Off |
  | Surface from below | Per-pixel refraction, Snell's window, total internal reflection (Godot shader) | Bright disc plus light web | Camera-following disc on the surface underside | One part | Keep |
  | Marine snow | n/a | Particles in a box around the camera | One ParticleEmitter | Small particles | Lower rate |
  | Bubbles and blood | Many small particles | Few large volumetric particles plus ribbons (Maneater) | Pooled `Emit` bursts, Trails | Overdraw from big particles | Fewer, smaller |
  | Bioluminescence | Real lights per creature | Emissive materials | Neon or emissive mask, additive particles, at most a few PointLights | Lights cost per pixel | No PointLights |
  | Waterline | Per-pixel mask and meniscus (Crest) | Switch modes early (engine forum) | Hysteresis switch, blur pulse, bubble burst; optional GUI split | About 0 | Switch only |
  | Distortion | Screen-space refraction | Blur | Short BlurEffect pulse at the crossing | Full-screen blur | Off |
  | Fish crowds | Skeletal fish | Vertex-shader instanced fish (ABZÛ); spawn near player (Maneater) | Pooled anchored meshes via BulkMoveTo (planned) | Draw calls | Fewer fish |

- **Tier the effects like the water tiers.** Fog, the grade, the underwater sky, the surface disc, silhouettes and bubble bursts make up the floor every phone gets. Shafts, caustics, marine-snow density and glow particles scale with the tier. Persistent blur, DepthOfField, SunRays underwater, and more than a few PointLights stay off on phones. This mirrors Maneater's emitter tiers and the existing p95-driven water tiers in water.md.
- **Spend the budget on the grade, not geometry.** The cheapest effects (fog colour, the tint, the skybox) carry most of the underwater look in every case study. The expensive ones (volumetrics, real caustics) are polish that this platform can't run anyway.

### Gaps
- **No Roblox phone measurements** exist for any underwater effect: Atmosphere, ColorCorrection, Blur, Beams, emitter counts, scrolling Textures. The project rules require p95 on a real phone before claiming any cost.
- **Which post effects turn off at which quality level:** No official list; only a community wiki.
- **No technical breakdown of a mobile underwater game** was found, not even Hungry Shark's. That leaves no first-hand mobile reference for budgets.
- **The mobile particle cap** reported in the earlier notes (3,600 on mobile) is still unverified. It limits marine snow, bubbles and blood together.
