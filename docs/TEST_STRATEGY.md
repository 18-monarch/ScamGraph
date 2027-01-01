# Test Strategy

## Test levels
- Unit: indicator normalisation, extraction, graph construction and BFS.
- API integration: registration, login, CSRF, reporter submission, role checks and analyst review.
- End-to-end: reporter submits reports; analyst views graph; analyst reviews report; audit reflects transition.
- Security regression: expired/invalid session, missing CSRF, cross-user access and invalid state transitions.
- Data safety: CSV formula injection escaping and parameterised database operations.

## Representative test cases
| ID | Scenario | Expected result |
|---|---|---|
| T01 | Health endpoint | 200 and status ok |
| T02 | CSRF token GET twice | Same token persists |
| T03 | POST without CSRF | 403 |
| T04 | Valid analyst login | 200 and session cookie |
| T05 | Wrong password | 401 |
| T06 | Reporter requests graph | 403 |
| T07 | Reporter reads another user's incident | 404 |
| T08 | Two incidents share exact URL | Related edge with evidence |
| T09 | Different canonical values | No related edge |
| T10 | Analyst reviews submitted report | Status updated and audit event written |
| T11 | Re-review already reviewed case | 409 |
| T12 | CSV formula-like text | Exported with leading apostrophe |

## Evaluation metrics
Precision/recall can be computed against manually labelled synthetic relationship pairs. Also report false-positive examples, missed links, extraction accuracy by indicator type, API response time on bounded datasets and permission-test results. Do not claim general fraud-detection accuracy from synthetic data.
