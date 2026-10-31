# Faces and expressions: how eyes, lids, pupils, gaze and brows set a stylised shark's resting personality

*Scope: personality read from the face, for the 34 stud-style player sharks (tiers T to XXL) and players aged 8–15. Baby schema, eye size by tier and general appeal are already in the earlier report, [Shark character design appeal](../../reports/Shark%20character%20design%20appeal.md), and are only cross-referenced here. Local rig facts are cited by relative path. They describe the stud-model toolkit as of 2026-10-31, which another session is still changing. Source wording is paraphrased. Many findings come from abstracts or press summaries rather than full papers; this is flagged where it matters.*

## Q1. How do eye size, eye shape, resting lid height, lower-lid raise, pupil size, iris and sclera colour, resting gaze, eye spacing and asymmetry convey personalities (sleepy, sly, manic, nervous, grumpy, cocky, dim, wise, eerie)?

### Takeaway
People read a neutral face as a personality when its structure resembles an emotion. Each resting eye setting therefore works as a permanent fraction of an expression:
- Hanging upper lids and red, glazed eyes read tired and sad.
- White showing all round a small pupil reads alarmed.
- Averted gaze strengthens fear and sadness and reads shifty; direct gaze strengthens anger and joy.
- Eye constriction (a raised lower lid) intensifies whatever the face shows and makes it look sincere.
- Frequent blinking reads nervous; a low blink rate reads intelligent.

The stud toolkit now exposes most of these as build-time settings (`pupil`, `gaze`, `lid_rest`, `lid_tilt`, `iris`). Pupil size, resting lid height and eye colour can't change at runtime.

### Cited Findings

