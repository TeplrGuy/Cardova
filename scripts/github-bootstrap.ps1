$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

$level = if ($args.Count -gt 0) { $args[0].ToLowerInvariant() } else { "medium" }
$repo = gh repo view --json nameWithOwner -q .nameWithOwner

$labels = @(
    "bug", "triage", "ready-for-agent", "needs-person", "needs-info",
    "possible-duplicate", "security-escalation", "agent-created",
    "route:auto", "route:human", "dim-back-up", "factory", "p1"
)
foreach ($label in $labels) {
    gh label create $label -R $repo --force 2>$null
}
Write-Host "Labels ready."
gh repo edit $repo --enable-auto-merge --delete-branch-on-merge

if ($level -eq "low") {
    Write-Host "Level low: no ruleset applied"
} else {
    $id = gh api "repos/$repo/rulesets" --jq '.[] | select(.name|startswith(\"main - \")) | .id' | Select-Object -First 1
    $file = if ($level -eq "high") {
        "platforms/github/ruleset-high.json"
    } else {
        "platforms/github/ruleset-medium.json"
    }
    if ($id) {
        gh api -X PUT "repos/$repo/rulesets/$id" --input $file | Out-Null
    } else {
        gh api -X POST "repos/$repo/rulesets" --input $file | Out-Null
    }
    Write-Host "Ruleset applied: $file"
}

$awInstalled = gh extension list | Select-String -SimpleMatch "gh-aw"
if ($awInstalled) {
    gh aw compile
    Write-Host "Agentic workflows compiled; commit the .lock.yml files."
} else {
    Write-Host "Install the agentic workflows extension: gh extension install github/gh-aw, then gh aw compile"
}

Write-Host "Still to do by hand: secrets COPILOT_ASSIGN_TOKEN and SECURITY_READ_TOKEN, a GitHub App token for safe outputs,"
Write-Host "Copilot cloud agent and code review enabled for the repo, then: python scripts/dim.py --to $level"
