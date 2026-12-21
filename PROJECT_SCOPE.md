# Constantinople 1150 · Project scope

## Current phase and stopping point

**21 December 2026 · First Hill street life and stables**

Give the streets of the playable [First Hill](Constantinople1150/Docs/FirstHill.md) distinct working lives. Follow the [owner’s art sequence](AGENTS.md#new-3d-artwork--owner-direction-21-december-2026) for new modelling. The first commission is an interpreted imperial stable near the palace polo ground. Keep the Nea, its gardens, the parade routes and the existing riding stable beside the bakery clear. Distinguish the enclosed court establishment from public facilities used by carriers and traders. Record evidence separately from invented sites and routines.

**21 December 2026 · [East Gardens and the Great Palace](Constantinople1150/Docs/EastGardens.md)**

**Tested on foot · Windows 6631f830a8.** See the [walking record, comparison views and open checks](Constantinople1150/Docs/EastVisit.md). All eleven listed East Gardens sites can be reached on foot. The count applies to public access. The district stays at this milestone for review.

Develop the whole playable neighbourhood around the palace, from its inhabited lanes and garden courts through the partly disused wing of Daphne to the imperial landing. Make this district recognisable by its own work, planting, materials, sounds and changes after dark. Keep the existing city connections open and leave the dungeon interior to its separate workstream. This is the current focus within the palace goal below.

**Owner’s direction · 19 December 2026 · Windows build 89 baseline**

Expand the walkable district **toward the Black Sea**, add the **Chalke** and the **Great Imperial Palace**, and **fix the Senate House**. These four goals define where to stop for now. Keep the existing Hagia Sophia district connected and playable throughout.

- [x] **Extend the district toward the Black Sea.** Start at the edge of the existing walk and continue along the Bosporus side in the direction of the Black Sea. Record the new endpoint on the map. Walk to it and back through connected streets without using flight or fast travel. The owner specified a direction and left the exact endpoint open.
- [x] **Add the Chalke.** Build 89 has a ceremonial approach and a gate hall ending at closed inner doors. Complete the gate as a passage between the Augustaion and the Imperial Palace. Check the approach from Hagia Sophia, cross the threshold on foot and return from the palace side.
- [x] **Add the Great Imperial Palace.** Continue beyond the Chalke into the palace precinct. Show how courts, buildings and interiors connect. Document the extent of the modeled complex, the accessible route through it and any conjectural rooms. Verify the palace on foot from the gate.
- [x] **Fix the Senate House.** Start with the existing building on the east side of the Augustaion. Record the faults before changing it. Check the porch, six columns, steps, roofline and alignment with the square. Compare the same views before and after repairs. Verify the approach from the square and the route onward to the Chalke.

**Before stopping**, run the connected route in a packaged Unreal build. Check daylight and evening, door and stair collisions, the third-person camera and the view at eye level. Revisit Hagia Sophia, the bakery and the well. Record the build, route, screenshots, performance, sources and unresolved problems with each item. Check off an item only after verifying it in the walk.

**Stop at this milestone for review.** The wider city remains the long-term aim. Wait for a new scope decision before starting the next district. Progress on the browser campaign or aerial study does not complete the four walking goals.

**Where to resume.** Follow the existing [Senate and Chalke routes](Constantinople1150/District/Tools/palace.py) and the [location guide](Constantinople1150/District/Tools/places.py). Survey the current walking boundary and take comparison views before changing the district. [Procopius, *Buildings* I.10](https://penelope.uchicago.edu/Thayer/E/Roman/texts/Procopius/buildings/1C%2A.html) describes the sixth-century buildings. Record separately what can be supported for 1150 in the [historical notes](Constantinople1150/Docs/HISTORICAL_SOURCES.md).

## Long-term goal

**Build a walkable Constantinople inspired by the city around 1150, during the reign of Manuel I Komnenos.** A visitor should be able to follow a street from the waterfront to a market, enter a shop, meet the people working there and continue on to a monument. We build this world a district at a time.

The first playable district surrounds **Hagia Sophia**. Its streets, interiors and working households set the standard for later districts. The citywide study gives us a place to plan routes, topography and landmarks before those places are playable.

[Explore the district](#what-you-can-explore) · [Choose a version](#versions-and-shared-assets) · [Restoration standards](#evidence-and-other-periods) · [Acceptance checks](#when-a-new-part-is-ready) · [Contribute](#where-to-contribute)

## Versions and shared assets

| Experience | What it covers | First visit |
| --- | --- | --- |
| [Unreal district](Constantinople1150/README.md) · Windows 89 | Architecture, public space, close inspection, moving residents and physical interactions. First- and third-person views. | Press **M** then **1**. Find the bronze doors and look back at the offering mosaic. |
| [Chronicle](Constantinople1150/Chronicle/README.md) · Browser development build | A fictional campaign using the district’s geometry. Includes dialogue, investigations, household work, staff practice, weather and sound. | [Prepare the browser version](DEVELOPMENT.md) and play *The Twelfth Loaf*. Use **F** to follow the route and **E** to speak. |
| [City study](Constantinople1150/City/Source/) · Aerial view | Terrain, coastline, landmarks and the relative positions of future districts. | Open [the local city study](Constantinople1150/Open%20City.html) from the checkout to plan a route. |

The district supplies the buildings, positions and street layout. Each game controls its own camera, rendering, interactions and saves. For example, Chronicle can show rain over the Mese while the Windows walk has its own daylight and evening controls. Track progress by place and by version.

## What you can explore

The current limits below apply to **Unreal build 89**. Future work is listed by place.

| Area | Current state | Longer-term direction |
| --- | --- | --- |
| Hagia Sophia and the Augustaion | Walk through the forecourt, the atrium, the narthex, the aisles and the nave. Visit the baptistery and the treasury. Look up at the upper gallery or inspect it in flight. Its floor is closed to walkers. | Review dimensions, sightlines, furnishings, light and access against the historical record. |
| Eastern Mese and side streets | Walk under the porticoes. Visit traders, workshops, a weaver’s house and the house by the well. Some façades are scenery. | Refine shop fronts, yards, thresholds, roofs and connections between streets. |
| Bakery on the Mese | The baker carries a batch between the oven and a covered board. A visitor can buy, inspect, stow and eat a loaf. | Improve how the staff and the queue share space with visitors. Extend the interaction to other trades. |
| Palace approaches, silk workshops and seaward views | Parts of the approaches and workshops can be visited. The far side of the palace gate is closed. The distant skyline establishes scale. | Open the route through the Chalke into the Great Palace. Further Hippodrome work belongs to the longer-term plan. |
| Wider city | A separate aerial study lays out the peninsula and major landmarks. | Extend the walkable network through other districts to the ports, Golden Horn, Blachernae and city walls. |

We call a place **playable** once a visitor can reach it in a tested build. Buildings visible on the skyline may have only an exterior.

## Three routes to check

| Walk | What the visitor should notice | How to review it |
| --- | --- | --- |
| Fountain court → vestibule → nave | Piers alternate with pairs of columns in the court. The bronze doors frame the offering mosaic. The upper gallery and two rows of bishops come into view from the nave. | [Compare the gallery measurements](Constantinople1150/Docs/Galleries.md) and [read the portrait sources](Constantinople1150/Docs/Tympana.md). Inspect the same masonry at ground level and in flight. |
| Augustaion → Milion → Mese | The column marks the square. The entrance to the street should be legible beyond the porticoes. The traveller can pass from an open square into a covered shop without losing the view to a pillar. | Check approach angles, the width of the passage, thresholds, lamp heights, camera clearance and the change in light. Read the [street evidence](Constantinople1150/Docs/HISTORICAL_SOURCES.md). |
| Bakery → well → weaver’s house | Trade, play, household work and through traffic share a lane. A visitor can accept or cancel a purchase, stop to greet someone or keep walking. | On the map (**M**), start at the bakery (**3**), well (**0**) or house (**4**). Repeat the [visitor checks](Constantinople1150/Docs/QUALITY_CONTROL.md) in daylight and after dark. |

## Standards for each addition

1. Make walking, running and looking closely comfortable. Check the camera near pillars, doors and stairs. Match footsteps to the character’s motion.
2. Help visitors find their way with bilingual place names, a local map and optional short explanations at landmarks. Keep the guides easy to hide.
3. Give each monument its own construction, signs of age, lighting and decoration. Check the wall mosaics from close by and at the scale of the room.
4. Connect the next walkable streets and interiors to the same district. Keep the larger city plan and the sources for each monument together.

## How the parts fit together

- **City** covers terrain, coastlines, water, roads, walls, gates, ports, districts and views between landmarks.
- **Districts** connect public squares to lanes, courtyards, homes, places of worship, markets and workshops. A route includes what a visitor can see, hear, enter and touch.
- **Monuments** have individual research records and editable models. Their doors, ground levels and surroundings must also work in the district.
- **Daily life** covers work, trade, worship, transport, clothing, voices and routines. People use their tools, move through the spaces and respond to nearby actions.
- **Shared craft** includes materials, lighting, sounds, furniture, animation and construction details. Reuse these across the city with variations appropriate to each place.

## How it should feel

Walk behind the visitor or switch to eye level. Move freely at human height. See where a stair has worn down, how a timber shutter closes and what is on a baker’s table. A short, unobtrusive prompt should appear when an action is within reach. Picking up an object should let the visitor see it in the light of that place. The surroundings should keep moving during the exchange.

The first interaction follows the work of a bakery from preparation to sale. The oven and the stock at the counter run on separate cycles. The one-coin price and three-coin purse are game choices. Test the worker’s feet on the floor, both hands on the peel, the dough on the blade, the loaf on the hearth and the handoff at the counter. A visitor who keeps walking should be free to pass by.

## When a new part is ready

1. Locate it in the city and identify the date, sources, conflicts and gaps. Record which features are proposals.
2. Build in metres. Connect the entrances to real paths and inspect the skyline, the street approach and close details.
3. Check the space in Blender and Unreal. Walk it in daylight and lamplight. Test stairs, collisions, visibility, hand contact, sound and movement.
4. Measure frame time, memory and loading on recorded hardware. Keep the current and previous playable builds. Retire the oldest local build when adding its successor.
5. Record the route, screenshots, open defects, asset credits and instructions for reproducing the work. Keep the next starting point on a tested edge within the current phase.

## Evidence and other periods

### Hagia Sophia and its precinct

Aim for **1150** inside the church and throughout its atrium, baptistery and treasury. Apply the same standard to doors, fixed furnishings, lamps, marble and imagery. Record a date, source and evidence grade for each feature. Check the date of later repairs before using modern photographs. Keep later additions out of the period model.

Grade the subject and its reconstructed appearance separately. The offering in the southwest vestibule survives. Its colours, the appearance of the lettering around 1150 and the way light strikes the gold in our model require separate judgments. For lost mosaics, use descriptions, fragments and dated comparisons. Label uncertain additions and keep them optional. In the nave, the evidence setting keeps the three portraits based on surviving mosaics and hides the eleven more speculative figures.

### Evidence scale

| Grade | Basis |
| --- | --- |
| A | Direct evidence for the feature |
| B | Strong support from several sources |
| C | Inference from a related example |
| D | Artistic choice |
| E | Speculative reconstruction |

A monument may have a measured plan and an imagined roof or interior. Record these separately. Treat later repairs and modern terrain as dated evidence. Preserve gaps and competing interpretations in the notes.

### Streets, households and stories

Beyond the precinct, use historical descriptions, plans and comparative buildings to guide construction and daily life. Details from nearby periods can inform a shopfront, a roof or a tool when their date and use are explained. Give each district a recognizable character through topography, trades, courtyards, materials and local routines. Reusable house parts should respond to the plot, occupation and resources of the household.

The [Chronicle story notes](Constantinople1150/Docs/ChronicleStory.md) separate the fictional disputes from historical claims. A character’s testimony can be mistaken. Keep the supporting research and uncertainty visible in the guide.

## Where to contribute

| Area | Start here | Check the result |
| --- | --- | --- |
| A monument or mosaic | [Historical sources](Constantinople1150/Docs/HISTORICAL_SOURCES.md) and [illustrations](Constantinople1150/Docs/lethaby-figures.html) | Compare a dated reference with the same feature in the model. Show both the approach and a detail. |
| A street, building or resident | [District build](Constantinople1150/README.md#rebuild-the-district) and [contributor guide](Constantinople1150/Docs/CONTRIBUTING.md) | Walk from a known landmark, cross the threshold and return. Check daylight, evening and crowd movement. |
| A Chronicle encounter | [Story](Constantinople1150/Docs/ChronicleStory.md), [characters](Constantinople1150/Docs/ChronicleCharacters.md) and [systems](Constantinople1150/Docs/ChronicleSystems.md) | [Rehearse the journey](Constantinople1150/Docs/ChronicleQA.md) in English and Brazilian Portuguese. Cancel, retry and reload the save. |
| Light, weather or sound | [Chronicle weather](Constantinople1150/Docs/ChronicleWeather.md) and [light](Constantinople1150/Docs/ChronicleLight.md) | Compare one camera in the street, under a roof and indoors. Include the hour, weather, viewport and rendering profile. |

Start with one place, object, historical question or visitor action. Name its location and date, list the evidence, explain what the visitor should experience and describe a way to check the result. For writing, separate what a person in the scene might say from the modern research notes. Keep English and Brazilian Portuguese visitor text together when available.

[Production sequence](Constantinople1150/Docs/MASTER_PLAN.md) · [Art direction](Constantinople1150/Docs/ART_DIRECTION.md) · [Historical sources](Constantinople1150/Docs/HISTORICAL_SOURCES.md) · [Quality checks](Constantinople1150/Docs/QUALITY_CONTROL.md)
