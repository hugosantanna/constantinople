# Drive the First Hill opening, the Hippodrome and Galata with visitor input.
# The label selects an isolated user directory. With -FirstHillGame, use
# the same label for the first journey and StableRide on the next launch.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Folder,
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Label='Saddle',
    [ValidateSet('RideHome','FastRide','WalkToBakery','RunToBakery','TrialRide','SteerRide','StableRide',
                 'GalataHorse','GalataWoods','GalataSteer')]
    [string]$Route='RideHome',
    [ValidateRange(15,120)][int]$Fps=30,
    [switch]$FirstHillGame,
    [ValidateRange(800,3840)][int]$Width=1600,
    [ValidateRange(600,2160)][int]$Height=900,
    [switch]$Photos,[switch]$Portuguese,[switch]$Pad
)
$ErrorActionPreference='Stop'
$root=(Resolve-Path -LiteralPath $Folder).Path
$stamp=Get-Content -LiteralPath "$root\RegiaBuild.json" -Raw -Encoding UTF8 | ConvertFrom-Json
if($stamp.level -cne 'FirstHill'){throw 'This ride needs the First Hill distribution.'}
if(Get-Process -Name Regia-Win64-Shipping -ErrorAction SilentlyContinue|Where-Object {
    $_.Path -and $_.Path.StartsWith($root+'\',[StringComparison]::OrdinalIgnoreCase)
}){throw 'This distribution is in use.'}
$exe=Join-Path $root 'Regia\Binaries\Win64\Regia-Win64-Shipping.exe'
if(!(Test-Path -LiteralPath $exe -PathType Leaf)){throw "Missing $exe"}
$north=$Route -in 'GalataHorse','GalataWoods','GalataSteer'
if($north){
    if($FirstHillGame){throw 'The mounted Galata routes use a separate north bank start.'}
    $maps=Get-Content -LiteralPath "$root\TwoShores.json" -Raw -Encoding UTF8 | ConvertFrom-Json
    if($maps.schema -ne 1 -or $maps.git_commit -cne $stamp.git_commit -or
        $maps.galata -notmatch '^[0-9a-f]{64}\z' -or $maps.galata_scene -notmatch '^[0-9a-f]{64}\z' -or
        $maps.shipping_sha256 -ne $stamp.shipping_sha256 -or (Get-FileHash -LiteralPath $exe).Hash -ne $stamp.shipping_sha256){
        throw 'The Galata ride needs the matching two-shore distribution.'
    }
}
$district=Split-Path -Parent $PSScriptRoot
$test=Join-Path $district "Checks\$Label"
if($FirstHillGame){
    if($Route -in 'TrialRide','SteerRide'){throw 'The arena has a separate start.'}
    $lang=if($Portuguese){'PT'}else{'EN'}
    $launcher=Join-Path (Split-Path -Parent $root) 'BellVault.ps1'
    $plan=& $launcher -Windows $root -Profiles $test -Language $lang -FirstHillGame -DryRun
    if(!$plan -or $plan.Executable -ine $exe -or $plan.Commit -cne $stamp.git_commit -or
        $plan.UserDir -ine (Join-Path $test 'Resident') -or !$plan.Arguments.Contains('-FirstHillGame')){
        throw 'Expected the current First Hill game in a private test profile.'
    }
    $test=$plan.UserDir
}
$target=Join-Path $test "Saved\DistrictReview\$Route"
New-Item -ItemType Directory -Path $target -Force | Out-Null
$flags=@('-unattended','-RenderOffscreen','-NoSplash','-NoPause','-NoSound',
         '-UseFixedTimeStep',"-fps=$Fps",'-RideCheck')
if($FirstHillGame){
    $flags+=$plan.Arguments.Replace('-ResX=1600 -ResY=900',"-ResX=$Width -ResY=$Height")
}elseif($north){
    $flags+=@('-windowed',"-ResX=$Width","-ResY=$Height",('-UserDir="'+$test+'"'),'-NoYardSave','-GalataWalk','-DistrictWalk')
    if($Route -eq 'GalataSteer'){$flags+='-RideSteer'}else{$flags+='-RideFast'}
    if($Route -eq 'GalataWoods'){$flags+='-GalataWoods';$Pad=$true}
    if($Portuguese){$flags+='-PT'}
}else{
    $flags+=@('-windowed',"-ResX=$Width","-ResY=$Height",('-UserDir="'+$test+'"'),'-FirstHill','-NoYardSave')
    switch($Route){
        'TrialRide' {$flags+='-RideTrial'}
        'SteerRide' {$flags+=@('-RideTrial','-RideSteer')}
        'StableRide' {$flags+='-ManganaHome'}
        default {$flags+='-RideHome'}
    }
    if($Portuguese){$flags+='-PT'}
}
if($Route -in 'WalkToBakery','RunToBakery'){$flags+='-WalkHome'}
if($Route -in 'FastRide','RunToBakery'){$flags+='-RideFast'}
if($Photos){$flags+='-RidePhotos'}else{$flags+=@('-nullrhi','-corelimit=4')}
if($Pad){$flags+='-RidePad'}
$start=Get-Date
Write-Output "Launching $Route in $Label"
$p=Start-Process -FilePath $exe -ArgumentList $flags -WorkingDirectory $root -WindowStyle Hidden -PassThru
# Guard against a regression before the in-game test harness can initialize.
if(!$p.WaitForExit(1000*$(if($Photos){1200}else{420}))){
    if(!$p.HasExited){$p.Kill()}
    throw "Timed out running isolated $Route"
}
$p.Refresh()
$record=Get-Item -LiteralPath "$target\result.txt" -ErrorAction SilentlyContinue
[ordered]@{exe=$exe;commit=$stamp.git_commit;shipping_sha256=$stamp.shipping_sha256
          started=$start.ToString('s');seconds=((Get-Date)-$start).TotalSeconds;
          exit=$p.ExitCode;options=$flags} | ConvertTo-Json | Set-Content -LiteralPath "$test\$Route-launch.json" -Encoding UTF8
if(!$record -or $record.LastWriteTime -lt $start){throw "No new receipt from $Route, exit $($p.ExitCode)"}
$text=Get-Content -LiteralPath $record.FullName -Raw
Write-Output $text
if($p.ExitCode -ne 0 -or $text -notmatch '(?m)^passed=1\r?$'){throw "$Route failed in $Label"}
if($FirstHillGame){
    $boat=[int]($Route -ne 'StableRide')
    if($text -notmatch '(?m)^firstHillGame=1\r?$' -or $text -notmatch "(?m)^arrivedByBoat=$boat\r?$" -or
       $text -notmatch '(?m)^residentRevision=1\r?$' -or $text -notmatch '(?m)^serial=0\r?$'){
        throw 'Missing arrival or resident receipt.'
    }
}
if($Photos){
    $photosWritten=@(Get-ChildItem -LiteralPath $target -Filter '*.png' -File|Where-Object {
        $_.LastWriteTime -ge $start -and $_.Length -gt 16000
    })
    if($text -notmatch '(?m)^shots=(\d+)\r?$' -or $photosWritten.Count -lt 1 -or
        $photosWritten.Count -ne [int]$Matches[1]){throw "Check the captures in $target"}
}
. "$PSScriptRoot/CookReceipt.ps1"
try {Complete-RegiaCook -Windows $root -Route $Route -Started $start -Result $record.FullName -ExitCode $p.ExitCode}
catch {Write-Warning "Check the private cook and its receipt. $_"}
