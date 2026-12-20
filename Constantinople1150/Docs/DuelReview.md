# One hit point

This optional English coaching film follows the Warden’s scripted inputs against Leon, the live Veteran trainer. It uses one [uncut Duel capture](UncutDuel.md). The replay shows each fight frame three times at 30 fps, then lines up a block and a parry at the instant of contact. The frame numbers refer to the original capture, starting at zero.

## Make the film

Use PowerShell from the repository root with the [film dependencies](BronzeYardFilm.md) installed. The editor needs Pillow, NumPy, SciPy, FFmpeg with libx264 and ffprobe. The district supplies the fonts and sound beds. Only the recording command starts Unreal.

```powershell
$tools = '.\Constantinople1150\District\Tools'
$python = '.\.venv\Scripts\python.exe'
$group = 'Duel' + (Get-Date -Format 'yyyyMMddHHmmss')
& "$tools\Yard.ps1" -Shot Duel -Group $group -Step 1 -Mix
& $python -B -X utf8 "$tools\yard_duel_review.py" --group $group --check
& $python -B -X utf8 "$tools\yard_duel_review.py" --group $group --threads 2
```

For an existing take, skip the recording and set `$group` to its name, or replace `--group $group` with `--take` followed by the folder containing `stamps.tsv`. Keep the default HUD and 1920 × 1080 framing. Check the crops visually if you change the camera.

The default output is `Work/Film/Constantinople-1150-Duel-Review.mp4`. Set `--output` to another MP4 path to keep earlier exports. The editor checks the decoded picture, stereo track, nine chapters and timing before replacing the movie. The adjacent JSON records the source hashes, HP before and after each contact, guard starts and corresponding output frames.

## Check an exchange

`--check` validates the native status log, cues, PNGs and audio without writing a movie. A matching bout has five damaging contacts and a parry on each side, a heavy counter, two final guard breaks and Leon winning with one displayed HP. The timing and damage labels follow the take. If the sequence changes, use [the uncut encoder](UncutDuel.md) to review the new bout.

On a parry, `Yard.tsv` identifies the attacker. The opposite fighter raises the guard. Compare the shield start in `result.txt` with the contact tick in the event log. The diagram uses logged HP to tenths and makes no estimate of remaining stamina. Impacts come from `Yard.wav`, with their original attacks layered over the slower sound. Two district ambience loops continue beneath the freeze.

Run the offline tests without a capture or engine session.

```powershell
& $python -B -X utf8 "$tools\yard_duel_review_test.py" -v
```
