@echo off
setlocal
cd /d "%~dp0"

if "%GAOKAO_HOST%"=="" set "GAOKAO_HOST=127.0.0.1"
if "%GAOKAO_PORT%"=="" set "GAOKAO_PORT=5000"
set "LOCAL_URL=http://127.0.0.1:%GAOKAO_PORT%"
set "LOCALHOST_URL=http://localhost:%GAOKAO_PORT%"
set "HEALTH_URL=%LOCAL_URL%/api/health"

call :check_health
if not errorlevel 1 (
  echo Server is already running: %LOCAL_URL%
  call :print_urls
  exit /b 0
)

netstat -ano | findstr /R /C:":%GAOKAO_PORT% .*LISTENING" >nul
if not errorlevel 1 (
  echo Port %GAOKAO_PORT% is already occupied, but %HEALTH_URL% did not respond.
  echo Please close the old process or choose another GAOKAO_PORT.
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  python -m venv .venv
)

".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 exit /b 1

".venv\Scripts\python.exe" -m backend.seed_data
if errorlevel 1 exit /b 1

del /q server.out.log server.err.log 2>nul
start "gaokao-server" /D "%CD%" /MIN cmd /c ""%CD%\.venv\Scripts\python.exe" -B -m backend.app 1>>"%CD%\server.out.log" 2>>"%CD%\server.err.log""

for /l %%i in (1,1,20) do (
  call :check_health
  if not errorlevel 1 (
    echo Server started: %LOCAL_URL%
    call :print_urls
    exit /b 0
  )
  ping 127.0.0.1 -n 2 >nul
)

echo Server failed to start. Open server.err.log to see the error.
exit /b 1

:check_health
powershell -NoProfile -ExecutionPolicy Bypass -Command "try { $r = Invoke-WebRequest -Uri '%HEALTH_URL%' -UseBasicParsing -TimeoutSec 5; if ($r.StatusCode -eq 200) { exit 0 } } catch { exit 1 }" >nul 2>nul
exit /b %errorlevel%

:print_urls
echo Local URL: %LOCAL_URL%
echo Also try: %LOCALHOST_URL%
if /I "%GAOKAO_HOST%"=="0.0.0.0" (
  for /f %%I in ('powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0detect_lan_ip.ps1"') do set "LAN_IP=%%I"
  if defined LAN_IP echo Same Wi-Fi/LAN URL: http://%LAN_IP%:%GAOKAO_PORT%
  echo If other devices cannot open it, run allow_lan_firewall.cmd as Administrator.
)
exit /b 0
