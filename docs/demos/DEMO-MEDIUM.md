# Demo: Medium autonomy (10:00 min)

> People write issues. Agents triage, implement, review and make agreed repairs. A person approves every merge.

**Fit for Huron:** The next step once the low-level escape rate is stable for a few weeks. Best shown on a GitHub sandbox; the policy scripts also run in Azure Pipelines.

## What this demo proves
- Deterministic triage decides what an agent may take; judgement stays with people
- Agent PRs get three independent reviews: Copilot code review, the lens harness and the gates
- Agents repair only what was agreed, within an attempt limit; they never touch gates or test expectations

**Surfaces:** GitHub sandbox repo (Issues, Actions, PR) · Terminal · Azure DevOps alternative noted per act

## Setup (once)
- [ ] Everything in Low setup
- [ ] GitHub sandbox repo in an org with Copilot cloud agent and Copilot code review enabled
- [ ] git remote add origin <url> && git push -u origin --all
- [ ] bash scripts/github-bootstrap.sh medium (labels, ruleset, auto-merge setting, gh aw compile)
- [ ] Secrets: COPILOT_ASSIGN_TOKEN (user token, issues write), SECURITY_READ_TOKEN; GitHub App token for safe-output pushes
- [ ] python scripts/dim.py --to medium --reason "demo" and merge it through a PR; merge feature/4211-client-filter to main in the sandbox

## Pre-bake (before the session)
- [ ] 45 minutes before: open an issue from the Bug fix form with the text of docs/workitems/4301.md, let triage assign Copilot and the PR appear
- [ ] Let Copilot code review and the review-harness workflow finish on that PR
- [ ] Keep a second issue (4216, vague) ready to create live: it gets needs-person in under a minute

## Run of show

| Time | Act | Where | Feature shown | Run / do | Fallback |
|---|---|---|---|---|---|
| 0:00 | **Triage decides what an agent may take** | Terminal | Factory policy as code: testable criteria, priority and paths decide eligibility | `python scripts/demo.py medium --only 1` — Two work items ready for an agent, two go to a person, each with a reason | python scripts/triage_check.py docs/workitems/4216.md |
| 1:30 | **Ready issues go to Copilot cloud agent** | GitHub › Issues | Issue form + issue-triage workflow + triage-assist agentic workflow + assignment to Copilot cloud agent | `New issue › Bug fix › paste docs/workitems/4216.md › Submit` — Show the needs-person label and triage comment arrive live; then open the pre-baked 4301 issue: ready-for-agent, assigned to Copilot | Actions › issue-triage run log. Azure DevOps: start the agent from work item 4214 in VS Code with the Azure DevOps MCP server |
| 3:30 | **The agent PR is reviewed three ways** | GitHub › Pull request | Copilot code review (Balanced; Max on request) + review-harness lens comments + required gates | `Open the pre-baked PR › Files changed › Checks` — Show a Copilot review comment, a harness comment with PROVEN status, and the five gates | demo-kit/recordings/medium-agent-pr.md · git diff --stat feature/4211-client-filter agent/4301-open-redirect |
| 6:00 | **Repairs inside agreed limits** | Terminal | repair workflow + repair_guard: allowed categories, attempt limit, no gate or test edits | `python scripts/demo.py medium --only 4` — One repair allowed; deleting an assertion, adding a skip, fixing a review finding and editing a workflow all go to a person | python scripts/repair_guard.py --fixture demo-kit/fixtures/repairs/r2-weaken-test.json |
| 8:00 | **A person approves the merge** | Terminal + GitHub PR | merge-policy status as evidence; ruleset requires one approval and resolved threads | `python scripts/demo.py medium --only 5` — Route HUMAN with the note 'eligible at high autonomy'; show the PR evidence bundle and the approval box | platforms/github/ruleset-medium.json |

### Talk track (one line per act)
1. **Triage decides what an agent may take** — “Agents get well-specified, low-risk work. Vague or security-sensitive work goes to people.”
2. **Ready issues go to Copilot cloud agent** — “No one sorts the queue by hand, and nothing vague reaches an agent.”
3. **The agent PR is reviewed three ways** — “Different reviewers, different models, plus deterministic checks. The PR isn't trusted because an agent wrote it, or distrusted either.”
4. **Repairs inside agreed limits** — “Agents fix code, not the gates. Every rule here is in a file your team owns and reviews.”
5. **A person approves the merge** — “At medium autonomy the policy collects the evidence; a maintainer still makes the call.”

## Azure DevOps or GitHub
- GitHub: cloud agent from issues, agentic workflows (gh aw), rulesets, auto-merge
- Azure DevOps: developers start agents from work items (VS Code or Copilot CLI with the Azure DevOps MCP server); pr-review-harness.yml posts the lens review as a PR thread; Copilot code review for Azure Repos on the PR
- Same scripts decide triage, repairs and merge route on both platforms

## Reset between runs
```bash
bash scripts/reset-demo.sh        # Windows: scripts/reset-demo.ps1
```
