# Software Requirements Specification (SRS)
## ScamGraph — Explainable Graph-Based Digital Fraud Intelligence and Relationship Analysis System

**Version:** 1.1.0  
**Status:** Faculty review draft  
**Prepared by:** ScamGraph Student Team (4 members)  
**Programme:** B.Tech Computer Science & Engineering, Semester VI  
**Institution:** Department of CSE, Nirma University  
**Date:** 1 January 2027

> **Responsible-use statement:** ScamGraph discovers possible relationships between user-submitted incident reports through exact shared indicators. A graph connection is an investigative lead, not proof of identity, coordination, fraud or criminal guilt. The academic prototype does not connect to official cybercrime, bank, telecom, payment or law-enforcement databases.

## Revision history

| Version | Date | Description |
|---|---|---|
| 1.0.0 | 1 Jan 2027 | Initial project SRS |
| 1.1.0 | 1 Jan 2027 | Restructured to the faculty IEEE SRS template; added testable requirements, user classes, interfaces, NFRs, safety and deployment constraints |

## Contents

1. Introduction  
2. Overall Description  
3. External Interface Requirements  
4. System Features  
5. Other Nonfunctional Requirements  
6. Other Requirements  
Appendix A: Glossary  
Appendix B: Analysis Models  
Appendix C: To Be Determined List

---

# 1. Introduction

## 1.1 Purpose

This SRS defines the functional, interface, data, security, safety and quality requirements for ScamGraph. It is the requirements baseline for the four-person development team, faculty evaluators, testers and demonstration users. Requirements are uniquely identified and written to be verifiable.

## 1.2 Scope

ScamGraph is a browser-based digital-fraud incident relationship analysis system. Reporters submit suspicious-activity incidents. The system extracts supported indicators, normalises and deduplicates them, and creates an incident-indicator graph. Authorised analysts explore exact shared-indicator relationships, inspect supporting evidence, record review decisions and access audit and summary reports.

**Included in the MVP**
- reporter account registration, login and logout;
- incident submission, listing and detail viewing;
- extraction and normalisation of URLs, email addresses, UPI-like handles and phone numbers;
- duplicate-indicator prevention;
- incident and indicator graph construction;
- exact shared-indicator relationship discovery and evidence display;
- bounded breadth-first search (BFS);
- analyst review as Reviewed or Rejected;
- summary counts, audit history and CSV export.

**Excluded**
- criminal identity attribution or guilt determination;
- official government, law-enforcement, bank, telecom or payment-network integration;
- automated blocking, public accusation or public blacklists;
- payment tracing or live transaction monitoring;
- production-grade investigation case management;
- fuzzy matching or ML-based guilt/risk scoring.

## 1.3 Overview

A reporter registers, signs in and submits a report containing a title, description, category and source channel. ScamGraph extracts and canonicalises supported indicators and stores them with the incident. An analyst reviews the incident register and relationship graph. Two incidents are connected only when they share an exact typed canonical indicator. The graph edge contains the matching evidence. The analyst may record a review decision and note; the system records an audit event.

## 1.4 References

1. Faculty-provided IEEE Software Requirements Specification Template (Wiegers-style SRS structure).
2. Faculty-provided Online Shipping Management System — Software Requirements Specification (example of role-wise functional requirement detail).
3. ScamGraph repository: https://github.com/18-monarch/ScamGraph
4. Python: https://docs.python.org/3/
5. FastAPI: https://fastapi.tiangolo.com/
6. PostgreSQL: https://www.postgresql.org/docs/

---

# 2. Overall Description

## 2.1 Product Perspective

ScamGraph is a new, self-contained web application. The browser frontend communicates with a Python FastAPI application. The application persists users, sessions, incidents, indicators, indicator associations and audit events in a relational database. It constructs the graph from those stored relationships; a separate graph database is not required for the MVP.

