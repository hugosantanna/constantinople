# Iron development playtest

This report covers the Unreal code and assets at `146df916da65a031438bb0df1840ad6cb88b21a0`, from `codex/folio`, including main through `b4bc79af932c6ec0794ed8b3fb8d6fb49e944a2b`. The Windows playtests used separate First Hill and Hagia Sophia development packages with that stamp. The two maps have different starting points, saves and available actions.

## Short playtest

Give each mode its own test profile. Reuse the home profile when checking persistence. On First Hill the resident chest persists within its own directory. Survey, practice and inspection runs do not need an existing save.

| Package | Start from the package folder | What to try |
| --- | --- | --- |
| First Hill | `CryptExpedition.cmd -Iron -Opening -Profiles ".\Checks\IronHome"` | Select settings, switch language, return and enter the house. Open the chest with I. Pick an equipped or locked weapon and compare cost, rank and requirements. |
| First Hill | Same home command with `-DaphneSeed 1151` | Press J upstairs. Use E at the workshop and winch. Balance the weights, select the southern passage and move across the other card before confirming. The selection should stay put. Use E at the marked landmark, then F to start the fight. Deposit at the left stair and reopen the chest. |
| First Hill | `Play-Development.cmd -Mode Training -Iron -Profiles ".\Checks\IronYard"` | Compare shield and bow, select the merchant, buy then equip, inspect a spell, and try a locked talent. In combat check the action bar and pause. |
| First Hill | `Play-Development.cmd -Mode Models -Iron -Pose "warden/axe/heavy #118" -Profiles ".\Checks\IronStudy"` | Use F to inspect the hands, comma and period to step, M to change motion and Tab for the cast. Use F8 to inspect the held weapon then return to the pose. |
| First Hill | `Play-Development.cmd -Mode Gallery -Iron -Profiles ".\Checks\IronGear"` | Orbit the object, zoom and browse the 44-piece collection. |
| Hagia Sophia | `Play-Development.cmd ".\Checks\IronArchive" --iron` | Use 1 for the skiff, 2 for the streets or 7 to preview the Upper Lykos Valley. Check the map, ledger, crypt and the return to the street. |

