# Private, inert fixtures. Every command uses the dry run path and a scratch profile.
$ErrorActionPreference='Stop'
$base=(Resolve-Path -LiteralPath ([IO.Path]::GetTempPath())).ProviderPath
$leaf='Regia menu '+[guid]::NewGuid().ToString('N')
$root=Join-Path $base $leaf
New-Item -ItemType Directory -Path $root -ErrorAction Stop |Out-Null
try{
    $win=Join-Path $root 'Windows'
    $bin=Join-Path $win 'Regia/Binaries/Win64'
    New-Item -Path $bin -ItemType Directory | Out-Null
    $cmd=Join-Path $root 'Play-Development.cmd'
    $play=Join-Path $root 'FirstHillMenu.ps1'
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'FirstHillMenu.cmd') -Destination $cmd
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'FirstHillMenu.ps1') -Destination $play
    $records=Join-Path $root 'FirstHillProfiles'
    $file=Join-Path $bin 'Regia-Win64-Shipping.exe'
    $stamp=Join-Path $win 'RegiaBuild.json'
    [IO.File]::WriteAllText($file,'Inert sample bytes, no executable code.')
    $valid=[ordered]@{schema=1;level='FirstHill';git_commit=('a'*40);shipping_sha256=(Get-FileHash -LiteralPath $file).Hash}
    [IO.File]::WriteAllText($stamp,($valid | ConvertTo-Json))
    $script:total=0
    function Confirm-HillCondition([bool]$OK,[string]$What){
        if(!$OK){throw "FAILED $What"}
        $script:total++
    }
    function Confirm-HillRefusal([string]$What,[string]$Mode='New',[int]$Number=0){
        $result=& $play -DryRun -Profiles $records -Language EN -Mode $Mode -CaseNumber $Number
        Confirm-HillCondition ($LASTEXITCODE -eq 1 -and !$result) $What
    }
    $first=& $play -DryRun -Profiles $records -Language EN
    Confirm-HillCondition ($first.Mode -eq 'New' -and $first.UserDir -eq (Join-Path $records 'Case-0001')) 'automatic start'
    Confirm-HillCondition ($first.Arguments.StartsWith('-Arrival -EN -UserDir="') -and $first.Executable -eq $file) 'actual executable and arguments'
    Confirm-HillCondition ($first.Arguments.Contains('-UserDir="'+$first.UserDir+'"')) 'quoted path'
    Confirm-HillCondition ($first.Level -ceq 'FirstHill' -and $first.ShippingSHA256 -eq $valid.shipping_sha256) 'validated build'
    foreach($mode in 'Training','Gallery'){
        $yard=& $play -DryRun -Profiles $records -Language PT -Mode $mode
        Confirm-HillCondition ($yard.Arguments.Contains('-BronzeYard') -and $yard.Arguments.Contains('-NoYardSave') -and
            $yard.Arguments -notmatch '-Regia(Iron|Folio|Style)') "$mode uses the game interface"
    }
    foreach($mode in 'Survey','GroveNight','Hippodrome','Basilica','Milion'){
        $walk=& $play -DryRun -Profiles $records -Language PT -Mode $mode
        Confirm-HillCondition ($walk.UserDir -eq (Join-Path $records 'Survey') -and $walk.Arguments.Contains('-DistrictWalk -NoYardSave') -and $walk.Arguments.Contains('-PT ')) $mode
        if($mode -ne 'Survey'){Confirm-HillCondition ($walk.Arguments.Contains("-$mode ")) "$mode entry"}
        Confirm-HillCondition ($walk.Arguments.Contains('-Milion ') -eq ($mode -eq 'Milion')) "$mode start"
    }
    foreach($language in 'EN','PT'){
        $fitting=& $play -DryRun -Profiles $records -Language $language -Mode Wardrobe
        Confirm-HillCondition ($fitting.UserDir -eq (Join-Path $records 'Survey') -and
            $fitting.Arguments.Contains('-DistrictWalk -NoYardSave -BronzeYard ') -and
            $fitting.Arguments.Contains("-$language ") -and $fitting.Arguments.Contains('-RegiaWardrobe') -and
            $fitting.Arguments -notmatch '-YardGallery|-Regia(Models|Folio|Iron)') "Wardrobe training $language"
    }
    foreach($pose in 'warden/axe/heavy #118','keeper/toll@290','city-cloth/talk  #237','lion-2/heavy@106','city-cloth/talk #237:head-left34','warden/longsword/heavy@020:hands-right34'){
        $review=& $play -DryRun -Profiles $records -Language EN -Mode Models -Pose $pose
        $wire=$pose -replace ' *#','@'
        Confirm-HillCondition ($review.Arguments.Contains("-NoYardSave -BronzeYard -RegiaModels -RegiaPose=$wire ") -and
            $review.Arguments -notmatch '-Regia(Iron|Style|Folio)' -and $review.UserDir -eq (Join-Path $records 'ModelReview')) "pose $wire"
    }
    foreach($pose in 'warden/sword/cleave','lion/heavy@-1','keeper/toll@290 -Arrival','a/b/c/d@44','city-cloth/talk@12.4','city-cloth/talk@12:head-up','city-cloth/talk@12:'){
        $rejected=$false
        try{& $play -DryRun -Profiles $records -Mode Models -Pose $pose|Out-Null}
        catch{$rejected=$_.Exception.Message.Contains('Use -Mode Models')}
        Confirm-HillCondition $rejected 'invalid model address'
    }
    $blade='warden/longsword/heavy@020:full-right34'
    $current=& $play -DryRun -Profiles $records -Mode Models -Pose $blade
    $original=& $play -DryRun -Profiles $records -Mode Models -Pose $blade -OriginalTraveller
    Confirm-HillCondition ($current.Arguments.Contains("-RegiaPose=$blade ") -and
        $original.Arguments.Replace(' -OriginalTraveller','') -eq $current.Arguments -and
        $original.Arguments.Contains(' -OriginalTraveller ')) 'same longsword pose on both travellers'
    foreach($mode in 'Training','Gallery'){
        $walk=& $play -DryRun -Profiles $records -Language EN -Mode $mode
        Confirm-HillCondition ($walk.Arguments.Contains('-NoYardSave -BronzeYard ') -and
                              $walk.Arguments.Contains('-YardGallery') -eq ($mode -eq 'Gallery')) $mode
    }
    if($env:OS -eq 'Windows_NT'){
        # The cmd shim may choose pwsh even when this suite runs on Windows PowerShell.
        # Also exercise this host's -File handling with no explicit Windows path.
        $hostName=if($PSVersionTable.PSEdition -eq 'Core'){'pwsh.exe'}else{'powershell.exe'}
        $direct=& (Join-Path $PSHOME $hostName) -NoLogo -NoProfile -NonInteractive -File $play -DryRun -Profiles $records -Language EN -Mode GroveNight
        Confirm-HillCondition ($LASTEXITCODE -eq 0 -and ($direct -join ' ') -match '-NoYardSave -GroveNight') 'direct -File launch plan'
        $entry=& $cmd -DryRun -Profiles $records -Language PT -Mode New
        Confirm-HillCondition ($LASTEXITCODE -eq 0 -and ($entry -join ' ') -match 'FirstHill' -and ($entry -join ' ') -match '-Arrival -PT') 'cmd launch plan'
    }
    Confirm-HillCondition (!(Test-Path -LiteralPath $records)) 'no profile created'
    Confirm-HillRefusal 'no existing case' 'Continue'
    foreach($n in 2,7,8){
        $data=Join-Path $records ('Case-{0:D4}/Saved/FirstHill' -f $n)
        New-Item -ItemType Directory -Path $data |Out-Null
        if($n -eq 2){[IO.File]::WriteAllText((Join-Path $data 'BlueKnot.json'),'{}')}
        if($n -eq 7){[IO.File]::WriteAllText((Join-Path $data 'BronzeYard.json.bak'),'{}')}
        if($n -eq 8){[IO.File]::WriteAllText((Join-Path $data 'Settings.json'),'{}')}
    }
    [IO.File]::WriteAllText((Join-Path $records 'Case-0007/Saved/FirstHill/Settings.json'),'{}')
    $auto=& $play -DryRun -Profiles $records -Mode Auto
    Confirm-HillCondition ($auto.Language -eq 'Saved' -and $auto.Arguments.StartsWith('-DistrictWalk -UserDir=')) 'keep saved locale'
    $again=& $play -DryRun -Profiles $records -Language EN -Mode Auto
    Confirm-HillCondition ($again.Mode -eq 'Continue' -and $again.UserDir -eq (Join-Path $records 'Case-0007') -and $again.Arguments.StartsWith('-DistrictWalk -EN ')) 'return through saved backup'
    $older=& $play -DryRun -Profiles $records -Language PT -Mode Continue -CaseNumber 2
    Confirm-HillCondition ($older.UserDir -eq (Join-Path $records 'Case-0002') -and $older.Arguments -notmatch 'NoYardSave|Arrival') 'selected earlier case'
    $new=& $play -DryRun -Profiles $records -Mode New
    Confirm-HillCondition ($new.UserDir -eq (Join-Path $records 'Case-0009') -and !(Test-Path -LiteralPath $new.UserDir)) 'existing slots preserved'
    Confirm-HillRefusal 'refuse settings-only slot' 'Continue' 8
    Confirm-HillRefusal 'refuse case number for new game' 'New' 7
    foreach($bad in 'HagiaSophia','firsthill',''){
        $valid.level=$bad
        [IO.File]::WriteAllText($stamp,($valid|ConvertTo-Json))
        Confirm-HillRefusal "wrong map $bad"
    }
    $valid.level='FirstHill'
    [IO.File]::WriteAllText($stamp,('['+($valid|ConvertTo-Json)+']'))
    Confirm-HillRefusal 'array stamp'
    [IO.File]::WriteAllText($stamp,'{bad')
    Confirm-HillRefusal 'broken stamp'
    [IO.File]::WriteAllText($stamp,($valid|ConvertTo-Json))
    [IO.File]::AppendAllText($file,'Mismatched bytes')
    Confirm-HillRefusal 'wrong hash'
    Write-Output "PASS $script:total First Hill launcher checks."
}finally{
    $actual=(Resolve-Path -LiteralPath $root).ProviderPath
    if((Split-Path -Parent $actual) -eq $base.TrimEnd('\','/') -and (Split-Path -Leaf $actual) -ceq $leaf -and
        $leaf -match '^Regia menu [0-9a-f]{32}$' -and !((Get-Item -LiteralPath $actual -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)){
        Remove-Item -LiteralPath $actual -Force -Recurse
    }
}
