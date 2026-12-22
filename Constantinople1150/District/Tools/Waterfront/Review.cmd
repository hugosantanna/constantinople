@echo off
setlocal
set "scene=%~dp0Waterfront.blend"
if not "%~1"=="" set "scene=%~f1"
if not exist "%scene%" (
  echo Drag a saved Waterfront.blend onto Review.cmd or place it beside this launcher.
  pause
  exit /b 1
)
set "exe=%ProgramFiles%\Blender Foundation\Blender 5.3\blender.exe"
if not exist "%exe%" (
  where.exe blender.exe >nul 2>&1
  if errorlevel 1 (
    echo Blender 5.3 is required. Add its folder to PATH or use the standard installation.
    pause
    exit /b 1
  )
  set "exe=blender.exe"
)
start "Waterfront" "%exe%" --factory-startup --disable-autoexec "%scene%" -P "%~dp0panel.py"
endlocal
