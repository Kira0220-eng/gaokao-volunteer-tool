@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  python -m venv .venv
)

".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 exit /b 1

".venv\Scripts\python.exe" -m backend.seed_data
if errorlevel 1 exit /b 1

netstat -ano | findstr /R /C:"127\.0\.0\.1:5000 .*LISTENING" >nul
if not errorlevel 1 (
  echo Server is already running: http://127.0.0.1:5000
  exit /b 0
)

start "gaokao-server" /D "%CD%" /MIN "%CD%\.venv\Scripts\python.exe" -B -m backend.app

for /l %%i in (1,1,15) do (
  powershell -NoProfile -ExecutionPolicy Bypass -Command "try { $r = Invoke-WebRequest -Uri 'http://127.0.0.1:5000/api/health' -UseBasicParsing -TimeoutSec 2; if ($r.StatusCode -eq 200) { exit 0 } } catch { exit 1 }" >nul 2>nul
  if not errorlevel 1 (
    echo Server started: http://127.0.0.1:5000
    exit /b 0
  )
  ping 127.0.0.1 -n 2 >nul
)

echo Server failed to start. See server.err.log
exit /b 1
