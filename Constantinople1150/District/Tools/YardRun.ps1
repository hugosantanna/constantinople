# Portable, supplemental metadata for Yard.ps1. Never copy the raw command,
# machine paths, exception messages or arbitrary lines from Unreal into it.
function Get-YardCheckout([string]$District){
    $info=[ordered]@{head=$null;staged=$null;unstaged_tracked=$null}
    $previous=Get-Variable LASTEXITCODE -Scope Global -ValueOnly -ErrorAction SilentlyContinue
    try{
        $git=Get-Command git -CommandType Application -ErrorAction Stop | Select-Object -First 1
        $PSNativeCommandUseErrorActionPreference=$false # diff returns 1 for changes
        $head=& $git.Source -C $District rev-parse --verify HEAD 2>$null
        if($LASTEXITCODE -eq 0 -and $head -is [string] -and $head -match '^[a-f0-9]{40}\z'){
            $info.head=$head
            & $git.Source -C $District diff --cached --quiet --no-ext-diff --ignore-submodules=all $head -- 2>$null
            if($LASTEXITCODE -in 0,1){$info.staged=$LASTEXITCODE -eq 1}
            & $git.Source -C $District -c diff.autoRefreshIndex=false diff --quiet --no-ext-diff --ignore-submodules=all -- 2>$null
            if($LASTEXITCODE -in 0,1){$info.unstaged_tracked=$LASTEXITCODE -eq 1}
        }
    }catch{
        # An extracted distribution need not have Git or a source checkout.
    }finally{$global:LASTEXITCODE=$previous}
    return $info
}

function Get-YardDigest([string]$File){
    try{
        if(Test-Path -LiteralPath $File -PathType Leaf){
            return (Get-FileHash -LiteralPath $File -Algorithm SHA256 -ErrorAction Stop).Hash.ToLowerInvariant()
        }
    }catch{
        # A locked or missing file has no attributable digest.
    }
    return $null
}

# Only a dual expedition records the district and the combat bus separately.
# Native Room.wav includes the fixed 120-frame lead. Yard.wav starts at frame 0.
function Get-YardRoomTrack([string]$File,[string[]]$Proof,[int]$Frames){
    if(@($Proof -ceq 'tracks=room+yard').Count -ne 1 -or @($Proof -ceq 'mixed=1').Count -ne 1){
        throw 'This take did not isolate the city and vault. Check the build and audio device.'
    }
    $stream=[IO.File]::OpenRead($File)
    try{
        [byte[]]$header=New-Object byte[] 44
        $bytes=$stream.Length-44
        if($stream.Read($header,0,44) -ne 44){throw 'Truncated Room.wav header.'}
    }finally{$stream.Dispose()}
    # SerializeWaveFile writes a 44-byte PCM header without ancillary chunks.
    $rate=[BitConverter]::ToUInt32($header,24)
    if([Text.Encoding]::ASCII.GetString($header,0,4) -cne 'RIFF' -or
       [BitConverter]::ToUInt32($header,4) -ne 36+$bytes -or
       [Text.Encoding]::ASCII.GetString($header,8,8) -cne 'WAVEfmt ' -or
       [BitConverter]::ToUInt32($header,16) -ne 16 -or [BitConverter]::ToUInt16($header,20) -ne 1 -or
       [BitConverter]::ToUInt16($header,22) -ne 2 -or $rate -lt 8000 -or $rate -gt 192000 -or
       [BitConverter]::ToUInt32($header,28) -ne 4*$rate -or [BitConverter]::ToUInt16($header,32) -ne 4 -or
       [BitConverter]::ToUInt16($header,34) -ne 16 -or
       [Text.Encoding]::ASCII.GetString($header,36,4) -cne 'data' -or
       [BitConverter]::ToUInt32($header,40) -ne $bytes -or $bytes%4){
        throw 'Expected a complete 16-bit stereo Room.wav.'
    }
    $samples=[long]($bytes/4)
    # The device closes on a mixer block boundary, not on a video sample.
    $lead=$samples-[long][Math]::Round($Frames*$rate/30.0)
    if([Math]::Abs($lead*30.0/$rate-120) -gt 4){throw 'Room.wav has the wrong duration for this film.'}
    return [ordered]@{rate=$rate;stereo_frames=$samples;lead_samples=$lead;sha256=(Get-FileHash -LiteralPath $File -Algorithm SHA256).Hash.ToLowerInvariant()}
}

