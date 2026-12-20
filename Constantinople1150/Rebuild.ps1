[CmdletBinding()]
param(
    [string]$Engine = 'C:\Program Files\Epic Games\UE_5.9',
    [switch]$GeometryOnly,
    [switch]$CheckCloth,
    [switch]$Package,
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Label = 'DistrictBuild'
)
$ErrorActionPreference = 'Stop'
if ($Package -and $GeometryOnly) { throw 'Choose either the geometry build or the package.' }
function Invoke-SourceStep {
    param([string]$Script,[string[]]$Arguments=@())
    & python -X utf8 $Script @Arguments
    if ($LASTEXITCODE) { throw "Failed to run $Script" }
}
Push-Location -LiteralPath $PSScriptRoot
try {
    $env:OPENBLAS_NUM_THREADS='1'
    Invoke-SourceStep 'verify.py'
    Invoke-SourceStep 'City/Source/relief.py'
    & ./District/Tools/Run.ps1 Bake -RefreshResidents
    Invoke-SourceStep 'District/Tools/groundcheck.py'
    Invoke-SourceStep 'District/Tools/grove_check.py'
    Invoke-SourceStep 'District/Tools/grove_crypt_check.py' -Arguments @('--patrols')
    Invoke-SourceStep 'District/Tools/gripcheck.py'
    Invoke-SourceStep 'District/Tools/sherdcheck.py'
    Invoke-SourceStep 'District/Tools/inlaycheck.py'
    Invoke-SourceStep 'District/Tools/offeringcheck.py'
    Invoke-SourceStep 'District/Tools/tympanacheck.py' -Arguments @('--sight')
    Invoke-SourceStep 'District/Tools/windowcheck.py'
    Invoke-SourceStep 'District/Tools/squarecheck.py'
    Invoke-SourceStep 'District/Tools/lightpaths.py'
    Invoke-SourceStep 'District/Tools/sophia_check.py'
    Invoke-SourceStep 'District/Tools/footcheck.py' -Arguments @('EastPorches','WalkEast','Terrace','Thresholds')
    Invoke-SourceStep 'District/Tools/laneaudit.py'
    Invoke-SourceStep 'District/Tools/renewalcheck.py'
    Invoke-SourceStep 'District/Tools/piercheck.py'
    Invoke-SourceStep 'District/Tools/palacewalk.py'
    Invoke-SourceStep 'District/Tools/galatacheck.py'
    Invoke-SourceStep 'District/Tools/postcheck.py' -Arguments @('--strict')
    if ($CheckCloth) { Invoke-SourceStep 'District/Tools/woolcheck.py' }
    Invoke-SourceStep 'verify.py' -Arguments @('--scene')
    if ($GeometryOnly) { return }
    & ./District/Tools/Run.ps1 Build -Engine $Engine
    & ./District/Tools/Run.ps1 Import -Engine $Engine
    & ./District/Tools/Run.ps1 Review -Route BreadWalk -CheckCrowd -GroundOnly -Engine $Engine
    & ./District/Tools/Run.ps1 Review -Route BreadTrade -CheckCrowd -GroundOnly -Engine $Engine
    & ./District/Tools/Run.ps1 Review -Route MarketDay -CheckCrowd -GroundOnly -Engine $Engine -Fps 30
    & ./District/Tools/Run.ps1 Review -Route WalkFilm -GroundOnly -CheckCrowd -Fps 30 -Engine $Engine
    & ./District/Tools/Run.ps1 Review -Route Plaques -GroundOnly -Engine $Engine
    & ./District/Tools/Run.ps1 Review -Route PlaqueText -GroundOnly -Portuguese -Engine $Engine
    if ($Package) {
        & ./District/Tools/Package.ps1 -Label $Label -Engine $Engine -SkipEditor -Offline
        & ./District/Tools/PackagedTest.ps1 -Folder (Join-Path $PSScriptRoot "$Label/Windows") -Label $Label -Route AvatarRun -GroundOnly -CheckCrowd
        & ./District/Tools/PackagedTest.ps1 -Folder (Join-Path $PSScriptRoot "$Label/Windows") -Label $Label -Route Flight -GroundOnly -CheckCrowd
        & ./District/Tools/PackagedTest.ps1 -Folder (Join-Path $PSScriptRoot "$Label/Windows") -Label $Label -Route PorticoVault -GroundOnly -CheckCrowd
        & ./District/Tools/PackagedTest.ps1 -Folder (Join-Path $PSScriptRoot "$Label/Windows") -Label $Label -Route CloakLight -GroundOnly -CheckCrowd
        & ./District/Tools/PackagedTest.ps1 -Folder (Join-Path $PSScriptRoot "$Label/Windows") -Label $Label -Route RelicStudy -GroundOnly -CheckCrowd
        & ./District/Tools/PackagedTest.ps1 -Folder (Join-Path $PSScriptRoot "$Label/Windows") -Label $Label -Route RenewalFlight -GroundOnly -CheckCrowd
        Invoke-SourceStep 'District/Tools/credits.py' -Arguments @((Join-Path $PSScriptRoot "$Label/Mosaics"))
        & ./District/Tools/PackagedTest.ps1 -Folder (Join-Path $PSScriptRoot "$Label/Windows") -Label $Label -Route BreadWalk -GroundOnly -CheckCrowd
        & ./District/Tools/PackagedTest.ps1 -Folder (Join-Path $PSScriptRoot "$Label/Windows") -Label $Label -Route BreadTrade -GroundOnly -CheckCrowd
        & ./District/Tools/PackagedTest.ps1 -Folder (Join-Path $PSScriptRoot "$Label/Windows") -Label $Label -Route MarketShoulder -GroundOnly -CheckCrowd -Fps 30
        & ./District/Tools/PackagedTest.ps1 -Folder (Join-Path $PSScriptRoot "$Label/Windows") -Label $Label -Route WalkFilm -GroundOnly -CheckCrowd -Fps 30
    }
} finally {
    Pop-Location
}
