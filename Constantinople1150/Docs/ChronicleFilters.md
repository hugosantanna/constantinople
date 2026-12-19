# Light & lens

Compare lighting and lens choices on the live Chronicle district with its actual cast, materials and cameras. The studio does not modify the district bake or Unreal project.

## A short review

Start [the local game server](../Chronicle/README.md). These links use its default port.

1. Open [the Mese at dawn](http://127.0.0.1:11500/Tools/grade.html). Pin the scene, try **Raking light** and choose **Compare**. Drag the divider across the paving. Both sides use the same camera. The left side shows pinned settings and the right side shows current edits.
2. Play [the street-to-oven walk](http://127.0.0.1:11500/Tools/grade.html?view=walk). Pause on the threshold. Change the hour, then look back at the bright street. Use the timeline and step buttons to revisit a camera frame.
3. Open [Anna by the bakery](http://127.0.0.1:11500/Tools/grade.html?view=anna). Pick the nearer eye and switch **Final image** to **Focus plane**. The eye should stay grey. Pick the column and watch her face change to amber. Check fingers, sleeve and cap edges for halos.
4. Try [the oven at night](http://127.0.0.1:11500/Tools/grade.html?view=Bread.Inside&hour=night) with **After the last batch**. Inspect **Bloom only**, then compare the final image with bloom at zero. The coals should look hot and the brick joint above them should retain detail.
5. Check [a reduced-detail courtyard in Portuguese](http://127.0.0.1:11500/Tools/grade.html?view=Weavers.Yard&profile=light&lang=pt). Direct rendering keeps the lighting and comparison tools. High and Study enable lens and colour controls on compatible hardware.
6. Pin a clear day and select **Sky → Downpour**. Compare the paving, sky and light on the columns. Choose **Passing shower** to study [wetness after rain](ChronicleWeather.md).
7. In [the bakery at noon](http://127.0.0.1:11500/Tools/grade.html?view=Bread.Counter&hour=day), choose **Light** and set **Tabletop contact** to zero. Pin that look, reset the slider to 0.8 and compare along the folds under the bread. The setting also works in Light detail.

In play, use **F3 → Light → Compare lighting**. **Apply** keeps edits for play. **Cancel edits** restores the opening light and filter settings. Standalone **Save look** writes one local study for this browser and origin. Load it explicitly through **Saved on this device**. A game save and a lighting study are separate records.

## Controls

| Action | Mouse or touch | Keyboard |
| --- | --- | --- |
| Aim or zoom in the studio | Drag, wheel or pinch | Focus image, then arrows, `+` or `-` |
| Play or pause | Play button | Space with image focused |
| Compare | Pin and choose Compare | `C` |
| Move the divider | Drag the handle | Tab to handle, arrows, Shift for 10%, Home or End |
| Focus | Pick focus, then select image | `F` then Enter for centre |
| Histogram | Meter button | `H` |
| Hide or show controls | Expand or collapse | `U` |
| Undo or redo | Curved arrows by preset | Ctrl+Z, Ctrl+Y or Ctrl+Shift+Z |
| Exit | Cancel | Escape leaves focus picking, then full view, then panel |

Light and lens sliders have numeric inputs and a reset arrow appears for changed values. Sky uses percentages and a four-minute timeline. Reset all restores the clear defaults for the selected hour. Changing the hour resets sun angles and preserves other adjustments. Choosing a lighting look keeps the weather, except for District defaults. Camera changes recompute the reference at its pinned settings. Playback and comparison are mutually exclusive.

The walk follows eight surveyed `WalkFilm` marks over 17.7 m in 354 intervals at 30 camera samples per second. Seeking reproduces camera position and aim and evaluates exposure immediately. Character gestures, flames and cloth continue on their own clock. Use continuous playback to assess eye adaptation through the doorway.

## Sharing a study

**Export** downloads JSON. The camera icon saves the current inspection view at render resolution without controls or wipe. Share the study, camera link, timeline frame, viewport size, detail profile and source revision. A study stores the hour, sun angles, lighting, weather, storm time and lens settings. Camera pose, actor time and the pinned reference stay outside the file.

The `chronicle.light.v4` study records `lighting.counter` between 0 and 1. Earlier studies without that field reopen with tabletop contact at zero. Versions 1 and 2 retain the Classic lens, and version 1 also gets clear weather. The importer rejects unknown keys, missing required fields, unsupported versions, nonnumeric or out-of-range values and files over 16 KiB. Failed imports preserve the current look and undo history. The local storage key remains `chronicle.grade.v1`. Export works independently of browser storage.

## Reading the image

- **Contact shade** estimates light lost where visible surfaces meet. Check column bases and feet on stone. Watch for outlines on distant silhouettes.
- **[Tabletop contact](ChronicleCounterContact.md)** applies the measured shade of small stationary goods to the supporting board or cloth before grading. Check the final image. The contact shade diagnostic displays only the separate screen-space effect.
- **Focus plane** uses amber for nearer surfaces, blue for farther ones and grey for the sharp region. Picking reads a single camera-axis depth in metres, capped at 100 m. Aperture zero disables blur. Higher values open the lens, where 4 approximates ƒ/2 on a 24 mm high gate. The focus slider favours faces and hands. Arrows step 1 cm or 10 cm with Shift.
- **Lens blur** switches between Classic and [Layered](ChronicleLens.md). To compare the outline of a sleeve or the edges of a hanging lamp, pin an image with the aperture open. Changing the blur model keeps focus and aperture fixed. High and Study start with Layered. Use `?lens=classic` to start with the earlier model.
- **Bloom only** shows light spread from bright surfaces. Threshold uses exposed linear brightness before the display transform.
- **Exposure** marks the bottom and top 2% of display brightness in blue and red. The histogram samples the active preview at 160 × 96 pixels and uses square-root scaling. Return to **Final image** to meter the grade. The meter cannot measure scene illuminance or individual colour channel clipping.
- **Base image** disables screen-space contact, bloom, sharpening, smoothing, vignette, grain and defocus. The common display transform, shadow toe and scene lighting remain. If a defect persists on a prop, investigate its mesh, material and lighting.

## Connecting the panel

[filter-panel.mjs](../Chronicle/Interface/filter-panel.mjs) mounts a modal and its CSS in a shadow root. Provide a loaded stage and a synchronous draw callback. Skip normal simulation, input and drawing while `grade.active` is true.

```js
import { mountGrade } from './Interface/filter-panel.mjs'

const grade = mountGrade({
  stage,
  getLanguage: () => language,
  getHour: () => campaign.hour,
  setHour: hour => { campaign.hour = hour },
  redraw: () => stage.paint(campaign, 0),
  onFocus: opened => { if (!opened) refreshDeveloperPanel() },
  onChange: config => rememberAppliedSettings(config)
})
grade.open()
```

`grade.serialize()` returns a copy. `grade.restore(config)` returns false on invalid input. `grade.close()` cancels and `grade.close(true)` applies. Call `grade.dispose()` before replacing the stage. The reference is copied before the WebGL buffer clears. Setting edits then need one render. Reframing a comparison needs two. The meter samples at most ten times per second during playback.

## Checking a change

Prepare the [checkout environment](../../DEVELOPMENT.md), district and cast once. Run from the checkout root. Each Python command starts a temporary loopback service and a fresh Chrome profile. Keep the output under ignored `Work/Chronicle/Filters/<label>/`.

```powershell
. .\Develop.ps1 Shell
Set-Location Constantinople1150\Chronicle
python -X utf8 Tools/filter_panel.py controls
python -X utf8 Tools/filter_panel.py play --game-only
python -X utf8 Tools/filter_walk.py doorway --hours dawn day dusk night
python -X utf8 Tools/filter_review.py district --hours dawn day dusk night --portraits anna irene leon
python -X utf8 Tools/filter_review.py detail --stops WalkFilm.Road Bread.Inside --portraits anna --diagnostics
```

- `filter_panel.py` exercises layouts, both languages, emulated touch, keyboard controls, file exchange, rejection of invalid studies, direct rendering, focus, wipe and the embedding API. `--game-only` enters the district, cancels one edit and applies another through F3.
- `filter_walk.py` checks the surveyed ground, brightness extremes, exposure and missing geometry for every pose. At eight marks it saves a full PNG, draws again without ticking the simulation and compares 160 × 90 samples.
- `filter_review.py` records model counts, renderer details, image percentiles and mean absolute Laplacian in `assessment.json`. OpenCV greyscale statistics use different luma weights from the interactive meter. The Laplacian score includes detail and noise.

For an optical change, freeze the current modules before editing [finish.mjs](../Chronicle/Engine/finish.mjs). Run the second command after editing. Match asset cache, resolution, camera, hour and GPU. Check module hashes. Use only trusted local snapshots because frozen JavaScript executes in Chrome.

```powershell
python -X utf8 Tools/filter_review.py original --freeze --motion --bench 8
python -X utf8 Tools/filter_review.py revised --fixed-light original --motion --bench 8
```

Ten camera offsets move by half a pixel with static geometry and lights. `integer_mean` matches surfaces two frames apart at one pixel of travel. `half_mean` interpolates the previous frame. Inspect real texture and thin edges even if these scores improve. Timing alternates direct and finished rendering in six batches with synchronization at batch boundaries. Measurements include CPU, driver, shadows and scheduling on a warmed scene.

## Findings

The compatible path uses linear HDR, up to four coverage samples, an 8-bit contact buffer and a five-level half-float bloom pyramid. Setting bloom or contact to zero skips its work. Ordinary walking keeps blur off. Classic gathers up to 24 samples and Layered up to 48, each in an 11-pixel radius. Neither blur model needs motion history.

Irregular contact taps crawled across the door jamb and paving. Eight interleaved horizon directions and depth-aware filtering reduced that movement. Sharpening every moderate contrast change still exaggerated speckle in partial shadow. Suppressing isolated, low-amplitude spikes reused existing samples. Dark blocks on the bakery cloth survived when these effects were disabled. They needed a material fix.

Six dawn cameras used identical lighting modules at 1280 × 720, High, Chrome via ANGLE D3D11 on a GeForce RTX 3090. Values below average six camera results in 8-bit brightness levels. The views were `WalkFilm.Light`, `WalkFilm.Road`, `Bread.Door`, `Bread.Inside`, `Weavers.Yard` and `Exchange.Stalls`.

| Finish | Mean residual at one pixel | Mean of camera 95th percentiles | Mean at half a pixel |
| --- | ---: | ---: | ---: |
| Earlier contact and lens pass | 1.587 | 4.188 | 1.597 |
| Interleaved horizons and edge smoothing | 1.047 | 3.083 | 1.476 |
| With isolated spike suppression | 1.013 | 2.667 | 1.449 |

The exchange remained the hardest of the six with this fixed lighting pass. Its 95th percentile fell from 7 levels to 6. The last adjustment also reduced the Laplacian score by roughly 3%. Check textures at full size before considering stronger smoothing. Repeat the baseline when changing the shadow sampler.

The dawn, day, dusk and night walks sampled 1,420 frames. Preloading only the named stops missed objects on the street corner. Sampling only intermediate views missed four by the worktop. Warming both sets closed those gaps. The final pass was checked again on High at dawn and night and on Light during the day. There were no missing meshes and all eight repeat samples per walk matched. This evidence covers one driver and these views.

Screen-space shade cannot see occluders outside the frame. A single depth layer also limits transparency and blur around silhouettes. Check historical appearance and the native build through the project's [quality process](QUALITY_CONTROL.md).
