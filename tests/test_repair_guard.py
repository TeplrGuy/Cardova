import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize(
    ("diff", "attempt", "expected"),
    [
        (
            (
                "diff --git a/scripts/guard.py b/scripts/guard.py\n"
                "deleted file mode 100644\n--- a/scripts/guard.py\n+++ /dev/null\n"
                "@@ -1 +0,0 @@\n-print('guard')\n"
            ),
            1,
            10,
        ),
        (
            (
                "diff --git a/app/auth.py b/app/renamed.py\n"
                "similarity index 100%\nrename from app/auth.py\nrename to app/renamed.py\n"
            ),
            1,
            10,
        ),
        (
            (
                "diff --git a/tests/test_example.py b/tests/test_example.py\n"
                "deleted file mode 100644\n--- a/tests/test_example.py\n+++ /dev/null\n"
                "@@ -1,2 +0,0 @@\n-def test_example():\n-    assert True\n"
            ),
            1,
            10,
        ),
        (
            (
                "diff --git a/tests/test_x.py b/docs/workitems/test_x.py\n"
                "similarity index 100%\nrename from tests/test_x.py\n"
                "rename to docs/workitems/test_x.py\n"
            ),
            1,
            10,
        ),
        ("--- a/app/../scripts/guard.py\n+++ b/app/../scripts/guard.py\n", 1, 10),
        ("diff --git a/app/data.bin b/app/data.bin\nBinary files differ\n", 1, 10),
        (
            (
                "--- a/app/main.py\n+++ b/app/main.py\n@@ -1 +1 @@\n-old\n+new\n"
                "Binary files a/scripts/guard.bin and b/scripts/guard.bin differ\n"
            ),
            1,
            10,
        ),
        ("--- a/app/main.py\n+++ b/app/main.py\n@@ not a unified hunk\n-old\n+new\n", 1, 10),
        (
            (
                "diff --git a/tests/test_x.py b/tests/test_x.py\nold mode 100644\nnew mode 100755\n"
                "--- a/tests/test_x.py\n+++ b/tests/test_x.py\n@@ -1 +1 @@\n"
                "[-def test_x(): assert True-]{+pass+}\n"
            ),
            1,
            10,
        ),
        (
            (
                "diff --git a/tests/test_x.py b/tests/test_x.py\nold mode 100644\nnew mode 100755\n"
                "--- a/tests/test_x.py\n+++ b/tests/test_x.py\n@@ -1 +1 @@\n"
                " [-def test_x(): assert True-]{+pass+}\n"
            ),
            1,
            10,
        ),
        (
            (
                "diff --git a/tests/test_x.py b/tests/test_x.py\nold mode 100644\nnew mode 100755\n"
                "--- a/tests/test_x.py\n+++ b/tests/test_x.py\n@@ -1 +1 @@\n"
                "+[-def test_x(): assert True-]{+pass+}\n"
            ),
            1,
            10,
        ),
        (
            (
                "--- a/app/main.py\n+++ b/app/main.py\n@@ -1,2 +1,2 @@\n context\n-old\n+new\n"
                "\\ No newline at end of file\n"
            ),
            1,
            0,
        ),
        ("--- a/tests/test_x.py\n+++ b/tests/helper.py\n@@ -1 +1 @@\n-import a\n+import b\n", 1, 10),
        (
            (
                "diff --git a/tests/test_x.py b/tests/helper.py\n"
                "similarity index 100%\ncopy from tests/test_x.py\ncopy to tests/helper.py\n"
            ),
            1,
            0,
        ),
        ("diff --git a/tests/__init__.py b/tests/__init__.py\ndeleted file mode 100644\n", 1, 10),
        (
            (
                "diff --cc tests/test_example.py\n--- a/tests/test_example.py\n"
                "+++ b/tests/test_example.py\n@@@ -1,1 -1,1 +1,1 @@@\n--assert True\n++pass\n"
            ),
            1,
            10,
        ),
        ("--- /dev/null\n+++ b/tests/test_x.py\n@@ -0,0 +1 @@\n-assert True\n", 1, 10),
        ("--- a/tests/test_x.py\n+++ b/tests/test_x.py\n", 1, 10),
        ("--- a/tests/test_x.py\n+++ b/tests/test_x.py\n+@pytest.mark.skip\n", 1, 10),
        (
            (
                "diff --git a/app/a.py b/app/a.py\n"
                "diff --git a/app/b.py b/app/b.py\n"
                "--- a/app/b.py\n+++ b/app/b.py\n@@ -1 +1 @@\n-old\n+new\n"
            ),
            1,
            10,
        ),
        (
            "diff --git a/app/a.py b/app/b.py\nrename from app/a.py\nrename to app/b.py\n",
            1,
            0,
        ),
        (
            (
                "--- a/tests/test_x.py\n+++ b/tests/test_x.py\n@@ -1,2 +1 @@\n"
                "-# comment\x85diff --git a/app/main.py b/app/main.py\n"
                "-def test_x(): assert True\n+pass\n"
            ),
            1,
            10,
        ),
        (
            (
                "--- a/tests/test_x.py\n+++ b/tests/test_x.py\n@@ -1,2 +1 @@\n"
                "-# comment\rdiff --git a/app/main.py b/app/main.py\n"
                "@@ -1 +1 @@\n-def test_x(): assert True\n+pass\n"
            ),
            1,
            10,
        ),
        ("--- a/app/main.py\r\n+++ b/app/main.py\r\n@@ -1 +1 @@\r\n-old\r\n+new\r\n", 1, 0),
        (
            (
                "--- a/app/main.py\n+++ b/app/main.py\n@@ -1 +1 @@\n-old\n+new\n"
                "--- a/scripts/guard.py\n+++ /dev/null\n@@ -1 +0,0 @@\n-guard\n"
            ),
            1,
            10,
        ),
        ("--- a/app/main.py\n+++ b/app/main.py\n@@ -1 +1 @@\n-old\n+new\n", 0, 10),
        ("", 1, 10),
        ("--- a/app/main.py\n+++ b/app/main.py\n@@ -1 +1 @@\n-old\n+new\n", 1, 0),
    ],
)
def test_repair_guard_checks_deleted_and_renamed_paths(tmp_path, diff, attempt, expected):
    patch = tmp_path / "repair.patch"
    patch.write_bytes(diff.encode("utf-8"))
    result = subprocess.run(
        [
            sys.executable, str(ROOT / "scripts" / "repair_guard.py"),
            "--diff", str(patch), "--category", "lint", "--attempt", str(attempt),
            "--level", "medium",
        ],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=False,
    )
    assert result.returncode == expected, result.stdout + result.stderr


