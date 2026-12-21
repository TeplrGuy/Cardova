#!/usr/bin/env bash
# Between rehearsals: back to the developer's branch, policy back to low, scratch files removed.
set -euo pipefail
cd "$(dirname "$0")/.."
git checkout -q -f feature/4211-client-filter
git clean -fdq -e .venv
git branch -D demo/live 2>/dev/null || true
echo "Reset: on feature/4211-client-filter, factory level $(sed -n 's/^level *= *"\([a-z]*\)".*/\1/p' docs/factory-policy.toml)"
