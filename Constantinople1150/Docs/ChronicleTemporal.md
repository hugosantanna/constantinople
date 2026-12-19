# Comparing motion and tripod sampling

This is a development option for Chronicle on High and Study. It requires the existing half-float HDR path. Light and ordinary launches allocate no history. The flag is local to the URL. A saved grade, campaign or preset will never turn it on.

## Use in the district

Append `temporal=motion` to the game query. For example, open `/?profile=high&temporal=motion` on the local server. The view uses the normal, unshifted camera. Walk past a bright colonnade, turn, then watch a narrow weapon cross a dark cloak. A new shot starts with the current frame alone.

For an interactive comparison, open

```text
/Tools/grade.html?profile=high&temporal=motion&view=walk&compare=1
```

Press Play to cross from the street into the bakery. Drag the divider over the edges of the white columns. On the Lens tab, **Sampling** offers five choices.

| Choice | Result |
|---|---|
| Standard | The ordinary spatial filter and current light settings |
| Motion | Reprojected colour when depth and motion agree |
| Tripod ×9 | A fresh nine-view still for the paused pose |
| A/B Motion | Standard on the left and Motion on the right, live during playback |
| A/B Tripod | Standard on the left and the integrated still on the right |

Each A/B pair shares a pose, weather clock, lights and centre depth. The comparison presents both grades and copies the first drawing buffer to the existing reference canvas. Use the single view for timings. Selecting a tripod stops playback. Play switches the tripod back to motion. A scene seek resets history, as do the ordinary pinned comparison and diagnostic views. Use Pin frame for the usual separate light and weather comparison.

## Implementation

`Engine/temporal.mjs` stores two alternating RGBA16F images, with linear colour in RGB and positive view-space distance in alpha. This costs 16 bytes per pixel. An extra velocity target with depth is allocated when a nearby opaque actor has a valid previous pose. Its cost is about 12 bytes per pixel including a 32-bit depth allocation. Together that is roughly 55 MiB at 1920 × 1080, plus small pose textures. No previous frames are stored on disk.

* Project the current depth into the previous camera. Reject off-screen, behind-camera and out-of-volume positions. Compare each of the four bilinear samples to the predicted distance. Estimate local depth slope from the nearer neighbour on each axis and require more than 83% coverage. This limits light leaking onto a newly exposed wall.
* For nearby actors, `Engine/temporal-actors.mjs` draws position-only proxies with current and preceding bones. A shared bone order and identical inverse binds allow the mesh parts to reuse one snapshot. A pose is accepted only where the current opaque scene depth agrees. The preceding distance also carries a sign marker for the iris material. A short catchlight needs the current sample as it crosses the pupil.
* Clip history to the neighbourhood in a compressed luminance and chroma space. Keep the current pixel inside those bounds even at a bright local peak. At most 47% of the resolved colour comes from history. Low-contrast regions retain the original dark tones and signed dither. Sensor grain, the HUD, the lens and bloom follow the resolve.
* Reset on shot changes, focus diagnostics, a changed camera or scene, resizing, projection changes, large exposure changes, movement over 0.65 m, a turn over about 7.25° or a gap over 200 ms. The explicit cut key in `Stage.paint` covers speaker, line, viewpoint, hour and gallery changes.
* The tripod evaluates one pose over a 3 × 3 subpixel grid. The shadow map is held for the additional samples and the centre sample is last. The lens, focus picker and contact pass retain the original depth. A second 5 × 5 grid in the test harness checks convergence. Both still modes reduce the ordinary spatial smoothing to 38% of the chosen strength.

The motion pass deliberately uses natural movement. Adding projection jitter to every live frame made thin hair shimmer. The crowd, transparent vessels, unskinned staff, rain and loose district fabric rely on the camera transform, depth and colour tests. Their independent motion is not tracked per vertex. The first-person arms draw separately after the finish. At rest the district returns to the current spatial image. Use the tripod when a static, highly sampled still is the goal.

## Reproduce the checks

Run from `Constantinople1150/Chronicle` with the prepared cast and district.

