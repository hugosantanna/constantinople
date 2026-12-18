[CmdletBinding()]
param(
   [Parameter(Mandatory=$true)][ValidatePattern('^[a-zA-Z0-9_-]+$')][string]$Area,
   [ValidatePattern('^[a-zA-Z0-9_-]*$')][string]$Name='',
   [ValidatePattern('^[a-zA-Z0-9_-]+$')][string]$Out='MasterStudy',
   [string[]]$Render=@(),
   [ValidatePattern('^[a-zA-Z0-9_-]*$')][string]$Reference='',
   [switch]$Preview,
   [switch]$Rebuild,
   [int]$Samples=5,
   [int]$Width=960,
   [int]$Detail=1024,
   [double]$Exposure=0.,
   [double]$Radius=0.,
   [string]$Blender="$env:LOCALAPPDATA\Programs\Blender\blender-5.3.1-windows-x64\blender.exe"
)
$ErrorActionPreference='Stop'
if(Get-Process -Name blender,UnrealEditor,UnrealEditor-Cmd -ErrorAction SilentlyContinue){throw 'Another Blender or Unreal editor session is in progress.'}
Push-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
try {
    New-Item -ItemType Directory -Force -Path "Checks/$Out"|Out-Null
    $flags=@($Area,'--out',$Out,'--samples',$Samples,'--width',$Width,'--detail',$Detail,'--exposure',$Exposure,'--keep',$Radius)
    if($Preview){$flags+='--preview'}
    if($Reference){$flags+=@('--reference',$Reference)}
    if($Rebuild){$flags+='--replace-generated'}
    if($Name){$flags+=@('--name',$Name)}
    if($Render.Count){$flags+='--render';$flags+=$Render}
    $env:OPENBLAS_NUM_THREADS=1
    $env:OMP_NUM_THREADS=2
    $log="Checks/$Out/$Area-build.log"
    & $Blender --background --factory-startup --disable-autoexec --threads 2 --python-exit-code 2 --python Tools/masters.py -- @flags *> $log
    $code=$LASTEXITCODE
    Select-String -Path $log -Pattern '^DISTRICT ' | ForEach-Object Line
    if($code){Get-Content $log -Tail 19;throw 'Blender study failed.'}
} finally { Pop-Location }
