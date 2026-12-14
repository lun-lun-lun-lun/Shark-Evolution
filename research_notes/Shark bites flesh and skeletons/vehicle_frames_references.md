# Vehicle frames: what shows when the skin is bitten off

Reference notes for building a stylised, blocky skeleton under each vehicle in the roster. Sharks bite sections of skin away (about 12, more on giant ships) and the frame shows. Every design in the game is generic and original, so everything below is structure only: no real model, livery, flag or lettering.

How far to trust these notes:

- **No image was downloaded or viewed.** What a picture "shows" comes from its caption or its Commons file page, and sometimes only from its file name (marked). Check by eye before relying on one.
- **"(search summary only)"** marks a source seen only through a search result summary. These are PDFs, which the fetch tool saves as files and so were skipped to respect the no-download rule, or hosts that refused the fetch. Open them before quoting.
- **One exception:** the fetch tool saved a copy of MGN 628 Part 4 (PDF) before that behaviour was noticed. Its figures below were read from the extracted text, so they are first-hand.
- **The search limit was reached** before the last two queries ran (shark cage dimensions, wing box spar positions). Those stay open under Gaps.
- **Model names and sizes** come from `.claude/skills/stud-model/references/creatures.md`, lines 295 to 304. Sizes in studs are model lengths.

## Fishing boat (small steel or wooden trawler)

### Takeaway
A small trawler is a ladder of U-shaped frames about 0.5 m apart on a keel or centre girder, with a floor across the bottom of every frame and about four full bulkheads. Inside are a white foam-lined fish hold, an engine low in the hull and a wheelhouse box on top. At low detail, draw about 9 frames.

### Cited Findings

