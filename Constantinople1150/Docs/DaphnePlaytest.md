# Beneath Daphne

**Unreal First Hill · development branch `codex/daphne-expedition`**

This optional expedition shares the resident, equipped weapon, upgrades and home chest with [St George and the Bell Vault](CryptExpedition.md). It starts at the palace. The winch and its guards are fictional. The [palace research and architecture](UpperPalace.md) and [fixed undercroft](DaphneExpeditions.md) belong to the city. The two stairs, reservoir, gallery seal and bowls at the sanctuary remain on their original paths.

[Windows playtest results, save upgrades and ten-floor trials](DaphneReview.md)

## Play from home

1. Start **CryptExpedition.cmd** in the development package. At home, open the chest with **I**, choose a weapon and press **Enter** to equip it. Close the chest with **Esc**.
2. **J** upstairs takes you to the head of the palace stair. **Y** remains the shortcut to St George. Follow the arrow down the stone staircase and turn into the leather workshop. The passage beyond the workshop and the way to the reservoir stay open if you decline the expedition.
3. Press **E** in the workshop. Follow the arrow to the rope drum and press **E** again. Select a weight with **← / →**. **E** or **Enter** raises or lowers it. You can also click the weight or its lever. Match the total to the mark. Too much weight is reversible. **Esc** steps away with the lever positions intact. **P** switches between English and Brazilian Portuguese.
4. When the drum locks, compare both paths. The Watchers guard a single route west. The southern passage pays amber and extra iron for fighting three foes. Compare the landmark, patrol and exact loot on each card. Use the arrows or click a route, then press **Enter** or click **Confirm**. Moving across the other card leaves your choice in place. Follow the arrow to the landmark.
5. Press **E** at the landmark to commit. **F** starts the fight. Use **Tab** to compare the branches on the next floor or in the next chamber. The first room, further layouts, encounters and rewards all use your run seed and chosen passage.
6. After any clear, stand on the **left stair** and press **F** to bank the satchel. A successful save is confirmed before leaving. Press **F** to return to the workshop. **J** at the landing takes you home. Press **I** to see your deposit. To keep going instead, take the right bell for healing or the central coffer for a harder encounter with extra loot. Every floor ends with a guardian.

