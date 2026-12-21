#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 2 ]; then
  echo "Usage: scripts/prove.sh <scenario-id> <branch>" >&2
  exit 2
fi

scenario=$1
branch=$2
tmp="${TMPDIR:-/tmp}/prove-${scenario}"
rm -rf "$tmp"
git worktree add --detach "$tmp" "$branch"

git archive demo/answers "demo-kit/scenarios/$scenario/proof" | tar -x -C "$tmp"
mkdir -p "$tmp/tests"
cp "$tmp/demo-kit/scenarios/$scenario/proof/"*.py "$tmp/tests/"

set +e
(
  cd "$tmp"
  python3 -m pytest -q "tests/test_proof_${scenario}_*.py"
)
failed_status=$?
set -e
if [ "$failed_status" -eq 0 ]; then
  echo "ERROR: expected the planted scenario to FAIL" >&2
  git worktree remove --force "$tmp"
  exit 1
fi
echo "Planted branch: expected FAIL (confirmed)"

git -C "$tmp" apply <(git show "demo/answers:demo-kit/scenarios/$scenario/solution.patch")
set +e
(
  cd "$tmp"
  python3 -m pytest -q "tests/test_proof_${scenario}_*.py"
)
passed_status=$?
set -e
git worktree remove --force "$tmp"
if [ "$passed_status" -ne 0 ]; then
  echo "ERROR: expected the solution to PASS" >&2
  exit 1
fi
echo "Applied solution: expected PASS (confirmed)"
