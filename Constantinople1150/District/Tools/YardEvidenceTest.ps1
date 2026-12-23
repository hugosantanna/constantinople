# Offline tests for YardEvidence.ps1. All reports are synthetic, in memory
# and deliberately independent of the reviewer's native source parser.
[CmdletBinding()]
param([string]$District)
$ErrorActionPreference='Stop'
if(!$District){$District=Split-Path -Parent $PSScriptRoot}
$reviewer=Join-Path $PSScriptRoot 'YardEvidence.ps1'
$script:Cases=0
function Test-YardReport {
    param(
        [string]$Shot,[string[]]$Rows,[string]$Reject='',
        [switch]$Portuguese,[switch]$AllowPreMangana,[switch]$LogicOnly
    )
    $script:Cases++
    try{
        $result=& $reviewer -Shot $Shot -Report $Rows -District $District -Portuguese:$Portuguese -AllowPreMangana:$AllowPreMangana -LogicOnly:$LogicOnly -WarningAction SilentlyContinue
    }catch{
        if(!$Reject -or $_.Exception.Message -notmatch $Reject){throw}
        return
    }
    if($Reject){throw "Case $script:Cases accepted invalid $Shot evidence. Expected '$Reject'."}
    if($result -notlike 'Verified *'){throw "Case $script:Cases did not verify $Shot."}
}
function New-YardActions([string[]]$Labels){
    foreach($label in $Labels){"PASS $label"}
    'complete=1'
}

$pad=New-YardActions @(
    '5 on foot','18 pad inventory','27 weapon anchor','35 off hand anchor','43 inspect fitted shield',
    '49 right stick turns and zooms the inspection camera','53 try round shield without equipping',
    '56 right stick returns the orbit','59 inspect fitted shield in orbit','62 equip shield in place',
    '64 back leaves inspection in inventory','70 spells without stale notice',
    '78 inspect spell destination','86 swap spell bindings','92 talents','117 inspect training mode',
    '124 choose free practice','140 begin with chosen gear','151 R3 swaps combat shoulder',
    '171 Q restores combat shoulder','211 hold guard','217 pause clears held input',
    '233 resume without guard','244 cast with up','264 keep bout','273 inspect bearded axe',
    '281 inspect with keyboard','282 next bout equipment','285 escape leaves inspection in inventory',
    '291 return to previous fighter','301 resume without using flask','310 staged loadout retained',
    '320 desktop prompts','333 pad prompts','338 keep the axe equipped while browsing','353 return to walk'
)
$visit=New-YardActions @(
    '9 on foot','11 carry a torch at night','23 inventory','24 stow the street torch in training',
    '30 independent yard daylight','39 talents','52 spells','66 trainer',
    '102 bout','179 advance','196 strike','216 pause for gear','234 close inventory','251 resume',
    '273 return to walk','276 restore sleeping street and clock','277 relight the street torch',
    '279 put out torch on foot','289 alternate entrance','310 return again',
    '311 honour unlit torch after daylight practice','322 open journal','334 accept the case','351 close journal','354 open city map',
    '356 map B selects Mangana','359 on foot at Mangana'
)
$galata=New-YardActions @(
    '15 open city map','31 view the Golden Horn','55 lock yard and journal shortcuts',
    '70 hide later tower','86 move to the fort','99 restore comparison',
    '115 return to the same pavement','131 enter yard after map',
    '158 open journal after yard','178 resume the street'
)
$hunt=New-YardActions @(
    '23 enter isolated yard','42 open training','81 drowned ferryman portrait',
    '123 hollow sentinel portrait','165 mosaic gryphon portrait','207 cistern basilisk portrait',
    '249 ash archer portrait','291 kiln hound portrait','333 bell keeper portrait','348 select both guardians',
    '375 porphyry lion portrait','405 return to solo','429 wrap to first creature','441 wrap back to last creature',
    '450 step back to keeper','459 step back to hound','468 step back to archer','477 choose basilisk',
    '489 return to human preview','504 restore chosen hunt','543 face the chosen creature',
    '636 basilisk casts fire','663 leave hunt on foot'
)
$bench=New-YardActions @(
    '48 study loop','68 freeze','97 step','106 rewind','128 edit','139 alternate','173 reset',
    '186 read preset','203 return to gear','332 live isolation','377 paused bout','408 close on foot'
)
$knot=New-YardActions @(
    'frame=27 expected=2 stage=2','frame=609 expected=3 stage=3',
    'frame=864 expected=4 stage=4','frame=1005 expected=5 stage=5',
    'frame=1080 expected=5 stage=5','frame=1120 expected=6 stage=6','equipped=Balance'
)
$prior=$visit -notmatch '^PASS (11|24|277|279|311|354|356|359) '

