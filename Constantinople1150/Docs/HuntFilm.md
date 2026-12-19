# The Hunt

This development cut shows six fictional opponents in the Unreal Bronze Yard. It runs for 54 seconds at 1080p and 30 frames per second. Each eight-second exchange runs at game speed, with scripted visitor controls against the live creature AI. The opening portraits come from the recorded fights or the optional in-game bestiary. The inlaid marks show what each creature is vulnerable to.

To capture and edit in one pass, use `Develop.cmd Film -Cut Hunt -Name Hunts01 -View Ringside` with an imported editor build. Add `-Windows` with the packaged folder to record the game instead. `Develop.cmd Film -Cut Hunt -FromTake Hunts01 -Name HuntsPT -Portuguese` exports a second language from the same recordings. These commands take title portraits from the fights. Use `-Cut HuntFour` to re-edit the earlier 38 second version with four opponents.

## Use the bestiary portraits and compare angles

After checking Hugo’s latest changes and the combined build, run the following from the checkout root. Use a fresh review group each time. Set `$Windows` to a verified packaged `Windows` folder. The editor route instead accepts `-Engine` with the path to the installed engine.

```powershell
$yard = './Constantinople1150/District/Tools/Yard.ps1'
$group = 'HuntMain'
& $yard -Windows $Windows -Group $group -Shot TestHunt -Frames 546 -Step 3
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

The script uses the project’s bundled typefaces and original game sounds, including short ambient and metal cues on the title cards. It needs the same Python and FFmpeg tools as the armory cut. Run `python -B Constantinople1150/District/Tools/yard_hunt_film_test.py --movie` to check timing, capture validation, language, crop bounds and output handling without opening Unreal. The timing ruler is temporary. To use an archived four-creature film group, omit `--six`. Either the earlier 432-frame portrait take or the 546-frame version will work for that cut.
