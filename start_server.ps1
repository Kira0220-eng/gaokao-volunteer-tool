$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $projectRoot ".venv\Scripts\python.exe"
$stdout = Join-Path $projectRoot "server.out.log"
$stderr = Join-Path $projectRoot "server.err.log"

if (-not (Test-Path $python)) {
  Set-Location -Path $projectRoot
  python -m venv .venv
}

Set-Location -Path $projectRoot
& $python -m pip install -r requirements.txt
& $python -m backend.seed_data

$existing = Get-NetTCPConnection -LocalPort 5000 -ErrorAction SilentlyContinue
if ($existing) {
  Write-Host "服务已经在 http://127.0.0.1:5000 运行"
  exit 0
}

Start-Process -FilePath $python `
  -ArgumentList "-m", "backend.app" `
  -WorkingDirectory $projectRoot `
  -RedirectStandardOutput $stdout `
  -RedirectStandardError $stderr `
  -WindowStyle Hidden

Start-Sleep -Seconds 2
$health = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/health" -UseBasicParsing
Write-Host "服务已启动：http://127.0.0.1:5000"
Write-Host $health.Content
