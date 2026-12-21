# GitHub path (Huron's target platform)

| Level | Ruleset | Workflows enabled | Repository settings |
|---|---|---|---|
| Low | `ruleset-medium.json` (1 approval, all checks) | `gates`, `merge-policy` (evidence only) | Copilot code review on push; secret scanning + push protection; CodeQL through the `gates` job |
| Medium | `ruleset-medium.json` | + `issue-triage`, `triage-assist`, `review-harness`, `repair` | Copilot cloud agent on; `copilot-setup-steps.yml`; secret `COPILOT_ASSIGN_TOKEN` |
| High | `ruleset-high.json` (0 approvals + CODEOWNERS on owned paths, `merge-policy` required) | + `address-review`, `issue-from-signals`, `dim-back-up` | Allow auto-merge; GitHub App token for safe-output pushes |

Apply a ruleset (repository admin):
```bash
gh api -X POST repos/{owner}/{repo}/rulesets --input platforms/github/ruleset-medium.json
# moving the dimmer: update the existing ruleset instead of creating a second one
gh api -X PUT repos/{owner}/{repo}/rulesets/<id> --input platforms/github/ruleset-high.json
```

Agentic workflows (`.github/workflows/*.md`) need the `gh aw` extension:
```bash
gh extension install github/gh-aw
gh aw compile                                     # writes *.lock.yml next to each .md; commit both
gh aw disable address-review issue-from-signals   # dim back up to medium
```

How high autonomy stays safe on GitHub:
- `ruleset-high.json` sets required approvals to 0 but keeps **require code owner review**. Files in
  `.github/CODEOWNERS` (auth, data access, dependencies, workflows, scripts, factory policy) still need their owner.
- `merge-policy` is a required status. It passes for route AUTO, or for route HUMAN only after a person
  approves the head commit. For the gates, only `success` counts; skipped or neutral is treated as not passed.
- `copilot_code_review` with review on push re-reviews every new commit; `merge_policy.py` requires the
  final commit to be the reviewed one.

Check check names, ruleset fields, `gh aw` safe-output names and the Copilot assignment payload against
current GitHub docs before applying.
