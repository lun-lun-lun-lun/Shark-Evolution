# Real shark swimming kinematics: body wave and tail beat in straight swimming, from cruise to burst

Notation used throughout: L = total length (snout tip to tail tip); x = position along the body from the snout as a fraction of L (0 = snout, 1 = tail tip); f = tail-beat frequency (Hz); U = swimming speed (often given in L/s); A = tail-tip amplitude; λ = body wavelength; S = stride length (distance travelled per tail beat = U/f); slip = U/V where V is the backward speed of the body wave; St = Strouhal number = f·A/U. Unless stated otherwise, amplitudes are **peak-to-peak** (the total side-to-side excursion). A sine model `y = a(x)·sin(...)` uses the **half**-amplitude a(x), which is half the peak-to-peak value. Values labelled "(inference)" or "(computed)" are mine and are not from the sources.

## 1. Which swimming modes do sharks use, and which species use which?

### Takeaway
Every shark measured by video so far (nurse, leopard, lemon, bonnethead, blacktip reef, bull) swims in the subcarangiform mode, though more eel-like than fusiform bony fishes: more than half a wave sits on the body and amplitude rises mainly over the rear half. Lamnids (mako, white, salmon, porbeagle) converge on tuna-style thunniform swimming, with stiff, warm, internal red muscle and motion concentrated at the tail. Benthic sharks sit at the elongate, anguilliform end, and some, such as the epaulette, also walk on their fins. A 2021 study of 44 species found that the classic mode labels form a continuum and do not separate kinematically. Species are better described by wavelength, amplitude envelope and stiffness than by mode names.

### Cited Findings
- **Mode definitions as applied to sharks.** Anguilliform: the body holds more than half a wavelength (often one or more full waves), and lateral amplitude rises early and is large over most of the body. Carangiform: the body holds less than half a wavelength, and displacement rises rapidly over the rear third to half. Subcarangiform (Breder 1927): an anguilliform-like wave pattern with carangiform-like amplitude growth. — [Webb & Keyes 1982, Fishery Bulletin 80:803–812](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1982/804/webb.pdf)
- **All six species Webb & Keyes measured were subcarangiform.** They filmed free-swimming sharks at Sea World San Diego: nurse *Ginglymostoma cirratum*, leopard *Triakis semifasciata*, lemon *Negaprion brevirostris*, bonnethead *Sphyrna tiburo*, blacktip reef *Carcharhinus melanopterus* and bull *C. leucas*. In all of them the body held more than half a wave and amplitude grew mainly over the posterior half. The maximum rate of amplitude increase fell in the third quarter of the body (0.5–0.7 L), intermediate between elongate and fusiform teleosts. The authors therefore judged sharks more eel-like than fusiform teleosts, in line with visual impressions. — [Webb & Keyes 1982](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1982/804/webb.pdf)
- **Ranking from most elongate to most fusiform:** nurse, leopard, lemon, bonnethead, blacktip reef, bull. The more fusiform species had longer propulsive wavelengths and deeper tails and swam in a more carangiform way. This matches the teleost trend from elongate, flexible bodies toward fusiform, less flexible bodies with a deep tail on a narrow peduncle. — [Webb & Keyes 1982](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1982/804/webb.pdf)
- **Thomson & Simanek's (1977) four body-form groups, as summarized by Webb & Keyes.**
  - Group 1: streamlined, fusiform, deep bodies; narrow caudal peduncle with lateral keels; high-aspect-ratio tail. Large pelagics such as *Lamna*.
  - Group 2: like group 1 but without the deep body and streamlined peduncle. *C. leucas*, *C. melanopterus*, *S. tiburo*.
  - Group 3: low-aspect-ratio tail set at a small angle to the horizontal; less fusiform body. *G. cirratum*, *T. semifasciata* and also *N. brevirostris*, the lemon shark, even though it is a carcharhinid.
  - Group 4: squaloid (dogfish-type) sharks.
  - Group 1 is "most carangiform"; groups 3 and 4 are "most anguilliform". — [Webb & Keyes 1982](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1982/804/webb.pdf)
