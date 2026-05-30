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
  Write-Host "Server is already running: http://127.0.0.1:5000"
  exit 0
}

try {
  Start-Process -FilePath $python `
    -ArgumentList "-m", "backend.app" `
    -WorkingDirectory $projectRoot `
    -RedirectStandardOutput $stdout `
    -RedirectStandardError $stderr `
    -WindowStyle Hidden
} catch {
  Write-Warning "Start-Process failed, using cmd.exe fallback."
  $cmd = $env:ComSpec
  if (-not $cmd) {
    $cmd = "cmd.exe"
  }

  $psi = New-Object System.Diagnostics.ProcessStartInfo
  $psi.FileName = $cmd
  $psi.Arguments = '/s /c "start ""gaokao-server"" /D ""' + $projectRoot + '"" /MIN ""' + $python + '"" -B -m backend.app"'
  $psi.WorkingDirectory = $projectRoot
  $psi.UseShellExecute = $false
  $psi.CreateNoWindow = $true
  [System.Diagnostics.Process]::Start($psi) | Out-Null
}

$health = $null
foreach ($attempt in 1..10) {
  Start-Sleep -Seconds 1
  try {
    $health = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/health" -UseBasicParsing
    break
  } catch {
    if ($attempt -eq 10) {
      throw
    }
  }
}

Write-Host "Server started: http://127.0.0.1:5000"
Write-Host $health.Content
