# Capture the integrated game. Each process has its own scratch profile,
# deterministic clock and new output directory, including repeated reviews.
[CmdletBinding()]
param(
    [ValidateSet('Check','Pose','Arm','Talent','Train','Magic','Guard','Bow','Spell','Result','Duel','TestGear','TestMenu','TestAI','TestVisit','TestPad',
        'Arrival','Nave','Gold','Senate','Chalke','Dusk','Map','Market','Well','Bakery','Pottery','City','Journal','TestKnot',
        'Balance','Knot','Reading','TestBench','Study','Weaver','Triumph','Fitting','Headland','Court','TestGalata',
        'TestHunt','Ferryman','Sentinel','Gryphon','Basilisk','Archer','Hound','Fare','Keeper','Lion',
        'TestVault','TestVaultDoor','TestExpedition','TestExpeditionLoad','Vault','VaultSolo','VaultPack',
        'Landfall','TestArrival','TestReturning','Collection','TestCollection','TestModels','TestOpening','TheBell','TestChapter','Valley','TestPause','TestWarnings','TestCampaign','TestInterface','TestLoadout','TestSteps','TestArchive','TestShowroom')]
    [string]$Shot='Check',
    [ValidateLength(1,128)][ValidatePattern('\A[a-z0-9_-]+(?:/[a-z0-9_-]+){1,2}@[0-9]{1,6}(?::(?:full|grip|head|off|hands)-(?:front|right34|right|back|left34|left))?\z')][string]$Pose,
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Group=('Yard'+(Get-Date -Format 'yyyyMMddHHmmss')),
    [ValidatePattern('^[A-Za-z0-9_-]+\z')][string]$ArrivalLabel,
    [ValidateRange(1,5400)][int]$Frames=1,
    [ValidateRange(1,3600)][int]$Step=1,
    [ValidatePattern('^[0-9]{1,4}(_[0-9]{1,4}){0,255}\z')][string]$Samples,
    [ValidatePattern('^[a-fA-F0-9]{90}\z')][string]$Style,
    [switch]$Folio,
    [switch]$Iron,
    [switch]$OriginalTraveller,
    [ValidateLength(1,3800)][ValidatePattern('^[1-9][0-9]{0,3}@[A-Za-z0-9._]+@[a-z0-9._-]+\z')][string]$Steps,
    [ValidateRange(640,7680)][int]$Width=1920,
    [ValidateRange(360,4320)][int]$Height=1080,
    [string]$Engine='C:\Program Files\Epic Games\UE_5.9',
    [string]$Windows,
    [string]$YardRoot,
    [ValidateSet('sword','axe','longsword','mace','staff','spear','bow','longbow','crossbow','emberblade','froststaff')]
    [string]$VaultWeapon,
    [ValidateSet('0','4','8')][string]$VaultDelay='0',
    [switch]$VaultDraw,[switch]$VaultMouse,[switch]$VaultCatch,
    [switch]$VaultNoOutline,
    [ValidateSet('Left','Right')][string]$VaultAngle,
    [switch]$VaultFall,
    [switch]$VaultRecover,
    [switch]$VaultForce,
    [switch]$VaultBind,
    [switch]$VaultCloseView,
    [switch]$ExpeditionWalk,
    [switch]$ExpeditionAudio,
    [switch]$CryptDeep,
    [ValidateRange(1,2147483647)][int]$DaphneSeed,
    [switch]$DaphneRisk,[switch]$DaphneRetreat,[switch]$DaphneCarry,
    [ValidateSet('Player','Ringside','Contact')][string]$View='Player',
    [switch]$Night,[switch]$Clean,[switch]$Mix,[switch]$Portuguese,[switch]$SystemFont,[switch]$LogicOnly,
    [switch]$ThroughLauncher,[switch]$MeetAtWell,[switch]$FirstHill
)
$ErrorActionPreference='Stop'
if(($Shot -eq 'Pose') -ne [bool]$Pose){throw 'Use -Shot Pose with a model address such as -Pose warden/longsword/heavy@020:full-right34.'}
if($Folio -and $Iron){throw 'Choose either -Iron or -Folio.'}
if($ThroughLauncher -and !$Windows){throw 'Use -ThroughLauncher with the packaged Windows directory.'}
if($MeetAtWell -and $Shot -ne 'TestCampaign'){throw 'Use -MeetAtWell with TestCampaign.'}
$quarries='Ferryman','Sentinel','Gryphon','Basilisk','Archer','Hound','Keeper','Lion'
if($View -ne 'Player' -and $Shot -notin 'TestGear','Guard','Bow','Spell','Result','TestAI','Duel' -and $Shot -notin $quarries){
    throw 'Select a fight or weapon trial for an alternate combat camera.'
}
if($Shot -in 'TestVisit','TestPad' -and $Frames -lt 360){$Frames=360}
if($Shot -eq 'TestKnot' -and $Frames -lt 1190){$Frames=1190}
if($Shot -eq 'Fare' -and $Frames -lt 60){$Frames=60}
if($Shot -eq 'TestBench' -and $Frames -lt 420){$Frames=420}
if($Shot -eq 'TestGalata' -and $Frames -lt 180){$Frames=180}
if($Shot -eq 'TestHunt' -and $Frames -lt 666){$Frames=666}
$vault=$Shot -in 'Vault','VaultSolo','VaultPack','TestVault'
$expedition=$Shot -in 'TestExpedition','TestExpeditionLoad'
if($CryptDeep){
    if($Shot -ne 'TestExpedition' -or $DaphneSeed -or $ExpeditionWalk){
        throw 'Use CryptDeep with a fresh TestExpedition, without DaphneSeed or ExpeditionWalk.'
    }
    if($Frames -eq 1){$Frames=3600}
    if($Frames -ne 3600){throw 'Allow 3600 frames for four guardian fights and the return home.'}
}
if($DaphneSeed -and (!$expedition -or $ExpeditionWalk)){
    throw 'Use DaphneSeed with a First Hill TestExpedition or TestExpeditionLoad, without ExpeditionWalk.'
}
if($DaphneCarry -and ($Shot -ne 'TestExpeditionLoad' -or $DaphneSeed -ne 1150 -or $DaphneRisk -or $DaphneRetreat)){
    throw 'Use DaphneCarry only with TestExpeditionLoad -DaphneSeed 1150 on the west route.'
}
if(($DaphneRisk -or $DaphneRetreat) -and !$DaphneSeed){throw 'Specify the palace seed for these options.'}
if($DaphneRetreat -and $Shot -eq 'TestExpeditionLoad'){throw 'The palace reload test always checks loss by defeat.'}
if($ExpeditionAudio -and !$expedition){throw 'ExpeditionAudio requires an expedition take.'}
if($ExpeditionWalk){
    if(!$expedition){throw 'Use ExpeditionWalk with TestExpedition or TestExpeditionLoad.'}
    if($Frames -eq 1){$Frames=3600}
    if($Frames -ne 3600){throw 'Allow 3600 frames to walk the streets on foot.'}
}
if($expedition){
    if(!$FirstHill -or $Clean){throw 'Expedition walks require First Hill with the HUD visible.'}
    if($Mix -and (!$ExpeditionAudio -or $LogicOnly)){throw 'For a city track use -Mix with -ExpeditionAudio on a rendered expedition.'}
    # The southern approach and three foes take longer than the Bell Vault.
    # Leave time for the return, guardian requirement, controls and quit card.
    # A reload also fights the first patrol, takes the bell and waits for
    # the following enemies to inflict a real defeat before checking the save.
    if($Frames -eq 1){
        $Frames=if(!$DaphneSeed){2160}elseif($Shot -eq 'TestExpeditionLoad'){3600}else{2700}
    }
    if($Frames -lt 600 -or $Frames -gt 3600){throw 'Use 600 to 3600 frames for an expedition.'}
    if(!$LogicOnly -and !$Samples -and !$PSBoundParameters.ContainsKey('Step')){$Step=30}
}
if($VaultWeapon -and $Shot -notin 'Vault','VaultSolo','VaultPack'){throw 'Select a Vault film to change the weapon.'}
if($VaultDelay -ne '0' -and $Shot -notin 'Vault','VaultSolo','VaultPack'){throw 'Use a Vault film to delay the pilot.'}
if($VaultDraw -and ($Shot -ne 'VaultPack' -or $VaultWeapon -notin 'bow','longbow','crossbow' -or $VaultDelay -ne '0')){
    throw 'Use VaultDraw on VaultPack with a bow, longbow or crossbow and zero delay.'
}
if($VaultMouse -and (!$VaultDraw -or $LogicOnly)){throw 'VaultMouse needs a rendered VaultDraw take.'}
if($VaultNoOutline -and ($Shot -notin 'Vault','VaultSolo','VaultPack' -or $LogicOnly)){
    throw 'Disable the outline on a rendered Vault, VaultSolo or VaultPack take.'
}
if($VaultAngle -and ($Shot -notin 'Vault','VaultSolo','VaultPack' -or $LogicOnly)){
    throw 'Choose a diagonal on a rendered Vault, VaultSolo or VaultPack take.'
}
if(($VaultFall -or $VaultRecover) -and ($Shot -ne 'VaultPack' -or $VaultWeapon -ne 'sword' -or
    $VaultDelay -ne '0' -or $VaultCatch -or ($VaultFall -and $VaultRecover))){
    throw 'Choose either VaultFall or VaultRecover for a sword in VaultPack without delayed input or VaultCatch.'
}
if($VaultCatch -and ($Shot -notin 'VaultPack','VaultSolo' -or $VaultWeapon -notin 'sword','longsword' -or $VaultDelay -ne '0')){
    throw 'Use VaultCatch with sword or longsword in VaultPack or VaultSolo, with zero delay.'
}
if($VaultForce -and ($Shot -ne 'VaultSolo' -or $VaultWeapon -notin 'sword','longsword' -or
    $VaultDelay -ne '0' -or $VaultCatch)){
    throw 'Use VaultForce with sword or longsword in VaultSolo without delayed input or VaultCatch.'
}
if($VaultBind -and ($Shot -ne 'VaultPack' -or $VaultWeapon -ne 'longsword' -or $VaultDelay -ne '0' -or $VaultCatch)){
    throw 'Use VaultBind in VaultPack with a longsword and no VaultCatch or input delay.'
}
if($Shot -eq 'TestVault'){$Frames=1080}
if($VaultCloseView -and !$expedition -and $Shot -notin 'TestVaultDoor','Vault','VaultPack','VaultSolo'){
    throw 'Use VaultCloseView for the doorway rehearsal or a Vault, VaultPack or VaultSolo take.'
}
if($Shot -eq 'TestVaultDoor'){
    if(!$FirstHill -or $Clean){throw 'Use TestVaultDoor on First Hill with the HUD visible.'}
    # Preserve short doorway takes when explicitly requested. The normal
    # journey also walks to bed and tests both bindings after returning.
    if($Frames -ne 240){$Frames=360}
}
if($vault -and $Frames -eq 1){$Frames=840}
if($vault -and ($Frames -lt 120 -or $Frames -gt 3600)){throw 'Vault films require 120 to 3600 frames.'}
if($Shot -eq 'Landfall'){$Frames=1140}
if($Shot -in 'TestArrival','TestReturning'){$Frames=300}
if($Shot -eq 'Collection'){$Frames=1056}
if($Shot -eq 'TestCollection'){$Frames=240}
if($Shot -eq 'TestOpening'){
    if(!$FirstHill -or $Clean -or $LogicOnly -or $Folio -or $Style){
        throw 'Use TestOpening on First Hill with the default HUD or -Iron.'
    }
    $Frames=180
}
if($Shot -eq 'TestModels'){
    if($Clean -or $LogicOnly){throw 'Model inspection needs the live viewport and controls.'}
    $Frames=600
}
if($Shot -in 'TheBell','TestChapter'){$Frames=3600}
if($Shot -eq 'Valley'){$Frames=870}
if($Shot -eq 'TestPause' -and $Frames -ne 576){$Frames=456}
if($Shot -eq 'TestWarnings'){
    if(!$Windows -or !$Samples -or $ThroughLauncher -or $Night -or $Clean -or $Mix -or $LogicOnly -or $SystemFont){
        throw 'Use TestWarnings with a packaged build and selected frames of the regular HUD.'
    }
    $Frames=402
}
if($Shot -eq 'TestInterface'){$Frames=924}
if($Shot -eq 'TestLoadout'){$Frames=768}
if($Shot -eq 'TestShowroom'){$Frames=420}
if($Shot -eq 'TestArchive'){$Frames=1200}
if($Shot -eq 'TestSteps'){
    if(!$Windows -or !$Steps -or !$Samples -or $ThroughLauncher -or $Night -or $Clean -or $Mix -or $LogicOnly){
        throw 'Use TestSteps with a packaged development build, a control sequence and selected frames.'
    }
    if($Steps.Split('@')[0] -cne "$Frames"){throw 'The rehearsal and requested frame counts differ.'}
}elseif($Steps){throw 'Use -Steps only with TestSteps.'}
if($Shot -eq 'TestCampaign'){
    $Frames=if($FirstHill){1890}else{5400}
    if(!$PSBoundParameters.ContainsKey('Step')){$Step=120}
    if($Clean -or $Mix){throw 'The campaign test observes the normal HUD and uses separate scene clocks. Omit -Clean and -Mix.'}
}
if($Frames -gt 3600 -and $Shot -ne 'TestCampaign'){throw 'Only the continuous campaign test can exceed 3600 frames.'}
if($LogicOnly -and ((!$vault -and !$expedition -and $Shot -ne 'TestVaultDoor' -and ($Shot -notin 'TestChapter','Valley','TestPause','TestCampaign' -or !$Windows)) -or $Mix)){
    throw 'Use -LogicOnly with a Vault take or packaged TestCampaign, TestChapter, TestPause or Valley, and no audio mix.'
}
if($Shot -in $quarries -and $Frames -lt 150){$Frames=150}
if($Shot -eq 'Fitting' -and $Frames -lt 150){$Frames=150}
if($Shot -eq 'Headland' -and $Frames -lt 180){$Frames=180}
if($Shot -eq 'Court' -and $Frames -lt 120){$Frames=120}
if($Shot -eq 'Result' -and $Frames -lt 140){$Frames=140}
if($Shot -in 'TestInterface','TestLoadout','TestArchive','TestShowroom' -and $Clean){throw 'The interface checks need the visible HUD.'}
if($Iron){
    if($Style){throw 'Choose -Iron or -Style.'}
    $source=Get-Content -LiteralPath (Join-Path $PSScriptRoot '../Source/Regia/InterfaceStyle.cpp') -Raw
    if($source -cnotmatch '(?s)const TCHAR\* IronStyle\(\).*?return TEXT\("([0-9a-f]{90})"\)'){throw 'No expected Iron wire in this checkout.'}
    $Style=$Matches[1]
}
if($Folio){
    if($Style){throw 'Choose -Folio for the player launch flag or -Style for an explicit wire.'}
    # Verify the actual player switch against the same wire the catalogue
    # checks. No extra -RegiaStyle value may mask a broken launcher switch.
    $source=Get-Content -LiteralPath (Join-Path $PSScriptRoot '../Source/Regia/InterfaceStyle.cpp') -Raw
    if($source -cnotmatch '(?s)const TCHAR\* FolioStyle\(\).*?return TEXT\("([0-9a-f]{90})"\)'){throw 'No expected Folio wire in this checkout.'}
    $Style=$Matches[1]
}
if($Style){
    $stroke=[Convert]::ToInt32($Style.Substring(86,2),16)
    if([Convert]::ToInt32($Style.Substring(84,2),16) -gt 175 -or $stroke -lt 65 -or $stroke -gt 180 -or
       $Style.Substring(88,2) -notin '00','01'){throw 'Invalid interface shape settings.'}
}
if($Samples){
    if($Shot -eq 'Check' -or $LogicOnly -or $PSBoundParameters.ContainsKey('Step')){
        throw 'Use -Samples alone for selected frames of a rendered take.'
    }
    $lastSample=-1
    foreach($index in $Samples.Split('_')){
        if([int]$index -le $lastSample -or [int]$index -ge $Frames){
            throw "Choose increasing sample frames between 0 and $($Frames-1)."
        }
        $lastSample=[int]$index
    }
}
. "$PSScriptRoot/Activity.ps1"
. "$PSScriptRoot/YardRun.ps1"
$root=Split-Path -Parent $PSScriptRoot
$activity=Get-DistrictEditorState
# A packaged null renderer reads its own cooked content. It has its own
# profile and never opens the live editor project or allocates a viewport.
$packagedCPU=$Windows -and ($LogicOnly -or $Shot -eq 'Check')
if(!$packagedCPU -and ($activity.Editing -or ($Shot -ne 'Check' -and $activity.Playing))){throw 'A district session is in use.'}
# The project and its build identity stay in the original checkout. Only the
# recordings and their isolated game profiles can move to a larger volume.
if(!$YardRoot){$YardRoot=Join-Path $root 'Checks/Yard'}
$YardRoot=$ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($YardRoot)
if($YardRoot -match '["\r\n]'){throw 'Invalid recording directory.'}
$homeDir=Join-Path $YardRoot "$Group/$Shot"
if($ArrivalLabel -and (!$Windows -or !$FirstHill -or !$ExpeditionWalk -or $Shot -ne 'TestExpedition')){
    throw 'Use ArrivalLabel with a packaged First Hill TestExpedition and ExpeditionWalk.'
}
if(Test-Path -LiteralPath $homeDir){throw "Choose another -Group. Existing review at $homeDir"}
$flags=@('-unattended','-UseFixedTimeStep','-fps=30','-NoSplash','-nopause','-NoCrashDialog','-NoAnalytics',
    '-RenderOffscreen','-windowed',"-ResX=$Width","-ResY=$Height","-YardFilm=$Shot","-YardFrames=$Frames",
    "-YardGroup=$Group","-YardStep=$Step",('-UserDir="'+$homeDir+'"'),('-abslog="'+$homeDir+'\Regia.log"'))
