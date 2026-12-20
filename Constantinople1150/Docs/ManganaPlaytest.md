# Mangana combat and exploration baseline

For the new combat prototype use the [Bell Vault playtest](BellVault.md). The older comparisons below preserve the duel controls and the city survey at their original revision.

Companion to [The first descent](ManganaExpeditions.md). The tested executable is **Unreal First Hill development `ae0f1855ffad6b2174c51743ba82f4931674ebbc`**, built 20 December 2026. It predates the new brief, the later torch adjustment and the latest development menu. It contains training, hunts, the old quest prompts and the public crypt. The proposed house loop, generated floors and mounted travel are unbuilt.

## Fight test card

Use a separate temporary profile. From a First Hill Windows package, in PowerShell, run the following.

```powershell
$practiceDir = Join-Path ([IO.Path]::GetTempPath()) ("RegiaPractice-" + [guid]::NewGuid())
.\Regia.exe -DistrictWalk -NoYardSave -BronzeYard -YardCrossing "-UserDir=$practiceDir" -windowed -ResX=1600 -ResY=900
```

1. Start with Warden on Veteran. In Training, press **C** once to select the Bell Keeper alone. **F** begins. In combat **C** becomes the heavy strike. Use **WASD**, left mouse to strike, right mouse to guard and **Space** to dodge. See [controller bindings](BronzeYard.md#controls).
2. Play once without advice. Record the first hit you could not explain. Replay, wait for the bell arm to rise, move out of the storm and look for a chance to counter. Try a third time with Breaker. Record the build, input device, time to first readable cue, guard breaks, healing used and the decision that changed.
3. Repeat in the proposed chamber. Compare with the same opponent in the open court. Test a doorway retreat, a corner dodge, moving past the pillar and swapping camera shoulders with **Q**. Try a bow and a projectile spell from behind the pillar. Check cues with sound muted.

**Go ahead when** a new player can explain one loss, change their response and deliberately land a counter. Look for a voluntary rematch. If the player still blames the camera or a hidden attack, fix that first. No damage through solid cover, no trapped camera and no opponent caught on a doorway. A storm’s warning must remain visible for its entire danger window. Test keyboard, mouse and controller, both languages, day and torchlight. These are pending human checks.

## What ran

The package passed editor and shipping layout checks on 118 linked objects each. Shipping source validation reported 206 local files and zero stale inputs. Its shipping SHA-256 is `2fbcefa56a4b04bcf55269cff101c7fb96d2f68942545f17107841c3415dcc79`.

- [Yard](../District/Tools/Yard.ps1) with `-ThroughLauncher -FirstHill -Shot Check` passed 330 checks and 108 duels, plus 460 hunt checks and 144 creature matches. `-Shot TestPause -LogicOnly` passed 29 ordered actions in each of English and Portuguese.
- [PackagedTest](../District/Tools/PackagedTest.ps1) with `-GroundOnly` passed `CryptWalk`, `CryptNight`, `GroveHours`, `OrchardWalk`, `WardWalk`, `HillBookmarks`, `CisternWalk` and `CisternReturn`. The last route loaded and unloaded a separate interior twice with one recovery. The tests used private profiles and no renderer. They establish a baseline for movement and simulation. They do not certify visuals or how a fight feels.

[The scripted hunter](../District/Source/Regia/YardHuntTest.cpp) closes the distance and repeatedly uses light attacks. Each combination of starter, creature and difficulty runs once. The sites alternate. Read `winner=0` in the raw `hunt` rows as a scripted player victory.

| Difficulty | All eight opponents | Bell Keeper alone |
| --- | ---: | ---: |
| Apprentice | 48 of 48 | 6 of 6 |
| Veteran | 30 of 48 | 2 of 6 |
| Master | 8 of 48 | 0 of 6 |

On Veteran only Scout and Duelist beat the Keeper with this policy. Warden and Breaker both lost. That makes a useful comparison for learning to defend. Human balance, reaction time and enjoyment remain unmeasured.

## First camera comparison

Two additional **rendered** runs used the packaged Warden and Keeper rehearsal on the second training ground at 1600 × 900 and 30 fps. The player and ringside cameras returned identical action, health and distance rows for all 300 frames. Each produced 19 sampled images. The [hunt menu](../Interface/Screens/combat.json) test also passed 23 ordered actions in each language. These rehearsals use scripted input and muted sound.

| Frames | What happened in the rehearsal | First change to try |
| --- | --- | --- |
| 18 to 32 | The opening light strike cost 23.3 health. | Check whether the chain and arm are readable with the attack label hidden. |
| 62 to 89 | The heavy strike rose for 0.90 seconds. At frame 83 the bell overlapped the health bar and reached the upper edge of the player view. Its full shape remained visible from the side. | Test a little more vertical space in the existing [player camera](../District/Source/Regia/Yard.cpp). Avoid a zoom on every swing. |
| 89 to 99 | The block cost 3.2 health. A sword counter landed one third of a second later. | Make the difference between a block and a timed parry clear by posture, contact sound and stamina. |
| 230 to 264 | At frame 252 the spell bar covered part of the storm circle. Its near edge was below the screen. The strike cost 38.3 health. | Test the [spell bar](../District/Source/Regia/YardHUD.cpp) clear of the feet. Keep the [ground warning](../District/Source/Regia/YardEffects.cpp) and the [164 cm hit radius](../District/Source/Regia/YardStrike.cpp) aligned. |

Test one change at a time against these frames. Keep damage values fixed until a player can read the cues. For a manual timing comparison, press **F7** with the Keeper selected and use the [combat study](BronzeYard.md#compare-a-strike-in-the-combat-study) to step through impact and compare penetration settings.

To reproduce the paired views, set `$windows` to a packaged First Hill Windows folder and run from the repository root. Keep generated frames in local checks.

```powershell
$samples = '18_24_30_32_49_62_71_78_83_86_89_99_107_155_185_240_252_265_288'
$run = 'Bell' + [guid]::NewGuid().ToString('N').Substring(0,8)
foreach ($view in 'Player','Ringside') {
    & .\Constantinople1150\District\Tools\Yard.ps1 -Windows $windows -FirstHill -Shot Keeper -Group ($run+$view) -Frames 300 -Samples $samples -View $view -Width 1600 -Height 900
}
```

## What has to change

- **Space.** [Yard](../District/Source/Regia/Yard.h) holds two fighters. [Movement](../District/Source/Regia/YardTrainer.cpp) turns them toward one another and clamps them to a circle. [Strikes](../District/Source/Regia/YardStrike.cpp) check reach, facing and the other body. Keep that timing. Give fighters, projectiles, enemy navigation and the camera the same solid walls and cover. The [old story hall](../District/Source/Regia/CryptHall.cpp) has a non-colliding display mesh.
- **Recovery.** [Rounds](../District/Source/Regia/YardBattle.cpp) rebuild fighters. The two-guardian event restores a quarter of maximum health and all stamina. Move the expedition’s health, flasks, cooldowns and carried items across rooms explicitly. Revisit free health recovery so waiting in a cleared room cannot erase all risk. Keep the Yard’s balance unchanged for comparison.
- **One way in and out.** Use [the streamed room](../District/Source/Regia/HillInterior.cpp) as a reference for returning to the door. Preserve clock, facing and equipment. If loading fails, return safely without double rewards. Store a pickup once by run and item ID. Deposit the same item into the home chest in a single save transition. Test interruption before and after that write.
- **Travel.** A map click, a quick key and a controller shortcut should ask the same question about discovery and safety. Keep test bookmarks and flight separate. Travel must never bypass danger, revive the player or bank loot.

## Preservation and separation

Keep [The Blue Knot](TheBlueKnot.md) and [The Bell Below](BellBelow.md) with their existing save directories. The full-city development package was recorded at `5070511` on `codex/chapter-one-guidance`. The First Hill compatibility case ends at the bakery verdict in `ae0f185`. The [previous proposal](FirstHillCampaign.md) remains in the design history. No save migration or deletion is part of this plan.

Choose historical walk, resident expedition or archived campaign before [initializing the journal](../District/Source/Regia/DistrictMode.cpp). Today `-NoYardSave` prevents persistence but leaves the bakery objective active. Preserve civilian interaction, shopping, camera and Tab behavior when decoupling [dialogue](../District/Source/Regia/StreetTalk.cpp) and [guidance](../District/Source/Regia/StoryGuide.cpp). Use a separate expedition profile namespace. Never import an arena purse or quest reward silently.

The legacy night walk counted 20 spectral lane patrols and six in the vault. The daylight walk counted zero. All 16 households reopened in `GroveHours`. Keep this old test available. Historical and resident street tests should expect zero supernatural patrols, voices and footsteps at every hour. Keep civilian time and doors working. Only an explicit descent starts hostile play.

## Site check for Hugo

Two home proposals share the same gameplay. The standalone house uses plot 309. [The two-storey alternative](https://github.com/hugosantanna/constantinople/blob/562fbab/Constantinople1150/Docs/FirstHillCampaign.md#the-player-lives-here) uses plot 308, with friends in a new shop downstairs. Neither requires a job or any association with the old Mese case. Give the home one stable save identifier and bind the bed, chest, landing and facing to the chosen site. Keep its map stop outside the entrance and off the lane. Verify both arrival and departure without needing a conversation, even when the street shops are shut.

In the `ae0f185` First Hill overlay, the zero-based `Checks/Campaign/Courts.json` plot 309 has one storey. The estimated route runs from its door via `OrchardWalk` stops Vines3 through Vines0, then `WardWalk` Rear0 through Vault1. Joining those points gives 118.73 m. Plot 308 at `(238.45, −56.58, −12.89)` via Vines1 gives 99.36 m. Those two estimates describe the original survey. The current [bakery](ManganaHome.md) sits farther along the lane. The new HomeWalk route connects its loft to the crypt past both of those houses.

The riding comparison follows `WardWalk` Porters0 through Porters8, 181.82 m. Time the first 52.85 m to Porters2 separately. Check stopping distance, rider headroom, people, tight turns and dismount clearance before selecting a mount. Neither mount has been tested here.
