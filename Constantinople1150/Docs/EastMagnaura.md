# Magnaura and the eastern galleries

The First Hill campaign keeps the Magnaura and the public Senate separate. Visitors approach the reception hall through the planted court. A courier can cross the same precinct from the bath to the stores without passing through the hall. The broken arcade has a roofed mason’s lodge and a work site in one of its gaps.

## Evidence and choices for 1150

* **B · The forecourt.** The ceremonial itinerary mentions the Anadendradion and people assembled in its two porticoes. It gives us the sequence of spaces. The pair of water basins, planting beds, spacing and pavement are design choices. See the passage on the Augusta and *De Cerimoniis* I.41 in Jan Kostenec, [Observations on the Great Palace at Constantinople](https://www.reading.ac.uk/gcms/-/media/project/functions/research/graduate-centre-for-medieval-studies/documents/rms200502-j-kostenec-observations-on-the-great-palace-at-constantinople.pdf?hash=2A9411CC4C2F0FBC92869651BD9661E4&la=en).
* **C · Identification.** Cyril Mango linked the Magnaura to Justinian’s Senate. Gilbert Dagron and Rudolf Stichel challenged that identification. Kostenec proposes another possible origin in the headquarters of the *magister officiorum*. His proposed terrace east of the Augustaion and northeast of the Chalke is about 32 m above sea level. His discussion leaves the building’s form and several possible phases open. See [Kostenec, pp. 44–46](https://www.reading.ac.uk/gcms/-/media/project/functions/research/graduate-centre-for-medieval-studies/documents/rms200502-j-kostenec-observations-on-the-great-palace-at-constantinople.pdf?hash=2A9411CC4C2F0FBC92869651BD9661E4&la=en#page=18).
* **C–D · The audience chamber.** We used the four interior supports and paired side rooms discussed on pp. 45–46 as starting points. The side rooms here hold correspondence, clothing and a bed. A raised, windowed hall with a hipped timber roof gives the secular building its own silhouette. A dome over four supports is one scholarly hypothesis. The roof, doors, carved borders, canopies and sight lines in the game are original interpretations.
* **B for the earlier motif, D for its use here.** Two stationary trees carrying six birds apiece near the dais allude to the gilded tree and birds in tenth-century audience accounts. Their duplication, decoration and continued presence in 1150 are artistic choices. This build makes no claim that automata worked there in 1150. See [Leiden Medievalists, Robots at a medieval court](https://www.leidenmedievalistsblog.nl/articles/robots-at-a-medieval-court-the-automata-of-tenth-century-baghdad-and-constantinople).
* **D · Ground plan and story.** Control points 3 and 8 in `Work/GreatPalace/Atlas/Control-points.csv` preserve the project’s debated Magnaura pin at (168, 199) and proposed older galleries at (196, 317). The first lies in the entrance garden. The extended hall fits behind it between existing buildings. At the campaign sea datum of −34.2 m the reception floor lies 25.98 m above the water. The 6 m discrepancy with Kostenec’s proposed terrace is deliberate. The existing hillside, entrances and protected structures constrain this layout. The bath under the hall, staff streets, washing shed, work schedules, fallen drum, stopped gate and repair frame are invented. There is no assigned historical disaster or dated ruin here.

### How to read the position

The fictional approach at (168, 199) plots about 67 metres east **and 117 metres south** of the Chalke in the campaign’s north-up view. [Kostenec’s proposal, p. 44](https://www.reading.ac.uk/gcms/-/media/project/functions/research/graduate-centre-for-medieval-studies/documents/rms200502-j-kostenec-observations-on-the-great-palace-at-constantinople.pdf?hash=2A9411CC4C2F0FBC92869651BD9661E4&la=en#page=18) places the building northeast of the Chalke. [Calahorra, pp. 5 and 8](https://assets.cambridge.org/97810096/75529/excerpt/9781009675529_excerpt.pdf#page=5) also discusses remains to the north. Our game borrows the ceremonial sequence and retains the existing, displaced garden pin. Label that pin as a proposed location in the game. Preserve the search area by Hagia Sophia for a future archaeological alignment review.

## Joining the precinct

Use the campaign generator after the [palace stone surfaces](PalaceShore.md) have been added. [east_magnaura.build(world)](../District/Tools/east_magnaura.py) emits paired visual and collision meshes through [palace_mason](../District/Tools/palace_mason.py). It preserves the three existing ShoreStructures groups and the houses by the uphill lane. For distant trees the filter tests the transformed canopy bounding rectangle against the union of occupied parcels. Check the returned `distantTreesReplaced` and `treesPlanted` against the current base bake.

Coordinates are in the game’s local metres. Z is the walk surface. The two downstream connectors each have a level, unobstructed 5 m centre strip.

| Connector | X | Y | Z | Form |
| --- | ---: | ---: | ---: | --- |
| Upper western threshold | 106 | 202.8 | −7.47 | 6.2 m approach to the garden |
| Secretarial street | 106 | 246 | −8.47 | 6.641 m cart road |
| Store yard | 106 | 317 | −9.74 | 6.589 m road |
| West lane from the hillside | 116.1 | 161 | −6.966 | 5.8 m sloping lane |
| East bath lane from the hillside | 217.5 | 161 | −14.73 | 4.45 m sloping lane |
| South gallery landing | 170 | 349 | −13.60 | 6.833 m including guards |
| East gallery landing | 236 | 317 | −18.30 | 6.8 m including guards |

[Terrace and doorway tools](../District/Tools/east_magnaura_craft.py) extend masonry into terrain. Stairs have individual treads over a smooth proxy. Each portal sill laps the seam by 42 mm. The walking surface stays level. The visible bronze rises by 11 mm. Small contents and textile folds are decorative. The furnished ground storeys are open to visitors. The upper timber floors are closed.

[east_magnaura.walks()](../District/Tools/east_magnaura.py) returns six paths. The first point supplies Z, and subsequent XY pairs inherit the last height.

| Path | What to look for |
| --- | --- |
| MagnauraHall | West gate, water garden, audience seat, side chamber and return through the south door |
| MagnauraStreets | Same threshold, descent to the offices, linen court, gallery and south landing |
| EasternGalleries | Western stores, intact roof, repair frame and two flights to the eastern landing |
| MagnauraBath | Western street, rear service steps, bath entry, marble screens and fountain below the hall |
| EastCouriers | Lower service road and a return into the gallery steps |
| MagnauraBackLane | Northern slope, two west-facing service rooms, washing shed and store junction |

Call `east_magnaura.add(world, street)` once on the shared campaign street index. Local positions and facing angles are defined in the same module. Torch indices are assigned by the parent roster. The isolated pass placed 21 people, 16 daytime jobs, 9 moving routes and 3 torch carriers. The assignments include a garden attendant, clerk and reception guard, a linen carrier below the hall, a receipt clerk on the quieter western route and a mason’s clerk under the open lodge.

## Inspection

| Eye XYZ | Look at XYZ | Horizontal field | View |
| --- | --- | ---: | --- |
| 134.12, 202.8, −6.54 | 175, 202.8, −4.61 | 69° | [Garden and approach](../District/Tools/east_magnaura_hall.py) |
| 176.75, 201.873, −6.54 | 199, 202.814, −4.296 | 83° | Hall from the main door |
| 193.88, 202.97, −6.54 | 201.2, 202.637, −5.74 | 66° | Dais and birds |
| 209.04, 202.86, −11.42 | 195, 202.8, −11.32 | 76° | [Lower bath](../District/Tools/east_magnaura_work.py) |
| 157, 246.63, −8.60 | 193, 246.5, −8.11 | 72° | Staff street |
| 174.53, 316.31, −11.32 | 206.88, 317.44, −9.87 | 75° | [Repair frame](../District/Tools/east_magnaura_galleries.py) |
| 235, 317, −16.62 | 189, 316.81, −8.70 | 73° | Eastern approach |
| 116.1, 286, −7.87 | 116.2, 264, −7.28 | 76° | [Back lane](../District/Tools/east_magnaura_lane.py) |

Local CPU evidence for this pass lives under `Reach/Work/Campaign94/UpperPalace/Marmara/Magnaura`. The checks use the previous C94Rel campaign and this precinct’s geometry in isolation. Run `_Build.py`, `_Check.py both` and `_Desks.py` there using the project Python interpreter with bytecode disabled. These are local review scripts. The shared campaign needs its normal joined geometry and native movement tests after integration. Offline images omit people and moving light.

* The main passes sample centrelines and offsets of 311 mm, with lateral rays at three body heights. A second collision pass allows early stopping at each turn. Resident tracks receive separate clearance checks.
* Each downstream portal has 2,856 vertical probes covering 5 × 5.5 m in both collision and visual passes. A ray exactly on the seam is part of the test.
* The independent room check tries each office entrance, both sides of split porches, the eastern linen and bath courts, the two western counters, all three entrances to the washing shed and the repair lodge.

The isolated bake recorded 11 mesh pairs with 596,390 triangles including proxies, 792 placements and 67 lamps. It replaced 19 distant trees and planted 32. The main passes reported 91,660 collision samples and 47,017 visual samples with no failed paths. The 43 supplementary entrances and approaches passed 20,790 samples per representation. The smallest sampled headroom was 2.334 m. The closest decorative prop came within 0.323 m of a supplementary approach centreline. The main and worker routes had at least 0.568 m of measured horizontal clearance on collision. These figures describe the paired build above. Moving actors and new adjoining architecture can change the result.
