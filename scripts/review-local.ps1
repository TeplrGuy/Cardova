$ErrorActionPreference = "Stop"
$base = if ($env:BASE) { $env:BASE } elseif (git rev-parse --verify -q origin/main 2>$null) { "origin/main" } else { "main" }
New-Item -ItemType Directory -Force -Path review | Out-Null

$prompt = "Use the review-orchestrator agent on the changes in $base...HEAD. Follow docs/factory-policy.toml. Write the evidence bundle to review/evidence.md and the findings as JSON lines to review/findings.jsonl. Do not modify files outside review/."
copilot -p $prompt `
    --agent review-orchestrator `
    --allow-tool 'shell(git:*)' --allow-tool 'shell(pytest:*)' --allow-tool 'shell(python3:*)' `
    --allow-tool 'shell(py:*)' --allow-tool 'shell(pwsh:*)' --allow-tool 'shell(Get-Content:*)' `
    --allow-tool 'shell(Select-String:*)' --allow-tool 'write(review/**)' --allow-tool 'read' `
    --deny-tool 'shell(git push:*)' --deny-tool 'shell(git commit:*)' --deny-tool 'shell(curl:*)' `
    --deny-tool 'shell(rm:*)'

Write-Host "Evidence bundle: review/evidence.md"
