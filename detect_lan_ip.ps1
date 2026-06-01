$ErrorActionPreference = "SilentlyContinue"

$ip = $null

try {
  $ip = Get-NetIPAddress -AddressFamily IPv4 |
    Where-Object {
      $_.IPAddress -ne "127.0.0.1" -and
      $_.IPAddress -notlike "169.254*" -and
      $_.PrefixOrigin -ne "WellKnown"
    } |
    Select-Object -First 1 -ExpandProperty IPAddress
} catch {
  $ip = $null
}

if (-not $ip) {
  $ipconfig = ipconfig
  foreach ($line in $ipconfig) {
    if ($line -match "IPv4.*:\s*([0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)") {
      $candidate = $Matches[1]
      if ($candidate -ne "127.0.0.1" -and $candidate -notlike "169.254*") {
        $ip = $candidate
        break
      }
    }
  }
}

if ($ip) {
  Write-Output $ip
}
