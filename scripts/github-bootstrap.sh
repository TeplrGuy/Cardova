#!/usr/bin/env bash
# One-time setup of a GitHub sandbox repo for the demo. Run from the repo root
# after `git remote add origin <url> && git push -u origin --all`. Needs repo admin.
set -euo pipefail
LEVEL=${1:-medium}
R=$(gh repo view --json nameWithOwner -q .nameWithOwner)
for l in bug triage ready-for-agent needs-person needs-info possible-duplicate security-escalation \
         agent-created route:auto route:human dim-back-up factory p1; do
  gh label create "$l" -R "$R" --force >/dev/null
done
echo "Labels ready."
gh repo edit "$R" --enable-auto-merge --delete-branch-on-merge
if [ "$LEVEL" = low ]; then
  echo "Level low: no ruleset applied"
else
  id=$(gh api "repos/$R/rulesets" --jq '.[] | select(.name|startswith("main - ")) | .id' | head -1)
  file=platforms/github/ruleset-$([ "$LEVEL" = high ] && echo high || echo medium).json
  if [ -n "$id" ]; then gh api -X PUT "repos/$R/rulesets/$id" --input "$file" >/dev/null; else gh api -X POST "repos/$R/rulesets" --input "$file" >/dev/null; fi
  echo "Ruleset applied: $file"
fi
if gh extension list | grep -q gh-aw; then gh aw compile && echo "Agentic workflows compiled; commit the .lock.yml files."; \
else echo "Install the agentic workflows extension: gh extension install github/gh-aw, then gh aw compile"; fi
echo "Still to do by hand: secrets COPILOT_ASSIGN_TOKEN and SECURITY_READ_TOKEN, a GitHub App token for safe outputs,"
echo "Copilot cloud agent and code review enabled for the repo, then: python3 scripts/dim.py --to $LEVEL"
