# Offline on Windows PowerShell 5.1 or PowerShell 7. No cooked project needed.
# To exercise generated route inputs, pass -RouteFolder <District/Saved/DistrictReview>.
[CmdletBinding()]
param([string]$RouteFolder)
$ErrorActionPreference='Stop'
$base=(Resolve-Path -LiteralPath ([IO.Path]::GetTempPath())).ProviderPath
$leaf='Iwt_'+[guid]::NewGuid().ToString('N').Substring(0,16)
$scratch=Join-Path $base $leaf
$package=Join-Path $scratch 'Game Package'
$shipping=Join-Path $package 'Regia/Binaries/Win64/Regia-Win64-Shipping.exe'
$bootstrap=Join-Path $package 'Regia.exe'
$runner=Join-Path $scratch 'Tools/InterfaceWalk.ps1'
$fixture=@{cases=0;calls=0;style=('Abcdef'*14+'646401');package=$package;bootstrap=$bootstrap}

function New-InterfaceRoutes {
    # Only the stop names and record shapes matter to this runner. The
    # scripted trade and water actions are distinct from their camera marks.
    $marks=@{
        BreadTrade='Street,Counter,Inspect,Relight,Close'
        MarketDay='Grocer,_Away'
        QuayTrade='Counter,_Away'
        SeaDrop='Rail'
        AreaRun='Landing,SamePier,TooSoon,Road,Passing,Return,Gardens,AlreadySeen'
        RelicStudy='Approach,Object,FromSide,LookAway,Behind,Evening'
        GalataChain='Open,Raise,Raised,ClosedWide,Lower,Reverse,Release,OpenAgain'
        GalataShow='Both,Harbour,Chain,Hill,Passage'
        Bookmarks='Save0,Leave0,Restore0'
        Flight='Bakery,Vault,Dusk,Clear'
        LightDesk='Approach,Peel,Walkup,Counter'
    }
    foreach($name in $marks.Keys){
        $stops=@()
        foreach($label in $marks[$name].Split(',')){
            $stop=@($label,1.25,-2,3,0,90,1.5,$true,$false)
            if($name -eq 'Flight'){$stop+=82}
            if($label -eq 'Evening'){$stop[8]=$true;$stop+=@(70,$true)}
            $stops+=,$stop
        }
        @{stops=$stops} | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath "$scratch/$name.json" -Encoding UTF8
    }
}

