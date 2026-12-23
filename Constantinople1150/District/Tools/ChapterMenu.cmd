@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem Package.ps1 copies this file beside the Windows folder in a development build.
set "DISTRICT=%~dp0Windows"
set "PROFILES=%LOCALAPPDATA%\Constantinople1150\Development"
if not "%~1"=="" set "PROFILES=%~f1"
if not exist "%DISTRICT%\Regia.exe" goto missing
if not exist "%DISTRICT%\Regia\Binaries\Win64\Regia-Win64-Shipping.exe" goto missing
title Constantinople 1150 - Chapter I - Development
echo.
echo    CONSTANTINOPLE  1150             Unreal Engine 5.9   /   Development
echo    CHAPTER I   The Bell Below
echo.
echo    1   Arrive by boat and choose a character            Main save
echo    2   Continue in the city                             Main save
echo    3   Training, equipment and talents                   Main save
echo    4   Hunt the creatures                               Main save
echo    5   Inspect the collection                           Main save
echo    6   Duel the two guardians                           Main save
echo    7   Preview the Upper Lykos Valley                   No quest saves
echo    8   Start or continue a second campaign              Separate save
echo    Q   Close
echo.
echo    J   Bakery journal       Tab   Campaign            M   City map
echo    B   Training             P     Language            Esc Pause and controls
echo.
choice /C 12345678Q /N /M "    Choose a game mode   "
if errorlevel 9 exit /b 0
if not errorlevel 1 exit /b 0
set "MODE=%ERRORLEVEL%"
set "SLOT=BronzeYard"
set "FLAGS="
if "%MODE%"=="1" set "FLAGS=-Arrival"
if "%MODE%"=="2" set "FLAGS=-DistrictWalk"
if "%MODE%"=="3" set "FLAGS=-BronzeYard"
if "%MODE%"=="4" set "FLAGS=-BronzeYard -YardHunt"
if "%MODE%"=="5" set "FLAGS=-BronzeYard -YardGallery"
if "%MODE%"=="6" set "FLAGS=-BronzeYard -YardCrossing"
if "%MODE%"=="7" (
    set "FLAGS=-ChapterOne -NoYardSave -DistrictWalk"
    set "SLOT=TheBellPreview"
)
rem Without a forcing flag Regia checks the saved passenger before opening the skiff.
if "%MODE%"=="8" set "SLOT=SecondVoyage"
rem The optional second argument selects a development variant.
rem --check accepts the variant as argument three for a non-launching probe.
if /i "%~2"=="--iron" set "FLAGS=%FLAGS% -RegiaIron"
if /i "%~2"=="--folio" set "FLAGS=%FLAGS% -RegiaFolio"
if /i "%~2"=="--check" if /i "%~3"=="--iron" set "FLAGS=%FLAGS% -RegiaIron"
if /i "%~2"=="--check" if /i "%~3"=="--folio" set "FLAGS=%FLAGS% -RegiaFolio"
if /i "%~2"=="--check" (
    echo mode=%MODE% profile=%SLOT% flags=%FLAGS%
    exit /b 0
)
start "Constantinople 1150 - Development" /D "%DISTRICT%" "%DISTRICT%\Regia.exe" %FLAGS% -UserDir="%PROFILES%\%SLOT%" -windowed -ResX=1600 -ResY=900
exit /b %ERRORLEVEL%
:missing
echo This development menu belongs beside a packaged Windows folder.
if /i not "%~2"=="--check" pause
exit /b 1
