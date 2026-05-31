$ErrorActionPreference = 'Continue'

$root = Split-Path -Parent $PSScriptRoot
Write-Host "Project root: $root" -ForegroundColor Cyan

Write-Host "Stopping local dependencies (MongoDB + Redis)..." -ForegroundColor Yellow
docker-compose stop mongo redis | Out-Host

Write-Host "Stopping backend and frontend processes started from this project..." -ForegroundColor Yellow
$escapedRoot = [Regex]::Escape($root)

$targets = Get-CimInstance Win32_Process | Where-Object {
    ($_.CommandLine -match $escapedRoot) -and (
        ($_.CommandLine -match 'python\s+app\.py') -or
        ($_.CommandLine -match 'react-scripts\s+start') -or
        ($_.CommandLine -match 'npm\s+start')
    )
}

foreach ($proc in $targets) {
    try {
        Stop-Process -Id $proc.ProcessId -Force
        Write-Host "Stopped PID $($proc.ProcessId)" -ForegroundColor Green
    } catch {
        Write-Host "Could not stop PID $($proc.ProcessId): $($_.Exception.Message)" -ForegroundColor DarkYellow
    }
}

Write-Host "Local project services have been stopped." -ForegroundColor Green
