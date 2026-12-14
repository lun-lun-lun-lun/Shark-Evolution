# Film VFX oceans: what sells the look, and what transfers to a cheap real-time game

Researched 2026-11-05. Everything is paraphrased from the linked page unless marked otherwise. Cinefex, the ASC's Perfect Storm pages, most AWN articles and art-of books could not be opened, so the trade press here leans on Computer Graphics World (CGW), fxguide, befores & afters, The Art of VFX, studio papers and the SideFX stories. "Phone level" lines are inferences about a Roblox game on low and mid-end phones in a toy-brick style with no custom shaders. They say what a lesson means, not how to build it.

## Which films set the standard, and what did each do?

### Takeaway
The line runs from calm spectral seas (Waterworld, Titanic), through storm whitewater built as many particle layers (The Perfect Storm), to whole-tank fluid solves (Poseidon, At World's End), choreographed surfaces with thin simulation on top (Life of Pi), and then water treated as an art-directed character or a colour-managed medium (Moana, Aquaman, The Way of Water, Luca). In every generation the surface alone was not enough, and artists overrode the physics.

### Cited Findings

**Waterworld (1995) and Titanic (1997)**
- Tessendorf's course notes name these two as the pioneers of realistic CG water, with wave fields of 2048 x 2048 at about 3 cm spacing, and say that realism was then mostly limited to calm, nice conditions, with spray, breaking waves, foam and wakes still catching up — [Tessendorf, Simulating Ocean Water](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- Digital Domain's home-built water shaders struggled across the range from close-ups to miles of horizon. The listed problems were wave-pattern aliasing, ocean lighting, whitecaps, ship displacement and wake. It hired Arete, a contractor whose ocean software was built for satellite surveillance of ships, and spent four months customising it — [fxguide, Titanic stories](https://www.fxguide.com/featured/titanic-stories/)
- Rose's stern scene used real overhead footage of a merchant ship's wake, warped to the plate's vanishing point. Because the water sits effectively at infinity, 2D tracking was enough — [fxguide, Titanic stories](https://www.fxguide.com/featured/titanic-stories/)
- The iceberg moment sits on a dead-calm sea, with CG foam only at the berg's edge — [fxguide, Titanic stories](https://www.fxguide.com/featured/titanic-stories/)

**The Perfect Storm (2000, ILM)**
- Numerical simulations were output as 600 to 800 frame periodic tiles, a stock library sorted by wave height from 5 to 10 foot seas up to 100 to 150 foot storms. TDs could make waves grow faster than reality, break on set frames, sharpen or lean. The aim was physically based, not physically accurate — [CGW, Sea Change](https://www.cgw.com/Publications/CGW/2000/Volume-23-Issue-7-July-2000-/Sea-Change.aspx)
- About 340 effects shots over more than 14 months, about 250 with digital water, and an average of 10 GB per 150-frame shot — [CGW, Sea Change](https://www.cgw.com/Publications/CGW/2000/Volume-23-Issue-7-July-2000-/Sea-Change.aspx)
- The library size conflicts: CGW says 20 ocean types, ILM's page says more than 80 base conditions — [CGW](https://www.cgw.com/Publications/CGW/2000/Volume-23-Issue-7-July-2000-/Sea-Change.aspx); [ILM](https://www.ilm.com/vfx/the-perfect-storm/)

**Poseidon (2006, ILM)**
- Used the PhysBAM particle level set solver built with Ron Fedkiw at Stanford, under ILM's Zeno. Vorticity tools made the water less like thick honey — [fxguide, Wipe out](https://www.fxguide.com/?p=21422)
- The main wave was hand-sculpted and moved by a choreographed particle system, and the solver handled only its interaction with the hull — [CGW, Size Matters](https://www.cgw.com/Publications/CGW/2006/Volume-29-Issue-4-April-2006-/Size-Matters.aspx)
- Wave height conflicts: 150 feet in fxguide, 200 feet in CGW — [fxguide](https://www.fxguide.com/?p=21422); [CGW](https://www.cgw.com/Publications/CGW/2006/Volume-29-Issue-4-April-2006-/Size-Matters.aspx)

**Pirates of the Caribbean: At World's End (2007, ILM)**
- A half-mile whirlpool in a 20-minute climax: about 300 shots, of which about 250 have it only in the background behind on-deck action and 50 are hero shots inside it. Each high-res sim took three to four days, and the film used about 103 TB — [CGW, All Hands on Deck](https://www.cgw.com/Publications/CGW/2007/Volume-30-Issue-5-May-2007-/All-Hands-on-Deck.aspx)
- To fit memory, the funnel was simulated squashed flat, with gravity, wind and other forces transformed to match — [CGW, All Hands on Deck](https://www.cgw.com/Publications/CGW/2007/Volume-30-Issue-5-May-2007-/All-Hands-on-Deck.aspx)

**Life of Pi (2012, Rhythm & Hues and MPC)**
- A 30 x 70 m wave tank was extended to a digital horizon. R&H built procedural waves in Houdini calibrated to a grid painted on the tank wall, and saved 60 wave types plus fine ripples matching the on-set wind machines — [CGW, Still Waters Run Deep](https://www.cgw.com/Publications/CGW/2013/Volume-35-Issue-7-Dec-2012-/Still-Waters-Run-Deep.aspx)
- MPC's storms: a layout surface from Tessendorf and Gerstner deformers plus keyframed waves was locked with the director first. Then Flowline's Refined Sheet simulated only a thin skin over it, a few metres deep — [The Art of VFX](https://www.artofvfx.com/?p=3180); [CGW](https://www.cgw.com/Publications/CGW/2013/Volume-35-Issue-7-Dec-2012-/Still-Waters-Run-Deep.aspx)
- The Beaufort 12 baseline is about 250 m long and 15 to 20 m high. The period conflicts slightly: 10 to 12 s in CGW, 12 to 14 s in The Art of VFX — [CGW](https://www.cgw.com/Publications/CGW/2013/Volume-35-Issue-7-Dec-2012-/Still-Waters-Run-Deep.aspx); [The Art of VFX](https://www.artofvfx.com/?p=3180)

**In the Heart of the Sea (2015, DNEG, with Rodeo FX on Nantucket)**
- Procedural surfaces were matched to filmed sea states and drove a low-res sim, and approved shots went to a high-res one. Sims covered areas about 300 feet wide in camera, and the film produced over a petabyte of water data — [CGW, Picture Perfect](https://www.cgw.com/Publications/CGW/2016/Volume-39-Issue-1-Jan-Feb-2016-/Picture-Perfect.aspx)
- Rodeo FX also delivered CG ocean water, for the 19th-century Nantucket work (search summary only, page not opened) — [Digital Media World](https://digitalmediaworld.tv/in-depth/rodeo-fx-sets-sail-in-the-heart-of-the-sea)

**The Finest Hours (2016, MPC)**
- About 900 shots, with separate systems for each wave state (swelling, crashing, dumping, spilling) and more systems for layering waves in one scene. This page appears to repost studio press text — [Fired By Design](https://firedbydesign.com/?p=9992)

**Interstellar (2014, DNEG)**
- The wave was shaped by hand or by deformers, and then crests, spray, whitewater and foam were added on top (search summaries only, pages not opened) — [Post Magazine](https://www.postmagazine.com/Publications/Post-Magazine/2014/November-1-2014/VFX-Interstellar.aspx); [SIGGRAPH](https://www.siggraph.org/?p=1805)

**Moana (2016) and Moana 2 (2024)**
- Over 900 Moana shots needed ocean interaction. Disney built a lightweight implicit ocean representation that artists could edit and pass downstream — [Disney Animation](https://disneyanimation.com/publications/the-ocean-and-water-pipeline-of-disneys-moana-the-line-where-the-sky-meets-the-sea)
- More than 40 running-wave shots used either a profile-curve wave deformer, where artists draw the cross-section's animation keys, or a controllable full simulation for close-up hero shots — [Byun and Stomakhin, Moana: Crashing Waves](https://history.siggraph.org/wp-content/uploads/2022/09/2017-Talks-Byun_Moana-Crashing-Waves.pdf)
- In Moana 2, 1,269 of 1,726 shots have effects and about three-quarters of the 46 sequences involve complex water. The team moved to Houdini's FLIP and ocean tools, with the sea driven by Beaufort-level spectra up to level seven — [SideFX, Moana 2](https://www.sidefx.com/stories/moana-2/)

**Aquaman (2018, ILM and others)**
- ILM began from a physically accurate underwater baseline, then tested step by step which rules could bend, because the director wanted a much more vibrant world than physics allows — [fxguide, Wrong things done right](https://www.fxguide.com/?p=245015)

**Avatar: The Way of Water (2022, Wētā FX)**
- A suite of solvers in Loki, one per water state, blended at artist-set points. High-res solves around boats are blended into a larger tank, and everything is rendered in Manuka — [befores & afters](https://beforesandafters.com/2022/12/21/why-the-cg-water-in-the-way-of-water-looks-so-good/)

**Stylised reference points: Finding Nemo (2003) and Luca (2021)**
- Nemo's look was split into separate elements: murk, particulate matter, caustics, light beams and surface images. Tests recreating real footage were indistinguishable from it, and the team then chose caricature — [AWN](https://www.awn.com/animationworld/finding-right-cg-water-and-fish-nemo)
- Luca dropped physics-driven splash shapes, fussy particles and high-frequency wave detail in favour of graphic silhouettes — [Syfy Wire](https://www.syfy.com/syfy-wire/luca-pixar-water-animation)

### Inferences
- The strongest pattern is that the big, readable wave is almost always designed (Poseidon's sculpt, Life of Pi's layout surface, Moana's profile curves, Interstellar's hand animation), with detail added on top. Simulation serves composition, not the other way round.
- Phone level: authored wave shapes with cheap motion are the film-approved base, not a compromise. The expensive part of the film pipeline only ever refined them.

### Gaps
- Waterworld has no dedicated source here, only the mentions above.
- I did not research Avatar: Fire and Ash or The Little Mermaid (2023), which may have newer material.
- The AWN piece that a search surfaced for Poseidon reportedly calls the key capsize a 21-foot tank miniature, against ILM's account of a digital shot. I could not open it.

## How do they build the sea in layers, and which layers matter most?

### Takeaway
The stack is a statistical base, a band of fine detail, local simulation only where something touches the water, and then a chain of whitewater elements that hand off to each other: splash to spray to mist, spray landing to foam, bubbles rising to foam. Supervisors repeatedly say the whitewater, not the surface, carries the look.

### Cited Findings

**Base spectral ocean**
- FFT waves alone have rounded peaks and troughs that read as fair weather. Real seas are sharply peaked and flat-bottomed, and waves steeper than a slope of about 1/6 eventually break. The notes explicitly leave out breaking waves, spray, foam, wakes and splashes — [Tessendorf](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- Horizontal choppy displacement sharpens the peaks. Where the surface passes through itself, Tessendorf says this could signal spray, foam or breaking waves, detected by a simple Jacobian test — [Tessendorf](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- Comparing facet sizes of 10, 5 and 2.5 cm, he shows that more fine wave detail clearly helps build a realistic surface — [Tessendorf](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)

**Two or three scales of surface**
- Perfect Storm: large waves at about 5-foot resolution, small waves at about 6-inch resolution tiled on top, then three fractal scales in the shader for capillary waves from 2 inches to 1 foot, plus ripples and wind gust patterns — [CGW, Sea Change](https://www.cgw.com/Publications/CGW/2000/Volume-23-Issue-7-July-2000-/Sea-Change.aspx)

**Hero water, local to the interaction**
- Life of Pi simulated 2 to 5 m of depth instead of 200 m — [CGW](https://www.cgw.com/Publications/CGW/2013/Volume-35-Issue-7-Dec-2012-/Still-Waters-Run-Deep.aspx)
- At World's End often simulated ships in calm water and added generic wakes afterwards — [CGW, All Hands on Deck](https://www.cgw.com/Publications/CGW/2007/Volume-30-Issue-5-May-2007-/All-Hands-on-Deck.aspx)
- Moana 2 used coarse base simulations with a fine splasher only at bow and stern, and shots without character or boat interaction needed no effects work — [SideFX](https://www.sidefx.com/stories/moana-2/)
- In many Moana shots water was present but not part of the action, like a ground plane, and an automated wake pipeline let many shots pass straight to lighting — [CGW, Navigating Polynesia](https://cgw.com/Publications/CGW/2016/Volume-39-Issue-6-Nov-Dec-2016-/Navigating-Polynesia.aspx)

**The whitewater chain**
- At World's End: bubbles came from the particle set below the surface and splashes from the set above. Spray came from splashes and mist from spray. Foam formed where bubbles rose or splashes landed, using the sim's velocity to match the water's speed. Fog 5 to 10 feet above the surface and mist in the air were added on top — [CGW, All Hands on Deck](https://www.cgw.com/Publications/CGW/2007/Volume-30-Issue-5-May-2007-/All-Hands-on-Deck.aspx)
- Life of Pi: spray from crests becomes bubbles when it lands or mist if the wind catches it, and rising bubbles become foam. A wind field fills the air with mist and rain. The largest shot had about 1.5 billion particles — [The Art of VFX](https://www.artofvfx.com/?p=3180)
- Moana 2: whitewater and foam points are found from vorticity, speed and depth. Spray and mist returning to the surface become foam carried by the base velocity — [SideFX](https://www.sidefx.com/stories/moana-2/)
- Wētā's whitewater paper simulates bubbles that convert to foam at the surface, with foam treated as a wet viscous material tracked on the surface (search summary of the paper) — [Wretborn, Flynn and Stomakhin](https://www.wetafx.co.nz/assets/Uploads/PDFs/2022-Guided-Bubbles-and-Wet-Foam-for-Realistic-Whitewater-Simulation.pdf)

**Layer counts and which layers mattered**
- Perfect Storm's team identified about two dozen water elements from reference footage (crest foam, churn foam, crest mist, crest wisps, chopper wash, wakes). Shots often had 10 particle layers, each rendered separately. Most were rule-based particle systems, and fluid dynamics was used only where particles interacted — [CGW, Sea Change](https://www.cgw.com/Publications/CGW/2000/Volume-23-Issue-7-July-2000-/Sea-Change.aspx)
- Crest foam was the most hand-crafted element, at seven or eight months' work — [CGW, Sea Change](https://www.cgw.com/Publications/CGW/2000/Volume-23-Issue-7-July-2000-/Sea-Change.aspx)
- Fangmeier said the surface simulation was not enough, and that five or six levels of particle simulation produced the white foam and windswept look (a mirror of Wired's article) — [Wired mirror](https://wirednews.pages.dev/2000/07/making-the-waves)
- The Finest Hours passes: base ocean, foam, mist, fine spray, bubbles, water texture, refraction and reflection — [Fired By Design](https://firedbydesign.com/?p=9992)
- Procedural waves can lack detail, so artists mask that with secondary passes such as whitewater — [Byun and Stomakhin](https://history.siggraph.org/wp-content/uploads/2022/09/2017-Talks-Byun_Moana-Crashing-Waves.pdf)

### Inferences
- Ranked by how often the look depends on them across these sources: crest foam and whitewater first, then mist and spray over the crests, then fine surface detail, then surface shape. Bubbles matter mainly when the camera goes under.
- The chain is the transferable idea: each element is born from the previous one, at a reason-giving place (crest, impact, landing). A particle that appears where a spray particle landed reads as causal, even if nothing is simulated.
- Phone level: most of this list was rule-based particles even at ILM. Rules, spawn places and hand-offs transfer; particle counts do not. A handful of soft mist sprites on crests and foam decals that stay where spray landed is the same idea at a tiny fraction of the count.

### Gaps
- No source ranks the layers directly. The ranking above is my reading of what supervisors spent time on and said.

## What did supervisors and artists say sold realism, or failed to?

### Takeaway
Fine whitewater detail sells scale, particulate sells the medium, and the margin for error is small: water too bright, too dense or too fast looks fake. Contact with objects and the waterline is where the most care goes.

### Cited Findings

**Detail and restraint**
- DNEG's David Hyde: "If you don't see those details, it does not sell the scale." Simulation alone couldn't deliver that within memory and time limits, so artists added whitewater, foam, spray and mist — [CGW, Picture Perfect](https://www.cgw.com/Publications/CGW/2016/Volume-39-Issue-1-Jan-Feb-2016-/Picture-Perfect.aspx)
- On Perfect Storm the margins were tiny: water too bright, dense or fast looked fake. Each camera angle needed different parameters, and only two or three tests could run a day — [CGW, Sea Change](https://www.cgw.com/Publications/CGW/2000/Volume-23-Issue-7-July-2000-/Sea-Change.aspx)
- Early crest mist took months longer than expected, and the first boat test looked wrong until it was adjusted against footage of a 250-foot ship — [CGW, Sea Change](https://www.cgw.com/Publications/CGW/2000/Volume-23-Issue-7-July-2000-/Sea-Change.aspx)
- On At World's End, a sculpted funnel with an ocean shader and spray particles failed for lack of visual complexity — [CGW, All Hands on Deck](https://www.cgw.com/Publications/CGW/2007/Volume-30-Issue-5-May-2007-/All-Hands-on-Deck.aspx)
- Rocheron said Life of Pi's storm surface lacked the quality of a true simulation but was convincing enough, and that bending reality for story was a key challenge — [CGW](https://www.cgw.com/Publications/CGW/2013/Volume-35-Issue-7-Dec-2012-/Still-Waters-Run-Deep.aspx); [The Art of VFX](https://www.artofvfx.com/?p=3180)
- Westenhofer observed that a slight change in light angle or wind gives many different looks on the surface. The hardest post-sinking shots took three months to get the wind detail and heavy chop right — [CGW](https://www.cgw.com/Publications/CGW/2013/Volume-35-Issue-7-Dec-2012-/Still-Waters-Run-Deep.aspx)

**Foam structure**
- Poseidon's surface foam was simulated separately so that it pulls apart and forms cellular patterns, moving with the water — [CGW, Size Matters](https://www.cgw.com/Publications/CGW/2006/Volume-29-Issue-4-April-2006-/Size-Matters.aspx)
- Moana's Voronoi patterns enhanced the scale of very large running waves — [Byun and Stomakhin](https://history.siggraph.org/wp-content/uploads/2022/09/2017-Talks-Byun_Moana-Crashing-Waves.pdf)
- Moana 2 used Pacific reef research to set foam generation, since reefs act as natural breakers — [SideFX](https://www.sidefx.com/stories/moana-2/)

**The medium: particulate, murk, bubbles**
- Way of Water: particulate is what lets viewers feel the medium, and without it, in stereo, the result looks fake — [befores & afters](https://beforesandafters.com/2022/12/21/why-the-cg-water-in-the-way-of-water-looks-so-good/); [Film Companion](https://www.filmcompanion.in/interviews/hollywood-interview/from-bora-bora-to-pandora-how-avatar-the-way-of-water-built-a-whole-new-world)
- Too much is also wrong: real visibility might be about five metres, so the team balanced it to keep characters readable — [befores & afters](https://beforesandafters.com/2022/12/21/why-the-cg-water-in-the-way-of-water-looks-so-good/)
- Life of Pi's tank shot used plankton and murk to connect foreground and background — [The Art of VFX](https://www.artofvfx.com/?p=3180)
- Aquaman's underwater look came from bubbles, particulates, accurate light and colour and depth diffusion, with foreground kelp, anemones and coral giving fantasy architecture something real to latch onto — [CGW, Super Underwater Effects](https://www.cgw.com/Press-Center/In-Focus/2019/Super-Underwater-Effects.aspx)
- Letteri called air bubbles much harder than expected, and said Cameron knows how bubble flow should look — [befores & afters](https://beforesandafters.com/2022/12/21/why-the-cg-water-in-the-way-of-water-looks-so-good/)

**Interaction and the waterline**
- Lapping water at surface edges was among the hardest effects on Way of Water. Slow boats stick to waves and fast boats get air, and wakes affect neighbouring boats — [befores & afters](https://beforesandafters.com/2022/12/21/why-the-cg-water-in-the-way-of-water-looks-so-good/)
- Moana 2's shoreline blended the water mesh into wet maps with masks and built backwash into the beach geometry — [SideFX](https://www.sidefx.com/stories/moana-2/)
- At World's End added water dripping from the boats as its own element — [CGW, All Hands on Deck](https://www.cgw.com/Publications/CGW/2007/Volume-30-Issue-5-May-2007-/All-Hands-on-Deck.aspx)
- Heart of the Sea added sheet water running off whale backs as a secondary simulation, and whitecaps and blowhole spray on top — [CGW, Picture Perfect](https://www.cgw.com/Publications/CGW/2016/Volume-39-Issue-1-Jan-Feb-2016-/Picture-Perfect.aspx)
- Perfect Storm's team designed a camera as a rigid body on the boat for shots that convey wave size, and Life of Pi's camera was parented to the boat, which Westenhofer said took an animation sensibility — [CGW, Sea Change](https://www.cgw.com/Publications/CGW/2000/Volume-23-Issue-7-July-2000-/Sea-Change.aspx); [CGW, Still Waters](https://www.cgw.com/Publications/CGW/2013/Volume-35-Issue-7-Dec-2012-/Still-Waters-Run-Deep.aspx)
- Perfect Storm's human animator avoided overanimating, because viewers are also watching camera shake and mist — [Salon](https://www.salon.com/2000/07/13/perfect_storm)

### Inferences
- Restraint is the shared lesson of the failure stories. Over-bright, over-dense, over-fast whitewater is the classic tell, and a cheap game is more at risk because it has fewer elements to hide behind.
- Phone level: the waterline is the most valuable place to spend effort. A shark breaking the surface with a foam ring, a few drips and a wake sells more than better open water, which is the same reason films spend hero budget only at contact. Under water, a sparse field of drifting specks is probably the cheapest strong cue on this list.

### Gaps
- I found no film source that describes how foam ages over time (how fast it fades, how the pattern thins, how long trails last). Only the structure (cellular, pulled apart, carried by the flow) is documented here. The game-focused research may have better numbers.
- Unverified: a search summary reported Fangmeier saying real storm reference looked somewhat underwhelming from above and that they scaled things to suit. I could not open or identify the page (the ASC pages returned 404), so treat it as a lead only.
- Also unverified: an ASC snippet that all layers of wind, turbulence, mist, spray and foam had to be combined and blended with the plate.

## How do they art direct and grade the sea?

### Takeaway
Colour is chosen for feeling and legibility, starting from physics and then departing on purpose. Moana graded to people's memory of the water rather than to accuracy, The Way of Water and Aquaman use the absorption model but override it where it hurts the film, and Luca and Nemo show how far stylised water can go while still reading as water.

### Cited Findings

**Moana: memory over accuracy**
- The team aimed for viewers' memory of South Pacific water, since people said photos don't do it justice. Shots were brighter and more saturated, with reflections bluer than the sky would give, adjusted shot to shot or even frame to frame — [CGW, Navigating Polynesia](https://cgw.com/Publications/CGW/2016/Volume-39-Issue-6-Nov-Dec-2016-/Navigating-Polynesia.aspx)
- Whitewater was layered so that each layer's colour and saturation could be adjusted separately — [CGW, Navigating Polynesia](https://cgw.com/Publications/CGW/2016/Volume-39-Issue-6-Nov-Dec-2016-/Navigating-Polynesia.aspx)

**Moana: water as a believable character**
- The brief was art-directed simulation that defies physics yet stays grounded. Natural swells and flows supported the designed shapes, and anthropomorphic features were limited, to say the character is the ocean as a whole — [Frost, Stomakhin and Narita, Moana: Performing Water](https://media.disneyanimation.com/uploads/production/publication_asset/163/asset/Moana-_Performing_Water.pdf)
- After performing, the water breaks apart naturalistically, which grounds it and stops it looking over-articulated. In the high five, contact emits fluid, and then noise erodes the shape into gravity-obeying particles — [Moana: Performing Water](https://media.disneyanimation.com/uploads/production/publication_asset/163/asset/Moana-_Performing_Water.pdf)
- For the aquarium-like parted water, the walls had to be very smooth to limit refraction so the audience could see in, and the index of refraction was changed in some scenes. Foam, bubbles and splashes were added as surface detail, with the authors noting that less is more — [Moana: Performing Water](https://media.disneyanimation.com/uploads/production/publication_asset/163/asset/Moana-_Performing_Water.pdf)
- Some crew felt the water looked agitated and aggressive, so it was softened. The rig was as rough as a sock puppet, with effects making it read as water — [ACMI](https://www.acmi.net.au/stories-and-ideas/disney-animating-unconventional-characters-in-moana/)

**Avatar: The Way of Water: physics, with overrides**
- Red fades quickly and reality would make everything blue, but Saindon said going too far takes the audience out of the film, so warmth was kept — [befores & afters](https://beforesandafters.com/2022/12/21/why-the-cg-water-in-the-way-of-water-looks-so-good/)
- By about seven metres most red has gone. A red costume that survived a test at two metres lost its colour at seven, so the team worked with the costume designer. The article does not say how the colour was retained — [Film Companion](https://www.filmcompanion.in/interviews/hollywood-interview/from-bora-bora-to-pandora-how-avatar-the-way-of-water-built-a-whole-new-world)
- The water shader was configurable from research samples of different oceans. Cameron sometimes asked for extreme clarity such as Antarctic water, and shallow 3 to 7 m scenes matched tropical atolls — [Film Companion](https://www.filmcompanion.in/interviews/hollywood-interview/from-bora-bora-to-pandora-how-avatar-the-way-of-water-built-a-whole-new-world)
- Colourist Tashi Trieu lifts gamma slightly for a milky, airy feel that suggests volume, and pushes toward blue while limiting warm and vibrant hues, so it reads as a large body of water, not a small aquarium — [Definition](https://definitionmagazine.com/features/water-world-avatar/)

**Aquaman: a wider palette for readability**
- Water absorbs red first, then yellow, green and violet. ILM built a Nuke plugin for accurate depth and colour attenuation, then added an override curve to stretch the falloff over much longer distances, so viewers see kilometres where reality gives a few metres — [fxguide](https://www.fxguide.com/?p=245015)
- Lava was redder than physics allows, widening the palette beyond blue and green. Each shot was laid out with pockets of light and dark so the city reads quickly, and factions were colour-coded — [fxguide](https://www.fxguide.com/?p=245015); [CGW](https://www.cgw.com/Press-Center/In-Focus/2019/Super-Underwater-Effects.aspx)

**Finding Nemo and Luca: stylised water**
- Nemo's lighting is more pronounced and colours richer than the ocean, for example a pale blue becoming a rich royal blue, and water stays saturated at depth. Viewers need to believe they are underwater, which doesn't require photorealism — [AWN](https://www.awn.com/animationworld/finding-right-cg-water-and-fish-nemo)
- Realistic water with cartoony characters looked odd, so it was deliberately scaled back (a low-authority listicle, consistent with AWN) — [WhatCulture](https://whatculture.com/film/20-mind-blowing-facts-you-never-knew-about-pixar?page=16)
- Luca's director wanted water drawn in three lines where one might use 50, aiming for clear silhouettes and suggested detail from woodblock prints — [AWN](https://awn.com/animationworld/dialing-stylized-italian-riviera-waters-pixars-luca)
- The ocean was treated like a graphic equaliser: reducing high frequencies and emphasising middle ones brought out sinuous reflections — [AWN](https://awn.com/animationworld/dialing-stylized-italian-riviera-waters-pixars-luca); [Syfy Wire](https://www.syfy.com/syfy-wire/luca-pixar-water-animation)
- Splashes were sculpted as graphic shapes and fed back into the simulation, with a bright white silhouette edge and blue interiors borrowed from anime, and with fewer distracting particles — [Syfy Wire](https://www.syfy.com/syfy-wire/luca-pixar-water-animation)
- Foam particles were pushed outward from repellent centres to make art-directable silhouettes — [RenderMan, Stylization at Pixar](https://renderman.pixar.com/stories/stylization-at-pixar)
- Blues and greens came from volumes below the surface, aiming for Mediterranean rather than tropical, with some murkiness from the production designer's research trips — [CGW](https://www.cgw.com/Press-Center/In-Focus/2021/Diving-Deep-into-the-Making-of-Pixars-Luca.aspx); [Syfy Wire](https://www.syfy.com/syfy-wire/luca-pixar-water-animation)

**Life of Pi and Titanic**
- Skies were chosen by mood from a library of 120, and a sunlit silver sea was used to stress Pi's isolation. Lee wanted the ocean to be as much a character as anything else — [CGW, Still Waters](https://www.cgw.com/Publications/CGW/2013/Volume-35-Issue-7-Dec-2012-/Still-Waters-Run-Deep.aspx)
- On Titanic, chasing a director-specific blue took hundreds of feet of colour wedges, with requests for bluer icebergs and darker horizon gradations. Pre-flashing film gave the blue falloff seen in water — [fxguide, Titanic stories](https://www.fxguide.com/featured/titanic-stories/)

### Inferences
- A shared method: decide what the colour has to say, then use the physical model only as a starting curve. Absorption order (red goes first), lifted shadows and a blue push are cheap, well-documented depth cues that don't require simulation.
- A toy-brick game sits closer to Nemo and Luca than to Way of Water. Luca is the most useful precedent: silhouette over detail, mid frequencies over high ones, fewer particles, white-edged splashes. Nemo's point also applies directly, since water far more realistic than the characters looks wrong.
- Phone level: palette and shot-to-shot colour are mostly free at runtime. A depth-driven colour curve and a set of mood palettes (a Moana-style memory of the bay rather than a measured sea) give more than extra geometry. Moana's aquarium walls also suggest that lower refraction and smooth surfaces can help a viewer see through the water, which suits a game where seeing fish matters.

### Gaps
- I found no accessible colour script or art-of-book text on any of these oceans. Lisa Keane's Moana concept painting appears only as a caption on ACMI.
- Unverified: a search summary said Moana's turquoise was pushed beyond reality and that foam was used sparingly (attributed to Erin Ramos, comparing with Frozen 2). I could not confirm either line in a page I opened.
- Luca lead, unverified: a search summary described shape recipes (angular shapes for choppy water, curved shapes for calm, painted over large areas like brush strokes). None of the four Luca pages I opened contains it. It may be in [3D World, Handcrafted Splashes](https://www.pressreader.com/australia/3d-world/20210810/282110639654075). It would be directly useful for a stylised game, so it is worth checking.
- A search summary named ILM's Aquaman tool Spectral Absorption, but neither page I opened uses the name.

## How do they deal with scale, so that the sea doesn't look like a bathtub miniature?

### Takeaway
Water doesn't scale: droplets and surface tension are what give miniatures away. Films counter this with fine detail against the large form, slow timing, atmospheric haze, nearby objects of known size and a camera that rides the waves.

### Cited Findings
- Titanic's 1/20th-scale ship was too small for real water, so the sinking used 1/8-scale sections in a tank — [fxguide, Titanic stories](https://www.fxguide.com/featured/titanic-stories/)
- A quarter-scale boat would have needed a 25-foot wave to match a 100-foot storm wave, one reason Perfect Storm's water had to be digital — [CGW, Sea Change](https://www.cgw.com/Publications/CGW/2000/Volume-23-Issue-7-July-2000-/Sea-Change.aspx)
- Practitioners name large droplets falling off models as what breaks the illusion, and surface tension is why droplets won't shrink with the model (forum and general trade sources, lower authority) — [cinematography.net](https://cinematography.net/edited-pages/Miniatures-and-water.htm); [Broadcast Beat](https://www.broadcastbeat.com/?p=171813)
- Hyde: fine whitewater detail is what sells scale, and only details seen against the mass of water do it — [CGW, Picture Perfect](https://www.cgw.com/Publications/CGW/2016/Volume-39-Issue-1-Jan-Feb-2016-/Picture-Perfect.aspx)
- Moana's very large running waves got Voronoi patterns to enhance their scale, and its tsunami shots placed 10 pre-simulated crashing waves with time offsets — [Byun and Stomakhin](https://history.siggraph.org/wp-content/uploads/2022/09/2017-Talks-Byun_Moana-Crashing-Waves.pdf)
- Verbinski rejected early maelstrom sims because they did not look big enough. The final was composited behind ships, mist, haze and cannon smoke, much like a matte painting — [CGW, All Hands on Deck](https://www.cgw.com/Publications/CGW/2007/Volume-30-Issue-5-May-2007-/All-Hands-on-Deck.aspx)
- Poseidon's team had to make a 200-foot wave read differently from a 50-foot one, largely by sculpting (search summary). The ship was a reference of known size, at 1,106 feet with 181,579 pieces, down to cabin interiors and over 1,000 night lights — [CGW, Size Matters](https://www.cgw.com/Publications/CGW/2006/Volume-29-Issue-4-April-2006-/Size-Matters.aspx)
- Slow timing: Beaufort 12 waves have a period of about 10 to 14 s. Even on Perfect Storm, where waves grew faster than reality on demand, water that moved too fast read as fake — [CGW, Still Waters](https://www.cgw.com/Publications/CGW/2013/Volume-35-Issue-7-Dec-2012-/Still-Waters-Run-Deep.aspx); [The Art of VFX](https://www.artofvfx.com/?p=3180); [CGW, Sea Change](https://www.cgw.com/Publications/CGW/2000/Volume-23-Issue-7-July-2000-/Sea-Change.aspx)
- Depth must read even with no size cues nearby, through milky lift and blue push, or it looks like an aquarium — [Definition](https://definitionmagazine.com/features/water-world-avatar/)
- Water and particulate were matched to creature size on Way of Water, and tools kept simulated interaction stable at real-world scale — [befores & afters](https://beforesandafters.com/2022/12/21/why-the-cg-water-in-the-way-of-water-looks-so-good/)
- DNEG's supervisor said the hard part of a very tall wave was keeping full water detail so it still read as a wave (search summary) — [Renderu](https://renderu.com/en/articles/post/12768)
- Scale can be broken on purpose: Aquaman's Karathen moves faster than its size suggests, to keep the action's pace — [fxguide](https://www.fxguide.com/?p=245015)
- The Finest Hours added Speed Mist, a constantly blowing CG mist pass over real footage, to raise the storm's intensity — [Fired By Design](https://firedbydesign.com/?p=9992)

### Inferences
- The tells, as far as these sources support them: blobby or large droplets, foam cells too large for the wave, fast motion, a surface with no haze with distance, and nothing of known size nearby.
- Scale is a ratio. Small, sharp detail against a large slow form reads as big, and the same shape with chunky detail and fast motion reads as a bathtub.
- Phone level: a toy-brick game will partly read as a miniature, and that may be welcome. The choice is whether to lean into toy scale or sell a big sea. To sell it, the cheap levers are slower wave timing, smaller foam cells and particles on large waves, wind-blown mist on crests, distance haze and known-size props, such as a boat. Studs themselves are also a scale cue, since viewers know their size, so foam and droplets that are large relative to studs would likely pull the sea toward bathtub scale.

### Gaps
- No top-tier source lists "what gives scale away" directly. The list above is an inference, with the droplet point resting on practitioner forums and a trade article.
- The ratio of foam-cell size to wave size was not quantified by any source.

## How do they light and shade it?

### Takeaway
Most of the sea's colour is two things blended by viewing angle: reflected sky near the horizon and upwelling water colour looking down. Everything else (fine normals, a sky worth reflecting, glow in crests, directed caustics) sits on that base, and art direction overrides it.

### Cited Findings
- Tessendorf's sample shader is compact. It blends sky and upwelling colours by reflectivity, then fades to an air colour with distance. Defaults are upwelling (0, 0.2, 0.3), sky (0.69, 0.84, 1), air (0.1, 0.1, 0.1) and index 1.34. Upwelling matters most when looking steeply down, where reflectivity is low — [Tessendorf](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- For upwelling light he replaces the hard radiosity solution with an empirical formula based on direct sunlight and water type and clarity — [Tessendorf](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- His four primary underwater effects are sunbeams, caustics, blurring by scattering and colour filtering — [Tessendorf](https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf)
- R&H raytraced a library of 120 stitched HDR skies into the water so that reflection matched sky, and avoided boring sky areas that would appear in the water as the camera panned — [CGW, Still Waters](https://www.cgw.com/Publications/CGW/2013/Volume-35-Issue-7-Dec-2012-/Still-Waters-Run-Deep.aspx)
- MPC's night storm was lit mainly by the ship's own lights, with raytraced reflections and subsurface scattering on the water — [CGW, Still Waters](https://www.cgw.com/Publications/CGW/2013/Volume-35-Issue-7-Dec-2012-/Still-Waters-Run-Deep.aspx); [The Art of VFX](https://www.artofvfx.com/?p=3180)
- Poseidon's team focused on the water's depth and the internal glow large bodies of water seem to have — [fxguide](https://www.fxguide.com/?p=21422)
- Perfect Storm's shader had about 300 parameters, including custom shading for clumped drops, light scattering inside drops and specular highlights. Lightning lit distant ocean at night but looked different in every flash, which made it hard to use — [CGW, Sea Change](https://www.cgw.com/Publications/CGW/2000/Volume-23-Issue-7-July-2000-/Sea-Change.aspx)
- At World's End's surface was rendered with foam textures and deep-water shaders, while spray and mist used blobbies and volumes — [CGW, All Hands on Deck](https://www.cgw.com/Publications/CGW/2007/Volume-30-Issue-5-May-2007-/All-Hands-on-Deck.aspx)
- Heart of the Sea had raytraced caustics available but used a multi-layered projection setup so artists could direct them — [CGW, Picture Perfect](https://www.cgw.com/Publications/CGW/2016/Volume-39-Issue-1-Jan-Feb-2016-/Picture-Perfect.aspx)
- Aquaman placed caustics even far below the surface and justified ambient light through lava and city glow, for readability — [fxguide](https://www.fxguide.com/?p=245015)
- Luca modelled light scattering in water like light in a cloud — [CGW](https://www.cgw.com/Press-Center/In-Focus/2021/Diving-Deep-into-the-Making-of-Pixars-Luca.aspx)
- Luca controlled how much detail shows in reflections, for simple flowing shapes — [Syfy Wire](https://www.syfy.com/syfy-wire/luca-pixar-water-animation)
- Moana 2 added specular highlights on volumes as a rendering improvement — [SideFX](https://www.sidefx.com/stories/moana-2/)

### Inferences
- Even with path tracers, teams chose to project and direct caustics and override reflections. Hand-placed light is not a phone-only compromise.
- Phone level: with no custom shaders, the angle-based blend can't be computed per pixel, but its result can be approximated: darker, saturated colour near the camera, shifting to a pale sky colour toward the horizon, then haze. Crest glow can be painted as a lighter, greener band near wave tops in a texture or vertex colour, since Poseidon's team tied that glow to the sense of depth, and the viewer can't tell how it was produced. Caustics as an animated projected texture has direct film precedent. The sky is part of the water, so a dull sky gives a dull sea.

### Gaps
- I found no film source with specific detail on sun glitter beyond Life of Pi's sunlit silver sea, none on shadows on the water surface, and little on foam shading apart from Moana's per-layer colour and Luca's white edges.
- Crest translucency was covered only in general terms (Poseidon's glow, Life of Pi's subsurface scattering). I found no supervisor describing how crest colour was set.

## What practical tricks could be faked with textures, particles and colour rather than simulation?

### Takeaway
Film crews fake a lot already: tiled loops, reused panels, stock wakes, 2D plates, projected caustics, post-applied depth colour. Most of what transfers is authored rules and colour choices; almost none of the simulation does.

### Cited Findings
- Tiled loops: Perfect Storm's oceans were seamless periodic squares of 600 to 800 frames, and rolling waves stayed as 2D height fields to save space — [CGW, Sea Change](https://www.cgw.com/Publications/CGW/2000/Volume-23-Issue-7-July-2000-/Sea-Change.aspx)
- Reuse with offsets: Moana's wall of water reused high-res panels translated, time-offset and mirrored, which the authors call key to delivery — [Moana: Performing Water](https://media.disneyanimation.com/uploads/production/publication_asset/163/asset/Moana-_Performing_Water.pdf)
- Instanced breaks: 10 pre-simulated crashing waves placed with time offsets over a designed wave train — [Byun and Stomakhin](https://history.siggraph.org/wp-content/uploads/2022/09/2017-Talks-Byun_Moana-Crashing-Waves.pdf)
- Designed cross-sections: a wave defined by a series of hand-drawn profile curves, sampled along a path with time offsets for uneven breaking — [Byun and Stomakhin](https://history.siggraph.org/wp-content/uploads/2022/09/2017-Talks-Byun_Moana-Crashing-Waves.pdf)
- Emit from the peak: the deformer stores a wave's peak area as the whitewater emitter, with a starting velocity — [Byun and Stomakhin](https://history.siggraph.org/wp-content/uploads/2022/09/2017-Talks-Byun_Moana-Crashing-Waves.pdf)
- Stock wakes: simulated in calm water and added generically at At World's End; real wake footage warped to the plate on Titanic — [CGW, All Hands on Deck](https://www.cgw.com/Publications/CGW/2007/Volume-30-Issue-5-May-2007-/All-Hands-on-Deck.aspx); [fxguide, Titanic stories](https://www.fxguide.com/featured/titanic-stories/)
- Effects library: on Moana, 13 artists spent eight weeks on foundation effects (splashes, waterspouts, steam) that animators could place directly in shots — [CGW, Navigating Polynesia](https://cgw.com/Publications/CGW/2016/Volume-39-Issue-6-Nov-Dec-2016-/Navigating-Polynesia.aspx)
- Saved looks: R&H kept 60 wave types, Perfect Storm a library by wave height, and Moana 2 baked ocean variants to displacement maps and split its 800 m beach into shoreline variants on a map — [CGW, Still Waters](https://www.cgw.com/Publications/CGW/2013/Volume-35-Issue-7-Dec-2012-/Still-Waters-Run-Deep.aspx); [SideFX](https://www.sidefx.com/stories/moana-2/)
- Constant mist pass: The Finest Hours' Speed Mist — [Fired By Design](https://firedbydesign.com/?p=9992)
- Colour as a post step: Aquaman's depth colour was a compositing plugin with an override curve, and Trieu's gamma lift and blue push were done in the grade — [fxguide](https://www.fxguide.com/?p=245015); [Definition](https://definitionmagazine.com/features/water-world-avatar/)
- Separate elements under water: murk, particulate, caustics, light beams — [AWN](https://www.awn.com/animationworld/finding-right-cg-water-and-fish-nemo)
- Equaliser idea: fewer high-frequency details, stronger mid-frequency shapes — [AWN](https://awn.com/animationworld/dialing-stylized-italian-riviera-waters-pixars-luca)
- Sculpted splashes instead of simulated ones, with fewer particles — [Syfy Wire](https://www.syfy.com/syfy-wire/luca-pixar-water-animation)

### Inferences

**Transfers (look and art direction), at phone level**
1. Design big wave silhouettes and timing by hand, then add detail. Keep timing slow for big waves.
2. Two surface bands: a large shape and a tiling fine detail. Luca says to favour mid frequencies, which also suits flat colour.
3. Whitewater as a chain: crest spawns spray, spray becomes mist if windy or foam where it lands, foam stays put and rides the flow. Causality matters more than count.
4. Foam as a patterned texture (cellular or Voronoi-like) rather than a white blob, with cell size small relative to the wave.
5. Crest mist and a light, constant wind-blown mist in rough seas, which is the cheapest scale and mood cue on the list.
6. Spend detail at the waterline: foam ring, drips, wake, splash silhouettes. Open water can be a ground plane most of the time.
7. Colour by choice: a small palette for sky, deep and near water, plus air or haze, with a depth curve, blue push and lifted shadows. Grade toward remembered water, not measured water.
8. Under water: sparse specks, soft murk, a caustic texture and light shafts, tuned against readability.
9. Reuse: loops, offsets, mirroring and libraries of splashes are normal at the highest budgets.
10. Restraint: whitewater that is too bright, dense or fast looks fake. Fewer, better-shaped particles match Luca's direction and suit a phone budget.

**Doesn't transfer (simulation and render technology)**
- FFT at 2048 squared, particle level sets, FLIP or APIC solvers, billions of particles, voxel sheets, distributed solves.
- Raytraced reflections, path tracing, true subsurface scattering, deep compositing, per-frame hand grading, per-camera parameter tuning.
- Real two-way coupling (wakes on neighbouring boats, boats sticking to waves). The look can be approximated, but the coupling itself can't.
- The ideas that survive are their outputs: where foam appears (steep, fast, turning water, near objects), and that it moves with the flow.

### Gaps
- No source measures which fakes survive at real-time phone budgets, since all of these are film workflows. That belongs with the game-rendering research.
- The stud texture's interaction with fine detail, foam pattern and mid-frequency shapes needs testing in the game itself. No film source touches it.
