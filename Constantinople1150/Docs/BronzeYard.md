# The Bronze Yard

This is an optional action RPG in [Regia](../District/Regia.uproject), the Unreal Engine 5.9 district. The two training grounds use the walk's paving, monument models, residents, time of day and soundscape. Leon, the matches and their rewards are invented. Enchantments and spells are fantasy. The equipment catalogue is a set of game mechanics, with no claim that every named weapon belonged in Constantinople in 1150.

## First three minutes

For the story path, start at [Mangana](BellBelow.md) and visit Leon during the bakery dispute. In a live bout use **Esc** or **Menu** to pause, adjust controls or return to the street. In the inventory **Esc** first backs out of the current detail or equipment screen. A mid-bout weapon change is staged for your next fight. Resume the original bout with its previous equipment and remaining supplies.

For the [six stories and two guardians](Hunts.md), start with `Develop.cmd Hunt` or enter the yard from the city, press **4** and choose **Hunt**. Turn the portrait with **A/D**, change creatures with **[** and **]**, then press **F**. Choose either guardian and press **C** for both in a row. `Develop.cmd Crossing` opens the paired challenge directly.

1. With the map imported, run `Develop.cmd Compile` after pulling C++ changes, then `Develop.cmd Yard`. You can also run `Develop.cmd Play` and press **B** on foot when your hands are free. Close the guide or finish your transaction first. A Windows package accepts `Regia.exe -BronzeYard`.
2. Keep the Warden's sword and kite shield. Press **4** and choose a single round against the Breaker on Apprentice. Choose **Target** for stationary practice or **Drill** to read an incoming cut. Press **F** to begin.
3. Move in with **W** and hold **right mouse** early to block. Release, then bring up the guard just before a swing lands. A timed parry opens a counterattack. Strike with **left mouse**. A heavy cut costs more stamina and commits the fighter for longer.
4. Press **I** to compare equipment. Choose an item to preview it. **E** applies the selection. Previewing a spear shows the loss of your shield. Return to a one-handed weapon to use the off hand again.
5. Press **B** to return to your previous spot. Training has a separate purse. Money spent on gear never reduces the money for bread.
6. On foot, press **J** for [The Blue Knot](TheBlueKnot.md). The optional case connects two witnesses, a bread purchase and Leon's training. You can clear the baker by either route and earn one of two seals.
7. To visit [the Mangana landing](Mangana.md), press **M**, then **B** with the map open. Release **B** after travelling. A new **B** press on foot opens the yard. The **H** panel distinguishes the street and map controls in English and Portuguese.

## Controls

| Action | Keyboard and mouse | Controller |
| --- | --- | --- |
| Enter from the walk | B or F6 | Click left stick (L3) |
| Journal on foot | J | Hold RB and click L3 |
| Select a tab | 1 gear, 2 spells, 3 talents, 4 training, Tab cycles | LB or RB. From Equipment, LB goes straight to Training |
| Navigate, confirm | Click, arrows and Enter | D-pad or left stick, A |
| Equip, learn, assign | E, or double-click owned gear | X |
| Turn and zoom the outfit | Drag and wheel over the actor, or A/D and W/S | Move the right stick sideways to turn or up and down to zoom |
| Focus on the selected piece | R or Inspect. Pull back with Esc or right click | Click right stick (R3). Pull back with B |
| Change ground | Y or training menu | Training menu |
| Choose a creature | 4, H and the bracket keys | Training, Hunt, then the bestiary arrows |
| Start | F | Y |
| Move relative to Leon | WASD | Left stick |
| Strike, draw, release | Left mouse or Z, hold and release for a bow | Right trigger |
| Heavy, guard | C, right mouse or X | Right shoulder, left trigger |
| Dodge, bash | Space, E | A, left shoulder |
| Three readied spells | 1, 2, 3 | D-pad left, up, right |
| Health, mana, stamina flask | 4, 5, 6 | D-pad down, X, B |
| Gear during play | I or K for talents | View |
| Pause, resume | Esc | Menu |
| Replay from result or restart from pause | Enter | A |
| Swap combat camera shoulder | Q | Click right stick (R3) |
| Change light, yard sound, language | T, M, P | Language control in menu |
| Combat study | F7 from gear or a bout | D-pad to adjust, shoulders to step once open |
| Return to the walk | B or F6 | Click L3, or choose City in the inventory and confirm |

Select a body icon to filter the list to that slot. Select the same icon again to see the full list. The gold outline marks the slot under inspection. A tick beside a piece in the list means you are wearing it. Nudge the right stick for fine adjustments to a wrist or seal. To see the back of a shield, hold the stick to either side until the fighter turns.