Logical components:
1. Presentation layer — HTML, CSS and JavaScript.
2. API layer — FastAPI routes, schema validation and role checks.
3. Identity and incident services — registration, sessions, report submission and review.
4. Indicator service — extraction, validation, canonicalisation and deduplication.
5. Graph service — bipartite graph construction, related-incident edges and BFS.
6. Persistence layer — SQLite locally and PostgreSQL in hosted deployment.
7. Audit/reporting service — analytics, action history and CSV export.

## 2.2 Document Conventions

- Shall/must/will: mandatory requirement.
- Should: recommended requirement.
- May: optional capability.
- Functional identifiers: SG-FR-AREA-NN.
- Nonfunctional identifiers: SG-NFR-AREA-NN.
- Priority: High, Medium or Low.
- Acceptance condition: observable evidence that a requirement is met.
- Timestamps: UTC, ISO-8601.
- Canonical indicator key: indicator type plus normalised value.

## 2.3 Intended Audience and Reading Suggestions

| Audience | Main sections |
|---|---|
| Faculty evaluator | 1, 2, 4, 5 and appendices |
| Project manager | 2, 4 and 6 |
| Frontend developer | 3 and 4 |
| Backend/database developer | 3, 4 and 6 |
| Graph/algorithm developer | 4.4 and Appendix B |
| Tester | Requirements and acceptance conditions in 4 and 5 |
| Reporter/analyst | 2.5, 2.6 and 3.1 |

## 2.4 Product Scope and Objectives

The main benefit is to help an authorised analyst notice repeated indicators across separate reports without manually comparing every report. The academic objectives are to apply graph theory and algorithms to a real-world problem, build a database-backed role-aware application, demonstrate explainable analysis, and complete requirements, design, implementation and testing artefacts.

## 2.5 Product Functions

The product supports reporter registration and authentication, incident submission and viewing, indicator extraction and normalisation, graph construction and relationship discovery, bounded BFS, analyst review, audit history, summary analytics and CSV export.

## 2.6 User Classes and Characteristics

**Reporter:** A member of the public or test user with basic browser skills. Can register, sign in, submit an incident and view only their own reports.

**Analyst:** An authorised investigator/test analyst. Can view reports, inspect indicators, explore the graph, review incidents, view audit events and export summaries. Analyst accounts are provisioned through a controlled setup process; public registration creates Reporter accounts only.

**Administrator/System Operator:** Responsible for deployment configuration and analyst provisioning in the current MVP. A separate self-service administration console and organisation management are outside this release. The database supports an admin role, which inherits analyst-authorised endpoints.

## 2.7 Operating Environment

Client: current Chrome, Edge, Firefox or Safari with JavaScript enabled; desktop or mobile browser; internet connection. Minimum responsive width target: 360 CSS pixels.

Server: Python 3.10+, FastAPI, Pydantic 2, Uvicorn, SQLite for local development, PostgreSQL via Psycopg 3 for hosted deployment. Hosted demonstration target: Vercel FastAPI runtime in Singapore (sin1) and Neon PostgreSQL in AWS ap-southeast-1.

## 2.8 Design and Implementation Constraints

- Four major functional modules shall remain identifiable.
- Graph relationships use exact canonical matching in the MVP.
- Reporter access is enforced on the server and scoped to ownership.
- Analyst-only routes require server-side role checks.
- Demonstration records must be synthetic.
- Passwords, OTPs, full payment credentials and unrelated personal data must not be collected.
- Local development uses SQLite; hosted deployment uses persistent PostgreSQL.
- Database credentials must be environment variables and must never be committed.
- Hosted deployment uses HTTPS and Secure cookies.
- Free hosting is suitable for academic demonstration only and is not an uptime guarantee.

## 2.9 User Documentation

Deliverables include the repository README, Windows and macOS/Linux run instructions, analyst/reporter demonstration guidance, FastAPI API docs at /docs, SRS, architecture, graph algorithm, threat model, test strategy, diagrams and deployment guide.

## 2.10 Assumptions and Dependencies

