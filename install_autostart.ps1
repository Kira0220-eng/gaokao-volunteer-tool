$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$taskName = "GaokaoVolunteerTool"
$hiddenLauncher = Join-Path $projectRoot "start_local_server_hidden.vbs"

if (-not (Test-Path $hiddenLauncher)) {
  throw "Cannot find launcher: $hiddenLauncher"
}

$action = New-ScheduledTaskAction -Execute "wscript.exe" -Argument "`"$hiddenLauncher`"" -WorkingDirectory $projectRoot
$logonTrigger = New-ScheduledTaskTrigger -AtLogOn
$watchdogTrigger = New-ScheduledTaskTrigger `
  -Once `
  -At (Get-Date).AddMinutes(1) `
  -RepetitionInterval (New-TimeSpan -Minutes 5) `
  -RepetitionDuration (New-TimeSpan -Days 3650)
$settings = New-ScheduledTaskSettingsSet `
  -MultipleInstances IgnoreNew `
  -StartWhenAvailable `
  -AllowStartIfOnBatteries `
  -DontStopIfGoingOnBatteries

Register-ScheduledTask `
  -TaskName $taskName `
  -Action $action `
  -Trigger @($logonTrigger, $watchdogTrigger) `
  -Settings $settings `
  -Force | Out-Null

Start-ScheduledTask -TaskName $taskName

Write-Host "Autostart task installed and started."
Write-Host "It will keep the local server available after Windows login and check every 5 minutes."
Write-Host "Local URL: http://127.0.0.1:5000"
