# Inside the Nineteen Couches

From the high stoa of the [upper palace](UpperPalace.md), look for a pair of silver-faced doors standing open. The first table on the right has a green wine jug. Follow the inlaid flowers to two shallow steps. Above the last table hang three empty rings. The heavy bowls rest on the table and two cloth-covered carriers.

The side entrance faces the service lane along the Hippodrome. From the street, enter through the open oak leaves and turn toward the high table. The next bay with daylight from the lane is a hatch. A cook waits beside the serving board. The lane continues past the hatch to the garden, so a visitor can still reach Daphne without entering the hall.

This is a **First Hill campaign reconstruction**. The visit imagines a small staff laying out the hall around 1150. Greet the six workers to hear their own [remarks about the preparations](EastTalk.md). The ropes stay raised. The ceremony itself is outside this visit.

## What the sources support

| Grade | Evidence | Choice for the walk |
| --- | --- | --- |
| A for the tenth-century account | [Liutprand of Cremona, *Antapodosis* VI.8](https://www.myweb.ttu.edu/jhowe/syllabi/Liutprand%20949.pdf#page=4) describes a Christmas meal near the Hippodrome. Guests reclined. He saw three heavy gold fruit vessels, purple-covered carriers and a lifting device with three ropes sheathed in gilded leather and ending in rings. He describes two vessels being lifted. | The player arrives during preparations. One fruit bowl is on the high table. Two more rest on the carriers, one still empty. The three cords descend through an open timber panel. Their spacing, the axle and this particular arrangement of the bowls are invented. |
| B for use into the eleventh century, E for continuity in 1150 | [Paul Magdalino, *Court and Capital in Byzantium*, p. 139 and note 33](https://brill.com/display/book/edcoll/9789004206236/Bej.9789004206229.i-444_007.pdf#page=10) considers the hall apparently active around 1040. He also notes the diminishing visibility of the older palace in the sources. | Whether the building, the furnishings or the lifting gear survived another century remains uncertain. The repaired pavement, worn gilt, covered tables and preparations are an interpretation of occasional reuse. |
| C for a comparative plan, E for this envelope | [J. M. Featherstone, *Space and Ceremony in the Great Palace of Constantinople under the Macedonian Dynasty*, p. 591](https://www.researchgate.net/publication/338739495_Space_and_Ceremony_in_the_Great_Palace_of_Constantinople_under_the_Macedonian_Dynasty) proposes nine recesses per side and a main apse. [Isabella Baldini and Salvatore Cosentino, *Rituali di corte*, 2021](https://cris.unibo.it/handle/11585/874676) instead favour a rectangular hall with couches along the perimeter and a terminal apse. | The existing game plan keeps the nine paired recesses and one high place. One curved bank and one table represent each group of diners. The project footprint is a placement decision. The references leave the exact dimensions and seating open. |
| C for period tableware | The [Byzantine and Christian Museum, Athens](https://www.byzantinemuseum.gr/en/exhibitions/48/permanent-exhibition/the-byzantine-world/29/aspects-of-public-and-private-life) describes twelfth-century glazed and incised wares. The Met dates its [*Bowl with Bird of Prey*, 1984.302](https://www.metmuseum.org/art/collection/search/466117) to the eleventh through thirteenth centuries. | The glazed dishes suggest the staff's ordinary service. Liutprand describes gold service at the Christmas feast. Nothing identifies this ceramic with the palace. |
| D for the design | The project provides the marble, linen, metal and wood finishes. | The drinking birds, patterned runners, cushions, side door, lamp brackets, window grilles, fruit selection and staff are original staging choices. The names of the jobs are fictional. |

The small bird dish uses the existing `SlipwareBird` surface from [the project’s vessel records](../District/Tools/shop_sources.py). The Met identifies the image as public domain under its [Open Access policy](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access). The profile and mapping for this version are in [the table geometry](../District/Tools/east_banquet_table.py). The article links above supply historical context. No outside plans, models or illustration files were imported.

## Footprint and checks

[The hall generator](../District/Tools/palace_banquet.py) retains the 30 × 85 m platform between X −88 and −58 and Y 265 and 350. The pavement is at Z 0.20 m, with the high place at Z 0.431 m. The west doorway opens at Y 320.5 m. The existing hatch remains one nine-metre bay farther along at Y 329.5 m. The complete city study is unchanged.

| [Walking check](../District/Tools/east_banquet.py) | What to inspect |
| --- | --- |
| `BanquetThreshold` | Walk through both silver leaves, turn in the first bay and return to the stoa. |
| `BanquetPublic` | Visit the first west table, follow the centre aisle and climb both steps to the high table. |
| `BanquetService` | Enter from the lane, pass through the small arch, visit the serving hatch and leave the same way. |
| `BanquetLane`, `TribunalOffices`, `DaphneStores`, `GroveDaphnePeristyle` | Recheck the older street, the portico, the stores below and the onward route. |

The six jobs include a wine carrier, a linen attendant, a cook at the hatch, a steward, a sweeper and a lamp keeper. The first five work in daylight. At night the lamp keeper still walks the eastern aisle.

Review the doors from `BanquetEntry` and `BanquetServiceDoor`, the long view from `BanquetTables`, the first place setting from `BanquetWine` and the high table from `BanquetHoist`. Inspect the aisle again in evening light. Offline geometry and roster checks cover the measurements and intended routes. The loaded game is the place to verify crowd avoidance, light, camera movement and the steps.
