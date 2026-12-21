# Home to the Bell Vault

**Unreal First Hill · development playtest**

Your character lives above the bakery on Vines Lane. A fictional dungeon opens off the underground approach to St George. The city and the [fixed practice hall](BellVault.md) still work independently of a descent.

See the [playtest and balance report](CryptExpeditionReview.md) for the tested revision, feedback checklist and open questions.

## Play a first run

1. Open **CryptExpedition.cmd** beside the development package’s Windows folder. Use **I** upstairs to open the chest. Choose the sword and shield or the two-handed longsword with **↑ / ↓** and **Enter**. Close with **Esc**.
2. Follow the arrow [through the bakery and orchard to St George](ManganaHome.md#positions-in-the-city). It points to the next turn and shows distance left along the walk. For the shortcut, press **Y** on the keyboard then walk ahead with **W**. On a controller open the map with **View**, press **RB** and walk ahead with the left stick. At the door press **E**. **F** begins combat.
3. Face the first Sentinel. Click the enemy to approach and attack. Hold the left mouse button to continue. Catch a blow with **Q**, release guard and counter. A right click commits a heavy strike. Roll clear with **Space**.
4. When the room is clear, its finds go into your satchel. Press **Tab** to compare the next two fights, health and rewards. Close the map, walk to a lit mark and press **F**. On your first trip try the stairs. Read the deposit and press **F** again to return upstairs.
5. Press **I** at home. **F** spends the material cost shown on the selected weapon. **Enter** equips it. The first iron pays for either starter weapon’s first upgrade. Take it back down to test the difference.

### Choosing a door

| Mark | Destination | Cost and reward |
|---|---|---|
| Stairs on the left | Home | Secure everything in the satchel. You can leave after any clear, including a boss. |
| Bell on the right | Next chamber | Recover up to 15% of maximum health. Your satchel stays at risk. |
| Coffer in the middle | Guarded treasure | A harder encounter with extra iron and amber. Silver is rolled separately for each door. No heal on entry. |

After a clear the door cards show the coming enemies, materials and any guardian weapon. The bell shows how much health you would regain. The map previews the same offers before the current fight ends. You only earn the displayed reward by clearing that next room.

Each floor has two or three chambers. The last contains a guardian. The Keeper’s bell rings twice after half health. Stay inside its second ring or get clear of it. Sidestep the Ferryman’s hook and expect a follow-up. Against the Sentinel, leave the marked lane when it rushes, then punish the recovery. It trades the raised shield for a double strike at half health. Descending after a guardian gives one extra flask on either route. Trophy bells stay in the chest as a record of your victories.

**Guardians can drop a weapon.** Each one favors a weapon you have yet to unlock. The first floor favors melee, the second bows and crossbows, and the third and deeper floors enchanted weapons. If that group is complete, the guardian draws from the other unowned weapons. The coffer and bell previews use the same roll as the fight. A prize travels in the satchel until you take the stairs. On the immediate return, look for **New** beside the weapon and use **Enter** to equip it. The badge clears after restarting or returning from another run. The weapon stays unlocked. There are no duplicates or automatic weapon swaps. When you own the whole rack, guardians still pay materials and bells.

The next expedition starts on floor one with your saved weapon. Each departure rolls the rooms again. Individual layouts can repeat. The first three floors feature the Keeper followed by the Ferryman and Sentinel in either order. Each later set of three floors includes all three guardians, with no consecutive repeats across floors or identical sets in the same order back to back.

Death, quitting during a descent, or abandoning the fight loses all **unbanked** valuables. The chest, weapon ranks and equipped choice survive. The stairs finish the save before the success screen. An unlocked weapon and its materials use the same verified deposit. If a write fails, keep the game open and retry at the stairs. An unfinished descent does not resume after exiting.

### Controls

| Action | Keyboard and mouse | Gamepad |
|---|---|---|
| Open the chest upstairs | I, or E beside it | D-pad up, or A beside it |
| Move selection in the chest | W / S, arrows or wheel | D-pad up / down |
| Equip · forge | Enter · F | A · Y |
| Close chest | Esc, I or right click | B |
| Shortcut to St George | Y | View, then RB on the map |
| Enter the crypt | E | A |
| Start, use a door or return after the result | F or Enter | Y |
| Move · aim | WASD or click ground · mouse | Left stick · right stick |
| Light · heavy | Left · right mouse | RT · RB |
| Guard · roll | Q · Space | LT · A |
| Hold your ground | Shift | LB |
| Pause for the floor map | Tab | D-pad down |
| Spells · flask | 1 / 2 / 3 · R | D-pad left / up / right · X |
| Help · display · camera | F1 · F2 · C | View · L3 · R3 |
| Pause | Esc | Menu |
| Abandon a fight | B twice or the pause menu | Menu → Return home |

**P** switches between English and Brazilian Portuguese. Use **-Language PT** or **-Language EN** when launching to select a language. Try **-CloseView** to start with the left diagonal camera. The display menu adjusts hit pause, shake, number density, HUD size, camera, outlines and trails. Combat balance controls and free kit selection are available in practice.

## What survives

The chest tracks iron, silver, amber, trophy bells, weapon ownership and ranks, your selected weapon, the last deposit, successful returns and the deepest floor secured. A weapon can reach rank four. Each additional rank adds eight percentage points of damage. The sword reduces the stamina cost of blocking and the longsword shortens recovery on a missed heavy cut by ten percentage points per upgrade. You can inspect all eleven weapons and the exact cost before spending.

The expedition entry point runs **BellVault.ps1 -Expedition**. Use **-Profiles** to choose a parent directory. By default the Windows launcher uses LocalApplicationData under `Constantinople1150/Development/BellVault`. It reopens `Resident/Saved/ManganaExpeditions` across builds. Keep **both** ChestA.sav and ChestB.sav together when moving or backing up a profile with the game closed. A second window cannot write the same chest. An invalid or newer format is never silently replaced by a fresh profile. Ordinary BellVault and -FromHome practice launches still use a separate temporary profile per visit.

## Reproduce a change

The four gallery themes include votive figures, mineral shelves, a forge and hides. These fictional landmarks borrow motifs from the palace plans. They do not move its doors or puzzles. The game creates a room from the saved departure number, depth, room index and chosen route. [CryptLayout](../District/Source/Regia/CryptLayout.cpp) defines cover and station locations. [CryptThreats](../District/Source/Regia/CryptThreats.cpp) selects the enemies. [CryptLoot](../District/Source/Regia/CryptLoot.cpp) computes drops and prices. [CryptRun](../District/Source/Regia/CryptRun.cpp) commits a proposed profile only after [CryptStore](../District/Source/Regia/CryptStore.cpp) has written and read it back. The ordinary street, training profile and archived case have separate state.

Use a fresh name for the [editor simulation](BellVaultReview.md) and a different group for each pair of First Hill takes. In PowerShell, set `$windows` to the package's Windows directory. The two commands below share the group name and run separate processes.

~~~powershell
.\Develop.cmd CheckVault -Name VaultBefore
$yard = '.\Constantinople1150\District\Tools\Yard.ps1'
$group = 'Expedition' + (Get-Date -Format yyyyMMddHHmmss)
& $yard -Windows $windows -FirstHill -Group $group -Shot TestExpedition -LogicOnly
& $yard -Windows $windows -FirstHill -Group $group -Shot TestExpeditionLoad -LogicOnly
python -B -X utf8 Constantinople1150/District/Tools/crypt_receipt.py --group $group --json
~~~

TestExpedition walks from the house via the shortcut and the final approach, equips a longsword, takes the treasure route, clears a boss, enters floor two, deposits and upgrades. TestExpeditionLoad copies just the two test slots from that successful take into a new review profile. It checks the saved weapon and chest, earns new loot and dies in the next fight. The controller injects ordinary keys into the street and the menus. A combat pilot issues movement, aim and attack orders. It cannot measure physical input latency.

The receipt check reads the two disposable profiles and their reports. It compares the final satchel and weapon drop with the deposit, checks the one-iron forge cost, then verifies the previous slot and all banked values after death. For a custom **-YardRoot** pass the same directory to **--yard-root**. The checker expects version 1 and the two scripted departures. Keep personal saves outside this test.

To check the whole 283 m walk add **-ExpeditionWalk** to the first take above. The longer take uses the street guide for steering, ordinary movement keys and physical stairs. Use the normal shortcut for the [interface gallery](../Interface/README.md#review-the-expedition-and-its-saved-chest) so the frame numbers line up. The walking guide can recover from small deviations along the surveyed path. It hides far from the route and does not plan a path from every street in the city.

Add **-ExpeditionAudio** to either test to render the vault effects to **Yard.wav** with a frame ledger in **Yard.tsv**. This writes a 32 kHz stereo track from the game’s own sound events, including silent time before and after combat. It works headlessly and never records the computer’s microphone or speakers. The check counts one bag per unhurried clear, every bell and coffer decision, and the single deposit on the winning take.

For images omit **-LogicOnly**. Use **-Samples** for a few specific frames, **-Portuguese** for the alternate language, and **-YardRoot** for a recording drive. Keep the same root and group for both takes. Check the **crypt room** and **crypt choice** events in result.txt alongside the actual images. A successful build alone says nothing about a reachable door or a readable price.

### Measure a balance change

Use a fresh name for each batch and pass the root of the local Unreal installation as `$engine`. This example runs the live collision, combat and deposit rules with both routes and ranks one and four. The pilot starts each descent from a new in-memory chest. It never mutates a player's profile.

~~~powershell
$check = '.\Constantinople1150\District\Tools\CheckVault.ps1'
& $check -Engine $engine -Name BeforeNormal -CryptBalance -CryptSeeds 3 -CryptFloors 5 -CryptWeapons all
& $check -Engine $engine -Name BeforeLate -CryptBalance -CryptSeeds 3 -CryptFloors 5 -CryptWeapons all -CryptDelay 8
~~~

For a controlled comparison, repeat the late run with only one decision changed. **NoKite** removes the automatic retreat inside 306 cm for projectile weapons. The pilot can still dodge area attacks. **EarlyGuard** raises guard at 40% of an incoming melee warning, compared with 72% for **Baseline**. It still checks the attack arc. Neither switch changes the player controls, enemy timing, damage or the filmed rehearsals.

~~~powershell
$trial = @{ Engine=$engine; CryptBalance=$true; CryptSeeds=3; CryptFloors=5; CryptWeapons='all'; CryptDelay=8 }
& $check @trial -Name LateWithoutRetreat -CryptPilot NoKite
& $check @trial -Name LateWithGuard -CryptPilot EarlyGuard
~~~

Read the checked summary with [crypt_balance.py](../District/Tools/crypt_balance.py). Pass **--name BeforeNormal** or **--name BeforeLate**. Use **--json** for automation. The pilot is recorded in the receipt. Alternate runs also name it in the native report. Reports from before this option use the baseline.

To compare paired outcomes, run the following commands from the checkout root.

~~~powershell
$read = '.\Constantinople1150\District\Tools\crypt_balance.py'
python -B -X utf8 $read --name LateWithGuard --against BeforeLate
python -B -X utf8 $read --name LateWithoutRetreat --against BeforeLate --json
~~~

**Gained** counts departures that died in the reference run and banked in the new run. **Lost** counts the reverse. **Shared rooms** includes only chambers both pilots reached. The totals still include every departure, even when one pilot fell in the first room. The three bow weapons share one row. The eight remaining weapons include both staves.

Use two named results from the same editor and Regia module. Hold the requested floor, weapons, departure numbers, routes and ranks fixed. Vary the pilot or the delay one at a time. The reader rejects different encounter rolls on shared rooms. For separate builds use individual summaries and record both source revisions.

Each **crypt balance** row records one room. Health and flasks are sampled just before using the exit. This includes any drink started while a killing shot was still in flight. Compare the same departure, route, weapon, rank and depth before and after a change. A normal defeat is a result. A blocked route, failed deposit, invalid transition or stalled fight fails the batch. The **CryptBalance** subfolder keeps these receipts separate from **VaultOnly** practice checks.

Use **-CryptFirstSeed** to repeat one particular departure, **-CryptWeapons sword+longsword** to focus on starters, and **-CryptDelay 0**, **4** or **8** for frames of simulated input delay at 30 Hz. The delay affects the combat pilot alone. A pilot success rate cannot establish how an encounter feels on a physical controller.
