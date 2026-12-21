$ErrorActionPreference = "Stop"
if ($args.Count -lt 2) {
    [Console]::Error.WriteLine('Usage: scripts/ship.ps1 <branch> "<PR title>" [<github-issue-number>] [<ado-work-item-id>]')
    exit 2
}

$branch = $args[0]
$title = $args[1]
$githubIssue = if ($args.Count -gt 2) { $args[2] } else { $null }
$adoWorkItem = if ($args.Count -gt 3) { $args[3] } else { $null }
$target = if ($env:SHIP_TARGET) { $env:SHIP_TARGET } else { 'both' }

if ($target -cnotin @('github', 'ado', 'both')) {
    [Console]::Error.WriteLine('SHIP_TARGET must be github, ado, or both')
    exit 2
}

if ($target -in @('github', 'both')) {
    git push origin $branch
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    $githubPr = gh pr list -R TeplrGuy/Cardova --head $branch --state open --json number,url -q '.[0].url // empty'
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    if (-not $githubPr) {
        $body = if ($githubIssue) { "Fixes #$githubIssue. DEMO - DO NOT MERGE" } else { "DEMO - DO NOT MERGE" }
        $githubPr = gh pr create -R TeplrGuy/Cardova --base main --head $branch --title $title --body $body
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }
    if (-not $githubPr) {
        [Console]::Error.WriteLine('GitHub did not return a PR URL')
        exit 1
    }
    Write-Host "GitHub PR: $githubPr"
    gh pr edit $githubPr --add-reviewer '@copilot'
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

if ($target -in @('ado', 'both')) {
    git push ado $branch
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    $adoPr = az repos pr list --org https://dev.azure.com/contoso-uni --project Cardova --repository Cardova --source-branch $branch --status active --query '[0].pullRequestId' -o tsv
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    if (-not $adoPr) {
        $arguments = @(
            'repos', 'pr', 'create',
            '--org', 'https://dev.azure.com/contoso-uni',
            '--project', 'Cardova',
            '--repository', 'Cardova',
            '--source-branch', $branch,
            '--target-branch', 'main',
            '--title', $title,
            '--description', 'DEMO - DO NOT MERGE',
            '--query', 'pullRequestId', '-o', 'tsv'
        )
        if ($adoWorkItem) { $arguments += @('--work-items', $adoWorkItem) }
        $adoPr = az @arguments
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }
    if ($adoPr -notmatch '^\d+$') {
        [Console]::Error.WriteLine('Azure DevOps did not return a numeric PR ID')
        exit 1
    }

    Write-Host "Azure DevOps PR: https://dev.azure.com/contoso-uni/Cardova/_git/Cardova/pullrequest/$adoPr"
}
