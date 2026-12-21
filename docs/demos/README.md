# Demos: low, medium and high autonomy

Three self-contained demos of the same review factory at three autonomy levels (from the Bright Factory Framework playbooks). Each runs in about 10 minutes from one repo, with the deterministic parts scripted (`python scripts/demo.py <level>`) and the AI parts live, each with a fallback.

| Level | Demo | Who drives | Merge | Best surface | Script |
|---|---|---|---|---|---|
| Low | [DEMO-LOW.md](DEMO-LOW.md) | Developer, agents review locally | Person | VS Code + Azure DevOps | `python scripts/demo.py low` |
| Medium | [DEMO-MEDIUM.md](DEMO-MEDIUM.md) | People write issues; agents triage, implement, review, repair | Person | GitHub sandbox (+ ADO notes) | `python scripts/demo.py medium` |
| High | [DEMO-HIGH.md](DEMO-HIGH.md) | Agents also create issues and repair findings | Policy (owners on owned paths) | GitHub sandbox | `python scripts/demo.py high` |

## Common setup
1. Python 3.12, Git, VS Code (current release) with GitHub Copilot signed in; Copilot CLI optional
2. Unzip the demo, then: python -m venv .venv · activate · python -m pip install -r requirements.txt
3. bash scripts/setup-demo.sh (Windows: scripts/setup-demo.ps1) — creates main, feature/4211-client-filter, fix/4211-review-findings, agent/4301-open-redirect
4. Open the folder in VS Code; put the slide deck in the Simple Browser on the left, the terminal at the bottom
5. Rehearse once with: python scripts/demo.py <level> --no-pause

## Choosing an arc
- **One 10-minute slot:** Low only. It is Huron's gap today and runs fully local.
- **20 minutes:** Low, then Medium acts 1, 3 and 4 (triage, three-way review, repair limits).
- **30-minute workshop:** all three levels in order, ending with Dim back up.

## The policy behind every level
`docs/factory-policy.toml` holds the dimmer (`level`), scope, triage, repair and merge rules. `triage_check.py`, `repair_guard.py` and `merge_policy.py` read it locally, in Azure Pipelines and in GitHub Actions, so the rules are identical everywhere. `dim.py` moves the dimmer and records why.

Presenter answer key: `docs/PLANTED.md`. Illustrative fallbacks: `demo-kit/recordings/`.
