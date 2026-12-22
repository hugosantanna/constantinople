# Galata from the woods to the water

[Open the route study](Site/Galata.html) · [Historical setting](../../../../../Docs/Galata.md) · [Source notes](../../../../../Docs/HISTORICAL_SOURCES.md)

This compact outskirts test through the hill country above the Golden Horn belongs to the full-city study. The First Hill campaign still begins at the landing and the visitor build still opens at the Milion. No player start or walkable area changes with these drawings.

**Site review, 21 December.** The approved second issues turn [three cottages](SpringLane/05-Gables-at-the-Spring.png) toward the spring and [twelve shops and houses](Harbour/09-Comparison.png) toward the street, work yards and landing. Compare the [two views from the stair](Harbour/10-StreetViews.png) with the first scheme. The first drawings remain available at revision `d1d7481`. Preserve the woodland route and check the farm and wood together against the [art direction](../../../../../Docs/ART_DIRECTION.md#how-a-neighbourhood-grows).

## The view across the Golden Horn

The descending ride has two parts. First see the city between the trees, then follow the turning road onto the open shoulder. Keep normal steering, full camera control, continuous time and a consistent skyline from every eye. A player should be able to stop or look back. The reference photos inform how the other bank reads through the air. Keep Galata rural. Use broken meadow grass in sun and shade, scrub, a worn track and individual broadleaf trees. Leave the exposed patches of earth and the distant water visible.

Use the master road in [RidgeRoad.csv](Woodland/RidgeRoad.csv) and the full-city geometry. From the District directory with a complete bake, NumPy, the existing Embree bindings and Tools on the Python path, choose an unused output directory and run

```powershell
$env:REGIA_FIRST_HILL = '0'
$env:PYTHONPATH = (Resolve-Path -LiteralPath Tools).Path
python -B -X utf8 Art/Original/Studies/Galata/Site/rider.py Checks/RidgeSurvey
```

The [sightline check](Site/rider.py) writes RiderSight.csv and a 15-stop QuarterArt.json camera comparison for PackagedTest.ps1. The 2.30 m eye is a design estimate. At each metre, 44 rays sample the dome, one tests the landing light and two fans of 133 rays test openings through the near bank toward the city and water. The fans cover 66° centred on the church. Offset measures how far right a rider must look from the tangent. An open ray can point outside the screen. Use the 72° rider views to check the composition. The pair at 37° is for inspecting distant details only.

| Road station | What to check |
| --- | --- |
| 180 to 193 m | Existing cypresses mask, then release the dome to the right of the rider. Keep overhead branches clear. |
| 346 to 389 m | The water opens. Hagia Sophia passes close to the centre near 386 m and moves left as the road turns. Preserve the lower fort and the chain. |
| 447 to 527 m | The rider turns away and passes behind existing houses. An off-screen church should keep its position in the world. |
| 602 m | The church comes back into view over the roofs. |

These are game measurements. Opaque foliage rays can miss gaps that show through leaves. The probes exclude the later tower, use static geometry, and check neither the new planting nor horse collision. Verify leaf transparency, the moving boats and barrier, two-way travel, sky transitions and the play camera in engine after the separate drawing, model and import reviews.

### Check the foreground

Use the same full-city bake and Python environment as the ride survey, with SciPy installed. Run the [foreground check](Site/meadow.py) once for the baseline. Supply the artist's coverage table on a second run. Repeat `--plants` for additional layers placed over the same terrain.

```powershell
python -B -X utf8 Art/Original/Studies/Galata/Site/meadow.py Checks/MeadowBase
python -B -X utf8 Art/Original/Studies/Galata/Site/meadow.py Checks/MeadowTest --plants $coverCsv
```

Set `$coverCsv` to the Blender artist's `CoverInstances.csv`. The table uses Blender metres, with horizontal coordinates `X,Y` and a `prototype` name. The script reflects Y once to get game coordinates. It counts low planting centres and ignores stones, trees and props. Keep the same input digests when comparing the two surveys, apart from the planting files.

The twelve cameras cover the approach, the bend and the exit, a low view along the shoulder and the original 37° inspection lens. The CSV coordinates identify ground visible through the original scene geometry. The summary tests the distance to a plant beyond the four-metre track. This exposes a bare strip after a verge ends, even when the nearest ten metres look lush. A nearby root says little about how tall a grass blade looks. Inspect the rendered silhouettes, height changes, wear and passing shadows in the same views and in motion.

Keep the city on the far bank visible. The slope below the player needs irregular vegetation that follows the land. Taller groups should rise between shorter patches with occasional bare ground and warm soil. Avoid continuous upright borders, a constant height or abrupt changes at the end of the track dressing.

## Design sequence

| Stage | Painting | Working documents | What must survive in the model |
| --- | --- | --- | --- |
| Woodland A | [Coppice](Woodland/Paintings/A-Coppice.png) | [Five sheets](Woodland/FieldNote.md) · [Planting list](Woodland/Planting.csv) · [Rebuild](Woodland/Rebuild.md) | The spring lane only appears at the last bend. Maintain the dark foreground, trees on both shoulders, pasture behind the house, little paths and sunny patches at breaks in the canopy. |
| Spring Lane B | [Arrival](SpringLane/Paintings/B-Ride.png) · [Overview](SpringLane/Paintings/B-Overview.png) | [Six sheets](SpringLane/Guide.md) · [Coordinates](SpringLane/Dimensions.json) | Keep a view of the spring before the first store arch. At the fork, the horse can reach the yard or take the lower road. The foot path continues past the well. |
| Working quay A | [Arrival](Harbour/Paintings/A-Quay.png) · [Stair](Harbour/Paintings/A-MarketStair.png) | [Eleven sheets](Harbour/Readme.md) · [Coordinates](Harbour/HarbourSetout.json) | The cooper and the shaded trading house frame a public stair. Keep the pack road separate, keep an uninterrupted quay edge and leave space for the turning horse. |

The paintings establish atmosphere. The SVGs, dimensions, ground samples and protected outlines govern placement. Their figures are design values in the game, never surveyed measurements of a medieval village. Keep the paintings, editable drawings and build recipes together. The separate Paintings folders include the first alternatives and reference chains. Every sketch and drawing is original project art. The paintings used OpenAI image generation, with prompts and dependencies preserved alongside them. The other sources are geometric studies and calculated samples of the project's city model.

## Trees on the ride

Look for the change from woodland to fruit trees as the byre comes into view. The [grove schedule](Woodland/Planting.csv) includes 432 oaks, 434 hornbeams, 552 coppice stools and 14 figs. A stool is the base from which several stems regrow after cutting. Four more figs sit near the lower edge of the [farm](SpringLane/Dimensions.json). The vine shades a working space. The great plane by the water is a single planted shade tree. Keep the sunlit breaks, beds and orchard edges visible through the last bend.

These are planting decisions. The [evidence for the species](../../../../../Docs/HISTORICAL_SOURCES.md#trees-above-sykai) is strongest for figs on the slopes. The extent of the forest follows the approved ride.

## Frames and joins

Use metres in the right-handed artist files. Bank coordinates U, V refer to the north-shore frame in `Tools/galata_site.py`. Elevations in the drawing schedules are relative to game sea level. Use `bank()` exactly once for placement in the city. Check the direction of the winding and the scale before committing geometry.

* The farm uses U = 201 + X, V = −688.5 − Y and height = 57.47 + Z. The farm edge is at U 217, V −688.5. Check the 9 m turn, the 18 stair rises, the byre access and the 1.6 m pedestrian route.
* The coppice alignment is approximately 539 m in plan. The ridge road forks off near station 507.74 at U 217, V −657. The wooded ride and the downhill route share the approach. Keep the 4 m riding envelope clear to 3.60 m. Inspect canopy from the saddle, especially at stations 480, 491 and 493.25.
* The ridge alignment measures about 700 m in plan. At U −5, V −170 and elevation 9.3954 the lower route inherits a −9.0885% grade. Individual grades on the upper road reach 15% in the baked model. Test both directions with the final game mount and revise the trail if necessary.
* The harbour artist uses X, −Y, Z in Blender. The set-out X, Y rotate +28° from bank coordinates at U −72, V −42. Follow the 160.44 m pack lane to the court and check every turning envelope. The 24-step pedestrian stair is independent.
* Retain the chain, Kastellion, fishing stages and their approach. Review vegetation and overlapping garden or rock sections only within the [work limits](Harbour/WorkLimits.json) against the [component list](Harbour/SceneryActions.csv). Preserve holes and all external work. The much later hilltop tower remains a separate comparison.

## Looking back from the landing

The opposite shore uses the full city at its original scale. From the end of the pier the church cross is about 1.59 km away. Its bearing in the engine is 40.657°. The gate and landings are artistic placements. The wall survey needs the existing Kentenarion tower, both returns and the harbour chain in context. Treat the spaces between their ends and the surveyed curtain as unfinished connections.

Use a full city bake, the project Python environment with OpenCV, and the x64 Visual Studio developer shell. From the District folder, send the survey to a separate scratch directory. Only the six perspective studies need the compiled helper.

```powershell
$env:REGIA_FIRST_HILL = '0'
$env:PYTHONPATH = (Resolve-Path -LiteralPath Tools).Path
$site = (Resolve-Path -LiteralPath Art/Original/Studies/Galata/Site).Path
$survey = (New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid()))).FullName
Push-Location -LiteralPath $survey
try {
    cl.exe /nologo /std:c++17 /EHsc /O2 /LD "$site/Profile.cpp" /link /OUT:Projection.dll
    if ($LASTEXITCODE) { throw "Profile build failed" }
    python -B -X utf8 "$site/shoreline.py" . --library Projection.dll
    if ($LASTEXITCODE) { throw "Shoreline projection failed" }
} finally { Pop-Location }
```

The traces use actual opaque triangles, distance limits and flat diagnostic colours. They omit triangles crossing the near plane and materials marked thin, water or fire. Use these traces to check bearings and visible rooflines. At night, test the light response and reflections in the game.

## Checks

From `Constantinople1150/District` with the normal environment and Git LFS objects available run

```powershell
$env:PYTHONPATH = (Resolve-Path -LiteralPath Tools).Path
python -B -X utf8 Art/Original/Studies/Galata/Site/check.py
python -B -X utf8 Art/Original/Studies/Galata/Site/check.py --baked
```

The first command tests all cottage and quay transforms, 19 door landings, 94 scheduled door and shutter sweeps, the eight kerb ends, both junctions, 1,432 planting centres, the horse turn at 541 positions and plan clearance to roofs and fort. The second needs the baked full city. It rebuilds the grids, scenery outlines and route plan in a temporary folder and compares them against the approved drawing inputs. The site survey reads the existing Galata meshes. It does not generate a playable district. A Blender inspection, doorway and camera checks, engine collision, walks, rides, light changes and a separate environment pass follow the drawings.
