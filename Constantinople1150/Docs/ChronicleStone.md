# Stone on the way to the market

Stand at the Milion, turn towards the cart and watch the adjoining flags at your feet. Walk west and look back across the opening. The same joints should line up from both sides as the sun crosses the passage. The crossing is central to [The Crooked Mast](ChronicleQuay.md). This is an interpretation for the browser build. The original District mesh, Unreal walk, collision and camera survey remain independent.

## Repeat the study

Use a prepared checkout and the [development shell](../../DEVELOPMENT.md). After pulling the stone changes, run `Develop.cmd PrepareRPG -KeepCast` once to include the masks. Older local caches still show the original surfaces. Open [the Milion](http://127.0.0.1:11500/Tools/views.html?view=Zeuxippos.Milion&hour=dawn) and [its original treatment](http://127.0.0.1:11500/Tools/views.html?view=Zeuxippos.Milion&hour=dawn&stone=source) at the same resolution. The `stone=source` query also works in play and in the [Light and lens studio](ChronicleFilters.md).

To look down the cart passage as in the `Turn` study, run this in the browser console on either inspection page.

```js
await window.view('Zeuxippos.Milion', 'dawn', { height: 2.01, yaw: 78, pitch: -12 })
```

```powershell
Set-Location Constantinople1150\Chronicle
node --test Tests/stone.test.mjs Tools/light_rig.test.mjs
python -X utf8 Tools/stone_survey.py before --source --motion
python -X utf8 Tools/stone_survey.py after --motion --crowd
python -X utf8 Tools/stone_survey.py evening --profile light --hour dusk,night Turn West Road Market
python -X utf8 Tools/stone_survey.py timing --bench Turn West Road Baker Market Nave
```

Pictures and measurements go to `Work/Chronicle/Stone/<series>/<profile>`. For local changes to the recipe use `--preview`. The test serves the new masks only to its private Chrome profile. A regular load checks the packed assets and their final paths. Compare the same profile, special effects, hour, resolution and GPU load. The camera script uses the existing named marks and records changes to height and aim.

## Why the paving looked stretched

The centre of `arcades.market_marker` is a single 16.184 m face inside the trim. The 2.73 m repeat on the district’s Proconnesian plate was correct. The same veins ran uninterrupted across almost six repetitions. A smaller repeat would still carry those lines the full length of the opening.

The browser cuts only the two verified top triangles, after checking all four decoded corners on each geometry level. The new 192 flags have independent offsets and include bookmatched pairs, slightly irregular joints, a repaired course and a 2.1 mm fall at the cut. On a different underlying mesh, the original top survives unchanged. The decorative border, wall revetments, nave, floor height used for walking and church supports keep their existing treatment.

The pale civic and market shafts use their placed origins for texture phase. A streaming instance index changes as the camera turns. Using it to choose a stone would make the vein pattern jump. Revetment panels keep their authored coordinates.

## Matching the source materials

The [district credits](../CREDITS.md#architecture-and-surfaces) cover the project’s [stone library](../Library/), [pinned maps](../District/Art/Shared/) and source-specific terms for the Poly Haven scans. The source images stay with the district. [arcades.py](../District/Tools/arcades.py) defines the Milion supports and trim. [transfer.py](../District/Tools/transfer.py) converts the shared normal maps once. [wearing.py](../District/Tools/wearing.py) lays out scuffs, runoff and silt in the street frame, while [install.py](../District/Tools/install.py) supplies the material reference for the Unreal walk. The model’s paving arrangement, repair, amount of polish and local deposits are **E** inventions. See [historical notes](HISTORICAL_SOURCES.md) for the limited evidence at the Milion. These finishes imply no specific rainstorm, date or excavated floor.

[stone_pack.py](../Chronicle/Tools/stone_pack.py) packages Fine_Grain_N, Fine_Marble_N, Fine_Mask, Mottling and MeseDrainage03 in a linear array with one sampler. High and Study use seven 512 px layers. Light uses seven 256 px layers and skips normal mapping. With mip levels this takes approximately 9.3 MiB and 2.3 MiB respectively. Geometry adds 1,918 triangles per visible Milion and keeps the original draw call. The district counters estimate the decoded source. The renderer count also includes the new faces and shadow passes.

The road uses one continuous chart over 85.4 × 19.3 m. The array has four overlapping sections. Compute the gradients on the continuous coordinates before subtracting each panel’s origin. Otherwise the jump between panels blurs the seam. The street shader keeps the darker drains, worn wheel tracks and silt near the portico. Dampen joints embedded in the scanned paver texture to prevent a second set of smaller cuts crossing the dressed blocks.

## Looking both ways along the Mese

Use the [westward view from the exchange](http://127.0.0.1:11500/Tools/views.html?view=Exchange.Stalls&profile=light&hour=day&yaw=163.85&pitch=0) to check the paving. Look at the grey inserts interspersed with the main course. The street should continue through the works and bend out of sight. Turn [east to the Milion](http://127.0.0.1:11500/Tools/views.html?view=Exchange.Stalls&profile=light&hour=day&yaw=-17&pitch=3) and look through the arch for the brickwork behind it. Use `profile=high` or `profile=study` for comparison. The review page accepts yaw and pitch in degrees and height above ground in metres.

The first reduced mesh cut through the bedding by several centimetres. Preserving the main course fixed the centre but left broken grey inserts at the sides. The [district inspector](ChronicleProbe.md) identified the five materials that share the road. The packer now retains all 36,780 triangles in these materials for the build 88 west section. Its other walls, roofs and fittings still simplify. Rebuild with `Develop.cmd PrepareRPG` after pulling the change.

The road, arch, monument and distant buildings all come from the existing district. Streaming everything to 240 m from `MarketLight.Street` put 7.17 million triangles in view on High. Keeping the silhouettes and their backing on the street brought the same view to 3.78 million, compared with 3.75 million before. Only the paved approach between the Milion and the western works uses the longer view. These are submitted model counts at 980 × 552, before shadow passes. They do not measure frame time.

Run `node --test Tests/mese.test.mjs Tools/light_rig.test.mjs` in `Chronicle`. The geometry test compares every preserved corner with the high detail mesh. The streaming test uses a rotated street and checks that furniture and explicitly distance-limited objects keep their usual ranges. A separate test protects the views from outside the church.

## Lessons from the walk

* Thin dark geometry at the bottom of every joint flickered along the distant rows. Use interpolation within each flag and integrate the visible gap over a pixel with smooth edges. Widen the softer band of dirt as the view becomes oblique while reducing its contrast.
* A covered sample can fall within the stone while the pixel centre is outside its triangle. The distance extrapolated at that centre was sometimes negative, so an exponential falloff overflowed. Ten invalid high dynamic range samples in one west view turned into a broad dark block after bloom. Mirror the distance across the cut and inspect the resolved colour buffer before accepting screenshots.
* A new attribute name broke a nearby resident. The fine skin already occupies all 16 available vertex attributes. Reuse the lined-cloth slot on the static meshes and keep its declaration compatible with [crowd.mjs](../Chronicle/Engine/crowd.mjs). Run both the linen test and the close resident views.

## Development measurements

For the December 2026 study, `--motion` held the scene still and moved the lens by one pixel in eight equal steps on each axis. The table gives vertical root mean square luma error against interpolation of the two endpoints, on a scale of 0 to 255, in the specified crops at High, 1280 × 720, dawn. This measures sensitivity to small shifts. A sharp joint can score higher than an unbroken slab even with good filtering.

| View | Original | Early cut | Filtered cut |
| --- | ---: | ---: | ---: |
| Turn | 0.344 | 1.632 | 0.809 |
| Pier | 0.359 | 1.532 | 0.770 |
| Cut | 0.281 | 1.196 | 0.678 |
| West | 2.437 | 3.611 | 1.925 |
| Road | 1.681 | 1.569 | 1.348 |
| Baker | 2.364 | 2.325 | 2.137 |

Four separate Chrome runs on one RTX 3090 using D3D11 followed the order source, preview, preview, source. Each stop took the median time per frame across nine synchronised batches of eight draws. Averaging the two medians for each treatment, the preview cost an additional 0.02–0.15 ms across the six views in the `--bench` command. Draw counts stayed the same. This test includes district and light updates on a warmed scene. Resident animation, first loading, presentation and slower devices need separate timing.

The prepared district passed all eleven views at dawn, day, dusk and night on each profile, plus five speaking characters on each profile. High and Study also checked the resolved colour buffer for invalid samples. Light uses direct output. A separate `light_survey.py` walk covered 132 frames from the portico to the oven and a 97-frame dusk-to-night transition.
