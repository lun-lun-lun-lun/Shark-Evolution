# Subnautica (2018) and Subnautica: Below Zero (2021): how the water, light and sky are rendered

Research notes, 2026-11-01. Scope: the mechanisms behind Subnautica's and Below Zero's underwater look in Unity, with per-biome values where they are documented. Written for a stylised, mobile-first Roblox underwater game, so the notes favour settings, numbers and cost over praise.

These notes build on [underwater_rendering.md](../Game%20water%20visuals%20and%20techniques/underwater_rendering.md) and [game_case_studies.md](../Game%20water%20visuals%20and%20techniques/game_case_studies.md). The material already there (the PlayStation Blog "fear of the unknown" piece, the "Making the Case for Murkiness" forum thread, Flayra's green-water reply, general ocean optics) is not repeated, except where a new detail was found.

Source tags:
- **[primary]**: Unknown Worlds staff, official posts and patch notes, or a Unity case study quoting staff.
- **[reverse-engineered]**: modders reading or patching the game's own code and data (the Nautilus modding API's docs and source, mod source code that calls or reimplements game methods). Not official, but it names the real classes, fields and values in shipped builds.
- **[secondary]**: press, reviews, the fan wiki, PCGamingWiki.
- **[community]**: player forum and Steam posts.
- **(search summary)**: seen only in a search engine's summary, not on the opened page. Weaker.

Nearly everything is paraphrased; developer wording is kept only where noted. Version timeline used throughout (fan wiki, PCGamingWiki): Early Access 2014-12-16; H2.O water overhaul 2016-01-14; 1.0 on PC 2018-01-23 (Unity 5.6.2); PS4/Xbox One 2018-12; Big Little Update 2019 (Unity 2018.2); Below Zero Early Access 2019-01-30; Below Zero 1.0 and both games on Switch 2021-05-14; Living Large 2022-12 (both games on Unity 2019.4.36); Switch 2 editions 2026.

## 1. How does the water look work: per-biome settings, how biomes blend, and the values

### Takeaway
Each "level-design biome" is a named record of ten numbers (`WaterscapeVolume.Settings`): an RGB absorption spectrum, a scattering strength and colour, a murkiness multiplier, an emissive colour and scale, a fog start distance, sunlight and ambient multipliers, and a temperature. A `WaterBiomeManager` holds about 145 of these records in Subnautica and about 101 in Below Zero, each paired with a Marmoset Skyshop "Sky" used for reflections and image-based lighting. The fog's per-channel extinction works out to (absorption + scattering) × murkiness / 100 (reverse-engineered). Since the H2.O update (January 2016) these parameters vary through the world as volumetric data instead of one value per screen with timed cross-fades. A biome's identity is mostly the *shape* of its absorption spectrum: shallows absorb red hard (125 : 20 : 4), kelp absorbs blue more than green (80 : 25 : 30, so it reads green), and the lava zones absorb blue most (0.6 : 0.3 : 1.0, so they read amber). The deep biomes have *clear* water. They look dark because their sunlight and ambient multipliers are set to 0, and their fog gets a coloured emissive glow instead: green in the Lost River, purple in the Jellyshroom Cave, orange near lava.

### Cited Findings

