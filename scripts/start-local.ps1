$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
Write-Host "Project root: $root" -ForegroundColor Cyan

Push-Location $root
try {
    Write-Host "Starting local dependencies (MongoDB + Redis) via Docker Compose..." -ForegroundColor Yellow
    docker-compose up -d mongo redis | Out-Host

    $backendCmd = "Set-Location '$root\backend'; python app.py"
    $frontendCmd = "Set-Location '$root\frontend'; npm start"

    Write-Host "Starting backend in a new PowerShell window..." -ForegroundColor Yellow
    Start-Process powershell -ArgumentList @('-NoExit', '-Command', $backendCmd) | Out-Null

    Write-Host "Waiting for backend health check..." -ForegroundColor Yellow
    $healthy = $false
    for ($i = 0; $i -lt 15; $i++) {
        try {
            $response = Invoke-WebRequest -Uri 'http://192.168.1.6:5000/health' -UseBasicParsing -TimeoutSec 2
            if ($response.StatusCode -eq 200) {
                $healthy = $true
                break
            }
        } catch {
            Start-Sleep -Seconds 1
        }
    }

    if ($healthy) {
        Write-Host "Backend is healthy on http://192.168.1.6:5000" -ForegroundColor Green
    } else {
        Write-Host "Backend health check did not return 200 yet. It may still be starting." -ForegroundColor DarkYellow
    }

    Write-Host "Starting frontend in a new PowerShell window..." -ForegroundColor Yellow
    Start-Process powershell -ArgumentList @('-NoExit', '-Command', $frontendCmd) | Out-Null

    Write-Host "Done." -ForegroundColor Green
    Write-Host "Frontend: http://localhost:3000" -ForegroundColor Cyan
    Write-Host "Backend : http://192.168.1.6:5000/health" -ForegroundColor Cyan
} finally {
    Pop-Location
}
