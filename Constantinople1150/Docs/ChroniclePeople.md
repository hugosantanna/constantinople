# People on the Mese

On the road at dawn, watch the boots of the passing workers and the merchant standing by the curb. The nearest planted foot should darken the paving. The raised shoe should cast a softer shade. At the bakery, compare the seller's eyelids, cheeks, veil and clasp. During a conversation, watch a passer cross the foreground. Their task should continue even when they leave the shot.

## Inspect the game

Start [the Chronicle](../Chronicle/README.md) from a prepared checkout. In play, press **F3** and toggle the residents. Their floor shadows should disappear and return with them. The named cast and their props should stay in place. Use [the light and lens panel](ChronicleFilters.md) to inspect a face under different light, with focus blur disabled first.

The tests below start a local server and a clean browser. Each study writes to its own ignored directory under `Work/Chronicle/CrowdStudy`. A label such as `courtHigh` names a directory. Choose a fresh label to preserve an earlier comparison.

```powershell
. .\Develop.ps1 Shell
Set-Location Constantinople1150\Chronicle
node Tools/check_pack.mjs
node Tools/crowd_check.mjs
python -X utf8 Tools/crowd_audit.py survey
python -X utf8 Tools/crowd_review.py courtHigh --profile high --game --walk --crossings --seconds 4 --shots road face buyer guest boots walk counter anna
python -X utf8 Tools/crowd_review.py courtLight --profile light --walk --crossings --seconds 4 --shots road face buyer guest boots counter
```

The named road and bakery views use the same camera and clock as `Tools/people.py`. The extra head and foot views aim at measured landmarks on a posed resident. `face` and `buyer` are inspection lenses, separate from the playable shoulder camera. `--game` also enters through the menu, follows the guide to Anna, starts her conversation and toggles the residents in F3. It uses the current campaign UI.

- `--seconds 4` measures the full scene with the renderer off for residents, then on at 24 and 60 simulated updates per second. The clock and all route positions, stride phases and idle phases must agree. Batch-end pixel reads wait for the GPU. Timing includes browser and driver work.
- `--walk` steers the visitor along a five-second first-person arc past the Mese shops. Read `walk` in `study.json` for travel, missed frames, the peak number of full-detail residents, endpoint difference and timings. The camera samples are recorded at matching moments. The timing excludes batches that write images.
- `--crossings` places a copy of a walker in front of Anna, the gallery witness and the stranger, then to the side, behind the speaker and inside the near camera. It tests a stationary bystander at the fade boundary. This is an artificial sightline test. The original street is restored after each comparison.
- `--pan` shifts the projection by half a pixel over a frozen portrait. The central crop compares each frame to the matching pixel two steps earlier, and to an interpolated pair one step earlier. Lower residuals may also indicate lost detail. Inspect the veil and eyes at full size before accepting a change.

## Compare a bake in isolation

Freeze the renderer and data **before** making a change. The ordinary game still reads the prepared district. Playwright substitutes only the resident data and selected renderer modules during inspection.

```powershell
python -X utf8 Tools/crowd_audit.py earlier --freeze
python -X utf8 Tools/crowd_review.py baseline --freeze --shots road
# Change the resident packer or renderer, then run the following checks.
python -X utf8 Tools/crowd_audit.py candidate --bake
node Tools/crowd_check.mjs candidate
python -X utf8 Tools/crowd_review.py a --reference baseline --isolated earlier --landmarks candidate --pan --shots face buyer guest boots cloak walk
python -X utf8 Tools/crowd_review.py b --isolated candidate --pan --shots face buyer guest boots cloak walk
```

`--landmarks` supplies the same camera reference to older packs without eye positions. Keep district geometry, navigation, lighting and street simulation fixed between A and B. To publish the cache locally after a resident-only bake, run `python -X utf8 Tools/prepare.py --skip-models --skip-cast` from the Chronicle directory. Use the full preparation command in [the setup guide](../../DEVELOPMENT.md) when the district or named cast changes.

## Source and interpretation

The resident library comes from the existing [ensemble generator](../District/Tools/ensemble.py), [bakery roles](../District/Tools/bakers.py), [clothing and skin](../District/Tools/atelier.py), [portrait fields](../District/Tools/portrait.py) and [native material setup](../District/Tools/install.py). The working set has 157 residents sharing 24 wardrobes, four mesh levels each and 72 performances. Clothing, complexions and poses here describe the game's art. They cannot establish what a particular person in 1150 wore or looked like.