#### The data structure (reverse-engineered)
- **Two "biome" notions.** The *player biome* picks music and ambience. The *LD (level design) biome* picks the fog and temperature, and it is tied to the camera, not the player. Each LD biome has one `WaterscapeVolume.Settings` instance (absorption by wavelength, murkiness, start distance and so on). The current biome strings appear in the F1 debug menu. — [Nautilus docs: Biomes (2026-08 overhaul)](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Documentation/tutorials/biomes.md)
- **How the LD biome is chosen.** If the camera is inside one or more `AtmosphereVolume` trigger colliders, the highest-priority volume's biome wins. Otherwise a 2D biome map of the surface decides, and that can be overridden per streaming batch: each batch root (`LargeWorldBatchRoot`) has an `overrideBiome` string, which the surface leaves empty but cave systems such as the Lost River use. — [Nautilus docs: Biomes](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Documentation/tutorials/biomes.md). Reference image of the 2D biome map: [BiomeMapTransparent.png](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Documentation/images/tutorials/BiomeMapTransparent.png)
- **The ten fields and their defaults:** `absorption` (100, 18.29155, 3.531373), `scattering` 1, `scatteringColor` white (the docs note it is affected by absorption), `murkiness` 1 (higher means less visibility), `emissive` black (the docs call it typically very dim or black), `emissiveScale` 1, `startDistance` 25 m (where fog begins, measured from the camera), `sunlightScale` 1, `ambientScale` 1, `temperature` 24 °C. — [Nautilus docs: Biomes](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Documentation/tutorials/biomes.md)
- **Notes in the modding API's code:** absorption is described as attenuation coefficients of light "(1/cm)"; the recommended murkiness range is 0–20; the docs warn against a high start distance. Its example of a very dark cave with no sun and no ambient uses absorption (20, 10, 6), scattering 0.7, murkiness 0.37, black emissive, start distance 7, sunlight 0, ambient 0. — [Nautilus BiomeUtils.cs](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Utility/BiomeUtils.cs); [Nautilus docs: Biomes](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Documentation/tutorials/biomes.md)
- **The manager:** `WaterBiomeManager` keeps a `biomeSettings` list of {name, settings, skyPrefab}, a `biomeLookup` dictionary from name to index, and a parallel `biomeSkies` list filled from `MarmoSkies.main.GetSky(skyPrefab)` (Marmoset Skyshop's `mset.Sky`). The modding API describes a biome's Sky as what determines reflections and general lighting. — [Nautilus BiomePatcher.cs](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Patchers/BiomePatcher.cs); [Nautilus BiomeHandler.cs](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Handlers/BiomeHandler.cs)
- **Edits need a rebuild:** mods that change a biome's settings at runtime call `WaterBiomeManager.main.Rebuild()` afterwards. — [LeeTwentyThree, ChangeBiomeFog mod](https://github.com/LeeTwentyThree/SubnauticaMods/tree/HEAD/ChangeBiomeFogCommand); [m22spencer, ExtraOptions mod (2020)](https://github.com/m22spencer/Subnautica-ExtraOptions)

#### The fog math (reverse-engineered)
- **The vanilla murkiness divisor.** A 2018 Steam post walks through editing `GetExtinctionAndScatteringCoefficients()` (which returns a Vector4) in Assembly-CSharp.dll. It identifies one line that divides murkiness by 100, and says lowering the divisor makes water murkier. — [Steam, MyuniHausen, 2018-03-10](https://steamcommunity.com/app/264710/discussions/0/1698293255126403301/)
- **The full method, as reimplemented by the ExtraOptions mod (2020).** The mod replaces `WaterscapeVolume.Settings.GetExtinctionAndScatteringCoefficients`. At its default slider (100) its divisor equals the vanilla 100. It returns xyz = (absorption + scattering × (1,1,1)) × murkiness / 100 and w = scattering × murkiness / 100. In other words, extinction per RGB channel is absorption plus scattering, both scaled by murkiness. — [ExtraOptions source, Main.cs](https://github.com/m22spencer/Subnautica-ExtraOptions)
- **The fog is a full-screen image effect.** It runs in `WaterscapeVolume.RenderImage(…, cameraInside)`. ExtraOptions' "Fog Fix" forces `cameraInside` to false, because while the camera is in a vehicle, base objects outside get no fog. — [ExtraOptions readme and source](https://github.com/m22spencer/Subnautica-ExtraOptions)
- **The water plane is passed to shaders.** A 2025–26 G-buffer capture mod sets the game's global `_UweVsWaterPlane` (the water plane in view space) from `WaterscapeVolume.waterPlane`, which shows the fog shaders know where the surface is. — [SubnauticaGBufferExtractorMod](https://github.com/SaluRamos/SubnauticaGBufferExtractorMod)
- **The game renders deferred.** The same mod reads albedo, specular and normals from G-buffers 0–2. — [SubnauticaGBufferExtractorMod](https://github.com/SaluRamos/SubnauticaGBufferExtractorMod)

#### How biome changes blend
- **Before and after H2.O (Jan 2016).** Unknown Worlds moved water and lighting parameters into volumetric data so they vary across the world and across the screen. Before, they were roughly constant over the screen and changed between areas with timed transitions. Removing outside ambient light in deep cave recesses gave gradual transitions, for example from the clear shallows into the green of kelp areas. — [Game Developer, 2016-02-16 (Max McGuire, technical director)](https://www.gamedeveloper.com/design/how-i-subnautica-i-plunges-deeper-into-rendering-realistic-water) **[primary]**
- **Entrance biomes as ramps.** The data has explicit "entrance" records between open water and caves. For example, `safeShallows_CaveEntrance` has sunlight 0.8 and ambient 0.8 against `safeShallows_Cave` with 0.02 and 1. `jellyshroomCaves_Entrance` has sunlight 0.4 and ambient 1 against `jellyshroomCaves` with 0 and 0. — [Nautilus biome settings reference (dumped from current builds, page dated 2026-09-06)](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Documentation/tutorials/biome-setting-references.md) **[reverse-engineered]**
- **Atmosphere volumes.** Base-game atmosphere volumes always use the `Batch` cell level for loading. — [Nautilus AtmosphereVolumeTemplate.cs](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Assets/PrefabTemplates/AtmosphereVolumeTemplate.cs) **[reverse-engineered]**

#### Representative values (reverse-engineered dump from current builds)
All values below are from [Nautilus: Waterscape Volume Biome Settings Reference](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Documentation/tutorials/biome-setting-references.md) (moved to its own page 2026-09-06). Columns: absorption RGB; scattering; scattering colour (white unless given); murkiness; emissive RGB × scale; start distance (m); sunlight scale; ambient scale; temperature (°C).

| Biome (internal name) | Absorption | Scat. | Scat. colour | Murk. | Emissive × scale | Start | Sun | Amb. | °C |
|---|---|---|---|---|---|---|---|---|---|
| safeShallows | 125, 20, 4 | 1.2 | | 0.18 | black | 25 | 1 | 1.5 | 28 |
| safeShallows_Cave | 25, 15, 6 | 0.1 | | 0.18 | white × 0.005 | 25 | 0.02 | 1 | 26 |
| kelpForest | 80, 25, 30 | 1.4 | | 0.16 | (0.93, 1.0, 0.0) × 0.01 | 25 | 1 | 1.5 | 27 |
| kelpForest_Dense | 140, 32, 47 | 1.4 | | 0.18 | (0.93, 1.0, 0.0) × 0.02 | 25 | 1 | 1 | 27 |
| grassyPlateaus | 10, 4.5, 3 | 0.4 | grey 0.76 | 0.45 | (0.27, 0.50, 0.66) × 0.06 | 35 | 1.75 | 2 | 26 |
| mushroomForest | 100, 30, 20 | 2 | | 0.05 | – | 25 | 1 | 2 | 24 |
| grandReef | 16, 12, 6 | 2 | (0, 1, 0.91) | 0.25 | (0, 0.96, 1) × 0.03 | 40 | 0.5 | 20 | 24 |
| deepGrandReef | 6, 4, 3 | 0.5 | | 0.4 | (0, 0.96, 1) × 0.04 | 25 | 0 | 100 | 24 |
| dunes | 20, 10, 6 | 0.5 | (0.34, 0.43, 0.45) | 0.2 | (0.10, 0.13, 0.15) × 0.2 | 25 | 1 | 1 | 24 |
| crashZone | 20, 20, 20 | 1 | | 0.12 | – | 20 | 1 | 1 | 24 |
| sparseReef | 10, 2.8, 2.8 | 0.3 | | 0.8 | black | 25 | 1 | 1 | 24 |
| underwaterIslands | 25, 10, 5 | 0.8 | | 0.3 | (1, 0.28, 0.63) × 0.015 | 25 | 1 | 5 | 24 |
| bloodKelp | 50, 8, 4 | 0.4 | | 0.4 | black | 25 | 1 | 1 | 24 |
| bloodKelp_Trench | 35, 9, 5 | 0.4 | | 0.5 | (0, 1, 1) × 0.005 | 25 | 1 | 1 | 24 |
| jellyshroomCaves | 3, 3, 3 | 0 | | 0.5 | (0.57, 0.34, 0.85) × 0.05 | 25 | 0 | 0 | 24 |
| LostRiver_BonesField | 4, 2, 1.3 | 0.5 | | 0.4 | (0, 0.56, 0.38) × 0.2 | 25 | 0 | 0 | 34 |
| LostRiver_BonesField_Lake (brine) | 10, 5, 2.5 | 0.4 | | 0.5 | (0.24, 1, 0.47) × 0.2 | 5 | 0 | 1 | 39 |
| LostRiver_Junction | 4, 2, 1.3 | 0 | | 0.5 | (0, 0.56, 0.38) × 0.05 | 25 | 0 | 0 | 34 |
| LostRiver_GhostTree | 10, 8, 12 | 0 | | 0.25 | (0, 0.22, 0.20) × 1 | 25 | 0 | 0 | 30 |
| LostRiver_TreeCove | 2, 1, 0.5 | 0.1 | (0.04, 0.12, 0.24) | 1 | (0.06, 0.11, 0.17) × 1 | 25 | 0 | 0 | 34 |
| ilzChamber (Inactive Lava Zone) | 0.1, 2, 2 | 1 | | 1 | (0.45, 0.46, 0.27) × 0.09 | 80 | 0 | 0 | 60 |
| ilzCorridor | 3, 3, 1.5 | 0 | | 0.5 | (0.38, 0.44, 0.45) × 0.035 | 25 | 0 | 0 | 60 |
| ILZCastleChamber | 0.5, 0.3, 1.0 | 0.5 | | 2 | (1, 0.33, 0.15) × 0.08 | 5 | 0 | 0 | 60 |
| LavaLakes (Active Lava Zone) | 0.6, 0.3, 1.0 | 0.75 | | 0.55 | (1, 0.33, 0.15) × 0.05 | 65 | 0 | 0 | 80 |
| LavaLakes_LavaPool | 0.5, 0.6, 1.0 | 0.5 | | 1 | (1, 0.47, 0.16) × 0.15 | 25 | 0 | 0 | 80 |
| *BZ* arctic (surface) | 125, 20, 4 | 1.2 | | 0.18 | black | 25 | 1 | 1.5 | 0 |
| *BZ* twistyBridges | 35, 5, 3 | 1 | (0, 0.53, 0.44) | 0.5 | (0, 0.87, 1) × 0.02 | 30 | 1.1 | 0.5 | 4 |
| *BZ* lilyPads | 20, 5, 6 | 0.5 | | 0.45 | (0.18, 0.60, 0.40) × 0.05 | 20 | 1 | 1.25 | 20 |
| *BZ* arcticKelp | 5, 1.5, 2 | 0.25 | | 3 | black | 35 | 1 | 1.25 | 20 |
| *BZ* purpleVents | 8, 7, 7 | 0.35 | (0.40, 0.62, 0.80) | 0.65 | (0, 0.17, 0.22) × 5 | 24 | 1 | 1.5 | 20 |
| *BZ* crystalCave | 5, 5, 5.5 | 0 | | 0.7 | (0.40, 0.53, 0.98) × 0.2 | 20 | 0 | 0 | 30 |
| *BZ* WorldEdge | 10, 5, 4 | 0.5 | (0, 0.5, 0.65) | 0.4 | (0.10, 0.29, 0.40) × 0.2 | 25 | 0.1 | 6 | 1 |

- **Counts:** the Subnautica table has 145 records, of which 98 have sunlight 0, 80 have both sunlight and ambient 0, and 87 have a non-black emissive with a non-zero scale. Below Zero has 101 records: 59 with sunlight 0, 28 with both 0, and 84 with non-zero emissive. Most records are cave, wreck and interior variants of an open-water biome. — counted from [the reference page](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Documentation/tutorials/biome-setting-references.md)
- **Opaque interiors:** some Below Zero interiors use absorption (255, 255, 255): `GlacialBasin_DarkCave` adds murkiness 3 and start distance 0. — [same page](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Documentation/tutorials/biome-setting-references.md)
- **Temperature-only records:** Below Zero has `*_Thermal` records with zero absorption, murkiness and lighting, and temperatures of 35–200 °C. — [same page](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Documentation/tutorials/biome-setting-references.md)
- **The Void (Crater Edge) has no record** in the published Subnautica dump. The fan wiki describes it as open ocean around the 2 km crater. The crater's walls drop to about 1,120 m (1,920 m under the lava zones), and the Big Little Update (2019) removed terrain that had existed around 3,000 m. — [Fan wiki: Crater Edge](https://subnautica.fandom.com/wiki/Crater_Edge) **[secondary]**

#### Mods and murk
- **ExtraOptions** adds a murkiness slider (0 = clearer, 200 = murkier). Its Nexus page warns that lowering murkiness makes pop-in more severe. — [ExtraOptions readme](https://github.com/m22spencer/Subnautica-ExtraOptions); [Nexus ExtraOptions](https://www.nexusmods.com/subnautica/mods/154) (search summary)
- **BetterWater** exposes per-channel absorption, scattering and emissive fog sliders. — [Nexus BetterWater](https://www.nexusmods.com/subnautica/mods/4122) (search summary; the page returned 403)
- **Murky Waters v2 (Feb 2018)** patched murkiness into three darker levels, to restore the fear of leviathans appearing unseen. Its author said a longer draw distance would bring very visible pop-in, and that ambient-light edits gave unpredictable results while sun shafts were easy to adjust. — [Unknown Worlds forums, Rien, Feb 2018](https://forums.unknownworlds.com/discussion/comment/2378880) **[community]**

### Inferences
- **Effective coefficients.** Applying the reverse-engineered formula, extinction = (absorption + scattering) × murkiness / 100. If the shader applies the result per metre (unconfirmed; the "1/cm" note in the modding API can't be literal, because 125/cm would make the shallows opaque within centimetres), the representative biomes work out as follows. "1/e" is the distance over which a channel drops to 37%.

  | Biome | Extinction R, G, B (per m) | 1/e distance R, G, B (m) | Reading |
  |---|---|---|---|
  | safeShallows / BZ arctic | 0.227, 0.038, 0.009 | 4, 26, 107 | Red gone in metres, blue carries far: bright cyan-blue. In the same range as pure-water absorption (roughly 0.34, 0.057, 0.009 per m at 650, 550 and 450 nm; background optics values such as Pope & Fry 1997, not re-checked in this research). |
  | kelpForest | 0.130, 0.042, 0.050 | 8, 24, 20 | Blue absorbed *more* than green: green water. |
  | kelpForest_Dense | 0.255, 0.060, 0.087 | 4, 17, 11 | Greener and shorter-sighted. |
  | grassyPlateaus | 0.047, 0.022, 0.015 | 21, 45, 65 | Flat spectrum, grey scattering colour: hazy, neutral, more red survives. |
  | bloodKelp | 0.202, 0.034, 0.018 | 5, 30, 57 | Deep blue, with darkness from depth, not murk. |
  | jellyshroomCaves | 0.015, 0.015, 0.015 | 67, 67, 67 | Clear and neutral. All colour comes from the purple emissive and the glowing mushrooms. |
  | LostRiver_BonesField | 0.018, 0.010, 0.007 | 56, 100, 139 | Very clear. The green comes from emissive, not absorption. |
  | ilzChamber | 0.011, 0.030, 0.030 | 91, 33, 33 | Red travels furthest: warm, with an 80 m start distance. |
  | LavaLakes | 0.007, 0.006, 0.010 | 135, 173, 104 | Blue absorbed most: amber, orange emissive, 65 m start distance. |

  The game's *default* absorption (100 : 18.3 : 3.5, a ratio of 5.5 : 1 : 0.19) is close to pure water's red : green : blue absorption ratio (roughly 6 : 1 : 0.16 at 650, 550 and 450 nm, from the same background values). The likely history: the system started physically based (the 2016 article says the first version used a physically accurate blue cast), and artists then reshaped the spectrum per biome.
- **"Deep but readable".** The deepest biomes have *lower* extinction (longer sight) than the shallows. Depth reads through three other levers:
  - sunlight and ambient set to 0;
  - a dim, coloured emissive fog, so distant terrain fades into green, purple or orange instead of black;
  - emissive flora and fauna (section 3).

  This also explains the player complaint that deep biomes look "as bright as the surface": their water really is clear.
- **The start distance is a cheap clarity tool.** Nothing fogs within 25 m of the camera by default, 35–40 m in Grassy Plateaus and Grand Reef, and 65–80 m in the lava zones. Small values (0–5 m) go in tight caves and brine lakes. The player's immediate surroundings therefore always look crisp, while the fog still controls the horizon.
- **Per-biome ambient multipliers are huge in places** (Grand Reef 20, Deep Grand Reef 100, Underwater Islands 5, BZ World Edge 6). The ambient term is probably already attenuated by depth before the multiplier, so designers had to boost it a lot to keep deep open biomes visible. Treat ambient as an art knob, not physics.
- **Cost.** The whole look is one full-screen depth-based fog pass (exponential extinction per channel, plus emissive), fed by per-pixel parameters, plus a cubemap per biome. That is cheap on any GPU with a depth buffer. Roblox can't do per-channel extinction per pixel, but it can approximate it per zone:
  - Atmosphere `Color`/`Haze`: the emissive-plus-scatter "colour of the distance";
  - `Density`: murkiness;
  - `Offset`: start distance;
  - a camera-parented `ColorCorrectionEffect.TintColor`: the absorption shape (red cut hard in shallows, blue cut slightly in kelp);
  - `Lighting.Brightness` and ambient tweened toward 0 in caves: sunlightScale and ambientScale.
- **Copy the data model, not just the look.** Subnautica gives each named zone a record, adds "entrance" records as ramps, and lets volumes with priorities override the map. That ports directly to a Roblox zone table with tweened transitions.

### Gaps
- **The exact shader:** how the extinction vector, the w scattering term, `scatteringColor`, `emissive` and the sun and ambient scales combine per pixel. The real units of the coefficients aren't known either. The "1/cm" comment can't be literal under the reverse-engineered formula.
- **The volume grid:** how "volumetric data" is stored (texture size, cell size, blend radius) and what `Rebuild()` rasterises. No source found.
- **The Void:** Subnautica's Crater Edge settings aren't in the dump. Below Zero's `WorldEdge` is the closest documented analogue.
- **History of the values:** the dump reflects current builds (Unity 2019.4 era). No source shows whether values changed between 1.0 (2018) and later patches.

## 2. Sunlight and ambient falloff with depth, the day–night look, caustics, light shafts and the surface from below

### Takeaway
- **Depth and sun:** sunlight weakens with depth through the water model, at a rate that depends on the biome. Since 2016, the rate at which sunlight is absorbed on the way down is decoupled from the rate at which reflected light is absorbed on the way to the eye, which removed the uniform blue cast near the player.
- **Per biome:** sunlight and ambient multipliers cut light in caves.
- **Light shafts:** a camera image effect (`WaterSunShaftsOnCamera`) that can be toggled. Since December 2017 shafts are blocked by shadows. The Switch version drops them.
- **Caustics:** driven by the actual simulated water surface, with the same model as the shafts.
- **The surface from below:** the FFT `WaterSurface`, whose under-sky brightness follows an artist curve over the camera's depth.
- **Day and night:** a 20-minute cycle with near-black nights, two moons and eclipses.

### Cited Findings
- **The 2016 model (H2.O).** Since the H2.O update (Jan 2016):
  - Sunlight attenuates with depth, and the scattering model was improved.
  - Caustics were made more realistic and are based on the actual water-surface state, as are the light shafts, which follow the same model.
  - The waves were rebuilt on Tessendorf's ocean model, and reflections took a lot of tuning.
  - The first version had a physically accurate blue cast that artists and designers disliked. The fix removes the blue cast near the player by decoupling sunlight absorption from the absorption of light reflected toward the eye.
  - Level designers got control of many parameters, since natural light at about 150 m isn't what a game needs.

  — [Game Developer, 2016-02-16 (Max McGuire)](https://www.gamedeveloper.com/design/how-i-subnautica-i-plunges-deeper-into-rendering-realistic-water) **[primary]**
- **The game's own sunlight-at-depth function has a biome term.** Solar panels lose efficiency with depth at a rate that depends on the biome, and produce nothing at midnight. — [Fan wiki: Solar Panel](https://subnautica.fandom.com/wiki/Solar_Panel_(Subnautica)) **[secondary]**
- **Per-biome light multipliers:** `sunlightScale` and `ambientScale` scale the sunlight and the ambient light. Wreck interiors copy their parent biome's water but set both to 0. — [Nautilus docs](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Documentation/tutorials/biomes.md); [reference values](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Documentation/tutorials/biome-setting-references.md) **[reverse-engineered]**
- **Light shafts are a camera component.** ExtraOptions enables or disables every `WaterSunShaftsOnCamera` component to expose the game's hidden "LightShaft" debug option. — [ExtraOptions](https://github.com/m22spencer/Subnautica-ExtraOptions) **[reverse-engineered]**
- **Shafts and shadows (Eye Candy Update, Dec 2017).** Sun shafts became hidden by shadows. Before, they showed inside bases, worst in long corridors. — [Unknown Worlds: Eye Candy Update](https://unknownworlds.com/news/eye-candy-update-released) **[primary]**
- **Switch:** the light rays seen on other platforms are missing. — [Nintendo World Report, 2021-05-11](https://www.nintendoworldreport.com/review/57120/subnautica-switch-review) **[secondary]**
- **Underwater sky brightness is a depth curve.** `WaterSurface.SetupSurfaceMaterial(camera, material)` sets the surface shader's `_UnderWaterSkyBrightness` from `underWaterBrightnessCurve.Evaluate(Ocean.GetDepthOf(camera position))`, when `useWaterWaterBrightnessCurve` is on. A weather mod hooks this to darken the surface during storms. — [LeeTwentyThree WeatherMod, WaterSurfaceDarkener.cs](https://github.com/LeeTwentyThree/SubnauticaMods/tree/HEAD/WeatherMod) **[reverse-engineered]**
- **The surface material** has `_ReflectionColor` and `_RefractionColor` tints, which the same mod scales to dim the sea under storm skies. — [WeatherMod FogManager.cs](https://github.com/LeeTwentyThree/SubnauticaMods/tree/HEAD/WeatherMod) **[reverse-engineered]**
- **Day length:** a full day is about 20 real minutes, with about 4.5 minutes of full night and 15.5 minutes of full or partial light. — [Fan wiki: Planet 4546B](https://subnautica.fandom.com/wiki/Planet_4546b); [Fan wiki: Solar Panel](https://subnautica.fandom.com/wiki/Solar_Panel_(Subnautica)) **[secondary]**
- **The time scale:** the `daynight` console command takes 0–1, where 0 is midnight, 0.15 dawn and 0.5 midday. `daynightspeed` multiplies the cycle's speed. — [Fan wiki: Console Commands](https://subnautica.fandom.com/wiki/Console_Commands_(Subnautica)) **[secondary]**
- **Sky time of day:** the sky manager's `Timeline` runs 0–24: night until 5.2, dawn 5.2–6.0, noon at 12, dusk 18.0–18.8. — [Nautilus SkyChangeTitleAddon.cs](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Handlers/TitleScreen/SkyChangeTitleAddon.cs) **[reverse-engineered]**
- **Nights became near-black in H2.O.** The H2.O post promised pitch-black nights, several moons interacting with a bright star, and solar eclipses. — [Unknown Worlds: H2.O Update, 2016-01-14](https://unknownworlds.com/subnautica/h2-o-update-released/) **[primary]**

### Inferences
- **Decoupling is the core art trick.** Light on its way down is absorbed physically, so deep surfaces get blue, dim light. Light on its way to the eye is absorbed much less near the camera, so nearby objects keep their colours. The result is saturated, readable creatures near the player inside a blue world.
  - Roblox analogue: keep the zone tint mild near the camera (TintColor no stronger than about 0.6 red), and let Atmosphere fog do the distance colouring.
- **The depth-to-brightness curve is the cheapest possible Snell's-window substitute.** It is one float, set per frame from camera depth, that dims the underside of the surface as the player descends.
  - Roblox analogue: drive the surface tiles' underside colour, emissive or transparency from a NumberSequence-style curve over camera depth. That costs one property write per frame.
- **Light shafts and caustics were the first effects cut on Switch,** which marks them as polish rather than the look's backbone. On Roblox, a few additive Beams near the camera in the shallow biomes are the equivalent.
  - Hide them in "inside" zones (bases, caves), since Subnautica's own bug before December 2017 was shafts leaking indoors.

### Gaps
- **No formula** for how sunlight intensity falls with depth: whether it uses the biome's absorption, the sunlight scale, or a separate curve.
- **No caustics specifics:** texture or projection method, resolution and animation. The 2016 article says only that they derive from the surface state.
- **No Snell's-window or total-internal-reflection specifics.** Only the brightness curve and the reflection and refraction tints are documented.
- **The sun's angle:** how it changes underwater colour (beyond day versus night and the shafts) isn't documented.

## 3. Lighting the deep: bioluminescent flora and fauna, player lights, and emissive versus real lights

### Takeaway
The deep is lit mainly by colour that costs no lights:
- **the fog's own emissive colour,** set per biome (green in the Lost River, purple in the Jellyshroom Cave, orange in the lava zones, cyan in the Grand Reef);
- **emissive maps on flora and fauna** in Subnautica's Marmoset-based "UBER" shader. Each material has *separate day and night glow strengths*, so plants glow more at night, blending at dawn and dusk.

Real lights come mostly from the player, vehicles and bases. Each is a Unity spot or point light, paired with a fake "volumetric" cone or sphere mesh (`VFXVolumetricLight`). With a deferred renderer, many small lights are affordable. No official breakdown of emissive versus lit pixels exists, but the data strongly suggests emissive does most of the work in the deep.

### Cited Findings
- **The material model:** Subnautica's standard shader is `MarmosetUBER`. Its emission uses `_Illum` (glow texture), `_GlowColor`, `_EnableGlow`, `_GlowStrength` (day) and `_GlowStrengthNight` (night), with a keyword enabling emission. Specular uses `_SpecTex`, `_SpecInt` and `_Shininess`, plus `_Fresnel`. — [Nautilus MaterialUtils.cs](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Utility/MaterialUtils.cs) **[reverse-engineered]**
- **Day versus night glow:** the two glow strengths act independently, except at dawn and dusk when the game mixes them. The default for both is 1. — [Nautilus GlowStrengthNightModifier.cs](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Utility/MaterialModifiers/GlowStrengthNightModifier.cs) **[reverse-engineered]**
- **Lightmap emission** has its own pair, `_EmissionLM` and `_EmissionLMNight`, which mods set per material (for example 0.01–0.05 for faint eggs and creatures). — [LeeTwentyThree mods (DeExtinction, PodshellLeviathan, prop pack)](https://github.com/LeeTwentyThree/SubnauticaMods) **[reverse-engineered]**
- **Emissive fog per biome:** `emissive` × `emissiveScale` is "typically very dim or black" (Nautilus wording). In the deep and in caves it is set to the biome's signature colour. Lost River Bones Field uses (0, 0.56, 0.38) × 0.2, the brine lake (0.24, 1, 0.47) × 0.2, Jellyshroom Cave (0.57, 0.34, 0.85) × 0.05, the lava zones (1, 0.33, 0.15) × 0.05–0.15, Deep Grand Reef (0, 0.96, 1) × 0.04, and BZ Purple Vents (0, 0.17, 0.22) × 5. — [Nautilus reference](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Documentation/tutorials/biome-setting-references.md) **[reverse-engineered]**
- **Fake volumetric lights:** `VFXVolumetricLight` is attached to a Unity Light. It drives a child mesh named `x_FakeVolumletricLight` (sic), a cone for spot lights or a sphere for point lights, using `coneMat` or `sphereMat`, with `syncMeshWithLight` to follow the light's settings. A mod copies the game's own spotlight and point-light prefabs to reuse them. — [LeeTwentyThree prop pack, StaticLabProp.cs](https://github.com/LeeTwentyThree/SubnauticaMods) **[reverse-engineered]**
- **Deferred rendering:** the game renders deferred (G-buffers 0–2 are read by a capture mod), with Direct3D 11 on Windows and OpenGL on macOS. — [SubnauticaGBufferExtractorMod](https://github.com/SaluRamos/SubnauticaGBufferExtractorMod); [PCGamingWiki](https://www.pcgamingwiki.com/wiki/Subnautica) **[reverse-engineered / secondary]**
- **2016 status of artificial light:** in February 2016 bioluminescence and artificial lights were still unresolved, with different light sources simply layered on top of each other. Imitating underwater photography (red filters, strobes) was considered and judged too costly to build and to run. — [Game Developer, 2016](https://www.gamedeveloper.com/design/how-i-subnautica-i-plunges-deeper-into-rendering-realistic-water) **[primary]**
- **Lights added over Early Access:** the Cyclops' lights were improved in the Alterra Science Update (2015-05-28). Seamoth headlights became toggleable in H2.O (Jan 2016). The Floodlight arrived 2016-01-28, and the Spotlight and Light Stick 2016-02-25. — [Unknown Worlds: H2.O](https://unknownworlds.com/subnautica/h2-o-update-released/); [Fan wiki: Update History](https://subnautica.fandom.com/wiki/Update_History_(Subnautica))
- **A Jellyshroom Cave lighting pass** is listed in the Seamoth Update (2015-09-10). — [Fan wiki: Update History](https://subnautica.fandom.com/wiki/Update_History_(Subnautica)) **[secondary]**
- **Player experience:** an ILZ thread (Sept 2016) reported parts of the Inactive Lava Zone that weren't yet lit, and Cyclops lights too weak for deep exploration. A 2015 thread noted caves were already almost black apart from bioluminescence and player lights. — [Unknown Worlds forums: Depth lighting](https://forums.unknownworlds.com/discussion/145290/depth-lighting); [forum thread, 2015](https://forums.unknownworlds.com/discussion/comment/2254602) **[community]**
- **The flashlight** is the default tool for night dives and caves. The Seaglide has a built-in light. — [Fan wiki: Flashlight](https://subnautica.fandom.com/wiki/Flashlight_(Subnautica)) **[secondary]**

### Inferences
- **Mostly emissive in the deep.** In 80 of Subnautica's 145 water records, sun and ambient are both 0, and most deep records have an emissive fog colour. The deep's look is therefore built from:
  1. fog that fades distance into a coloured glow;
  2. self-lit textures on plants and animals;
  3. a few real lights the player carries.

  No real light is needed for the environment to be legible. This is exactly the cheap path on Roblox:
  - Neon or emissive SurfaceAppearance maps on flora and fauna;
  - a non-black Atmosphere colour in dark zones;
  - a small pool of PointLights or SpotLights only on the player's shark (headlamp-style) and on key landmarks.
- **Day/night glow is a cheap wonder trick.** Swapping each glowing material's strength between day and night makes night dives special at zero runtime cost beyond a lerp. Roblox analogue: tween emissive strength, Neon part transparency or colour on a day/night signal.
- **Fake light volumes beat real volumetrics on mobile.** An additive cone mesh tied to the light is what Subnautica ships even on PC. On Roblox, a cone MeshPart with an additive-looking material, or a pair of Beams, does the same job.

### Gaps
- **No official numbers** for light ranges, intensities or spot angles (flashlight, Seaglide, Seamoth, Cyclops, base lights), and none for how many lights are typically visible.
- **No measurement** of how much screen brightness in deep biomes comes from emissive versus real lights. The "mostly emissive" view above is an inference from the data.
- **Bioluminescent fauna:** whether glowing animals use the same day/night glow pair, or extra animated emission, isn't documented.

## 4. The sky, clouds, sun, moons, day–night cycle and weather, and what Below Zero changed

### Takeaway
- **The sky** is a physically based atmospheric-scattering sky driven by `uSkyManager` and `uSkyLight`. These class names match uSky, a third-party Unity sky package, but that link is an inference. Its parameters are time of day, exposure, Rayleigh scattering, wavelengths, sun intensity, sky fog density, a time-of-day fog colour gradient and planet distance.
- **Image-based lighting** comes from Marmoset Skyshop: one `mset.Sky` cubemap per biome, applied to objects by `SkyApplier`. Since January–February 2016 objects reflect their own location's sky instead of the Safe Shallows'.
- **Clouds** are `VFXClouds` objects.
- **Weather in Subnautica 1** was planned and scrapped.
- **Below Zero added** a full weather system in Early Access (blizzards, snowstorms, fog, hail, electric storms, a meteor storm), an aurora at night, new clouds and surface fog scattering. Its title-screen sky defaults are also brighter (exposure 0.9 against 0.66). Development videos show the aurora drawn into the skybox with scrolling textures, and its glow on clouds faked by sampling texture mipmaps.

### Cited Findings
- **The sky manager:** `uSkyManager` exists in the game (the Nitrox multiplayer mod patches `uSkyManager.SetVaryingMaterialProperties` so clouds don't freeze while paused). — [Nitrox patch](https://github.com/SubnauticaNitrox/Nitrox/blob/master/NitroxPatcher/Patches/Dynamic/uSkyManager_SetVaryingMaterialProperties_Patch.cs) **[reverse-engineered]**
- **Sky defaults, SN1 against BZ.** These are the values the modding API caches from the title-screen sky and restores; in-game values may differ:

  | Setting | Subnautica | Below Zero |
  |---|---|---|
  | Title-screen time | 6.8 | 15.1 |
  | `Exposure` | 0.66 | 0.9 |
  | `RayleighScattering` | 1.0 | 0.9 |
  | `skyFogDensity` | 0.0002 | 0.0001 (the same file's remarks say 0.001; conflict unresolved) |

  — [Nautilus SkyChangeTitleAddon.cs](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Handlers/TitleScreen/SkyChangeTitleAddon.cs) **[reverse-engineered]**
- **Other sky fields used by mods:**
  - `skyFogColor`, a four-key colour Gradient (probably over the day cycle). A weather mod lerps the four colours for storms and writes them back at times 0.256, 0.300, 0.700 and 0.750, presumably the original key times;
  - `Wavelengths` (a Vector3);
  - `planetDistance`;
  - `uSkyLight.SunIntensity`.

  — [LeeTwentyThree WeatherMod](https://github.com/LeeTwentyThree/SubnauticaMods/tree/HEAD/WeatherMod); [TheRumbling mod](https://github.com/LeeTwentyThree/SubnauticaMods) **[reverse-engineered]**
- **Clouds:** island clouds are `VFXClouds` objects. — [WeatherMod RemoveIslandClouds.cs](https://github.com/LeeTwentyThree/SubnauticaMods/tree/HEAD/WeatherMod) **[reverse-engineered]**
- **Per-biome Skyshop skies:** each biome references a Sky prefab (`SkySafeShallows`, `SkyKelpForest`, `SkyLostRiver`, `SkyLavaLake` and so on). A Sky has:
  - a `specularCube` (the modding API calls it very important for reflections);
  - an `affectedByDayNightCycle` flag (darker at night);
  - an `outdoors` flag (false inside player bases);
  - master, sky, specular and diffuse intensities, `camExposure`, lightmap intensities (spec 0.2, diffuse 0.05 by default) and HDR flags.

  — [Nautilus BiomeUtils.cs](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Utility/BiomeUtils.cs); [reference page](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Documentation/tutorials/biome-setting-references.md) **[reverse-engineered]**
- **Skyshop features:** Marmoset Skyshop's Sky and Sky Manager system offers sky blending, box-projected cubemaps and spherical-harmonics diffuse lighting. — [polycount thread](https://polycount.com/discussion/comment/1868833) (search summary) **[secondary]**
- **"Location accurate lighting":** listed on 2016-01-28 (many objects stopped reflecting the Safe Shallows) and again on 2016-02-25. — [Fan wiki: Update History](https://subnautica.fandom.com/wiki/Update_History_(Subnautica)) **[secondary]**
- **H2.O (2016-01-14):** a more alien-planet sky, plus night, moons and eclipses (see section 2). — [Game Developer, 2016](https://www.gamedeveloper.com/design/how-i-subnautica-i-plunges-deeper-into-rendering-realistic-water); [Unknown Worlds: H2.O](https://unknownworlds.com/subnautica/h2-o-update-released/) **[primary]**
- **Eye Candy (Dec 2017):** stars no longer show through orbiting bodies and clouds. — [Unknown Worlds: Eye Candy Update](https://unknownworlds.com/news/eye-candy-update-released) **[primary]**
- **Subnautica 1 weather was scrapped.** Rain and other weather were worked on during development and dropped after changes to the skybox. — [Fan wiki: Weather System](https://subnautica.fandom.com/wiki/Weather_System) **[secondary]**
- **Below Zero's weather system:**
  - Types: Calm (partly cloudy, can trigger an aurora at night), Light Snow (can trigger an aurora), Snow Storm and Hail Storm (snowy fog layers), Blizzard (sight cut to a few metres), Whiteout Blizzard (almost no sight, muffled sound), Electric Storm (fog and lightning), and Light and Heavy Fog (Arctic Spires only).
  - Cut types: Clear Skies and Rain. A scripted meteor storm opens the story.
  - Effects: weather lowers temperature, and caves, seabases or going underwater cancel it.
  - Console commands: `weather`, `wind`, `precipitation`, `lightning`, `weatherevent <name>`.

  — [Fan wiki: Weather System](https://subnautica.fandom.com/wiki/Weather_System) **[secondary]**
- **Below Zero's sky and weather timeline:**
  - Weather shipped in Early Access 1 (2019-01-30).
  - Clouds were optimised and a `clouds` command added (2019-02-11).
  - Weather was "improved" in later Early Access builds.
  - The aurora borealis at night arrived in Early Access 8, "Lost Ship" (2020-02-19).
  - A Weather quality option and "art performance optimization" came in the Teeny-Tiny Update (2020-12-04).

  — [Fan wiki: BZ Update History](https://subnautica.fandom.com/wiki/Update_History_(Below_Zero)); [Unknown Worlds: Lost Ship Update](https://unknownworlds.com/subnautica/?p=1530) (search summary)
- **Development videos (Below Zero sky):** the wiki hosts eight development clips from the YouTube channel "helarts" (identity not confirmed). They show a simple aurora drawn into the skybox with scrolling textures, and aurora light scattered onto clouds faked by sampling texture mipmaps. Reference videos:
  - [AuroraBorealis 01](https://www.youtube.com/watch?v=Dn25woBYqbc), [02](https://www.youtube.com/watch?v=cHjY0QSaJjw), [03](https://www.youtube.com/watch?v=Wx4mGnnUn-k), [04](https://www.youtube.com/watch?v=x7iJr1HZ4vc)
  - [NewClouds 01](https://www.youtube.com/watch?v=YYOptGABo9M), [02](https://www.youtube.com/watch?v=yv82fRYNqp4)
  - [Cloudscape 02](https://www.youtube.com/watch?v=wwp-s5K3Hg0)
  - [SurfaceFogScattering 01](https://www.youtube.com/watch?v=eyKyz3XHeho)

  — [Fan wiki: Weather System gallery](https://subnautica.fandom.com/wiki/Weather_System) **[secondary, development footage]**
- **A 2026 fix:** the Switch 2 update fixed weather effects appearing inside caves in Below Zero. — [Unknown Worlds, 2026-07-21](https://unknownworlds.com/news/subnautica-below-zero-switch-2-update) **[primary]**
- **Press on Below Zero's weather:** wind, snow, fog and hail affect visibility on the surface. — fiercepc review (search summary) **[secondary]**

### Inferences
- **Two light inputs that change over time:** a sky model that drives sun colour and intensity through the day, and a cubemap per biome for reflections and diffuse light. Both are cheap per frame: the sky is one shader and the cubemaps are baked.
  - Roblox analogue: `Lighting.ClockTime` plus a Sky; `Lighting.EnvironmentDiffuseScale` and `EnvironmentSpecularScale`, tweened per zone; tinted `Atmosphere.Color` and `Decay` at dawn and dusk.
  - A per-zone "reflection sky" can't be swapped per object in Roblox, but zone-wide tweaks of the environment scales get close.
- **Below Zero's aurora is a model of a cheap spectacle:** scrolling textures in the sky and cloud glow faked from mipmaps, with no volumetrics.
  - Roblox analogue: a rare night event using a Sky texture swap or large additive Beams high above the surface, plus a tint on Atmosphere and the clouds.
- **Weather as visibility.** Below Zero's weather is mainly a fog-density and particle layer above water that underwater play ignores. For a shark game, surface storms could tighten the surface fog and darken the underside of the surface (as the mods do through the brightness curve) without touching the underwater zones.

### Gaps
- **No official confirmation of the sky package.** That `uSkyManager` comes from uSky is inferred from class and parameter names, and its version and modifications are unknown.
- **No primary write-up of Below Zero's cloud or fog-scattering technique.** Only the development video titles and two captions exist.
- **How the moons, the gas giant and eclipses are drawn,** and how much they change underwater light, isn't documented.

## 5. Tone mapping, colour grading, bloom and other post-processing, and how the look changes by platform

### Takeaway
Both games run Unity's legacy Post-Processing Stack (v1) through a `UwePostProcessingManager`. Its debug views reveal eye adaptation (auto-exposure) and LUT-based colour grading. The December 2017 "Eye Candy" update exposed chromatic aberration, bloom, lens artefacts, ambient occlusion, reflections, dithering, motion blur, colour grading and depth of field as options with adjustable intensity. Anti-aliasing is FXAA or TAA. Players report a "Filmic" grading choice, the default in Below Zero. By platform:
- PS4 Pro and Xbox One X ran at 1440p; base PS4 targeted 30 fps.
- Below Zero next-gen hit 2160p on Series X and about 1872p on PS5, with 30 and 60 fps modes.
- The Switch lost light rays, texture and material quality and some fog distance.
- The 2026 Switch 2 presets trade shadows and resolution for frame rate.

### Cited Findings
- **The post stack:** a 2025–26 capture mod reads the game's `UwePostProcessingManager.behaviour` (a Unity `PostProcessingBehaviour`) and its `AmbientOcclusionComponent` and debug-views component from `UnityEngine.PostProcessing`, which is Post-Processing Stack v1. — [SubnauticaGBufferExtractorMod](https://github.com/SaluRamos/SubnauticaGBufferExtractorMod) **[reverse-engineered]**
- **Debug views:** the `debugrendermode` command cycles 11 debug layers: None, Depth, Normals, MotionVectors, AmbientOcclusion, EyeAdaptation, FocusPlane, PreGradingLog, LogLut, UserLut, Culling. These match that stack's built-in views for auto-exposure, depth of field and log-space LUT grading. Separate commands remove bloom (`nobloom`) and shadows (`noshadows`), and `farplane` sets view distance (default 1000). — [Fan wiki: Console Commands](https://subnautica.fandom.com/wiki/Console_Commands_(Subnautica)) **[secondary]**
- **Eye Candy Update (2017-12-07):** new options for chromatic aberration, bloom, lens artefacts, ambient occlusion, reflections, dithering, motion blur, colour grading and depth of field, which players can combine and adjust in intensity. — [Unknown Worlds: Eye Candy Update](https://unknownworlds.com/news/eye-candy-update-released) **[primary]**
- **Anti-aliasing and frame cap:** FXAA or TAA, with TAA broken by the Unity 2018.2 upgrade. Frame rate can be capped at 30–500. No HDR output. Below Zero offers FXAA or TAA at Off, Low, Medium and High. — [PCGamingWiki: Subnautica](https://www.pcgamingwiki.com/wiki/Subnautica); [PCGamingWiki: Below Zero](https://www.pcgamingwiki.com/wiki/Subnautica:_Below_Zero) **[secondary]**
- **"Filmic":** players recommend the Filmic colour-grading filter to darken Subnautica's deep biomes. Another player says Filmic is the default in Below Zero and no longer darkens things there. One Xbox player found the console image darker, which others put down to the display. — [Unknown Worlds forums: Making the Case for Murkiness, Aug–Sept 2020](https://forums.unknownworlds.com/discussion/156336/making-the-case-for-murkiness) **[community]**
- **Consoles, 2018:** PS4 Pro and Xbox One X both render at 1440p, the only enhancement besides a better frame rate. Base PS4 targeted 30 fps after years of work. Panic Button helped port the game to PS4 and Xbox One. — [GamingBolt interview with Charlie Cleveland, 2018-12-17](https://gamingbolt.com/subnautica-interview-a-conversation-about-the-games-console-launch-and-more) **[primary, interview]**; [Wccftech](https://wccftech.com/subnautica-1440p-ps4-pro-xb1x/amp/) (search summary)
- **Below Zero next-gen (2021):**

  | Platform | Resolution | Source |
  |---|---|---|
  | Xbox Series X | 3840×2160 | ElAnalistaDeBits pixel count |
  | PS5 | 3328×1872 | ElAnalistaDeBits pixel count |
  | Xbox Series S | 1600×900 | ElAnalistaDeBits pixel count |

  - Quality mode runs at 30 fps and performance mode at 60 fps, at the same resolution.
  - Performance mode lowers anti-aliasing and ambient occlusion.
  - Draw distance, shadows and textures match across consoles. PS5 has lower vegetation density.
  - Dynamic shadows from tools appear only on PC.

  — [Multiplayer.it, 2021-05-19](https://multiplayer.it/articoli/subnautica-below-zero-xbox-series-x-risoluzione-piu-alta-ps5-per-confronto.html) **[secondary, third-party pixel count]**
- **Switch (2021):** textures and materials are significantly downgraded, light rays are missing, and fog looks somewhat thicker, though water rendering holds up well. The reviewer praised the handheld image. — [Nintendo World Report, 2021-05-11](https://www.nintendoworldreport.com/review/57120/subnautica-switch-review) **[secondary]**
- **Switch, low-reliability numbers:** a comparison site claims 900p on Switch, with no shadows or ambient occlusion, far shorter draw distance and dips to 20 fps. — [gocdkeys comparison](https://gocdkeys.com/subnautica-graphics-comparison-pc-vs-ps5-vs-ps4) (search summary; not a major outlet, low reliability)
- **Switch 2 presets (2026):**

  | Preset | Target | Shadows | Handheld | Docked |
  |---|---|---|---|---|
  | High Framerate | highest frame rate | off | 720p | 1080p |
  | Balanced (default) | up to 60 fps | on | 1080p | 1440p |
  | High Quality | steady 30 fps | on | 1080p | 1440p |

  The update also fixed Below Zero's specular lighting and wrong environment textures in three biomes. — [Unknown Worlds, 2026-07-21](https://unknownworlds.com/news/subnautica-below-zero-switch-2-update) **[primary]**

### Inferences
- **The grade carries the mood.** Auto-exposure plus a LUT means the shift between bright shallows and dim caves is partly exposure adaptation, and the "Filmic" option changes the whole image's darkness. Roblox has no auto-exposure. Fake it with per-zone `ColorCorrectionEffect` Brightness, Contrast and Tint, tweened over about 1–2 s on zone change, which imitates eye adaptation cheaply.
- **The first expendables:** on weaker hardware Unknown Worlds cut shadows, ambient occlusion, light shafts and texture and material quality. They kept the water rendering and the per-biome fog colour, which marks fog and colour as the look's core. That supports an "author at the lowest Roblox quality level first" approach.

### Gaps
- **No official documentation of the colour-grading options** (Filmic and the other choices) or the default LUTs.
- **Unconfirmed settings:** whether bloom, eye adaptation or grading differ per biome, and the tonemapper curve.
- **Below Zero's post settings on Switch:** no primary or Digital Foundry-grade analysis was found, and no Digital Foundry coverage of either game was found at all.

## 6. Performance techniques for Xbox One, PS4 and Switch, and what the Switch port cut

### Takeaway
- **The world** is a voxel terrain sculpted in Unity's editor, then streamed:
  - terrain meshes stream in through a clipmap LOD with five levels that lose detail with distance;
  - entities stream by "cell level" (Near, Medium, Far, VeryFar, Batch, Global) with per-prefab load distances;
  - the far plane sits at 1000 m by default;
  - fog hides the edge.
- **The bottleneck** in 2016, per a developer, was the number of entities, animations and behaviours, not polygons. Fog thick enough to hide LOD swaps was part of the design.
- **Console work** meant years of frame-rate and hitch fixes. The 2018 PS4/Xbox One port was done with Panic Button.
- **The Switch port** needed Unity's Addressables to fix memory. Shiny Shoe and Unity engineers helped, and art was reworked for performance. The Switch still shows close pop-in, loading hitches, thicker fog, no light rays and lower-quality textures.

### Cited Findings
- **Voxel world:** the world is fully 3D and built from voxels. Unity's editor extensibility let the team build custom level tools and sculpt the voxel world inside the editor. — [Unity case study: Creating the undersea world of Subnautica](https://create.unity.com/creating-the-undersea-world-of-subnautica-case-study) **[primary]**
- **The 2016 developer view on LOD and draw distance:**
  - Terrain voxels already LOD automatically.
  - Many models have LODs, but that doesn't help much.
  - The real limit is animations, gameplay behaviours and Unity's poor handling of large entity counts, not polygons.
  - Fog was thick enough at the time to hide LOD transitions.
  - The team hoped to extend view distance in the sparse Lava Zone and maybe the Lost River, but not in denser biomes.

  — [Unknown Worlds forums, staff account Squeal_Like_A_Pig (Subnautica developer), July 2016](https://forums.unknownworlds.com/discussion/comment/2298678) **[primary, staff]**
- **Terrain clipmap config:** the file `clipmaps high.json` defines five terrain LOD levels, each with `chunksPerSide`/`chunksVertically`, `downsamples` (0, 0, 1, 2, 4) and a simplification `maxError` (0.01, 0.1, 1.0, 1.0, 10.0), plus mesh resolution and thread settings. A community-shared edit reportedly removes pop-in at a cost of about 5–10 fps on strong GPUs. A moderator said the in-game "details" option controls the clipmapping. — [Steam discussion, Feb 2023](https://steamcommunity.com/app/264710/discussions/0/3775742652432248276) **[community]**
- **Entity cell levels:** every streamed prefab declares a `LargeWorldEntity.CellLevel` (Near, Medium, Far, VeryFar, Batch, Global) that sets how far away it loads. Mods put eggs at Medium and lights with ranges over 20 m at Far. — [Nautilus docs and templates](https://github.com/SubnauticaModding/Nautilus/blob/master/Nautilus/Assets/PrefabTemplates/EggTemplate.cs); [LeeTwentyThree LightPrefab.cs](https://github.com/LeeTwentyThree/SubnauticaMods) **[reverse-engineered]**
- **Xbox One (2017-02-24):** Unknown Worlds said Xbox One performance was still not good enough. Named developers were working to raise frame rates and reduce hitches, with gains to come gradually. — [Unknown Worlds: On Xbox Performance](https://unknownworlds.com/news/on-xbox-performance) **[primary]**
- **Console launch (Dec 2018):** the console port was made with Panic Button and brought the whole game over. Cleveland said PSVR would have needed roughly 400% more optimisation than the team had achieved. — [GamingBolt, 2018-12-17](https://gamingbolt.com/subnautica-interview-a-conversation-about-the-games-console-launch-and-more) **[primary, interview]**
- **Big Little Update (Unity 2018.2):**
  - streaming and clipmap settings tuned;
  - `LargeWorldStreamer` file I/O moved to another thread to cut stalls;
  - distance fields loaded asynchronously;
  - animation culling and memory-layout optimisations;
  - Kelp Forest performance work;
  - normal maps optimised.

  The post is dated 11.05.19; the fan wiki lists 2019-12-11. — [Unknown Worlds: Big Little Update](https://unknownworlds.com/news/subnautica-big-little-update-released) **[primary]**; [Fan wiki](https://subnautica.fandom.com/wiki/Update_History_(Subnautica))
- **Update 87 (2020-08-05):** improved world streaming (players could no longer outrun terrain in the PRAWN suit), fixed clipmap settings for PC and Mac, fixed props fading in, and fixed a cloud quality issue. — [Fan wiki: Update History](https://subnautica.fandom.com/wiki/Update_History_(Subnautica)) **[secondary]**
- **The Switch port and memory:** before the optimisation work the games missed frame rates and suffered "a lot of hitching problems and memory crashes" (Max McGuire). Unity engineers adapted the Addressable Asset System to Subnautica's architecture, which McGuire credits with getting the Switch version shipped. — [Unity case study](https://create.unity.com/creating-the-undersea-world-of-subnautica-case-study) **[primary]**
- **The Switch port and streaming:** Subnautica's PC-era streaming pushes PC hardware hard, and Unknown Worlds doubted it could hit its targets on Switch. With help from Shiny Shoe and Unity, it put heavy performance effort into both code and art. Full-scale engineering started about 18 months before the March 2021 interview, after a bare-bones test about two years before it. — [Nintendo Life interview with Ted Gill, 2021-03-28](https://www.nintendolife.com/news/2021/03/feature_subnautica_switch_dev_-_it_wasnrt_always_our_intention_to_release_them_together) **[primary, interview]**
- **What the Switch shows:**
  - pop-in sometimes very close to the camera;
  - regular hitches when a new map segment loads;
  - long frame-rate drops in some areas;
  - thicker fog, no light rays, downgraded textures and materials.

  — [Nintendo World Report, 2021-05-11](https://www.nintendoworldreport.com/review/57120/subnautica-switch-review) **[secondary]**. Nintendo Life likewise noted a visual downgrade, brief hiccups entering new areas, and pop-in. — [Nintendo Life review](https://nintendolife.com/reviews/nintendo-switch/subnautica_plus_subnautica_below_zero_double_pack) (search summary)
- **Below Zero, Dec 2020:** the Teeny-Tiny Update brought streaming and memory optimisations and art performance work. — [Fan wiki: BZ Update History](https://subnautica.fandom.com/wiki/Update_History_(Below_Zero)) **[secondary]**
- **Murk versus pop-in:** less murk worsens pop-in (ExtraOptions warning), and a longer draw distance has a severe performance cost (Murky Waters thread, 2018). — [Nexus ExtraOptions](https://www.nexusmods.com/subnautica/mods/154) (search summary); [forum, 2018](https://forums.unknownworlds.com/discussion/comment/2378880) **[community]**
- **Texture budget:** the game's hidden texture-quality option (0–4) maps to Unity's `QualitySettings.masterTextureLimit`, which drops 0–4 of the top mip levels from every texture. — [ExtraOptions source](https://github.com/m22spencer/Subnautica-ExtraOptions) **[reverse-engineered]**

### Inferences
- **The developer's 2016 diagnosis matches this project's plan.** Entity count and per-entity behaviour, not triangles, limited Subnautica, which is why the Roblox design keeps fish as server data and draws them from pooled anchored meshes. Subnautica's cell levels (small things near, landmarks far) are the same idea as a per-class render radius.
- **Fog is part of the streaming system.** Subnautica's pop-in complaints all come from places where entities unload inside the fog's visible range. On weaker hardware the Switch thickened the fog, which is the same fix. Rule for Roblox: fog reaches full density before the fish render radius and the streaming radius, per zone.
- **Subnautica's cut order is a ready-made tier list:**
  1. light shafts;
  2. shadows and ambient occlusion;
  3. texture and material quality;
  4. fog distance;
  5. never the per-biome fog colour or the water.

### Gaps
- **No numeric load distances** for the cell levels, and no exact Switch fog or far-plane values.
- **No Switch resolution or frame-rate figures** from a reliable analyst. No Digital Foundry coverage was found.
- **No frame-time budgets** in milliseconds from Unknown Worlds for any platform.
- **Occlusion culling:** whether the game uses Unity's occlusion culling (beyond the "Culling" debug view) isn't documented.

## 7. What the developers have said about the technical choices, and what they got wrong or changed late

### Takeaway
The only primary rendering explanation is the February 2016 Game Developer piece on the H2.O update (Max McGuire). It covers Tessendorf waves, reflections, sunlight falling off with depth, volumetric per-region water and lighting data, and caustics and light shafts tied to the surface. It is also candid about the main mistake: physically accurate blue water that artists hated, fixed by decoupling the two absorption paths and handing designers the controls.

Later course corrections:
- per-location reflections (2016);
- sun shafts that leaked inside bases until December 2017;
- stars showing through moons until December 2017;
- TAA broken by the 2018.2 engine upgrade;
- long-running pop-in and streaming fixes (2016–2020);
- 2026 fixes to Below Zero's specular lighting, some biome textures and weather inside caves.

No GDC or Unite rendering talk by Unknown Worlds was found. Cleveland's GDC 2019 talk is about design.

### Cited Findings
- **The H2.O post (2016-01-14):** the update overhauled the ocean graphics, with new surface water, longer draw distances and richer colours. Max McGuire rebuilt large parts of the rendering system. — [Unknown Worlds: H2.O Update](https://unknownworlds.com/subnautica/h2-o-update-released/) **[primary]**
- **Lessons stated in 2016:**
  - physically accurate colour was rejected for art-directed colour near the player;
  - designers needed control of many parameters;
  - photographic tricks (red filters, strobes) were too costly;
  - artificial light was unresolved at the time.

  — [Game Developer, 2016-02-16](https://www.gamedeveloper.com/design/how-i-subnautica-i-plunges-deeper-into-rendering-realistic-water) **[primary]**
- **Reflections:** "location accurate lighting" (objects stopped reflecting the Safe Shallows) came on 2016-01-28 and 2016-02-25. — [Fan wiki: Update History](https://subnautica.fandom.com/wiki/Update_History_(Subnautica)) **[secondary]**
- **Sun shafts and stars:** fixed in December 2017 (shafts hidden by shadows inside bases; stars no longer through moons and clouds). — [Unknown Worlds: Eye Candy Update](https://unknownworlds.com/news/eye-candy-update-released) **[primary]**
- **Engine history:**

  | Game | Unity version | When |
  |---|---|---|
  | Subnautica | 5.6.2p4 | around 1.0, checked 2018 |
  | Subnautica | 2018.2.16f1 | Big Little Update, 2019 |
  | Subnautica | 2019.4.36f1 | now; Living Large, Dec 2022, unified it with Below Zero |
  | Below Zero | 2019.4.36f1 | now |

  TAA broke in the 2018.2 upgrade. — [PCGamingWiki](https://www.pcgamingwiki.com/wiki/Subnautica); [Unknown Worlds: Big Little Update](https://unknownworlds.com/news/subnautica-big-little-update-released); [Unknown Worlds: Living Large](https://unknownworlds.com/news/subnautica-living-large-update-released) (search summary)
- **Pop-in, a recurring theme:**
  - The developer said fog hid LOD in 2016.
  - Players wanted denser fog to hide pop-in in 2020.
  - The 2019–2020 patches tuned streaming and clipmaps.
  - In 2021 a reviewer noted pop-in was never the game's strong point.

  — [forum staff reply, 2016](https://forums.unknownworlds.com/discussion/comment/2298678); [Making the Case for Murkiness, 2020](https://forums.unknownworlds.com/discussion/156336/making-the-case-for-murkiness); [Big Little Update](https://unknownworlds.com/news/subnautica-big-little-update-released); [Nintendo World Report, 2021](https://www.nintendoworldreport.com/review/57120/subnautica-switch-review)
- **A long-lived fog bug:** while the camera is inside a vehicle, outside base objects get no fog. A 2020 mod forces the outside state to hide it. — [ExtraOptions](https://github.com/m22spencer/Subnautica-ExtraOptions) **[reverse-engineered]**
- **Late fixes (2026):** the Switch 2 update fixed Below Zero's specular lighting and wrong environment textures in Deep Purple Vents, Lilypad Islands and Thermal Spires, removed weather from caves, and restored missing glow effects. — [Unknown Worlds, 2026-07-21](https://unknownworlds.com/news/subnautica-below-zero-switch-2-update) **[primary]**
- **Talks:** Charlie Cleveland's GDC 2019 talk, "The Design of Subnautica", covers design (exploration, discovery, the unknown), not rendering. No art or rendering talk by Unknown Worlds staff was found. — [GDC Vault](https://gdcvault.com/play/1025745/The-Design-of-Subnautica) (search summary)
- **Studio context:** about 28 staff, Unity since 2013, Plastic SCM with the Unity editor itself kept in the repository. — [Unity case study](https://create.unity.com/creating-the-undersea-world-of-subnautica-case-study) **[primary]**

### Inferences
- **The process lesson is "physical start, art-directed finish".** The defaults mirror real water absorption, then each biome bends the spectrum, the start distance and the emissive colour for readability and identity. A small team then tuned about 145 records by hand, mostly as copies of a few open-water looks with lighting zeroed for caves and wrecks.
- **The look survived every platform cut** because it lives in data (fog colours and spectra, emissive strengths) and in baked cubemaps rather than in expensive passes. That is the strongest argument for a Roblox game to put its effort into a per-zone parameter table and emissive art, not into effects that low-end phones will turn off.

### Gaps
- **No primary source** describes Below Zero's rendering changes (beyond patch-note lines and development video titles), the water-surface shader, or the per-biome volume system after 2016.
- **The developers' later view** on what they would do differently in rendering (for example, whether Subnautica 2's move to Unreal Engine 5 was motivated by these limits) wasn't researched here. It falls outside this scope.
