# First Hill palace startup

`palace-startup` is a Windows companion to the private palace development walks. It can draw before Regia creates a viewport. The packaged menu, native HUD, saves and game inputs are unchanged.

The six stages follow startup, the engine, First Hill, buildings, the street population and preparation of the first view. A solid segment marks a stage passed. The moving highlight identifies the current stage. Elapsed time runs independently.

* The card closes at the end of engine initialization. Builds which suppress the timing messages fall back to the first visitor log line. Later texture streaming, level changes and gameplay cannot reopen the card.
* **×** dismisses the card. It never terminates the child process. A missing session log dismisses the card after 20 seconds. A stalled startup with an attached log has a ten-minute cutoff.
* A unique `-PalaceLoad` value on each command line keeps an earlier session's log from reporting a false start. The helper reads only that profile's normal `Saved/Logs/Regia.log`. The lock blocks duplicate launches while the helper is visible.

## Packaged First Hill visits

After verifying a package, use `-Install -Package <path-to-Windows>` for the four shortcuts in `UpperPalace/Play East Gardens`. The visitor wears the standard game outfit. Separate `game-` profiles and `-NoYardSave` keep the resident save out of these visits. Keep the editor walks available for private portrait tests.

The packaged game has no ordinary editor log. A unique ticket enables a 34-byte record in the temporary profile's `Saved/PalaceStart.txt`. It records game module startup, the First Hill request, world initialization, actor initialization, map load and the engine's end-of-startup signal. The last event closes the card and detaches all listeners. The initial four named entry checks in `PackagedTest.ps1` require the matching final record. No later streaming, travel or visit can restart the card.

## Install or review on Windows

Use PowerShell at the repository root. The existing local `UpperPalace/Play` shortcuts must launch the First Hill editor game with separate `editor-Descent`, `editor-Tribunal` and `editor-Sanctuary` profiles. The script verifies the target and exact profile before saving the originals. Review the shortcuts first on a new workstation.

```powershell
$palace = 'Work/Campaign94/UpperPalace'
$script = './Constantinople1150/District/Tools/PalaceLoading/Install.ps1'
& $script -UpperPalace $palace -Install
```

For a build that supports `-PalaceVisit`, add `-EastGardens` to install the four direct development walks under `UpperPalace/Walk East Gardens`. They use separate editor profiles with `-NoYardSave`. The four entries are Gardens, Tribunal, Daphne and Boukoleon. Each starts on the pavement through the normal floor and pedestrian clearance check. No bookmark is needed. When a private `Saved/TrialPortrait.ini` is installed in the project, the direct walks also select the local visitor. The original three bookmarks and their profiles stay separate and still use F9.

The script uses the Windows .NET Framework compiler. It runs the offline checks before installing the links. To prepare and check without replacing shortcuts, omit `-Install`. Optional `-CompletedLog` and `-CancelledLog` accept a normal and an interrupted First Hill session. Replays insert the launch token into local temporary copies of the recorded command lines. No game starts. The paint checks use existing palace gallery images when available and fall back to the dark panel when absent.

The generated helper, local settings, review images and direct launch shortcuts stay under `UpperPalace/Loading`. Open `Loading/Originals` to bypass the card. To revert, restore those three shortcuts to `Play`. No game files need to change.

## Evidence

The offline checks covered the development trace from 21 December 2026, cancellation during preload, stale logs, split writes, cache hits, missing logs, in-game texture activity, seven destinations and English and Brazilian Portuguese layouts. The successful trace ended the card at line 4440, before the first visitor event at 4606. The static review under `Loading/Check` uses example stage and elapsed values. It is an offline rendering of the helper.

Live Windows checks remain open. Verify the card appears before the first frame, stays behind other apps on Alt-Tab, leaves keyboard focus in the game, permits a real F9 jump at each destination and dismisses without closing the game. Startup speed with the helper remains unmeasured.
