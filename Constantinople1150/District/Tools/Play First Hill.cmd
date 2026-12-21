@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem A new resident lands at Mangana. Existing residents wake above the bakery.
call "%~dp0BellVault.cmd" -FirstHillGame %*
set "RESULT=%ERRORLEVEL%"
if "%~1"=="" if not "%RESULT%"=="0" pause
exit /b %RESULT%
