import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize(
    ("target", "fail_ado", "existing", "expected_remotes", "expected_exit"),
    [
        ("github", False, False, ["origin"], 0),
        ("ado", False, False, ["ado"], 0),
        ("both", False, False, ["origin", "ado"], 0),
        (None, False, False, ["origin", "ado"], 0),
        ("both", False, True, ["origin", "ado"], 0),
        ("both", True, False, ["origin", "ado"], 7),
        ("invalid", False, False, [], 2),
    ],
)
@pytest.mark.parametrize("ado_crlf", [False, True])
def test_ship_selects_platforms_without_real_network_calls(
    tmp_path, target, fail_ado, existing, expected_remotes, expected_exit, ado_crlf
):
    bash = shutil.which("bash")
    if os.name == "nt":
        bash = str(Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Git" / "bin" / "bash.exe")
    if not bash or not Path(bash).is_file():
        pytest.skip("Bash is unavailable")

    calls = tmp_path / "calls.txt"
    mocks = tmp_path / "mocks.sh"
    mocks.write_text(
        """
git() {
  printf 'git %s\\n' "$*" >> "$CALLS"
  if [ "$2" = ado ] && [ "$FAIL_ADO" = 1 ]; then return 7; fi
}
gh() {
  printf 'gh %s\\n' "$*" >> "$CALLS"
  case "$1 $2" in
    'pr list') if [ "$EXISTING" != 1 ]; then return; fi ;&
    'pr create')
      if [ "$ADO_CRLF" = 1 ]; then
        printf 'https://github.com/example/repo/pull/42\\r\\n'
      else
        printf 'https://github.com/example/repo/pull/42\\n'
      fi ;;
    'pr edit') ;;
    *) return 1 ;;
  esac
}
az() {
  printf 'az %s\\n' "$*" >> "$CALLS"
  case "$3" in
    list) if [ "$EXISTING" != 1 ]; then return; fi ;&
    create) if [ "$ADO_CRLF" = 1 ]; then printf '42\\r\\n'; else printf '42\\n'; fi ;;
    *) return 1 ;;
  esac
}
""",
        encoding="utf-8", newline="\n",
    )
    env = os.environ.copy()
    env.update(
        BASH_ENV=str(mocks), CALLS=str(calls), FAIL_ADO=str(int(fail_ado)),
        EXISTING=str(int(existing)), ADO_CRLF=str(int(ado_crlf)), PATH=str(tmp_path),
    )
    if target is None:
        env.pop("SHIP_TARGET", None)
    else:
        env["SHIP_TARGET"] = target
    result = subprocess.run(
        [bash, str(ROOT / "scripts" / "ship.sh"), "feature/test", "Test PR", "7", "49"],
        cwd=ROOT, env=env, capture_output=True, text=True, check=False,
    )
    assert result.returncode == expected_exit, result.stderr
    lines = calls.read_text(encoding="utf-8").splitlines() if calls.exists() else []
    assert [line.split()[2] for line in lines if line.startswith("git push ")] == expected_remotes
    assert any(line.startswith("gh pr create ") for line in lines) == (
        "origin" in expected_remotes and not existing
    )
    assert any(line.startswith("az repos pr create ") for line in lines) == (
        "ado" in expected_remotes and not fail_ado and not existing
    )
    if "origin" in expected_remotes:
        assert "gh pr edit https://github.com/example/repo/pull/42 --add-reviewer @copilot" in lines
    if "origin" in expected_remotes and "ado" in expected_remotes:
        assert next(i for i, line in enumerate(lines) if line.startswith("gh pr edit ")) < lines.index(
            "git push ado feature/test"
        )
    if fail_ado:
        assert "GitHub PR: https://github.com/example/repo/pull/42" in result.stdout


@pytest.mark.parametrize(
    ("target", "fail_ado", "existing", "expected_remotes", "expected_exit"),
    [
        ("github", False, False, ["origin"], 0),
        ("ado", False, False, ["ado"], 0),
        ("both", False, False, ["origin", "ado"], 0),
        (None, False, False, ["origin", "ado"], 0),
        ("both", False, True, ["origin", "ado"], 0),
        ("both", True, False, ["origin", "ado"], 7),
        ("invalid", False, False, [], 2),
    ],
)
def test_powershell_ship_selects_platforms_without_real_network_calls(
    tmp_path, target, fail_ado, existing, expected_remotes, expected_exit
):
    shell = shutil.which("pwsh") or shutil.which("powershell")
    if not shell:
        pytest.skip("PowerShell is unavailable")
    calls = tmp_path / "calls.txt"
    env = os.environ.copy()
    env.update(
        CALLS=str(calls),
        FAIL_ADO=str(int(fail_ado)),
        EXISTING=str(int(existing)),
        SHIP_SCRIPT=str(ROOT / "scripts" / "ship.ps1"),
        PATH=str(tmp_path),
    )
    if target is None:
        env.pop("SHIP_TARGET", None)
    else:
        env["SHIP_TARGET"] = target
    script = r"""
function global:git {
    Add-Content -LiteralPath $env:CALLS -Value ("git " + ($args -join " "))
    $global:LASTEXITCODE = if ($args[1] -eq 'ado' -and $env:FAIL_ADO -eq '1') { 7 } else { 0 }
}
function global:gh {
    Add-Content -LiteralPath $env:CALLS -Value ("gh " + ($args -join " "))
    $global:LASTEXITCODE = 0
    if ($args[1] -eq 'list' -and $env:EXISTING -eq '1') {
        'https://github.com/example/repo/pull/42'
    } elseif ($args[1] -eq 'create') {
        'https://github.com/example/repo/pull/42'
    }
}
function global:az {
    Add-Content -LiteralPath $env:CALLS -Value ("az " + ($args -join " "))
    $global:LASTEXITCODE = 0
    if ($args[2] -eq 'list' -and $env:EXISTING -eq '1') { '42' }
    elseif ($args[2] -eq 'create') { '42' }
}
& $env:SHIP_SCRIPT 'feature/test' 'Test PR' '7' '49'
exit $LASTEXITCODE
"""
    result = subprocess.run(
        [shell, "-NoProfile", "-Command", script],
        cwd=ROOT, env=env, capture_output=True, text=True, check=False,
    )
    assert result.returncode == expected_exit, result.stderr
    lines = calls.read_text(encoding="utf-8").splitlines() if calls.exists() else []
    assert [line.split()[2] for line in lines if line.startswith("git push ")] == expected_remotes
    assert any(line.startswith("gh pr create ") for line in lines) == (
        "origin" in expected_remotes and not existing
    )
    assert any(line.startswith("az repos pr create ") for line in lines) == (
        "ado" in expected_remotes and not fail_ado and not existing
    )
    if "origin" in expected_remotes and "ado" in expected_remotes:
        assert next(i for i, line in enumerate(lines) if line.startswith("gh pr edit ")) < lines.index(
            "git push ado feature/test"
        )
    if fail_ado:
        assert "GitHub PR: https://github.com/example/repo/pull/42" in result.stdout


@pytest.mark.parametrize(
    ("failure", "last_call"),
    [
        ("push-origin", "git push origin"),
        ("gh-list", "gh pr list"),
        ("gh-create", "gh pr create"),
        ("gh-edit", "gh pr edit"),
        ("ado-list", "az repos pr list"),
        ("ado-create", "az repos pr create"),
    ],
)
def test_powershell_ship_stops_after_native_command_failure(tmp_path, failure, last_call):
    shell = shutil.which("pwsh") or shutil.which("powershell")
    if not shell:
        pytest.skip("PowerShell is unavailable")
    calls = tmp_path / "calls.txt"
    env = os.environ.copy()
    env.update(
        CALLS=str(calls),
        FAILURE=failure,
        SHIP_TARGET="both",
        SHIP_SCRIPT=str(ROOT / "scripts" / "ship.ps1"),
        PATH=str(tmp_path),
    )
    script = r"""
function global:git {
    Add-Content -LiteralPath $env:CALLS -Value ("git " + ($args -join " "))
    $global:LASTEXITCODE = if ($env:FAILURE -eq "push-$($args[1])") { 7 } else { 0 }
}
function global:gh {
    Add-Content -LiteralPath $env:CALLS -Value ("gh " + ($args -join " "))
    $global:LASTEXITCODE = if ($env:FAILURE -eq "gh-$($args[1])") { 7 } else { 0 }
    if ($args[1] -eq 'create' -and $LASTEXITCODE -eq 0) {
        'https://github.com/example/repo/pull/42'
    }
}
function global:az {
    Add-Content -LiteralPath $env:CALLS -Value ("az " + ($args -join " "))
    $global:LASTEXITCODE = if ($env:FAILURE -eq "ado-$($args[2])") { 7 } else { 0 }
    if ($args[2] -eq 'create' -and $LASTEXITCODE -eq 0) { '42' }
}
& $env:SHIP_SCRIPT 'feature/test' 'Test PR' '7' '49'
exit $LASTEXITCODE
"""
    result = subprocess.run(
        [shell, "-NoProfile", "-Command", script],
        cwd=ROOT, env=env, capture_output=True, text=True, check=False,
    )
    assert result.returncode == 7, result.stderr
    assert calls.read_text(encoding="utf-8").splitlines()[-1].startswith(last_call)
