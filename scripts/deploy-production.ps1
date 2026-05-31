$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
Push-Location $root
try {
    if (-not (Test-Path '.env.production')) {
        throw 'Missing .env.production. Copy .env.production.example to .env.production and set secrets.'
    }

    docker-compose --env-file .env.production -f docker-compose.yml -f docker-compose.production.yml --profile production up -d --build

    Write-Host 'Production deployment complete. Validate through your public domain and /health/ready.' -ForegroundColor Green
} finally {
    Pop-Location
}
