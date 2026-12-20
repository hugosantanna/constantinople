# Uncut duel

This movie shows one full [Bronze Yard](BronzeYard.md) match. The Warden uses scripted player inputs. Leon fights as the live Breaker trainer and chooses his own actions. Unreal records the regular countdown, every exchange, the fall and 2.3 seconds of the result screen. The game HUD stays visible. The fixed capture clock makes the sequence reproducible and does not measure real-time performance.

## Record and encode

Run from the repository root in PowerShell with the imported district and the current Unreal module. The [film guide](BronzeYardFilm.md) covers FFmpeg and the project Python environment. Close other district sessions before recording.

```powershell
$group = 'Duel' + (Get-Date -Format 'yyyyMMddHHmmss')
$tools = '.\Constantinople1150\District\Tools'
& "$tools\Yard.ps1" -Shot Duel -Group $group -Step 1 -Mix
.\.venv\Scripts\python.exe -B -X utf8 "$tools\yard_duel.py" --group $group --threads 3
```

For a packaged capture, add `-Windows` followed by the path to the Windows package directory on the recording command. Use a fresh group for every take. Leave the 1920 × 1080 resolution and HUD enabled. The [native rehearsal](../District/Source/Regia/YardCapture.cpp) determines the frame budget, then runs the match again for the camera. There is no need to estimate the length in advance.

With a completed capture, run just the Python command using its group name. Alternatively pass `--take` and the directory containing `stamps.tsv` in place of `--group`. The encoder works offline, launches no game and accepts `--output` for a different MP4 path.

## Deliverables and checks

To compare the Warden’s first block with the later parry, use `.\Develop.cmd Film -Cut Review -FromTake $group -Name GuardTiming`. The [slow-motion study](DuelReview.md) checks the actual contacts and health loss before adding labels.

- `Work/Film/Constantinople-1150-Uncut-Duel.mp4` contains one H.264 video at 30 fps and one stereo AAC track at 48 kHz. The MP4 credits Hugo (@hugosantanna) and @maulmota. No cards, captions, speed changes or cuts interrupt the gameplay.
- The matching `.json` records the original length, first result frame, exclusive end frame, sound cues, sample count, decoded levels and movie SHA-256. A normal native Duel uses all captured frames. Only a longer, repeated final score can be shortened. Review a previous export before reusing its output name.
- The encoder checks `stamps.tsv`, every numbered PNG, all per-frame status rows, the rehearsal and final pass markers, and the attack, knockdown and decision events in `Yard.tsv`. The rehearsal count includes the first result frame. With a zero-based index the expected result is therefore at rehearsal count minus one.
- The sound comes from the frame-synchronized `Yard.wav` event render. The [shared audio tools](../District/Tools/yard_reel_audio.py) check its exact 32 kHz stereo length, resample it and control peaks. An optional Unreal mixer recording in `Room.wav` stays separate to avoid doubling the same strikes. The encoder fully decodes the MP4 and checks the audio level, timing and stream formats before replacing a prior export.

To test just the encoder, run the following command. The optional movie test generates its own short 1080p fixture and checks every decoded frame. It never starts Unreal.

```powershell
.\.venv\Scripts\python.exe -B -X utf8 .\Constantinople1150\District\Tools\yard_duel_test.py --movie
```
