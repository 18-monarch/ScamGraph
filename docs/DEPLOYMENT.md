# ScamGraph Deployment Guide

## Architecture

- Public application: Vercel, FastAPI Python runtime.
- Browser interface: HTML, CSS and JavaScript served from the FastAPI app on the same origin.
- API: FastAPI routes under `/api`.
- Database: Neon PostgreSQL in AWS Singapore.
- Source and CI: GitHub, with the production branch set to `main`.
- Local development and automated tests: SQLite.

The production app must use Neon PostgreSQL. Do not use SQLite on Vercel's ephemeral filesystem.

## Vercel project settings

- Repository: https://github.com/18-monarch/ScamGraph
- Branch: `main`
- Framework preset: FastAPI
- Python entrypoint: `vercel_app:app` (configured in `pyproject.toml`)
- Function region: `sin1` (Singapore, close to the Neon database)
- Build command: automatic framework preset; no custom build command required.
- Health check: `GET /api/health`.

## Production environment variables

| Key | Value / purpose |
|---|---|
| `SCAMGRAPH_DATABASE` | Neon PostgreSQL connection string for the dedicated `scamgraph_runtime` role; store as a sensitive secret |
| `SCAMGRAPH_AUTO_MIGRATE` | `false`; schema exists before deploy, so the runtime role does not need DDL permissions |
| `SCAMGRAPH_COOKIE_SECURE` | `true`; enables Secure cookies behind Vercel HTTPS |
| `SCAMGRAPH_SESSION_HOURS` | `8` |
| `SCAMGRAPH_SEED_DEMO` | `true` for the academic synthetic dataset; seeding runs only when the users table is empty |
| `SCAMGRAPH_DEMO_ANALYST_EMAIL` | Unique analyst login email for the academic demo |
| `SCAMGRAPH_DEMO_ANALYST_PASSWORD` | Strong, unique analyst password; never commit it to GitHub |

Use a dedicated Neon read/write role scoped to the `scamgraph` database and `public` schema. Do not use the Neon owner role as the application connection.

## Database schema

The database is named `scamgraph`. Before deploying, confirm these six tables exist:

- `users`
- `sessions`
- `incidents`
- `indicators`
- `incident_indicators`
- `audit_events`

The Vercel runtime has DML permissions only. Apply future schema changes separately using the database owner and a reviewed migration; do not turn automatic DDL back on for the application role.

## Deployment and smoke tests

1. Confirm the GitHub Actions test workflow passes on the commit being deployed.
2. Confirm the Neon database schema and the `scamgraph_runtime` role.
3. Set the production environment variables listed above in Vercel.
4. Deploy the `main` branch to Vercel Production.
5. Verify `/api/health` returns HTTP 200 and `status: ok`.
6. Verify the login page loads and does not expose local demo credentials.
7. Sign in with the private academic analyst credentials; verify the synthetic graph and incident list.
8. Register a reporter account; verify it can submit a report and cannot access analyst-only endpoints or other reporters' reports.
9. Verify analyst review, audit history and CSV export.
10. Redeploy and confirm incidents and accounts remain in Neon.

## Safety and operational limits

ScamGraph is an academic prototype for evidence-led analyst exploration. A shared indicator is an investigative lead, not proof of identity, fraud, intent or guilt. The hosted demonstration uses synthetic records. Do not enter real victim information, passwords, OTPs or other sensitive personal data.

Before operational use, add rate limiting and abuse protection, institutional analyst identity governance, a data retention and deletion policy, encrypted backups with tested restores, monitoring, dependency scanning, a security review, privacy/legal review and a documented incident-response process. The current demo should not be described as a production cybercrime case-management service.
