# Produce a private development game with the explicitly selected player.
# Use the same binaries, map and source checks as the full district.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Engine,
    [Parameter(Mandatory)][string]$Destination,
    [string]$CookFolder
)
$ErrorActionPreference='Stop'
$tools=Split-Path -Parent $PSScriptRoot
$root=Split-Path -Parent $tools
. "$tools/Activity.ps1"
. "$tools/BuildStamp.ps1"
$target=$ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Destination)
$scratch=if($CookFolder){
    $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($CookFolder)
}else{Join-Path $target 'Cooked'}
# The cooker owns everything under its Windows directory. Only grant it
# a new directory away from the staged build and any previous work.
$target=$target.TrimEnd('\','/')
$scratch=$scratch.TrimEnd('\','/')
if((Test-Path -LiteralPath $scratch) -or $target -eq $scratch -or
   $target.StartsWith("$scratch\",[StringComparison]::OrdinalIgnoreCase) -or
   ($CookFolder -and $scratch.StartsWith("$target\",[StringComparison]::OrdinalIgnoreCase))){throw "Choose a fresh cook folder outside the game at $scratch"}
$asset="$root/Content/WaterfrontDev/Resident_1150"
$run="$Engine/Engine/Build/BatchFiles/RunUAT.bat"
if(Test-Path -LiteralPath $target){throw "Choose a new development folder. Already exists at $target"}
foreach($file in $run,"$asset/BP_Waterfront.uasset","$root/Content/OldCity/HagiaSophia.umap",
                  "$root/Binaries/Win64/UnrealEditor-Regia.dll","$root/Binaries/Win64/Regia-Win64-Shipping.exe"){
    if(!(Test-Path -LiteralPath $file -PathType Leaf)){throw "A required build input is missing at $file"}
}
if((Get-DistrictEditorState).Editing -or (Get-Process -Name blender -ErrorAction SilentlyContinue)){
    throw 'Wait for the active editor or render before cooking.'
}
$revision=Get-RegiaPackageRevision $root
if(!$revision){throw 'Start from a clean District revision to stamp this development package.'}
function Test-RegiaWaterfrontObjects {
    foreach($kind in 'layout','sources'){
        & python -B -X utf8 "$tools/check_regia_$kind.py" --project $root --target both
        if($LASTEXITCODE){throw "Regia $kind check failed."}
    }
}
Test-RegiaWaterfrontObjects
$old=$env:UE_LocalDataCachePath
$sdk=$env:UE_SKIP_UBT_SDK_SETUP
$oldDashed=[Environment]::GetEnvironmentVariable('UE-LocalDataCachePath','Process')
Push-Location $root
try {
    [void](New-Item -ItemType Directory -Path $target)
    [void](New-Item -ItemType Directory -Path $scratch)
    # Both prebuilt targets have already validated the SDK. Avoid another
    # UBT discovery run behind unrelated builds on the same workstation.
    $env:UE_SKIP_UBT_SDK_SETUP='1'
    $env:UE_LocalDataCachePath="$root\DerivedDataCache"
    [Environment]::SetEnvironmentVariable('UE-LocalDataCachePath',$env:UE_LocalDataCachePath,'Process')
    $options='-DDC=(InstalledEnginePak,Local) -NoSound -nullrhi -NoZenAutoLaunch -corelimit=4 -DisablePlugins=AndroidFileServer -ini:Engine:[DevOptions.Shaders]:NumUnusedShaderCompilingThreads=10'
    # Runtime class lookup alone cannot pull the player into the cooked build.
    # Select only this version and leave other studies outside the game.
    & $run BuildCookRun "-project=$root\Regia.uproject" -noP4 -utf8output -unattended -installed -nocompileeditor -skipbuildeditor -platform=Win64 -clientconfig=Shipping -skipbuild -cook "-map=/Game/OldCity/HagiaSophia" "-CookDir=$asset" "-CookOutputDir=$scratch\Windows" -stage "-stagingdirectory=$target" -pak -iostore -compressed -NoZenStore -prereqs -nodebuginfo "-AdditionalCookerOptions=$options" *> "$target/Package.log"
    if($LASTEXITCODE){throw "The development cook failed. See $target/Package.log"}
    Test-RegiaWaterfrontObjects
    if(!(Test-Path -LiteralPath "$target/Windows/Regia.exe")){throw 'Missing the game executable.'}
    Write-RegiaBuildStamp $root "$target/Windows" $revision -Level HagiaSophia
    if(!(Test-Path -LiteralPath "$target/Windows/RegiaBuild.json")){throw 'Unstamped package.'}
    foreach($shortcut in 'Play-Waterfront.cmd','Waterfront-Models.cmd','Waterfront-Yard.cmd'){
        Copy-Item -LiteralPath "$PSScriptRoot/$shortcut" -Destination $target
    }
    Write-Output "Waterfront development game at $target, from $revision"
} finally {
    Pop-Location
    $env:UE_LocalDataCachePath=$old
    $env:UE_SKIP_UBT_SDK_SETUP=$sdk
    [Environment]::SetEnvironmentVariable('UE-LocalDataCachePath',$oldDashed,'Process')
}
