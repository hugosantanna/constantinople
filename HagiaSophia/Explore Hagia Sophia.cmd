@echo off
setlocal
set "ue=%ProgramFiles%\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
set "here=%~dp0Unreal"
if not exist "%ue%" goto gallery
if not exist "%here%\Content\GreatChurch.umap" goto gallery
start "" "%ue%" "%here%\Sophia.uproject" /Game/GreatChurch -game -windowed -ResX=1600 -ResY=900 -NoSplash -NoLiveCoding -NoP4 "-DDC=(InstalledEnginePak,Local)" "-LocalDataCachePath=%here%\DerivedDataCache" "-ShaderWorkingDir=%here%\Intermediate\Shaders" -NoZenAutoLaunch -ExecCmds="FOV 101"
exit /b
:gallery
start "" "%~dp0Hagia Sophia.html"

