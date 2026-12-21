@echo off
setlocal
cd /d "%~dp0"
set "EDITOR=%ProgramFiles%\Unity\Hub\Editor\6000.0.62f1\Editor\Unity.exe"
if defined UNITY_EDITOR set "EDITOR=%UNITY_EDITOR%"
if exist "Builds\Windows\Basdorf.exe" goto launch
if not exist "%EDITOR%" (
 echo Install Unity 6000.0.62f1 through Unity Hub or set UNITY_EDITOR to Unity.exe.
 pause
 exit /b 1
)
echo Building BASDORF. Close this project in the Unity Editor before running this script.
start "" /wait "%EDITOR%" -batchmode -quit -projectPath "%CD%" -buildTarget Win64 -executeMethod BuildBasdorf.Win -logFile "%CD%\Build-Windows.log"
if errorlevel 1 goto failed
if not exist "Builds\Windows\Basdorf.exe" goto failed
:launch
start "" "%CD%\Builds\Windows\Basdorf.exe"
exit /b 0
:failed
echo Check Unity Hub activation and Build-Windows.log
pause
exit /b 1
