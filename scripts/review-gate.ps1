# Pre-push gate (every level). Deterministic checks first, then the agent review.
$ErrorActionPreference = "Stop"
$Base = if ($env:BASE) { $env:BASE } elseif (git rev-parse --verify -q origin/main) { "origin/main" } else { "main" }
Write-Host "== 1. Tests and test integrity (vs $Base)"
python -m pytest -q; if ($LASTEXITCODE) { exit 1 }
python scripts/test_integrity.py --base $Base; if ($LASTEXITCODE) { exit 1 }
Write-Host "== 2. Scope of the change"
git --no-pager diff --stat "$Base...HEAD"
Write-Host "== 3. Work item readiness (advisory at low)"
$ids = (git log --format=%B "$Base..HEAD") | Select-String -Pattern '\b4\d{3}\b' -AllMatches | ForEach-Object { $_.Matches.Value } | Sort-Object -Unique
foreach ($wi in $ids) { if (Test-Path "docs/workitems/$wi.md") { python scripts/triage_check.py "docs/workitems/$wi.md" } }
Write-Host "== 4. Copilot review"
Write-Host "In VS Code Chat or Copilot CLI:"
Write-Host "  1. @review-orchestrator review my changes against $Base"
Write-Host "  2. /security-review   (secret detection on)"
Write-Host "Fix every PROVEN High/Medium finding, answer the rest in the PR evidence bundle, then push."