Reports are supplied as text. Extraction may miss obfuscated or image-only indicators. Exact matching is explainable but may yield false associations. Analysts must corroborate evidence independently. A connected Vercel account and a dedicated Neon database are assumed for deployment. Serverless runtimes and free-tier database compute may have cold starts or quota limits. No government or financial institution integration is assumed.

---

# 3. External Interface Requirements

## 3.1 User Interfaces

**Authentication:** Sign-in collects email and password. Reporter registration collects name, email and password. Password fields use password mode. Error messages do not disclose internal account details.

**Reporter workspace:** Provides an incident form with title, description, category and source channel. Lists and details are limited to the reporter's own incidents.

**Analyst workspace:** Displays incident counts, incident register, graph explorer, report details, review controls, audit history and CSV export.

**Graph view:** Incident and indicator nodes are visually distinct. Contains edges and related-incident edges are visually distinct. A notice states that connections require human review and do not prove wrongdoing. Selecting an incident opens its detail view.

**General behaviour:** Responsive layout, visible status, field validation, loading/error feedback and keyboard access for primary actions.

## 3.2 Hardware Interfaces

No specialised hardware is required. The client is a standard computer or mobile device with a browser. The server uses virtual compute resources and a managed database. Sensors, cameras, GPS, SIM hardware, payment terminals and external hardware are outside scope.

## 3.3 Software Interfaces

| Interface | Technology | Purpose |
|---|---|---|
| Browser–API | HTTPS, JSON | Authentication, reports, review, graph and reporting |
| API–database | Psycopg 3 / SQLite driver | Persistent data access |
| Frontend | HTML, CSS, JavaScript | Browser workspace |
| API schema | FastAPI OpenAPI | API contract and interactive documentation |
| Hosting | Vercel | Build, serverless runtime, deployment and logs |
| Hosted database | Neon PostgreSQL | Persistent hosted records |

No third-party fraud feed, payment processor, SMS service or email delivery service is required for the MVP.

## 3.4 Communications Interfaces

- Hosted browser/API communication uses HTTPS.
- JSON is used for API requests and responses, except CSV export.
- State-changing browser requests send the CSRF token in the X-CSRF-Token header.
- Session cookies use HttpOnly, SameSite=Lax and Secure in hosted HTTPS deployment.
- PostgreSQL connections use TLS settings supplied by the managed connection string.
- The browser never connects directly to the database.

---

# 4. System Features

Each feature below includes its priority, stimulus/response sequence and verifiable functional requirements, following the faculty template.

## 4.1 User and Session Management

**Description and priority:** High. Supports reporter registration and secure access. Analyst access is provisioned separately.

**Stimulus/response:** Visitor opens sign-in -> browser obtains CSRF token -> user submits credentials -> API validates them -> server creates session -> browser receives HttpOnly session cookie -> user enters role-appropriate workspace. Logout invalidates the server-side session.

| ID | Functional requirement | Priority | Acceptance condition |
|---|---|---|---|
| SG-FR-AUTH-01 | System shall allow reporter registration with name, valid email and password of at least 10 characters. | High | Valid registration creates one Reporter account. |
| SG-FR-AUTH-02 | System shall reject an already registered email. | High | Duplicate registration returns conflict; no second row is created. |
| SG-FR-AUTH-03 | System shall store a salted PBKDF2-SHA256 password hash, not plaintext. | High | Database inspection confirms a hash format. |
| SG-FR-AUTH-04 | System shall authenticate using email and password. | High | Correct credentials create a session; wrong credentials fail. |
| SG-FR-AUTH-05 | System shall create an opaque random session ID and store only its hash. | High | Session table has no raw browser token. |
| SG-FR-AUTH-06 | System shall enforce configured session expiry. | High | Expired sessions cannot access protected APIs. |
| SG-FR-AUTH-07 | Logout shall invalidate the current session and clear its cookie. | High | The previous session cannot access /api/auth/me. |
| SG-FR-AUTH-08 | State-changing browser API requests shall require a valid CSRF token. | High | Missing or mismatched token returns 403. |
| SG-FR-AUTH-09 | CSRF token shall remain stable across refreshes and tabs until expiry/replacement. | High | Repeated CSRF GETs return the same active token. |
| SG-FR-AUTH-10 | Public registration shall create Reporter accounts only. | High | User input cannot select Analyst/Admin role. |
| SG-FR-AUTH-11 | Authenticated user endpoint shall return only public profile fields. | Medium | Response contains id, name, email and role only. |