if($Shot -eq 'Check' -or $LogicOnly){$flags+='-nullrhi'}
if($View -ne 'Player'){$flags+="-YardView=$View"}
if($Mix){$flags+=@('-ForceSound','-DeterministicAudio','-ReviewMix','-ini:Engine:[Audio]:UnfocusedVolumeMultiplier=1.0')}
else{$flags+='-NoSound'}
if($Night){$flags+='-YardNight'}
if($Clean){$flags+='-YardClean'}
if($Portuguese){$flags+=@('-PT','-YardPT')}
if($MeetAtWell){$flags+='-MeetAtWell'}
if($SystemFont){$flags+='-YardSystemFont'}
if($Folio){$flags+='-RegiaFolio'}
elseif($Iron){$flags+='-RegiaIron'}
elseif($Style){$flags+="-RegiaStyle=$Style"}
if($Samples){$flags+="-YardSamples=$Samples"}
if($Pose){$flags+="-RegiaPose=$Pose"}
if($OriginalTraveller){$flags+='-OriginalTraveller'}
if($Steps){$flags+="-YardSteps=$Steps"}
if($Shot -in 'TestWarnings','TestOpening'){$flags+='-NoYardSave'}
if($vault -or $expedition -or $Shot -eq 'TestVaultDoor'){$flags+='-NoYardSave'}
if($VaultWeapon){$flags+="-VaultWeapon=$VaultWeapon"}
if($VaultDelay -ne '0'){$flags+="-VaultDelay=$VaultDelay"}
if($VaultDraw){$flags+='-VaultDraw'}
if($VaultMouse){$flags+='-VaultMouse'}
if($VaultCatch){$flags+='-VaultCatch'}
if($VaultNoOutline){$flags+='-VaultNoOutline'}
if($VaultAngle){$flags+="-VaultAngle=$VaultAngle"}
if($VaultFall){$flags+='-VaultFall'}
if($VaultRecover){$flags+='-VaultRecover'}
if($VaultForce){$flags+='-VaultForce'}
if($VaultBind){$flags+='-VaultBind'}
if($VaultCloseView){$flags+='-VaultCloseView'}
if($ExpeditionWalk){$flags+='-ExpeditionWalk'}
if($ExpeditionAudio){$flags+='-ExpeditionAudio'}
if($CryptDeep){$flags+='-CryptDeep'}
if($DaphneSeed){$flags+="-DaphneSeed=$DaphneSeed"}
if($DaphneRisk){$flags+='-DaphneRisk'}
if($DaphneRetreat){$flags+='-DaphneRetreat'}
if($DaphneCarry){$flags+='-DaphneCarry'}
if($Windows){
    $cwd=(Resolve-Path -LiteralPath $Windows).Path
    if($ThroughLauncher){
        # Exercise the same packaged bootstrap as ChapterMenu.cmd. Preserve
        # the scratch profile, fixed clock and all native result checks.
        $game=Join-Path $cwd 'Regia.exe'
        if($Shot -in 'Landfall','TestArrival','TestReturning','TestCampaign'){$flags+='-Arrival'}
        if($Shot -eq 'TestPause'){$flags+='-DistrictWalk'}
    }else{
        $game=Join-Path $cwd 'Regia/Binaries/Win64/Regia-Win64-Shipping.exe'
        if(!(Test-Path -LiteralPath $game)){$game=Join-Path $cwd 'Regia/Binaries/Win64/Regia.exe'}
    }
    $dest=Join-Path $homeDir "Saved/DistrictReview/Yard/$Group/$Shot"
}else{
    $cwd=$root
    $game=Join-Path $Engine 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
    $level=if($FirstHill){'FirstHill'}else{'HagiaSophia'}
    if(!(Test-Path -LiteralPath "$root/Content/OldCity/$level.umap")){throw 'Import the district first.'}
    $flags=@(('"'+$root+'\Regia.uproject"'),"/Game/OldCity/$level",'-game','-DDC=(InstalledEnginePak,Local)',
        ('-LocalDataCachePath="'+$root+'\DerivedDataCache"'),'-NoZenAutoLaunch',('-ShaderWorkingDir="'+$root+'\Intermediate\Shaders"'),
        '-NoP4','-NoLiveCoding','-NoAssetRegistryCache','-corelimit=6','-DisablePlugins=AndroidFileServer',
        '-ini:Engine:[DevOptions.Shaders]:NumUnusedShaderCompilingThreads=7','-NoAsyncShaderCompile',
        '-ini:Engine:[DevOptions.Shaders]:bAllowAsynchronousShaderCompiling=False')+$flags
    $dest=Join-Path $root "Saved/DistrictReview/Yard/$Group/$Shot"
}
if(Test-Path -LiteralPath $dest){throw "Existing output at $dest"}
if($ArrivalLabel){
    # Only a disposable PackagedRide profile may seed this test. Never
    # inspect a player's resident directory or continue the original in place.
    $source=Join-Path $root "Checks/$ArrivalLabel/Resident"
    $launch=Get-Content -LiteralPath "$source/StableRide-launch.json" -Raw -Encoding UTF8 | ConvertFrom-Json
    $proof=Get-Content -LiteralPath "$source/Saved/DistrictReview/StableRide/result.txt" -Encoding UTF8
    $build=Get-Content -LiteralPath "$Windows/RegiaBuild.json" -Raw -Encoding UTF8 | ConvertFrom-Json
    if($launch.exit -ne 0 -or $launch.commit -cne $build.git_commit -or
       $build.level -cne 'FirstHill' -or $launch.shipping_sha256 -ne $build.shipping_sha256 -or
       $launch.shipping_sha256 -ne (Get-FileHash -LiteralPath "$cwd/Regia/Binaries/Win64/Regia-Win64-Shipping.exe" -Algorithm SHA256).Hash -or
       'passed=1' -notin $proof -or 'firstHillGame=1' -notin $proof -or 'arrivedByBoat=0' -notin $proof -or
       'residentRevision=1' -notin $proof -or 'serial=0' -notin $proof){
        throw 'Expected a verified stable return from this First Hill build.'
    }
    $slot=Get-Item -LiteralPath "$source/Saved/ManganaExpeditions/ChestA.sav"
    if($slot.PSIsContainer -or !$slot.Length -or $slot.Length -gt 65536 -or $slot.LinkType -or
       (Test-Path -LiteralPath "$source/Saved/ManganaExpeditions/ChestB.sav")){
        throw 'Use a freshly arrived test resident with one saved slot.'
    }
    $saves=@($slot)
    $flags+='-TestSavedArrival'
}
if($Shot -eq 'TestExpeditionLoad'){
    # Never let a film open the live resident profile. Carry the two small
    # banked saves into a separate process and leave the first take intact.
    $source=Join-Path $YardRoot "$Group/TestExpedition"
    $report=Join-Path $source 'run.json'
    if(!(Test-Path -LiteralPath $report -PathType Leaf)){throw 'Run TestExpedition first in this group.'}
    $previous=Get-Content -LiteralPath $report -Raw -Encoding utf8|ConvertFrom-Json
    if($previous.status -cne 'passed' -or $previous.shot -cne 'TestExpedition' -or $previous.group -cne $Group){
        throw 'TestExpeditionLoad requires a successful TestExpedition in this group.'
    }
    if($previous.request.crypt_deep){throw 'The four-guardian take is standalone. Reload a standard expedition group.'}
    if($DaphneCarry){
        if(!$previous.request -or $previous.request.expedition_walk -or $previous.request.daphne_seed -or
           $previous.request.daphne_risk -or $previous.request.daphne_retreat -or $previous.request.daphne_carry){
            throw 'DaphneCarry requires the ordinary Bell Vault shortcut TestExpedition in this group.'
        }
    }elseif([int]$previous.request.daphne_seed -ne $DaphneSeed -or
       [bool]$previous.request.daphne_risk -ne [bool]$DaphneRisk -or $previous.request.daphne_retreat){
        throw 'Reload must match the expedition seed, route and successful bank.'
    }
    $saves=foreach($slot in 'ChestA.sav','ChestB.sav'){
        $file=Get-Item -LiteralPath (Join-Path $source "Saved/ManganaExpeditions/$slot")
        if($file.PSIsContainer -or !$file.Length -or $file.Length -gt 65536 -or $file.LinkType){throw 'Invalid expedition test save.'}
        $file
    }
}
New-Item -ItemType Directory -Path $homeDir | Out-Null
if($Shot -eq 'TestExpeditionLoad' -or $ArrivalLabel){
    $targetDir=New-Item -ItemType Directory -Path (Join-Path $homeDir 'Saved/ManganaExpeditions') -Force
    foreach($file in $saves){Copy-Item -LiteralPath $file.FullName -Destination $targetDir.FullName}
}
$timer=[Diagnostics.Stopwatch]::StartNew()
$target=if(!$Windows){'editor'}elseif($ThroughLauncher){'launcher'}else{'packaged'}
$run=[ordered]@{
    schema=1;status='pending';group=$Group;shot=$Shot;target=$target
    started_utc=[datetime]::UtcNow.ToString('o');finished_utc=$null;duration_ms=$null;exit_code=$null;error=$null
    renderer=if($flags -contains '-nullrhi'){'nullrhi'}else{'offscreen'}
    language=if($Portuguese){'pt-BR'}else{'en'}
    request=[ordered]@{
        frames=$Frames;step=$Step;fps=30;width=$Width;height=$Height;view=$View
        samples=$Samples;pose=$Pose;style=$Style;folio=[bool]$Folio;iron=[bool]$Iron;steps=$Steps;vault_delay=[int]$VaultDelay
        original_traveller=[bool]$OriginalTraveller
        vault_weapon=$VaultWeapon;vault_draw=[bool]$VaultDraw;vault_mouse=[bool]$VaultMouse
        vault_catch=[bool]$VaultCatch;vault_no_outline=[bool]$VaultNoOutline
        vault_angle=$VaultAngle
        vault_fall=[bool]$VaultFall
        vault_recover=[bool]$VaultRecover
        vault_force=[bool]$VaultForce
        vault_bind=[bool]$VaultBind
        vault_close_view=[bool]$VaultCloseView
        expedition_walk=[bool]$ExpeditionWalk
        arrival_label=$ArrivalLabel
        expedition_audio=[bool]$ExpeditionAudio
        crypt_deep=[bool]$CryptDeep
        daphne_seed=$DaphneSeed;daphne_risk=[bool]$DaphneRisk;daphne_retreat=[bool]$DaphneRetreat
        daphne_carry=[bool]$DaphneCarry
        night=[bool]$Night;clean=[bool]$Clean;mix=[bool]$Mix;system_font=[bool]$SystemFont
        logic_only=[bool]$LogicOnly;meet_at_well=[bool]$MeetAtWell
        arrival=$flags -contains '-Arrival';district_walk=$flags -contains '-DistrictWalk'
    }
    build=Get-YardBuild $target $cwd $game
    checkout=Get-YardCheckout $root
    evidence=[ordered]@{result=$null;images_checked=0}
}
Write-YardRun $homeDir $run
$failure='missing_executable'
try{
if(!(Test-Path -LiteralPath $game -PathType Leaf)){throw "Missing Unreal executable at $game"}
$failure='arguments'
if($Shot -eq 'TestCampaign' -and $run.build['level'] -and
    ($FirstHill.IsPresent -ne ($run.build['level'] -ceq 'FirstHill'))){
    throw 'Select the campaign for this package. Use -FirstHill only for the local First Hill case.'
}
$flags|Set-Content -LiteralPath "$homeDir/arguments.txt"
$failure='launch'
$p=Start-Process -FilePath $game -ArgumentList $flags -WorkingDirectory $cwd -PassThru -Wait -WindowStyle Hidden
$p.Refresh()
$run.exit_code=$p.ExitCode
$failure=if($p.ExitCode){'engine_exit'}else{'missing_result'}
$profileOutput=Join-Path $homeDir "Saved/DistrictReview/Yard/$Group/$Shot"
if(Test-Path -LiteralPath $profileOutput){$dest=$profileOutput}
if($p.ExitCode -or !(Test-Path -LiteralPath "$dest/result.txt")){
    if(Test-Path -LiteralPath "$homeDir/Regia.log"){Get-Content -LiteralPath "$homeDir/Regia.log" -Tail 16}
    throw "Unreal exited with $($p.ExitCode). Inspect $homeDir"
}
$failure='map'
$accepted=@(Get-Content -LiteralPath "$dest/result.txt" -Encoding UTF8)
Assert-YardMap $run.build $accepted
# Record the actual layout separately from a caller's explicit request.
# Unstyled older game builds have no style record.
$styleRecords=@($accepted -cmatch '^UI style v1 ')
if($styleRecords.Count){
    if($styleRecords.Count -ne 1 -or $styleRecords[0] -cnotmatch '^UI style v1 ([0-9a-fA-F]{90})$'){
        throw 'Invalid interface style record.'
    }
    $run.evidence.style=$Matches[1]
}
if($Shot -eq 'Check'){
    $failure='evaluation'
    Get-Content -LiteralPath "$dest/result.txt"|Select-String 'checks=|success=|fail|weapon |^court '
    if(!(Select-String -LiteralPath "$dest/result.txt" -Pattern '^success=1' -Quiet)){throw 'Yard evaluation failed.'}
}else{
    $failure='incomplete'
    if(!(Select-String -LiteralPath "$dest/result.txt" -Pattern '^complete=1' -Quiet)){
        Get-Content -LiteralPath "$dest/result.txt" | Select-String -Pattern '^(FAILED|PASS campaign|campaign frame=)' | Select-Object -Last 5
        throw "Take incomplete. Inspect $dest/result.txt."
    }
    $failure='camera'
    if($View -ne 'Player' -and !(Select-String -LiteralPath "$dest/result.txt" -Pattern "^camera=$View$" -Quiet)){
        throw "The game did not confirm the $View camera. Check the executable version."
    }
    $failure='native_checks'
    if(Select-String -LiteralPath "$dest/result.txt" -Pattern '^FAILED' -Quiet){
        Get-Content -LiteralPath "$dest/result.txt"|Select-String '^FAILED'
        throw 'Unreal player control checks failed.'
    }
    # Older executables can produce an entire sequence of pictures and
    # complete=1 for a shot they do not understand. Require the last
    # observable game action, including the correct reward for each route.
    $reward=if($Portuguese){'Knot'}else{'Balance'}
    $lastAction=@{
        TestVisit='359 on foot at Mangana'
        TestGalata='178 resume the street'
        TestHunt='663 leave hunt on foot'
        TestVaultDoor='vault doorstep'
        TestExpedition='expedition walk'
        TestExpeditionLoad='expedition walk'
        Landfall='landfall'
        TestArrival='arrival controls'
        TestReturning='returning controls'
        TestChapter='the bell below'
        TestPause='pause controls'
        TestWarnings='warning controls'
        TestCampaign='campaign continuity'
        TestInterface='interface controls'
        TestLoadout='loadout controls'
        TestShowroom='showroom controls'
        TestArchive='archive controls'
        TestSteps='rehearsal controls'
        TheBell='the bell below'
        Valley='valley cycle'
        Collection='turntable 44'
        TestCollection='gallery controls'
        TestModels='599 model controls'
        TestOpening='opening controls'
        TestPad='353 return to walk'
        TestBench='408 close on foot'
        TestKnot="equipped=$reward"
        Study='combat study'
        Fitting='equipment focus'
        Fare='fare fitting'
        Result='bout review'
        Court='palace court'
        Duel='trainer duel'
        Balance='3D evidence Balance'
        Knot='3D evidence Knot'
    }
    if($expedition){
        $proof=Get-Content -LiteralPath "$dest/result.txt" -Encoding UTF8
        if($DaphneSeed){
            $expected=@('resident upstairs','palace trail graph','home chest available','equipped at home',
                'palace stair','walked down to workshop','winch unlatched','winch balanced','route selected',
                'landmark on foot','palace briefing and patrol','map before descent','workshop pause','first encounter',
                'room loot at risk','safe workshop landing','loft after expedition','workshop chest saved','ready to leave again')
            if(($Iron -or !$Style) -and $DaphneRisk -and $Shot -eq 'TestExpedition' -and !$LogicOnly){
                $expected+=@('right click frees cursor','reopen winch with cursor','pointer next lever','pointer previous lever',
                    'pointer selected without committing','hover preserves chosen route','pointer confirm restores play')
                if(@($proof -match '^PASS \d+ crypt pointer winch language$').Count -ne 2){
                    throw 'Expected both language switches at the winch.'
                }
            }
            if($DaphneCarry){
                $expected+=@('bell vault chest reloaded','guardian bell permits rime','rime forged without spending bell',
                    'rime equipped and saved','rime cleared west patrol','lost satchel','chest protected after death',
                    'rime and bell kept after death')
                $before='weapon=longsword rank=2 iron=3 silver=9 amber=2 bells=1'
                $after='weapon=froststaff rank=1 iron=1 silver=6 amber=1 bells=1'
                if($proof -notcontains 'daphne seed=1150 rich=0 retreat=0 load=1' -or
                   (($proof -match '^daphne carry ') -join '|') -ne "daphne carry loaded $before|daphne carry equipped $after|daphne carry home $after" -or
                   (($proof -match '^crypt choice ' -replace '^.*station=','') -join ',') -ne '2'){
                    throw 'Check the imported Bell Vault chest, staff purchase, west bell and balance after defeat.'
                }
            }elseif($Shot -eq 'TestExpeditionLoad'){
                $expected+=@('palace chest reloaded','lost satchel','chest protected after death')
            }elseif($DaphneRetreat){
                $expected+=@('fresh chest','retreat confirmation','chest protected after retreat')
            }else{$expected+=@('fresh chest','banked at stairs')}
            $room=if(!$DaphneRisk){3}elseif($DaphneSeed%2){7}else{6}
            if(!($proof -match "^daphne landmark \d+ room=$room$")){
                throw 'The player did not reach the promised landmark.'
            }
        }else{
            $expected=@('resident upstairs','landing on foot','briefing and fitted weapon','first encounter',
                'room loot at risk','loft after expedition','ready to leave again',
                'map before descent','preview doors safely','resume at doors','use physical chest')
            if($ExpeditionWalk){$expected+='loft to crypt without shortcut'}else{$expected+='south wing'}
            if($Shot -eq 'TestExpeditionLoad'){
                $expected+=@('saved rank and trophies','saved boss weapon','lost satchel','chest protected after death')
            }elseif($CryptDeep){
                $expected+=@('fresh chest','guardian defeated','boss weapon at risk','four guardians banked at stairs',
                    'inspect home chest','four trophies saved at home')
                # The first departure takes nine bells and the stairs. Check the victims, not just the forecast.
                $guardians=$proof -match '^crypt guardian ' -replace '^crypt guardian \d+ floor=(\d+) kind=(\w+) layout=v2$','$1/$2'
                $drops=$proof -match '^crypt drop ' -replace '^crypt drop \d+ weapon=',''
                $rooms=@($proof -match '^crypt room ')
                if(($guardians -join ',') -ne '1/keeper,2/sentinel,3/ferryman,4/sentinel' -or
                   ($drops -join ',') -ne 'axe,longbow,emberblade,froststaff' -or
                   (($proof -match '^crypt choice ' -replace '^.*station=','') -join ',') -notmatch '^(2,){9}1$' -or
                   $rooms.Count -ne 10 -or $rooms[-1] -notmatch '^crypt room \d+ floor=4 slot=2 count=3 .* boss=1 treasure=0 kills=19 .* iron=16 silver=42 amber=4 bells=4$'){
                    throw 'Check the four defeated guardians, weapon drops, bell route and final satchel.'
                }
            }else{
                $expected+=@('boss weapon at risk','banked at stairs','forge paid once')
                if(!($proof -match '^crypt room \d+ floor=1 .*boss=1 ') -or
                   !($proof -match '^crypt room \d+ floor=1 .*treasure=1 ') -or
                   !($proof -match '^crypt room \d+ floor=2 ') -or
                   (($proof -match '^crypt choice ' -replace '^.*station=','') -join ',') -notmatch '^3,(2,)+1$'){
                    throw 'Check the coffer, guardian, next floor and stairs in the expedition report.'
                }
            }
        }
        if($ExpeditionAudio){
            $failure='expedition audio'
            $wave=Get-Item -LiteralPath "$dest/Yard.wav"
            $events=@(Import-Csv -LiteralPath "$dest/Yard.tsv" -Delimiter ([char]9))
            if($wave.Length -ne 44+4*[Math]::Round($Frames*32000.0/30.0)){
                throw 'The vault audio is shorter or longer than the review.'
            }
            # One pickup per unhurried clear, one sound per onward choice.
            # A death is never entitled to a deposit cue.
            $counts=@{crypt_pack=@($proof -match '^crypt room ').Count
                crypt_bell=@($proof -match '^crypt choice .+ station=2$').Count
                crypt_coffer=@($proof -match '^crypt choice .+ station=3$').Count
                crypt_bank=@($proof -match '^crypt choice .+ station=1$').Count}
            foreach($kind in $counts.Keys){
                $seen=@($events|Where-Object {$_.kind -eq $kind}).Count
                if($seen -ne $counts[$kind]){throw "Expected $($counts[$kind]) $kind sounds. Heard $seen."}
            }
            $run.evidence.crypt_sound=$counts
            $run.evidence.crypt_wave_sha256=(Get-FileHash -LiteralPath $wave.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
            if($Mix){
                $failure='expedition room track'
                $run.evidence.room_track=Get-YardRoomTrack "$dest/Room.wav" $proof $Frames
            }
        }
        if($ArrivalLabel){$expected+='saved arrival at the bakery'}
        foreach($action in $expected){
            if(!($proof -match ('^PASS \d+ crypt '+[regex]::Escape($action)+'$'))){throw "Missing expedition action $action"}
        }
    }
    if($Shot -in $quarries){$lastAction[$Shot]="hunt $Shot"}
    if($Shot -eq 'TestVaultDoor'){
        $proof=Get-Content -LiteralPath "$dest/result.txt" -Encoding UTF8
        if($VaultCloseView -and ($proof -notcontains 'door camera 85 yaw=22.0 zoom=0.975' -or
            $proof -notcontains 'door camera 202 yaw=22.0 zoom=0.975')){
            throw 'Check the close view on keyboard and controller entry.'
        }
        $milestones=@($proof|ForEach-Object {if($_ -match '^PASS (\d+) door '){$Matches[1]}})
        $expected='0,19,78,85,101,110,124,158,168,180,191,202,213,235'
        if($Frames -eq 360){$expected+=',270,280,310,350'}
        if(($milestones -join ',') -ne $expected){
            throw 'Check the live descent, controller, spell, pause and return in result.txt.'
        }
    }
    if($vault){
        $lastAction[$Shot]='vault encounter'
        $log=Get-Content -LiteralPath "$dest/result.txt" -Encoding UTF8
        $rows=@($log -match '^vault \d+ ')
        if($rows.Count -ne $Frames -or $rows[-1] -notmatch ('^vault '+($Frames-1)+' ') -or
            !($log -match '^event \d+ \d+ (hit|crit) ') -or !($log -match '^event \d+ \d+ kill ')){
            throw 'Incomplete vault input and contact evidence.'
        }
        if($VaultWeapon -and $rows[0].Split(' ')[4] -ne $VaultWeapon){throw 'Wrong starting weapon.'}
        if($VaultNoOutline -and $log -notcontains 'vaultOutline=0'){throw 'Missing outline override.'}
        $opening=@($log -cmatch '^vaultStartCamera')
        if($VaultCloseView){
            if($opening.Count -ne 1 -or $opening[0] -cne 'vaultStartCamera yaw=22.0 zoom=0.975'){
                throw 'Check the starting view against the close combat shortcut.'
            }
        }elseif($opening.Count){throw 'Unexpected close camera on a standard recording.'}
        if($VaultAngle -and $log -notcontains "vaultAngle=$VaultAngle"){throw 'Missing diagonal camera selection.'}
        if($VaultFall -and (!($log -match '^PASS \d+ vault last blows$') -or @($log -match '^wound ').Count -ne 3)){
            throw 'Missing last blows from the crowd.'
        }
        if($VaultRecover -and (!($log -match '^PASS \d+ vault buffer a roll$') -or
            !($log -match '^PASS \d+ vault roll through the follow-up cut$') -or
            !($log -match '^PASS \d+ vault land clear with the roll recharging$') -or
            !($log -match '^PASS \d+ vault recovery played$'))){
            throw 'Missing a queued recovery, evasion or landing after the overhead blow.'
        }
        if($VaultDraw -and ($log -notcontains 'PASS 50 vault held sight' -or
            $log -notcontains 'PASS 55 vault released shot' -or !($log -match '^sight 50 [15] \d+ \d+ 1\.000$'))){
            throw 'Check the held shoulder, live sight projection and release.'
        }
        if($VaultCatch -and (!($log -match '^PASS \d+ vault Q raised$') -or
            !($log -match '^PASS \d+ vault counter overlap$') -or !($log -match '^PASS \d+ vault riposte out of guard$') -or
            !($log -match '^event \d+ \d+ parry \w+ \d+ 0 ') -or !($log -match '^PASS \d+ vault counter struck the attacker$') -or
            (!$LogicOnly -and !($log -match '^guardPose \d+ ')))){
            throw 'Check the parry cue, raised guard and riposte.'
        }
        if($VaultBind -and (!($log -match '^PASS \d+ vault commit to the Sentinel$') -or
            !($log -match '^PASS \d+ vault heavy met the shield$') -or
            (!$LogicOnly -and (!($log -match '^board \d+ [1-9]\d* ') -or !($log -match '^support \d+ '))))){
            throw 'Check the longsword overhead and the shield that caught it.'
        }
        if($VaultForce){
            $beats=@($log | ForEach-Object {if($_ -match '^PASS \d+ vault force (.+)$'){$Matches[1]}})
            if(($beats -join ',') -ne 'diagonal roll,buffered cut,opener landed,heavy landed,full recovery' -or
                ($rows -notmatch ' -54\.0$')){
                throw 'Check the fixed view, roll, buffered opener, heavy contact and recovery.'
            }
        }
        if($VaultDelay -ne '0' -and ($log -notcontains "vaultDelay=$VaultDelay" -or !($log -match '^order \d+ '))){
            throw 'The requested delayed controller was not recorded.'
        }
        if($Shot -eq 'TestVault'){
            $milestones=@($log|ForEach-Object {if($_ -match '^PASS (\d+) vault '){$Matches[1]}})
            if(($milestones -join ',') -ne '0,12,20,39,47,55,58,59,63,65' -or
                $log -notcontains 'PASS 59 vault controller soft trails' -or
                !($log -match '^phase \d+ 2 kills=5 iron=1$') -or !($log -match '^phase \d+ 3 kills=6 iron=2$')){
                throw 'Check the vault controls, room reward and Keeper result.'
            }
        }
        if(!(Test-Path -LiteralPath "$dest/Yard.wav") -or (Get-Item -LiteralPath "$dest/Yard.wav").Length -le 44){
            throw 'Vault combat audio missing.'
        }
    }
    if($Shot -eq 'TestCampaign'){
        if($FirstHill){$lastAction[$Shot]='First Hill local case'}
        $failure='guidance'
        $proof=Get-Content -LiteralPath "$dest/result.txt"
        $skipped=@($proof | Where-Object {$_ -like 'LOGIC ONLY *'})
        if([bool]$LogicOnly -ne [bool]$skipped.Count){throw "Check the TestCampaign renderer evidence at $dest."}
        $milestones=@($proof | ForEach-Object { if($_ -match '^PASS guidance frame=(\d+) '){$Matches[1]} })
        if($proof -notcontains 'Guidance v1' -or ($milestones -join ',') -ne '301,330,393,405,448,558,570,1594,1650,1660'){
            throw "Expected the ten live quest and dialogue checks. Inspect $dest."
        }
        $failure='campaign_route'
        $start=if($MeetAtWell){'followed the marker without opening the journal'}else{'accepted the Blue Knot in the journal'}
        if($proof -notcontains "PASS campaign frame=328 $start"){throw "Check which route started the bakery case in $dest."}
    }
    $failure='last_action'
    if($lastAction.ContainsKey($Shot)){
        $marker='PASS '+$lastAction[$Shot]
        if((Get-Content -LiteralPath "$dest/result.txt") -notcontains $marker){
            throw "Missing '$marker'. Check this executable supports $Shot and inspect $dest."
        }
    }
    $failure='shot_checks'
    if($Shot -eq 'Pose'){
        $requested=$Pose -replace '@([0-9]+)',('  #'+([int]($Pose.Split('@')[1].Split(':')[0])).ToString('D3'))
        $proof=Get-Content -LiteralPath "$dest/result.txt" -Encoding UTF8
        if(!($proof -match ('^PASS pose '+[regex]::Escape($requested)+' rig=\S+ last=\d+$'))){
            throw "The game did not confirm the model and pose $Pose."
        }
        if($Pose -match '/longsword/' -and !($proof -match '^PASS SM_Rosette_Regia M_Rosette lods=3 ')){
            throw 'Missing in-hand verification of the Regia longsword.'
        }
    }
    if($Shot -eq 'Duel'){
        $clock=Get-Content -LiteralPath "$dest/stamps.tsv" -Raw
        if($clock.Trim() -notmatch '^Duel\t120\t(\d+)$'){throw "Check duel stamps in $dest"}
        $Frames=[int]$Matches[1]
        if($Frames -lt 145 -or $Frames -gt 2168){throw "Check rehearsal length $Frames"}
        # PowerShell names ignore case. Keep this report separate from the validated -Steps input.
        $duelTicks=@(Get-Content -LiteralPath "$dest/result.txt"|Where-Object {$_ -match '^\d+ '})
        if($duelTicks.Count -ne $Frames -or $duelTicks[-69] -notmatch '^\d+ result ' -or $duelTicks[-70] -notmatch '^\d+ arena '){
            throw "Duel score duration disagrees with capture in $dest"
        }
    }
    if($Shot -eq 'Headland'){
        $observations=Get-Content -LiteralPath "$dest/result.txt"
        foreach($expected in 'frame=0 evening=0 late=0','frame=52 evening=1 late=0','frame=124 evening=1 late=1'){
            if($observations -notcontains "REGIA film street $expected"){
                throw "Missing street clock observation $expected. Check $dest."
            }
        }
    }
    if($Shot -eq 'Collection'){
        $pieces=@(Get-Content -LiteralPath "$dest/result.txt"|Where-Object {$_ -match '^piece [0-9]+ [^ ]+ triangles=[1-9][0-9]* '})
        if($pieces.Count -ne 44 -or @($pieces | ForEach-Object {($_ -split ' ')[2]} | Sort-Object -Unique).Count -ne 44){
            throw 'Check individual collection meshes.'
        }
    }
    if($Shot -in 'Landfall','TestArrival'){
        $report=@(Get-Content -LiteralPath "$dest/result.txt")
        if(@($report -match '^PASS \d+ calling \d+ ').Count -ne 6 -or !($report -match '^PASS \d+ read back equipment and origin') -or
           !($report -match '^PASS \d+ on foot at the pier wearing the chosen kit')){
            throw 'Check character selection, loadout and pier landing.'
        }
        if(!(Test-Path -LiteralPath "$dest/Arrival.wav") -or (Get-Item -LiteralPath "$dest/Arrival.wav").Length -lt 6400*$Frames){
            throw 'Missing arrival audio or incomplete sample clock.'
        }
    }
    $failure='interface_request'
    if($Samples -or $Style){
        if($Style -and $accepted -cnotcontains "UI style v1 $Style"){throw 'The build did not apply the requested style.'}
        if($Samples -and $accepted -cnotcontains "UI samples v1 $Samples"){throw 'The build did not accept sparse captures.'}
        if($Steps -and $accepted -cnotcontains "UI rehearsal v1 $Steps"){throw 'The build did not confirm the requested rehearsal.'}
    }
    $failure='frame'
    if($Samples){$run.evidence.image_sha256=[ordered]@{}}
    $wanted=if($Samples){$Samples.Split('_')}elseif(!$LogicOnly){for($i=0;$i -lt $Frames;$i+=$Step){$i}}
    foreach($frame in $wanted){
        $i=[int]$frame
        $image=Join-Path $dest ('{0}_{1:D5}.png' -f $Shot,$i)
        if(!(Test-Path -LiteralPath $image) -or (Get-Item -LiteralPath $image).Length -lt 2048){throw "Check $image"}
        if($Samples){$run.evidence.image_sha256["$i"]=(Get-FileHash -LiteralPath $image -Algorithm SHA256).Hash.ToLowerInvariant()}
        $run.evidence.images_checked++
    }
}
if($Shot -in 'Check','TestPad','TestVisit','TestKnot','TestBench','TestGalata','TestHunt','TestPause','TestWarnings'){
    # Compare all ordered events with the source, including actions
    # before the final assertion that an older recording could still pass.
    $failure='ordered_evidence'
    & "$PSScriptRoot/YardEvidence.ps1" -Shot $Shot -Group $Group -YardRoot $YardRoot
}
$failure=$null
}finally{
    # Preserve the original native or audit error even if the disk fills up.
    try{Complete-YardRun $homeDir $dest $run $timer $failure}
    catch{Write-Warning 'Unable to finalize the Yard run receipt.' -WarningAction Continue}
}
Write-Output "Verified $dest"