Test-YardReport TestPad $pad
Test-YardReport TestVisit $visit
Test-YardReport TestGalata $galata
Test-YardReport TestHunt $hunt
Test-YardReport TestHunt ($hunt -notmatch '^PASS 165 ') '165 mosaic'
Test-YardReport TestHunt ($hunt -notmatch '^PASS 249 ') '249 ash archer'
Test-YardReport TestHunt ($hunt -notmatch '^PASS 291 ') '291 kiln hound'
Test-YardReport TestHunt ($hunt -notmatch '^PASS 333 ') '333 bell keeper'
Test-YardReport TestHunt ($hunt -notmatch '^PASS 348 ') '348 select both'
Test-YardReport TestHunt ($hunt -notmatch '^PASS 375 ') '375 porphyry lion'
Test-YardReport TestHunt ($hunt -notmatch '^PASS 489 ') '489 return to'
Test-YardReport TestHunt ($hunt -replace '636 basilisk','636 sentinel') '636 basilisk'
Test-YardReport TestGalata ($galata -notmatch '^PASS 55 ') '55 lock yard'
Test-YardReport TestGalata ($galata -notmatch '^PASS 115 ') '115 return to'
Test-YardReport TestBench $bench
Test-YardReport TestKnot $knot
Test-YardReport TestKnot ($knot -replace 'equipped=Balance','equipped=knot') -Portuguese

# All of these still have a valid final action and completion marker.
Test-YardReport TestPad ($pad -notmatch '^PASS (49|56|151|171) ') '49 right stick'
Test-YardReport TestPad ($pad -notmatch '^PASS 151 ') '151 R3'
Test-YardReport TestPad ($pad -notmatch '^PASS 338 ') '338 keep the axe'
Test-YardReport TestPad ($pad -replace '171 Q','171 R3') '171 Q'
Test-YardReport TestVisit ($visit -notmatch '^PASS 276 ') '276 restore'
Test-YardReport TestBench ($bench -notmatch '^PASS 97 ') '97 step'
Test-YardReport TestKnot ($knot -notmatch '^PASS frame=1080 ') 'frame=1080'
Test-YardReport TestKnot ($knot -replace 'stage=3','stage=5') 'expected=3'
Test-YardReport TestKnot $knot 'equipped=Knot' -Portuguese

# A partial transfer must never qualify as a complete earlier visit.
Test-YardReport TestVisit $prior '11 carry a torch'
Test-YardReport TestVisit ($visit -notmatch '^PASS 277 ') '277 relight'
Test-YardReport TestVisit ($visit -notmatch '^PASS 311 ') '311 honour' -AllowPreMangana
Test-YardReport TestVisit $prior -AllowPreMangana
Test-YardReport TestVisit ($visit -notmatch '^PASS 359 ') '359 on foot' -AllowPreMangana
Test-YardReport TestVisit ($prior -notmatch '^PASS 30 ') '30 independent' -AllowPreMangana
Test-YardReport TestPad $pad 'applies to TestVisit only' -AllowPreMangana
Test-YardReport TestVisit ($visit -replace 'map B selects Mangana','returned to yard') '356 map B'

