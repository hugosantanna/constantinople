# Rain on the Mese

Watch the runnel alongside the colonnade. The sky catches on the dished stones below the spouts. Step under the cloth and most of the glare disappears. When the rain stops, the highlights settle first, then retreat into the hollows. The raised centre of the street and the bakery threshold should clear before the drains.

This study builds on [the stone pass](ChronicleStone.md). The dressed blocks, spout positions and dips come from the district. The weather and the optical properties of each wet patch are **E** interpretations. They imply no specific event or excavated drainage pattern.

## Inspect the paving

Prepare the current sources with `Develop.cmd PrepareRPG -KeepCast` and start the [local development server](../../DEVELOPMENT.md). Compare [rain](http://127.0.0.1:11500/Tools/views.html?view=WalkFilm.Road&hour=day&weather=rain&inspect=1), [rain over dry stone](http://127.0.0.1:11500/Tools/views.html?view=WalkFilm.Road&hour=day&weather=rain&wetness=0&inspect=1) and [the clearing sky](http://127.0.0.1:11500/Tools/views.html?view=WalkFilm.Road&hour=day&weather=after&inspect=1). Use the same window size and aim. For a lower view, run this in the inspection page console.

```js
await window.view('WalkFilm.Gutter', 'day', { height: .72, pitch: -14, yaw: -13 })
```

The [study tool](../Chronicle/Tools/rain_surface_study.py) can hold the same sky, camera, airborne water and lights across each comparison. `--weather` chooses the atmosphere. `--state` changes only the paving. `original` runs the unbound dry program, `dry` keeps the wet program bound with no water and `restored` returns it to the dry endpoint. The named rain, downpour and after settings come from [weather.mjs](../Chronicle/Engine/weather.mjs). `drying` represents 35 percent remaining wetness.

```powershell
Set-Location Constantinople1150\Chronicle
node --test Tests/rain-surface.test.mjs Tests/stone.test.mjs Tools/light_rig.test.mjs
python -X utf8 Tools/rain_surface_study.py stone --hour day --crowd
python -X utf8 Tools/rain_surface_study.py storm --weather rain --state dry,rain,restored Gutter Road Money Baker Nave
python -X utf8 Tools/rain_surface_study.py shine --hour dawn,dusk --state dry,after --motion Gutter Road West
python -X utf8 Tools/rain_surface_study.py shower --hour day --state dry,rain,restored --cycle Gutter Road Money Baker Nave
python -X utf8 Tools/rain_surface_study.py cost --hour day --state rain --bench Baker Gutter Road West Money Market Nave
```

Read the pictures and reports in `Work/Chronicle/RainSurface/<series>/<profile>`. Use different labels when changing the conditions. For cost comparisons use separate runs of `--state original` and `--state rain`, in that order and reversed. The timing loop advances lights, so compare dry pixels only outside a timing run.

## Water, cover and reflected light

[wearing.py](../District/Tools/wearing.py) gives the lane a 37 mm fall from crown to gutter and cuts a shallow dish into each flag. In [the shader](../Chronicle/Engine/rain-surface-light.mjs) the height relative to that grade combines with the existing `MeseDrainage03` masks. This follows the wheel tracks and the spouts in the same frame as the dry mineral deposits. As wetness falls, raised spots lose their film before deeper stains. Rain disturbs standing water independently of its volume.

The caller shares [the roof survey](../Chronicle/Engine/rain-roofs.mjs) between particles and ground through `bindRainSurface(data.surfaces, roofs)`. Supply `setRainSurface(data.surfaces, { rain, wetness })` with fractions between zero and one. A late first bind updates the lit material. Further changes use uniform values. Unbinding with `null` releases the reference to the survey. The caller owns its texture. Old caches without the masks retain the dry path.

The shelter channel measures partial coverage at the eaves. A small amount of damp reaches just inside an opening. The more reflective film forms on upward-facing surfaces. Water flattens the normal in a pool and shifts its dielectric reflectance toward 0.0204 at perpendicular incidence. Direct highlights still use the district's own sun, lamps and shadow maps.

High and Study follow a reflected direction through twelve positions in the roof chart. Each position tests the four surrounding heights **before** blending the resulting visibility. Interpolating a real ceiling height with the open-sky marker produced moving dark contours. A thin canopy can be seen beneath, while a deep building blocks more of the reflected sky. The existing light volume supplies the warmer colours inside. These approximations replace part of the broad environment reflection before the material lighting calculation. Light takes a single sample from the existing sky survey in the reflected direction.

The roof chart misses isolated supports beneath a continuous ceiling. At an oblique angle even a small gap between samples can swallow a whole shaft. High and Study also intersect a nearby reflected ray with the two ranks of [portico columns](../District/Tools/portico.py). The renderer sorts the 32 placed supports along the street. A four-step search locates the closest shaft in its row, then a softened cylinder approximates its sides, foot and capital. That keeps the irregular bay widths and lets the sun pick out one side. The shape tolerances, colours and blur are **E** interpretations. If a bake moves a rank or changes its count, the projection falls back to the roof chart.

The method has no frame history and requires no second scene render. It cannot reflect individual moving people, tiny props or exact wall paintings. Deep interiors retain their dry materials. The moisture model describes local retention. It does not simulate flowing water between blocks or change collision.

## Development measurements

For the December 2026 study, four separate Chrome sessions used the same clear sky and cameras on an RTX 3090 with D3D11. The order was unbound dry, wet, wet, unbound dry. The table uses the mean of the two median times for each treatment, in milliseconds per frame. Each median covers nine synchronised batches of eight draws each. The bakery was the first camera to load and timing varied more there, especially on Light.

| Camera | High dry, 1280 × 720 | High wet | Light dry, 960 × 540 | Light wet |
| --- | ---: | ---: | ---: | ---: |
| Baker | 7.61 | 7.80 | 2.54 | 3.04 |
| Gutter | 7.15 | 7.64 | 2.35 | 2.43 |
| Road | 6.70 | 7.24 | 1.84 | 1.94 |
| West | 6.49 | 6.91 | 1.71 | 1.84 |
| Money | 5.99 | 6.59 | 2.08 | 2.18 |
| Market | 4.81 | 5.33 | 1.56 | 1.71 |
| Nave | 6.53 | 6.55 | 2.31 | 2.33 |

This measures district and lamp updates plus drawing. It excludes loading, resident animation, airborne drops and presentation. Measure other machines separately. The five outdoor views took an extra 0.42–0.59 ms on High and 0.08–0.14 ms on Light. In an eight-view comparison with just the column correction toggled, the largest measured increase was 0.094 ms. Other views varied in both directions as the GPU warmed up.

All 18 daylight cameras ran through seven states on each profile. The draw count stayed the same for each camera. The lit program gained one sampler, taking it to ten on High and Study or nine on Light. The largest difference between dry images was a single step on up to 14 colour channels in one image. High and Study also checked for invalid samples in the resolved HDR buffer. Seven High cameras repeated the dry, rain and restored comparison with airborne rain at dawn, dusk and night.

Use `--motion` for subpixel lens shifts as in the [stone study](ChronicleStone.md). The dusk comparison of dry and recently cleared paving at Road, Gutter, Money, Colonnade, Span and Bay showed a maximum increase in root mean square luma error of 0.003 on a scale of 0 to 255. Five of those six crops gave lower errors on both axes.

`--cycle` samples the [passing shower](../Chronicle/Engine/weather.mjs) every second with the air, camera and light held still. It compares the bottom half of the image to its dry starting frame and to the preceding second. The shader program must stay the same and the dry endpoint must match exactly. At High, all five cameras in the shower command passed all 241 samples. The bakery and nave stayed unchanged throughout. Peak mean absolute luma changes from dry were 15.17 at Gutter, 7.88 at Road and 5.56 at Money.