## 4.2 Incident Management

**Description and priority:** High. Supports structured report intake and ownership-scoped access.

**Stimulus/response:** Reporter signs in -> opens report form -> submits title, description, category and source -> system validates and extracts indicators -> stores incident and associations -> confirms submission -> report appears in the reporter's list.

| ID | Functional requirement | Priority | Acceptance condition |
|---|---|---|---|
| SG-FR-INC-01 | Authenticated Reporter shall submit a report with title, description, category and source channel. | High | Valid request creates an incident linked to the Reporter. |
| SG-FR-INC-02 | Title shall be 5–140 characters and description 10–5,000 characters. | High | Out-of-range input is rejected. |
| SG-FR-INC-03 | Each incident shall receive a unique identifier. | High | Two submissions receive different IDs. |
| SG-FR-INC-04 | New incidents shall start in Submitted state. | High | Persisted status equals submitted. |
| SG-FR-INC-05 | Creation timestamps shall be stored in UTC. | High | API and database contain a UTC timestamp. |
| SG-FR-INC-06 | Reporter list shall return only that Reporter's incidents. | High | Reporter A cannot list Reporter B's report. |
| SG-FR-INC-07 | Reporter detail access shall be limited to owned incidents. | High | Another user's incident returns 404. |
| SG-FR-INC-08 | Analyst shall be able to list incidents available for review. | High | Analyst can view reports from multiple Reporters. |
| SG-FR-INC-09 | Analyst detail view shall include indicators and review state. | High | Response includes incident and associations. |
| SG-FR-INC-10 | Report with no valid supported indicator shall be rejected. | High | Validation error occurs and no incident is stored. |
| SG-FR-INC-11 | Incident creation shall write an audit event. | High | Audit event references incident and actor. |

## 4.3 Entity Extraction and Normalisation

**Description and priority:** High. Converts supported strings into consistent canonical values.

**Stimulus/response:** System receives report text -> scans supported patterns -> validates and normalises candidates -> deduplicates within report -> stores indicator once -> associates it with the incident and records source provenance.

| ID | Functional requirement | Priority | Acceptance condition |
|---|---|---|---|
| SG-FR-ENT-01 | System shall support URL, email, UPI-like, phone and generic handle indicator types. | High | Supported values are accepted; unsupported types are rejected. |
| SG-FR-ENT-02 | System shall extract supported URLs from title and description. | High | Test URL appears in indicator list. |
| SG-FR-ENT-03 | System shall extract supported email and phone indicators. | High | Valid test email and phone are extracted with correct type. |
| SG-FR-ENT-04 | System shall canonicalise supported values before comparison. | High | Defined equivalent forms resolve to the same canonical value. |
| SG-FR-ENT-05 | Malformed explicit indicator values shall be rejected. | High | Invalid values are not stored. |
| SG-FR-ENT-06 | Indicators shall be unique by type and canonical value. | High | Duplicate typed value has one indicator row. |
| SG-FR-ENT-07 | Every distinct valid indicator shall be linked to its incident. | High | Every extracted valid indicator has an association. |
| SG-FR-ENT-08 | Association source shall be recorded as extracted, manual or seed. | Medium | Source field is persisted. |
| SG-FR-ENT-09 | Extraction shall not claim that an indicator is malicious or verified. | High | UI and docs describe it as reported/suspicious, not proven. |

## 4.4 Graph Intelligence and Relationship Discovery

**Description and priority:** High. Builds a bipartite graph and finds relationships supported by exact shared indicators.

