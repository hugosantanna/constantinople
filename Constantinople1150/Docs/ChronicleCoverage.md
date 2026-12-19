# Multisample coverage of painted detail

Thin locks, beard ends and street relief can be narrower than one display pixel. With multisample antialiasing, a triangle can cover a sample while missing the pixel centre. The interpolator may then estimate pigment at a point far outside that triangle. Even a source mesh with vertex colours entirely in range can yield a negative or implausibly bright linear colour. Bloom spreads the brightest spikes and a history filter can preserve a bad sample for several frames.

## What changed

`Engine/coverage.mjs` inserts the GLSL `centroid` interpolation qualifier for the matched vertex and fragment declarations of `vColor` on the affected materials. An implementation can keep its usual interpolation on a fully covered pixel. At an edge, the sample has to lie within the covered part. For street residents, `vChart` also carries the baked local shading value that can drive indirect light below zero. It receives the same qualifier. The primary UVs and normals retain their existing interpolation.

The change introduces no toggle, uniforms, branches, textures or additional render passes. The edited declarations live on the project materials. Three's shader chunks, masked depth, geometry, lamp glass and camera exposure are untouched. This correction retains legitimate HDR highlights. A post-process clamp would only conceal the negative half of the problem.

## Repeating the comparison

From `Constantinople1150/Chronicle`, with the prepared district and cast available, run

```powershell
node --test Tests/coverage.test.mjs Tests/portraits.test.mjs Tests/lamp-glass.test.mjs Tests/stone.test.mjs Tests/rain-cast.test.mjs
python -B -X utf8 Tools/coverage_review.py dawn --profile high
python -B -X utf8 Tools/coverage_review.py light --profile light
python -B -X utf8 Tools/coverage_review.py rain --profile study --hour night --weather rain
```

The tool loads the real scenes twice. Its reference page serves the same project shaders with only the `centroid` qualifier removed. Each run writes images and `report.json` beneath `Work/Chronicle/Coverage/<label>`. The report stores input hashes, sample and draw counts, minima, representative invalid coordinates and single-sample control hashes.

Use `Tools/blocking.html` for a manual check. Inspect Leon's hair where the sky crosses its silhouette, Anna's brow, silhouettes in sparring and the crowd along the main street. At the gallery pickup and a lamp cone the tool compares visible glass against hidden panes, verifies depth where the HDR target exists and tracks a one-pixel pan for eight steps.

Light draws straight to the web canvas with browser antialiasing. It has no linear HDR readback. The report records its actual canvas sample count and a separate one-sample control rendered to half float. High and Study also provide the scene's linear half-float colour before bloom, contact darkening or grade. The negative count measures individual RGB channels. Values above one are legal radiance.

## Observations in the development district

On the Windows Chrome hardware path at 640 × 360 with four samples per pixel, the linear results were

| View | High dawn, centre → covered | Study rain at night, centre → covered | Same night, no dither, centre → covered |
|---|---:|---:|---:|
| Leon | 26 → 0 | 10 → 0 | 9 → 0 |
| Anna | 21 → 0 | 25 → 10 | 14 → 0 |
| Street | 53 → 0 | 72 → 52 | 18 → 0 |
| Crossed staves | 30 → 0 | 24 → 0 | 20 → 0 |

The worst original dawn channel was −3.246. The last five incorrect channels in the sparring trial were isolated by hiding just the weapon's ash material. Opaque hand props with painted vertices now receive the same interpolation. A prop that already owns a shader hook keeps it.

The remaining small negative channels at night also appeared in single-sample shadow. Three adds a signed dither of up to half a display step (0.5/255) to the district and residents, even on the linear target. Removing it in a second test draw eliminated every remaining negative on both targets. With the normal dither the lowest corrected value here was −0.000692. Retain the undithered probe when editing dark materials. A blanket tolerance would hide genuine mistakes.

The comparison checks for new draws or shader programs and verifies the hidden-glass control. Hardware rounding can change a few single-sample values. Use `singleCount`, `singleMean` and `singlePeak` alongside the exact hashes. The mean is over pixels using the largest absolute RGB difference at each pixel.

Across all twelve poses the draw and program counts matched. All four Light single-sample buffers matched byte for byte. Ten of the twelve control buffers were exact. The largest mean linear difference in the other two was 1.49 × 10⁻⁸, with a peak below 0.000092. Across six glass comparisons the change in the glass contribution averaged less than 0.001 display steps. The four HDR frames had zero changed depth pixels. The 95th percentile of the pan residual stayed the same on every paired lamp shot.
