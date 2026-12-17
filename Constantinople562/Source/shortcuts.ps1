param([switch]$LocalOnly)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$folder = Join-Path $root 'Shortcuts'
[void][IO.Directory]::CreateDirectory($folder)
$shell = New-Object -ComObject WScript.Shell
$blender = Join-Path $env:LOCALAPPDATA 'Programs\Blender\blender-5.3.1-windows-x64\blender.exe'
$ue = Join-Path $env:ProgramFiles 'Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
$items = @(
  @('Constantinople - Gallery','Constantinople.html','Open the ten-view tour and comparison slider',"$env:WINDIR\System32\imageres.dll,67"),
  @('Constantinople - Explore','Explore Constantinople.cmd','Fly through the Augustaion and the Great Church',"$ue,0"),
  @('Hagia Sophia - Fountain','Fountain.cmd','Start at the fountain in the atrium of Hagia Sophia',"$env:WINDIR\System32\imageres.dll,100"),
  @('Constantinople - Blender','Phiale.blend','Open the city and animated fountain in Blender',"$blender,0")
)
foreach ($item in $items) {
  $name,$file,$description,$icon = $item
  $path=Join-Path $folder "$name.lnk"
  $shortcut=$shell.CreateShortcut($path)
  $filePath=Join-Path $root $file
  $shortcut.TargetPath=$filePath
  $shortcut.Arguments=''
  if($file.EndsWith('.blend') -and (Test-Path -LiteralPath $blender)) {
    $shortcut.TargetPath=$blender
    $shortcut.Arguments='"'+$filePath+'"'
  }
  $shortcut.Description=$description
  $shortcut.WorkingDirectory=$root
  $shortcut.IconLocation=$icon
  $shortcut.Save()
  if($LocalOnly) {continue}
  $dest=Join-Path ([Environment]::GetFolderPath('DesktopDirectory')) "$name.lnk"
  if(Test-Path -LiteralPath $dest){
    $existing=$shell.CreateShortcut($dest)
    if($existing.TargetPath -ne $shortcut.TargetPath -or $existing.Arguments -ne $shortcut.Arguments){Write-Warning "Kept existing shortcut $dest"; continue}
  }
  Copy-Item -LiteralPath $path -Destination $dest
  Write-Output "Installed $dest"
}