**Stimulus/response:** Analyst opens graph -> API reads incidents and associations -> graph engine creates incident and indicator nodes -> creates contains edges -> enumerates incident pairs per indicator -> aggregates shared evidence -> returns graph and interpretation notice -> analyst may request bounded BFS neighbourhood.

| ID | Functional requirement | Priority | Acceptance condition |
|---|---|---|---|
| SG-FR-GRAPH-01 | Every included incident shall be represented as an incident node. | High | Every incident appears as a node. |
| SG-FR-GRAPH-02 | Every unique canonical indicator shall be represented as an indicator node. | High | Same typed canonical indicator maps to one node. |
| SG-FR-GRAPH-03 | System shall create a contains edge for each incident-indicator association. | High | Every association appears as an edge. |
| SG-FR-GRAPH-04 | Related edge shall exist only when incidents share at least one exact typed canonical indicator. | High | Pair without exact shared value has no related edge. |
| SG-FR-GRAPH-05 | Each related edge shall include shared indicator evidence. | High | Evidence list matches stored associations. |
| SG-FR-GRAPH-06 | Analyst graph request shall support a minimum shared-indicator threshold from 1 to 10. | Medium | Pairs below threshold are omitted. |
| SG-FR-GRAPH-07 | System shall support bounded BFS over related-incident edges. | High | Returned incidents are within requested depth. |
| SG-FR-GRAPH-08 | Graph record count and BFS depth shall be capped. | High | Graph capped at 500 incidents; BFS depth capped at 4. |
| SG-FR-GRAPH-09 | Graph response shall state that relationships are leads for review, not proof. | High | Response includes interpretation notice. |
| SG-FR-GRAPH-10 | MVP shall not infer identity links from shared public IP, device, public network, recycled number or fuzzy similarity. | High | Such non-supported similarities do not create related edges. |

## 4.5 Investigation, Review and Reporting

**Description and priority:** High. Provides accountable human review and summary outputs.

**Stimulus/response:** Analyst opens Submitted incident -> inspects report and graph context -> enters optional note -> chooses Reviewed or Rejected -> API checks role and state -> persists decision, reviewer and timestamp -> audit event is written -> analyst may view analytics/audit or export CSV.

| ID | Functional requirement | Priority | Acceptance condition |
|---|---|---|---|
| SG-FR-INV-01 | Only Analyst/Admin shall access global graph endpoint. | High | Reporter request returns 403. |
| SG-FR-INV-02 | Only Analyst/Admin shall review incidents. | High | Reporter review request returns 403. |
| SG-FR-INV-03 | Analyst shall mark a Submitted incident Reviewed. | High | Status, reviewer and time persist. |
| SG-FR-INV-04 | Analyst shall mark a Submitted incident Rejected. | High | Status, reviewer and time persist. |
| SG-FR-INV-05 | Re-review of non-Submitted incident shall be rejected. | High | Re-review returns conflict. |
| SG-FR-INV-06 | Review note shall be stored with decision. | Medium | Detail view returns note. |
| SG-FR-INV-07 | Each review shall create an audit event. | High | Audit includes actor, incident, action and time. |
| SG-FR-INV-08 | Analyst shall view aggregate incident, status and indicator counts. | Medium | Summary reflects persisted records. |
| SG-FR-INV-09 | Analyst shall retrieve recent audit events. | Medium | Events are returned newest first. |
| SG-FR-INV-10 | Analyst shall export incident summary as CSV. | Medium | CSV contains defined columns. |
| SG-FR-INV-11 | CSV export shall mitigate spreadsheet formula injection. | High | Formula-like values are exported with protective prefix. |
| SG-FR-INV-12 | UI shall label graph relationships as potential, not confirmed fraud. | High | Notice remains visible in graph workspace. |

---

# 5. Other Nonfunctional Requirements

## 5.1 Performance Requirements

These are MVP targets to be measured on the agreed demonstration environment, not claims of measured production performance.

