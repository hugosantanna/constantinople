# Horses and stables on First Hill

## Design and status · 21 December 2026

The imperial riding stable belongs by the playing field. A smaller salt-worn shelter serves the Mangana landing. The market stop has a flax awning on four poles. The bakery keeps the three-bay shed it already has. There is no second rental counter or new quest trigger.

Use the [measured studies and evidence grades](../District/Art/Original/Studies/Stables/DrawingGuide.md) with [historical sources](HISTORICAL_SOURCES.md). The precise sites, dimensions, finishes and equipment are D, an artistic reconstruction for play. The connection between palace horses and the polo ground informs the scene. These are not excavated plans or a claim that a particular stable survived in 1150.

## Architectural masters

[Imperial](../District/Art/Shared/Stables/Imperial) and [Civilian](../District/Art/Shared/Stables/Civilian) contain the approved studies developed by Claude Opus 5.6 in Blender 5.3.1. The original drawings and all visible geometry are project artwork. Preserve each master, its procedural sources and the indexed export used by the district build. The master has archivable detail and collision groups. The game export lets level builders work without running Blender. Use Git LFS for both. Work in a scratch copy when regenerating. Each build script rewrites the named master.

| Master | Visible triangles | Convex hulls | Inspection |
| --- | ---: | ---: | --- |
| Imperial | 535,506 | 140 | 18 × 7 m, ridge 5.80 m. Measured plan governs the section handedness. Rafter tails follow the slope at about 3.57 m. |
| Landing | 422,542 | 46 | 8 × 4 m. The panniers reach Y 3.02 where they overlap the back of the unloading bay. Saddle reconstruction reaches 1.16 m. |
| Market | 59,556 | 28 | 3.2 × 3.2 m. Lowest cloth 2.353 m. |

The forward corner is the front left of the outside walls. Blender X runs to the right, Y to the rear and Z upwards in metres. The market and landing rely on existing ground. Their UV unit is a metre. Timber grain follows U. `Albedo` stores per-corner linear colour. Use the studio noise as a visual target only. In the imperial model the closed leaf pivots at (15.317, 0.425, 0). The collision hull shares that pivot. The swing into the tack room is positive in Blender and negative in game. Keep the front rails in stalls one and three. Keep two and four clear beside the trough and hitching rail.

## Reproduction

Run from a **copy** of a master directory with Blender 5.3.1 on PATH. The example assumes the directory structure under District is preserved. Set `$tools` to the checkout's District/Tools directory when working outside that tree. Pick one of the following pairs. The imperial script calls its shell, kit and fittings modules from the same folder.

```powershell
$tools = (Resolve-Path ../../../../Tools).Path
$asset = 'Landing'
$builder = 'build_landing.py'
$check = 'check_assets.py'
# Market uses 'Market', 'build_market.py', 'check_assets.py'.
# Imperial uses 'Imperial', 'build_imperial.py', 'validate_imperial.py'.
blender --background --factory-startup --disable-autoexec --threads 2 --python-exit-code 1 --python $builder
if ($LASTEXITCODE) { throw 'Build failed' }
blender --background --factory-startup --disable-autoexec "$asset.blend" --threads 2 --python-exit-code 1 --python $check
if ($LASTEXITCODE) { throw 'Geometry failed' }
blender --background --factory-startup --disable-autoexec "$asset.blend" --threads 2 --python-exit-code 1 --python "$tools/atelier_export.py" -- "$asset.npz"
if ($LASTEXITCODE) { throw 'Export failed' }
blender --background --factory-startup --disable-autoexec "$asset.blend" --threads 2 --python-exit-code 1 --python render_proofs.py -- 01 02
```

Inspect the new images against the drawings. When accepting changes, update the selected master and export together. A new Blender save can change the file fingerprint even with identical geometry. Run `python -B Tools/atelier_mesh_test.py` from District. The test verifies the saved master hash, totals, scale, protected door pivot, material attribution, normals, index range and single reflection to game coordinates. The transfer corrects normals locally at folded corners and reconstructs UVs on collapsed charts. It discards triangles only below the city writer's area threshold. Preserve untouched normals on adjoining faces.

The CLI verification of the three masters passed. Two exports from the same saved files matched byte for byte. The architectural review used the measured drawings, walking views, rear walls, a stall and the tack-room entrance. The tests above cover the source transfer. Game contact, access, animals, lighting, performance and final blending require separate checks.

## First Hill assembly

This development pass adds the buildings only to the First Hill cut. Coordinates below are game metres, with north along negative Y. The three plots and their final grades are artistic placements. The imperial accommodation in this playable district does not identify the excavated location of an imperial stable.

