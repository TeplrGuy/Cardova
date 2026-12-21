# Azure DevOps path (where Huron is today)

| Level | Branch policies on `main` | Pipelines | Copilot |
|---|---|---|---|
| Low | Minimum reviewers 1 · build validation `gates.yml` (required) · comment resolution required · Advanced Security on | `gates.yml` | Copilot code review for Azure Repos requested automatically (Lite or Balanced) with custom instructions and skills; local harness in VS Code or Copilot CLI |
| Medium | Same as low · `pr-review-harness.yml` as optional build validation · `merge-policy.yml` (evidence) | + `pr-review-harness.yml`, `merge-policy.yml` | Agents start from work items through VS Code or Copilot CLI with the Azure DevOps MCP server; a person approves every merge |
| High | Minimum reviewers 0 · **automatically included required reviewers with path filters** for `/app/auth.py`, `/app/db.py`, `/requirements.txt`, `/.github/*`, `/scripts/*`, `/docs/factory*` · `merge-policy.yml` required | + auto-complete set by `merge-policy.yml` on route AUTO | Same as medium, plus agent repairs on review findings inside the policy |

Notes
- Copilot code review for Azure Repos is GA (Nov 17, 2026). Max, Adaptive and severity filters are documented for GitHub; check Azure DevOps parity before relying on them there.
- `merge-policy.yml` is a starting point: map your Copilot reviewer's thread properties and build validation statuses for your organisation, and prove it on a sandbox repository first.
- Path-filtered required reviewers are the Azure DevOps equivalent of CODEOWNERS: owned paths always need their owner, at every level.
- Medium and high lean on GitHub features (cloud agent, agentic workflows, rulesets). On Azure DevOps, the same policy scripts run in pipelines, and agents are started by developers from work items.
