@echo off
setlocal
cd /d "%~dp0"

if "%GAOKAO_PORT%"=="" set "GAOKAO_PORT=5000"

set "FOUND="
for /f "tokens=5" %%P in ('netstat -ano ^| findstr /R /C:":%GAOKAO_PORT% .*LISTENING"') do (
  set "FOUND=1"
  taskkill /PID %%P /F >nul 2>nul
  if errorlevel 1 (
    echo Failed to stop server process %%P on port %GAOKAO_PORT%.
    exit /b 1
  ) else (
    echo Stopped server process %%P on port %GAOKAO_PORT%.
  )
)

if not defined FOUND (
  echo No server is listening on port %GAOKAO_PORT%.
)

exit /b 0
