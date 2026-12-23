@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem This entry keeps the same resident. BellVault.cmd alone still opens practice.
call "%~dp0BellVault.cmd" -Expedition %*
set "RESULT=%ERRORLEVEL%"
if "%~1"=="" if not "%RESULT%"=="0" pause
exit /b %RESULT%
