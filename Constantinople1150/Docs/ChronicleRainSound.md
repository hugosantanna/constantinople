# Rain at the edge of an arcade

Stand beyond the awning, then step back into the shop. The intended cue is that the brightest band of rain stays at the opening. You can turn your back on that opening and hear the edge change sides. A muted patter remains overhead. When the shower stops, individual large drops can still fall from the roof. The street can stay wet after those drops have ceased.

## Inputs and ownership

[RainSound](../Chronicle/Engine/rain-sound.mjs) shares the game's context and master gain. Construct it once, enable it with the existing level, then send the weather from the active stage. A regular sound update every 90 ms is sufficient.

```js
const rain = new RainSound(ctx, master)
rain.setEnabled(level > 0)
rain.update(stage.rain?.sound, { paused })
// At teardown
rain.release()
```

| Input | Meaning |
| --- | --- |
| `rain` | Precipitation now, 0–1 |
| `wetness` | Surface saturation, 0–1. More local splashes take on a watery resonance. |
| `shelter` | Cover around the listener, 0–1 |
| `eave` | Proximity to the opening or roof edge, 0–1. A higher number restores directional detail. |
| `drop` | Residual runoff, 0–1. It can outlast precipitation. |
| `wind` | Gust strength, 0–1. It changes the wash and leaves the existing breeze loop alone. |
| `pan` | Optional signed bearing in the listener's frame, −1 left to +1 right |
| `surface` | Optional `stone`, `tile`, `cloth`, `wood`, `earth` or `water`. Default stone. |

Wind and wetness alone create no audio graph. Dropping both precipitation and runoff below the threshold lets the last 60 ms fade. A mute, hidden document or release disconnects all rain immediately, including fading nodes. An in-flight module load cannot revive a silenced node. An unavailable worklet leaves the rest of the game audio intact and records a diagnostic on `rain.error`.

[RainVoice](../Chronicle/Engine/rain-voice.mjs) is the original stereo renderer used both by the district and by automated tests. It draws no audio from external libraries or recordings. Three independent streams drive the changing air, placement of arrivals and fine spray. Impacts on paving, overhead taps and irregular larger drops have separate arrival clocks. A short, quieter, reversed stereo reflection gives each impact some space. Here, reversed means swapping left and right channels. The defaults and surface labels are art direction, **D**. No specific historic rainfall or building acoustics are claimed.

## What informed the sound

- A drop can make a secondary tone after striking water. [Phillips and colleagues, Scientific Reports, 2018](https://www.nature.com/articles/s41598-018-27913-0) connect the familiar airborne sound of a dripping tap with an entrapped bubble. The renderer uses a small delayed, rising resonance on some wet impacts. Its frequency and timing are artistic choices.
- The design separates a distant wash from discrete nearby details. [Tsugi’s discussion of procedural audio detail](https://tsugi-studio.com/blog/2018/01/10/procedural-audio-lods/) gives a useful production comparison. The synthesis, filters and timing were written for this project.
- The processor honours actual output buffer lengths and returns false when finished. See [MDN on the render method](https://developer.mozilla.org/en-US/docs/Web/API/AudioWorkletProcessor/process). Web Audio handles the final game volume.

## Verification

```powershell
node.exe --test Constantinople1150/Chronicle/Tests/rain-sound.test.mjs
.\.venv\Scripts\python.exe -B -X utf8 Constantinople1150/Chronicle/Tools/rain_audio.py --capture
```

The [Node suite](../Chronicle/Tests/rain-sound.test.mjs) compares exact samples across uneven blocks. It checks rates from 22,050 to 96,000 Hz, a late start during hide, material differences, stop and release, and a maximum rain contribution of 0.157 per channel before master. That cap applies only to the rain. Combined peaks depend on all other game audio.

The [Chrome test](../Chronicle/Tools/rain_audio.py) constructs only offline contexts. It matched the deterministic renderer sample by sample to within 0.000001 after gain. Optional capture produces an 18-second stereo path at `Work/Chronicle/Sound/arcade-rain.wav` without playing it. The path goes from street to a right-hand opening, then under the arcade, back to a left-hand opening, into residual drips and finally to dry silence.

| Measurement | 48 kHz stereo at game volume 0.55 |
| --- | --- |
| Open rain, steady passage | −35.64 dBFS RMS |
| Covered listener under cloth | −45.13 dBFS RMS |
| Paused rain | −42.77 dBFS RMS |
| Right, then left opening | +3.87, then −4.01 dB right relative to left |
| Residual drips | −50.25 dBFS RMS |
| Peak across the walk | −22.32 dBFS |
| Tail after mute, hide, release or drying | Zero |

In the first pass the finest spray carried almost the same energy above 8 kHz as in the 2–4 kHz band. Two stages of damping now lower the top octave and shift the cutoff down further under cover. At the original game gain the existing breeze loop measures about −32 dBFS RMS before master. The open-rain target is close enough for the two to share the street. These are offline measurements. A listening pass alongside dialogue, music and tightly spaced combat sounds remains useful.
