# The Hunt

This development cut shows six fictional opponents in the Unreal Bronze Yard. It runs for 54 seconds at 1080p and 30 frames per second. Each eight-second exchange runs at game speed, with scripted visitor controls against the live creature AI. The opening portraits come from the recorded fights or the optional in-game bestiary. The inlaid marks show what each creature is vulnerable to.

To capture and edit in one pass, use `Develop.cmd Film -Cut Hunt -Name Hunts01 -View Ringside` with an imported editor build. Add `-Windows` with the packaged folder to record the game instead. `Develop.cmd Film -Cut Hunt -FromTake Hunts01 -Name HuntsPT -Portuguese` exports a second language from the same recordings. These commands take title portraits from the fights. Use `-Cut HuntFour` to re-edit the earlier 38 second version with four opponents.

## Use the bestiary portraits and compare angles

After checking Hugo’s latest changes and the combined build, run the following from the checkout root. Use a fresh review group each time. Set `$Windows` to a verified packaged `Windows` folder. The editor route instead accepts `-Engine` with the path to the installed engine.

```powershell
$yard = './Constantinople1150/District/Tools/Yard.ps1'
$group = 'HuntMain'
& $yard -Windows $Windows -Group $group -Shot TestHunt -Frames 666 -Step 3
foreach ($creature in 'Ferryman','Sentinel','Gryphon','Basilisk','Archer','Hound') {
    & $yard -Windows $Windows -Group $group -Shot $creature -Frames 240 -Step 1 -Clean -Mix -View Ringside
}

$film = './Constantinople1150/District/Tools/yard_hunt_film.py'
$destination = './Work/Film/Constantinople-1150-Hunt.mp4'
python -B $film --six --group $group --bestiary $group --output $destination --proof
python -B $film --six --group $group --bestiary $group --output $destination
python -B $film --six --group $group --bestiary $group --lang pt --output ./Work/Film/Constantinople-1150-Cacada.mp4
```

The proof sheet contains the two title cards and four samples per fight. Review portrait crops, contact timing and both fighters at the edge of each court. The film contains eight chapters including the keyboard guide. A JSON receipt alongside it records the native reports, frame and sound fingerprints, selected camera, crop coordinates, timing, credits, movie digest and decoded mix measurements. Existing outputs stay intact.

Use `--alternate HuntPlayer` to include a second set of recordings from another angle. It can cover any subset of the six species. Capture each with the same parameters except for group and view. Only identical gameplay clocks, HP, actions, events and lighting settings qualify. A cut switches the picture alone, leaving the first camera’s native stereo track in place. `--cut Gryphon:125` chooses the first frame from the other camera. Pair `--cut Ferryman:68` with `--return-cut Ferryman:152` to return to the primary camera on frame 152. `--portrait Gryphon:108:1160:490:690` replaces a title portrait with a crop from primary frame 108 centred at pixel (1160, 490), 690 pixels wide.

The script uses the project’s bundled typefaces and original game sounds, including short ambient and metal cues on the title cards. It needs the same Python and FFmpeg tools as the armory cut. Run `python -B Constantinople1150/District/Tools/yard_hunt_film_test.py --movie` to check timing, capture validation, language, crop bounds and output handling without opening Unreal. The timing ruler is temporary. To use an archived four-creature film group, omit `--six`. The four-opponent cut accepts portrait takes with 432, 546 or 666 frames. The six-opponent cut accepts 546 or 666 frames.

## The Last Crossing

`Develop.cmd Film -Cut Crossing -Name Guardians01` records a 30-second study of two guardian encounters, each with a fresh Warden. The in-game paired challenge carries resources between fights. Set `-Windows` for a packaged recording or use the imported editor build. To re-edit the same takes in Portuguese use `Develop.cmd Film -Cut Crossing -Name GuardiansPT -FromTake Guardians01 -Portuguese`.

Record optional player inserts into a second group. For example, after capturing the primary group above, use the following commands in the same project checkout and set `$Windows` as above.

```powershell
$yard = './Constantinople1150/District/Tools/Yard.ps1'
foreach ($guardian in 'Keeper','Lion') {
    & $yard -Windows $Windows -Group GuardianPlayer01 -Shot $guardian -Frames 360 -Step 1 -Clean -Mix -View Player
}
$film = './Constantinople1150/District/Tools/yard_crossing_film.py'
$movie = './Work/Film/Constantinople-1150-Crossing.mp4'
python -B $film --group Guardians01 --alternate GuardianPlayer01 --hints --output $movie --proof
python -B $film --group Guardians01 --alternate GuardianPlayer01 --hints --output $movie
```

Keep the primary camera wide enough for the bell chain and the lion’s tail. Check the pace of the two fights and where the health diamond fills before using the cut. The edit requires a nonlethal health drop, a matching phase marker and one synchronized awakening cue in the native game mix. Camera and crop overrides use the same syntax as The Hunt. Run `python -B Constantinople1150/District/Tools/yard_crossing_film_test.py --movie` for the offline edit tests.
