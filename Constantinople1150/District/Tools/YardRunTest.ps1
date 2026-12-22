# Offline integration checks. Use the real runner and its real validation,
# with dummy binaries, simulated process output and a private scratch project.
[CmdletBinding()]
param()
$ErrorActionPreference='Stop'
$base=(Resolve-Path -LiteralPath ([IO.Path]::GetTempPath())).ProviderPath
# Keep the deepest campaign frame below the legacy Windows path limit.
$leaf='RegiaRun_'+[guid]::NewGuid().ToString('N').Substring(0,16)
$scratch=Join-Path $base $leaf
$district=Join-Path $scratch 'D 1'
$package=Join-Path $scratch 'Windows'
$binary=Join-Path $package 'Regia/Binaries/Win64/Regia-Win64-Shipping.exe'
$bootstrap=Join-Path $package 'Regia.exe'
$stampPath=Join-Path $package 'RegiaBuild.json'
$editor=Join-Path $scratch 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
$module=Join-Path $district 'Binaries/Win64/UnrealEditor-Regia.dll'
$runner=Join-Path $district 'Tools/Yard.ps1'
$cases=0

function Assert-YardRun($Condition,[string]$Detail){
    if(!$Condition){throw "Yard run test $cases failed. $Detail"}
}

# Activity.ps1 sees no running sessions. No Unreal process is ever started.
function Get-CimInstance {}
function Start-Process {
    param($FilePath,$ArgumentList,$WorkingDirectory,[switch]$PassThru,[switch]$Wait,$WindowStyle)
    $fixture.pending=Get-Content -LiteralPath $fixture.path -Raw -Encoding UTF8 | ConvertFrom-Json
    if($fixture.fault -eq 'launch'){throw "Synthetic private text $scratch DO_NOT_COPY"}
    if($fixture.fault -ne 'missing_result'){
        $baseDir=if($fixture.editor){$district}else{$fixture.profile}
        $out=Join-Path $baseDir "Saved/DistrictReview/Yard/$($fixture.group)/$($fixture.shot)"
        New-Item -ItemType Directory -Path $out | Out-Null
        $lines=@('PASS synthetic','complete=1')
        if($fixture.shot -eq 'TestChapter'){$lines=@('PASS the bell below','complete=1')}
        if($fixture.fault -eq 'native_checks'){$lines=@("FAILED DO_NOT_COPY $scratch",'complete=1')}
        if($fixture.fault -eq 'incomplete'){$lines=@('complete=0')}
        if($fixture.fault -eq 'evaluation'){$lines=@('checks=293','success=0')}
        if($fixture.fault -eq 'ordered_evidence'){$lines=@('checks=293','success=1')}
        $snapshots=@(0)
        if($fixture.fault -ne 'interface_request'){
            foreach($argument in $ArgumentList){
                if($argument -match '^-YardSamples=(.+)$'){
                    $lines+="UI samples v1 $($Matches[1])"
                    $snapshots=$Matches[1].Split('_')
                }
                if($argument -match '^-RegiaStyle=(.+)$'){$lines+="UI style v1 $($Matches[1])"}
                if($argument -match '^-YardSteps=(.+)$'){$lines+="UI rehearsal v1 $($Matches[1])"}
            }
        }
        if($fixture.shot -eq 'TestInterface'){$lines+='PASS interface controls'}
        if($fixture.shot -eq 'TestLoadout'){$lines+='PASS loadout controls'}
        if($fixture.shot -eq 'TestShowroom'){$lines+='PASS showroom controls'}
        if($fixture.shot -eq 'TestArchive'){$lines+='PASS archive controls'}
        if($fixture.shot -eq 'TestReturning'){$lines+='PASS returning controls'}
        if($fixture.shot -eq 'TestSteps'){$lines+='PASS rehearsal controls'}
        if($fixture.shot -eq 'Duel'){
            $lines+='PASS trainer duel'
            Set-Content -LiteralPath "$out/stamps.tsv" -Value "Duel`t120`t515" -Encoding UTF8
            $end=if($fixture.fault -eq 'shot_checks'){447}else{446}
            $lines+=@(for($i=0;$i -lt 515;$i++){
                if($i -ge $end){"$i result trainer"}else{"$i arena sword"}
            })
        }
        $lines | Set-Content -LiteralPath "$out/result.txt" -Encoding UTF8
        if($ArgumentList -notcontains '-nullrhi'){
            foreach($index in $snapshots){
                $image='{0}_{1:D5}.png' -f $fixture.shot,[int]$index
                [IO.File]::WriteAllBytes("$out/$image",[byte[]]::new(2048))
            }
        }
    }
    $code=if($fixture.fault -eq 'engine_exit'){17}else{0}
    $process=[pscustomobject]@{ExitCode=$code}
    Add-Member -InputObject $process -MemberType ScriptMethod -Name Refresh -Value {}
    return $process
}

