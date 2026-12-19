# A shower over the Mese

A weather study for the Chronicle development build. The architecture comes from the placed district. The weather is an artistic interpretation. It makes no claim about conditions on a particular day around 1150.

## Try it

1. From the repository root, run `Develop.cmd PrepareRPG` after a fresh checkout or `Develop.cmd PrepareRPG -KeepCast` if the cast is current. Run `Develop.cmd RPG`. Older caches support clear weather and overcast skies.
2. Open [a shower at 1∶16](http://127.0.0.1:11500/Tools/grade.html?hour=day&weather=passing&phase=76&group=sky). Play the scene or drag **Storm time**. Blue shows falling rain, gold shows retained water. Watch the reflection of the arcade break up, settle and then vanish from the centre of each stone.
3. Try [the doorway at dusk](http://127.0.0.1:11500/Tools/grade.html?view=Bread.Door&hour=dusk&weather=rain&group=sky) and [the walk to the oven](http://127.0.0.1:11500/Tools/grade.html?view=walk&hour=day&weather=downpour&group=sky). **Pin frame**, change the weather and choose **Compare**. The two images share a camera. The playback button returns to a single image.
4. [Step into the street](http://127.0.0.1:11500/?weather=passing&phase=63). Press **F3 → Sky** to change the weather in play. Scrubbing freezes weather until you clear **Freeze weather**. The freeze controls water motion and progression of the shower. The day, residents and the breeze through the clouds still have their own clocks. Try the coastal atmosphere under **Light**.
5. For an audible test, walk under a canopy and turn toward the opening. The brightest part of the patter should move across the stereo field. Check a deep shop, its edge, and an open corner. The light studio is silent.

## Send a teammate the same conditions

**Copy weather link** copies a play link for a local build. It includes the selected weather, language, detail preset and atmosphere. The recipient runs their own server on the same port. The link leaves out the journey, exact camera pose, hour and lens settings. The link to the light studio includes the hour. Use **Export** for a complete [lighting study](ChronicleFilters.md). The weather controls have no effect on the story ledger or the rules of a fight.

| Link setting | What changes |
| --- | --- |
| `weather=clear` or absent | Default. No rain texture, geometry or sound node on a fresh load. |
| `weather=overcast` | A bank of cloud with no precipitation. |
| `weather=rain` | An established shower. |
| `weather=downpour` | Dense streaks, large drops leaving the awnings, broken reflections. |
| `weather=after` | Low cloud breaks up. Runoff continues over wet stone. |
| `weather=passing&phase=84` | Start a repeating 240-second shower at the downpour. |

You can adjust individual controls with `bank`, `rain`, `wetness`, `gust` and `drop` between 0 and 1. For example, try [a first shower before the stone darkens](http://127.0.0.1:11500/Tools/grade.html?weather=rain&wetness=.04&drop=0&group=sky). The moving shower owns all five channels. Editing one takes a static sample of the others. Phase is in seconds and belongs to the moving shower only.

## What proved useful

- Measure from above and below. A single depth from a high camera cannot tell a tight fabric shade from an entire roof. [The survey](../Chronicle/Tools/rain_roofs.py) shoots down from above the city and up from a metre above the nearest connected floor. Four offset samples give partial cover at the edge. Top, underside, approximate reflected luminance and cover occupy one RGBA16F texture. District 88 measures 2,328 × 1,620 at 19.2 cm spacing. The compressed pack is 2.29 MB. The unpacked texture takes about 28.8 MiB plus one host copy.
- Tie each rain streak to its landing place. The [particle shader](../Chronicle/Engine/rain-drops.mjs) hashes the same arrival for a falling streak, a splash and a small spreading ring. One check at the landing point let sideways rain pass under cloth. Further height tests along the fall remove the worst crossings. Rings originally showed through the underside of awnings. Limiting them to surfaces below the observer and rejecting abrupt height changes fixed those shots.
- Use a separate instance list for [runoff](../Chronicle/Engine/eaves.mjs). It follows projecting edges down to the street, accelerates with gravity and carries on after the last rain streaks. The edge's grid coordinate keeps its timing and highlight stable as a new section enters view.
- Test wet highlights where a column interrupts a bright sky. The [surface study](ChronicleRainSurface.md) covers reflected silhouettes, column positions, broken stone, puddles and shallow drains. Keep wetness independent of cloud and precipitation. This makes the low sun visible in puddles at the end of the shower.
- Reuse the survey for [sound](ChronicleRainSound.md). The listener samples 16 directions. The difference between the near and far roof cover gives a direction to the closest opening. The height and thickness of the roof suggest a surface. The game uses authored synthesis with a shared mute, volume control and a silent fallback.
- Compare the same pixels. A cloudier sky and darker paving can produce almost the same mean brightness as direct sun. Review the lower quarter independently and read a WebGL frame synchronously before the back buffer is recycled.

The height grid represents one top and one underside per column. It cannot model every layer of a canopy or a person intercepting a raindrop. Tiny holes, the foot of a wall and a ledge no wider than one cell remain approximate. Water does not accumulate in a fluid simulation. The short-range droplets and reflected sky are view-dependent approximations. Rain currently leaves cloth and people dry.

## Repeat the checks

From a prepared shell in `Constantinople1150/Chronicle`, run the following.

```powershell
node --test Tests/weather.test.mjs Tests/rain-sound.test.mjs Tests/rain-surface.test.mjs Tools/light_rig.test.mjs
python -B -X utf8 -m unittest Tests.test_rain_roofs
python -B -X utf8 Tools/rain_audio.py --capture
python -B -X utf8 Tools/weather.py street
python -B -X utf8 Tools/weather.py cost --mode bench
```

The browser walk exercises dry startup, one lazy survey download, reference comparison, a moving shower, a single-field edit, undo and redo, accepting and discarding an edit, two languages, the 320 px layout and the sound node retiring on a dry street. Captures and results stay in `Work/Chronicle/Weather`. The offline synthesis check writes a stereo walk to `Work/Chronicle/Sound`.

The timing mode uses a full-window camera. It measures the real light, sky, water, reflection, character and finishing passes. It excludes page controls, walking simulation, resident crowds, audio, loading and compilation. Give the GPU a quiet interval. A run takes nine batches of eight frames per condition, with a GPU readback before and after each batch. Sequence is dry, downpour twice, dry with the atlas still bound and original dry again. The two dry and two downpour passes give 144 frames each per camera. Recheck the render size before comparing results because the studio rail narrows the canvas.

Two local Chrome runs over District 88 produced these ranges of median milliseconds per frame. Ambient variation can exceed the difference in sheltered views. Lower numbers in the rain there do not establish a speedup.

| Profile and camera | Clear | Downpour |
| --- | ---: | ---: |
| Light 960 × 540, Mese | 2.81–3.58 | 2.73–3.34 |
| Light, market | 2.18–2.19 | 2.34–2.38 |
| Light, bakery | 2.36 | 2.34–2.38 |
| High 1280 × 720, Mese | 7.68–7.69 | 8.11–8.19 |
| High, market | 5.10–5.11 | 5.50–5.60 |
| High, bakery | 6.18–6.36 | 6.00–6.05 |
| Study 1280 × 720, Mese | 14.73–14.81 | 15.15–15.18 |
| Study, market | 7.08–7.15 | 7.46–7.51 |
| Study, bakery | 8.13–8.15 | 8.15–8.26 |
