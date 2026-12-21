# Optional read-only audit of one native review against the current checkout.
# This script never starts Unreal or writes to the review.
# .\YardEvidence.ps1 -Shot TestPad -Group Exercise
# .\YardEvidence.ps1 -Shot TestKnot -ResultFile .\result.txt -Portuguese
# .\YardEvidence.ps1 -Shot TestVisit -Group Archive -AllowPreMangana
[CmdletBinding(DefaultParameterSetName='Review')]
param(
    [Parameter(Mandatory)][ValidateSet('Check','TestPad','TestVisit','TestBench','TestKnot','TestGalata','TestHunt','TestPause','TestWarnings')][string]$Shot,
    [Parameter(Mandatory,ParameterSetName='Review')][ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Group,
    [Parameter(ParameterSetName='Review')][string]$YardRoot,
    [Parameter(Mandatory,ParameterSetName='File')][string]$ResultFile,
    [Parameter(Mandatory,ParameterSetName='Report')][AllowEmptyCollection()][string[]]$Report,
    [Parameter(ParameterSetName='File')][Parameter(ParameterSetName='Report')][switch]$Portuguese,
    [Parameter(ParameterSetName='File')][Parameter(ParameterSetName='Report')][switch]$LogicOnly,
    [switch]$AllowPreMangana,
    [string]$District
)
$ErrorActionPreference='Stop'
if(!$District){$District=Split-Path -Parent $PSScriptRoot}
if($AllowPreMangana -and $Shot -ne 'TestVisit'){throw '-AllowPreMangana applies to TestVisit only.'}
if($PSCmdlet.ParameterSetName -eq 'Review'){
    # Arguments follow the disposable profile. Source catalogues and the
    # editor's fallback Saved folder still belong to the original project.
    if(!$YardRoot){$YardRoot=Join-Path $District 'Checks/Yard'}
    $folder=Join-Path $YardRoot "$Group/$Shot"
    $flags=@(Get-Content -LiteralPath "$folder/arguments.txt")
    if($flags -notcontains "-YardFilm=$Shot" -or $flags -notcontains "-YardGroup=$Group"){
        throw "Capture arguments disagree with $Group/$Shot."
    }
    $Portuguese=$flags -contains '-YardPT'
    $LogicOnly=$flags -contains '-nullrhi'
    if($Portuguese -ne ($flags -contains '-PT')){throw "Language flags disagree in $folder."}
    $relative="Saved/DistrictReview/Yard/$Group/$Shot/result.txt"
    $ResultFile=Join-Path $folder $relative
    if(!(Test-Path -LiteralPath $ResultFile -PathType Leaf)){$ResultFile=Join-Path $District $relative}
}
if($PSCmdlet.ParameterSetName -eq 'Report'){$ResultFile='in-memory report'}
else{$Report=Get-Content -LiteralPath $ResultFile -Encoding UTF8}
$lines=@($Report|Where-Object {-not [string]::IsNullOrWhiteSpace($_)})
function Stop-YardReview([string]$Detail){
    throw "$Shot evidence mismatch. $Detail Compare the capture with this checkout. Inspect $ResultFile."
}
function Assert-YardLine([string]$Pattern){
    if(@($lines -match $Pattern).Count -ne 1){Stop-YardReview "Expected exactly one '$Pattern'."}
}
function Get-YardIds([string]$File,[string]$Call,[int]$Minimum){
    $source=Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $District "Source/Regia/$File")
    $source=$source -replace '(?m)//[^\r\n]*',''
    $ids=@([regex]::Matches($source,'\b'+$Call+'\s*\(\s*"(\w+)"')|ForEach-Object {$_.Groups[1].Value})
    if($ids.Count -lt $Minimum -or @($ids|Sort-Object -Unique).Count -ne $ids.Count){
        throw "Cannot identify the $Call catalogue in $File. Review the source layout before auditing this report."
    }
    return $ids
}

$failure=@($lines -match '^FAILED')
if($failure){Stop-YardReview ($failure -join ', ')}
$end=if($Shot -eq 'Check'){'success=1'}else{'complete=1'}
if(@($lines -match '^(success|complete)=').Count -ne 1 -or $lines[-1] -ne $end){
    Stop-YardReview "Expected one final '$end'."
}

