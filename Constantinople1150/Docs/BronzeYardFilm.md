# Constantinople 1150 on film

The feature reel follows a visitor under the dome, out into the square and along the market street. The last part enters the optional Bronze Yard and returns to the two possible settlements of The Blue Knot. The shorter companion opens with a parry, an arrow and a thunderclap. Both use motion from the installed Unreal district. The camera moves and combat inputs are staged for repeatability. The trainer in `TestAI` selects its own attacks. These fixed-rate recordings cannot establish real-time performance.

The two viewer controls in this film are chapters and optional English or Brazilian Portuguese text tracks. The tracks identify places, point out game controls and describe distinct sounds. The contributor credit uses the two project handles `@hugosantanna` and `@maulmota`.

| Cut | Length | Scenes | Frames | Samples per channel | Chapters |
| --- | ---: | ---: | ---: | ---: | ---: |
| City and yard, `--features` | 2 min 41 s | 30 | 4,830 | 7,728,000 | 15 |
| With the guard court, `--features --court` | 2 min 45 s | 31 | 4,950 | 7,920,000 | 15 |
| Action first, `--short` | 1 min 35 s | 26 | 2,850 | 4,560,000 | 9 |
| Bronze Yard only, `yard_reel_combat.py` | 37.67 s | 6 | 1,130 | 1,808,000 | 6 |

Both city films show combat and both story endings. The longer cut also shows the Senate House plaque, district map, equipment inspection and a comparison in the F7 combat study. Pause the film to read a page in full.

The standalone combat demo starts with a parry. It cuts from one loadout to another. Leon chooses his attacks from 26 to 33 seconds. The finishing strike and score against the scout come from another bout. The credits sit above the victory panel from frame 72 of the final shot.

## Capture a new take

Build the current Unreal editor module and import the [district](../README.md) first. Close the active play session. Use the repository Python environment with Pillow, NumPy and SciPy. Put FFmpeg with the libx264 encoder and ffprobe on PATH or under `Work/Tools/FFmpeg/bin`. Run these commands from the repository root in PowerShell.

```powershell
$tools = 'Constantinople1150\District\Tools'
$python = '.\.venv\Scripts\python.exe'
& $python -B -X utf8 "$tools\yard_reel.py" --plan --features
& $python -B -X utf8 "$tools\yard_reel.py" --plan --short
& "$tools\Yard.ps1" -Group Visit1 -Shot Check
& "$tools\Yard.ps1" -Group Visit1 -Shot Guard -Frames 210 -Step 10
& $python -B -X utf8 "$tools\yard_reel_proof.py" Visit1 Guard
```

Use a new group name for each retake. The capture helper refuses to overwrite a previous review. It supports an alternate engine directory with `-Engine` and a packaged Windows game with `-Windows`. The default frame is 1920 × 1080. An isolated visitor enters the game and the rehearsal disables yard saves. Use `-Portuguese` to capture the Portuguese visitor and yard interface. A language switch during editing changes only the editorial cards and chapters.

Sparse tests deliberately omit pictures between samples. The proof command places contact sheets, a cue list with action states and short-window levels under `Work/Film/Proof`. A step of 10 gives one picture every third of a second. The simulation and cue recording still run at 30 Hz. The movie editor rejects any sequence with missing frames.

For the combat demo alone, capture Guard 210, Fitting 150, Bow 180, Spell 240, TestAI 210 and Result 140 with `-Step 1 -Mix` in a new group such as YardDemo. Use a build that reports `PASS bout review` in Result. Run `& $python -B -X utf8 "$tools\yard_reel_combat.py" --group YardDemo` to create `Work/Film/Constantinople-1150-Combat.mp4`. It checks the action markers, decodes the movie, round-trips both subtitle tracks and writes the motion and audio report to `Work/Film/Edit/Combat-en/Audit.json`. Use `--lang pt --output Work/Film/Combate.mp4` for Portuguese editorial titles.

For production, capture each named shot from `--plan --features` with the indicated frame count and `-Step 1` in the same group. This also supplies every picture in `--short`. Keep the original time of day unless the shot calls for a change. Use `-Mix` to request the Unreal mixer. Confirm the first full take before starting the rest. Leave adequate space for thousands of PNG frames.

