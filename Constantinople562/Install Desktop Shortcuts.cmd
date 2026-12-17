@echo off
setlocal
title Constantinople 562 - Desktop shortcuts
cd /d "%~dp0"
if not exist "Shortcuts\Constantinople - Explore.lnk" (
    powershell.exe -NoProfile -File "%~dp0Source\shortcuts.ps1" -LocalOnly
    if errorlevel 1 (echo Could not prepare shortcuts. Open Explore Constantinople.cmd directly. & pause & exit /b 1)
)
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $desktop=[Environment]::GetFolderPath('DesktopDirectory'); $links=Get-ChildItem -LiteralPath 'Shortcuts' -Filter '*.lnk'; if($links.Count -ne 4){throw 'Keep this file beside the Shortcuts folder.'}; foreach($link in $links){$target=Join-Path $desktop $link.Name; if(Test-Path -LiteralPath $target){Write-Host 'Already exists, skipped' $link.Name}else{Copy-Item -LiteralPath $link.FullName -Destination $target; Write-Host 'Installed' $link.Name}}; Write-Host 'Desktop folder' $desktop"
if errorlevel 1 (echo Could not finish. You can also copy the four links from the Shortcuts folder.) else (echo Done. Open Hagia Sophia - Fountain from your desktop.)
pause
