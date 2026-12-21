---
name: lens-history-guidelines
description: History and team guidelines lens. Use git history and repository instructions to catch regressions and standard violations.
---
1. `git log -p` and `git blame` on changed lines: did this change undo a previous fix or re-introduce a reverted pattern?
2. Check `.github/copilot-instructions.md` and matching `.github/instructions/*.instructions.md`; cite the rule for each violation.
3. Check `evals/escaped-findings.jsonl`: report any pattern from that list that appears in this change.
Return JSON lines with lens="history-guidelines".
