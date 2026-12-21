"""Publish the demo to your Azure DevOps project and GitHub repo in one run.

  python scripts/publish.py                      # both, using the defaults below
  python scripts/publish.py --only ado           # or --only github
  python scripts/publish.py --level medium       # GitHub ruleset/workflows level (default: low)

Needs: git; Azure CLI with the azure-devops extension (`az extension add -n azure-devops`, `az login`);
GitHub CLI (`gh auth login`, scopes repo + workflow + admin:repo_hook). Safe to re-run: existing
pipelines, policies, work items, issues and PRs are reused, not duplicated.
"""
import argparse
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ADO_ORG, ADO_PROJECT = "https://dev.azure.com/contoso-uni", "Cardova"
GH_REPO = "TeplrGuy/Cardova"
BRANCHES = ["main", "feature/4211-client-filter", "fix/4211-review-findings", "agent/4301-open-redirect"]

def sh(cmd, check=True, capture=True):
    if sys.platform == "win32" and cmd and cmd[0] == "az":
        cmd = ["az.cmd", *cmd[1:]]
    print("  $ " + " ".join(cmd))
    r = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=capture, check=False)
    if check and r.returncode:
        sys.exit(f"Failed: {' '.join(cmd)}\n{(r.stderr or r.stdout or '').strip()}")
    return (r.stdout or "").strip()

def js(cmd):
    out = sh(cmd); return json.loads(out) if out else None

def need(tool):
    if not shutil.which(tool): sys.exit(f"'{tool}' isn't on PATH. Install it and sign in, then re-run.")

def ensure_local_repo():
    if not (ROOT / ".git").exists():
        print("== Creating the demo branches")
        script = ["powershell", "-ExecutionPolicy", "Bypass", "-File", "scripts/setup-demo.ps1"] if sys.platform == "win32" else ["bash", "scripts/setup-demo.sh"]
        sh(script, capture=False)

def push(remote, url, force):
    if remote not in sh(["git", "remote"]).split(): sh(["git", "remote", "add", remote, url])
    else: sh(["git", "remote", "set-url", remote, url])
    remote_main = sh(["git", "ls-remote", "--heads", remote, "main"], check=False)
    if remote_main and not force:
        sha = remote_main.split()[0]
        if subprocess.run(["git", "merge-base", "--is-ancestor", sha, "main"], cwd=ROOT, check=False).returncode:
            sys.exit(f"{remote} already has a 'main' with other commits (e.g. an initial README).\n"
                     f"Re-run with --force to replace it with the demo's main (only do this on a new, empty repo).")
    sh(["git", "push", remote, *[f"+{b}:{b}" if force else f"{b}:{b}" for b in BRANCHES]], capture=False)

def workitem_md(n):
    t = (ROOT / "docs" / "workitems" / f"{n}.md").read_text(encoding="utf-8")
    title = re.sub(r"^#\s*", "", t.splitlines()[0]).strip()
    return title, t

