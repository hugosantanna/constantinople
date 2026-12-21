# From the galleries to the household streets

An enclosed wax workshop stands on the uphill side of the market. Its stock enters through a service door. Under the canopy across the court one vendor weighs honey and another ties flowers. A visitor can follow the delivery route to the racks of tapers or descend through the garden landings. Three walks run along the hill at different heights. All seven main connections use the original First Hill metre grid.

## What is documented

**B for the earlier trades.** The tenth-century *Book of the Eparch* concerns trades in Constantinople. It mentions imported honey and describes wax and taper specialists working from dedicated premises. The reference suggested the yard, the separation of the counters and the distinct roles of the carrier and wax worker. See [the historical context from the University of Bologna](https://www.unibo.it/en/study/course-units-transferable-skills-moocs/course-unit-catalogue/course-unit/2015/384132) and the English translation of [chapter IX §6](https://brittlebooks.library.illinois.edu/brittlebooks_closed/Books2009-03/0001romlaw/0001romlaw.pdf#page=54) and [chapter XI §§1–3](https://brittlebooks.library.illinois.edu/brittlebooks_closed/Books2009-03/0001romlaw/0001romlaw.pdf#page=58).

**D for this design.** Those rules concern an earlier period. We have no evidence for this workshop, a garden market here in 1150, the flower stall, the wall heights or a particular family’s work. The craft processes, planting and local trade relationships are interpretive. The English route names are development labels. The displays suggest hand-offs between workers. The NPCs follow routes and pause. No goods change inventory.

The [garden brief](EastGardens.md), [palace surfaces](PalaceShore.md) and [Magnaura notes](EastMagnaura.md) give the context for the neighbouring sites. Existing household trades retain their own premises. This work adds no house numbers, landmark claims, changes to the terrain or removals from the earlier campaign.

## How the hill fits

The gate at the eastern end of the galleries meets a level landing. One stair descends to the market, the other joins the upper walk. Two orchard gates lie about 6.5 m and 8.9 m above the landscape directly below them. Each descent has two protected flights and a crosswalk through shaded side courts. Following the slatted pergola leads to the basket room. A quieter, lower route links the packing shed and spring. The final alley curves between the original household streets on their natural grade.

| Opening | X | Y | Floor Z | Width in m | Connecting route |
| --- | ---: | ---: | ---: | ---: | --- |
| Magnaura | 236 | 317 | −18.30 | 5.0 | SlopeHoney and SlopeUpper |
| Northern orchard | 216 | 364 | −13.60 | 5.6 | SlopeFlowers |
| Southern orchard | 216 | 437 | −13.60 | 5.6 | SlopeLaurel |
| Herb row | 293.421 | 304.490 | −25.362 | 4.2 | SlopeHoney to EastHerbRow |
| Studio street | 300.934 | 356.480 | −26.739 | 2.6 | SlopeFlowers to EastStudio |
| Loaf street | 291.062 | 399.506 | −26.639 | 3.3 | SlopeThyme to EastLoaves |
| Wreath street | 264.641 | 451.447 | −26.060 | 3.9 | SlopeLaurel to EastWreaths |

The four street heads keep their westbound angles of −166°, −167°, −165° and −171°. The paving follows the existing ground triangles and shares the 42 mm finish used for new household lanes. Its footprint is cut back against the neighbouring walkable area. No paving enters a household parcel. The dedicated stairs have individual treads over continuous collision ramps. Their lowest risers meet the native hillside. Retaining walls continue below the surface. The longest level run has open sight lines through a planted trellis.

## Building and inspecting

Call [east_slopes.build(world)](../District/Tools/east_slopes.py) once during the campaign assembly after the surface materials and the Quarters survey are available. Use `east_slopes.add(world, street)` on the same roster as the adjoining streets. Merge `east_slopes.walks()` into the district routes. As in the rest of the district, XY points inherit the preceding Z.

* [Roads](../District/Tools/east_slopes_roads.py) defines four terrain joins, two orchard stairs, branch gates and the protected approaches.
* [Market and chandlery](../District/Tools/east_slopes_stalls.py) uses the [woodwork, fabric and vessel helpers](../District/Tools/east_slopes_craft.py). The upper storeys have shutters and closed interiors.
* [Orchard landings](../District/Tools/east_slopes_orchards.py) carries the trellis, water stops, shaded benches and open basket room.
* [Service courts](../District/Tools/east_slopes_service.py) and [the lane edges](../District/Tools/east_slopes_edges.py) hold the loading shed, potted cuttings, matting stock, garden walls and lower fruit stands.

The isolated build emitted 17 mesh records including eight visual and collision pairs and a terrain-fitted paving mesh. They total 222,321 triangles before instancing. The build registered 793 placements, 30 lamps, 508.4 m² of draped surface and 14 roster positions. Twelve are daytime assignments, six move and two carry lights. The independent tracks include the wax carrier, lower pitcher route and two patrols.

### Local geometry checks

The local review folder is `Reach/Work/Campaign94/UpperPalace/Marmara/Slopes`. It contains `_Build.py`, `_Check.py`, `_West.py`, scene measurements and CPU studies. The fixture combines the previous C94Rel campaign, local household and Magnaura stages, and the orchard preview for its western seam test. The checks cover static geometry. The integrated game still needs its normal native pass for movement, actor avoidance, lighting and frame time.

| Check | Result |
| --- | --- |
| 19 new routes, five retained household walks, four arrival turns, 14 staff paths and extra early-stop checks on collision | 103,595 support samples on collision and 58,187 on visible surfaces. All passed. |
| Horizontal and overhead clearance | Minimum side ray 0.440 m on collision and 0.534 m on art. Minimum vertical opening 2.319 m on collision and 2.226 m on art. |
| Three western thresholds, sampled every 10 cm over 4.1 m | 2,142 positions across 5 m at the gallery and 2,394 across 5.6 m at each orchard per pass. No collision step. The visible sill rises 14 mm. |
| Both directions through the gallery and orchard seams | 3,348 collision samples and 3,348 visible-surface samples passed as far as 6.59 m into the adjacent courts. |

### Street-level views

| View | Eye XYZ | Target XYZ | Field |
| --- | --- | --- | ---: |
| Flower sellers | 263.22, 318.211, −18.60 | 258.355, 310.13, −18.697 | 76° |
| Stock and tapers | 259.607, 296.63, −18.60 | 254.821, 291.822, −18.749 | 78° |
| Shaded pergola | 241.263, 381.706, −19.25 | 241.127, 399.646, −18.77 | 71° |
| Orchard descent | 216.51, 364, −11.926 | 254, 364, −20.38 | 72° |
| Loading alley | 287.008, 315.407, −23.36 | 284.195, 334.84, −22.81 | 76° |
| Matting shop | 286.641, 321.343, −23.543 | 291.01, 324.199, −23.453 | 78° |
| Wax workshop | 261.168, 303.741, −18.60 | 258.71, 297.97, −17.937 | 74° |
| From the lower streets | 277.584, 395.64, −23.998 | 255.802, 394.279, −21.97 | 69° |
