#!/usr/bin/env bash
# Pre-push gate (every level). Deterministic checks first, then the agent review.
set -euo pipefail
BASE=${BASE:-$(git rev-parse --verify -q origin/main >/dev/null && echo origin/main || echo main)}
echo "== 1. Tests and test integrity (vs ${BASE})"
python3 -m pytest -q && python3 scripts/test_integrity.py --base "$BASE"
echo "== 2. Scope of the change"
git --no-pager diff --stat "${BASE}...HEAD"
echo "== 3. Work item readiness (advisory at low)"
for wi in $(git log --format=%B "${BASE}..HEAD" | grep -oE '\b4[0-9]{3}\b' | sort -u); do
  [ -f "docs/workitems/$wi.md" ] && python3 scripts/triage_check.py "docs/workitems/$wi.md" || true
done
echo "== 4. Copilot review"
if command -v copilot >/dev/null && [ "${GATE_HEADLESS:-0}" = "1" ]; then
  scripts/review-local.sh
else
  printf '%s\n' "In VS Code Chat or Copilot CLI:" \
    "  1. @review-orchestrator review my changes against ${BASE}" \
    "  2. /security-review   (secret detection on)" \
    "Fix every PROVEN High/Medium finding, answer the rest in the PR evidence bundle, then push."
fi
