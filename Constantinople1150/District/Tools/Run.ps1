[CmdletBinding()]
param(
    [ValidateSet('Build','Import','Review','Bake','All')][string]$Task='Review',
    [string]$Route='Bay',
    [string]$Engine='C:\Program Files\Epic Games\UE_5.9',
    [int]$Width=1440,
    [int]$Height=810,
    [int]$Fps=24,
    [string]$Reuse='',
    [switch]$FirstHill,
    [switch]$GalataWalk,
    [switch]$ForceMeshes,
    [switch]$ForceSurfaces,
    [switch]$LiveTiming,
    [switch]$StudyPeople,
    [switch]$SimpleCrowd,[switch]$StreamPortraits,
    [ValidateRange(0,600)][int]$PortraitDelayFrames=0,
    [switch]$CheckCrowd,
    [switch]$RefreshResidents,
    [switch]$Cap,
    [switch]$ShowUI,
    [switch]$ShowMap,
    [switch]$ShowHelp,[switch]$ShowSources,
    [switch]$ShowOptions,
    [switch]$GroundOnly,
    [switch]$QuietView,
    [switch]$CaptureMix,
    [switch]$Portuguese,
    [switch]$WaitForBatchEditor,
    [switch]$CheckSources
)
$ErrorActionPreference='Stop'
if($GalataWalk -and ($FirstHill -or $Task -in 'Bake','All')){throw 'Use GalataWalk with a separate Import or Review on the full city bake.'}
. "$PSScriptRoot/Activity.ps1"
$root=Split-Path -Parent $PSScriptRoot
$project=Join-Path $root 'Regia.uproject'
$editor=Join-Path $Engine 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$env:UE_LocalDataCachePath="$root\DerivedDataCache"
$env:REGIA_REIMPORT_MESHES=if($ForceMeshes){'1'}else{'0'}
$env:REGIA_REIMPORT_SURFACES=if($ForceSurfaces){'1'}else{'0'}
$priorHill=$env:REGIA_FIRST_HILL
$priorGalataWalk=$env:REGIA_GALATA_WALK
$env:REGIA_GALATA_WALK=if($GalataWalk){'1'}else{'0'}
$env:REGIA_FIRST_HILL=if($FirstHill){'1'}else{'0'}
$level=if($FirstHill){'/Game/OldCity/FirstHill'}else{'/Game/OldCity/HagiaSophia'}
if($GalataWalk){$level='/Game/OldCity/GalataWalk'}
$env:REGIA_REUSE=$Reuse
$env:REGIA_RESIDENTS=if($RefreshResidents){'1'}else{'0'}
$env:OPENBLAS_NUM_THREADS='1'
$flags=@('-unattended','-DDC=(InstalledEnginePak,Local)',"-LocalDataCachePath=$root\DerivedDataCache",'-NoZenAutoLaunch',"-ShaderWorkingDir=$root\Intermediate\Shaders",'-NoSplash','-NoP4','-NoLiveCoding','-NoAssetRegistryCache','-nopause','-stdout','-FullStdOutLogOutput','-corelimit=6','-ini:Engine:[DevOptions.Shaders]:NumUnusedShaderCompilingThreads=7')
# A fresh Windows editor would otherwise append a per-install Android file
# server token to tracked DefaultEngine.ini when this module starts.
$flags+='-DisablePlugins=AndroidFileServer'
function Assert-DistrictReady {
    if(Get-Process -Name blender,UnrealEditor,UnrealEditor-Cmd,Regia,Regia-Win64-Shipping -ErrorAction SilentlyContinue){throw 'A Blender or Unreal session is running. Check the shared project notice board.'}
}
function Assert-DistrictSourcesFree {
    # Building source and importing with -nullrhi do not use the renderer
    # or touch the standalone archives. Keep the editor exclusive.
    while((Get-DistrictEditorState).Editing){
        # A different worktree can start an import during the campaign bake.
        # Wait only for commandlets, then repeat the normal exclusion check.
        if(!$WaitForBatchEditor){throw 'An editor already has the sources open.'}
        $batch=@(Get-Process -Name UnrealEditor-Cmd -ErrorAction SilentlyContinue)
        if(!$batch.Count){
            if((Get-DistrictEditorState).Editing){throw 'An editor already has the sources open.'}
            return
        }
        Write-Host "Waiting for Unreal commandlet $($batch.Id -join ', ') before $Task."
        Wait-Process -InputObject $batch -ErrorAction SilentlyContinue
    }
}
function Confirm-DistrictExit([string]$LogName) {
    if($LASTEXITCODE -ne 0){
        Get-Content -LiteralPath $LogName -Tail 12
        throw "District job failed. Read $LogName."
    }
}
Push-Location -LiteralPath $root
try {
    # The log directory is ignored by Git and may be absent on a first build.
    New-Item -ItemType Directory -Path 'Checks' -Force | Out-Null
    if($Task -in 'Build','All'){
        Assert-DistrictSourcesFree
        $parallel=if((Get-DistrictEditorState).Playing -or (Get-Process -Name blender -ErrorAction SilentlyContinue)){2}else{4}
        & "$Engine\Engine\Build\BatchFiles\Build.bat" RegiaEditor Win64 Development "-Project=$project" -WaitMutex -NoHotReloadFromIDE "-MaxParallelActions=$parallel" *> Checks/Compile.log
        Confirm-DistrictExit 'Checks/Compile.log'
        Get-Content Checks/Compile.log -Tail 8
    }
    if($CheckSources){
        & python -B -X utf8 "$PSScriptRoot/check_regia_sources.py" --project $root --target development
        if($LASTEXITCODE){throw 'Check the Regia editor objects before continuing.'}
    }
    if($Task -in 'Bake','All'){
        python -X utf8 Tools/world.py
        if($LASTEXITCODE -ne 0){throw 'Geometry generation failed.'}
        python -X utf8 Tools/guide.py
        if($LASTEXITCODE -ne 0){throw 'Guide generation failed.'}
    }
    if($FirstHill -and $Task -in 'Bake','Import','All'){
        python -B -X utf8 Tools/campaign.py
        if($LASTEXITCODE -ne 0){throw 'First Hill export failed.'}
    }
    if($Task -in 'Import','All'){
        Assert-DistrictSourcesFree
        if($GalataWalk){
            python -B -X utf8 Tools/galata_walk.py
            if($LASTEXITCODE){throw 'Galata approach survey failed.'}
        }
        & python -B -X utf8 "$PSScriptRoot/Longsword/prepare.py" --engine $Engine
        if($LASTEXITCODE){throw 'Check the Regia longsword import before installing the district.'}
        & $editor $project "-ExecutePythonScript=$root\Tools\install.py" @flags -nullrhi -NoSound *> Checks/Import.log
        Confirm-DistrictExit 'Checks/Import.log'
        if(!(Select-String -Path Checks/Import.log -Pattern 'REGIA level saved' -Quiet)){throw 'Level failed to save.'}
        Get-Content Checks/Import.log -Tail 10
    }
    if($Task -in 'Review','All'){
        if($QuietView){
            Assert-DistrictSourcesFree
            if(Get-Process -Name blender,Regia-Win64-Shipping -ErrorAction SilentlyContinue){throw 'Reschedule stills while the Windows game or Blender is in use.'}
            if($GroundOnly -or $CaptureMix -or $LiveTiming -or $Cap -or $Width -gt 1440 -or $Height -gt 810){throw 'Use QuietView only for silent stills up to 1440 by 810.'}
            $gpu=(nvidia-smi --id=0 --query-gpu=memory.free,utilization.gpu --format=csv,noheader,nounits).Split(',')
            if($LASTEXITCODE -or [int]$gpu[0] -lt 7200 -or [int]$gpu[1] -gt 90){throw 'Too little spare graphics capacity for stills.'}
        }elseif($GroundOnly){
            if($ShowUI -or $ShowMap -or $ShowHelp -or $ShowSources -or $ShowOptions -or $LiveTiming){throw 'Ground only mode has no render output or graphics timings.'}
            Assert-DistrictSourcesFree
        } else { Assert-DistrictReady }
        $dest=Join-Path $root 'Saved\DistrictReview'
        if($Route -notmatch '^[a-zA-Z0-9_-]+$'){throw 'Expected a route name.'}
        $mounted=$GalataWalk -and $Route -in 'GalataHorse','GalataSteer','GalataWoods'
        $visit=@("-RegiaTest=$Route")
        if($mounted){
            if($QuietView -or $LiveTiming){throw 'Mounted checks require the fixed clock.'}
            # Run in live input mode. RideCheck injects the same keys as a player.
            $visit=@('-RideCheck','-GalataWalk')
            if($Route -eq 'GalataSteer'){$visit+='-RideSteer'}
            else{$visit+='-RideFast'}
            if($Route -eq 'GalataWoods'){$visit+=@('-GalataWoods','-RidePad')}
            if(!$GroundOnly){$visit+='-RidePhotos'}
        }elseif(!(Test-Path -LiteralPath "$dest\$Route.json")){throw 'Generate the inspection route first.'}
        $timing=if($LiveTiming){@('-novsync','-ProfileWalk')}else{@('-UseFixedTimeStep',"-fps=$Fps")}
        if($QuietView){
            $points=Get-Content -Raw -LiteralPath "$dest\$Route.json"|ConvertFrom-Json
            foreach($pose in $points.stops){if(!$pose[7]){throw 'Use QuietView only for stationary cameras.'}}
            $timing=@('-QuietView','-ini:Engine:[/Script/Engine.Engine]:bUseFixedFrameRate=True','-ini:Engine:[/Script/Engine.Engine]:FixedFrameRate=7.5')
            $flags=@($flags|Where-Object {$_ -ne '-corelimit=6'})+@('-corelimit=4')
        }
        if($StudyPeople){$timing+='-StudyPeople'}
        if($SimpleCrowd){$timing+='-SimpleCrowd'}
        if($StreamPortraits){$timing+='-StreamPortraits'}
        if($PortraitDelayFrames){$timing+="-PortraitDelayFrames=$PortraitDelayFrames"}
        if($GalataWalk){$timing+=@('-DistrictWalk','-NoYardSave')}
        else {$timing+=@(Get-DistrictEntryOptions -Route $Route)}
        if($CheckCrowd){$timing+='-CheckCrowd'}
        if($Cap){$timing+='-RegiaCap'}
        if($ShowUI -or $ShowMap -or $ShowHelp -or $ShowSources -or $ShowOptions){$timing+='-PreviewUI'}
        if($ShowOptions){$timing+='-PreviewOptions'}
        if($ShowMap){$timing+='-PreviewMap'}
        if($ShowHelp){$timing+='-PreviewHelp'}
        if($ShowSources){$timing+='-PreviewSources'}
        if($Portuguese){$timing+='-PT'}
        if($GroundOnly){$timing+='-nullrhi'}
        if($CaptureMix){$timing+=@('-ForceSound','-DeterministicAudio','-ReviewMix','-ini:Engine:[Audio]:UnfocusedVolumeMultiplier=1.0')}
        else {$timing+='-NoSound'}
        $ts=Get-Date
        & $editor $project $level -game @visit -windowed "-ResX=$Width" "-ResY=$Height" @timing -RenderOffscreen -NoAsyncShaderCompile "-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False" @flags *> "Checks/$Route.log"
        Confirm-DistrictExit "Checks/$Route.log"
        $result=Get-Item -LiteralPath "$dest\$Route\result.txt"
        if($result.LastWriteTime -lt $ts){throw 'No result written in this run.'}
        Get-Content -LiteralPath $result
        if(!(Select-String -LiteralPath $result -Pattern 'passed=1' -Quiet)){throw 'Walkthrough failed.'}
        if(Select-String -LiteralPath $result -Pattern '^portraitGaps=[1-9]' -Quiet){throw 'Fitted face lost its render proxy.'}
    }
} finally {
    $env:REGIA_FIRST_HILL=$priorHill
    $env:REGIA_GALATA_WALK=$priorGalataWalk
    Pop-Location
}
