param(
    [switch]$IncludeLocalConfig,
    [string]$DistPath = ""
)

$ErrorActionPreference = 'Stop'
$serverRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $serverRoot
$resolvedDistPath = if ($DistPath) { [IO.Path]::GetFullPath((Join-Path $serverRoot $DistPath)) } else { Join-Path $serverRoot "dist" }
& .\.venv\Scripts\python.exe -m pip install --no-build-isolation -e ".[package]"
& .\.venv\Scripts\pyinstaller.exe --noconfirm --clean --name MeetingRoomServer --onedir --console --distpath $resolvedDistPath --add-data "app\static;app\static" --collect-all uvicorn --collect-submodules app launcher.py
$packageRoot = Join-Path $resolvedDistPath "MeetingRoomServer"
Copy-Item (Join-Path $serverRoot "..\.env.example") (Join-Path $packageRoot ".env.example") -Force
Copy-Item (Join-Path $serverRoot "configure-firewall.ps1") (Join-Path $packageRoot "允许局域网访问.ps1") -Force
New-Item -ItemType Directory -Force (Join-Path $packageRoot "data") | Out-Null
if ($IncludeLocalConfig) {
    $localEnv = Join-Path $serverRoot "..\.env"
    if (Test-Path $localEnv) { Copy-Item $localEnv (Join-Path $packageRoot ".env") -Force }
    $database = Join-Path $serverRoot "data\meeting-room.db"
    if (Test-Path $database) { Copy-Item $database (Join-Path $packageRoot "data\meeting-room.db") -Force }
    $uploads = Join-Path $serverRoot "data\uploads"
    if (Test-Path $uploads) { Copy-Item $uploads (Join-Path $packageRoot "data\uploads") -Recurse -Force }
}
Write-Host "打包完成：$packageRoot\MeetingRoomServer.exe"