# The native map chooses the pause route. Old full-district reviews have
# no map line. Never infer a route from whichever actions happen to pass.
$hillPause=$false
if($Shot -in 'TestPause','TestWarnings'){
    $maps=@($lines -match '^UI map\b')
    if($maps.Count -gt 1 -or ($maps.Count -eq 1 -and $maps[0] -cnotin 'UI map v1 FirstHill','UI map v1 HagiaSophia')){
        Stop-YardReview 'Expected one supported map stamp or an unmarked legacy district.'
    }
    $hillPause=$maps -ccontains 'UI map v1 FirstHill'
}

if($Shot -eq 'Check'){
    # Several native suites run outside the aggregate counter. An older
    # package can report 292 checks and omit the uncut rehearsal.
    foreach($pattern in @(
        '^Yard menu: .+ passed\.$','^Yard audio cases=[1-9]\d* .+ stereo=1 repeat=1$',
        '^Hunt audio cases=(9[4-9]|\d{3,}) distinct=1 timing=1$',
        '^Combat study: .+ passed\.$','^Blue Knot: .+ passed\.$',
        '^Blue Knot balance geometry: [1-9]\d* triangles in [1-9]\d* sections\.$',
        '^Blue Knot threads geometry: [1-9]\d* triangles in [1-9]\d* sections\.$',
        '^court 0 paving=1089 camera=256 deltaCm=\d+(\.\d+)? blocked=0$',
        '^court 1 paving=1089 camera=256 deltaCm=\d+(\.\d+)? blocked=0$'
    )){Assert-YardLine $pattern}
    $rehearsal=@($lines -match '^PASS rehearsal ')
    if($rehearsal.Count -ne 1 -or
       $rehearsal[0] -notmatch '^PASS rehearsal frames=([1-9]\d*) hits=(\d+)/(\d+) parries=\d+/\d+$' -or
       [int]$Matches[1] -gt 2100 -or ([int]$Matches[2]+[int]$Matches[3]) -lt 1){
        Stop-YardReview 'Expected a completed duel rehearsal with at least one hit.'
    }

    $weapons=@(Get-YardIds 'YardKit.cpp' 'Weapon' 11)
    $classes=@(Get-YardIds 'YardTrees.cpp' 'Build' 6)
    $levels=@(Get-YardIds 'YardTrees.cpp' 'Level' 3)
    $seen=@{}
    foreach($row in ($lines -match '^weapon ')){
        if($row -notmatch '^weapon (\w+) damage=\d+(?:\.\d+)? speed=\d+(?:\.\d+)? reach=\d+$' -or
           $Matches[1] -notin $weapons -or $seen.ContainsKey($Matches[1])){
            Stop-YardReview "Unexpected or duplicate weapon check '$row'."
        }
        $seen[$Matches[1]]=$true
    }
    if($seen.Count -ne $weapons.Count){Stop-YardReview "Expected $($weapons.Count) distinct weapon checks."}

    # Three levels and six classes give 108 ordered pairings. A finished
    # report needs every pairing and an actual winner in every row. Check
    # the score against the rows without prescribing who should win a bout.
    $needed=$levels.Count*$classes.Count*$classes.Count
    $totals=@($lines -match '^checks=')
    if($totals.Count -ne 1 -or $totals[0] -notmatch '^checks=(\d+) duels=(\d+) finished=(\d+) attackerWins=(\d+)$'){
        Stop-YardReview 'Missing or malformed summary.'
    }
    $count=[int]$Matches[1]
    $victories=[int]$Matches[4]
    if($count -lt 292 -or [int]$Matches[2] -ne $needed -or [int]$Matches[3] -ne $needed){
        Stop-YardReview "Expected at least 292 checks and $needed finished duels. Saw $totals."
    }
    $seen=@{}
    $wins=0
    foreach($row in ($lines -match '^duel ')){
        if($row -notmatch '^duel (\w+) (\w+) (\w+) \d+(\.\d+)? winner=([01])$' -or
           $Matches[1] -notin $levels -or $Matches[2] -notin $classes -or $Matches[3] -notin $classes){
            Stop-YardReview "Unexpected or unfinished duel '$row'."
        }
        $key="$($Matches[1]) $($Matches[2]) $($Matches[3])"
        if($seen.ContainsKey($key)){Stop-YardReview "Duplicate matchup '$key'."}
        $seen[$key]=$true
        if($Matches[5] -eq '0'){$wins++}
    }
    if($seen.Count -ne $needed){Stop-YardReview "Expected $needed distinct duels, found $($seen.Count)."}
    if($wins -ne $victories){Stop-YardReview "Summary claims $victories attacker wins, found $wins."}
    $catalogue=Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $District 'Source/Regia/YardHunt.cpp')
    $species=@([regex]::Matches($catalogue,'(?m)^\s*\{\s*"(\w+)"\s*,\s*"\w+"\s*,\s*"\w+"') |
        ForEach-Object {$_.Groups[1].Value})
    if($species.Count -lt 4 -or @($species|Sort-Object -Unique).Count -ne $species.Count){
        throw 'Cannot identify the species in YardHunt.cpp. Check the roster layout.'
    }
    $expectedHunts=$levels.Count*$classes.Count*$species.Count
    $hunts=@{}
    $players=0
    foreach($row in ($lines -cmatch '^hunt ')){
        if($row -notmatch '^hunt (\w+) (\w+) (\w+) \d+(?:\.\d+)? winner=([01]) moves=[1-9]\d*$' -or
           $Matches[1] -notin $levels -or $Matches[2] -notin $classes -or $Matches[3] -notin $species){
            Stop-YardReview "Unexpected or unfinished hunt '$row'."
        }
        $key="$($Matches[1]) $($Matches[2]) $($Matches[3])"
        if($hunts.ContainsKey($key)){Stop-YardReview "Duplicate hunt '$key'."}
        if($Matches[4] -eq '0'){$players++}
        $hunts[$key]=$true
    }
    if($hunts.Count -ne $expectedHunts){Stop-YardReview "Expected $expectedHunts distinct hunts, found $($hunts.Count)."}
    $summary=@($lines -match '^huntChecks=')
    if($summary.Count -ne 1 -or
       $summary[0] -notmatch "^huntChecks=([1-9]\d*) hunts=$expectedHunts finished=$expectedHunts hunterWins=$players$" -or
       [int]$Matches[1] -lt 2*$expectedHunts -or $players -le 0 -or $players -ge $expectedHunts){
        Stop-YardReview 'Missing or inconsistent hunt summary.'
    }
    Write-Output "Verified $count checks, $needed duels, $expectedHunts hunts, both courts and the duel rehearsal in $ResultFile"
    return
}

