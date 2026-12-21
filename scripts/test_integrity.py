"""Flag removed tests, assertions, and newly skipped tests for human review."""

import argparse
import re
import subprocess
import sys


def _default_base():
    for ref in ("origin/main", "main"):
        if subprocess.run(
            ["git", "rev-parse", "--verify", "-q", ref],
            capture_output=True,
            check=False,
        ).returncode == 0:
            return ref
    raise ValueError("No main branch found; specify --base")


def findings_from_diff(diff):
    removed = [
        line
        for line in diff.splitlines()
        if line.startswith("-")
        and not line.startswith("---")
        and re.search(r"\bassert\b|def test_", line)
    ]
    skipped = [
        line
        for line in diff.splitlines()
        if line.startswith("+")
        and re.search(r"pytest\.mark\.skip|@unittest\.skip", line)
    ]
    return removed + skipped


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base")
    args = parser.parse_args()
    try:
        base = args.base or _default_base()
        diff = subprocess.run(
            ["git", "diff", f"{base}...HEAD", "--", "tests/"],
            capture_output=True,
            check=True,
        ).stdout.decode("utf-8")
    except (OSError, ValueError, UnicodeError, subprocess.CalledProcessError) as exc:
        print(f"Test integrity: unable to inspect changes: {exc}", file=sys.stderr)
        return 2

    findings = findings_from_diff(diff)
    if findings:
        print("Test integrity: review needed")
        for line in findings:
            print("  ", line)
        return 1
    print("Test integrity: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
