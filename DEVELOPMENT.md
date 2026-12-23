# Running a development checkout on Windows

The shared game is [Regia in Unreal Engine](Constantinople1150/District/Regia.uproject). Use the [Windows setup](Constantinople1150/README.md#source-checkout-on-windows), then double-click **Develop.cmd** in the repository root or run the commands below. They use the checkout's own environment and leave the machine's PATH unchanged.

For the full [Chapter I walkthrough](Constantinople1150/Docs/BellBelow.md), open **Play-Development.cmd** beside a packaged development build's Windows folder and choose **1**. Use **2** to continue and **8** for an independent second campaign. From an imported source checkout run `Develop.cmd Arrival`. At the quay answer the clerk, select a calling and press **J** on the street to begin [The Blue Knot](Constantinople1150/Docs/TheBlueKnot.md). After the verdict press **Tab** to travel to the Upper Lykos Valley. **Esc** opens pause, controls and mouse sensitivity. **F10** hides the street interface.

After importing the map, press **R** in the developer launcher to enter the [Bronze Yard](Constantinople1150/Docs/BronzeYard.md). You can also press **B** from the walk and return with the same key. When a teammate changes C++, close the game and use **P** to compile and **C** to run the duel and journal checks. After changes to art or import tools see the rebuild sequence below.

| Command | Result |
| --- | --- |
| `Develop.cmd Doctor` | Show resolved tools, engine directory and available project data. |
| `Develop.cmd Access` | Check the current GitHub CLI user, repository role and remote HEAD. No push. |
| `Develop.cmd Sync` | Fetch the team's branches and show incoming commits, changed files and overlaps with committed and uncommitted work. Leaves the checkout untouched. |
| `Develop.cmd Shell` | Open a PowerShell prompt configured for this checkout. |
| `Develop.cmd Code` | Open the source tree in VS Code. |
| `Develop.cmd Verify` | Check local Git LFS objects, Python package compatibility and source hashes. |
| `Develop.cmd City` | Open the aerial study in the default browser. |
| `Develop.cmd Study` | Regenerate the terrain study and take three offline reference views using installed Chrome. |
| `Develop.cmd Geometry -CheckCloth` | Build the district and test generated geometry, animation and clothing. |
| `Develop.cmd Import` | Compile and import an existing bake, then run the ground-only bread trade check. |
| `Develop.cmd Compile` | Rebuild the Unreal editor module after a C++ edit. |
| `Develop.cmd Play` | Start the native street walk. |
| `Develop.cmd Arrival` | Approach Mangana in the skiff. **K** keeps an existing loadout when replaying the introduction. |
| `Develop.cmd Chapter` | Start an isolated valley preview. The preview never writes personal chapter, journal or equipment progress. |
| `Develop.cmd Gallery` | Inspect the equipment collection on the resident rig. |
| `Develop.cmd Yard` | Open the native equipment and training menu in the same map. |
| `Develop.cmd CheckYard` | Check inventory, saves, combat, sounds and 108 matchups in a temporary profile. |
| `Develop.cmd Balance` | Show the newest Unreal check as six player builds against six trainer builds at three difficulty levels. This only reads local evidence. |
| `Develop.cmd Strikes` | Match the first health loss for each weapon to its sound cue. Read the newest `TestGear` capture, or specify `-Name` and `-Before` to compare two. |
| `Develop.cmd Film` | Record and check a complete duel with the trainer. Use `-Cut Combat` for six highlights with chapter markers and two subtitle tracks. |
| `Develop.cmd Editor` | Open Regia in Unreal Editor. |
| `Develop.cmd Master -Area Bread` | Generate and reopen a new Blender master. Use `-Area Weaver`, `Well` or `Nave` for other areas. |
| `Develop.cmd Review -Route Shoulder` | Run a repeatable offscreen route with the crowd check. |
| `Develop.cmd Build` | Rebuild from source through the editor review routes. |
| `Develop.cmd Package` | Rebuild, package and run the project's Windows checks under a fresh development label. |

### Film a fight

Press **F** in the development launcher or run `Develop.cmd Film` with an up-to-date imported game. The capture runs offscreen. The camera clock is fixed, and the player follows scripted inputs. Leon makes his own decisions in the [uncut duel](Constantinople1150/Docs/UncutDuel.md). The [highlights](Constantinople1150/Docs/BronzeYardFilm.md) cut between several characters and bouts. Close other district sessions before capturing. Allow several minutes and space for the source frames.

```powershell
.\Develop.cmd Film -Name FirstDuel
.\Develop.cmd Film -Cut Review -FromTake FirstDuel -Name GuardTiming
.\Develop.cmd Film -Cut Armory -Name FirstWeapons
.\Develop.cmd Film -Cut Armory -FromTake FirstWeapons -Portuguese -Name WeaponsPT
.\Develop.cmd Film -Cut Combat -Name FirstHighlights -Windows .\Constantinople1150\DistrictBuildDevQuay\Windows
.\Develop.cmd Film -Cut Combat -FromTake FirstHighlights -Portuguese -Name HighlightsPT
```

The duel and highlight commands capture new takes. The [review](Constantinople1150/Docs/DuelReview.md) replays a compatible duel at one-third speed with English commentary on the health changes. It checks the exchange before drawing the comparison. Use the uncut film if a balance change produces a different ending.

The [armory film](Constantinople1150/Docs/ArmoryFilm.md) records each of the eleven weapons against the same stationary opponent. Each chapter shows the first hit at full speed and then half speed. Damage labels come from the target’s health log. You can reuse those clean images for either language.

The last command reuses the highlights and changes the chapter names and credits to Portuguese. For Portuguese menus and HUD, supply `-Portuguese` during capture. Files stay under `Work/Film/Takes/<name>`, with the source images under the district’s local review folders. Each export requires an unused name. `-Windows` selects the folder containing `Regia.exe`, and `-FromTake` works without opening Unreal. Both options are optional and mutually exclusive.

### Compare two Unreal builds

Run `Develop.cmd CheckYard -Name BeforeTuning`, change the combat rules, compile and run `Develop.cmd CheckYard -Name AfterTuning`. Choose a fresh name on each run. `Develop.cmd Balance -Name AfterTuning -Before BeforeTuning` prints each pairing's result and duration, followed by all winner changes and the five biggest changes in time. The same command reads named packaged `Yard.ps1 -Shot Check` runs.

Each row advances to range and attempts light attacks. The trainer chooses its own counters. Each pairing runs once per difficulty. Use the table to find regressions, then try interesting pairings in the yard and open the [combat study](Constantinople1150/Docs/BronzeYard.md) with **F7**. It takes human play sessions to judge pacing, readability and fairness.

### Compare weapon contact

Run this from the repository root. Add `-Windows` with a package directory on the first command for a packaged recording. The second command reads the same report without opening Unreal. The quick test saves one picture in ten. For every frame and the room recording use `Yard.ps1 -Shot TestGear -Frames 660 -Step 1 -Mix`. Both modes log every camera sample and weapon cue.

```powershell
.\Develop.cmd Strikes -Record -Name FirstHits
.\Develop.cmd Strikes -Name FirstHits
```

After a change, repeat with a new group and run `Develop.cmd Strikes -Name RevisedHits -Before FirstHits`. The contact frame in `Yard.tsv` must match the first drop in health in `result.txt`. Divide a frame difference by 30 for seconds. A small change in the release position can shift a projectile's impact by a frame.

Leon starts each two-second sample as a fresh, stationary Breaker. The Warden starts each action at frame seven. The three projectile weapons start at 7.18 m. Melee starts just inside the weapon's reach. Both bows draw for a second and the crossbow starts loaded. The timing includes draw and flight and excludes reload. `Later HP` counts only damage visible before that sample ends, so a continuing burn may do more damage in live play. To study recovery and sustained damage, replay in [the yard](Constantinople1150/Docs/BronzeYard.md#compare-a-strike-in-the-combat-study).

### Check the combined district

Run `.\Constantinople1150\District\Tools\JointWalk.ps1 -ListOnly` after the bake. It checks that each continuous route starts on foot with a single placement. The matching day and night circuits must also reach their own starting points again. It prints planned distances without opening Unreal.

To check the actual Windows build, close other Unreal sessions, open `Develop.cmd Shell` and run the following with the path to your Windows package. The command runs 49 routes across five groups. Choose `-Suite Palace`, `-Suite North`, `-Suite City`, `-Suite Shore` or `-Suite Quay` for a shorter run.

`Quay` inspects six views of the cargo, repeats the trading sequence from two perspectives and checks a bucket, a jug and four moored boats. Use `Shore` for the long approach on foot.

```powershell
$tools = '.\Constantinople1150\District\Tools'
$windows = '.\Constantinople1150\DistrictBuildDevBasin\Windows'
& "$tools\JointWalk.ps1" -Windows $windows
$group = 'Exercise' + (Get-Date -Format 'yyyyMMddHHmmss')
& "$tools\Yard.ps1" -Windows $windows -Group $group -Shot Check
& "$tools\Yard.ps1" -Windows $windows -Group $group -Shot TestVisit -Step 15
```

`District/Checks/Joint…/joint-walk.json` records the executable, content and route hashes, placements, expected and reported distances and errors. It checks that the same packaged files were present before and after the run. Each route's own `result.txt` has the full measurements. The market exercises 19 actions between two placements. The two [Mangana](Constantinople1150/Docs/Mangana.md) circuits must pass the sea gate in both directions, reach the landing and cover more than 1.4 km each. These runs have no renderer. Inspect the [gate crossing](Constantinople1150/Docs/GateCourt.md), [street lights](Constantinople1150/Docs/Headland.md), water in motion, [combat poses](Constantinople1150/Docs/BronzeYardContact.md) and [uncut trainer bout](Constantinople1150/Docs/UncutDuel.md) separately before recommending a build.

### Compare lighting at the same stops

In the city press **F3** to open the lighting desk. Select bank **1**, **2** or **3**, press **K** to save and **J** to recall it. The file is `Lighting1.json`, `Lighting2.json` or `Lighting3.json` under the visitor's save folder. It includes camera controls as well as both lighting states.

The packaged route tool can capture the built-in settings without touching a player save. From the repository root in PowerShell, use your own package path and a new label for each comparison.

```powershell
$run = '.\Constantinople1150\District\Tools\PackagedTest.ps1'
$argsForView = @{ Folder = '..\DistrictBuildDevQuay\Windows'; Route = 'ShoreDusk'; Mute = $true; Direct = $true }
& $run @argsForView -Label DuskDefault -RecordLight
$baseline = '.\Constantinople1150\District\Checks\DuskDefault\Saved\DistrictReview\ShoreDusk\AppliedLight.json'
$settings = Get-Content -Raw $baseline | ConvertFrom-Json
$settings.night.shadows = 0.62
$trial = '.\Work\DuskTrial.json'
$settings | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 $trial
& $run @argsForView -Label DuskTrial -LightProfile $trial
```

Compare the same PNGs at `Water`, `Merchant` and `Quay`. Look for broken highlights around the lamps and lost detail along the hull. The example changes one setting for inspection. Pass a saved F3 file instead to test a complete setup. The engine checks all controls before it applies either state. The runner compares the requested numbers with `AppliedLight.json` from the game and fails if a package ignored the option.

### Review a captured exercise

[Yard.ps1](Constantinople1150/District/Tools/Yard.ps1) verifies each new exercise against this checkout. The following commands repeat that comparison without opening the game. The last command tests the reviewer with synthetic reports.

```powershell
& "$tools\YardEvidence.ps1" -Group $group -Shot Check
& "$tools\YardEvidence.ps1" -Group $group -Shot TestVisit
& "$tools\YardEvidenceTest.ps1"
```

`Check` needs every pairing once, consistent totals, both court surveys and a completed duel rehearsal. `TestVisit` follows 22 actions, including the map transfer to Mangana. `TestPad`, `TestBench` and `TestKnot` check each action in order against the [native exercises](Constantinople1150/Docs/BronzeYard.md#persistence-and-testing). An older build can produce a complete set of frames yet miss an input. For a preserved pre-pier visit only, `-AllowPreMangana` recognizes the previous 19-action sequence and warns about the untested map shortcut.

## Separate Chronicle prototype

These legacy commands open the Three.js experiments and their own tools. Regia runs without Node, npm or any of their outputs.

| Prototype command | Result |
| --- | --- |
| `Develop.cmd PrepareRPG` | Prepare the experimental [Chronicle](Constantinople1150/Chronicle/README.md) district and cast. Requires Node 20+ and npm. |
| `Develop.cmd CheckRPG` | Check simulation, quests, routes, local service, actors and every packed mesh. |
| `Develop.cmd RPG` | Play The Twelfth Loaf in your browser. Press F to walk to the first meeting and E to speak. |
| `Develop.cmd Workshop` | Inspect the cast, stage a performance, compare costumes and export a character recipe. |
| `Develop.cmd Rehearse` | Scrub the [dialogue performance](Constantinople1150/Docs/ChroniclePerformance.md), compare gaze and lip movement, and copy a take. |
| `Develop.cmd Street` | [Rehearse a block or pursuit](Constantinople1150/Docs/ChronicleTable.md#street-rehearsal), record a take and send a collaborator the exact frame. |
| `Develop.cmd Letters` | [Rehearse the letters](Constantinople1150/Docs/ChronicleKnock.md), compare the replies, then trace the cost to each household. |
| `Develop.cmd Courier` | [Tune the lookouts](Constantinople1150/Docs/ChronicleCourier.md#lookout-map), test a route and take the letter through the street in person. |
| `Develop.cmd Loom` | [Repair a band](Constantinople1150/Docs/ChronicleLoom.md), design a repeat and export a textured glTF or dyes for a different game. |
| `Develop.cmd Staff` | [Borrow a staff](Constantinople1150/Docs/ChronicleMeasure.md), play to three touches and use F4 to compare contact, timing and sound. |
| `Develop.cmd Water` | Investigate [The Second Handle](Constantinople1150/Docs/ChronicleWater.md) from the well. F4 opens a [pottery and water study](Constantinople1150/Docs/ChronicleVessels.md) with GLB export. |
| `Develop.cmd WalkData` | [Compare Unreal walks](Constantinople1150/Docs/ChronicleWalk.md) from two local `frames.csv` recordings. Locate a slow frame or abrupt camera change on the route. |
| `Develop.cmd Faces` | [Shape a face](Constantinople1150/Docs/ChronicleFaces.md), test it in motion and export a rigged GLB or an editable cast recipe. |
| `Develop.cmd Basket` | Test the [woven basket](Constantinople1150/Docs/ChronicleBasket.md) in the hand and inspect the construction of the sleeve. |
| `Develop.cmd Story` | Write, validate and rehearse a story draft in a separate save space. |
| `Develop.cmd Grade` | Review light and lens settings at fixed cameras or along the bakery walk. |
| `Develop.cmd Lab` | Open the combat tuning and comparison tool in a local browser. |
| `Develop.cmd Playtest` | Exercise the game in a fresh Chrome profile, including a save and reload. |

## Rebuild sequence

In PowerShell, prefix commands with `.\`. For the first Unreal run, use **Geometry → Import → Play**. The light is right only after a second, forced import. See [Rebuild the district](Constantinople1150/README.md#rebuild-the-district). For subsequent source changes, repeat the affected stages. If an art input or generator changed, regenerate the geometry before importing again. Close active render or editor sessions before rebuilding their content. Check [the project controls](Constantinople1150/Controls.txt) for movement and the inspection routes.

These Windows editor, review and cook commands disable Android File Server for the current launch. A fresh editor can otherwise append a device token to the shared `DefaultEngine.ini`. Keep generated credentials local. Inspect configuration diffs before staging. For a packaged development build, run `Windows\Regia.exe` inside the new labelled folder. Leave the release launcher pointing at the last approved walk.

The browser tools share one local server. Open `Develop.cmd RPG` and leave its console running. Run another command such as `Develop.cmd Staff` or `Develop.cmd Workshop` to open a second tab on the same server. The launcher checks the local game files before reusing the port. If another application or a different checkout occupies the port, choose another with `-Port 11501`. Changing the host, port or browser opens a different collection of saves. Use `-NoOpen` to print the address without opening a tab. Press Ctrl+C in the original console to stop the server. More links are in the [Chronicle guide](Constantinople1150/Chronicle/README.md).

## Tool discovery

Use 64-bit CPython 3.10, a root `.venv`, Git LFS and a C++17 compiler. The automatic clothing test needs g++ or clang++. Use Blender 5.3 for masters. The Unreal project requires **UE 5.9** and a compatible MSVC x64 toolset plus the Windows SDK. [Epic's supported versions](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-development-environment-for-cplusplus-projects-in-unreal-engine) include MSVC 14.50 and SDK 10.0.26100. [Epic's installation guide](https://dev.epicgames.com/documentation/unreal-engine/install-unreal-engine?lang=en-US) describes version selection and the Windows components.

The launcher checks Epic's registry entry, installation list and common directories on fixed drives. Use `-Engine "D:\Epic Games\UE_5.9"` or set `UE_5_9` for a custom location. For Blender use `-Blender "D:\Tools\Blender\blender.exe"` or `BLENDER_EXE`. When present, local tool directories under the ignored `Work/Tools/` take precedence in the project shell. The helper accepts `Git/cmd`, `LLVM/bin`, `FFmpeg/bin`, `pwsh` and `dotnet`. It never installs software or changes a Git remote.

See the [contributor notes](Constantinople1150/Docs/CONTRIBUTING.md) for what to edit, how to share a branch and where to record evidence.
