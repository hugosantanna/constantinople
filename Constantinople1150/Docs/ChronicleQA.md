# Rehearsing a Chronicle change

The local game and workshop use the District art. Working snapshots belong in `Work/Chronicle` and `Work/Characters/QA`. Version the recipe, test, camera and conclusion.

## A repeatable play session

Prepare the [Windows checkout](../../DEVELOPMENT.md). Each browser test starts and stops its own loopback service and uses a temporary profile in installed Chrome. These commands can run while the normal game server is running. Start at the repository root.

```powershell
. .\Develop.ps1 Shell
.\Develop.cmd CheckRPG
Set-Location Constantinople1150\Chronicle
python -X utf8 Tools/playtest.py
python -X utf8 Tools/playtest.py --lang pt --profile light --width 390 --height 844
python -X utf8 Tools/journeys.py
python -X utf8 Tools/journeys.py --lang pt --profile light --width 1024 --height 640
python -X utf8 Tools/workshop.py
python -X utf8 Characters/check_skylight.py
node Tools/check_reading.mjs
python -X utf8 Tools/rehearsal.py
python -X utf8 Tools/rehearsal.py --lang pt --profile light
python -X utf8 Tools/outfit.py --lang pt --profile light --require-gear
python -X utf8 Tools/training.py
python -X utf8 Tools/training.py --lang pt --profile light
python -X utf8 Story/qa_pursuit.py --captures
python -X utf8 Tools/quay.py --walk --captures
python -X utf8 Tools/journeys.py --lang pt --profile light --width 390 --height 844 --steady
python -X utf8 Tools/people.py --profile high
python -X utf8 Tools/weather.py street
python -X utf8 Tools/blocking.py --hour day shutter message board pay rope catch arch proof
```

* `playtest.py` starts a journey, follows a route, talks to Anna, examines her loaf, checks the pack, training, journal and map, visits Irene, opens developer tools and the comparison lens, trades, changes perspective in a lesson, yields and reloads. Use `--brief` to stop before trade and combat.
* `journeys.py` plays the delivery, balances seven pieces of pottery, earns a sash, reaches each authored ending, declines to replace a full slot and reopens each journey after a reload. It uses the map's visit action between scenes. The Node campaign tests also walk the routes with simulated time. Inspect results in `Work/Chronicle/Journeys`.
* `workshop.py` samples a handoff, checks a frame step, edits fabric, undoes the edit, reloads a trial, rejects an invalid recipe, links to an exact contact frame, tests a transparent capture and exercises multiple widths. The clipboard is simulated inside the test page.
* `check_reading.mjs` checks aim and hand placement on the exported rigs. `rehearsal.py` inspects the [directed performances](ChroniclePerformance.md) with the full skinned meshes and camera. Check both sides of a gesture. A plausible still can conceal a sudden change in speed.
* `training.py` follows K into Apprenticeships. It checks the locks, learns a school, supplies 50 XP in a temporary profile, learns one speciality, reloads and changes paths. Review the branch lines at 1060 px and the Portuguese descriptions at 320 px. The [systems tests](ChronicleSystems.md) check eligibility, prior saves and the effect of each trade-off in the actual rules.
* `Story/qa_pursuit.py` compares routes and uses a map probe to inspect cover. Recheck the blind corner with the 14 m target gap. Read [The Crooked Mast](ChronicleQuay.md) for the distinction between hearing a deal and keeping contact while a wall intervenes.
* `weather.py` checks dry and wet references, scrubbing, shelter, audio shutdown and both directions through the in-game editor. Use `--mode bench` on a quiet GPU for [timings](ChronicleWeather.md). Check the low sun between stalls and the underside of the awnings.
* Use the [cast review](ChronicleCharacters.md), [district views](ChronicleRendering.md), [light survey](ChronicleLight.md) and [lens studio](ChronicleFilters.md) for focused comparisons. Run the [native checks](QUALITY_CONTROL.md) for the original walk.