if($Shot -eq 'TestWarnings'){
    if($LogicOnly){Stop-YardReview 'Expected rendered warning frames.'}
    if($PSCmdlet.ParameterSetName -eq 'Review'){
        foreach($flag in '-YardFrames=402','-NoYardSave','-RenderOffscreen','-unattended','-NoSound'){
            if($flags -notcontains $flag){Stop-YardReview "Missing warning rehearsal flag $flag."}
        }
    }
    $storage=@($lines -match '^fixture preferences ')
    if(($storage -join ',') -cne 'fixture preferences refused,fixture preferences restored'){
        Stop-YardReview 'Expected an isolated storage refusal and recovery.'
    }
}

# Check the two raw camera observations independently of the game's
# expected column. A 125% stick setting must not scale the mouse.
if($Shot -eq 'TestPause'){
    # A review declares its length even if an old executable missed the
    # extra actions. Standalone reports carry the clock and action numbers.
    $extendedPause=if($PSCmdlet.ParameterSetName -eq 'Review'){
        $flags -contains '-YardFrames=576'
    }else{
        @($lines -match '^(menu f=|PASS )(45[6-9]|4[6-9]\d|5\d\d) ').Count -gt 0
    }
    if($extendedPause){
        Assert-YardLine '^menu f=490 open=1 paused=1 row=0 page=2 trigger=0 mouse=100 time=\d+\.\d+$'
        Assert-YardLine '^menu f=560 open=1 paused=1 row=0 page=4 trigger=0 mouse=100 time=\d+\.\d+$'
    }
    if($hillPause){
        Assert-YardLine '^menu f=290 open=1 paused=1 row=1 page=4 trigger=0 mouse=100 time=\d+\.\d+$'
    }
    $probes=@($lines -match '^mouse ')
    if($probes.Count -ne 2){Stop-YardReview 'Expected two mouse observations.'}
    for($i=0;$i -lt 2;$i++){
        $pair='(-?\d+\.\d{4}),(-?\d+\.\d{4})'
        if($probes[$i] -notmatch "^mouse input=$pair observed=$pair expected=$pair$"){
            Stop-YardReview 'Malformed mouse observation.'
        }
        $scale=if($i -eq 0){1.05}else{1.0}
        $vertical=if($i -eq 0){-1.0}else{1.0}
        $yaw=[double]$Matches[1]*.135*$scale
        $pitch=[double]$Matches[2]*.124*$scale*$vertical
        if($yaw -le .01 -or $pitch*$vertical -le .01 -or
           [Math]::Abs([double]$Matches[3]-$yaw) -gt .0021 -or
           [Math]::Abs([double]$Matches[4]-$pitch) -gt .0021 -or
           [Math]::Abs([double]$Matches[5]-$yaw) -gt .0001 -or
           [Math]::Abs([double]$Matches[6]-$pitch) -gt .0001){
            Stop-YardReview 'Mouse response disagrees with sensitivity or inversion.'
        }
    }
    # Check the street, nave and training pause windows against world time.
    foreach($first in 10,210,370){
        $last=if($first -eq 10){100}elseif($first -eq 210){240}else{380}
        $clock=$null
        for($frame=$first;$frame -le $last;$frame+=10){
            $percent=if($frame -ge 30 -and $frame -lt 240){105}else{100}
            $samples=@($lines -match "^menu f=$frame ")
            if($samples.Count -ne 1 -or
               $samples[0] -notmatch "^menu f=$frame open=1 paused=1 .+ mouse=$percent time=(\d+\.\d+)$"){
                Stop-YardReview "Invalid pause sample at frame $frame."
            }
            if($clock -and $Matches[1] -ne $clock){Stop-YardReview "Time advanced during pause at frame $frame."}
            $clock=$Matches[1]
        }
    }
}

