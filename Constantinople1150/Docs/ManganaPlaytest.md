# Mangana combat and exploration baseline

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

In the `ae0f185` First Hill overlay, the zero-based `Checks/Campaign/Courts.json` plot 309 has one storey. The estimated route runs from its door via `OrchardWalk` stops Vines3 through Vines0, then `WardWalk` Rear0 through Vault1. Joining those points gives 118.73 m. Plot 308 at `(238.45, −56.58, −12.89)` via Vines1 gives 99.36 m. Use the door coordinates in the [site request](ManganaExpeditions.md#space-to-agree-with-hugo) if indices change. The two outdoor walks passed separately. The door connection and an enterable house still need a walk.

The riding comparison follows `WardWalk` Porters0 through Porters8, 181.82 m. Time the first 52.85 m to Porters2 separately. Check stopping distance, rider headroom, people, tight turns and dismount clearance before selecting a mount. Neither mount has been tested here.
