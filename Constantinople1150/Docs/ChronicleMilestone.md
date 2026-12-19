# District 88 development review

The Unreal walk was built from the district on `9c7d554` with the Windows setup and launch changes through `0147f6d`. Chronicle has a separate browser renderer, controls and save format. The observations below cover a development checkout, with no change to the release number or launcher. Screenshots, builds, timings, bakes and local machine paths stay outside Git.

## Repeat the review

1. Run the [Windows setup](../../DEVELOPMENT.md), `.\Develop.cmd Verify`, `.\Develop.cmd Geometry -CheckCloth` and the two checks below. Use the actual district and a clean editor import. Refresh the scene audit after import.
2. Build and inspect the bread workshop master in Blender. Compare the porch in the editor, the packaged walk and Chronicle. The three programs use different lighting. Make lighting comparisons within a single renderer at a repeatable camera.
3. Use the [acceptance list](QUALITY_CONTROL.md) for the Unreal walk and [play session](ChronicleQA.md) for Chronicle. In the browser compare restored journeys, action timing, evidence legibility and entrances at both widths. Include the Portuguese controls.
4. Package under an unused development label. The example below assumes the package exists. Keep the last known working package.

```powershell
. .\Develop.ps1 Shell
python -X utf8 "$district\Tools\renewalcheck.py"
python -X utf8 "$district\Tools\postcheck.py" --strict
python -X utf8 "$project\verify.py" --scene
$test = "$district\Tools\PackagedTest.ps1"
$game = "$project\DistrictBuildDev88Walk\Windows"
& $test -Folder $game -Route WalkFilm -GroundOnly -CheckCrowd -Fps 30 -Label WalkGround
& $test -Folder $game -Route RenewalFlight -Width 1440 -Height 810 -Mute -CheckCrowd -Label WalkStone
& $test -Folder $game -Route RelicStudy -Width 1440 -Height 810 -ShowUI -Mute -CheckCrowd -Portuguese -Label WalkText
& $test -Folder $game -Route Trades -LiveTiming -Width 1920 -Height 1080 -Mute -Label WalkTiming
```

The route outputs are under `District/Checks/<label>/Saved/DistrictReview/<route>`. A ground test exercises movement and interaction without establishing visual quality. Label each timing run separately. The live route changes a little with frame rate.

## Observations on 19 December 2026

* Verified 473 source records. The geometry rebuild produced 832 models, 32,405 placements and 157 residents. The cloth pass sampled six poses at six frame rates. The bread master inspection covered 175 meshes and 943 placements. A static door render was dark. This study established the assembly, with further light work required to match the walking view.
* The four exedrae had 464.5 mm measured clearance to the aisle mosaic. The eight square posts had at least 90 mm accent clearance. The four winged figures had 616.7 mm of margin. The double-barred relic measured 128 and 182 mm across the arms. The post test returned 384 shafts, zero close pairs and **22 contacts** with surrounding art. Six were with the pulpit, sixteen with the templon panels and their joins. Strict mode checks close pairs. It does not certify these intersections.
* The imported map built and ran in Unreal 5.9. BreadTrade had 38 moving residents and a 0.242 cm measured handoff gap. Editor checks included BreadWalk, WalkFilm, Plaques and Portuguese PlaqueText. The packaged run covered 23 ground routes, including the 20 named in the 88 regression list. Shoulder, Bread, RelicStudy, RenewalFlight, LightSweep and Zeuxippos yielded 104 rendered frames. PlaqueText and RelicStudy with interface visible added 18 and 6 frames per language. We checked selected images visually, including the five renewal details below.
* On an RTX 3090, the muted 1920 × 1080 Trades route reached 61 marks in both runs. The first travelled 528.21 m, the second 529.84 m. Performance numbers apply to this package on this machine. Asset preparation, the slower first tick and the player's display are separate concerns.

| Trades | FPS | Mean frame | 95th percentile | 99th percentile | Mean GPU | Frames over 33 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| D88TradeTiming | 117.71 | 8.50 ms | 9.69 ms | 10.64 ms | 7.44 ms | 2 |
| D88TradesRepeat | 114.82 | 8.71 ms | 9.89 ms | 16.80 ms | 7.56 ms | 0 |

The second test overlapped some browser work early on. Its worst frame was 25.42 ms. The market warrants another isolated run before drawing a conclusion. The browser has its own [rendering](ChronicleRendering.md), [lighting](ChronicleLight.md), [cast](ChroniclePortraits.md) and [street](ChroniclePeople.md) measurements.

## Review scores

These are one reviewer’s provisional judgements for the sampled **Unreal** views. The project target is 9 in each area. No historical approval, release certification or human comfort testing is implied.

| Category | Score out of 10 | Visible or measured reason |
| --- | ---: | --- |
| Historical fidelity | Unrated | Geometry checks do not resolve evidence for each reconstructed surface. Review against the source notes. |
| Architecture | 8 | Crimson and Wine read as nested vaults and supported ornament. Inspect blind openings and dark recesses from additional angles. |
| Geometry | 8 | Clear arch offsets and relief on WhitePier. Globe studs and the tree’s rope show facets up close. Check the post contacts separately. |
| Materials | 7 | Porphyry and gold are distinct. The white revetment in Wine reads as wide parallel bands, and the bark in Hitch is soft. |
| Close detail | 7 | The projecting rosette has separate petals and the binding has distinct turns. Rope fibres, bronze transitions and edges need work. |
| Lighting | 8 | Daylight separates the gold vault, dark carving and cool stone. Some distant openings in Wine read as solid grey. |
| Wear | 6 | Globe has streaks of patina with abrupt boundaries. The white support spots repeat. Compare closer to joints and rain paths. |
| Storytelling | 7 | The loaf exchange and readable object labels establish actions and places. The experimental RPG story plays in Chronicle only. |
| Consistency | 7 | The warm entrance and cool interior hold together. Detail density changes noticeably from branches and leaves to bark and knots. |
| Immersion | 7 | Moving workers, handoffs and a continuous trade walk help. Inspect camera contraction at narrow turns and the distant plain horizon in Globe. |
| Stability | 8 | Two complete Trades runs and the ground and image checks passed. A cold editor initially showed fallback materials. |
| Runtime | 8 | Both averages exceeded 110 FPS. Two first-run stalls remain unexplained. No slower GPU or extended session was tested here. |

## Defects to revisit

| Severity and place | Evidence and likely cause | Action and retest |
| --- | --- | --- |
| High, market approach | Leg 9 of Trades near (−191.5, 112.3) had frames of 492.10 and 107.78 ms. No matching pending pipeline state spike. Cause unknown. | Repeat in isolation, save a trace if it recurs, compare wall time and game, render and GPU timings. Retain the first result. |
| Medium, editor Mese | The first Shoulder capture had a checkerboard while textures were still being built. The warm capture and packaged frame showed the surfaces. | Allow the initial build to finish. Recheck a cold load with the same camera before using it as an art reference. |
| Medium, templon and pulpit | Contact detection samples through the surrounding art. One point at (24.52, −6.57) measured 176 mm into a panel join. The intended construction needs inspection. | Isolate the two pieces in a section view. Distinguish a housed connection from a visible overlap before changing a generator. Recheck the same heights. |
| Medium, Hitch and Globe | Rigid rope turns, coarse bark and sharp plate boundaries remain visible at the close camera. Source detail and sampling both need comparison. | Review the authored surfaces and UV scale at the exact marks, then compare at human distance. Check new geometry in Blender and in the packaged walk. |

The rendered interface checks use scripted input. Physical controller, audio playback, a complete manual relic interaction from a fresh install and other GPUs are still open checks.
