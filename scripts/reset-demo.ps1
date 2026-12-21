# Between rehearsals: back to the developer's branch, policy back to low, scratch files removed.
Set-Location (Join-Path $PSScriptRoot "..")
git checkout -q -f feature/4211-client-filter
git clean -fdq -e .venv
git branch -D demo/live 2>$null
Write-Host "Reset: on feature/4211-client-filter"
