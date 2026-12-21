---
# GitHub Agentic Workflow. High only (disable with `gh aw disable address-review` when dimming back).
# Fixes Copilot code review findings on agent PRs inside the same repair limits.
on:
  pull_request_review:
    types: [submitted]
if: ${{ startsWith(github.event.pull_request.head.ref, 'copilot/') }}
permissions:
  contents: read
  pull-requests: read
tools:
  github:
    toolsets: [pull_requests, repos]
  bash: ["python3 -m pytest:*", "python3 scripts/repair_guard.py:*", "git diff:*"]
safe-outputs:
  push-to-pull-request-branch:
  add-comment:
    max: 1
timeout-minutes: 20
---
# Address review findings

For pull request #${{ github.event.pull_request.number }}, read the unresolved review threads from
Copilot code review and the review-harness workflow.

- For each finding, decide: fix, or answer with evidence why it is not a defect. Never ignore one.
- Fixes follow the same rules as the repair workflow, with category `review-finding`: allowed paths
  only, nothing security-sensitive, no changes to test expectations, attempt limit from the policy.
- Check every fix with `python3 scripts/repair_guard.py` before committing.
- Anything you can't fix inside the rules: comment with the reason and add nothing else. A person takes it.
- Commit with `Agent-Repair: review-finding; attempt=<n>` and push. Copilot code review runs again on
  the new commit; the merge-policy check requires that the final commit was reviewed.