| ID | Requirement | Target |
|---|---|---|
| SG-NFR-PERF-01 | Health endpoint latency | 95% within 1 second after service is awake over 100 requests. |
| SG-NFR-PERF-02 | Incident list latency | 95% within 2 seconds for up to 250 incidents. |
| SG-NFR-PERF-03 | Graph generation latency | 95% within 3 seconds for up to 250 incidents and 1,000 associations. |
| SG-NFR-PERF-04 | Graph record cap | Maximum 500 incidents per request. |
| SG-NFR-PERF-05 | BFS depth cap | Maximum depth 4. |
| SG-NFR-PERF-06 | Password verification | Use configured PBKDF2-SHA256 work factor; measure login latency on selected host. |

## 5.2 Safety Requirements

- SG-NFR-SAFE-01: System shall not label a user or identifier owner as criminal based on graph connections.
- SG-NFR-SAFE-02: System shall display supporting evidence for every related-incident edge.
- SG-NFR-SAFE-03: Human analyst review shall be required for incident state changes.
- SG-NFR-SAFE-04: System shall not automatically block an account, payment, phone, website or person.
- SG-NFR-SAFE-05: Demo data shall be fictional and use reserved example domains.
- SG-NFR-SAFE-06: User guidance shall prohibit passwords, OTPs, full card numbers and bank credentials.

## 5.3 Security Requirements

- SG-NFR-SEC-01: Store passwords only as salted PBKDF2-SHA256 hashes.
- SG-NFR-SEC-02: Use opaque random sessions; store only token hashes.
- SG-NFR-SEC-03: Hosted cookies shall use HttpOnly, Secure and SameSite=Lax.
- SG-NFR-SEC-04: State-changing browser requests shall require valid CSRF tokens.
- SG-NFR-SEC-05: Authenticated mutations shall bind CSRF token to server-side session.
- SG-NFR-SEC-06: Reporter queries shall be ownership-scoped.
- SG-NFR-SEC-07: Analyst routes shall check role on the server.
- SG-NFR-SEC-08: SQL shall use parameterised statements.
- SG-NFR-SEC-09: Database credentials shall remain in host environment variables and outside Git.
- SG-NFR-SEC-10: Hosted app and database communication shall use TLS.
- SG-NFR-SEC-11: Repository and seeded demo dataset shall not contain real victim data.
- SG-NFR-SEC-12: API responses shall not expose password hashes, session tokens or CSRF hashes.

## 5.4 Software Quality Attributes

| Attribute | Requirement |
|---|---|
| Correctness | Relationships shall be reproducible from exact persisted associations. |
| Explainability | Every relationship shall include matching indicator evidence. |
| Reliability | Valid report and indicator associations shall persist before success response. |
| Security | Authentication, CSRF and role checks shall protect mutations. |
| Maintainability | Database, indicator, graph, security, schema and API modules remain separated. |
| Portability | Same code shall support local SQLite and hosted PostgreSQL. |
| Usability | Report submission and analyst review shall work in a modern browser. |
| Testability | Every High-priority requirement maps to at least one test. |
| Scalability | API limits prevent unbounded graph requests; no national-scale claim is made. |

## 5.5 Business Rules

1. Public registration always creates Reporter role.
2. Analyst accounts use controlled provisioning.
3. Reporter sees only own incidents.
4. Analyst/Admin can view incident register and graph.
5. Only Submitted incidents can be reviewed.
6. Review decisions are Reviewed or Rejected.
7. Review decisions record actor and timestamp.
8. Related edges require exact typed canonical indicator equality.
9. Graph relation is not proof of common perpetrator or source.
10. Shared indicators require context and independent corroboration.

---

# 6. Other Requirements

## 6.1 Database Requirements

The database shall persist users, sessions, incidents, indicators, associations and audit events. It shall enforce unique email addresses and unique canonical indicators by type and value. Foreign keys shall maintain referential integrity. Local development uses SQLite; hosted deployment uses PostgreSQL.

Local development can create the schema on application startup. The hosted database schema is provisioned separately, and the Vercel runtime uses a restricted DML role. A versioned migration framework is a recommended future improvement before operational use.

