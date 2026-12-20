# The environment changes below last only for this process. Use Develop.cmd Shell
# for a prompt, or dot-source this file with Shell from an existing terminal.
[CmdletBinding()]
param(
    [Parameter(Position=0)]
    [ValidateSet('Menu','Shell','Doctor','Access','Sync','AgentCheck','CheckStoryText','CheckChapter','Interface','Verify','City','Study','Geometry','Master',
                 'Import','Editor','Play','Yard','Hunt','Crossing','Vault','VaultBalance','Arrival','Chapter','Gallery','CheckYard','CheckVault','Balance','HuntBalance','Strikes','Film','Compile','Review','Build','Package','Code','Lab','PrepareRPG','CheckRPG',
                  'RPG','Workshop','Story','Grade','Rehearse','Street','Basket','Playtest','Courier','Letters','Loom','Staff','WalkData','Faces','Water')]
    [string]$Action='Menu',
    [string]$Engine=$env:UE_5_9,
    [string]$Blender=$env:BLENDER_EXE,
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Area='Bread',
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Name,
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Before,
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Label=('DistrictBuildDev'+(Get-Date -Format yyyyMMddHHmmss)),
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Route='BreadTrade',
    [ValidateRange(1024,65535)][int]$Port=11500,
    [switch]$NoOpen,
    [ValidateSet('district','first-hill')][string]$Map='district',
    [switch]$Json,
    [switch]$Worktrees,
    [switch]$Offline,
    [ValidateSet('Duel','Combat','Review','Armory','Hunt','HuntFour','Crossing','Landfall')][string]$Cut='Duel',
    [ValidateSet('Player','Ringside','Contact')][string]$View='Player',
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$FromTake,
    [string]$Windows,
    [ValidateSet('Passage','Solo','Pack')][string]$VaultMode='Passage',
    [ValidateSet('0','4','8')][string]$VaultDelay='0',
    [switch]$FromHome,
    [switch]$FromPier,
    [switch]$RideTrial,
    [switch]$CloseView,
    [ValidateSet('sword','axe','longsword','mace','staff','spear','bow','longbow','crossbow','emberblade','froststaff')]
    [string]$VaultWeapon='sword',
    [switch]$Portuguese,
    [switch]$Record,
    [switch]$KeepCast,
    [switch]$CheckCloth,
    [switch]$GroundOnly
)
$ErrorActionPreference='Stop'
$repo=$PSScriptRoot
$project=Join-Path $repo 'Constantinople1150'
$district=Join-Path $project 'District'
$chronicle=Join-Path $project 'Chronicle'
$work=Join-Path $repo 'Work'
$env:PYTHONUTF8='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='2'
$env:PYTHONUNBUFFERED='1'
$env:PIP_CACHE_DIR=Join-Path $work 'pip-cache'
$env:npm_config_cache=Join-Path $work 'npm-cache'
$env:DOTNET_CLI_HOME=Join-Path $work 'dotnet-home'
$env:NUGET_PACKAGES=Join-Path $work 'nuget'
$env:TEMP=[IO.Directory]::CreateDirectory((Join-Path $work 'Temp')).FullName
$env:TMP=$env:TEMP
${env:UE-LocalDataCachePath}="$district\DerivedDataCache"
if (Test-Path -LiteralPath "$work\Tools\dotnet\dotnet.exe") { $env:DOTNET_ROOT="$work\Tools\dotnet" }
$localPaths=@("$repo\.venv\Scripts","$work\Tools\Git\cmd","$work\Tools\LLVM\bin",
              "$work\Tools\FFmpeg\bin","$work\Tools\dotnet","$work\Tools\pwsh")
