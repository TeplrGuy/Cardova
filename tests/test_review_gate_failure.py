import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize(("pytest_exit", "integrity_exit", "expected"), [(7, 0, 7), (0, 8, 8)])
def test_bash_gate_stops_on_failed_checks(tmp_path, pytest_exit, integrity_exit, expected):
    if os.name == "nt":
        git = shutil.which("git")
        git_bash = Path(git).parent.parent / "bin" / "bash.exe" if git else None
        bash = str(git_bash) if git_bash and git_bash.is_file() else None
    else:
        bash = shutil.which("bash")
    if not bash:
        pytest.skip("Bash is unavailable")
    env = os.environ.copy()
    env.update(
        BASE="main",
        GATE_SCRIPT=str(ROOT / "scripts" / "review-gate.sh"),
        PYTEST_EXIT=str(pytest_exit),
        INTEGRITY_EXIT=str(integrity_exit),
    )
    script = (
        'if command -v cygpath >/dev/null; then GATE_SCRIPT=$(cygpath -u "$GATE_SCRIPT"); fi; '
        'PATH=/no-external-commands; export PATH; '
        'git() { return 0; }; '
        'python3() { if [ "$1" = "-m" ]; then return "$PYTEST_EXIT"; '
        'else return "$INTEGRITY_EXIT"; fi; }; '
        'source "$GATE_SCRIPT"'
    )
    result = subprocess.run(
        [bash, "-c", script], cwd=tmp_path, env=env, capture_output=True, text=True, check=False,
    )
    assert result.returncode == expected, result.stderr
    assert "== 2. Scope" not in result.stdout


def test_bash_gate_does_not_skip_requested_headless_review(tmp_path):
    if os.name == "nt":
        git = shutil.which("git")
        git_bash = Path(git).parent.parent / "bin" / "bash.exe" if git else None
        bash = str(git_bash) if git_bash and git_bash.is_file() else None
    else:
        bash = shutil.which("bash")
    if not bash:
        pytest.skip("Bash is unavailable")
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    review = scripts / "review-local.sh"
    review.write_text('#!/bin/bash\nprintf invoked > "$REVIEW_MARKER"\nexit 9\n', encoding="utf-8", newline="\n")
    review.chmod(0o755)
    marker = tmp_path / "review-ran"
    env = os.environ.copy()
    env.update(
        BASE="main",
        GATE_HEADLESS="1",
        GATE_SCRIPT=str(ROOT / "scripts" / "review-gate.sh"),
        REVIEW_MARKER=str(marker),
    )
    script = (
        'if command -v cygpath >/dev/null; then GATE_SCRIPT=$(cygpath -u "$GATE_SCRIPT"); fi; '
        'PATH=/no-external-commands; export PATH; '
        'git() { return 0; }; python3() { return 0; }; '
        'grep() { return 1; }; sort() { return 0; }; '
        'source "$GATE_SCRIPT"'
    )
    result = subprocess.run(
        [bash, "-c", script], cwd=tmp_path, env=env, capture_output=True, text=True, check=False,
    )
    assert result.returncode == 9, result.stderr
    assert marker.exists()
