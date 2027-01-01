# Architecture

## Overview
ScamGraph uses a layered monolithic architecture for semester-scale maintainability.

- Presentation: HTML, CSS and vanilla JavaScript single-page workspace.
- API: FastAPI endpoints, request validation and role dependencies.
- Domain services: indicator normalisation, graph construction, BFS and workflow transitions.
- Persistence: SQLite for local development and PostgreSQL via Psycopg for the hosted service.
- Security: PBKDF2 password hashing, opaque sessions, CSRF verification and role checks.

## Request flow
Browser -> Vercel FastAPI runtime -> authentication/CSRF guard -> Pydantic validation -> domain logic -> SQLite (local) or Neon PostgreSQL (hosted) -> response.

## Core data model
- User 1..N Session
- User 1..N Incident (reporter)
- User 1..N Incident (analyst reviewer, optional)
- Incident N..M Indicator through IncidentIndicator
- User 1..N AuditEvent
- Incident 1..N AuditEvent

## Graph representation
The stored relational model is projected into a bipartite graph:
- Incident node: i:<incident-id>
- Indicator node: e:<type>:<canonical-value>
- Contains edge: incident -> indicator
- Related edge: incident -> incident with evidence list

## Security boundaries
Reporters are restricted to owned incident rows. Analyst-only routes use a role dependency. All state-changing API calls pass CSRF middleware. Session cookies are HttpOnly. The CSRF cookie is readable by the browser so it can be copied into a request header; server-side session binding is checked for authenticated mutations.

## Deployment shape
Local demo: one Python process, SQLite file and static assets. Hosted academic demo: Vercel FastAPI runtime, Neon PostgreSQL, HTTPS, Secure session cookies and host-managed environment secrets. Remaining operational limitations include rate limiting, stronger audit retention, tested backup/restore, independent security review and institutional access governance.
