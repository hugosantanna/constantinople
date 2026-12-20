# The lane outside St George at Mangana

These six buildings give the residential approach to the monastery a different silhouette and a visible working life. A visitor can recognise the herbalist by the two hanging scale pans, see what the cooper is working on and find the lodging by its arched gallery. The bakery, monastery and street layout have separate authorship. This is a development asset set for the First Hill campaign.

## What the evidence supports

| Grade | Basis and limits |
| --- | --- |
| B for mixed use, C for applying it here | [Ken Dark, houses, streets and shops in Constantinople](https://www.sciencedirect.com/science/article/pii/S0304418104000120) surveys the evidence from the fifth through twelfth centuries. [Robert Ousterhout on Middle Byzantine towns](https://smarthistory.org/middle-byzantine-secular-architecture/) discusses dwellings and workshops sharing a street, the scarcity of surviving houses and a twelfth-century account of several households sharing one building. |
| C for materials, D for construction | [Exploring the Byzantine World, Houses](https://www.exploringbyzantium.gr/EKBMM/Page?id=36&lang=en&name=ypomeleti&sub=530) and the regional comparisons in [Living quarters](Quarters.md) inform the use of stone, plaster, timber and fired clay. The roof pitches, gallery, shutters, relief arches, colour mixes and wear are design choices. |
| C for comparanda, D for the wares | The Met's [glazed bowl](https://www.metmuseum.org/art/collection/search/463404) dates to the twelfth or thirteenth century. Its [incised bowl](https://www.metmuseum.org/art/collection/search/812957) has a broader tenth to thirteenth century date. The turned profiles, coloured rims, handles and arrangement of the vessels here are original designs. |
| E for individual properties | The six households, exact locations, dimensions, use as guest lodging, trades, work tools, hanging lamp, plant emblem, cloth patterns and door fittings are invented. These sources do not establish a specific frontage or a route from this lane to the pier. |

The geometry is authored in [monastery_fronts.py](../District/Tools/monastery_fronts.py) and [monastery_front_work.py](../District/Tools/monastery_front_work.py). The meshes use the project's existing domestic and district materials plus the new Mangana limewash. No external image, landmark mesh, lettering or published reconstruction was imported. The adjacent homes have their own timber doors and coloured shutters. Monumental portal and floor finishes stay with the church.

## Instancing

Call `monastery_fronts.register()` once after the campaign has selected `stonework.DATA` and registered its materials. It returns these six entries in order. Each is a dictionary with four mesh names.

| Index | Shell name | Identifying features |
| --- | --- | --- |
| 0 | `FH_AbbeyHerbs` | Green wash, reed shade, sprig plaque, drying bundles, mortar, scales and pots |
| 1 | `FH_AbbeyLodging` | Hipped roof, brick gallery, unlit oil dish, bedrolls, walking staff and water stand |
| 2 | `FH_AbbeyTextiles` | Blue upper storey, striped awning, dyed skeins, bolts and folded samples |
| 3 | `FH_AbbeyHearth` | Low house with a covered woodpile, drying braids and baskets |
| 4 | `FH_AbbeyCooper` | Vented street gable, loose hoops, two casks, drawknife, jig and curled shavings |
| 5 | `FH_AbbeyLinen` | Faded rose upper wall, projecting laundry gallery, trough, pitchers and broom |

- Place `shell`, `details` and `body` at the same terrace centre and yaw. The street faces local positive Y. The core is 9 × 7 m, with its front at Y = 3.5 m and its foot at Z = 0. The buried skirt reaches Z = −1.38 m. Leave room for eaves and stock within X = ±5.02 m and Y = −4.10 to +4.40 m.
- `body` is one collision proxy per type. It covers the solid house, sloping roof planes, low stands and a 3 cm doorstep. The visitor can step into the existing shaded recess as far as the solid back wall at Y = 1.15 m. No furnished interior or separate room is loaded.
- Place `door` as a movable actor with `style='AbbeyLatch'` at the transformed local `HINGE` of (−0.62, 3.56, 0) m. The closed leaf extends 1.24 m along local X, from Z = 0.03 to 2.26 m. Positive local yaw swings it out through 110 degrees. Allow for the opening leaf beyond the furniture envelope. Its free edge reaches approximately Y = 4.8 m at 90 degrees.
- The caller sets the view limit on `details`. The suggested `DETAIL_LIMIT` is 80 m. The shell retains the main roof, wall openings, shutters, work surfaces and structural supports. The caller also owns animation, residents and time of day. The loose wares, curtains, shutters and unlit lamp are static.
- Register `FG_Wash` at its 3.60 × 3.60 m repeat before the fronts. Otherwise the lodging and woodpile house fall back to `WardManganaPlaster` so an older checkout can run a geometry check. The campaign should use the dedicated wash.

## Moving the doors

The First Hill [door controller](../District/Source/Regia/HingedDoors.cpp) uses one action per entrance. Approach on foot with empty hands, face the opening and press **E** or the **bottom face button** on a controller. Press again to reverse. The leaves wait for a visitor or resident to clear their path. The nine households share six sets of art. Each door moves independently. At dusk the household doors close in succession. A visitor in the recess can leave. The doors open again at dawn. These routines are a gameplay choice.

The west bronze pair at St George and the [bakery pair](../District/Tools/hinged_doors.py) stay under player control at night. Both pairs are placed open. The runtime finds each pair by its meeting point in the closed pose. Keep each leaf on its own movable actor at unit scale, with a vertical pin at the mesh origin. Its query volume rotates with it. Leave the fixed masonry proxy clear through the opening and along the full arc.

## Checks

From the repository root with the district Python environment active, run the isolated export twice. The second command expects an existing city scene.

```powershell
python -B -X utf8 Constantinople1150/District/Tools/monastery_front_check.py
python -B -X utf8 Constantinople1150/District/Tools/monastery_front_check.py --scene Constantinople1150/District/Art/Scene/world.json
python -B -X utf8 Constantinople1150/District/Tools/hinged_doors_check.py
g++ -std=c++17 -O2 Constantinople1150/District/Tools/testhinges.cpp -o "$env:TEMP/RegiaHingeTest.exe"
& "$env:TEMP/RegiaHingeTest.exe"
```

The [mount check](../District/Tools/hinged_doors_check.py) compares the moving geometry with the native settings. Pass `--scene` and the path to a generated First Hill `world.json` to check actual placements. The [motion test](../District/Tools/testhinges.cpp) exercises the same curfew and visitor sweep used in the game. In a development build, try each side of each pair, stand in the path and back away, reverse halfway through, and wait inside a domestic entrance at sunset. Check both languages after pausing and resuming.

Use the stamped First Hill package to test the inputs in an isolated profile. The normal player controller handles the test. A successful run writes `passed=1` to `District/Checks/DoorQA/Saved/DistrictReview/CheckDoors/result.txt`, with the step and the sent and received action counts.

```powershell
./Constantinople1150/District/Tools/PackagedTest.ps1 -Folder $windows -Label DoorQA -Route CheckDoors -GroundOnly -Fps 30
```

For a direct walk, launch the First Hill development package with `-FirstHill -ManganaHome -CheckDoors -NoYardSave -unattended`. The [native test](../District/Source/Regia/DoorCheck.cpp) uses the placed actors, the real visitor capsule and simulated E, gamepad and W events. It tests the paired entrances, holds the bronze doors against an obstruction, closes one of the two cooper houses and walks out of the occupied recess at dusk. The game exits after the dawn check or on a failed step. Look for `REGIA PASS CheckDoors` in the log. A missing completion line or `REGIA FAILED CheckDoors` needs investigation.

[The check](../District/Tools/monastery_front_check.py) writes to a temporary directory. It checks the 24 payloads, winding, dimensions, clear approach and passage, proxy footprint, doorstep, door swing samples from 0 to 110 degrees, absence of placements and repeatability. The scene option verifies material names and flags. For an older scene it supplies the limewash repeat only.

The isolated checks passed on the source branch based on `31248f2`, including the city material table with the limewash repeat supplied. Software projections from both sides of the approach exposed a hanging cloth intersecting a sill and a flush jamb surface. Both were adjusted. These are CPU checks. The combined campaign still needs an Unreal walk past the stalls, a resident entering at dusk, an inspection of the roofs and an approach from both ends of the lane with the actual terrace grade.

All 31 offline AgentCheck suites passed when run sequentially. The source-only checkout retained Git LFS pointers. `verify.py` reported 458 failures on missing full-size assets. A separate comparison against `SourceFiles.json` matched all 144 local files and the recorded object IDs and sizes of 446 pointers. Full asset verification remains with the integrated checkout.
