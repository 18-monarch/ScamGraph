# Project Charter — ScamGraph

## Project title
ScamGraph: Explainable Graph-Based Digital Fraud Intelligence and Relationship Analysis System.

## Problem statement
Digital-fraud reports often contain overlapping indicators such as URLs, phone numbers, email addresses and payment handles. Reviewing each report independently can make repeated or connected patterns difficult to notice. A shared identifier can provide a useful investigative lead, but it does not prove that the same person controls the identifier or committed wrongdoing.

## Proposed solution
ScamGraph is an academic software prototype that records user-submitted incidents, extracts and canonicalises supported indicators, constructs an incident–indicator graph, discovers exact shared-indicator relationships and provides a role-restricted analyst review workflow with evidence and audit history.

## Objectives
1. Provide a structured incident submission and review workflow.
2. Extract and normalise a limited set of digital indicators.
3. Build an explainable graph from incident-to-indicator relationships.
4. Identify shared indicators and return supporting evidence.
5. Provide access control, audit history and exportable summaries.
6. Evaluate correctness using synthetic and manually labelled data.

## Scope
Included: reporter accounts, analyst role, incident CRUD, URL/email/UPI-like/phone indicators, exact-match graph analysis, bounded BFS, review, audit, analytics and CSV export.

Excluded: official database integration, identity attribution, criminal-guilt determination, automated blocking, payment tracing, telecom lookups, large-scale threat intelligence feeds and production case management.

## Stakeholders
Reporters, authorised analysts, project team, faculty evaluator and future institutional reviewers.

## Success criteria
- Four functional modules operate end-to-end.
- Shared-indicator edges include exact evidence.
- Reporter accounts cannot view other reporters' cases or analyst tools.
- Analyst decisions and audit events are persisted.
- Automated tests cover key access, graph and workflow rules.
- Demonstration data is synthetic and clearly labelled.

## Assumptions and constraints
The project is a semester prototype maintained by four students. Data access is limited to synthetic, public, licensed or explicitly consented sources. No external institutional integration is assumed.

## Key risks
False association, sensitive personal data exposure, inaccurate extraction, duplicate reports, insufficient data diversity and overclaiming detection capability. Mitigations are documented in the threat model.
