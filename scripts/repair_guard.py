"""Deterministic guard for agent repairs: agents fix code, not gates.

Checks a proposed repair (a diff) against docs/factory-policy.toml:
level allows repairs, category allowed for the level, attempt limit,
paths in scope, no security-sensitive paths, no removed assertions or tests,
no added skip/ignore markers.

Input: --fixture repairs/x.json  |  --diff file.patch --category C --attempt N
       |  --commit REF  (reads the 'Agent-Repair: <category>; attempt=<n>' trailer)
Exit code: 0 = allowed, 10 = goes to a person.
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys

import _policy as P


def files_and_lines(diff):
    files, added, removed, cur = [], [], [], None
    for line in diff.splitlines():
        if line.startswith("+++ "):
            cur = line[4:].removeprefix("b/").strip()
            if cur != "/dev/null": files.append(cur)
        elif line.startswith("--- "): continue
        elif line.startswith("+"): added.append((cur, line[1:]))
        elif line.startswith("-"): removed.append((cur, line[1:]))
    return files, added, removed

def evaluate(diff, category, attempt, pol):
    lvl, r, s = pol["level"], pol["repair"], pol["scope"]
    reasons = []
    if lvl == "low":
        return ["low autonomy: agents don't repair on their own; the developer fixes or directs the agent"]
    allowed = r["medium_allowed"] if lvl == "medium" else r["high_allowed"]
    if category not in allowed: reasons.append(f"category '{category}' isn't an agreed repair at {lvl} autonomy")
    if attempt > r["max_attempts"]: reasons.append(f"attempt {attempt} exceeds the limit of {r['max_attempts']}")
    files, added, removed = files_and_lines(diff)
    for f in files:
        if P.in_paths(f, s["never_paths"]): reasons.append(f"touches {f}: never in scope (workflows, rules, scripts, dependencies)")
        elif P.in_paths(f, s["security_sensitive"]): reasons.append(f"touches {f}: security-sensitive, a person decides")
        elif not P.in_paths(f, s["allowed_paths"]): reasons.append(f"touches {f}: outside allowed paths")
    for f, l in removed:
        if f and f.startswith("tests/") and re.search(r"\bassert\b|def test_", l):
            reasons.append(f"removes a test or assertion in {f}: changing what a test expects is a person's decision")
            break
    for f, l in added:
        for pat in r["forbidden_added"]:
            if pat in l: reasons.append(f"adds '{pat}' in {f}: no skips or ignore rules to get green"); break
    return reasons

def from_commit(ref):
    msg = subprocess.run(["git", "log", "-1", "--format=%B", ref], capture_output=True, check=True).stdout.decode("utf-8")
    m = re.search(r"^Agent-Repair:\s*([\w-]+);\s*attempt=(\d+)", msg, re.MULTILINE)
    if not m: return None
    diff = subprocess.run(["git", "diff", f"{ref}~1", ref], capture_output=True, check=True).stdout.decode("utf-8")
    return diff, m.group(1), int(m.group(2))

def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fixture"); ap.add_argument("--diff"); ap.add_argument("--category")
    ap.add_argument("--attempt", type=int, default=1); ap.add_argument("--commit"); ap.add_argument("--level", choices=P.LEVELS)
    a = ap.parse_args(); pol = P.load(a.level)
    if a.fixture:
        with open(a.fixture, encoding="utf-8") as source:
            fx = json.load(source)
        diff, cat, att, title = fx["diff"], fx["category"], fx["attempt"], fx.get("title", a.fixture)
    elif a.commit:
        got = from_commit(a.commit)
        if not got: print("No Agent-Repair trailer on", a.commit, "- not an agent repair; nothing to check."); sys.exit(0)
        diff, cat, att = got; title = f"commit {a.commit}"
    elif a.diff and a.category:
        diff, cat, att, title = pathlib.Path(a.diff).read_text(encoding="utf-8"), a.category, a.attempt, a.diff
    else: ap.error("use --fixture, --commit, or --diff with --category")
    reasons = evaluate(diff, cat, att, pol)
    print(f"{P.dim('repair')} {title}  [level={pol['level']}, category={cat}, attempt={att}]")
    good = not reasons
    P.verdict("REPAIR ALLOWED: gates run again on the new commit" if good else "GOES TO A PERSON", good, reasons)
    sys.exit(0 if good else 10)

if __name__ == "__main__": main()
