# Use two actual views of the packaged game. -Mangana binds the resident
# start and the Milion walk on First Hill. -Galata requires both maps.
[CmdletBinding(DefaultParameterSetName='TwoShores')]
param(
    [Parameter(Mandatory)][string]$Package,
    [Parameter(Mandatory,ParameterSetName='TwoShores')][string]$Galata,
    [Parameter(Mandatory,ParameterSetName='FirstHill')][string]$Mangana,
    [Parameter(Mandatory)][string]$Milion,
    [string]$ProofFolder,
    [switch]$ProofOnly
)
$ErrorActionPreference='Stop'
$folder=(Resolve-Path -LiteralPath $Package).Path
$game=Join-Path $folder 'Windows/Regia/Binaries/Win64/Regia-Win64-Shipping.exe'
$marker=Join-Path $folder 'Windows/TwoShores.json'
$exe=Join-Path $folder 'Play Constantinople.exe'
$firstHill=$PSCmdlet.ParameterSetName -eq 'FirstHill'
$resources=@()
if(!$ProofOnly){
    if(!(Test-Path -LiteralPath $game -PathType Leaf)){throw 'Missing the Windows game.'}
    $digest=(Get-FileHash -LiteralPath $game -Algorithm SHA256).Hash
    if($firstHill){
        $stamp=Join-Path $folder 'Windows/RegiaBuild.json'
        $record=Get-Content -Raw -LiteralPath $stamp|ConvertFrom-Json
        $features=Get-Content -Raw -LiteralPath "$folder/BellVault.json"|ConvertFrom-Json
        if($record.schema -ne 1 -or $record.level -cne 'FirstHill' -or
           $record.git_commit -cnotmatch '^[0-9a-f]{40}\z' -or $record.shipping_sha256 -ne $digest -or
           $features.schema -ne 1 -or $features.git_commit -cne $record.git_commit -or
           $features.shipping_sha256 -ne $digest){
            throw 'The First Hill build, resident receipt and game must match.'
        }
        foreach($key in 'first_hill_game','riding','resident_door','expedition','daphne','close_view'){
            if($features.$key -isnot [bool] -or !$features.$key){throw "Missing First Hill feature $key"}
        }
        $resources+="/resource:$stamp,Build"
    }else{
        $manifest=Get-Content -Raw -LiteralPath $marker|ConvertFrom-Json
        $record=Get-Content -Raw -LiteralPath "$folder/Windows/RegiaBuild.json"|ConvertFrom-Json
        if($manifest.schema -ne 1 -or $record.schema -ne 1 -or $record.level -cne 'FirstHill' -or
            $manifest.git_commit -cnotmatch '^[0-9a-f]{40}\z' -or $manifest.git_commit -cne $record.git_commit -or
            $manifest.galata -notmatch '^[0-9a-f]{64}\z' -or $manifest.first_hill -notmatch '^[0-9a-f]{64}\z' -or
            $manifest.galata_scene -notmatch '^[0-9a-f]{64}\z' -or
            $digest -ne $manifest.shipping_sha256 -or $digest -ne $record.shipping_sha256){
            throw 'Package this pair of maps together before making the launcher.'
        }
        $resources+="/resource:$marker,Build"
    }
}elseif((Test-Path -LiteralPath $game) -or !$ProofFolder){
    throw 'Use an empty test folder and specify ProofFolder for a launcher proof.'
}
$build=Join-Path $env:SystemRoot 'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
$first=if($firstHill){'Mangana'}else{'Galata'}
$a=(Resolve-Path -LiteralPath $PSBoundParameters[$first]).Path
$b=(Resolve-Path -LiteralPath $Milion).Path
if((Get-FileHash -LiteralPath $a).Hash -eq (Get-FileHash -LiteralPath $b).Hash){throw 'Use two distinct game captures.'}
$resources+="/resource:$a,$first","/resource:$b,Milion"
& $build /nologo /target:winexe /optimize+ /codepage:65001 /platform:x64 /r:System.Drawing.dll /r:System.Windows.Forms.dll /r:System.Web.Extensions.dll @resources "/out:$exe" (Join-Path $PSScriptRoot 'TwoShores.cs')
if($LASTEXITCODE){throw 'Launcher compilation failed.'}
if($ProofFolder){
    $result=Start-Process -FilePath $exe -WindowStyle Hidden -ArgumentList @('--proof',('"'+$ProofFolder+'"')) -Wait -PassThru
    if($result.ExitCode -or !(Test-Path -LiteralPath "$ProofFolder/Menu2.png")){throw 'Launcher proof failed.'}
}
Get-Item -LiteralPath $exe|Select-Object FullName,Length
