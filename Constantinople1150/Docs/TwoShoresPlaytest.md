# Two Shores playtest · Windows development

Open **Play Constantinople.exe** in `DistrictBuildDevTogetherc3d895f`. The menu shows `c3d895f8`. Keep it beside its Windows folder. The two shores share one game executable. Close the game and reopen the launcher to switch maps. The First Hill story covers the local case. Upper Lykos belongs to the separate full-city campaign. Each launcher entry uses its own development profile.

| Choose | Try |
| --- | --- |
| **Mangana · Start or continue** | Start with the boat arrival. Look around on the way to the bakery. Return to this entry to continue the resident profile. |
| **First Hill** | Walk from the Milion towards Hagia Sophia. Check the scale of the buildings, turning at the arch and the view across the square. |
| **Galata** | Find the saddled bay. Press E to mount, F for the road to the quay and Shift to canter. Press E to get off in an open spot. |
| **Longsword practice** | Fight in the Bell Vault with the Regia grip and close camera. |
| **Model gallery** | Inspect the character from both sides. Drag to orbit, scroll to zoom, use Space to pause and comma or period to step. Use Tab to select a character, M for motions, F for detail, F8 for gear and F1 for the controls. |
| **Bronze Yard** and **Training · Wardrobe** | Try the combat and clothing views. Compare equipment focus and character appearance with the street. |

For the two-handed grip, open **Review-Longsword.cmd** beside the launcher. It selects the heavy attack at frame 110. **Play-Longsword.cmd** starts a practice fight. Select EN or PT-BR before choosing an entry. Mangana uses the `Development/TwoShores/Resident` profile under the game’s local application data.

## What went into the build

- Tested game source `c3d895f897b93ec391632566a15d482a5ce75395` includes main through `b4bc79a`, Galata through `375998a`, the [Mese review](MeseFirstStreet.md) through `b0ef8a3` and the fitted resident through `f2e0361`.
- The [Waterfront resident](../District/Tools/Waterfront/README.md) uses the saved Body03 actor with the fitted movement code. The Body04 study was tested in memory only. Longsword practice and the equipment gallery load the [Regia longsword](../District/Tools/Longsword/Import.md).
- The [Galata approach](../District/Art/Original/Studies/Galata/README.md) uses the five published, approved masters. The route connects woodland, grove, ridge and harbour. It represents a section of the north bank.
- Windows shipping executable SHA-256 `b4c85d17bfe2e909554a32451d84db614b091b1f8ec8905f1f9ccf693d027c28`. The game is a development playtest. No release number was assigned.

## Checks on the package

- The package carries both map digests in `Windows/TwoShores.json`. The editor and Shipping targets passed source and layout checks. The packaged door test counted 45 entrances and 47 leaves and received all 14 inputs. The verified private cook was retired. Keep `CookReceipt.json` with the distribution.
- Verified all seven launch choices in English and Brazilian Portuguese. The packaged launcher checks passed in 30 rendered runs and 14 logic runs. The runs produced 443 verified captures. Galata, the Milion and the resident start reached the final loading step in the game. The menu pictures come from the packaged grove and Milion.
- All 11 connecting walks passed with 906 stops and 9,208 m measured. The palace round trip used one start, visited 173 stops and travelled 2,064.92 m without an airborne interval. All 64 additional First Hill routes passed, including day and dusk walks, the shore, the quay and the eastern gardens.
- Six Galata walks covered 771 stops. Both the 684 m and 1,362 m rides reached the quay. The resident arrived by boat and rode home. Reopening the same temporary profile began at the stable without repeating the boat journey.
- The installed sword passed grip checks. The running gallery reported `SM_Rosette_Regia`, `M_Rosette` and three detail levels. By frame 105 the first two hits had dealt 110 damage. A separate check recorded a 35-damage longsword hit at frame 141. Blender replayed 1,701 fitted poses from the packaged street run. The tunic, purse and hand clearance tests passed.
- In both languages the campaign reached the local verdict. The pause, controls, gallery, equipment and practice screens were exercised in the renderer. Tested the Daphne routes with seeds 1150 and 1151, including a retreat and two save reloads in logic checks. The Portuguese Hippodrome ride reached the finish using controller input.
- These are scripted checks with isolated profiles. We reviewed selected screenshots. The beard and hair look lighter under strong direct light. The full-body camera can crop the raised blade. Use the mouse wheel to pull back or F8 to see the weapon. Free play and input feel still need player feedback. Changing banks requires reopening the launcher.

