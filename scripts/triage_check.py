"""Deterministic triage check for a work item (Markdown).

The triage agent proposes; this script decides what a script can check exactly:
required sections, testable criteria, priority and scope. Used locally, in the
Azure DevOps review pipeline and in the GitHub assignment workflow.

Exit code: 0 = ready for an agent, 10 = needs a person, 2 = usage error.
"""
import argparse
import pathlib
import re
import sys

import _policy as P


def parse(text):
    sections, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"^#{2,3}\s+(.*?)\s*$", line) or re.match(r"^\*\*(.+?)\*\*\s*$", line)
        if m: cur = m.group(1).strip().rstrip(":"); sections[cur] = []; continue
        if cur: sections[cur].append(line)
    meta = dict(re.findall(r"^(Priority|Likely files|Source|Spec approved by)\s*:\s*(.+)$", text, re.MULTILINE | re.IGNORECASE))
    meta = {k.lower(): v.strip() for k, v in meta.items()}
    return sections, meta

def check(path, policy):
    text = pathlib.Path(path).read_text(encoding="utf-8")
    sections, meta = parse(text)
    reasons = []
    for req in policy["triage"]["required_sections"]:
        body = [l for l in sections.get(req, []) if l.strip()]
        if not body: reasons.append(f"missing or empty section: {req}")
    crit = [l for l in sections.get("Acceptance criteria", []) if re.match(r"^\s*(\d+\.|[-*])\s+\S", l)]
    if len(crit) < policy["triage"]["min_criteria"]:
        reasons.append("acceptance criteria are not a list of testable statements")
    vague = [l for l in crit if re.search(r"\b(should work|as expected|better|properly|etc\.?)\b", l, re.IGNORECASE)]
    if vague: reasons.append(f"{len(vague)} acceptance criteria not testable (e.g. 'as expected')")
    prio = meta.get("priority", "").lower()
    if prio in policy["triage"]["blocked_priorities"]: reasons.append(f"priority {prio} always goes to a person")
    files = [f.strip() for f in meta.get("likely files", "").split(",") if f.strip()]
    for f in files:
        if P.in_paths(f, policy["scope"]["never_paths"]): reasons.append(f"likely file {f} is never in scope for agents")
        elif P.in_paths(f, policy["scope"]["security_sensitive"]): reasons.append(f"likely file {f} is security-sensitive: spec review by a person")
    if policy["level"] == "high" and meta.get("source", "person").lower() != "person" and not meta.get("spec approved by"):
        notes_extra = ["agent-created issue: triage drafts the spec; eligibility still decided by these rules"]
    else:
        notes_extra = []
    return reasons, crit, notes_extra

def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("workitem"); ap.add_argument("--level", choices=P.LEVELS)
    a = ap.parse_args(); pol = P.load(a.level)
    reasons, crit, extra = check(a.workitem, pol)
    print(f"{P.dim('triage')} {a.workitem}  [level={pol['level']}]")
    notes = [f"{len(crit)} acceptance criteria found"] + extra
    if pol["level"] == "low":
        notes.append("low autonomy: advisory only; the developer decides and drives the agent")
    good = not reasons
    P.verdict("READY FOR AN AGENT" if good else "NEEDS A PERSON", good, reasons, notes)
    sys.exit(0 if good else 10)

if __name__ == "__main__": main()
