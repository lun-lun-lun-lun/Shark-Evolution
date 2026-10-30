# Art direction for game water: textures, colour and lighting

Research notes, 2026-10-30, for a stylized, kid-friendly Roblox shark game on low/mid-end phones. Labels used throughout:

- **[doc]**: a studio talk or paper, an engine's documentation, or a tutorial author describing their own work.
- **[community]**: forum posts, asset listings, fan recreations, or search-result snippets for pages I could not open. These are weaker evidence.
- **[calc]**: my own arithmetic on cited data.
- **[opinion]**: my recommendation. None of it has been tested on a phone.

The project's constraints come from its own wiki: [water.md](../../wiki/systems/water.md) and [rendering.md](../../wiki/systems/rendering.md). In short: no custom shaders, no Terrain water, skinned mesh tiles with SurfaceAppearance for the surface, and fog plus tint by depth zone underwater.

## 1. Textures: which maps water uses, how they are made, tiling, compression and mipmaps

### Takeaway
Studios build water from a small kit. Typically that's one tileable normal map sampled two or more times at different scales, directions and speeds. One cheap noise texture gets reused for foam, UV distortion and breaking up normal strength. A depth or distance colour ramp sets the body colour. A foam mask comes from the simulation or from depth, and painted foam textures are layered on top. A tileable caustics texture, sampled twice, is optional.

Flow maps are low resolution (Valve used about 4 texels per metre) and are generated in Houdini, not painted. Repetition is hidden by layering, large noise offsets and hex-tiling. Normals are stored in two channels (BC5, or ASTC with an `rrrg` swizzle), and distant shimmer is controlled by lowering specular power, not bumpiness. Roblox can't run any of these per-pixel tricks, so each one has to be baked into the colour, normal, roughness or emissive maps, or built from geometry and particles.

### Cited Findings

