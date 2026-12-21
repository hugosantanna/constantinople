# First Hill palace startup

`palace-startup` is a Windows companion to the three private palace development shortcuts. It can draw before Regia creates a viewport. The packaged menu, native HUD, saves and game inputs are unchanged.

The card follows game startup, engine initialization, First Hill, DistrictMode, population and the first view. A solid segment marks a stage passed. The moving highlight only identifies the current stage. Elapsed time runs independently. The game can accept input while texture work continues.

* When `DistrictMode.cpp` reports `REGIA visitor at`, the card shrinks to a five-second **F9** reminder. F9 still uses the existing bookmark on foot with the map closed.
* The smaller strip counts texture jobs started. It retires after seven seconds without more jobs or after three minutes of play. The log gives no total or completion time for background work.
* **×** dismisses the card. It never terminates the child process. An exit before the visitor tick closes the card without showing Ready. A missing log cannot hold the window open beyond ten minutes.
* A unique `-PalaceLoad` value on each command line keeps an earlier session's log from reporting a false start. The helper reads only that profile's normal `Saved/Logs/Regia.log`. The lock blocks duplicate launches while the helper is visible.

## Install or review on Windows

Use PowerShell at the repository root. The existing local `UpperPalace/Play` shortcuts must launch the First Hill editor game with separate `editor-Descent`, `editor-Tribunal` and `editor-Sanctuary` profiles. The script verifies the target and exact profile before saving the originals. Review the shortcuts first on a new workstation.

```powershell
$palace = 'Work/Campaign94/UpperPalace'
$script = './Constantinople1150/District/Tools/PalaceLoading/Install.ps1'
& $script -UpperPalace $palace -Install
```

The script uses the Windows .NET Framework compiler. It runs the offline checks before installing the links. To prepare and check without replacing shortcuts, omit `-Install`. Optional `-CompletedLog` and `-CancelledLog` accept a normal and an interrupted First Hill session. Replays insert the launch token into local temporary copies of the recorded command lines. No game starts. The paint checks use existing palace gallery images when available and fall back to the dark panel when absent.

The generated helper, local settings, review images and direct launch shortcuts stay under `UpperPalace/Loading`. Open `Loading/Originals` to bypass the card. To revert, restore those three shortcuts to `Play`. No game files need to change.

## Evidence

The offline checks covered the development trace from 21 December 2026 with 711 texture requests, a cancellation during preload, stale logs, split writes, cache hits, missing logs, a late texture job, three destinations and English and Brazilian Portuguese layouts. The static review under `Loading/Check` uses example stage and elapsed values. It is an offline rendering of the helper.

Live Windows checks remain open. Verify the card appears before the first frame, stays behind other apps on Alt-Tab, leaves keyboard focus in the game, permits a real F9 jump at each destination and dismisses without closing the game. Startup speed with the helper remains unmeasured.
