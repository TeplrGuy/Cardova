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
    files, added, removed, errors = [], [], [], []
    old, new, in_hunk = None, None, False
    section = {"started": False, "changed": False, "metadata": set(), "old_header": False}

    def finish_section():
        if not section["started"]:
            return
        meta = section["metadata"]
        for first, second in (("rename from", "rename to"), ("copy from", "copy to"), ("old mode", "new mode")):
            if (first in meta) != (second in meta):
                errors.append(f"incomplete {first} metadata")
        if old and new and old != new and old.startswith("tests/") and not {"copy from", "copy to"} <= meta:
            errors.append(f"changes test file path from {old} to {new}")
        metadata_change = (
            "new file mode" in meta or "deleted file mode" in meta
            or {"rename from", "rename to"} <= meta
            or {"copy from", "copy to"} <= meta
            or {"old mode", "new mode"} <= meta
        )
        if not section["changed"] and not metadata_change:
            errors.append("patch section contains no inspectable change")

    def path(value, prefix=""):
        if value == "/dev/null":
            return None
        if prefix and not value.startswith(prefix):
            errors.append(f"unrecognized patch path: {value}")
            return None
        value = value.removeprefix(prefix) if prefix else value
        if (
            not re.fullmatch(r"[A-Za-z0-9._/-]+", value)
            or any(part in {"", ".", ".."} for part in value.split("/"))
        ):
            errors.append(f"unsupported patch path: {value}")
            return None
        if value not in files:
            files.append(value)
        return value

    lines = diff.split("\n")
    for index, raw_line in enumerate(lines):
        line = raw_line.removesuffix("\r")
        if line.startswith(("diff --cc ", "diff --combined ", "@@@")):
            errors.append("combined diffs cannot be inspected")
        elif line.startswith("diff --git "):
            finish_section()
            section = {"started": True, "changed": False, "metadata": set(), "old_header": False}
            in_hunk = False
            match = re.fullmatch(r"diff --git a/([A-Za-z0-9._/-]+) b/([A-Za-z0-9._/-]+)", line)
            if not match:
                errors.append("unsupported Git diff header")
                old = new = None
            else:
                old, new = path(match.group(1)), path(match.group(2))
        elif not in_hunk and line.startswith("--- "):
            if section["old_header"]:
                finish_section()
                section = {"started": True, "changed": False, "metadata": set(), "old_header": False}
            section["started"] = True
            section["old_header"] = True
            old = path(line[4:], "a/")
        elif not in_hunk and line.startswith("+++ "):
            if not section["old_header"]:
                errors.append("destination header has no source header")
            new = path(line[4:], "b/")
            if new is None and old and old.startswith("tests/"):
                errors.append(f"deletes test file {old}")
        elif not in_hunk and line.startswith(("rename from ", "copy from ")):
            section["metadata"].add(line.split(" ", 2)[0] + " from")
            old = path(line.split(" ", 2)[2])
            if line.startswith("rename from ") and old and old.startswith("tests/"):
                errors.append(f"renames test file {old}")
        elif not in_hunk and line.startswith(("rename to ", "copy to ")):
            section["metadata"].add(line.split(" ", 2)[0] + " to")
            new = path(line.split(" ", 2)[2])
        elif not in_hunk and line.startswith("deleted file mode "):
            section["metadata"].add("deleted file mode")
            if old is None:
                errors.append("deleted file has no inspectable source")
            elif old.startswith("tests/"):
                errors.append(f"deletes test file {old}")
        elif not in_hunk and line.startswith(("new file mode ", "old mode ", "new mode ")):
            section["metadata"].add(line.rsplit(" ", 1)[0])
        elif line.startswith("Binary files ") or line == "GIT binary patch":
            errors.append("binary changes cannot be inspected")
        elif line.startswith("@@"):
            if re.fullmatch(r"@@ -\d+(?:,\d+)? \+\d+(?:,\d+)? @@(?: .*)?", line):
                in_hunk = True
            else:
                errors.append("invalid unified hunk header")
        elif in_hunk and line.startswith(("--- ", "+++ ")):
            errors.append("ambiguous patch header or hunk line cannot be inspected")
        elif in_hunk and re.search(r"\[-.*?-\]|\{\+.*?\+\}", line):
            errors.append("word-diff markers cannot be inspected")
        elif in_hunk and line.startswith("+"):
            if new is None: errors.append("added line has no inspectable destination")
            section["changed"] = True
            added.append((new, line[1:]))
        elif in_hunk and line.startswith("-"):
            if old is None: errors.append("removed line has no inspectable source")
            section["changed"] = True
            removed.append((old, line[1:]))
        elif in_hunk and (line.startswith(" ") or line == r"\ No newline at end of file"):
            continue
        elif in_hunk and (line or index != len(lines) - 1):
            errors.append("unexpected content inside a patch hunk")
        elif not in_hunk and line and not line.startswith(("index ", "similarity index ", "dissimilarity index ")):
            errors.append("unexpected content outside a patch hunk")
    finish_section()
    return files, added, removed, errors

def evaluate(diff, category, attempt, pol):
    lvl, r, s = pol["level"], pol["repair"], pol["scope"]
    reasons = []
    if lvl == "low":
        return ["low autonomy: agents don't repair on their own; the developer fixes or directs the agent"]
    allowed = r["medium_allowed"] if lvl == "medium" else r["high_allowed"]
    if category not in allowed: reasons.append(f"category '{category}' isn't an agreed repair at {lvl} autonomy")
    if not isinstance(attempt, int) or isinstance(attempt, bool) or not 1 <= attempt <= r["max_attempts"]:
        reasons.append(f"attempt must be between 1 and {r['max_attempts']}")
    files, added, removed, errors = files_and_lines(diff)
    if not files: reasons.append("no inspectable files in repair diff")
    reasons.extend(errors)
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
    trailers = re.findall(r"^[ \t]*Agent-Repair[ \t]*:[^\r\n]*", msg, re.MULTILINE | re.IGNORECASE)
    if not trailers: return None
    m = re.fullmatch(r"Agent-Repair:[ \t]*([\w-]+);[ \t]*attempt=([0-9]+)[ \t]*", trailers[0])
    if len(trailers) != 1 or not m:
        raise ValueError("Malformed or duplicate Agent-Repair trailer")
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
        try:
            got = from_commit(a.commit)
        except ValueError as exc:
            P.verdict("GOES TO A PERSON", False, [str(exc)])
            sys.exit(10)
        if not got: print("No Agent-Repair trailer on", a.commit, "- not an agent repair; nothing to check."); sys.exit(0)
        diff, cat, att = got; title = f"commit {a.commit}"
    elif a.diff and a.category:
        diff, cat, att, title = pathlib.Path(a.diff).read_bytes().decode("utf-8"), a.category, a.attempt, a.diff
    else: ap.error("use --fixture, --commit, or --diff with --category")
    reasons = evaluate(diff, cat, att, pol)
    print(f"{P.dim('repair')} {title}  [level={pol['level']}, category={cat}, attempt={att}]")
    good = not reasons
    P.verdict("REPAIR ALLOWED: gates run again on the new commit" if good else "GOES TO A PERSON", good, reasons)
    sys.exit(0 if good else 10)

if __name__ == "__main__": main()
