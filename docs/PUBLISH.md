# Publish to Azure DevOps and GitHub

One command sets up both targets from your machine:

```powershell
az extension add -n azure-devops; az login          # Azure DevOps (contoso-uni)
gh auth login -s repo,workflow,admin:repo_hook       # GitHub (TeplrGuy)
python scripts/publish.py --force                    # --force only because the targets are new repos
```

| Target | What gets created |
|---|---|
| Azure DevOps `contoso-uni/Cardova` | 4 branches pushed · pipelines `hrs-gates`, `hrs-pr-review-harness`, `hrs-merge-policy` · branch policies on `main` (1 reviewer, comment resolution, gates required, harness + merge policy optional; `--reviewer you@x` adds path-filtered required reviewers) · work items 4211, 4214, 4216, 4217, 4301 · PR from `feature/4211-client-filter` |
| GitHub `TeplrGuy/Cardova` | 4 branches pushed · labels · ruleset (`--level low|medium` → medium ruleset, `high` → high) · agentic workflows compiled if `gh aw` is installed · issues 4214, 4216, 4301 · PR from `feature/4211-client-filter` |

Options: `--only ado` or `--only github`; `--level medium|high` for the GitHub ruleset. Re-running reuses what already exists.

Still by hand: Advanced Security on the Azure DevOps repo; Copilot code review for Azure Repos in the branch policy; secret `COPILOT_TOKEN` on `hrs-pr-review-harness`; GitHub code security settings, Copilot code review and cloud agent, secrets `COPILOT_ASSIGN_TOKEN` and `SECURITY_READ_TOKEN`.

Note: `app/db.py` on the feature branch holds a fake demo password on purpose. If push protection blocks the push, allow it for this repo as a test value, or the planted-secret act loses its example.
