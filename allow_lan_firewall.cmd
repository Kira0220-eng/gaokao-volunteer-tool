@echo off
setlocal

net session >nul 2>nul
if errorlevel 1 (
  echo Please right-click this file and choose "Run as administrator".
  echo This opens Windows Firewall TCP port 5000 for LAN access.
  pause
  exit /b 1
)

netsh advfirewall firewall add rule name="Gaokao Volunteer Tool 5000" dir=in action=allow protocol=TCP localport=5000
echo Firewall rule added for TCP port 5000.
pause