function Invoke-YardFixture([string]$Name,[hashtable]$Options,[string]$Fault=''){
    $script:cases++
    $id="R$cases"
    $reviews=if($Options.YardRoot){$Options.YardRoot}else{Join-Path $district 'Checks/Yard'}
    $profile=Join-Path $reviews "$id/$Name"
    $fixture=@{profile=$profile;path="$profile/run.json";pending=$null;group=$id;shot=$Name;fault=$Fault;editor=$Options.ContainsKey('Engine')}
    if(!$fixture.editor){$Options.Windows=$package}
    $caught=$null
    try{$output=@(& $runner -Shot $Name -Group $id @Options)}
    catch{$caught=$_}
    if($Fault){Assert-YardRun ($null -ne $caught) "Runner accepted $Fault."}
    elseif($caught){throw $caught}
    else{Assert-YardRun ($output[-1] -like 'Verified *') 'Changed caller output.'}
    if($Fault -eq 'launch'){Assert-YardRun ($caught.Exception.Message -like '*DO_NOT_COPY*') 'Original exception was lost.'}
    if($Fault -eq 'ordered_evidence'){Assert-YardRun ($caught.Exception.Message -like 'Check evidence mismatch*') "Missing ordered audit. Observed $($caught.Exception.Message)"}
    if($Fault -ne 'missing_executable'){
        Assert-YardRun ($fixture.pending.status -eq 'pending' -and $null -eq $fixture.pending.exit_code) 'No pending receipt before launch.'
    }
    $raw=Get-Content -LiteralPath $fixture.path -Raw -Encoding UTF8
    $doc=ConvertFrom-Json -InputObject $raw
    Assert-YardRun ($doc.schema -eq 1 -and $doc.group -eq $id -and $doc.shot -eq $Name) 'Incorrect run identity.'
    Assert-YardRun ($raw -notmatch 'DO_NOT_COPY|[A-Za-z]:[\\/]|\\\\\\\\|RegiaRun_') 'A local path or untrusted string escaped.'
    Assert-YardRun ($doc.finished_utc -and $doc.started_utc -and $null -ne $doc.duration_ms -and $doc.duration_ms -ge 0) 'Timing missing.'
    Assert-YardRun (!(Test-Path -LiteralPath "$profile/run.json.tmp")) 'Unfinished receipt update.'
    if($Fault){Assert-YardRun ($doc.status -eq 'failed' -and $doc.error -eq $Fault) "Expected $Fault, saw $($doc.error)."}
    else{Assert-YardRun ($doc.status -eq 'passed' -and $null -eq $doc.error) 'Successful run recorded as failed.'}
    if($Fault -in 'missing_executable','launch'){Assert-YardRun ($null -eq $doc.exit_code) 'Invented exit code.'}
    elseif($Fault -eq 'engine_exit'){Assert-YardRun ($doc.exit_code -eq 17) 'Lost Unreal exit code.'}
    else{Assert-YardRun ($null -ne $doc.exit_code -and $doc.exit_code -eq 0) 'Missing zero exit code.'}
    if($Fault -in 'missing_executable','launch','missing_result'){
        Assert-YardRun ($null -eq $doc.evidence.result) 'Invented result file.'
    }else{
        $report=Join-Path $profile $doc.evidence.result
        Assert-YardRun (![IO.Path]::IsPathRooted($doc.evidence.result) -and (Get-FileHash -LiteralPath $report).Hash -eq $doc.evidence.result_sha256) 'Evidence link or hash failed.'
    }
    return $doc
}