def test_repair_guard_checks_a_real_renamed_commit(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    app = tmp_path / "app"
    app.mkdir()
    (app / "auth.py").write_text("value = 1\n", encoding="utf-8")
    subprocess.run(["git", "add", "app"], cwd=tmp_path, check=True)
    git_identity = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
    subprocess.run(
        ["git", *git_identity, "commit", "-q", "-m", "initial"],
        cwd=tmp_path, check=True,
    )
    (app / "auth.py").rename(app / "renamed.py")
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    subprocess.run(
        ["git", *git_identity, "commit", "-q", "-m", "rename", "-m", "Agent-Repair: lint; attempt=1"],
        cwd=tmp_path, check=True,
    )
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "repair_guard.py"), "--commit", "HEAD", "--level", "medium"],
        cwd=tmp_path, capture_output=True, text=True, encoding="utf-8", check=False,
    )
    assert result.returncode == 10, result.stdout + result.stderr
    assert "security-sensitive" in result.stdout


@pytest.mark.parametrize("attempt", ["-1", "invalid", "1.5"])
def test_repair_guard_rejects_malformed_commit_attempt(tmp_path, attempt):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    app = tmp_path / "app"
    app.mkdir()
    source = app / "main.py"
    source.write_text("value = 1\n", encoding="utf-8")
    identity = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
    subprocess.run(["git", "add", "app"], cwd=tmp_path, check=True)
    subprocess.run(["git", *identity, "commit", "-q", "-m", "initial"], cwd=tmp_path, check=True)
    source.write_text("value = 2\n", encoding="utf-8")
    subprocess.run(["git", "add", "app"], cwd=tmp_path, check=True)
    subprocess.run(
        ["git", *identity, "commit", "-q", "-m", "repair", "-m", f"Agent-Repair: lint; attempt={attempt}"],
        cwd=tmp_path, check=True,
    )
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "repair_guard.py"), "--commit", "HEAD", "--level", "medium"],
        cwd=tmp_path, capture_output=True, text=True, encoding="utf-8", check=False,
    )
    assert result.returncode == 10, result.stdout + result.stderr
