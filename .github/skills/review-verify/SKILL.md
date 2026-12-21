---
name: review-verify
description: Verifies review findings. Use after lens reviewers report, before anything is shown to the developer.
---
For each finding:
1. Try to prove it: write a minimal failing test under tests/verify/, run a scanner query, or show the exact data flow.
2. PROVEN: the test fails (or the scanner confirms). Keep the test as evidence.
3. DISPROVED: show why (for example, the input is already validated upstream, with the line). Keep the reason.
4. PLAUSIBLE: can't prove either way. Keep it, with confidence lowered.
Never change production code or existing tests while verifying.
