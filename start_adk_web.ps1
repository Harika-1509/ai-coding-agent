param(
    [int]$PreferredPort = 8000
)

$ErrorActionPreference = "Stop"

function Get-FreePort {
    param([int]$StartPort)

    for ($port = $StartPort; $port -lt ($StartPort + 50); $port++) {
        $inUse = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
        if (-not $inUse) {
            return $port
        }
    }

    throw "No free port found between $StartPort and $($StartPort + 49)."
}

Set-Location $PSScriptRoot

if (-not (Test-Path ".\venv\Scripts\Activate.ps1")) {
    throw "Virtual environment not found at .\venv\Scripts\Activate.ps1"
}

$port = Get-FreePort -StartPort $PreferredPort

Write-Host "Starting ADK Web on port $port ..."
Write-Host "Open: http://127.0.0.1:$port"

& ".\venv\Scripts\Activate.ps1"
& ".\venv\Scripts\adk.exe" web --host 127.0.0.1 --port $port
