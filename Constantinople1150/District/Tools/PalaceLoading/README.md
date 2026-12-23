# First Hill palace startup

`palace-startup` is a Windows companion to the private palace development walks. It can draw before Regia creates a viewport. The packaged menu, native HUD, saves and game inputs are unchanged.

The six stages follow startup, the engine, First Hill, buildings, the street population and preparation of the first view. A solid segment marks a stage passed. The moving highlight identifies the current stage. Elapsed time runs independently.

* The editor card normally closes at the end of engine initialization. Editor builds which suppress timing messages fall back to the first visitor log line. Packaged visits allow a brief initial view check. Later texture streaming, level changes and gameplay cannot reopen the card.
* **×** dismisses the card. Closing it leaves the child process running. The helper requests a position above the game only when that game has foreground focus. It uses non-activating window changes and drops behind other applications on Alt-Tab.
* A unique `-PalaceLoad` value on each editor command line keeps an earlier session's log from reporting a false start. The helper reads only that profile's normal `Saved/Logs/Regia.log`. The lock blocks duplicate launches while the helper is visible.
* A missing launch signal dismisses the card after 20 seconds. Once attached, both modes have a ten-minute limit from launch. The editor keeps that limit even after logging map load.

## Packaged First Hill visits

After verifying a package, use `-Install -Package <path-to-Windows>` for the four shortcuts in `UpperPalace/Play Palace Complex`. The visitor wears the standard game outfit. Separate `game-` profiles and `-NoYardSave` keep the resident save out of these visits. Keep the editor walks available for private portrait tests.

The packaged game has no ordinary editor log. A unique `-PalaceBoot` ticket enables a 34-byte record in the temporary profile's `Saved/PalaceStart.txt`. It records game module startup, the First Hill request, world initialization, actor initialization, map load and the first view handoff. Stage 6 dismisses the card on the next poll. If the final write is missed, the card dismisses five seconds after observing the first valid stage 5 for this launch. Repeated, partial or missing records cannot extend the deadline. The helper never waits on the game thread. This fallback dismisses the card only. The four named entry checks in `PackagedTest.ps1` still require the matching final record.

On the four interactive visits the game runs normally while the helper observes the first view. Input releases the card without consuming the event. Otherwise it waits for 68 draws, at least 750 ms and 350 ms without a 2 MiB change in streaming allocation. The observer releases on world change or after 2.75 seconds at the next frame boundary. This is an estimate. Some detail can still appear later. The helper only raises itself above the enabled, unowned game window.

Headless checks skip the observer. For a timed offscreen entry with `-LiveTiming`, compare the matching ticket in `Saved/PalaceView.txt` and `Saved/PalaceStart.txt`. The former gives the release reason, number of draws, elapsed seconds and seconds since the last substantial allocation change.

## Install or review on Windows

Use PowerShell at the repository root. The existing local `UpperPalace/Play` shortcuts must launch the First Hill editor game with separate `editor-Descent`, `editor-Tribunal` and `editor-Sanctuary` profiles. The script verifies the target and exact profile before saving the originals. Review the shortcuts first on a new workstation.

```powershell
$palace = 'Work/Campaign94/UpperPalace'
$script = './Constantinople1150/District/Tools/PalaceLoading/Install.ps1'
& $script -UpperPalace $palace -Install
```

For a build that supports `-PalaceVisit`, add `-PalaceComplex` to install the four direct development walks under `UpperPalace/Walk Palace Complex`. They use separate editor profiles with `-NoYardSave`. The four entries are Gardens, Tribunal, Daphne and Boukoleon. Each starts on the pavement through the normal floor and pedestrian clearance check. No bookmark is needed. When a private `Saved/TrialPortrait.ini` is installed in the project, the direct walks also select the local visitor. The original three bookmarks and their profiles stay separate and still use F9.

The previous `-EastGardens` switch remains an alias for `-PalaceComplex`. The route keys and save profiles stay the same.

Both direct folders point to the same helper. `Walk Palace Complex` uses a single route argument. `Play Palace Complex` adds the quoted absolute path to the package's `Windows` directory containing `RegiaBuild.json`. For example, `Court` launches the editor walk and `Court "C:\Builds\First Hill\Windows"` launches the packaged walk.

| Shortcut | Route argument | Arrival |
| --- | --- | --- |
| 1 - Palace Complex | `Gardens` | Gardens |
| 2 - Great Palace | `Court` | Tribunal |
| 3 - Daphne ruins | `OldWing` | Daphne |
| 4 - Boukoleon harbour | `Boukoleon` | Boukoleon |

The script uses the Windows .NET Framework compiler. It runs the offline checks before installing the links. To prepare and check without replacing shortcuts, omit `-Install`. Optional `-CompletedLog` and `-CancelledLog` accept a normal and an interrupted First Hill session. Replays insert the launch token into local temporary copies of the recorded command lines. No game starts. The paint checks use existing palace gallery images when available and fall back to the dark panel when absent.

The generated helper, local settings, review images and original bookmarks stay under `UpperPalace/Loading`. Open `Loading/Originals` to bypass the card. To revert, restore those three shortcuts to `Play`. No game files need to change.

## Evidence

The offline checks covered the development trace from 21 December 2026, cancellation during preload, stale logs, split writes, cache hits, missing logs, in-game texture activity, seven destinations and English and Brazilian Portuguese layouts. The successful trace ended the card at line 4440, before the first visitor event at 4606. The static review under `Loading/Check` uses example stage and elapsed values. It is an offline rendering of the helper.

Offline checks also cover window ordering decisions and flags, the editor watchdog, incomplete and repeated tickets, a missing final ticket and all four packaged command lines when a package path is supplied.

Live Windows checks remain open. Verify the card appears before the first frame, stays behind other apps on Alt-Tab, leaves keyboard focus in the game and dismisses without closing the game. Verify F9 for the three original bookmarks and direct arrival for both sets of four walks. Startup speed with the helper remains unmeasured.
