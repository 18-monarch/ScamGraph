# ScamGraph Deployment Guide

## Architecture

- Web/API: Render Web Service, Python runtime, Singapore region.
- Database: Neon PostgreSQL, AWS Singapore region.
- Local development: SQLite.
- Hosted deployment: PostgreSQL selected by SCAMGRAPH_DATABASE.
- Health check: GET /api/health.

The hosted application must use PostgreSQL. Do not deploy the SQLite database file to Render's ephemeral filesystem.

## Render service settings

- Repository: https://github.com/18-monarch/ScamGraph
- Branch: main
- Runtime: Python
- Build command: pip install -e .
- Start command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
- Health-check path: /api/health
- Region: Singapore
- Demo plan: Free (subject to provider limits)

## Required environment variables

| Key | Value |
|---|---|
| SCAMGRAPH_DATABASE | Neon PostgreSQL connection string; set as a secret |
| SCAMGRAPH_COOKIE_SECURE | true |
| SCAMGRAPH_SESSION_HOURS | 8 |
| SCAMGRAPH_SEED_DEMO | true only for first demo database initialisation; false after analyst seed is created |
| SCAMGRAPH_DEMO_ANALYST_EMAIL | Unique analyst login for the hosted demo; secret/configured by project owner |
| SCAMGRAPH_DEMO_ANALYST_PASSWORD | Strong unique analyst password; secret/configured by project owner |

Never commit real connection strings, passwords or environment files.

## First deployment

1. Create a dedicated Neon project in AWS Singapore.
2. Set the project compute to the minimum supported size and allow scale-to-zero.
3. Obtain its pooled/read-write connection string and store it in Render as SCAMGRAPH_DATABASE.
4. Create the Render web service from the main branch using the settings above.
5. Set SCAMGRAPH_COOKIE_SECURE=true.
6. For first-time synthetic analyst setup only, set SCAMGRAPH_SEED_DEMO=true and provide unique analyst credentials using the two SCAMGRAPH_DEMO_ANALYST_* variables.
7. Wait for the deployment to become live and check /api/health.
8. Sign in as the seeded analyst; confirm the synthetic incident graph and review workflow.
9. Set SCAMGRAPH_SEED_DEMO=false and redeploy. Existing seeded rows remain in the database.
10. Register a reporter account and verify that it cannot access analyst endpoints or other reporters' incidents.

## Post-deployment smoke tests

- GET /api/health returns status=ok.
- Login works and survives a page refresh.
- A reporter can submit a test incident.
- The reporter can see only their own incidents.
- The analyst can see the incident register and graph.
- Two incidents containing the same exact canonical indicator appear with a related edge and evidence.
- An analyst can review a submitted incident.
- The review event appears in the audit feed.
- CSV export downloads successfully.
- Restart/redeploy the web service; the PostgreSQL records remain available.

## Free-tier limitations

The Render free web service can spin down after inactivity and may take time to wake up. Its local filesystem is ephemeral; SQLite data stored there would be lost. This deployment uses Neon PostgreSQL for persistence instead.

The Neon Free plan has usage ceilings (compute hours, storage and network transfer). Monitor the account's plan and usage. Do not upgrade to a paid plan without the project owner's approval. The free configuration is for a Semester VI demonstration and is not an uptime-guaranteed production deployment.

## Production-readiness work still required

Before handling real victims or operational investigations, add:
- institutional identity proofing and analyst account administration;
- rate limiting and abuse/spam protection;
- explicit data retention and deletion policy;
- encrypted backups and tested restore process;
- database migrations;
- security review and dependency scanning;
- monitoring and incident response;
- clear privacy notice and lawful data collection process;
- source provenance and independent evidence verification;
- a paid always-on hosting plan and a documented service-level objective, if required.


## Current faculty-demo setup status (1 January 2027)

- Neon project created: ScamGraph (sparkling-cherry-01020601), AWS Singapore, PostgreSQL 17, Free plan.
- Default database: scamgraph; role: scamgraph_owner; branch: main.
- Render Blueprint created: ScamGraph Faculty Demo (exs-dcrlhl942hec73atfc20).
- Planned service: scamgraph-imj5, Free web service, Singapore region, branch main.
- The first Blueprint sync is waiting for two manual secret values: SCAMGRAPH_DATABASE and SCAMGRAPH_DEMO_ANALYST_PASSWORD. No Render web service has been created until the sync is approved.

### Complete the pending Render sync

1. Open the Render Blueprint sync page supplied by the project owner.
2. Open the Neon project in the Neon Console, select Connect, choose branch main, database scamgraph and role scamgraph_owner. Copy the PostgreSQL connection URI (prefer the pooled connection option if offered; retain sslmode=require).
3. In the Render sync form, set SCAMGRAPH_DATABASE to that URI. Do not commit or share it in source control or chat.
4. Set SCAMGRAPH_DEMO_ANALYST_PASSWORD to a unique strong password. The analyst email is already configured as analyst@scamgraph.demo.
5. Review the service plan: one Free web service in Singapore. Approve the sync.
6. After the first deploy is Live, open the app and test /api/health, analyst login, report submission, graph and review.
7. Once synthetic seed data exists, set SCAMGRAPH_SEED_DEMO=false in the Render service environment and trigger a deploy. Existing database records remain.

The Render service cannot be considered deployed or live until the above secrets are supplied and the first Blueprint sync is approved.
