# Galata from the woods to the water

[Open the route study](Site/Galata.html) · [Historical setting](../../../../../Docs/Galata.md) · [Source notes](../../../../../Docs/HISTORICAL_SOURCES.md)

This is a compact outskirts test through the hill country above the Golden Horn. They belong to the full-city study. The First Hill campaign still begins at the landing and the visitor build still opens at the Milion. No player start or walkable area changes with these drawings.

**Site review, 21 December.** The approved second issues turn [three cottages](SpringLane/05-Gables-at-the-Spring.png) toward the spring and [twelve shops and houses](Harbour/09-Comparison.png) toward the street, work yards and landing. Compare the [two views from the stair](Harbour/10-StreetViews.png) with the first scheme. The first drawings remain available at revision `d1d7481`. Preserve the woodland route and check the farm and wood together against the [art direction](../../../../../Docs/ART_DIRECTION.md#how-a-neighbourhood-grows).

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
