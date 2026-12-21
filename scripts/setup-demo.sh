#!/usr/bin/env bash
# One-time: turn the unzipped folder into a demo repo with three branches.
#   main                         baseline service (health endpoint only)
#   feature/4211-client-filter   the developer's change, with the 9 planted issues  <- you start here
#   fix/4211-review-findings     the developer's fixes + proof tests (low-level fallback)
#   agent/4301-open-redirect     an agent's bounded fix for bug 4301 (medium/high fallback)
set -euo pipefail
cd "$(dirname "$0")/.."
[ -d .git ] && { echo "Already a git repo. Use scripts/reset-demo.sh."; exit 1; }
G=(git -c user.name="HRS Demo" -c user.email="hrs-demo@example.invalid")
tmp=$(mktemp -d)
cp app/main.py app/db.py app/auth.py tests/test_auth.py requirements.txt "$tmp/"
cp demo-kit/baseline/app/main.py demo-kit/baseline/app/db.py app/
cp demo-kit/baseline/requirements.txt .
rm -f app/auth.py tests/test_auth.py
git init -q -b main
printf '.venv/\n__pycache__/\n*.db\nreview/\n.pytest_cache/\n' > .gitignore
"${G[@]}" add -A && "${G[@]}" commit -q -m "HRS service baseline"
git checkout -q -b feature/4211-client-filter
cp "$tmp/main.py" "$tmp/db.py" "$tmp/auth.py" app/; cp "$tmp/test_auth.py" tests/; cp "$tmp/requirements.txt" .
"${G[@]}" add -A && "${G[@]}" commit -q -m "4211: filter projects by client" -m "Adds /projects?client=, project detail, /go redirect and password hashing."
git checkout -q -b fix/4211-review-findings
cp demo-kit/solutions/app/*.py app/; cp demo-kit/solutions/tests/test_auth.py tests/; cp demo-kit/solutions/requirements.txt .
cp demo-kit/proof-tests/conftest.py tests/; for f in demo-kit/proof-tests/test_proof_*.py; do cp "$f" tests/; done
"${G[@]}" add -A && "${G[@]}" commit -q -m "4211: fix review findings with proof tests" -m "Developer and Copilot in VS Code, verified by proof tests."
git checkout -q -b agent/4301-open-redirect feature/4211-client-filter
cp demo-kit/solutions/agent-4301/main.py app/main.py; cp demo-kit/solutions/agent-4301/test_redirects.py tests/
"${G[@]}" add -A && "${G[@]}" commit -q -m "Fix 4301: restrict /go to local paths" -m "Agent-Repair: review-finding; attempt=1"
git checkout -q feature/4211-client-filter
rm -rf "$tmp"
echo "Ready. Branches:"; git branch --list
echo "Next: python3 scripts/demo.py low   (or medium / high)"
