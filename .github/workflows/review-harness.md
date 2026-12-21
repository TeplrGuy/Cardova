---
# GitHub Agentic Workflow. Medium and high.
# Runs the team's lens review on every PR, next to Copilot code review, and posts findings as
# review comments. Read-only: comments are the only output.
on:
  pull_request:
    types: [opened, synchronize, ready_for_review]
permissions:
  contents: read
  pull-requests: read
  security-events: read
tools:
  github:
    toolsets: [pull_requests, repos, code_security]
  bash: ["git diff:*", "git log:*", "python3 -m pytest:*"]
safe-outputs:
  create-pull-request-review-comment:
    max: 12
  add-comment:
    max: 1
timeout-minutes: 30
---
# HRS lens review harness

Review pull request #${{ github.event.pull_request.number }} exactly as described in
`.github/agents/review-orchestrator.agent.md`, using the lens skills in `.github/skills/`.

- Scope: the full PR diff against its base, plus the linked work item or issue and `docs/threat-model.md`.
- Run every lens on its own pass. For each finding, try to prove it (failing test, scanner result or
  exact data flow) and label it PROVEN, PLAUSIBLE or DISPROVED.
- Post PROVEN and PLAUSIBLE findings with confidence ≥ 60 as review comments on the exact line.
  Do not repeat a finding Copilot code review already posted on the same line.
- Post one summary comment: the evidence bundle table, lens coverage and verdict.
- Do not suggest changes to `.github/`, `scripts/`, `platforms/` or tests' expectations.
