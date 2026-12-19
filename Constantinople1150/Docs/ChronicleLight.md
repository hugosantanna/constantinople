# Light on the Mese

The visual target comes from the approach to the Milion and the bakery in [the district cameras](ChronicleRendering.md). Follow the sun across the paving, then check the bread on both shelves and the wood under the oven. An illuminated sill should retain its cool stone colour beside a warm lamp. Cloth and its shadow should move together.

The lighting is an interpretation. It gives no evidence for the weather, a particular date, the use of any room or the appearance of the precinct in 1150. The original district artwork and the Unreal lighting study remain intact.

## Repeat a comparison

From the project [development shell](../../DEVELOPMENT.md), prepare the browser district once. The survey starts its own temporary local server and a fresh Chrome profile. It does not load or edit a game save.

```powershell
Set-Location Constantinople1150\Chronicle
node --test Tools/light_rig.test.mjs
node Tools/light_reach.mjs light
node Tools/light_reach.mjs light Zeuxippos.Church Zeuxippos.Return Headway.Mile
python -X utf8 Tools/light_survey.py first --hour dawn,day,dusk,night --motion
python -X utf8 Tools/light_survey.py strait --atmosphere coastal --hour dawn,day,dusk,night Headway.Horse WalkFilm.Light Zeuxippos.Church
python -X utf8 Tools/light_survey.py crossing --hour dusk --transition night --motion --frames WalkFilm.Portico
python -X utf8 Tools/light_survey.py reduced --profile light --hour night Bread.Door Bread.Inside MarketLight.Money
python -X utf8 Tools/light_survey.py details --profile study Bread.Fire Weavers.Yard PorticoVault.Nave
python -X utf8 Tools/light_survey.py budget --size 1920 --bench WalkFilm.Light WalkFilm.Road Bread.Inside Weavers.Yard Exchange.Stalls
python -X utf8 Tools/light_survey.py source --sun -25 23 WalkFilm.Light WalkFilm.Road Bread.Inside
```

Use a fresh series name for each comparison. The PNGs and per-hour JSON files live under `Work/Chronicle/Light/<series>/<profile>` and stay out of version control. The `--direct` switch isolates the scene with ACES tone mapping and no camera finish. Pass a JSON object with `--tune` to override light multipliers for the whole series.

- The five brightness values are the 1st, 10th, 50th, 90th and 99th percentiles of display luminance after decoding sRGB. The white count requires all three channels at or above 99%. The dark count requires all three below 4%. A small white sun or a dark wooden roof can be correct. Check the image before drawing a conclusion.
- The walk samples the authored `WalkFilm` path from shade to hearth at 30 updates per simulated second. It records exposure and changes in lamp intensity by **source**, including when slots change. A limit on a physical lamp's change is more useful than watching the sum of all lights. A bright source can jump across the room without changing the sum.
- The transition holds the first camera for 96 updates at 60 Hz and records the largest bearing step, accounting for the angle seam. Add `--frames` to store six walk frames and five transition frames. These come from the live back buffer before presentation, so compare their colour and visibility with the matching fixed camera.
- The budget test draws nine batches of eight frames after warmup. Reading one pixel synchronizes the GPU at each batch boundary. Compare medians on the same GPU with the same camera, resolution, profile, effects and background workload. The measurement excludes actors, gameplay, streaming a cold district, input latency and display presentation. Check the full game separately.

## Choose a sun angle

The browser takes degrees *toward* the source. Bearing zero points along district +X. Positive angles turn toward district +Y, rendered as Three +Z. Elevation is above the horizon. [LightStudy.cpp](../District/Source/Regia/LightStudy.cpp) records the direction of travel of the rays. Add 180 degrees to its yaw, wrap the result and negate its pitch to compare.

| Hour | Bearing | Elevation | Starting point |
| --- | ---: | ---: | --- |
| Dawn | −4° | 19° | Street composition |
| Day | 81° | 32° | District daytime study |
| Dusk | 128° | 14° | District evening study |
| Night | −139° | 26° | District moonlight study |

We compared 58 dawn combinations at four fixed cameras. The district study at −25° and 23° gave a clear bakery floor but left much of the Mese in shadow. At −4° and 19° the sun sits beside the arch, the column shadows run across the paving and the bakery window still reaches the work area. This is a choice of composition. The preset hours do not simulate a date or an orbital path.

```powershell
python -X utf8 Tools/light_scan.py broad --keep
python -X utf8 Tools/light_scan.py fine --azimuth=-6,-5,-4,-3,-2,-1,0 --altitude=17,18,19,20 --keep
```

The CSV reports the percentage of a fixed crop above an approximate linear brightness of 0.24. Use it to find candidates, then inspect the sun against the roof, patterns on the road and how much of the bread counter remains visible.

## Compare the air over the city

