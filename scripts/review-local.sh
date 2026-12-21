#!/usr/bin/env bash
# Headless local review with Copilot CLI, inside a tool sandbox.
# Same harness as VS Code (review-orchestrator agent + lens skills), but scriptable:
# runs in a pre-push hook, a dev container, or an Azure Pipelines job.
# Permission flags: see `copilot help permissions` for your CLI version.
set -euo pipefail
BASE=${BASE:-$(git rev-parse --verify -q origin/main >/dev/null && echo origin/main || echo main)}
mkdir -p review
copilot -p "Use the review-orchestrator agent on the changes in ${BASE}...HEAD. \
Follow docs/factory-policy.toml. Write the evidence bundle to review/evidence.md and the findings \
as JSON lines to review/findings.jsonl. Do not modify files outside review/ and tests/proof_*.py." \
  --agent review-orchestrator \
  --allow-tool 'shell(git diff:*)' --allow-tool 'shell(git log:*)' --allow-tool 'shell(git show:*)' \
  --allow-tool 'shell(git --no-pager diff:*)' --allow-tool 'shell(git --no-pager log:*)' \
  --allow-tool 'shell(git --no-pager show:*)' --allow-tool 'shell(git --no-pager status:*)' \
  --allow-tool 'shell(git status:*)' --allow-tool 'shell(git rev-parse:*)' \
  --allow-tool 'shell(pytest:*)' --allow-tool 'shell(python3 scripts/:*)' --allow-tool 'shell(py -3 scripts/:*)' \
  --allow-tool 'write(review/**)' --allow-tool 'read(app/**)' --allow-tool 'read(tests/**)' \
  --allow-tool 'read(docs/**)' --allow-tool 'read(.github/**)' --allow-tool 'read(evals/**)' \
  --allow-tool 'read(review/**)' \
  --deny-tool 'shell(git push:*)' --deny-tool 'shell(git commit:*)' --deny-tool 'shell(curl:*)' \
  --deny-tool 'shell(rm:*)'
echo "Evidence bundle: review/evidence.md"
