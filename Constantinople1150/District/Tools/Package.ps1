# Ship an isolated build of the current level. Each unique build has a new
# destination. Keep the previous family release and all QA packages intact.
[CmdletBinding()]
param(
    [string]$Engine='C:\Program Files\Epic Games\UE_5.9',
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Label='DistrictBuild',
    [switch]$SkipEditor,
    [switch]$Offline
)
$ErrorActionPreference='Stop'
. "$PSScriptRoot/Activity.ps1"
$activity=Get-DistrictEditorState
$project=(Split-Path -Parent $PSScriptRoot)
$dst=Join-Path (Split-Path -Parent $project) $Label
if((Test-Path -LiteralPath $dst)){throw "Archive path already exists. Choose a fresh Label for this build. $dst"}
if($activity.Editing -or (Get-Process -Name blender -ErrorAction SilentlyContinue)){throw 'Please check the shared job board. A render or edit is active.'}
if(!$Offline -and $activity.Playing){throw 'A game is active. Use the CPU-only option to leave it running.'}
Push-Location -LiteralPath $project
try {
    $log="Checks/Package-$Label.log"
    if(!$SkipEditor){ & "$PSScriptRoot/Run.ps1" Build -Engine $Engine }
    $env:UE_LocalDataCachePath="$project\DerivedDataCache"
    $jobs=if($Offline){2}else{4}
    $cookFlags=if($Offline){'-nullrhi -corelimit=4 -ini:Engine:[DevOptions.Shaders]:NumUnusedShaderCompilingThreads=10'}else{'-corelimit=5 -ini:Engine:[DevOptions.Shaders]:NumUnusedShaderCompilingThreads=8'}
    $start=Get-Date
    & "$Engine/Engine/Build/BatchFiles/RunUAT.bat" BuildCookRun "-project=$project\Regia.uproject" -noP4 -utf8output -unattended -installed -nocompileeditor -skipbuildeditor -platform=Win64 -clientconfig=Shipping -build -cook -map=/Game/OldCity/HagiaSophia -stage -pak -iostore -compressed -archive "-archivedirectory=$dst" -NoZenStore -prereqs -nodebuginfo "-UbtArgs=-MaxParallelActions=$jobs" "-AdditionalCookerOptions=-DDC=(InstalledEnginePak,Local) -NoSound $cookFlags" *> $log
    $code=$LASTEXITCODE
    Get-Content $log -Tail 12
    if($code){throw "Packaging failed. See $log"}
    $exe=Get-Item -LiteralPath "$dst/Windows/Regia.exe"
    if($exe.LastWriteTime -lt $start.AddDays(-30)){Write-Warning "Check launcher date $($exe.LastWriteTime)"}
    $files=Get-ChildItem -LiteralPath "$dst/Windows" -Recurse -File
    Write-Output "$($files.Count) files, $(($files|Measure-Object -Property Length -Sum).Sum) bytes. $((Get-Date)-$start)."
} finally {
    Pop-Location
}
