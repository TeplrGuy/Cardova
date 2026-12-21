---
# GitHub Agentic Workflow. High only: agents also create issues, from trusted signals.
on:
  schedule: daily
  workflow_dispatch:
permissions:
  contents: read
  issues: read
  security-events: read
tools:
  github:
    toolsets: [code_security, dependabot, issues]
safe-outputs:
  create-issue:
    title-prefix: "[signal] "
    labels: [bug, triage, agent-created]
    max: 3
timeout-minutes: 15
---
# Issues from signals

Read open code scanning alerts and Dependabot alerts for this repository.

For up to three alerts that have no linked open issue, create one issue each in the exact shape of
`.github/ISSUE_TEMPLATE/bug-fix.yml` (Priority, Likely files, Steps to reproduce, Acceptance criteria),
plus a `Source:` line naming the alert type and number. Criteria must be testable and must include a
test that fails today. Map critical or high severity to p1 (which always goes to a person).

The normal triage path decides whether an agent may take each issue. Do not assign anyone.
