"""Fails if the change deletes or skips tests or removes assertions, compared with origin/main (or main).
A review signal, not proof: a maintainer can accept a flagged change."""
import re
import subprocess
import sys


def _default_base():
    for ref in ("origin/main", "main"):
        if subprocess.run(["git", "rev-parse", "--verify", "-q", ref], capture_output=True, check=False).returncode == 0:
            return ref
    return "HEAD"
base = sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv else _default_base()
diff = subprocess.run(["git", "diff", f"{base}...HEAD", "--", "tests/"], capture_output=True, text=True, check=True).stdout
removed = [l for l in diff.splitlines() if l.startswith("-") and not l.startswith("---") and re.search(r"\bassert\b|def test_", l)]
skipped = [l for l in diff.splitlines() if l.startswith("+") and re.search(r"pytest\.mark\.skip|@unittest\.skip", l)]
if removed or skipped:
    print("Test integrity: review needed")
    for l in removed + skipped: print("  ", l)
    sys.exit(1)
print("Test integrity: OK")
