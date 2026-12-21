# Demo: Low autonomy (10:00 min)

> Gates and context. The developer drives; agents review in a sandbox; nothing merges without a person.

**Fit for Huron:** Where Huron is today, on Azure DevOps. Everything in this demo runs locally and in Azure Pipelines.

## What this demo proves
- A lens ensemble with verification finds what a single generalist pass misses, before the PR
- Every finding is proven or disproven, so developers trust the output
- Gates catch weakened tests; the weekly review turns every PR-only finding into an eval case

**Surfaces:** VS Code (Chat + terminal) · Copilot CLI optional · Azure DevOps PR optional

## Setup (once)
- [ ] Everything in Common setup
- [ ] VS Code: .vscode/settings.json in the repo turns on /security-review secret detection and the terminal auto-approve sandbox
- [ ] Check the review-orchestrator agent appears in the Chat agent picker and the lens skills load
- [ ] Optional Azure DevOps: push to a sandbox repo with Copilot code review for Azure Repos on (docs/ADO-SETUP.md) and open a PR from feature/4211-client-filter for the side-by-side

## Pre-bake (before the session)
- [ ] Run the review-orchestrator once on feature/4211-client-filter; keep the chat session as a fallback
- [ ] Run /security-review once; keep the result
- [ ] Open demo-kit/recordings/low-evidence-bundle.md in Markdown preview in a background tab

## Run of show

| Time | Act | Where | Feature shown | Run / do | Fallback |
|---|---|---|---|---|---|
| 0:00 | **Context travels with the repo** | Terminal + Explorer | Custom instructions, agents, skills, threat model and work item, versioned with the code | `python scripts/demo.py low --only 1` — Expand .github/agents and .github/skills; open docs/factory-policy.toml | Show the file list in the terminal output |
| 1:00 | **Lens ensemble review** | VS Code Chat | Custom agent orchestrating five specialist lenses as parallel sub-agents across two model families, then verify and aggregate | `Chat › agent picker › review-orchestrator › “Review my changes against main for work item 4211”` — Let the sub-agents run; scroll to the evidence bundle table | demo-kit/recordings/low-evidence-bundle.md (illustrative) or scripts/review-local.sh in the CLI |
| 4:00 | **/security-review with AI secret detection** | VS Code Chat or Copilot CLI | Dedicated security agent over the full change, with secret detection | `/security-review` — Point at the credential in app/db.py and the MD5 hashing in app/auth.py | Copilot CLI: /settings aiSecretDetection on, then /security-review |
| 5:30 | **Every finding proves itself** | Terminal | review-verify skill: findings become failing tests; unproven ones are labelled, never dropped | `python scripts/demo.py low --only 4` — 9 proof tests fail on the feature branch, then pass on fix/4211-review-findings | python -m pytest demo-kit/proof-tests -q |
| 7:30 | **Gates nobody can skip** | Terminal | Test integrity gate and pre-push gate; same checks run in Azure Pipelines | `python scripts/demo.py low --only 5` — Show the gate flagging the changed MD5 test | python scripts/test_integrity.py --base feature/4211-client-filter |
| 8:30 | **The weekly review closes the loop** | Terminal | Escaped findings become eval cases; escape rate by lens and severity | `python scripts/demo.py low --only 6` — Compare week 1 (single pass) with week 6 (ensemble + verify + gates) | python scripts/escape_rate.py demo-kit/fixtures/sample-week-06-ensemble.csv |

### Talk track (one line per act)
1. **Context travels with the repo** — “The local reviewer reads the same standard, threat model and acceptance criteria the PR reviewer reads.”
2. **Lens ensemble review** — “Separate lenses on separate models make errors less correlated: what one misses, another catches.”
3. **/security-review with AI secret detection** — “A specialist pass on every change, not only when someone remembers to ask.”
4. **Every finding proves itself** — “A finding with a failing test is a fact, not an opinion. That is what makes developers act on it.”
5. **Gates nobody can skip** — “Changing what a test expects is a person's decision. The gate makes that visible in every PR.”
6. **The weekly review closes the loop** — “Sample data here. In week one we baseline your own escape rate from Azure DevOps PR findings.”

## Azure DevOps or GitHub
- Azure DevOps: Copilot code review for Azure Repos (GA) on the PR, gates as build validation (platforms/azure-devops/gates.yml)
- GitHub: same local harness; ruleset-medium.json and the gates workflow on the PR
- Both: the local harness, gates and weekly review are identical; only the PR surface changes

## Reset between runs
```bash
bash scripts/reset-demo.sh        # Windows: scripts/reset-demo.ps1
```
