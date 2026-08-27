$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$program = Join-Path $root 'MeetingRoomServer.exe'
$port = 8080
$remoteAddress = 'LocalSubnet'
$envFile = Join-Path $root '.env'
if (Test-Path $envFile) {
    $line = Get-Content $envFile | Where-Object { $_ -match '^SERVER_PORT=\d+$' } | Select-Object -First 1
    if ($line) { $port = [int]($line -split '=', 2)[1] }
    $remoteLine = Get-Content $envFile | Where-Object { $_ -match '^FIREWALL_REMOTE_ADDRESS=.+$' } | Select-Object -First 1
    if ($remoteLine) { $remoteAddress = ($remoteLine -split '=', 2)[1].Trim().Trim('"') }
}
$name = 'Meeting Room Display Server - Local Network'
Get-NetFirewallRule -DisplayName $name -ErrorAction SilentlyContinue | Remove-NetFirewallRule
New-NetFirewallRule -DisplayName $name -Direction Inbound -Action Allow -Protocol TCP -LocalPort $port -RemoteAddress $remoteAddress -Program $program -Profile Any | Out-Null
Write-Host "已允许 $remoteAddress 访问 $program 的 TCP $port 端口。"
