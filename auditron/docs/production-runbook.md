# Production Runbook

## Stack

- Postgres for primary persistence
- FastAPI API service
- Next.js dashboard
- Alembic for schema migrations

## Required environment variables

Backend:

- `DATABASE_URL`
- `LEDGER_SIGNING_SECRET`
- `LEDGER_API_KEY`
- `DASHBOARD_URL`
- `CORS_ORIGINS`

Frontend:

- `LEDGER_API_URL`
- `LEDGER_API_KEY`
- `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY`
- `CLERK_SECRET_KEY`

## Migration runbook

1. Point `DATABASE_URL` at the target Postgres instance.
2. Verify connectivity before deploy.
3. Run:

```bash
alembic upgrade head
```

4. Start or roll the API deployment only after the migration succeeds.
5. If a migration fails, stop the deploy and inspect the database before retrying.

## Deployment order

1. Deploy Postgres or verify managed Postgres availability.
2. Apply Alembic migrations.
3. Deploy the API service.
4. Deploy the Next.js dashboard.
5. Run smoke checks:

```bash
curl http://api-host/health
auditron doctor --base-url https://api-host
```

## Smoke checks

- `GET /health` returns `200`
- Dashboard loads and signs in through Clerk
- Workspace creation works
- Test action ingestion works
- Export and remediation pages render

## Release process

- Server release: ship the repository revision used by API and dashboard
- SDK release: tag `sdk-vX.Y.Z` and let `.github/workflows/publish-python.yml` publish `packages/python-sdk`