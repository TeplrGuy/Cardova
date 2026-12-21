"""Merge policy check: which route does this pull request take?

AUTO   = may merge without a person reading the diff (high autonomy only),
HUMAN  = a person reviews and approves.
Reads a PR snapshot (JSON) from --fixture, or from pr_snapshot.py on stdin (--stdin).

Only 'success' counts for a required check: skipped, neutral or pending is not a pass.
Exit code: 0 = AUTO, 10 = HUMAN.
"""
import argparse
import json
import sys

import _policy as P


def evaluate(pr, pol):
    s, m = pol["scope"], pol["merge"]
    reasons = []
    checks = pr.get("checks", {})
    for name in m["required_checks"]:
        st = checks.get(name, "missing")
        if st != "success": reasons.append(f"required check '{name}' is {st}, not success")
    if pr.get("reviewed_sha") != pr.get("head_sha"):
        reasons.append("Copilot code review hasn't reviewed the final commit")
    if pr.get("unresolved_threads", 0): reasons.append(f"{pr['unresolved_threads']} review finding(s) not resolved")
    for f in pr.get("changed_files", []):
        if P.in_paths(f, s["never_paths"]): reasons.append(f"changes {f}: never in scope")
        elif P.in_paths(f, s["security_sensitive"]): reasons.append(f"changes {f}: security-sensitive")
        elif not P.in_paths(f, s["allowed_paths"]): reasons.append(f"changes {f}: outside allowed paths")
    hl = sorted(set(pr.get("labels", [])) & set(m["human_labels"]))
    if hl: reasons.append("labelled " + ", ".join(hl))
    if pr.get("repair_attempts", 0) > pol["repair"]["max_attempts"]: reasons.append("repair attempts over the limit")
    if pr.get("review_rounds", 0) > m["max_review_rounds"]: reasons.append("review rounds over the limit")
    return reasons

def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fixture"); ap.add_argument("--stdin", action="store_true"); ap.add_argument("--level", choices=P.LEVELS)
    a = ap.parse_args(); pol = P.load(a.level)
    if a.stdin:
        pr = json.load(sys.stdin)
    elif a.fixture:
        with open(a.fixture, encoding="utf-8") as source:
            pr = json.load(source)
    else:
        ap.error("use --fixture or --stdin")
    reasons = evaluate(pr, pol)
    print(f"{P.dim('merge policy')} {pr.get('title','pull request')}  [level={pol['level']}]")
    notes = []
    if pol["level"] != "high":
        notes.append(f"{pol['level']} autonomy: a person approves every merge; policy result shown for evidence only")
        if not reasons: notes.append("this PR would be eligible at high autonomy")
        P.verdict("ROUTE: HUMAN", False, reasons, notes); sys.exit(10)
    good = not reasons
    if good: notes.append("work type owner's auto-merge waits for all required checks and approvals on the final commit")
    P.verdict("ROUTE: AUTO (merge on policy)" if good else "ROUTE: HUMAN", good, reasons, notes)
    sys.exit(0 if good else 10)

if __name__ == "__main__": main()
