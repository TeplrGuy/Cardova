"""Build the merge-policy snapshot for a live GitHub pull request using the gh CLI.

Usage: python scripts/pr_snapshot.py <pr-number> | python scripts/merge_policy.py --stdin
Maps check run names to policy names with CHECK_MAP below; adjust to your workflow job names.
"""
import json
import re
import subprocess
import sys

CHECK_MAP = {"tests": "tests", "test-integrity": "test-integrity", "CodeQL": "code-scanning",
             "Analyze (python)": "code-scanning", "secret-scanning": "secret-scanning",
             "dependency-review": "dependency-review"}
COPILOT = {"copilot-pull-request-reviewer", "Copilot", "copilot-pull-request-reviewer[bot]"}

def gh(*args): return subprocess.run(["gh", *args], capture_output=True, text=True, check=True).stdout

def main():
    n = sys.argv[1]
    pr = json.loads(gh("pr", "view", n, "--json", "title,files,headRefOid,labels,statusCheckRollup,reviews,commits"))
    checks = {}
    for c in pr.get("statusCheckRollup", []):
        name = CHECK_MAP.get(c.get("name") or c.get("context"))
        if name: checks[name] = (c.get("conclusion") or c.get("state") or "pending").lower()
    copilot_reviews = [r for r in pr.get("reviews", []) if r.get("author", {}).get("login") in COPILOT]
    reviewed = copilot_reviews[-1].get("commit", {}).get("oid") if copilot_reviews else None
    owner_repo = gh("repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner").strip()
    owner, repo = owner_repo.split("/")
    q = ("query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){pullRequest(number:$n)"
         "{reviewThreads(first:100){nodes{isResolved}}}}}")
    th = json.loads(gh("api", "graphql", "-f", f"query={q}", "-F", f"o={owner}", "-F", f"r={repo}", "-F", f"n={n}"))
    nodes = th["data"]["repository"]["pullRequest"]["reviewThreads"]["nodes"]
    repairs = sum(1 for c in pr.get("commits", []) if re.search(r"^Agent-Repair:", c.get("messageBody", ""), re.MULTILINE))
    json.dump({"title": pr["title"], "head_sha": pr["headRefOid"], "reviewed_sha": reviewed,
               "changed_files": [f["path"] for f in pr.get("files", [])], "checks": checks,
               "labels": [l["name"] for l in pr.get("labels", [])],
               "unresolved_threads": sum(1 for x in nodes if not x["isResolved"]),
               "repair_attempts": repairs, "review_rounds": len(copilot_reviews)}, sys.stdout, indent=2)

if __name__ == "__main__": main()