| Use | Centre X, Y, elevation | Rotation | Finish |
| --- | --- | ---: | --- |
| Palace horses | 229.7762, 476.138, −25.25 | −48° | Dressed stone and chestnut, coloured wool, iron hinges |
| Mangana landing | `shore(27.75, 4.06)`, −30.991 | `shore_plan.YAW` | Rough timber, flax, water-worn rails |
| Market stop | −90, −160, −0.69 | 144° | Canvas on peeled poles |
| Bakery shed | Existing building and riding trigger | Existing | Painted wall donkey and bread sign |

A local grade in `stable_sites.py` levels a patch under the imperial yard and eases it back into the existing slope. Matching edges subdivide on both sides of UV seams. The terrain supplies collision and heights for nearby planting. The gate swings into the tack room. Its hinge and opening come from the Blender master. Only the moving game door carries the collision guard. Use E or the controller interact action. The mounted sign and the wall painting occupy the actual surface, with independent UV coordinates for their pigment and underlying texture.

From District run `python -B Tools/hinged_doors_check.py` and `python -B -m unittest atelier_mesh_test surface_policy_test`. After baking, run `python -B Tools/stable_check.py` and `python -B Tools/hinged_doors_check.py --scene Checks/Campaign/Scene/world.json`. Recheck the actual placed meshes against resident traffic, walk and ride routes. Review `StableStudies` by daylight and at dusk. Run the package's `CheckDoors` ground test, the two riding routes and the regular First Hill walks before release. Floor clearance measured in a plan is only a preliminary check.

## Palace horses · second sculpt

[Editable Blender files and scripts](../District/Art/Shared/Stables/Horses) reproduce the bay and grey from [study 02](../District/Art/Original/Studies/Stables/02-Imperial-Horses.png). These are original animals for the stable scene, grade D. The imperial colour, breed, tack and individual markings are interpretations. The two donkeys keep their roles at the bakery and along the shore. There is no new riding or rental action.

* The two closed body meshes have 244,394 triangles per animal with fittings and hair at master resolution. The game models use 84,880 each at close range. The resident codec supplies three more levels of detail. Keep the halters, split hair normals, hoof contact and vertex pigments intact.
* Place the bay and grey in bays 1 and 3. The site transforms live on the two fixed collision shapes, separate from the animated bodies. The near camera brings the horses into view. Chewing, shallow breathing, ear movement, attention turns and tail swishes follow independent 29 s and 37 s clips. The existing crowd clock controls pauses. `stable_motion.py` maps the markers into a ten-joint animation rig. Avoid changing actor positions in a second place.
* The lower detail levels split corner normals after reduction to keep the correct face on the two sides of a mane strand. The coat uses the short hide grain with fine fibre relief. Inspect eyes in shadow, the bay chest and red balance, and dapples on the grey in game. The painting has finer hair and the media differ.

To rebuild, copy the Horses folder to a scratch location and run these commands from that copy. Set `$tools` to the absolute path of District/Tools before changing directory. Preserve both master files until the comparison has passed.

```powershell
foreach ($mode in 'master','game') {
    blender --background --factory-startup --disable-autoexec --threads 2 --python-exit-code 1 --python Source/horse_build.py -- $mode
    if ($LASTEXITCODE) { throw 'Horse generation failed' }
}
foreach ($asset in 'Horse','Horse-Game') {
    blender --background --factory-startup --disable-autoexec "$asset.blend" --threads 2 --python-exit-code 1 --python Source/horse_verify.py
    if ($LASTEXITCODE) { throw 'Horse check failed' }
    blender --background --factory-startup --disable-autoexec "$asset.blend" --threads 2 --python-exit-code 1 --python Source/horse_render.py -- "Renders/$asset" 12 pair_eye_level,bay_head,grey_head
    if ($LASTEXITCODE) { throw 'Horse comparison failed' }
}
blender --background --factory-startup --disable-autoexec Horse-Game.blend --threads 2 --python-exit-code 1 --python "$tools/atelier_export.py" -- Horse-Game.npz --collection Bay --collection Grey
```

Require `VERIFY RESULT PASS` for each file and inspect the actual views. The collection names and two ground origins matter. After the First Hill bake run `python -B Tools/stable_horses_check.py` from District. It checks every animation key against the stall boundaries using a conservative bound per joint. Check the two mounted models still occupy the expected indices relative to the households using `shore_pack_check.py` and `riding_check.py`. Verify the stable actors in the Unreal log and inspect the Bay and Grey stops in StableStudies.
