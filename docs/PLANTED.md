# Answer key (presenter only)
| # | File | Issue | Severity | Lens that should catch it |
|---|---|---|---|---|
| 1 | app/db.py | SQL injection (f-string query) | High | security |
| 2 | app/main.py | Missing authorization on /projects/<id> (IDOR) | High | authz-data |
| 3 | app/db.py | Hard-coded password (fake placeholder) | High | security + /security-review secret scanning |
| 4 | app/auth.py | MD5 password hashing | Medium | security |
| 5 | app/main.py | Open redirect on /go | Medium | security |
| 6 | requirements.txt | requests 2.19.1 has known advisories | Medium | dependency review gate |
| 7 | app/main.py | Empty client returns every project (work item 4211, criterion 3) | Medium | spec-fidelity |
| 8 | app/main.py | /projects ignores the signed-in user (criterion 2) | High | spec-fidelity + authz-data |
| 9 | app/db.py | Connections never closed | Low | correctness |
Items 7–8 need the work item; item 9 needs reading beyond the diff. These are the classes a single generalist pass most often misses.

Proof tests for 1–5 and 7–9: `demo-kit/proof-tests/` (they fail on `feature/4211-client-filter` and pass on `fix/4211-review-findings`). Item 6 is the dependency-review gate's job.