To include the [guard court](GateCourt.md), add `--court` to the long planning and editing commands. Capture `-Shot Court -Frames 120 -Mix` with a build containing the upper palace. The camera crosses the southern threshold after the dome shot. A vertical trace checks the ground height on frame 119. The shot adds four seconds to this cut and leaves the action film unchanged. Older films show a temporary waiting court on the same site. Re-record the shot before using the new captions.

| Shots | What to see in the contact sheet |
| --- | --- |
| Arrival, Nave, Gold, Dusk | A clear skyline and unbroken sightline under the dome. The camera reads the southwest offering mosaic. The actual light changes at Dusk frame 62. |
| Senate, Reading, Chalke, Triumph, Map | The visitor reads the Senate House plaque. The rail under the inner gate tilts up to the reconstructed dome mosaic. The city map changes targets. |
| Court, optional | Pass through the rear gate to the shaded arcade. Confirm `PASS palace court` in `result.txt` and inspect both sides of the terrace for open edges. |
| Headland | Look across the [upper street](Headland.md) during the day. The real L control advances to evening on frame 52 and late night on 124. Compare the same windows and lamps as the camera passes. |
| Market, Weaver, Well | The player moves among other people. The camera approaches the weaver’s indigo cover and wool. A neighbour gives one reply when greeted. |
| Bakery, Pottery | A single purchase and transfer. A jug leaves the hand, hits the ground and breaks into physical pieces. |
| Arm, Talent, Magic, Train | Weapon preview, a prerequisite learned before its child, a spell assigned to a slot and a change of opponent. |
| Fitting | R or a click of the right stick moves in to inspect equipment. Follow the change of focus from the weapon to the shield and helmet. |
| Study | The Bronze Yard’s F7 view compares the strike from two sets of parameters. The camera turns around the action. |
| Guard, Bow, Spell, Result | Watch a parry and a block, follow an arrow from release to impact, show spell costs and confirm the bout finishes. |
| TestAI | The player dodges as Leon attacks. The take must show the dodge and a trainer miss within twelve frames of one another while the first caption is still on screen. |
| Journal | In the city J opens the journal. On a controller, hold RB and click the left stick. Follow Anna’s blue cloth from the well. |
| Balance, Knot | Two separate outcomes. Show the balance at the bakery if Leon signs, or twelve blue threads by the well if the neighbours pay. |
| City | The camera moves away from the bronze rider. Keep the church and both contributor names clear. |

One action can be recaptured without repeating the others. In a repair group capture only the new shots. Give that group first in `--group Repair1 Film1`. The editor will reject a broken take rather than quietly reuse an old version. A separate set of exported rushes can use `--rushes` with one folder per shot including its log and sidecars. Raw footage, mixes and cut files stay outside version control.

## Cut and verify

```powershell
& $python -B -X utf8 "$tools\yard_reel_test.py" --movie -v
& $python -B -X utf8 "$tools\yard_reel_audit_test.py" -v
& $python -B -X utf8 "$tools\yard_reel.py" --group Film1 --features --dry-run --sheets --require-events
& $python -B -X utf8 "$tools\yard_reel.py" --group Film1 --features --decode --require-events
& $python -B -X utf8 "$tools\yard_reel.py" --group Film1 --short --decode --require-events
& $python -B -X utf8 "$tools\yard_reel_audit.py"
```

The tests exercise native sound sources, cue timing, caption pacing and malformed inputs. The encoder test uses generated timing plates in a temporary directory. Only the shot folders supply the actual edit. The dry run checks the sequence, produces the 48 kHz stereo edit and writes representative frames, a cue ledger and source counts. The two cuts use H.264 and AAC. Each edit checks timing, chapters and subtitle settings, measures decoded loudness and true peak, then decodes the entire movie and both caption streams before replacing its destination.

Run the [delivery audit](../District/Tools/yard_reel_audit.py) after both movies exist. It checks the files against their edit records, scans for unexpected black frames, frozen action and silence, and compares the sources of shared shots. It writes `Audit-en.json`, `WATCH.md` and `ASSISTA.md` under `Work/Film`. The two guides list scene times for both movies. Use `--lang pt` to check a pair with Portuguese title cards. Always watch the takes for framing and legibility. A moving camera can still pass behind a wall.

