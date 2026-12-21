"""Guided demo runner: python scripts/demo.py low|medium|high [--act N | --only N] [--no-pause]

Runs the deterministic parts in the terminal and tells you when to switch to the live
feature (VS Code, Copilot CLI, GitHub or Azure DevOps). Each act has a fallback.
Full run of show: docs/demos/DEMO-<LEVEL>.md
"""
import argparse
import importlib
import os
import shlex
import subprocess
import sys
import textwrap

import _policy as P

ROOT = P.ROOT
PY = shlex.quote(sys.executable)

def run(cmd, level):
    print(P.dim("$ " + cmd.replace(PY + " ", "python ")))
    env = dict(os.environ, FACTORY_LEVEL=level)
    result = subprocess.run(cmd, shell=True, cwd=ROOT, env=env, check=False)
    if result.returncode:
        print(P.warn(f"  Command exited with status {result.returncode}."))

ACTS = {
 "low": ("Low autonomy · gates and context, developer at the keyboard", [
   ("The reviewer reads what the team knows", "Instructions, lens skills, threat model and work item travel with the repo.", [
     ("run", "git --no-pager ls-files .github docs/threat-model.md docs/workitems/4211.md docs/factory-policy.toml"),
     ("run", "git --no-pager diff --stat main...feature/4211-client-filter")]),
   ("Lens ensemble review in the IDE", "Five specialist lenses on two model families, in parallel, then verify and aggregate.", [
     ("live", ("VS Code Chat › agent picker › review-orchestrator › 'review my changes against main'\n"
               "or headless: scripts/review-local.sh (Copilot CLI with an allow/deny tool sandbox)")),
     ("fallback", "demo-kit/recordings/low-evidence-bundle.md")]),
   ("/security-review with AI secret detection", "A dedicated security agent with secret scanning on the full change.", [
     ("live", "VS Code Chat or Copilot CLI: /security-review\n(secret detection: .vscode/settings.json, or /settings aiSecretDetection on in the CLI)")]),
   ("Every finding proves itself", "review-verify turns findings into failing tests; unproven findings are labelled, not dropped.", [
     ("run", f"{PY} -m pytest demo-kit/proof-tests -q -p no:cacheprovider || true"),
     ("say", "9 failing proof tests prove 8 planted issues; the old dependency is the dependency-review gate's job. Now the fixed branch:"),
     ("run", "git switch -q fix/4211-review-findings && " + f"{PY} -m pytest -q -p no:cacheprovider || true")]),
   ("Gates nobody can skip", "Tests and test integrity before push; a changed expectation goes to a person.", [
     ("run", "git switch -q fix/4211-review-findings && " + f"{PY} scripts/test_integrity.py --base feature/4211-client-filter || true"),
     ("say", "The MD5 test had to change: the gate flags it so a maintainer accepts it in the PR."),
     ("run", "git switch -q feature/4211-client-filter")]),
   ("The weekly review closes the loop", "Every PR-only finding becomes an eval case; escape rate by lens shows what to fix next.", [
     ("run", f"{PY} scripts/escape_rate.py demo-kit/fixtures/sample-week-01-single-pass.csv"),
     ("run", f"{PY} scripts/escape_rate.py demo-kit/fixtures/sample-week-06-ensemble.csv"),
     ("run", "head -3 evals/escaped-findings.jsonl")]),
 ]),
 "medium": ("Medium autonomy · people write issues, agents triage, implement and review, a person merges", [
   ("Triage decides what an agent may take", "Rules from the factory policy: testable criteria, priority, paths.", [
     ("run", " ; ".join(f"{PY} scripts/triage_check.py docs/workitems/{w}.md" for w in ("4214", "4216", "4217", "4301")))]),
   ("Ready issues go to Copilot cloud agent", "The issue form, triage workflow and assignment run without a person in between.", [
     ("live", ("GitHub: open an issue from the 'Bug fix' form › issue-triage labels it ready-for-agent and assigns Copilot\n"
               "Azure DevOps: work item 4214 › developer starts Copilot from VS Code with the Azure DevOps MCP server"))]),
   ("The agent PR is reviewed three ways", "Copilot code review, the lens review harness and the required gates.", [
     ("run", "git --no-pager diff --stat feature/4211-client-filter agent/4301-open-redirect"),
     ("live", ("GitHub: PR › Copilot code review (Balanced/Max) + review-harness comments + gates\n"
               "Azure DevOps: PR › Copilot reviewer (branch policy) + pr-review-harness pipeline thread")),
     ("fallback", "demo-kit/recordings/medium-agent-pr.md")]),
   ("Repairs inside agreed limits", "Agents may fix lint and failing tests in changed code, twice. Never gates, tests or workflows.", [
     ("run", " ; ".join(f"{PY} scripts/repair_guard.py --fixture demo-kit/fixtures/repairs/{r}.json"
                        for r in ("r1-lint", "r2-weaken-test", "r3-skip", "r4-review-finding", "r7-edit-gate")))]),
   ("A person approves the merge", "Policy is evaluated and recorded as evidence, but a maintainer still approves.", [
     ("run", f"{PY} scripts/merge_policy.py --fixture demo-kit/fixtures/prs/p1-in-policy.json")]),
 ]),
 "high": ("High autonomy · agents also create issues, repair review findings and merge on policy", [
   ("Signals become issues", "Code scanning, Dependabot and incidents open well-formed issues with their source.", [
     ("live", "GitHub: Actions › issue-from-signals (agentic workflow) › Run › new issue 'Open redirect in /go'"),
     ("run", f"{PY} scripts/triage_check.py docs/workitems/4301.md")]),
   ("Review findings are repaired in bounds", "Allowed categories, attempt limits, never security-sensitive paths.", [
     ("run", f"{PY} scripts/repair_guard.py --commit agent/4301-open-redirect"),
     ("run", " ; ".join(f"{PY} scripts/repair_guard.py --fixture demo-kit/fixtures/repairs/{r}.json"
                        for r in ("r5-auth-finding", "r6-third-attempt")))]),
   ("Merge on policy", "Only success counts; the final commit must be reviewed; owned paths still need their owner.", [
     ("run", " ; ".join(f"{PY} scripts/merge_policy.py --fixture demo-kit/fixtures/prs/{p}.json"
                        for p in ("p1-in-policy", "p2-security-path", "p3-stale-review", "p4-skipped-scan")))]),
   ("Dim back up in one command", "A security finding, weakened test, eval regression or cost spike moves the dimmer down.", [
     ("run", f"{PY} scripts/dim.py --to medium --reason 'weakened test reached main (demo)'"),
     ("run", "git --no-pager diff --stat -- docs/ && git checkout -q -- docs/")]),
   ("Operations close the loop", "Azure SRE Agent runs approved runbooks and files incidents back as issues.", [
     ("live", "Azure SRE Agent › response plan for hrs-service › mode: Review (medium) or Autonomous for listed runbooks (high)")]),
 ]),
}

