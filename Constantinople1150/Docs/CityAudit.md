# Independent district audit

Development review, 19 December 2026. The [checker](../District/Tools/city_audit.py) reads exports without importing the generators. A successful check covers only the measurements named below. Historical plausibility still needs a reader, visual quality needs matched images and access needs a packaged walk.

## Reproduce

From `Constantinople1150` use the project Python environment after baking the scene, guide, routes and landmark register. The first command needs no bake.

```powershell
python -B -X utf8 District/Tools/city_audit_test.py -v
python -B -X utf8 District/Tools/city_audit.py
python -B -X utf8 District/Tools/city_audit.py --json
```

The tool writes to standard output. A failed check or incomplete input returns exit code 1. JSON includes the input record hashes, model pivot distances, route lengths in plan, nearest lot and road gaps, and terrain diagnostics. `--root` selects another `Constantinople1150` directory. `--core-only` limits the review to a bake made before the city stages. `--trial QUARTERS_ROOT LANDMARKS_ROOT` compares two separate studies using their local `District/Checks/QuarterStage.json` and `LandmarkMeshes.json`. These temporary manifests are optional research inputs to trial mode only.

## Residents and flight

The [resident audit](../District/Tools/city_audit_life.py) uses NumPy, Shapely, pyproj and embreex from the project environment. For a recorded run, supply the matching `crowd.csv` and keep `result.txt` beside it.

```powershell
python -B -X utf8 District/Tools/city_audit_life.py
python -B -X utf8 District/Tools/city_audit_life.py --route Garden --route ManganaWalk --spacing 1 --json
python -B -X utf8 District/Tools/city_audit_life.py --trace District/Saved/DistrictReview/Flight/crowd.csv --json
```

**Static coverage.** The first two commands test initial positions twice, with and without the daylight-only visits. Each straight leg is divided into cells up to one metre long. The midpoint probe looks all around and weights by distance. Warps contribute no length. `start12` uses a 12 m plan radius and 3 m vertical allowance at the feet. `course12` counts proximity in plan to any part of any eligible course, regardless of schedule. `clear12` and `clear24` require an open ray to an estimated head or torso point within the stated radius. `gap24` is the longest contiguous run of missed cells. A recorded course cannot establish that anyone passed a place at a particular time.

**Named views.** These use the authored camera 1.699 m above the recorded datum. The rectangular frustum assumes zero roll and 16∶9 unless `--aspect` overrides it. The first count uses the normal 69.3 m entry radius. The extra count covers empty views with an eligible start out to 120 m before flight selection, hysteresis or capacity. For scripted cameras such as Flight use the runtime trace. The [ray test](../District/Tools/city_audit_sight.py) uses fixed, untagged triangles in the export. It omits moving objects, proxies, flagged thin materials, cutouts, foliage materials, fire and waves. It ignores actor draw limits and treats both triangle sides as opaque. Head heights use bind-pose iris vertices or a seated estimate of 1.22 m, adjusted by actor scale. Neither sampled point tests animation, lighting, facial legibility or actual rendered pixels.

**Runtime.** Each sentinel starts a sample even if nobody was submitted. The reader checks visit indices, model indices, day flags and the visit count and CRC when present. A mismatched older flight recording failed against the 307-visit export. A missing checksum triggers review. This checksum covers the visit payload only. Use the same geometry export as the run. Output separates camera inclusion, unobstructed point samples, recent component rendering and movement. Displacement means a change of more than 2 cm in plan for the same visit on consecutive observations 0.05–0.8 seconds apart. Empty spans exclude gaps over 0.8 seconds and camera jumps over 5 m. The separate 24 m measurement counts any submitted actor within a 3D radius of the camera. It includes figures behind the walker or a wall. Read the distance and line of sight figures together. Sample counts include tagged holds. Results describe those observations only.

On the initial combined development export with visit CRC `511C7EFF`, 307 placements used 84 rig indices. Within 24 m the static clear coverage for ManganaWalk was 95.3% by day and 76.5% with day-only entries removed. The corresponding maximum gaps were 14.4 m and 75.1 m. The northern GardenWalk had full coverage in this test. The imperial Garden and Audience each had zero. None of the 14 QuarterFlight stops had a clear starting point inside the standard radius. One had a possible outer candidate. Retest after changing residents and inspect matching footage.

