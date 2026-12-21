# First Hill expedition playtest

**Development · Unreal Regia** · [Player guide](CryptExpedition.md) · [Interface journey](../Interface/README.md#review-the-expedition-and-its-saved-chest)

## What to try

Leave the loft on foot. At the first three-way choice, compare Tab with the cards along the bottom of the screen. Check the health restored at the bell. Before the guardian, compare both weapon offers while the rack still has space. Win that fight, take the stairs, then reopen the chest by walking up to it. Equip the prize and go back in. On a later run try the bell with low health. Check whether the extra encounter feels worth risking everything in the satchel.

On a gamepad, start with D-pad up in the loft. Use A to interact and Y to take a door. D-pad down pauses the fight to read the floor. Press B to close the map. At the chest, check that the selection, equipped mark and cost of the next rank are distinguishable.

For feedback, record the language, control device, weapon, rank, run number, floor, room and whether you chose the bell or coffer. Include a screenshot when a marker is unclear. In a recorded take, the **crypt room** and **crypt choice** lines in result.txt identify the encounter and exit.

## Acceptance checks

The native checks cover 8,192 generated floors, 12 cover plans, 174 traversable station routes and four sets of gallery landmarks. The street guide follows the 44 outbound stops of the 283 m surveyed route. The geometry check sampled 8,503 points on the round trip. The editor walker actually covered 277.26 m to the door trigger without using the Y shortcut.

At the gameplay checkpoint the commandlet passed 1,431 practice checks, 226 expedition checks, 62 loot checks, 92 audio checks and 622 generated encounter checks. All 99 fixed practice runs matched the earlier build across three input delays. The slot checks cover a stale writer, failed write, bad checksum, unsupported version and recovery. Profiles for the recordings are disposable. The reload test copies both slots into a separate process.

## Windows playthroughs

The first Windows expedition package at `eb3a21aaafda882736c8f3ec633f8060d3a6b133` passed its editor and shipping layout and source checks. In **CryptOne**, the English pilot chose the coffer and beat the Bell Keeper, used the bell to reach the second floor, then banked an ash staff, four iron, nine silver, two amber and one trophy. After one upgrade the Portuguese reload still had the rank-two longsword and three iron. The second pilot lost a fresh satchel. Both slots retained the earlier deposit, staff and equipment. The successful run produced three pickup cues and one each for coffer, bell and deposit. The death produced no deposit sound.

The first rendered pass at 1600 × 900 and 1152 × 864 exposed a conflict between the new weapon row and the centre banner, most visible in Portuguese. The corrected pass at 1152 × 864 in Portuguese has a separate fourth row for carried weapons. It passed 244 expedition checks, including both forecasts and a retry at the stairs after a failed save. The exit cards, map and actual room now use the same destination and reward rules. Inspect each door before recording new interface frames.

### Door forecasts and a second launch

The Windows package at `f5ef91207fb1b9956cb6b6f139ebf50871ead5d5` was built against `06be803` on main. The shipping executable’s SHA-256 was `723e89a24f7488780bea594c5b4559bde97c6ab5c7e8bb01a6c847371afa09f7`. Both configurations passed the object layout and compiler input checks.

Six pairs of offscreen playthroughs exercised the three interface variants in English and Brazilian Portuguese. Each pilot equipped the longsword in the loft, took the south wing shortcut, cleared the first room, accepted the coffer fight, defeated the Bell Keeper and rang the bell to reach floor two. All six banked the ash staff, four iron, nine silver, two amber and a trophy. Forging the longsword to rank two cost one iron. The new process lost the next satchel. Reading both save slots confirmed the remaining three iron, nine silver, two amber, trophy, staff and equipped rank-two longsword. The successful descent had three find cues and one each for the coffer, bell and deposit. No death generated a deposit cue.

The guided review matched 138 captures to those runs and that binary. After a filter correction in `b92ddda`, the offline viewer passed all seven viewport checks. Its evidence covers search, comparing captures, marking a region for review and exporting notes. Gamepad inputs were simulated.

A separate 3,600-frame run walked 277 metres to St George without using the shortcut. It reached the landing at frame 2,313, deposited at 3,002, returned to the loft at 3,055 and forged the longsword at 3,105. HomeWalk, GeorgeWalk and CheckDoors also passed in the packaged district.

The full packaged Yard check found one failure in that build. With MSVC /fp:fast a division by 100.f produced a rank-two multiplier of 1.0799999237. The editor and the 1.08f constant gave 1.0800000429. Both debited exactly one iron and saved rank two. Dividing whole points in double precision before converting to float matched both builds in a standalone MSVC check of the loot source. The rack checks now require the exact damage and fitting multipliers at each upgrade. Run the full packaged check as well as the commandlet whenever the upgrade math changes.

### Windows retest of the forge and travel controls

The corrected Windows development build used `26a70ab94c81a6f0767c84ead0201bca40eeefe7` on top of main `06be803`. The shipping executable’s SHA-256 was `c6b72676e50246f6bd1977db237cbce09f888dfbb239508e10c82ddda0b90071`. Both Unreal targets passed layout and compiler input checks. The packaged Check run passed all 62 loot checks and 1,431 vault checks, including 33 live fights. TestVault and the separate practice door passed.

Both English and Brazilian Portuguese at 1600 × 900 reached floor two, stored the ash staff, forged the longsword and reloaded into a defeat. A 1152 × 864 Brazilian Portuguese walk used the entire street route and surveyed stairs instead of the shortcut. All 27 requested frames were present, including the two door forecasts, the reward, the homecoming and the forge. HomeWalk passed 87 stops and GeorgeWalk passed 26. CheckDoors covered 25 entrances and 27 leaves.

A separate compatibility rehearsal used a disposable resident from `f5ef912`. Slot revision 4 already held the rank-two longsword. The new binary loaded it, left through the crypt and lost a satchel. Revision 5 and the spare slot retained the staff, the equipped longsword, three iron, nine silver, two amber and a trophy. The tests used simulated inputs. Physical gamepad comfort and the speed of human decisions still need player feedback.

One successful native evaluation initially failed its evidence audit because the review directory was redirected. The audit looked for arguments in the default folder. The scripts now follow **-YardRoot** for arguments and test results while reading the source catalogue from the checkout. Both the original report and a new redirected run passed the full audit, including 108 duels and 144 hunts. The default and redirected editor paths have separate offline fixtures.

### Ten floors

The `VaultDoorFinal0` and `VaultDoorFinal8` editor runs used the same revision, three departures, eleven weapons and the two end ranks. The pilot continued to the tenth guardian before banking. Each strategy has 66 starts per delay.

| Input delay at 30 Hz | Route | Rank 1 banked | Rank 4 banked | Rooms reached | Deaths |
|---|---|---:|---:|---:|---:|
| None | Bell | 33/33 | 33/33 | 1,606 | 0 |
| None | Coffer | 19/33 | 21/33 | 1,444 | 26 |
| 8 frames | Bell | 9/33 | 11/33 | 1,293 | 46 |
| 8 frames | Coffer | 5/33 | 8/33 | 892 | 53 |

Of 5,235 rooms reached, 5,110 were cleared. Every trial ended in a deposit or defeat. No exit or fight stalled. Ranged weapons made up 31 of the 33 deposits at eight frames of delay. The pilot uses precise distances and knows the attack warnings. In human tests, compare mistakes while aiming with mistakes in melee and note how often a player chooses to extract early. The five-floor measurements below use an earlier revision and a different stopping rule.

## Five-floor difficulty sample

The **ManganaBalanceC** and **ManganaCounterC** reports use departures 1 through 3, all 11 weapons at ranks 1 and 4, and the same two route strategies. They exercise the gameplay sources published in `eb3a21a`. The walker takes the stairs only at the end of floor five. Each death stops its trial. A shorter trial has fewer opportunities to take damage.

| Input delay at 30 Hz | Strategy | Rank 1 banked | Rank 4 banked | All banked |
|---|---|---:|---:|---:|
| None | Always bell | 33/33 | 33/33 | 66/66 |
| None | Always coffer | 32/33 | 33/33 | 65/66 |
| 8 frames | Always bell | 30/33 | 33/33 | 63/66 |
| 8 frames | Always coffer | 9/33 | 13/33 | 22/66 |

Every one of the 264 trials ended in a deposit or death. Across 3,053 rooms there were zero stalled fights, blocked doors or invalid transitions. Rank four reduced median paired clear time by 1.07 seconds at both delays, over 791 and 684 common clears respectively.

| Guardian floor | Encounters with 8 frames of delay | Median fight, seconds | Median health lost |
|---|---:|---:|---:|
| 1 | 132 | 8.00 | 31 |
| 2 | 132 | 8.85 | 63 |
| 3 | 130 | 10.05 | 83.5 |
| 4 | 116 | 10.22 | 47 |
| 5 | 99 | 10.67 | 95 |

Health lost counts individual hits before any healing. The Keeper returns on floor four. Its timing gives this pilot an easier fight than the two preceding guardians. The first pass had a 4.8 second median for the opening boss. A longer exchange now permits both phases. The Sentinel’s committed rush raised mean damage to delayed ranged characters from 0.6 to 12.9, with a visible lane and a recovery window. The bow, longbow and crossbow still banked every five-floor trial. Look for whether a human archer can keep that distance while aiming.

All 13 delayed losses to the fourth-floor Keeper were on the coffer route with no flasks remaining. The median starting health in those 13 fights was 23. Compare a fourth-floor bell stop with a pure treasure route before increasing the Keeper’s damage.

A deterministic pilot repeats precise choices. It cannot measure player enjoyment, hand timing, device latency or real-world frame rate. Eight frames of delay are an artificial stress case. The upgrade paired comparison covers rooms cleared by both versions of the same build.

## Recheck after a change

Use the [sweep commands](CryptExpedition.md#measure-a-balance-change) with fresh group names. Then read each receipt from the repository root.

~~~powershell
python -B -X utf8 Constantinople1150/District/Tools/crypt_balance.py --name BeforeLate
python -B -X utf8 Constantinople1150/District/Tools/crypt_balance.py --name BeforeNormal --json
~~~

Keep the original report next to its run.json. A detached report can be read with **--result**, which cannot verify the build receipt. Repeat the two First Hill takes with a fresh group after any change to the starter loadout, enemy timing, saves or HUD. Match the captured frames in both languages before changing the interface atlas.