def banner(t, c="36;1"): print("\n" + P.c("━" * 78, c) + "\n" + P.c(t, c) + "\n" + P.c("━" * 78, c))

def main():
    sys.stdout.reconfigure(line_buffering=True)
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("level", choices=P.LEVELS); ap.add_argument("--act", type=int, default=1)
    ap.add_argument("--no-pause", action="store_true")
    ap.add_argument("--only", type=int, help="run just this act")
    a = ap.parse_args()
    title, acts = ACTS[a.level]
    banner(title, "35;1")
    try:
        importlib.import_module("flask")
        importlib.import_module("pytest")
    except ImportError:
        print(P.warn("  Tip: pip install -r requirements.txt so the test acts run."))
    for i, (name, line, steps) in enumerate(acts, 1):
        if i < a.act or (a.only and i != a.only): continue
        banner(f"Act {i} of {len(acts)} · {name}")
        print("  " + line)
        for kind, body in steps:
            if kind == "run": run(body, a.level)
            elif kind == "live":
                print(P.warn("  ▶ LIVE")); print(textwrap.indent(body, "    "))
            elif kind == "fallback": print(P.dim(f"  fallback: open {body}"))
            elif kind == "say": print(P.ok("  " + body))
        if not a.no_pause and not a.only and i < len(acts):
            input(P.dim("\n  [Enter] next act "))
    banner("End of the " + a.level + " demo", "35;1")

if __name__ == "__main__": main()