- **The Fish Physiology review (Lauder & Di Santo 2015, vol. 34A)** says most sharks undulate in a generally anguilliform, eel-like way, while measurements put many species in the subcarangiform class. It also says that angel sharks (dorsoventrally flattened) power swimming with expanded pectoral fins as well as body undulation, and that lamnids have a wing-like tail that is nearly symmetrical externally, with upper and lower lobes of almost equal area. **Disagreement:** the review describes subcarangiform sharks as holding *less* than half a wavelength. Webb & Keyes, whom it cites, say the body held *more* than half a wave. — [Lauder & Di Santo 2015](https://sites.harvard.edu/glauder/files/2022/03/Lauder.diSanto.2015.pdf); [Webb & Keyes 1982](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1982/804/webb.pdf)
- **Lamnids and tunas converged on the same mechanical design.** Their red muscle is internal, medial and warm, and the powerful forward red muscle transfers energy to the tail. Donley et al. (2004, *Nature* 429:61–65) made the first quantitative measurements of swimming-muscle mechanics in any high-performance shark (shortfin mako in a swim tunnel). — [Lauder & Di Santo 2015](https://sites.harvard.edu/glauder/files/2022/03/Lauder.diSanto.2015.pdf); [ScienceDaily on Donley et al. 2004](https://www.sciencedaily.com/releases/2004/05/040506071505.htm); [Scripps news](https://scripps.ucsd.edu/news/directors-prize-awarded-marine-biology-graduate-student); [Donley et al. 2004 record](https://link.springer.com/article/10.1038/nature02435)
- **Thunniform swimmers (tunas, lamnids) confine body movement to the tail region; non-thunniform fish show more mid-body displacement.** This is an abstract-level search summary of Syme & Shadwick's work. The Shadwick et al. (2005) *American Scientist* review covers the same convergence (hydrodynamic body shape, warm muscle, force transmission to the tail). — [PMC3130444 (search summary)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3130444); [Shadwick et al. 2005, American Scientist](https://www.americanscientist.org/node/894)
- A secondary course summary says the mako's lateral motion spans 0.4 L to 0.8 L of the body, which places it in a tuna-like mode. The number is unverified against the original paper. — [UMass course page (secondary)](https://bcrc.bio.umass.edu/courses/fall2019/biol/biol312section1/content/animal-locomotion-study)
- **Red-muscle endothermy appears in four shark species in the Watanabe dataset:** salmon *Lamna ditropis*, porbeagle *L. nasus*, white *Carcharodon carcharias* and shortfin mako *Isurus oxyrinchus*. Broadnose sevengill, tiger, oceanic whitetip and blue sharks are ectothermic. — [Watanabe et al. 2015, PNAS](https://labs.eemb.ucsb.edu/caselle/jennifer/sites/labs.eemb.ucsb.edu.caselle.jennifer/files/pubs/79_watanabe-etal_2015_comparativeanalysis-animaltrackingdata-ecologicalsignificance-endothermicfishes.pdf)
- **Mode labels are a continuum.** Di Santo et al. 2021 studied 44 body-and-caudal-fin swimmers, mostly bony fish; the chain catshark *Scyliorhinus retifer* was in the dataset but left out of the multivariate analyses. The classic modes overlapped heavily. Median wavelengths fell from thunniform (1.14 L) to subcarangiform (0.93 L) to anguilliform (0.75 L), with large variation within and among species (SD around 20% of L in some). At 1 BL/s the four reference bony fishes had wavelengths of: eel 0.58 L, trout 1.00 L, mackerel 0.96 L, tuna 1.17 L. — [Di Santo et al. 2021, PNAS 118:e2113206118](https://sites.harvard.edu/glauder/files/2022/02/DiSanto.Goerig.etal_.megakinematics.ALL_.2021.pdf)
- **Benthic sharks** (carpet sharks and the like) have flattened, elongated bodies, rest most of the time and swim in brief, slow exploratory bouts. The small-spotted catshark *Scyliorhinus canicula* does not cruise, prefers short slow bouts, and has limited endurance for steady swimming. — [Berio, Morerod & Di Santo 2025, J Fish Biol (doi 10.1111/jfb.70043)](https://valentinadisanto.com/_files/ugd/2eb1ba_f808130c31ed45b3b0424e489afc30f1.pdf)
- **The epaulette shark *Hemiscyllium ocellatum*** uses three forms of locomotion: slow-to-medium walking, fast walking and swimming. Both pectoral and pelvic fins rotate about three axes and change shape a lot while walking. — [FAU news on Porter et al. 2022](https://www.fau.edu/newsdesk/articles/walking-shark-study); [SICB abstract](https://sicb.org/abstracts/three-dimensional-fin-kinematics-of-submerged-walking-in-the-epaulette-shark)

### Inferences
- (inference) The game roster splits into three groups for kinematics, based on the sources above:
  - **Lamnid/thunniform:** mako, white, salmon shark, porbeagle. Stiff front, motion concentrated in the rear third, near-symmetric lunate tail.
  - **Carcharhinid/sphyrnid subcarangiform:** blue, tiger, bull, blacktip, hammerheads. The lemon shark is in Thomson & Simanek's group 3 despite being a carcharhinid. Wavelength about 0.8–1.1 L, amplitude rising over the rear half.
  - **Benthic/elongate:** nurse, catsharks, bamboo, epaulette, zebra, leopard, wobbegong. Shorter wavelength, relatively larger amplitude for the speed, higher TBF at a given L/s. Angel sharks are a special case that also uses the pectoral fins.
- (inference) Whale and basking sharks are big pelagic filter feeders, but I found no body-wave data for either, so the sources do not settle which group they belong to.

### Gaps
- I found no published swimming kinematics (midlines, wavelengths, amplitudes) for frilled sharks, wobbegongs, zebra sharks, angel sharks (beyond the pectoral-fin statement), thresher steady swimming, blue sharks, tiger sharks, or the body wave of whale and basking sharks. The frilled shark's "eel-like" swimming could not be confirmed from any measured source.
- No per-segment midline data were retrievable for any lamnid. Donley et al. 2004 (*Nature*, paywalled) is the likely primary source for mako lateral-displacement profiles. The "0.4 L–0.8 L" figure above is secondary only.

## 2. Tail-beat frequency and amplitude: values at cruise and burst, scaling with speed and size, Strouhal numbers

### Takeaway
At routine speeds:
- 1–2 m sharks beat their tails at about 0.5–1.3 Hz.
- 3–8 m sharks beat at about 0.15–0.65 Hz.
- 16 cm juvenile catsharks beat at about 2–2.5 Hz.

TBF rises roughly linearly with speed. In wild 2 m makos, speed (m/s) is about 1.24·TBF + 0.20. Bursts reach about 3.3–3.7 Hz in large sharks and, for 1–2 s, up to about 6.5 Hz in a 2 m mako.

Peak-to-peak tail amplitude at cruise is about 0.16–0.24 L. Evidence on how amplitude changes with speed conflicts:
- In captive blacktip reef sharks it fell to about 0.06–0.08 L at 4 L/s.
- In a flume, juvenile hammerheads' amplitude fell with speed.
- In a pond, the same hammerheads held a constant amplitude.
- Wild blacktips increased amplitude slightly with speed.

Strouhal numbers cluster at 0.2–0.4; wild blacktips averaged 0.25.

### Cited Findings

#### Captive multi-species data (Webb & Keyes 1982)
Means ±2SE. The table is parsed from a scanned table. Porter et al. 2020 quote the bull (0.58 L/s, 0.78 Hz) and blacktip reef (0.80 L/s, 1.13 Hz) rows, which confirms the row order. Sizes: blacktip reef 0.97 m (N = 7 animals), bonnethead 0.93 ± 0.09 m (N = 5), leopard 0.98 ± 0.11 m (N = 5); nurse, lemon and bull about 2–2.5 m. N in the table is the number of swimming sequences. — [Webb & Keyes 1982](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1982/804/webb.pdf); [Porter et al. 2020](https://www.fau.edu/science/documents/prk20.pdf)

| Species (ranked elongate → fusiform) | U/L (L/s) | f (Hz) | A/L | S/L (L per beat) | N |
|---|---|---|---|---|---|
| Nurse | 0.34 ± 0.04 | 0.67 ± 0.14 | 0.21 ± 0.04 | 0.51 ± 0.08 | 12 |
| Leopard | 0.58 ± 0.15 | 1.12 ± 0.30 | 0.20 ± 0.04 | 0.55 ± 0.10 | 10 |
| Lemon | 0.47 ± 0.14 | 0.95 ± 0.26 | 0.18 ± 0.06 | 0.58 ± 0.09 | 6 |
| Bonnethead | 0.84 ± 0.11 | 1.25 ± 0.14 | 0.18 ± 0.02 | 0.64 ± 0.03 | 14 |
| Blacktip reef | 0.80 ± 0.10 | 1.13 ± 0.14 | 0.18 ± 0.02 | 0.72 ± 0.03 | 18 |
| Bull | 0.58 ± 0.09 | 0.78 ± 0.21 | 0.16 ± 0.03 | 0.74 ± 0.14 | 5 |

- **Only the blacktip reef shark covered a wide speed range**, up to 3.9 m/s (4 L/s). Its f rose linearly with speed, at a higher rate than in other fishes. A/L, λ/L and S/L all *fell* with speed. The fitted regressions, partly illegible in the scan, are:
  - A/L ≈ 0.20 − 0.03·(U/L)
  - S/L ≈ 0.77 − 0.06·(U/L)
  - λ/L ≈ 1.29 − 0.17·(U/L)

  Specific amplitudes ranged from 0.06 to 0.21 L across species and were lower in more fusiform sharks. More elongate species (nurse) had higher f at a given L/s than more fusiform ones (bull). — [Webb & Keyes 1982](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1982/804/webb.pdf)
- **Teleost comparison, as reviewed by Webb & Keyes (bony fish).** Tail trailing-edge amplitude tends to stay at about 0.2 L, and specific stride length is typically 0.6–0.8 L regardless of speed. TBF is usually the main or only variable that changes with speed. Sharks also modulated amplitude and wavelength, which led the authors to conclude that the shark propulsive system is more adaptable than that of bony fish. — [Webb & Keyes 1982](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1982/804/webb.pdf)
- **Method caveats.** The pools were only 0.3 m deep: an oval pool 9 × 5.5 m and a 2.5 × 1.2 m tank. Water was 24.5 °C, video was resolved to 1/60 s, and higher speeds were provoked with underwater concussions, visual or tactile stimuli. — [Webb & Keyes 1982](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1982/804/webb.pdf)

#### Wild blacktip sharks, *Carcharhinus limbatus* (Porter, Ruddy & Kajiura 2020)
- **Setup:** 80 individuals filmed by drone (4K, 60 fps, hovering at 25 m) off Singer Island, Florida, January to April 2018. Population mean length 171.75 ± 7.86 cm TL.
- **Means (± SD):** speed 0.75 ± 0.18 L/s (range 0.33–1.5); TBF 0.82 ± 0.24 Hz; stride 0.98 ± 0.30 L; tail peak-to-peak amplitude 0.24 ± 0.08 L; St 0.25 ± 0.01.
- **Trends:** TBF and amplitude both rose with speed, though weakly (R² = 0.157 and 0.059). Higher posterior body flexion went with lower TBF (R² = 0.6) and larger amplitude (R² = 0.472). — [Porter et al. 2020, Drones 4:78](https://www.fau.edu/science/documents/prk20.pdf)
- **Disagreement with captive data.** The authors note that the aquarium study (Webb & Keyes) found amplitude falling with speed, the opposite of their wild result. They attribute this either to tank constraints or to species differences. They also cite tagged sharks in the wild at 0.15–1.16 Hz, and captive sharks at 0.25–1.2 L/s. — [Porter et al. 2020](https://www.fau.edu/science/documents/prk20.pdf)

#### Hammerheads
- **Juvenile scalloped hammerheads, *Sphyrna lewini* (Lowe 1996):** in a 635 L flume, tail-beat amplitude fell as speed rose; in a seawater pond it stayed constant across speeds. Stride length = U/TBF. Porter notes that sharks in the flume spent more energy than those in the semi-natural pond. — [Lowe 1996, J Exp Biol 199:2605 (search summary)](https://cob.silverchair.com/jeb/article-pdf/199/12/2605/3392223/jexbio_199_12_2605.pdf); [Porter et al. 2020](https://www.fau.edu/science/documents/prk20.pdf)
- **Hoffmann et al. 2017, as summarized by Porter 2020:** scalloped hammerheads averaged 0.73 L/s with a 1.3 Hz tail beat; bonnetheads averaged 0.62 L/s with 1.05 Hz. — [Porter et al. 2020](https://www.fau.edu/science/documents/prk20.pdf)

#### Juvenile small-spotted catshark, *Scyliorhinus canicula* (Berio et al. 2025)
- **Setup:** 15.8 ± 0.8 cm sharks (n = 5) in a flow tank at 18 °C, filmed at 1000 fps. Each data point is one tail beat per shark per speed.
- **Results:** TBF stayed flat at 0.5–2 BL/s and rose roughly linearly above 2 BL/s. Tail amplitude and maximum body curvature showed no significant trend across speeds. St was in the 0.2–0.4 range at 1–2 BL/s.

| Speed (BL/s) | 0.5 | 0.75 | 1 | 1.25 | 1.5 | 1.75 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TBF (Hz) | 2.17 | 2.04 | 2.32 | 2.20 | 2.20 | 2.49 | 2.44 | 3.00 | 3.24 | 3.77 | 3.66 |
| Wave speed (BL/s) | 1.12 | 1.11 | 1.21 | 1.25 | 1.24 | 1.33 | 1.37 | 1.71 | 1.74 | 2.32 | 2.52 |
| "Fin effort" TBF×A (BL/s) | 0.44 | 0.41 | 0.37 | 0.41 | 0.44 | 0.48 | 0.46 | 0.50 | 0.57 | 0.63 | 0.57 |
| Body pitch angle (°) | 39.4 | 44.6 | 39.6 | 41.9 | 39.0 | 39.0 | 34.8 | 28.5 | 23.5 | 19.2 | 14.0 |

— [Berio et al. 2025](https://valentinadisanto.com/_files/ugd/2eb1ba_f808130c31ed45b3b0424e489afc30f1.pdf)

#### Large sharks tagged in the wild
- **Shortfin mako (Waller et al. 2023).** A female of 197 cm TL and a male of 199 cm TL, tagged in the Azores; speed was measured by propeller sensor and TBF by accelerometer.
  - Regression: speed (m/s) = 1.24·TBF + 0.20 (r² = 0.55).
  - Cruise: the female ran 0.73–1.08 m/s (mean 0.90 ± 0.07); the male was estimated at 0.85 ± 0.06 m/s. Mean TBF was 0.51 ± 0.16 Hz overall and 0.57 ± 0.08 Hz during powered swimming only. The male's powered TBF was 0.55 Hz on ascents, 0.50 Hz on descents and 0.47 Hz in horizontal swimming.
  - Burst: maximum 5.02 m/s at a TBF of 3.65 Hz. TBF stayed elevated for 14 s (mean speed 2.38 ± 1.70 m/s), and peak speed came within 9 s of the onset.
  - Maximum TBF recorded: 6.49 Hz (female) and 2.37 Hz (male), both in short 1–2 s spurts. — [Waller et al. 2023, J Fish Biol (doi 10.1111/jfb.15475)](https://plymsea.ac.uk/10003/1/Journal%20of%20Fish%20Biology%20-%202023%20-%20Waller%20-%20Direct%20measurement%20of%20cruising%20and%20burst%20swimming%20speeds%20of%20the%20shortfin%20mako.pdf)
- **Mako, separate study:** three tagged makos favoured tail beats around 0.6 Hz at about 0.5 m/s, a speed comparable to ectothermic sharks. Search summary only. — [First insights into shortfin mako fine-scale swimming (PMC10154923)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10154923/)
- **White shark.** A calibration for one shark gives speed (m/s) = 1.96·TBF + 0.28 (R² = 0.95). One predation event reached 3.3 Hz at an estimated 6.7 m/s. — [Watanabe et al. 2019, MEPS 621:221 supplement](https://www.int-res.com/articles/suppl/m621p221_supp1.pdf); [abstract](https://int-res.com/abstracts/meps/v621/p221-227)
- **Greenland shark *Somniosus microcephalus*.** Six tagged sharks in near-freezing water cruised at 0.34 m/s with a TBF of 0.15 Hz, the lowest values for their size of any fish species. Maximum speed was 0.74 m/s. Popular coverage puts one full tail beat at about 7 s. The Watanabe compilation lists body length as 2.98 m. — [Watanabe et al. 2012, JEMBE 426–427:5](https://scholar.uwindsor.ca/glierpub/385); [Live Science](https://www.livescience.com/21987-slowest-shark-greenland.html); [Watanabe et al. 2015 Table S1](https://labs.eemb.ucsb.edu/caselle/jennifer/sites/labs.eemb.ucsb.edu.caselle.jennifer/files/pubs/79_watanabe-etal_2015_comparativeanalysis-animaltrackingdata-ecologicalsignificance-endothermicfishes.pdf)
- **Whale shark *Rhincodon typus* (Meekan et al. 2015).** Two sharks of 7 m and 4 m. Median stroke frequency was 0.35–0.65 Hz, with a coefficient of variation of 33–41%. Stroke amplitude explained 78–91% of the variation in stroke frequency, so the two rise together. Active swimming speed away from the surface averaged 0.58–0.81 m/s. Absolute amplitude was not reported. — [Meekan et al. 2015, Front Mar Sci 2:64](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2015.00064/full)
- **Basking shark *Cetorhinus maximus* (Johnston et al. 2018).** During a breach, a logged 8 m male raised its TBF about sixfold, to about 1.2 Hz, and reached a vertical speed of about 4.9 m/s. Press accounts describe about 10 tail beats during the rise from 28 m depth and give the top speed as about 5.1 m/s. Search summary only. — [Johnston et al. 2018, Biol Lett (PMC6170759)](https://pmc.ncbi.nlm.nih.gov/articles/PMC6170759)
- **Tiger shark (Hawaii accelerometer study):** tail-beat frequency was higher when ascending than when descending. Search summary only. — [HIMB accelerometer project page](https://www.himb.hawaii.edu/ReefPredator/Accelerometer.html)
- **Routine speeds and Greenland TBF.** Routine speeds of many elasmobranchs are reported at around 1 L/s. Routine slow swimming in Greenland sharks uses TBF below 1 Hz (personal communication cited in the review). — [Lauder & Di Santo 2015](https://sites.harvard.edu/glauder/files/2022/03/Lauder.diSanto.2015.pdf)

#### Strouhal number
- **Shark values:**
  - Wild blacktips: St = 0.25 ± 0.01. Porter frames this against the 0.2–0.4 "optimal" band and against an optimal amplitude of about 20% of L calculated by Saadat et al. 2017. — [Porter et al. 2020](https://www.fau.edu/science/documents/prk20.pdf)
  - Catshark: 0.2–0.4 only at 1–2 BL/s. Berio et al. also cite blacktip reef and bonnethead sharks reaching optimal St at slower speeds, near 0.8 BL/s (Eloy 2012; Kajiura et al. 2022). — [Berio et al. 2025](https://valentinadisanto.com/_files/ugd/2eb1ba_f808130c31ed45b3b0424e489afc30f1.pdf)
- **Mostly bony fish, 44 species:** St 0.15–0.82, median 0.29 (IQR 0.24–0.35). — [Di Santo et al. 2021](https://sites.harvard.edu/glauder/files/2022/02/DiSanto.Goerig.etal_.megakinematics.ALL_.2021.pdf)

#### Body size
- **Cruising speed scales with body mass M (kg) as M^0.20:**
  - Fishes with red-muscle endothermy: U (m/s) = 0.70·M^0.20.
  - Fishes without it: U = 0.26·M^0.20.
  - At a given mass, endotherms cruise 2.7× faster. — [Watanabe et al. 2015](https://labs.eemb.ucsb.edu/caselle/jennifer/sites/labs.eemb.ucsb.edu.caselle.jennifer/files/pubs/79_watanabe-etal_2015_comparativeanalysis-animaltrackingdata-ecologicalsignificance-endothermicfishes.pdf)

### Inferences
- **(computed) Strouhal numbers from the Webb & Keyes table means**, St ≈ f·(A/L)/(U/L): nurse 0.41, leopard 0.39, lemon 0.36, bonnethead 0.27, blacktip reef 0.25, bull 0.22. These are approximate because a ratio of means is not a mean of ratios.
- **(computed) Blacktip reef shark (0.97 m), from the S/L regression**, using f = (U/L)/(S/L): about 0.7 Hz at 0.5 L/s, 1.4 Hz at 1 L/s, 3.1 Hz at 2 L/s and 7.3 Hz at 3.9 L/s. Over the same range A/L falls from about 0.19 to about 0.08. The paper describes f against U as linear, so these numbers only approximate its own fit.
- **(computed) Stride lengths from the tag data:**
  - Mako cruise: 0.90 m/s ÷ 0.57 Hz ≈ 1.6 m per beat ≈ 0.8 L.
  - Mako burst: 5.02 ÷ 3.65 ≈ 1.4 m ≈ 0.7 L.
  - Greenland: 0.34 ÷ 0.15 ≈ 2.3 m ≈ 0.76 L.
  - Basking baseline: about 1.2 Hz ÷ 6 ≈ 0.2 Hz, implied by the "sixfold" increase.
- **(inference) Rough size trend at routine speed**, compiled from the rows above:

  | Length | Example | TBF (Hz) |
  |---|---|---|
  | 0.16 m | juvenile catshark | ~2.2 |
  | ~1 m | captive leopard, bonnethead, blacktip reef | 1.1–1.25 |
  | ~1.7 m | wild blacktip | 0.8 |
  | 2–2.5 m | captive nurse, lemon, bull | 0.67–0.95 |
  | ~2 m | wild mako | ~0.5–0.6 |
  | ~3 m | Greenland shark (at about 2 °C) | 0.15 |
  | 4–7 m | whale shark | 0.35–0.65 |
  | 8 m | basking shark | ~0.2 |

  Smaller sharks beat faster. Temperature, captivity and relative speed confound the trend, and I found no shark-specific TBF–length equation.
- **(inference) A model that fits the shark data:** f = (U/L)/(S/L), with S/L about 0.5–0.75 L per beat in captive sharks and about 0.8–1.0 in wild blacktips and makos. Peak-to-peak A ≈ 0.16–0.24 L at cruise gives St = A/S ≈ 0.2–0.4, which agrees with the measured Strouhal numbers.
- (inference) The Watanabe exponent (U ∝ M^0.20, while L ∝ M^1/3) implies that relative speed U/L falls roughly as M^−0.13. Bigger sharks cruise at fewer body lengths per second, which matches the table in section 5.

### Gaps
- No direct cruise TBF or amplitude was retrieved for white, tiger, blue, bull or lemon sharks in the wild, and no white-shark body sizes for the MEPS calibration.
- Absolute tail amplitude is missing for whale, basking and mako sharks; no tagging study reports it.
- Lowe (1996) critical swimming speed (Ucrit) and his TBF–speed regression could not be retrieved; the PDF returned HTTP 403.
- The Webb & Keyes regression slopes are partly illegible in the scanned PDF, so treat them as approximate.

## 3. The body wave: wavelength, wave speed and slip, the amplitude envelope and head yaw, and the standard models

### Takeaway
- **Wavelength:** at routine speeds sharks carry about 0.8–1.1 L of wavelength (0.77–1.07 L across the three species measured; about 1.15 L for blacktip reef sharks at 0.8 L/s), shortening with speed in blacktip reef sharks. Derived values for juvenile catsharks are about 0.5–0.7 L.
- **Amplitude envelope:** smallest about 0.2 L behind the snout; rises fastest over 0.5–0.7 L, an S-shaped envelope rather than the steepening quadratic of fusiform bony fish; largest at the tail tip.
- **Head yaw:** the head yaws a lot. In wild blacktips the snout's peak-to-peak excursion is about half the tail's (0.13 vs 0.26 L), at about 1.5 times the tail-beat frequency. Researchers call this a "double oscillating system", also seen in hammerheads.
- **Models:** the standard fish models are quadratic envelopes times a travelling sine. The published coefficients come from bony fishes (saithe, eel, and a 44-species fit); I found none fitted to sharks.

### Cited Findings
- **The travelling wave.** The body bends into a wave that travels backward faster than the swimming speed, with amplitude increasing toward the tail and largest at the tip of the caudal fin. Wave speed was measured from the backward displacement of wave crests, and λ/L = V/(L·f). — [Webb & Keyes 1982](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1982/804/webb.pdf)
- **Wavelength in sharks.** Wavelengths were measured accurately only for the three smaller species (leopard, bonnethead, blacktip reef): 0.77–1.07 L, longer in more fusiform species. In blacktip reef sharks λ/L fell with speed (≈1.29 − 0.17·U/L); in teleosts wavelength is usually independent of speed. Table 1 gives 0.77 ± 0.14 L for the leopard shark plus two other means, 0.91 ± 0.06 and 1.07 ± 0.09 L, whose row assignment is ambiguous in the scan. — [Webb & Keyes 1982](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1982/804/webb.pdf)
- **The shark amplitude envelope.**
  - Both amplitude and its rate of change are smallest at about 0.2 L from the nose. Ahead of that point amplitude rises toward the nose because the head yaws.
  - The fastest increase is at 0.5–0.7 L, slowing farther back. Teleosts instead show either an early rise (eel) or an increase sustained over the whole caudal region (fusiform teleosts).
  - Amplitude starts to grow near the trailing edge of the first dorsal fin. — [Webb & Keyes 1982](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1982/804/webb.pdf)
- **Head yaw and the "double oscillation" in wild blacktips.** Five landmarks were tracked: snout, first-dorsal origin, first-dorsal insertion, caudal peduncle, upper-lobe tail tip.
  - Peak-to-peak amplitude was 0.13 ± 0.03 L at the snout and 0.26 ± 0.08 L at the tail tip.
  - The snout yawed at 1.23 ± 0.37 Hz against a TBF of 0.82 ± 0.24 Hz.
  - Maximum flexion (angular displacement from the midline) was 8.28 ± 1.74° for the front segment (snout to first dorsal) and 12.21 ± 3.13° for the rear segment (first dorsal to tail tip). The front segment flexed faster, 1.35 ± 0.33 Hz against 0.90 ± 0.24 Hz.
  - Head and tail wave peaks were offset by 0.20 ± 0.15 L, sometimes in phase and sometimes out of phase.
  - Head yaw had also been seen in hammerheads and carcharhinids and can be decoupled from TBF. The authors link the double oscillation to sensory sampling. — [Porter et al. 2020](https://www.fau.edu/science/documents/prk20.pdf)
- **Hammerheads (Hoffmann, Warren & Porter 2017, J Exp Biol 220:3336).** In both bonnethead and scalloped hammerhead the front of the body oscillates at a higher frequency than any other region. The bonnethead, with a dorsoventrally flattened front trunk, bends with larger amplitude than the scalloped hammerhead, whose front trunk is laterally flattened. — [search summary of the abstract](https://www.sciencedaily.com/releases/2017/10/171010105642.htm); [FAU news](https://www.fau.edu/newsdesk/articles/hammerhead-study.php); [Porter et al. 2020](https://www.fau.edu/science/documents/prk20.pdf)
- **Catshark.**
  - Wavelength did not differ significantly across speeds of 0.5–6 BL/s.
  - The location of maximum body curvature varied widely at 0.5–2 BL/s but was confined to the very tip of the tail at 3 BL/s and faster.
  - Wave speed rose in steps, from 1.1 BL/s at low speeds to 2.5 BL/s at 6 BL/s (table in section 2). — [Berio et al. 2025](https://valentinadisanto.com/_files/ugd/2eb1ba_f808130c31ed45b3b0424e489afc30f1.pdf)
- **The Porter "slippage ratio" is not comparable.** Its reported 0.99 ± 0.001 uses a wave speed built from the shark's speed plus the tail's lateral speed (0.5·f·A), not the backward speed of the body wave. — [Porter et al. 2020](https://www.fau.edu/science/documents/prk20.pdf)
- **Dorsal–caudal fin interaction (Lighthill 1970, 1975, as applied by Webb & Keyes).** The phase lag between the vortex sheet shed by the first dorsal fin and the leading edge of the caudal fin was about 0.5π. The fin separation (a2 − a1)/L was 0.48, 0.50 and 0.47 for leopard, bonnethead and blacktip reef. This matches Lighthill's requirement for a fin interaction that raises thrust and efficiency. The vortex sheet moves at U while the body wave moves backward at V > U. — [Webb & Keyes 1982](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1982/804/webb.pdf)
- **Cross-species envelope (44 species, mostly bony fish).**
  - Peak-to-peak amplitude grows non-linearly from head (median 0.03 L, IQR 0.02–0.05) to tail (median 0.18 L, IQR 0.15–0.21). It rises much more slowly in the front third and rapidly behind mid-body, and peaks at the tail from 90% of L onward.
  - 90% of individuals fit a second-degree polynomial with R² > 0.9.
  - **The global fit is y = 0.05 − 0.13x + 0.28x²**, where y is peak-to-peak amplitude in L and x is position in L (R² = 0.59). The linear and quadratic coefficients are strongly anti-correlated (r = −0.89).
  - Phase rises linearly from head to tail in most species. Tunas lag less near the tail, a sign that the wave speed changes there.
  - Curvature has a local minimum at 20–25% of L (median 0.88 BL⁻¹, IQR 0.34–2.09) and peaks behind the caudal peduncle (median 3.53 BL⁻¹, IQR 2.22–5.12).
  - Among the four reference species, the tuna had the largest head amplitude and head-to-tail amplitude ratio. — [Di Santo et al. 2021](https://sites.harvard.edu/glauder/files/2022/02/DiSanto.Goerig.etal_.megakinematics.ALL_.2021.pdf)
- **Standard prescribed-kinematics model used in CFD and robotics (bony-fish data):**
  - Lateral displacement: h(x,t) = a0·A(x)·sin(2π(x/λ − f·t + φ)) + B(x,t), with A(1) = 1 and x in body lengths. B(x,t) = (a_r + b_r·x)·sin(2π(f·t + φ_r)) is an optional recoil term.
  - **Carangiform gait, from steadily swimming saithe (Videler & Hess 1984; Videler 1993):** a0 = 0.1, A(x) = 1 − 0.825(x − 1) + 1.625(x² − 1), λ = 1, B = 0. Borazjani & Sotiropoulos (2008) and Dong & Lu (2007) used it.
  - **Anguilliform gait, from American eels (Tytell & Lauder 2004):** a0 = 0.1, A(x) = 1 + 0.323(x − 1) + 0.310(x² − 1), with λ = 1 as written in that paper.
  - Peak-to-peak trailing-edge amplitude is twice the envelope value at the tail, so a0 = 0.1 means 0.2 L peak to peak. — [Maertens, Gao & Triantafyllou (arXiv 1604.01065)](https://arxiv.org/pdf/1604.01065)

### Inferences
- **(computed) The models expanded as plain polynomials** (half-amplitude, in L, x from the snout):
  - Saithe carangiform: a(x) = 0.02 − 0.0825x + 0.1625x². Minimum 0.0095 L at x ≈ 0.25; tail 0.10 L.
  - Eel anguilliform: a(x) = 0.0367 + 0.0323x + 0.031x². Rises steadily from the head to 0.10 L at the tail.
  - Di Santo global fit, halved to a half-amplitude: a(x) = 0.025 − 0.065x + 0.14x². Minimum 0.017 L at x ≈ 0.23; tail 0.10 L.
- **(computed) Envelope weights normalized to tail = 1.00**, read at every tenth of body length:

  | x (fraction of L from snout) | 0.0 | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 |
  |---|---|---|---|---|---|---|---|---|---|---|---|
  | Di Santo global (44 spp.) | 0.25 | 0.20 | 0.18 | 0.18 | 0.21 | 0.28 | 0.36 | 0.48 | 0.63 | 0.80 | 1.00 |
  | Saithe carangiform | 0.20 | 0.13 | 0.10 | 0.10 | 0.13 | 0.19 | 0.29 | 0.42 | 0.58 | 0.77 | 1.00 |
  | Eel anguilliform | 0.37 | 0.40 | 0.44 | 0.49 | 0.55 | 0.61 | 0.67 | 0.75 | 0.82 | 0.91 | 1.00 |

  For sharks, Webb & Keyes describe the same minimum near 0.2 L but the steepest rise at 0.5–0.7 L, slowing toward the tip. A shark curve would therefore sit above the quadratic rows at 0.5–0.8 L and rise less steeply over the last 0.2 L. The wild-blacktip snout-to-tail ratio of about 0.5 (0.13/0.26) is about twice the head weight of the bony-fish fits, 0.20–0.25.
- **(computed) Slip ratio U/V = (S/L)/(λ/L):**
  - Leopard shark at routine speed: 0.55/0.77 ≈ 0.71.
  - Blacktip reef, from the regressions: about 0.62 at 0.5 L/s, 0.63 at 1 L/s, 0.68 at 2 L/s and 0.85 at 3.9 L/s.
  - Shark slip therefore runs about 0.6–0.7 at routine speed and rises toward about 0.85 at burst. The wave is always faster than the body.
- **(computed) Catshark wavelength λ = V/f** is about 0.52 L at 1 BL/s and 0.69 L at 6 BL/s, which is eel-like, with about 1.5–2 waves on the body. **Oddity:** the reported wave speeds fall below the flow speed from about 1.25 BL/s upward, giving U/V > 1. That contradicts the general finding above that the wave runs faster than the body. Possible causes are the honeycomb ramp and bottom effects, or a different measurement frame; the paper does not discuss it.
- **(inference) Mapping onto a 7-bone spine.**
  - Phase: a linear phase lag of Δφ = 2π·Δx/λ per bone matches the measured linear phase growth, using λ ≈ 0.8–1.1 L for carcharhinids and hammerheads and about 0.5–0.8 L for benthic sharks. The bony-fish thunniform median is about 1.15 L; for a lamnid this is only a proxy.
  - Amplitude: take the weights from the table above at each bone's x.
  - Head motion: the "double oscillation" could be shown by adding a small snout yaw at about 1.5× the tail-beat frequency, with peak-to-peak amplitude about half the tail's (wild blacktip values).

### Gaps
- No lamnid wavelength, envelope or head-yaw values were found. The Di Santo result that tunas have high head amplitude is bony-fish evidence only.
- Head yaw in degrees was not found for any shark. The closest measure is the 8.3° front-segment flexion angle in wild blacktips.
- The primary numbers of Donley & Shadwick 2003 (leopard-shark wave speed and red-muscle strain) and of Hoffmann et al. 2017 (per-region amplitudes and frequencies) were not retrieved.
- The formulas of Lighthill's elongated-body theory (thrust, Froude efficiency against slip) were not retrieved from a primary source in this pass.

## 4. Body and fin stiffness: where bending happens, the heterocercal tail, and caudal fin flex

### Takeaway
- **Front body:** in sharks it moves little. The amplitude minimum is about 0.2 L back, and bending grows from around the first dorsal fin back. Peak curvature sits at or behind the caudal peduncle; in fast catsharks it is confined to the tail tip.
- **Lamnids:** they keep red muscle deep inside and confine motion to the tail.
- **Fins:** shark fins, stiffened by ceratotrichia (the horny fin rods), cannot change depth or curve much, unlike teleost fin rays.
- **Heterocercal tail:** in leopard sharks it makes lift. Its wake jet points backward and down, so the reaction force acts above the centre of mass. The body is tilted nose-up (about 10° or more at slow speed) to balance the torque.
- **Tail stiffness:** lamnid lunate tails are stiffer than carcharhinid heterocercal tails. Thresher and sand tiger dorsal lobes are more flexible. Sharks can stiffen the tail actively with the radialis muscle.

### Cited Findings
- **Fins.** Shark fins are built on cartilaginous ceratotrichia that cannot be moved one by one, so they cannot change fin depth much while swimming. Teleosts can vary caudal-fin depth with speed. — [Webb & Keyes 1982](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1982/804/webb.pdf)
- **Fin flexibility and control.** Elasmobranch fins, with their rod-like rays, appear less flexible than teleost fins and capable of less curvature and range of motion. Median and paired fins are actively controlled by intrinsic muscles and balance pitch, roll and yaw torques. Dorsal fins can also add thrust (Maia & Wilga 2013). — [Lauder & Di Santo 2015](https://sites.harvard.edu/glauder/files/2022/03/Lauder.diSanto.2015.pdf)
- **The heterocercal tail's motion is complex and three-dimensional.** Ferry & Lauder (1996) analysed the leopard-shark tail in 3D and supported the classical model: the tail surface's orientation during side-to-side motion makes lift, which would pitch the head down about the centre of mass. Wilga & Lauder (2002, 2004) found a backward-and-downward momentum jet whose reaction force acts above the centre of mass. Flammang et al. (2011) imaged the wake in 3D and found a dual-ring vortex structure, confirming the force direction. The review's figure shows the heterocercal tail changing shape through each beat in bonnethead and spiny dogfish. — [Lauder & Di Santo 2015](https://sites.harvard.edu/glauder/files/2022/03/Lauder.diSanto.2015.pdf)
- **Force balance and body angle.** In steady horizontal swimming the body is tilted to the flow and makes lift. Head, body and tail lift balance weight, and opposing torques cancel within each tail beat.
  - Pectoral fins are held at near-zero lift in steady swimming and change their angle of attack to start pitching manoeuvres.
  - In leopard sharks the tail-jet angle does not depend on body angle. In bamboo sharks *Chiloscyllium punctatum* the jet becomes more horizontal as body angle rises at slow speed.
  - Body angle is about 10° or more at 0.5 L/s and nearly horizontal at 2.0 L/s.
  - Caveat: these data come from small laboratory sharks. — [Lauder & Di Santo 2015](https://sites.harvard.edu/glauder/files/2022/03/Lauder.diSanto.2015.pdf)
- **Catshark pitch.** Juvenile catsharks pitched nose-up 39–45° at 0.5–1.5 BL/s, falling to 14° at 6 BL/s (table in section 2). — [Berio et al. 2025](https://valentinadisanto.com/_files/ugd/2eb1ba_f808130c31ed45b3b0424e489afc30f1.pdf)
- **Flapping-panel models.** Flexible plastic panels with a heterocercal (angled) trailing edge self-propelled about 7% faster than panels of the same area with a vertical edge, at a slightly higher cost of transport. Real sharks may also stiffen the tail actively with intrinsic radialis muscle fibres and with changes in internal pressure (Flammang 2010). — [Lauder & Di Santo 2015](https://sites.harvard.edu/glauder/files/2022/03/Lauder.diSanto.2015.pdf)
- **Caudal fin stiffness (Crofts, Shehata & Flammang 2019).**
  - Sample: 23 specimens from 10 species: white, shortfin mako, porbeagle, common thresher, sand tiger, spinner, silky, dusky, sandbar and blue.
  - Lunate (lamnid) tails were overall less flexible than heterocercal tails, with greater flexural stiffness. Lamnids changed flexibility at a fairly constant rate along the tail.
  - Thresher and sand tiger had noticeably more flexible dorsal lobes.
  - In every dorsal lobe measured, flexibility fell from the caudal peduncle toward the lobe tip. Ventral lobes were most flexible at their base.
  - Dorsal-lobe stiffness followed the second moment of area of the cross-section. Ventral-lobe stiffness did not; it depended on tissue composition, the ratio of connective tissue to ceratotrichia.
  - The thresher's leading-edge ceratotrichia form three distinct compartments, likened to suspension-bridge cables that bear tension during tail slaps. Its neural spines are a mosaic of small elements rather than single rods.
  - In blue sharks and porbeagles the ceratotrichia overlap the neural spines more, which, together with the radialis attachment, may stiffen the tail during active swimming. — [Crofts et al. 2019, Integr Org Biol (PMC7671117)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7671117/)
- **Where bending happens.**
  - Wild blacktips: rear-body flexion was 33% greater than front-body flexion (12.21° against 8.28°). The authors note that shark bodies can act as springs or brakes depending on load, which other studies have shown. — [Porter et al. 2020](https://www.fau.edu/science/documents/prk20.pdf)
  - Catshark: maximum curvature moved to the tail tip at 3 BL/s and above. — [Berio et al. 2025](https://valentinadisanto.com/_files/ugd/2eb1ba_f808130c31ed45b3b0424e489afc30f1.pdf)
  - Across fishes (bony-fish dominated): curvature is lowest at 20–25% of L and highest behind the peduncle. — [Di Santo et al. 2021](https://sites.harvard.edu/glauder/files/2022/02/DiSanto.Goerig.etal_.megakinematics.ALL_.2021.pdf)
- **Trunk shape.** Hammerhead bending amplitude differed with the cross-sectional shape of the front trunk: dorsoventrally flattened (bonnethead) bent more than laterally flattened (scalloped). — [search summary of Hoffmann et al. 2017](https://www.sciencedaily.com/releases/2017/10/171010105642.htm)
- **Muscle use by speed.** In the dogfish *Scyliorhinus canicula*, red aerobic fibres power slow swimming and the larger white fibres power fast swimming and unsteady moves (Bone 1966). In leopard sharks, red-muscle activation is consistent along the body at slow to moderate speeds and gives positive power along the whole length (Donley & Shadwick 2003). In lamnids the red muscle is internal and medial (and warm). — [Lauder & Di Santo 2015](https://sites.harvard.edu/glauder/files/2022/03/Lauder.diSanto.2015.pdf)

### Inferences
- (inference) For a stiffness-weighted 7-bone spine:
  - **Carcharhinids:** keep the front 0.2 L nearly rigid; this is the pivot or node. Let bending build from about the first dorsal fin, near 0.4–0.5 L, and put the largest bend angles at the peduncle and tail.
  - **Lamnids:** shift even more of the bending to the peduncle and tail. Treat the lunate caudal fin as a stiffer plate.
  - **Heterocercal tails (carcharhinids, benthic):** allow more lobe flex.
  - **Thresher:** the tail lobe needs its own long, flexible chain.
- (inference) The nose-up body angle at slow speed, which goes level as speed rises, can be animated. The magnitude in adults is uncertain: about 10° in a lab leopard shark at 0.5 L/s, and up to about 40° in juvenile catsharks struggling in a flow tank.

### Gaps
- No measured tail-lobe bend angles or phase lag between the peduncle and the tail tip were retrieved. Ferry & Lauder 1996 and Wilga & Lauder 2002 likely have them, as tail-surface angles and jet angles in degrees. The review gives no numeric jet angles.
- No region-by-region body bending stiffness (EI) values were found. Crofts et al. report caudal-fin EI only in figures.
- I found no direct description of the order in which the dorsal and ventral lobes lead or trail during a tail beat.

## 5. Typical speeds in body lengths per second, and gliding or burst-and-coast swimming

### Takeaway
Wild cruising is slow in relative terms: about 0.1–0.6 L/s for 2–6 m sharks, about 0.4–0.8 L/s for 1–2 m sharks, and higher only for small or endothermic sharks, such as about 1.7 L/s for a juvenile mako. Measured bursts are about 2.5–4 L/s in 1–2 m sharks (5.0 m/s in a 2 m mako; 3.9 m/s in a 1 m blacktip reef shark provoked in a pool). Large sharks reach about 5–7 m/s in hunts and breaches. Sharks are negatively buoyant and glide mainly when descending. Whale sharks glide for about half of each descent, makos glide 6.5% of the time (more after hard activity), and white sharks glide on descents. Gliding in level swimming, as a burst-and-coast pattern, is not described.

### Cited Findings
- **Wild cruising speeds** compiled in Watanabe et al. 2015, Table S1 (length, mass, speed, method). L/s values are computed:

  | Species | Length | Mass | Speed | L/s | Method |
  |---|---|---|---|---|---|
  | Broadnose sevengill | 2.13 m | 50 kg | 0.48 m/s | 0.23 | acoustic tracking |
  | Greenland | 2.98 m | 263 kg | 0.34 m/s | 0.11 | speed sensor |
  | Salmon (endotherm) | 2.15 m | 155 kg | 1.09 m/s | 0.51 | speed sensor |
  | White (endotherm) | 3.60 m | 428 kg | 2.25 m/s | 0.63 | acoustic tracking |
  | Shortfin mako (endotherm, juvenile) | 1.10 m | 16 kg | 1.86 m/s | 1.69 | 3D acoustic tracking |
  | Basking | 4.00 m | 400 kg | 1.08 m/s | 0.27 | from a boat |
  | Whale | 6.00 m | 2200 kg | 0.85 m/s | 0.14 | from pitch data |
  | Leopard | 1.19 m | 7.7 kg | 0.34 m/s | 0.29 | |
  | Gummy | 0.88 m | 2.3 kg | 0.33 m/s | 0.38 | |
  | Tiger | 3.57 m | 266 kg | 0.69 m/s | 0.19 | speed sensor |
  | Scalloped hammerhead (juvenile) | 0.57 m | 0.76 kg | 0.46 m/s | 0.81 | from TBF |
  | Blacktip reef | 1.20 m | 11.9 kg | 0.52 m/s | 0.43 | |
  | Grey reef | 1.57 m | 26.1 kg | 0.59 m/s | 0.38 | |
  | Lemon | 1.71 m | 27 kg | 0.63 m/s | 0.37 | |
  | Sandbar | 0.83 m | 5.2 kg | 0.42 m/s | 0.51 | |
  | Oceanic whitetip | 2.09 m | 97 kg | 0.71 m/s | 0.34 | |
  | Blue | 2.52 m | 105 kg | 0.44 m/s | 0.17 | speed sensor |

  — [Watanabe et al. 2015](https://labs.eemb.ucsb.edu/caselle/jennifer/sites/labs.eemb.ucsb.edu.caselle.jennifer/files/pubs/79_watanabe-etal_2015_comparativeanalysis-animaltrackingdata-ecologicalsignificance-endothermicfishes.pdf)
- **Disagreement on white-shark speed.** The 2.25 m/s above conflicts with Watanabe et al. 2019 (JEB), who found white sharks' modal swim speeds below the speeds that would minimise cost of transport (1.3–1.9 m/s), which they compare to a "sit-and-wait" strategy. — [Watanabe et al. 2019, J Exp Biol 222:jeb185603 (search summary)](https://cob.silverchair.com/jeb/article-pdf/222/4/jeb185603/1919599/jeb185603.pdf)
- **Wild blacktips:** 0.75 ± 0.18 L/s, range 0.33–1.5 L/s. Captive studies range 0.25–1.2 L/s. — [Porter et al. 2020](https://www.fau.edu/science/documents/prk20.pdf)
- **Captive routine means:** 0.34–0.84 L/s (table in section 2). Sharks were hard to induce to swim over a wide speed range and did not swim at very low speeds. Blacktip reef sharks reached 3.9 m/s (4 L/s) when provoked. — [Webb & Keyes 1982](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1982/804/webb.pdf)
- **Catshark.** Voluntary speeds are usually below 0.54 BL/s, median 0.38 (West et al. 2023, as cited). In the flow tank juveniles swam steadily from 0.5 to 6 BL/s. At 0.5–0.75 BL/s they struggled to hold position and kept trying to rest on the bottom. — [Berio et al. 2025](https://valentinadisanto.com/_files/ugd/2eb1ba_f808130c31ed45b3b0424e489afc30f1.pdf)
- **Measured burst speeds.**
  - Mako: 5.02 m/s at 197 cm TL. Earlier claims of mako bursts up to about 35 km/h (given as 9.8 m/s) were estimates, not measurements. — [Waller et al. 2023](https://plymsea.ac.uk/10003/1/Journal%20of%20Fish%20Biology%20-%202023%20-%20Waller%20-%20Direct%20measurement%20of%20cruising%20and%20burst%20swimming%20speeds%20of%20the%20shortfin%20mako.pdf)
  - White shark: about 6.7 m/s, estimated during predation. — [Watanabe et al. 2019 MEPS supplement](https://www.int-res.com/articles/suppl/m621p221_supp1.pdf)
  - Basking shark: about 4.9 m/s vertically while breaching, at 8 m. — [Johnston et al. 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6170759)
  - Greenland shark: maximum 0.74 m/s. — [Watanabe et al. 2012](https://scholar.uwindsor.ca/glierpub/385)
- **Mako gliding.** 316 glides (TBF = 0) totalled 4,171 s, 6.5% of track time; the longest lasted 201 s and 414 s. Glides were more common in descents and after high activity, which suggests recovery. The 5 m/s burst was followed by a climb, rapid turns and a steep descent, then a 64 s glide. Mean roll stayed level (< 0.5°). The steepest pitches outside the initial post-release dive were −25.3° and −38.3°, nose down. — [Waller et al. 2023](https://plymsea.ac.uk/10003/1/Journal%20of%20Fish%20Biology%20-%202023%20-%20Waller%20-%20Direct%20measurement%20of%20cruising%20and%20burst%20swimming%20speeds%20of%20the%20shortfin%20mako.pdf)
- **Whale shark gliding.**
  - A glide was defined as no stroking for more than three tail beats: 4.8 s for the 7 m shark and 10 s for the 4 m shark.
  - Median glide 5–20 s, mean 8.1–24.6 s.
  - Gliding took 10.6–17.6% of time below 5 m and 46–60% of each descent.
  - Descents were shallower, longer (by 34–49%) and 8–49% faster than ascents.
  - Modelled descent cost was 29–49% of horizontal swimming cost; ascents cost 1.5–1.9 times as much. — [Meekan et al. 2015](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2015.00064/full)
- **Whale shark dive styles (Gleiss et al.).** Whale sharks used shallow ascents that minimise the cost of horizontal travel and steeper ascents for vertical travel. Tail effort rose with ascent steepness, and they glided unpowered on descents because they are negatively buoyant. — [ScienceDaily on Gleiss et al.](https://www.sciencedaily.com/releases/2010/11/101124214717.htm)
- **White shark gliding.** All but one white shark glided unpowered during descents, which made deep dives (> 50 m) 29% cheaper than surface swimming. — [Watanabe et al. 2019 JEB (search summary)](https://cob.silverchair.com/jeb/article-pdf/222/4/jeb185603/1919599/jeb185603.pdf)
- **Tiger shark gliding.** Hawaiian tiger sharks glided only occasionally and briefly on descents (< 3% of descent time). — [HIMB accelerometer project (search summary)](https://www.himb.hawaii.edu/ReefPredator/Accelerometer.html)
- **Buoyancy.** Sharks are often negatively buoyant, which makes continuous forward motion important when they swim off the bottom. — [Webb & Keyes 1982](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1982/804/webb.pdf) Elasmobranchs lack a swimbladder, so controlling pitch matters. — [Lauder & Di Santo 2015](https://sites.harvard.edu/glauder/files/2022/03/Lauder.diSanto.2015.pdf)

### Inferences
- **(inference) Speed tiers for a game, from the data above:**
  - Slow cruise: about 0.1–0.3 L/s for big sharks (whale, basking, tiger, blue, Greenland).
  - Normal cruise: about 0.3–0.8 L/s for 1–2 m carcharhinids and hammerheads; about 0.5–1.7 L/s for lamnids.
  - Burst: about 2.5–4 L/s for 1–2 m sharks. For 4–8 m sharks, measured bursts are about 5–7 m/s in absolute terms, which is only about 1 L/s or less.
- (inference) Real shark "gliding" is mostly tail-still descent, nose-down at roughly 10–40°, including after bursts (mako). For level swimming the sources show continuous tail beats, not a burst-and-coast rhythm.

### Gaps
- I found no source describing body shape during a glide (straight body versus residual undulation, fin positions).
- No Ucrit (sustained-speed) values for sharks were retrieved.
- No measured bursts were found for blue, tiger, bull or lemon sharks, or for hammerheads.
- A level burst-and-coast pattern like that of some bony fish was not documented for sharks in these sources.

## 6. Species-specific swimming styles worth showing

### Takeaway
The most distinctive measured styles:
- **Mako:** stiff, tail-driven cruise at about 0.5–0.6 Hz with very level roll; bursts to 5 m/s at 3.65 Hz, then a long glide.
- **White shark:** slow cruising with descent glides, punctuated by bursts of about 3.3 Hz and about 6.7 m/s while hunting.
- **Hammerheads:** strong, fast head yaw (the "double oscillation"); the great hammerhead swims rolled 50–75° on its side.
- **Thresher:** overhead tail slaps at about 13–14 m/s on average.
- **Whale and basking sharks:** slow sweeps (about 0.2–0.65 Hz) with long descent glides.
- **Greenland shark:** extremely slow beats, about 7 s each.
- **Benthic sharks** (nurse, catshark, epaulette): eel-like, high-frequency, large-amplitude swimming, and for the epaulette, walking.

### Cited Findings
- **Shortfin mako.**
  - About 2 m sharks cruised at 0.85–0.90 m/s with powered TBF of about 0.5–0.57 Hz and level roll (< 0.5°).
  - Bursts reached 5.02 m/s at 3.65 Hz and up to 6.49 Hz for 1–2 s, followed by long glides. — [Waller et al. 2023](https://plymsea.ac.uk/10003/1/Journal%20of%20Fish%20Biology%20-%202023%20-%20Waller%20-%20Direct%20measurement%20of%20cruising%20and%20burst%20swimming%20speeds%20of%20the%20shortfin%20mako.pdf)
  - Makos have the lamnid lunate, nearly symmetrical tail. — [Lauder & Di Santo 2015](https://sites.harvard.edu/glauder/files/2022/03/Lauder.diSanto.2015.pdf)
  - Lamnid tails are stiffer than heterocercal tails. — [Crofts et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC7671117/)
- **White shark.**
  - Slow modal cruising with unpowered descent glides. — [Watanabe et al. 2019 JEB](https://cob.silverchair.com/jeb/article-pdf/222/4/jeb185603/1919599/jeb185603.pdf)
  - Hunting bursts of about 3.3 Hz and an estimated 6.7 m/s. — [Watanabe et al. 2019 MEPS](https://www.int-res.com/articles/suppl/m621p221_supp1.pdf)
  - White sharks also breach. Semmens et al. 2019 used biologging to study the dynamics leading up to a breach; I could not retrieve the details. — [Semmens et al. 2019 record](https://researchonline.jcu.edu.au/61784/)
- **Hammerheads.**
  - Bonnethead and scalloped hammerhead show the "double oscillation": the front body oscillates at higher frequency and smaller amplitude than the rear. The bonnethead bends with larger amplitude than the scalloped hammerhead. — [Porter et al. 2020](https://www.fau.edu/science/documents/prk20.pdf); [search summary of Hoffmann et al. 2017](https://www.sciencedaily.com/releases/2017/10/171010105642.htm)
  - The study's press release links the separate head motion to covering more ground for electroreception and smell. — [FAU news](https://www.fau.edu/newsdesk/articles/hammerhead-study.php)
- **Great hammerhead *Sphyrna mokarran*.**
  - Tagged wild sharks spent up to 90% of their time swimming rolled 50–75° onto one side. One shark tagged in Belize ranged 30–80°, and swam more upright by day than at night.
  - Rolled, the tall dorsal fin, which is longer than the pectorals, acts as the lift surface.
  - Wind-tunnel tests on a model showed that rolling cuts drag and cost of transport by about 10% against upright swimming. The press release gives the lowest-drag range as 50–70°. — [Payne et al. 2016, Nat Commun 7:12289 (PMC4963531)](https://pmc.ncbi.nlm.nih.gov/articles/PMC4963531); [JCU press release](https://www.jcu.edu.au/news/releases/2016/august/hammerhead-sharks-use-side-stroke)
- **Thresher sharks (*Alopias pelagicus*, Pescador Island, Philippines; Oliver et al. 2013, PLoS ONE).**
  - 25 hunting events were recorded in 61 underwater videos.
  - Each strike starts by adducting (pulling in) the pectoral fins, which pitches the shark so its rear lifts and its approach slows. The shark then slaps overhead with its tail.
  - Some slaps produced cavitation bubbles behind the tail tip, and about one strike in three succeeded.
  - **Speed figures conflict between outlets.** The averages agree at about 14 m/s, or about 30 mph. For the fastest slaps, one outlet says "nearly 50 mph", Australian Geographic says up to 80 km/h, and National Geographic says 80 mph. Slap speed was correlated with shark size. — [DOAJ record](https://doaj.org/article/a73bd7e23c5c4a2599140555e1dce35d); [sharks.org](https://sharks.org/blog/blogs/science-blog/a-slap-upside-the-head); [National Geographic](https://www.nationalgeographic.com/science/article/thresher-sharks-hunt-with-huge-weaponised-tails); [Australian Geographic](https://www.australiangeographic.com.au/news/2013/11/astonishing-hunting-strategy-of-thresher-sharks)
  - Structurally, the common thresher's tail has more flexible dorsal lobes and three compartments of leading-edge ceratotrichia. — [Crofts et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC7671117/)
- **Whale shark.**
  - Slow strokes at 0.35–0.65 Hz median, at 0.58–0.81 m/s.
  - Stroke amplitude and frequency rise together.
  - About half of every descent is spent gliding. — [Meekan et al. 2015](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2015.00064/full)
- **Basking shark.** Cruises at about 1.08 m/s at 4 m. — [Watanabe et al. 2015](https://labs.eemb.ucsb.edu/caselle/jennifer/sites/labs.eemb.ucsb.edu.caselle.jennifer/files/pubs/79_watanabe-etal_2015_comparativeanalysis-animaltrackingdata-ecologicalsignificance-endothermicfishes.pdf) An 8 m shark breached at about 4.9 m/s after raising its TBF about sixfold to about 1.2 Hz. — [Johnston et al. 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6170759)
- **Greenland shark.** About 0.15 Hz, roughly 7 s per beat, at 0.34 m/s. — [Watanabe et al. 2012](https://scholar.uwindsor.ca/glierpub/385); [Live Science](https://www.livescience.com/21987-slowest-shark-greenland.html)
- **Blue shark.** A slow cruiser in the wild: 0.44 m/s at 2.52 m, about 0.17 L/s. — [Watanabe et al. 2015](https://labs.eemb.ucsb.edu/caselle/jennifer/sites/labs.eemb.ucsb.edu.caselle.jennifer/files/pubs/79_watanabe-etal_2015_comparativeanalysis-animaltrackingdata-ecologicalsignificance-endothermicfishes.pdf) Its tail structure (ceratotrichia overlapping the neural spines, plus the radialis) may stiffen the tail in active swimming. — [Crofts et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC7671117/)
- **Nurse shark.** The most elongate of the captive six:
  - lowest speed, 0.34 L/s;
  - largest amplitude, 0.21 L;
  - shortest stride, 0.51 L per beat;
  - higher TBF at a given L/s than the fusiform bull shark. — [Webb & Keyes 1982](https://spo.nmfs.noaa.gov/sites/default/files/pdf-content/1982/804/webb.pdf)
- **Small-spotted catshark.**
  - Fast for its size: about 2–3.8 Hz.
  - Strongly nose-up at low speed (about 40°).
  - Bending concentrates at the tail tip at higher speeds. — [Berio et al. 2025](https://valentinadisanto.com/_files/ugd/2eb1ba_f808130c31ed45b3b0424e489afc30f1.pdf)
- **Epaulette shark (walking).**
  - Pectoral and pelvic fins step in sequence. Pelvic fins stay on the substrate about 5% longer than pectoral fins, and both fins touch down longer in slow-to-medium walking than in fast walking.
  - The pelvic girdle moves through a wider range than the pectoral girdle.
  - Body bending grows toward the tail; one summary reports a tail angle almost three times the front bending angle.
  - Neonates and juveniles had similar fin rotation, axial bending, TBF and amplitude, but neonates walked faster.
  - These numbers come from secondary summaries of Porter et al. 2022. — [FAU news](https://www.fau.edu/newsdesk/articles/walking-shark-study); [JCU record](https://researchonline.jcu.edu.au/45313/); [SICB abstract](https://sicb.org/abstracts/three-dimensional-fin-kinematics-of-submerged-walking-in-the-epaulette-shark)
- **Angel sharks.** Power swimming with expanded pectoral fins as well as body undulation. — [Lauder & Di Santo 2015](https://sites.harvard.edu/glauder/files/2022/03/Lauder.diSanto.2015.pdf)
- **Spiny dogfish escape (C-start).** Escape responses resemble teleost C-starts (the body snaps into a C shape) but are more variable and slower (Domenici et al. 2004). — [Lauder & Di Santo 2015](https://sites.harvard.edu/glauder/files/2022/03/Lauder.diSanto.2015.pdf)

### Inferences
- (inference) The most "readable" species signatures for a stylized animation:
  - **Mako:** fast, small-amplitude tail-only motion with a still front and a flat roll; short high-frequency burst then glide.
  - **Hammerheads:** extra fast head yaw; for the great hammerhead, an optional 50–75° cruise roll.
  - **Thresher:** a separate tail-whip action driven from a pitched-up posture.
  - **Whale and basking sharks:** slow, deep sweeps of 0.2–0.65 Hz with long nose-down glides.
  - **Greenland shark:** a beat of about 7 s.
  - **Benthic sharks:** short wavelength and high relative amplitude; the epaulette walks on alternating fins.
- (inference) Hammerhead cephalofoil "steering" was not quantified in these sources. Showing it as a canard is unsupported here.

### Gaps
- No measured kinematics were found for the frilled shark (its "snake-like" lunge is a popular claim I could not source), wobbegongs, zebra sharks, angel-shark body waves, or the thresher's normal cruising.
- Hammerhead head-sweep angle, and whether hammerheads bank to turn, were not retrieved (Kajiura et al. 2003 was not fetched).
- I found no mako midline (head yaw) data. That mako heads stay still comes from the general lamnid and thunniform descriptions, not a measurement.
- White-shark breaching kinematics (Semmens et al. 2019) were not retrieved; the full text is under embargo.
