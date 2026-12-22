# One offscreen, packaged city inspection in a fresh profile. Example:
# -Windows <package> -RouteFolder <routes> -Route BreadTrade -Samples 'Prompt,Carrying' -Output <new>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Windows,
    [string]$RouteFolder=(Join-Path (Split-Path -Parent $PSScriptRoot) 'Saved/DistrictReview'),
    [Parameter(Mandatory)][ValidatePattern('^[a-zA-Z0-9_-]{1,80}\z')][string]$Route,
    [Parameter(Mandatory)][Alias('Shots')][ValidatePattern('^[a-zA-Z0-9_-]{1,80}(,[a-zA-Z0-9_-]{1,80})*\z')][string]$Samples,
    [Parameter(Mandatory)][string]$Output,
    [ValidatePattern('^[0-9a-fA-F]{90}\z')][string]$Style,
    [switch]$Portuguese
)
$ErrorActionPreference='Stop'
. "$PSScriptRoot/Activity.ps1"
. "$PSScriptRoot/YardRun.ps1"

function Assert-InterfaceIdle {
    $state=Get-DistrictEditorState
    if($state.Playing -or $state.Editing -or (Get-Process -Name blender -ErrorAction SilentlyContinue)){
        throw 'A game, editor or render is active. No interface capture started.'
    }
}

Assert-InterfaceIdle
$reserved='^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])\z'
if($Route -match $reserved){throw 'Reserved route filename.'}
$profileDir=$ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Output)
if(Test-Path -LiteralPath $profileDir){throw 'Choose a new output directory for this inspection.'}
if($Style){
    $corner=[Convert]::ToInt32($Style.Substring(84,2),16)
    $stroke=[Convert]::ToInt32($Style.Substring(86,2),16)
    $flower=[Convert]::ToInt32($Style.Substring(88,2),16)
    if($corner -gt 175 -or $stroke -lt 65 -or $stroke -gt 180 -or $flower -gt 1){throw 'Invalid style controls.'}
}
$source=Get-Item -LiteralPath (Join-Path $RouteFolder "$Route.json")
if($source.Name -cne "$Route.json" -or $source.PSIsContainer -or $source.Length -gt 1048576){throw 'Invalid route file.'}
$digest=Get-YardDigest $source.FullName
$pathSpec=Get-Content -LiteralPath $source.FullName -Raw -Encoding UTF8 | ConvertFrom-Json
if(!$digest -or $pathSpec.stops -isnot [array] -or !$pathSpec.stops.Count){throw 'Expected a nonempty route.'}
$labels=@()
foreach($stop in $pathSpec.stops){
    if($stop -isnot [array] -or $stop.Count -notin 9,10,11 -or $stop[0] -isnot [string] -or
        $stop[0] -notmatch '^[a-zA-Z0-9_-]{1,80}\z' -or $stop[0] -match $reserved -or $stop[0] -in $labels -or
        $stop[7] -isnot [bool] -or $stop[8] -isnot [bool] -or
        ($stop.Count -eq 11 -and ($stop[10] -isnot [bool] -or ($stop[10] -and !$stop[8])))){throw 'Invalid route stop.'}
    foreach($i in 1,2,3,4,5,6,9){
        if($i -ge $stop.Count){continue}
        $v=$stop[$i]
        if(($v -isnot [long] -and $v -isnot [int] -and $v -isnot [double] -and $v -isnot [decimal]) -or
            [double]::IsInfinity($v) -or [double]::IsNaN($v)){throw 'Invalid stop coordinates, time or lens.'}
    }
    $labels+=$stop[0]
}
# TradeReview, PotteryReview and WaterReview take pictures at scripted
# actions between route marks. Flight sends its other views to the F12 bank.
$allowed=switch -CaseSensitive ($Route){
    'BreadTrade' {'Arcade','Prompt','Greeting','Coin','Handoff','Loaf','Turn','Carrying','ByLamplight','Evening','Second','NoCoins'}
    'MarketDay'  {'Reach','Carry','Impact','Turn','Push','Restored'}
    'QuayTrade'  {'Reach','Carry','Impact','Turn','Push','Restored'}
    'SeaDrop'    {'Pail','Bucket','Splash','Float','Jug','CeramicEntry','Drift'}
    'Flight'     {$labels[0],$labels[2]}
    default      {$labels -notmatch '^_'}
}
$names=$Samples.Split(',')
if(@($names | Sort-Object -Unique).Count -ne $names.Count){throw 'Duplicate shot names.'}
foreach($name in $names){if($name -cnotin $allowed){throw "Unknown shot $name for $Route."}}

