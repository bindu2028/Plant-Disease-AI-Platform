$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
Push-Location $root
try {
    if (-not (Test-Path '.env.staging')) {
        throw 'Missing .env.staging. Copy .env.staging.example to .env.staging and set secrets.'
    }

    docker-compose --env-file .env.staging -f docker-compose.yml -f docker-compose.staging.yml up -d --build

    function Wait-Http200 {
        param(
            [Parameter(Mandatory = $true)]
            [string]$Url,
            [int]$MaxAttempts = 30,
            [int]$DelaySeconds = 2
        )

        for ($i = 1; $i -le $MaxAttempts; $i++) {
            try {
                $resp = Invoke-WebRequest $Url -UseBasicParsing -TimeoutSec 5
                if ($resp.StatusCode -ge 200 -and $resp.StatusCode -lt 300) {
                    Write-Host "Healthy: $Url" -ForegroundColor DarkGreen
                    return
                }
            } catch {
                # Service may still be starting; continue polling.
            }

            Write-Host "Waiting for $Url ($i/$MaxAttempts)..." -ForegroundColor DarkYellow
            Start-Sleep -Seconds $DelaySeconds
        }

        throw "Timed out waiting for healthy response from $Url"
    }

    Write-Host 'Staging deployment complete. Validating health...' -ForegroundColor Yellow
    Wait-Http200 -Url 'http://192.168.1.6:5000/health'
    Wait-Http200 -Url 'http://192.168.1.6:5000/health/ready'
    Write-Host 'Staging is healthy.' -ForegroundColor Green
} finally {
    Pop-Location
}