The combat camera faces the opponent. Settings and equipment chosen during a bout apply to the next fresh bout. Closing the inventory returns to pause with the old health, cooldowns and fighters intact. Starting a new match discards that bout. A guard has a short parry window, followed by a sustained block. Repeatedly tapping guard has a recovery delay. A buckler has the widest window and a kite shield absorbs the most damage. A block can fail when stamina runs out.

## Builds and economy

The six starting builds are complete, freely reselectable configurations. Applying one replaces gear, the three spell slots and talent allocations. Every build starts with five points, some already spent. Taking a talent requires its parent. Refund its descendants first or confirm a full reset. Try the Scout's longbow at distance, the Breaker's armour reduction with the mace, or the Sage's frost and delayed thunder. A two-handed weapon stows the shield. Boots, legs, wrists, torso, head and seal each contribute independently.

The rack loans all six basic melee weapons, three ranged weapons, two enchanted weapons, three shield types and starter clothing. The merchant sells additional armour. Purchases never auto-equip. Only unequipped purchases can be sold, with a second confirmation and a return of 60% rounded down. Weight affects speed, mobility, stamina recovery and cost. Exceeding 38 kg cancels the transaction.

A match is first to one, two or three wins. On victory, each required win pays 8, 15 or 24 practice coins by difficulty. Drills and stationary targets award no coins. The visitor starts each round with fresh flasks and a shared 5.75 second cooldown after drinking one. Health starts recovering after 5.5 seconds without damage at rest. Stamina and mana recover after 0.58 and 1.32 seconds without spending the resource. Enchanted weapons still work as physical weapons without mana.

## Read a bout

Pause for a running scorecard. The timer counts the fighting part of every round. It stops during the countdown, a fall, a menu or the combat study. Hits count attacks that reached the opponent, including a block that let some damage through. A parry credits the defender and adds a failed attempt to the attacker. A projectile is counted when it hits or misses. A wind-up interrupted before release adds no attempt.

Damage dealt and taken include burning. A blow against a fighter with 3 health remaining contributes at most 3. Regeneration and healing never remove earlier damage from the report. The result gives one suggestion based on the bout, such as delaying a predictable strike after repeated parries. A new match clears the counters. The scorecard stays in memory for the current visit.

## Compare a strike in the combat study

1. Equip a weapon and press **F7**. An independent three-second bout starts at half speed. The selected equipment, opponent and ground come from the live session. The test fighter earns no progress and the player’s original health and purse stay where they were.
2. Use the arrows to choose a row and change its value. Try **Heavy** against a stationary opponent. Pause with **Space** just after impact. Add 20 percentage points to the piercing bonus and compare the damage at that same instant. Press **Tab** to switch between settings A and B. The thin tick on a slider shows the other setting.
3. Use **,** and **.** to scrub backwards and forwards by 1/120 s. **Shift** steps twelve frames or changes a slider five increments. **Home** returns to the start. Try the live AI response, rotate the camera and compare the lighting. **R** resets the selected bank.
4. **S** writes the active settings, playhead and measurements to `Saved/HagiaSophia/YardStudy.json`. **L** loads the settings and playhead against the current equipment, even if you have changed weapons. The recorded stats, trainer and weapon names are for comparison only. A previous copy is kept in `.bak`. A review shot uses its own folder.
5. **F7** or **Esc** closes the study. An ongoing bout remains paused until you resume. For repeatable projectile comparisons the study fires from a fixed body-relative point. Normal combat takes its release position from the animated hand or weapon. Check projectile alignment in a real duel as well.

## Persistence and testing

The game stores equipment, owned pieces, points, spell order, training settings, victories, defeats and purse under `Saved/HagiaSophia/BronzeYard.json` in the game's active profile. Use `-NoYardSave` for an isolated practice session. A malformed save puts that session in read-only mode. Preserve both the original and its `.bak` when investigating. Camera reviews use a unique `-UserDir` and cannot advance the personal profile.

From the repository root, use `Develop.cmd CheckYard`. To inspect an installed Windows package pass `-Windows` followed by the directory containing `Regia.exe` to [Yard.ps1](../District/Tools/Yard.ps1). Omit that argument and pass `-Engine` for an editor run. Keep each output group unique.

The check uses the current imported level. For each training ground it casts down at 1,089 points and checks 256 lines of sight towards the shoulder cameras at the boundary. A change to the paving, a new obstruction or a missing collision mesh can break training even if the combat rules still pass. Use the reported Unreal coordinates to find the first blocked sample. A passing test covers static collision at the sampled positions. Also watch moving people, weapon tips and the study camera at its widest orbit.

