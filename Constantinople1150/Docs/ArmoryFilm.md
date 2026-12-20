# Film the Bronze Yard armory

The armory is a staged combat study in the Unreal district. Each weapon gets two seconds at normal speed and a two-second half-speed replay of the same contact. The 50-second film includes eleven named chapters, game sound and credits for @hugosantanna and @maulmota. The weapons, magic and practice bout are original gameplay designs.

## Make an edit

Run from the repository root. Replace `Sea1` with a clean recording group on this machine and choose a new output name.

```powershell
.\Develop.cmd Film -Cut Armory -FromTake Sea1 -Name FirstArmory
.\Develop.cmd Film -Cut Armory -FromTake Sea1 -Name FirstArmoryPT -Portuguese
```

The first command writes `Work/Film/Takes/FirstArmory/Constantinople-1150-Armory.mp4` and a matching JSON receipt. Both languages can use the same recording. Omit `-FromTake` to capture a new clean take with the imported map or pass `-Windows` with a packaged build. Keep recordings and exports local.

To encode an existing take directly, activate the project Python environment and use the existing FFmpeg and FFprobe tools.

```powershell
python -B -X utf8 Constantinople1150/District/Tools/yard_armory.py --group Sea1 --output Work/Film/Takes/Review/Armory.mp4 --lang en --threads 2
```

## Read the figures

- **Base physical damage** and names come from [YardKit.cpp](../District/Source/Regia/YardKit.cpp) in the checkout doing the edit. Use the same kit revision that recorded the take. The receipt fingerprints the file. A capture alone cannot establish the source revision.
- **First hit** is the target's first logged HP loss after each reset. Talents, draw, armor and elemental damage can affect the result. Later burn stays separate in the receipt.
- **Time to hit** runs from the Warden's attack input to first HP loss at a fixed 30 Hz, including draw and flight. The opponent is a stationary Breaker. Each attempt shows its own starting gap. These figures describe that one attack and cannot establish sustained damage or machine performance.

The [strike analyzer](../District/Tools/yard_strikes.py) checks that the impact cue, first damage and reset agree. The editor requires the original `arguments.txt` for a 1920×1080 `TestGear -Frames 660 -Step 1 -Clean -Mix` take, every numbered PNG, completion and mix evidence, `stamps.tsv`, `Yard.tsv` and the matching stereo `Yard.wav`. If a sparse review or gameplay HUD was recorded, capture a new group.

## Check the cut

```powershell
python -B -X utf8 Constantinople1150/District/Tools/yard_armory_test.py --movie
```

The tests use synthetic inputs. Omit `--movie` for the shorter checks. The full test decodes a film of numbered brightness steps and checks all 1,320 action and replay frames in order. On a real export, compare the receipt with `.\Develop.cmd Strikes -Name Sea1`, seek to a bow and a close weapon, and check that the turquoise underline meets contact on both passes. Listen for a clean cut into the next attempt.

The [artwork](../District/Tools/yard_armory_art.py) draws the eleven weapon emblems and bilingual captions with the district guide's typefaces. The recorded cues stay on their game clock during normal playback. Replays slow both picture and sound. The quieter wind, crowd and smith's taps use the project's [original sound library](../District/Art/Sound).
