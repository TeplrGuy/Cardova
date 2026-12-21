---
title: Demo high autonomy
description: Run of show for the high-autonomy review factory demo.
---

## Demo: High autonomy (10:00 min)

> Agents also create issues from trusted signals, repair review findings and merge on policy. People own the policy and the owned paths.

**Fit for Huron:** For selected work types only, after medium has run cleanly. GitHub sandbox recommended; Azure DevOps equivalents noted.

## What this demo proves
- Signals (code scanning, Dependabot, incidents) become well-formed issues without a person writing them
- Merge on policy is strict: only success counts, the final commit must be reviewed, owned paths need their owner
- A command or a person applying the `dim-back-up` issue label proposes lowering autonomy

Code scanning alerts do not automatically trigger the dim-back-up workflow.

**Surfaces:** GitHub sandbox (Actions, Issues, PRs, rulesets) · Terminal · Azure SRE Agent (talk track)

## Setup (once)
- [ ] Everything in Medium setup
- [ ] bash scripts/github-bootstrap.sh high; python scripts/dim.py --to high via a reviewed PR
- [ ] Code scanning alerts on main in the sandbox (merging feature/4211-client-filter creates them, including the open redirect)
- [ ] Repository setting: allow auto-merge; CODEOWNERS teams exist (or replace them with your user)

## Pre-bake (before the session)
- [ ] Run Actions › issue-from-signals once; confirm a [signal] issue for the open redirect
- [ ] Let Copilot fix it, Copilot code review comment, and address-review push a repair commit
- [ ] Have a second PR that touches app/auth.py waiting for its code owner

## Run of show

| Time | Act | Where | Feature shown | Run / do | Fallback |
|---|---|---|---|---|---|
| 0:00 | **Signals become issues** | GitHub › Actions + Issues | issue-from-signals agentic workflow (code scanning + Dependabot) with safe outputs | `python scripts/demo.py high --only 1` — Open the [signal] issue: Source line, testable criteria, ready-for-agent from triage | docs/workitems/4301.md |
| 2:00 | **Review findings repaired in bounds** | Terminal + PR commits | address-review agentic workflow + repair_guard at high: review findings allowed, never security-sensitive paths | `python scripts/demo.py high --only 2` — The agent's 4301 commit passes; an auth fix and a third attempt go to a person | git log -1 agent/4301-open-redirect |
| 4:00 | **Merge on policy** | Terminal + GitHub PR | merge-policy required status + ruleset-high (0 approvals, CODEOWNERS on owned paths) + auto-merge | `python scripts/demo.py high --only 3` — One AUTO, three HUMAN: security path, stale review, skipped scan with an open thread | platforms/github/ruleset-high.json |
| 6:30 | **Dim back up in one command** | Terminal (+ GitHub label) | dim.py and the dim-back-up workflow: triggers move the dimmer down and record why | `python scripts/demo.py high --only 4` — Show the switches printed and the policy diff; live: add the dim-back-up label to an issue | Actions › dim-back-up run |
| 8:30 | **Operations close the loop** | Talk track (Azure SRE Agent) | Azure SRE Agent response plans: notify at medium, approved runbooks at high; incidents filed back as issues | `—` — Describe the loop; show the plan only if a sandbox environment exists | Slide: factory loop |

### Talk track (one line per act)
1. **Signals become issues** — “The backlog fills itself from trusted signals, in the same shape your people use.”
2. **Review findings repaired in bounds** — “More autonomy, same walls. Auth and data access stay with your security champion.”
3. **Merge on policy** — “Skipped is not a pass. A review of an older commit is not a review. That is what makes auto-merge safe.”
4. **Dim back up in one command** — “Autonomy is a dimmer, not a switch. A person can request a lower level; evidence brings it back.”
5. **Operations close the loop** — “Production signals feed the same factory: issue, triage, agent, review, gates, policy.”

## Azure DevOps or GitHub
- GitHub: issue-from-signals, address-review, merge-policy + ruleset-high, auto-merge, dim-back-up workflow
- Azure DevOps: merge-policy.yml sets auto-complete on route AUTO; path-filtered required reviewers replace CODEOWNERS; Advanced Security alerts as signals
- Azure SRE Agent works with either platform for the operations loop

## Reset between runs
```bash
bash scripts/reset-demo.sh        # Windows: scripts/reset-demo.ps1
```
