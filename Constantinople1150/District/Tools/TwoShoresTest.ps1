# Exercise the launcher with inert files. No game process or player save is used.
[CmdletBinding()]
param()
$ErrorActionPreference='Stop'
$temp=(Resolve-Path -LiteralPath ([IO.Path]::GetTempPath())).ProviderPath
$leaf='Regia launcher '+[guid]::NewGuid().ToString('N')
$root=Join-Path $temp $leaf
$builder=Join-Path $PSScriptRoot 'TwoShores.ps1'
$first=Join-Path $PSScriptRoot '../Art/Folio/Guard.png'
$second=Join-Path $PSScriptRoot '../Art/Folio/Satchel.png'
New-Item -ItemType Directory -Path $root | Out-Null
try {
    $pair=Join-Path $root 'Pair'
    $hill=Join-Path $root 'Resident'
    $bin=Join-Path $hill 'Windows/Regia/Binaries/Win64'
    New-Item -ItemType Directory -Path $pair,$bin | Out-Null
    $game=Join-Path $bin 'Regia-Win64-Shipping.exe'
    $stamp=Join-Path $hill 'Windows/RegiaBuild.json'
    $features=Join-Path $hill 'BellVault.json'
    [IO.File]::WriteAllText($game,'Inert shipping fixture')
    $hash=(Get-FileHash -LiteralPath $game).Hash.ToLowerInvariant()
    $record=@{schema=1;level='FirstHill';git_commit='d'*40;shipping_sha256=$hash}
    $play=@{schema=1;git_commit=$record.git_commit;shipping_sha256=$hash;first_hill_game=$true
            resident_door=$true;riding=$true;expedition=$true;daphne=$true;close_view=$true}
    [IO.File]::WriteAllText($stamp,($record|ConvertTo-Json))
    [IO.File]::WriteAllText($features,($play|ConvertTo-Json))
    $argsHill=@{Package=$hill;Mangana=$first;Milion=$second;ProofFolder="$hill/Proof"}
    & $builder @argsHill | Out-Null
    $modes=Get-Content -LiteralPath "$hill/Proof/Modes.tsv"
    if($modes.Count -ne 7 -or ($modes -match 'Galata') -or
       $modes[0] -cne "Resident`t-FirstHill -FirstHillGame -Expedition" -or
       $modes[1] -cne "Milion`t-FirstHill -Milion" -or
       $modes[2] -notmatch '-BellVault -VaultMode=Solo -VaultWeapon=longsword -VaultCloseView$' -or
       $modes[3] -cne "Training`t-FirstHill -BronzeYard" -or
       $modes[4] -notmatch '-BronzeYard -RegiaWardrobe$' -or
       $modes[5] -notmatch '-RegiaModels -RegiaPose=warden/longsword/' -or
       $modes[6] -cne 'Language'){throw 'Unexpected First Hill destinations.'}
    & $builder -Package $pair -Galata $first -Milion $second -ProofFolder "$pair/Proof" -ProofOnly | Out-Null
    $other=Get-Content -LiteralPath "$pair/Proof/Modes.tsv"
    if($other.Count -ne 8 -or $other[0] -cne "Galata`t-GalataWalk" -or $other[1] -cne $modes[1] -or
       $other[2] -cne $modes[0] -or $other[3] -cne $modes[3] -or $other[4] -cne $modes[4] -or
       $other[5] -cne "Models`t-FirstHill -BronzeYard -RegiaModels" -or
       $other[6] -cne $modes[2] -or $other[7] -cne 'Language'){
        throw 'Unexpected two-shore destinations.'
    }
    Copy-Item -LiteralPath "$hill/Windows" -Destination "$pair/Windows" -Recurse
    $bank=@{schema=1;git_commit=$record.git_commit;shipping_sha256=$hash
            first_hill='1'*64;galata='2'*64;galata_scene='3'*64}
    $marker="$pair/Windows/TwoShores.json"
    [IO.File]::WriteAllText($marker,($bank|ConvertTo-Json))
    $argsPair=@{Package=$pair;Galata=$first;Milion=$second;ProofFolder="$pair/Proof"}
    & $builder @argsPair | Out-Null
    $bank.galata='4'*64
    [IO.File]::WriteAllText($marker,($bank|ConvertTo-Json))
    $p=Start-Process -FilePath "$pair/Play Constantinople.exe" -WindowStyle Hidden -PassThru -Wait -ArgumentList @('--proof',('"'+$pair+'\Changed"'))
    if($p.ExitCode -ne 4){throw 'Two-shore launcher failed to detect a different Galata map.'}
    $bank.git_commit='b'*40
    [IO.File]::WriteAllText($marker,($bank|ConvertTo-Json))
    try {& $builder @argsPair | Out-Null;throw 'Accepted a mismatched two-shore build.'}
    catch {if($_.Exception.Message -notmatch 'Package this pair'){throw}}

    function Confirm-InvalidLauncher([string]$Reason) {
        try {& $builder @argsHill | Out-Null}
        catch {if($_.Exception.Message -match $Reason){return};throw}
        throw "Accepted an invalid package. Expected $Reason."
    }
    $play.riding=$false
    [IO.File]::WriteAllText($features,($play|ConvertTo-Json))
    Confirm-InvalidLauncher 'feature riding'
    $play.riding=$true
    $play.git_commit='a'*40
    [IO.File]::WriteAllText($features,($play|ConvertTo-Json))
    Confirm-InvalidLauncher 'must match'
    $play.git_commit=$record.git_commit
    [IO.File]::WriteAllText($features,($play|ConvertTo-Json))
    [IO.File]::AppendAllText($game,'changed')
    Confirm-InvalidLauncher 'must match'
    $p=Start-Process -FilePath "$hill/Play Constantinople.exe" -WindowStyle Hidden -PassThru -Wait -ArgumentList @('--proof',('"'+$hill+'\Changed"'))
    if($p.ExitCode -ne 4){throw 'Resident launcher failed to detect changed game bytes.'}
    Write-Output 'PASS First Hill and two-shore destinations, languages, focus, feature checks and game identity.'
}finally{
    $actual=(Resolve-Path -LiteralPath $root).ProviderPath
    if((Split-Path -Parent $actual) -eq $temp.TrimEnd('\','/') -and (Split-Path -Leaf $actual) -ceq $leaf -and
       $leaf -match '^Regia launcher [0-9a-f]{32}$' -and !((Get-Item -LiteralPath $actual -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)){
        Remove-Item -LiteralPath $actual -Force -Recurse
    }
}