## 6.2 Deployment and Operations Requirements

- Deploy from the GitHub main branch.
- Expose /api/health for host health checking.
- Provide PostgreSQL connection string through a secret environment variable.
- Enable secure cookies in hosted HTTPS deployment.
- Use unique hosted analyst credentials; do not use default local demo credentials publicly.
- Verify build, service health, DB connectivity, login, report creation, graph, review and CSV export after deployment.
- The Vercel and Neon free-tier demonstration is subject to provider quotas, cold starts and platform limits; it is not an availability commitment.

## 6.3 Legal, Privacy and Data Governance

Collect only information needed to describe a reported incident. Do not request passwords, OTPs, full payment credentials or unrelated personal details. Demo data must be synthetic. Real personal data requires documented lawful basis, authorisation, access controls and institutional approval. Do not scrape or redistribute official reporting-portal data. Do not imply government or financial-institution endorsement.

## 6.4 Future Enhancements (outside current MVP)

- analyst account and organisation management;
- user profile editing and account recovery;
- notifications and case assignment;
- similarity detection beyond exact matching;
- source reliability and evidence provenance scoring;
- temporal analytics and community detection;
- licensed threat-intelligence feeds;
- data retention/deletion workflows;
- versioned migrations and automated backup/restore;
- independent security assessment and load testing.

---

# Appendix A. Glossary

| Term | Definition |
|---|---|
| Incident | User-submitted report of suspicious digital activity. |
| Indicator | URL, email, UPI-like handle, phone or supported identifier in a report. |
| Canonical value | Normalised indicator value used for comparison. |
| Entity extraction | Identification of supported indicators within text. |
| Bipartite graph | Graph with two distinct node types: incidents and indicators. |
| Node | Graph vertex representing an incident or indicator. |
| Edge | Relationship between graph nodes. |
| Contains edge | Association between incident and its indicator. |
| Related edge | Incident pair with one or more exact shared indicators. |
| BFS | Breadth-first search; graph traversal level by level. |
| CSRF | Cross-Site Request Forgery. |
| Session | Server-side state representing an authenticated user. |
| Reporter | User who submits incident reports. |
| Analyst | Authorised user who investigates reported relationships. |
| Audit event | Persisted record of an important system/user action. |
| Synthetic data | Artificial data made for test or demonstration, not collected from victims. |

# Appendix B. Analysis Models

## B.1 Top-level data flow

Reporter -> Incident Intake -> Entity Extraction and Normalisation -> Relational Database -> Graph Construction -> Analyst Investigation -> Review and Audit.

## B.2 Graph definition

Let I be the set of incidents, E the set of canonical indicators, and A the incident-indicator association relation. Incident i is related to incident j if and only if there exists an indicator e such that (i,e) belongs to A and (j,e) belongs to A. The evidence set contains all such shared indicators.

The MVP uses exact canonical equality. Similarity, identity attribution and probabilistic guilt scoring are excluded.

## B.3 Incident state model

Submitted -> Reviewed  
Submitted -> Rejected

No transition from Reviewed or Rejected back to Submitted is supported in the MVP.

## B.4 Related repository diagrams

- docs/diagrams/use-case.mmd
- docs/diagrams/activity-report.mmd
- docs/diagrams/class.mmd
- docs/diagrams/sequence-review.mmd
- docs/diagrams/state-incident.mmd

# Appendix C. To Be Determined List

| ID | Item | Owner | Closure |
|---|---|---|---|
| TBD-01 | Confirm four team members' names and responsibility allocation. | Project team | Before final SRS submission |
| TBD-02 | Confirm faculty-specific cover-page and submission formatting. | Project team | Before final SRS submission |
| TBD-03 | Confirm any required Z notation syntax/tool and additional diagrams. | Project team | Before formal specification evaluation |
| TBD-04 | Confirm measured performance thresholds after deployment load testing. | QA member | Before final demonstration report |

No TBD item changes the core MVP scope defined in this SRS.
