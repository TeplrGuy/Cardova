---
title: Cardova Demo Readiness
description: Status and manual steps for the LOW Cardova code-review demonstration
---

## Status

The end-to-end factory is not ready. Local review, GitHub Actions, and Azure DevOps
have not been verified together. Do not rely on these steps as a completed demo.

| Platform | Level | 4211 PR | Pipelines or workflows | Last run |
|----------|-------|---------|------------------------|----------|
| GitHub | LOW | [PR #4](https://github.com/TeplrGuy/Cardova/pull/4) is merged, not open | GitHub Actions, rulesets none | Not available |
| Azure DevOps | LOW | Not created yet | No pipelines created yet | Not run |

The local review harness is installed. It uses Copilot CLI plus the repository `review-orchestrator`
agent and lens skills. A live S1 run loaded the agent and produced review findings, but the headless
session stopped on additional approval prompts and did not complete an evidence file.

## Scenarios

| ID | Branch | GitHub issue | Azure DevOps work item | Prove result |
|----|--------|--------------|------------------------|--------------|
| S1 | `scenario/5101-csv-export` | [#7](https://github.com/TeplrGuy/Cardova/issues/7) | [#49](https://dev.azure.com/contoso-uni/Cardova/_workitems/edit/49) | FAIL then PASS |
| S2 | `scenario/5102-password-reset` | [#8](https://github.com/TeplrGuy/Cardova/issues/8) | [#50](https://dev.azure.com/contoso-uni/Cardova/_workitems/edit/50) | FAIL then PASS |
| S3 | `scenario/5103-retry-jobs` | [#9](https://github.com/TeplrGuy/Cardova/issues/9) | [#51](https://dev.azure.com/contoso-uni/Cardova/_workitems/edit/51) | FAIL then PASS |
| S4 | `scenario/5104-yaml-config` | [#10](https://github.com/TeplrGuy/Cardova/issues/10) | [#52](https://dev.azure.com/contoso-uni/Cardova/_workitems/edit/52) | FAIL then PASS |

## Per-scenario demo loop

```bash
git fetch origin && git switch scenario/5101-csv-export
# Local review with custom agents and skills
scripts/review-local.sh
# Ship to GitHub first; Azure DevOps is not yet configured
SHIP_TARGET=github scripts/ship.sh scenario/5101-csv-export "5101: Export projects as CSV" 7
# Compare after reviews land
python3 scripts/compare.py S1 --local review/findings.jsonl --github <pr#> --markdown
# Reproduce the findings without changing the branch
scripts/prove.sh S1 scenario/5101-csv-export
```

Comparison reports `N/A` for a review surface when its input is omitted.

For PowerShell, select GitHub without pushing to Azure DevOps:

```powershell
$env:SHIP_TARGET = "github"
.\scripts\ship.ps1 scenario/5101-csv-export "5101: Export projects as CSV" 7
```

Set `SHIP_TARGET` to `ado` for Azure DevOps only or `both` for both platforms. The default is
`both`; GitHub is processed first. Run the required local checks and review before shipping.

## Reset

Close demo PRs without merging:

```bash
gh pr close <n>
az repos pr update --id <id> --status abandoned
```

Reopen or recreate them for the next run:

```bash
gh pr reopen <n>
az repos pr create --org https://dev.azure.com/contoso-uni --project Cardova --repository Cardova --source-branch <branch> --target-branch main --title "<title>" --description "DEMO - DO NOT MERGE"
```

## Manual steps

* Provide `SECURITY_READ_TOKEN` as a GitHub Actions secret.
* Provide `COPILOT_ASSIGN_TOKEN` as a GitHub Actions secret.
* GitHub portal path: `Settings > Code security and analysis`. Enable Dependabot alerts, secret scanning, push protection, and CodeQL default setup for Python.
* GitHub portal path: `Settings > Copilot > Code review`. Enable Copilot code review and ensure the PR reviewer is available.
* GitHub PR #4 is already merged. It cannot be reopened as unmerged; create or restore an unmerged 4211 PR before the live demo.
* Azure DevOps credential path: configure Git HTTPS credentials or a PAT for `contoso-uni` and push `main` plus the 4211 and scenario branches. Do not print or store the PAT in the repository.
* Azure DevOps project settings path: `Project settings > Repositories > Cardova > Policies`. Enable Copilot code review on `main`.
* Azure DevOps pipeline path: `Pipelines > New pipeline`. Create `hrs-gates` from `platforms/azure-devops/gates.yml`, then queue a run on `feature/4211-client-filter`.
* Azure DevOps pipeline path: `Project settings > Repositories > Cardova > Policies`. Add LOW build validation for `hrs-gates`, minimum 1 reviewer, comment resolution, and no auto-complete.
* Azure DevOps pipeline path: `Project settings > Repositories > Security`. Allow the build service to contribute to pull requests if review threads are used.
* Agentic workflows: version 1.4.8 validated the five sources with `--no-emit`, with warnings. No `.lock.yml` files were generated and no agentic workflow has been verified on GitHub.
* Local review: run `scripts/review-local.sh` in Git Bash or `scripts/review-local.ps1` in PowerShell. An interactive run may ask for approval for Git diff/log/show and pytest commands; the script intentionally keeps push, commit, curl, and rm denied.
