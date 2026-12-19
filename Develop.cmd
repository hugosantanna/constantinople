@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "PS=powershell.exe"
where pwsh.exe >nul 2>&1 && set "PS=pwsh.exe"
if exist "Work\Tools\pwsh\pwsh.exe" set "PS=%CD%\Work\Tools\pwsh\pwsh.exe"
set "KEEP="
if /i "%~1"=="Shell" set "KEEP=-NoExit"
"%PS%" -NoLogo %KEEP% -File "%CD%\Develop.ps1" %*
set "RESULT=%ERRORLEVEL%"
if "%~1"=="" if not "%RESULT%"=="0" pause
popd
exit /b %RESULT%
