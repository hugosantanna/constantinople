# Bell Vault save upgrade check

Use two trusted, stamped First Hill Windows packages and a fresh Yard group. Run from the District directory in PowerShell. Set the two package paths below and check their full Git revisions against your build notes. This exercise uses disposable profiles only.

~~~powershell
$older = 'PATH_TO_OLDER_WINDOWS_DIRECTORY'
$newer = 'PATH_TO_NEWER_WINDOWS_DIRECTORY'
$from = (Get-Content -Raw -LiteralPath "$older/RegiaBuild.json" | ConvertFrom-Json).git_commit
$to = (Get-Content -Raw -LiteralPath "$newer/RegiaBuild.json" | ConvertFrom-Json).git_commit
$group = 'BridgeBC'
$walk = @{ FirstHill=$true; LogicOnly=$true; Frames=2160; Group=$group }
.\Tools\Yard.ps1 @walk -Shot TestExpedition -Windows $older
.\Tools\Yard.ps1 @walk -Shot TestExpeditionLoad -Windows $newer
python -B -X utf8 Tools/crypt_receipt.py --group $group --from-commit $from --to-commit $to --json
~~~

The first process banks a boss weapon and spends one iron on the longsword. The second copies both slots and checks the chest after dying on another trip. The receipt checker matches each report to the requested package and checks all four slot records. It prints both Git revisions, shipping SHA-256 values and chest revisions. The two builds must have different commits and shipping binaries. Omitting both commit options keeps the ordinary same-build check.

For a redirected recording directory, set **YardRoot** in the PowerShell hashtable and pass the same directory to **--yard-root**. Keep the original **run.json** and **result.txt** files with both takes. The checker relies on the launcher's recorded executable and report hashes. Use a new group for each upgrade pair.

## Four guardians and a palace defeat

Use this check when the new build includes [Beneath Daphne](DaphnePlaytest.md). It exercises two residents. One clears four floors on the St George route. The other banks a weapon and upgrades the longsword in the older game, then uses the same two slots in the newer game. At home the second resident forges and equips the Staff of rime, takes the western palace route and loses an unbanked satchel. The [progress reader](../District/Tools/crypt_progress.py) checks all six saved records, the deep route and the return after death.

Set `$older`, `$newer`, `$from` and `$to` as above. From **District**, run the following in PowerShell with two fresh group names.

~~~powershell
$yard = Join-Path $PWD 'Checks/Yard'
$deep = 'FourBells'
$carry = 'BellToPalace'
$walk = @{ FirstHill=$true; LogicOnly=$true; Width=1280; Height=720; YardRoot=$yard; ExpeditionAudio=$true }
.\Tools\Yard.ps1 @walk -Group $deep -Shot TestExpedition -Windows $newer -CryptDeep -Frames 3600
.\Tools\Yard.ps1 @walk -Group $carry -Shot TestExpedition -Windows $older -Frames 2160
.\Tools\Yard.ps1 @walk -Group $carry -Shot TestExpeditionLoad -Windows $newer -DaphneSeed 1150 -DaphneCarry -Frames 3600
python -B -X utf8 Tools/crypt_progress.py --yard-root $yard --deep $deep --carry $carry --from-commit $from --to-commit $to --json
~~~

For another older build aimed at the **same new executable**, retain the verified four-floor group and repeat the two carry calls with a fresh group and the matching source revision. The reader checks the exact builds and the fixed first departure. Changing the encounter sequence or the recipe cost requires reviewing the [expected route and deposits](DaphneReview.md#observed-in-the-package). Keep each original result with its two saved slots.