# Intercept both Activity.ps1 and the launch. Even the package files are
# small text fixtures. No native game, installed engine or GPU is used.
function Get-CimInstance {
    if($fixture.fault -eq 'playing'){[pscustomobject]@{Name='Regia.exe'}}
    if($fixture.fault -eq 'editing'){[pscustomobject]@{Name='UnrealEditor.exe';CommandLine=''}}
}
function Get-Process {
    if($fixture.fault -eq 'rendering'){[pscustomobject]@{Name='blender'}}
}
function Start-Process {
    param($FilePath,$ArgumentList,$WorkingDirectory,[switch]$PassThru,[switch]$Wait,$WindowStyle)
    $fixture.calls++
    if($FilePath -ne $fixture.bootstrap -or $WorkingDirectory -ne $fixture.package -or
       $WindowStyle -ne 'Hidden' -or !$Wait -or !$PassThru){throw 'Incorrect package launch.'}
    $user=($ArgumentList -match '^-UserDir="')[0] -replace '^-UserDir="(.*)"$','$1'
    if($user -ne $fixture.profile){throw 'Expected an isolated profile.'}
    $pending=Get-Content -LiteralPath "$user/run.json" -Raw -Encoding UTF8 | ConvertFrom-Json
    if($pending.status -ne 'pending' -or $null -ne $pending.exit_code){throw 'No pending receipt before launch.'}
    $routeName=$fixture.route
    foreach($arg in '-unattended','-RenderOffscreen','-PreviewUI','-NoSound','-fps=30','-UseFixedTimeStep','-ResX=1600','-ResY=900',"-RegiaTest=$routeName"){
        if($ArgumentList -cnotcontains $arg){throw "Missing $arg"}
    }
    if(($ArgumentList -contains '-PT') -ne $fixture.pt){throw 'Language flag mismatch.'}
    $fault=$fixture.fault
    $expected=if($fault -eq 'default'){''}else{"-RegiaStyle=$($fixture.style)"}
    if((($ArgumentList -match '^-RegiaStyle=') -join ',') -cne $expected){throw 'Style flag mismatch.'}
    if($fault -eq 'launch'){throw 'Synthetic launch failure.'}
    $folder="$user/Saved/DistrictReview/$routeName"
    New-Item -ItemType Directory -Path $folder | Out-Null
    $lines=@('passed=1','width=1600','height=900','portraitGaps=0','stops=5')
    if($routeName -eq 'TrackViews' -and $ArgumentList -cnotcontains '-PreviewMap'){throw 'Missing map preview flag.'}
    if($routeName -eq 'CryptWalk' -and $ArgumentList -cnotcontains '-ManganaGrove'){throw 'Missing grove start.'}
    if($fixture.hill -and $fault -ne 'nomap'){
        $lines+=if($fault -eq 'wrongmap'){'UI map v1 HagiaSophia'}else{'UI map v1 FirstHill'}
        if($fault -eq 'repeatmap'){$lines+='UI map v1 FirstHill'}
        if($fault -eq 'badmap'){$lines+='UI map v2 Test'}
    }
    if($fault -notin 'style','default'){$lines+="UI style v1 $($fixture.style)"}
    switch($fault){
        'echo'        {$lines+='UI style v1 conflicting'}
        'zero'        {$lines[4]='stops=0'}
        'missingstop' {$lines[4]=''}
        'native'      {$lines[0]='passed=0'}
        'conflict'    {$lines+='passed=0'}
        'portrait'    {$lines[3]='portraitGaps=1'}
        'resolution'  {$lines[1]='width=1024'}
        'identity'    {[IO.File]::AppendAllText("$folder.json",' ')}
    }
    if($fault -ne 'missing'){$lines | Set-Content -LiteralPath "$folder/result.txt" -Encoding UTF8}
    if($fault -ne 'absent'){
        $width=if($fault -eq 'size'){720}else{1600}
        foreach($label in $fixture.names.Split(',')){
            $file="$folder/$label.png"
            if($fault -eq 'corrupt'){[IO.File]::WriteAllBytes($file,[byte[]]::new(1024));continue}
            $picture=[Drawing.Bitmap]::new($width,900)
            try{
                $picture.SetPixel(0,0,[Drawing.Color]::FromArgb(255,$fixture.cases,[int]$label[0],$label.Length))
                $picture.Save($file,[Drawing.Imaging.ImageFormat]::Png)
            }finally{$picture.Dispose()}
        }
    }
    $process=[pscustomobject]@{ExitCode=if($fault -eq 'exit'){17}else{0}}
    Add-Member -InputObject $process -MemberType ScriptMethod -Name Refresh -Value {}
    return $process
}

