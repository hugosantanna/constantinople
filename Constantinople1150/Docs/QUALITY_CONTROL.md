# Acceptance
Inspect skyline over 100 m, architecture at 10–100 m, human scale at 1–10 m and close views at 20 cm–1 m. Compare identical cameras and light. Check seams, repetition, stretching, flat ornament, weight, floating parts, empty spaces, edge wear and construction logic.
At milestone review score historical fidelity, architecture, geometry, materials, close detail, lighting, wear, storytelling, consistency, immersion, stability and runtime performance individually out of ten with evidence. Target 9 or better. Leave untested categories explicitly unrated. Attach severity, location, evidence, cause, fix and retest to defects. Require Blender and in-engine inspection before acceptance.

## East Gardens and the Great Palace · 21 December 2026

See the [packaged walks](EastVisit.md#reach-and-return), [timings](EastVisit.md#timed-walks) and [visual review](EastVisit.md#visual-review) for the First Hill visit at `6631f830a8`.

## 89 · Hagia Sophia, the bakery and the well

Reviewed 19 December 2026. The source branch began at `9c7d554`. The Windows build uses the game code at `355a772`. Later changes add test instructions, a route generator and release records. The complete standard cast is in the project. The two personal likenesses in the local Windows test require separate assets. See [local character checks](RESIDENT_PORTRAITS.md) for the differences.

### Routes and evidence

* **Bread counter.** On the Mese use M then 3, go through the middle arch and look left. In BreadTrade the seller took payment, offered a loaf and let the visitor inspect, store and eat it. Three purchases and meals passed, as did cancellation and an empty purse. The measured gap at the handoff rounded to 0.000 cm. Check the other hand and fingers visually. The measured contact point alone cannot rule out clipping.
* **First close view.** Inspect the greeting, the turn toward the bread and the return to eye contact. Check the lower eyelids at full size, including when the cheeks rise. An earlier local finish produced dark lines under both eyes. Reverting that material, tuning the beard separately and retesting at 3840 × 2160 cleared the lines. The packaged test recorded one fitted seller appearance with zero missing face frames. ResidentDetail showed the cloth buyer twice. A separate test kept the generated head visible during a forced wait of at least 301 frames. The default editor cast and the simple crowd also completed the purchase.
* **Well and market.** At M then 0, greet the neighbours during daylight. Four adults sat, eight stood and three children played. The editor recorded 14 tags, including four while the visitor stood in the way. There were none in the evening. The Windows test counted 741 running footfalls. WellGreetings passed 15 Portuguese greeting checks. The 19 residents of 15 occupied houses use 4.80 km of closed routes crossing thresholds 126 times. LaneWatch recorded 119 handovers with zero contact frames. The shoulder camera test picked up two objects and broke a pot into ten pieces. Eight breakable shapes have 72 closed pieces in total.
* **Church.** At M then 1 turn right, cross the bronze doors and face back toward the [offering](../Preview/Offering89.png). Inspect the gold boundary and the figures from the threshold and both sides. The off-centre view includes 96.84% of the sampled title points. Look above the nave arcades for [two rows of seven bishops](Tympana.md). N1, N4 and N5 have surviving mosaic evidence. The other eleven portraits are optional interpretations. Sixteen ground views and 26,418 lines of sight past the furnishings supplement the 5,152 rays past the cornices. The [upper arcade](Galleries.md) has 36 shafts and 42 arches. The upper gallery is visible from the floor and in flight mode. It is closed to visitors on foot.
* **Source and import.** The geometry and cloth rebuild checked 521 source inputs and produced 945 models, 32,505 placements and 191 residents. The editor saved the regenerated level. UpperCheck, HomeCheck and SouthCheck passed 158, 110 and 70 stops respectively. The Blender bakery master reopened with 188 meshes, 1,099 placements, 158 linked files and 25 matched cameras. Compare the portico and counter shapes, since Blender uses different lighting and omits the runtime cast.

### Performance on the review PC

Windows 11, Core i5-12400F, RTX 5080, DirectX 12, Unreal 5.9. The Shipping executable ran offscreen with the crowd check, streamed characters, real elapsed time, 100% render scale and no screenshot writes. Each row describes a separate run. All used below-normal process priority. The memory run also sampled Windows GPU counters. The frame statistics exclude the initial and final waits. They do not predict frame rates on other machines.

| Walk | Viewport | Limit | Average fps | 95th percentile | Slowest frame | Frames over 50 ms |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| District | 1920 × 1080 | 60 | 59.98 | 16.76 ms | 24.34 ms | 0 |
| District | 2560 × 1440 | 60 | 59.98 | 16.76 ms | 18.02 ms | 0 |
| District | 3840 × 2160 | 60 | 59.46 | 17.88 ms | 22.73 ms | 0 |
| District with memory sampling | 3840 × 2160 | 60 | 57.99 | 18.20 ms | 287.26 ms | 8 |
| Upstairs × 5 | 1920 × 1080 | 60 | 59.99 | 16.74 ms | 20.07 ms | 0 |
| Upstairs × 5 | 3840 × 2160 | 60 | 57.69 | 17.67 ms | 912.56 ms | 7 |
| Upstairs × 5, repeat | 3840 × 2160 | 60 | 59.85 | 17.01 ms | 26.70 ms | 0 |
| District | 1920 × 1080 | Uncapped | 168.29 | 7.39 ms | 82.48 ms | 2 |
| Upstairs × 5 | 1920 × 1080 | Uncapped | 177.57 | 6.76 ms | 105.49 ms | 9 |

* **Open, medium priority.** At 1080p the uncapped walk repeatedly paused near the upstairs threshold and table. The affected samples reported no pending pipeline states or missing streamed resources. At 4K with the 60 fps limit, two more passes had clusters of long frames after 53 seconds on different legs. The longest was 912.56 ms. An identical five-visit repeat peaked at 26.70 ms. The cause is unresolved. Test on an idle machine before promising smooth play at 4K or high refresh rates.
* **Retested.** At 4K, close shop lamps exceeded the virtual shadow marking queue in the editor. Scaling the local light bias by viewport height removed the warning on BreadTrade. The checked bias was 1.0 at 1080p and 2.0 at 2160p. The cook completed with two warnings about the local file cache and a clothing post-process blueprint.
* **Open.** The shaft test flagged 22 contacts with surrounding art for inspection. The full scene also contains flagged overlaps, including intentional joins and effects. The tests cover selected walking and camera paths. Unreviewed viewpoints, conversations with moving crowds and distances beyond the district still need visual inspection.

### Visual assessment

These scores are a reviewer's judgments for the tested district. A score of 9/10 is the project target for each category. This pass covers the documented cameras and walking routes. Distant quarters and unvisited rooms remain unrated.

| Aspect | Score | Evidence and limit |
| --- | ---: | --- |
| Historical fidelity | 7/10 | The donor panel and three bishops follow surviving imagery. Eleven bishop portraits require interpretation. |
| Architecture | 8/10 | The upper arcades read continuously from the nave. A visitor still cannot walk the gallery. |
| Geometry | 8/10 | Sightlines and the bakery counter match the inspected cameras. Some shafts still meet other artwork. |
| Materials | 8/10 | The donor scene meets the adjoining gold across the inspected arch. Repetition still shows in nearby bread and pottery. |
| Close detail | 8/10 | The greeting holds up at 4K after the eyelid repair. Fingers and the bread still need inspection through every transition. |
| Lighting | 8/10 | The daylight counter reads clearly. The interior is darker in the Blender study. |
| Wear | 7/10 | Counter wood and bread shelves show use. Repeated pots need more individual marks. |
| Storytelling | 8/10 | The customer yields the counter and the handover follows payment. The seller has a short range of replies. |
| Consistency | 8/10 | The portico and counter share source geometry across the two renderers. The standard cast has less facial detail than the local close views. |
| Immersion | 8/10 | Children tag one another by day and leave the well by evening. Conversation and trade are limited to selected residents. |
| Stability | 9/10 | All 38 packaged checks and six repeats passed. Long play sessions remain untested. |
| Runtime performance | 8/10 | The capped 1080p and 1440p walks held near 60 fps. Two 4K passes and uncapped play showed stalls. |

### Reproduction

From the source checkout use `python -X utf8 Constantinople1150/verify.py` and `.\Constantinople1150\Rebuild.ps1 -GeometryOnly -CheckCloth`. Build and import through the [project instructions](../README.md), then work in `Constantinople1150/District`. Replace the Windows folder below with the path to the tested archive.

```powershell
$windows = '../DistrictBuild/Windows'
./Tools/Run.ps1 Review -Route CatchAndRun -Fps 30 -CheckCrowd
python -X utf8 Tools/squarecheck.py --review
./Tools/PackagedTest.ps1 -Folder $windows -Label Trade4K -Route BreadTrade -Width 3840 -Height 2160 -StreamPortraits -CheckCrowd
./Tools/PackagedTest.ps1 -Folder $windows -Label Walk60 -Route AvatarRun -LiveTiming -StreamPortraits -CheckCrowd -Cap
python -X utf8 Tools/measure.py repeat-room
./Tools/PackagedTest.ps1 -Folder $windows -Label Upstairs60 -Route AvatarRun -RouteFolder Checks/FiveVisits/Test -LiveTiming -StreamPortraits -CheckCrowd -Cap
```

Omit `-Cap` and choose new labels to test uncapped timing. Keep the normal route in `Saved/DistrictReview`. The five-visit copy preserves the turns, speeds and stops of the last seven legs. It resets to the upstairs landing at the start of each visit. Look for `frames.csv` and `summary.json` under the label in `Checks`.

All 38 packaged checks below passed with the crowd audit enabled.

* **The church and its portico**
  `BishopFlight`, `BishopStudy`, `Dome`, `DonorFlight`, `Doorways`, `GalleryFlight`, `GalleryStudy`, `GoldJoin`, `HallVaults`, `Offerings`, `PorchChecks`, `RelicStudy`, `RenewalFlight`
* **Daily life**
  `BreadTrade`, `BreadWalk`, `CatchAndRun`, `HouseLoom`, `LaneTime`, `LaneWatch`, `MarketDay`, `MarketLight`, `MarketShoulder`, `ResidentDetail`, `WellGreetings`, `WellLane`, `WellWalk`
* **Navigation, camera and interpretation**
  `Bookmarks`, `CloakLight`, `FirstLook`, `Flight`, `Landmarks`, `Layers`, `MapEN`, `MapPT`, `Plaques`, `PlaqueText`, `Portrayal`, `Shoulder`

The six checks repeated after installation were BreadTrade, ResidentDetail, CatchAndRun, BishopStudy, Offerings and MarketShoulder. The separate filmed visit recorded a single transaction in 1,258 frames at 30 fps with stereo audio. Private images, character data, clips and the local film stay outside the repository.

## 88 · Regression checks

* Rebuild with Rebuild.ps1 -GeometryOnly -CheckCloth in the source checkout. Run District/Tools/renewalcheck.py and District/Tools/postcheck.py --strict. Inspect all four lower exedrae, alternate surfaces at joins, and confirm the ornament against its actual support.
* Walk from the western court into the narthex. Reach the east end, face the relic and press E or gamepad A. Check text, camera, exit and re-entry in English and Portuguese. Confirm that a distant or turned-away player cannot take the item. Compare Crimson, Wine, WhitePier, Hitch and Globe on RenewalFlight against the corresponding geometry. Save raw screenshots before approving the release.
* The installed game passed Flight, CloakLight, PorticoVault, AvatarRun, BreadTrade, WalkFilm, Landmarks, Shoulder, Plaques, Bookmarks, HomeCheck, SouthCheck, RelicStudy, RenewalFlight, PorchChecks, HallVaults, PierVaults, PorchFlight, LimeFlight and CrownFlight with the crowd audit. Screen tests used the same release. Keep the last known-good game while testing its replacement.
