# Run the real Windows executable from its distribution root. Keep personal
# settings outside the test tree. Wait for the bootstrapper and its child.
[CmdletBinding()]
param(
    [string]$Folder='..\DistrictTrial\Windows',
    [string]$RouteFolder='Saved\DistrictReview',
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Label='Trial29',
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Route='Zeuxippos',
    [int]$Width=1920,[int]$Height=1080,[int]$Fps=30,
    [switch]$LiveTiming,[switch]$Mute,[switch]$Direct,[switch]$Portuguese,
    [switch]$ShowUI,[switch]$Cap,[switch]$ShowMap,[switch]$ShowHelp,[switch]$ShowSources,
    [switch]$GalataWalk,
    [switch]$GroundOnly,[switch]$CaptureMix,[switch]$CheckCrowd,[switch]$ShowOptions,[switch]$ShowKeyGuide,
    [switch]$SimpleCrowd,[switch]$StreamPortraits,[switch]$Shoulder,
    [ValidateRange(0,600)][int]$PortraitDelayFrames=0,
    [switch]$QuietView,[switch]$BackgroundFilm,[switch]$FilmProof,
    [ValidateRange(0,1199)][int]$SkySeconds,
    [ValidateRange(0,353)][int]$LunarDay,
    [switch]$RecordLight,[string]$LightProfile
)
$ErrorActionPreference='Stop'
if($LightProfile){
    $profileFile=Get-Item -LiteralPath $LightProfile
    if($profileFile -isnot [System.IO.FileInfo] -or $profileFile.Extension -ne '.json' -or
        $profileFile.Length -lt 30 -or $profileFile.Length -gt 8192){
        throw 'Expected an F3 lighting bank saved as a JSON file of 30 to 8192 bytes.'
    }
}
. "$PSScriptRoot/Activity.ps1"
$activity=Get-DistrictEditorState
Push-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
try {
    if($ShowKeyGuide){
        if($Route -ne 'MilionEntry' -or $ShowOptions -or $ShowHelp -or $ShowMap -or $ShowSources){
            throw 'Preview the key guide on MilionEntry with the other panels closed.'
        }
        $ShowUI=$true
    }
    $filmSky=$PSBoundParameters.ContainsKey('SkySeconds')
    $dateSky=$PSBoundParameters.ContainsKey('LunarDay')
    if($filmSky -and ($Route -notin 'WalkFilm','StreetFilm','QuayFilm' -or $LightProfile -or $RecordLight -or $GroundOnly)){
        throw 'SkySeconds is for a rendered live-sky walk or street take without a lighting desk preset.'
    }
    if($dateSky -and !$filmSky -and $Route -notin 'SkyReel','SkyCycle','SkyEclipse','SkyFilm'){throw 'Choose a live sky take for LunarDay.'}
    if($Route -eq 'SkyReel' -and ($QuietView -or $LiveTiming -or $GroundOnly -or $Fps -ne 30)){throw 'SkyReel needs a rendered 30 Hz fixed clock.'}
    if($GroundOnly -and ($ShowUI -or $ShowMap -or $ShowHelp -or $ShowSources -or $ShowOptions -or $LiveTiming)){throw 'Ground checks produce no rendered images or timing profile.'}
    if($CaptureMix -and ($Mute -or $LiveTiming)){throw 'Audio review requires a fixed timestep and the audio mixer.'}
    if($activity.Editing -or (Get-Process -Name blender -ErrorAction SilentlyContinue)){throw 'Another render or editor is active.'}
    if(!$GroundOnly -and !$QuietView -and !$BackgroundFilm -and $activity.Playing){throw 'A game is already running.'}
    if($FilmProof -and $Route -ne 'WalkFilm'){throw 'FilmProof samples the single take only.'}
    if($BackgroundFilm){
        if($Route -ne 'WalkFilm' -or $GroundOnly -or $QuietView -or $LiveTiming -or $Cap -or $Fps -ne 30 -or $Width -gt 1920 -or $Height -gt 1080 -or (!$CaptureMix -and !$Mute)){throw 'Use BackgroundFilm for a fixed 30 Hz offscreen WalkFilm at up to 1080p with CaptureMix or Mute.'}
        $gpu=(nvidia-smi --id=0 --query-gpu=memory.free,utilization.gpu --format=csv,noheader,nounits).Split(',')
        if($LASTEXITCODE -or [int]$gpu[0] -lt 7350 -or [int]$gpu[1] -gt 75){throw 'Too little spare graphics capacity for a take.'}
    }
    if($QuietView){
        if($GroundOnly -or $CaptureMix -or $LiveTiming -or $Cap -or $Width -gt 1440 -or $Height -gt 810){throw 'Use QuietView for silent stills up to 1440x810.'}
        $gpu=(nvidia-smi --id=0 --query-gpu=memory.free,utilization.gpu --format=csv,noheader,nounits).Split(',')
        if($LASTEXITCODE -or [int]$gpu[0] -lt 6500 -or [int]$gpu[1] -gt 90){throw 'Too little spare graphics capacity for stills.'}
        $poses=Get-Content -Raw -LiteralPath (Join-Path $RouteFolder "$Route.json")|ConvertFrom-Json
        foreach($pose in $poses.stops){if(!$pose[7]){throw 'Use QuietView for stationary camera positions only.'}}
    }
    $root=(Resolve-Path -LiteralPath $Folder).Path
    if($Route -eq 'CheckDoors'){
        if(!$GroundOnly -or $LightProfile -or $RecordLight){throw 'Use -Route CheckDoors -GroundOnly for the First Hill entrance test.'}
        $stamp=Get-Content -LiteralPath "$root\RegiaBuild.json" -Raw -Encoding UTF8 | ConvertFrom-Json
        if($stamp.level -cne 'FirstHill'){throw 'CheckDoors needs a First Hill package.'}
    }
    if(Get-Process -Name Regia-Win64-Shipping -ErrorAction SilentlyContinue|Where-Object {$_.Path -and $_.Path.StartsWith($root+'\',[StringComparison]::OrdinalIgnoreCase)}){throw 'This distribution is in use.'}
    $game=Join-Path $root $(if($Direct){'Regia\Binaries\Win64\Regia-Win64-Shipping.exe'}else{'Regia.exe'})
    if(!(Test-Path -LiteralPath $game -PathType Leaf)){throw "Missing $game"}
    $test=Join-Path $PWD "Checks\$Label"
    if($QuietView){
        # Isolate the frame limiter from all playthroughs and measurements.
        # -UseFixedTimeStep bypasses real time throttling in UEngine.
        $test=Join-Path $test 'Stills'
        $ini=Join-Path $test 'Saved\Config\Windows'
        New-Item -ItemType Directory -Path $ini -Force | Out-Null
        @('[/Script/Engine.Engine]','bUseFixedFrameRate=True','FixedFrameRate=7.5','[SystemSettings]','t.MaxFPS=7.5') | Set-Content -LiteralPath "$ini\Engine.ini" -Encoding ascii
    }
    $target=Join-Path $test 'Saved\DistrictReview'
    $output=Join-Path $target "$Route\result.txt"
    New-Item -ItemType Directory -Path $target -Force|Out-Null
    $flags=@('-unattended','-RenderOffscreen','-windowed',"-ResX=$Width","-ResY=$Height",'-NoSplash','-NoPause',('-UserDir="'+$test+'"'))
    if($Route -eq 'CheckDoors'){
        # Drive the real player. RegiaTest would bypass the interaction keys.
        $flags+=@('-FirstHill','-ManganaHome','-CheckDoors','-NoYardSave')
    }else{
        Copy-Item -LiteralPath (Join-Path $RouteFolder "$Route.json") -Destination $target
        $flags+="-RegiaTest=$Route"
    }
    if($LightProfile){
        New-Item -ItemType Directory -Path "$target\$Route" -Force|Out-Null
        Copy-Item -LiteralPath $profileFile.FullName -Destination "$target\$Route\InputLight.json"
        $flags+='-ReplayLight'
    }elseif($RecordLight){$flags+='-RecordLight'}
    if($LiveTiming){ $flags+=@('-novsync','-ProfileWalk') }elseif($QuietView){$flags+='-corelimit=4'}else{ $flags+=@('-UseFixedTimeStep',"-fps=$Fps") }
    if($filmSky){$flags+="-SkySeconds=$SkySeconds"}
    if($dateSky){$flags+="-LunarDay=$LunarDay"}
    if($BackgroundFilm){$flags+=@('-BackgroundFilm','-corelimit=4')}
    if($FilmProof){$flags+='-FilmProof'}
    if($GroundOnly){$flags+=@('-nullrhi','-corelimit=4')}
    if($GalataWalk){
        if($Route -notmatch '^Galata(Foot|Ground|Grove|Ridge|Market|Twilight|Entry|Ride|Overview|Verge)(Views)?$'){
            throw 'Choose an explicit Galata walking route for the north bank.'
        }
        $flags+=@('-GalataWalk','-DistrictWalk','-NoYardSave')
    }else{
        $flags+=@(Get-DistrictEntryOptions -Route $Route)
    }
    # The four temporary visits must finish their startup record before
    # the test exits. An old record from a previous run never matches.
    $ticket=$null
    if($flags -like '-PalaceVisit=*'){
        $ticket=[Guid]::NewGuid().ToString('N')
        $flags+=@('-FirstHill',"-PalaceBoot=$ticket")
    }
    if($CheckCrowd){$flags+='-CheckCrowd'}
    if($Shoulder){$flags+='-Shoulder'}
    if($SimpleCrowd){$flags+='-SimpleCrowd'}
    if($StreamPortraits){$flags+='-StreamPortraits'}
    if($PortraitDelayFrames){$flags+="-PortraitDelayFrames=$PortraitDelayFrames"}
    if($CaptureMix){$flags+=@('-ForceSound','-DeterministicAudio','-ReviewMix','-ini:Engine:[Audio]:UnfocusedVolumeMultiplier=1.0')}
    elseif($Mute -or $GroundOnly -or $QuietView){ $flags+='-NoSound' }else{ $flags+='-ForceSound' }
    if($Portuguese){$flags+='-PT'}
    if($ShowUI -or $ShowMap -or $ShowHelp -or $ShowSources -or $ShowOptions){$flags+='-PreviewUI'}
    if($ShowOptions){$flags+='-PreviewOptions'}
    if($ShowKeyGuide){$flags+='-PreviewKeyGuide'}
    if($ShowMap){$flags+='-PreviewMap'}
    if($ShowHelp){$flags+='-PreviewHelp'}
    if($ShowSources){$flags+='-PreviewSources'}
    if($Cap){$flags+='-RegiaCap'}
    $start=Get-Date
    Write-Host "Launching $game for $Route in $Label"
    $p=Start-Process -FilePath $game -ArgumentList $flags -WorkingDirectory $root -WindowStyle Hidden -PassThru -Wait
    $p.Refresh()
    $time=(Get-Date)-$start
    $record=Get-Item -LiteralPath $output -ErrorAction SilentlyContinue
    if($ticket){
        $pulse=Join-Path $test 'Saved\PalaceStart.txt'
        if(!(Test-Path -LiteralPath $pulse) -or [IO.File]::ReadAllText($pulse) -cne "$ticket 6"){
            throw "The game did not finish its startup card for $Route"
        }
    }
    $meta=[ordered]@{exe=$game;started=$start.ToString('s');seconds=$time.TotalSeconds;exit=$p.ExitCode;options=$flags}
    $meta | ConvertTo-Json | Set-Content -LiteralPath "$test\$Route-launch.json" -Encoding UTF8
    if(!$record -or $record.LastWriteTime -lt $start){throw "No result from this run, exit $($p.ExitCode). Check $target and Windows game logs."}
    $data=Get-Content -LiteralPath $output -Raw
    Write-Output $data
    Write-Output "Wall time $time. Exit $($p.ExitCode)."
    if($p.ExitCode -ne 0 -or $data -notmatch '(?m)^passed=1\r?$'){throw 'Walk did not complete'}
    if($filmSky -and $data -notmatch '(?m)^filmSky=\d'){throw 'The game did not run the live sky.'}
    if($Route -eq 'SkyReel' -and $data -notmatch '(?m)^skyShots=[1-9]'){throw 'Missing film sky receipt.'}
    if($RecordLight -or $LightProfile){
        $applied=Get-Item -LiteralPath "$target\$Route\AppliedLight.json" -ErrorAction SilentlyContinue
        if(!$applied -or $applied.LastWriteTime -lt $start){throw 'The game did not confirm the lighting. Check the package version.'}
        $used=Get-Content -LiteralPath $applied.FullName -Raw -Encoding UTF8 | ConvertFrom-Json
        if($used.schema -ne 1 -or !$used.day -or !$used.night){throw 'Invalid lighting receipt.'}
        if($LightProfile){
            $requested=Get-Content -LiteralPath "$target\$Route\InputLight.json" -Raw -Encoding UTF8 | ConvertFrom-Json
            foreach($hour in 'day','night'){
                foreach($control in $used.$hour.PSObject.Properties){
                    $value=$requested.$hour.PSObject.Properties[$control.Name]
                    if(!$value -or [Math]::Abs([double]$control.Value-[double]$value.Value) -gt .000001*[Math]::Max(1.,[Math]::Abs([double]$control.Value))){
                        throw "Lighting mismatch at $hour $($control.Name)"
                    }
                }
            }
        }
        Write-Output "Lighting profile confirmed at $($applied.FullName)"
    }
    if($data -match '(?m)^portraitGaps=[1-9]'){throw 'Fitted face lost its render proxy.'}
    if($LiveTiming){
        python -X utf8 Tools/measure.py $Route "$target\$Route\frames.csv"
        if($LASTEXITCODE){throw 'Unable to read frame times'}
    }
    . "$PSScriptRoot/CookReceipt.ps1"
    try {Complete-RegiaCook -Windows $root -Route $Route -Started $start -Result $record.FullName -ExitCode $p.ExitCode}
    catch {Write-Warning "Check the private cook and its receipt. $_"}
} finally { Pop-Location }
