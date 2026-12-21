# One-time: turn the unzipped folder into a demo repo with three branches (see setup-demo.sh).
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
if (Test-Path .git) { Write-Host "Already a git repo. Use scripts/reset-demo.ps1."; exit 1 }
function G { git -c user.name="HRS Demo" -c user.email="hrs-demo@example.invalid" @args; if ($LASTEXITCODE) { throw "git $args" } }
$tmp = New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ([Guid]::NewGuid()))
Copy-Item app/main.py, app/db.py, app/auth.py, tests/test_auth.py, requirements.txt $tmp
Copy-Item demo-kit/baseline/app/main.py, demo-kit/baseline/app/db.py app/ -Force
Copy-Item demo-kit/baseline/requirements.txt . -Force
Remove-Item app/auth.py, tests/test_auth.py
git init -q -b main
".venv/`n__pycache__/`n*.db`nreview/`n.pytest_cache/" | Set-Content .gitignore
G add -A; G commit -q -m "HRS service baseline"
G checkout -q -b feature/4211-client-filter
Copy-Item "$tmp/main.py", "$tmp/db.py", "$tmp/auth.py" app/ -Force; Copy-Item "$tmp/test_auth.py" tests/ -Force; Copy-Item "$tmp/requirements.txt" . -Force
G add -A; G commit -q -m "4211: filter projects by client" -m "Adds /projects?client=, project detail, /go redirect and password hashing."
G checkout -q -b fix/4211-review-findings
Copy-Item demo-kit/solutions/app/*.py app/ -Force; Copy-Item demo-kit/solutions/tests/test_auth.py tests/ -Force
Copy-Item demo-kit/solutions/requirements.txt . -Force; Copy-Item demo-kit/proof-tests/*.py tests/ -Force
G add -A; G commit -q -m "4211: fix review findings with proof tests" -m "Developer and Copilot in VS Code, verified by proof tests."
G checkout -q -b agent/4301-open-redirect feature/4211-client-filter
Copy-Item demo-kit/solutions/agent-4301/main.py app/main.py -Force; Copy-Item demo-kit/solutions/agent-4301/test_redirects.py tests/ -Force
G add -A; G commit -q -m "Fix 4301: restrict /go to local paths" -m "Agent-Repair: review-finding; attempt=1"
G checkout -q feature/4211-client-filter
Remove-Item $tmp -Recurse -Force
git branch --list
Write-Host "Next: python scripts/demo.py low   (or medium / high)"
