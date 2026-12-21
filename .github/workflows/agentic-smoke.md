---
on:
  push:
    branches: [work/agentic-smoke-check]
permissions:
  contents: read
safe-outputs:
  upload-artifact:
    max-uploads: 1
  noop:
    max: 1
    report-as-issue: false
timeout-minutes: 10
---

# Agentic smoke test

Call the noop safe-output tool with the message `CARDOVA_AGENTIC_SMOKE_OK`.
Do not make any changes or call any other tool.
