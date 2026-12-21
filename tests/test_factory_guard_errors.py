import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize(
    "arguments",
    [
        ["test_integrity.py", "--base", "missing-review-base"],
        ["repair_guard.py", "--commit", "missing-review-commit"],
    ],
)
def test_guard_fails_closed_when_git_reference_is_invalid(arguments):
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / arguments[0]), *arguments[1:]],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode != 0