function Get-YardBuild([string]$Target,[string]$Directory,[string]$Game){
    # The bootstrap and UnrealEditor-Cmd are hosts. Identify the game code
    # separately, even when several builds use the same launcher.
    $build=[ordered]@{
        executable=[IO.Path]::GetFileName($Game);executable_sha256=Get-YardDigest $Game
        shipping_sha256=$null;editor_module_sha256=$null;stamp='not_applicable';git_commit=$null
    }
    if($Target -eq 'editor'){
        $build.editor_module_sha256=Get-YardDigest (Join-Path $Directory 'Binaries/Win64/UnrealEditor-Regia.dll')
        return $build
    }
    if($Target -eq 'launcher'){
        $build.shipping_sha256=Get-YardDigest (Join-Path $Directory 'Regia/Binaries/Win64/Regia-Win64-Shipping.exe')
    }elseif($build.executable -eq 'Regia-Win64-Shipping.exe'){
        $build.shipping_sha256=$build.executable_sha256
    }else{return $build}

    $file=Join-Path $Directory 'RegiaBuild.json'
    $build.stamp='missing'
    try{
        if(!(Test-Path -LiteralPath $file -PathType Leaf)){return $build}
        $build.stamp='invalid'
        if((Get-Item -LiteralPath $file).Length -gt 65536){return $build}
        $json=Get-Content -Raw -Encoding UTF8 -LiteralPath $file
        # ConvertFrom-Json otherwise unwraps a one-item array into an object.
        if($json -notmatch '^\s*\{'){return $build}
        $stamp=ConvertFrom-Json -InputObject $json -ErrorAction Stop
        if($stamp.schema -isnot [int] -and $stamp.schema -isnot [long]){return $build}
        if($stamp.schema -ne 1 -or $stamp.git_commit -isnot [string] -or $stamp.git_commit -notmatch '^[a-f0-9]{40}\z' -or
           $stamp.shipping_sha256 -isnot [string] -or $stamp.shipping_sha256 -notmatch '^[a-f0-9]{64}\z'){return $build}
        $marked=$null -ne $stamp.PSObject.Properties['level']
        if($marked -and ($stamp.level -isnot [string] -or $stamp.level -cnotin 'FirstHill','HagiaSophia')){return $build}
        if(!$build.shipping_sha256){$build.stamp='unavailable'}
        elseif($build.shipping_sha256 -ne $stamp.shipping_sha256){$build.stamp='mismatch'}
        else{
            $build.stamp='verified'
            $build.git_commit=$stamp.git_commit.ToLowerInvariant()
            if($marked){$build['level']=$stamp.level}
        }
    }catch{$build.stamp='invalid'}
    return $build
}

function Assert-YardMap($Build,[string[]]$Lines){
    # Only the original unstamped city predates map echoes. A marked package
    # must demonstrate that the level was really loaded, even on a silent walk.
    $echo=@($Lines -match '^UI map\b')
    if(!$echo.Count -and !$Build['level']){return}
    if($echo.Count -ne 1 -or $echo[0] -cnotmatch '^UI map v1 (FirstHill|HagiaSophia)\z'){
        throw 'Unreal must report the map exactly once.'
    }
    if($Build['level'] -and $Matches[1] -cne $Build['level']){
        throw 'Unreal loaded a different level from the package stamp.'
    }
}

function Write-YardRun([string]$HomeDir,$Run){
    # Replace atomically in the same directory so a stopped runner leaves
    # either the pending receipt or a complete final one.
    $path=Join-Path $HomeDir 'run.json'
    $tmp=$path+'.tmp'
    [IO.File]::WriteAllText($tmp,(ConvertTo-Json -InputObject $Run -Depth 6)+"`n",[Text.UTF8Encoding]::new($false))
    if([IO.File]::Exists($path)){[IO.File]::Replace($tmp,$path,[System.Management.Automation.Language.NullString]::Value)}
    else{[IO.File]::Move($tmp,$path)}
}

function Complete-YardRun([string]$HomeDir,[string]$Destination,$Run,$Timer,[string]$Failure){
    $Run.finished_utc=[datetime]::UtcNow.ToString('o')
    $Run.duration_ms=$Timer.ElapsedMilliseconds
    $Run.status=if($Failure){'failed'}else{'passed'}
    if($Failure){$Run.error=$Failure}
    $e=$Run.evidence
    try{
        $result=Join-Path $Destination 'result.txt'
        if(Test-Path -LiteralPath $result -PathType Leaf){
            $folder="Saved/DistrictReview/Yard/$($Run.group)/$($Run.shot)"
            # Editor builds can write to District/Saved instead of the profile.
            $local=Join-Path $HomeDir $folder
            if($Destination -ne $local){
                $usual=[IO.Path]::GetFullPath((Join-Path $HomeDir "../../../../$folder"))
                if($usual -eq [IO.Path]::GetFullPath($Destination)){$folder='../../../../'+$folder}
                else{
                    # A redirected editor profile may be on another volume.
                    # Preserve the original and keep the receipt portable.
                    [void][IO.Directory]::CreateDirectory($local)
                    [IO.File]::Copy($result,(Join-Path $local 'result.txt'),$false)
                }
            }
            $e.result="$folder/result.txt"
            $e.result_sha256=Get-YardDigest $result
            $e.pass_lines=0
            $e.failed_lines=0
            $e.guidance=0
            foreach($line in [IO.File]::ReadLines($result)){
                if($line -match '^PASS '){$e.pass_lines++}
                if($line -match '^PASS guidance frame='){$e.guidance++}
                if($line -match '^FAILED'){$e.failed_lines++}
                if($line -match '^checks=(\d{1,9})\b'){$e.checks=[int]$Matches[1]}
            }
        }
    }catch{$e.read_error=$true}
    Write-YardRun $HomeDir $Run
}