New-Item -ItemType Directory -Path $scratch | Out-Null
try{
    New-Item -ItemType Directory -Path "$district/Tools" | Out-Null
    foreach($tool in 'Yard.ps1','YardRun.ps1','Activity.ps1','YardEvidence.ps1'){
        Copy-Item -LiteralPath "$PSScriptRoot/$tool" -Destination "$district/Tools"
    }
    foreach($file in $bootstrap,$binary,$editor,$module,"$district/Content/OldCity/HagiaSophia.umap"){
        New-Item -ItemType File -Path $file -Value ([IO.Path]::GetFileName($file)) -Force | Out-Null
    }
    # Accept only the native stereo track from a take that isolated its fight.
    . "$district/Tools/YardRun.ps1"
    $roomFile=Join-Path $scratch 'Room.wav'
    $mixProof=@('tracks=room+yard','mixed=1')
    $payload=4*48000*5
    $sink=New-Object IO.BinaryWriter([IO.File]::Create($roomFile))
    try{
        $sink.Write([Text.Encoding]::ASCII.GetBytes('RIFF'))
        $sink.Write([int](36+$payload))
        $sink.Write([Text.Encoding]::ASCII.GetBytes('WAVEfmt '))
        $sink.Write([int]16);$sink.Write([int16]1);$sink.Write([int16]2)
        $sink.Write([int]48000);$sink.Write([int]192000);$sink.Write([int16]4);$sink.Write([int16]16)
        $sink.Write([Text.Encoding]::ASCII.GetBytes('data'))
        $sink.Write([int]$payload)
        $sink.BaseStream.SetLength(44+$payload)
    }finally{$sink.Dispose()}
    $track=Get-YardRoomTrack $roomFile $mixProof 30
    $cases++
    Assert-YardRun ($track.rate -eq 48000 -and $track.lead_samples -eq 192000 -and
        $track.stereo_frames -eq 240000 -and $track.sha256 -eq (Get-YardDigest $roomFile)) 'City track samples and digest.'
    foreach($bad in 'old','duplicate','noDevice','short','mono','truncated'){
        $lines=$mixProof
        $frames=30
        if($bad -eq 'old'){$lines=@('mixed=1')}
        if($bad -eq 'duplicate'){$lines+=@('tracks=room+yard')}
        if($bad -eq 'noDevice'){$lines=@('tracks=room+yard','mixed=0')}
        if($bad -eq 'short'){$frames=60}
        if($bad -in 'mono','truncated'){
            $bytes=[IO.File]::ReadAllBytes($roomFile)
            $bytes[22]=if($bad -eq 'mono'){1}else{2}
            if($bad -eq 'truncated'){$bytes[40]=1}
            [IO.File]::WriteAllBytes($roomFile,$bytes)
        }
        $rejected=$false
        try{[void](Get-YardRoomTrack $roomFile $lines $frames)}catch{$rejected=$true}
        $cases++
        Assert-YardRun $rejected "Accepted invalid $bad city track."
    }
    . "$district/Tools/Activity.ps1"
    foreach($entry in 'Gardens','Tribunal','Daphne','Boukoleon'){
        $labels=@(Get-DistrictEntryOptions -Route ($entry+'Entry'))
        $cases++
        Assert-YardRun (($labels -join ' ') -ceq "-NoYardSave -PalaceVisit=$entry") "Temporary visit $entry."
    }
    foreach($journey in 'HomeWalk','DaphneCircuit','DaphneThreshold','GeorgeWalk','ApolloAnswer'){
        $cases++
        Assert-YardRun (!(Get-DistrictEntryOptions -Route $journey)) "Visit flag leaked into $journey."
    }
    $unmarked=Invoke-YardFixture Arm @{Portuguese=$true;Night=$true;SystemFont=$true;Mix=$true}
    Assert-YardRun ($unmarked.target -eq 'packaged' -and $unmarked.renderer -eq 'offscreen' -and $unmarked.language -eq 'pt-BR') 'Target or language.'
    Assert-YardRun ($unmarked.request.night -and $unmarked.request.system_font -and $unmarked.request.mix -and $unmarked.evidence.images_checked -eq 1) 'Requested flags or images.'
    Assert-YardRun ($unmarked.build.stamp -eq 'missing' -and $null -eq $unmarked.build.git_commit) 'Attributed unmarked game.'
    $theme='afdb75'*14+'646401'
    $sparse=Invoke-YardFixture TestInterface @{Samples='12_36_912';Style=$theme}
    Assert-YardRun ($sparse.request.style -eq $theme -and $sparse.request.samples -eq '12_36_912' -and
        $sparse.request.frames -eq 924 -and $sparse.evidence.images_checked -eq 3) 'Sparse city proof.'
    $armour=Invoke-YardFixture TestLoadout @{Samples='0'}
    Assert-YardRun ($armour.request.frames -eq 768 -and $armour.evidence.images_checked -eq 1) 'One sample at zero.'
    $showroom=Invoke-YardFixture TestShowroom @{Samples='24_48_96_132_168_216_348_396';Style=$theme}
    Assert-YardRun ($showroom.request.frames -eq 420 -and $showroom.evidence.images_checked -eq 8) 'Equipment and hunt fixtures.'
    $archive=Invoke-YardFixture TestArchive @{Samples='24_60_108_144_276_672_708_792_864_1140';Style=$theme}
    Assert-YardRun ($archive.request.frames -eq 1200 -and $archive.evidence.images_checked -eq 10) 'Archive and retry fixtures.'
    $returning=Invoke-YardFixture TestReturning @{Samples='14_96_138';Style=$theme}
    Assert-YardRun ($returning.request.frames -eq 300 -and $returning.evidence.images_checked -eq 3) 'Returning visitor.'
    Assert-YardRun ($armour.evidence.image_sha256.'0' -cmatch '^[a-f0-9]{64}$' -and
        $sparse.evidence.image_sha256.'912' -ceq $armour.evidence.image_sha256.'0') 'Screenshot receipts.'
    $steps='24@4.F10.1_17.F10.1@12.guide.hidden'
    $itinerary=Invoke-YardFixture TestSteps @{Samples='12';Steps=$steps;Frames=24;Style=$theme}
    Assert-YardRun ($itinerary.request.steps -ceq $steps -and $itinerary.evidence.images_checked -eq 1) 'Keyboard itinerary.'
    $duel=Invoke-YardFixture Duel @{Samples='30_336_464';Frames=515;Style=$theme}
    Assert-YardRun (!$duel.request.steps -and $duel.evidence.images_checked -eq 3) 'Duel ticks must not replace -Steps.'
    [void](Invoke-YardFixture Duel @{Samples='30_336_464';Frames=515;Style=$theme} 'shot_checks')
    [void](Invoke-YardFixture TestSteps @{Samples='12';Steps=$steps;Frames=24} 'interface_request')
    foreach($bad in @(@{},@{Steps=$steps},@{Steps=$steps;Samples='12';Night=$true},
                      @{Steps='24@bad flag@a';Samples='12'},@{Steps='20@5.G.1@12.guide.photo';Samples='12'})){
        $rejected=$false
        try{& $runner -Windows $package -Shot TestSteps -Frames 24 -Group Invalid @bad}catch{$rejected=$true}
        Assert-YardRun ($rejected -and !(Test-Path -LiteralPath "$district/Checks/Yard/Invalid")) 'Invalid rehearsal reached Unreal.'
        $cases++
    }
    [void](Invoke-YardFixture Arm @{Samples='0'} 'interface_request')
    [void](Invoke-YardFixture Arm @{Style=$theme} 'interface_request')
    foreach($bad in @(@{Samples='2_1'},@{Samples='0_0'},@{Samples='3'},@{Samples='0';Step=1},
                      @{Samples='x'},@{Style='ab'},@{Style=('f'*90)})){
        $rejected=$false
        try{& $runner -Windows $package -Shot Arm -Frames 3 -Group Invalid @bad}catch{$rejected=$true}
        Assert-YardRun ($rejected -and !(Test-Path -LiteralPath "$district/Checks/Yard/Invalid")) 'Unsafe sample or style reached Unreal.'
        $cases++
    }
    $stamp=@{schema=1;git_commit=('a'*40);shipping_sha256=(Get-FileHash -LiteralPath $binary).Hash}
    $stamp | ConvertTo-Json | Set-Content -LiteralPath $stampPath -Encoding UTF8
    $direct=Invoke-YardFixture TestChapter @{LogicOnly=$true}
    Assert-YardRun ($direct.build.git_commit -eq $stamp.git_commit -and $direct.build.executable_sha256 -eq $stamp.shipping_sha256) 'Direct shipping identity.'
    Assert-YardRun ($direct.renderer -eq 'nullrhi' -and $direct.request.logic_only -and $direct.request.frames -eq 3600 -and $direct.evidence.images_checked -eq 0) 'Logic-only defaults.'
    $launch=Invoke-YardFixture Arm @{ThroughLauncher=$true}
    Assert-YardRun ($launch.target -eq 'launcher' -and $launch.build.stamp -eq 'verified' -and $launch.build.git_commit -eq $stamp.git_commit) 'Launcher attribution.'
    Assert-YardRun ($launch.build.executable_sha256 -eq (Get-FileHash -LiteralPath $bootstrap).Hash -and $launch.build.shipping_sha256 -eq $stamp.shipping_sha256) 'Mixed up bootstrap and game.'
    ('['+($stamp | ConvertTo-Json)+']') | Set-Content -LiteralPath $stampPath -Encoding UTF8
    $array=Invoke-YardFixture Arm @{}
    Assert-YardRun ($array.build.stamp -eq 'invalid' -and $null -eq $array.build.git_commit) 'Attributed array stamp.'
    $stamp.shipping_sha256=$launch.build.executable_sha256
    $stamp | ConvertTo-Json | Set-Content -LiteralPath $stampPath -Encoding UTF8
    $hostOnly=Invoke-YardFixture Arm @{ThroughLauncher=$true}
    Assert-YardRun ($hostOnly.build.stamp -eq 'mismatch' -and $null -eq $hostOnly.build.git_commit) 'Trusted the bootstrap hash.'
    $stale=Invoke-YardFixture Arm @{}
    Assert-YardRun ($stale.build.stamp -eq 'mismatch' -and $null -eq $stale.build.git_commit) 'Attributed stale stamp.'
    '{broken DO_NOT_COPY' | Set-Content -LiteralPath $stampPath
    $bad=Invoke-YardFixture Arm @{}
    Assert-YardRun ($bad.build.stamp -eq 'invalid' -and $null -eq $bad.build.git_commit) 'Attributed malformed stamp.'
    $edit=Invoke-YardFixture Arm @{Engine=$scratch}
    Assert-YardRun ($edit.target -eq 'editor' -and $edit.build.editor_module_sha256 -eq (Get-FileHash -LiteralPath $module).Hash) 'Editor module.'
    foreach($failure in 'launch','engine_exit','missing_result','incomplete'){[void](Invoke-YardFixture Arm @{} $failure)}
    $native=Invoke-YardFixture Arm @{} 'native_checks'
    Assert-YardRun ($native.evidence.failed_lines -eq 1) 'Native failure count.'
    $partial=Invoke-YardFixture Arm @{Frames=2} 'frame'
    Assert-YardRun ($partial.evidence.images_checked -eq 1) 'Partial image count.'
    [void](Invoke-YardFixture Guard @{View='Ringside'} 'camera')
    [void](Invoke-YardFixture TestChapter @{LogicOnly=$false} 'frame')
    $campaign=Invoke-YardFixture TestCampaign @{MeetAtWell=$true;ThroughLauncher=$true} 'guidance'
    Assert-YardRun ($campaign.request.meet_at_well -and $campaign.request.arrival -and $campaign.request.frames -eq 5400) 'Campaign route.'
    $check=Invoke-YardFixture Check @{} 'evaluation'
    Assert-YardRun ($check.renderer -eq 'nullrhi' -and !$check.request.logic_only -and $check.evidence.checks -eq 293) 'Check counters.'
    [void](Invoke-YardFixture Check @{} 'ordered_evidence')
    # Still reject a truncated report in a custom root, for the right reason.
    $reviews=Join-Path $scratch 'Separate captures'
    [void](Invoke-YardFixture Check @{YardRoot=$reviews} 'ordered_evidence')
    $outside=Invoke-YardFixture Check @{YardRoot=$reviews;Engine=$scratch} 'ordered_evidence'
    Assert-YardRun ($outside.evidence.result.StartsWith('Saved/')) 'Redirected editor receipt needs a local report.'
    $outside=Invoke-YardFixture Arm @{YardRoot=$reviews;Engine=$scratch}
    Assert-YardRun ($outside.evidence.result.StartsWith('Saved/')) 'Redirected successful editor receipt.'
    [void](Invoke-YardFixture Arm @{Engine="$scratch/Absent"} 'missing_executable')
    Write-Output "PASS $cases offline Yard run receipt tests"
}finally{
    $actual=(Resolve-Path -LiteralPath $scratch).ProviderPath
    if($actual -ne [IO.Path]::GetFullPath((Join-Path $base $leaf)) -or $leaf -notmatch '^RegiaRun_[a-f0-9]{16}$'){
        throw 'Unexpected test fixture directory.'
    }
    Remove-Item -LiteralPath $actual -Recurse -Force
}