## Recheck the same configuration

Use a clean private checkout with Git LFS and the district Python environment. Allow enough disk space for a separate cook. The launcher uses two distinct views rendered by the packaged game.

Use PowerShell 7 in `Constantinople1150/District`. Set `$engine` to the Unreal 5.9 installation, `$root` to an existing private output directory, `$label` to a fresh `DistrictBuildDevTogether...` name and `$atelier` to an absolute scratch copy of [Atelier](../District/Art/Original/Studies/Galata/Atelier). Run `../Rebuild.ps1 -GeometryOnly -CheckCloth` and `./Tools/Run.ps1 Build -Engine $engine -CheckSources -WaitForBatchEditor` first.

Export the five masters in the scratch copy. Use Blender 5.3 from the command line with `blender -b --factory-startup --disable-autoexec <master> -t 2 --python-exit-code 21 -P <script>`. Keep the masters unchanged. Paths in the last column start in each master folder.

| Folder under Atelier | Master | Preparation and exporter |
| --- | --- | --- |
| Woodland/Review/model/v1 | Woodland_Coppice_Master.blend | `runtime/tools/export.py` |
| FigGrove/model/v2 | SpringLane_Farm_v2.blend | Run `Source/textures.py`, create `Logs`, then run `ground.composite` from `Source` on the absolute `Textures` directory. Export with `runtime/export_runtime.py`. |
| Harbour/Review/model/v2 | Galata_Harbour_v2.blend | Call `make` from `src/textures.py` on the local `textures` directory, then use `runtime/Source/export.py`. |
| Prospect/model/v2 | GoldenHorn_v2.blend | `Source/runtime.py` |
| Rise/model/v2 | GalataRise_Planting_v2.blend | In `textures`, supply matching image files from the packed Woodland master and the FigGrove textures. Generate the remaining maps with `src/textures.py`. Create `runtime/Scene` and `runtime/Textures`. Run `runtime/src/export.py` with `-- <absolute path to District/Art/Scene>`. |

Stage the exports and install the two maps. The published check reads [Approved.json](../District/Art/Original/Studies/Galata/Atelier/Approved.json) and verifies each source digest. Keep the scratch copy available while importing.

```powershell
python -B -X utf8 Tools/galata_stage.py $atelier --published --check-ground
python -B -X utf8 Tools/galata_route.py
python -B -X utf8 Tools/galata_ride_check.py
./Tools/Run.ps1 Import -Engine $engine -GalataWalk -WaitForBatchEditor -CheckSources
./Tools/Run.ps1 Import -Engine $engine -FirstHill -WaitForBatchEditor -CheckSources
python -B -X utf8 Tools/first_hill_links.py
```

Check the [resident installation](../District/Tools/Waterfront/README.md#install-a-local-player) and the [Regia sword](../District/Tools/Longsword/Import.md#using-the-regia-project) before cooking. A fresh checkout needs both installed. From the repository root, recheck the team branches with `Develop.cmd Sync -Worktrees`. Return to `Constantinople1150/District` for packaging. Use a fresh label and stop if a command fails.

```powershell
python -B -X utf8 Tools/Longsword/check_game_grip.py --installed
./Tools/Package.ps1 -Engine $engine -SkipEditor -Offline -StageDirect -CheckLayouts -CheckSources `
    -FirstHill -Waterfront -WithGalata -CampaignRoot $root -Label $label -CookRoutes CheckDoors
$package = Join-Path $root $label
$windows = Join-Path $package Windows
$batch = 'Pair' + (Get-Date -Format yyyyMMddHHmmss)
./Tools/PackagedTest.ps1 -Folder $windows -Route GalataGroveViews -GalataWalk -Direct -Mute -Label "${batch}North"
./Tools/PackagedTest.ps1 -Folder $windows -Route MilionEntry -RouteFolder Tools -Direct -Mute -Label "${batch}Hill"
./Tools/TwoShores.ps1 -Package $package -ProofFolder "$pwd/Checks/${batch}Menu" `
    -Galata "Checks/${batch}North/Saved/DistrictReview/GalataGroveViews/Coppice0D.png" `
    -Milion "Checks/${batch}Hill/Saved/DistrictReview/MilionEntry/Milion.png"
./Tools/JointWalk.ps1 -Windows $windows -Suite FirstHillLinks -Group "${batch}Links"
./Tools/JointWalk.ps1 -Windows $windows -Suite FirstHill -Group "${batch}District"
```