# ---------------------------------------------------------------- Azure DevOps
def ado(level, force, reviewer):
    need("az")
    print(f"\n== Azure DevOps: {ADO_ORG}/{ADO_PROJECT}")
    base = ["--org", ADO_ORG, "--project", ADO_PROJECT, "-o", "json"]
    repos = js(["az", "repos", "list", *base])
    repo = next((r for r in repos if r["name"].lower() == ADO_PROJECT.lower()), repos[0] if repos else None)
    if not repo: sys.exit("No repository in the project. Create one in Repos, then re-run.")
    rid, rname = repo["id"], repo["name"]
    print(f"  repo: {rname}")
    push("ado", repo["remoteUrl"], force)

    print("== Pipelines")
    existing = {p["name"]: p["id"] for p in js(["az", "pipelines", "list", *base])}
    pipes = {}
    for name, yml in (("hrs-gates", "gates.yml"), ("hrs-pr-review-harness", "pr-review-harness.yml"), ("hrs-merge-policy", "merge-policy.yml")):
        if name in existing: pipes[name] = existing[name]; continue
        p = js(["az", "pipelines", "create", "--name", name, "--repository", rname, "--repository-type", "tfsgit",
                "--branch", "main", "--yml-path", f"platforms/azure-devops/{yml}", "--skip-first-run", "true", *base])
        pipes[name] = p["id"]
    print("  " + ", ".join(f"{k}=#{v}" for k, v in pipes.items()))

    print("== Branch policies on main")
    pol = js(["az", "repos", "policy", "list", "--repository-id", rid, "--branch", "main", *base]) or []
    types = {p["type"]["displayName"] for p in pol}
    builds = {p["settings"].get("buildDefinitionId") for p in pol if p["type"]["displayName"] == "Build"}
    common = ["--repository-id", rid, "--branch", "main", "--enabled", "true", *base]
    if "Minimum number of reviewers" not in types:
        sh(["az", "repos", "policy", "approver-count", "create", "--blocking", "true", "--minimum-approver-count", "1",
            "--creator-vote-counts", "false", "--allow-downvotes", "false", "--reset-on-source-push", "true", *common])
    if "Comment requirements" not in types:
        sh(["az", "repos", "policy", "comment-required", "create", "--blocking", "true", *common])
    for name, blocking in (("hrs-gates", "true"), ("hrs-pr-review-harness", "false"), ("hrs-merge-policy", "false")):
        if pipes[name] not in builds:
            sh(["az", "repos", "policy", "build", "create", "--blocking", blocking, "--build-definition-id", str(pipes[name]),
                "--display-name", name, "--manual-queue-only", "false", "--queue-on-source-update-only", "false",
                "--valid-duration", "0", *common])
    if reviewer and "Required reviewers" not in types:
        sh(["az", "repos", "policy", "required-reviewer", "create", "--blocking", "true", "--required-reviewer-ids", reviewer,
            "--path-filter", "/app/auth.py;/app/db.py;/requirements.txt;/.github/*;/scripts/*;/platforms/*;/docs/factory*",
            "--message", "Owned path: needs its owner at every autonomy level", *common])

    print("== Work items")
    ids = {}
    for n, wtype in (("4211", "User Story"), ("4214", "Bug"), ("4216", "Bug"), ("4217", "Bug"), ("4301", "Bug")):
        title, body = workitem_md(n)
        found = js(["az", "boards", "query", "--wiql",
                    f"SELECT [System.Id] FROM workitems WHERE [System.TeamProject] = '{ADO_PROJECT}' AND [System.Title] = '{title.replace(chr(39), chr(39)*2)}'",
                    "--org", ADO_ORG, "--project", ADO_PROJECT, "-o", "json"]) or []
        if found: ids[n] = found[0]["id"]; continue
        r = subprocess.run(["az", "boards", "work-item", "create", "--type", wtype, "--title", title, "--description",
                            "<pre>" + body.replace("&", "&amp;").replace("<", "&lt;") + "</pre>", "--fields", "System.Tags=hrs-demo",
                            "--org", ADO_ORG, "--project", ADO_PROJECT, "-o", "json"], cwd=ROOT, text=True, capture_output=True, check=False)
        if r.returncode and wtype == "User Story":   # Basic process has no User Story
            r = subprocess.run(["az", "boards", "work-item", "create", "--type", "Issue", "--title", title,
                                "--org", ADO_ORG, "--project", ADO_PROJECT, "-o", "json"], cwd=ROOT, text=True, capture_output=True, check=False)
        if r.returncode and wtype == "Bug":
            r = subprocess.run(["az", "boards", "work-item", "create", "--type", "Issue", "--title", title,
                                "--org", ADO_ORG, "--project", ADO_PROJECT, "-o", "json"], cwd=ROOT, text=True, capture_output=True, check=False)
        if r.returncode: print("  ! could not create", title, "-", r.stderr.strip()[:160]); continue
        ids[n] = json.loads(r.stdout)["id"]
    print("  " + ", ".join(f"{k}=#{v}" for k, v in ids.items()))

    print("== Pull request for the side-by-side")
    prs = js(["az", "repos", "pr", "list", "--repository", rname, "--source-branch", "feature/4211-client-filter", *base]) or []
    if prs: pr = prs[0]
    else:
        pr = js(["az", "repos", "pr", "create", "--repository", rname, "--source-branch", "feature/4211-client-filter",
                 "--target-branch", "main", "--title", "4211: Filter projects by client",
                 "--description", "Demo PR. Copilot code review for Azure Repos and the gates pipeline review this change.",
                 *(["--work-items", str(ids["4211"])] if "4211" in ids else []), *base])
    print(f"  PR !{pr['pullRequestId']}: {ADO_ORG}/{ADO_PROJECT}/_git/{rname}/pullrequest/{pr['pullRequestId']}")
    print("\n  By hand in Azure DevOps (no CLI for these yet):")
    print("   - Project settings > Repos > Advanced Security: turn on for the repo (needed by hrs-gates)")
    print("   - Copilot code review for Azure Repos: enable for the project/repo and add it to the branch policy (docs/ADO-SETUP.md)")
    print("   - Pipelines > hrs-pr-review-harness > Variables: add secret COPILOT_TOKEN")
    print("   - Project settings > Repositories > Security: allow the build service to 'Contribute to pull requests' (harness thread)")

# ---------------------------------------------------------------- GitHub
def github(level, force):
    need("gh")
    print(f"\n== GitHub: {GH_REPO}")
    push("github", f"https://github.com/{GH_REPO}.git", force)
    sh(["gh", "repo", "edit", GH_REPO, "--default-branch", "main"])
    sh(["bash" if sys.platform != "win32" else "bash.exe", "scripts/github-bootstrap.sh", level], check=False, capture=False)
    print("== Issues (bug fix form shape)")
    have = {i["title"] for i in js(["gh", "issue", "list", "-R", GH_REPO, "--state", "all", "--limit", "200", "--json", "title"])}
    for n in ("4214", "4216", "4301"):
        title, body = workitem_md(n)
        if title in have: continue
        sh(["gh", "issue", "create", "-R", GH_REPO, "--title", title, "--body", body, "--label", "bug,triage"])
    print("== Pull request for the side-by-side")
    if not sh(["gh", "pr", "list", "-R", GH_REPO, "--head", "feature/4211-client-filter", "--json", "number", "-q", ".[].number"]):
        sh(["gh", "pr", "create", "-R", GH_REPO, "--base", "main", "--head", "feature/4211-client-filter",
            "--title", "4211: Filter projects by client", "--body-file", ".github/pull_request_template.md"])
    print(f"  https://github.com/{GH_REPO}/pulls")
    print("\n  By hand in GitHub: Settings > Code security (secret scanning, push protection, code scanning);")
    print("  Copilot > code review and cloud agent for the repo; secrets COPILOT_ASSIGN_TOKEN and SECURITY_READ_TOKEN.")

def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--only", choices=["ado", "github"]); ap.add_argument("--level", choices=["low", "medium", "high"], default="low")
    ap.add_argument("--force", action="store_true", help="replace an existing main on a new, empty remote")
    ap.add_argument("--reviewer", help="email or group for path-filtered required reviewers in Azure DevOps (high)")
    a = ap.parse_args()
    need("git"); ensure_local_repo()
    if a.only in (None, "ado"): ado(a.level, a.force, a.reviewer)
    if a.only in (None, "github"): github(a.level, a.force)
    print("\nDone. Rehearse with: python scripts/demo.py low")

if __name__ == "__main__": main()
