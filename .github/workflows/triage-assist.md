---
# GitHub Agentic Workflow (gh aw). Compile with: gh aw compile  → triage-assist.lock.yml
# Medium and high. Judgement only: the deterministic issue-triage job decides eligibility.
on:
  issues:
    types: [opened, edited]
permissions:
  contents: read
  issues: read
tools:
  github:
    toolsets: [issues, repos]
safe-outputs:
  add-comment:
    max: 1
  add-labels:
    allowed: [needs-info, possible-duplicate, security-escalation]
    max: 2
timeout-minutes: 10
---
# Triage assist for bug issues

Read issue #${{ github.event.issue.number }} and the repository files `docs/factory-policy.toml`,
`docs/threat-model.md` and `.github/ISSUE_TEMPLATE/bug-fix.yml`.

1. If the acceptance criteria are missing or not testable, draft 1–3 testable criteria in a single
   comment, phrased as suggestions for the author to accept. Add `needs-info`.
2. Search open and recently closed issues for the same root cause. If one matches, link it and add
   `possible-duplicate`.
3. If the issue touches authentication, credentials, data access or anything listed under
   `security_sensitive`, add `security-escalation`.
4. Suggest likely files, using paths from the repository, never outside `allowed_paths`.

Never assign the issue, change its priority or remove labels. The issue-triage job decides eligibility.
