# Verify a local Windows package against the district's current route data.
# The list view needs the baked routes only. No game or user profile is opened.
[CmdletBinding()]
param(
    [string]$Windows,
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Group=('Joint'+(Get-Date -Format 'yyyyMMddHHmmss')),
    [ValidateSet('All','Palace','North','City','Shore','Quay','FirstHill','FirstHillLinks','Galata')][string]$Suite='All',
    [switch]$ListOnly,
    [string]$RouteFolder
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
if(!$RouteFolder){$RouteFolder=Join-Path $root 'Saved/DistrictReview'}
$RouteFolder=(Resolve-Path -LiteralPath $RouteFolder).Path
$sets=[ordered]@{
    Palace=@('GateCrossing','GateLamps','Senate','Council','Chalke','Enclosure','EnclosureDusk',
             'Embassy','Garden','Porters','Audience')
    North=@('HeadlandWalk','HeadlandDusk','HeadlandTurn','InnWalk','WineWalk','GardenWalk',
            'ChapelYard','WalkVacant','WalkHouses','HeadlandShoulder','HeadlandViews','HouseHours')
    City=@('BreadTrade','WellGreetings','MarketDay','LightDesk','PierFlight','Shoulder',
           'UpperCheck','HousePortrait','NaveStart','WalkFilm','Bookmarks')
    Shore=@('ManganaWalk','ManganaDusk','Moorings','Boarding','Landmarks',
           'ShoreViews','ShoreDusk','ShoreShoulder','WetDetails','AreaRun','GalataShow','GalataRoad','GalataChain',
           'LampRange','WatchLight')
    Quay=@('DockGoods','QuayTrade','QuayShoulder','SeaDrop','DockShift')
}
$markets=@('MarketDay','QuayTrade','QuayShoulder')
if(Select-String -Path "$PSScriptRoot/palacewalk.py" -Pattern '^SHOW_CARVING\s*=\s*True\b' -Quiet){
    $sets.Palace+='Lapidary'
}
$continuous=$sets.Palace + @('HeadlandWalk','HeadlandDusk','HeadlandTurn','InnWalk','WineWalk',
                             'GardenWalk','ChapelYard','WalkFilm','ManganaWalk','ManganaDusk',
                             'Moorings','Boarding')
# Compare the recorded palace lenses separately from the connected walks.
$sets.Palace+='PalaceFlight'
# The comparison tower and moving chain are in the full city. The
# First Hill skyline has a static fort. Keep its GalataRoad sightline.
# Never infer a suite from a missing actor or a failed walk.
$comparison=@('GalataShow','GalataChain')
$hillWalks=@('FirstHillToSea','FromBoukoleon','DaphneThreshold','DaphneCircuit','DaphneDusk',
             'ChurchStair','GuardRound','KitchenDescent')
if($Suite -eq 'FirstHill'){
    $sets.Shore=@($sets.Shore | Where-Object {$_ -notin $comparison})
    $sets['EastGardens']=$hillWalks+@('SluiceWalk','ShoreHours')
    $continuous+=$hillWalks
}elseif($Suite -eq 'FirstHillLinks'){
    # Run first_hill_links.py after baking the district and campaign.
    $continuous=@('HomeWalk','HomeDusk','StableWalk','GeorgeWalk','HomeToMilion','MilionToHome',
                  'MilionToSea','SeaToMilion','PalaceRoundTrip','BasilicaApproach','Racecourse')
    $sets=[ordered]@{FirstHillLinks=$continuous}
}elseif($Suite -eq 'Galata'){
    $sets=[ordered]@{Galata=@('GalataShow','GalataRoad','GalataChain')}
}
$plan=foreach($name in $sets.Keys){
    if($Suite -notin 'All','FirstHill' -and $name -ne $Suite){continue}
    foreach($route in $sets[$name]){
        $path=Join-Path $RouteFolder "$route.json"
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
        if($route -in 'FirstHillToSea','FromBoukoleon'){
            $dusk=$route -eq 'FromBoukoleon'
            if($metres -lt 1100 -or @($poses | Where-Object {$_[8] -ne $dusk}).Count){
                throw "Check the distance and hour of $route"
            }
        }
        if($route -in 'GateCrossing','GateLamps','HeadlandWalk','HeadlandDusk','HeadlandTurn','ManganaWalk','ManganaDusk'){
            if($poses[0][1] -ne $poses[-1][1] -or $poses[0][2] -ne $poses[-1][2]){
                throw "$route must return to its starting point"
            }
        }
        if($route -in 'Enclosure','EnclosureDusk'){
            $evening=$route -eq 'EnclosureDusk'
            $visits=@('FromChurch','Threshold','Watch','GardenDoor','AudienceHall','Throne','Return',
                      'GateReverse','BronzeReverse','InnerReverse','OuterReverse','Senate','Church')
            $next=0
            $turns=foreach($pose in $poses){
                if($pose[8] -ne $evening){throw "Check the hour at $($pose[0]) in $route"}
                if($next -lt $visits.Count -and $pose[0] -eq $visits[$next]){$next++}
                $pose[0..7] -join '|'
            }
            # The two church marks in the survey are a few millimetres apart.
            if($next -ne $visits.Count -or $metres -lt 400 -or
               [math]::Abs($poses[0][1]-$poses[-1][1]) -gt .05 -or
               [math]::Abs($poses[0][2]-$poses[-1][2]) -gt .05){
                throw "Check the path from the church to the throne and back in $route"
            }
            if(!$evening){$palaceDay=$turns -join ';'}
            elseif(($turns -join ';') -ne $palaceDay){throw 'The two Enclosure paths differ'}
        }
        if($route -in 'ManganaWalk','ManganaDusk'){
            $evening=$route -eq 'ManganaDusk'
            $tags=@($poses|ForEach-Object {$_[0]})
            if($metres -lt 1400 -or 'Mangana' -notin $tags -or 'Landing' -notin $tags -or 'Postern' -notin $tags){
                throw "Expected an uninterrupted trip to the landing and back in $route"
            }
            foreach($pose in $poses){
                if($pose[8] -ne $evening){throw "Check the hour at $($pose[0]) in $route"}
            }
        }
        if($route -eq 'Landmarks' -and ($poses.Count -ne 11 -or $poses[-1][0] -ne 'Cargo')){
            throw 'Regenerate all map landmarks with the Mangana destination'
        }
        if($route -eq 'GalataShow'){
            if($poses.Count -ne 15 -or $placements -ne 15){throw 'Expected the three sets of five Galata cameras'}
            for($i=0;$i -lt 5;$i++){
                $label=$poses[$i][0]
                if($poses[$i+5][0] -ne "Early$label" -or $poses[$i+10][0] -ne "Dusk$label" -or
                    $poses[$i][8] -or $poses[$i+5][8] -or !$poses[$i+10][8]){
                    throw "Check the dates and light for Galata $label"
                }
            }
        }
        if($route -eq 'PalaceFlight'){
            $order='Courts Margin Entry Yard Gallery NorthFace Ranges Dusk'
            if($placements -ne 8 -or (($poses|ForEach-Object {$_[0]}) -join ' ') -ne $order -or
               $poses[0][8] -or !$poses[7][8] -or (($poses[0][1..5] -join '|') -ne ($poses[7][1..5] -join '|')) -or
               (($poses|ForEach-Object {$_[9]}) -join ' ') -ne '82 82 82 82 69 68 78 82'){
                throw 'Check the PalaceFlight view order, lenses and matched dusk camera'
            }
        }
        if($route -eq 'DockShift'){
            $order='AtWork Hoop Mallet Brushing Arrival Bale Cargo YardGame Tag Clean GardenGame GardenSweep Water OrchardWatch NightMarket Rest Quiet Watch Daybreak'
            if($placements -ne 19 -or (($poses|ForEach-Object {$_[0]}) -join ' ') -ne $order){
                throw 'Regenerate the landing work and torch watch at the nineteen DockShift stops'
            }
        }
        if($route -in 'LampRange','WatchLight'){
            $order=if($route -eq 'LampRange'){'Gate54 Gate42 Gate32 Gate26 Gate22 Gate12 Gate8'}
                   else{'Jetty Pier Apron Threshold Yard Off Relit Lane11 Lane7 Lane3 Morning Manual'}
            if($placements -ne $poses.Count -or (($poses|ForEach-Object {$_[0]}) -join ' ') -ne $order){
                throw "Regenerate the torch and lamp comparisons for $route"
            }
        }
        if($route -in 'AreaRun','GalataChain'){
            $order=if($route -eq 'AreaRun'){'Landing SamePier TooSoon Road Passing Return Gardens AlreadySeen'}
                   else{'Open Raise Raised ClosedWide Lower Reverse Release OpenAgain'}
            if($placements -ne 8 -or (($poses|ForEach-Object {$_[0]}) -join ' ') -ne $order){
                throw "Check all eight stops and reversals for $route"
            }
        }
        # PotteryReview.cpp uses two placements for a 19-step physics
        # sequence. Its Leg field counts actions, not camera positions.
        $expectedSteps=$poses.Count
        if($route -in $markets){
            if($poses.Count -ne 2 -or $placements -ne 2){throw 'Check shop and remote market placements'}
            $expectedSteps=19
        }
        if($route -eq 'SeaDrop'){
            if($poses.Count -ne 1 -or $poses[0][0] -ne 'Rail'){throw 'Missing rail above the water'}
            $expectedSteps=11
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
if($Suite -in 'FirstHill','FirstHillLinks','Galata'){
    $stamp=Get-Content -LiteralPath "$folder/RegiaBuild.json" -Raw -Encoding UTF8 | ConvertFrom-Json
    $expected=if($Suite -eq 'Galata'){'HagiaSophia'}else{'FirstHill'}
    if($stamp.level -cne $expected -or $stamp.shipping_sha256 -ne (Get-FileHash -LiteralPath $game).Hash){
        throw "Use a verified $expected game for -Suite $Suite"
    }
}
$paks=Join-Path $folder 'Regia/Content/Paks'
function Get-DistrictPackageHashes {
    # UE's staged maps and models can change without relinking the exe.
    foreach($file in Get-ChildItem -LiteralPath $paks -File | Sort-Object Name){
        if($file.Extension -in '.pak','.utoc','.ucas'){
            "$($file.Name) $((Get-FileHash -LiteralPath $file.FullName).Hash)"
        }
    }
}
$content=@(Get-DistrictPackageHashes)
if(!$content.Count){throw 'No packaged district content found'}
$target=Join-Path $root "Checks/$Group"
if(Test-Path -LiteralPath $target){throw "Choose a new group. Already exists at $target"}
$report=[ordered]@{
    executable=(Get-FileHash -LiteralPath $game).Hash
    content=$content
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
        $launchError=$null
        try{
            & "$PSScriptRoot/PackagedTest.ps1" -Folder $folder -Label $Group -Route $route -RouteFolder $RouteFolder `
                -GroundOnly -CheckCrowd -Fps 30 -Direct -Shoulder:($route -in 'EnclosureDusk','FirstHillToSea')|Out-Host
        }catch{
            if(!(Test-Path -LiteralPath $log)){throw}
            $launchError=$_.Exception.Message
        }
        $copy=Join-Path $target "Saved/DistrictReview/$route.json"
        if((Get-FileHash -LiteralPath $copy).Hash -ne $entry.sha256){throw "Route changed during $Group"}
        $data=@{}
        foreach($line in Get-Content -LiteralPath $log -Encoding UTF8){
            if($line -match '^([A-Za-z0-9]+)=(.*)$'){$data[$Matches[1]]=$Matches[2].Trim()}
        }
        foreach($key in 'comment','stops','metres','maxFloorErrorCm','maxAirborneSec','contactFrames',
                        'firstHill','footfalls','greetingChecks','hillShutters','hillPeakShut','hillReopened','hillRemainingShut',
                        'peakResidents','shortestArmCm','orders','portraitGaps','grabs','throws','drops',
                        'pushes','smashes','peakPieces','pieces','carryMissCm','thirdPerson','waits',
                        'movingActors','nearestSolidCm','longestStallSec','auditSamples',
                        'waterEntries','sunken','ripples','boat0','boat1','boat2','boat3',
                        'bedGapCm','claySpeedCmSec','wetCells','solidCells','waterSteps','clippedHeights',
                       'cooperStrikes','sweepingFrames','baleFrames','pitcherFrames','baleMetres','pitcherMetres',
                       'fieldUploads','peakWaveCm','travelMetres','foam','spray','landed','heardEntries','areaTitles'){
            if($data.ContainsKey($key)){$result[$key]=$data[$key]}
        }
        if($launchError){
            foreach($key in $data.Keys){if($key -match '^nearby\d+$'){$result[$key]=$data[$key]}}
            throw "$launchError. $($data.comment)"
        }
        if($data.passed -ne '1' -or [int]$data.stops -ne $entry.expectedSteps){
            throw "Expected $($entry.expectedSteps) steps, received $($data.stops)"
        }
        if($Suite -in 'FirstHill','FirstHillLinks' -and $data.firstHill -ne '1'){throw 'Missing First Hill map'}
        if($Suite -eq 'FirstHillLinks'){
            if([double]$data.metres -lt .94*$entry.plannedMetres){throw 'Walk ended short of the planned distance'}
            if($route -in 'HomeWalk','HomeDusk' -and
               ($data.homeSpawn -ne '1' -or $data.homeReturn -ne '1' -or $data.homeWorkers -ne '3' -or $data.residentSpectres -ne '0')){
                throw 'Check the loft, shop and quiet return home'
            }
        }
        if($route -eq 'WellGreetings' -and [int]$data.greetingChecks -ne $entry.expectedSteps){
            throw 'Incomplete well conversations'
        }
        if($route -in $hillWalks){
            if([int]$data.footfalls -le 0 -or [double]$data.metres -lt .85*$entry.plannedMetres -or
               $data.contactFrames -ne '0' -or $data.portraitGaps -ne '0' -or
               !$data.maxAirborneSec -or [double]$data.maxAirborneSec -ne 0 -or
               !$data.maxFloorErrorCm -or [double]$data.maxFloorErrorCm -gt 15){
                throw "Inspect the ground and residents on $route"
            }
            if($route -eq 'FirstHillToSea' -and $data.thirdPerson -ne '1'){throw 'Missing shoulder camera to the sea'}
            if($route -eq 'FromBoukoleon' -and $data.thirdPerson -ne '0'){throw 'Missing eye-level return'}
        }
        if($route -eq 'ShoreHours' -and ([int]$data.hillShutters -le 0 -or $data.hillPeakShut -ne $data.hillShutters -or
           $data.hillReopened -ne $data.hillShutters -or $data.hillRemainingShut -ne '0')){
            throw 'Incomplete closing and reopening round'
        }
        if($route -eq 'AreaRun' -and $data.areaTitles -ne '2'){
            throw 'Expect two distinct discovery notices at Mangana and the gardens'
        }
        if($route -in $markets -and ($data.grabs -ne '2' -or $data.throws -ne '1' -or
            $data.drops -ne '1' -or $data.pushes -ne '1' -or [int]$data.smashes -lt 1 -or
            [int]$data.peakPieces -lt 5 -or $data.pieces -ne '0')){
            throw 'Check pickup, throw, drop, push, fracture and reset evidence'
        }
        if($route -eq 'SeaDrop'){
            if($data.grabs -ne '2' -or $data.throws -ne '2' -or [int]$data.waterEntries -lt 2 -or
               [int]$data.ripples -lt 2 -or $data.comment -notlike 'Floating wood *submerged clay *'){
                throw 'Missing bucket, jug or water impacts'
            }
            if($data.ContainsKey('waterSteps')){
                # The game checks unrounded distances and fluid limits. The
                # report must also demonstrate contact with the seabed and
                # that the displaced water and spray actually moved.
                foreach($key in 'bedGapCm','claySpeedCmSec','peakWaveCm','travelMetres','foam'){
                    if($data[$key] -notmatch '^-?\d+\.\d+$'){throw "Missing sea measurement $key"}
                }
                if([Math]::Abs([double]$data.bedGapCm) -gt 8 -or [double]$data.claySpeedCmSec -gt 6 -or
                   [int]$data.waterSteps -le 0 -or [int]$data.wetCells -le 0 -or $data.clippedHeights -ne '0' -or
                   [int]$data.spray -le 80 -or $data.landed -ne $data.spray -or
                   [double]$data.travelMetres -lt 1.1 -or [double]$data.peakWaveCm -lt .7 -or [double]$data.foam -lt .12){
                    throw 'Check the seabed landing, displacement and returning spray'
                }
            }else{
                Write-Warning 'Earlier water model. This test covers flotation and moorings only.'
            }
            # BoatsReady checks the unrounded floats before printing this report.
            # Require all four series with actual motion and no emergency resets.
            foreach($key in 'boat0','boat1','boat2','boat3'){
                if($data[$key] -notmatch '^samples (\d+), heave ([\d.]+) cm, tilt ([\d.]+) deg, drift [\d.]+ cm, eye error [\d.]+ cm, peak speed [\d.]+ cm/s, recoveries 0$' -or
                   [int]$Matches[1] -lt 24 -or [double]$Matches[2] -le 0 -or [double]$Matches[3] -le 0){
                    throw "Check wave response and moorings for $key"
                }
            }
        }
        if($route -in $continuous -and (!$data.metres -or [double]$data.metres -le 0)){
            throw 'Missing walked distance'
        }
        if($route -in 'WalkHouses','ManganaWalk','ManganaDusk','Moorings','Boarding','Enclosure','EnclosureDusk'){
            if($data.contactFrames -ne '0' -or [int]$data.auditSamples -le 0){throw 'Inspect crowd clearance'}
            if([double]$data.metres -lt .85*$entry.plannedMetres){throw 'Unexpectedly short walk'}
        }
        if(($route -like '*Shoulder' -or $route -eq 'EnclosureDusk') -and $data.thirdPerson -ne '1'){
            throw 'Missing shoulder camera'
        }
        if($route -eq 'Enclosure' -and $data.thirdPerson -ne '0'){throw 'Missing eye-level camera'}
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
$report.packageUnchanged=(Get-FileHash -LiteralPath $game).Hash -eq $report.executable -and
    ($content -join '|') -eq (@(Get-DistrictPackageHashes) -join '|')
$report.passed=$failed.Count -eq 0 -and $report.packageUnchanged
$report|ConvertTo-Json -Depth 5|Set-Content -LiteralPath $record -Encoding UTF8
if(!$report.passed){throw "Inspect the package and $($failed.Count) failed routes in $record"}
Write-Output "Verified $($plan.Count) routes in $record"
