$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $projectRoot ".venv\Scripts\python.exe"
$stdout = Join-Path $projectRoot "server.out.log"
$stderr = Join-Path $projectRoot "server.err.log"
$hostName = if ($env:GAOKAO_HOST) { $env:GAOKAO_HOST } else { "127.0.0.1" }
$port = if ($env:GAOKAO_PORT) { [int]$env:GAOKAO_PORT } else { 5000 }
$localUrl = "http://127.0.0.1:$port"
$localhostUrl = "http://localhost:$port"

try {
  $health = Invoke-WebRequest -Uri "$localUrl/api/health" -UseBasicParsing -TimeoutSec 5
  Write-Host "Server is already running: $localUrl"
  Write-Host "Also try: $localhostUrl"
  Write-Host $health.Content
  exit 0
} catch {
  $existing = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
  if ($existing) {
    throw "Port $port is already occupied, but $localUrl/api/health did not respond."
  }
}

if (-not (Test-Path $python)) {
  Set-Location -Path $projectRoot
  python -m venv .venv
}

Set-Location -Path $projectRoot
& $python -m pip install -r requirements.txt
& $python -m backend.seed_data

try {
  Start-Process -FilePath $python `
    -ArgumentList "-B", "-m", "backend.app" `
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
  $psi.Arguments = '/s /c "start ""gaokao-server"" /D ""' + $projectRoot + '"" /MIN cmd /c """"' + $python + '"" -B -m backend.app 1>>""' + $stdout + '"" 2>>""' + $stderr + '"""" "'
  $psi.WorkingDirectory = $projectRoot
  $psi.UseShellExecute = $false
  $psi.CreateNoWindow = $true
  [System.Diagnostics.Process]::Start($psi) | Out-Null
}

$health = $null
foreach ($attempt in 1..10) {
  Start-Sleep -Seconds 1
  try {
    $health = Invoke-WebRequest -Uri "$localUrl/api/health" -UseBasicParsing -TimeoutSec 5
    break
  } catch {
    if ($attempt -eq 10) {
      throw
    }
  }
}

Write-Host "Server started: $localUrl"
Write-Host "Also try: $localhostUrl"
Write-Host $health.Content
