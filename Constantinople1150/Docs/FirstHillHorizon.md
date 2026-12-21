# The view beyond First Hill

The campaign keeps its original walking limits. Standing at the palace, the player can see the headland and the coast opening into open water. From the upper terraces, streets continue downhill, with the opposite bank of the Golden Horn and the ridges behind it in their surveyed directions.

## Where the view comes from

The [horizon builder](../District/Tools/first_hill_horizon.py) reads the full-city survey and the existing parcel ledger at bake time. The campaign imports a reduced outer landscape. It needs no full-city level at runtime. This is scenic geometry with no collision, gameplay tags, population, navigation routes or local lights. The street gates and the movement system retain control of the walking area.

* The original terrain triangles are divided along the same [boundary](../District/Tools/campaign_area.py) used by the campaign. Each side shares the cut positions, material mapping and both UV sets. The first 242 metres outside the boundary retain the original terrain sampling. Paving continues into successive blocks for roughly 157–231 metres, beyond which the ground is progressively simplified.
* Nearby houses inherit their positions, orientations, eaves and heights from the existing plots. The closest rows include timber courses, shutters and shadows. More distant streets keep windows before giving way to simpler roof profiles. Both transitions vary by plot. Fig trees and cypresses follow existing anchors. Across the Bosporus, reduced cottage silhouettes and groups of orchard trees share the sparse settlement anchors of the panorama.
* The ten landmark profiles use the existing positions and evidence grades. The [Kastellion study](Galata.md) supplies the size and disposition of the simplified fort on the far shore. The campaign omits the later conical Galata tower used in the separate showcase. Individual house shapes, trees and the treatment of the distant terrain are Grade D interpretation.
* The coastal water shares a boundary with the [campaign water cut](../District/Tools/campaign_mesh.py). A further six rings of vertices take the same material, metre scale and shoreline coordinates to a circular horizon at 26 km. At the remote ends of the original survey the terrain tapers below the water, outside the built skyline. The moving sky dome has a 30 km radius.
* [Living Sky](SkyCycle.md) gives the existing height fog a clear first 22 metres and a second thin layer at sea level, 34.2 metres below the church datum. Its colour warms briefly at sunset. Going into the fixed lighting desk restores the desk's fog settings.

## Verification

After the source bake and `python -B -X utf8 District/Tools/campaign.py`, run `python -B -X utf8 District/Tools/first_hill_horizon_check.py` from Constantinople1150. Use the existing Python environment with the same Embree bindings as the sightline checks.

The checker fires paired vertical rays on either side of the land cut and the dense sea rectangle. It also probes every quarter degree from four origins to 24.8 km, checks the ground height at each roof centre, verifies that tree and house bounds remain outside the playable limit, and rejects collision, distance fields and distant shadow casters.

The source study on 21 December 2026 used the enlarged 14-edge cut. It passed 38,836 land pairs with a maximum 3.27 mm height difference across a 12 mm strip. It passed 35,186 sea pairs and 28,800 long-range water samples. All 10,086 roof placements met the ground test. Its 92 unique meshes held 260,784 triangles and took about 16.2 MiB in the intermediate geometry format. The test used the prepared campaign terrain and an isolated bake of the outer landscape.

The initial East0360 review showed isolated dark rectangles above the opposite shoreline. The earlier panorama ranged from 1.1 to 1.79 times cottage size and had no tree cover there. A second geometry study reduced those buildings’ total projected area from 1,122 to 559 pixels in the exposed eastern section of the same 1360-pixel view. All 333 new tree centres intersected dry ground. Compare the distant treeline and water again under moving light.

Inspect the combined level separately from the dry street boundary, the palace waterfront, the upper terraces and above the roofs. Pan across the sea at dawn, noon and dusk. Check shore reflections, the waterline, sun glare, roof colour transitions, night haze and the absence of a visible rectangular edge. These runtime checks cover lighting, motion and streaming effects beyond the reach of the geometry test.