# Scope the Check(...) calls to one native function or branch, including
# multiline conditions and multiple actions on the same line. Distinguish a
# change in source layout from a bad report so a reviewer can update the tool.
$entry=@{
    TestPause='void\s+FRegiaPause::Rehearse\s*\([^)]*\)'
    TestWarnings='static\s+void\s+RehearseWarnings\s*\([^)]*\)'
    TestPad='void\s+FYardMenu::TestPad\s*\([^)]*\)'
    TestVisit='else\s+if\s*\(\s*Visit\s*\)'
    TestGalata='else\s+if\s*\(\s*FilmShot\s*==\s*"TestGalata"\s*\)'
    TestHunt='else\s+if\s*\(\s*FilmShot\s*==\s*"TestHunt"\s*\)'
    TestBench='else\s+if\s*\(\s*FilmShot\s*==\s*"TestBench"\s*\)'
    TestKnot='else\s+if\s*\(\s*FilmShot\s*==\s*"TestKnot"\s*&&\s*Journal\s*\)'
}
$file=if($Shot -eq 'TestPad'){'YardMenu.cpp'}elseif($Shot -in 'TestPause','TestWarnings'){'PauseTest.cpp'}else{'YardCapture.cpp'}
$code=Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $District "Source/Regia/$file")
$block=[regex]::Match($code,'(?ms)^([ \t]*)'+$entry[$Shot]+'\s*\{.*?^\1\}').Value
$block=$block -replace '(?m)//[^\r\n]*',''
$pattern=if($Shot -eq 'TestKnot'){'\bCheck\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)\s*;'}
         elseif($Shot -in 'TestPause','TestWarnings'){
             # An optional second label describes the local action at the same frame.
             $call=if($Shot -eq 'TestPause'){'Expect'}else{'Check'}
             '\b'+$call+'\s*\(\s*(\d+)\s*,[^;]*?TEXT\s*\(\s*"([^"]+)"\s*\)\s*(?:,\s*TEXT\s*\(\s*"([^"]+)"\s*\)\s*)?\)\s*;'
         }
         else{'\bCheck\s*\(\s*(\d+)\s*,[^;]*?TEXT\s*\(\s*"([^"]+)"\s*\)\s*\)\s*;'}
