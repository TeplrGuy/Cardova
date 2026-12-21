$ErrorActionPreference = "Stop"
$base = if ($env:BASE) { $env:BASE } elseif (git rev-parse --verify -q origin/main 2>$null) { "origin/main" } else { "main" }
New-Item -ItemType Directory -Force -Path review | Out-Null

$prompt = "Use the review-orchestrator agent on the changes in $base...HEAD. Follow docs/factory-policy.toml. Write the evidence bundle to review/evidence.md and the findings as JSON lines to review/findings.jsonl. Do not modify files outside review/."
copilot -p $prompt `
    --agent review-orchestrator `
    --allow-tool 'shell(git diff:*)' --allow-tool 'shell(git log:*)' --allow-tool 'shell(git show:*)' `
    --allow-tool 'shell(git --no-pager diff:*)' --allow-tool 'shell(git --no-pager log:*)' `
    --allow-tool 'shell(git --no-pager show:*)' --allow-tool 'shell(git --no-pager status:*)' `
    --allow-tool 'shell(git status:*)' --allow-tool 'shell(git rev-parse:*)' `
    --allow-tool 'shell(pytest:*)' --allow-tool 'shell(python3 scripts/:*)' --allow-tool 'shell(py -3 scripts/:*)' `
    --allow-tool 'write(review/**)' --allow-tool 'read(app/**)' --allow-tool 'read(tests/**)' `
    --allow-tool 'read(docs/**)' --allow-tool 'read(.github/**)' --allow-tool 'read(evals/**)' `
    --allow-tool 'read(review/**)' `
    --deny-tool 'shell(git push:*)' --deny-tool 'shell(git commit:*)' --deny-tool 'shell(curl:*)' `
    --deny-tool 'shell(rm:*)'

Write-Host "Evidence bundle: review/evidence.md"
