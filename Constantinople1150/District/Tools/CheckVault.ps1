# Run the actual FDelve::Verify suite outside a city map. A separate directory
# prevents a partial result from ever masquerading as the full Yard check.
param(
    [Parameter(Mandatory=$true)][string]$Engine,
    [Parameter(Mandatory=$true)][ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Name,
    [switch]$CryptBalance,
    [ValidateSet(0,4,8)][int]$CryptDelay=0,
    [ValidateSet('Baseline','NoKite','EarlyGuard')][string]$CryptPilot='Baseline',
    [ValidateRange(1,20)][int]$CryptSeeds=2,
    [ValidateRange(1,2147483628)][int]$CryptFirstSeed=1,
    [ValidateRange(1,10)][int]$CryptFloors=3,
    [ValidatePattern('^[A-Za-z0-9_]+([+][A-Za-z0-9_]+)*$')][string]$CryptWeapons='sword+longsword'
)
$ErrorActionPreference='Stop'
if(!$CryptBalance -and $PSBoundParameters.ContainsKey('CryptPilot')){throw 'Use CryptPilot with CryptBalance.'}
$district=Split-Path $PSScriptRoot -Parent
. "$PSScriptRoot/YardRun.ps1"
$suite=if($CryptBalance){'CryptBalance'}else{'VaultOnly'}
$root=Join-Path $district "Checks/Yard/$Name/$suite"
$log=Join-Path $root 'Regia.log'
$game=Join-Path $Engine 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
$report='Saved/DistrictReview/VaultCheck/result.txt'
$path=Join-Path $root $report
if(Test-Path -LiteralPath $root){throw "Choose a fresh group. $Name already has a Vault check."}
if((Test-Path -LiteralPath "$district/Checks/Yard/$Name/Check") -or
   (Test-Path -LiteralPath "$district/Saved/DistrictReview/Yard/$Name/Check")){
    throw "Group $Name already has a full Yard check."
}
$clock=[Diagnostics.Stopwatch]::StartNew()
& "$PSScriptRoot/Run.ps1" Build -Engine $Engine -CheckSources
if($LASTEXITCODE){throw 'CheckVault needs a current editor build.'}
& python -B -X utf8 "$PSScriptRoot/check_regia_layout.py" --project $district --target development
if($LASTEXITCODE){throw 'Check the Regia editor layouts before continuing.'}
New-Item -ItemType Directory -Path $root | Out-Null
$run=[ordered]@{
    schema=1; group=$Name; target='commandlet'; renderer='nullrhi'; status='running'
    build=Get-YardBuild 'editor' $district $game
    checkout=Get-YardCheckout $district
    result=$report; result_sha256=$null; exit_code=$null
    build_ms=$clock.ElapsedMilliseconds; test_ms=$null
}
if($CryptBalance){
    $run.crypt=[ordered]@{first=$CryptFirstSeed; count=$CryptSeeds; floors=$CryptFloors; weapons=$CryptWeapons; delay=$CryptDelay; pilot=$CryptPilot.ToLowerInvariant()}
}
function Write-VaultCheckResult {
    $run|ConvertTo-Json -Depth 5|Set-Content -LiteralPath "$root/run.json" -Encoding utf8
}
if(!$run.build.editor_module_sha256){throw 'Missing editor module identity.'}
Write-VaultCheckResult
$clock.Restart()
try {
    $flags=@(('"'+$district+'\Regia.uproject"'),'-run=RegiaVault','-unattended','-nullrhi','-nosound',
        '-DisablePlugins=AndroidFileServer','-NoLiveCoding','-NoAssetRegistryCache',
        '-NoSplash','-NoPause','-NoCrashDialog','-NoAnalytics','-NoP4','-NoShaderCompile',
        ('-UserDir="'+$root+'"'),('-abslog="'+$log+'"'))
    if($CryptBalance){
        $flags+=@('-CryptBalance',"-CryptDelay=$CryptDelay","-CryptSeeds=$CryptSeeds","-CryptFirstSeed=$CryptFirstSeed",
            "-CryptFloors=$CryptFloors","-CryptWeapons=$CryptWeapons","-CryptPilot=$CryptPilot")
    }
    $process=Start-Process -FilePath $game -ArgumentList $flags -WindowStyle Hidden -Wait -PassThru
    $run.exit_code=$process.ExitCode
    $run.result_sha256=Get-YardDigest $path
    if($run.result_sha256){
        Get-Content -LiteralPath $path|Select-String '^FAILED|^PASS vault|^Bell Vault checks=|^PASS crypt sweep|^success='
    }
    if($run.exit_code -ne 0 -or !$run.result_sha256 -or
        !(Select-String -LiteralPath $path -Pattern '^success=1$' -Quiet)){
        throw "Inspect $log and $path."
    }
    if($CryptBalance -and !(Select-String -LiteralPath $path -Pattern '^PASS crypt sweep ' -Quiet)){
        throw 'The editor ran the wrong suite. Rebuild the editor module.'
    }
    if($CryptBalance){
        $policy=@(Get-Content -LiteralPath $path | Where-Object {$_ -cmatch '^crypt pilot '})
        if(($CryptPilot -eq 'Baseline' -and $policy.Count) -or
           ($CryptPilot -ne 'Baseline' -and ($policy.Count -ne 1 -or $policy[0] -cne "crypt pilot $($run.crypt.pilot)"))){
            throw 'Requested pilot does not match the commandlet output.'
        }
    }
    if($run.build.editor_module_sha256 -ne (Get-YardDigest "$district/Binaries/Win64/UnrealEditor-Regia.dll")){
        throw 'The editor module changed during the check.'
    }
    $run.status='passed'
} finally {
    if($run.status -ne 'passed'){$run.status='failed'}
    $run.test_ms=$clock.ElapsedMilliseconds
    Write-VaultCheckResult
}
Write-Output "VaultCheck $Name passed in $($run.test_ms) ms after $($run.build_ms) ms of build and verification."
if($CryptBalance){Write-Output $path}else{Write-Output "Develop.cmd VaultBalance -Name $Name -VaultDelay 8"}
