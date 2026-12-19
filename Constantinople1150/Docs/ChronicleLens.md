# Focus and aperture in Chronicle

Open [Irene at the loom](http://127.0.0.1:11500/Tools/grade.html?view=irene&profile=high&lens=classic).
Choose **Lens** and set focus to 2.1 m and aperture to 6.5. Pin that
frame, choose **Layered** under **Lens blur**, and drag the comparison
divider across her veil, wrists and the offered strip of cloth. Pick
one eye to move focus to her face. Try Anna with the oven behind her.

High and Study use Layered when the floating-point finish is available
and the aperture is open. Direct rendering on Light skips both models.
Use `?lens=classic` or `?lens=layered` for the initial choice. Older saved
lighting studies restore Classic. The new `chronicle.light.v3` format
records `filters.layered` as 0 or 1. Lens settings participate in undo,
reference comparisons and the studio's local save. Ordinary game saves
are unchanged. See [Light & lens](ChronicleFilters.md).

## What the filter does

The projection gives a focal length on a 24 mm vertical gate. Aperture
4 means approximately ƒ/2. Both paths compute a signed circle of
confusion in pixels from camera-axis distance. Nearer surfaces have
negative radii. The radius is capped at the lesser of 11 pixels and
the image height divided by 85.

Classic uses the centre depth to choose a sample radius. Most of its
24 colour taps come straight from the scene, so they can bypass both
edge filtering and contact shade. An out-of-focus foreground also ends
abruptly at the silhouette if the adjacent background pixel is sharp.

Layered adds two draws while the aperture is open.

1. Resolve contact shade and edge treatment into linear half-float RGB.
   Store the signed radius in alpha. Keep the original scene depth for
   focus picking.
2. Reduce each 12 × 12 block to one byte for the largest nearby foreground
   radius. A neighbouring block can contribute to a sharp pixel.

The final colour pass uses the surrounding blocks to estimate the
support of the blur. For narrow discs a 3 × 3 kernel approximates the
disc's variance. For wider ones a 48-point spiral estimates foreground
coverage and background colour separately. Composite them before the
existing bloom, colour controls and tone curve. A closed aperture skips
the extra passes. Targets are reused after the first open-aperture shot.
At 1280 × 720 their raw storage is approximately 7.04 MiB.

Both paths see a single depth layer. A bright feature entirely behind
a foreground card cannot be reconstructed. Watch the lower edge of
the dark card on the test board. Its hidden light bar is visible to
some aperture samples and missing from the centre camera. The small
disc approximation and the finite sampling pattern can also shift
individual high-contrast pixels in motion.

## Repeatable checks

From `Constantinople1150/Chronicle` in the project environment, use the
prepared cast and district. Captures stay under `Work/Chronicle/Lens`.

```powershell
node --test Tests/lens.test.mjs Tests/weather.test.mjs
python -B -X utf8 Tools/lens_survey.py district --count 128
python -B -X utf8 Tools/lens_survey.py near leon irene anna --count 96 --focus 2.1 --aperture 6.5
python -B -X utf8 Tools/lens_survey.py close leon irene anna --count 96 --range .82 --aperture 1.15
python -B -X utf8 Tools/lens_survey.py high irene --count 0 --bench 6 --motion
python -B -X utf8 Tools/lens_survey.py study irene --count 0 --bench 6 --motion --profile study
python -B -X utf8 Tools/filter_panel.py lens-controls
```

The reference moves the camera pupil around a disc, compensating the
projection so the plane of focus stays fixed. Opposite camera positions
are paired. Each sample resolves contact and sharpness before linear
RGB accumulation in a pair of float32 targets. The final transfer
function runs once. The scene, pose and lights remain fixed. Bloom,
grain and vignette are disabled for this measurement. `half` estimates
convergence by comparing half the samples with the full sweep. The blue
channel of the circle-of-confusion diagnostic flags capped pixels.
Compare uncapped cameras for a fair thin-lens test.

In the development comparison below, the references used 128 views at
1280 × 720, High, daylight. Root mean square error uses 8-bit display
RGB values. The edge measure covers a band around changes of more
than 0.6 pixels in signed radius. No camera in this table hit the cap.

| Shot | Classic | Layered | Classic edge | Layered edge |
| --- | ---: | ---: | ---: | ---: |
| Three-depth board | 12.25 | 5.13 | 30.98 | 12.85 |
| Leon | 3.50 | 1.32 | 5.22 | 3.50 |
| Irene | 3.81 | 1.60 | 6.21 | 5.14 |
| Anna | 4.53 | 1.46 | 4.34 | 3.43 |
| Zoe | 2.86 | 1.16 | 2.36 | 1.83 |
| Stranger | 3.13 | 1.33 | 4.80 | 4.30 |

On Chrome through ANGLE D3D11, RTX 3090, 1280 × 720, Irene at her
usual dialogue distance, the median paired cost of the final colour
and lens work rose by 0.23 ms on High and 0.18 ms on Study. Six warmed
pairs of six frames alternated order. The corresponding whole-render
differences were +0.03 and +0.13 ms, within the variation between
batches. These timings exclude gameplay updates and include CPU,
driver and scheduling overhead. Measure again on slower devices.

Over ten half-pixel pans, High's mean half-step brightness residual
went from 0.640 to 0.628 levels. Its one-pixel residual rose from
0.145 to 0.148. Study went from 0.648 to 0.634 and 0.136 to 0.140,
respectively. The one-pixel 95th percentile stayed at one level on
both profiles. Use all three measures alongside the images.
