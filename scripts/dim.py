"""Move the review work type on the autonomy dimmer, and record why.

  python scripts/dim.py --to medium --reason "weakened test got through"

Edits 'level' in docs/factory-policy.toml (commit it as a reviewed PR), appends a line
to docs/factory.md, and prints the platform switches to flip for that level.
It does not change platform settings itself.
"""
import argparse
import datetime
import re

import _policy as P

SWITCHES = {
 "low": ["Pause agent workflows: GitHub `gh aw disable` for triage, review-harness, repair, address-review, issue-from-signals",
         "Azure DevOps: disable the pr-review-harness and agent-repair pipelines",
         "Keep every gate and branch policy on; developers drive agents from VS Code, Copilot CLI or the Copilot app"],
 "medium": ["Turn off auto-merge on open agent PRs: `gh pr merge <n> --disable-auto` (ADO: clear auto-complete)",
            "Swap the ruleset back to platforms/github/ruleset-medium.json (1 approval on every PR); ADO: restore the minimum-reviewers policy",
            "Pause issue-from-signals and switch Azure SRE Agent response plans to Review",
            "Repairs back to the medium list (lint, failing tests in changed code, docs links)"],
 "high": ["Only after the evidence holds: merge policy check required, route:auto enabled",
          "Re-enable repair, address-review and issue-from-signals workflows",
          "Apply platforms/github/ruleset-high.json (owners required only on owned paths); ADO: merge-policy build validation + path-filtered required reviewers"],
}

def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--to", required=True, choices=P.LEVELS); ap.add_argument("--reason", default="human call")
    a = ap.parse_args()
    text = P.POLICY_PATH.read_text(encoding="utf-8")
    old = P.load()["level"]
    P.POLICY_PATH.write_text(re.sub(r'^level\s*=\s*"\w+"', f'level = "{a.to}"', text, count=1, flags=re.MULTILINE), encoding="utf-8")
    log = P.ROOT / "docs" / "factory.md"
    stamp = datetime.date.today().isoformat()
    with open(log, "a", encoding="utf-8") as f: f.write(f"\n- {stamp}: dimmer {old} → {a.to}. Reason: {a.reason}\n")
    arrow = "dim back up" if P.LEVELS.index(a.to) < P.LEVELS.index(old) else "move down the dimmer"
    print(P.warn(f"Dimmer: {old} → {a.to} ({arrow})"))
    print(" Switches to flip now:")
    for s in SWITCHES[a.to]: print("   - " + s)
    print(P.dim(" Recorded in docs/factory.md. Commit both files through a reviewed pull request. Work continues from Git."))

if __name__ == "__main__": main()