$actions=[regex]::Matches($block,$pattern)
$calls=if($Shot -eq 'TestPause'){'\bExpect\s*\(\s*(?!F\b)\d+'}else{'\bCheck\s*\('}
if(!$actions.Count -or $actions.Count -ne [regex]::Matches($block,$calls).Count){
    throw "Cannot identify the $Shot actions in $file. Review the source layout before auditing this report."
}
$expected=@(
    if($Shot -eq 'TestWarnings'){'PASS arrival skiff and reader'}
    foreach($action in $actions){
        $frame=$action.Groups[1].Value
        $label=$action.Groups[2].Value
        if($Shot -eq 'TestPause' -and [int]$frame -ge 456){continue}
        if($Shot -eq 'TestPause' -and $frame -eq '412' -and $LogicOnly){continue}
        if($Shot -eq 'TestKnot'){"PASS frame=$frame expected=$label stage=$label"}
        elseif($hillPause -and $action.Groups[3].Success){"PASS $frame $($action.Groups[3].Value)"}
        else{"PASS $frame $label"}
        if($Shot -eq 'TestPause' -and $label -eq 'prepare isolated defence'){
            'PASS 118 saved sensitivity and inverted mouse move the camera'
        }
    }
    if($Shot -eq 'TestPause'){
        'PASS 450 default mouse moves the camera'
        'PASS pause controls'
        if($extendedPause){
            foreach($action in $actions){
                if([int]$action.Groups[1].Value -ge 456){
                    $label=if($hillPause -and $action.Groups[3].Success){$action.Groups[3].Value}else{$action.Groups[2].Value}
                    "PASS $($action.Groups[1].Value) $label"
                }
            }
        }
    }
    if($Shot -eq 'TestWarnings'){'PASS warning controls'}
    if($Shot -eq 'TestKnot'){
        if($Portuguese){'PASS equipped=Knot'}else{'PASS equipped=Balance'}
    }
)
$actual=@($lines -match '^PASS ')
if($Shot -eq 'TestVisit'){
    # A complete older visit stops at the journal. Never excuse a partial
    # map transition or missing earlier clock / menu assertions.
    $archive=@($expected -notmatch '^PASS (11|24|277|279|311|354|356|359) ')
    if($AllowPreMangana -and $actual.Count -le 19 -and $archive.Count -eq 19 -and
       $archive[18] -eq 'PASS 351 close journal'){
        $expected=$archive
        Write-Warning 'Reviewing a pre-Mangana archive. Map transfer, held B and torch choices were absent.'
    }else{
        foreach($marker in '354 open city map','356 map B selects Mangana','359 on foot at Mangana'){
            if($expected -notcontains "PASS $marker"){
                throw "The native TestVisit source lacks '$marker'. Check the checkout used for review."
            }
        }
    }
}
for($i=0;$i -lt [Math]::Max($expected.Count,$actual.Count);$i++){
    # FName spelling in a reward can vary in case. Require the ordered list,
    # since a single last-action marker would also accept a stale mixed-input run.
    $want=if($i -lt $expected.Count){$expected[$i]}else{'end of actions'}
    $seen=if($i -lt $actual.Count){$actual[$i]}else{'end of actions'}
    if($want -ne $seen){
        Stop-YardReview "Expected '$want', saw '$seen' ($($actual.Count)/$($expected.Count) actions)."
    }
}
Write-Output "Verified $($actual.Count) ordered $Shot actions in $ResultFile"