function Test-InterfaceRun([string]$Name,[string]$Samples,[string]$Fault='',[switch]$Portuguese){
    $fixture.cases++
    $profileDir=Join-Path $scratch "P$($fixture.cases)"
    $fixture.profile=$profileDir
    $fixture.route=$Name
    $fixture.names=$Samples
    $fixture.pt=[bool]$Portuguese
    $fixture.fault=$Fault
    $options=@{Route=$Name;Samples=$Samples;RouteFolder=$fixture.routes;Output=$profileDir;Windows=$package;Portuguese=$Portuguese}
    if($Fault -ne 'default'){$options.Style=$fixture.style}
    if($Fault -eq 'invalid'){$options.Style='F'*90}
    if($Fault -eq 'existing'){New-Item -ItemType File -Path "$profileDir/keep.txt" -Value 'keep' -Force | Out-Null}
    $starts=$fixture.calls
    $problem=$null
    try{$output=& $runner @options}catch{$problem=$_}
    if($Fault -in 'playing','rendering','editing','unknown','duplicate','badname','reserved','invalid','existing','stamp','malformed'){
        if(!$problem -or $fixture.calls -ne $starts -or (Test-Path -LiteralPath "$profileDir/run.json")){throw "Failed to reject $Fault before launch."}
        if($Fault -eq 'reserved' -and $problem.Exception.Message -notmatch 'Reserved route'){throw $problem}
        if($Fault -eq 'existing' -and (Get-Content -LiteralPath "$profileDir/keep.txt" -Raw) -ne 'keep'){throw 'Existing profile changed.'}
        return
    }
    if($fixture.calls -ne $starts+1){throw "Expected one simulated launch for $Name $Fault. $problem"}
    $raw=Get-Content -LiteralPath "$profileDir/run.json" -Raw -Encoding UTF8
    if($raw -match 'Iwt_|[a-zA-Z]:[\\/]|Game Package'){throw 'A machine path escaped into a receipt.'}
    $run=$raw | ConvertFrom-Json
    if($Fault -and $Fault -ne 'default'){
        $expected=@{
            exit='engine_exit';launch='launch';identity='identity';style='style';echo='style'
            native='result';zero='result';missingstop='result';conflict='result';portrait='result';resolution='result';missing='result'
            corrupt='image';size='image';absent='image'
            wrongmap='result';nomap='result';repeatmap='result';badmap='result'
        }[$Fault]
        if(!$problem -or $run.status -ne 'failed' -or $run.error -ne $expected){throw "Wrong $Fault result $($run.error). $problem"}
        if($Fault -eq 'exit' -and $run.exit_code -ne 17){throw 'Lost the native exit code.'}
        return
    }
    if($problem){throw $problem}
    $language=if($Portuguese){'pt-BR'}else{'en'}
    if($output -cne "Verified $Name $Samples" -or $run.schema -ne 1 -or $run.status -ne 'passed' -or
        $null -eq $run.exit_code -or $run.exit_code -ne 0 -or $run.route -cne $Name -or $run.language -ne $language -or
        $run.renderer -ne 'offscreen' -or $run.width -ne 1600 -or $run.height -ne 900 -or $run.fps -ne 30 -or
        $run.build.stamp -ne 'verified' -or $run.build.shipping_sha256 -ne $fixture.hash -or
        $run.evidence.stops -ne 5 -or ($run.shots.name -join ',') -cne $Samples){throw "Incorrect $Name receipt."}
    if($Fault -eq 'default'){if($run.style){throw 'Unexpected default style echo.'}}
    elseif($run.style -cne $fixture.style){throw 'Style confirmation missing.'}
    $relative="Saved/DistrictReview/$Name"
    if($run.evidence.route -cne "$relative.json" -or $run.evidence.result -cne "$relative/result.txt" -or
        $run.evidence.route_sha256 -ne (Get-FileHash -LiteralPath "$($fixture.routes)/$Name.json").Hash -or
        $run.evidence.result_sha256 -ne (Get-FileHash -LiteralPath "$profileDir/$relative/result.txt").Hash){throw "Incorrect $Name provenance."}
    foreach($shot in $run.shots){
        $expectedLanguage=if($Name -ne 'Flight'){$language}elseif($shot.name -eq 'Dusk'){'pt-BR'}else{'en'}
        if($shot.language -ne $expectedLanguage -or $shot.path -cne "$relative/$($shot.name).png" -or
            (Get-FileHash -LiteralPath "$profileDir/$($shot.path)").Hash -ne $shot.sha256){throw "Incorrect $Name shot metadata."}
    }
}