$swap=$bench.Clone()
$swap[2],$swap[3]=$swap[3],$swap[2]
Test-YardReport TestBench $swap '97 step'
Test-YardReport TestBench ($bench[0..2]+$bench[2..12]) '106 rewind'
Test-YardReport TestBench ($bench -notmatch '^complete=') 'complete=1'
Test-YardReport TestPad ($pad+'complete=1') 'complete=1'
Test-YardReport TestPad (@('FAILED unsafe controller rehearsal')+$pad) 'FAILED unsafe'

function New-YardCheck([int]$Wins){
    'Yard menu: test passed.'
    'Yard audio cases=12 peak=623 stereo=1 repeat=1'
    'Hunt audio cases=94 distinct=1 timing=1'
    'Combat study: test passed.'
    'Blue Knot balance geometry: 45 triangles in 2 sections.'
    'Blue Knot threads geometry: 135 triangles in 1 sections.'
    'Blue Knot: test passed.'
    $weapons='sword','axe','longsword','mace','staff','spear','bow','longbow','crossbow','emberblade','froststaff'
    foreach($weapon in $weapons){"weapon $weapon damage=21.45 speed=1.1 reach=123"}
    $classes='warden','breaker','scout','lancer','sage','duelist'
    $number=0
    foreach($level in 'easy','regular','expert'){
        foreach($player in $classes){
            foreach($trainer in $classes){
                $winner=[int]($number -ge $Wins)
                "duel $level $player $trainer 19.70 winner=$winner"
                $number++
            }
        }
    }
    "checks=292 duels=108 finished=108 attackerWins=$Wins"
    foreach($level in 'easy','regular','expert'){
        foreach($player in $classes){
            foreach($monster in 'ferryman','sentinel','gryphon','basilisk','archer','hound','keeper','lion'){
                $winner=[int]($level -eq 'expert')
                "hunt $level $player $monster 14.71 winner=$winner moves=8"
            }
        }
    }
    'huntChecks=378 hunts=144 finished=144 hunterWins=96'
    'PASS rehearsal frames=603 hits=2/4 parries=1/0'
    'court 0 paving=1089 camera=256 deltaCm=0.245 blocked=0'
    'court 1 paving=1089 camera=256 deltaCm=0.092 blocked=0'
    'success=1'
}
$check=New-YardCheck 37
Test-YardReport Check $check
Test-YardReport Check (New-YardCheck 73)
Test-YardReport Check ($check -notmatch '^PASS rehearsal ') 'rehearsal'
Test-YardReport Check ($check -replace 'hits=2/4','hits=0/0') 'rehearsal'
Test-YardReport Check ($check -notmatch '^Blue Knot balance') 'balance geometry'
Test-YardReport Check ($check -notmatch '^court 1') 'court 1'
Test-YardReport Check ($check -replace 'blocked=0','blocked=1') 'court 0'
Test-YardReport Check ($check -replace 'weapon mace','weapon staff') 'duplicate weapon'
Test-YardReport Check ($check -notmatch '^weapon longbow ') 'distinct weapon'
Test-YardReport Check ($check -replace 'damage=21\.45','damage=...') 'Unexpected or duplicate'
Test-YardReport Check ($check -replace 'checks=292','checks=291') '292 checks'
Test-YardReport Check ($check -replace 'finished=108','finished=107') '108 finished'
Test-YardReport Check ($check -replace 'duels=108','duels=107') '108 finished'
Test-YardReport Check ($check -replace 'attackerWins=37','attackerWins=36') 'attacker wins'
Test-YardReport Check ($check -notmatch '^duel easy warden scout ') 'distinct duels'
Test-YardReport Check ($check -replace 'easy warden scout','easy warden breaker') 'Duplicate matchup'
Test-YardReport Check ($check -replace 'easy warden scout','easy warden other') 'Unexpected or unfinished'
Test-YardReport Check ($check -replace 'winner=1','winner=-1') 'unfinished duel'
Test-YardReport Check ($check -cnotmatch '^hunt ') '144 distinct hunts'
Test-YardReport Check ($check -notmatch '^hunt easy warden hound ') '144 distinct hunts'
Test-YardReport Check ($check -notmatch '^hunt regular warden keeper ') '144 distinct hunts'
Test-YardReport Check ($check -notmatch '^hunt expert duelist lion ') '144 distinct hunts'
Test-YardReport Check ($check -replace 'scout archer','scout hound') 'Duplicate hunt'
Test-YardReport Check ($check -replace 'scout basilisk','scout gryphon') 'Duplicate hunt'
Test-YardReport Check ($check -replace 'warden gryphon','warden other') 'unfinished hunt'
Test-YardReport Check ($check -replace 'moves=8','moves=0') 'unfinished hunt'
Test-YardReport Check ($check -replace 'hunterWins=96','hunterWins=97') 'hunt summary'
Test-YardReport Check ($check -notmatch '^huntChecks=') 'hunt summary'
Test-YardReport Check ($check -notmatch '^Hunt audio ') 'Hunt audio'
Test-YardReport Check ($check -replace 'Hunt audio cases=94','Hunt audio cases=54') 'Hunt audio'
Test-YardReport Check ($check -replace 'distinct=1','distinct=0') 'Hunt audio'
Test-YardReport Check ($check -replace '^success=1','success=0') 'success=1'
Test-YardReport Check ($check+'success=1') 'success=1'
$pause=@(
    foreach($f in 10,20,30,40,50,60,70,80,90,100,210,220,230,240,370,380){
        $percent=if($f -in 10,20,240,370,380){100}else{105}
        $time=if($f -lt 200){'4.20'}elseif($f -lt 300){'7.53'}else{'10.47'}
        "menu f=$f open=1 paused=1 row=0 page=0 trigger=0 mouse=$percent time=$time"
    }
    'mouse input=2.0000,1.0000 observed=0.2835,-0.1302 expected=0.2835,-0.1302'
    'mouse input=2.0000,1.0000 observed=0.2700,0.1240 expected=0.2700,0.1240'
    New-YardActions @(
        '0 isolated controls profile','12 pause street','24 enter mouse settings',
        '52 independent controls','74 read keys with time stopped','94 quit defaults to cancel',
        '112 street resumes with saved settings','112 prepare isolated defence',
        '118 saved sensitivity and inverted mouse move the camera','137 enter nave',
        '202 defence started','214 controller pauses combat','237 restore defaults',
        '243 combat clock frozen','254 same combat resumes','283 leave requires confirmation',
        '308 leave preserves checkpoint','320 open training privately','329 inventory Start still opens the collection',
        '340 escape returns from collection','358 start training','374 pause clears held guard',
        '389 resume training','400 equipment retains the bout','412 stage a weapon change',
        '422 inventory Back restores the previous fighter','433 resume the original duel from equipment',
        '444 return from training to the street','450 default mouse moves the camera','pause controls'
    )
)
Test-YardReport TestPause $pause
Test-YardReport TestPause ($pause -notmatch '^PASS 412 ') -LogicOnly -Portuguese
Test-YardReport TestPause ($pause -notmatch '^PASS 412 ') 'stage a weapon change'
Test-YardReport TestPause ($pause -notmatch '^PASS 118 ') 'inverted mouse'
Test-YardReport TestPause ($pause -notmatch '^PASS 444 ') 'return from training'
Test-YardReport TestPause ($pause -notmatch '^mouse input=') 'two mouse'
Test-YardReport TestPause ($pause -replace '0\.2835','0.3375') 'Mouse response'
Test-YardReport TestPause ($pause -replace '-0\.1302','0.1302') 'Mouse response'
Test-YardReport TestPause ($pause -replace 'observed=0\.2700','observed=0.2000') 'Mouse response'
Test-YardReport TestPause ($pause -replace 'expected=0\.2700','expected=0.2900') 'Mouse response'
Test-YardReport TestPause ($pause -replace 'mouse=105','mouse=125') 'Invalid pause sample'
Test-YardReport TestPause ($pause -replace 'paused=1','paused=0') 'Invalid pause sample'
Test-YardReport TestPause ($pause -replace 'time=4.20','time=4.00')
Test-YardReport TestPause ($pause -replace 'f=230 .+ time=7\.53','f=230 open=1 paused=1 row=0 mouse=105 time=7.54') 'Time advanced'
$extendedPause=@(
    $pause -notmatch '^complete='
    'PASS 456 resume isolated pause review'
    'PASS 471 revisit nave from the ledger'
    'menu f=490 open=1 paused=1 row=0 page=2 trigger=0 mouse=100 time=11.67'
    'PASS 492 read chapter controls on gamepad'
    'PASS 518 leave nave at the same checkpoint'
    'PASS 558 training exit defaults to cancel'
    'menu f=560 open=1 paused=1 row=0 page=4 trigger=0 mouse=100 time=12.47'
    'PASS 573 confirm training exit to the street'
    'complete=1'
)
Test-YardReport TestPause $extendedPause
Test-YardReport TestPause ($extendedPause -notmatch '^PASS 412 ') -LogicOnly -Portuguese
Test-YardReport TestPause ($extendedPause -notmatch '^PASS 492 ') 'chapter controls'
Test-YardReport TestPause ($extendedPause -notmatch '^PASS 558 ') 'training exit defaults'
Test-YardReport TestPause ($extendedPause -notmatch '^PASS 573 ') 'confirm training exit'
Test-YardReport TestPause ($extendedPause -replace 'f=490 open=1 paused=1 row=0 page=2','f=490 open=1 paused=1 row=0 page=1') 'f=490'
Test-YardReport TestPause ($extendedPause -replace 'f=560 open=1 paused=1 row=0','f=560 open=1 paused=1 row=1') 'f=560'
$warnings=@(
    'PASS arrival skiff and reader'
    'PASS 0 isolated morning voyage'
    'PASS 24 harbour pause locks street return'
    'PASS 34 navigation skips locked row'
    'PASS 48 resume skiff and skip voyage'
    'PASS 80 land with temporary equipment'
    'PASS 99 normal controls before edit'
    'fixture preferences refused'
    'PASS 108 read only fixture shows unsaved controls'
    'fixture preferences restored'
    'PASS 120 reverting the edit clears the warning'
    'PASS 134 isolated crypt checkpoint'
    'PASS 151 enter crypt from ledger'
    'PASS 211 crypt fight started'
    'PASS 234 crypt quit defaults to cancel'
    'PASS 260 return with crypt checkpoint intact'
    'PASS 268 temporary equipment is identified in the yard'
    'PASS 354 live training bout'
    'PASS 370 training quit defaults to cancel'
    'PASS 378 training quit action focused'
    'PASS 394 cancel and resume training'
    'PASS 400 finish on foot without saving'
    'PASS warning controls'
    'complete=1'
)
Test-YardReport TestWarnings $warnings
Test-YardReport TestWarnings $warnings -Portuguese
Test-YardReport TestWarnings $warnings 'rendered warning' -LogicOnly
Test-YardReport TestWarnings ($warnings -notmatch '^PASS arrival ') 'skiff and reader'
Test-YardReport TestWarnings ($warnings -notmatch '^fixture preferences refused') 'storage refusal'
Test-YardReport TestWarnings ($warnings -notmatch '^fixture preferences restored') 'storage refusal'
Test-YardReport TestWarnings ($warnings -replace '^PASS 234 ', 'FAILED 234 ') 'FAILED 234'
foreach($frame in 24,108,234,268,378,400){
    Test-YardReport TestWarnings ($warnings -notmatch "^PASS $frame ") "Expected 'PASS $frame "
}

