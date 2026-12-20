# Offline smoke test for the package stamp and the six-run chapter check.
# Supply -Tools to test a second source tree. Only the private fixture is written.
[CmdletBinding()]
param([string]$Tools)
$ErrorActionPreference='Stop'
if(!$Tools){$Tools=$PSScriptRoot}
$Tools=(Resolve-Path -LiteralPath $Tools).ProviderPath
. "$Tools/BuildStamp.ps1"
. "$Tools/YardRun.ps1"
$gitExe=(Get-Command git -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
$shell=if($PSVersionTable.PSEdition -eq 'Core'){"$PSHOME/pwsh.exe"}else{"$PSHOME/powershell.exe"}
$base=(Resolve-Path -LiteralPath ([IO.Path]::GetTempPath())).ProviderPath
$leaf='Rwf_'+[guid]::NewGuid().ToString('N').Substring(0,16)
$scratch=Join-Path $base $leaf
$repo=Join-Path $scratch 'src'
$district=Join-Path $repo 'District'
$package=Join-Path $scratch 'Windows'
$binary=Join-Path $package 'Regia/Binaries/Win64/Regia-Win64-Shipping.exe'
$stamp=Join-Path $package 'RegiaBuild.json'
$mock=Join-Path $scratch 'Tools'
$reviews=Join-Path $scratch 'Checks/Yard'
$previous=Get-Variable LASTEXITCODE -Scope Global -ValueOnly -ErrorAction SilentlyContinue

function Assert-RegiaFixture($Condition,[string]$Reason){
    if(!$Condition){throw "Workflow smoke test failed. $Reason"}
}

function Invoke-FixtureGit([string[]]$Words){
    $value=& $gitExe -C $repo @Words
    if($LASTEXITCODE){throw "Fixture Git operation failed. $($Words[0])"}
    return $value
}

function Assert-NoRegiaStamp([string]$Reason,[string]$Before){
    Write-RegiaBuildStamp $district $package $Before 3>$null | Out-Null
    Assert-RegiaFixture (!(Test-Path -LiteralPath $stamp)) "Stamped a $Reason build."
}

function Test-RegiaStamp {
    # The private fixture needs a real commit object and no remote or hooks.
    New-Item -ItemType Directory -Path $district | Out-Null
    New-Item -ItemType File -Path $binary -Value 'synthetic shipping file' -Force | Out-Null
    $project="$district/Regia.uproject"
    $manifest="$repo/SourceFiles.json"
    [IO.File]::WriteAllText($project,'{}')
    [IO.File]::WriteAllText($manifest,'[]')
    Invoke-FixtureGit @('init','-q')
    Invoke-FixtureGit @('add','-f','--','District/Regia.uproject','SourceFiles.json')
    $tree=Invoke-FixtureGit @('write-tree')
    $id=Invoke-FixtureGit @('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit-tree',$tree,'-m','Build fixture')
    [IO.File]::WriteAllText("$repo/.git/HEAD",$id+[Environment]::NewLine)
    $before=Get-RegiaPackageRevision $district
    Assert-RegiaFixture ($before -eq $id -and $id -match '^[0-9a-f]{40}$') 'Clean District revision unavailable.'
    Assert-NoRegiaStamp 'wrong HEAD' ('0'*40)
    Assert-NoRegiaStamp 'missing starting revision' ''
    [IO.File]::WriteAllText($manifest,'[1]')
    Assert-NoRegiaStamp 'modified manifest' $before
    [IO.File]::WriteAllText($manifest,'[]')
    [IO.File]::WriteAllText($project,'{"different":true}')
    Assert-NoRegiaStamp 'modified project' $before
    Invoke-FixtureGit @('add','--','District/Regia.uproject')
    Assert-NoRegiaStamp 'staged project' $before
    [IO.File]::WriteAllText($project,'{}')
    Invoke-FixtureGit @('add','--','District/Regia.uproject')
    [IO.File]::WriteAllText("$district/Unsaved.cpp",'// untracked')
    Assert-NoRegiaStamp 'untracked source' $before
    Remove-Item -LiteralPath "$district/Unsaved.cpp"

    Write-RegiaBuildStamp $district $package $before | Out-Null
    $doc=Get-Content -LiteralPath $stamp -Raw -Encoding UTF8 | ConvertFrom-Json
    $hash=(Get-FileHash -LiteralPath $binary -Algorithm SHA256).Hash
    Assert-RegiaFixture ($doc.schema -eq 1 -and $doc.git_commit -eq $id -and $doc.shipping_sha256 -eq $hash -and $doc.created_utc) 'Wrong clean stamp.'
    $build=Get-YardBuild packaged $package $binary
    Assert-RegiaFixture ($build.stamp -eq 'verified' -and $build.git_commit -eq $id -and
        $build.level -ceq 'HagiaSophia') 'Yard rejected a valid city stamp.'
    Assert-YardMap $build @('success=1','UI map v1 HagiaSophia')
    Write-RegiaBuildStamp $district $package $before -Level FirstHill | Out-Null
    $hill=Get-YardBuild packaged $package $binary
    Assert-RegiaFixture ($hill.stamp -eq 'verified' -and $hill.level -ceq 'FirstHill') 'Lost the First Hill level.'
    Assert-YardMap $hill @('UI map v1 FirstHill','success=1')
    foreach($bad in 'firsthill','Unlisted',@('FirstHill'),$null){
        $doc.level=$bad
        $doc | ConvertTo-Json | Set-Content -LiteralPath $stamp -Encoding UTF8
        $unknown=Get-YardBuild packaged $package $binary
        Assert-RegiaFixture ($unknown.stamp -eq 'invalid' -and !$unknown.git_commit) 'Accepted an unknown map.'
    }
    Write-RegiaBuildStamp $district $package $before | Out-Null
    [IO.File]::WriteAllText($binary,'changed after stamping')
    $changed=Get-YardBuild packaged $package $binary
    Assert-RegiaFixture ($changed.stamp -eq 'mismatch' -and !$changed.git_commit) 'Yard attributed a swapped binary.'
    [IO.File]::WriteAllText($binary,'synthetic shipping file')
    Assert-RegiaFixture ((Get-FileHash -LiteralPath $binary).Hash -eq $hash) 'Synthetic executable did not restore.'
}

function Test-ChapterBatch([string]$Group,[int]$Rejected=-1){
    # Use a child shell to check the process exit code and read stdout alone.
    $params=@('-NoLogo','-NoProfile','-NonInteractive','-File',
        ('"'+$mock+'/CheckChapter.ps1"'),'-Windows',('"'+$package+'"'),'-Group',$Group,'-Json')
    $p=Start-Process -FilePath $shell -ArgumentList $params -WorkingDirectory $scratch -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput "$scratch/out.txt" -RedirectStandardError "$scratch/err.txt"
    $p.Refresh()
    $expected=$Rejected -lt 0
    Assert-RegiaFixture (($p.ExitCode -eq 0) -eq $expected) "Unexpected child exit for $Group."
    $text=Get-Content -LiteralPath "$scratch/out.txt" -Raw -Encoding UTF8
    $report=$text | ConvertFrom-Json
    Assert-RegiaFixture ($report.schema -eq 1 -and $report.ok -eq $expected -and $report.group -eq $Group -and $report.runs.Count -eq 6) "Wrong JSON summary for $Group."
    Assert-RegiaFixture ($report.renderer -eq 'nullrhi' -and $report.shipping_sha256 -eq (Get-FileHash -LiteralPath $binary).Hash) 'Missing shared shipping identity.'
    Assert-RegiaFixture ($text -notmatch 'Rwf_|RUNNER_NOISE|[A-Za-z]:[\\/]') 'Runner output or path in JSON.'
    $shots='Check','TestPause','Valley','TestChapter','TestCampaign','TestCampaign'
    for($index=0;$index -lt 6;$index++){
        $item=$report.runs[$index]
        $profile=if($index -eq 5){$Group+'_Well'}else{$Group}
        $language=if($index -in 2,5){'pt-BR'}else{'en'}
        $path="$profile/$($shots[$index])/run.json"
        Assert-RegiaFixture ($item.receipt -eq $path -and $item.language -eq $language -and $item.shot -eq $shots[$index]) "Incorrect profile $Group/$index."
        Assert-RegiaFixture ($item.ok -eq ($index -ne $Rejected) -and [bool]$item.error -eq ($index -eq $Rejected)) "Wrong result for $Group/$index."
        if($index -eq $Rejected){continue}
        $r=Get-Content -LiteralPath "$reviews/$path" -Raw -Encoding UTF8 | ConvertFrom-Json
        Assert-RegiaFixture ($r.request.logic_only -eq ($index -ne 0) -and $r.request.meet_at_well -eq ($index -eq 5)) "Wrong switches for $Group/$index."
        Assert-RegiaFixture ($item.duration_ms -eq $r.duration_ms -and $r.build.stamp -eq 'verified') "Incomplete metadata for $Group/$index."
    }
}

foreach($key in 'GIT_DIR','GIT_WORK_TREE','GIT_INDEX_FILE','GIT_OBJECT_DIRECTORY','GIT_COMMON_DIR'){
    if([Environment]::GetEnvironmentVariable($key)){throw "Run the offline test without $key overriding the fixture."}
}
New-Item -ItemType Directory -Path $scratch | Out-Null
try{
    Test-RegiaStamp
    New-Item -ItemType Directory -Path $mock | Out-Null
    foreach($tool in 'CheckChapter.ps1','YardRun.ps1'){
        Copy-Item -LiteralPath "$Tools/$tool" -Destination $mock
    }
    # Keep the actual receipt writer and stamp verifier. Only replace Unreal.
    @'
param([string]$Windows,[string]$Group,[string]$Shot,[switch]$LogicOnly,[switch]$Portuguese,[switch]$MeetAtWell)
$ErrorActionPreference='Stop'
. "$PSScriptRoot/YardRun.ps1"
$profileDir=Join-Path (Split-Path -Parent $PSScriptRoot) "Checks/Yard/$Group/$Shot"
New-Item -ItemType Directory -Path $profileDir | Out-Null
$game=Join-Path $Windows 'Regia/Binaries/Win64/Regia-Win64-Shipping.exe'
$r=[ordered]@{
    schema=1;shot=$Shot;group=$Group;status='passed';error=$null;exit_code=0;duration_ms=22
    language=if($Portuguese){'pt-BR'}else{'en'}
    renderer=if($Shot -eq 'Check' -or $LogicOnly){'nullrhi'}else{'offscreen'}
    request=@{logic_only=[bool]$LogicOnly;meet_at_well=[bool]$MeetAtWell}
    build=Get-YardBuild packaged $Windows $game
    evidence=@{result_sha256='1'*64;failed_lines=0;images_checked=0;guidance=if($Shot -eq 'TestCampaign'){10}else{0}}
}
if($Group -eq 'Binary' -and $Shot -eq 'Valley'){$r.build.shipping_sha256='2'*64}
if($Group -eq 'Route_Well'){$r.request.meet_at_well=$false}
if($Group -eq 'Guide' -and $Shot -eq 'TestCampaign'){$r.evidence.guidance=9}
if($Group -eq 'Render' -and $Shot -eq 'TestChapter'){$r.renderer='offscreen'}
if($Group -eq 'Exit' -and $Shot -eq 'TestPause'){$r.exit_code=1}
if($Group -eq 'Hash' -and $Shot -eq 'TestChapter'){$r.evidence.result_sha256='broken'}
Write-YardRun $profileDir $r
Write-Output 'RUNNER_NOISE'
if($Group -eq 'Abort' -and $Shot -eq 'TestPause'){throw 'RUNNER_NOISE'}
'@ | Set-Content -LiteralPath "$mock/Yard.ps1" -Encoding UTF8
    Test-ChapterBatch Good
    Test-ChapterBatch Binary 2
    Test-ChapterBatch Guide 4
    Test-ChapterBatch Route 5
    Test-ChapterBatch Render 3
    Test-ChapterBatch Abort 1
    Test-ChapterBatch Exit 1
    Test-ChapterBatch Hash 3
    Write-Output 'PASS 8 chapter batches of six synthetic runs plus offline stamp checks'
}finally{
    $global:LASTEXITCODE=$previous
    $actual=(Resolve-Path -LiteralPath $scratch).ProviderPath
    if($actual -ne [IO.Path]::GetFullPath((Join-Path $base $leaf)) -or $leaf -notmatch '^Rwf_[a-f0-9]{16}$'){
        throw 'Unexpected workflow fixture directory.'
    }
    Remove-Item -LiteralPath $actual -Recurse -Force
}
