@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem Packaged First Hill development gallery. Keep beside Play-Development.cmd.
call "%~dp0Play-Development.cmd" -Mode Models -Iron -Pose "warden/longsword/heavy@020:hands-right34" %*
exit /b %ERRORLEVEL%