Press F3 and open Light in the game to switch between District and Coastal haze. Start with `/?atmosphere=coastal` to compare one of your saves in the new air. Camera captures include the atmosphere and light settings. Neither setting changes the saved story.

Open `/Tools/views.html?view=Zeuxippos.Church&hour=dusk&atmosphere=coastal` on the development server. Switch the last value to `district` for the original sky. In a running scene, `lighting.setAtmosphere('coastal')` changes the sky and district haze together. The selection survives an hour change. Read it from `lighting.atmosphere`. New rigs start in `district`. The two interpretations use the same exposure, lamps, sun, cloud and haze controls.

The coastal study layers smaller irregular forms over the cloud banks. A second sample toward the sun brightens exposed edges. Changing the breeze alters the speed without jumping to another part of the cloud field. A sparse stationary star field is visible through gaps after dark. The stars are decorative and carry no calendar or navigational information.

Beyond 12 metres, coastal daylight leaves more mist near the ground than around the crown of the dome. The haze cools away from the sun. Ordinary scene fog remains on nearby surfaces, at night and on materials outside the district shader. This is an artistic approximation. A trial tracing eight samples for each light shaft changed most bakery pixels by two display levels or less and added cost throughout the image. We kept the lighter haze and the authored moving flour instead.

On High at 960 × 540 the original setting reproduced 36 reference frames pixel for pixel across the four hours. In the dusk view from `Zeuxippos.Church`, the central facade crop at x 605–785, y 297–388 gained contrast. Its 5th to 95th percentile span rose from 14 to 38 levels of 8-bit grey. At 1920 × 1080 on the RTX 3090, switching to coastal added about 0.2 ms to the upward `Headway.Horse` view and 0.06 ms to `WalkFilm.Road` in the district test. These are averages of two median timings per setting, alternating in the same scene. Check cost on the target device.

## How the renderer gets there

- [Lighting](../Chronicle/Engine/lighting.mjs) owns the direction, hemisphere light, moving sky, stationary reflection map and a fixed budget of local lights. `setHour(name)` switches immediately for review. `setHour(name, seconds)` interpolates linear colours and uses the shorter turn between bearings. A new transition can start from the current blend. `setSun(bearing, elevation)` changes direction alone.
- The four sky visibility layers from the district control reflected light and eye adaptation. Bilinear sampling across adjacent survey cells keeps the image steady while walking. The eye opens more slowly when entering the bakery and settles faster when stepping back outside.
- High and Study use the two PCF shadow cascades in Three's `SunLight`. Light uses one camera snapped to shadow texels. Keep large casters out to 48 metres on High and Study, 40 metres on Light. A short range lost the arch shadow even when the arch was clearly in view. Refresh each batch's bounding sphere after changing its instances so Three can cull that batch independently for the eye and both shadow cameras. Opaque, rigid batches can use the built-in depth pass.
- [The district shadow filter](../Chronicle/Engine/illumination-shadows.mjs) estimates a receiver plane from derivatives of the projected coordinates. Each of five comparison samples follows that slope. This matters at low sun angles where using one depth at every tap made the paving shimmer. Nearly edge-on triangles use a bounded slope. The code leaves other Three materials and their shader library untouched.
- [The lamp rig](../Chronicle/Engine/illumination-lamps.mjs) reads the district's oil, evening and window sources. The two oil lights by `BurningBillets` become a coal bed and a broader lip light aligned with the authored oven mouth. Nearby lamps share two, five or eight direct slots by profile. Each one fades to zero before a slot moves. Daylight and fire have separate controls.
- A small volume holds the broad return from all the light sources. Its four channels keep oil, evening wicks, daylight and the hearth independent. The height samples are close together by the floor and farther apart near the high windows. On the current district the texture occupies 3.15 MiB on High or Study and 1.54 MiB on Light. It is generated once per load. This approximation can spill through thin walls. Point lights do not have individual shadow maps.
- [District surfaces](../Chronicle/Engine/surfaces.mjs) use the final unused component in each three-texel palette row for a local shading class. Keep the same `surfaces` array on the district and its texture bundle. The rig and both materials share uniforms through that array's identity. The warm and cool return, fine stone relief and fire colours build on the authored maps. Check the packed height derivative convention in `District/Tools/fabric.py` before changing normal signs.
- The normalized byte at offset 15 of each 24-byte packed vertex supplies `aLoose` only for `LiveHearth`, `ShadeCloth`, `Wick` and `Dust` models. Static models use zero. Keep the motion tag consistent across all instances of a model. Check the authored weights in `District/Tools/breeze.py` and `District/Tools/install.py`. If another class needs displacement or cutouts, update `needsDepth` and exercise both the colour and depth shaders.
- The two sides of the bakery linen have different texture coordinates and baked tints. `cloth_edge` in `District/Tools/bakehouse.py` emits them as consecutive quads. Drawing both over each other made a checkerboard. At load time the renderer marks matching opposite fabric quads with `aLined` so only the facing side draws. Ordinary cloth remains two-sided. Recheck `WalkFilm.Portico` if you reorder the packed indices. Canvas decoding also drops hidden colour at zero alpha. Compensating at the powder mask edges avoids dark outlines under the kneading board.
- [The sky](../Chronicle/Engine/illumination-sky.mjs) follows the eye. A broad, prefiltered environment supplies highlights to stone, bronze and eyes. A separate directional light produces the hard solar reflection. The cloud pattern is visual and does not cast weather shadows.

