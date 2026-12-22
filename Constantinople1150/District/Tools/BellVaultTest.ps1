# Inert staging copy. Never points to a game, a save or the installed launcher.
[CmdletBinding()]
param()
$ErrorActionPreference='Stop'
$base=(Resolve-Path -LiteralPath ([IO.Path]::GetTempPath())).ProviderPath
$leaf='Regia vault '+[guid]::NewGuid().ToString('N')
$root=Join-Path $base $leaf
New-Item -ItemType Directory -Path $root -ErrorAction Stop | Out-Null
try {
    $windows=Join-Path $root 'Windows'
    $profiles=Join-Path $root 'Private sessions'
    $play=Join-Path $root 'BellVault.ps1'
    $cmd=Join-Path $root 'BellVault.cmd'
    $expedition=Join-Path $root 'CryptExpedition.cmd'
    $mark=Join-Path $root 'BellVault.json'
    $stamp=Join-Path $windows 'RegiaBuild.json'
    $bin=Join-Path $windows 'Regia/Binaries/Win64'
    $exe=Join-Path $bin 'Regia-Win64-Shipping.exe'
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'BellVault.ps1') -Destination $play
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'BellVault.cmd') -Destination $cmd
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'CryptExpedition.cmd') -Destination $expedition
    New-Item -ItemType Directory -Path $bin | Out-Null
    [IO.File]::WriteAllText($exe,'Inert text sample. No executable code.')
    $hash=(Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLowerInvariant()
    $build=[ordered]@{schema=1; level='FirstHill'; git_commit=('a'*40); shipping_sha256=$hash}
    $feature=[ordered]@{schema=1; git_commit=$build.git_commit; shipping_sha256=$hash}
    $script:count=0
    function Assert-VaultFixture([bool]$OK,[string]$What){
        if(!$OK){throw "FAILED $What"}
        $script:count++
    }
    function Test-VaultRefusal([string]$What){
        $value=& $play -Profiles $profiles -DryRun -Language EN
        Assert-VaultFixture ($LASTEXITCODE -eq 1 -and !$value) $What
    }
    function Write-VaultFixture {
        [IO.File]::WriteAllText($stamp,($build | ConvertTo-Json))
        [IO.File]::WriteAllText($mark,($feature | ConvertTo-Json))
    }

    [IO.File]::WriteAllText($stamp,($build | ConvertTo-Json))
    Test-VaultRefusal 'old First Hill package without vault marker'
    Write-VaultFixture
    $first=& $play -Profiles $profiles -DryRun
    Assert-VaultFixture ($first.Level -ceq 'FirstHill' -and $first.Executable -eq $exe -and
        $first.Commit -eq $build.git_commit -and $first.ShippingSHA256 -eq $hash) 'verified shipping target'
    Assert-VaultFixture ($first.Mode -ceq 'Passage' -and $first.Weapon -ceq 'sword' -and
        $first.Language -cin 'EN','PT') 'default entry'
    Assert-VaultFixture ((Split-Path -Parent $first.UserDir) -eq $profiles -and
        $first.Arguments.Contains('-UserDir="'+$first.UserDir+'"')) 'private path with spaces'
    foreach($mode in 'Passage','Solo','Pack'){
        foreach($weapon in 'sword','axe','longsword','mace','staff','spear','bow','longbow','crossbow','emberblade','froststaff'){
            $plan=& $play -Mode $mode -Weapon $weapon -Language PT -Profiles $profiles -DryRun
            $expected="-BellVault -VaultMode=$mode -VaultWeapon=$weapon -NoYardSave -DistrictWalk -PT " +
                ('-UserDir="'+$plan.UserDir+'" -windowed -ResX=1600 -ResY=900')
            Assert-VaultFixture ($plan.Arguments -ceq $expected -and $plan.UserDir -ne $first.UserDir) "$mode $weapon"
        }
    }
    $lower=& $play -Windows $windows -Profiles $profiles -VaultMode solo -VaultWeapon BOW -Language en -DryRun
    Assert-VaultFixture ($lower.Arguments.StartsWith('-BellVault -VaultMode=Solo -VaultWeapon=bow -NoYardSave -DistrictWalk -EN ')) 'command spelling'
    foreach($flag in $null,$false,'true'){
        if($null -ne $flag){$feature.resident_door=$flag}
        Write-VaultFixture
        $wrongHome=& $play -FromHome -Profiles $profiles -DryRun -Language EN
        Assert-VaultFixture ($LASTEXITCODE -eq 1 -and !$wrongHome) 'older or invalid resident marker'
    }
    $feature.resident_door=$true
    Write-VaultFixture
    $resident=& $play -FromHome -Mode Pack -Weapon spear -Profiles $profiles -Language PT -DryRun
    Assert-VaultFixture ($resident.Arguments.StartsWith('-ManganaHome -VaultMode=Pack -VaultWeapon=spear -NoYardSave -DistrictWalk -PT ') -and
        !$resident.Arguments.Contains('-BellVault') -and $resident.UserDir -ne $lower.UserDir) 'resident doorstep and isolated session'
    foreach($flag in $null,$false,'true'){
        if($null -ne $flag){$feature.riding=$flag}
        Write-VaultFixture
        foreach($start in @(@{FromPier=$true},@{RideTrial=$true})){
            $value=& $play @start -Profiles $profiles -DryRun -Language PT
            Assert-VaultFixture ($LASTEXITCODE -eq 1 -and !$value) 'missing or invalid riding marker'
        }
    }
    foreach($flag in $null,$false,'true'){
        if($null -ne $flag){$feature.expedition=$flag}
        Write-VaultFixture
        $bad=& $play -Expedition -Profiles $profiles -DryRun -Language EN
        Assert-VaultFixture ($LASTEXITCODE -eq 1 -and !$bad) 'missing or invalid expedition marker'
    }
    $feature.expedition=$true
    Write-VaultFixture
    foreach($option in @(@{Mode='Solo'},@{Weapon='spear'},@{FromPier=$true},@{RideTrial=$true})){
        $bad=& $play @option -Expedition -Profiles $profiles -DryRun -Language EN
        Assert-VaultFixture ($LASTEXITCODE -eq 1 -and !$bad) 'practice kit or riding in an expedition'
    }
    $normal=& $play -Expedition -Opening -Profiles $profiles -DryRun -Language EN
    Assert-VaultFixture ($normal.Arguments.Contains('-Expedition -RegiaOpening ') -and
        $normal.Arguments -notmatch '-Regia(Iron|Folio|Style)') 'resident opening uses the game default'
    $title=& $play -Expedition -Iron -Opening -Profiles $profiles -DryRun -Language PT
    Assert-VaultFixture ($title.Arguments.StartsWith('-ManganaHome -Expedition -RegiaOpening -NoYardSave -DistrictWalk -PT ') -and
        $title.Arguments.EndsWith('-RegiaIron')) 'resident start and explicit language'
    $existing=Join-Path $root 'Existing'
    $prefs=Join-Path $existing 'Resident/Saved/FirstHill'
    New-Item -ItemType Directory -Path $prefs|Out-Null
    [IO.File]::WriteAllText((Join-Path $prefs 'Settings.json'),'{}')
    $resume=& $play -Expedition -Iron -Opening -Profiles $existing -DryRun
    Assert-VaultFixture ($resume.Language -ceq 'Saved' -and $resume.Arguments -notmatch ' -(EN|PT) ') 'keep title language'
    $explicit=& $play -Expedition -Iron -Opening -Language EN -Profiles $existing -DryRun
    Assert-VaultFixture ($explicit.Arguments.Contains('-DistrictWalk -EN ')) 'override title language'
    $one=& $play -Expedition -Profiles $profiles -DryRun -Language EN
    $two=& $play -Expedition -Profiles $profiles -DryRun -Language PT
    Assert-VaultFixture ($one.UserDir -ceq $two.UserDir -and $one.UserDir -ceq (Join-Path $profiles 'Resident') -and
        $one.UserDir -cne $resident.UserDir -and $one.Arguments.StartsWith('-ManganaHome -Expedition -NoYardSave -DistrictWalk -EN ') -and
        $two.Arguments.Contains('-DistrictWalk -PT') -and !$two.Arguments.Contains('-VaultWeapon')) 'stable resident profile'
    Assert-VaultFixture (!$one.Arguments.Contains('DaphneSeed') -and !$two.Arguments.Contains('DaphneSeed')) 'unspecified seed stays unset'
    # Keep the old marker and game together. An explicit -Windows selects
    # the target's capabilities even when this launcher supports Daphne.
    $older=Join-Path $root 'Older'
    New-Item -ItemType Directory -Path $older | Out-Null
    Copy-Item -LiteralPath $mark -Destination $older
    Copy-Item -LiteralPath $windows -Destination $older -Recurse
    $prior=Join-Path $older 'Windows'
    foreach($flag in $null,$false,'true',1){
        if($null -ne $flag){$feature.daphne=$flag}
        Write-VaultFixture
        $bad=& $play -Windows $windows -Expedition -DaphneSeed 1151 -Profiles $profiles -Language PT -DryRun
        Assert-VaultFixture ($LASTEXITCODE -eq 1 -and !$bad) 'missing or invalid Daphne marker'
    }
    $feature.daphne=$true
    Write-VaultFixture
    $bad=& $play -Windows $prior -Expedition -DaphneSeed 1150 -Profiles $profiles -Language EN -DryRun
    Assert-VaultFixture ($LASTEXITCODE -eq 1 -and !$bad) 'new launcher refuses a palace seed in an older package'
    $legacy=& $play -Windows $prior -Expedition -Profiles $profiles -Language EN -DryRun
    Assert-VaultFixture ($legacy.Arguments -ceq $one.Arguments -and $legacy.Executable.StartsWith($prior)) 'older expedition keeps the resident'
    foreach($seed in 1,1150,1151,2147483647){
        foreach($plain in $one,$two){
            $plan=& $play -Expedition -DaphneSeed $seed -Profiles $profiles -Language $plain.Language -DryRun
            $expected=$plain.Arguments.Replace('-Expedition ',"-Expedition -DaphneSeed=$seed ")
            Assert-VaultFixture ($plan.Arguments -ceq $expected -and $plan.UserDir -ceq $one.UserDir -and
                $plan.Weapon -ceq 'Chest' -and $plan.Mode -ceq 'Expedition') "resident seed $seed in $($plain.Language)"
        }
    }
    foreach($seed in '0','-1','2147483648','1150.5','1e3','0x47e','1150 -FromPier',''){
        $bad=& $play -Expedition -DaphneSeed $seed -Profiles $profiles -DryRun -Language PT
        Assert-VaultFixture ($LASTEXITCODE -eq 1 -and !$bad) "invalid seed '$seed'"
    }
    $refused=$false
    try{& $play -Expedition -Profiles $profiles -DryRun -DaphneSeed | Out-Null}
    catch [System.Management.Automation.ParameterBindingException]{$refused=$true}
    Assert-VaultFixture $refused 'missing seed value'
    $feature.riding=$true
    foreach($flag in $null,$false,'true'){
        if($null -ne $flag){$feature.first_hill_game=$flag}
        Write-VaultFixture
        $value=& $play -FirstHillGame -Profiles $profiles -DryRun -Language EN
        Assert-VaultFixture ($LASTEXITCODE -eq 1 -and !$value) 'missing or invalid arrival marker'
    }
    $feature.first_hill_game=$true
    foreach($key in 'riding','expedition','resident_door'){
        $feature[$key]=$false
        Write-VaultFixture
        $value=& $play -FirstHillGame -Profiles $profiles -DryRun -Language PT
        Assert-VaultFixture ($LASTEXITCODE -eq 1 -and !$value) 'incomplete First Hill features'
        $feature[$key]=$true
    }
    Write-VaultFixture
    foreach($option in @(@{},@{FromHome=$true},@{FromPier=$true},@{RideTrial=$true},
        @{Expedition=$true;FromPier=$true},@{Expedition=$true;RideTrial=$true},
        @{Expedition=$true;Mode='Passage'},@{Expedition=$true;Weapon='sword'})){
        $bad=& $play @option -DaphneSeed 1150 -Profiles $profiles -DryRun -Language EN
        Assert-VaultFixture ($LASTEXITCODE -eq 1 -and !$bad) 'seed outside the saved expedition or conflicting options'
    }
    foreach($start in @(@{FromHome=$true;FromPier=$true},@{FromPier=$true;RideTrial=$true},@{RideTrial=$true;FromHome=$true})){
        $value=& $play @start -Profiles $profiles -DryRun -Language EN
        Assert-VaultFixture ($LASTEXITCODE -eq 1 -and !$value) 'conflicting destinations'
    }
    $boat=& $play -FromPier -Mode Solo -Weapon longsword -Profiles $profiles -Language EN -DryRun
    $track=& $play -RideTrial -Profiles $profiles -Language PT -DryRun
    Assert-VaultFixture ($boat.Arguments.StartsWith('-RideHome -VaultMode=Solo -VaultWeapon=longsword -NoYardSave -DistrictWalk -EN ')) 'landing and duel'
    Assert-VaultFixture ($track.Arguments.StartsWith('-RideTrial -VaultMode=Passage -VaultWeapon=sword -NoYardSave -DistrictWalk -PT ') -and
        $track.UserDir -ne $boat.UserDir) 'Hippodrome and separate profiles'
    foreach($flag in $null,$false,'true'){
        if($null -ne $flag){$feature.close_view=$flag}
        Write-VaultFixture
        $value=& $play -CloseView -Profiles $profiles -DryRun -Language PT
        Assert-VaultFixture ($LASTEXITCODE -eq 1 -and !$value) 'missing or invalid close view marker'
    }
    $feature.close_view=$true
    Write-VaultFixture
    $near=& $play -Mode Solo -Weapon longsword -CloseView -Profiles $profiles -Language EN -DryRun
    $regular=& $play -Mode Solo -Weapon longsword -Profiles $profiles -Language EN -DryRun
    $original=& $play -Mode Solo -Weapon longsword -CloseView -OriginalTraveller -Profiles $profiles -Language EN -DryRun
    Assert-VaultFixture ($original.Arguments.Replace($original.UserDir,$near.UserDir) -eq "$($near.Arguments) -OriginalTraveller") 'same fight on original traveller'
    Assert-VaultFixture ($near.Arguments.EndsWith(' -VaultCloseView') -and
        !$near.Arguments.Contains('-VaultForce') -and !$regular.Arguments.Contains('-VaultCloseView') -and
        $near.Arguments.Replace($near.UserDir,$regular.UserDir) -eq "$($regular.Arguments) -VaultCloseView") 'close view only changes the starting camera'
    foreach($start in @(@{FromHome=$true},@{FromPier=$true},@{RideTrial=$true},@{Mode='Solo'},@{Weapon='axe'})){
        $value=& $play @start -FirstHillGame -Profiles $profiles -DryRun -Language EN
        Assert-VaultFixture ($LASTEXITCODE -eq 1 -and !$value) 'arrival uses saved resident and equipment'
    }
    foreach($entry in $one,$two){
        $game=& $play -FirstHillGame -Profiles $profiles -DryRun -Language $entry.Language
        Assert-VaultFixture ($game.UserDir -ceq $entry.UserDir -and
            $game.Arguments -ceq $entry.Arguments.Replace('-ManganaHome','-FirstHillGame')) 'shared resident and language on First Hill'
    }
    if($env:OS -eq 'Windows_NT'){
        $hill=Join-Path $root 'Play First Hill.cmd'
        Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'Play First Hill.cmd') -Destination $hill
        $entry=& $hill -DryRun -Profiles $profiles -Language EN
        Assert-VaultFixture ($LASTEXITCODE -eq 0 -and ($entry -join ' ') -match '-FirstHillGame -Expedition') 'double-click First Hill entry'
    }
    foreach($bad in @(@{Mode='old'},@{Weapon='long sword'},@{Language='unknown'})){
        $refused=$false
        try{& $play @bad -Profiles $profiles -DryRun | Out-Null}catch [System.Management.Automation.ParameterBindingException]{$refused=$true}
        Assert-VaultFixture $refused 'invalid option'
    }
    if($env:OS -eq 'Windows_NT'){
        # Exercise this host directly, even when the cmd shim prefers a different one.
        $shellName=if($PSVersionTable.PSEdition -eq 'Core'){'pwsh.exe'}else{'powershell.exe'}
        $entry=& (Join-Path $PSHOME $shellName) -NoLogo -NoProfile -NonInteractive -File $play -DryRun -Profiles $profiles -Language EN
        Assert-VaultFixture ($LASTEXITCODE -eq 0 -and ($entry -join ' ') -match '-VaultMode=Passage -VaultWeapon=sword') 'host -File defaults'
        $entry=& $cmd -DryRun -Profiles $profiles -Mode Pack -Language PT -Weapon axe
        Assert-VaultFixture ($LASTEXITCODE -eq 0 -and ($entry -join ' ') -match '-VaultMode=Pack -VaultWeapon=axe' -and
            ($entry -join ' ') -match '-DistrictWalk -PT') 'cmd handoff'
        $entry=& $cmd -DryRun -FromHome -Profiles $profiles -Language EN
        Assert-VaultFixture ($LASTEXITCODE -eq 0 -and ($entry -join ' ') -match '-ManganaHome -VaultMode=Passage') 'cmd resident'
        foreach($language in 'EN','PT'){
            $seed=if($language -eq 'EN'){1150}else{1151}
            $entry=& $expedition -DaphneSeed $seed -Profiles $profiles -Language $language -DryRun
            $line=($entry -join ' ') -replace '\s+',' '
            Assert-VaultFixture ($LASTEXITCODE -eq 0 -and
                $line.Contains("-ManganaHome -Expedition -DaphneSeed=$seed -NoYardSave -DistrictWalk -$language ")) "cmd seed $seed in $language"
        }
    }
    foreach($wrong in 'HagiaSophia','firsthill',''){
        $build.level=$wrong
        Write-VaultFixture
        Test-VaultRefusal 'wrong level'
    }
    $build.level='FirstHill'
    foreach($item in $build,$feature){
        $item.schema='1'
        Write-VaultFixture
        Test-VaultRefusal 'schema type'
        $item.schema=1
    }
    $feature.git_commit='b'*40
    Write-VaultFixture
    Test-VaultRefusal 'other revision'
    $feature.git_commit=$build.git_commit
    $feature.shipping_sha256='f'*64
    Write-VaultFixture
    Test-VaultRefusal 'other executable'
    $feature.shipping_sha256=$hash
    foreach($file in $mark,$stamp){
        Write-VaultFixture
        [IO.File]::WriteAllText($file,('['+[IO.File]::ReadAllText($file)+']'))
        Test-VaultRefusal 'array stamp'
        [IO.File]::WriteAllText($file,'{bad')
        Test-VaultRefusal 'invalid json'
    }
    Write-VaultFixture
    [IO.File]::AppendAllText($exe,'Changed bytes')
    Test-VaultRefusal 'changed binary'
    Assert-VaultFixture (!(Test-Path -LiteralPath $profiles)) 'dry run created no session files'
    Write-Output "PASS $script:count Bell Vault launcher checks on PowerShell $($PSVersionTable.PSVersion)."
}finally{
    $actual=(Resolve-Path -LiteralPath $root).ProviderPath
    if((Split-Path -Parent $actual) -eq $base.TrimEnd('\','/') -and (Split-Path -Leaf $actual) -ceq $leaf -and
        $leaf -match '^Regia vault [0-9a-f]{32}$' -and !((Get-Item -LiteralPath $actual -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)){
        Remove-Item -LiteralPath $actual -Force -Recurse
    }
}
