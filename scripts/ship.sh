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
target=${SHIP_TARGET:-both}

case "$target" in
  github|ado|both) ;;
  *) echo "SHIP_TARGET must be github, ado, or both" >&2; exit 2 ;;
esac

if [ "$target" = github ] || [ "$target" = both ]; then
  git push origin "$branch"
  github_pr=$(gh pr list -R TeplrGuy/Cardova --head "$branch" --state open --json number,url -q '.[0].url // empty')
  if [ -z "$github_pr" ]; then
    body="DEMO - DO NOT MERGE"
    if [ -n "$github_issue" ]; then
      body="Fixes #${github_issue}. DEMO - DO NOT MERGE"
    fi
    github_pr=$(gh pr create -R TeplrGuy/Cardova --base main --head "$branch" --title "$title" --body "$body")
  fi
  github_pr=${github_pr%$'\r'}
  if [ -z "$github_pr" ]; then
    echo "GitHub did not return a PR URL" >&2
    exit 1
  fi
  echo "GitHub PR: $github_pr"
  gh pr edit "$github_pr" --add-reviewer @copilot
fi

if [ "$target" = ado ] || [ "$target" = both ]; then
  git push ado "$branch"
  ado_pr=$(az repos pr list --org https://dev.azure.com/contoso-uni --project Cardova --repository Cardova --source-branch "$branch" --status active --query '[0].pullRequestId' -o tsv)
  if [ -z "$ado_pr" ]; then
    args=(az repos pr create --org https://dev.azure.com/contoso-uni --project Cardova --repository Cardova --source-branch "$branch" --target-branch main --title "$title" --description "DEMO - DO NOT MERGE" --query pullRequestId -o tsv)
    if [ -n "$ado_work_item" ]; then args+=(--work-items "$ado_work_item"); fi
    ado_pr=$("${args[@]}")
  fi
  ado_pr=${ado_pr%$'\r'}
  if ! [[ "$ado_pr" =~ ^[0-9]+$ ]]; then
    echo "Azure DevOps did not return a numeric PR ID" >&2
    exit 1
  fi
  echo "Azure DevOps PR: https://dev.azure.com/contoso-uni/Cardova/_git/Cardova/pullrequest/$ado_pr"
fi