# Same frame counts and clocks, different native actions. A First Hill
# result must prove the local journal path even if the last line matches.
function Get-FirstHillPauseReport([string[]]$Rows){
    'UI map v1 FirstHill'
    switch -CaseSensitive ($Rows){
        'PASS 0 isolated controls profile'{'PASS 0 isolated First Hill controls profile'}
        'PASS 112 prepare isolated defence'{'PASS 112 fresh local case before practice'}
        'PASS 137 enter nave'{'PASS 137 enter private practice from the street'}
        'PASS 202 defence started'{'PASS 202 practice clock advanced'}
        'PASS 283 leave requires confirmation'{
            'PASS 283 focus return to street during practice'
            'menu f=290 open=1 paused=1 row=1 page=4 trigger=0 mouse=100 time=8.07'
        }
        'PASS 308 leave preserves checkpoint'{'PASS 308 practice leaves local case untouched'}
        'PASS 471 revisit nave from the ledger'{'PASS 471 accept local case and close journal'}
        'PASS 492 read chapter controls on gamepad'{'PASS 492 read street controls on gamepad'}
        'PASS 518 leave nave at the same checkpoint'{'PASS 518 cancel quit and keep the local case'}
        'PASS 0 isolated morning voyage'{'PASS 0 isolated First Hill morning voyage'}
        'PASS 134 isolated crypt checkpoint'{'PASS 134 fresh local case on foot'}
        'PASS 151 enter crypt from ledger'{'PASS 151 accept the local case from Tab'}
        'PASS 211 crypt fight started'{'PASS 211 private bout countdown'}
        'PASS 234 crypt quit defaults to cancel'{'PASS 234 countdown quit defaults to cancel'}
        'PASS 260 return with crypt checkpoint intact'{'PASS 260 return with local case intact'}
        default{$_}
    }
}
$hillPause=Get-FirstHillPauseReport $pause
$hillExtended=Get-FirstHillPauseReport $extendedPause
$hillWarnings=Get-FirstHillPauseReport $warnings
Test-YardReport TestPause (@('UI map v1 HagiaSophia')+$extendedPause)
Test-YardReport TestWarnings (@('UI map v1 HagiaSophia')+$warnings)
Test-YardReport TestPause $hillPause
Test-YardReport TestPause $hillExtended -Portuguese
Test-YardReport TestPause ($hillExtended -notmatch '^PASS 412 ') -LogicOnly
Test-YardReport TestWarnings $hillWarnings
Test-YardReport TestWarnings $hillWarnings -Portuguese
Test-YardReport TestPause ($hillPause -notmatch '^UI map ') 'isolated controls profile'
Test-YardReport TestPause ($hillExtended -replace '^UI map v1 FirstHill','UI map v1 firsthill') 'map stamp'
Test-YardReport TestWarnings (@('UI map v1 HagiaSophia')+$hillWarnings) 'map stamp'
Test-YardReport TestWarnings (@('UI map v1 FirstHill')+$warnings) 'First Hill morning voyage'
Test-YardReport TestWarnings ($hillWarnings -notmatch '^fixture preferences restored') 'storage refusal'
Test-YardReport TestWarnings ($hillWarnings -replace 'countdown quit','crypt quit') 'countdown quit'
Test-YardReport TestPause ($hillExtended -notmatch '^PASS 471 ') 'accept local case'
Test-YardReport TestPause ($hillExtended -replace 'read street controls','read chapter controls') 'street controls'
Test-YardReport TestPause ($hillPause -replace 'f=290 open=1 paused=1 row=1','f=290 open=1 paused=1 row=0') 'f=290'
Write-Output "PASS $script:Cases synthetic Yard evidence tests"