**Steel or aluminium hull (rules for fishing vessels under 15 m)**
- Frames: the rule tables assume transverse frames at 500 mm amidships, and "in no circumstances should the frame spacing exceed 650mm" — [MGN 628 Part 4](https://assets.publishing.service.gov.uk/media/65ae5c6d751546000d7b4ab5/MGN628_Part_4_Steel__Aluminium_Construction_R07.20.pdf)
- Floors: plate floors "at every transverse frame", welded to the side frames and shell — [MGN 628 Part 4](https://assets.publishing.service.gov.uk/media/65ae5c6d751546000d7b4ab5/MGN628_Part_4_Steel__Aluminium_Construction_R07.20.pdf)
- Keel and girders: a centre girder runs the length of a plate-keeled hull, and engine seatings overlap it by at least one frame space. Side girders can replace it to form a duct for the propeller shaft when the engine room is forward. Bar keels continue into the fore foot and taper up to the stem — [MGN 628 Part 4](https://assets.publishing.service.gov.uk/media/65ae5c6d751546000d7b4ab5/MGN628_Part_4_Steel__Aluminium_Construction_R07.20.pdf)
- Stringer: one is required midway up the side when the side frame is deeper than 2.5 m, and shallower hulls are not required to have one. "Longitudinal stiffeners may include stringers, engine seatings, and chines" — [MGN 628 Part 4](https://assets.publishing.service.gov.uk/media/65ae5c6d751546000d7b4ab5/MGN628_Part_4_Steel__Aluminium_Construction_R07.20.pdf)
- Deck: beam tables assume 500 mm spacing, and deck girders sit no more than B/3 apart (B is the beam), with pillars or deep web frames under them — [MGN 628 Part 4](https://assets.publishing.service.gov.uk/media/65ae5c6d751546000d7b4ab5/MGN628_Part_4_Steel__Aluminium_Construction_R07.20.pdf)
- Longitudinally framed alternative: longitudinals at most 300 mm apart, with a full ring frame (floor, side frame, deck beam) at most every 1.5 m — [MGN 628 Part 4](https://assets.publishing.service.gov.uk/media/65ae5c6d751546000d7b4ab5/MGN628_Part_4_Steel__Aluminium_Construction_R07.20.pdf)
- Bulkheads: watertight, including a fore peak or collision bulkhead whose plating matches the adjoining shell, running up to the lowest continuous deck above the waterline. Wheelhouse and deckhouse may be steel or aluminium, and an engine box or casing may be GRP, timber, steel or aluminium — [MGN 628 Part 4](https://assets.publishing.service.gov.uk/media/65ae5c6d751546000d7b4ab5/MGN628_Part_4_Steel__Aluminium_Construction_R07.20.pdf)

**A real small stern trawler (FAO design IND-101; hull is ferrocement, the layout is typical)**
- Size: 12.8 m overall, 12.0 m waterline, 4.28 m beam, 1.99 m depth, 1.80 m draught — [FAO annexes](https://www.fao.org/4/V9468E/v9468e0e.htm)
- "The hull is divided into 5 compartments by 4 wooden bulkheads" — [FAO annexes](https://www.fao.org/4/V9468E/v9468e0e.htm)
- Fish hold about 13 m³, insulated with 4 in (about 100 mm) polystyrene foam, and it can be subdivided for ice or sorting — [FAO annexes](https://www.fao.org/4/V9468E/v9468e0e.htm)
- Fo'c'sle with 4 berths. Wheelhouse with 2 berths, its floor on a hardwood frame with a flush hatch for lifting the engine out. Large aft working deck with a gantry and a 3-drum trawl winch. One engine driving a propeller in a Kort nozzle. Fuel 1,433 L, water 420 L — [FAO annexes](https://www.fao.org/4/V9468E/v9468e0e.htm)
- Sizes for scale: deck is 30 mm planking on 110 x 80 mm beams, engine beds are 100 x 15 mm flat bar — [FAO annexes](https://www.fao.org/4/V9468E/v9468e0e.htm)

**Layout of larger trawlers**
- Side trawlers: superstructure toward the stern, fish hold amidships, winch forward of the superstructure, forward and aft gallows. Stern trawlers: superstructure forward, working deck aft, gallows or gantry at the stern. Crew quarters usually sit below the wheelhouse. Early steam trawlers were 24 to 27 m by about 6.1 m beam — [Wikipedia: Fishing trawler](https://en.wikipedia.org/wiki/Fishing_trawler)

**Wooden hull**
- A wooden frame is built up from the keel as floor, first futtock, second futtock, top timber and rail stanchion. A steel frame can be one piece, with a separate floor joining it to the keel. Deck beams rest on a clamp, a lengthwise member supported by the frames — [Wikipedia: Frame (nautical)](https://en.wikipedia.org/wiki/Frame_(nautical))
- A wooden midsection has keel, hog, floors joining the bilge futtocks at the centreline, frames, thinner timbers between frames, stringers from stem to stern, a beam shelf and deck beams. The page's diagram includes plate and bracket floors in wrought iron — [Classic Sailor: mid-sections](https://classicsailor.com/2018/07/mid-sections-of-a-wooden-boat/)
- UK rules distinguish "close spacing" (double frame) from "wide spacing" (single frame) construction — [MGN 628 Part 7](https://assets.publishing.service.gov.uk/media/5efa0ac73a6f4023d242ed30/MGN628_Part_7_Wood_Construction_R07.20.pdf) (search summary only)

**References**
- [MGN 628 Part 4](https://assets.publishing.service.gov.uk/media/65ae5c6d751546000d7b4ab5/MGN628_Part_4_Steel__Aluminium_Construction_R07.20.pdf): UK rule text with tables and structural figures for small steel and aluminium boats. PDF. No licence found in the text.
- [FAO IND-101 annexes](https://www.fao.org/4/V9468E/v9468e0e.htm): specification text and links to general arrangement drawings. Licence not read.
- [Commons: Ship frames](https://commons.wikimedia.org/wiki/Category:Ship_frames): by file name, a fishing boat being built in Cap-Haitien, a minesweeping trawler hull under construction in 1942, frames exposed during the rehabilitation of the schooner C.A. Thayer, a wooden skeleton at Omiš. Licence per file.
- [Wikipedia: Frame (nautical)](https://en.wikipedia.org/wiki/Frame_(nautical)): captions "A ship's frames are exposed as it is broken near Chittagong, Bangladesh" and "Ship frames visible in an old wooden ship skeleton; Omiš". Licence per file.

### Inferences
- Order bow to stern, which the FAO text does not list: collision bulkhead, fo'c'sle berths, fish hold, engine room under the wheelhouse (the engine hatch in the wheelhouse floor points to this), aft peak and steering.
- 12.8 m at 0.5 m gives about 25 real frames. `fishing-boat` is 32 studs, so draw **9 frames** about 3.5 studs apart, keeping every third real frame.
- Signature at phone size: the U-frames and the heavy keel seen from the side. Then the collision bulkhead as a solid plate at the bow, the white fish hold box and the engine block. The wheelhouse should become a cage of 4 corner posts and a roof frame, which keeps the model's sagging visor on something.
- One stringer per side and one deck edge rail are enough to tie the ribs together. Skip longitudinal framing: transverse ribs read better.
- Palette: red oxide frames with rust at the waterline, or brown wooden ribs for "The Old Tub". See the colour table under Signature members.

### Gaps
- No primary figure for frame spacing on wooden or larger steel trawlers. The FAO's *Building a sawn-frame fishing boat* (Fyson, Technical Paper 96) was seen only as a third-party copy and was not opened.
- Part 3 of MGN 628 sets how many bulkheads are required, and was not read. The count of four comes from the one FAO design.
- The FAO text gives no compartment order and no frame spacing, since the hull is ferrocement.

## Shark-cage tour boat (cage, bars, float, small catamaran)

### Takeaway
The cage is already a skeleton: a welded box of corner posts, rails and vertical bars with float chambers near the top and a lid, sitting about 2 m deep. What gets bitten off is the floats, the lid and the boat's skin, so the boat underneath is the part that needs a frame. No source gives a bar spacing.

### Cited Findings

**The cage**
- One South African operator's cage is "constructed from galvanized steel", with "many independent flotation devices" and "a solid lid". About 30 cm floats above the water and the bottom is roughly 2 m below it. It is tied to the side of the boat with "two thick ropes" and otherwise floats free. It holds 8 to 10 guests, though the same page says the boat "carries a seven-person cage" — [Shark Watch SA FAQ](https://sharkwatchsa.com/en/contact-us/faq/?page=3)
- New Zealand's interim guidance: ideally "thick wall, large diameter marine grade aluminum with certified welds", enough bracing to make a rigid frame, welded flotation chambers that make the cage unsinkable, raised bars around the three exposed top sides to keep a shark from getting over, and vertical bars "sufficiently close to provide good structural integrity". An engineer approves the cage and its lifting and recovery gear — [OHS Online summary](https://ohsonline.com/articles/2013/03/13/new-zealand-readying-safety-guide-for-shark-cage-diving-operations.aspx)
- A general article describes hollow pipe welded into a rigid box and calls Type 316 stainless "the industry standard". It cites no sources and conflicts with the galvanised and aluminium cages above, so treat it as weak — [Biology Insights](https://biologyinsights.com/what-are-shark-cages-made-of/)
- The game's cage swings under an A-frame on a winch cable — `.claude/skills/stud-model/references/creatures.md`, line 314. That matches New Zealand's "lifting and recovery" wording more than the free-floating, rope-tied setup at Shark Watch.

**The boat**
- A real example is a "46 feet or 14-metre long catamaran" built in 2010, with four 300 hp outboards and a top viewing deck — [Shark Watch SA FAQ](https://sharkwatchsa.com/en/contact-us/faq/?page=3)
- A catamaran has two parallel hulls of equal size. The bridging structure ranges from a simple frame to a superstructure, and in powered cruisers the saloon spans both hulls with cabins and engine compartments inside the hulls. Hull separation against length is a key design ratio, with no value given — [Wikipedia: Catamaran](https://en.wikipedia.org/wiki/Catamaran)
- Under-15 m aluminium fishing boats use the same 500 mm frame basis as steel — [MGN 628 Part 4](https://assets.publishing.service.gov.uk/media/65ae5c6d751546000d7b4ab5/MGN628_Part_4_Steel__Aluminium_Construction_R07.20.pdf)

**References**
- [Shark Watch SA FAQ](https://sharkwatchsa.com/en/contact-us/faq/?page=3): operator claims, marketing source.
- [Australian National Maritime Museum: self-propelled shark proof cage](https://collections.sea.museum/objects/44573/selfpropelled-shark-proof-cage): museum object record. The site refused the fetch, so not read.
- [Wikipedia: Shark tourism](https://en.wikipedia.org/wiki/Shark_tourism): lead image captioned "Shark cage diving". Says nothing about construction.

### Inferences
- Cage height is about 2.3 m (30 cm above plus 2 m below). An 8-person cage is probably 3 to 4 m long at about half a metre a person, which is an estimate with no source.
- Signature at phone size: 4 thick corner posts, top and bottom rails, then 3 to 5 vertical bars on each long side and 2 or 3 on each end. Real bars would be too fine to read, so keep them at least half as thick as the corner posts.
- The floats should be two chunky tanks along the top long edges, so they read as the part that comes away. The cage then visibly sits lower or swings, and the existing caved-in corner still shows.
- Boat frame: 5 ribs per hull (14 m at 0.5 m would be about 28 real), 3 or 4 cross beams bridging the two hulls, a deck plate and the outboard block at each stern. The bridging beams are the signature, because they say "two hulls" in one look. If the game's boat is a displacement hull rather than a catamaran, use the fishing boat's U-frames instead.
- Palette: galvanised grey for the cage, bright aluminium for the boat, a saturated float colour.

### Gaps
- No source gave bar spacing, tube diameter, cage length or float volume. A follow-up search could not run because the search limit was reached. Maritime New Zealand's full interim guidelines and South Africa's SAMSA rules are the likely primary sources.
- No frame spacing found for small aluminium catamarans.

## Mini-sub (acrylic-sphere or small research submersible)

### Takeaway
A mini-sub has no ring frames. It is a thick sphere held in a tubular or plate cradle, surrounded by chunky foam blocks, ball tanks and thruster pods. The sphere takes up 30 to 55 percent of the length, and it should survive the bite because it is the character.

### Cited Findings

**Alvin (titanium sphere, research sub)**
- Personnel sphere: titanium, 3 in thick, interior 6 ft 10.5 in across, with five viewports (three 17 in forward, two 12 in to the sides) and 14 electrical and 6 optical penetrators — [WHOI: Alvin tour](https://www.whoi.edu/home/interactive/alvin60th/alvin60th-tour.html)
- Frame: titanium, reused from the previous sub and modified to fit the new sphere and foam. Lifting gear was reconfigured for the added weight — [WHOI: Alvin tour](https://www.whoi.edu/home/interactive/alvin60th/alvin60th-tour.html)
- Foam: hollow glass spheres in epoxy, giving buoyancy and also serving as the mounting surface for lights and cameras — [WHOI: Alvin tour](https://www.whoi.edu/home/interactive/alvin60th/alvin60th-tour.html). It is fitted around the sphere and frame with deliberate gaps so it can flex — [WHOI: Rebuilding Alvin](https://www.whoi.edu/?p=22560) (search summary only)
- Thrusters: seven, three of them aft, plus a lateral thruster on the sail and a second in the aft section. Five can be jettisoned — [WHOI: Alvin tour](https://www.whoi.edu/home/interactive/alvin60th/alvin60th-tour.html)
- Ballast: eight titanium spheres holding water or high-pressure air, plus a trim system — [WHOI: Alvin tour](https://www.whoi.edu/home/interactive/alvin60th/alvin60th-tour.html). Four 94 kg steel drop weights are left on the bottom each dive — [Wikipedia: DSV Alvin](https://en.wikipedia.org/wiki/DSV_Alvin)
- Other visible parts: two manipulator arms, a 16 sq ft sample basket, high-intensity LEDs, five HD cameras, and a sail "painted international orange" — [WHOI: Alvin tour](https://www.whoi.edu/home/interactive/alvin60th/alvin60th-tour.html)
- Size: 7.1 m long, 2.6 m beam, 3.7 m tall, 17 t — [Wikipedia: DSV Alvin](https://en.wikipedia.org/wiki/DSV_Alvin). WHOI says "nearly 45,000 pounds" (about 20 t) after the rebuild — [WHOI: Alvin tour](https://www.whoi.edu/home/interactive/alvin60th/alvin60th-tour.html). The two conflict, and WHOI is newer and primary.

**Triton (acrylic sphere, tourist and yacht sub)**
- 3300/3: 4 m long, 3 m wide, 2.6 m tall, 8,000 kg. Pressure hull inner diameter 1,766 mm, hatch 550 mm. Main ballast 3,650 kg, variable ballast 180 kg. Two main thrusters and two (plus two optional) manoeuvring thrusters, 5.5 kW each. Pilot plus 2 — [Triton 3300/3](https://tritonsubs.com/subs/t3300-3/)
- 3300/6: 4.55 m long, 3.6 m wide, 2.4 m tall, 11,000 kg. Hull volume 5.1 m³, main ballast 4,000 kg, variable 250 kg. Two main and two "Vertran" thrusters at 12.5 kW. A "signature 'pontoon' design" keeps it level when boarding — [Triton 3300/6](https://tritonsubs.com/subs/t3300-6/). The sphere is over 100 in (2.5 m) outside diameter — (search summary of the same page; the spec table fetched did not state it).
- 7500/3: acrylic hull 12 in thick, with syntactic foam modules from a named supplier — [Base Materials](https://www.compositesworld.com/news/base-materials-forms-long-term-partnership-with-triton-submarines) (search summary only)

**References**
- [Wikipedia: DSV Alvin](https://en.wikipedia.org/wiki/DSV_Alvin): drawings captioned "General layout" and "Emergency separation" in the Design section, and photos including "Alvin during refit of the personnel sphere, 1974". Licence per file.
- [WHOI: Alvin tour](https://www.whoi.edu/home/interactive/alvin60th/alvin60th-tour.html): labelled photo tour including rebuild photos. WHOI footer: all rights reserved.
- [Triton 3300/3](https://tritonsubs.com/subs/t3300-3/) and [Triton 3300/6](https://tritonsubs.com/subs/t3300-6/): spec tables and photos, including workshop views of the 3300/6 from the front and three-quarter. "All rights reserved."

### Inferences
- Sphere share of length: Triton 3300/6 about 55 percent, Triton 3300/3 about 44 percent (inner diameter), Alvin about 32 percent (2.25 m outside diameter from the interior plus two 3 in walls). `mini-sub` is 11.8 studs with "a bubble dome wider than the sub", so the game is already exaggerating this.
- Main ballast is nearly half of a Triton's weight, so the pontoons are big. Use them as the sections that get bitten off.
- Signature at phone size: the sphere with the driver inside, two long skid rails or pontoons below it, two hoops (fore and aft of the sphere) tying rails to sphere, and two or four ducted thruster rings at the corners.
- Everything else as one or two chunky props: a row of 4 ball tanks (Alvin has 8), two foam blocks, and a battery box. Foam blocks should look like separate blocks with gaps, as on Alvin.
- Palette: titanium or stainless frame, off-white foam, orange accents. Keep the sphere's existing glass mesh.
- Frame count does not apply. Draw 2 hoops and 2 rails.

### Gaps
- No Triton page describes the frame or the ballast tanks' shape. The pontoon's role as ballast is an inference from the weights.
- WHOI's fact sheet PDF was not opened, so Alvin's exact current length is unconfirmed.
- No source gives the colour of syntactic foam.

## Attack submarine and giant "big sub"

### Takeaway
The pressure hull is a cylinder stiffened by closely spaced ring frames, at about one sixth of its diameter on documented boats, with bulkheads dividing it and ballast tanks between or beyond the hulls. For the game, a double-hull layout reads best because the rings sit on the outside of an inner cylinder. The giant should copy the idea of two parallel hulls with missile tubes between them.

### Cited Findings

**Single versus double hull**
- Single hull: one layer of steel, with frames inside it. Double hull: a smooth outer hull fully encases the inner hull, with frames on the outside of the pressure hull. The inner hull is typically about 80 percent of the outer diameter. Saddle tanks can be added to a single hull without enclosing it — [Covert Shores](https://www.hisutton.com/Single-versus-Double_Hull.html)
- Who uses which: single-hull boats include US Los Angeles and Skipjack, UK, France, Germany and Sweden. Double-hull boats include the Netherlands and Soviet November and Alfa, and Russian Kilo. Mixed: Albacore (mostly double, single at the stern), Charlie (double with single-hull central sections) — [Covert Shores](https://www.hisutton.com/Single-versus-Double_Hull.html)
- The light hull ("superstructure" in US usage, "casing" in British) is free-flooding and gives the hydrodynamic shape. On Russian boats it is usually thin plate, because pressure is equal on both sides. On single-hull American boats it exists mainly at the bow and stern, where the main ballast tanks sit. The gap between hulls holds water and air tanks, and steel elements in it tie the hulls together — [Wikipedia: Submarine hull](https://en.wikipedia.org/wiki/Submarine_hull)

**Ring frames and their spacing**
- Frames are "ring-shaped" at a spacing of one-fifth to one-tenth or less of the diameter, depending on working depth — [Britannica: Naval architecture](https://www.britannica.com/technology/naval-architecture/Strength-of-ships) (search summary only; fetch refused)
- Type IXC (declassified 1946 US report): pressure hull 4,400 mm diameter, 18 mm plate, inside bulb tee frames 200 x 11 mm on 700 mm centres. Spacing holds in the tapered ends while frames shrink to 130 x 9 mm. Double frames near the main motors. Four dished cast bulkheads give five compartments. Outer shell framing is 60 x 6 mm bulb tees on 500 mm centres, with 5 mm tank bulkheads — [U-boat Archive: Type IXC hull structure](https://uboatarchive.net/Design/DesignStudiesTypeIXC-S11.htm)
- Type XXI (1946 report; its title says "XXII" but the text says type 21): upper cylinder 5,300 mm diameter, up to 26 mm plate, **external** bulb tee frames 240 x 11 mm on 800 mm centres. Lower part of an "inverted figure 8" section has 140 x 7 mm internal frames on 800 mm centres. End sections drop to 400 mm spacing. Outer hull frames on 400 mm centres — [U-boat Archive: Type XXI hull structure](https://uboatarchive.net/Design/DesignStudiesTypeXXI-S11.htm)
- One recent paper is summarised as saying frame spacing is 1.5 to 2 times the pressure hull diameter, which contradicts everything above. It probably refers to heavy frames or bulkheads rather than ordinary rings — [JMSE paper](https://mdpi-res.com/d_attachment/jmse/jmse-14-00386/article_deploy/jmse-14-00386.pdf) (search summary only; discount it)

**Bulkheads and compartments**
- The pressure hull is divided by watertight bulkheads — [Wikipedia: Submarine hull](https://en.wikipedia.org/wiki/Submarine_hull)
- Los Angeles class: 110 m by 10 m, with just two watertight compartments. Forward holds living, weapons-handling and control spaces, aft holds most engineering. One reactor, one shaft, four 533 mm torpedo tubes, and 12 vertical launch tubes on later boats — [Wikipedia: Los Angeles class](https://en.wikipedia.org/wiki/Los_Angeles-class_submarine)
- At recycling, boats are cut into "three or four pieces": aft section, reactor compartment, missile compartment if any, forward section — [Wikipedia: Ship-Submarine Recycling Program](https://en.wikipedia.org/wiki/Ship-Submarine_Recycling_Program)

**Giant boats**
- Ohio class: 170 m by 13 m, built from four-deck sections 42 ft in diameter. Originally 24 missile tubes, one reactor, one shaft with a seven-bladed screw, torpedo tubes on the fourth level of the forward compartment — [Wikipedia: Ohio class](https://en.wikipedia.org/wiki/Ohio-class_submarine)
- Typhoon class: 175 m by 23 m by 12 m. Two long main pressure hulls side by side, a smaller third above them that makes up most of the sail, and two more on the centreline for the torpedo room and the steering gear. The 20 missile tubes sit between the main hulls, enclosed only by the light hull. Two reactors, two shafts, shrouded screws — [Wikipedia: Typhoon class](https://en.wikipedia.org/wiki/Typhoon-class_submarine); [Wikipedia: Submarine hull](https://en.wikipedia.org/wiki/Submarine_hull)

**Skin**
- Anechoic tiles are rubber or polymer sheets on the outer hull. Modern Russian ones are about 100 mm thick. Caption: "Patches of missing tiles are visible towards the forward edge of the sail" of HMS Triumph. No colour stated — [Wikipedia: Anechoic tile](https://en.wikipedia.org/wiki/Anechoic_tile)

**References**
- [Covert Shores: Single and double hull](https://www.hisutton.com/Single-versus-Double_Hull.html): section of USS Minnesota showing internal frames, double-hull construction diagram with external frames, Kilo construction, saddle tanks on U-534. No licence stated.
- [Commons: Typhoon class Schema.svg](https://commons.wikimedia.org/wiki/File:Typhoon_class_Schema.svg): numbered layout of pressure hulls and main parts, in six languages. CC BY-SA 3.0 or GFDL.
- [Wikipedia: Ohio class](https://en.wikipedia.org/wiki/Ohio-class_submarine): numbered 3D line drawing labelling the reactor compartment (10), torpedo room (14) and missile compartment (17). Licence per file.
- [Wikipedia: U-534](https://en.wikipedia.org/wiki/German_submarine_U-534): real boat "cut into five sections, two of which were subsequently re-joined", each up to 240 t, on display at Birkenhead so visitors see it without going inside. Licence per file.
- [Commons: U-534](https://commons.wikimedia.org/wiki/Category:U-534_(submarine,_1942)): by file name, "Section of Unterseeboot 534 (1) - Engine room", "Section of Unterseeboot 534 (2)", "U 534 Hull", interior and motor room views. Probably the best open-licence look at a real sliced hull. Licence per file.
- [Wikipedia: SM U-1](https://en.wikipedia.org/wiki/German_submarine_U-1_(1906)): at the Deutsches Museum "a large portion of the starboard hull has been removed" to show the interior, with captions on the controls and engines. Licence per file.
- Global Security's submarine design pages: the domain refused the fetch ([CVN-68 page tried](https://www.globalsecurity.org/military/systems/ship/cvn-68-design.htm)), so none were read or confirmed.

### Inferences
- Both documented boats fall at about 1/6.5 of diameter (700 mm on 4,400; 800 mm on 5,300), inside Britannica's range. For a 10 m hull that gives about 1.7 m and about 66 real frames over 110 m. This applies 1940s practice to a modern size, which is fine for a cartoon.
- **Use the double-hull look even though US boats are single-hull.** On a real single hull, biting off the skin shows a smooth steel cylinder with the rings hidden inside. On a double hull the rings stand proud on the inner cylinder, and the gap gives a second layer of outer ribs. That is what the bite should reveal.
- `attack-sub` (40.9 studs, flat chined shark hull): outer ribs follow the chined shark outline, and the round pressure hull sits inside at about 80 percent of the width. Draw **11 rings** about 3.7 studs apart and 6 outer ribs in the bitten zones only. Add 2 thick bulkhead discs, one reactor drum between them, a turbine block aft, a long thin shaft out to the propeller, 4 torpedo tube stubs at the bow, and a sail as a ladder of 3 hoops.
- Natural section cuts are the recycling ones: bow, forward compartment, reactor, engine room, stern, with the sail separate. Double the ring at each cut to mark the seam, as the Type IX doubled its frames near the main motors.
- `big-sub` (232 studs): at Typhoon proportions 23 m beam is about 30 studs, so two full hulls fit side by side. Draw **16 to 20 rings per main hull**, about 11 studs apart, a short third hull under the sail with 6 to 8 rings, and **20 vertical missile tubes** between the main hulls as the signature. The model's "missile hatches on bones" then line up with something. Two reactor drums, one per hull. Five or six bulkhead discs. Giant sections could follow the cross-section (port hull, starboard hull, missile bay, sail) as well as the length.
- Patchy tile loss on HMS Triumph is a good model for the first bite damage: tile layer gone in patches before plating goes.
- Palette: black skin, oxide red or grey-primed pressure hull, darker outer ribs, one warm glow from the reactor if a focal point is wanted.

### Gaps
- No public source found for ring frame spacing on any modern boat, and none was sought beyond cutaway-level material. The rule of thumb is what the notes offer.
- Global Security pages could not be read, so their sub diagrams are unconfirmed.
- The Hanford reactor compartment dimensions were not found in the page read.

## Helicopter

### Takeaway
A helicopter's skeleton is a short cabin of frames on two keel beams, a stout box under the transmission, a mast rising through the roof, an engine behind it, and a long tail boom with a thin drive shaft. An open truss boom reads far better at phone size than a stack of small rings.

### Cited Findings
- The mast is a cylindrical metal shaft rising from the transmission, with blades attached at its top through the hub. The transmission's bevel gears turn the engine's usually horizontal drive into the vertical mast. The drivetrain splits to a tail rotor at the end of a tail boom — [Wikipedia: Helicopter](https://en.wikipedia.org/wiki/Helicopter)
- A light turbine helicopter (Bell 505) has machined aluminium keel beams left and right of the centreline, spanning forward and mid fuselage and carrying the floor and skid supports. The forward section runs from the nose to the bulkhead behind the cabin. The mid section runs to the bulkhead behind the baggage bay and holds fuel, baggage and a flight-controls tunnel. Because the tunnel sits directly below the transmission, that assembly is "the principal load-bearing structure". The aft section carries the powerplant and drivetrain. A truss assembly and the tail boom "act as a lever" for the anti-torque control. The roof is access panels — [Bell 505 guide](https://bell-505-guide.gitbook.io/bell-505-maintenance-guide/system-descriptions/airframe-systems/fuselage)
- The same family is described as a conventional semi-monocoque of bulkheads, support beams, stringers, and cast and machined parts, with the tail boom cited as monocoque — [Bell 505 guide](https://bell-505-guide.gitbook.io/bell-505-maintenance-guide/system-descriptions/airframe-systems/fuselage) (search summary only)
- The Bell 47G has a rounded "soap bubble" canopy, an exposed welded-tube tail boom, saddle-bag fuel tanks and skids. 9.63 m long, 2.82 m tall, 11.33 m rotor — [Wikipedia: Bell 47](https://en.wikipedia.org/wiki/Bell_47)
- Truss frames are usually welded steel tubing, with a Warren truss using mostly diagonal bracing — [Aircraft Systems Tech: fuselage](https://www.aircraftsystemstech.com/p/fixed-wing-aircraft-fuselage-fuselage.html)
- Stringers and longerons run fore and aft, supported by frames and bulkheads — [Army AL0992](https://armyaviation.tpub.com/AL0992/Summary-19.htm) (search summary only); [CH-47 manual](https://ch-47helicopters.tpub.com/TM-1-1520-240-BD/css/TM-1-1520-240-BD_70.htm) (search summary only)
- Tail boom bulkheads are typically flat panels of thin sheet metal, usually aluminium, with stiffening stringers or beads — [US patent 11591061](https://patents.google.com/patent/US11591061) (search summary only)
- The airframe may be metal, wood or composite, or a combination — [FAA Helicopter Flying Handbook](https://www.faa.gov/sites/faa.gov/files/helicopter_flying_handbook.pdf) (search summary only). The AMT Airframe Handbook has a Helicopter Structures section at about page 1-40 — (search summary only; not opened).

**References**
- [FAA Helicopter Flying Handbook](https://www.faa.gov/sites/faa.gov/files/helicopter_flying_handbook.pdf): chapter 4 on components and sections. PDF, not opened. US government work.
- [Wikipedia: Bell 47](https://en.wikipedia.org/wiki/Bell_47): a 3-view line drawing, and a captioned 47B at the Udvar-Hazy Center. This is the best real example of a helicopter that already looks like its own skeleton. Licence per file.
- Flight Global's cutaway galleries include "Rotary-wing Aircraft" in military and civil groups — [FlightGlobal](https://flightglobal.com/additional-500-cutaways-added-to-our-galleries/72913.article). Name only.

### Inferences
- `helicopter` is 38 studs with a 28-stud rotor. Draw **5 cabin frames** and one extra heavy pair of frames under the mast, forming a visible box.
- Signature at phone size: the mast and transmission stack, then the tail boom, then the skids. Mast and transmission should be oversized, since they are what sets a helicopter skeleton apart from a plane's.
- Tail boom: **4 longerons with 4 X-braced bays** in Bell 47 style, tapering to the tail. Thin rings would blur. Run the tail shaft as a rod along the top of the boom to a small gearbox block at the fin.
- Engine as a cylinder behind the mast, on top of the aft section. Fuel as a dark block under the floor. Keep the glass bug-eye domes on the frames as long as possible, since they are the character.
- Palette: aluminium or green-primed cabin frames, steel-grey truss boom, dark gearbox.

### Gaps
- No frame spacing or bulkhead count for any helicopter was found. The FAA handbooks are PDFs and were not opened.
- No figures for transmission or engine size.

## Fighter jet

### Takeaway
A fighter's fuselage is frames plus a few heavy longerons, with the heaviest bulkheads where the wings, engine and tail join. The wing is a grid of several thin spars rather than the airliner's two. What makes one recognisable is the curved intake duct, a large engine tube and the ejection seat. No source gave real frame counts or spacing specific to fighters.

### Cited Findings
- A longeron-type fuselage has few members, usually 4 to 8, running the full length, with frames closely spaced at about 10 to 15 cm (4 to 6 in). A stringer-type fuselage has 50 to 100 stringers with frames at 38 to 51 cm — [Wikipedia: Longeron](https://en.wikipedia.org/wiki/Longeron)
- The heaviest frames and bulkheads sit where concentrated loads enter: wings, powerplants and stabilisers. Longerons help the skin carry primary bending. Steel or titanium is used in high-temperature areas — [Aircraft Systems Tech: fuselage](https://www.aircraftsystemstech.com/p/fixed-wing-aircraft-fuselage-fuselage.html)
- Spars: the F-104 used "numerous slender spars" and the F-16 a similar construction. The F-4 and F-15 use three or more — [Wikipedia: Spar](https://en.wikipedia.org/wiki/Spar_(aeronautics))
- F-16 as a proportion guide: 15.06 m long, 9.96 m span, 4.9 m tall, 28 m² wing, about 80 percent aluminium alloys with the rest steel, composites and titanium. Cropped delta with 40° leading-edge sweep, deeper wing roots for strength and fuel, blended body. Single engine, fixed underslung intake just behind the nose. Fuel in the wing roots and, on later models, a dorsal fairing. Seat reclined 30°, under a one-piece polycarbonate bubble — [Wikipedia: F-16](https://en.wikipedia.org/wiki/General_Dynamics_F-16_Fighting_Falcon)
- Hot-section materials: one report describes titanium forward fuselage skin and frames, titanium or H-11 steel longerons, and steel aft frames and longerons. The aircraft could not be identified — [DTIC AD1168612](https://apps.dtic.mil/sti/trecms/pdf/AD1168612.pdf) (search summary only)
- F-15 upper longerons run near the canopy, in a report on cracks there — [Washington Examiner](https://www.washingtonexaminer.com/?p=1019604) (search summary only)
- Fuel cells: self-sealing tanks are layers of rubber and reinforcing fabric, made as flexible bladders suspended in place. An aircraft tank may be several interconnected cells. No colour stated — [Wikipedia: Self-sealing fuel tank](https://en.wikipedia.org/wiki/Self-sealing_fuel_tank)
- Ejection seat: modern zero-zero seats have an under-seat rocket pack, earlier ones a telescoping tube. The F-16 has one handle between the pilot's knees. Rails appear in the article mainly on historic designs — [Wikipedia: Ejection seat](https://en.wikipedia.org/wiki/Ejection_seat)

**References**
- [Wikipedia: Ejection seat](https://en.wikipedia.org/wiki/Ejection_seat): captions for a Martin-Baker Mk.7 at RAF Museum Cosford, an ACES II and a K-36DM. Licence per file.
- [Wikipedia: Self-sealing fuel tank](https://en.wikipedia.org/wiki/Self-sealing_fuel_tank): caption "Self-sealing fuel tank of Me 262". Licence per file.
- Flight Global cutaways, name only: [Eurofighter Typhoon](https://prints.aap.com.au/flightglobal/cutaways/military-aviation-1946-present-cutaways/eurofighter-typhoon-cutaway-drawing-1571201.html), [Panavia Tornado F2](https://prints.aap.com.au/flightglobal/cutaways/military-aviation-1946-present-cutaways/panavia-tornado-f2-cutaway-drawing-1569699.html) (print shop listings; search summary only). FlightGlobal keeps ownership, and reproductions must carry its logo and the artist's name, so view them only.

### Inferences
- Wikipedia's 10 to 15 cm figure is a general statement for longeron-style fuselages, and it would mean over 100 frames on a jet. Too fine to draw and probably not a fighter-specific number.
- `fighter-jet` is 47.8 studs with a 34-stud span, close to the real 1.5 length-to-span ratio. Draw **9 frames** about 5 studs apart, 3 of them twice as thick (wing front, wing rear, tail). **4 longerons**: two along the canopy rails, two along the belly.
- Signature at phone size: the frames over the engine tube, the intake duct curving from the chin up to the engine face, and the seat under the canopy.
- Wing: 5 thin spars crossed by 3 or 4 ribs, which gives a grid that reads as fighter rather than airliner. The fin can be 2 spars and 2 ribs.
- Fuel cells: two dark rubber pillows between the frames behind the seat. They are a good reveal because they are soft shapes among hard ones.
- Engine: a banded cylinder with a darker turbine section and a nozzle ring, taking about a third of the length (real proportion not sourced).
- Palette: aluminium forward, darker titanium and steel aft around the engine, green or yellow primer in bays.

### Gaps
- No public figures for fighter bulkhead count or spacing in anything read. The search result summaries called the F-22 assignment and the F-16 forum thread low confidence, so they are not used.
- No cited engine length or intake duct proportion. The F-16 specification section was read for size only.
- No museum cutaway of a fighter was confirmed. The Commons Cutaways category has no aircraft files by name.

## Airliner

### Takeaway
The 20 in (0.5 m) frame spacing is confirmed, with stringers at 6 to 10 in. An airliner skeleton is a tube of closely spaced rings with a floor deck across it, a cargo hold below, a wing box of two spars and many ribs, and engines hung on pylons. Real spacing is far too fine for a phone, so draw about every fifth frame.

### Cited Findings

**Fuselage**
- NASA slides list typical transport values: stringers at about 6 to 10 in, frames at about 20 in — [NASA panel, NTSB forum 2011](https://ntsb.gov/news/events/Documents/fuselage_forum-1.1%20NASA-Panel-Final.pdf) (search summary only)
- A university course guide puts frame spacing in most airplanes at around 500 mm — [UC3M guide](https://ocw.uc3m.es/pluginfile.php/3411/mod_page/content/18/guide_chapter1.pdf) (search summary only; fetch failed on its certificate)
- A stringer-type fuselage has 50 to 100 stringers with frames at 38 to 51 cm (15 to 20 in) — [Wikipedia: Longeron](https://en.wikipedia.org/wiki/Longeron)
- A forum post citing Niu's *Airframe Structural Design* gives 20 in frames and 8 in stringers for the 747 — [Q&A on Aircraft Structures II](https://bobistheoilguy.com/forums/threads/q-a-on-aircraft-structures-ii.395731/) (search summary only; unverified)
- Frames and bulkheads are heaviest at wings and engines. Larger aircraft may be built in six or more fuselage sections before assembly — [Aircraft Systems Tech: fuselage](https://www.aircraftsystemstech.com/p/fixed-wing-aircraft-fuselage-fuselage.html)

**Floor and hold**
- Floor beams run across the fuselage between opposite sides and attach to the frames, supporting the cabin floor and any upper cargo compartment. Vertical stanchions may sit between beams and frames. The space beneath holds cargo and system runs — [US patent 10625844](https://patents.google.com/patent/US10625844)
- The 737 is described as a "double bubble", a large upper cylinder over a smaller cargo one, joined by floor beams — [AVSIM forum](https://www.avsim.com/forums/topic/4737-how-much-larger-is-a320-fuselage-to-the-b737/) (search summary only; unverified). The 737 reportedly has no vertical floor struts while larger types do — [Eng-Tips](https://www.eng-tips.com/threads/airliner-floor-strut-material-and-manufacture.209515) (search summary only; informal)

**Wing**
- The wing box is formed by upper and lower covers and front and rear spars, with ribs running chordwise between them. Spars take bending and shear, ribs keep the airfoil and pass skin loads to the spars — [US patent 9862477](https://patents.google.com/patent/US9862477) (search summary only)
- Sheet-web spars are an aluminium web with L or T caps, and larger aircraft may seal them to form integral fuel tanks — [Wikipedia: Spar](https://en.wikipedia.org/wiki/Spar_(aeronautics))
- Plate-type ribs are sheet metal with upturned edges, often with weight-saving holes. Closed ribs seal off tanks. Forged or milled ribs are used at high loads, such as near the undercarriage — [Wikipedia: Rib](https://en.wikipedia.org/wiki/Rib_(aeronautics))

**Proportions (A320 as a guide)**
- 37.6 m long, 3.95 m outside diameter, 3.7 m cabin width, about 124 m² wing with 25° sweep and aspect ratio 10.3. The article also gives a wing of 33.91 m without clearly labelling it as span. The hold takes unit load device containers — [Wikipedia: A320 family](https://en.wikipedia.org/wiki/Airbus_A320_family)
- Engine: fan 152 to 184 cm depending on variant, about 2.4 to 2.6 m long. In order: fan, low-pressure compressor, high-pressure compressor, annular combustor, high-pressure turbine, low-pressure turbine — [Wikipedia: CFM56](https://en.wikipedia.org/wiki/CFM_International_CFM56)

**Insulation**
- Blankets are fibrous lofted batting, usually fibreglass, sealed inside a film (metallised or plain PVF, metallised or plain PET, or polyimide). They sit between the skin and the interior panels, attached to frame members — [FAA Fire Safety: Thermal/Acoustic Insulation](https://www.fire.tc.faa.gov/Materials/Thermal) (search summary only; fetch returned 503); [US patent 8616498](https://patents.google.com/patent/US8616498) (search summary only)

**References**
- [Commons: B747-structure.jpg](https://commons.wikimedia.org/wiki/File:B747-structure.jpg): structure of a 747-230 at Technik Museum Speyer. Public domain (PD-self).
- [Commons: Airbus A300 cross section.jpg](https://commons.wikimedia.org/wiki/File:Airbus_A300_cross_section.jpg): fuselage slice showing cabin above and cargo containers below, Deutsches Museum. CC BY-SA 2.5. Best image for floor height.
- [Commons: Fuselage-747.jpg](https://commons.wikimedia.org/wiki/File:Fuselage-747.jpg): 747 fuselage section at the Science Museum, London. GFDL or CC BY-SA 3.0/2.5/2.0/1.0.
- [Commons: VMD-Flugzeugstruktur Rumpf.jpg](https://commons.wikimedia.org/wiki/File:VMD-Flugzeugstruktur_Rumpf.jpg): fuselage structure with frame and window, presumably an A330, in Dresden. CC BY-SA 3.0.
- [Commons: Boeing 737 fuselage train hull 3473.jpg](https://commons.wikimedia.org/wiki/File:Boeing_737_fuselage_train_hull_3473.jpg): 737 fuselages on rail flatcars on the way to final assembly. An outside view, so probably no frames. CC BY 2.0.
- [Commons: Schematic diagram of B737 cross section.svg](https://commons.wikimedia.org/wiki/File:Schematic_diagram_of_B737_cross_section.svg): schematic section drawn from an NTSB figure. CC BY-SA 4.0.
- [Commons: Convair 880 Fuselage Cross-Section.jpg](https://commons.wikimedia.org/wiki/File:Convair_880_Fuselage_Cross-Section.jpg): San Diego Air and Space Museum archive. Tagged public domain, no known restrictions.
- [Commons: Airliner fuselages](https://commons.wikimedia.org/wiki/Category:Airliner_fuselages): 97 files, by name including "VMD-Flugzeugstruktur Rumpf II/III", "Airbus A340 Intérieur Fuselage Arrière", "Boeing 767 Nose Section". Licence per file.
- [Wikipedia: CFM56](https://en.wikipedia.org/wiki/CFM_International_CFM56): caption of a CFM56-3 with casing sections replaced by clear plastic, showing booster, compressor and turbine blades.
- Flight Global cutaways, name only: [Boeing 747-400](https://prints.aap.com.au/flightglobal/cutaways/civil-aviation-1949-present-cutaways/boeing-747-400-cutaway-drawing-4580216.html), [Boeing 747-100](https://prints.aap.com.au/flightglobal/cutaways/civil-aviation-1949-present-cutaways/boeing-747-100-cutaway-drawing-1909581.html), [Airbus A330](https://prints.aap.com.au/flightglobal/airbus-a330-cutaway-drawing-4487424.html) (print shop listings; search summary only). View only.

### Inferences
- `airliner` is 152 studs, so about 4 studs per real metre on an A320 scale. 37.6 m at 0.5 m is about 75 frames at a 2-stud pitch, too fine to see. Draw **15 frames**, one about every 10 studs, and make every third one (or those at the wing and at cuts) thicker. Use **8 to 10 stringer lines** around the tube instead of 50 to 100.
- Floor at about a third of the way up the tube, by eye and not sourced; the A300 cross-section photo will confirm. Keep this plane solid: it reads strongly from the side as a horizontal line, and passenger seats or cargo boxes on either side of it tell the story at once.
- Signature at phone size: the row of rings with the floor line, then the wing's two spars and ribs. Ribs need lightening holes only if the texture can carry them, as painted dark circles.
- Wing: 2 spars and **6 to 8 ribs per side**, the spars running through the centre below the floor (general practice, not sourced above). Engine: a fan disc and banded core on a blocky pylon. Fan diameter is about 44 percent of the fuselage diameter on a CFM56-5 A320, so about 7 studs.
- Layers inside the frame: a few insulation blanket panels left on, silver or pale, so the bite shows more than an empty tube. Wire bundles as 2 or 3 pale stripes along the ceiling and under the floor.
- Budget warning: at 4,688 triangles plus 40 for glass against a 5,000 limit, the skin leaves almost no room. The skeleton needs a separate swapped mesh or a budget decision.
- Palette: green primer frames with bare aluminium accents. See the colour table.

### Gaps
- Spar chord positions and rib spacing: the search for these could not run, because the limit had been reached. The course guide says rib spacing is optimised and gives no value.
- The NASA, UC3M and forum figures were seen only through search summaries. They agree with each other, and the 20 in value also matches Wikipedia's upper figure.
- Floor height as a fraction of the diameter is not sourced.
- Whether frames in a given airliner are green or yellow: see the colour section.

## Cruise ship

### Takeaway
A cruise ship is a stack of about 18 deck plates cut by full-height fire and watertight walls every 40 to 48 m, on a double-bottom hull with several engine rooms low down and big pods under the stern. An Oasis-style open slot down the middle reads strongly as a skeleton, and the fire-zone walls give ready-made section cuts. Frame spacing for cruise ships was not found.

### Cited Findings

**Proportions (Oasis class as a guide)**
- 361.8 m long, 47 m waterline beam, 64.9 m extreme, 9.3 m draught, 22.55 m depth, 72 m above the waterline. 18 decks, 16 of them for passengers — [Wikipedia: Oasis class](https://en.wikipedia.org/wiki/Oasis-class_cruise_ship)
- Central Park and Boardwalk are five-deck-high outdoor areas running down the middle of the ship "in a split structure" — [Wikipedia: Oasis class](https://en.wikipedia.org/wiki/Oasis-class_cruise_ship)
- Costa Concordia as a smaller, plainer guide: 290.2 m by 35.5 m with 13 public decks — [Wikipedia: Costa Concordia](https://en.wikipedia.org/wiki/Costa_Concordia)

**Machinery**
- Oasis: six diesel generator sets, three 16-cylinder and three 12-cylinder. Three 20,000 kW Azipods under the stern with 6 m propellers and no rudders. Four 5,500 kW bow thrusters — [Wikipedia: Oasis class](https://en.wikipedia.org/wiki/Oasis-class_cruise_ship)
- An Azipod is a pod holding an electric motor, whose shaft drives a fixed-pitch propeller directly, the whole unit rotating about a vertical axis. The propeller usually faces forward in a pulling arrangement — [Wikipedia: Azipod](https://en.wikipedia.org/wiki/Azipod)
- Costa Concordia's 53 m gash ran "along three compartments of the engine room (deck 0)", which suggests the engine spaces span at least three watertight compartments. Six diesel sets, two motors and two fixed-pitch propellers, a shaft arrangement rather than pods — [Wikipedia: Costa Concordia](https://en.wikipedia.org/wiki/Costa_Concordia)

**Walls and zones**
- Main vertical zones divide hull, superstructure and deckhouses with A-class divisions, with mean length generally not above 40 m on any deck — [Wärtsilä encyclopedia](https://www.wartsila.com/encyclopedia/term/main-vertical-zones)
- They may be extended to at most 48 m to line up with watertight bulkheads or fit a large public space — [EU Directive 2010/36](https://legislation.gov.uk/eudr/2010/36/annex/part/B/division/2/adopted?view=plain) (search summary only)
- Zone boundaries above the bulkhead deck line up, as far as practicable, with watertight bulkheads immediately below — [Dutch regulation text](https://puc.overheid.nl/doc/PUC_2382_14/2) (search summary only)

**Hull and superstructure**
- Cruise ships have double bottoms. The space above the inner bottom is light dry cargo or void, and long spacing between transverse bulkheads lets the double bottom deflect between them — [Taylor & Francis: Double bottom](https://taylorandfrancis.com/knowledge/Engineering_and_technology/Mechanical_engineering/Double_bottom) (search summary only)
- A Wärtsilä patent describes a lattice of braced girders on the topmost hull deck carrying prefabricated cabin units. A patent, not proof of common use — [US patent 4779552](https://patents.google.com/patent/US4779552) (search summary only)
- Nearest spacing figure: a luxury yacht study tried stiffeners at 500, 600 and 700 mm and found frame distance best near 1.8 m. A yacht, not a cruise ship — [Scribd: 14001M](https://www.scribd.com/document/639394445/14001M) (search summary only)

**References**
- [Wikipedia: Costa Concordia](https://en.wikipedia.org/wiki/Costa_Concordia): caption "being scrapped in the Superbacino dock in Genoa" (12 September 2015), a likely look at decks stripped from the top. Licence per file.
- [Commons: Golden Ray section.jpg](https://commons.wikimedia.org/wiki/File:Golden_Ray_section.jpg): a section of a car carrier (16 decks) cut up for removal, and a likely open-licence slice through a many-decked ship. CC BY-SA 4.0, by Jud McCranie. Whether decks show in section is to be checked by eye.
- [Wikipedia: MV Golden Ray](https://en.wikipedia.org/wiki/MV_Golden_Ray): the plan to cut into eight sections of 2,700 to 4,100 tons. Caption "A section of the ship in Brunswick, Georgia, October 2021". 
- [Commons: Golden Ray](https://commons.wikimedia.org/wiki/Category:Golden_Ray_(ship,_2017)): 54 files, many US Coast Guard. Licence per file.

### Inferences
- Zones give 8 or 9 full-height walls on a 362 m ship (7 or 8 at 40 to 48 m on Concordia's 290 m). Use them as **section seams**. `cruise-ship` at 340 studs is about 0.94 studs per metre, so each zone is 38 to 45 studs. Split each into hull and upper parts, or port and starboard, to reach 18 to 27 sections.
- Deck pitch averages 4.5 m overall on Oasis (72 m plus 9.3 m draught over 18 decks), including double bottom and tall public rooms. Cabin decks must be lower than that. Draw **9 deck plates** (every second deck). Decks are the signature of this ship, so make them bright, thick lines.
- Draw **9 zone walls** as solid bulkheads, and 2 ribs between each pair (about 24 ribs at a 14-stud pitch), plain box hoops on the outer face. Those read as frames in front of the deck stack.
- Interior clues: rows of bright cabin boxes between decks (each zone a different colour for variety), the central slot as an open U down the middle, and a theatre or atrium void. Below the waterline: dark, heavy steel, 6 engine blocks in 3 rooms, a thick double bottom, and 3 pods with 6 m propellers. These read very well, because pods hang outside the hull.
- Colour split: red oxide hull below the bulkhead deck, pale grey or aluminium decks above.
- Giant-ship section cuts probably should not be straight everywhere: stepped, zig-zag breaks as used in shipbreaking (see General) suit the stud look.
- Budget warning: the skin is 9,452 of 10,000. A full skeleton of 3,000 to 4,000 triangles needs a swap or a budget decision.

### Gaps
- No source gave frame spacing, deck height or bulkhead count for any real cruise ship. A Wuhan study on hull and superstructure stiffness surfaced, but the publisher refused the fetch, and a class rulebook would settle it. The only general figure was an unattributed line in student notes (main-body frame spacing at most 1.0 m), which is not used here. Superyacht forum posts suggested 3.3 m deck to deck ([YachtForums](https://www.yachtforums.com/threads/500-footer-freeboard-and-deck-heights.16617/)), which is not a cruise ship source.
- No atrium dimensions other than the "five-deck-high" wording.
- No confirmed photo of a cruise ship in section. Concordia and Golden Ray are the nearest leads, unviewed.

## Aircraft carrier

### Takeaway
A carrier's skeleton is a narrow hull under a much wider flight deck, with a long, tall hangar box inside taking up about 63 percent of the length, heavy flight deck beams above it, four long catapult troughs under the deck, two reactor spaces low down, four shafts and a stack of side protection walls. The T-shaped cross section is the signature. Real frame spacing was not found.

### Cited Findings

**Size**
- 332.8 m overall, 317 m waterline, 76.8 m flight deck, 40.8 m waterline beam, about 11.3 m draft — [Wikipedia: Nimitz class](https://en.wikipedia.org/wiki/Nimitz-class_aircraft_carrier). Navypedia gives 331.7 m overall and 78.5 m extreme breadth, a small conflict — [Navypedia](https://www.navypedia.org/ships/usa/us_cv_nimitz.htm)

**Hangar and flight deck**
- Hangar 208.5 x 32.9 x 8.07 m, four deck-edge elevators (21.4/25.9 x 15.9 m) — [Navypedia](https://www.navypedia.org/ships/usa/us_cv_nimitz.htm). Divided into "three bays by thick steel doors" — [Wikipedia: Nimitz class](https://en.wikipedia.org/wiki/Nimitz-class_aircraft_carrier)
- Flight deck angled at 9° — [Wikipedia: Nimitz class](https://en.wikipedia.org/wiki/Nimitz-class_aircraft_carrier). Island rises about seven stories above it — [FAS: CVN-68](https://man.fas.org/dod-101/sys/ship/cvn-68.htm)
- On the earlier Forrestal class, "carrying the strength deck at the flight deck level produced a stronger and lighter hull", making the armoured flight deck part of the hull rather than superstructure as on earlier US carriers — [Wikipedia: Forrestal class](https://en.wikipedia.org/wiki/Forrestal-class_aircraft_carrier)

**Catapults and arresting gear**
- Four catapults, C13-1 on Nimitz — [Navypedia](https://www.navypedia.org/ships/usa/us_cv_nimitz.htm). C-13-1 is about 99 m overall with a 94 m stroke. A straight slot in the flight deck holds a sliding shuttle, pulled by a steam-driven piston in a slotted cylinder — [Wikipedia: Aircraft catapult](https://en.wikipedia.org/wiki/Aircraft_catapult)
- Four arresting wires of 2 in cable connected to hydraulic rams below decks (three on the newer ships) — [FAS: CVN-68](https://man.fas.org/dod-101/sys/ship/cvn-68.htm); [Wikipedia: Nimitz class](https://en.wikipedia.org/wiki/Nimitz-class_aircraft_carrier)

**Armour and side protection**
- Figures for Nimitz are marked "presumably": belt 135 mm, flight deck 45 mm, hangar deck 50 mm, main deck 56 mm, three protected decks, box protection around magazines and vital areas, five underwater longitudinal bulkheads with the fourth at 76 mm — [Navypedia](https://www.navypedia.org/ships/usa/us_cv_nimitz.htm)
- 2.5 in (64 mm) Kevlar over vital spaces — [Wikipedia: Nimitz class](https://en.wikipedia.org/wiki/Nimitz-class_aircraft_carrier)
- Forrestal: belt 6 in (152 mm), flight deck 3 in (76 mm), torpedo bulkheads 3 in (76 mm) — [Wikipedia: Forrestal class](https://en.wikipedia.org/wiki/Forrestal-class_aircraft_carrier)
- Midway-class armour is published with frame numbers — [Wikipedia: Midway class](https://en.wikipedia.org/wiki/Midway-class_aircraft_carrier) (search summary only)

**Machinery**
- Two reactors in separate compartments, four turbines, four shafts, four bronze propellers 7.6 m across and about 30 t each, two rudders 8.8 m high and 6.7 m long — [Wikipedia: Nimitz class](https://en.wikipedia.org/wiki/Nimitz-class_aircraft_carrier). Propellers are five-bladed — [FAS: CVN-68](https://man.fas.org/dod-101/sys/ship/cvn-68.htm)

**References**
- [Wikipedia: Nimitz class](https://en.wikipedia.org/wiki/Nimitz-class_aircraft_carrier): captions "Hangar of George Washington during a replenishment at sea, 2009", propeller being refitted in dry dock. No section drawing. Licence per file.
- [Wikipedia: Aircraft catapult](https://en.wikipedia.org/wiki/Aircraft_catapult): captions "A C-13-1 steam catapult on USS Nimitz" and "Catapult elements of Charles de Gaulle, disassembled during a 2008 refit". Licence per file.
- [Navypedia: Nimitz](https://www.navypedia.org/ships/usa/us_cv_nimitz.htm): scale graphics and tables. No licence read.
- [Wikipedia: USS Oriskany](https://en.wikipedia.org/wiki/USS_Oriskany_(CV-34)): real carrier on the seabed, upright at 64 m, nicknamed the "Great Carrier Reef", with a captioned photo of Primary Flight Control from July 2008. Licence per file.
- [Global Security: CVN-68 design](https://www.globalsecurity.org/military/systems/ship/cvn-68-design.htm): named as a likely design source. The domain refused the fetch, so not read.

### Inferences
- `aircraft-carrier` at 420 studs is about 1.26 studs per metre: hangar 263 studs long by 41 wide by 10 tall, flight deck about 97 studs wide against a hull 51 wide, catapult troughs 125 studs long (30 percent of length).
- Signature at phone size: the **T section**, a wide flight deck on stubby overhang brackets over a narrow hull. Then the hangar as a huge dark tunnel, the island as a tower of stacked boxes, and the side protection as 3 or 4 nested walls (the real number is five).
- Draw **9 or 10 full bulkheads** and about **30 ribs** at a 14-stud pitch. Flight deck beams as a heavy transverse row about every 28 studs. Three bays in the hangar means two heavy door frames. Sections can follow the bays, with hull sides split from the flight deck.
- Catapults: 2 troughs at the bow and 2 on the angled waist. Show them as long, narrow boxes under the deck with a dark cylinder inside. Elevators: real carriers have 3 to starboard and 1 to port, which is general knowledge not confirmed in the pages read.
- Below the hangar: 2 reactor boxes, a turbine room behind each, 4 shafts running aft to the 4 propellers and 2 rudders. Those shaft lines make an exposed underbelly read clearly from a shark's view, which matters more here than on a plane.
- Palette: haze grey skin, oxide red below the waterline, dark hangar interior, thick primer-red or grey beams.
- Budget: skin is 6,188 of 10,000 (`creatures.md` line 351 lists it at 62 percent of budget), so this model has real room.

### Gaps
- No source gave a frame spacing or compartment count. Navy compartment numbers refer to frames, so spacing exists in public documents, but none was found. Newport News or NAVSEA drawings would settle it.
- Modern armour figures are estimates (Navypedia says so), which is fine for a cartoon.
- No section drawing of a carrier was found on an open licence.
- Catapult trough cross-section: only the length and the slot and cylinder arrangement were found.

## Sea mine, torpedo and missile (one line each)

### Takeaway
None of the three has much of a skeleton worth modelling under its low triangle budget. A cut through a sphere or tube showing one or two ring frames and a coloured core is enough.

### Cited Findings
- **Sea mine:** a steel sphere of two welded hemispheres (34 in, or 86 cm, on the WWI Mark 6), the charge cast into the lower half under a buoyant upper section, resting on a box-shaped steel sinker about 30 in (76 cm) square with a wire rope mooring cable on a reel — [Wikipedia: North Sea Mine Barrage](https://en.wikipedia.org/wiki/North_Sea_Mine_Barrage). Hollow lead horns stud the upper half — [Wikipedia: Naval mine](https://en.wikipedia.org/wiki/Naval_mine). Captioned image "A Mk 6 mine atop its anchor" and a labelled diagram of mine types are on those pages.
- **Torpedo:** a long tube about 5.8 m by 0.53 m (Mark 48) with a seeker, warhead, engine and pump-jet — [Wikipedia: Mark 48 torpedo](https://en.wikipedia.org/wiki/Mark_48_torpedo). The older Whitehead profile drawing names, in likely order, war-head, air flask, engine room, shaft tube, after-body and tail with contra-rotating propellers — [Wikipedia: Torpedo](https://en.wikipedia.org/wiki/Torpedo).
- **Missile:** a slim tube, Harpoon being about 3.8 m long, 34 cm across, with a 0.91 m wingspan — [Wikipedia: Harpoon](https://en.wikipedia.org/wiki/Harpoon_(missile)).

### Inferences
- `sea-mine` is a prop (at most 1,500 triangles), `torpedo` and `missile` are projectiles (at most 400, with dozens in flight). So reveal on these only if a shark holds one, and swap in a flat cut face: dark ring, bright core, one seam ring.
- Mine: bright yellow or pale core filling the lower half and dark empty upper half. This is the one with a simple, true and readable inside.
- Torpedo and missile: 2 or 3 seam rings at section joints, a coloured warhead section, a dark engine section. Length to width is about 11 to 1 on both.

### Gaps
- The pages read do not give nose-to-tail section order for the Mark 48 or Harpoon. The torpedo order above is inferred from a century-old labelled drawing.
- No sectioned photo of any of the three was confirmed.

## Signature members, low-detail frame counts and colours

### Takeaway
At phone size, the frame count should be set by what stays separate on screen rather than by the real count, usually one drawn frame for every three to six real ones. Red oxide, galvanised grey, aluminium grey, aircraft green, black rubber and rust cover almost everything.

### Cited Findings

**Colour sources (all approximate)**
- RAL to sRGB hex, approximate and not official: 3009 Oxide red #703731, 3013 Tomato red #9C322E, 3016 Coral red #AC4034, 2002 Vermilion #C63927, 9006 White aluminium #A5A8A6, 9007 Grey aluminium #8F8F8C, 7042 Traffic grey A #8F9695, 7045 Telegrey 1 #91969A, 7016 Anthracite grey #373F43, 7021 Black grey #2E3234, 7011 Iron grey #555D61, 7035 Light grey #CBD0CC, 6021 Pale green #86A47C, 6011 Reseda green #68825B, 1018 Zinc yellow #FACA30, 1021 Colza yellow #F6B600, 8001 Ochre brown #9C6B30, 8004 Copper brown #8F4E35, 8012 Red brown #673831, 8023 Orange brown #A65E2F, 8028 Terra brown #4E3B2B, 9001 Cream #EFEBDC, 9005 Jet black #0A0A0D, 9010 Pure white #F7F9EF — [Wikipedia: List of RAL colours](https://en.wikipedia.org/wiki/List_of_RAL_colours)
- Physically based reference colours, CC0, given as linear values and converted here to sRGB: Aluminum [0.916, 0.923, 0.924] #F5F6F6, Iron [0.53, 0.513, 0.494] #C0BEBB, Stainless Steel [0.669, 0.639, 0.598] #D6D1CB, Titanium [0.441, 0.4, 0.361] #B1AAA2, Zinc [0.808, 0.844, 0.865] #E8EDEF, Rust [0.181, 0.057, 0.017] #764423, Polystyrene (Foam) [0.8393, 0.8384, 0.841] #ECECEC. Metals are reflectance values at metalness 1, not painted colours — [Physically Based API](https://api.physicallybased.info/v2/materials)
- Rust as a named colour is #B7410E (183, 65, 14) — [Wikipedia: Rust (color)](https://en.wikipedia.org/wiki/Rust_(color))
- International orange: aerospace #FF4F00, engineering #BA160C, Golden Gate #F04A00 — [Wikipedia: International orange](https://en.wikipedia.org/wiki/International_orange)

**What each material looks like**
- Red lead primer is "a bright red or orange solid", used to protect exterior ironwork — [Wikipedia: Red lead](https://en.wikipedia.org/wiki/Red_lead)
- Mill scale on new steel is "bluish-black" — [Wikipedia: Mill scale](https://en.wikipedia.org/wiki/Mill_scale)
- Exposed galvanising forms zinc carbonate, "usually dull grey". New coatings can show a crystalline "spangle" — [Wikipedia: Hot-dip galvanization](https://en.wikipedia.org/wiki/Hot-dip_galvanization)
- Zinc chromate is yellow and was used widely on aircraft aluminium as an anti-corrosion primer, typically in wheel wells in the 1940s and 1950s — [Wikipedia: Zinc chromate](https://en.wikipedia.org/wiki/Zinc_chromate). A popular-press article says it is "yellow out of the box" and turns green with lampblack, and gives that as why new Boeing planes look green — [Jalopnik](https://www.jalopnik.com/1956597/why-new-boeing-planes-are-painted-green/)
- Boeing's BMS 10-11 Type I epoxy primer typically comes in green or yellow, with a distributor listing green — [Boeing distribution listing](https://shop.boeing.com/aviation-supply/p/515K011=5O) (search summary only). Sources conflict on which chromate pigment it uses, which does not affect the look.
- Rusticles have a smooth red outer surface and a bright orange core — [Wikipedia: Rusticle](https://en.wikipedia.org/wiki/Rusticle)

**Local constraints**
- Vehicles have at most 5,000 triangles with a 512² map, bosses at most 10,000 with a 1,024² map, props at most 1,500, projectiles at most 400 — `.claude/skills/stud-model/references/creatures.md`, lines 13 to 16.
- Existing skins: shark-cage 4,614, fishing-boat 3,811, mini-sub 2,528, attack-sub 2,700, helicopter 3,584, fighter-jet 4,018, airliner 4,728, big-sub 9,114, cruise-ship 9,452, aircraft-carrier 6,188 (body plus glass) — `.claude/skills/stud-model/references/creatures.md`, lines 295 to 304.
- "At phone size, the outline, posture, brows and mouth carry personality", and chrome and gloss get painted glints, because phones at low settings reflect little — `.claude/skills/stud-model/references/style.md`, lines 143 and 212.

### Inferences

**Draw counts** (real counts come from the entries above; all drawn counts are judgement, and triangle costs assume a box-section member costing 8 triangles a segment, so an 8-sided ring is 64)

| Vehicle | Studs | Real frames | Draw | Pitch (studs) | Signature that must read | Rough tris |
|---|---|---|---|---|---|---|
| Fishing boat | 32 | about 25 | 9 U-frames, 3 or 4 bulkheads | 3.5 | Ribs on heavy keel, white hold box, engine | 700–900 |
| Cage boat | 30 (35) | about 28 per hull, by analogy | 5 ribs per hull, 4 cross beams; cage 4 posts and 10 to 16 bars | 6 | Two-hull bridge beams; cage bars and floats | 700–1,200 |
| Mini-sub | 11.8 | none (no rings) | 2 hoops, 2 rails | n/a | Sphere and driver, skids, thruster rings | 300–500 |
| Attack sub | 40.9 | about 66 (D/6 rule) | 11 rings, 6 outer ribs where bitten | 3.7 | Rings on inner cylinder, reactor drum, shaft | about 1,100 |
| Big sub | 232 | not sourced | 16–20 rings per main hull, 6–8 on upper hull, 20 tubes | 11 | Two parallel hulls and the missile tube row | 3,500–4,500 |
| Helicopter | 38 | not sourced | 5 cabin frames, 1 mast pair, 4 truss bays | 5 | Mast and transmission, truss boom, skids | 700–900 |
| Fighter | 47.8 | not sourced | 9 frames (3 heavy), 4 longerons, wing grid | 5 | Frames over engine tube, curved intake, seat | 1,000–1,200 |
| Airliner | 152 | about 75 | 15 frames, 8–10 stringers, floor, 2 spars and 6–8 ribs per wing | 10 | Ring row with floor line, wing box | 1,400–1,600 |
| Cruise ship | 340 | not sourced | 9 zone walls, 9 decks, about 24 ribs | 14 | Stacked decks, zone walls, pods | 3,000–4,000 |
| Carrier | 420 | not sourced | 9–10 bulkheads, about 30 ribs, beam row | 14 | T section, hangar tunnel, island | 3,500–4,500 |

Rules behind the table:
- Make member thickness about 15 to 25 percent of the drawn pitch. Real frames are much thinner against their spacing (200 mm deep at 700 mm on the Type IX, 11 mm thick), but they would vanish on a phone.
- Put a frame at every section seam, so the skin appears to come off along real structure. Regular ribs make an irregular bite read as damage.
- Put something dark behind the ribs. Ribs against an empty, sky-coloured gap are hard to read, and a dark interior gives contrast from any angle.
- A skeleton needs no faces on hidden sides, as on the existing recipes that drop hidden faces (`creatures.md`, line 312).
- Most vehicle skins nearly fill their budget, so the skeleton likely has to be a separate mesh swapped in as sections go, or the vehicle budget has to rise. Worth a decision before anyone builds these.

**Flat colours for the map** (the mapping from material to these values is my judgement, using the values above)

| Material | Base | Shade or variant | Used on |
|---|---|---|---|
| Primer red, oxide | #703731 | Brighter for readability: #9C322E or #AC4034 | Ship and sub frames, below-waterline hull |
| Red lead (older, orange) | #C63927 | | Old trawlers, wreck variants |
| Galvanised steel, fresh | #A5A8A6 | Spangle speck #CBD0CC | Shark cage |
| Galvanised steel, weathered | #8F9695 | #91969A | Cage after wear |
| Aluminium | #A5A8A6 | #8F8F8C; painted glints instead of #F5F6F6, which is reflectance | Airliner, helicopter, boat, upper decks |
| Aircraft primer green | #86A47C | #68825B | Airliner and helicopter frames |
| Zinc chromate yellow | #FACA30 | #F6B600 | Bays on fighter and older aircraft |
| Bare frame, mill scale | #373F43 | #2E3234 | Unpainted steel, heavy machinery |
| Bare frame, ground or worn | #555D61 | Iron reflectance #C0BEBB as a glint | Edges, new cuts |
| Titanium | #B1AAA2 (reflectance) | Darken for flat map, e.g. #8F8F8C | Mini-sub cradle, fighter aft frames |
| Rust | #764423 | Bright patches #B7410E, core #A65E2F | Wreck variants, waterline |
| Insulation, foam (fish hold, ship) | #ECECEC | #CBD0CC | Fish hold, cold rooms |
| Insulation, aircraft blanket | #A5A8A6 metallised film | #EFEBDC plain film | Airliner, helicopter |
| Rubber (bladders, tiles) | #2E3234 | #0A0A0D | Fuel cells, sub skin |
| Wiring | #EFEBDC bundle | One or two accent stripes from #C63927, #F6B600 | Airliner ceiling and floor, ships |
| Wood | #9C6B30 | #4E3B2B | Wooden ribs, bulkheads, decks |
| Accent orange | #FF4F00 | #BA160C | Research sub sail |

### Gaps
- **Wiring colour:** no source was found. The value above is a plain guess and should be treated as one.
- **Aircraft blanket colour:** the sources describe metallised and plain film but state no colour. Batting colour is unsourced.
- **Syntactic foam:** no colour found.
- **Galvanised and primer hex values:** no reference maps these real finishes to hex directly. They are nearest matches among RAL colours, and the conversions themselves are marked approximate by the source.
- **Primer green on frames:** forum sources disagree on which green goes where, and the only high-quality statement is that BMS 10-11 comes in green or yellow. Which colour a given airliner's frames are was not confirmed.
- Triangle costs are estimates, not measured builds.

## How shipwrecks, boneyards and cutaways look with the plating gone

### Takeaway
A freshly opened hull and an old wreck read differently. New cuts show layers of decks and regular ribs, while old wrecks show rust colour, collapse and growth, and on some wrecks ribs outlast the plating (Peter Iredale). For a bite, shipbreaking and museum slices are the closest references, with wreck looks saved for variants.

### Cited Findings

**Deep wreck: Titanic**
- Bow about 140 m, buckled on impact with vertical steel columns bent into a C shape. Stern about 105 m with decks pancaked (none more than about 30 cm high) and "hull plating splayed outward" — [Wikipedia: Wreck of the Titanic](https://en.wikipedia.org/wiki/Wreck_of_the_Titanic)
- Rusticles are icicle-like, in ring layers with internal channels, smooth red outside and bright orange inside, growing about 1 cm a year and fragile to touch — [Wikipedia: Rusticle](https://en.wikipedia.org/wiki/Rusticle)
- Life on it: 28 species in one survey, including anemones, crabs, shrimp, starfish and rattails, with brittle stars and sea cucumbers increasing — [Wikipedia: Wreck of the Titanic](https://en.wikipedia.org/wiki/Wreck_of_the_Titanic)

**Beach and shore hulks**
- Peter Iredale was "steel plates on an iron frame", and "All that remains is the bow, a few ribs, and a couple of masts" — [Wikipedia: Peter Iredale](https://en.wikipedia.org/wiki/Peter_Iredale)
- SS Ayrfield: rusted, decaying hull with mangroves in the cabins and on the decks, branches spilling over the sides, and rust glowing orange at sunset — [Wikipedia: SS Ayrfield](https://en.wikipedia.org/wiki/SS_Ayrfield)
- Purton Hulks: silted wooden trows, steel barges and ferro-cement barges, in a "state of considerable decay" — [Wikipedia: Purton Hulks](https://en.wikipedia.org/wiki/Purton_Hulks)
- SS Maheno: "slowly corroding away", unsafe to enter, with photos from 2007, 2013 and 2023, useful for seeing plating loss over time — [Wikipedia: SS Maheno](https://en.wikipedia.org/wiki/SS_Maheno)

**Reef wrecks**
- SS Yongala "retains its structural integrity" as an artificial reef, with ventilators and railings collapsed since a 1981 sketch and 79 species recorded in citizen observations — [Wikipedia: SS Yongala](https://en.wikipedia.org/wiki/SS_Yongala)
- USS Oriskany sits upright on the seabed as the "Great Carrier Reef" — [Wikipedia: USS Oriskany](https://en.wikipedia.org/wiki/USS_Oriskany_(CV-34))

**Museum**
- Star of India is not a plating-off reference. Her "hand-wrought, riveted iron" hull is intact, nearly 100 percent original and kept seaworthy. She is useful only for riveted iron seen from inside — [Wikipedia: Star of India](https://en.wikipedia.org/wiki/Star_of_India_(ship))
- U-534 is sliced into four visible sections and U-1 has part of her side removed (see the submarine entry).

**Shipbreaking**
- Hulls are cut into sections of about 300 t, "starting with the upper deck and working slowly downwards", with torches. Beached hulls are cut in a zig-zag for stability, and windows are cut for ventilation and light — [Wikipedia: Ship breaking](https://en.wikipedia.org/wiki/Ship_breaking)

**Boneyards**
- Engines, most electronics, munitions and wiring are usually removed before scrapping. Many sites are dry desert, which slows corrosion. Named sites include Davis-Monthan, Pinal Airpark, Victorville, Mojave and Teruel — [Wikipedia: Aircraft boneyard](https://en.wikipedia.org/wiki/Aircraft_boneyard)

**References (images; descriptions from their file pages)**
- [Commons: Titanic wreck bow.jpg](https://commons.wikimedia.org/wiki/File:Titanic_wreck_bow.jpg): bow photographed by ROV Hercules, June 2004. NOAA, public domain.
- [Commons: Remains of the Peter Iredale shipwreck.jpg](https://commons.wikimedia.org/wiki/File:Remains_of_the_Peter_Iredale_shipwreck.jpg): 2019 photo by Rick Obst. CC BY 4.0.
- [Commons: Peter Iredale](https://commons.wikimedia.org/wiki/Category:Peter_Iredale_(ship,_1890)): about 40 wreck photos from 2004 to 2019. Licence per file.
- [Commons: Jafrabad Chittagong shipbreaking (6).JPG](https://commons.wikimedia.org/wiki/File:Jafrabad_Chittagong_shipbreaking_(6).JPG): documentary still from the Chittagong yards. CC BY-SA 2.0.
- [Commons: Chittagong Ship Breaking Yard](https://commons.wikimedia.org/wiki/Category:Chittagong_Ship_Breaking_Yard) and [Commons: Alang ship-breaking yard](https://commons.wikimedia.org/wiki/Category:Alang_ship-breaking_yard): yard photos, not itemised by subject. Licence per file.
- [Commons: Shipbreaking](https://commons.wikimedia.org/wiki/Category:Shipbreaking): by file name, "Beached vessel hull cut for stability", "Slicing of vessel hull using gas cutting", "The dismantling of I-33", "Oyodo being scrapped". Licence per file.
- [Commons: Ship frames](https://commons.wikimedia.org/wiki/Category:Ship_frames): as in the fishing boat entry. Licence per file.
- [Commons: KMEB Northwest Aircraft Boneyard.jpg](https://commons.wikimedia.org/wiki/File:KMEB_Northwest_Aircraft_Boneyard.jpg): airliners being scrapped for parts and metal, North Carolina, 2013. GFDL or CC BY-SA 3.0.
- [Commons: Mojave aircraft boneyard](https://commons.wikimedia.org/wiki/File:Mojave_aircraft_boneyard_(9317274790).jpg) (licence not read) and [Commons: The Boneyard Project, Pima](https://commons.wikimedia.org/wiki/File:The_Boneyard_Project_-_Pima_Air_%26_Space_Museum_(12958866264).jpg) (licence not read).
- [Wikipedia: Wreck of the Titanic](https://en.wikipedia.org/wiki/Wreck_of_the_Titanic): captions on the captain's bathroom with its tub full of rusticles, and "rusticles hanging from the hull", 2003.
- [Wikipedia: Rusticle](https://en.wikipedia.org/wiki/Rusticle): caption "Detached rusticles below port side anchor of the RMS Titanic".

### Inferences

**How a bitten-open hull should read**
- Layer the reveal from outside in: paint, a bright line of torn metal at the edge, primer-coloured frames, then dark interior. The bright edge says "just bitten", which rust and growth cannot.
- Save rust, rusticles and growth for old wreck variants. A boat bitten seconds ago should have clean primer, and rust only along the waterline if the vehicle is old.
- Bites push metal inward, while Titanic's stern plating splayed outward from the fall and pressure. So torn plates at a bite should curl into the hull, with one or two ribs bent or snapped at the deepest point (as with the columns bent into a C on the bow).
- Shipbreaking's stepped zig-zag edges suit blocky studs better than smooth curves, and it gives a reason for the pattern. Section edges can step along frames and stringers.
- Let frames survive beyond their skin, as Peter Iredale's ribs do, and leave a few hanging plates on the last rivet line. It makes the bare ribs look as if they used to carry something.
- Slices through many decks (Golden Ray, A300, U-534) look like layer cakes: this is what giant ships should look like when a whole section is gone.
- Stripped boneyard frames have no engines or wires. For the game, keep engines, wires and seats: an empty cage reads less well than one with things inside.

### Gaps
- None of these images was seen. Whether ribs are the main subject of the Peter Iredale photos, or decks are visible in the Golden Ray section photo, must be checked by eye.
- No source says how fast plating goes relative to frames in general. The Iredale description is one example.
- No high-quality written description of how sea life sits on wreck ribs specifically: the pages name species and reef status but not how growth is distributed. Marine growth colours were not sourced.