# Linked worktrees share installed tools only. Caches, captures, source, profiles
# and project files stay local to the worktree that requested the command.
$toolRoot=$repo
if((Test-Path -LiteralPath "$repo\.git" -PathType Leaf) -and (Get-Command git -ErrorAction SilentlyContinue)){
    $common=git -C $repo rev-parse --git-common-dir
    if(!$LASTEXITCODE -and $common -and (Split-Path -Leaf $common) -eq '.git'){
        if(![IO.Path]::IsPathRooted($common)){$common=Join-Path $repo $common}
        $primary=Split-Path -Parent ([IO.Path]::GetFullPath($common))
        if(Test-Path -LiteralPath "$primary\Constantinople1150\District\Regia.uproject"){
            $toolRoot=$primary
            $localPaths+=@("$primary\.venv\Scripts","$primary\Work\Tools\Git\cmd","$primary\Work\Tools\LLVM\bin",
                "$primary\Work\Tools\FFmpeg\bin","$primary\Work\Tools\dotnet","$primary\Work\Tools\pwsh")
        }
    }
}
$venvPython=Join-Path $repo '.venv\Scripts\python.exe'
if(!(Test-Path -LiteralPath $venvPython)){$venvPython=Join-Path $toolRoot '.venv\Scripts\python.exe'}
$env:Path=(@($localPaths | Where-Object { (Test-Path -LiteralPath $_) -and $_ -notin ($env:Path -split ';') }) + @($env:Path)) -join ';'
$env:UE_LocalDataCachePath="$district\DerivedDataCache"
[Environment]::SetEnvironmentVariable('UE-LocalDataCachePath',$env:UE_LocalDataCachePath,'Process')

