@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
set "BLENDER=%ProgramFiles%\Blender Foundation\Blender 4.5\blender.exe"
if not exist "%BLENDER%" set "BLENDER=%LOCALAPPDATA%\Programs\Blender Foundation\Blender 4.5\blender.exe"
if /i "%~nx1"=="blender.exe" set "BLENDER=%~f1"
if not exist "%BLENDER%" (
  echo Drag the blender.exe file from your Blender 4.5 LTS folder onto Build-Windows.cmd.
  goto :failed
)
if not exist "Build-411.py" goto :missing
if not exist "Data\leaves.json" goto :missing
if not exist "Upgrade-4103.py" goto :missing
set "DETAIL_WEB="
set "DETAIL_FAST="
set "TRACEN_PACKAGE=%CD%"
set "TRACEN_OUT=%CD%\release"
set "PYTHONIOENCODING=utf-8"
if exist "%TRACEN_OUT%\Tracen-Campus-411.blend" (
  echo This folder already has Tracen-Campus-411.blend. It will not be overwritten.
  goto :done
)
echo Creating the 4.11 campus locally in the release folder. Please keep this window open.
"%BLENDER%" --background --factory-startup --python-exit-code 1 --python "%CD%\Build-411.py"
if errorlevel 1 goto :failed
if not exist "%TRACEN_OUT%\Tracen-Campus-411.blend" goto :failed
:done
echo Open Tracen-Campus-411.blend with Blender 4.5 LTS.
explorer.exe /select,"%TRACEN_OUT%\Tracen-Campus-411.blend"
popd
pause
exit /b 0
:missing
echo Extract the complete ZIP file into a folder before starting.
:failed
popd
pause
exit /b 1
