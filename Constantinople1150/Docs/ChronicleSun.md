# Sun shadows under the Mese arcade

Stand at the bakery and watch the light through the gap between two awnings. A boot on the pavement should have a short, definite shadow at its heel. The farther awning should throw a softer patch of light on the same stone. The closer a canopy gets to its support, the sharper the shadow should be. These are rendering choices in the browser. The exact position of the awnings and the light at any named hour remain interpretations.

## See the difference

Use a [prepared workspace](../../DEVELOPMENT.md). Open the same camera at the same size in two tabs.

| Camera | Existing light | Contact shadows |
| --- | --- | --- |
| Street at dawn | [High](http://127.0.0.1:11500/Tools/views.html?view=WalkFilm.Light&hour=dawn&profile=high) | [High](http://127.0.0.1:11500/Tools/views.html?view=WalkFilm.Light&hour=dawn&profile=high&penumbra=contact) |
| Road at dawn | [Study](http://127.0.0.1:11500/Tools/views.html?view=WalkFilm.Road&hour=dawn&profile=study) | [Study](http://127.0.0.1:11500/Tools/views.html?view=WalkFilm.Road&hour=dawn&profile=study&penumbra=contact) |

In either road tab, try the wall opposite the bakery and vary the size of the light.

```js
await window.view('WalkFilm.Road','day',{yaw:-113,pitch:11,height:1.54,lighting:{softness:1}})
```

The game and inspection pages read `penumbra=contact` when creating the lighting rig. Omit it or set `penumbra=source` for the standard light. The existing Shadow softness setting still works over its full range. This experiment uses the two sun cascades on High and Study. Light retains its single directional map and existing filter. There is no district rebuild for this switch.

## Repeat the study

Run these from the [development shell](../../DEVELOPMENT.md). The camera names are shared with the [stone study](ChronicleStone.md). The [sun survey](../Chronicle/Tools/sun_survey.py) adds the opposite wall, awning, beam and bakery frontage.

```powershell
Set-Location Constantinople1150\Chronicle
node --test Tests/sun-contact.test.mjs Tests/rain-surface.test.mjs Tests/stone.test.mjs Tools/light_rig.test.mjs
python -X utf8 Tests/test_sun_survey.py
python -X utf8 Tools/sun_survey.py source --source --grid --motion --width 1152 --hour dawn,day
python -X utf8 Tools/sun_survey.py contact --grid --motion --width 1152 --hour dawn,day
python -X utf8 Tools/sun_survey.py --compare source contact --hour dawn,day
python -X utf8 Tools/sun_survey.py contact --profile study --grid --motion --width 1152 --hour dawn,day
python -X utf8 Tools/sun_survey.py dry --cast --width 960 Road Wall Curb Arcade
python -X utf8 Tools/sun_survey.py rain --cast --weather rain --width 960 --hour dawn,dusk Wall Awning Road
python -X utf8 Tools/sun_survey.py fallback --profile light --width 960 --hour dawn,day Road Curb Arcade Wall
python -X utf8 Tools/sun_survey.py cost --bench
```

Use `--source` with a separate series name for the matching control. Try `--softness .3` and `--softness 2` in the same views. The script saves images, camera corrections, luminance, active sampler names, draw counts and optional measurements to `Work/Chronicle/Sun/<series>/<profile>`. The player's boots and five dialogue cameras run at the first selected hour with `--cast`. Look at the fold in the shadow behind the heel in `Lower`, the stand's feet in `Wall` and the shaft of light through the fabric in `Road`. A dark band stuck to the screen or a growing gap beneath a near foot means the effect needs another pass.

### Compare two filters

`--compare` opens saved measurements without launching Chrome. Set the profile and hours to match the capture. The JSON report gives A and B values in that order. Each street view includes draw counts, triangles, the number of differing pixels and mean absolute channel difference from 0 to 255. Timing runs also give per-view medians and their mean across cameras. Add `--motion` or `--panel` when capturing each side to compare one-pixel movement or the two reference edges.

For a timing study, repeat the series in reverse order with fresh names to make drift easier to catch. On the machine you want to measure, close other graphics workloads first.

```powershell
python -X utf8 Tools/sun_survey.py original1 --source --bench
python -X utf8 Tools/sun_survey.py trial1 --bench
python -X utf8 Tools/sun_survey.py trial2 --bench
python -X utf8 Tools/sun_survey.py original2 --source --bench
python -X utf8 Tools/sun_survey.py --compare original1 trial1 trial2 original2
```

Four labels mean A B B A. The report averages the two runs of each filter. It compares the first pair of images and also counts pixels that changed between repeats of each side. Inspect any differences before trusting a speedup. The survey rejects different manifests, GPUs, view sizes, hours, weather, camera order, settings and measurement options. The district source ID alone can survive a new pack. The survey fingerprints the loaded district manifest and checks each measured street image and panel against the saved report. Repeat captures made before these fingerprints were added. The separate cast poses are for visual review.

## What the filter samples

[The standard shadow filter](../Chronicle/Engine/illumination-shadows.mjs) takes five hardware depth comparisons with a fixed spread. [The contact experiment](../Chronicle/Engine/sun-contact.mjs) keeps that comparison sampler and uses one extra texture binding for an existing colour attachment on the same shadow map. It adds no render target, scene pass, mesh attribute or draw. It applies to surfaces shaded by the district material, including the skinned street crowd. The named cast still has its portrait materials and separate foot contact treatment. The actors cast into the same sun map.

* For each lit point the sun matrix supplies both depth units and shadow texels per metre. The two cascades have different projections. Use each cascade's own scale, limit the search before the shared atlas seam and preserve Three's fade between them.
* Move the comparison depth to the sloped receiver plane at each tap. Translating the receiver along its normal moved the entire cast edge at low sun. A bounded depth allowance handles a filtered pixel close to the horizon.
* Nine probes estimate the separation along the beam. Weight blockers by whether they could reach the sample. An effective radius of 0.0057 m per metre of gap at neutral softness gives the broad edge. This is an artistic setting. Cloud cover and the existing softness slider widen it.
* Keep a small minimum footprint for thin stays. Use 5, 13 or 25 hardware comparisons as the footprint grows. Stable rings in light space avoid rolling a fresh sample pattern through the image. The cap on radius keeps the widest edges bounded.
* Skip the search where the final normal faces away from the sun. The district material multiplies both its diffuse and specular sun terms by the clamped cosine. Read the perturbed normal so wet surfaces and relief still catch glancing light. Keep the geometric derivatives above this branch. A trial moving the derivative and exit into the surrounding cascade selector raised ANGLE warnings on Direct3D 11 and changed thin edges in the arcade.
* Three r187 stores inverse grey depth on solid surfaces. The cutout and skinned depth materials pack depth into RGBA. These estimates only select the radius. The final visibility comes from the full depth comparison texture. Recheck both encodings before updating Three. Unsupported versions use the standard filter.

## Reference edge

A level plate with a straight edge casts onto a horizontal receiver from known distances along the beam. [The panel](../Chronicle/Tools/sun_probe.mjs) reads the linear visibility before tone mapping. For each column it averages the central half of the panel. The width is the distance between 10% and 90% visibility. The centre is interpolated at 50%, using the pixel centre at index plus one half. One sample pitch corresponds to about 2.78 mm. Interpolation of a long straight edge can estimate its centre to less than one sample. This does not imply that the scene resolves submillimetre details.

With sun direction proportional to (cos(.37), .72, sin(.37)), the near cascade had about 61.0 and 98.5 shadow texels per metre at High and Study. The source placed the shadow 27.2 and 18.2 mm to one side of the true edge. Its width stayed fixed. The trial projected the receiver itself into the sun view and adjusted the depth of each comparison along its geometric plane. The table gives widths in mm.

| Blocker distance along ray | High original | High trial | Study original | Study trial |
| ---: | ---: | ---: | ---: | ---: |
| 0.12 m | 65.1 | 36.6 | 40.4 | 24.3 |
| 1 m | 65.1 | 38.5 | 40.4 | 26.0 |
| 4 m | 65.1 | 60.4 | 40.4 | 54.0 |
| 9 m | 65.1 | 118.1 | 40.4 | 122.0 |
| 12 m | 65.1 | 156.8 | 40.4 | 139.6 |
| 16 m | 65.1 | 165.0 | 40.4 | 139.6 |

With `--grid` the survey varies sun azimuth and elevation across nine combinations. In the December 2026 study, ten distances from 0.12 to 16 m at each angle gave absolute centre errors below 0.5 mm for the averaged contact strips. The separate 4 cm case is deliberately retained. At a low angle this plate has less than 12 mm vertical clearance and can fall inside the depth allowance, so there may be too little contrast to measure. A large, flat calibration sample also favours the renderer more than a thin cable or a moving hull edge.

## Cost and lessons

Four paired views at Light matched byte for byte at dawn and by day. Seven stops each at dawn and by day on High and Study had identical draw counts between the two treatments. The wet street shader used 11 sampler uniforms and the busiest skinned street shader reported 12 across both shader stages on this GPU. Shader programs for the named speakers also linked.

The one-pixel camera sweep uses eight steps along each axis in the middle 72% of the image. At High, 1152 × 648, dawn, the horizontal root mean square luma error fell from 3.803 to 3.669 at `Road` and rose from 2.336 to 2.483 at `Curb`, on a 0–255 scale. Inspect the moving scene too. A sharp, correctly anchored edge can increase this number.

The initial private trial used one RTX 3090, Chrome and Direct3D 11 at 1280 × 720. At each stop the camera script took the median of nine synchronised batches of eight frames. Six fresh sessions per profile ran in the order standard, contact, stepped, stepped, contact, standard. The table averages the seven default dawn stops for each treatment. These are warmed scene draws before any further optimisation. Loading, character simulation, presentation and other hardware need separate measurements.

| Profile | Standard ms | Contact ms | Stepped ms |
| --- | ---: | ---: | ---: |
| High | 6.175 | 6.814 | 6.536 |
| Study | 10.846 | 11.554 | 11.293 |

The stepped trial used only hardware depth comparisons. It saved a binding but the reference edge had the same width at two and three metres. Sparse blocker probes also left a ragged edge around thin beams of light. The continuous estimate keeps the small extra cost visible behind an explicit URL. The standard path remains available in every scene.

A later High comparison on the rebuilt street checked the change to skip unlit faces. `Road`, `Arcade` and `Wall` at 1280 × 720 matched the previous contact filter pixel for pixel, with equal draw counts and equal widths on both reference edges. Their mean of median frame times fell from 7.913 to 7.692 ms in this single pair. The first stop's 90th percentile rose from 12.96 to 18.09 ms. The other two fell slightly. The run supports the visual match. More repeated measurements are needed to establish a speed gain.
