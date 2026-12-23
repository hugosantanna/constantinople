@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem Development play session. Personal campaign and inventory are left alone.
for %%I in ("%~dp0..\..") do set "district=%%~fI"
set "profile=%LOCALAPPDATA%\Constantinople1150\Development\Waterfront\Play"
if not exist "%profile%" mkdir "%profile%"
set "mode=-DistrictWalk -ManganaPier"
if /i "%~1"=="yard" set "mode=-BronzeYard"
if /i "%~1"=="models" set "mode=-RegiaModels -RegiaPose=wayfarer/idle@000:head-front"
set "flags=%mode% -RegiaFolio -NoYardSave -NoSplash -NoAnalytics -windowed -ResX=1600 -ResY=900 -dx12 -NoRayTracing"
set "game=%~dp0Windows\Regia\Binaries\Win64\Regia-Win64-Shipping.exe"
if exist "%game%" (
  start "Regia - Waterfront development" /D "%~dp0Windows" "%game%" %flags% -UserDir="%profile%" -abslog="%profile%\Game.log"
  exit /b
)
if not exist "%district%\Content\WaterfrontDev\Resident_1150\BP_Waterfront.uasset" goto :missing
if not exist "%district%\Content\OldCity\HagiaSophia.umap" goto :missing
if not exist "%district%\Binaries\Win64\UnrealEditor-Regia.dll" goto :missing
for %%I in ("%REGIA_ENGINE%" "%UE_ROOT%" "%~d0\UE_5.9" "%ProgramFiles%\Epic Games\UE_5.9") do (
  if exist "%%~I\Engine\Binaries\Win64\UnrealEditor.exe" (
    set "editor=%%~I\Engine\Binaries\Win64\UnrealEditor.exe"
    goto :editor
  )
)
echo Set REGIA_ENGINE to your Unreal Engine 5.9 installation.
pause
exit /b 1
:editor
rem SDK validation was already performed when building RegiaEditor.
set "UE_SKIP_UBT_SDK_SETUP=1"
set "UE_LocalDataCachePath=%district%\DerivedDataCache"
start "Regia - Waterfront development" /D "%district%" "%editor%" "%district%\Regia.uproject" /Game/OldCity/HagiaSophia -game %flags% -UserDir="%profile%" -abslog="%profile%\Game.log" "-DDC=(InstalledEnginePak,Local)" -LocalDataCachePath="%district%\DerivedDataCache" -NoZenAutoLaunch -NoP4 -NoLiveCoding -NoAssetRegistryCache -corelimit=6 -DisablePlugins=AndroidFileServer
exit /b
:missing
echo Build RegiaEditor and import the district and Waterfront player first.
echo See Tools\Waterfront\README.md or use a packaged development build.
pause
exit /b 1
