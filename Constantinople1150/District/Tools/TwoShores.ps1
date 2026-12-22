# Bind the actual Unreal views to a portable Windows launcher. Rebuild it
# without editing the game archive or needing a live engine.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Package,
    [Parameter(Mandatory)][string]$Galata,
    [Parameter(Mandatory)][string]$Milion,
    [string]$ProofFolder,
    [switch]$ProofOnly
)
$ErrorActionPreference='Stop'
$folder=(Resolve-Path -LiteralPath $Package).Path
$game=Join-Path $folder 'Windows/Regia/Binaries/Win64/Regia-Win64-Shipping.exe'
$marker=Join-Path $folder 'Windows/TwoShores.json'
$exe=Join-Path $folder 'Play Constantinople.exe'
if(!$ProofOnly){
    if(!(Test-Path -LiteralPath $game -PathType Leaf)){throw 'Missing the Windows game.'}
    $manifest=Get-Content -Raw -LiteralPath $marker|ConvertFrom-Json
    if($manifest.schema -ne 1 -or !$manifest.galata -or !$manifest.first_hill -or
        (Get-FileHash -LiteralPath $game).Hash -ne $manifest.shipping_sha256){
        throw 'Package this pair of maps together before making the launcher.'
    }
}elseif((Test-Path -LiteralPath $game) -or !$ProofFolder){
    throw 'Use an empty test folder and specify ProofFolder for a launcher proof.'
}
$build=Join-Path $env:SystemRoot 'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
$a=(Resolve-Path -LiteralPath $Galata).Path
$b=(Resolve-Path -LiteralPath $Milion).Path
if($a -eq $b){throw 'Use a separate capture of each shore.'}
& $build /nologo /target:winexe /optimize+ /codepage:65001 /platform:x64 /r:System.Drawing.dll /r:System.Windows.Forms.dll "/resource:$a,Galata" "/resource:$b,Milion" "/out:$exe" (Join-Path $PSScriptRoot 'TwoShores.cs')
if($LASTEXITCODE){throw 'Launcher compilation failed.'}
if($ProofFolder){
    $result=Start-Process -FilePath $exe -WindowStyle Hidden -ArgumentList @('--proof',('"'+$ProofFolder+'"')) -Wait -PassThru
    if($result.ExitCode -or !(Test-Path -LiteralPath "$ProofFolder/Menu2.png")){throw 'Launcher proof failed.'}
}
Get-Item -LiteralPath $exe|Select-Object FullName,Length
