# Deployment Runbook (Staging -> Production)

## 1. Prepare environment files

Copy and edit secrets:

- `.env.staging.example` -> `.env.staging`
- `.env.production.example` -> `.env.production`

Set at least:

- `JWT_SECRET_KEY`
- `CORS_ORIGINS`

## 2. Staging deployment

From project root:

```powershell
docker-compose --env-file .env.staging -f docker-compose.yml -f docker-compose.staging.yml up -d --build
```

Validate staging:

```powershell
Invoke-WebRequest http://192.168.1.6:5000/health
Invoke-WebRequest http://192.168.1.6:5000/health/ready
Invoke-WebRequest http://192.168.1.6:5000/metrics
Invoke-WebRequest http://192.168.1.6:5000/api/contracts
```

## 3. Contract lock checks before production

Required endpoints and behavior:

- Auth: `/api/auth/register`, `/api/auth/login`, `/api/auth/me`
- Prediction: `/api/predict/disease/sync`, `/api/predict/compound`, `/api/predict/history`
- Error format should follow:

```json
{
  "error": {
    "code": "string",
    "message": "string",
    "request_id": "string|null"
  }
}
```

- Contract source of truth: `/api/contracts`

## 4. Production deployment

From project root:

```powershell
docker-compose --env-file .env.production -f docker-compose.yml -f docker-compose.production.yml --profile production up -d --build
```

Recommended production entrypoint:

- Serve public traffic through `nginx` only.
- Keep backend/frontend ports internal in production compose override.

## 5. Monitoring and health checks

Operational endpoints:

- Liveness: `/health`
- Readiness: `/health/ready`
- Metrics: `/metrics`

Check logs:

```powershell
docker-compose logs -f backend
docker-compose logs -f nginx
```

Expected backend logs include:

- `request_id`
- request path/method
- status code
- duration in ms

## 6. Rollback procedure

If production deployment fails health checks:

1. Stop new stack:

```powershell
docker-compose -f docker-compose.yml -f docker-compose.production.yml --profile production down
```

2. Re-deploy last known good image tag / compose bundle.

3. Re-verify `/health/ready` and critical auth + prediction endpoints.
