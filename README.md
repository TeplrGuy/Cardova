---
title: HRS review factory demo
description: Code review factory demonstration and setup.
---

## HRS review factory demo

A small Flask service with nine issues planted on scenario branches, plus a review factory at three autonomy
levels: **low** (gates and context, developer drives), **medium** (agents triage, implement, review and
repair; a person merges) and **high** (agents also create issues and repair findings; merge on policy).

> The scenario branches contain intentionally planted security defects. Keep them isolated and use
> synthetic data. The deployment candidate requires Microsoft Entra ID and separate deployment review.

The candidate's project endpoints require a Microsoft Entra v2 access token with the
`access_as_user` delegated scope. Set `ENTRA_TENANT_ID` and `ENTRA_CLIENT_ID` to the tenant and API
application IDs. Project `owner_id` values must contain the owner's Entra object ID. Configure
`HRS_DB_PATH` for the database. The production entry point creates the schema but does not seed data.
Run `python -m app` to start the Waitress server, which listens on `PORT` (default `8000`) and
`APP_HOST` (default `127.0.0.1`). Azure hosting must set `APP_HOST=0.0.0.0` to accept routed traffic.

The local test-integrity check fails when tests or assertions are removed or new skips are added.
In GitHub Actions, those changes require a human approval on the `test-integrity-review` environment
for that workflow run. Repository administrators must configure at least one required reviewer for
the environment; the review job fails if this protection is absent. Inspection errors fail the scan
instead of requesting approval. Enforce the workflow from a trusted source before relying on it as
a tamper-resistant policy.

The repair guard checks both old and new paths, rejects test-file deletion or renaming, and sends
binary changes, combined diffs, unsupported patch paths, and ambiguous hunk lines to a person.
Lines in a hunk that start with `--- ` or `+++ ` are rejected because they resemble patch headers.
The guard is not a tamper-resistant policy when run from untrusted pull request code.

The local Bash pre-push gate stops if pytest or the test-integrity check fails. Setting
`GATE_HEADLESS=1` requires the headless review runner; a missing runner fails rather than falling
back to manual instructions. The runner does not itself verify full review coverage.

## Start here
```bash
python -m venv .venv && . .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
bash scripts/setup-demo.sh                          # Windows: scripts/setup-demo.ps1
python scripts/demo.py low                          # or medium / high; --only N runs one act
```
Publish to Azure DevOps (contoso-uni/Cardova) and GitHub (TeplrGuy/Cardova): `python scripts/publish.py` — see `docs/PUBLISH.md`.
Run of show for each level: `docs/demos/` (README, DEMO-LOW, DEMO-MEDIUM, DEMO-HIGH).

## Local performance smoke test

Use a separate virtual environment for Locust because its dependencies conflict with the application's
pinned dependencies. Start the application in one terminal. In another terminal, run:

```powershell
python -m venv .performance-venv
.\.performance-venv\Scripts\python.exe -m pip install -r performance\requirements.txt
.\.performance-venv\Scripts\python.exe -m locust -f performance\locustfile.py HealthUser --headless --host http://127.0.0.1:8000 --users 3 --spawn-rate 3 --run-time 30s --only-summary
```

For an authenticated standalone run, set `LOCUST_ACCESS_TOKEN`, `LOCUST_PROJECT_CLIENT`, and a positive
`LOCUST_PROJECT_ID` in the process environment, then replace `HealthUser` with `ProjectUser`.
Use an authorized test identity and an owned record; never put the token in source code or command history.
Authenticated requests require HTTPS except on loopback. Only target systems you are authorized to test.

The standalone test fails if no requests are recorded, the aggregate approximate p95 is 500 ms or higher,
or the error rate is 1% or higher. These are illustrative smoke-test thresholds, not production SLOs.
The GitHub job exercises only `/health` locally; representative capacity testing requires a production-like
QA environment and realistic data and workload.

The GitHub DAST job runs ZAP passive scans against `/health`, the public API routes, and authenticated
project routes. The authenticated scan uses an isolated, loopback-only fixture with synthetic identities
and data. It does not scan deployed environments. The scans treat the cache rule as informational
because `no-store` is intentional and covered by tests.

## Layout
| Path | Purpose |
|---|---|
| `app/`, `tests/` | The service on `feature/4211-client-filter` (planted issues; answer key in `docs/PLANTED.md`) |
| `docs/factory-policy.toml` | **The dimmer** and every rule: scope, owned paths, triage, repairs, merge |
| `.github/copilot-instructions.md`, `instructions/`, `agents/`, `skills/` | Review standard, review-orchestrator agent, five lens skills and review-verify |
| `.vscode/settings.json` | Low-autonomy sandbox: terminal auto-approve allow/deny list, `/security-review` secret detection |
| `scripts/triage_check.py` · `repair_guard.py` · `merge_policy.py` | Deterministic policy checks used locally, in Azure Pipelines and in GitHub Actions |
| `scripts/dim.py` | Move the dimmer and record why; prints the platform switches to flip |
| `scripts/review-gate.*`, `review-local.sh` | Pre-push gate; headless Copilot CLI review with a tool sandbox |
| `scripts/test_integrity.py`, `escape_rate.py`, `pr_snapshot.py` | Test integrity gate, escape rate by lens, live GitHub PR snapshot for the merge policy |
| `scripts/demo.py`, `setup-demo.*`, `reset-demo.*`, `github-bootstrap.sh` | Guided demo runner, repo setup and reset, GitHub sandbox bootstrap |
| `.github/workflows/*.yml` | `gates`, `issue-triage`, `merge-policy`, `dim-back-up`, `copilot-setup-steps` |
| `.github/workflows/*.md` | GitHub Agentic Workflows: `triage-assist`, `review-harness`, `repair`, `address-review`, `issue-from-signals` (compile with `gh aw compile`) |
| `.github/CODEOWNERS`, `.github/ISSUE_TEMPLATE/bug-fix.yml` | Owned paths; the issue form agents can work from |
| `platforms/github/` | Rulesets for medium and high, and what to enable per level |
| `platforms/azure-devops/` | `gates.yml`, `pr-review-harness.yml`, `merge-policy.yml` and branch policies per level |
| `docs/workitems/` | 4211 (feature), 4214 and 4301 (agent-ready bugs), 4216 (vague), 4217 (p1, security-sensitive) |
| `demo-kit/` | Baseline, fixed code, proof tests, policy fixtures and illustrative fallback recordings |
| `evals/` | Escaped findings that seed review evals |

## Branches after setup
| Branch | What it is |
|---|---|
| `main` | Baseline service (health endpoint) |
| `feature/4211-client-filter` | The developer's change with the planted issues (demos start here) |
| `fix/4211-review-findings` | Fixes plus proof tests, verified locally |
| `agent/4301-open-redirect` | An agent's bounded repair with an `Agent-Repair:` trailer |

Check preview features, CLI flags, ruleset fields and workflow syntax against current GitHub and
Azure DevOps docs before using any of this outside a sandbox.
