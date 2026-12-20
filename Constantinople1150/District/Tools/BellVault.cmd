@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem First Hill development combat. Keep this beside BellVault.ps1 and BellVault.json.
set "PS=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
for %%I in (pwsh.exe) do if not "%%~$PATH:I"=="" set "PS=%%~$PATH:I"
if exist "%~dp0Tools\pwsh\pwsh.exe" set "PS=%~dp0Tools\pwsh\pwsh.exe"
"%PS%" -NoLogo -NoProfile -File "%~dp0BellVault.ps1" %*
set "RESULT=%ERRORLEVEL%"
if "%~1"=="" if not "%RESULT%"=="0" pause
exit /b %RESULT%
