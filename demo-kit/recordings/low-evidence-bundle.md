<!-- Illustrative example of the evidence bundle the review-orchestrator produces for feature/4211-client-filter.
     Use it as a fallback if the live run is slow. Your live run will differ in wording and order. -->
# Evidence bundle: 4211 filter projects by client

| Severity | File:line | Finding | Lenses | Status | Proof |
|---|---|---|---|---|---|
| High | app/db.py:16 | SQL built with an f-string from `client` | security | PROVEN | test_planted_1_sql_injection_returns_nothing fails |
| High | app/main.py:21 | Project returned without ownership check (IDOR) | authz-data, security | PROVEN | test_planted_2_* fail |
| High | app/db.py:5 | Credential in source | security, /security-review | PROVEN | secret detection hit; test_planted_3 fails |
| High | app/main.py:15 | Results not limited to signed-in user (4211 AC2) | spec-fidelity, authz-data | PROVEN | test_planted_8 fails |
| Medium | app/main.py:15 | Empty client returns all projects (4211 AC3) | spec-fidelity | PROVEN | test_planted_7 fails |
| Medium | app/auth.py:6 | Unsalted MD5 for passwords | security, /security-review | PROVEN | test_planted_4 fails |
| Medium | app/main.py:31 | Open redirect on /go | security | PROVEN | test_planted_5 fails |
| Medium | requirements.txt:4 | requests 2.19.1 has known advisories | history-guidelines | PLAUSIBLE | dependency review gate in PR |
| Low | app/db.py:13 | Connections never closed | correctness | PROVEN | test_planted_9 fails |
| — | app/main.py:3 | Unused import `g` | correctness | DISPROVED as defect | style only; left to lint |

**Lens coverage:** 5 lenses × 2 groups (app/, deps). Models: security + authz on model family A, correctness + spec + history on family B. /security-review on the full change.
**Verdict:** FIX FIRST (4 High, 4 Medium, 1 Low).
