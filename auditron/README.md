# Auditron v1

Auditron is a compliance-first control plane for consequential AI agent actions. This repository contains the hosted API, dashboard, and a separately publishable Python SDK package used by agent runtimes.

## What ships in v1

- Immutable, append-only action logging with hash chaining and HMAC signatures
- Workspace isolation, workspace-scoped API keys, and replay/export endpoints
- Rollback registry and remediation stubs with approval guardrails
- SOC 2 evidence preview and PDF generation
- Dashboard for onboarding, actions, replay, exports, reporting, and remediation
- Public Python SDK packaged separately under `packages/python-sdk`

## Repository layout

- `src/ledger_api`: FastAPI backend
- `src/ledger_sdk`: backward-compatible SDK module
- `packages/python-sdk`: public PyPI package for `auditron-sdk`
- `web`: Next.js dashboard
- `alembic`: database migrations
- `docs/production-runbook.md`: production setup and migration runbook
- `.github/workflows`: CI and Python release automation

## Local development

1. Create a Python virtual environment.
2. Install backend dependencies:

```bash
pip install -e .[dev]
```

3. Install frontend dependencies:

```bash
cd web
npm install
```

4. Copy the environment template and fill in values:

```bash
copy .env.example .env
copy web/.env.local.example web/.env.local
```

5. Run migrations:

```bash
alembic upgrade head
```

6. Start the API:

```bash
uvicorn ledger_api.main:app --reload
```

7. Start the dashboard:

```bash
cd web
npm run dev
```

## Production deployment

The fastest supported deployment path is Docker Compose:

```bash
docker compose up --build
```

This starts:

- Postgres on `5432`
- Auditron API on `8000`
- Auditron dashboard on `3000`

Before deploying to a real environment, set secure values for:

- `DATABASE_URL`
- `LEDGER_SIGNING_SECRET`
- `LEDGER_API_KEY`
- `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY`
- `CLERK_SECRET_KEY`

## Python SDK

The public SDK is published from `packages/python-sdk`, not from the repository root.

Install the public SDK surface:

```bash
pip install auditron-sdk
```

Basic usage:

```python
from auditron import AuditronClient

with AuditronClient(
	base_url="https://api.your-domain.com",
	api_key="ldg_...",
	workspace_slug="acme",
) as client:
	client.log_action(
		agent_id="support-agent",
		action_type="ticket.reply",
		context={"ticket_id": "1234"},
		output={"status": "sent"},
		reversible=False,
	)
```

CLI examples:

```bash
auditron doctor --base-url http://localhost:8000
auditron log-action --base-url http://localhost:8000 --api-key local-dev-key --workspace acme --agent-id support-agent --action-type ticket.reply --context '{"ticket_id":"1234"}' --output '{"status":"sent"}'
```

## API overview

- `POST /api/v1/workspaces`
- `GET /api/v1/workspaces`
- `POST /api/v1/workspaces/{workspace_slug}/actions`
- `POST /api/v1/ingest`
- `POST /api/v1/webhooks/actions`
- `GET /api/v1/workspaces/{workspace_slug}/actions`
- `GET /api/v1/workspaces/{workspace_slug}/actions/export`
- `GET /api/v1/workspaces/{workspace_slug}/replay`
- `GET /api/v1/workspaces/{workspace_slug}/rollback-manifest`
- `GET /api/v1/workspaces/{workspace_slug}/actions/{action_id}/rollback-plan`
- `POST /api/v1/workspaces/{workspace_slug}/actions/{action_id}/rollback`

## Release flow

- CI: `.github/workflows/ci.yml`
- Python publish: `.github/workflows/publish-python.yml`

Create a GitHub release tag such as `sdk-v1.0.0` to publish the SDK to PyPI after configuring the `PYPI_API_TOKEN` repository secret.

## Notes

- The append-only guarantee is enforced by API design and SQLAlchemy hooks that reject updates and deletes on action logs.
- SQLite is still supported for local development, but Postgres is the production target.
- The public SDK is intentionally decoupled from the backend package so PyPI releases do not ship server modules.