New-Item -ItemType Directory -Path $scratch | Out-Null
try{
    New-Item -ItemType Directory -Path "$scratch/Tools" | Out-Null
    foreach($tool in 'InterfaceWalk.ps1','Activity.ps1','YardRun.ps1'){
        Copy-Item -LiteralPath "$PSScriptRoot/$tool" -Destination "$scratch/Tools"
    }
    if($RouteFolder){
        $fixture.routes=(Resolve-Path -LiteralPath $RouteFolder).ProviderPath
        $mode='supplied'
    }else{
        New-InterfaceRoutes
        $fixture.routes=$scratch
        $mode='synthetic'
    }
    New-Item -ItemType File -Path $shipping -Value 'Synthetic game' -Force | Out-Null
    New-Item -ItemType File -Path $bootstrap -Value 'Synthetic bootstrap' | Out-Null
    $fixture.hash=(Get-FileHash -LiteralPath $shipping).Hash
    @{schema=1;git_commit=('a'*40);shipping_sha256=$fixture.hash} | ConvertTo-Json | Set-Content -LiteralPath "$package/RegiaBuild.json" -Encoding UTF8
    Test-InterfaceRun BreadTrade 'Carrying,Prompt,NoCoins,ByLamplight' -Portuguese
    Test-InterfaceRun MarketDay 'Reach,Carry'
    Test-InterfaceRun QuayTrade 'Push'
    Test-InterfaceRun SeaDrop 'Pail'
    Test-InterfaceRun AreaRun 'Gardens'
    Test-InterfaceRun RelicStudy 'Approach,Object'
    Test-InterfaceRun GalataChain 'Open,Raise,ClosedWide'
    Test-InterfaceRun GalataShow 'Hill'
    Test-InterfaceRun Bookmarks 'Save0,Restore0'
    Test-InterfaceRun Flight 'Bakery,Dusk' -Portuguese
    Test-InterfaceRun LightDesk 'Approach,Peel,Walkup,Counter'
    Test-InterfaceRun AreaRun 'SamePier' 'default'
    foreach($fault in 'playing','editing','rendering','invalid','existing','exit','identity','style','echo','native',
        'zero','missingstop','corrupt','conflict','portrait','resolution','missing','size','absent','launch'){
        Test-InterfaceRun BreadTrade 'Prompt' $fault
    }
    Test-InterfaceRun BreadTrade 'Counter' 'unknown'
    Test-InterfaceRun BreadTrade 'Prompt,Prompt' 'duplicate'
    Test-InterfaceRun BreadTrade '../secret' 'badname'
    Test-InterfaceRun CON 'Test' 'reserved'
    $fixture.routes=$scratch
    '{"stops":[["bad",0,1,2,3,4,5,true,null]]}' | Set-Content -LiteralPath "$scratch/Synthetic.json"
    Test-InterfaceRun Synthetic 'bad' 'malformed'
    '{"stops":[["Stop_A",0,1,2,3,4,5,true,false]]}' | Set-Content -LiteralPath "$scratch/Synthetic.json"
    Test-InterfaceRun Synthetic 'Stop_A'
    $fixture.hill=$true
    @{schema=1;git_commit=('a'*40);shipping_sha256=$fixture.hash;level='FirstHill'} |
        ConvertTo-Json | Set-Content -LiteralPath "$package/RegiaBuild.json" -Encoding UTF8
    foreach($name in 'TrackViews','CryptWalk'){
        Copy-Item -LiteralPath "$scratch/Synthetic.json" -Destination "$scratch/$name.json"
        Test-InterfaceRun $name 'Stop_A'
    }
    foreach($fault in 'nomap','wrongmap','repeatmap','badmap'){Test-InterfaceRun Synthetic 'Stop_A' $fault}
    [IO.File]::AppendAllText($shipping,'changed')
    Test-InterfaceRun Synthetic 'Stop_A' 'stamp'
    Write-Output "PASS $($fixture.cases) offline InterfaceWalk cases, $($fixture.calls) simulated launches, 11 $mode routes."
}finally{
    $actual=(Resolve-Path -LiteralPath $scratch).ProviderPath
    if($actual -ne [IO.Path]::GetFullPath((Join-Path $base $leaf)) -or $leaf -notmatch '^Iwt_[a-f0-9]{16}$'){
        throw 'Unexpected interface fixture directory.'
    }
    Remove-Item -LiteralPath $actual -Recurse -Force
}
