---
name: lens-correctness
description: Correctness and edge-case lens. Use for logic errors, error handling and boundary conditions.
---
1. For each changed function, list inputs at the boundaries (empty, null, zero, max, duplicates, concurrent calls) and check behaviour.
2. Check error paths: swallowed exceptions, wrong status codes, resources not closed.
3. Read callers outside the diff when a signature or behaviour changed.
4. Run the tests. A finding you can turn into a failing test is High confidence.
Return JSON lines with lens="correctness".
