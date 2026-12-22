# Ship outside the live source tree on the production workstation.
# Standalone source checkouts keep the distribution next to District.
[CmdletBinding()]
param(
    [string]$Engine='C:\Program Files\Epic Games\UE_5.9',
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Label='DistrictBuild',
    [switch]$SkipEditor,
    [switch]$CheckLayouts,
    [switch]$Offline,
    [switch]$CheckSources,
    [switch]$FirstHill,
    [switch]$WithGalata,
    [switch]$StageDirect,
    [switch]$Waterfront,
    [string]$CampaignRoot,
    [ValidatePattern('^[A-Za-z0-9_-]+\z')][string[]]$CookRoutes=@()
)
$ErrorActionPreference='Stop'
. "$PSScriptRoot/Activity.ps1"
. "$PSScriptRoot/BuildStamp.ps1"
$activity=Get-DistrictEditorState
$project=(Split-Path -Parent $PSScriptRoot)
if($WithGalata -and !$FirstHill){throw 'Use -WithGalata with a private -FirstHill package.'}
if($StageDirect -and (!$FirstHill -or !$Label.StartsWith('DistrictBuildDev',[StringComparison]::OrdinalIgnoreCase))){
    throw 'Direct staging requires a new DistrictBuildDev First Hill label.'
}
if($Waterfront -and !$FirstHill){throw 'Use -Waterfront on a private First Hill development package.'}
if($Waterfront -and !(Test-Path -LiteralPath "$project/Content/WaterfrontDev/Resident_1150/BP_Waterfront.uasset" -PathType Leaf)){
    throw 'Install the Resident_1150 actor before selecting -Waterfront.'
}
function Get-DistrictBuildRoot([string]$ProjectDirectory) {
    $base=Split-Path -Parent $ProjectDirectory
    $layout=Join-Path $base 'LocalBuildPath.txt'
    if(!(Test-Path -LiteralPath $layout -PathType Leaf)){return $base}
    $path=(Get-Content -LiteralPath $layout -Raw).Trim()
    if(!$path -or ![IO.Path]::IsPathRooted($path) -or !(Test-Path -LiteralPath $path -PathType Container)){throw "Check the local build folder in $layout"}
    return (Resolve-Path -LiteralPath $path).Path
}
if($FirstHill){
    . "$PSScriptRoot/HillPackage.ps1"
    if(!$CampaignRoot){$CampaignRoot=Join-Path $project 'Checks/Campaign/Packages'}
    if(!$PSBoundParameters.ContainsKey('Label')){$Label='FirstHillDevelopment'}
    $buildRoot=$ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($CampaignRoot)
}else{
    if($CookRoutes.Count){throw 'CookRoutes applies to -FirstHill packages only.'}
    if($CampaignRoot){throw 'CampaignRoot applies to -FirstHill packages only.'}
    $buildRoot=Get-DistrictBuildRoot $project
}
$dst=Join-Path $buildRoot $Label
if(!$FirstHill -and $buildRoot -ne (Split-Path -Parent $project)){
    $retained=@(Get-ChildItem -LiteralPath $buildRoot -Directory | Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName 'Windows/Regia.exe') })
    if($retained.Count -ge 2){throw 'Two releases are installed. Check the current and fallback versions before retiring the oldest one.'}
}
if((Test-Path -LiteralPath $dst)){throw "Archive path already exists. Choose a fresh Label for this build. $dst"}
if($activity.Editing -or (Get-Process -Name blender -ErrorAction SilentlyContinue)){throw 'Please check the shared job board. A render or edit is active.'}
if(!$Offline -and $activity.Playing){throw 'A game is active. Use the CPU-only option to leave it running.'}
$oldDDC=[Environment]::GetEnvironmentVariable('UE-LocalDataCachePath','Process')
$oldCache=$env:UE_LocalDataCachePath
$stampSource=$project
$initialRevision=Get-RegiaPackageRevision $stampSource
if(!$SkipEditor){ & "$PSScriptRoot/Run.ps1" Build -Engine $Engine }
& python -B -X utf8 "$PSScriptRoot/Longsword/prepare.py" --engine $Engine
if($LASTEXITCODE){throw 'Check the Regia longsword assets before cooking.'}
if($CheckSources){
    # A skipped editor build still supplies the module used by the cook.
    & python -B -X utf8 "$PSScriptRoot/check_regia_sources.py" --project $project --target development
    if($LASTEXITCODE){throw 'Check the Regia editor objects before cooking.'}
}
$map='/Game/OldCity/HagiaSophia'
if($FirstHill){
    $map='/Game/OldCity/FirstHill'
    $privateSource=Join-Path $buildRoot ($Label+'-Cook/District')
    $newCook=!(Test-Path -LiteralPath (Split-Path -Parent $privateSource))
    New-FirstHillPackageSource -Source $project -Destination $privateSource -WithGalata:$WithGalata
    if($WithGalata){$map+='+/Game/OldCity/GalataWalk'}
    $imported=Get-Content -LiteralPath (Join-Path $project 'Checks/Campaign/Imported.json') -Raw | ConvertFrom-Json
    $rooms=$imported.interiors
    foreach($name in ($rooms.PSObject.Properties.Name | Sort-Object)){
        if($name -notmatch '^FH_[A-Za-z0-9_]+$'){throw "Invalid interior $name"}
        $map+="+/Game/OldCity/$name"
    }
    $project=(Resolve-Path -LiteralPath $privateSource).Path
}
Push-Location -LiteralPath $project
try {
    $log="Checks/Package-$Label.log"
    # Both cooks reuse the source project's shader cache. The staging project
    # has its own Content and Saved folders and can be recreated at any time.
    $env:UE_LocalDataCachePath="$stampSource\DerivedDataCache"
    [Environment]::SetEnvironmentVariable('UE-LocalDataCachePath',$env:UE_LocalDataCachePath,'Process')
    $jobs=if($Offline){2}else{4}
    $cookFlags=if($Offline){'-nullrhi -corelimit=4 -ini:Engine:[DevOptions.Shaders]:NumUnusedShaderCompilingThreads=10'}else{'-corelimit=5 -ini:Engine:[DevOptions.Shaders]:NumUnusedShaderCompilingThreads=8'}
    $cookFlags+=' -DisablePlugins=AndroidFileServer'
    # The development actor is loaded by class path and has no hard
    # reference from the level. Keep it out of regular campaign cooks.
    $extraContent=@()
    if($Waterfront){$extraContent+="-CookDir=$project\Content\WaterfrontDev\Resident_1150"}
    $start=Get-Date
    # A second build can claim this engine during the First Hill copy.
    # UAT and UnrealBuildTool hold separate locks. Wait for both, including
    # when another checkout has started a standalone editor build.
    # UAT normally copies the entire staged game into a second archive.
    # On a small drive, let UAT stage the development build into its own
    # fresh destination. The private project and cook receipt stay separate.
    $outputFlags=@('-archive',"-archivedirectory=$dst")
    if($StageDirect){
        if(Test-Path -LiteralPath $dst){throw "Stage destination was claimed during preparation. $dst"}
        $outputFlags=@("-stagingdirectory=$dst")
    }
    & "$Engine/Engine/Build/BatchFiles/RunUAT.bat" BuildCookRun -WaitForUATMutex "-project=$project\Regia.uproject" -noP4 -utf8output -unattended -installed -nocompileeditor -skipbuildeditor -platform=Win64 -clientconfig=Shipping -build -cook "-map=$map" @extraContent -stage -pak -iostore -compressed @outputFlags -NoZenStore -prereqs -nodebuginfo "-UbtArgs=-WaitMutex -MaxParallelActions=$jobs" "-AdditionalCookerOptions=-DDC=(InstalledEnginePak,Local) -NoSound $cookFlags" *> $log
    $code=$LASTEXITCODE
    Get-Content $log -Tail 12
    if($code){throw "Packaging failed. See $log"}
    $exe=Get-Item -LiteralPath "$dst/Windows/Regia.exe"
    $verifyTarget=if($FirstHill){'shipping'}else{'both'}
    if($CheckLayouts){
        if($FirstHill){
            & python -B -X utf8 "$PSScriptRoot/check_regia_layout.py" --project $stampSource --target development
            if($LASTEXITCODE){throw 'Verify the Regia editor layout.'}
        }
        & python -B -X utf8 "$PSScriptRoot/check_regia_layout.py" --project $project --target $verifyTarget
        if($LASTEXITCODE){throw 'Check the linked Regia object layouts before using this archive.'}
    }
    if($CheckSources){
        & python -B -X utf8 "$PSScriptRoot/check_regia_sources.py" --project $project --target $verifyTarget
        if($LASTEXITCODE){throw 'Regia source checks failed. This archive remains unstamped.'}
    }
    if(!$FirstHill -and $Label.StartsWith('DistrictBuildDev',[System.StringComparison]::OrdinalIgnoreCase)){
        Copy-Item -LiteralPath "$PSScriptRoot/ChapterMenu.cmd" -Destination "$dst/Play-Development.cmd"
    }
    if($exe.LastWriteTime -lt $start.AddDays(-30)){Write-Warning "Check launcher date $($exe.LastWriteTime)"}
    Write-RegiaBuildStamp $stampSource "$dst/Windows" $initialRevision -Level ($map.Split('+')[0].Split('/')[-1])
    if($WithGalata){
        $record=Get-Content -LiteralPath "$dst/Windows/RegiaBuild.json" -Raw | ConvertFrom-Json
        if(!$initialRevision -or $record.git_commit -ne $initialRevision -or $record.level -cne 'FirstHill'){
            throw 'No current source receipt for both shores.'
        }
        $bank=Get-Content -LiteralPath "$stampSource/Checks/GalataWalk/Imported.json" -Raw|ConvertFrom-Json
        $details=[ordered]@{schema=1;git_commit=$initialRevision;shipping_sha256=$record.shipping_sha256
            first_hill=$imported.map;galata=$bank.map;galata_scene=$bank.scene;waterfront_player=[bool]$Waterfront}
        [IO.File]::WriteAllText("$dst/Windows/TwoShores.json",($details|ConvertTo-Json),[Text.UTF8Encoding]::new($false))
    }
    if($FirstHill -and ($Label.StartsWith('DistrictBuildDev',[StringComparison]::OrdinalIgnoreCase) -or
        $Label -eq 'FirstHillDevelopment') -and (Test-Path -LiteralPath "$dst/Windows/RegiaBuild.json")){
        Copy-Item -LiteralPath "$PSScriptRoot/FirstHillMenu.cmd" -Destination "$dst/Play-Development.cmd"
        Copy-Item -LiteralPath "$PSScriptRoot/FirstHillMenu.ps1" -Destination "$dst/FirstHillMenu.ps1"
        $stamp=Get-Content -LiteralPath "$dst/Windows/RegiaBuild.json" -Raw -Encoding UTF8 | ConvertFrom-Json
        if($stamp.schema -ne 1 -or $stamp.level -cne 'FirstHill' -or !$initialRevision -or
            $stamp.git_commit -cne $initialRevision){throw 'Expected the current First Hill shipping stamp.'}
        $marker=[ordered]@{schema=1;git_commit=$stamp.git_commit;shipping_sha256=$stamp.shipping_sha256;resident_door=$true}
        $marker.riding=$imported.riding -is [bool] -and $imported.riding
        $marker.first_hill_game=[bool]$marker.riding
        if($marker.first_hill_game){
            Copy-Item -LiteralPath "$PSScriptRoot/Play First Hill.cmd" -Destination $dst
        }
        $marker.close_view=$true
        $marker.expedition=$true
        # The player needs the new interaction and the palace walk in this cook.
        $marker.daphne=(Test-Path -LiteralPath "$project/Source/Regia/DaphneVisit.cpp" -PathType Leaf) -and
            (Test-Path -LiteralPath "$project/Content/Architecture/FH_DaphnePassages.uasset" -PathType Leaf) -and
            (Test-Path -LiteralPath "$project/Content/Architecture/FH_VaultFinds.uasset" -PathType Leaf) -and
            (Test-Path -LiteralPath "$project/Content/Architecture/FH_DaphneGuardians.uasset" -PathType Leaf)
        Copy-Item -LiteralPath "$PSScriptRoot/BellVault.cmd","$PSScriptRoot/BellVault.ps1","$PSScriptRoot/CryptExpedition.cmd" -Destination $dst
        Copy-Item -LiteralPath "$PSScriptRoot/Longsword/Review-Longsword.cmd","$PSScriptRoot/Longsword/Play-Longsword.cmd" -Destination $dst
        [IO.File]::WriteAllText((Join-Path $dst 'BellVault.json'),($marker | ConvertTo-Json),[Text.UTF8Encoding]::new($false))
    }
    $files=Get-ChildItem -LiteralPath "$dst/Windows" -Recurse -File
    Write-Output "$($files.Count) files, $(($files|Measure-Object -Property Length -Sum).Sum) bytes. $((Get-Date)-$start)."
} finally {
    [Environment]::SetEnvironmentVariable('UE-LocalDataCachePath',$oldDDC,'Process')
    $env:UE_LocalDataCachePath=$oldCache
    Pop-Location
}

if($FirstHill -and $newCook -and $initialRevision -and (Test-Path -LiteralPath "$dst/Windows/RegiaBuild.json")){
    . "$PSScriptRoot/CookReceipt.ps1"
    try {Register-RegiaCook -Windows "$dst/Windows" -PrivateSource $privateSource -Routes $CookRoutes}
    catch {Write-Warning "Cook retained for manual review. $_"}
}