The [expedition](DaphnePlaytest.md), [model controls and sampling](ModelReview.md), [archived campaign](BellBelow.md), [screen catalogue](../Interface/README.md) and [reference studies](../Interface/References.md#iron-study) have the longer routes. To see the original Regia interface, omit the style switch and the Iron-only `-Opening` switch. To compare the illustrated variant, use `-Folio` on First Hill or `--folio` in the district.

## What to look for

| Where | Expected behaviour |
| --- | --- |
| Home chest | The percentage applies to the selected weapon’s rank. A guardian’s bell unlocks recipes and stays in the chest. The satchel is at risk until the stair confirms a deposit. |
| Merchant | Hover or focus an item. Compare it with what is actually worn. Buying adds it to the pack. The 108-coin coat leaves 52 out of 160. Selling it for 64 requires a second action and would bring the balance to 116. |
| Chapter journal | With the campaign tracked, inspect the optional task. Two names recovered should show **In progress** and identify the missing person. Moving focus between tasks should leave the tracked route unchanged. |
| Pause, city and combat | Check reset scope and storage warnings. Pause resets five values. City resets nine. Combat tuning lasts for the visit. In the expedition the available controls are restricted to display and feedback. |
| Models | Copy the pose code in the bottom bar. A screenshot number is a 30 Hz rehearsal tick. A motion sample is a position in a 120 Hz clip. Record the weapon, angle and contact when reporting a grip issue. |

The Iron actions use the same profiles and game rules as the other styles. The [style recipe](../Interface/Variants/iron/style.json) and [screen owners](../Interface/Implementation.md) cover the native implementation. The style recipe SHA-256 for these captures is `879030598f593963a83383986d841bc39d6f912d1b164b688c17d94d45099d45`.

## What was verified

### Native First Hill package

The package label was `DistrictBuildDevIronF`. The SHA-256 of `Regia-Win64-Shipping.exe` was `13b98e64a75247443be1c650d24f82104556036e519399e5f754fd447e6cfffd`. The launcher, map and binary stamps agreed. The editor and Shipping builds passed their object layout and source freshness checks. Each target had 180 objects, 2,189 compiler checksums and zero stale inputs. The source manifest verified all 615 inputs. The scene verifier checked 1,628 models, 69,163 placements and 407 residents.

| Validation | Observed result |
| --- | --- |
| Packaged `CheckDoors` and `HomeWalk` | 44 entrances, 46 door leaves and a 555.24 m walk with no portrait gaps |
| Yard `Check`, CPU only | 331 combat checks, 108 completed duels, 144 completed hunts and 8,192 generated floors. The UI checks covered 10,166 pause targets, 2,013 chest regions and 759 regions for each combat layout. |
| `TestOpening`, `TestPause`, `TestPad` | Opening, controls, safe cancel, return to the house, 36 pause actions and 35 controller actions. Narrow Portuguese checks included the gallery shortcut, spell captions and talent names. |
| `TestLoadout` | With 52 coins remaining, the 62-coin helm showed a shortfall of 10. The purchased item remained in the pack. The equipment preview kept the second hand blocked where appropriate. |
| `TestExpedition`, seed 1151 | Switched languages twice. Right click released the cursor. Reopening restored it. After deliberate selection, crossing the other route kept the chosen passage. Confirm returned to play. The southern route banked 2 iron, 4 silver and 1 amber. |
| `TestExpedition -CryptDeep` | The Keeper, Sentinel, Ferryman and a second Sentinel were defeated. After 19 kills the player banked 16 iron, 42 silver, 4 amber and 4 bells. All four trophies were still in the home chest. |
| `TestExpedition` then `TestExpeditionLoad -DaphneSeed 1150 -DaphneCarry` in one group | Reloaded the Bell Vault chest, forged and equipped the Staff of Rime and lost the satchel after a defeat. The staff and the bell stayed secured. |
| `TestModels` and `Collection` | The stage posed 87 subjects including 67 city roles, three kinds of crypt dead, all eight hunt creatures and the two awakened guardians. Reopened 40 motion addresses and checked all 11 weapon fittings. The collection yielded 44 distinct mesh IDs at four quarter turns each. |

The focused First Hill tests above and their adjacent states used 43 packaged runs, including one CPU-only check. The 1,010 rendered PNGs matched the native receipts across English at 1600 × 900 and 2560 × 1080 and Brazilian Portuguese at 960 × 1080 and 1024 × 768. These counts include repeated poses and controls. The separate catalogue pass reuses matching receipts.


### Native Hagia Sophia package

`DistrictBuildDevIronCity` is the separate district package. Its `Regia-Win64-Shipping.exe` SHA-256 was `648fe5ed8d1a2876179de55162d364f1d16f28db368747d915d97b07bd231c86`. Both packages passed BuildCookRun. The editor and Shipping check found 135 local types including 132 seen in multiple objects, with no disagreements. Both cooks reported a deprecation warning for the engine's filesystem data cache.

| Validation | Observed result |
| --- | --- |
| `TestCampaign` at 1600 × 900, 5,400 ticks per language | The arrival, bread purchase, training, testimony, verdict, reward in inventory, nave, crypt, final decision and return to the city ran in one visit. English used verdict 1 and Portuguese verdict 2. At tick 5,398 both had control, their outfit and the recorded verdict. |
| `TestChapter` | Both languages completed all eight story beats, recorded three names and reached the chapter record. Opening the crypt map, tracking a burial tag and closing the map preserved the selected objective and live marker. |
| `TestArchive` | Inspected the save warning, backup recovery, optional task after the ending, return for the missing names, cleared map and the church defeat and retry. On the narrow Portuguese journal the line “Faltam dois nomes” matched one credited name out of three. |
| `Valley` | Saw residents on the street in daylight. The valley closed and the dead appeared at dusk. It reopened at dawn. |
| `TestModels` | The district supplied 86 subjects. The 86 shared subject IDs use the same rigs on both maps. First Hill also supplies the fish hauler, `city-fh`. Use the First Hill study for the complete selection. |
| `TestArrival` and `TestReturning` | Answered the clerk, tried the six callings, landed at the pier, opened the yard and resumed on foot. Replaying after retraining preserved the original answer and fitted equipment. |
| `TestShowroom`, `Duel`, `Study` and `TestCollection` | Checked inventory hover, the class shortcut, clues and guardian handoff, then viewed a guard break, bout result and the combat study. The object viewer handled rotation, controller close-up, back, reopening and pointer return to fitted gear. |
| `TestWarnings` | Ran all 21 ordered actions. Observed a failed settings save, temporary equipment, cancellation as the initial quit selection and the preserved crypt checkpoint. The failure was injected in the temporary profile. |

The 37 focused district runs included one CPU-only check and 951 verified PNGs. They covered 1600 × 900 in both languages, 960 × 1080 in Portuguese and 2560 × 1080 in English. The narrow test included the two-line lesson title and hand labels. The wide test included both the final choice and epilogue. The 80 focused runs across both packages include 78 rendered runs. Hashes, dimensions, native transcripts and the selected samples matched all 1,961 frames.

### Verification after the playtest

An additional test on the same First Hill executable took the southern route in Portuguese and confirmed abandonment with a full satchel. The warning appeared before the second press. At home the chest still had zero resources, the longsword was equipped and the bell requirement remained. Two more graphics-free visits exercised the west deposit and the return after defeat. The two west visits, the original south deposit and reload, and the Portuguese retreat passed the [five-visit checker](../District/Tools/daphne_receipt.py). This compares both alternating save slots and the native event order with a single package digest. The extra three visits produced 36 more rendered samples.

One additional graphics-free test of the **south** route on `146df91` failed. The pilot tried to click a winch without a viewport. In that build, use a rendered first south visit. Player input and ordinary play are unaffected. The [rehearsal instructions](DaphnePlaytest.md#verify-a-development-build) describe the separate profiles.

Test revision `57e0397` adds a keyboard path for a first visit under NullRHI. A rendered south visit still requires the pointer, and a reload uses simulated pad input. The revised receipt reader verifies the language switches, cursor release and return, lever arrows, deliberate selection, hover and separate confirmation. The original rendered recordings also pass this reader.

Both Unreal targets compiled at the test revision. A private relink using verified First Hill content passed all five graphics-free visits. The 1,957 entries reported by UnrealPak matched the playtest cook by path, size and digest. The four I/O Store containers and indexes matched by SHA-256. The private binary's SHA-256 was `097efb979313c0aaab4c1e1e2b6a5a643eb297c2085cb96bb8ff1f8d06fdb7ff`. This executable was used only for test automation.

### Review tools

The exact First Hill map literal in `PalaceBoot.h` caused a false warning in the source exporter. Use the check at `7d28967` or later for a portable source book. The exact `146df91` source exports passed their checksums on both maps. The six screen files at `b161ab1` revise 26 review instructions, preserving the screen identifiers, inputs and frame numbers. The interface suite passed all 112 tests. Windows checks passed for all 36 agent suites, 62 Yard runner cases, 121 evidence fixtures, 38 First Hill launcher cases and nine expedition receipt tests.

The image checks establish capture identity and dimensions. I reviewed representative states and transitions, including narrow equipment, spells, quest tracking, pause, city preferences, both winch routes, multilingual prompts, death and return. In `TestVaultDoor` frame 5 is the fade between home and the stairwell. Use frames 2 and 20 to inspect the two locations. At frame 900 of `TestInterface`, the neighbours are present but barely visible just after the time skip. The talk prompt and the morning label are legible. This also occurs in the earlier First Hill build at `0e1cea9`. Compare the same bench at 792, 828 and 900. The lighting transition was left in place. At `Duel` tick 336 on both E and Iron the brief guard break message repeats the current guard state. Only one hit landed.

Physical mouse capture, controller feel, desktop focus changes and HDR appearance still need a player on the device. The location of each detailed combat control was checked in the hit tests. The rendered combat samples here use the compact layout.

### Find a screen in the local review

Use **Iron** in Screens or Journeys. The two packages have distinct catalogues. A complete 1600 × 900 review has the following counts in **each** language. Angle views are included in the frame column.

| Map | Scripted screen states | Named route stops | Rendered frames | Separate opening |
| --- | ---: | ---: | ---: | --- |
| First Hill | 289 | 39 | 460 | `opening-mangana` via `TestOpening` |
| Hagia Sophia | 252 | 29 | 413 | None |

On First Hill all 289 scripted states were recorded in English and Brazilian Portuguese, including 44 objects seen from four sides. At `TestExpeditionLoad` ticks 12 and 833 the same level-two longsword and three iron, nine silver, two amber and one bell remained at home. Tick 745 shows the smaller quantity lost in combat. The native opening has its own visit at 4, 18, 24, 42, 59, 80, 106, 117, 126, 149 and 165. Its menu and settings are outside the automatic coverage count. Check the actual count under `coverage` in each edition’s `review.json`. A complete catalogue confirms the presence of the frames. It still takes a person to judge the design.

| Task | Start here | Compare with |
| --- | --- | --- |
| Fit and trade | `inventory` | `inventory-poor`, then the other language in the same view |
| Hand alignment | `piece-axe` | Use the angle controls, then open the fighter with `warden/axe/heavy #118` |
| Return with loot | `first-hill-daphne` journey | `daphne-winch` and `daphne-stair` |
| Read the map on foot | `city-crypt-east-aisle` | The plan in the upper corner matches the walkable crypt |
| Track the missing names | `valley-bells` journey in the district | `campaign-chapter` and `crypt-side-map` |

Keep private review exports and recordings under ignored local storage. When reporting an issue, include the package stamp, map, exact screen or pose ID, language, viewport, device and the last two actions. For a motion issue give the 120 Hz pose code too.

## Reproduce the checks

Use the [Windows build guide](AgentWorkflow.md) to set up the toolchain, generated scene and private package roots. Start in the repository root at the matching revision. The commands below show the original map labels. Substitute unused labels when the matching archives already exist. Give each new test a fresh group name. Supply your own absolute paths for `$engine`, `$packages`, `$hill`, `$city` and `$checks`. The two map variables point to the respective packaged `Windows` folders. Build the editor target before using `-SkipEditor`. Leave time between the two packaging commands to check each archive and keep its receipts.

```powershell
.\Develop.cmd Sync -Worktrees
.\Develop.cmd AgentCheck -Json
python -B -X utf8 Constantinople1150/verify.py
$tools = '.\Constantinople1150\District\Tools'
& "$tools\Package.ps1" -Engine $engine -SkipEditor -CheckLayouts -CheckSources -Offline -Label DistrictBuildDevIronF -FirstHill -CampaignRoot $packages
& "$tools\Package.ps1" -Engine $engine -SkipEditor -CheckLayouts -CheckSources -Offline -Label DistrictBuildDevIronCity
python -B -X utf8 "$tools\check_regia_layout.py" --target both
python -B -X utf8 "$tools\check_regia_sources.py" --target both
$test = @{ Engine=$engine; YardRoot=$checks; Iron=$true }
& "$tools\Yard.ps1" @test -Windows $hill -Width 1600 -Height 900 -Group HillEN -FirstHill -Shot TestExpedition -DaphneSeed 1151 -DaphneRisk -Frames 2700 -Samples 10_1045_1138_1634_1779_2059
& "$tools\Yard.ps1" @test -Windows $hill -Width 1600 -Height 900 -Group HillEN -FirstHill -Shot TestModels -Frames 600 -Samples 7_199_247_343_463_543_554_574_592
& "$tools\Yard.ps1" @test -Windows $city -Width 1600 -Height 900 -Group CityEN -Shot TestCampaign -Frames 5400 -Samples 301_558_1660_1695_1702_1800_3910_4500
& "$tools\Yard.ps1" @test -Windows $city -Group CityPT -Shot TestChapter -Portuguese -Width 960 -Height 1080 -Frames 3600 -Samples 34_40_516_862_2309_2664_2704_3400
```

After baking the route lists, run the following from `Constantinople1150/Interface` with the same two package paths. The native captures can take time on a shared workstation. Resume after an interruption with the same package and language. The local review retains its native revision separately from any later source book or description changes.

```powershell
$rev = '146df916da65a031438bb0df1840ad6cb88b21a0'
foreach ($map in 'first-hill','district') {
    $windows = if ($map -eq 'first-hill') { $hill } else { $city }
    python -B -X utf8 atlas.py check --baked --map $map --json
    python -B -X utf8 atlas.py capture --windows $windows --variant iron --lang en pt-BR --resume
    python -B -X utf8 atlas.py walk --windows $windows --variant iron --lang en pt-BR --resume
    python -B -X utf8 atlas.py build --map $map --edition "Iron-$map" --source --commit $rev
}
```
