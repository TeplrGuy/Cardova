---
name: lens-spec-fidelity
description: Requirement fidelity lens. Use to check the change does what the work item asked, and nothing else.
---
1. Load the work item acceptance criteria (docs/workitems/<id>.md, or Azure Boards via the Azure DevOps connector).
2. For each criterion: point to the code and the test that satisfy it, or report it as missing.
3. Report behaviour the change adds that no criterion asked for.
This is the hardest class for AI reviewers: be explicit, criterion by criterion.
Return JSON lines with lens="spec-fidelity".
