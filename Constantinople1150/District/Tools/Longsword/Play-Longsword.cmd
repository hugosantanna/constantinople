@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem Start a disposable Bell Vault practice run beside the development launcher.
call "%~dp0BellVault.cmd" -Mode Solo -Weapon longsword -CloseView -Iron %*
exit /b %ERRORLEVEL%
