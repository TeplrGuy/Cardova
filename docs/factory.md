# Factory record: HRS code review

## Work type: review + bug fix for hrs-service
Current level and every rule: `docs/factory-policy.toml`. Move it with `scripts/dim.py` through a reviewed PR.

| Level | Who creates work | Who implements | Repairs by agents | Merge |
|---|---|---|---|---|
| Low | People | Developer (agents assist and review locally) | None | Person |
| Medium | People | Copilot cloud agent for triaged issues | lint, failing tests in changed code, docs links; 2 attempts | Person |
| High | People and agents (from signals) | Copilot cloud agent | + in-scope code scanning and review findings; 2 attempts | Policy; owners on owned paths |

## Low-level details
- Factory owner: <engineering lead> · Work type owner: <senior engineer> · Security champion: <name>
- In scope: app/, tests/. Never in scope for agent changes: auth policy, migrations, .github/, this file.
- Local harness: review-orchestrator + 5 lens skills + security-review + review-verify.
- Review models: at least two model families across lenses (record which per lens; revisit monthly).
- Thresholds: report confidence >= 40 locally; PR review severity filter as configured.
- Gates (required locally and in Azure Pipelines): tests, test integrity, code scanning, secret scanning, dependency review, code quality.
- Measures: escape rate per lens and severity, review rounds, post-release problems, AI credits per merged PR. Three runs per configuration before comparing.
- Weekly review: 30 minutes; every PR-only finding becomes an eval case, then a skill change by PR.
- Dim back up: security finding in agent-written code, weakened test merged, eval regression, cost spike, human call.
