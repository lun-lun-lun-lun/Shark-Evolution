# Real-time water surface rendering: wave and shading techniques, from high-end hardware to weak phones

Research date: 2026-10-30. Techniques are flagged for Roblox in Q1 and mapped in the Q10 table. Roblox has no custom shaders, only fixed PBR materials (SurfaceAppearance), scrolling Texture objects, Beams, particles, skinned-mesh bones and built-in Terrain water. **[shader]** means the technique needs a custom shader. **[RTT]** means it needs render-to-texture or reading the scene's colour or depth buffer. **[Roblox ok]** means it can be done with the fixed toolset. Links to `../../wiki/...` and `../Roblox shark game mobile tech stack/...` are this repo's own earlier findings.

## Q1. Wave models: how each works, what it costs, which games use it

### Takeaway
Games stack wave models by scale. A few big waves (a sum of sines, a sum of Gerstner waves, or an FFT spectrum split into 2–4 cascades) give the shape. Normal maps that scroll or flow give everything smaller than a few vertices. FFT cascades are the high-end standard (Sea of Thieves, Assassin's Creed III, War Thunder, Crest, Unity HDRP). Summed Gerstner waves are the mid-range and mobile standard (Unity's Boat Attack demo, shore waves). Two scrolling normal maps run on everything. Baked offline simulations are the current frontier (Horizon Forbidden West's breaking waves). On Roblox only the analytic sums (sines or Gerstner, moved by bones on the CPU) and pre-made normal maps are possible.

### Cited Findings
**Sum of sines** [shader for a GPU version; Roblox ok on bones]
- Each wave is `W_i = A_i · sin(D_i·(x,y) · w_i + t · φ_i)`. Here L is the wavelength (crest to crest), A the amplitude, S the crest speed and D a horizontal unit direction perpendicular to the wavefront. The frequency is `w = 2π/L` and the phase speed constant is `φ = S · 2π/L`. The surface height is the sum over all waves. The web text drops the π symbols. — [GPU Gems 1 ch.1](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models)
- Sharper peaks: shift the sine so it never goes negative, then raise it to an exponent k. Higher k gives sharper crests and wider, flatter troughs. — [GPU Gems 1 ch.1](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models)
- Normals come from analytic partial derivatives, because the derivative of a sum is the sum of the derivatives. The binormal and tangent are ∂P/∂x and ∂P/∂y, and the normal is their cross product. — [GPU Gems 1 ch.1](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models)
- Cost: the chapter's system needed only vertex and pixel shader 1.0 hardware. It runs on the GPU so it doesn't compete with AI and physics for CPU time. — [GPU Gems 1 ch.1](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models)
- Directional waves cost slightly fewer vertex instructions, suit wind-driven water and are required if the result must tile. Circular waves suit point sources such as the foot of a waterfall and never repeat. — [GPU Gems 1 ch.1](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models)

**Gerstner (trochoidal) waves** [shader for a GPU version; Roblox ok on bones]
- Vertices move in circles, so they bunch towards the crests: the crests sharpen and the troughs flatten. Per wave: `k = 2π/λ`, `c = √(g/k)`, `f = k(D·(x,z) − c·t)`, steepness s from 0 to 1, `a = s/k`. Then `P.x = x + D.x·a·cos f`, `P.y = a·sin f`, `P.z = z + D.z·a·cos f`. — [Catlike Coding, Waves](https://catlikecoding.com/unity/tutorials/flow/waves/)
- Tangent `T = (1 − D.x²·s·sin f, D.x·s·cos f, −D.x·D.z·s·sin f)`, binormal `B = (−D.x·D.z·s·sin f, D.z·s·cos f, 1 − D.z²·s·sin f)`, normal `N = normalize(B × T)`. With several waves, sum the offsets and the derivative terms, then take one cross product. — [Catlike Coding, Waves](https://catlikecoding.com/unity/tutorials/flow/waves/)
- s = 1 gives the sharpest crest before the surface loops over itself; above that, loops form. With several waves, keep the sum of the steepnesses at or below 1. Real water breaks rather than loops, which Gerstner waves can't show. — [Catlike Coding, Waves](https://catlikecoding.com/unity/tutorials/flow/waves/)
- GPU Gems writes steepness as Q: Q = 0 is a rolling sine and `Q_i = 1/(w_i·A_i)` is a sharp crest. Artists set one value Q from 0 to 1 and use `Q_i = Q/(w_i·A_i·numWaves)`. Loops are avoided while `Σ Q_i·w_i·A_i ≤ 1`. — [GPU Gems 1 ch.1](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models)
- A 2011 survey says trochoid paths look realistic only up to k·A ≤ 0.5, which is stricter than the k·A = 1 loop limit above. The same summary also says k·A = 0.5 gives a cycloid, which contradicts Catlike Coding's statement that the cusp comes at s = k·a = 1. Treat the survey's numbers with caution. — [Darles et al. survey](https://ar5iv.labs.arxiv.org/html/1109.6494); contradicted by [Catlike Coding](https://catlikecoding.com/unity/tutorials/flow/waves/)
- Tessendorf notes that real waves with a slope above about 1/6 eventually break, producing foam, splash, bubbles and spray. — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- Used by: Unity's Boat Attack demo, which runs on mobile ([Boat Attack](https://github.com/unity-technologies/boatattack)). War Thunder uses Gerstner waves for its shore waves, with amplitude set from significant wave height, analytic normals and a sawtooth term for foam ([Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)). Crest offers Gerstner on a spline for shorelines and as a CPU collision source with unlimited range, but evaluating every wave costs CPU time ([Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)).

**FFT ocean (Tessendorf)** [shader + RTT, usually compute; not possible on Roblox at runtime]
- The height field is a sum of very many sinusoids with random amplitudes: `h(x,t) = Σ_k h̃(k,t)·exp(i k·x)`, where k = (2πn/Lx, 2πm/Lz) on an N×M grid. An inverse FFT evaluates every grid point at once. — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- Phillips spectrum: `P_h(k) = A · exp(−1/(kL)²)/k⁴ · |k̂·ŵ|²`. Here `L = V²/g` is the largest wave a wind of speed V can build, ŵ is the wind direction, A is a constant, and the |k̂·ŵ|² factor removes waves moving perpendicular to the wind. It converges badly at high k, so multiply by `exp(−k²ℓ²)` to suppress waves shorter than a small length ℓ. — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- Amplitudes: `h̃₀(k) = (1/√2)(ξ_r + iξ_i)·√P_h(k)`, where ξ are independent Gaussian draws with mean 0 and standard deviation 1. Animation: `h̃(k,t) = h̃₀(k)·e^{iω(k)t} + h̃₀*(−k)·e^{−iω(k)t}`. The conjugate term keeps the field real, and any time can be computed directly without the frames before it. — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- Slopes for normals should come from extra FFTs of `i·k·h̃`, not finite differences, which approximate short waves poorly. — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- Choppy waves: horizontal displacement `D(x,t) = Σ −i·(k/|k|)·h̃(k,t)·e^{ik·x}`, so a point is drawn at `x + λ·D(x,t)`. λ is a user scale. This sharpens peaks and broadens troughs, like Gerstner waves. Too much λ makes the surface pass through itself. — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- Grid size: N and M are powers of two from 16 to 2048. 128–512 is enough for most uses. Waterworld and Titanic used 2048² with about 3 cm spacing. Patches run from 10 m to 2 km. In 2004, 512² FFTs ran at nearly interactive rates on a 1+ GHz CPU. — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- Other spectra: Crest ships the Pierson–Moskowitz model and lets artists edit one power slider per wavelength octave ([Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)). JONSWAP is a fetch-limited spectrum shaped like Pierson–Moskowitz with a peak enhancement factor γ = 3.3. That comes from a search summary of WikiWaves; the full JONSWAP formula wasn't fetched. — [WikiWaves](https://wikiwaves.org/Ocean-Wave_Spectra)
- Used by: Sea of Thieves (Tessendorf FFT; it runs from laptop integrated GPUs up to high-end PCs) ([Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)). Assassin's Creed III precomputes two sets of tiling, cycling displacement textures from a Tessendorf-style model and stores them as RGB ([fxguide on AC3](https://www.fxguide.com/?p=38193)). War Thunder uses NVIDIA WaveWorks ([Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)). Crest generates its shape with an FFT ([Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)).

**Cascades and bands** (splitting the spectrum across several FFT patches of different sizes) [shader + RTT]
- War Thunder splits the spectrum into 4 cascades covering about 5 m to 1 km, each with its own inverse FFT, and combines the results. This gives a wide range of wavelengths, more close-up detail and less visible repetition at distance. Distant cascades are faded out and dropped, which reduces noise and GPU work. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- War Thunder costs: simulation about 0.5 ms on a GTX 770 and about 5 ms on a GK108, which the slides call a low-end mobile GPU; rendering about 0.5 ms and 2 ms. Physics uses a 128² CPU FFT, and graphics uses 128² to 512². — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- Unity HDRP: oceans, seas and lakes use 3 bands (2 swell, 1 ripple), rivers 2 (agitation and ripples), and pools 1 (ripples). Each band simulates on its own patch size. Chaos sets how closely waves follow the wind: 0 follows it fully, 1 ignores it. — [Unity HDRP water simulation](https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@17.0/manual/water-water-system-simulation.html)
- Crest renders each wave component into the LOD level suited to its wavelength, so it is neither over- nor under-sampled, then combines the levels. — [Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)

**Scrolling normal maps ("two panning layers")** [Roblox: one layer only, see Q10]
- Unity's old built-in water combines two normal maps that scroll in different directions at different speeds. The second is half the size of the first. — [Unity 2017.4 water](https://docs.unity3d.com/2017.4/Documentation/Manual/HOWTO-Water.html)
- Far Cry–era water (Crytek) averaged four scrolling, scaled bump layers into one normal. It used a stronger perturbation for refraction (0.075) than for reflection (0.02). — [GPU Gems 2 ch.19](https://developer.nvidia.com/gpugems/gpugems2/part-ii-shading-lighting-and-shadows/chapter-19-generic-refraction-simulation)
- GPU Gems 1 built its normal map each frame by summing about 15 sine waves into a 256×256 render target over 2–4 passes, with texture wavelengths of 4–32 texels. The fill-rate cost was described as negligible. Tiling required integer elements in the texture rotation. — [GPU Gems 1 ch.1](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models)

**Flow maps** [shader; not possible on Roblox, which has no per-pixel UV distortion]
- An artist-authored flow map holds a 2D flow vector per point of the surface, at about 4 texels per metre, made in Houdini by "combing" a vector field around level geometry. The pixel shader moves the tiled normal map along the flow. — [Vlachos 2010](https://alex.vlachos.com/graphics/Vlachos-SIGGRAPH10-WaterFlow.pdf)
- Distortion looks convincing only briefly (about the first third of UV space), so two layers are blended, each offset by half a phase, to hide each layer's reset. A noise texture offsets the phase to stop the whole surface pulsing in sync, and offsetting each layer's phase reduces repetition. Normal strength is scaled down by flow speed. — [Vlachos 2010](https://alex.vlachos.com/graphics/Vlachos-SIGGRAPH10-WaterFlow.pdf)
- Cost compared with two scrolling normal maps: 2 more texture fetches (flow and noise) and 21 more pixel-shader instructions. It shipped on pixel shader 2.0b (hardware about 6 years old in 2010) and Xbox 360 in Left 4 Dead 2 and Portal 2. In Left 4 Dead 2 playtests, testers took 17% fewer wrong turns once the water's flow showed the path. — [Vlachos 2010](https://alex.vlachos.com/graphics/Vlachos-SIGGRAPH10-WaterFlow.pdf)
- Portal 2 flowed a colour map for debris. It offset the distortion interval to run from −fraction to +fraction, so the least-distorted moment is the rest position. — [Vlachos 2010](https://alex.vlachos.com/graphics/Vlachos-SIGGRAPH10-WaterFlow.pdf)
- Ubisoft La Forge's 2024 method also takes a flow map: each hexagonal tile is rotated by the sampled flow angle, and its normals and displacements are rotated to match. — [Ubisoft La Forge 2024](https://www.ubisoft.com/fr-fr/studio/laforge/news/5WHMK3tLGMGsqhxmWls1Jw/une-technique-qui-va-faire-des-vagues-pavage-et-fondu-dans-le-rendu-des-surfaces-ocaniques)

**Wave particles and baked simulations** [shader + RTT]
- Wave particles (Yuksel et al. 2007): each particle carries a small disturbance defined by amplitude, propagation angle and reach, and the height field is summed from nearby particles. Particles split and turn on collision. — [Darles et al. survey](https://ar5iv.labs.arxiv.org/html/1109.6494)
- Naughty Dog used wave particles for high-frequency ocean waves in Uncharted 3 and adapted them for rivers in Uncharted 4, alongside flow maps. This comes from secondary write-ups; the primary slides weren't fetched. — [80.lv river editor article](https://80.lv/articles/river-editor-water-simulation-in-real-time/); [GDC Vault: Water Technology of Uncharted](https://gdcvault.com/play/1015309/Water-Technology-of)
- Horizon Forbidden West (2022) bakes one animated breaking-wave cross-section into a 2D texture, one row per frame. The team first extracted it from a Houdini sim, but it needed so much cleanup that they hand-animated the curve instead. A compute shader applies it along artist-drawn wavefront curves to build the vertex buffer. Extra baked maps hold partial derivatives (for tangent and binormal) and a UV correction, and vertex colour carries foam, relative height and deformation strength. A single breaking-wave deformation serves every breaking wave in the game. For river and waterfall effects, Houdini sims are baked into 3D deformation volumes of 128 layers. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- The same talk lists earlier baked approaches: Killzone 3 streamed ocean mesh data, and Call of Duty: WWII played back a looping Houdini simulation. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- Interaction: FFT waves can't respond locally to objects or a shallow bottom. Tessendorf's iWave instead steps a height grid in time, using a convolution to propagate waves. — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- Sea of Thieves runs a GPU shallow-water simulation for water sloshing on ship decks. — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)

### Inferences
- On Roblox, displacement can only come from a CPU-evaluated analytic sum (sines or Gerstner) written to bones. The wiki's 3-wave swell on a 16-stud bone grid ([water.md](../../wiki/systems/water.md)) is the GPU Gems pattern of "few geometric waves" moved to the CPU.
- Gerstner sharpening is available on bones without breaking the wiki's `SURFACE_MAX_OFFSET` clamp, because the sharpening is horizontal movement. The vertical extent stays A. Per GPU Gems, Q can rise until `Σ Q_i·w_i·A_i = 1`. The cost is two more numbers per bone (x and z offsets), and the horizontal offset must fade out with the same radius as the vertical. Sharp crests need many samples per wavelength, though. At 16-stud bones only the 128-stud wave gets 8 bones per wavelength, so expect gentle pinching, not cusps.
- An FFT can still help Roblox offline. A Tessendorf/Phillips (or JONSWAP) patch is periodic by construction, so baking its slopes into a seamless normal map gives the single normal-map layer an ocean-statistics look at zero runtime cost.
- True flow maps, cascades, wave particles and runtime FFTs all need per-pixel UV work or render targets, so they're off the table on Roblox, except the speculative EditableImage route in Q10.

### Gaps
- The exact GPU Gems 1 equations for the sharper-peak sine (Eq. 8a/8b), the Gerstner position (Eq. 9) and the dispersion speed (Eq. 13) are images on the web page and couldn't be extracted. The descriptions above come from the chapter's text, and the formulas from Tessendorf and Catlike Coding.
- Uncharted 4's "Rendering Rapids" (SIGGRAPH 2016) primary slides weren't fetched; those claims rest on secondary sources.
- The full JONSWAP formula wasn't fetched. Only γ = 3.3 is from a search summary.

## Q2. Picking natural wavelengths, amplitudes and speeds, and hiding tiling

### Takeaway
Tie each wave's speed to its wavelength with the deep-water dispersion relation, `ω² = g·k`, so `c = √(g·λ/2π)`: long waves travel faster. Spread wavelengths around a median, roughly from half to double, with directions scattered around one wind direction. Keep amplitude proportional to wavelength (constant steepness), or follow a spectrum, and keep total steepness under the loop limit. Repetition is hidden by making the repeat large compared with what the camera sees, by layering scales that aren't simple multiples of each other, and (with shaders) by randomising tiles.

### Cited Findings
- Deep water: `ω²(k) = g·k`, with g nominally 9.8 m/s². This holds for both Gerstner and FFT waves. For a bottom at depth D: `ω² = g·k·tanh(k·D)`, which slows waves in shallows. Ripples of about 1 cm or less obey `ω² = g·k·(1 + k²L²)` because of surface tension. — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- Phase speed `c = √(g/k) = √(g·λ/2π)`. — [Catlike Coding, Waves](https://catlikecoding.com/unity/tutorials/flow/waves/)
- War Thunder moves its shore wave groups at the group speed, half the phase speed, and adds noise to break up regularity. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- GPU Gems recipe: wavelengths random between half and double a scripted median; amplitude from a constant amplitude-to-wavelength ratio (the median amplitude over the median wavelength); speed from the dispersion relation; directions random within a fixed angle of the wind. Parameters change only when a wave is "reborn", never on a live wave. — [GPU Gems 1 ch.1](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models)
- Catlike's example set (direction x, direction z, steepness, wavelength): (1, 0, 0.5, 10), (0, 1, 0.25, 20) and (1, 1, 0.15, 10). The steepnesses sum to 0.9. Real water has many waves travelling in roughly the same direction, so vary both direction and wavelength. — [Catlike Coding, Waves](https://catlikecoding.com/unity/tutorials/flow/waves/)
- For a seamless loop, pick wavelengths whose speeds are in integer ratios. λ = 64 and 16 give c₁ = 2c₂ and a loop of about 6.41 s. — [Catlike Coding, Waves](https://catlikecoding.com/unity/tutorials/flow/waves/)
- For a looping FFT ocean, Tessendorf rounds each frequency to a multiple of `ω₀ = 2π/T`: `ω̃(k) = [[ω(k)/ω₀]]·ω₀`. A longer repeat time T stays closer to true dispersion; the notes compare T = 20 s and 100 s. — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- Mesh limit: a wavelength must exceed twice the triangle edge length, and waves only 2–3 quads long look poor. — [Catlike Coding, Waves](https://catlikecoding.com/unity/tutorials/flow/waves/)
- GPU Gems fades geometric waves the mesh can't carry: full strength at 4× the edge length, zero at 2×. — [GPU Gems 1 ch.1](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models)
- Spectrum sanity checks: the Phillips spectrum suppresses waves longer than V²/g, so the grid spacing should be 10–1000 times smaller than V²/g. Spacing below about 2 cm adds little. Tessendorf's example uses a 512² grid on a 1000 m patch, V = 31 m/s (gale) and ℓ = 1 m. — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- Crest's Pierson–Moskowitz preset puts the per-octave power sliders on a straight line, which Crest says is typical of real conditions on average. Its sliders run from 0.0625 m to 512 m wavelengths. "Chop" scales the horizontal displacement and "Wind Turbulence" sets alignment with the wind. — [Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)
- Assassin's Creed III exposes Beaufort-scale presets (0–12) that set surface scale, height scale, choppiness and foam decay, interpolated between keyframes such as 0, 3, 7 and 12. Wind direction deliberately doesn't drive the waves, so designers keep control for gameplay. — [fxguide on AC3](https://www.fxguide.com/?p=38193)
- **Tiling, FFT:** an FFT patch tiles seamlessly but repeats. The repeat is invisible while the patch is large compared with the field of view. When the horizon is only one or two patches away, repeats can still show across the view. — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- **Tiling, cascades:** War Thunder's single FFT looked natural up close but repeated at distance, and enlarging the FFT is expensive, so it moved to cascades. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- **Tiling, hex tiles:** La Forge (HPG 2024) covers the plane with hexagons, each showing a random part of the periodic FFT maps, and blends three hexagons per texel. Weights fall from 1 at a hexagon's centre to 0 at its edge, and a non-linear blend keeps the statistics consistent. It is faster and uses less memory than computing several FFT sub-spectra, with cost comparable to Perlin-noise oceans. Noise blending alone either fails to hide repetition or distorts the ocean. — [Ubisoft La Forge 2024](https://www.ubisoft.com/fr-fr/studio/laforge/news/5WHMK3tLGMGsqhxmWls1Jw/une-technique-qui-va-faire-des-vagues-pavage-et-fondu-dans-le-rendu-des-surfaces-ocaniques)
- **Tiling, flowing normals:** with a single layer, the same normals keep passing the same points (repetition) and the surface pulses. Valve fixed repetition by offsetting the second layer and fixed pulsing with phase noise. — [Vlachos 2010](https://alex.vlachos.com/graphics/Vlachos-SIGGRAPH10-WaterFlow.pdf)
- **Tiling, Crest:** the fragment shader samples normal and foam maps at two scales tied to the current and next LOD and blends them. — [Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)

### Inferences
- Worked example for the wiki swell, assuming 1 stud ≈ 0.28 m (a commonly used Roblox conversion, not verified in this research). Then g ≈ 35 studs/s² and `c ≈ 2.36·√λ` studs/s. That gives about 27, 23 and 19 studs/s for λ = 128, 96 and 64, versus the wiki's 12, 9 and 7 ([water.md](../../wiki/systems/water.md)). The wiki waves are about 2.2–2.7× slower than "physical", with periods of about 9–11 s instead of 3.4–4.8 s. Waves that are slow for their size can read as heavy, slow-motion swell. That's a valid art choice, but a deliberate one. The speed ratio between them (12/7 ≈ 1.7, against √2 ≈ 1.41 from dispersion) is close to physical.
- The wiki's swell steepnesses are k·A ≈ 0.059, 0.039 and 0.029, which sum to about 0.13. That is far below the loop limit (1) and the breaking slope (about 1/6), so it is a calm sea. Gerstner horizontal motion is the cheap way to add character without raising height.
- The wiki's normal map repeats every 32 studs (4×4 repeats per 128-stud tile). Per Tessendorf, repetition fades when the repeat is large compared with the view. With fog at about 160–256 studs, a 64–128-stud repeat with richer content (an offline FFT bake) would show only a few repeats.
- Wavelengths that are exact multiples or divisors of the tile size (128 and 64 against `TILE_SIZE` 128) make the swell line up with the tile lattice and the texture repeats. Slightly irregular wavelengths (for example 131, 89, 61) would break that alignment at no cost, because bones are evaluated in world space.

### Gaps
- No source compared, by viewer judgment, how many summed waves are enough before a sum of sines stops looking repetitive. GPU Gems' 4 geometric plus about 15 texture waves is the only concrete production number found.
- Inigo Quilez's texture-repetition article (random per-tile offsets) returned 404 at three addresses, so its sample counts aren't covered.

## Q3. Displacement LOD, and the split between vertex displacement and texture detail

### Takeaway
Shape detail has to fall off with distance, because distant triangles can't carry small waves and try to alias. The three common LOD schemes are a projected grid (screen-space vertices cast onto the sea plane), clipmap-style rings centred on the viewer whose range doubles each level, and a frustum quadtree with geomorphing. In every production system, geometry carries only the long waves. Normals carry the rest: first normal maps, then far away only a roughness value. The pattern of slopes, not of heights, is what makes water read as water.

### Cited Findings
- **The vertex/texture split:**
  - Tessendorf: reflectivity depends on the angle to the wave normal, which depends on slope. So the slope pattern is the main source of water's "texture", and wave height mostly serves to hide things. A greyscale slope image looks like water; a height image doesn't. — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
  - GPU Gems 1 drives geometry with 4 Gerstner waves and the normal map with about 15 waves. — [GPU Gems 1 ch.1](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models)
  - Crest combines the normal-map detail with surface normals computed from the displacement texture. — [Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)
  - Bruneton, Neyret and Holzschuch (2010) represent the ocean as geometry, then normals, then a BRDF built from slope variance, picked by the level of detail needed. — [Darles et al. survey](https://ar5iv.labs.arxiv.org/html/1109.6494)
- **Projected grid:** Johanson (2004) projects the view frustum onto the water plane, so near water gets dense vertices and far water sparse ones. — [Darles et al. survey](https://ar5iv.labs.arxiv.org/html/1109.6494)
- Assassin's Creed III displaces a screen-space grid projected onto a flat plane. It decouples the grid's projector from the camera to control aliasing and spread detail from near to far. Water draws in patches at LOD 0 (transparent, with refraction, for shallow water) or LOD 1 (opaque, no refraction, for deep water), blended by an opacity ramp about 400 m out. — [fxguide on AC3](https://www.fxguide.com/?p=38193)
- **Clipmap-style rings (Crest):** shape, foam, shadow and depth data live in cascaded textures centred on the viewer, every level at the same resolution (256×256 in the docs' example, with the largest level covering 4 km). Each extra level doubles the horizontal range while GPU time grows only linearly. Data is blended between levels by a `lodAlpha` so no edges pop, vertices snap to the grid to stay stable, and the whole system scales with viewer height between Min and Max Scale. — [Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)
- **Quadtree plus geomorphing (War Thunder):** a quadtree built from the view frustum, where each node is a regular vertex grid plus edge strips with precomputed buffers. It balances LOD well but pops, so the vertex shader geomorphs between levels; this also works with tessellation. Mesh density is adjustable per client. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- War Thunder's distance table, reconstructed from the slide's extracted text order:

  | | Close up | Mid range | At distance |
  |---|---|---|---|
  | Displacements and normals | All cascades | Some cascades | Largest cascade only |
  | Water geometry | Dense grid | Coarse grid | Flat quad |
  | Refractions | Distorted | Simple | None |
  | Reflections | Distorted | Blurred | Blurred |
  | Shore interaction | Full | Full | Normals and foam |
  | Wakes and splashes | Full | Normals only | Normals only |
  | Light scattering | Yes | Yes | No |

  — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- Other schemes from the survey:
  - Lee et al.: adaptive tessellation 40% faster than a fixed-resolution approach (Pentium 4 3.0 GHz with GeForce 6600), and faster than Johanson's.
  - Kryachko: vertex textures with two height maps (global waves and fine detail).
  - Hinsinger et al.: fewer trochoid components and coarser sampling with distance, about 20–30 fps on a GeForce 2.

  — [Darles et al. survey](https://ar5iv.labs.arxiv.org/html/1109.6494)
- Triangle density was Horizon Forbidden West's limit (on PS4 and PS5). Big splashes were toned down to hide polygon edges, and foam stored per vertex popped because it was under-sampled. Late in the project, tessellation was raised around breaking waves and lowered elsewhere. The stated ideal is one vertex per pixel. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)

### Inferences
- The wiki's water ([water.md](../../wiki/systems/water.md)) already follows these patterns:
  - The 5×5 tile grid that follows the camera is a single fixed clipmap ring.
  - Fading the swell between `SWELL_FULL_RADIUS` and `SWELL_ZERO_RADIUS` is GPU Gems' edge-length filtering and War Thunder's "fewer cascades at mid range".
  - The flat far frame of plain parts is War Thunder's "flat quad at distance" tier.
  - The rule that wavelengths are at least 4× bone spacing matches GPU Gems' full-strength threshold.
- Given Tessendorf's slope argument, the Roblox look depends more on the normal map, roughness and sky reflection than on bone count. The bone swell's main job is silhouette and motion near the camera and at the surface crossing.

### Gaps
- No primary source for geometry clipmaps (Losasso and Hoppe) was fetched; Crest's description stands in.
- Bruneton et al. 2010 was blocked by bot protection (an Anubis access-denied page), so its exact transition distances, wave counts and frame rates aren't verified. Only the survey's summary is cited.

## Q4. Surface optics: Fresnel, sky and environment reflections, and the sun's glitter path

### Takeaway
Fresnel reflectance, which runs from about 2% looking straight down to 100% at grazing angles, decides how much of the water is sky and how much is deep colour. Tessendorf's minimal shader, a Fresnel blend of sky colour and an "upwelling" deep colour, already captures most of the look. Reflections rank by cost: a sky cube map or gradient (cheap) beats screen-space reflections (one screen pass, misses off-screen objects), which beats planar reflections (re-renders the scene). The sun's glitter path is a specular highlight whose width comes from slope variance, physically from wind (Cox–Munk). Distant water needs rougher shading to keep the path wide and stable.

### Cited Findings
- **Exact Fresnel** for unpolarised light: `R = ½[sin²(θt−θi)/sin²(θt+θi) + tan²(θt−θi)/tan²(θt+θi)]`, with transmission T = 1 − R. At normal incidence `R = ((n−1)/(n+1))²`, about 0.02 for n = 1.34. — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- Tessendorf calls reflectivity changing across the image a major source of water's look. The angle depends on slope, so the tops of waves (grazing, bright) differ from their sides (steep to the eye, dark). — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- **Tessendorf's minimal water shader:**
  - Formula: `Ci = dist·(R·sky + (1−R)·upwelling) + (1−dist)·air`, with `dist = exp(−|P−E|·Kdiffuse)`.
  - Defaults: upwelling = (0, 0.2, 0.3), sky = (0.69, 0.84, 1), air = (0.1, 0.1, 0.1), nSnell = 1.34, Kdiffuse = 0.91.
  - The upwelling term matters most when looking down, where reflectivity is low.

  — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- **Schlick-form Fresnel in production:** Crytek's water uses `max(bias + (1−bias)·pow(1 − N·V, power), 0)` with bias 0.2 and power 5. That bias is ten times the physical about 0.02, an art choice that keeps more reflection when looking down. — [GPU Gems 2 ch.19](https://developer.nvidia.com/gpugems/gpugems2/part-ii-shading-lighting-and-shadows/chapter-19-generic-refraction-simulation); the survey also cites Schlick's approximation — [Darles et al. survey](https://ar5iv.labs.arxiv.org/html/1109.6494)
- **Cheaper Fresnel:** Unity's old water read the Fresnel curve from a texture's alpha channel, a lookup by viewing angle ([Unity 2017.4 water](https://docs.unity3d.com/2017.4/Documentation/Manual/HOWTO-Water.html)). A forum developer replaced the `pow` with a subtraction for a cheaper mobile Fresnel. That is a forum opinion seen only in a search summary ([Polycount](https://polycount.com/discussion/comment/2442747); [Polycount](https://polycount.com/discussion/comment/2490402)). Crest exposes a "Fresnel Power" to control how harsh it is ([Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)).
- **Reflections matter most:** Crest's docs say reflections contribute hugely to the ocean's appearance, which changes dramatically with the reflection environment. — [Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)
- **Cube map, the cheapest:** GPU Gems 1 reflects from a cube map using bump lookups, with an eye-vector correction of about 5 arithmetic operations for a finite environment; it suggests projected planar maps as better in many cases ([GPU Gems 1 ch.1](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models)). Crest defaults to the engine's specular cube map, accepts an override HDR cube map, and offers a "procedural skybox" (base, towards-sun and away-from-sun colours) for stylised games ([Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)).
- **Local (parallax-corrected) cube maps on mobile:** Arm's Ice Cave demo reflects static scenery from a baked local cube map and renders a mirrored camera only for moving objects, blending both in one shader. Distant environments skip the local correction. — [Arm: combined reflections](https://developer.arm.com/community/arm-community-blogs/b/mobile-graphics-and-gaming-blog/posts/combined-reflections-stereo-reflections-in-vr); [Mendez & Bala, SIGGRAPH 2016 poster](https://history.siggraph.org/?p=86920)
- **Screen-space reflections:** Unreal's Single Layer Water runs an indirect SSR pass and composites reflection captures, sky and SSR in one full-screen pass ([Unreal Single Layer Water](https://dev.epicgames.com/documentation/en-us/unreal-engine/single-layer-water-shading-model-in-unreal-engine)). In HDRP, SSR on transparent water must be switched on explicitly in Frame Settings, a volume override and the material ([Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)).
- **Planar reflections, the most expensive:**
  - Crytek rendered the scene mirrored through the water plane into a reflection map, clipping geometry below the surface, as an extra scene render ([GPU Gems 2 ch.19](https://developer.nvidia.com/gpugems/gpugems2/part-ii-shading-lighting-and-shadows/chapter-19-generic-refraction-simulation)).
  - Crest's planar reflections render one extra view with a limited field of view, can update less than every frame, and break down on a wavy surface because they assume a plane. HDRP's planar probe "leaks", for example showing a boat's reflection above the boat; the fix is a weaker normal strength or lowering the probe ([Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)).
  - Unreal: planar reflections are more accurate than SSR but cost more because the level is drawn again. A downsample setting trades quality for GPU time ([Unreal planar reflections](https://dev.epicgames.com/documentation/unreal-engine/planar-reflections-in-unreal-engine?lang=en-US)).
- **Glitter path physics:** Cox–Munk total slope variance `σ² = 0.003 + 5.12×10⁻³·U` (U = wind speed in m/s), with up-wind `3.16×10⁻³·U` and cross-wind `0.003 + 1.92×10⁻³·U`. So the glitter path widens with wind and is longer along the wind. — [Mobley, Ocean Optics web book](https://oceanopticsbook.info/view/surfaces/cox-munk-sea-surface-slope-statistics). The original fit was for winds measured at a 12.5 m mast in the 1–14 m/s range, and later work finds small biases. — [IASI Cox–Munk revisit](https://arxiv.org/pdf/2210.05456)
- Bruneton et al. compute sun and sky reflection with a BRDF (Ross et al.) driven by the variance of slopes too small to resolve. — [Darles et al. survey](https://ar5iv.labs.arxiv.org/html/1109.6494)
- Crest's "Vary Smoothness Over Distance" (Smoothness Far, Far Distance, Falloff) spreads the highlight in the mid-ground and background. Crest describes it as moving normal detail into BRDF microfacets. Its built-in-pipeline sun highlight has Boost and a Falloff that also varies with distance. — [Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)
- Sea of Thieves adds an area-light specular so a low sun leaves a large reflection, using the closest-point-on-sphere approximation (Karis 2013). — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- **From below (Snell's window):** light from below is totally reflected beyond about 48.6° from the normal (sin θ = 0.75), so looking up you see the sky only through a cone overhead and a mirror of the depths outside it. Tessendorf calls this "Brewster's angle", but his formula, sin θ = n_t/n_i, is the critical angle for total internal reflection; Brewster's angle is a different quantity. — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf). Sea of Thieves applies a Snell's window effect when the surface is seen from below. — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)

### Inferences
- On Roblox the engine's PBR applies its own Fresnel and environment reflection to a smooth SurfaceAppearance. The prototype showed sky reflection and a glittering sun path at high quality ([water.md](../../wiki/systems/water.md)). The levers left are the colour map (the "upwelling" colour), the roughness map (glitter width) and the normal map (slope texture). F0 and the Fresnel exponent can't be set.
- A "poor man's distance roughness" fits Roblox: give rings of tiles further from the camera a SurfaceAppearance variant with higher roughness and a weaker normal map. This follows Crest's smoothness-over-distance and Bruneton's idea, and costs a few extra material variants. It also shows a little of the Fresnel brightening with distance, because a camera near sea level sees far tiles at grazing angles.
- Cox–Munk as a tuning guide: U = 5 m/s gives σ² ≈ 0.029 (σ ≈ 0.17), and U = 10 m/s gives σ² ≈ 0.054 (σ ≈ 0.23). Roughness should carry only the slopes the normal map can't show at that distance, so it should rise with distance.
- A Snell's window could be faked in a game played mostly underwater. The window's radius on the surface is about 1.13 × camera depth (tan 48.6°). One option is a bright, sky-coloured disc mesh just under the surface that follows the camera's x and z and scales with depth, over a darker underside. This is untested and costs one extra draw.

### Gaps
- Roblox's BRDF (its F0 for non-metals, its Fresnel form) and how it maps roughness to highlight width aren't documented in any source found. The roughness values above can't be converted into Roblox settings without testing.
- No mobile-specific measurement of planar reflection or SSR cost was found. The cost ranking comes from engine docs' qualitative statements.

## Q5. Below the surface: refraction, depth-based colour and absorption, faked subsurface scattering, shoreline and depth fade

### Takeaway
Seeing into the water takes the scene's colour and depth: refraction offsets the screen colour by the normal, and colour and opacity fade with the depth difference (Beer–Lambert absorption). Both need the depth buffer and a copy of the scene, so they are costly on mobile tile-based GPUs and impossible on Roblox. The cheap stand-ins are baked distance-to-shore colour ramps, an opaque deep-water colour, colour by view angle, and a "subsurface" glow on wave crests computed from data the wave model already has.

### Cited Findings
- **Absorption (Beer–Lambert style):**
  - Catlike Coding takes `depthDifference = sceneDepth − waterSurfaceDepth`, then `fogFactor = 2^(−density·depthDifference)` and `colour = lerp(fogColour, background, fogFactor)`. Tutorial values: density 0.15, fog colour #4E83A9. — [Catlike Coding, Looking Through Water](https://catlikecoding.com/unity/tutorials/flow/looking-through-water/)
  - Unreal's Single Layer Water treats water as a uniform participating medium with per-channel absorption coefficients (in 1/m), scattering coefficients (0.5 looks clear, 32 opaque), a phase anisotropy PhaseG (0 is isotropic), "Color Scale Behind Water", and an Opacity that splits the volume BSDF from the surface BRDF. The doc's moderate absorption example is R 0.0033, G 0.0016, B 0.0011. The doc notes these values work in reverse with the default Water Body material, without explaining why. — [Unreal Single Layer Water](https://dev.epicgames.com/documentation/en-us/unreal-engine/single-layer-water-shading-model-in-unreal-engine)
  - Crest's "Depth Fog Density" is a per-channel scattering coefficient. Crest deprecated its separate "Shallow Scattering" feature because a tuned depth fog gives better results at lower cost. — [Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)
- **Refraction:**
  - Crytek copies the opaque scene to a texture S, then samples it at the screen position offset by the normal map's xy times about 0.05. Objects in front of the water would "leak" into the refraction, so refractive meshes write a mask into S's alpha and the shader falls back to the unperturbed sample outside the mask. One pass covers refraction; reflection is an extra scene render. — [GPU Gems 2 ch.19](https://developer.nvidia.com/gpugems/gpugems2/part-ii-shading-lighting-and-shadows/chapter-19-generic-refraction-simulation)
  - Catlike Coding offsets screen UVs by the tangent-space normal's xy times a strength (0.25), corrected for aspect ratio. It multiplies the offset by `saturate(depthDifference)` so refraction fades out in the last unit of depth. If the offset sample lands in front of the water, it resets to the unrefracted UV and resamples depth. It snaps UVs to texel centres to remove thin edge lines, which is only reliable with MSAA off. A named grab pass adds one copy per frame. — [Catlike Coding, Looking Through Water](https://catlikecoding.com/unity/tutorials/flow/looking-through-water/)
  - Unreal's Single Layer Water draws after the base pass and lighting, reads the lit scene colour and depth, and can downsample them for speed at the cost of blur. — [Unreal Single Layer Water](https://dev.epicgames.com/documentation/en-us/unreal-engine/single-layer-water-shading-model-in-unreal-engine)
- **Depth and view-angle colour without a depth buffer:**
  - GPU Gems 1 sets opacity from depth and view angle (clear at 0 ft, fully opaque by 3 ft), with a vertex-colour channel limiting the view-angle term that acts as Fresnel. Depth also scales reflection strength and wave amplitude near shore. — [GPU Gems 1 ch.1](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models)
  - Assassin's Creed III drives shallow-water transparency and tint from texture ramps keyed mainly by distance to shore, and makes deep water opaque. — [fxguide on AC3](https://www.fxguide.com/?p=38193)
  - Crest has a "Scatter Colour Base" (looking straight down) and a "Scatter Colour Grazing" (shallow viewing angles). — [Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)
- **Faked subsurface scattering on crests:**
  - Sea of Thieves blends between a deep colour and a subsurface colour using view angle, sun direction and a wave-peak mask taken from the FFT's horizontal "chop" offsets. Peaks show more subsurface colour because light crosses less water there. — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
  - Crest's SSS has a base intensity (always on), a sun intensity (towards the sun, mimicking light through waves) and a sun falloff (directionality). — [Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)
  - Assassin's Creed III's cheap version uses view position, sun position and surface slope, even in deep water. — [fxguide on AC3](https://www.fxguide.com/?p=38193)
  - War Thunder adds foam-driven "milkiness" to the refraction colour. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- **Shoreline data:**
  - Crest renders scene geometry top-down per LOD (or into a baked depth cache) to get water depth, then uses it to shrink waves in shallows, make shoreline foam and shade shallow water. — [Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)
  - War Thunder bakes a 4k×4k RGBA8 field on load for a 65×65 km world: R depth, G distance to shore, BA the field's gradient. Distance to shore is the phase for shore waves, which are scaled by depth, with crests pushed forward and seabed drag. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)

### Inferences
- On Roblox, refraction, Beer–Lambert fade at the surface, depth-difference shoreline fade and intersection softening are all impossible, because SurfaceAppearance can't read scene depth or colour. The wiki already reached this conclusion ([water.md](../../wiki/systems/water.md)).
- The usable stand-ins are Assassin's Creed III's baked ramps: special coastal tile meshes or Texture overlays with distance-to-shore colour and foam baked offline. The deep sea stays opaque, like Assassin's Creed III's LOD 1.
- Crest-style view-angle colour can only come from Roblox's own Fresnel and from distance rings of materials.
- Crest-glow subsurface colour is impractical on Roblox. The colour map is fixed in UV space while crests move with the bones, so a baked crest colour won't follow the crests. The ReadWrite `Color`/`EmissiveTint` can only tint a whole tile, for example warming tiles facing a low sun.
- Terrain water is the only built-in Roblox water that looks refractive from below ([water.md](../../wiki/systems/water.md)).

### Gaps
- No source gave measured mobile costs for a depth-texture read or a scene-colour copy. Crest only says transparency hurts tile-based GPUs.
- Tessendorf's notes have a water-volume optics section (diffuse extinction, ocean colour models, caustics, sunbeams) that wasn't extracted in detail.

## Q6. Foam: crest foam from the Jacobian, shoreline and intersection foam, foam textures and animation

### Takeaway
Crest foam comes from where the choppy displacement squeezes the surface together. The Jacobian of the horizontal displacement falls below a threshold there, and below 0 where the surface folds. Production systems accumulate that into a foam buffer that fades and blurs over time. Shoreline and intersection foam come from water depth (a baked map or a depth-buffer comparison). In every system the visible foam is an artist texture masked by these values, plus particles for spray. All of this except the textures and particles needs render targets.

### Cited Findings
- **The Jacobian:** for the choppy map x → x + λD, `J = Jxx·Jyy − Jxy·Jyx`, where `Jxx = 1 + λ·∂Dx/∂x`, `Jyy = 1 + λ·∂Dy/∂y` and `Jxy = Jyx = λ·∂Dx/∂y`. J = 1 for no displacement and J < 0 where the surface folds. The smaller eigenvalue `J₋ = ½(Jxx+Jyy) − ½√((Jxx−Jyy)² + 4Jxy²)` turning negative marks the onset of folding, and its eigenvector gives the fold's direction. — [Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- **War Thunder's thresholds:** J > 1 means stretched, J < 1 squeezed and J < 0 overlapping. Foam starts at `J < M` with M about 0.3–0.5, masking foam textures by `saturate(k·(−J + M))`. That alone makes foam vanish as soon as the wave relaxes. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- **War Thunder's advanced foam:** breaking areas inject "turbulent energy" into each cascade, simulated in a pixel shader. It fades exponentially over time and blurs in space. Foam intensity follows the energy, its thickness follows stretching (thinner where stretched, thicker where squeezed), dense foam sits on breaking areas, and bubbles and milkiness are mixed in. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- **Sea of Thieves:**
  - Wave-peak foam by Tessendorf's method, plus foam around intersecting objects from depth-buffer comparisons in a camera-centred window.
  - The foam buffer is blurred progressively with feedback so foam disperses and the mask softens, then blended with artist textures for a stylised look.
  - Generation, dispersal and blending change with calm, normal or stormy weather. Calm water only foams around objects.

  — [Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)
- **Crest:**
  - Detects "pinched" crests and deposits foam (Wave Foam Strength and Coverage). It fades all foam at a Foam Fade Rate, by default 30 times per second; lower rates are cheaper but can jitter.
  - Shoreline foam appears where water is shallower than a threshold depth, so the band's width varies with beach slope.
  - Foam can be painted in from textures, vertex colours or overrides.
  - Rendering takes a foam texture with scale and feather, optional "3D lighting" normals generated from the foam, and underwater bubbles with parallax.

  — [Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)
- **Assassin's Creed III:**
  - Foam is computed each frame at wave edges, with dispersal handled in real time.
  - Coastal foam is baked offline by sampling terrain about every 8 m (512×512 for a 4×4 km map), with Gaussian blurs and Perlin noise.
  - Three greyscale foam maps sit in RGB and are blended through a colour ramp.

  — [fxguide on AC3](https://www.fxguide.com/?p=38193)
- **Shore waves:** War Thunder's Gerstner shore waves use a sawtooth term for foam. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
- **Horizon Forbidden West:** foam travels in vertex colour, so it can't be smaller than a triangle and it pops on the front of breaking waves. The team calls surface foam a very important part of beach interaction and an area to improve. — [Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)
- **Older approaches:** Jensen and Golias put foam where a point's height differs from its neighbours by more than a threshold. Munk observed foam only above a wind speed of about 13 km/h. Particle spray needs many particles and is expensive for large scenes. — [Darles et al. survey](https://ar5iv.labs.arxiv.org/html/1109.6494)
- **Flowing debris and foam textures** (Portal 2) use the flow-map technique with an offset distortion interval. — [Vlachos 2010](https://alex.vlachos.com/graphics/Vlachos-SIGGRAPH10-WaterFlow.pdf)

### Inferences
- On Roblox, foam has to be placed rather than simulated. The options:
  - Pooled particles for splashes and spray (the wiki's design).
  - Beams with a scrolling foam texture (`TextureSpeed`, no script needed) along coastlines, wakes and around rocks.
  - Texture objects whose offsets a script advances on nearby shore parts.
  - Foam baked into the colour map of special coastal tiles, Assassin's Creed III-style.
- Weather-dependent foam amounts (Sea of Thieves, Assassin's Creed III's Beaufort keyframes) map onto how many foam Beams and particles are active.
- A CPU equivalent of crest detection is possible in principle: evaluate the analytic Gerstner Jacobian at bones. With a gentle swell (steepness about 0.13), J never gets near 0.3–0.5, so it wouldn't fire. That's consistent with a calm "Sea of Thieves calm water" look, where foam appears only around objects.

### Gaps
- No source gave the per-frame cost of a foam simulation on its own.
- Unity HDRP's foam and Unreal's water foam docs weren't fetched.

## Q7. Caustics

### Takeaway
Real-time caustics in games are almost always faked: an animated or scrolling caustic texture projected onto surfaces below the water and added to their lighting, sometimes focused by depth. Physically based versions (refracting the sun through the wave normal and looking up an intensity) exist but aren't needed. The faked version is cheap, and on Roblox it can be done with scrolled Texture objects.

### Cited Findings
- GPU Gems' method is "aesthetics-driven" and works backwards: per pixel of the seabed, it takes the wave normal, bends a vertical ray with IOR 1.33, intersects the floor plane and samples a sun environment map. Vertical rays hit the bright centre. It assumes a sun overhead at noon on the equator. The waves are 5 octaves of cosines. The authors found little visual difference between true Snell refraction and the lookup shortcut. The result is added to the floor texture. — [GPU Gems 1 ch.2](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-2-rendering-water-caustics)
- The same chapter cites Stam's simpler method: a precomputed, animated caustic texture projected onto the floor and added. Rendering caustics into a fixed-size texture keeps the cost per frame constant and allows mipmaps and anisotropic filtering, but too low a resolution shows bilinear artefacts. Screen-space versions cost more as more floor is visible. — [GPU Gems 1 ch.2](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-2-rendering-water-caustics)
- Crest's caustics are a texture with scale, a "grey point" (the mid value scaled around), strength, focal depth and depth of field (in focus only within a depth band), and a distortion texture. — [Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)
- Unreal's "Color Scale Behind Water" only scales the brightness of what's below; it doesn't project caustics or shadows. — [Unreal Single Layer Water](https://dev.epicgames.com/documentation/en-us/unreal-engine/single-layer-water-shading-model-in-unreal-engine)
- Unity's Boat Attack demo runs a custom render pass for caustics; its exact method isn't documented in the README. — [Boat Attack](https://github.com/unity-technologies/boatattack)
- Repo research notes (secondary, unmeasured on Roblox) describe two overlapping Texture objects with caustic patterns on seabed tiles near the camera, scrolled in different directions at about 15–30 Hz, or a small flipbook of 256² frames. A generic engine forum suggests cycling a looping set of about 32 frames. — [mobile_rendering_performance.md](../Roblox%20shark%20game%20mobile%20tech%20stack/mobile_rendering_performance.md)

### Inferences
- Roblox can do the "projected scrolling texture" version only on surfaces it can put a Texture on (seabed parts and meshes), not on moving sharks and fish.
- Two layers scrolling in different directions, with intensity set by depth zone and turned off below a depth, reproduce Crest's "focal depth" idea crudely.
- Keep them near the camera and in shallow zones only (overdraw), and turn them off at low quality levels.

### Gaps
- No Roblox measurement of the cost of animating Texture offsets, or of flipbook swaps (asset loading on texture-id changes), was found.
- Unity HDRP's procedural caustics (generated from a simulation band) weren't fetched.

## Q8. Normal-map aliasing, glint shimmer and the horizon

### Takeaway
Far away, a normal map's bumps get averaged into flat mip levels, and the sun highlight then becomes a sparse, flickering speckle instead of a broad glitter path. The fix is to move the lost slope variance into roughness: Toksvig in the shader, LEAN/CLEAN maps, Bruneton's BRDF transition, or simply roughness rising with distance (Crest). Horizons are handled by fading wave detail and cascades with distance, switching to cheaper far water (opaque, flat, normals only), and hiding the far edge in haze. All of the filtering methods need a shader, but "rougher far material" and "flat far plane in fog" work on Roblox.

### Cited Findings
- **The problem:** specular aliasing is shimmer from sampling small normal-map bumps too sparsely. Edge anti-aliasing doesn't touch it, and lowering specular power with distance helps but needs per-asset tuning. — [Hill 2011, Specular showdown](https://blog.selfshadow.com/2011/07/22/specular-showdown/)
- **Toksvig:** a mipmapped normal gets shorter where the bumps underneath vary. With averaged normal Na and specular exponent s, `f_t = |Na| / (|Na| + s·(1 − |Na|))` and the exponent becomes `p = f_t·s`. Its variance is `σ² = (1 − |Na|)/|Na|`. It needs normals whose length survives storage; two-channel encodings and DXT compression distort length. A baked "Toksvig map" (at a fixed power around 100) moves the cost offline and compresses well. — [Hill 2011](https://blog.selfshadow.com/2011/07/22/specular-showdown/)
- **LEAN:** replaces the normal map with two textures, filters highlights correctly at all scales including anisotropy, and lets bump layers combine at runtime. It costs at least 8× DXT storage, has precision issues, and needs an extra tangent in a deferred G-buffer. It shipped in Civilization V, with its water as the case study. **CLEAN** drops the anisotropy for about half of LEAN's storage, with `σ² = M_z − (M_x² + M_y²)`. Both reduce the exponent by `p = s/(1 + s·σ²)`. — [Hill 2011](https://blog.selfshadow.com/2011/07/22/specular-showdown/)
- La Forge's 2024 ocean uses LEAN mapping so highlights stay accurate at any distance. — [Ubisoft La Forge 2024](https://www.ubisoft.com/fr-fr/studio/laforge/news/5WHMK3tLGMGsqhxmWls1Jw/une-technique-qui-va-faire-des-vagues-pavage-et-fondu-dans-le-rendu-des-surfaces-ocaniques)
- Bruneton et al. (2010) hand detail from geometry to normals to a slope-variance BRDF as distance grows. — [Darles et al. survey](https://ar5iv.labs.arxiv.org/html/1109.6494)
- Crest's distance-varying smoothness is the cheap version. It needs no extra textures, only a smoothness curve over distance. — [Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)
- **Geometry aliasing:** GPU Gems 1 fades waves shorter than 4× the triangle edge, reaching zero at 2× ([GPU Gems 1 ch.1](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models)). War Thunder fades out and drops distant cascades, which reduces noise ([Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)). Assassin's Creed III decouples its projected grid from the camera to control aliasing ([fxguide on AC3](https://www.fxguide.com/?p=38193)).
- **Horizon handling in shipped systems:**
  - War Thunder's far tier is the largest cascade only, drawn on a flat quad with no refraction and blurred reflections ([Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)).
  - Assassin's Creed III makes water opaque beyond about 400 m ([fxguide on AC3](https://www.fxguide.com/?p=38193)).
  - Crest's LOD range scales with viewer height, and a camera high above the sea gets more horizontal range ([Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)).
  - FFT periodicity may show across the view when the horizon is only one or two patches away ([Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)).
  - GPU Gems 1 treats the sky dome as infinitely far away for reflections ([GPU Gems 1 ch.1](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models)).

### Inferences
- Roblox exposes no mip, Toksvig or LEAN control. Its normal maps presumably mip like any texture, so expect the classic sparkle at distance from a high-frequency ripple map.
- Mitigations within the toolset:
  - Author the normal map with modest energy at its highest frequencies.
  - Use the distance-ring material variants from Q4 (rougher, weaker normals further out).
  - End the textured grid inside haze. The wiki's flat far frame plus Atmosphere/fog is War Thunder's far tier.
- The wiki's low-quality observation, that the sun's reflection becomes "blocky white smears" at Graphics Quality 1 ([water.md](../../wiki/systems/water.md)), is a related failure. At low quality the specular detail itself is reduced, so the low tier should drop reliance on the highlight and bake ripple detail into colour, as the wiki already proposes.

### Gaps
- Bruneton et al. 2010 couldn't be read directly (bot protection). Its exact formulas for transitions and horizon filtering aren't in these notes.
- No source documents how Roblox filters SurfaceAppearance normal maps (mip bias, anisotropic filtering on phones).

## Q9. The most perceived quality per unit of cost, and what mobile games do instead

### Takeaway
Most of water's perceived quality comes from four cheap things: a correct deep colour and a Fresnel-weighted sky reflection; moving normal detail (two scrolling layers or a flow map); a well-tuned sun highlight; and a few large displaced waves for silhouette and motion. Next come foam and fake subsurface colour derived from data the wave model already has. Depth-based transparency, refraction and planar or screen-space reflections look good but need extra buffers or scene renders, so mobile drops them first. Mobile water is typically opaque, uses one or two scrolling normal maps, a cube-map or gradient reflection, a Fresnel from a lookup or cheap approximation, a few Gerstner waves in the vertex shader, and baked shoreline colour and foam. Reflection render targets are kept for high tiers.

### Cited Findings
- **What creates the look:** slopes and Fresnel are water's texture, and heights mostly hide things ([Tessendorf 2004](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)). Reflections contribute hugely ([Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)).
- **Cheap but effective:** GPU Gems' normal-map synthesis had negligible fill cost on shader-model-1 hardware ([GPU Gems 1 ch.1](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models)). Valve's flow maps cost +2 fetches and +21 ALU over two scrolling normal maps, and measurably improved navigation ([Vlachos 2010](https://alex.vlachos.com/graphics/Vlachos-SIGGRAPH10-WaterFlow.pdf)). Crest found depth fog both better and cheaper than its shallow-scattering feature ([Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)).
- **Reuse of existing data:** Sea of Thieves takes its subsurface-scattering mask from the FFT chop it already computes and stylises foam with artist textures, while running down to laptop integrated GPUs ([Ang et al. 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)). Assassin's Creed III's subsurface approximation uses only view position, sun position and slope ([fxguide on AC3](https://www.fxguide.com/?p=38193)).
- **Expensive parts:**
  - Planar reflection draws the level again ([Unreal planar reflections](https://dev.epicgames.com/documentation/unreal-engine/planar-reflections-in-unreal-engine?lang=en-US)), as an extra scene render ([GPU Gems 2 ch.19](https://developer.nvidia.com/gpugems/gpugems2/part-ii-shading-lighting-and-shadows/chapter-19-generic-refraction-simulation)).
  - Crest's underwater renderer draws the water mesh a second time for a mask ([Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)).
  - Horizon Forbidden West (PS4/PS5) was limited by triangle density ([Malan 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf)).
- **Scaling down on the same engine:**
  - War Thunder lists DX9, GLES and mobile in its targets ("toasters to Titans"). It sheds cascades, grid density, refraction and reflection quality with distance, and costs about 5 + 2 ms on a low-end mobile GPU against 0.5 + 0.5 ms on a GTX 770. An Android test app ships with WaveWorks. — [Tcheblokov 2015](https://developer.download.nvidia.com/assets/gameworks/downloads/regular/events/cgdc15/CGDC2015_ocean_simulation_en.pdf)
  - Assassin's Creed III could render at 200 fps with only water in shot. — [fxguide on AC3](https://www.fxguide.com/?p=38193)
- **Mobile, engine docs:**
  - Crest says mobile isn't its target. It can be heavy on draw calls; fewer LOD levels and a higher Min Scale cut draw calls a lot. Disabling transparency helps tile-based GPUs, and its underwater renderer is expensive. For low and mid-range mobile it recommends a minimal mobile-centric solution like Boat Attack's; it has worked on Nintendo Switch but struggles on Meta Quest 2. — [Crest 4.23 docs](https://crest.readthedocs.io/_/downloads/en/stable/pdf/)
  - Unreal's Single Layer Water falls back on mobile and low-end desktop to a plain translucent material with no volume integration or SSR. — [Unreal Single Layer Water](https://dev.epicgames.com/documentation/en-us/unreal-engine/single-layer-water-shading-model-in-unreal-engine)
  - Boat Attack, Unity's mobile-capable URP demo, uses Gerstner waves, planar reflections, and custom passes for water effects and caustics. Its mobile optimisations are low-poly assets, LODs and no compute shaders. The repo is an "as is" learning resource with no published phone measurements. — [Boat Attack](https://github.com/unity-technologies/boatattack)
  - Unity's old water had Simple, Reflective and Refractive modes. It combined two normal maps scrolling in different directions (the second half the size) with a Fresnel texture whose alpha sets reflection against refraction by viewing angle. A horizon colour was used only by the Simple shader. Reflective and Refractive used real-time render textures, and a fallback texture covered very old GPUs. The page doesn't say exactly which maps the Simple mode samples. — [Unity 2017.4 water](https://docs.unity3d.com/2017.4/Documentation/Manual/HOWTO-Water.html)
  - Arm's mobile reflection approach uses static local cube maps plus a mirrored camera only for moving objects. — [Arm: combined reflections](https://developer.arm.com/community/arm-community-blogs/b/mobile-graphics-and-gaming-blog/posts/combined-reflections-stereo-reflections-in-vr)
- **Mobile, practitioner opinions** (forum posts, unvetted):
  - Make ocean water unlit and opaque, with big and small waves in one normal map (another poster wanted more than two layers), one or two colours with variation, and foam only near reefs and islands ([Unreal forum: mobile ocean shader](https://forums.unrealengine.com/t/ocean-water-shader-for-mobile/98419)).
  - Prefer cube maps to render textures on mobile ([Unity forum: mobile reflecting water](https://discussions.unity.com/t/mobile-reflecting-water/491384)).
  - A commercial Unity water asset makes refraction desktop-only and its mobile shader needs OpenGL ES 3.0 ([Unity forum: Stylized Water thread](https://discussions.unity.com/t/stylized-water-shader-desktop-mobile-vr-built-in-rp/639248)).

### Inferences
- An approximate ranking of quality per unit of cost, synthesised from the findings above (not measured):

  | Rank | Technique | Typical cost | Mobile? |
  |---|---|---|---|
  | 1 | Deep colour + Fresnel-weighted sky (cube map or gradient) | A few ALU and one cube fetch | Yes |
  | 2 | Two scrolling normal maps at different scales and directions | 2 fetches | Yes |
  | 3 | Tuned sun highlight (roughness, glitter path), rougher with distance | ALU | Yes |
  | 4 | 3–5 Gerstner waves in the vertex shader (or on bones), faded with distance | Vertex ALU | Yes |
  | 5 | Baked shoreline colour and foam ramps; foam textures or particles | Texture memory | Yes |
  | 6 | Crest subsurface colour and foam from existing wave data | ALU (if the data exists) | Yes |
  | 7 | Flow maps | +2 fetches, ~20 ALU | Mid/high |
  | 8 | Depth-based transparency, refraction, intersection foam | Depth and colour copies | High tier only |
  | 9 | Planar reflections or SSR | Extra scene render or screen pass | High tier only |
  | 10 | FFT cascades, foam simulations, baked deformation | Compute and render targets | Console/PC |

- For a game played mostly underwater, what's under the surface (fog, tint, a Snell's window, light from above) probably matters more than above-surface reflections. This is untested, and none of the sources studied an underwater-first game.

### Gaps
- No primary source (talk or paper) from a shipped phone game's water was found. Searches for Genshin Impact, PUBG Mobile and similar returned nothing usable, so "what mobile games do" rests on engine documentation, Unity's and Arm's demos and forum opinion.
- No phone measurements of any technique were found. Everything mobile here is qualitative.

## Q10. Which techniques need custom shaders or render-to-texture, and what Roblox's fixed toolset can do instead

### Takeaway
Nearly every per-pixel water technique (FFT, flow maps, Jacobian foam, refraction, depth fade, SSR or planar reflection, Toksvig/LEAN, procedural caustics) needs a custom shader or render target that Roblox doesn't have. What Roblox can do:
- Analytic swell on bones.
- One normal, roughness and colour map per SurfaceAppearance, moved by moving the mesh, with the engine's own Fresnel and sky reflection.
- Script-scrolled Texture overlays for colour-only layers such as caustics and foam.
- Beams with built-in texture scrolling for flowing foam strips.
- Particles for spray and splashes.
- Material variants swapped by distance or quality tier.
- Terrain water as a black box with five settings.

### Cited Findings
- **SurfaceAppearance:**
  - Maps: ColorMap, NormalMap (tangent space only; world- and object-space normal maps aren't supported), RoughnessMap, MetalnessMap and EmissiveMaskContent. Scripts can change Color (tint), EmissiveStrength, EmissiveTint, AlphaMode and ResampleMode.
  - The docs list no UV offset, tiling, scrolling or animation property. Most properties can't be changed by scripts because the pre-processing is too expensive at runtime.
  - Appearance depends on the user's device and graphics quality level.
  - The page also mentions assigning an EditableImage for runtime texture generation, which conflicts with the map properties being read-only for scripts.

  — [Roblox SurfaceAppearance](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance.md)
- **Texture** (colour image only, no normal map): OffsetStudsU and OffsetStudsV shift the image in studs, and StudsPerTileU and StudsPerTileV set the tile size. It also has Color3 and Transparency. The docs say nothing about animation or performance. — [Roblox Texture](https://create.roblox.com/docs/reference/engine/classes/Texture.md)
- **Beam:**
  - TextureSpeed sets texture cycles per second along the beam (default 1, negative reverses), so it scrolls with no script.
  - TextureMode (Wrap, Static, Stretch) and TextureLength set the repeat. Segments defaults to 10. CurveSize0/1 make a Bézier curve.
  - LightEmission runs from normal blending (0) to additive (1). LightInfluence and Brightness set lighting response. Transparency is a NumberSequence. FaceCamera turns the beam to the camera.

  — [Roblox Beam](https://create.roblox.com/docs/reference/engine/classes/Beam.md)
- **Terrain water** settings: WaterColor (default teal 0.05, 0.33, 0.36), WaterReflectance (0–1, default 1), WaterTransparency (0–1, default 0.3), WaterWaveSize (maximum wave height in studs, limited to 0–1) and WaterWaveSpeed (up-and-down cycles per minute, 0–100). The docs say nothing about how it renders at each quality level. — [Roblox Terrain](https://create.roblox.com/docs/reference/engine/classes/Terrain.md)
- **This repo's Studio tests** (PC, 2026-10-30): at Graphics Quality 1 the mesh water loses its normal map and specular, turning flat navy with blocky white sun smears, while Terrain water keeps its rippled, sparkling look. Seen from below, Terrain water shows the sky refracted through a moving surface. Scripted drift of the mesh tiles (the only way to scroll a SurfaceAppearance) was most of the water script's time. — [water.md](../../wiki/systems/water.md)
- **Terrain water's known problems** (community reports): heavy on memory and physics, rendering bugs with StreamingEnabled, holes in May 2026, and a system unchanged for 5+ years. — [mobile_rendering_performance.md](../Roblox%20shark%20game%20mobile%20tech%20stack/mobile_rendering_performance.md)

### Inferences
- What each technique needs, and the Roblox route:

  | Technique | Needs | Roblox route |
  |---|---|---|
  | Sum of sines / Gerstner displacement | Vertex shader (or CPU) | **Bones on the CPU** (wiki design); Gerstner x/z offsets possible |
  | FFT ocean, cascades | Compute or RTT | Not at runtime; **bake an FFT into the tileable normal map offline** |
  | Two scrolling normal layers | Pixel shader UV transforms | **One layer**, scrolled by moving the mesh; a second normal layer would need a second, overlapping transparent mesh (costly) |
  | Flow maps | Pixel shader | No; Beams with TextureSpeed give directional flowing strips for currents and wakes |
  | Fresnel, sky reflection, sun glitter | Lit shader | **Engine PBR does it**; tune with roughness, normal and colour maps; distance-ring material variants |
  | Planar reflections / SSR | Extra scene render / screen pass | No |
  | Refraction, depth fade, shoreline fade, Beer–Lambert | Scene colour and depth | No; bake shore colour ramps into coastal tiles; underwater tint from Atmosphere/fog by camera depth (wiki) |
  | Crest subsurface colour | Shader with wave data | No (colour is fixed in UV space); whole-tile tint via Color/EmissiveTint only |
  | Jacobian crest foam, foam simulation | RTT | No; particles, Beams and baked foam textures |
  | Intersection foam (depth difference) | Depth buffer | No; particles or Beams placed around objects by script |
  | Caustics | Projector or shader | **Two scrolled Texture layers or a flipbook** on seabed parts near the camera |
  | Toksvig / LEAN / BRDF filtering | Shader | No; rougher far-ring materials and modest normal-map frequencies |
  | Horizon LOD | LOD system | **Flat far frame plus fog/Atmosphere haze** (wiki design) |
  | Snell's window from below | Shader | Fake: a camera-following bright disc of radius about 1.13 × depth under the surface (untested) |

- EditableImage could in theory let a script write a texture at runtime: a crude CPU "render-to-texture" for a small foam or ripple map. The SurfaceAppearance docs conflict on whether its maps accept that at runtime, and CPU texture writes on 2–3 GB phones are a memory and time risk. Treat it as an experiment, not a plan.
- Since mesh water loses its normal map and specular at the lowest quality levels, the "most quality per cost" items 2–3 from Q9 vanish exactly on the weakest phones. The low tier therefore needs colour-based detail (baked ripples and light-web lines in the colour map), as the wiki already proposes.

### Gaps
- No source documents Roblox's per-quality-level material behaviour (which levels drop normal maps, specular or emissive) beyond this repo's PC observation. Phones are still untested.
- No Roblox measurements exist for the costs of Beam scrolling, per-frame Texture offset updates or EditableImage writes.
- Whether SurfaceAppearance accepts an EditableImage at runtime from a normal (non-plugin) script isn't settled; the docs conflict.
