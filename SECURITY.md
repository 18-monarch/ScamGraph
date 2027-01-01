# Security Policy

## Scope
This repository is an academic prototype. Do not submit real victim records or sensitive identifiers as issues.

## Reporting
For a suspected vulnerability in the student project, contact the repository owner privately rather than publishing exploit details in a public issue. Include the affected version, reproduction steps and potential impact. Do not test against systems you do not own or have permission to test.

## Safe testing
Use only local environments, synthetic data and authorised targets. Never submit passwords, OTPs, full payment credentials or unnecessary personal data.

## Limitations
The academic demo does not provide production-grade identity proofing, login rate limiting, high-availability guarantees, independently verified backup/restore, a formal security assessment or institutional investigation governance. Deployment secrets are stored in host-managed environment variables; database persistence is provided by Neon PostgreSQL.
