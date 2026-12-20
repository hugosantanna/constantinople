# Fishing at Mangana, First Hill

Development notes, 20 December 2026. The campaign overlay adds daylight work to the east timber pier and uses the original isolated Porters house on the coast. The geographic reference for the landing is [Mangana](Mangana.md).

## What to look for

On the timber pier by the small skiff, one worker pulls a net to the spar as another works a wooden shuttle through a second net. The upper cords follow their hands. The panels outside the railing hang under their own weight with small floats and lead sinkers. The fixed gear remains when the workers leave. A porter takes the catch from the stacked creels to the sorting board at the shore end. The sorter lifts and turns a fish over the board. These are repeatable gestures. No inventory changes or quest starts occur here.

The isolated house keeps its existing door, dimensions and position. Follow the dirt path round its south side to see the fish tied by their tails, a second net drying, two barrels, coarse salt and a wooden scoop. The skiff rests on rollers above the edge of the water. The front yard remains open for the household trip to market.

| Review point | District metres from Hagia Sophia, X, Y, Z |
| --- | --- |
| East pier, working net | 456.731, −428.332, −32.929 |
| East pier, mending | 459.510, −428.964, −32.929 |
| Shore sorting board, worker | 443.946, −431.978, −32.932 |
| House door | 453.707, 254.438, −30.964 |
| Turn in front of the house | 449.600, 254.200, −30.944 |
| Shore access by drawn-up boat | 468.770, 249.610, −33.999 |

## Evidence and limits

