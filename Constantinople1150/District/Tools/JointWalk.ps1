# Verify a local Windows package against the district's current route data.
# The list view needs the baked routes only. No game or user profile is opened.
[CmdletBinding()]
param(
    [string]$Windows,
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Group=('Joint'+(Get-Date -Format 'yyyyMMddHHmmss')),
    [ValidateSet('All','Palace','North','City')][string]$Suite='All',
    [switch]$ListOnly
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$sets=[ordered]@{
    Palace=@('GateCrossing','GateLamps','Senate','Council','Chalke')
    North=@('HeadlandWalk','HeadlandDusk','HeadlandTurn','InnWalk','WineWalk','GardenWalk',
            'ChapelYard','WalkVacant','WalkHouses','HeadlandShoulder','HeadlandViews','HouseHours')
    City=@('BreadTrade','WellGreetings','MarketDay','LightDesk','PierFlight','Shoulder',
           'UpperCheck','HousePortrait','NaveStart','WalkFilm','Bookmarks')
}
$continuous=$sets.Palace + @('HeadlandWalk','HeadlandDusk','HeadlandTurn','InnWalk','WineWalk',
                             'GardenWalk','ChapelYard','WalkFilm')
$plan=foreach($name in $sets.Keys){
    if($Suite -ne 'All' -and $name -ne $Suite){continue}
    foreach($route in $sets[$name]){
        $path=Join-Path $root "Saved/DistrictReview/$route.json"
        $poses=(Get-Content -LiteralPath $path -Raw -Encoding UTF8|ConvertFrom-Json).stops
        if(!$poses.Count -or !$poses[0][7]){throw "Missing first placement for $route"}
        $placements=0
        $metres=0.0
        for($i=0;$i -lt $poses.Count;$i++){
            $point=$poses[$i]
            if($point.Count -lt 9){throw "Invalid stop $i for $route"}
            if($point[7]){$placements++;continue}
            $last=$poses[$i-1]
            $dx=$point[1]-$last[1]
            $dy=$point[2]-$last[2]
            $metres+=[math]::Sqrt($dx*$dx+$dy*$dy)
        }
        if($route -in $continuous -and ($placements -ne 1 -or $metres -le 0)){
            throw "$route must be one connected walk"
        }
        if($route -in 'GateCrossing','GateLamps','HeadlandWalk','HeadlandDusk','HeadlandTurn'){
            if($poses[0][1] -ne $poses[-1][1] -or $poses[0][2] -ne $poses[-1][2]){
                throw "$route must return to its starting point"
            }
        }
        # PotteryReview.cpp uses two placements for a 19-step physics
        # sequence. Its Leg field counts actions, not camera positions.
        $expectedSteps=$poses.Count
        if($route -eq 'MarketDay'){
            if($poses.Count -ne 2 -or $placements -ne 2){throw 'Check shop and remote market placements'}
            $expectedSteps=19
        }
        [pscustomobject]@{
            suite=$name;route=$route;stops=$poses.Count;placements=$placements
            expectedSteps=$expectedSteps
            plannedMetres=[math]::Round($metres,2);sha256=(Get-FileHash -LiteralPath $path).Hash
        }
    }
}
if($ListOnly){$plan;return}
if(!$Windows){throw 'Pass -Windows with the distribution directory, or use -ListOnly.'}
$folder=(Resolve-Path -LiteralPath $Windows).Path
$game=Join-Path $folder 'Regia/Binaries/Win64/Regia-Win64-Shipping.exe'
$target=Join-Path $root "Checks/$Group"
if(Test-Path -LiteralPath $target){throw "Choose a new group. Already exists at $target"}
$report=[ordered]@{
    executable=(Get-FileHash -LiteralPath $game).Hash
    startedUtc=[DateTime]::UtcNow.ToString('o');group=$Group;suite=$Suite
    complete=$false;passed=$false;routes=$plan;results=@()
}
New-Item -ItemType Directory -Path $target|Out-Null
$record=Join-Path $target 'joint-walk.json'
$report|ConvertTo-Json -Depth 5|Set-Content -LiteralPath $record -Encoding UTF8
foreach($entry in $plan){
    $route=$entry.route
    $result=[ordered]@{route=$route;ok=$false}
    $log=Join-Path $target "Saved/DistrictReview/$route/result.txt"
    try{
        & "$PSScriptRoot/PackagedTest.ps1" -Folder $folder -Label $Group -Route $route `
            -GroundOnly -CheckCrowd -Fps 30 -Direct|Out-Host
        $copy=Join-Path $target "Saved/DistrictReview/$route.json"
        if((Get-FileHash -LiteralPath $copy).Hash -ne $entry.sha256){throw "Route changed during $Group"}
        $data=@{}
        foreach($line in Get-Content -LiteralPath $log -Encoding UTF8){
            if($line -match '^([A-Za-z0-9]+)=(.*)$'){$data[$Matches[1]]=$Matches[2].Trim()}
        }
        foreach($key in 'comment','stops','metres','maxFloorErrorCm','maxAirborneSec','contactFrames',
                        'peakResidents','shortestArmCm','orders','portraitGaps','grabs','throws','drops',
                        'pushes','smashes','peakPieces','pieces','carryMissCm'){
            if($data.ContainsKey($key)){$result[$key]=$data[$key]}
        }
        if($data.passed -ne '1' -or [int]$data.stops -ne $entry.expectedSteps){
            throw "Expected $($entry.expectedSteps) steps, received $($data.stops)"
        }
        if($route -eq 'MarketDay' -and ($data.grabs -ne '2' -or $data.throws -ne '1' -or
            $data.drops -ne '1' -or $data.pushes -ne '1' -or [int]$data.smashes -lt 1 -or
            [int]$data.peakPieces -lt 5 -or $data.pieces -ne '0')){
            throw 'Check pickup, throw, drop, push, fracture and reset evidence'
        }
        if($route -in $continuous -and (!$data.metres -or [double]$data.metres -le 0)){
            throw 'Missing walked distance'
        }
        $result.ok=$true
    }catch{
        $result.error=$_.Exception.Message
        Write-Warning "$route failed. $($result.error)"
    }
    $report.results+=[pscustomobject]$result
    $report|ConvertTo-Json -Depth 5|Set-Content -LiteralPath $record -Encoding UTF8
}
$failed=@($report.results|Where-Object {!$_.ok})
$report.complete=$true
$report.passed=$failed.Count -eq 0 -and (Get-FileHash -LiteralPath $game).Hash -eq $report.executable
$report|ConvertTo-Json -Depth 5|Set-Content -LiteralPath $record -Encoding UTF8
if(!$report.passed){throw "Inspect the package and $($failed.Count) failed routes in $record"}
Write-Output "Verified $($plan.Count) routes in $record"
