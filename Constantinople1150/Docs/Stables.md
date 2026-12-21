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
