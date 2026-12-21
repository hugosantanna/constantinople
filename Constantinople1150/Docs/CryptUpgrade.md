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
