---
# GitHub Agentic Workflow. Medium and high: agreed low-impact repairs on agent PRs, inside limits.
# Use a GitHub App token for safe outputs so the pushed commit triggers the gates again
# (commits pushed with GITHUB_TOKEN don't start new workflow runs).
on:
  workflow_run:
    workflows: [gates]
    types: [completed]
    branches: ["copilot/**"]
if: ${{ github.event.workflow_run.conclusion == 'failure' }}
permissions:
  contents: read
  actions: read
  pull-requests: read
tools:
  github:
    toolsets: [actions, pull_requests, repos]
  bash: ["python3 -m pytest:*", "python3 scripts/repair_guard.py:*", "git diff:*", "git log:*"]
safe-outputs:
  push-to-pull-request-branch:
  add-comment:
    max: 1
timeout-minutes: 20
---
# Bounded repair

Read `docs/factory-policy.toml`. The current level decides which repair categories are allowed
(`medium_allowed` or `high_allowed`); `max_attempts` limits how many repair commits a PR may carry.

1. Read the failed gates run logs and classify the failure into one category.
2. If the category isn't allowed, or the PR already has `max_attempts` commits with an
   `Agent-Repair:` trailer, post one comment explaining why and stop.
3. Otherwise make the smallest fix. Never edit `.github/`, `scripts/`, `platforms/`, dependencies,
   or any test's expectations; never add skip or ignore markers.
4. Run `python3 scripts/repair_guard.py --diff <your diff> --category <category> --attempt <n>`.
   If it doesn't print REPAIR ALLOWED, discard the change and comment instead.
5. Commit with the trailer `Agent-Repair: <category>; attempt=<n>` and push to the PR branch.
