#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -lt 2 ]; then
  echo "Usage: scripts/ship.sh <branch> \"<PR title>\" [<github-issue-number>] [<ado-work-item-id>]" >&2
  exit 2
fi

branch=$1
title=$2
github_issue=${3:-}
ado_work_item=${4:-}

git push origin "$branch"
git push ado "$branch"

github_pr=$(gh pr list -R TeplrGuy/Cardova --head "$branch" --state open --json number,url -q '.[0].url // empty')
if [ -z "$github_pr" ]; then
  body="DEMO - DO NOT MERGE"
  if [ -n "$github_issue" ]; then
    body="Fixes #${github_issue}. DEMO - DO NOT MERGE"
  fi
  github_pr=$(gh pr create -R TeplrGuy/Cardova --base main --head "$branch" --title "$title" --body "$body")
fi
gh pr edit "$github_pr" --add-reviewer @copilot

ado_pr=$(az repos pr list --org https://dev.azure.com/contoso-uni --project Cardova --repository Cardova --source-branch "$branch" --status active --query '[0].pullRequestId' -o tsv)
if [ -z "$ado_pr" ]; then
  args=(az repos pr create --org https://dev.azure.com/contoso-uni --project Cardova --repository Cardova --source-branch "$branch" --target-branch main --title "$title" --description "DEMO - DO NOT MERGE")
  if [ -n "$ado_work_item" ]; then args+=(--work-items "$ado_work_item"); fi
  ado_output=$("${args[@]}")
  ado_pr=$(printf '%s' "$ado_output" | python3 -c 'import json,sys; print(json.load(sys.stdin)["pullRequestId"])')
fi

echo "GitHub PR: $github_pr"
echo "Azure DevOps PR: https://dev.azure.com/contoso-uni/Cardova/_git/Cardova/pullrequest/$ado_pr"