#### Normal maps: single, layered or simulated
- [doc] Sea of Thieves simulates its ocean with the FFT technique from Tessendorf (2001), then adds stylisation on top. — [Ang et al., "The Technical Art of Sea of Thieves", SIGGRAPH 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- [doc] Rare started "from a photorealistic base", which made it "easy for them [artists] to get something that looks stylised but still behaves like water" (Mark Lucas, Rare). — [MCV/Develop on the Sea of Thieves dev diary](https://www.mcvuk.com/development-news/rares-sea-of-thieves-started-with-photorealistic-water/)
- [doc] Nimue, a student UE5 project, built its wave normal map in Substance 3D Designer. It samples the map twice, panning in opposite directions at different speeds, and one sample is faster and stronger to suggest the wind direction. The panning maths runs in the vertex shader. — [80.lv, Nimue water breakdown](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue/)
- [doc] Nimue hides tiling with a large panning noise that offsets the wave UVs. A second sample of the same noise, at a different tiling, speed and direction, varies the normal strength, so the one noise texture is sampled four times in all. Waves are masked out in the far distance using pixel depth. The authors' lesson is that one small noise texture sampled at different scales can drive many features. — [80.lv, Nimue](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue/)
- [doc] Nimue kept only "very reduced gravity waves" and dropped capillary ripples as too detailed for its calm, rounded style. — [80.lv, Nimue](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue/)
- [doc] Roystan's toon water distorts its noise UVs with a two-channel, normal-map-like distortion texture at a "Surface Distortion Amount" of 0.27. — [Roystan, Toon Water Shader](https://roystan.net/articles/toon-water/)
- [doc] Unity's 2022 nature-shader sample blends normals the cheap way: add the red and green channels, set blue to 1, then raise the strength a little. Their reason: "Accuracy is not the top priority" on large surfaces. — [Unity blog, nature shaders in 2022 LTS](https://unity.com/blog/engine-platform/nature-shaders-with-shader-graph-in-2022-lts)

#### Flow maps
- [doc] Valve (Left 4 Dead 2 and Portal 2): a flow texture covers the whole water surface and stores one 2D vector per point, while the normal map tiles over it. In Vlachos's words, flow maps are "Relatively low resolution: ~4 texels/meter" and "Impractical to paint directly", so they were generated in Houdini from imported level geometry with procedural masks. — [Vlachos, "Water Flow in Portal 2", SIGGRAPH 2010](https://alex.vlachos.com/graphics/Vlachos-SIGGRAPH10-WaterFlow.pdf)
- [doc] The distortion only looks convincing for about "the first 1/3 of uv space". So two layers, each "offset half a phase", are cross-faded. Offsetting the phases fixes repetition, and a noise texture fixes the pulsing. Normal strength is scaled down by flow speed. — [Vlachos 2010](https://alex.vlachos.com/graphics/Vlachos-SIGGRAPH10-WaterFlow.pdf)
- [doc] Compared with two scrolling normal maps, flow adds 2 texture fetches (flow and noise) and 21 pixel-shader instructions. It was built for ps2.0b PCs and the Xbox 360. — [Vlachos 2010](https://alex.vlachos.com/graphics/Vlachos-SIGGRAPH10-WaterFlow.pdf)
- [doc] In Left 4 Dead 2 playtests, with the swamp water flowing along the route, "testers took 17% fewer wrong turns" and crossed the level faster. — [Vlachos 2010](https://alex.vlachos.com/graphics/Vlachos-SIGGRAPH10-WaterFlow.pdf)
- [doc] To flow floating debris (a colour map), Valve shifted the distortion range to run from −fraction to +fraction, so the debris rests at zero distortion. — [Vlachos 2010](https://alex.vlachos.com/graphics/Vlachos-SIGGRAPH10-WaterFlow.pdf)

#### Foam masks
- [doc] Sea of Thieves makes foam in two places. One is wave peaks, using Tessendorf's method. The other is around objects that cut the surface, found with depth-buffer comparisons inside a window centred on the camera. The foam buffer is blurred a little more each frame, through feedback, to fake dispersal and give "a softer mask, more in keeping with the style of the game". The mask is then "blended with artist-authored textures to give a more stylized appearance". — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- [doc] Sea of Thieves foam depends on the weather: "Stormy water will have more foam", while "calm water will only show foam generation around intersecting objects". — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- [doc] Roystan's toon foam:
  - A Perlin noise texture (Y tiling 4), scrolled at (0.03, 0.03), is thresholded at a cutoff of 0.777 to give binary toon shapes.
  - Near intersecting geometry the cutoff is lowered by depth, with foam distances between 0.04 and 0.4, to make shoreline foam.
  - Foam depth around objects is scaled by the angle between the water normal and the object's normal.
  - Edges are anti-aliased with a smoothstep 0.01 wide.
  - Foam is alpha-blended, because additive blending gave odd colours, such as red foam turning pink.
  
  — [Roystan](https://roystan.net/articles/toon-water/)
- [doc] Blender's Ocean modifier (FFT-based):
  - **Bake output:** OpenEXR sequences `disp_####.exr`, `normal_####.exr` and `foam_####.exr`.
  - **Foam:** Coverage runs from about −1 to 1, and negative values keep only the topmost peaks. Foam Fade accumulates foam from earlier frames so it lingers.
  - **Grid:** a Resolution of 16 gives a 256×256 simulation grid. Spatial Size is in metres. Repeat X/Y tiles the grid, and its UVs continue outside 0–1.
  - **Waves:** Choppiness adds sideways displacement for sharper peaks.
  - **Spectra:** Turbulent (Phillips), Established (Pierson–Moskowitz), Established Sharp Peaks (JONSWAP + PM) and Shallow Water (for water under about 10 m, JONSWAP + TMA).
  
  — [Blender 4.5 manual, Ocean modifier](https://docs.blender.org/manual/en/4.5/modeling/modifiers/physics/ocean.html)
- [community] Blender's Ocean modifier is a port of the open-source Houdini Ocean Toolkit. — [Blender manual (search snippet)](https://docs.blender.org/manual/en/4.5/modeling/modifiers/physics/ocean.html)

#### Caustics textures and flipbooks
- [doc] Zucconi's recipe uses one tileable black-and-white caustics texture, sampled twice with different scale, offset and speed. The two samples are combined with `min`, because "Simply averaging them will not yield a good result". Values above 1 are left in on purpose, for HDR plus bloom. An optional RGB split offsets each channel's UVs by ±s. He gives no tuned numbers. — [Alan Zucconi, "Believable Caustics Reflections"](https://www.alanzucconi.com/2019/09/13/believable-caustics-reflections/)
- [community] OpenGameArt has a CC0, 16-frame, pre-rendered caustics animation. — [OpenGameArt (search snippet)](https://opengameart.org/content/water-caustics-effect-small)
- [community] In Unreal, a flipbook tiles the whole sheet unless a Frac goes between the TexCoord and FlipBook nodes. — [Unreal forum (search snippet)](https://forums.unrealengine.com/t/tiling-flipbook-textures-is-there-a-way-to-only-tile-the-uv-space-sample-on-one-frame-of-the-sheet/335841)
- [doc] Nimue made its caustics from a Voronoi pattern exported through a render target, then duplicated, rotated, coloured and blended it in Photoshop. The pattern is projected onto the lakebed and distorted by the panning noise. The team admits caustics are implausible under their soft diffuse lighting, but kept them because "it felt right aesthetically". — [80.lv, Nimue](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue/)

#### Noise, colour ramps, reflections and cube maps
- [doc] Roystan's depth ramp lerps from shallow (0.325, 0.807, 0.971, α 0.725) to deep (0.086, 0.407, 1, α 0.749) over a "Depth Maximum Distance" of 1 unit. The noise is a texture rather than procedural, and Perlin noise avoids unnatural repetition. — [Roystan](https://roystan.net/articles/toon-water/)
- [doc] Nimue blends two scattering colours by camera distance, ScatteringColorNear (blue) to ScatteringColorFar (orange), which keeps the water's colour separate from the sky's. — [80.lv, Nimue](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue/)
- [doc] Reflections in Unity's Ghibli-style stream: the cheapest option samples a box-projected reflection probe. Planar reflection looks better but "is more computationally expensive". — [Unity blog](https://unity.com/blog/engine-platform/nature-shaders-with-shader-graph-in-2022-lts)
- [doc] Nimue keeps reflections "present but less pronounced". The Specular input is set very low, and roughness is lerped by camera distance (RoughnessNear and RoughnessFar) to dim reflections close to the camera. — [80.lv, Nimue](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue/)
- [doc] Seen from below, Sea of Thieves uses a Snell's-window effect to show the scene above the surface. — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)

#### Anti-tiling
- [doc] In Valve's flow water, offsetting each layer's phase solved repetition and a noise texture solved pulsing. — [Vlachos 2010](https://alex.vlachos.com/graphics/Vlachos-SIGGRAPH10-WaterFlow.pdf)
- [doc] Nimue offsets its wave UVs with a large-scale panning noise and varies normal strength with a second noise. — [80.lv, Nimue](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue/)
- [community] Hex-tiling (Mikkelsen 2022, JCGT) adapts Heitz and Neyret's 2018 stochastic texturing:
  - Each hexagonal cell samples the texture at its own random offset.
  - A contrast function on the blend weights reduces the washed-out look of averaged samples.
  - It needs no precomputed transform textures.
  - A Godot port recommends a contrast of 0.75 and warns that higher values expose the hex borders.
  
  — [JCGT, "Practical Real-Time Hex-Tiling" (search snippet)](https://jcgt.org/published/0011/03/05/paper.pdf); [Godot port (search snippet)](https://godotshaders.com/shader/stochastic-hex-tiling-mikkelsens-adaptation/)

#### Compression and mipmaps of normal maps
- [doc] ASTC normal maps store only X and Y, like BC5. Compress with the `rrrg` swizzle (the `-normal` option), sample `.ga` in the shader, and rebuild Z with `sqrt(1 − dot(xy, xy))`. For BC5-style ordering, use `-normal -esw gggr` to compress and `-dsw arz1` to decompress. — [Arm astc-encoder docs](https://github.com/ARM-software/astc-encoder/blob/main/Docs/Encoding.md)
- [doc] Specular aliasing, per Self Shadow:
  - MSAA and TAA don't stop specular shimmer.
  - Scaling bumpiness down with distance makes the surface look shinier. Lowering specular power is a better first approximation.
  - Toksvig AA "can't be used with two-component input normals, such as 3Dc and (typically) DXT5". A precomputed "Toksvig map" (gloss from the filtered mips) "compresses really well".
  - LEAN mapping costs about 8× DXT storage, yet shipped in Civilization V, whose water is the post's "case in point".
  
  — [Self Shadow, "Specular Showdown in the Wild West"](https://blog.selfshadow.com/page/13)
- [community] Toksvig's "Mipmapping Normal Maps" uses how much the averaged normal shortens as a measure of bumpiness, and reduces gloss to match. — [NVIDIA whitepaper (search snippet)](https://developer.download.nvidia.cn/whitepapers/2006/Mipmapping_Normal_Maps.pdf)

#### Roblox specifics
- [doc] SurfaceAppearance:
  - Normal maps are tangent space with the OpenGL convention (green means up). A uniform (127, 127, 255) is flat, and world-space or object-space maps aren't supported.
  - The final look "depends on the user's device and graphics quality level".
  - When published, the maps are baked into one texture pack asset.
  - `Color` tints the colour map.
  - At part Transparency 0.02 or higher, a smoother blend is used that "does not support all effects and occlusion may not be perfect".
  
  — [Roblox docs, SurfaceAppearance](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance)
- [doc, project] SurfaceAppearance has no UV offset or scroll, so the wiki moves the mesh to move the ripple pattern. In Studio at Graphics Quality 1, the mesh lost its normal map and specular: the surface turned flat navy and the sun became blocky white smears. The colour map and emissive "light web" survived, and the wiki suggests baking ripple detail into the colour map. — [wiki/systems/water.md](../../wiki/systems/water.md)
- [doc, project] Texture budgets: fish 256², hero sharks 512² or smaller. Identical meshes batch into one draw call only if they share the same SurfaceAppearance or texture. — [wiki/systems/rendering.md](../../wiki/systems/rendering.md)

### Inferences
- [inference] Sea of Thieves, Nimue, Roystan and Valve follow the same pattern: one simulation or noise source sampled several ways, with hand-made texture layered on top for the style. That is cheap in memory, which suits phones. A plausible kit is one 256² or 512² ripple normal, one 256² noise/foam texture and one 256² caustics texture. The sizes are [opinion]; I found no authoritative resolution figures.
- [inference] An FFT ocean is periodic over its simulated patch, because that is how the FFT works. A Blender Ocean bake at a fixed Spatial Size should therefore tile seamlessly. Check this by tiling the baked image 2×2 before using it.

#### What translates to the Roblox shark game
- With no custom shaders, none of these can run at runtime: depth-based shoreline foam, depth colour ramps, refraction, flow-map distortion, `min`-blended caustics, roughness that changes with distance, or stochastic/hex-tiling. Each must be baked into the ColorMap, NormalMap, RoughnessMap or emissive mask, or built from geometry and particles. [inference]
- Bake Roystan-style thresholded noise (crisp white toon streaks) into both the ColorMap and the emissive mask. The pattern doesn't depend on lighting, so it should survive the low quality levels that dropped the normal map and specular in the bake-off. This is the wiki's own "ripple detail baked into the colour map" idea, made into a style. [inference]
- One SurfaceAppearance can't blend two scrolling normal layers. Instead, give the normal map and the colour-map breakup different repeat periods within the 32-stud tile, for example 2 normal repeats and 1 colour repeat per tile [opinion]. The wiki's lattice drift already stops the pattern reading as a static grid.
- Foam rings around rocks and islands have to be geometry: ring meshes or flat strips at sea level carrying a toon foam texture, or flat particle rings like the planned splash ring. Nimue dropped hand-placed foam meshes as "too inflexible", but on Roblox that is the approach that works. [inference]
- Caustics: water.md already proposes two scrolled Texture layers on the seabed. Overlapping transparent layers add up rather than taking the `min`, so keep both layers thin-lined and sparse, and use scales that aren't multiples of each other so the overlaps don't form a grid. [opinion]
- Shimmer: the wiki's plan to draw far water as flat parts beyond the tile grid matches Nimue's masking of far waves. Keep the ripple normal map low-frequency and gentle, because fine normal detail mips into noise and sparkles on small screens. [inference]
- Normal compression on Roblox is chosen by the engine; the pages I read don't document it. Author normals with smooth gradients and no single-pixel detail, then check the published asset on a phone. [inference]
- Pipeline fit: the developer already builds art in Blender (`art/models/lemon-shark/recipe.py`). A Blender Ocean bake (Shallow Water spectrum, low wind) gives one static `normal_0001.exr` → convert to an 8-bit PNG in the OpenGL convention → tile-test it. Substance Designer is the alternative, as in Nimue. One frame is enough, because SurfaceAppearance can't animate textures. [opinion]

### Gaps
- I found no primary texture breakdown for Wind Waker, Genshin Impact, Fortnite, Pokémon or Animal Crossing. Nathan Gordon's Wind Waker analysis ([Medium](https://medium.com/@gordonnl/wind-waker-graphics-analysis-a0b575a31127)) returned 403. For Animal Crossing there is only a GameXplain video ([Nintendo Wire](https://nintendowire.com/news/2019/06/24/animal-crossing-new-horizons-tech-analysis-explains-why-it-looks-so-pretty/)). I found no miHoYo water talk.
- I found no authoritative production numbers for water normal map resolution or texel density, other than Valve's flow maps at about 4 texels per metre.
- Inigo Quilez's texture-repetition article returned 404 at both URLs I tried, and the Polycount wiki's normal map compression page refused the connection.
- The pages I fetched don't say how Roblox compresses SurfaceAppearance normal maps on Android and iOS, the maximum map resolution, or how mips are filtered.
- I found nothing on Houdini's own workflow for baking tileable ocean maps, only Blender's port.

## 2. Colour: deep, shallow, tropical, stormy and night water; stylized versus realistic; depth gradients, foam colour and colour theory

### Takeaway
Real water's colour comes from absorption. Red light is mostly gone within a few metres and green within a few tens of metres, so with depth the water runs cyan → azure → ultramarine → dark. Particles push coastal water greener, and white bottoms push it toward cyan.

Stylized work keeps that order of hues but controls saturation and value:
- Pixar pushed pale blue to royal blue and refused the real fade to grey.
- Nimue chose a mid-value, low-contrast water so it wouldn't steal focus, with orange sky and distance as the complement.
- Sea of Thieves shifts from a deep colour toward a lighter subsurface colour at wave peaks and toward the sun.

None of the named games has a published hex palette. The numeric anchors I could document are Roystan's defaults (#53CEF8 to #1668FF), Roblox Terrain's default tint (#0D545C), and a ramp computed from measured pure-water absorption.

### Cited Findings

#### Physics: realistic anchors
- [doc] Pure water is blue because of "weak absorption in the red part of the visible spectrum", caused by overtone vibration bands near 660–740 nm.
  - "A few tens of meters of water will absorb all light."
  - Scattering sends blue light back up, and particles can shift it toward green.
  - Algae give blue-green water and glacial rock flour gives light turquoise. White-painted pools look cyan.
  - The reflected sky adds azure, and how much depends strongly on the viewing angle.
  
  — [Wikipedia, Color of water](https://en.wikipedia.org/wiki/Color_of_water)
- [doc] Pure-water absorption (Pope and Fry 1997), in 1/cm; multiply by 100 for 1/m:

  | Wavelength | Absorption (1/cm) |
  |---|---|
  | 450 nm | 0.0000922 |
  | 475 nm | 0.000114 |
  | 500 nm | 0.000204 |
  | 550 nm | 0.000565 |
  | 600 nm | 0.002224 |
  | 650 nm | 0.0034 |
  | 700 nm | 0.00624 |

  — [OMLC data file](https://omlc.org/spectra/water/data/pope97.txt) ([index](https://omlc.org/spectra/water/abs/index.html))
- [community] NOAA: red light is filtered out quickly with depth. "At 100 meters ... a red fish is difficult, if not impossible to see", and light from above is gone by about 1,000 m. — [NOAA Ocean Explorer (search snippet)](https://oceanexplorer.noaa.gov/?p=1945); [NOAA light and color fact sheet (search snippet)](https://origin.oceanexplorer.noaa.gov/edu/materials/light-and-color-fact-sheet.pdf)
- [community] Water looks bluer when you look straight down at it, and whiter or greener at grazing angles. — [Khronos forum (search snippet)](https://community.khronos.org/t/water-surface-rendering/35142)
- [doc] The Forel–Ule scale classifies sea and lake colour with 21 standard colours. Wikipedia gives no RGB values for them. — [Wikipedia, Forel–Ule scale](https://en.wikipedia.org/wiki/Forel-Ule_scale)

#### Stylized practice
- [doc] Pixar on Finding Nemo:
  - The water was caricatured like the fish, with richer colours and more pronounced lighting than the real ocean.
  - A pale blue was pushed to a deeper royal blue.
  - Real water fades to grey with distance, but the film kept its water "saturated with color".
  - Sets were limited to roughly how far you can see underwater, about 100–200 feet.
  - "We didn't want to fool the audience that they are in a real world" (Dylan Brown).
  
  — [AWN, "Finding the Right CG Water and Fish in Nemo"](https://www.awn.com/animationworld/finding-right-cg-water-and-fish-nemo)
- [doc] Nimue's colour process:
  - Very dark and very light water values were rejected for "too great a contrast" that pulled focus, so the team used a medium tone.
  - Hue and saturation variants were tested against the sky, the player and the background, and the least contrasting one won.
  - The palette is mostly unsaturated blues, with the sky and distant objects in orange. Greens and yellows are avoided or heavily desaturated.
  - Colours were mocked up in 2D first, then tested in the scene.
  
  — [80.lv, Nimue](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue/)
- [doc] Sea of Thieves blends "between a deep water colour and a sub-surface water colour", driven by view angle, sun direction and a wave peak mask taken from the FFT choppiness. Peaks "show more sub-surface due to shorter distance traveled by light through the water". — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- [doc] Roystan's defaults: shallow (0.325, 0.807, 0.971, α 0.725), deep (0.086, 0.407, 1, α 0.749), foam (1, 1, 1, 1), alpha-blended. — [Roystan](https://roystan.net/articles/toon-water/)
- [doc] Roblox Terrain water:
  - WaterColor defaults to [0.05, 0.33, 0.36], a dark teal. It is a tint blended with the water's base appearance.
  - WaterTransparency defaults to 0.3, and WaterReflectance to 1.
  
  — [Roblox docs, Terrain](https://create.roblox.com/docs/reference/engine/classes/Terrain)
- [community] Terrain water colour applies to the whole game. Developers report one body of water per terrain and no way to set the underwater fog colour separately. — [Roblox Wiki (search snippet)](https://roblox.fandom.com/wiki/Water); [DevForum, "Terrain Water Limitations" (search snippet)](https://devforum.roblox.com/t/terrain-water-limitations/38920)
- [doc] Valve:
  - Left 4 Dead used a colour-correction "saturation threshold" to keep health packs, blood and exits vivid: "Anything below that moves towards gray."
  - Team Fortress 2 separated its teams with warm, natural palettes against cool, industrial ones.
  
  — [Game Developer, "How Valve makes art to enhance gameplay"](https://www.gamedeveloper.com/art/in-depth-how-valve-makes-art-to-enhance-gameplay)
- [community] Wind Waker's opaque water is a trademark of its look, and it let the developers avoid rendering underwater geometry. — [Zelda Universe (search snippet)](https://zeldauniverse.net/2023/07/11/zeldas-study-links-hidden-swimming-animation/)
- [community] Fan "cartoon water" shaders for the Wind Waker look expose three colours: white, blue and darker blue. One Polycount user suggests the waves are a tiling wave texture moved by a panner, with a second alpha plane on top. — [BlenderNation (search snippet)](https://www.blendernation.com/2015/09/16/cartoon-water-shader/); [Polycount (search snippet)](https://polycount.com/discussion/comment/1580436)
- [community] Generic palettes, not taken from any game:

  | Palette | Colours | Source |
  |---|---|---|
  | Ocean | #003F5C (deep blue), #2A9D8F (teal), #48CAE4 (aqua), #90E0C8 (seafoam), #E9D8A6 (sand), #1B263B (navy) | [Made Good Designs (search snippet)](https://madegooddesigns.com/ocean-color-palette/) |
  | Coral reef | #FF6F61, #FFB74D, #4DB6AC, #009688, #004D40 | [Piktochart (search snippet)](https://piktochart.com/tips/coral-reef-color-palette) |
  | Reef accents | #00A896 ("Healthy Reef"), #F28482 ("Coral Pink") | [Colorswall (search snippet)](https://colorswall.com/palette/578679) |

### Inferences
- [calc] In 8-bit hex: Roystan shallow is #53CEF8 and deep is #1668FF. Roblox Terrain's default WaterColor is #0D545C.
- [calc] Using Pope and Fry, with 650, 550 and 450 nm standing in for R, G and B, here is how much light survives each path length:

  | Path | Red (650 nm) | Green (550 nm) | Blue (450 nm) |
  |---|---|---|---|
  | 1 m | 71% | 94% | 99% |
  | 5 m | 18% | 75% | 95% |
  | 10 m | 3% | 57% | 91% |
  | 20 m | 0.1% | 32% | 83% |
  | 50 m | ~0% | 6% | 63% |
  | 100 m | ~0% | 0.4% | 40% |

  The 600 nm orange keeps 11% at 10 m. Seeing the seabed from the surface doubles the path.
- [calc] White light through pure water (one way, no scattering), converted to sRGB:

  | Depth | Colour |
  |---|---|
  | 5 m | #76E1FA |
  | 10 m | #33C7F5 |
  | 20 m | #049AEB |
  | 50 m | #0045D0 |
  | 100 m | #000CA9 |

  This is the order of hues to follow: pale cyan → cyan → azure → royal → ultramarine. The values themselves are too bright and too saturated for fog, because real light at depth has already been dimmed on its way down, and particles in seawater add green.
- [inference] The precedents agree. Pixar says keep water saturated and don't let it go grey with distance. Nimue says keep it mid-value so characters read on top. Valve says save the most saturated colours for what matters. Together: saturated, mid-value water, with dark values reserved for depth and saturated warm colours reserved for gameplay objects (food fish, pickups, the player's markings).
- [inference] Foam colour: pure white with alpha blending is the documented default (Roystan), and Sea of Thieves dresses its foam mask with painted textures. Roblox's Default tone mapper is "vivid colors and high contrasts" (see section 3), and an emissive mask could push foam to clip. A slightly cool off-white such as #F2FBFF should keep foam detail [opinion].
- [inference] Kid-oriented Roblox games that use Terrain water get one global tint (default #0D545C), so their zone variety has to come from Lighting, Atmosphere and ColorCorrection. The project's mesh water can vary per zone through the SurfaceAppearance `Color` tint.

#### Starter palette for the shark game [opinion, check on a phone]
Each value follows the hue order above and keeps saturation up and values at mid-tones, per the Pixar, Nimue and Valve precedents.

| Role | Hex | Why |
|---|---|---|
| Lagoon or shallow surface over sand | #3FCFE0 | Between the 5 m and 10 m pure-water hues (#76E1FA, #33C7F5), nudged greener for sand and particles. |
| Open-sea surface seen from above | #1673C0 | The 20 m azure at mid value (L* about 47), so the glint path and white foam read on top. |
| Foam, glints, splash spray | #F2FBFF | Cool off-white (L* about 98), roughly 50 L* above the open sea. |
| Fog in the sunlit zone, underwater | #2C9ED8 | Bright, saturated azure (L* about 62). |
| Fog in the middle zone | #1B5FAA | Royal blue (L* about 40). |
| Fog in the deep zone | #123A78 | Dark ultramarine, still clearly blue (L* about 25). |
| Fog in the abyss | #0A1A3D | Never pure black (L* about 10), so silhouettes still read. |
| Stormy surface | #3E6470 | Desaturated slate-teal at lower value. Raise foam coverage too, as Sea of Thieves does for storms. |
| Night surface and moon glint | #0E2347 / #CFE6FF | Dark blue with cool highlights. |
| Sunset glint and sky accent | #FFB06A | Warm complement to azure, Nimue's blue/orange split. |
| Coral accents | #FF6F61, #FFB74D, #F28482 | From the community reef palettes. Warm complements to the water. |
| Sand: dry, half wet, fully wet | #E9D8A6 / #BAAC83 / #70684E | Lagarde's darkening applied to sand (section 4). |

- [calc] The four fog colours step down in lightness by about 15–22 L* each (62 → 40 → 25 → 10). That keeps the depth zones distinct even on a dim screen.

### Gaps
- I found no official or measured hex palettes for Wind Waker, Sea of Thieves, ABZÛ, Genshin Impact, Fortnite, Pokémon or Animal Crossing. Sampling official press screenshots would fill this, but it means downloading images, which I didn't do. Record the time of day of each screenshot, because it changes the water colour.
- I found nothing public on how Fisch sets up its water. Searches returned only general Terrain water material.
- I found no authoritative palettes for stormy or night water, so those rows are opinion.
- The pure-water ramp ignores scattering, plankton and dissolved organic matter, which make coastal water greener and dimmer.

## 3. Lighting: sun and glints, sky and ambient, fog and atmosphere, bloom, tone mapping and grading, toon ramps, phone readability

### Takeaway
From above, water reads mainly through the sun's highlight and the sky's reflection. From below, it reads through fog colour and how far you can see.

Documented practice:
- Widen the sun highlight so a low sun throws a big glint (Sea of Thieves).
- Keep reflections and specular restrained so the water stays a mid-tone (Nimue).
- Push caustics above 1 and let bloom spread them (Zucconi).
- Make fog lighter and more saturated than reality so silhouettes read (Valve, Pixar).
- Use visibility distance as the main mood control (ABZÛ).

Tone mappers change water colours. ACES 1.x skews saturated blue toward purple. Roblox's Default tone mapper gives "vivid colors and high contrasts", and Retro is flatter. On a phone, readability is first a matter of value: test in greyscale, keep the background at mid-values, and save saturation for what matters.

### Cited Findings

#### Sun, glints and reflections
- [doc] Sea of Thieves applies "an area specular highlight to allow for a large low sun reflection", using the closest-point-on-sphere approximation from Karis (2013). — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- [doc] Rare built a lighting system that lets players tell the time of day from the reflections on the water. — [MCV/Develop](https://www.mcvuk.com/development-news/rares-sea-of-thieves-started-with-photorealistic-water/)
- [doc] Nimue:
  - Specular is set very low and roughness is lerped near and far, so the water stays lighter in tone and the reflections don't dominate.
  - The reflections read as "soft, wafting shapes".
  - It has no dedicated sun-highlight treatment.
  
  — [80.lv, Nimue](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue/)
- [doc] Unity's sand glitter uses the normal and the view direction instead of the half vector. It is "inspired by Journey", and the sparkle changes with viewing angle. — [Unity blog](https://unity.com/blog/engine-platform/nature-shaders-with-shader-graph-in-2022-lts)

#### Sky and clouds
- [doc] Sea of Thieves clouds:
  - They are opaque meshes with per-vertex lighting that approximates subsurface scattering, blurred at quarter resolution and composited over the scene.
  - Distant clouds get an alpha threshold "to sharpen their edges to give them a more distinct and cartoon-like appearance".
  - High- and low-pressure zones control cloud cover, and the cloud offset is synchronised across clients.
  
  — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- [doc, project] Roblox's Atmosphere doesn't fog the sky. For underwater, the project plans a small, dark skybox. — [wiki/systems/rendering.md](../../wiki/systems/rendering.md)

#### Fog, murk and atmosphere
- [doc] Valve, Left 4 Dead:
  - "If we just went with a more accurate, darker fog, we found it's really hard to get that silhouette read", so the fog was made lighter.
  - Playtesters "will go wherever there's lights", so lights mark the route.
  - Grain is applied only in dark areas and vignetting only in the top corners.
  - Local contrast is raised to warn of danger.
  
  — [Game Developer](https://www.gamedeveloper.com/art/in-depth-how-valve-makes-art-to-enhance-gameplay)
- [doc] ABZÛ:
  - "Adjusting the distance you can see into the murk can have a huge effect on the player's emotional state."
  - The engine had custom "volumetric undersea murk and lightrays".
  - Lighting, atmospheric density and colour carry the game's emotional curve.
  - The stylization kept "the image parsable" in scenes dense with fish, kelp, particles, seagrass and corals.
  
  — [80.lv, interview with Matt Nava](https://80.lv/articles/interview-with-the-creative-director-of-abzu/). The GDC 2017 talk "Creating the Art of ABZÛ" is on the [GDC Vault](https://www.gdcvault.com/play/1024409/Creating-the-Art-of-ABZ); I didn't watch it.
- [doc] Pixar's underwater ingredients:
  - **Murk:** "like a fog underwater".
  - **Particulate:** "little bits of dust floating around".
  - **Caustics:** light that "dances all over the oceans floor".
  - **Light beams and surface images.**
  - **Surge and swell:** the motion of the water.
  
  — [AWN](https://www.awn.com/animationworld/finding-right-cg-water-and-fish-nemo)
- [doc] Roblox Atmosphere properties:

  | Property | What it does |
  |---|---|
  | Density | Amount of particles in the air. Higher density obscures more objects, but doesn't directly affect the skybox. |
  | Offset | Light transmission between the camera and the sky. Low values can ghost the skybox through objects; high values can show LOD popping. |
  | Color | The atmosphere's hue. It shows more with higher Haze. |
  | Decay | The hue away from the sun. It needs Haze and Glare above 0. |
  | Glare | Glow around the sun. It needs Haze above 0. |
  | Haze | Haziness above the horizon and into the distance. |

  Lighting's fog properties are hidden while an Atmosphere exists. — [Roblox docs, Atmosphere](https://create.roblox.com/docs/reference/engine/classes/Atmosphere)
- [doc, project] The plan: underwater fog caps visibility at about 120–200 studs, and the ocean feels big through colour shifts by depth zone, marine-snow particles and rare huge silhouettes. Atmosphere and fog are driven by the camera's depth zone, with a ColorCorrection tint. — [wiki/systems/rendering.md](../../wiki/systems/rendering.md)

#### Bloom, tone mapping and grading
- [doc] Zucconi's caustics depend on HDR plus bloom to spread values above 1. — [Zucconi](https://www.alanzucconi.com/2019/09/13/believable-caustics-reflections/)
- [community] ACES 1.x shifts saturated blues toward magenta or purple. One forum post calls it prevalent "up to ACES 1.3", and Godot testers saw pure blue turn violet. On ACES Central, the "blue highlight fix" LMT is described as targeting artefacts from out-of-gamut colours, not the hue skew. — [Unity forum (search snippet)](https://discussions.unity.com/t/unitys-aces-implementation-is-outdated/1567683); [Godot PR 52476 (search snippet)](https://github.com/godotengine/godot/pull/52476); [ACES Central (search snippet)](https://community.acescentral.com/t/high-light-fix-and-premature-desaturate/3041)
- [doc] Roblox `ColorGradingEffect.TonemapperPreset`:
  - **Default:** "the post‑2019 Roblox appearance which provides vivid colors and high contrasts".
  - **Retro:** imitates the pre-2019 look, where "Colors look less saturated and there is less contrast between them".
  
  — [Roblox docs, TonemapperPreset](https://create.roblox.com/docs/reference/engine/enums/TonemapperPreset); [ColorGradingEffect](https://create.roblox.com/docs/reference/engine/classes/ColorGradingEffect)

#### Toon ramps and stylized light
- [doc] Roystan's toon look comes from thresholding noise (cutoff 0.777) with a tight smoothstep (0.01), not from a lighting ramp. — [Roystan](https://roystan.net/articles/toon-water/)
- [doc] Unity's Ghibli reference identifies three elements of stylized water: flow lines, edge highlights and foam. — [Unity blog](https://unity.com/blog/engine-platform/nature-shaders-with-shader-graph-in-2022-lts)

#### Readability on phone screens
- [doc] Arclight Rumble (Blizzard, mobile): "It starts with readability". The team aimed for an immediate read from a top-down camera, nailed the silhouettes, limited breakup of surface materials, and simplified characters to toy-like figures. — [PocketGamer.biz](https://www.pocketgamer.biz/translating-the-warcraft-aesthetic-to-mobile-arclight-rumble/)
- [doc] Team Fortress 2 darkened its characters' lower bodies and lightened their torsos to separate them from the background, and used rim highlights. — [Game Developer](https://www.gamedeveloper.com/art/in-depth-how-valve-makes-art-to-enhance-gameplay)
- [community] "Most readability failures are value failures". On small screens, strong silhouettes, high contrast and one focal point survive, while intricate noise doesn't. — [Bugnet blog (search snippet)](https://bugnet.io/blog/readable-game-art-why-clarity-beats-detail)
- [community] Too much contrast everywhere confuses as much as too little. Desaturate a screenshot to check it reads without colour. — [Game Developer, "How to reduce visual confusion" (search snippet)](https://www.gamedeveloper.com/design/how-to-reduce-visual-confusion-in-your-game)

### Inferences
- [inference] Above water, the glint path is the main cue that this is water. As the sun gets lower, its reflection stretches into a long path toward a viewer facing it, and Sea of Thieves widened its highlight specifically for a low sun. [opinion] For the above-water look, try a sun elevation of about 20–35° with a warm sun against #1673C0 water.
- [inference] The glint depends on specular, which the wiki saw disappear at Graphics Quality 1. Give the surface a lighting-independent toon streak pattern in its colour and emissive maps as well, so low-end phones still read it as water.
- [inference] Underwater, use lighter, saturated fog (Valve, Pixar) and treat visibility distance as the mood control (ABZÛ). Map Atmosphere `Color` and `Decay` and the ColorCorrection `TintColor` per depth zone to the fog colours in section 2. Pixar limited sets to the 100–200 feet you can see underwater, and the planned 120–200-stud fog bubble is the same idea.
- [inference] Pixar's ingredients map onto planned features: particulate is the planned marine snow, caustics are the scrolled seabed Textures in the shallows, light beams could be large additive mesh cards or Beams [opinion], and surge could be a slow sway of the particles.
- [opinion] Keep sharks and fish at least about 20 L* lighter or darker than the fog behind them in every zone, and check it with a greyscale screenshot (as Game Developer and Valve advise).
- [inference] Don't rely on bloom for caustics or glints on phones. It's unverified whether post effects survive low graphics levels, so put the brightness into textures and emissive masks.
- [inference] Check every water colour under Roblox's Default tone mapper on a real phone. Whether it skews blues like ACES 1.x isn't documented. Default is described as vivid and high-contrast, so start source colours a little less saturated than the target [opinion].
- [inference] Roblox can't apply a custom lighting ramp to the water, so any toon read has to come from textures: banded colour, thresholded streaks, painted foam. That's also the part that survives low graphics quality.
- [opinion] Time of day: a fixed or very slow late-morning or afternoon sun keeps the palette tunable. Night and storms should be accents, because dark scenes lose detail on dim, cheap screens.

### Gaps
- I found no sun angle or sun colour values from Sea of Thieves, ABZÛ, Wind Waker or Genshin. The ABZÛ GDC talk wasn't transcribed, and I found no Genshin lighting talk.
- The Roblox pages I fetched don't say whether BloomEffect, ColorCorrection, SunRays and Atmosphere render at low graphics levels on phones, or what curve and hue behaviour the Default tone mapper has.
- I found no measured data on phone screen contrast or outdoor readability for games, only general readability advice.
- I found no primary source on toon lighting ramps applied to water.

## 4. Environment props that support the water: wet sand, shoreline foam, wet bands on rocks, coral and kelp colour keys

### Takeaway
Props show the eye where the water is through value and gloss:
- Wet porous material gets darker and glossier. In Lagarde's physically based rule, albedo falls to as little as ×0.2 when fully wet, gloss rises, and specular colour stays the same.
- Stylized shorelines use thin, crisp foam lines (Ghibli, Roystan) or soft, blurred foam dressed with painted textures (Sea of Thieves).
- The seabed gets moving caustics.

Underwater, the stylized convention (Pixar, reef palettes) is warm coral against cool water. Physics says reds disappear first, so making coral less saturated and bluer with depth also works as a depth cue. ABZÛ's lesson is to reduce creatures and props to iconic shapes so that crowded scenes stay readable.

### Cited Findings

#### Wet sand and wet rock bands
- [doc] Lagarde's physically based wet surfaces:
  - **Porous materials darken:** `factor = lerp(1, 0.2, Porosity)` and `Diffuse *= lerp(1.0, factor, WetLevel)`.
  - **Gloss rises:** `Gloss = lerp(1.0, Gloss, lerp(1, factor, 0.5 * WetLevel))`. Water is treated as gloss 1.0, and the 0.5 is empirical.
  - **Specular colour is unchanged:** the shift from 0.04 to 0.02 isn't visible.
  - **Porosity source:** a map, or derived from gloss as `saturate(-2.5 * Gloss + 1.25)`. Metals skip the darkening.
  - **Darker surfaces darken more:** a 0.12 albedo gets a factor of 0.68 under the cited model, and very dark albedo (below about 0.039) can even brighten.
  - **Thin water and puddles:** a thin water layer smooths the normal toward the vertex normal, and puddles are flat and fully water-like.
  - **Drying:** a noise mask plus a sigmoid over about a minute.
  
  — [Lagarde, "Water drop 3b – Physically based wet surfaces"](https://seblagarde.wordpress.com/2013/04/14/water-drop-3b-physically-based-wet-surfaces/)

#### Shoreline and contact foam
- [doc] Unlike real surf, "a Ghibli-style stream typically has very thin foam near the shore". In Unity's sample, edge foam comes from the scene depth difference driving emission. — [Unity blog](https://unity.com/blog/engine-platform/nature-shaders-with-shader-graph-in-2022-lts)
- [doc] Roystan makes shoreline foam from depth and scales object foam by the normal angle. Simply raising the foam distance would make the shoreline foam too wide. — [Roystan](https://roystan.net/articles/toon-water/)
- [doc] Sea of Thieves uses soft, blurred foam around intersecting objects, dressed with painted textures. Calm seas show foam only where objects intersect the surface. — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- [doc] Nimue:
  - Two effects make the shoreline: "edge foam" at the intersection and "edge waves" moving outward from it.
  - Foam lines were first prototyped as custom meshes, which proved too inflexible, so the team went procedural.
  - Combining depth and distance-field masks reduced how much the foam width varied with slope.
  - Foam variants were tested as overpaints on a screenshot of the stones, and variant 3 won for its range of movement.
  
  — [80.lv, Nimue](https://80.lv/articles/how-to-build-stylized-water-shader-design-implementation-for-nimue/)
- [community] One approach drives the wet-sand band and the foam's reach with a shared wave mask and noise, so the two shapes match. A stylized beach pack layers sand, wet sand and grass. — [Babylon.js forum (search snippet)](https://forum.babylonjs.com/t/suggestions-for-creating-realistic-surf-and-waves-crashing-on-a-beach/58664); [stylized beach environment listing (search snippet)](https://manuelfuentes.artstation.com/store/qVJyB/stylized-beach-environment)

#### Seabed, coral, kelp and fish
- [doc] Pixar: caustic light "dances all over the oceans floor". Sets were dressed with stylized coral, and light and colour were tightly controlled. — [AWN](https://www.awn.com/animationworld/finding-right-cg-water-and-fish-nemo)
- [doc] ABZÛ:
  - Real species were reduced to their most iconic features to cut visual noise.
  - Crowded scenes balanced noise against clarity.
  - Kelp and foliage moved procedurally, using "rope simulations and tidal forces".
  - Material-driven motion plus morph targets allowed "schools of tens of thousands of fish".
  
  — [80.lv, interview with Matt Nava](https://80.lv/articles/interview-with-the-creative-director-of-abzu/)
- [doc] Red light is the first to go with depth; see the absorption table in section 2. — [OMLC](https://omlc.org/spectra/water/data/pope97.txt); [NOAA (search snippet)](https://oceanexplorer.noaa.gov/?p=1945)
- [community] Reef palettes pair coral and amber with teal: #FF6F61, #FFB74D, #4DB6AC, #009688, #004D40. — [Piktochart (search snippet)](https://piktochart.com/tips/coral-reef-color-palette)

### Inferences
- [calc] Lagarde's darkening applied in linear space to the community sand colour #E9D8A6: half wet (×0.6) gives #BAAC83, and fully wet (×0.2) gives #70684E. [opinion] Stylized scenes can use the half-wet value for the visible wet band, and keep the darkest value for the thin contact line under foam.

#### What translates to the Roblox shark game
- **Wet bands on rocks, pillars and islands:** paint a darker band (×0.4–0.7 in linear) into the ColorMap, with matching lower values in the RoughnessMap. It should run from sea level up to about `SURFACE_MAX_OFFSET` (4 studs), because the wiki caps the drawn surface there, so the swell never rises above the band. SurfaceAppearance can't sense water, so the band has to be at a fixed height in the asset, and the asset placed with its band at `SEA_LEVEL_Y`. [inference]
- **Shoreline foam:** use thin ring meshes or flat strips at sea level, with a crisp, thresholded foam texture that is alpha-blended and scrolled slowly, or a flat particle ring like the planned splash ring. Thin, crisp lines (Ghibli, Roystan) should read better on small screens than soft, blurred foam. [opinion]
- **Seabed depth gradient:** bake it into the seabed colour maps: warm sand in the shallows, getting bluer, less saturated and darker with depth. The water itself can't fade into the seabed (water.md), so the seabed has to carry that cue. Also, the shallows are where the caustic Textures go. [inference]
- **Coral:** warm and saturated near the surface (#FF6F61, #FFB74D, #F28482), then progressively bluer and less saturated in deeper zones, with bioluminescent accents in the abyss [opinion]. Make the zone variants with the SurfaceAppearance or part `Color` tint, as the rendering page already does for fish, so one texture serves every zone.
- **Kelp:** a few tall, simple silhouettes on large cards or meshes. ABZÛ-style procedural sway is out of budget for low-end phones. Colour it olive or golden-brown, or a desaturated green, so it doesn't fight the blue; Nimue avoided saturated greens. [opinion]
- **Rocks:** cool, mid-dark values that sit inside the fog colour, with little fine material breakup (Arclight Rumble's lesson). [opinion]
- **Sky above water:** Atmosphere doesn't fog the sky, so match the skybox's horizon colour to the fog colour by hand. Sea of Thieves' crisp, cartoon-edged distant clouds can be painted straight into the skybox. [inference]

### Gaps
- I found no primary source on coral or kelp colour keys from ABZÛ, Subnautica or Sea of Thieves. The ABZÛ GDC talk wasn't transcribed, and I found no Subnautica developer source.
- I found no numbers for wet-band height or foam-line width in shipped stylized games.
- Lagarde's model is written for rain. The post says drying depends on distance from the wet edge but gives no shoreline wetting and drying cycle.