- **Geometry.** Keep native triangle order when exchanging Y and Z. The handedness change already corrects the winding. Vertex RGB is linear. The source colour maps line up without a vertical flip. The pack audit compares every resident level against the source and checks 14 colour maps against the atlas. Normal component quantisation error is at most 0.00394 on these inputs.
- **Coarse folds.** Simplification assigns the nearest source normal. In a folded hem or braid the opposite side can be closer. At the first reduction up to 4.98% of an outfit's triangle area faced away from the assigned normals. The coarse shader blends the worst disagreements toward the visible polygon before applying the normal map. Full-detail meshes keep their authored normal field.
- **Skin.** Four bakery rigs include a second UV chart and a mask in vertex alpha. The first two levels preserve both. Twenty other full-detail wardrobes derive a weaker metric chart from the original eye line. That adaptation estimates scale from eye height. Only the bakery coordinates are authored. Skin scatter is a warm indirect response and reduced specular reflection. It approximates the native material. Hair sheen and cloth nap depend on received light.
- **Ambient contact.** The packer splats rest-mesh area into a 14 mm grid and samples two smoothed fields outside the surface. All levels share one field. Held items do not darken the skin permanently. Close bakery rigs already have baked shadow colour and receive a reduced correction. Ambient visibility only modulates indirect light.
- **Feet.** One instanced draw supplies a broad patch and up to two boot contacts per nearby resident. Each sole uses its own ankle and toe matrices. The floor survey handles changes of height. A patch can bridge a narrow groove or the edge of a step. It supplements the sun and screen-space shadows.
- **Visibility.** The renderer selects geometry independently of simulation and retains a level across an 8% boundary band. It preloads adjacent levels and the cheapest silhouette just outside view. Shapes can still change on a large camera jump. Light reserves one close silhouette for the central subject inside 2.35 m. The additional contacts extend to 15 m on Light and 24 m on High. The detailed sole patches fade earlier.
- **Dialogue.** The sightline ends at the actual speaker, including the upper gallery and Milion witness. A walker crossing the line fades through a short multisample coverage band. Standing people switch between full visibility and hidden. This avoids a translucent stationary figure. The renderer leaves collision, work cycles and dialogue unchanged.

## Data contract

The 40-byte point records and index order remain unchanged. `level.appearance` gives the extra byte count per vertex after **all** indices. A missing field means no extra data. Value 1 gives one unsigned visibility byte per vertex. Value 5 adds a block of two half-float UVs per vertex before the visibility block. The loader copies the index slice so the original packed buffer can be released. `model.landmarks` stores each rest-space eye, heel and toe as a joint index followed by Three-space coordinates in metres.

`stage.crowd?.charts` is a uniform wrapper. Bind the wrapper so the neutral texture can be replaced as loading finishes. The resident renderer owns and disposes the texture. A cache from before the appearance pass has no wrapper. The linear RGBA8 array repeats with mipmaps and uses 512 px layers on a default High bake and 128 px layers on Light.

| Layer | Red | Green | Blue | Alpha |
| --- | --- | --- | --- | --- |
| 0 | Pore normal X | Pore normal Y | Roughness | Albedo variation |
| 1 | Expression normal X | Expression normal Y | Density | Flush |
| 2 | Gloss | Unused | Unused | Unused |

The current set of compressed mesh files grew from 40.12 to 41.79 MB. The selected chart adds 1.37 MB on High or 76 KB on Light. Meshes stream on demand. This is the size of all four levels across every wardrobe.

## Measured checkpoint

The first-person arc covered 7.30 m on the 1280 × 720 Chrome run using ANGLE D3D11 on an RTX 3090. The table shows milliseconds per complete frame, with the median and 95th percentile of the synchronised batch averages. The simulation rates do not cap browser playback. These measurements describe one system, a warmed location and the tested campaign version.

| Profile | Simulated Hz | Median ms | 95th percentile ms | Peak full-detail people | Frames missing a resident |
| --- | ---: | ---: | ---: | ---: | ---: |
| High | 24 | 9.30 | 9.68 | 3 | 0 |
| High | 60 | 7.73 | 8.21 | 3 | 0 |
| Light | 24 | 5.13 | 6.40 | 1 | 0 |
| Light | 60 | 3.53 | 4.24 | 1 | 0 |

The two walking endpoints differed by 2 mm. With the visitor stationary for four seconds, the route and motion states matched exactly. Both profiles passed twenty views, all three foreground crossing tests, entry through the campaign, the guided conversation and the F3 toggle. The old Light mesh showed missing eyebrow strands and a sharp break under the seller's chin. Keeping one foreground silhouette restored both at the cost of streaming that wardrobe's detailed geometry.

The cloth filter gave modest results. Across `face`, `buyer`, `cloak`, `guest`, `boots` and `walk` on High, mean half-pixel residual fell from 1.393 to 1.370 levels on an 8-bit scale. The boot crop improved from 0.670 to 0.584. Whole-pixel residual stayed near 0.75 and the cloak still showed some fine shimmer. Further smoothing needs another full-size comparison. These checks cover the browser renderer. Check native Unreal output separately through [the project review process](QUALITY_CONTROL.md).
