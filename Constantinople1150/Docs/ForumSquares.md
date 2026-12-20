# Four markets and open courts along the Mese

**Development study, 19 December 2026.** The four courts provide flat routes for background residents and places to meet at a counter. The player still needs flight to inspect them. They have no collision, navigation, traversal or interactions. This pass leaves the Augustaion, Hippodrome, Palace, existing columns and district walks untouched.

## The spatial choices

Each site takes its centre and boundaries from the [landmark register](Landmarks.md). Near the monumental columns, the generator reads the upper faces of the original flagstones from the placed mesh. At Taurus the column lies about 55 m west of the study centre. The pavement fits around that particular base, including its rotation. The Bous court faces the southern branch and stops short of the Lykos reserve.

| Court | Centre in the church frame, m | Loops | Counters | Ledges | Character |
| --- | --- | ---: | ---: | ---: | --- |
| Constantine | −640.63, 386.97, 17.86 | 2 | 9 | 2 | Repaired annular pavement, inset marble diamonds, curved seating and shuttered bays behind the standing ring |
| Theodosius or Taurus | −1234.90, 632.20, 17.08 | 3 | 16 | 19 | Large paved crossroads, fragments of grouped carved shafts, tether rails and pockets of sheltered work on stepped platforms |
| Bous | −1992.47, 1096.33, −21.36 | 2 | 6 | 4 | Compact angled court with a plain worn road, trough and repaired workshop row |
| Arcadius on the Xerolophos | −2556.26, 1762.11, 5.36 | 2 | 4 | 7 | Quiet hillside gathering court with broken portico rows, trees, long seats and a clear line around the pedestal |

These are game coordinates and choices. A centre on the column may be occupied. Use the exported loops or counter positions for people.

## Evidence and chronology

A marks surviving physical evidence, B strong historical support, C an analogy, D an artistic choice and E a speculative survival or reconstruction. A grade for an object never establishes the dimensions or condition of its setting in 1150.

