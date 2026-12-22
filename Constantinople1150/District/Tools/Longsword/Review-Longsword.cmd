@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem Packaged First Hill development gallery. Keep beside Play-Development.cmd.
call "%~dp0Play-Development.cmd" -Mode Models -Iron -Pose "warden/longsword/heavy@110:hands-left34" %*
exit /b %ERRORLEVEL%
