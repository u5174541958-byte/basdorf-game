@echo off
setlocal
cd /d "%~dp0"
set "EDITOR=%ProgramFiles%\Unity\Hub\Editor\6000.0.62f1\Editor\Unity.exe"
if defined UNITY_EDITOR set "EDITOR=%UNITY_EDITOR%"
if not exist "%EDITOR%" (
 echo Install Unity 6000.0.62f1 with Web Build Support through Unity Hub.
 pause
 exit /b 1
)
start "" /wait "%EDITOR%" -batchmode -quit -projectPath "%CD%" -buildTarget WebGL -executeMethod BuildBasdorf.Web -logFile "%CD%\Build-Web.log"
if errorlevel 1 (
 echo See Build-Web.log
 pause
 exit /b 1
)
if not exist "Builds\Web\index.html" (
 echo Build output missing. See Build-Web.log.
 pause
 exit /b 1
)
echo Web build written to Builds\Web. Serve it over HTTP.
pause