#### Resting structure is read as character
- Neutral faces that an emotion classifier found structurally closer to happiness were judged more positive and caring; faces closer to anger were judged threatening and dominant; faces closer to disgust or fear were judged negative. The authors propose that emotion-recognition processes fire on these subtle resemblances and the emotion is misattributed as a stable trait (Said, Sebe & Todorov 2009, *Emotion*). — [PubMed](https://pubmed.ncbi.nlm.nih.gov/19348537/); [PDF](https://bpb-us-w2.wpmucdn.com/voices.uchicago.edu/dist/f/3051/files/2021/02/Said_Sebe_Todorov_Emotion2009.pdf)
- A 2021 follow-up found that structural, colour and texture resemblance to emotion expressions each relate to impressions of neutral faces (Albohn & Adams). — [Penn State record](https://pure.psu.edu/en/publications/the-expressive-triad-structure-color-and-texture-similarity-of-em/)
- Ollie Johnston's facial-expression rules, as transcribed by Thinking Animation (the page cites no book, lecture or date), say expression "originates in the eyes", and that a change in the eyes' shape is what shows a character thinking. — [Thinking Animation](https://www.thinkinganimation.com/12-rules-for-facial-expression)

#### Eye size
- The babyface (big eyes, high brows, round face, small nose and chin) is linked in Zebrowitz's line of work to impressions of naïveté, cuteness and warmth (summarised by Zheng et al. 2016). — [Frontiers in Psychology](https://www.frontiersin.org/articles/10.3389/fpsyg.2016.00819/full)
- Babyfacedness lowers perceived threat. Impressions of gullibility rest on such low-threat cues, and in one credibility study babyfaced people were judged the most truthful. — [Tilburg University](https://research.tilburguniversity.edu/en/publications/who-can-be-fooled-modeling-perceptions-of-gullibility-from-facial/); [Salamanca repository PDF](https://gredos.usal.es/bitstream/10366/159857/1/Facial%20appearance%20and%20impressions%20of%20%20credibility%20%20%20The%20effects%20of%20facial%20babyishness%20and.pdf)
- Pixar's *Inside Out 2* production designer Jason Deamer tied Anxiety's big eyes to her personality: she never sleeps and drinks coffee. He wanted a shape that was appealing yet instantly read as Anxiety, and called that a hard balance. — [AnimatedViews interview](https://animatedviews.com/2024/inside-inside-out-2-with-pixar-production-designer-jason-deamer/)
- Animation Magazine described Anxiety's eyes as almost bug-like. — [Animation Magazine](https://animationmagazine.net/2024/05/the-inside-out-2-creative-team-takes-us-inside-the-workings-of-pixars-summer-sequel)
- The first *Sonic the Hedgehog* film design had small, beady eyes and human-like teeth. The fan backlash led the studio to delay the release for a redesign led by Tyson Hesse, which gave Sonic larger eyes and smaller, softened teeth. — [Drexel News Blog](https://newsblog.drexel.edu/2020/02/07/qa-a-sonic-makeover-how-visual-effects-artists-fixed-the-famous-hedgehogs-look-after-fans-outcry-delayed-his-movie-debut/); [Norfolk & Tillsonburg News](https://norfolkandtillsonburgnews.com/entertainment/movies/following-backlash-redesigned-sonic-the-hedgehog-unveiled-in-new-trailer); [SYFY Wire](https://www.syfy.com/syfy-wire/sonic-redesign-twitter-reactions)
- Already covered in the prior report: a starter eye of about 28–35% of head length, smaller eyes at later stages, and James Gunn giving King Shark small eyes specifically to avoid cuteness. — [prior report](../../reports/Shark%20character%20design%20appeal.md)

#### Resting lid height and eye openness
- After 31 hours awake, photographed faces were rated as having more hanging eyelids, redder and more swollen eyes, darker under-eye circles, paler skin, more fine lines and droopier mouth corners. Fatigue ratings tracked glazed eyes and all of these cues, and sleep-deprived faces also looked sadder (Sundelin et al. 2013, *SLEEP*; 40 raters). — [VU Amsterdam record](https://research.vu.nl/en/publications/cues-of-fatigue-effects-of-sleep-deprivation-on-facial-appearance/)
- In a 2019 follow-up, lower eye openness, a downturned mouth, darker skin around the eyes and less yellow skin predicted others' fatigue ratings, although actual sleep loss did not measurably change the faces. These are impression cues more than physiology. — [University of St Andrews](https://research-portal.st-andrews.ac.uk/en/publications/the-effect-of-sleep-deprivation-on-objective-and-subjective-measu/)
- In surprise the upper lid rises and the lower lid drops, often exposing white above and below the iris. — [Wikipedia: Surprise (emotion)](https://en.wikipedia.org/wiki/Surprise_(emotion))
- The amygdala responded more to fearful (larger) eye whites than to happy (smaller) ones, even when they were masked so that 8 of 10 subjects reported not seeing them (Whalen et al. 2004, *Science*). — [NBC News](https://www.nbcnews.com/id/wbna6719954); [Mind Hacks](https://mindhacks.com/2005/01/07/eyes-wide-with-fear/)
  - Caveat: later work from the same lab found the effect depends on the type of mask used. — [Kim et al. PDF](https://canlab.unl.edu/sites/unl.edu.cas.psychology.cognitive-and-affective-neuroscience/files/media/file/nsw110.pdf)
- Different face regions carry different expressions: wide-opened eyes mostly carry fear, a wrinkled nose disgust, and a wide-open mouth happiness (Schyns, Petro & Smith 2009). — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC2680487)

#### Lower-lid raise (eye constriction)
- Smiles and sad faces with eye constriction (the Duchenne marker) both held perceptual dominance longer in a binocular-rivalry test, and both were rated more intense and more sincere than versions without it (Malek et al. 2019, *Emotion*). — [UCL Discovery](https://discovery.ucl.ac.uk/id/eprint/10040376/); [Neuroscience News](https://neurosciencenews.com/eye-winkle-sincere-9311/)
- Earlier infant research found eye constriction indexes the intensity of both positive and negative expressions. — [CORE](https://core.ac.uk/works/7317903)

#### Pupils
- In incentivised trust games, 61 Dutch students trusted virtual partners whose pupils dilated and withheld trust from partners whose pupils constricted. The link held only for in-group partners (Kret, Fischer & De Dreu 2015, *Psychological Science*). — [APS release](https://www.psychologicalscience.org/news/releases/look-into-my-pupils-pupil-mimicry-may-lead-to-increased-trust.html); [PsyPost](https://www.psypost.org/look-into-my-pupils-pupil-mimicry-may-lead-to-increased-trust/)
- Across 214 land species, vertical slit pupils were most common in ambush predators, especially nocturnal and short ones; grazing prey tend to have horizontal pupils (Banks et al. 2015, *Science Advances*). — [Berkeley News](https://news.berkeley.edu/?p=51557); [Sci.News](https://www.sci.news/biology/science-pupils-shape-eyes-animals-03112.html)
- The prior report already covers static pupil size: Cossu et al. 2024 found photos with smaller pupils and larger irises rated more attractive. — [prior report](../../reports/Shark%20character%20design%20appeal.md)

#### Iris and sclera colour
- Faces with digitally reddened or yellowed sclera were rated less healthy, less attractive and older. Super-white sclera made faces look younger but not healthier or more attractive (Provine, Cabrera & Nave-Blodgett 2013, *Human Nature*). — [PhilPapers](https://api.philpapers.org/rec/PRORYA)
- Sclera colour changes with age, and darker, redder or yellower sclera make faces look older (Russell et al. 2014). — [PubMed](https://pubmed.ncbi.nlm.nih.gov/25244481/)
- Redder eyes were one of the fatigue cues in the 2013 sleep study above. — [VU Amsterdam record](https://research.vu.nl/en/publications/cues-of-fatigue-effects-of-sleep-deprivation-on-facial-appearance/)

#### Resting gaze direction
- Direct gaze speeds recognition of approach emotions (anger, joy) and averted gaze of avoidance emotions (fear, sadness). Direct gaze also pushed ambiguous or neutral faces toward anger or joy, and averted gaze toward fear or sadness (Adams & Kleck 2003, 2005). — [PubMed](https://pubmed.ncbi.nlm.nih.gov/15755215/); [Tufts summary](https://sites.tufts.edu/emotiononthebrain/?p=223)
  - A 2021 re-examination found gaze still changes how expressions are perceived, but the specific speed-up pattern did not replicate robustly. — [Frontiers 2021](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2021.684357/full)
- With 387 raters, direct-gaze anger was decoded more accurately and judged less affiliative than averted-gaze anger (Hess, Adams & Kleck 2007). — [PDF](https://www.ursulakhess.com/resources/HAK07.pdf)
- Asked openly how to tell when someone is lying, people in 58 countries most often named gaze aversion. It is the dominant pan-cultural stereotype of a liar; the full project spanned 75 countries and 43 languages (Global Deception Research Team 2006). — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC2957901)
- While thinking, Canadians and Trinidadians looked up and Japanese participants looked down; the authors note that looking down signals respect in some cultures (McCarthy, Lee, Itakura & Muir 2006). — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC2613330)
- At the 2004 Olympics and Paralympics, judo winners tilted their heads back and expanded their chests, while losers narrowed their chests and slumped their shoulders. Congenitally blind athletes did the same (Tracy & Matsumoto 2008, *PNAS*). Outlets report different sample sizes. — [Scientific American](https://www.scientificamerican.com/podcast/episode/a4696831-fae7-65be-b49567a5f4e21d5f/); [National Geographic](https://www.nationalgeographic.com/science/article/blind-olympic-athletes-show-the-universal-nature-of-pride-and-shame)

#### Eye spacing
- Chinese babyfaces have *closer* pupil distance along with bigger eyes and higher brows, which contradicts the Western cartoon assumption that wide-set eyes alone read as young (Zheng et al. 2016). — [Frontiers in Psychology](https://www.frontiersin.org/articles/10.3389/fpsyg.2016.00819/full)
- Prior report: Gunn dropped a hammerhead King Shark because its side-set eyes made acting opposite humans awkward. — [prior report](../../reports/Shark%20character%20design%20appeal.md)

#### Deliberate asymmetry
- A one-sided tightening and raising of a lip corner was labelled contempt by observers in 10 countries (Ekman & Friesen 1986), and Matsumoto replicated this in 1992. Russell (1991) and later reviews dispute that it is universal. — [Wikipedia: Contempt](https://en.wikipedia.org/wiki/Contempt); [Matsumoto 1992 PDF](https://www.davidmatsumoto.com/content/1992%20More%20Evidence%20for%20the%20Universality%20of%20a%20Contempt%20Expression.pdf)
- Johnston's rules: the head's parts (eyes, mouth, brows) start and stop at different times and move at different rates, each with its own spacing chart. Timing asymmetry is part of what makes a face feel alive. — [Thinking Animation](https://www.thinkinganimation.com/12-rules-for-facial-expression)

#### Blink rate
- The more often a person blinked, the more nervous and careless observers rated them. Factor analysis of the ratings gave three factors: nervousness, unfriendliness and carelessness (Omori & Miyata 2001). — [Social Behavior and Personality](https://sbp-journal.com/index.php/sbp/article/view/1071)
- In an avatar study by Takashima, Omori and colleagues, about 36 blinks a minute gave an inactive impression and about 9 a minute an intelligent one. — [Graphics Interface](https://graphicsinterface.org/?p=4916)
- A later review says both very frequent and very infrequent blinkers were rated unfriendly. I couldn't confirm this against the original. — [Frontiers in Human Neuroscience 2011](https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2011.00068/pdf)

#### Real shark eyes (originality sources taken from biology)
- Some sharks have a nictitating membrane, a tough inner eyelid that covers the eye during feeding; the source illustrates it on a tiger shark. Whale sharks instead armour their small eyes with tiny denticles (Tomita et al. 2020, *PLOS ONE*). — [Shark Angels](https://sharkangels.org/the-protective-eyes-of-the-whale-shark/)
- Greenland sharks often carry a parasitic copepod on the cornea that leaves opaque patches. Whether this blinds them is debated: divers have filmed lesion-free sharks visually tracking them, and newer accounts describe clouded corneas with largely intact retinas. — [ReefQuest / elasmo-research](https://mail.elasmo-research.org/education/topics/lh_somniosus.htm); [Popular Science](https://www.popsci.com/environment/greenland-shark-eyes/)

#### What the stud rig can do (local files)
- **Build-time personality settings.** The `studkit` `Shark` class, documented 2026-10-31 under the user's note that the eyes and expressions change per shark, has:
  - `pupil`: pupil half-size as a share of the eye, default 0.40. Small reads as a stare, big as soft.
  - `gaze` (ahead, up): the resting look, as a share of the iris's room. Sideways reads shifty, up dreamy, down sullen.
  - `lid_rest` (upper, lower): the share of the eye's height that resting lids cover. A heavy upper lid reads sleepy, sly or bored; a raised lower lid smug or happy. Resting lids are built as skin on the head, and blinks close over them.
  - `lid_tilt` (upper, lower): the slope of the lid edges in degrees. Positive slants down toward the snout (angry, focused); negative droops (sad, sleepy).
  - Also: `iris` (0.62), `eye_turn`, the brow settings (Q2), and `build_eyes(brows=False)` for a brow-less face.
  - Source: [studkit/shark.py](../../.claude/skills/stud-model/scripts/studkit/shark.py)
- **Runtime (bones).**
  - EyeL and EyeR slide the iris, pupil and catchlight flat across the white, clamped (`GAZE_MAX`) so a sliver of white always shows.
  - Each animated lid is a thin shell over half the eye with only two positions, hidden and closed. Upper lids alone give an angry or sleepy squint, lower lids alone a happy squint, both a blink.
  - Roblox bones can't scale, so pupils can't shrink at runtime; a frenzy state needs an eye-mesh swap.
  - Source: [rig-and-export.md](../../.claude/skills/stud-model/references/rig-and-export.md)
- **Eye build.** `geo.eye` stacks white, iris, pupil and catchlight plates. A `None` part skips a layer, which is how a solid dark eye is made. Catchlight positions and sizes are set with `highlights`; the default is one small catchlight. — [toolkit.md](../../.claude/skills/stud-model/references/toolkit.md)
- **Face rules.**
  - The style guide fixes whites, an iris of about two-thirds of the eye, a dark pupil and one small, slightly warm catchlight; no sparkle.
  - All-dark eyes are reserved for AI hunters and bosses.
  - The lid-and-brow pairing decides the read: an upper lid with a V brow is angry, with a level brow sleepy.
  - Source: [style.md](../../.claude/skills/stud-model/references/style.md)
- **NPCs.** NPC fish and crabs get no face bones (no lids or brows). — [creatures.md](../../.claude/skills/stud-model/references/creatures.md)

### Inferences
- **The default open eye reads alert, not relaxed.** With `lid_rest` at (0, 0) and an iris at 0.62 of the eye, white shows all round the iris, which is the surprise and fear configuration in the findings above. That suits an eager starter or a manic shark. Calm, sly, sleepy, grumpy and wise characters need some resting upper lid (about 0.2–0.4) or a gaze offset so the lid or the eye's edge meets the iris.
- **Resting lids are fixed skin, which limits range.** A shark with a heavy `lid_rest` can never open its eyes wider than that for surprise or fear. Either keep `lid_rest` upper at about 0.3 or less and let the brows carry surprise, or make the resting lid a posable bone (a rig change).
- **Half-moon and almond shapes can be approximated.** A resting upper lid plus `lid_tilt` covers half-moon, sleepy, sly and angry-slant eyes. True almond outlines and slit pupils would need new eye and pupil outlines; vertical-slit pupils are a biology-backed predator signal for ambush species.
- **Sclera tint is subtle but meaningful.** Yellowed reads old, red-rimmed reads tired or sick, and super-white reads young. At phone size it is probably below visibility (see Q5), so treat it as a close-up and portrait detail, not a primary signal. Avoid realistic red veins, which push toward realism (Q4).
- **Gaze habits are cheap personality.** A resting sideways look reads shifty or sly. An occasional upward glance reads thinking or dreamy for Western players, but culture varies, so don't rely on it alone. A downward look reads sullen, sad or shy. Direct gaze at the viewer makes anger and joy read stronger.
- **Blink rate is a near-free channel** the rig already supports, since it is only animation timing. Rapid blinks read nervous, slow and rare blinks read calm or clever, and long closed holds read sleepy.
- **Asymmetry.** At runtime it is supported through separate left and right bones (wink, one raised brow, each eye looking a different way). At build time it would need per-side parameters, which the docstring doesn't list, and an asymmetric smirk would need an asymmetric mouth line, because the rig has a Jaw bone but no mouth-corner bones.
- **Starting recipes (to be settled by thumbnail tests).** The rig column uses studkit names.

| Personality | Lids at rest | Eye and pupil | Gaze and blink | Brows | Mouth and head | Main evidence | Rig |
|---|---|---|---|---|---|---|---|
| Sleepy | `lid_rest` upper 0.35–0.5; `lid_tilt` upper negative (droop) | Default eye; optional warm or pinkish sclera | Gaze slightly down; slow blinks with long closed holds | Level and low (`brow_tilt` 0, small `brow_lift`) | Corners slightly down; head drooped in idle | Hanging lids, red eyes and droopy mouth read fatigued and sad (Sundelin, Holding); style emote: sleepy is upper lid with level brow and downward gaze | All build-time plus animation timing |
| Sly | Upper 0.25–0.35, lower 0.1–0.2 (narrowed); upper `lid_tilt` slightly positive | Slightly smaller eye; vertical-slit pupil on ambush species | Resting gaze sideways (`gaze` ahead about ±0.5–0.7); occasional side glances | One brow raised (runtime) or level | One-sided smirk | Gaze aversion is the liar stereotype (GDRT); one-sided lip corner reads contempt (Ekman); slit pupils mark ambush predators (Banks) | Slit pupil needs new geometry; resting asymmetry needs per-side settings |
| Manic | (0, 0) | Large eye, tiny pupil (about 0.2–0.25), white all round | Fixed direct stare; rare blinks or sudden bursts | High (`brow_lift` up), inner ends up, or uneven | Wide toothy grin | White around the iris reads surprise and fear (Whalen); constricting pupils lose trust (Kret); docstring: small pupils stare | Pupil size build-time only; frenzy needs a mesh swap |
| Nervous | (0, 0–0.1) | Medium to large eye, small to medium pupil | Averted, darting gaze (runtime `look()`); frequent blinks | Inner ends strongly raised (`brow_tilt` about 20–25°) | Small closed mouth; flinchy idle | Averted gaze reads fear (Adams & Kleck); frequent blinking reads nervous (Omori & Miyata); inner-brow raise (prior report) | All supported |
| Grumpy | Upper 0.25–0.4; upper `lid_tilt` positive (slants toward snout) | Smaller eye, default pupil | Direct gaze; few blinks | Low, thick, V (negative `brow_tilt`, thicker `brow_half`) | Corners down, jaw set | Lowered brows read dominant (Keating); anger-like structure reads threatening (Said) | All build-time |
| Cocky | Upper 0.2–0.3 (half-lidded), lower about 0.1 | Default eye | Direct gaze at rivals; slow, unhurried blinks | One brow up (runtime asymmetric pose) | Small smile; head pitched up about 10–15° in idle | Pride is a small smile with the head tilted back (Tracy & Robins); a tough, battling look appealed in North America (Kirby) | Head pitch through the Head bone; brow asymmetry at runtime |
| Dim | Upper about 0–0.15 | Large eye; small, vacant pupils (or large, soft ones for sweet-dim) | Unfocused gaze, each eye slightly outward; slow blinks | High, level, thin | Jaw a few degrees open at rest | Babyface reads naïve (Zebrowitz via Zheng); slow blinks read dumber (weak, second-hand) | Divergent resting gaze needs per-side settings (runtime is fine) |
| Wise | Upper about 0.3; upper `lid_tilt` slightly negative (calm) | Smaller eye; default pupil; slightly warm or yellowed sclera | Idle glances up or into the distance; low blink rate | Long, thick, sloping down at the outer end | Calm closed mouth | Low blink rate reads intelligent (Takashima); looking up while thinking (McCarthy, culture-dependent); yellowed sclera reads older (Provine, Russell) | All build-time |
| Eerie | (0, 0) or a slight lower lid | Pale, cloudy or glowing iris close to the sclera value; tiny or no pupil. Keep the catchlight on player sharks | Unblinking; eyes that track the viewer | None (`brows=False`) | Still face | Lifeless eyes are the main uncanny complaint (Q4); mobile brows carry friendly signals (Godinho, Q2); Greenland shark's clouded cornea | Supported; respect the AI-hunter dead-eye rule |

### Gaps
- No perception study found tests lid height, pupil size or gaze on cartoon or animal faces. All the eyelid evidence is from human photographs, and the sharpest of it comes from abstracts.
- Conventions such as pinpoint pupils for shock or mania, and one eye drawn larger for madness or suspicion, are common in animation. The TV Tropes pages for them (*Tiny Pupils*, *Mad Eye*) returned HTTP 403, so they are unsourced here.
- Iris colour as a personality cue (for example red or gold reading menacing) was not researched. Cross-cultural eye-spacing evidence is thin and conflicting. Asymmetric eye size has no source.
- The texts of Tom Bancroft's *Creating Characters with Personality* (which has an eyes chapter) and Gary Faigin's *The Artist's Complete Guide to Facial Expression* are not quoted anywhere online that I could reach. I couldn't extract their specific eye rules.
- The USC SmartBody documentation on lid drop toward the pupil (sleepy or drunk) returned 404. Specific lid-to-pupil percentages for each state remain a gap.
- No shark- or fish-specific face-perception research was found.
- The claim that great whites roll their eyes back during attacks appeared only on low-quality sites.

## Q2. How do brows (thickness, angle, height, length, a unibrow, none at all) and their relation to the eyes set a resting attitude?

### Takeaway
Brows are both an identity feature and the main dominance dial.
- **Identity:** removing them hurts face recognition at least as much as removing the eyes.
- **Dominance:** lowered brows read dominant and threatening, raised brows less so, and mobile brows carry friendly signals.

What a brow means depends on the lid beneath it and on the camera angle: a face seen from slightly above looks lower-browed and more dominant. The stud rig sets brow length, height, thickness and tilt at build time, and swings and lifts brows at runtime. A unibrow or no brows are design choices with no direct research.

### Cited Findings
- **Lowered brows read dominant.** In portrait studies, models with lowered brows were rated more dominant than the same models with raised brows, across samples from several countries (Keating, Mazur & Segall; Keating et al. 1981).
  - The authors trace the idea to primates, where lowered brows mark dominant or threatening individuals.
  - Support for raised brows signalling submission is weaker, and the authors think the adult human link is partly learned.
  - Sources: [Keating, cross-cultural PDF](https://psych.colgate.edu/~ckeating/Selected%20publications/Cross%20Cultural%20Facial%20Status%20Cues.pdf); [Keating, culture and dominance PDF](https://psych.colgate.edu/~ckeating/Selected%20publications/Culture%20&%20Dominance%20Expressions.pdf); [Keating 1985 review](https://psych.colgate.edu/~ckeating/KEATING%20ARTICLES,%20CHAPTERS/The%20Primate%20in%20Us%20Keating%201985.pdf)
- Neutral faces structurally closer to anger, a pattern that includes lowered and drawn brows, were judged threatening and dominant (Said et al. 2009). — [PubMed](https://pubmed.ncbi.nlm.nih.gov/19348537/)
- **Camera angle changes the brow read.** A reported study found that tilting a neutral face down by about 10° makes it look more dominant, because the tilt creates the look of lowered brows. — [Orissa Post](https://www.orissapost.com/lowering-the-head-by-just-10-degrees-makes-people-look-more-dominating/amp/); [Onmanorama](https://www.onmanorama.com/lifestyle/beauty-and-fashion/2019/06/16/tilt-head-downward-dominant.amp.html)
  - A 2018 paper notes the literature disagrees on whether a lowered head signals submission or defiance. — [Journal of Nonverbal Behavior](https://link.springer.com/article/10.1007/s10919-018-0276-5)
- Johnston's rules advise against showing a frown from a worm's-eye view unless the frown is meant to be sinister and domineering. — [Thinking Animation](https://www.thinkinganimation.com/12-rules-for-facial-expression)
- **Brows carry identity.** Removing eyebrows from famous faces impaired recognition substantially, and the abstract judges brows at least as influential as the eyes (Sadr, Jarudi & Sinha 2003, *Perception*). — [SAGE](https://journals.sagepub.com/doi/10.1068/p5027); [CARTA summary](https://carta.anthropogeny.org/node/310314)
- **Mobile brows carry friendly signals.** Modern humans' flatter foreheads with mobile eyebrows plausibly evolved to show subtle affiliative emotion, since modelling found the heavy ancestral brow ridge had no structural job (Godinho, Spikins & O'Higgins 2018, *Nature Ecology & Evolution*).
  - Press coverage framed the old brow ridge as a permanent dominance and aggression signal; the paper itself presents social signalling more cautiously.
  - Sources: [White Rose repository](https://eprints.whiterose.ac.uk/129463); [University of York](https://www.york.ac.uk/news-and-events/news/2018/research/research-to-raise-a-few-eyebrows); [Neuroscience News](https://neurosciencenews.com/human-evolution-brows-8746/)
- **Kirby's brows by market.** HAL director Shinya Kumazaki said cute Kirby has the widest appeal, and in Japan cuteness is his biggest draw. Nintendo of America's feedback, though, was that a strong, tough, hard-battling Kirby appeals more in North America, hence the furrowed brows on US box art; the choice varies by title. — [Nintendo Life (from a GameSpot interview)](https://www.nintendolife.com/news/2014/04/hal_laboratory_director_explains_why_kirby_tends_to_be_a_ball_of_rage_on_western_covers); [Kotaku](https://kotaku.com/nintendo-says-americans-like-kirby-when-hes-angry-1569241901)
- **Floating brows.** Director Kelsey Mann reportedly said Anxiety shares Fear's big eyes and floating eyebrows, which are brows detached from the head. This comes from a search summary and was not verified against the article. — [ABC7](https://abc7news.com/post/behind-scenes-look-creation-anxiety-newest-characters-pixars/14941790/)
- Already in the prior report: dogs that raise their inner brows more (which enlarges the eye) were rehomed faster, and in schematic faces the brows alone can make a face read hostile. — [prior report](../../reports/Shark%20character%20design%20appeal.md)
- **Rig: brow settings.**
  - Build time: `brow_half` (half length, height, thickness) defaults to (0.21, 0.04, 0.06) studs; `brow_lift` (height above the eye) to 0.07; `brow_tilt` to 10°, with the inner end raised to read friendly and eager. — [studkit/shark.py](../../.claude/skills/stud-model/scripts/studkit/shark.py)
  - Runtime: brows sit on their own bones and swing about the head's surface normal. Dropping the front end gives the angry V, raising it reads friendly. Bones also move by position, so brows can lift. — [rig-and-export.md](../../.claude/skills/stud-model/references/rig-and-export.md)
- **Rig: brow lessons from built sharks.**
  - A signature can be a brow: the horn shark's horns are its brows.
  - Big brows are set higher so they clear the eyes in an angry V.
  - A dark shark needs brows lighter than its head, or they don't show.
  - Brows must lie on the head's surface rather than clip into it.
  - Sources: [creatures.md](../../.claude/skills/stud-model/references/creatures.md); [style.md](../../.claude/skills/stud-model/references/style.md)

### Inferences
- Treat the resting brow angle as each shark's dominance setting: inner end raised for eager, nervous or worried; level for sleepy, dim or calm; a slight V for grumpy, focused or cool.
- Pair the brow with the lid deliberately, since the same lid reads angry or sleepy depending on the brow above it.
- Brow vocabulary for simple block brows:
  - **Thickness and length.** Thick, long and low reads tough, grumpy or elder. Thin and short reads young, alert or sly.
  - **Height.** High (big `brow_lift`) reads surprised, naïve or dim. Low and close to the eye reads intense or grumpy.
  - **Angle.** Sloping down at the outer end reads worried, sad or kindly-old. Down at the inner end is the V of anger and focus.
  - **Unibrow.** A single bar across the top of the head is a strong brutish-comic signal and would show from the follow camera above and behind. No research supports it, and to pose a V it needs two bones meeting in the middle.
  - **No brows.** Removing the channel that carries affiliative signals (Godinho) should push a face toward blank, animal or eerie. That fits deep-sea sharks such as the goblin, frilled and sixgill, but test it.
- Brows are on top of the head, so from the follow camera they are probably the most visible personality feature of the player's own shark. Give every shark brows of strong value contrast against the head, as the dark-shark rule already says.
- The game camera looks down at other sharks, which by the head-tilt finding lowers the apparent brow and adds menace. Judge resting brows in the actual gameplay camera, not only in head-on hero shots.
- Brows help identity as well as mood (Sadr). Varying brow shape between tier-mates is a cheap way to make same-sized sharks recognisable.

### Gaps
- No research found on unibrows, or on brow thickness and length as personality cues beyond dominance and recognition.
- Keating's paper on children's attributions of dominance from brows was fetched as a PDF but couldn't be read (no PDF text tool, `pdftoppm` missing), so the age at which children read lowered brows as dominant is unconfirmed. It sits in this session's tool-results folder if someone wants to extract it.
- No numeric thresholds were found for how much brow angle change viewers notice.
- The authors and venue of the head-tilt study come only from news coverage (likely Witkower & Tracy 2019, unverified).

## Q3. How do designers give a character a signature resting expression (smug, sleepy, manic, grumpy, worried) while still letting it emote?

### Takeaway
Build the personality into the face's resting structure, a permanent slight expression that viewers read as a trait, and make emotes relative moves from it.

Studio accounts describe two tensions. The first is between reading instantly and staying appealing (Pixar's Deamer). The second is between a strong idea and enough range to act. Animation rules say to change expression mainly through eye shape, to change it before or after big body moves rather than during them, and to offset the parts in time. Kirby shows one face read as cute or tough through brow and eye treatment alone.

### Cited Findings
- Resting resemblance becomes a trait: neutral faces structurally like happiness read caring, and those like anger read dominant and threatening (Said et al. 2009). Albohn & Adams 2021 extend this to colour and texture. — [PubMed](https://pubmed.ncbi.nlm.nih.gov/19348537/); [Penn State record](https://pure.psu.edu/en/publications/the-expressive-triad-structure-color-and-texture-similarity-of-em/)
- Johnston's rules for showing an expression change:
  - Avoid changing the face during a fast body move; change it before or after, and don't lose the change inside an active secondary action.
  - Don't try to tell too much in one drawing; work the idea out over several.
  - Check that every part of the head relates to the one idea.
  - In close-ups, eyes move about 3 frames ahead of the accent, and blinks close 3–4 frames ahead.
  - Source: [Thinking Animation](https://www.thinkinganimation.com/12-rules-for-facial-expression)
- Deamer on *Inside Out 2*:
  - He wanted Anxiety appealing in shape yet instantly recognisable, and called it a tough balance.
  - Anxiety is a useful emotion that only becomes a problem when she takes control, so the design couldn't read as purely negative.
  - The new emotions were pushed toward extreme, Muppet-like designs because they aren't human.
  - Animators' first reaction to hard designs is usually panic, so he pushes them a little past their comfort zone but not to the point of being unreasonable.
  - Source: [AnimatedViews](https://animatedviews.com/2024/inside-inside-out-2-with-pixar-production-designer-jason-deamer/)
- The same Kirby is sold cute in Japan and tough on many North American covers. HAL says the choice depends on the title, and some Japanese covers have used the tough look. — [Nintendo Life](https://www.nintendolife.com/news/2014/04/hal_laboratory_director_explains_why_kirby_tends_to_be_a_ball_of_rage_on_western_covers)
- Adding eye constriction to an expression, positive or negative, makes it read more intense and more sincere (Malek et al. 2019). — [UCL Discovery](https://discovery.ucl.ac.uk/id/eprint/10040376/)
- **Pride needs the body.** The pride display combines a small smile, the head tilted slightly back, an expanded posture and raised arms or hands on hips.
  - Recognition drops when the view is cropped to head and shoulders, and is at chance from the face alone.
  - A small smile with a head tilt of about 15° was among the best-recognised versions.
  - Children recognise pride from about age 4, at about 65% against 33% chance.
  - Sources: [UC Davis](https://www.ucdavis.edu/news/people-show-their-pride-recognizable-ways/); [Penn State open textbook](https://psu.pb.unizin.org/psych425/chapter/general-approach-behavior/)
- **Rig.** The emote set (blink, happy, angry, sleepy, surprised, wink) is built from lids, brows, gaze and jaw, and the lid-and-brow pairing decides the read. — [style.md](../../.claude/skills/stud-model/references/style.md)
  - The studkit resting-face settings (`lid_rest`, `lid_tilt`, `gaze`, `pupil`, brow settings) are documented as each shark's resting personality, with blinks closing over the resting lids. — [studkit/shark.py](../../.claude/skills/stud-model/scripts/studkit/shark.py)
- **Roster notes.** The roster's notes on what each of the 34 sharks is known for are the starting point for its signature feature. Examples: the horn shark's horn-like ridges over its eyes, the swell shark puffing up with water, the Greenland shark living for centuries, the basking shark's giant open mouth. — [size-tiers](../../wiki/systems/size-tiers.md)

### Inferences
- **Use three layers.**
  1. Resting geometry: `lid_rest`, `lid_tilt`, `brow_tilt`, `brow_lift`, `gaze`, `pupil` and eye size, baked into the mesh.
  2. An idle tell carried by animation: blink rate, a gaze habit, a brow twitch, the Head bone's pitch, idle sway.
  3. Emotes as deltas on the bones: brows swing and lift, lids close, eyes slide, the jaw opens.
- **Keep resting offsets moderate** so every emote still changes the eye's shape visibly. Johnston says that shape change is what reads as thought.
- **Give every personality one "break" emote** that moves furthest from its resting face: the sleepy shark's wide surprise, the grumpy shark's rare happy squint, the manic shark's sudden sleepy blink. The size of the change makes it the most readable and probably the funniest moment. This is an inference, untested.
- **Lower-lid squints as an intensifier.** The 50% lower-lid close is the rig's happy squint. Because eye constriction intensifies any expression, it also suits an earnest "means it" moment on bite or celebration.
- **Shared rig, different behaviour.** Emote names should stay shared across the roster (one Animation Graph), but each shark can play a personality variant of the same emote, such as a different blink speed or brow amplitude.
- **Smugness and cockiness are body expressions.** Pride is not readable from the face alone, so put the head pitch, a slow tail sway and an open-chested pectoral pose into the idle, not just half-lids.
- **Candidate pairings for the roster.** These are starting points derived only from the roster's own notes and the recipes in Q1. Every pairing must be checked against how Hungry Shark presents the same species, which I didn't research, and tier-mates must differ.

| Tier | Suggested resting personality per shark |
|---|---|
| T | Lemon (eager starter, per the prior report); dwarf lanternshark (dreamy, softly eerie: glowing belly); cookiecutter (sly and mischievous: bites round plugs); bamboo shark (sleepy pup) |
| XS | Epaulette (goofy and eager: walks on its fins); horn shark (grumpy: its horns are its brows); bonnethead (dim, sweet: mini hammer with wide-set eyes); swell shark (nervous: puffs up); spiny dogfish (sly, prickly) |
| S | Blacktip reef (cocky); zebra shark (dreamy); wobbegong (sly ambusher: frilly beard, slit pupils); leopard shark (sleepy, chill); angel shark (eerie and watchful: eyes on top, rarely blinks); sawshark (manic) |
| M | Mako (cocky: fastest); bull shark (grumpy); goblin shark (eerie: jaws shoot forward); nurse shark (sleepy); blue shark (dreamy); frilled shark (wise and ancient: living fossil) |
| L | Great white (confident and cocky); tiger shark (dim and greedy: eats almost anything); great hammerhead (wise); thresher (sly show-off); sand tiger (nervous despite its snaggle-toothed grin: personality against the body) |
| XL | Whale shark (serene and dreamy); basking shark (dim and dopey: giant open mouth); Greenland shark (wise and sleepy elder: clouded eye); sixgill (eerie) |
| XXL | Megalodon (grumpy boss); Helicoprion (manic: buzz-saw); Cretoxyrhina (sly and cool); Ptychodus (dim brute: shell-crusher) |

- **Originality.** The archetypes are generic. The examples cited here (Anxiety, Kirby, Bruce and the rest) illustrate qualities only. No shark should borrow a recognisable signature expression, face, colour scheme or detail from them or from Hungry Shark ([D14](../../wiki/decisions.md#d14-name-and-originality)).

### Gaps
- No reliable source was found for several famous signature expressions: Flynn Rider's smolder (*Tangled*), Nick Wilde's smug look (*Zootopia*), Crush's laid-back eyes (*Finding Nemo*), and Garfield's or Squidward's heavy lids. The searches returned only content-farm pages.
- Actual Pixar and Disney expression or model sheets were not retrieved.
- I didn't check whether Roblox's animation system supports additive layering of a resting face under emotes, or whether the planned Animation Graph will.
- The Hungry Shark roster's personalities and faces were not analysed, so the pairing table hasn't been checked for overlap.

## Q4. What reads to players aged 8 to 15 as cool, funny or scary-but-fun, versus off-putting (dead eyes, too realistic)?

### Takeaway
Children judge trustworthiness and dominance from faces with adult-like consistency well before 8, so resting-face personality will register with this audience. In Western markets, older kids respond to a tougher, determined look (Kirby's US covers). Audiences of this age reject eyes and mouths that drift toward realism: Sonic's original film design, the lifeless eyes of *The Polar Express*, and the 2023–26 backlash against Roblox's animated Dynamic Heads. They embrace horror mascots that are cute with a menacing twist.

Scary-but-fun faces stay stylised and keep a living eye (a catchlight, movement, blinks) while pushing shape: a grin, a slant, a glow. Off-putting faces are realistic-but-wrong, dead, or broken.

### Cited Findings
- **Children read faces like adults.** In two experiments, 141 children aged 3–10 and 99 adults judged pairs of computer-generated faces varied in trustworthiness, dominance and competence. Even 3–4-year-olds' judgments converged with adults', consistency reached adult levels in the early school years, and trustworthiness was judged most consistently (Cogsdill, Todorov, Spelke & Banaji 2014). Consistency is not accuracy. — [Harvard PDF](https://banaji.sites.fas.harvard.edu/research/publications/articles/2014_Cogsdill_PS.pdf)
  - A 2015 follow-up warned that faces chosen for extreme traits may overstate this, though child–adult agreement held across three kinds of faces. — [Cogsdill & Banaji 2015 PDF](https://banaji.sites.fas.harvard.edu/research/publications/articles/2015_Cogsdill_JESP.pdf)
- **Cool.** Nintendo of America's feedback that a tough, hard-battling Kirby appeals more to North American audiences is the clearest industry statement that a determined brow and eye can outsell pure cuteness with Western kids. — [Nintendo Life](https://www.nintendolife.com/news/2014/04/hal_laboratory_director_explains_why_kirby_tends_to_be_a_ball_of_rage_on_western_covers)
- **Too realistic: Sonic.** The small-eyed, human-toothed film Sonic drew enough backlash to delay the film for a redesign with bigger eyes and softened teeth. — [Drexel News Blog](https://newsblog.drexel.edu/2020/02/07/qa-a-sonic-makeover-how-visual-effects-artists-fixed-the-famous-hedgehogs-look-after-fans-outcry-delayed-his-movie-debut/)
- **Dead eyes: *The Polar Express*.**
  - Reviewers criticised the 2004 film's characters for empty, lifeless eyes. — [NBC News, recalled in a 2011 piece on *Mars Needs Moms*](https://www.nbcnews.com/news/amp/wbna42595541)
  - A BYU design analysis names the eyes as perhaps the biggest culprit and says the effect worsens in motion. — [BYU Design Review](https://www.designreview.byu.edu/collections/design-lessons-from-movies-the-polar-express)
  - A student paper blames motion capture for failing to light the eyes properly. — [Swarthmore Phoenix](https://swarthmorephoenix.com/2024/03/07/dead-eyes-motion-captures-achilles-heel/)
  - An academic paper argues that critical reception itself shaped the uncanny response, and the film remains a perennial favourite. — [eScholarship](https://escholarship.org/uc/item/4jb8r762)
- **Realism mismatch.** Reviews describe Seyama & Nagayama (2007, *Presence*) as showing that realistic faces with abnormally enlarged eyes feel eerie. A 2012 TU Dortmund graphics paper is summarised as finding that photorealistic characters lose likeability when their eyes are enlarged, while cartoon characters are much less affected. I haven't opened either full text. — [Scinapse record](https://www.scinapse.io/papers/2101870300); [TU Dortmund PDF](https://cg.cs.tu-dortmund.de/publications/2012-face.pdf)
- **Roblox Dynamic Heads backlash.**
  - In 2023, Roblox's moves to retire classic faces such as Man Face and Woman Face in favour of Dynamic Heads drew community backlash. — [PiunikaWeb 2023](https://piunikaweb.com/2023/07/27/roblox-removing-classic-faces-man-face-woman-face-more-replacing-them-with-dynamic-heads-met-backlash/)
  - In early 2026 Roblox converted Classic Heads and Faces to Dynamic Heads. Reported complaints: players disliked how the new faces look, worried about money spent on classic faces, and saw dynamic heads that protrude or cave in. A petition opposed the forced switch, and Roblox reportedly promised a setting to turn facial animation off and a dynamic counterpart for every classic face. Details vary by outlet and came from search summaries. — [L'ODJ](https://www.lodj.ma/Roblox-retires-Classic-Faces-official-conversion-sparks-community-pushback_a166718.html?print=1); [PiunikaWeb 2026](https://piunikaweb.com/2026/03/25/roblox-replacing-classic-heads-nifty-trick-brings-it-back/); [Change.org petition](https://www.change.org/p/forced-transition-to-dynamic-heads); [inkl headline](https://www.inkl.com/news/roblox-walks-back-some-of-its-dramatic-changes-to-avatar-faces-but-not-enough-to-make-everyone-happy)
- **Scary-but-fun.** Commentary calls *Five Nights at Freddy's* an ideal first horror franchise for kids. A parenting blog (low authority) says kids often find scary things funny or cool and use them to process anxieties, with mascot horror's formula of a cute exterior and a menacing twist. — [Popverse](https://www.thepopverse.com/five-nights-at-freddys-kids-horror-children); [Findmykids blog](https://findmykids.org/blog/en/why-do-kids-love-huggy-wuggy-and-other-scary-monsters)
- **Already in the prior report:**
  - 93% of Danish children enjoy at least one scary-but-fun activity, and enjoyment peaks at moderate fear.
  - Roblox's Mild rating allows creepy-looking NPCs but not realistic blood.
  - Children start finding humanlike machines creepy at about age 9.
  - For this band, babyish is the bigger risk than scary.
  - Dead, highlight-free eyes are reserved for AI hunters so players learn that dead eyes mean an AI hunter.
  - Source: [prior report](../../reports/Shark%20character%20design%20appeal.md)
- **Teeth rule.** The user's 2026-10-31 rule makes every shark's teeth big, sharp and visible, with the upper row showing as a grin over the closed jaw. This replaced the prior report's advice to hide teeth at rest. — [style.md](../../.claude/skills/stud-model/references/style.md)
- Real shark biology offers authentic scary-but-fun eye details: a protective inner eyelid that covers the eye during feeding in some species, and the Greenland shark's parasite-clouded corneas. — [Shark Angels](https://sharkangels.org/the-protective-eyes-of-the-whale-shark/); [ReefQuest / elasmo-research](https://mail.elasmo-research.org/education/topics/lh_somniosus.htm)

### Inferences
- **Teeth are always on show, so eyes and brows carry the friendly-versus-menacing difference.** A grin reads friendly only if the eyes agree. A lower-lid squint makes it read sincere; a V brow or a stare turns the same grin into menace. This raises the stakes on the Q1 and Q2 settings.
- **Cool (strongest with older and male players, per the prior report):** determined brow and lid slants (positive `lid_tilt`, slight V), half-lids with a direct gaze (smug confidence), slit pupils on ambush hunters, minimal blinking.
- **Funny:** big contrast between resting face and reaction (Q3's break emotes), well-timed double-takes, a dim shark whose eyes drift apart, a nervous shark's rapid blinks. Comedy should come from timing more than from permanently goofy proportions, which risk babyishness. This is inference; I found no tween-specific research on cartoon-face humour.
- **Scary-but-fun:** a glowing iris (the toolkit's `GLOW_PARTS` emissive mask in [toolkit.md](../../.claude/skills/stud-model/references/toolkit.md) could drive it, untested for eyes), a wide toothy grin, a stare that tracks the player, and a biology-based white-out of the eye at the moment of a bite. On player sharks, keep a catchlight and blinking so the shark stays alive and remains distinct from AI hunters.
- **Off-putting, avoid:**
  - realistic eye detail (veins, wet sclera, irregular iris texture);
  - human-like eyes or teeth on an animal (the Sonic lesson);
  - highlight-free eyes on player sharks;
  - eyes larger than the blocky style supports on an otherwise realistic surface (the mismatch lesson);
  - faces that clip, protrude or cave in when animated (the Roblox lesson, and the reason the rig slides irises and parks lids rather than rotating plates).
- **Eerie player sharks** (goblin, frilled, sixgill): get eeriness from pale or cloudy irises, small pupils, no brows and an unblinking stare, but keep a catchlight. This preserves the dead-eyes-mean-AI rule.

### Gaps
- No study was found on how 8–15-year-olds rate cartoon or animal face personalities (cool, funny, scary) specifically.
- Rankings of the most popular Roblox classic faces came only from low-quality pages, so they aren't used.
- Mascot-horror appeal is documented only by commentary. The PBS *Monstrum* episode on mascot horror was found but not watched.
- Hungry Shark's shark faces were not analysed. The prior report notes Common Sense Media describes Hungry Shark World's fish as dead-eyed.

## Q5. How do faces stay readable at 48 to 96 px tall on a phone and from a 3/4 camera behind the character?

### Takeaway
Only large, high-contrast shapes survive: the eye's white against the skin, the dark pupil, the lid line (how much of the eye is covered), a brow angle that contrasts with the head, and an open mouth.

Recognition research finds happiness and surprise, carried by an open mouth and widened eyes, survive the lowest resolutions, while anger needs close range. Mario and Crash show designers replacing or enlarging small features (a moustache instead of a mouth, a big neckless head) and using colour to show which side of the character faces the viewer.

From a follow camera behind, the face is mostly hidden. Brows on top of the head, lid coverage visible in profile, and posture (head up for pride, slumped for defeat) have to carry personality.

### Cited Findings
- **Recognition over distance.** Smith & Schyns (2009) found a gradient of recognition over simulated viewing distance: some expressions (distal) work over a wide range of distances, others (proximal) only up close. — [University of Glasgow Enlighten](https://eprints.gla.ac.uk/64201)
  - As summarised by Gerhardsson, Högman & Fischer (2015): happiness was linked to distant communication and anger to close-up. In Du & Martinez (2013), happiness and surprise were the only expressions still recognised at the lowest image resolution, attributed to the open mouth and widened eyes. Hager & Ekman (1979) found emotion identifiable up to about 45 m. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4488603/)
  - In the same 2015 study, close-up faces looked more intense than distant ones, and more so the stronger the expression; at 40–60% intensity, distance had no significant effect. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4488603/)
- Wide-open eyes are the main carrier of fear and a wide-open mouth of happiness (Schyns, Petro & Smith 2009). — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC2680487)
- **Mario (Iwata Asks).** Miyamoto explained that a full face would use up the sprite's pixels. A moustache under a nose spared drawing a mouth, two vertical pixels made eyes that still looked cute, and a cap reduced the hair to a couple of pixels with the eyes directly beneath it. Overalls and white gloves made a three-frame run and his jumps easier to read. — [Nintendo, Iwata Asks: New Super Mario Bros. Wii](https://www.nintendo.com/en-gb/Iwata-Asks/Iwata-Asks-New-Super-Mario-Bros-Wii/Volume-1/2-The-Reason-Mario-Wears-Overalls/2-The-Reason-Mario-Wears-Overalls-210759.html)
- **Crash Bandicoot.** The game's joking codename, *Sonic's Ass Game*, came from the camera showing the hero from behind.
  - Naughty Dog added gloves, back spots and a light chest so players could tell which side of Crash was visible by colour.
  - His head was made large and neckless to counter the low screen resolution and keep his expressions readable. Jason Rubin noted the design made turning the head harder.
  - Red was ruled out because it bled on older TVs.
  - Source: [Wikipedia: Crash Bandicoot (character), citing Andy Gavin's *Making Crash Bandicoot* posts](https://en.wikipedia.org/wiki/Crash_Bandicoot_(character))
- **Pac-Man.** When a ghost is eaten, only its eyes travel back to the pen to regenerate, so the eyes alone carry identity and state. — [Wikipedia: Pac-Man](https://en.wikipedia.org/wiki/Pac-Man)
- **Pixel-art practice.**
  - At tiny sprite sizes, keep the darkest colour for pupils and let the eye outline come from the contrast between a light eyeball and the body. — [Aseprite community forum](https://community.aseprite.org/t/my-start-in-pixel-art-first-character/10328)
  - A sprite tutorial suggests testing eyes shifted one pixel left, centred and one pixel right to see how each reads. — [Adafruit Learning System](https://learn.adafruit.com/led-glasses-custom-animated-graphics-with-sprites/create-graphics)
- **Pride and defeat read through posture,** which a behind camera can see; pride is at chance from the face alone. — [UC Davis](https://www.ucdavis.edu/news/people-show-their-pride-recognizable-ways/); [Scientific American](https://www.scientificamerican.com/podcast/episode/a4696831-fae7-65be-b49567a5f4e21d5f/)
- **Local rules.**
  - The eye must stay the highest-contrast spot at 48 px, and a cool iris on a warm fish keeps it so.
  - Flat sharks carry their eyes on top, so their hero shot needs a higher camera.
  - Dark sharks need brows lighter than the head.
  - Source: [creatures.md](../../.claude/skills/stud-model/references/creatures.md)
  - The prior report already sets five readability tests (silhouette at 48 and 96 px, greyscale and grade, crowd, follow camera, player thumbnails) and notes that eyes draw about 46% of young children's fixations. — [prior report](../../reports/Shark%20character%20design%20appeal.md)
  - Lemon-shark defaults: eye 0.46 studs on a 1.65-stud head (prior report), iris 0.62, pupil 0.40, one catchlight of size 0.13. — [lemon-shark recipe](../../art/models/lemon-shark/recipe.py); [studkit/shark.py](../../.claude/skills/stud-model/scripts/studkit/shark.py)
  - Brow defaults: 0.42 studs long, 0.08 tall, 0.12 thick (twice `brow_half`). — [studkit/shark.py](../../.claude/skills/stud-model/scripts/studkit/shark.py)

### Inferences
- **Pixel budget, a rough estimate to verify on the real model.** Assume "48 px tall" means the whole starter shark on screen and that it is about 2.4 studs tall including the dorsal fin (the height is my assumption). Then 1 stud ≈ 20 px, and:
  - the eye is about 9 px tall, the iris about 6 px, the pupil about 4 px, and the catchlight about 1 px;
  - the brow is about 8 px long and 2 px thick.

  At 96 px everything doubles. At 48 px the catchlight and any sclera tint are at or below one pixel and will shimmer or vanish. The eye white, pupil, lid line and brow angle are the only face features with several pixels to work with, comparable to Mario's two-pixel eyes in that they survive only through contrast.
- **What survives at phone size:**
  - the eye white's area and shape (round versus half-covered);
  - pupil size relative to the eye (a large dark pupil versus a pinpoint);
  - a lid line covering at least about a quarter of the eye;
  - brow angle and thickness if their value contrasts with the head;
  - an open mouth or bared teeth.
- **What vanishes:** iris hue nuances, sclera tint, catchlight position, small `lid_tilt` angles (under about 10–15°), pupil shape (slit versus round), and lid edges thinner than the eye's plates. These thresholds are guesses to settle in the thumbnail test.
- **Make tier-mates differ in big steps.** For example, `lid_rest` upper at 0, about 0.25 and about 0.45; `pupil` at about 0.25, 0.40 and 0.55; brow tilt at about +20°, 0° and −15°. The distinction should survive the 48 px silhouette and greyscale tests, not only the close-up.
- **Happy and surprised states survive distance best.** A shark's friendliest and most startled states can be read across the map. Angry and menacing face states read only up close, so other channels have to carry incoming threat at range: the open jaw, a lunge, colour flashes, sound. This fits the prior report's boost and bite table.
- **From behind:**
  - Brows on top of the head, and eyes that protrude past the head's outline, are the face parts the follow camera sees on the player's own shark. A heavy resting lid is visible in the side and three-quarter views a player sees when turning.
  - Personality should be doubled in posture and motion: head pitched up and slow, confident sway for cocky; drooping head and lazy tail for sleepy; jittery fin flicks for nervous.
  - Back markings can show which way the shark faces, as Crash's spots and chest did.
  - Flat sharks with eyes on top (angel shark, wobbegong) are the one case where the follow camera sees the eyes directly.
- **Judge resting brows and lids through the gameplay camera, not only the hero shot.** Looking down on another shark lowers its apparent brow and adds menace (Q2), and grazing angles narrow the visible eye, which makes resting lids read heavier.

### Gaps
- The full Smith & Schyns 2009 ranking of all six expressions by distance wasn't retrieved, beyond happiness being distal and anger proximal.
- No research or studio write-up was found on reading facial personality from behind in third-person games, other than Crash's colour-coded back.
- Several plausible examples are unverified:
  - Andy Gavin's reported remark that Crash always turns to face the player when he dies;
  - Pac-Man ghosts' eyes pointing where they are about to move;
  - Garfield's features being enlarged so the strip could be printed smaller.
- Supercell's GDC session on making a Brawl Stars brawler, which may cover small-screen faces, is behind GDC Vault.
- None of the pixel thresholds above has been measured; they need the real model rendered at 48 and 96 px on a phone.