* **Constantine.** A for the porphyry drums and Manuel’s repair inscription. B for a circular colonnaded forum and its place on ceremonial routes. Columbia’s [Column of Constantine](https://mcid.mcah.columbia.edu/istanbul-documentation-project/column-constantine) distinguishes early testimony, the tenth-century ceremonies and later rebuilding. The statue fell around 1106. Manuel’s restoration belongs to 1143–80. The [column survey](https://www.thebyzantinelegacy.com/constantine-column) supports that interval. The standing marker’s restored capital by 1150 is E. The 1779 masonry base, fallen statue and conjectured relics are omitted. The small chapel at the foot of the column described in earlier ceremonies remains a separate research question. This pass leaves the plinth as found in the scene. The degree of portico survival, improvised counters, collars, curved seats and radial floor repairs are D.
* **Theodosius.** A for the west arch foundations, shaft pieces and carving type. B for the late fourth-century forum, its commercial role and recorded later damage. The [Istanbul Documentation Project](https://mcid.mcah.columbia.edu/istanbul-documentation-project/forum-theodosius) reviews the disputed perimeter, damage to the western arch, a reduction of the central opening and an eighth-century cattle-market transfer. It also distinguishes the loss of the original crowning statue in 480 and the later statue of Anastasius. The scene adds no crown or triumphal arch. Two truncated groups of four supports recall the archaeological arrangement. Their positions beside the open road, sizes, state of fracture and hand-designed teardrops are D. Survival as shown is E. The rails and dry trough hint at an older use without claiming a specific livestock market in 1150. The lost basilica and portico elevations have no reliable basis for exact reconstruction here.
* **Bous.** B for a named square in the Lycus valley along the southern route. See Raymond Janin, [Constantinople byzantine](https://djvu.online/file/ZwsaGp4VNPolV), 1950, p. 102, under *Bous*, and the [urban road study](https://istanbultarihi.ist/assets/uploads/pdf/konstantinopoliste-ulasim-218.pdf). Janin separates the bronze ox tradition from legends about its use and destruction. No ox or medieval execution apparatus is placed. The centre in the Atlas is C. The compact footprint, hardstanding, trough, vegetation and workshop condition are D. A specific twelfth-century stall location would be E.
* **Arcadius.** A for the surviving base, B for the original early fifth-century monument and loss of its statue in the earthquake of 740. The [Column of Arcadius](https://www.thebyzantinelegacy.com/arcadius-column) discusses survival of the pedestal, later records and the lost crowning figure. The shaft and relief bands remain the earlier schematic study. The court, preserved bays under repaired roofs, low seats and plantings are D. Their precise survival and any continuous market use through 1150 are E. No later Ottoman market plan was projected backwards.
* **Furnishings and surfaces.** C for a market vocabulary borrowed from the project’s [district neighbourhoods](Quarters.md). D for the actual design of cloth covers, timber joints, baskets and jars, counter stock and dye choices. The salvaged flags, paired borders, soil-darkened setts and lighter traffic bands are an interpretation of wear over time. The four sites do not establish a citywide paving specification.

No separate Amastrianon was placed. The Atlas has no independent reserve to distinguish it safely from neighbouring sites. The extent of each open court and its gap to the adjoining houses need review in the full city. Short approaches stop inside the reserved areas. Street continuity across those boundaries remains future work.

**Rights.** The scholarly pages and Janin are references for chronology and forms. No third-party photograph, measured drawing, plate, text, texture or mesh from those sources is included. The new geometry is procedural and original. Jars, baskets, trees and herbs reuse the existing district generators, including their registered foliage atlases. All 38 material names resolve to already registered district finishes. The inherited city anchors use the Atlas and its existing gazetteer provenance.

## Build and inspect

Call `forum_squares.build()` after `landmark_models.build()` and before housing. Keep the `SquareStudy_` prefix separate from the landmark registry. Each square saves three local-frame art meshes with suffixes `Bed`, `Stone` and `Trade`. The first two remain visible at distance. Trade details have a 560 m limit. The entire oriented bounding box of each mesh stays within its Atlas reservation, keeping the exclusion rules for adjoining lots stable. Obstacle hulls stay out of reserved throughways and the separate Taurus column reservation. Paving alone crosses those lines.

From the project directory with the normal district Python environment, the following commands use an existing landmark stage and its adjacent art files. The first command writes the trial only to `District/Checks/ForumTrial`. An equivalent stage from another local worktree can supply the same inputs.

```powershell
python -B District/Tools/forum_squares_check.py --stage District/Checks/Stages/Landmarks.json
python -B District/Tools/forum_squares_check.py --trial
```

After a full world export, run `python -B District/Tools/forum_squares_check.py` to read the published manifest and check the forum and original marker meshes in their exported positions. Results go to `District/Checks/ForumSquaresCheck.json`. The inspection route `ForumFlight` contains ten views including `UnderPortico`, `BrokenGate`, `TaurusMarket`, `ValleyTrade` and `Xerolophos`. The route file is generated alongside other district review routes. In the isolated trial it is inside the trial directory.

## Crowd contract

`District/Checks/ForumSquares.json` uses the church frame in metres with Z up. All positions are already transformed. Each record in `squares` has an `id`, `centre`, degree `yaw`, optional `marker`, three `meshes`, a `reserve` outline and `platform` rings. The first platform ring is the exterior. Later rings are original column cut-outs. The older Constantine pedestal and colonnade still exist within its disk. Avoid scattering actors using the platform polygon alone.

* `courses` contain unique IDs, `loop=true`, full clear `width` in metres and ordered `points` of [x, y, z]. Z is the finished walking surface. Join the last point back to the first. There is no duplicated closing point. The 2.00–3.20 m bands leave room for modest offsets from the centre line. Sharp turns still require suitable animation.
* `stalls` contain `id`, customer position `at` and `yaw` in degrees facing the counter. Position Z is at the feet. Each position is 2.34 m from the fitting origin with a clear 0.53 m radius free from every course and other customers. A forward probe at counter height tests the facing direction.
* `obstacles` give conservative convex footprints and top elevations of newly built fittings. `edges` give two endpoints on a finished ledge and the usable flat depth across that line. They are reference data for a later traversal pass. The narrow trough lips do not imply standing room. `terrainBelow` lists sampled minimum and maximum ground offsets under the main field. Where present, `approaches` describe short sloped extensions.

## Observations from the isolated trial

On 19 December 2026 the four generators emitted 12 art meshes, 180,600 triangles and 151 fitting groups. Two successive trials matched byte for byte across the twelve meshes and the flight and crowd JSON. The local join checker found no coplanar overlap involving the new meshes at its standard thresholds. The check included the three retained markers.

The geometric audit traced 120,239 vertical samples across nine closed loops in both directions, 32 exposed ledges and 35 customer positions. The loops total 1,211.034 m once around. The largest discrepancy was 6 mm at a recessed paving joint sampled in both directions. The minimum gap between the full bands of different loops was about 3.04 m. Both previous centre rays to Constantine’s column still reached it. Lanes, counter bearings and edge supports passed against saved triangles. Ground sampling on the main fields gave about 5.9–28.2 cm of fill above terrain.

Ten isolated CPU views informed the changes. The first Bous surface had a blocky line of pale patches, and the initial flag fields appeared uniformly brown. The second pass separated the continuous road from its cooler paving margins, added side passages and gave the existing ring posts stone mouldings. A foreground shaft prompted a slight shift to the under-portico camera. The local views used approximate light, sampled terrain and nearby house models. They do not establish Unreal lighting, overall performance, crowd quality or collision. The broad unbuilt gaps at the fringes of the reserved squares remain visible in flight. Full-scene day and evening review, moving people, connecting streets, collision and playable traversal are outstanding.
