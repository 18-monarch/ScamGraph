# Architecture

## Overview
ScamGraph uses a layered monolithic architecture for semester-scale maintainability.

- Presentation: HTML, CSS and vanilla JavaScript single-page workspace.
- API: FastAPI endpoints, request validation and role dependencies.
- Domain services: indicator normalisation, graph construction, BFS and workflow transitions.
- Persistence: SQLite schema with foreign keys and indexes.
- Security: PBKDF2 password hashing, opaque sessions, CSRF verification and role checks.

## Request flow
Browser -> FastAPI route -> authentication/CSRF guard -> schema validation -> domain operation -> SQLite transaction -> response.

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
Local demo: one Python process, SQLite file and static assets. Productionisation would require managed database, HTTPS, secrets management, rate limits, stronger audit retention and institutional access governance. Those are not claimed as implemented.