## What the original studies missed

In the isolated quarter study, 16,107 homes, 1,876 planted lots and 149,291 street triangles cleared all 87 original zones. **Eight of ten additional locations had an intruding lot or lane** under the planning distances below. The other two lacked explicit coverage. An apparent conflict concerns a design zone around a modern map hint. It does not prove a house intersects ancient masonry.

| Site or working identification | Cached point | Minimum radius | Initial lot gap | Initial road gap | Reason to hold the site |
| --- | --- | ---: | ---: | ---: | --- |
| Şeyh Süleyman | Q8082507 | 20 | 0 | 20.0 | [Municipal inventory](https://kulturelmiras.ibb.istanbul/identity-and-documentation-b/) records early fabric. A for site, C for the mausoleum interpretation. |
| St Andrew in Krisei area | Q608787 | 34 | 0 | 4.1 | [Columbia](https://mcid.mcah.columbia.edu/work/w0001599) distinguishes an early church from thirteenth-century rebuilding. B for the site. |
| Vefa Kilise | Q246275 | 25 | 2.5 | 97.2 | [Columbia](https://mcid.mcah.columbia.edu/istanbul-documentation-project/vefa-kilise-camii) identifies Middle Byzantine fabric. A for the standing location, E for a specific dedication. |
| Zeyrek cistern | Q116142628 | 37 | 8.8 | 18.7 | [Engineering study, fig. 2](https://www.iitk.ac.in/nicee/wcee/article/WCEE2012_2178.pdf) gives about 60.70 × 25.29 m and a twelfth-century attribution. A for documented fabric, B for period. |
| Hırâmî | Q1572506 | 17 | 1.1 | 51.4 | [Sunay](https://dergipark.org.tr/tr/download/article-file/113997) proposes a twelfth-century church. C for dating, E for its condition in 1150. |
| Sancaktar | Q514563 | 18 | 6.9 | 40.9 | [Columbia](https://mcid.mcah.columbia.edu/istanbul-documentation-project/sancaktar-hayrettin-mescidi) describes an octagon with disputed phases. A for the site, C for attribution to Gastria. |
| Gülhane botanical garden remains | Q135429361 | 25 | 0 | 2.1 | [Archival inventory, pp. 109–110](https://cdn.vgm.gov.tr/yayin/dergi/muhtelif/iyyscom.pdf#page=110) records a find in 1894. A for the report, E for identifying a church here in 1150. |
| Hodegon proposal | Q3407358 | 35 | 65.4 | 62.2 | [Text and excavation discussion](https://www.persee.fr/doc/rebyz_0766-5598_1994_num_52_1_1888?pageId=T1_125) supports the sanctuary. C for the proposed location. |
| Mangana eastern remains and cistern | Q135429377 and Q135430023 | 35 each | 3.2 and 70.5 | 15.6 and 61.7 | [Mangana complex](https://zenodo.org/records/12574168) included a monastery and other institutions in the eleventh century. B for the complex, C for these additional hints. They need not mark separate monasteries. |

All distances in the table are model metres. Radii are D planning allowances. Lot gaps include overhang allowances. For example the original lot at Şeyh Süleyman covered the pin, while the Vefa wall was about 3.5 m away and its lot about 2.5 m away. The test includes 21 further controls for major monuments. It takes each WGS84 geodesic from 28.98° E, 41.008333° N and resolves that bearing against the church axis. The cached [Wikidata points](../City/Research/sites-wikidata.json) are [CC0 structured data](https://www.wikidata.org/wiki/Wikidata:Licensing). Galata also uses [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) as documented in [Galata](Galata.md). Sources here inform interpretation. No publication images or copied models enter this audit.

## Revised quarter study

The revised 97-zone trial cleared all 31 point controls, including the ten above. It contained 16,010 homes, 1,873 planted lots and 674 scenic lane sections. The checker compared every scheduled top against actual stone vertices and areas. At the centres of 22 terminal edges across 577 stone panels, the largest drop to the underlying gravel fell from 495 to 147 mm. The largest absolute difference between any of 986 linked door datums and the adjacent lane apron was 137 mm. These are scenic probes. A connected walking surface, collision and animated foot placement need separate checks.

To repeat with the temporary inputs, set `--root` to the project holding the matching register. Pass `--quarter-trial STAGE PROTOTYPES` with the folder containing `Quarters.json`, `QuarterStage.json` and revised roads, followed by the folder holding the remaining binary prototypes. The second folder only supplies missing files. All loaded mesh hashes must agree with the stage. In a full bake, use the default combined check instead.

The underlying road mesh still had 683.3 m² over 30% gradient in 404,207.6 m² of projected surface. This includes gravel beneath stonework. The peak grade readout excludes faces smaller than 0.01 m² to limit sensitivity to rounding. All triangles count toward area and intrusion checks. Earlier parcel roofs and building hulls receive a separate overlap report in the combined run. Planning allowances can include underground works or whole precincts, so those counts require interpretation.

## Limits and findings

* **Geometry.** The checker reconstructs each quarter prototype's oriented bounds from indexed binary vertices, checks the separate joinery and tests every lot and baked lane face against registered polygons. The original tops lay 4.77–11.27 m above house pivots. Road wear reached 41.6% plane gradient near (−283, 399), west of the Hippodrome. Inspect this terrace before making a pedestrian route. The combined check samples terrain triangles under door pivots, lot corners and lane centroids. The isolated landmark manifest disagreed with all 14 local mesh hashes. A combined bake must be checked using its own world and meshes.
* **Church and palace.** The [Sussex catalogue](https://www.sussex.ac.uk/byzantine/mosaic/view/structure/id/286) supports the donor subject in the southwest vestibule. It cannot date every repair or reconstructed colour. [Procopius I.10.6–16](https://penelope.uchicago.edu/Thayer/E/Roman/texts/Procopius/buildings/1C%2A.html) supports the Senate porch and gate description in the sixth century. The game has four forward columns and two behind. Its western frontage is west in church axes, 33.5° north of geographic west. The audience hall, access and continued use of this Senate chamber in 1150 remain interpretations. See [historical sources](HISTORICAL_SOURCES.md).
* **Route records.** The earlier district supplied 454.15 m for Enclosure and 440.91 m for Embassy. Embassy starts in the square and then enters the chamber. ManganaWalk and ManganaDusk trace the same 1,455.64 m round trip to the Bosporus. The landing is about 628 m east and 78 m north of the church origin. Garden passed close to columns at (63.85, 219.3) and (63.86, 213.9). The nearest cells were outside the connected map for two short spans. Moving the three stops west to X 63.665–63.669 cleared those cells. All 92,828 samples across ten revised paths lie on the earlier connected grid. Retest the pawn after integration.
* **Skyline.** The [museum chronology](https://muze.gov.tr/s3/MysFileLibrary/566f7fe8-c812-421d-9baa-86e7bb228337.pdf#page=2) places the familiar tower in the fourteenth century and the restored roof in 1965–67. Keep the comparison distinct from the fortified waterfront. The 404.5 m separation is between model pivots. Neither a visible skyline nor a street surface establishes access.
* **Colour and residents.** [Dark](https://www.sciencedirect.com/science/article/pii/S0304418104000120) explains the limits of the street evidence. [Anaia church pigments](https://www.sciencedirect.com/science/article/pii/S2352409X17301360) are C for pigment availability. Residential washes are D and their prevalence E. Seven different roof material names do not prove an improvement in lit pixels. The earlier district visit file contains 248 placements, 94 multi-position paths and 74 placed rig indices. Counting eye triangles checks for missing geometry. Evaluate faces, animation and contact in the actual build.

The aerial study supplies planning hints. Only the game's exported meshes and routes support the static measurements. The auditor cannot certify a complete inventory of all Byzantine sites, every inherited building, a historical population or the quality of a packaged game.
