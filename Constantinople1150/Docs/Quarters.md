# Living quarters around the Mese

Development work, 19 December 2026. The proposal extends the scenery of the Unreal district around its existing pedestrian network. Treat the location of each new home as speculative. The twelve shops, existing residential plots and distant houses share the new domestic colour range. The church, palace, ceremonial buildings and the authored finishes of occupied homes keep their own recipes.

## What the material evidence supports

| Evidence | Use here | Confidence |
| --- | --- | --- |
| [K. R. Dark, houses, streets and shops in Constantinople](https://doi.org/10.1016/j.jmedhist.2004.03.001), fifth to twelfth centuries, published 2004 | Residential blocks and townhouses existed. The street plan and less prosperous houses remain poorly documented. | B for the broad urban types, E for the location of a particular household |
| [Exploring the Byzantine World, Houses](https://exploringbyzantium.gr/EKBMM/Page?id=36&lang=en&level=1&name=ypomeleti&sub=530&template=accessible) and [R. Ousterhout on middle Byzantine towns](https://smarthistory.org/middle-byzantine-secular-architecture/) | A mix of low courts and multi-storey buildings, ground-floor stores, timber, brick, lime mortar and stone. Use regional comparisons for irregular lanes and open yards. | C for applying these types to this neighbourhood, D for forms and dimensions |
| [R. L. Scranton, Corinth XVI, pp. 101–103](https://www.ascsa.edu.gr/uploads/media/oa_ebooks/oa_corinth/Corinth_XVI.pdf#page=113), medieval Corinth, published 1957 | Traces of whitewashing, ordinary windows and abundant curved tiles. The evidence does not establish a particular roof profile or exterior colour. | C for materials, D for roof shapes and weathering |
| [S. Demir, K. Şerifaki and H. Böke, Anaia](https://doi.org/10.1016/j.jasrep.2017.09.037), eleventh-century church paintings in western Anatolia | Iron oxides and green earth in lime suggest a range of muted earth colours. The building and use differ from domestic exteriors here. | C for the availability of these pigments, D for the washes and E for their prevalence on houses |
| [P. Ebeling and colleagues, Ashdod-Yam](https://repositum.tuwien.at/bitstream/20.500.12708/214404/1/Ebeling-2024-Advances%20in%20archaeomaterials-vor.pdf#page=3), late fourth or early fifth to late sixth century, southern Levant | A distant technical comparison for several clay fabrics and colours within a single roof assemblage. No painted tile motifs are transferred. | C for possible material variation, D for the five clay batches |

No source gives a measured citywide palette for 1150. The grey, pale green, pink and buff renders, the degree of sunlight bleaching, dark timbers, roof staining and individual repairs are artistic decisions. All new finishes use the project's own maps or existing CC0 inputs. See the [material recipes](../District/Tools/finishes.py), [tile generator](../District/Tools/fabric.py) and individual credit files under `District/Art/PublicDomain`. No published image, map tile or article text enters a mesh.

## What looked orange

The 19 December development baseline at `a75b71b` had 262 ordinary plots, 243 with an upper floor. Its nine first upper-floor materials all had red at least as high as blue at the median. The default morning light preset is 5060 K. The daylight comparison preset is 5220 K. Both remain unchanged.

The source-map check takes every twelfth texel in each direction. It applies the linear tint to the median and returns rounded sRGB values. These exclude vertex shading, lighting and tone mapping.

| Earlier surface | R | G | B |
| --- | ---: | ---: | ---: |
| Fresh pan and cover | 159 | 84 | 56 |
| Dark pans | 134 | 78 | 55 |
| Pale pans | 170 | 96 | 64 |
| Distant house tiles | 146 | 81 | 43 |
| Distant shaded tiles | 112 | 62 | 30 |
| Old brick | 160 | 129 | 104 |
| Honey wash | 188 | 159 | 110 |

Two v89 flight frames at 1680 × 947 supplied a separate check in lit pixels. In the view from (−108.69, 139.57, 64.35), the sampled roof was (153, 86, 57), the shadowed wall (73, 56, 44) and the large empty ground plane (140, 91, 56). From (17.93, 114.82, 36.91) the distant arcade roof was (192, 124, 85) and its wall (189, 145, 108). Each sample is a small rectangle identified in the script. The second arcade is a background reference. Comparisons need matching light, view and object identification as new buildings can obscure those pixels.

## Repeating the test

From `Constantinople1150`, point the first command at the baseline District folder before regenerating it. Build the revised scene from the start or from the Material checkpoint. Later cached stages already contain the former shop meshes.

```powershell
python -X utf8 District/Tools/quarters_palettecheck.py --district ../baseline/District --record District/Checks/HouseBaseline.json
python -X utf8 District/Tools/quarters_palettecheck.py --compare District/Checks/HouseBaseline.json
```

Add `--flights gate.png court.png` for the two original frames in that order. A targeted reconstruction of the twelve shops, twelve distant shells and 262 existing plots preserved the 160 mesh position, normal and triangle-index digests and all plot fields except declared finishes. The six new plaster colours were assigned to 106 first upper-floor walls. The original 71 exposed brick upper walls remain. The 29 occupied plots retain their specified fronts and roof choices. This is a construction check. Inspect `Rears`, `Stoa`, `WellLane` and high views in Unreal for daylight and evening colour before approval.

## Beyond the walk

The first development pass reuses the metric study in [districts.py](../City/Source/districts.py). Its 1150 seed partitions the old city along estimated routes. The streets, spacing, grades, demographic distribution and exact number of dwellings are conjectural. Nothing here measures population. The division into family plots, mixed low and multi-storey housing, workshops and planted courts uses the regional comparisons above at grade C. Individual architecture and setbacks are D. The exact placement of any household, footpath or roof form in 1150 is E.

[The planner](../District/Tools/quarters_plan.py) rotates those blocks by −33.5° about Hagia Sophia. It fits variable frontages and setbacks to whole block edges before testing the gardens. It draws more open ground on the western hills and thins the ridge around the Acropolis institutions. Each oriented envelope must lie inside its source block, stay clear of neighbouring envelopes, pass ten ground samples, respect grade and avoid the landmark register, earlier structures and protected views. The old StreetEnd and eastern curtain have explicit masks because a single mesh bounding box also contains large tracts of empty land. The palace and racecourse remain reserved. Galata has its own reconstruction.

[The houses](../District/Tools/quarters_models.py) share wall, tile, timber and leaf materials with the district. Lower floors use exposed stone, brick and plaster. The upper walls change wash, windows, eave height and grain. Some fronts have iron bars, timber rails, loading hoods or arched doors. Twenty-four hillside types retain the silhouette at distance. Twenty-four closer types have detailed fronts with secondary fittings removed at 130 m. Four garden types have a lighter distant set. Each instance uses an independent width, depth, orientation and foundation level. The [street surfaces](../District/Tools/quarters_roads.py) follow the same terrain diagonals as the city. Category-one routes span the hills. Category-two wear concentrates within about 870 m of the western approach. Category-zero ceremonial routes stay with the landmarks.

### Reproduce and inspect

Run [quarters.build](../District/Tools/quarters.py) from the district build after ground, blocks, landmarks and palace. The existing relief and horizon arrays in `City/Build` are inputs. Story and camera data stay in the original scene. From `Constantinople1150` run this check against the resulting scene.

```powershell
python -X utf8 District/Tools/quarters_check.py
```

[The check](../District/Tools/quarters_check.py) reads the generated `District/Checks/Quarters.json`, actual placed transforms, material slots and the serialized roof, lane and stair triangles. It checks wet ground, lots, neighbours, protected sites, older actors, trim distances, road coverage, survey error and four camera positions along the roads. Use `--manifest` for an alternate local scene with matching meshes. Review `QuarterFlight` in Unreal. Check the west and south edges of the previous build, a close approach to a domestic lane, the eastern ridge, skirts of the Hippodrome and the western hills. Repeat at dusk before approving colour. The survey records each garden and house with a stable block and seed, model, seven-number Unreal pose in district metres and plan envelope. Houses also include an oriented wall footprint, threshold, facing point, roof form, four eaves, two ridge endpoints and the three principal finishes. Street records carry source number, category, nominal wear width, polygon with holes and the surviving centre lines.

On 19 December an isolated trial against the prior Blocks scene and the initial 87 reservations generated 16,107 houses, 1,876 courts and 672 street sections. The revised street axes totalled 89,513 m. Every roof corner and ridge end agreed with a serialized tile vertex to better than 0.01 mm in local metric coordinates. Cutting the roads where the original BaseGround plane breaks the terrain kept the gravel surface 27 mm above it at triangle centroids. The join scanner reported zero coplanar overlaps in a prototype test with mounted trim, lanes and steps. The trial used 82 models and 18,996 placements with 2,922,510 triangles including 698,856 in distance-limited trim. Adding ten test exclusions in a separate trial removed 97 houses and three planted courts while preserving every survey check. Both tests measured generated geometry. Final counts depend on the integrated reservations and service ranges. Unreal images, lighting, performance, full-scene joins and walking routes need combined verification.

### Doorways and steep ground

An isolated camera check showed slivers of turf at T junctions and doors separated from the lanes. The revised wear reaches the older street, follows small irregularities near the walk, then fans outward from individual steps. Herb troughs and linen shades on counters vary the nearer fronts at grade D. In the trial 986 of 1,011 near houses had a direct unwalled link. The optional lot field `access` contains the street number, zero-based street section and a short line normal to the threshold. Absence of this field means no direct path passed the clearance test.

[The stonework on the steep lanes](../District/Tools/quarters_steps.py) distinguishes a climb along the street from a strong crossfall. Flagstone shelves run along a bank. Individual stone treads step up the steeper climbs. A kerb edges the exposed side. The unbroken gravel underneath retains the visible connection at junctions. These are D interpretations of constructed routes over modelled ground, E for their precise locations. An independent check found a lip of up to 495 mm at the centre of the earlier terminal edges. The revised flights turn towards the contour and the last flags ease into the existing bank. The isolated test produced eight flights and three shelves with 577 panels. The longest flight had 100 treads. The largest adjacent rise was 183 mm and the largest difference at a terminal centre was 147 mm. Each street with such work has a `stone` list of runs, each with a `kind` and ordered XYZ quadrilaterals. The check tests these against the paved footprint and actual mesh. A future walk still needs verified transitions at both ends. Across the strongest crossfall an exposed downhill edge can stand almost a metre above grade.

### First candidate for a playable street

The long section of lane 2541 runs from (−152.32, −107.68) through (−251.90, −8.36) to (−274.26, 12.05), beside route 4. The old ground-walk survey places the closest reachable sample at (−135.112, −68.064), about 40 m from its side. A future passage through the NorthPerimeter stage near plots 095 and 120 could turn behind the existing row via (−145, −72) and (−148, −88). Those positions are design anchors. The perimeter is closed today. A shorter approach from the Mese would cross the Basilica reserve.

The new streets and buildings are exterior scenery. They add no collision, artificial movement links, residents or accessible interiors. Promotion needs an approved opening in that older edge, explicit paved ground, walls and roof collision, threshold and climbing tests, resident routing and a continuous Unreal walk. The eaves and oriented wall outlines document the geometry to start that work. They do not establish that a gap can be jumped.

### Furnished neighbourhoods

[Brigitte Pitarakis on the gardens of Constantinople](https://e-book.fwf.ac.at/api/object/o%3A2136/download#page=40) discusses a twelfth-century reference to cypresses at the Pantokrator and garden cultivation around the Holy Apostles. Both are useful B context for urban planting. The evidence for dense central vineyards is substantially later. Use C for domestic trellises and small cultivated spaces by analogy. The named model types Fig and Cypress describe the intended silhouettes. The actual leaf and twig textures are existing garden and pine references, so neither type constitutes a botanical identification. The troughs, exact vine training, goods, drying lines and stripes on the linen shades are D. Their particular locations and owners are E. See also the [project's evidence notes on households and gardens](HISTORICAL_SOURCES.md). No published illustration was traced or imported.

[The twelve original groups](../District/Tools/quarters_yards.py) combine produce in wicker panniers, water jars, herb beds, a paling, drying linen, striped work shades, timber vine supports, low fruit trees and paired cypresses. [Placement](../District/Tools/quarters_furnish.py) follows the front, return or rear of an actual house inside the same source block. A second pass seeks pockets along the lanes of the first hill. The resulting `furnishings` array records the source block and house seed, kind, position, model, actual pose, cull distance and complete oriented envelope for every group. The protection checks include every prior site and actor exclusion. They also test the lane polygons, lot envelopes, other furnishings, a clear radius of 0.82 m around the approach to the door and 1.86 m around the inspection cameras.

The 97-site trial against the integrated Landmarks checkpoint placed 1,470 groups. The prototypes used 3,740 triangles, 61 material slots across 12 models and no new surface recipes. Placed triangles totalled 445,052 before the 96–540 m distance limits. These counts describe the input to instancing. They are not measurements of draw calls or frame time. The trial retained 16,010 houses, 1,873 courts, 986 direct door links and 674 lane sections. The check found no clearance or survey errors. The join scanner found no overlaps in the enlarged, rotated furnishing prototypes. An isolated CPU view showed the need to use the twig region of the foliage atlas, now corrected. Inspect the finished scene at the `QuarterFlight` low stops and at (−221.27, −38.91), looking 78° towards the counter, and (−240.70, −19.48), looking 8° along the arbour. Both extra views use an eye height of 1.95 m above local grade.
