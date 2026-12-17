@echo off
setlocal
set "ue=%ProgramFiles%\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
set "here=%~dp0Unreal"
if not exist "%ue%" goto gallery
if not exist "%here%\Content\Basilica\Augustaion.umap" goto gallery
start "" "%ue%" "%here%\Constantinople.uproject" /Game/Basilica/Augustaion -game -windowed -ResX=1600 -ResY=900 -NoLiveCoding -NoP4 -NoAssetRegistryCache "-DDC=(InstalledEnginePak,Local)" "-LocalDataCachePath=%here%\DerivedDataCache" "-ShaderWorkingDir=%here%\Intermediate\Shaders" -NoZenAutoLaunch -ExecCmds="BugItGo -6133 -3743 289 -4.45 14.82 0,FOV 64"
if errorlevel 1 goto gallery
exit /b
:gallery
start "" "%~dp0Preview\Fountain-Unreal.mp4"
