# Drive the First Hill opening and the Hippodrome with actual visitor input.
# Every run gets an isolated user directory and runs offscreen.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Folder,
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Label='Saddle',
    [ValidateSet('RideHome','FastRide','WalkToBakery','RunToBakery','TrialRide','SteerRide','StableRide')]
    [string]$Route='RideHome',
    [ValidateRange(15,120)][int]$Fps=30,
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
$district=Split-Path -Parent $PSScriptRoot
$test=Join-Path $district "Checks\$Label"
$target=Join-Path $test "Saved\DistrictReview\$Route"
New-Item -ItemType Directory -Path $target -Force | Out-Null
$flags=@('-unattended','-RenderOffscreen','-windowed','-ResX=1600','-ResY=900','-NoSplash',
         '-NoPause',('-UserDir="'+$test+'"'),'-NoSound','-UseFixedTimeStep',"-fps=$Fps",
         '-FirstHill','-NoYardSave','-RideCheck')
switch($Route){
    'TrialRide' {$flags+='-RideTrial'}
    'SteerRide' {$flags+=@('-RideTrial','-RideSteer')}
    'StableRide' {$flags+='-ManganaHome'}
    'WalkToBakery' {$flags+=@('-RideHome','-WalkHome')}
    'RunToBakery' {$flags+=@('-RideHome','-WalkHome','-RideFast')}
    'FastRide' {$flags+=@('-RideHome','-RideFast')}
    default {$flags+='-RideHome'}
}
if($Photos){$flags+='-RidePhotos'}else{$flags+=@('-nullrhi','-corelimit=4')}
if($Portuguese){$flags+='-PT'}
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
[ordered]@{exe=$exe;started=$start.ToString('s');seconds=((Get-Date)-$start).TotalSeconds;
          exit=$p.ExitCode;options=$flags} | ConvertTo-Json | Set-Content -LiteralPath "$test\$Route-launch.json" -Encoding UTF8
if(!$record -or $record.LastWriteTime -lt $start){throw "No new receipt from $Route, exit $($p.ExitCode)"}
$text=Get-Content -LiteralPath $record.FullName -Raw
Write-Output $text
if($p.ExitCode -ne 0 -or $text -notmatch '(?m)^passed=1\r?$'){throw "$Route failed in $Label"}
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