## Tuning and regression checks

Use the exported `lightingLimits` for names, ranges and steps. The defaults are one except for [tabletop contact](ChronicleCounterContact.md), which starts at 0.8. `tune` accepts partial changes and clamps finite values.

| Controls | Check |
| --- | --- |
| `exposure`, `adaptation` | Read the worktop from the doorway, enter the room and turn back to daylight. |
| `sunlight`, `ambient`, `bounce`, `softness` | Compare direct light, cool shade and indirect warmth under the colonnade. Check the foot of each column. |
| `lamps`, `window`, `flame` | Separate all local light, daylight apertures and fire. The fire control also affects visible flames. |
| `fog`, `cloud`, `wind`, `dust` | Check distant arches, the moving awning and the subtle flour motes. Light omits the motes. |

Before changing Three, run the Node checks **and** the browser survey. The material extensions rely on shader chunks and the sun shadow layout from the pinned dependency. A successful import alone cannot detect missing shader hooks or an unsupported GPU path.

## Night and motion findings

The Light profile uses two direct lights, small colour maps and a single shadow map. It keeps detailed paving and nearby small, infrequently repeated meshes. Using distant geometry everywhere opened triangular gaps in the road and bakery floor. Restoring full detail throughout the nearest six metres brought in most of the surrounding street and more than doubled the triangles on the approach. The selective rule preserves the floor and counter at a lower cost.

The normal 64 metre range on Light hid Hagia Sophia from the square. [District](../Chronicle/Engine/district.mjs) now keeps named batches of the exterior together around the dome and skips the hidden far flank. The column and outer arcade stay visible across the square. Drawing only the roofs left them suspended above missing galleries. Cutting triangles by material also left holes in the towers. Keep the named groups in sync when changing the source meshes. Walk out of `Zeuxippos.Vestibule`, look back from `Headway.Mile` and check the arcade at `Zeuxippos.Return`.

[The reach check](../Chronicle/Tools/light_reach.mjs) reads the prepared district index and runs the real streaming selection at the review cameras. It prints the ten largest views or the stops you specify. `dome` and `column` report whether the camera or its shadow pass requested the corresponding model. They cannot tell if a wall obscures it. The estimates count unique geometry buffers requested at each view, excluding cached earlier views, textures and render targets. Across 260 stops the largest request on Light was 91.9 MiB within the 210 MiB cache. At `Zeuxippos.Church` the added exterior increased the request from 27.0 MiB to 51.0 MiB. The approach to the bakery at `WalkFilm.Road` stayed at 64.5 MiB.

The following comparisons used desktop Chrome on an RTX 3090. They describe the particular development build and review cameras. They are useful for catching regressions on another machine with fresh matched frames.

| Light at night, 1152 × 648 | Earlier pixels below 4% | With direct shadow adjustment and local detail |
| --- | ---: | ---: |
| `WalkFilm.Road` | 23.8% | 7.8% |
| `Bread.Inside` | 21.4% | 5.6% |
| `Weavers.Yard` | 29.0% | 5.9% |

The direct path now has a modest lift in the deepest shadows, while HDR output still uses the camera finish. The two direct slots can both be occupied by evening lamps. The return light texture keeps the oven warm in that case. Tiny lit wicks follow their authored visibility limits so their apparent size alone cannot extinguish them.

For a camera pan, freeze the current finish and use the same finish for the second run. The following example assumes a clean pair of local review labels.

```powershell
python -X utf8 Tools/filter_review.py shadowStart --freeze --motion --stops Exchange.Stalls WalkFilm.Road Bread.Inside Weavers.Yard
python -X utf8 Tools/filter_review.py shadowEdit --reference shadowStart --motion --stops Exchange.Stalls WalkFilm.Road Bread.Inside Weavers.Yard
```

At 1280 × 720 on High at dawn, the 95th percentile of the aligned one-pixel pan error fell from 6 to 2 grey levels at `Exchange.Stalls`, from 4 to 2 at `WalkFilm.Road` and from 4 to 3 at `Weavers.Yard`. The bakery stayed at 3. Nine taps gave only a small further reduction in mean error. Inspect a low column base and the shadow of a canopy before accepting a numerical improvement.