* **B for the regional practice.** An earlier account describes food sent from Constantinople to Aphousia in the Sea of Marmara, including salted fish. The same discussion describes fishing with nets. [Anagnostakis and Leontsini, *Fishing and Fish Consumption in the Aegean Sea*, p. 291](https://www.pomedor.mom.fr/sites/pomedor.mom.fr/files/Anagnostakis%20%26%20Leontsini_2024-The%20Byzantines%20and%20the%20Sea.pdf#page=11).
* **C for the maritime comparison.** Archaeological gear from the eleventh-century Serçe Limanı wreck in southern Turkey included netting tools, floats and sinkers. [Galili and Rosen, PDF p. 6](https://www.ancientportsantiques.com/wp-content/uploads/Documents/PLACES/Levant/Dor-Galili2010.pdf#page=6). A [review of fishing in the Bosporus and Marmara, PDF p. 9](https://dergipark.org.tr/en/download/article-file/4062628#page=9) informed the choice of migratory fish, linen line and working groups.
* **D for the interpretation.** The hull, rigging, baskets, silver-backed fish, salt casks, tools, costume combinations, gestures, timings and bank path are original modelling choices. The characters use the district's existing human rig, finishes and body sources listed in [project credits](../CREDITS.md). External references informed the design. No images or meshes were imported from those publications.
* **E for this household and these jobs here.** The residents and their trade at this particular house and berth are fictional. The evidence above does not identify a specific historical fisher, vessel, route or working schedule in 1150.

## Integration

1. In `campaign_life.build` call `shore_fishing.build(street)` after general street casting. This reserves temporary model numbers and publishes the four quay workers. The lot is identified by the Porters house centre and door so reordering lots is safe. Optional `street.add` routes may then use `FH_VineCarrier` or `FH_FishDriver` independently.
2. In `campaign.build` after `residents` and `scenery`, assign `report['fishing']=shore_fishing.install(world,SOURCE)`. Update `report['residents']['sha256']` from `report['fishing']['visitsSha256']`. The merged motion library keeps the original visitor and household tracks byte for byte. Model numbers move in both route files and Activity.json. Visit numbers stay unchanged. All generated crew files live under Checks/Campaign.
3. The editor resolves `FH_` people and motion data from the campaign layout, and other models from the full city. The map serializes the resident mesh references, animation and route bytes through `APassers::CastResidents`.
4. At runtime the pier porter's `BasketLoad` bone carries the fish separately. His route heads from load stop 0 to delivery stop 7. The intended visible range is `N.Next` from 1 to 7 inclusive. The vineyard actor keeps the grapes in its basket. The driver's left-hand lead ends at model coordinates (29.3, 4.5, 102.1) cm. Rotate by heading minus 90 degrees, apply the actor scale and add the actor location to attach the moving line to the donkey. The market route, pack animal and native visibility use separate campaign code.

## Verification

From the project directory after a First Hill bake run `python -B -X utf8 District/Tools/shore_fishing_check.py --campaign`. Without the flag the check runs the editor's lookup expressions for both maps. The full check decodes actual clips and routes, checks the four mesh levels, hand contacts, supporting shoe, moving basket clearance and lead tip, and traces the quay, bank and house approach against collision. The grip check measures distance to the expected radius of each hold. It cannot detect every finger intersection.

Use the generated `FisherViews` and `FisherHouse` camera lists under Saved/DistrictReview for the Unreal review. Verify the fresh and returning basket, the lead during a turn, the route past an arriving player, the net and skiff from both sides, and the daylight transition. The offline tests do not check rendered material quality, runtime avoidance, package loading or the timing of the donkey trip.

### Isolated development run at `5f8b68c`

The offline fixture used the retained city with the four new workers, a sample grape route and a sample two-stop driver route. It exercised the same overlay builder and binary readers with the existing city meshes and relief available read-only. All six rigs decoded, including four mesh levels each, alongside 43 household schedules. The skinned end of the lead agreed with its target within 0.01 mm. The nearest sampled garment vertices cleared the moving baskets by 11.3 mm for fish and 10.01 mm for grapes. The largest supporting-shoe offset was 1.75 mm. An earlier run also tested both extra models separately and together, and a cut with neither.

| Ground survey | Points | Closest obstacle at waist or head height | Maximum difference from surveyed ground |
| --- | ---: | ---: | ---: |
| Quay workers and full carrying loop | 620 | 0.552 m | 2.93 mm |
| Door approach to beach | 372 | 1.025 m | 0.01 mm |
| First part of the market approach | 155 | 3.905 m | under 0.01 mm |

These measurements cover static collision, the encoded paths and the sampled poses. The through route to the market, weekday logic, art in Unreal and a packaged walk require the integrated city build.

## Pack donkey at the fish house

The fisherman leads a small dun donkey from his house to the market. Look over the hindquarters while he sets out, then turn to face the pair at the stall. The silver fish should fill both panniers on the outward walk. The wicker, handles and wooden toggles stay in place after delivery. Watch the hand, the slack in the lead, the breast strap across the moving shoulders and the stitched breeching under the tail. The animal has no independent route, dialogue, quest flag or collision. The journey and its weekday timetable belong to the driver's route.

**Evidence and invention.** The long ears, pale muzzle, short upright mane, darker dorsal cross and tufted tail use modern anatomical comparisons from the [Donkey Sanctuary handbook](https://www.aspcapro.org/sites/default/files/donkey-care-handbook-5th-edition.pdf#page=14) and [University of Kentucky](https://afs.ca.uky.edu/files/poster_mini_donkey.pdf#page=2). The four-beat walk follows the [equid gait review](https://www.frontiersin.org/journals/ecology-and-evolution/articles/10.3389/fevo.2019.00119/full). [Donkey Sanctuary Kenya](https://thedonkeysanctuarykenya.org/downloads_all/DONKEY_MANUAL_FOR_ANIMAL_HEALTH_PROVIDERS.pdf#page=97) informed the layers of the pack. These references were consulted on 20 December 2026. They supply no evidence of this individual at Mangana in 1150. The animal, blanket, tack and basket design are D interpretations. The household trade route and encounters are E fiction. The geometry and motion are original. Surfaces use the existing district fibre, cedar and wicker assets.

**Build and runtime.** Run `report['pack']=shore_pack.install(world)` directly after `shore_fishing.install` and before copying the final visits hash to `report['residents']`. It inserts one uncast model before the household suffix. Its three minimal clips hold the bind pose. `FFishPack::Bind(Models)` looks up the resulting model after crowd decoding. On a map without that driver the generator changes nothing. When no pack mesh is present, Bind returns false and Tick returns before allocating components or sampling the ground.

Use `FFishPack::Tick` with the owner's actor, driver feet, heading and scale, pack centre and heading, cargo and visibility flags, elapsed seconds and driver distance. Positions and range are world centimetres. Headings are world degrees. Call with visibility false when the driver vanishes. Keep the pack about 2.20 metres behind, with at least 1.30 metres across the route. The model in its rest pose spans 1.184 metres between the buckle heads and 1.625 metres from ground to ear tips. There is one poseable mesh. It moves with the route every visible frame. Bone solves and four ground probes run each frame under 8 metres, then at most 30, 18 and 10 Hz beyond 8, 16 and 32 metres. Shadows stop at 40 metres. A new load or return to view forces an immediate update.

**Offline check.** After a campaign bake run `python -X utf8 -B District/Tools/shore_pack_check.py --regenerate` with a C++17 compiler on PATH. This reads the four exported mesh levels and the crew and route files. It rebuilds the pack under a temporary directory, compares the content digest, compiles the same motion header used by Unreal and skins the exported hooves and lead against the test surface. Pass `--folder District/Art/Scene` to verify the untouched full-city case.

An isolated cut at `30e5bdf` retained all 43 household schedules. Across 1,190 synthetic frames the check exercised a 9.1 percent rise, 6.1 percent bank and turns of 1.80 metres radius, with the driver 2.20 metres ahead. An additional 444 frames exercise departure, a mid-step stop at the stall, transfer of the catch and the start of the return walk. Each sampled pose had at least two supporting hooves. At the sampled contacts the test measured less than 0.01 mm of drift per step and less than 0.01 mm of hand error. These measurements apply to solver updates on a plane. Terrain discontinuities, actual route timing, frame cost, real-time interpolation and packaged rendering require a separate Unreal walk.
