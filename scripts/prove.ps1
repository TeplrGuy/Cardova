$ErrorActionPreference = "Stop"
if ($args.Count -ne 2) {
    Write-Error 'Usage: scripts/prove.ps1 <scenario-id> <branch>'
    exit 2
}

$scenario = $args[0]
$branch = $args[1]
$tmp = Join-Path ([IO.Path]::GetTempPath()) "prove-$scenario"
if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
git worktree add --detach $tmp $branch

$archive = Join-Path ([IO.Path]::GetTempPath()) "prove-$scenario.tar"
git archive demo/answers "demo-kit/scenarios/$scenario/proof" -o $archive
tar -xf $archive -C $tmp
Remove-Item $archive -Force
New-Item -ItemType Directory -Force -Path (Join-Path $tmp tests) | Out-Null
Get-ChildItem (Join-Path $tmp "demo-kit/scenarios/$scenario/proof") -Filter *.py |
    Copy-Item -Destination (Join-Path $tmp tests)

$proofFiles = @(
    Get-ChildItem (Join-Path $tmp tests) -Filter "test_proof_${scenario}_*.py" |
        Select-Object -ExpandProperty FullName
)

Push-Location $tmp
$arguments = @('-3', '-m', 'pytest', '-q') + $proofFiles
py @arguments
$failedStatus = $LASTEXITCODE
Pop-Location
if ($failedStatus -eq 0) {
    git worktree remove --force $tmp
    throw "Expected the planted scenario to FAIL"
}
Write-Host "Planted branch: expected FAIL (confirmed)"

$patch = git show "demo/answers:demo-kit/scenarios/$scenario/solution.patch"
$patchPath = Join-Path ([IO.Path]::GetTempPath()) "prove-$scenario.patch"
Set-Content -Encoding ascii $patchPath $patch
git -C $tmp apply $patchPath
Remove-Item $patchPath -Force

Push-Location $tmp
$proofFiles = @(
    Get-ChildItem (Join-Path $tmp tests) -Filter "test_proof_${scenario}_*.py" |
        Select-Object -ExpandProperty FullName
)
$arguments = @('-3', '-m', 'pytest', '-q') + $proofFiles
py @arguments
$passedStatus = $LASTEXITCODE
Pop-Location
git worktree remove --force $tmp
if ($passedStatus -ne 0) { throw "Expected the solution to PASS" }
Write-Host "Applied solution: expected PASS (confirmed)"
