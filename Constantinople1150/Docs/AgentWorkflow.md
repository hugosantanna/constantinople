# A small, repeatable change to Regia

Work on the Unreal project in [District](../District/Regia.uproject). Start with [the owner's rules](../../AGENTS.md), [the city milestone](../../PROJECT_SCOPE.md#current-phase-and-stopping-point) and [local contributor notes](../AGENTS.md). Chapter I has a [playable route](BellBelow.md) and a [case ledger](TheBlueKnot.md). Chronicle is a separate Three.js experiment.

For UI work, [the interface guide](../Interface/README.md) covers screen IDs, alternative designs, native capture and the offline reviewer. Run `.\Develop.cmd Interface -Json` to check the catalogue without starting the engine. Use `.\Develop.cmd Interface` to review locally available captures. An [implementation book](../Interface/README.md#give-an-agent-the-implementation) can be scoped to a screen or an area.

## One writer per checkout

Run these commands from the repository root. Choose your own short branch name and a new directory. If you are extending a feature still outside main, agree on its published starting commit with the other person.

```powershell
git status --short --branch
.\Develop.cmd Sync -Worktrees
git worktree add -b codex/my-change ..\regia-my-change origin/main
```

Use the new directory from now on. A linked checkout can use the main checkout’s installed Python and command-line tools. Each checkout owns its source, generated content, cache, builds and temporary profiles. A fresh worktree still needs the [local Unreal preparation](../README.md) before an editor build. A tested package can be inspected directly.

Give each contributor a small assignment. Record the branch, starting revision, files and scene under edit, accepted interaction, review frame and known uncertainty. Agree on a single editor for each shared file. In particular coordinate shared C++ headers, menu dispatch, controls, the district generator, source manifest and layout data. Keep personal correspondence out of the repository.

```powershell
.\Develop.cmd Sync -Worktrees -Offline -Json
.\Develop.cmd AgentCheck -Json
.\Develop.cmd CheckStoryText
```

The offline comparison uses the last fetched remote heads. It includes local tracked, staged and untracked edits and compares shared files on disk. An index-only version may differ. A matching path and identical bytes still warrant a conversation before editing. The same street can be changed from two different files. Fetch again at handoff and before pushes, recordings, packaging or integration.

## Pick the least expensive useful proof

| Change | First check | What remains |
| --- | --- | --- |
| Dialogue and quest text | `Develop.cmd CheckStoryText` and `python -B -X utf8 Constantinople1150/District/Tools/street_textcheck.py --transcript` | Play both conversations, leave without accepting, switch language and return. |
| Build and tooling | `Develop.cmd AgentCheck` | Read the list of suites and skips. These are offline fixtures and source checks. |
| Procedural expeditions | `Develop.cmd AgentCheck` runs the crypt balance, save, guardian and palace receipt fixtures | [Repeat the paired combat trials](CryptExpedition.md#measure-a-balance-change), then [walk the packaged palace routes](DaphnePlaytest.md#verify-a-development-build) with disposable residents. |
| World placement | Look up the row and generating recipe, then run the relevant geometry check | Revisit the approach and the obstruction in Unreal. |
| Combat, pause and progress | Run the package suite below | Inspect HUD, cursor interaction, animations, inventory focus, audio and the two endings on rendered runs. |
| Shared C++ types | Compile Editor and Shipping after the final header edit | Run `python -B -X utf8 Constantinople1150/District/Tools/check_regia_layout.py --target both`. Verify the actual archived executable too. |

From a source-only checkout with Python 3.11 or later use `python -B -X utf8 Constantinople1150/District/Tools/agent_check.py --json`. It requires no Unreal installation or site packages. Missing PowerShell is an explicit skip. A failed suite includes a relative command and a next step. Rerun it alone for the full diagnostic. Keep text in the actual game sources and source data. The dialogue transcript, built guide images, world index and review outputs are derived views.

## Verify incremental builds

Copying a C++ source from another worktree can preserve a modification time older than the previous object. A successful incremental link can then run yesterday's behaviour. Keep the checkout stable during a build. Prefer applying a reviewed Git change. Check the compiler records before diagnosing a difference between the source and the package.

```powershell
python -B -X utf8 Constantinople1150/District/Tools/check_regia_sources.py --target both
python -B -X utf8 Constantinople1150/District/Tools/check_regia_layout.py --target both
```

On Win64 with MSVC and embedded SHA-256 source records, add `-CheckSources` to `Run.ps1 -Task Build` to check the editor. On `Package.ps1`, combine `-CheckSources -CheckLayouts` to check the editor before cooking and both targets before stamping. This includes `-SkipEditor`. A stale source lists its affected objects. Recompile the affected translation units in this checkout, then run the checks again. Exit code 2 means the evidence is missing or unsupported. Keep a failed package separate and use a new development label for the next attempt.

The [reader](../District/Tools/check_regia_sources.py) compares compiler-recorded module files, including inline files and shared headers. Its evidence excludes engine sources, compiler options, generated headers and cooked art. Layout checks address shared C++ types separately. Finish with the actual packaged route.

## Rehearse a development package

Point `$windows` at the folder with the package's Regia.exe. Change the review name on each invocation.

```powershell
$windows = (Resolve-Path '.\Constantinople1150\DistrictBuildDevExample\Windows').Path
.\Develop.cmd CheckYard -Windows $windows -Name Quick01
.\Develop.cmd CheckChapter -Windows $windows -Name Story01 -Json
```

CheckChapter runs the native evaluation, pause, valley clock, chapter and two continuous campaigns serially. English opens the journal. Portuguese follows the marked witness without opening the journal. Each run has its own temporary profile. These checks use a null renderer. For hands-on and offscreen tests follow [Testing in Unreal](BellBelow.md#testing-in-unreal). Avoid taking the renderer while another person is playing.

[Yard.ps1](../District/Tools/Yard.ps1) records `District/Checks/Yard/<group>/<shot>/run.json` after preflight. It records the renderer, input choices, duration, binary and result digests, checked image count and the first failing step. A crash or interruption can leave a pending record. A rejected preflight can leave no record. A passed receipt covers only its listed tests. Inspect result.txt and the images themselves. The adjacent Regia.log and arguments.txt can contain local paths. Keep them local.

Package.ps1 emits Windows/RegiaBuild.json only when the same Git revision has a clean District tree and source manifest before and after packaging. A verified stamp matches the inner shipping executable to its recorded SHA-256. It does not certify ignored art, the cook, or the provenance of a copied stamp. The runner's own checkout is recorded separately. Never infer the source revision of a copied build from the branch you happen to be on.

## Retire the First Hill cook after a packaged check

A clean First Hill package with a fresh label records a pending CookReceipt.json beside Windows. Package.ps1 fingerprints its private staging project and binds it to the stamped shipping executable. By default the first successful PackagedTest.ps1 or PackagedRide.ps1 run releases that staging space. For a release that needs several checks, name them at packaging time.

~~~powershell
$tools = '.\Constantinople1150\District\Tools'
$base = Join-Path $PWD 'Work\Packages'
& "$tools\Package.ps1" -FirstHill -CampaignRoot $base -Label Hill01 -CookRoutes CheckDoors,RideHome
$windows = Join-Path $base 'Hill01\Windows'
& "$tools\PackagedTest.ps1" -Folder $windows -Route CheckDoors -GroundOnly -Mute -Label Hill01Doors
& "$tools\PackagedRide.ps1" -Folder $windows -Route RideHome -Label Hill01Ride
~~~

Only Hill01-Cook is eligible. Windows, the shared shader cache, source project, saves and other releases stay in place. The receipt keeps the revision, shipping and cook digests, file count, logical bytes and successful route result hashes. It covers only the named checks. An unstamped package, a failed check, a changed tree or a link needs review. Leave older unregistered cooks alone until reviewed. Never reuse a failed label.

Run District/Tools/CookReceiptTest.ps1 to check this behavior with tiny temporary files, without Unreal.

## Inspect the scene without changing it

Run in `Constantinople1150/District` after a world bake. Supply `--world` for another bake. The tool reports its digest, so comparisons can use the same input.

```powershell
python -B -X utf8 Tools/scene_lookup.py --near-cm -17301 15356 --radius-m 3 --limit 4 --json
python -B -X utf8 Tools/scene_lookup.py --mesh TimberPier --limit 4
```

[Scene lookup](../District/Tools/scene_lookup.py) follows the installer's actor grouping. Distances use mesh bounds. Treat a source reference as a lead. Change the generating recipe, then regenerate and verify the installed result.

For an already running, trusted Regia editor with its experimental [Unreal MCP server](https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor) available, select actors and run the following from District.

```powershell
python -B -X utf8 Tools/editor_selection.py
python -B -X utf8 Tools/editor_selection.py | python -B -X utf8 Tools/scene_lookup.py --selection - --json
```

The [client](../District/Tools/editor_selection.py) targets loopback, verifies the project and optionally pins `--pid`. It only reads the selected actors resource. An internal path may not identify the label, mesh or exact instance. Fall back to a known actor label, mesh key or position. Epic's experimental server can expose additional tools without authentication. Keep it local to a trusted editor session. This project does not start the server or run arbitrary tool calls. Offline tests use fixtures and do not attest to a live connection.

## Hand off a checkpoint

Use the same short record in a branch summary or test note. Include the exact tested commit, package and binary digest, main and collaborator tips, control path, locale, viewport, evidence location, observed failures and any remaining manual checks. Review the staged files, refresh the source manifest for changed external inputs and push the coherent checkpoint to your own branch. Compare again before merging. Keep development output and saves out of version control.