```powershell
$yard = '.\Constantinople1150\District\Tools\Yard.ps1'
& $yard -Shot Check
& $yard -Shot TestVisit -Frames 360 -Step 15
& $yard -Shot TestHunt -Frames 432 -Step 6
& $yard -Shot TestPad -Frames 360 -Step 15
& $yard -Shot TestBench -Frames 420 -Step 15
& $yard -Shot TestKnot -Frames 1190 -Step 30
& $yard -Shot TestKnot -Frames 1190 -Step 30 -Portuguese
& $yard -Shot TestGear -Frames 660 -Step 10
& $yard -Shot Fitting -Frames 300 -Step 15
& $yard -Shot Result -Frames 140 -Step 20 -Portuguese
& $yard -Shot TestMenu -Frames 600 -Step 30 -Portuguese
& $yard -Shot Guard -Frames 210 -Step 3 -Mix
```

`TestVisit` sends simulated keys to the Unreal player controller inside the game process. It enters the yard from a sleeping street, verifies the same time on return, opens the journal, accepts a case and closes it. Frames 352–359 test the map and a held **B** through arrival at Mangana. Check the landing against the final row of `Destinations.inl` if the pier moves.

`TestPad` follows a player from their first shield swap to an interrupted practice session. Its simulated right-stick inputs turn and zoom the shield at frame 49 and restore the orbit by frame 56. Check the close-up on frame 60 and the spellbook on frame 75. R3 swaps the combat shoulder and Q restores it at checks 151 and 171. The remaining checks cover releasing guard while paused, keeping spent mana and staging an axe for the next bout without changing the current sword. Check physical gamepads separately for drift, dead zones and disconnects.

`TestBench` exercises the F7 controls and returning to the city. `TestKnot` chooses the balance in English and the knot in Portuguese for test coverage. Either choice is available in both languages during play. Each of these reviews requires the final in-game action in `result.txt`. Earlier builds could write a complete set of stills for a shot they did not understand.

`TestGear` uses 60 frames per weapon. `TestMenu` previews four screens. `Fitting` shows the weapon, shield, helm and seal in its first 150 frames, then the remaining four slots by frame 300. `Result` verifies the report from the actual strikes. All use a fixed 30 Hz camera. Use `-Night` to check evening lighting, `-SystemFont` to compare the engine font, or `-Clean` to study a fighter without the HUD. Keep captures under the ignored `District/Checks/Yard` tree. See [the capture and editing guide](BronzeYardFilm.md) for frame checks, audio sync and captions.

For a framing check, repeat `Fitting` at 1920×1080, 1280×960 and 2240×960 using `-Width` and `-Height`. Start with the full figure at frame 0. Compare frames 30, 60, 105, 135, 180, 210, 255 and 285. Check that the shield rim clears both hand labels, the camera follows the visible bracer and the nearer toe clears the camera controls. The camera uses a fixed vertical field of view. The space between the body icons limits how close it can move at default zoom.

## Code map

- [Hunt](../District/Source/Regia/YardHunt.cpp) owns species, decisions and weaknesses. [Creature](../District/Source/Regia/YardCreature.cpp) translates the same combat clock into articulated local poses. [Hunt tests](../District/Source/Regia/YardHuntTest.cpp) exercise the encounters and separate hunting seals.

- [DistrictMode](../District/Source/Regia/DistrictMode.cpp) owns entry and return. [Yard](../District/Source/Regia/Yard.cpp) owns input, camera and pause snapshots.
- [Journal](../District/Source/Regia/YardJournal.cpp) listens for a greeting, a receipt and a completed trial. [Text](../District/Source/Regia/YardJournalText.cpp) contains both languages. The journal grants its seal independently of the equipment save.
- [Kit](../District/Source/Regia/YardKit.cpp), [trees](../District/Source/Regia/YardTrees.cpp) and [profile](../District/Source/Regia/YardProfile.cpp) define prices, legal changes, stats and previews. A rejected transaction must leave the purse and the gear unchanged.
- [Battle](../District/Source/Regia/YardBattle.cpp) advances at 120 Hz. [Strike](../District/Source/Regia/YardStrike.cpp) evaluates reach and facing at contact and sweeps projectile motion against a body capsule. [Trainer](../District/Source/Regia/YardTrainer.cpp) samples visible actions on a delayed clock.
- [Arms](../District/Source/Regia/YardArms.cpp) fits original procedural gear to the resident skeletons. [Effects](../District/Source/Regia/YardEffects.cpp) and [audio](../District/Source/Regia/YardAudio.cpp) follow the live actions. [Menu](../District/Source/Regia/YardMenu.cpp) runs the same transactions in play and in its self-test.
- [Checks](../District/Source/Regia/YardCheck.cpp) cover the live simulation. Its 108 matchups use a simple scripted light attacker. Treat the results as regressions, never as human win-rate estimates. Watch real-time play separately from staged footage.