On a controller hold **RB** and press **D-pad up** for the palace shortcut or to return home from the workshop landing. Use the D-pad and **A** for the winch, **B** to step away and **Y** to start combat or take an exit. The [combat guide](CryptExpedition.md#controls) covers attacks, guard, spells and rolling.

## What is at stake

Walking to the winch and examining a route are free. **B** on the way out returns you to the workshop. Entering the fight at a landmark records a fresh departure. During combat, **B** twice or the pause menu abandons the satchel. Defeat or closing the game also loses any finds you have yet to store. Returning to the landing or replaying the same seed cannot pay twice for a room. A new departure can earn new loot.

A deposit is permanent even if you quit on the results screen. The same two alternating save slots are used at both entrances. Choosing a seed never selects a different save or rewinds the chest. Weapon drops favor items still missing from your collection. A trip in progress does not resume after a restart.

### The guardian’s bell

In this palace development build, the forge can make a new Ember blade or Staff of rime once you have brought back a guardian’s bell from either entrance. Look under **Bells** at home. The bell stays in your collection. The price still comes out of your iron, silver and amber. Magical gear already found or forged in an earlier build keeps its rank and can be equipped and improved immediately.

Try the south coffer on seed **1151**. Its patrol pays two iron, four silver and one amber, enough materials for an enchanted weapon. Taking the stairs straight away leaves you without the bell. Other seeds can pay as little as two silver. You can still buy a recurve bow, improve a starter weapon or save the materials for later. To unlock the two recipes, clear a guardian and take the stairs with the bell in your satchel. A defeat before banking loses it.

## Replay a route

In PowerShell run either command from the folder containing **CryptExpedition.cmd**. The normal launcher generates a fresh palace roll using the number of departures from home. A fixed seed controls the puzzle and room rolls. You still choose the route.

~~~powershell
.\CryptExpedition.cmd -DaphneSeed 1150
.\CryptExpedition.cmd -DaphneSeed 1151
~~~

When carrying a custom **-Profiles** folder between builds, pass that same folder each time. Close the previous game before reopening your resident. If the chest is unavailable, the city stays open for walks. Reopen the game when the profile is free. The normal launcher looks in the local application data folder under **Constantinople1150/Development/BellVault/Resident**. The save files are **Saved/ManganaExpeditions/ChestA.sav** and **ChestB.sav**.

| Seed and path | Landmark | First encounter | First room on a fresh chest |
|---|---|---|---|
| 1150 · west | The iron coffin and three watchers | One sentinel | 1 iron and 2 silver |
| 1151 · south | Iron bands and a bronze lock beyond the weapon rack | Ferryman, archer and hound | 2 iron, 4 silver and 1 amber |

<details>
<summary>Winch solutions for the two example seeds</summary>

For 1150 raise the left and right weights to reach 8. For 1151 raise the middle and right weights to reach 11. Each puzzle has a single solution. A wrong turn never requires a restart.

</details>

## Verify a development build

Use [Yard.ps1](../District/Tools/Yard.ps1) in the District directory. Each group below owns an isolated profile. A reload runs in a different process and copies both reviewed slots. Use a new group name for a repeat. An editor build needs the imported First Hill level. For a package, add **-Windows** with the path to the package’s Windows directory. Remove **-LogicOnly** for rendered evidence.

~~~powershell
$walk = @{ FirstHill=$true; LogicOnly=$true; DaphneSeed=1150 }
.\Tools\Yard.ps1 @walk -Group PalaceWest -Shot TestExpedition
.\Tools\Yard.ps1 @walk -Group PalaceWest -Shot TestExpeditionLoad
$walk.DaphneSeed = 1151
.\Tools\Yard.ps1 @walk -Group PalaceSouth -Shot TestExpedition -DaphneRisk
.\Tools\Yard.ps1 @walk -Group PalaceSouth -Shot TestExpeditionLoad -DaphneRisk
.\Tools\Yard.ps1 @walk -Group PalaceRetreat -Shot TestExpedition -DaphneRisk -DaphneRetreat
~~~

The pilot equips the longsword upstairs and uses the same shortcut, steering targets and input queue as a player. It solves the puzzle from the visible weight values and walks to the chosen landmark. The deposit test takes the first available stairs. The reload test clears one room and takes the bell, then stops defending so the next encounter can kill the resident. The retreat test abandons a full satchel after the first clear. Each test checks the landing, reopens the chest upstairs, tries a locked magic recipe without spending anything, inspects the travel controls and cancels the quit confirmation. It rereads the saved chest before finishing. Use **-ExpeditionAudio** to record the native combat track and cue counts.

On a rendered first visit to the south coffer, the pilot switches languages twice, steps away with right-click, reopens the winch and uses the pointer. It checks that crossing the west card leaves the south route selected and that Confirm restores control. A first visit to the west or a **-LogicOnly** visit uses keys at the winch. When testing the archived Iron package at `146df91`, set `$walk.LogicOnly = $false` before seed 1151. That build requires a viewport for the first south visit.

On reload the pilot submits simulated controller buttons for the chest, both shortcuts, winch, route selection, map, pause, combat start, bell and return. Movement between landmarks still uses steering and a held W key. The combat pilot aims with the right stick and steers to the bell with the left stick on reload. At 30 frames per second allow 2,700 frames for a visit and 3,600 for a defeat and return. The runner chooses these limits automatically. This exercises the input bindings without measuring a physical controller or human timing.

After all five **packaged** takes, run `python -B -X utf8 Tools/daphne_receipt.py --west PalaceWest --south PalaceSouth --retreat PalaceRetreat --json`. Add **--yard-root** with the same folder as **-YardRoot** if you redirected review output. The checker verifies the executable, both saved slots, selected route, first encounter, protected chest after a defeat and the separate retreat.

### Record the walk and combat together

For a rendered take, use both audio switches. For example, run this from **District** with a new group name.

~~~powershell
.\Tools\Yard.ps1 -FirstHill -Group PalaceFilm -Shot TestExpedition -Frames 2700 -Step 1 -DaphneSeed 1151 -DaphneRisk -ExpeditionAudio -Mix
~~~

Add **-Windows** for a packaged game. Use **-Samples** instead of **-Step 1** for a smaller set of images. Both options keep the full audio timeline.

* **Room.wav** contains the city, footsteps and winch. It includes the engine warm-up. In **run.json**, read **evidence.room_track.rate** and trim **evidence.room_track.lead_samples** stereo sample frames from the start for a first alignment. Check the latch and footsteps against the picture after trimming.
* **Yard.wav** contains the combat and loot cues from frame zero at 32 kHz. **Yard.tsv** lists their frame numbers. Mix this track once. The fight stays off the city recording when both switches are present.
* **-ExpeditionAudio** by itself still works with **-LogicOnly**. Only the rendered dual recording needs the audio device. Neither switch records microphone input.

## Boundaries for contributors

* [DaphneTrail](../District/Source/Regia/DaphneTrail.cpp) uses the city’s existing passage coordinates. After any masonry change run `python -B Tools/daphne_trail.py --scene Checks/Campaign/Scene` from District and repeat the walks.
* [DaphneWinch](../District/Source/Regia/DaphneWinch.h) has no Unreal dependencies. The [portable C++ test](../District/Tools/DaphneWinchTest.cpp) checks all 108 puzzles and both southern destinations. [DaphnePanel](../District/Source/Regia/DaphnePanel.cpp) presents the same weights and landmark cues.
* [DaphneVisit](../District/Source/Regia/DaphneVisit.cpp) owns only the city-side trip. The physical corridors stay fixed. Combat uses the same seeded gallery system as St George in a separate encounter space. The door previews use the same layout key as the next fight. Only the actual departure number authorizes a deposit. Changing the puzzle, dressing or route text must never write a save.
* The [unattended walk](../District/Source/Regia/DaphneWalk.cpp) is a rehearsal. Its evidence covers input handling and progression. Check pacing, sound, legibility and controller comfort in person.
