# ScamGraph

**Explainable Graph-Based Digital Fraud Intelligence & Relationship Analysis System**

ScamGraph is a CSE / Software Engineering project that helps authorised analysts explore possible relationships among user-submitted digital-fraud incident reports. It extracts and normalises indicators (URLs, email addresses, UPI-like handles and phone numbers), constructs an incident–indicator graph, discovers exact shared-indicator relationships and records human review decisions.

> **Safety boundary:** A shared indicator is an investigative lead, not proof of fraud, identity or criminal activity. ScamGraph is an academic prototype. It does not connect to official cybercrime databases, verify real-world identities or determine guilt. Demo records are synthetic and use reserved example domains.

## Features

| Module | Implemented capability |
|---|---|
| Incident Management | Reporter registration, login, incident submission and ownership-scoped report access |
| Entity Extraction | Conservative URL, email, UPI-like handle and phone extraction; canonicalisation and deduplication |
| Graph Intelligence | Bipartite incident–indicator graph, exact shared-indicator links, evidence lists and bounded BFS neighbourhoods |
| Investigation & Reporting | Analyst review workflow, audit events, summary analytics and CSV export |

Security and quality features include PBKDF2 password hashing, opaque expiring server-side sessions, HttpOnly session cookies, stable double-submit CSRF tokens, role-based access control, parameterised SQL and CSV formula-injection mitigation.

## Quick start

### Windows
1. Install Python 3.10 or newer.
2. Extract or clone this repository.
3. Double-click run.bat.
4. Open http://127.0.0.1:8000.

### macOS / Linux
    chmod +x run.sh
    ./run.sh

### Manual setup
    python -m venv .venv
    # Windows: .venv\Scripts\activate
    # macOS/Linux: source .venv/bin/activate
    python -m pip install -e ".[dev]"
    SCAMGRAPH_SEED_DEMO=true python -m uvicorn app.main:app --reload

Open http://127.0.0.1:8000. Interactive API documentation is at http://127.0.0.1:8000/docs.

## Local demo accounts

The supplied run scripts set SCAMGRAPH_SEED_DEMO=true; demo users and incidents are inserted only when the database is empty.

| Role | Email | Password |
|---|---|---|
| Analyst | analyst@scamgraph.local | Analyst@12345 |
| Reporter | reporter@scamgraph.local | Reporter@12345 |

These credentials are for local demonstrations only. Do not enable demo seeding in a hosted environment.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| SCAMGRAPH_DATABASE | ./data/scamgraph.db | SQLite database path |
| SCAMGRAPH_SEED_DEMO | false | Seed synthetic sample data on first run |
| SCAMGRAPH_COOKIE_SECURE | false | Set Secure cookie attribute; enable behind HTTPS |
| SCAMGRAPH_SESSION_HOURS | 8 | Server-side session lifetime |

Before any real deployment: disable demo seeding, use HTTPS and secure cookies, configure unique secrets and strong credentials, add rate limiting and institutional identity governance, back up data, and move to managed PostgreSQL. Do not put real victims' information into this academic prototype.

## API overview

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| GET | /api/health | Public | Health check |
| GET | /api/auth/csrf | Public | Obtain stable CSRF token |
| POST | /api/auth/register | Public + CSRF | Create reporter account |
| POST | /api/auth/login | Public + CSRF | Sign in |
| POST | /api/auth/logout | Authenticated + CSRF | Sign out |
| GET | /api/auth/me | Authenticated | Current user |
| POST | /api/incidents | Authenticated + CSRF | Submit incident |
| GET | /api/incidents | Authenticated | List permitted incidents |
| GET | /api/incidents/{id} | Owner / analyst | Incident detail |
| POST | /api/incidents/{id}/review | Analyst/admin + CSRF | Review submitted report |
| GET | /api/graph | Analyst/admin | Relationship graph |
| GET | /api/graph/neighborhood/{id} | Analyst/admin | Bounded BFS neighbourhood |
| GET | /api/analytics/summary | Analyst/admin | Summary counts |
| GET | /api/audit | Analyst/admin | Audit history |
| GET | /api/reports/export.csv | Analyst/admin | CSV export |

Every state-changing /api/ request requires the X-CSRF-Token header to match the sg_csrf cookie. The token is intentionally stable across refreshes and tabs, and authenticated mutations also verify it against the server-side session record.

## Graph model

ScamGraph uses a bipartite graph:
- **Incident nodes:** submitted reports.
- **Indicator nodes:** canonicalised URLs, emails, UPI-like handles and phone identifiers.
- **Contains edges:** an incident contains an indicator.
- **Related edges:** two incidents share one or more exact canonical indicators.

Each relationship includes the matching indicator evidence. The prototype deliberately uses exact matching. It does not infer identity from a shared IP, device, public Wi-Fi, recycled phone number or fuzzy similarity.

## Tests

    python -m pytest
    python -m compileall -q app tests

CI runs compilation and tests for pushes and pull requests. Tests cover health, demo seed data, stable CSRF behaviour, CSRF rejection, role permissions, report creation, graph evidence, analyst review and audit history.

## Project documentation

See the docs directory for the project charter, SRS, architecture, graph algorithm, UML diagram sources, Z-notation starter specification, test strategy, semester plan and threat model.

## Known limitations

1. Seed data is fictional.
2. Exact indicator overlap does not prove ownership, intent or wrongdoing.
3. Analyst accounts are prototype roles; production identity proofing is not implemented.
4. No government, bank, telecom, payment provider or law-enforcement integration exists.
5. No automated decision should accuse, block or penalise a person.
6. The current application is a local academic demonstration, not a production cybercrime case-management service.

## Licence

MIT for the student project code unless the faculty or institution specifies another arrangement. Third-party names and marks remain the property of their respective owners.


## Repository branches

The maintained development branch is `main`. Set `main` as the repository default branch in GitHub Settings before inviting external contributors.
