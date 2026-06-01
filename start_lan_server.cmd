@echo off
setlocal
cd /d "%~dp0"

set "GAOKAO_HOST=0.0.0.0"
set "GAOKAO_PORT=5000"

for /f %%I in ('powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0detect_lan_ip.ps1"') do set "LAN_IP=%%I"

echo Starting LAN share mode...
echo Local URL: http://localhost:%GAOKAO_PORT%
if defined LAN_IP echo Same Wi-Fi/LAN URL: http://%LAN_IP%:%GAOKAO_PORT%
echo.
echo This only works for devices on the same Wi-Fi/LAN. For public Internet sharing, deploy to a server or use a tunnel.
echo.

call "%~dp0start_server.cmd"