Use the [portrait cameras](ChroniclePortraits.md) for individual faces and the [resident review](ChroniclePeople.md) for walkers, workers, feet and sight lines. Check [The Crooked Mast](ChronicleQuay.md) in a disposable profile as it uses the three journey slots.

For [The Empty Basket](ChronicleBasket.md), run `python -X utf8 Tools/basket.py --captures` and repeat with `--lang pt --width 390 --height 844`. Check the seller on the outward walk, a clear face between the balance cords, the empty return and the price offered at the well. Run `python -X utf8 Tools/basket_review.py --captures` for the separate motion studies. The [paving review](ChronicleStone.md) measures shimmer while the camera crosses the marble.

## Findings from the district 88 study

The [first development review](ChronicleMilestone.md) records the import, Windows package, repeatable inspections, timing outliers and open art issues in the original walk.

| Observation | Change and comparison |
| --- | --- |
| With a fixed diagonal camera, the loaf vanished behind the answers on tall screens. | Frame Anna’s eyes and the offered bread in the clear half of the screen. Inspect `04-anna` at 390 × 844 and 1280 × 720. |
| A timed pause at the top of the lift froze the speaker’s expression. | The hand sockets and prop share the lift sample. The face uses a separate speaking and breathing track during the hold. Watch a full exchange and interrupt it. |
| A single contact pose hid errors between samples. | Trace palms and fingertips against exported surfaces and test the midpoint of long grip changes. Keep the rear staff grip in metres across different heights. |
| Dropping the weapon immediately on yield left raised empty hands. | Release on the authored cue. The workshop and game use a 120 Hz two-endpoint simulation. Check `18-result` and the rewind test. The simple rod approximates the weapon and paving, without modelling every edge of a blade. |
| Drawing a bright night image concealed broken reduced geometry. | Preserve close paving and work surfaces. Inspect the oven and floors across profiles before changing exposure. Compare shadow edges during motion. |
| Every shadow cascade redrew whole instance groups. | Accumulate the visible bounds and let each shadow camera cull batches. Allow for cloth and flame displacement. Verify the same street silhouette before comparing draw counts. |
| A hidden animation could leave a blank first capture. | Wait for fonts and finite CSS transitions. Keep the simulation active when inspecting breathing, fire or shadows. |
| The camera angled down at the cobbles during the handoff. A fixed wide view put the tablet under the mobile answers. | Slide down outside the gallery. With camera motion off, cut directly to the measured hold. The journey test projects the prop into the open area of the frame and checks it against the full layout. |
| Two walkers overtaking on the same line both stepped to the same side. | Bias passing sides by relative pace. `Tests/streets.test.mjs` checks three minutes of traffic, day and night visibility, and matching walk states at 24, 30 and 144 Hz. |
| A static outfit pose lost the end of the staff on a narrow screen. | Fit the camera to twelve samples of the weapon over one breathing cycle. Use `python Tools/outfit.py --lang pt --profile light --require-gear` from Chronicle with a freshly prepared cast. Check both sides, the merchant, 320 px, the hands, cancellation and a saved outfit. The browser test buys wraps and supplies the remaining garments in a disposable profile. |

`Tools/people.py` uses the campaign renderer at road, workplace and market views. Check `Work/Chronicle/Residents` for hands and feet. Count bodies on the same quality setting and hour. Visible includes nearby shadow casters. On the first district 88 run there were 157 day and 44 night entries, 24 distinct rigs, 96 mesh levels and 72 animation tracks. A 30 Hz street simulation feeds interpolated poses between updates. For the separate Unreal walk, examine the first frame as well as the last on a new editor cache. A passing route can precede the end of shader preparation.

The early browser runs used Windows, Chrome and an RTX 3090. Emulated viewports check layout. Physical touch, other GPUs, gamepads and long sessions need their own evidence. A rendering-only timing does not include game logic, browser layout or asset streaming.

## Handoff

Record branch and commit, player intent, location, hour, source or evidence grade, change, commands, visible outcome, timing context and remaining concerns. Include a mark or an exact pose so the next person can repeat the comparison. Recheck the combined result after the shared base moves.