```powershell
node --test Tests/temporal.test.mjs Tests/lens.test.mjs Tests/coverage.test.mjs Tools/light_rig.test.mjs
python -B -X utf8 Tools/temporal_review.py mixed leon start duel --trial mixed
python -B -X utf8 Tools/temporal_review.py action leon anna duel --trial action
python -B -X utf8 Tools/temporal_review.py eyes leon anna --trial eyes
python -B -X utf8 Tools/temporal_review.py shelter start anna --trial walk --profile study --hour night --weather rain
python -B -X utf8 Tools/temporal_review.py turn start duel --trial turn
python -B -X utf8 Tools/temporal_review.py whip start --trial whip
python -B -X utf8 Tools/temporal_review.py cuts start --trial cuts
python -B -X utf8 Tools/temporal_review.py tripod leon start --trial tripod --steps 4
python -B -X utf8 Tools/temporal_review.py studio --trial studio --width 1280 --height 800
python -B -X utf8 Tools/temporal_review.py timing leon start duel --trial timing --steps 48 --width 960 --height 540
```

Results include PNGs, input hashes and `report.json` under `Work/Chronicle/Temporal/<label>`. The motion trials compare the baseline and candidate with a nine-sample still of the same frozen pose. The test holds an independent history and extends its timeout while the extra reference views are drawn. The cut and timing trials retain the ordinary timeout.

Mean absolute error and RMS are display luminance differences on the 0–255 scale. The reported `delta` is the mean change in the signed error against the reference from frame to frame. This avoids rewarding a frozen picture. `trail` counts large errors opposite to the true direction of luminance change, as a share of pixels whose reference changed by more than 14 levels. It is a proxy. Check the images around moving silhouettes, catchlights and hands as well. `energy` compares gradient magnitudes on reference edges, with a target near one.

## Development observations

The 640 × 360 hardware Chrome test used twelve frames per motion scene. These are representative measurements from this district and cast. Actor animation, displays and drivers can vary.

| Scene | Mean absolute error, standard → motion | Frame residual, standard → motion | Large trailing errors, standard → motion |
|---|---:|---:|---:|
| Leon with camera shift | 0.561 → 0.497 | 0.702 → 0.597 | 0.20% → 0.14% |
| Street with camera shift | 1.161 → 1.011 | 1.501 → 1.189 | 1.89% → 1.42% |
| Sparring with camera shift | 1.246 → 1.076 | 1.611 → 1.243 | 0.79% → 0.52% |
| Night rain, street, Study | 0.400 → 0.370 | 0.592 → 0.521 | 0.13% → 0.12% |
| Night rain, Anna, Study | 0.282 → 0.247 | 0.436 → 0.376 | 0.07% → 0.06% |

The first rainy trial increased the street mean error to 0.517. Gating on local luminance variation kept the filter from integrating the display dither. Using the same history weight on an eye and on wool dulled the small highlights. A reactive weight for the iris material preserved those glints. Check an actual blink as well as a held eye.

In the action-only trial, individual fast-moving pixels on Anna and the sparring pair could still lose a little detail. Their mean moving-region errors rose by 0.072 and 0.005 display steps respectively even as total frame error and large trails fell. The 8.3° turns reset on every frame after the first. All nine deliberate reset tests reproduced the current spatial frame exactly.

Against the 25-sample still, the tripod reduced mean absolute error from 0.638 to 0.226 for Leon and from 1.253 to 0.372 on the street. These captures cost nine scene draws each. Keep the option for paused comparisons and film frames.

### Timing

For each view the timing harness warms ten pairs, shifts the projection slightly and alternates the draw order. It times the complete render through a one-pixel synchronous readback. The figures include CPU and driver work. They do not estimate game FPS or the separate cost of playing the simulation. Close other renders and compare on the same device.

| Profile and conditions | Resolution | Pairs | Median paired change | 10th to 90th percentile |
|---|---:|---:|---:|---:|
| High, dawn | 960 × 540 | 144 | +0.20 ms | −0.87 to +1.17 ms |
| Study, dawn | 960 × 540 | 144 | +0.10 ms | −0.90 to +1.17 ms |
| Study, rain at night | 960 × 540 | 96 | 0.00 ms | −0.75 to +0.85 ms |
| High, dawn | 1920 × 1080 | 108 | +0.35 ms | −0.73 to +1.50 ms |
| Study, dawn | 1920 × 1080 | 108 | +0.10 ms | −0.83 to +1.03 ms |

The 600 pairs had no history resets during the measured frames. Dawn covered Leon, the street and sparring. Rain covered the street and Anna. Each motion draw added one fullscreen pass plus 10–24 nearby mesh draws, with one bone snapshot per visible rig. Individual differences move in both directions within measurement noise. For the larger views use `--width 1920 --height 1080 --steps 36`. For rain use `start anna --profile study --weather rain --hour night`.