$root=(Resolve-Path -LiteralPath $Windows).ProviderPath
$game=Join-Path $root 'Regia.exe'
$build=Get-YardBuild launcher $root $game
if(!$build.executable_sha256 -or !$build.shipping_sha256 -or $build.stamp -notin 'verified','missing'){
    throw 'Missing packaged binary or invalid RegiaBuild.json.'
}
Add-Type -AssemblyName System.Drawing
$timer=[Diagnostics.Stopwatch]::StartNew()
$relative="Saved/DistrictReview/$Route"
$run=[ordered]@{
    schema=1;status='pending';target='launcher';route=$Route;renderer='offscreen';width=1600;height=900;fps=30
    started_utc=[datetime]::UtcNow.ToString('o');finished_utc=$null;duration_ms=$null;exit_code=$null;error=$null
    language=if($Portuguese){'pt-BR'}else{'en'}
    request=@{samples=$names;style=$Style;show_ui=$true;mute=$true}
    style=$null;build=$build;checkout=Get-YardCheckout (Split-Path -Parent $PSScriptRoot)
    evidence=[ordered]@{route="$relative.json";route_sha256=$digest;result=$null;result_sha256=$null}
    shots=@()
}
New-Item -ItemType Directory -Path $profileDir | Out-Null
Write-YardRun $profileDir $run
$failure='route'
try{
    $review=Join-Path $profileDir 'Saved/DistrictReview'
    New-Item -ItemType Directory -Path $review | Out-Null
    $staged=Join-Path $review "$Route.json"
    Copy-Item -LiteralPath $source.FullName -Destination $staged
    if((Get-YardDigest $staged) -ne $digest){throw 'Route changed while staging.'}
    # Match the fixed-time ShowUI/Mute path in PackagedTest.ps1. The private
    # UserDir also contains the bookmark test settings and Flight photographs.
    $flags=@('-unattended','-RenderOffscreen','-windowed','-ResX=1600','-ResY=900','-NoSplash','-NoPause',
        "-RegiaTest=$Route",('-UserDir="'+$profileDir+'"'),'-UseFixedTimeStep','-fps=30','-NoSound','-PreviewUI')
    $flags+=@(Get-DistrictEntryOptions -Route $Route)
    if($Route -eq 'TrackViews'){$flags+='-PreviewMap'}
    # Work in an ordinary developer package too. On the same walk the
    # guide preview waits for the starting strip to disappear.
    if($Route -eq 'MilionEntry'){$flags+=@('-Milion','-PreviewKeyGuide')}
    if($Portuguese){$flags+='-PT'}
    if($Style){$flags+="-RegiaStyle=$Style"}
    $failure='busy'
    Assert-InterfaceIdle
    $failure='launch'
    $process=Start-Process -FilePath $game -WorkingDirectory $root -ArgumentList $flags -WindowStyle Hidden -PassThru -Wait
    $process.Refresh()
    $run.exit_code=$process.ExitCode
    $failure='engine_exit'
    if($process.ExitCode -ne 0){throw "Unreal exited with $($process.ExitCode)."}
    $failure='identity'
    $after=Get-YardBuild launcher $root $game
    foreach($key in 'executable_sha256','shipping_sha256','stamp','git_commit','level'){
        if($after[$key] -ne $build[$key]){throw 'The package changed during the inspection.'}
    }
    if((Get-YardDigest $staged) -ne $digest){throw 'Staged route changed.'}
    $failure='result'
    $result=Join-Path $profileDir "$relative/result.txt"
    $lines=@(Get-Content -LiteralPath $result -Encoding UTF8)
    Assert-YardMap $build $lines
    $run.evidence.result="$relative/result.txt"
    $run.evidence.result_sha256=Get-YardDigest $result
    if(!$run.evidence.result_sha256 -or ($lines -match '^passed=') -join ',' -cne 'passed=1' -or
        ($lines -match '^width=') -join ',' -cne 'width=1600' -or ($lines -match '^height=') -join ',' -cne 'height=900' -or
        $lines -match '^(FAILED|portraitGaps=(?!0$))'){throw 'Native inspection failed or returned the wrong viewport.'}
    # Scripted actions also advance Leg, so the reported count can exceed
    # the number of camera marks in the input.
    if((($lines -match '^stops=') -join ',') -cnotmatch '^stops=([1-9][0-9]{0,7})$'){throw 'Invalid stop count.'}
    $run.evidence.stops=[int]$Matches[1]
    $failure='style'
    $echo=@($lines -match '^UI style ')
    if($Style){
        if($echo.Count -ne 1 -or $echo[0] -cne "UI style v1 $Style"){throw 'The game did not confirm the requested style.'}
        $run.style=$Style
    }elseif($echo.Count){throw 'Unexpected interface style.'}
    $failure='image'
    foreach($name in $names){
        $png=Get-Item -LiteralPath (Join-Path $profileDir "$relative/$name.png")
        if($png.Name -cne "$name.png"){throw "Wrong screenshot name for $name."}
        $image=[Drawing.Image]::FromFile($png.FullName)
        try{
            if($image.RawFormat.Guid -ne [Drawing.Imaging.ImageFormat]::Png.Guid -or $image.Width -ne 1600 -or $image.Height -ne 900){
                throw "Expected a 1600 x 900 PNG for $name."
            }
        }finally{$image.Dispose()}
        $hash=Get-YardDigest $png.FullName
        if(!$hash){throw "Cannot hash $name."}
        $language=if($Route -ne 'Flight'){$run.language}elseif($name -eq $labels[2]){'pt-BR'}else{'en'}
        $run.shots+=[ordered]@{name=$name;path="$relative/$name.png";sha256=$hash;language=$language}
    }
    $failure=$null
}finally{
    $run.finished_utc=[datetime]::UtcNow.ToString('o')
    $run.duration_ms=$timer.ElapsedMilliseconds
    $run.status=if($failure){'failed'}else{'passed'}
    $run.error=$failure
    Write-YardRun $profileDir $run
}
Write-Output "Verified $Route $Samples"
