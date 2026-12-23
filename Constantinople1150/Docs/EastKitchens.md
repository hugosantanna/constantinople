# The palace kitchens

First Hill campaign · east of Daphne · circa 1150

At the striped awning, the carved wheat ear marks the ration counter. Watch the bread carrier cross from the ovens. After the last daylight shift, a single timber frame draws linen down on all four sides of the counter. It rises again in the morning. The cloth uses the same clock as the shutters along the waterfront. The counter, its working hours and the hoist are artistic choices, grade D. The [neighbours' dialogue](EastTalk.md) is fiction.

Follow the two chimney pots from the Tribunal. The cookhouse opens through five arches. Look inside for firewood, baking peels, bread and low red pots. Across the lane a timber stair runs up to the room where the staff sleep. A common table sits beneath it. The small herb plot behind that house drains through channels between the beds.

The same street turns downhill towards the palace gardens. A shorter stair leads past fruit trees to the wine court, where baskets stand on the raised treading floor. Further east the delivery lane passes under the high walk to the Magnaura. Look up from the jars and beams of the seven-bay portico. The orange-red fruit trees on the terrace above mark the other walk.

## Evidence

* **C · People and fuel.** [Anagnostakis and Leontsini, p. 261](https://www.pomedor.mom.fr/sites/pomedor.mom.fr/files/documents/publication/Anagnostakis_Leontsini_2022.pdf#page=27) distinguish palace table service from the more explicit evidence for cooks accompanying an emperor on campaign. The latter account describes collecting fuel and preparing meals. It offers context for the kitchen work. It gives no plan of a fixed cookhouse at this address.
* **C · Pottery.** [The Corinth cooking-ware study, p. 186](https://www.ascsa.edu.gr/uploads/media/hesperia/25068016.pdf#page=4) describes a Byzantine type with a rounded red body, a thick rim and strap handles on the shoulder. The pots on the hearth and drying ledges use this comparison. Their clay colour, soot and contents are interpretations.
* **C · Wine and plants.** An elevated treading basin feeding a lower receiver, with steps for the pickers, occurs in [the Mahkemeağcin study, §§15–16](https://publications.dainst.org/journals/istmitt/article/download/4101/7895#page=11). That example is a rock-cut agricultural complex in Anatolia. Here the shape is adapted to a small masonry installation with a round receiving vat. The fruit, greens and herbs draw on the [First Hill garden references](FirstHillGardens.md#evidence).
* **D · Place and form.** The yards, room plans, roof pitches, chimneys, bridge, exterior stair, platforms, pipe spouts, eight beds, vessels, produce stands and planting are design decisions. Their location follows the game terrain and its existing buildings. The address, kitchen capacity, wine production here and survival of any specific room in 1150 remain unverified. See [Upper Palace](UpperPalace.md) and [East Gardens](EastGardens.md) for the wider precinct.
* **E · Activity.** Thirty residents have staged tasks. Twenty-five are daylight workers. The other five remain available after dark. Fourteen residents travel between stations, pausing and retracing their steps. The visits, food, tallying and exchanges are ambient. There is no new quest or inventory state. The ovens, press, taps, curtains and tables are scenery.

## Joins in First Hill metres

| Way | X | Y | Foot height | Where it goes |
| --- | ---: | ---: | ---: | --- |
| Western threshold | 16 | 274.9 | +0.176 | Tribunal and Daphne |
| Southern threshold | 65 | 355.5 | −4.150 | East Gardens |
| High walk | 106 | 202.8 | −7.470 | Magnaura reception |
| Lane under the bridge | 106 | 246 | −8.470 | Service street |
| Cask route | 106 | 317 | −9.740 | Eastern stores |

The high court follows the civic base, which ends near X 77.24 and Y 303. Its outer margin drops by several metres. The stair beside the older audience hall descends in three flights along the outside of the existing buttresses. At the crossing, a delivery passes beneath the deck that carries the visitor to the stairs. The lower portico has 7.338 m between its floor and the overhead terrace, before beams and lamps.

The surface over the deep vault stops at Z −2.55 throughout the protected footprint. No vault walls or earlier palace meshes are cut. Six-metre through routes use half treads at the top and bottom of each flight and continuous collision ramps. The outside stair to the sleeping room is narrower. Doorways into the cookhouse, common room, sleeping room, produce hall, wine annex and loading shed are open. The shuttered window openings have high sills and rails.

## Build and inspection

The existing campaign supplies palace stone, house textures, pottery, planted pots, ivy, herbs and orchard trees. The shared plants are instanced. A single pair of ovens uses the existing fire treatment and two instances of a thin smoke mesh. The campaign defines the smoke surface at build time.

* Run `east_kitchens.build(world)` in the East Gardens architecture pass, after the palace finishes and before joining the campaign actors.
* Run `east_kitchens.add(world, street)` with the street cast available, before the activity export. It restores the caller's random stream.
* `east_kitchens.walks()` supplies eleven inspection routes in absolute metres, including `KitchenReception` over the bridge and `KitchenDelivery` underneath it.
* From District after a campaign bake, run `python -B Tools/east_kitchens_check.py`. The check reads the signed meshes, compares the packed workers with `Activity.json`, checks the vault clearance and casts collision rays along all inspection routes and staff visits. Use the same District tree for the city art and campaign scene.
* For a visual review, stand on the delivery lane looking west under the arch, then turn north towards the three water spouts. Check from the top of the staff stair and from floor level at both hearths. Check the loft, casks and work benches after dark. The software geometry checks cannot assess Unreal's translucent smoke, fire shading, native crowd motion or frame time.
