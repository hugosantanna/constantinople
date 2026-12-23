# Build a Windows progress card for the existing three development shortcuts.
# No launch. By default only prepare the helper and run offline checks.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$UpperPalace,
    [string]$CompletedLog = '-',
    [string]$CancelledLog = '-',
    [switch]$Install,
    [Alias('EastGardens')][switch]$PalaceComplex,
    [string]$Package
)
$ErrorActionPreference = 'Stop'
$palace = (Get-Item -LiteralPath $UpperPalace).FullName
$play = Join-Path $palace 'Play'
$loader = Join-Path $palace 'Loading'
$originals = Join-Path $loader 'Originals'
$binary = Join-Path $loader 'PalaceLoading.exe'
$checks = Join-Path $loader 'Check.exe'
$compiler = Join-Path $env:WinDir 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
$routes = [ordered]@{
    Descent='Play Daphne - press F9.lnk'
    Sanctuary='Try the sanctuary - press F9.lnk'
    Tribunal='Explore the palace - press F9.lnk'
}
$ws = New-Object -ComObject WScript.Shell
$utf8 = New-Object Text.UTF8Encoding($false)
[void][IO.Directory]::CreateDirectory($originals)
$records = foreach($id in $routes.Keys){
    $path = Join-Path $play $routes[$id]
    $backup = Join-Path $originals $routes[$id]
    if(!(Test-Path -LiteralPath $path -PathType Leaf)){throw "Missing $path"}
    $live = $ws.CreateShortcut($path)
    $already = $live.TargetPath -eq $binary -and $live.Arguments -eq $id
    if($already -and !(Test-Path -LiteralPath $backup)){throw "Missing original $backup"}
    if(!$already -and (Test-Path -LiteralPath $backup) -and
        (Get-FileHash -LiteralPath $path).Hash -ne (Get-FileHash -LiteralPath $backup).Hash){
        throw "The developer shortcut changed. Preserve both versions and review $path"
    }
    $direct = if($already){$ws.CreateShortcut($backup)}else{$live}
    $profile = Join-Path $palace "TestProfiles\editor-$id"
    if([IO.Path]::GetFileName($direct.TargetPath) -ne 'UnrealEditor.exe' -or
        !(Test-Path -LiteralPath $direct.TargetPath -PathType Leaf) -or
        !(Test-Path -LiteralPath (Join-Path $direct.WorkingDirectory 'Regia.uproject') -PathType Leaf) -or
        !$direct.Arguments.Contains('/Game/OldCity/FirstHill -game ') -or
        !$direct.Arguments.Contains(('-UserDir="{0}"' -f $profile)) -or
        $direct.Arguments.Contains('-PalaceLoad=')){
        throw "Unexpected development target or test profile in $path"
    }
    [pscustomobject]@{Id=$id;Path=$path;Backup=$backup;Direct=$direct;Installed=$already;Hash=(Get-FileHash -LiteralPath $path).Hash}
}

foreach($r in $records){
    if(!(Test-Path -LiteralPath $r.Backup)){
        [IO.File]::Copy($r.Path, $r.Backup, $false)
        if((Get-FileHash -LiteralPath $r.Backup).Hash -ne $r.Hash){throw "Original changed during backup"}
    }
    $config = Join-Path $loader ($r.Id + '.txt')
    [IO.File]::WriteAllLines($config, [string[]]@($r.Direct.TargetPath, $r.Direct.WorkingDirectory, $r.Direct.Arguments), $utf8)
}
$source = @('Card.cs','Progress.cs','PalaceLoader.cs') | ForEach-Object {Join-Path $PSScriptRoot $_}
$options = @('/nologo','/optimize+','/warnaserror+','/codepage:65001')
& $compiler @options /target:exe /main:Regia.PalaceLoading.Check "/out:$checks" @source (Join-Path $PSScriptRoot 'Check.cs')
if($LASTEXITCODE){throw 'Check compilation failed'}
$inputs = @($CompletedLog,$CancelledLog)
if($Package){
    $Package=(Get-Item -LiteralPath $Package).FullName
    $stamp=Get-Content -LiteralPath "$Package\RegiaBuild.json" -Raw -Encoding UTF8 | ConvertFrom-Json
    if($stamp.level -cne 'FirstHill'){throw 'Choose a tested First Hill package.'}
    $inputs+=$Package
    $PalaceComplex=$true
}
& $checks @inputs
if($LASTEXITCODE){throw 'Offline checks failed'}
& $compiler @options /target:winexe "/out:$binary" @source
if($LASTEXITCODE){throw 'Launcher compilation failed'}
if(!$Install){Write-Output 'Offline checks complete. Play shortcuts untouched.';return}

foreach($r in $records){
    if(!$r.Installed){
        $staged = Join-Path $loader ($r.Id + '.lnk')
        $new = $ws.CreateShortcut($staged)
        $new.TargetPath = $binary
        $new.Arguments = $r.Id
        $new.IconLocation = $r.Direct.IconLocation
        $new.WorkingDirectory = $loader
        $new.Description = $r.Direct.Description
        $new.Save()
        $readback = $ws.CreateShortcut($staged)
        if($readback.TargetPath -ne $binary -or $readback.Arguments -ne $r.Id -or
            (Get-FileHash -LiteralPath $r.Path).Hash -ne $r.Hash){throw "Check $($r.Path)"}
        # Ordinary $null binds to an empty path on PowerShell's string overload.
        [IO.File]::Replace($staged, $r.Path, [System.Management.Automation.Language.NullString]::Value)
    }
    $check = $ws.CreateShortcut($r.Path)
    if($check.TargetPath -ne $binary -or $check.Arguments -ne $r.Id){throw "Failed to verify $($r.Path)"}
    Write-Output "Installed $($r.Path)"
}

if($PalaceComplex){
    # Keep the old three bookmark profiles and their shortcuts intact.
    # Only install these after testing the four matching native entry points.
    $newWalks=Join-Path $palace 'Walk Palace Complex'
    $base=($records | Where-Object Id -eq 'Tribunal').Direct
    $icon=$base.IconLocation
    $suffix=''
    if($Package){
        $newWalks=Join-Path $palace 'Play Palace Complex'
        $icon=(Join-Path $Package 'Regia.exe')+',0'
        $suffix=' "'+$Package+'"'
    }
    $entries=[ordered]@{
        Gardens='1 - Palace Complex'
        Court='2 - Great Palace'
        OldWing='3 - Daphne ruins'
        Boukoleon='4 - Boukoleon harbour'
    }
    [void][IO.Directory]::CreateDirectory($newWalks)
    foreach($key in $entries.Keys){
        $name=Join-Path $newWalks ($entries[$key]+'.lnk')
        $arguments=$key+$suffix
        if(Test-Path -LiteralPath $name){
            $existing=$ws.CreateShortcut($name)
            if($existing.TargetPath -ne $binary -or $existing.Arguments -ne $arguments){
                throw "Leaving an unrelated shortcut in place at $name"
            }
        }else{
            $link=$ws.CreateShortcut($name)
            $link.TargetPath=$binary
            $link.Arguments=$arguments
            $link.WorkingDirectory=$loader
            $link.IconLocation=$icon
            $link.Description='First Hill development walk. Arrive on foot with a separate test profile.'
            $link.Save()
        }
        $check=$ws.CreateShortcut($name)
        if($check.TargetPath -ne $binary -or $check.Arguments -ne $arguments){throw "Check $name"}
        Write-Output "Verified $name"
    }
}
