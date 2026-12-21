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
  --allow-tool 'shell(git:*)' --allow-tool 'shell(pytest:*)' --allow-tool 'shell(python3:*)' \
  --allow-tool 'shell(py:*)' --allow-tool 'shell(pwsh:*)' --allow-tool 'shell(Get-Content:*)' \
  --allow-tool 'shell(Select-String:*)' --allow-tool 'write(review/**)' --allow-tool 'read' \
  --deny-tool 'shell(git push:*)' --deny-tool 'shell(git commit:*)' --deny-tool 'shell(curl:*)' \
  --deny-tool 'shell(rm:*)'
echo "Evidence bundle: review/evidence.md"
