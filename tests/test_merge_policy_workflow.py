import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
BASH = (
    str(Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Git" / "bin" / "bash.exe")
    if os.name == "nt"
    else shutil.which("bash")
)


@pytest.mark.parametrize(
    ("policy_exit", "expected_exit", "expected_route"),
    [(0, 0, "route=auto"), (10, 0, "route=human"), (2, 2, None)],
)
def test_workflow_preserves_merge_policy_exit_status(
    tmp_path, policy_exit, expected_exit, expected_route
):
    if not BASH or not Path(BASH).exists():
        pytest.fail("Bash is required to validate the merge-policy workflow")
    workflow = (ROOT / ".github" / "workflows" / "merge-policy.yml").read_text(
        encoding="utf-8"
    )
    step = workflow.split("      - name: Evaluate\n", 1)[1].split(
        "      - name: Record and act\n", 1
    )[0]
    script = step.split("        run: |\n", 1)[1]
    script = "\n".join(line.removeprefix("          ") for line in script.splitlines())
    script = script.replace("${{ steps.pr.outputs.n }}", "123")
    stub = (
        'python3() { if [ "$1" = "scripts/pr_snapshot.py" ]; then echo "{}"; '
        'else echo "policy result"; return "$POLICY_EXIT"; fi; }\n'
    )
    env = os.environ | {"GITHUB_OUTPUT": "output.txt", "POLICY_EXIT": str(policy_exit)}

    result = subprocess.run(
        [BASH, "-e", "-c", stub + script],
        cwd=tmp_path,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == expected_exit, result.stderr
    output = tmp_path / "output.txt"
    if expected_route is None:
        assert not output.exists()
    else:
        assert output.read_text(encoding="utf-8").strip() == expected_route
