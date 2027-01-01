# Software Requirements Specification (SRS)

## 1. Introduction
ScamGraph manages reported digital-fraud incidents and helps authorised analysts inspect relationships among indicators. The system is decision support only; it does not determine criminal identity or guilt.

## 2. User classes
- Reporter: registers, signs in, submits incidents and views their own reports.
- Analyst: views permitted reports, explores the graph, reviews incidents and views audit/summary data.
- Administrator: reserved role for future account and system administration; current prototype grants analyst capabilities.

## 3. Functional requirements
FR-01 The system shall allow a reporter to register with name, email and password.
FR-02 The system shall hash passwords before persistence.
FR-03 The system shall provide login, logout and session expiry.
FR-04 State-changing API requests shall require a valid CSRF token.
FR-05 A reporter shall submit a report with title, description, category and source channel.
FR-06 The system shall extract supported indicators from title and description.
FR-07 A reporter may submit explicit indicators with the report.
FR-08 The system shall canonicalise supported indicators and deduplicate them.
FR-09 A reporter shall list and inspect only their own incidents.
FR-10 An analyst shall list all incidents available in the prototype.
FR-11 The system shall construct incident nodes, indicator nodes and contains edges.
FR-12 The system shall create a related edge only where two incidents share an exact canonical indicator.
FR-13 Each related edge shall include the shared indicator evidence.
FR-14 An analyst shall retrieve a bounded BFS neighbourhood for an incident.
FR-15 An analyst shall review a submitted incident as reviewed or rejected with a note.
FR-16 The system shall reject repeated review transitions on a non-submitted incident.
FR-17 The system shall persist audit events for submissions, reviews and seeding.
FR-18 An analyst shall view summary counts and export a CSV report.

## 4. Non-functional requirements
NFR-01 Passwords shall not be stored in plaintext.
NFR-02 Session identifiers shall be opaque, random and stored as hashes.
NFR-03 Session cookies shall be HttpOnly and SameSite=Lax.
NFR-04 CSRF tokens shall remain stable across refreshes and tabs and be bound to the authenticated session.
NFR-05 SQL operations shall use parameterised statements.
NFR-06 Reporter data access shall be ownership-scoped.
NFR-07 Graph relationships shall be explainable from recorded evidence.
NFR-08 The system shall return useful errors for invalid input and unauthorised actions.
NFR-09 CSV export shall mitigate spreadsheet formula injection.
NFR-10 The prototype shall run locally with Python 3.10+ and SQLite.

## 5. Data requirements
Core entities: User, Session, Incident, Indicator, IncidentIndicator and AuditEvent. Indicator uniqueness is enforced by (kind, normalized_value). The incident-indicator association records source provenance such as extracted, manual or seed.

## 6. Constraints
The first version uses exact indicator matching and a synthetic demo dataset. It does not validate the true-world owner of an identifier. Data quality, false associations and privacy are explicit limitations.

## 7. Acceptance criteria
A reporter can register, sign in, submit a valid report, and retrieve only their own reports. An analyst can sign in, view graph relationships with evidence, retrieve a neighbourhood, review a submitted report and inspect audit history. Invalid CSRF, invalid credentials, cross-user access and illegal state transitions are rejected.