function Find-RegiaEngine {
    $roots=@($Engine)
    if (!$Engine) {
        $registry=Get-ItemProperty -LiteralPath 'HKLM:\Software\EpicGames\Unreal Engine\5.9' -ErrorAction SilentlyContinue
        $roots+=@($registry.InstalledDirectory)
        $list=Join-Path $env:ProgramData 'Epic\UnrealEngineLauncher\LauncherInstalled.dat'
        if (Test-Path -LiteralPath $list) {
            $items=(Get-Content -LiteralPath $list -Raw | ConvertFrom-Json).InstallationList
            $roots+=@($items | Where-Object { $_.AppName -eq 'UE_5.9' } | ForEach-Object InstallLocation)
        }
        foreach ($drive in [IO.DriveInfo]::GetDrives()) {
            if ($drive.DriveType -ne 'Fixed' -or !$drive.IsReady) { continue }
            $roots+=@((Join-Path $drive.Name 'Epic Games\UE_5.9'),(Join-Path $drive.Name 'Epic\UE_5.9'),
                      (Join-Path $drive.Name 'UE_5.9'))
        }
        $roots+=@(Join-Path $env:ProgramFiles 'Epic Games\UE_5.9')
    }
    foreach ($folder in $roots) {
        if (!$folder -or !(Test-Path -LiteralPath "$folder\Engine\Build\Build.version" -ErrorAction SilentlyContinue)) { continue }
        $v=Get-Content -Raw -LiteralPath "$folder\Engine\Build\Build.version" | ConvertFrom-Json
        if ($v.MajorVersion -eq 5 -and $v.MinorVersion -eq 9 -and
            (Test-Path -LiteralPath "$folder\Engine\Binaries\Win64\UnrealEditor.exe") -and
            (Test-Path -LiteralPath "$folder\Engine\Binaries\Win64\UnrealEditor-Cmd.exe") -and
            (Test-Path -LiteralPath "$folder\Engine\Build\BatchFiles\Build.bat")) { return $folder }
    }
}
function Find-RegiaBlender {
    if ($Blender) { if (Test-Path -LiteralPath $Blender -PathType Leaf) { return $Blender }; return }
    $cmd=Get-Command blender.exe -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    $files=Get-ChildItem -Path "$env:ProgramFiles\Blender Foundation\Blender 5.*\blender.exe",
        "$env:LOCALAPPDATA\Programs\Blender\blender-5.*\blender.exe" -ErrorAction SilentlyContinue
    return $files | Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
}
function Invoke-RegiaCommand {
    param([string]$Program,[string[]]$Arguments)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program exited with status $LASTEXITCODE." }
}
function Invoke-RegiaPython {
    param([string[]]$Arguments)
    $exe=$venvPython
    if (!(Test-Path -LiteralPath $exe)) { throw 'Create the .venv at the repository root. See Constantinople1150/README.md.' }
    Invoke-RegiaCommand $exe (@('-X','utf8')+$Arguments)
}
function Invoke-RegiaUtility {
    param([string[]]$Arguments)
    if(Test-Path -LiteralPath $venvPython){$exe=$venvPython}
    else{
        $exe=Get-Command python.exe -CommandType Application -ErrorAction SilentlyContinue |
            Where-Object {$_.Source -notlike '*\Microsoft\WindowsApps\*'} | Select-Object -First 1 -ExpandProperty Source
        if(!$exe){throw 'Use Python 3.11+ on PATH or in the project .venv for the offline tools.'}
    }
    Invoke-RegiaCommand $exe (@('-B','-X','utf8')+$Arguments)
}
function Invoke-ChronicleNode {
    param([string[]]$Arguments)
    Push-Location -LiteralPath $chronicle
    try { Invoke-RegiaCommand 'node.exe' $Arguments }
    finally { Pop-Location }
}
function Start-Chronicle {
    param([string]$Page)
    if ($Page -in 'game','workshop','grade','rehearse','street','basket','courier','staff','faces') {
        $needed=@("$chronicle\node_modules\three\build\three.module.js",
                  "$chronicle\node_modules\meshoptimizer\meshopt_decoder.mjs",
                  "$work\Characters\manifest.json")
        if ($Page -notin 'workshop','basket','faces') { $needed+="$work\Chronicle\District\district.json.gz" }
        foreach ($file in $needed) {
            if (!(Test-Path -LiteralPath $file -PathType Leaf)) {
                throw "Missing $file. Run Develop.cmd PrepareRPG first."
            }
        }
    }
    $argsList=@("$chronicle\serve.py",'--port',"$Port",'--page',$Page)
    if (!$NoOpen) { $argsList+='--open' }
    Invoke-RegiaPython $argsList
}
function Show-RegiaTools {
    foreach ($tool in 'git.exe','gh.exe','python.exe','g++.exe','clang++.exe','cl.exe',
                          'node.exe','npm.cmd','ffmpeg.exe','ffprobe.exe','code.cmd') {
        $cmd=Get-Command $tool -ErrorAction SilentlyContinue
        if ($cmd) { Write-Host ('{0,-19}{1}' -f $tool,$cmd.Source) }
    }
    if (Get-Command git.exe -ErrorAction SilentlyContinue) {
        git --version
        git lfs version
        git status --short --branch --untracked-files=no
    }
    if (Test-Path -LiteralPath $venvPython) {
        Invoke-RegiaPython @('-c',"import sys; print('Environment',sys.version.split()[0],sys.prefix)")
    } else { Write-Warning 'Missing .venv at the repository root.' }
    $vs=Join-Path ([Environment]::GetFolderPath('ProgramFilesX86')) 'Microsoft Visual Studio\Installer\vswhere.exe'
    if (Test-Path -LiteralPath $vs) {
        $versions=& $vs -products '*' -version '[17.14,)' -property installationPath
        foreach ($root in $versions) {
            Get-ChildItem -Path "$root\VC\Tools\MSVC\*\bin\Hostx64\x64\cl.exe" -ErrorAction SilentlyContinue |
                ForEach-Object { Write-Host "MSVC x64           $($_.FullName)" }
        }
    }
    Get-ChildItem -Path "$([Environment]::GetFolderPath('ProgramFilesX86'))\Windows Kits\10\Include\10.0.*\um\Windows.h" -ErrorAction SilentlyContinue |
        Where-Object { [version]$_.Directory.Parent.Name -ge [version]'10.0.22621.0' } |
        ForEach-Object { Write-Host "Windows SDK        $($_.Directory.Parent.Name)" }
    if ($editorRoot) { Write-Host "Unreal Engine 5.9  $editorRoot" }
    else { Write-Warning 'UE 5.9 not found. Supply -Engine or set UE_5_9 to the engine root.' }
    if ($artist) { Write-Host "Blender            $artist" }
    if (Test-Path -LiteralPath "$district\Art\Scene\world.json") { Write-Host 'District geometry found. Use Verify to check sources.' }
    if (Test-Path -LiteralPath "$district\Content\OldCity\HagiaSophia.umap") { Write-Host 'Imported Unreal map found.' }
    if (Test-Path -LiteralPath "$work\Chronicle\District\district.json.gz") { Write-Host 'Chronicle district cache found.' }
    if (Test-Path -LiteralPath "$work\Characters\manifest.json") { Write-Host 'Chronicle actors found.' }
}
Set-Location -LiteralPath $repo
$editorRoot=Find-RegiaEngine
$artist=Find-RegiaBlender
if ($artist) {
    $artistFolder=Split-Path -Parent $artist
    if ($artistFolder -notin ($env:Path -split ';')) { $env:Path="$artistFolder;$env:Path" }
}
if ($Action -eq 'Menu') {
    Write-Host 'Constantinople 1150  |  Development' -ForegroundColor Yellow
    Write-Host '1  Aerial city       2  Check sources     3  Open VS Code'
    Write-Host '4  Bake district     5  Build and import  6  Play in Unreal'
    Write-Host '7  Unreal Editor     8  Blender master    9  Tool locations'
    Write-Host 'R  Bronze Yard       C  Check duels       P  Compile C++' -ForegroundColor Cyan
    Write-Host 'S  Compare branches  A  GitHub access     D  Duel results'
    Write-Host 'F  Record a duel     W  Weapon timings from TestGear'
    Write-Host 'H  Hunt              B in town opens the yard. Use J for the journal or F7 in the yard to study combat.'
    Write-Host 'G  The Last Crossing   Spar with both guardians or switch to a single fight with C.'
    Write-Host 'K  The Bell Vault      First Hill combat prototype. F2 adjusts combat for this visit.'
    Write-Host 'L  Land at Mangana and choose a character    V  Study all 44 equipment models'
    Write-Host 'T  Preview The Bell Below in the Upper Lykos Valley without changing your save.'
    Write-Host '   See DEVELOPMENT.md for the separate Chronicle prototype.'
    $menu=@{ '1'='City'; '2'='Verify'; '3'='Code'; '4'='Geometry'; '5'='Import'; 'L'='Arrival'; 'T'='Chapter'; 'V'='Gallery'; 'K'='Vault';
             '6'='Play'; '7'='Editor'; '8'='Master'; '9'='Doctor';
             'P'='Compile'; 'C'='CheckYard'; 'R'='Yard'; 'H'='Hunt'; 'G'='Crossing'; 'S'='Sync'; 'A'='Access'; 'D'='Balance'; 'F'='Film'; 'W'='Strikes' }
    $selected=Read-Host 'Choose an option, or press Enter to close'
    if (!$menu.ContainsKey($selected)) { return }
    $Action=$menu[$selected]
    $interactive=$true
}
$packagedCheck=$Action -eq 'CheckYard' -and $Windows
if (!$packagedCheck -and $Action -in 'Import','Editor','Play','Yard','Hunt','Crossing','Arrival','Chapter','Gallery','CheckYard','CheckVault','Compile','Review','Build','Package' -and !$editorRoot) {
    throw 'Install UE 5.9 in Epic Games Launcher or pass -Engine with a complete UE 5.9 directory.'
}
$requiredMap=if($Action -eq 'CheckYard' -and $Map -eq 'first-hill'){'FirstHill'}else{'HagiaSophia'}
if (!$packagedCheck -and $Action -in 'Play','Yard','Hunt','Crossing','Arrival','Chapter','Gallery','CheckYard','Editor','Review' -and !(Test-Path -LiteralPath "$district\Content\OldCity\$requiredMap.umap")) {
    throw 'The map has not been imported. Run Develop.cmd Geometry, then Develop.cmd Import.'
}
switch ($Action) {
    'Shell' { Write-Host 'Project environment loaded. Run .\Develop.ps1 Doctor for paths.' }
    'Doctor' { Show-RegiaTools }
    { $_ -in 'Sync','AgentCheck','CheckStoryText' } {
        $scriptNames=@{Sync='team_sync';AgentCheck='agent_check';CheckStoryText='street_textcheck'}
        $options=@("$district\Tools\$($scriptNames[$Action]).py")
        if($Json){$options+='--json'}
        if($Action -eq 'Sync' -and $Worktrees){$options+='--worktrees'}
        if($Action -eq 'Sync' -and $Offline){$options+='--offline'}
        Invoke-RegiaUtility $options
    }
    'CheckChapter' {
        if(!$Windows){throw 'Pass -Windows pointing to a development package.'}
        $suite=@{Windows=$Windows;Json=$Json}
        if($Name){$suite.Group=$Name}
        & "$district\Tools\CheckChapter.ps1" @suite
    }
    'Interface' {
        $options=@("$project\Interface\atlas.py")
        if($Json){$options+=@('check','--json')}
        else{
            $options+=@('build','--source')
            if($Map -eq 'first-hill'){$options+=@('--edition','HillReview')}
            if(!$NoOpen){$options+='--open'}
        }
        $options+=@('--map',$Map.ToLowerInvariant())
        Invoke-RegiaUtility $options
    }
    'Access' {
        Invoke-RegiaCommand 'gh' @('api','user','--jq','.login')
        Invoke-RegiaCommand 'gh' @('repo','view','--json','nameWithOwner,viewerPermission,defaultBranchRef')
        Invoke-RegiaCommand 'git' @('ls-remote','origin','HEAD')
    }
    'Verify' {
        Invoke-RegiaCommand 'git' @('lfs','fsck')
        Invoke-RegiaPython @('-m','pip','check')
        Invoke-RegiaPython @("$project\verify.py")
    }
    'City' { Start-Process -FilePath "$project\Open City.html" }
    'Study' {
        Invoke-RegiaPython @("$project\City\Source\assemble.py",'--all')
        Invoke-RegiaPython @("$project\City\Source\render.py",'overview','imperial','gate')
    }
    'Geometry' { & "$project\Rebuild.ps1" -GeometryOnly -CheckCloth:$CheckCloth }
    'PrepareRPG' {
        if (!(Get-Command node.exe -ErrorAction SilentlyContinue) -or
            [int](& node.exe -p 'parseInt(process.versions.node)') -lt 20) {
            throw 'Install Node.js 20 or newer, including npm.'
        }
        if (!(Test-Path -LiteralPath "$district\Checks\MapAll.npz") -or
            !(Test-Path -LiteralPath "$district\Art\Scene\world.json")) {
            & "$project\Rebuild.ps1" -GeometryOnly -CheckCloth:$CheckCloth
        }
        Invoke-RegiaPython @("$project\verify.py",'--scene')
        $lock=(Get-FileHash -LiteralPath "$chronicle\package-lock.json").Hash
        $stamp="$chronicle\node_modules\.chronicle-lock"
        if (!(Test-Path -LiteralPath $stamp) -or (Get-Content -Raw -LiteralPath $stamp).Trim() -ne $lock -or
            !(Test-Path -LiteralPath "$chronicle\node_modules\three\build\three.module.js") -or
            !(Test-Path -LiteralPath "$chronicle\node_modules\meshoptimizer\meshopt_decoder.mjs")) {
            Push-Location -LiteralPath $chronicle
            try {
                Invoke-RegiaCommand 'npm.cmd' @('ci','--ignore-scripts','--no-audit','--no-fund')
                Set-Content -LiteralPath $stamp -Value $lock -Encoding Ascii
            } finally { Pop-Location }
        }
        $prepare=@("$chronicle\Tools\prepare.py")
        if ($KeepCast) { $prepare+='--skip-cast' }
        Invoke-RegiaPython $prepare
    }
    'CheckRPG' {
        Invoke-ChronicleNode @('--test')
        Invoke-RegiaPython @('-m','unittest','discover','-s',"$chronicle\Tests")
        Invoke-RegiaPython @("$chronicle\Characters\check.py")
        Invoke-RegiaPython @("$chronicle\Characters\check_skylight.py")
        Invoke-ChronicleNode @('Tools/check_reading.mjs')
        Invoke-ChronicleNode @('Tools/check_pack.mjs')
    }
    'Lab' { Start-Chronicle 'systems' }
    'Story' { Start-Chronicle 'story' }
    'Grade' { Start-Chronicle 'grade' }
    'Rehearse' { Start-Chronicle 'rehearse' }
    'Street' { Start-Chronicle 'street' }
    'Courier' { Start-Chronicle 'courier' }
    'Letters' { Start-Chronicle 'letters' }
    'Loom' { Start-Chronicle 'loom' }
    'Staff' { Start-Chronicle 'staff' }
    'Water' { Start-Chronicle 'water' }
    'WalkData' { Start-Chronicle 'walk' }
    'Basket' { Start-Chronicle 'basket' }
    'Workshop' { Start-Chronicle 'workshop' }
    'Faces' { Start-Chronicle 'faces' }
    'RPG' { Start-Chronicle 'game' }
    'Playtest' { Invoke-RegiaPython @("$chronicle\Tools\playtest.py") }
    'Build' { & "$project\Rebuild.ps1" -Engine $editorRoot -CheckCloth:$CheckCloth }
    'Package' { & "$project\Rebuild.ps1" -Engine $editorRoot -Package -Label $Label -CheckCloth:$CheckCloth }
    'Import' {
        Invoke-RegiaPython @("$project\verify.py",'--scene')
        & "$district\Tools\Run.ps1" Build -Engine $editorRoot
        & "$district\Tools\Run.ps1" Import -Engine $editorRoot
        & "$district\Tools\Run.ps1" Review -Engine $editorRoot -Route BreadTrade -GroundOnly -CheckCrowd
    }
    'Review' { & "$district\Tools\Run.ps1" Review -Engine $editorRoot -Route $Route -GroundOnly:$GroundOnly -CheckCrowd }
    'Compile' { & "$district\Tools\Run.ps1" Build -Engine $editorRoot }
    'CheckVault' {
        if ($Windows) { throw 'Use CheckYard -Windows for packaged combat. CheckVault builds the editor module.' }
        if (!$Name) { $Name='Vault'+(Get-Date -Format yyyyMMddHHmmss) }
        & "$district\Tools\CheckVault.ps1" -Engine $editorRoot -Name $Name
    }
    'CheckYard' {
        $review=@{Shot='Check';FirstHill=($Map -eq 'first-hill')}
        if($Windows){$review.Windows=$Windows}else{$review.Engine=$editorRoot}
        if ($Name) { $review.Group=$Name }
        & "$district\Tools\Yard.ps1" @review
    }
    'Vault' {
        if(($FromHome -and ($FromPier -or $RideTrial)) -or ($FromPier -and $RideTrial)){throw 'Choose one starting point.'}
        $language=if($Portuguese){'PT'}else{'EN'}
        $privateProfiles=Join-Path $work 'VaultProfiles'
        if($Windows){
            $start=@{FromHome=$FromHome;FromPier=$FromPier;RideTrial=$RideTrial;CloseView=$CloseView}
            & "$district\Tools\BellVault.ps1" -Windows $Windows -Mode $VaultMode -Weapon $VaultWeapon -Language $language -Profiles $privateProfiles @start -DryRun:$NoOpen
        }else{
            if(!$editorRoot){throw 'Supply -Windows for a First Hill development package or -Engine for UE 5.9.'}
            if(!(Test-Path -LiteralPath "$district\Content\OldCity\FirstHill.umap")){
                throw 'Import First Hill with District\Tools\Run.ps1 Import -FirstHill, or use -Windows with a Bell Vault package.'
            }
            $userDir=Join-Path $privateProfiles ('Run-'+[guid]::NewGuid().ToString('N'))
            $entry=if($FromPier){'-RideHome'}elseif($RideTrial){'-RideTrial'}elseif($FromHome){'-ManganaHome'}else{'-BellVault'}
            $flags=@(('"{0}\Regia.uproject"' -f $district),'/Game/OldCity/FirstHill','-game','-NoP4','-NoSplash','-NoLiveCoding',
                '-DisablePlugins=AndroidFileServer','-NoZenAutoLaunch','-DDC=(InstalledEnginePak,Local)',
                ('"-LocalDataCachePath={0}\DerivedDataCache"' -f $district),('-UserDir="'+$userDir+'"'),
                $entry,"-VaultMode=$VaultMode","-VaultWeapon=$VaultWeapon",'-NoYardSave','-DistrictWalk',
                "-$language",'-windowed','-ResX=1600','-ResY=900')
            if($CloseView){$flags+='-VaultCloseView'}
            if($NoOpen){Write-Output ($flags -join ' ')}
            else{
                New-Item -ItemType Directory -Path $userDir -ErrorAction Stop|Out-Null
                Start-Process -FilePath "$editorRoot\Engine\Binaries\Win64\UnrealEditor.exe" -ArgumentList $flags
            }
        }
    }
    { $_ -in 'Balance','HuntBalance','VaultBalance','Strikes' } {
        if ($Action -eq 'Strikes' -and $Record) {
            if (!$Name) { $Name='Strikes'+(Get-Date -Format yyyyMMddHHmmss) }
            $capture=@{Group=$Name;Shot='TestGear';Frames=660;Step=10}
            if ($Windows) { $capture.Windows=$Windows }
            elseif ($editorRoot) { $capture.Engine=$editorRoot }
            else { throw 'Supply -Windows for a package or -Engine for the imported UE 5.9 map.' }
            & "$district\Tools\Yard.ps1" @capture
        } elseif ($Windows) {
            throw 'Use Strikes -Record -Windows for a fresh exercise or -Name to read one.'
        }
        $report=@{Balance='yard_balance.py'; HuntBalance='yard_hunt_balance.py'; VaultBalance='vault_balance.py'; Strikes='yard_strikes.py'}[$Action]
        $params=@("$district\Tools\$report")
        if($Action -eq 'VaultBalance'){
            if($Json){$params+='--json'}
            $params+="--delay=$VaultDelay"
        }
        if ($Name) { $params+="--group=$Name" }
        if ($Before) { $params+="--before=$Before" }
        Invoke-RegiaPython $params
    }
    'Film' {
        if ($FromTake -and $Windows) { throw 'Use -Windows to capture or -FromTake to edit an existing recording.' }
        if ($View -ne 'Player' -and ($FromTake -or $Cut -in 'Review','Landfall')) {
            throw 'Camera position is chosen during a new recording. The annotated review uses the normal player view.'
        }
        if (!$Name) { $Name=$Cut+(Get-Date -Format yyyyMMddHHmmss) }
        $out=Join-Path $work "Film\Takes\$Name"
        if (Test-Path -LiteralPath $out) { throw "Choose a new -Name. The export folder already exists at $out" }
        $group=if ($FromTake) { $FromTake } else { $Name }
        $movie=Join-Path $out "Constantinople-1150-$Cut.mp4"
        $tools=Join-Path $district 'Tools'
        $plan=[ordered]@{Duel=1} # The rehearsal sets the full frame count.
        $edit=@("$tools\yard_duel.py")
        $lang=if ($Portuguese) { 'pt' } else { 'en' }
        if ($Cut -eq 'Combat') {
            $plan=[ordered]@{Guard=210;Fitting=150;Bow=180;Spell=240;TestAI=210;Result=140}
            $edit=@("$tools\yard_reel_combat.py","--work=$out\Edit","--lang=$lang")
        } elseif ($Cut -eq 'Review') {
            $edit=@("$tools\yard_duel_review.py")
        } elseif ($Cut -eq 'Armory') {
            $plan=[ordered]@{TestGear=660}
            $edit=@("$tools\yard_armory.py","--lang=$lang")
        } elseif ($Cut -eq 'Landfall') {
            $plan=[ordered]@{Landfall=1140}
            $edit=@("$tools\yard_landfall_film.py")
        } elseif ($Cut -eq 'Crossing') {
            if (!$FromTake) {
                if ($PSBoundParameters.ContainsKey('View') -and $View -ne 'Ringside') {
                    throw 'The guardian film requires a Ringside master. See Docs/HuntFilm.md for matching alternate recordings.'
                }
                $View='Ringside'
            }
            $plan=[ordered]@{Keeper=360;Lion=360}
            $edit=@("$tools\yard_crossing_film.py","--lang=$lang",'--hints')
        } elseif ($Cut -in 'Hunt','HuntFour') {
            $plan=[ordered]@{Ferryman=240;Sentinel=240;Gryphon=240;Basilisk=240}
            $edit=@("$tools\yard_hunt_film.py","--lang=$lang")
            if ($Cut -eq 'Hunt') {
                $plan['Archer']=240
                $plan['Hound']=240
                $edit+='--six'
            }
        }
        if (!$FromTake) {
            $capture=@{Group=$group;Step=1;Mix=$true;Portuguese=$Portuguese.IsPresent}
            if ($Cut -in 'Armory','Hunt','HuntFour','Crossing') { $capture.Clean=$true }
            if ($Windows) { $capture.Windows=$Windows }
            elseif ($editorRoot) { $capture.Engine=$editorRoot }
            else { throw 'Supply -Windows for a package or -Engine for the imported UE 5.9 map.' }
            # Check encoder dependencies before recording thousands of frames.
            Invoke-RegiaPython @('-c',"import PIL, numpy, scipy, shutil; assert shutil.which('ffmpeg') and shutil.which('ffprobe'), 'Install ffmpeg and ffprobe'")
            foreach ($shot in $plan.Keys) {
                $camera=if ($shot -eq 'Fitting') { 'Player' } else { $View }
                & "$tools\Yard.ps1" @capture -Shot $shot -Frames $plan[$shot] -View $camera
            }
        }
        $jobs=if ($Cut -eq 'Landfall'){2}else{3}
        Invoke-RegiaPython ($edit+@("--group=$group","--output=$movie","--threads=$jobs"))
        Write-Host "Verified $movie" -ForegroundColor Green
    }
    { $_ -in 'Play','Yard','Hunt','Crossing','Arrival','Chapter','Gallery','Editor' } {
        $flags=@(('"{0}\Regia.uproject"' -f $district),'-NoP4','-NoSplash','-NoLiveCoding','-DisablePlugins=AndroidFileServer',
                 '-NoZenAutoLaunch','-DDC=(InstalledEnginePak,Local)',('"-LocalDataCachePath={0}\DerivedDataCache"' -f $district))
        if ($Action -in 'Play','Yard','Hunt','Crossing','Arrival','Chapter','Gallery') { $flags+=@('/Game/OldCity/HagiaSophia','-game','-windowed','-ResX=1600','-ResY=900') }
        if ($Action -in 'Yard','Hunt','Crossing','Gallery') { $flags+='-BronzeYard' }
        if ($Portuguese) { $flags+='-PT' }
        if ($Action -eq 'Gallery') { $flags+='-YardGallery' }
        if ($Action -eq 'Chapter') { $flags+=@('-ChapterOne','-NoYardSave','-DistrictWalk') }
        if ($Action -eq 'Arrival') { $flags+='-Arrival' }
        if ($Action -eq 'Play') { $flags+='-DistrictWalk' }
        if ($Action -eq 'Hunt') { $flags+='-YardHunt' }
        if ($Action -eq 'Crossing') { $flags+='-YardCrossing' }
        Start-Process -FilePath "$editorRoot\Engine\Binaries\Win64\UnrealEditor.exe" -ArgumentList $flags
    }
    'Master' {
        if (!$artist) { throw 'Install Blender 5.3 or supply -Blender with the executable path.' }
        if (!(Test-Path -LiteralPath "$district\Art\Scene\world.json")) { throw 'Run Develop.cmd Geometry first.' }
        if (!$Name) { $Name=$Area+(Get-Date -Format yyyyMMddHHmmss) }
        & "$district\Tools\Masters.ps1" -Area $Area -Name $Name -Out $Name -Blender $artist
        Invoke-RegiaCommand $artist @('--background','--factory-startup','--disable-autoexec','--threads','2',
            '--python-exit-code','2','--python',"$district\Tools\check_master.py",'--',$Name)
        Write-Host "Open $district\Art\Masters\$Name.blend"
    }
    'Code' { Invoke-RegiaCommand 'code.cmd' @('--new-window',$repo) }
}
if ($interactive -and $Action -notin 'City','Editor','Play','Yard','Hunt','Crossing','Vault','Arrival','Chapter','Gallery','Code') { Read-Host 'Press Enter to close' | Out-Null }
