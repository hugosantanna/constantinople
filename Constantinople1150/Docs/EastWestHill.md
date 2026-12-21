# Workshops below the Hippodrome

From the [western palace grove](EastGrove.md), follow the worn track beside the stands. A drinking trough and a hanging bridle mark the start of the row. Pass the wheelwright, then slip between the blocks for a view back toward the arena. The door beside each open shop leads to private quarters and stays shut. The counter, side aisle and workroom can all be approached on foot.

At the cooper, take the stairs across the slope. Look beneath the reed roof for the millstone. An oil press and a fruit stall face the lane. The gardener walks into the shared vineyard. Continue past the vines to the drying sail, then follow the timber stacks uphill to the cooper. The other way out of the sailmakers’ court reaches the winding road below the palace.

## What the evidence supports

**B · Setting.** The Great Palace stood beside the Hippodrome. Artificial terraces carried the complex down First Hill toward the Marmara. Daphne occupied the upper ground. See Alfredo Calahorra Bartolomé, [*The Great Palace*, p. 1](https://assets.cambridge.org/97810096/75529/excerpt/9781009675529_excerpt.pdf#page=1).

**C · Urban trades.** The earlier *Book of the Eparch* names bakers, grocers, leather cutters and people engaged in the cloth trade in Constantinople. See Speros Vryonis Jr., [*Byzantine Demokratia and the Guilds in the Eleventh Century*, p. 297](https://www.jstor.org/stable/1291195). This is a citywide comparison. It cannot locate a workshop on this slope in 1150.

**D · Reconstruction.** The three groups of buildings, steps, covered work areas, private doors, gathering places and planting pockets are a proposed way to use the vacant ground in the game. There is no excavated street plan behind these particular placements. The authored levels describe the playable model.

**E · Daily life.** The cooper, the vineyard errand, the meal under reed mats, work on the sail and the evening rounds are fictional arrangements. Workshop row, Press yards and Sailmakers are production labels. They make no claim about the names or exact extent of historic districts.

## Walking the model

The north junction is on the existing grove walk at (−89.482, 449.445, −1.502). The south junction is on street 638 at (−78.000, 692.150, −19.417). Coordinates are campaign metres. The existing land, streets, grove and arena stay in place.

| Foot inspection | Length | What to look for |
| --- | ---: | --- |
| HillCartRoad | 276 m | Both junctions, the upper row and the descent to the sail lofts |
| HillWorkshopCircuit | 263 m | A continuous loop from the cooper across the press yards and back by the long stair |
| HillWeaver | 52 m | Passage through the upper row and access to the loom |
| HillGrapeArbour | 62 m | Walk with the gardener from the middle court to the picking position |
| HillOil | 15 m | Side aisle at the oil counter |
| HillSailmaker | 10 m | Approach past the canvas bolts |

Washing and shutters are fixed. Look for the cooper working a loose iron ring, a sweeper, customers visiting more than one counter, a water carrier crossing the short press stair and a porter bringing wool up from the road. Of 23 assignments, nine follow return routes and two continue with lamps after dusk.

## Campaign handoff

- Call [east_westhill.build(world)](../District/Tools/east_westhill.py) after the western grove. The four figs reuse its existing stock. Five visible models have separate collision meshes. The two approaches and vineyard lane follow the inherited peninsula grade.
- Feed `walks()` into the First Hill foot inspections and `CAMERAS` into the view list. The 15 camera suggestions include `HillEaves`, `HillLoom`, `HillHoops`, `HillSailcloth` and `HillFromSea`. Add `WestHillTerraces`, `WestHillWays`, `WestHillUpper`, `WestHillMiddle` and `WestHillLower` to the exterior survey.
- Invoke `programme(post,go)` once in [east_work.programme](../District/Tools/east_work.py). It uses the existing work roles and lamp handling. [The vineyard](../District/Tools/east_westwood_vines.py) owns the picking line. Both the gardener and the inspection read the same points.
- The five pairs add 108,764 visible triangles and 5,342 collision triangles. Including 299 placements of existing meshes, the local scene has 309 placements and 373,710 placed triangles before distance culling. There are 12 local light sources. The housing pass adds no new sounds, texture files, character models or quests.

## Isolated checks

The CPU check used the campaign survey, a private assembly of the workshops and the adjoining western planting. Each row below was sampled against the visible geometry and the collision meshes independently.

| Sample set | Samples per pass | Largest absolute height error, visible / collision | Minimum side ray, visible / collision |
| --- | ---: | ---: | ---: |
| Six named walks | 11,174 | 0.122 / 0.061 m | 0.664 / 0.641 m |
| Fifteen workroom aisles and fifteen door approaches | 3,862 | 0.027 / 0.000 m | 0.558 / 0.547 m |
| Nearby grove paths and street 638 | 2,146 | 0.129 / 0.045 m | 0.812 / 1.285 m |
| Twenty-three work assignments | 4,755 | 0.087 / 0.061 m | 0.564 / 0.551 m |

All 159 named waypoints and the fifteen workrooms were connected to street 638 in a separate 0.20 m ground grid after a 0.40 m clearance inset. The work assignments also passed an isolated native roster serialization check. These measurements do not establish live frame rate, crowd behaviour or in-engine lighting. Review movement and dusk transitions in the combined campaign.
