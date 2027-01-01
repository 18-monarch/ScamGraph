# Threat Model and Responsible Use

## Assets
Incident descriptions, identifiers, reporter accounts, session cookies, review decisions, audit history and analyst access.

## Threats and mitigations
- Account compromise: PBKDF2 password hashing, opaque expiring sessions and role checks.
- CSRF: stable double-submit token checked against cookie and session hash.
- Cross-reporter disclosure: ownership-scoped incident queries.
- SQL injection: parameterised SQL.
- CSV formula injection: prefix potentially executable spreadsheet values.
- False association: exact-match edges with evidence, no identity attribution and human review.
- Sensitive-data leakage: synthetic-only demo data and clear warnings; production access governance is out of scope.
- Abuse and spam: production rate limiting, moderation and verification are future requirements.

## Data minimisation
Do not request passwords, OTPs, full card numbers, bank login details or unrelated personal information. Use only data necessary to describe the incident. Do not publish personal identifiers or investigation conclusions publicly.

## Ethical interpretation
A graph connection is not evidence that the same person controls two indicators. Identifiers can be shared, spoofed, reassigned or compromised. ScamGraph must not automatically accuse, penalise or block a person. Every analyst conclusion requires independent corroboration outside the graph.

## Scope limitations
The prototype does not connect to police, banks, UPI networks, telecom operators or government reporting systems. It is not an emergency response channel or a substitute for official reporting.
