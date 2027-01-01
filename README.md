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

## Quick start — Windows

1. Install Python 3.10 or newer.
2. Clone this repository.
3. Run run.bat.
4. Open http://127.0.0.1:8000.

## Quick start — macOS / Linux

    git clone https://github.com/18-monarch/ScamGraph.git
    cd ScamGraph
    chmod +x run.sh
    ./run.sh

Manual setup:

    python -m venv .venv
    python -m pip install -e ".[dev]"
    SCAMGRAPH_SEED_DEMO=true python -m uvicorn vercel_app:app --reload

Open http://127.0.0.1:8000. Interactive API documentation is at http://127.0.0.1:8000/docs.

## Local demo accounts

The run scripts seed fictional data only when the local database is empty.

| Role | Email | Password |
|---|---|---|
| Analyst | analyst@scamgraph.local | Analyst@12345 |

The local demo analyst credentials are for local demonstration only. Hosted demo credentials must be unique and supplied using environment variables. Do not use the local demo password on a public deployment.

## Database configuration

- If SCAMGRAPH_DATABASE is unset, the app uses ./data/scamgraph.db (SQLite).
- If SCAMGRAPH_DATABASE is a PostgreSQL URL, the app uses PostgreSQL through Psycopg 3.
- Local SQLite is suitable for development and automated tests.
- Hosted deployment must use a persistent PostgreSQL database; do not use SQLite on an ephemeral hosting filesystem.

## Tests

    python -m pytest
    python -m compileall -q app tests

GitHub Actions runs compilation and the test suite on pushes and pull requests.

## Project documentation

See docs/ for the project charter, faculty-aligned SRS, architecture, graph algorithm, Z-notation starter specification, UML diagram sources, test strategy, threat model, semester plan and deployment guide.

## Known limitations

1. Seed data is fictional.
2. Exact indicator overlap does not prove ownership, intent or wrongdoing.
3. Analyst accounts are provisioned by the project owner; public registration creates reporter accounts only.
4. No government, bank, telecom, payment provider or law-enforcement integration exists.
5. No automated decision should accuse, penalise or block a person.
6. The hosted free-tier demonstration may sleep after inactivity and is not production SLA hosting.

## Licence

MIT for the student project code unless the faculty or institution specifies another arrangement. Third-party names and marks remain the property of their respective owners.