Keep the Unreal log beside each shot. Reading and Headland also record the plaque and hour observations in `result.txt` for packaged players with diagnostic logging disabled. The first Bakery trial had a full set of images but ended eight frames before the loaf changed hands. The next take ran for 420 frames. The coin landed on 176, the visitor took the bread on 278 and ate it on 370. The editor checks the actual markers and their order with `--require-events`. Use the same switch for the greeting, clay fracture and yard cues.

The regular cut leaves the bakery on the bite. The last 20 frames of sound continue under the view of the clay stall. If that action changes, check the new transfer and meal markers before changing `BITE_CUT`. The extended cut and a stand-alone view of the bakery keep the hand recovery in view.

For a direct synchronization check, ask the proof tool to find each recorded action inside the captured engine mix.

```powershell
& $python -B -X utf8 "$tools\yard_reel_proof.py" Film1 Bakery Pottery --contacts --sound-only
```

This compares high-frequency waveforms at nearby pitch variations. Review any `matched=false` entries by hand. The flag requires a correlation of at least 0.45 within one frame of contact. In the first complete mix the offsets from game markers were +5.31 ms for the coin, +2.69 ms for the bite and −1.31 ms for the pottery fracture. These estimates refer to the recorded mix. They say nothing about playback latency on a particular computer.

Look under `Work/Film/Edit/en` and `Work/Film/Edit/en-short` for `Mix.wav`, both `Guide-*.srt` tracks, frame sheets and `reel.json`. The two English outputs are `Work/Film/Constantinople-1150-en.mp4` and `Work/Film/Constantinople-1150-en-short.mp4`. The [companion](../District/Tools/yard_reel_short.py) has its own order, cut points, captions and chapters. It keeps the original rate of play.

Select `--lang pt` for Portuguese cards, `--only Guard Bow` for a two-take test, `--partial` for available shots or `--extended` to include the heads and tails listed in the cut. Omitting `--features` and `--short` makes a base set for earlier builds. Add `--journal` and `--reading` individually if available. Partial runs carry a test label. Checked intermediate shots can be reused until the source frame timestamps or editorial code change.

## Sound and credits

The native [yard synthesizer](../District/Source/Regia/YardAudio.cpp) plays original stereo effects from game events. The scene determines weapon, target, material, direction, distance and timing. A preparation sound never predicts a successful hit. A parry, strike, block or missed attack has its own onset. Spells, breath, footfalls, potion use and damage have separate cues. Offscreen reviews render the same sources into `Yard.wav` and log events in `Yard.tsv`, including when the live device is disabled. The stereo data uses signed 16-bit PCM at 32 kHz. Calculating each frame boundary from the absolute frame number avoids drift.

The [edit](../District/Tools/yard_reel_audio.py) resamples to 48 kHz, exactly 1,600 samples per frame per channel. Each shot uses one recording. In a fight, audible `Yard.wav` takes precedence to prevent double strikes. The test suite checks this sample by sample.

The menu shots keep the live `Room.wav` ambience to preserve the level of street noise while the player chooses gear. Each recorded selection or learning cue must match the separate event track with a correlation of 0.38 or better within one frame. If one fails, the editor keeps the isolated track for the whole shot. The first five measured cues fell between 2.67 ms and 13.31 ms before their frame markers. See `menu_cues` in `reel.json` for each match.

The other city shots use the Unreal mixer. When a room take is missing or running on another clock, the editor mixes the project's own ambient beds and effects. Contact markers in the Unreal log locate the clay break, coin and bite. Market footsteps then use the staged walking cadence. See `reel.json` for the source and timing per shot. No system recording or microphone is involved.

The [credits](../CREDITS.md) cover the supplied artwork, the [CC0 location recordings](../District/Art/Reference/Sound/manifest.txt), synthesized sounds of the bakers at work and the [OFL typefaces](../District/Art/Reference/Fonts/). The fire of the bread oven was synthesized until 22 December 2026. Newer cuts use one of the recordings. The camera, title cards and foley mix are artistic choices, grade D in the [evidence scheme](../../PROJECT_SCOPE.md). See the [historical notes](HISTORICAL_SOURCES.md) for the individual monuments and the uncertainty about the Chalke mosaic. The [gallery openings](Galleries.md) and [weaver’s frontage](Housefronts.md) are interpreted from the contributors’ model. The conversations, jug accident and optional magical combat are invented. No part of the staged bout establishes historical training practice.
