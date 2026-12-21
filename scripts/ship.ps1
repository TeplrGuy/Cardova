$ErrorActionPreference = "Stop"
if ($args.Count -lt 2) {
    Write-Error 'Usage: scripts/ship.ps1 <branch> "<PR title>" [<github-issue-number>] [<ado-work-item-id>]'
    exit 2
}

$branch = $args[0]
$title = $args[1]
$githubIssue = if ($args.Count -gt 2) { $args[2] } else { $null }
$adoWorkItem = if ($args.Count -gt 3) { $args[3] } else { $null }

git push origin $branch
git push ado $branch

$githubPr = gh pr list -R TeplrGuy/Cardova --head $branch --state open --json number,url -q '.[0].url // empty'
if (-not $githubPr) {
    $body = if ($githubIssue) { "Fixes #$githubIssue. DEMO - DO NOT MERGE" } else { "DEMO - DO NOT MERGE" }
    $githubPr = gh pr create -R TeplrGuy/Cardova --base main --head $branch --title $title --body $body
}
gh pr edit $githubPr --add-reviewer '@copilot'

$adoPr = az repos pr list --org https://dev.azure.com/contoso-uni --project Cardova --repository Cardova --source-branch $branch --status active --query '[0].pullRequestId' -o tsv
if (-not $adoPr) {
    $arguments = @(
        'repos', 'pr', 'create',
        '--org', 'https://dev.azure.com/contoso-uni',
        '--project', 'Cardova',
        '--repository', 'Cardova',
        '--source-branch', $branch,
        '--target-branch', 'main',
        '--title', $title,
        '--description', 'DEMO - DO NOT MERGE'
    )
    if ($adoWorkItem) { $arguments += @('--work-items', $adoWorkItem) }
    $adoOutput = az @arguments
    $adoPr = ($adoOutput | ConvertFrom-Json).pullRequestId
}

Write-Host "GitHub PR: $githubPr"
Write-Host "Azure DevOps PR: https://dev.azure.com/contoso-uni/Cardova/_git/Cardova/pullrequest/$adoPr"
